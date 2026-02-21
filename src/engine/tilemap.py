"""
Tile-based map system for RPG Maker-style worlds.

A Tileset slices a PNG atlas into individual tile surfaces (or generates
colored placeholders when no image is available).  A Tilemap holds a grid
of tile IDs organized into layers and handles rendering with viewport culling.
"""
import json
import pygame
from src.engine.config import SCREEN_WIDTH, SCREEN_HEIGHT


class Tileset:
    """
    Loads a PNG atlas and slices it into individual tile surfaces.

    The atlas is a single image where tiles are arranged left-to-right,
    top-to-bottom in a regular grid.  Given tile_size=32 and an image
    256px wide, there are 8 columns; tile_id 0 maps to col=0/row=0,
    tile_id 7 to col=7/row=0, tile_id 8 to col=0/row=1, etc.

    If the image file is missing or fails to load the tileset silently
    falls back to programmatically generated colored placeholder surfaces.
    """

    # Default colors for the most common tile IDs used in placeholder mode
    _FALLBACK_COLORS = {
        0: (15, 15, 15),     # empty / void – near black
        1: (160, 160, 155),  # floor – light grey
        2: (55, 55, 65),     # wall – dark blue-grey
    }

    def __init__(self, image_path, tile_size):
        """
        Args:
            image_path: Path to the PNG atlas, or None to use fallback only.
            tile_size:  Width and height of each tile in pixels.
        """
        self.tile_size = tile_size
        self._surfaces = {}   # tile_id -> pygame.Surface  (lazy cache)
        self._atlas = None    # Full tileset surface, None in fallback mode
        self._columns = 0     # Number of tile columns in the atlas

        if image_path:
            self._load(image_path)

    def _load(self, image_path):
        try:
            img = pygame.image.load(image_path).convert_alpha()
            self._atlas = img
            self._columns = img.get_width() // self.tile_size
        except (pygame.error, FileNotFoundError, OSError):
            # Silently fall back to placeholder generation
            self._atlas = None
            self._columns = 0

    def get_surface(self, tile_id):
        """Return the pygame.Surface for tile_id (cached after first call)."""
        if tile_id not in self._surfaces:
            self._surfaces[tile_id] = self._build_surface(tile_id)
        return self._surfaces[tile_id]

    def _build_surface(self, tile_id):
        """Slice tile_id from the atlas, or generate a placeholder."""
        if self._atlas is not None and self._columns > 0:
            col = tile_id % self._columns
            row = tile_id // self._columns
            x = col * self.tile_size
            y = row * self.tile_size
            if y + self.tile_size <= self._atlas.get_height():
                rect = pygame.Rect(x, y, self.tile_size, self.tile_size)
                return self._atlas.subsurface(rect).copy()

        return self._make_placeholder(tile_id)

    def _make_placeholder(self, tile_id):
        """Generate a colored rectangle surface for use when no atlas exists."""
        ts = self.tile_size
        surface = pygame.Surface((ts, ts))

        if tile_id in self._FALLBACK_COLORS:
            base_color = self._FALLBACK_COLORS[tile_id]
        else:
            # Hue-cycle for unknown tile IDs so they're visually distinct
            hue = (tile_id * 47) % 360
            r, g, b = _hsv_to_rgb(hue, 0.55, 0.65)
            base_color = (r, g, b)

        surface.fill(base_color)

        # Subtle darker border for visual grid reference
        border_color = tuple(max(0, c - 35) for c in base_color)
        pygame.draw.rect(surface, border_color, (0, 0, ts, ts), 1)

        return surface


def _hsv_to_rgb(h, s, v):
    """Convert HSV (h in 0-360, s/v in 0-1) to an (r, g, b) tuple 0-255."""
    h = h / 360.0
    i = int(h * 6)
    f = h * 6 - i
    p = v * (1 - s)
    q = v * (1 - f * s)
    t = v * (1 - (1 - f) * s)
    i %= 6
    r, g, b = [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]
    return (int(r * 255), int(g * 255), int(b * 255))


class TileDefinition:
    """
    Metadata associated with a tile type.

    passable          – whether entities can walk through this tile.
    noise_multiplier  – sound scaling for the stealth system (future use).
    """

    def __init__(self, tile_id, passable=True, noise_multiplier=1.0):
        self.tile_id = tile_id
        self.passable = passable
        self.noise_multiplier = noise_multiplier


class Tilemap:
    """
    Grid-based tile map with support for multiple ordered layers.

    Layer data is stored as::

        layers[layer_index][row][col] = tile_id

    Tile ID 0 is the conventional "empty" cell and is never rendered.
    Collision checks inspect only the top-most non-zero tile at a position.
    """

    def __init__(self, tileset, width, height, tile_size):
        """
        Args:
            tileset:   Tileset used to look up tile surfaces.
            width:     Map width in tiles (columns).
            height:    Map height in tiles (rows).
            tile_size: Tile size in pixels; must match the tileset's tile_size.
        """
        self.tileset = tileset
        self.width = width
        self.height = height
        self.tile_size = tile_size
        self.layers = []     # list[list[list[int]]]
        self.tile_defs = {}  # int -> TileDefinition

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def pixel_width(self):
        """World width in pixels."""
        return self.width * self.tile_size

    @property
    def pixel_height(self):
        """World height in pixels."""
        return self.height * self.tile_size

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    @classmethod
    def load_from_file(cls, path):
        """
        Load a Tilemap from a JSON file.

        Expected JSON structure::

            {
              "tileset":   "path/to/atlas.png",
              "tile_size": 32,
              "width":     50,
              "height":    37,
              "tile_defs": {
                "0": { "passable": false, "noise_multiplier": 1.0 },
                "1": { "passable": true }
              },
              "layers": [
                { "name": "ground", "data": [[1,2,...], ...] }
              ]
            }

        Args:
            path: Path to the .json map file.

        Returns:
            Tilemap instance ready for use.
        """
        with open(path, "r") as f:
            data = json.load(f)

        tile_size = data.get("tile_size", 32)
        tileset = Tileset(data.get("tileset"), tile_size)

        tilemap = cls(tileset, data["width"], data["height"], tile_size)

        for id_str, def_data in data.get("tile_defs", {}).items():
            tile_id = int(id_str)
            tilemap.tile_defs[tile_id] = TileDefinition(
                tile_id=tile_id,
                passable=def_data.get("passable", True),
                noise_multiplier=def_data.get("noise_multiplier", 1.0),
            )

        for layer_data in data.get("layers", []):
            tilemap.layers.append(layer_data["data"])

        return tilemap

    # ------------------------------------------------------------------
    # Tile access
    # ------------------------------------------------------------------

    def get_tile_id(self, col, row, layer=0):
        """
        Return tile ID at (col, row) on the given layer.

        Returns 0 (empty) for out-of-bounds coordinates or missing layers.
        """
        if layer >= len(self.layers):
            return 0
        if row < 0 or row >= self.height or col < 0 or col >= self.width:
            return 0
        return self.layers[layer][row][col]

    def get_tile_def(self, tile_id):
        """
        Return TileDefinition for tile_id.

        Defaults to passable=True when the ID is not explicitly defined,
        so undefined tiles never block movement unexpectedly.
        """
        return self.tile_defs.get(tile_id, TileDefinition(tile_id, passable=True))

    def get_tile_at_world(self, world_x, world_y):
        """
        Return TileDefinition for the tile at a world pixel coordinate.

        Checks layers top-to-bottom and returns the first non-zero tile's
        definition (or the empty tile definition if the cell is blank).
        """
        col = int(world_x // self.tile_size)
        row = int(world_y // self.tile_size)
        for layer_idx in range(len(self.layers) - 1, -1, -1):
            tile_id = self.get_tile_id(col, row, layer_idx)
            if tile_id != 0:
                return self.get_tile_def(tile_id)
        return self.get_tile_def(0)

    def is_passable(self, world_x, world_y):
        """Return True if the tile at (world_x, world_y) allows movement."""
        return self.get_tile_at_world(world_x, world_y).passable

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def render(self, screen, camera):
        """
        Draw all visible tiles to screen.

        Uses viewport culling so only tiles inside the camera's visible
        region are blitted.  Tile ID 0 is skipped (treated as transparent).
        """
        ts = self.tile_size

        # Compute the range of tile columns and rows visible through the camera
        start_col = max(0, int(camera.x // ts))
        start_row = max(0, int(camera.y // ts))
        end_col = min(self.width, start_col + (SCREEN_WIDTH // ts) + 2)
        end_row = min(self.height, start_row + (SCREEN_HEIGHT // ts) + 2)

        for layer_data in self.layers:
            for row in range(start_row, end_row):
                for col in range(start_col, end_col):
                    tile_id = layer_data[row][col]
                    if tile_id == 0:
                        continue
                    surface = self.tileset.get_surface(tile_id)
                    screen_x, screen_y = camera.apply_pos(
                        col * ts, row * ts
                    )
                    screen.blit(surface, (screen_x, screen_y))
