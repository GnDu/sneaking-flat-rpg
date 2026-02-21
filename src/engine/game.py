"""
Main game engine and game loop
"""
import pygame
from src.engine.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, BLACK, WHITE, DEBUG_MODE
)
from src.engine.game_state import GameStateManager, GameState, GameStateType
from src.engine.camera import Camera
from src.engine.player import Player
from src.engine.tilemap import Tilemap


class PlayingState(GameState):
    """Main playing state"""

    def __init__(self, game):
        super().__init__(game)
        self.camera = None
        self.player = None
        self.tilemap = None
        self.entities = []
        self.world_width = 0
        self.world_height = 0

    def enter(self):
        """Initialize playing state"""
        # Load tilemap – world dimensions come from the map itself
        self.tilemap = Tilemap.load_from_file("assets/maps/test_map.json")
        self.world_width = self.tilemap.pixel_width
        self.world_height = self.tilemap.pixel_height

        # Spawn player one tile in from the top-left corner
        tile_size = self.tilemap.tile_size
        self.player = Player(tile_size * 2, tile_size * 2)

        # Create camera
        self.camera = Camera(self.world_width, self.world_height)
        self.camera.set_target(self.player)

        # Add player to entities
        self.entities = [self.player]

    def exit(self):
        """Clean up playing state"""
        pass

    def handle_event(self, event):
        """Handle input events"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.state_manager.change_state(GameStateType.QUIT)

    def update(self, dt):
        """Update game logic"""
        keys = pygame.key.get_pressed()

        # Save position before movement for collision rollback
        prev_x, prev_y = self.player.x, self.player.y

        self.player.handle_input(keys)
        self.player.update(dt)

        # Tile collision resolution – resolve axes independently so the
        # player can slide along walls instead of stopping dead.
        if not self._is_position_passable(self.player.x, self.player.y):
            # Try keeping only the x movement (slide along wall in y direction)
            if self._is_position_passable(self.player.x, prev_y):
                self.player.y = prev_y
            # Try keeping only the y movement (slide along wall in x direction)
            elif self._is_position_passable(prev_x, self.player.y):
                self.player.x = prev_x
            else:
                # Fully blocked – restore both axes
                self.player.x = prev_x
                self.player.y = prev_y

        # Constrain player to world bounds
        self.player.clamp_to_bounds(0, 0, self.world_width, self.world_height)

        # Update other entities
        for entity in self.entities:
            if entity != self.player:
                entity.update(dt)

        # Update camera
        self.camera.update(dt)

    def _is_position_passable(self, x, y):
        """Check all four corners of the player's rect for tile passability."""
        w = self.player.width - 1
        h = self.player.height - 1
        return (
            self.tilemap.is_passable(x,     y)
            and self.tilemap.is_passable(x + w, y)
            and self.tilemap.is_passable(x,     y + h)
            and self.tilemap.is_passable(x + w, y + h)
        )

    def render(self, screen):
        """Render game"""
        screen.fill(BLACK)

        # Draw tilemap
        self.tilemap.render(screen, self.camera)

        # Render all entities
        for entity in self.entities:
            entity.render(screen, self.camera)

        # Draw debug info
        if DEBUG_MODE:
            self._draw_debug_info(screen)

    def _draw_debug_info(self, screen):
        """Draw debug information"""
        font = pygame.font.Font(None, 24)
        debug_texts = [
            f"Player Pos: ({int(self.player.x)}, {int(self.player.y)})",
            f"Camera Pos: ({int(self.camera.x)}, {int(self.camera.y)})",
            f"FPS: {int(self.game.clock.get_fps())}"
        ]

        y_offset = 10
        for text in debug_texts:
            text_surface = font.render(text, True, WHITE)
            screen.blit(text_surface, (10, y_offset))
            y_offset += 25


class Game:
    """Main game class"""

    def __init__(self):
        """Initialize game"""
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = False

        # Initialize state manager
        self.state_manager = GameStateManager()
        self.state_manager.add_state(GameStateType.PLAYING, PlayingState(self))

    def run(self):
        """Main game loop"""
        self.running = True
        self.state_manager.change_state(GameStateType.PLAYING)

        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # Delta time in seconds

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.state_manager.handle_event(event)

            # Check if quit state
            if self.state_manager.current_state is None:
                self.running = False
                continue

            # Update
            self.state_manager.update(dt)

            # Render
            self.state_manager.render(self.screen)

            # Update display
            pygame.display.flip()

        pygame.quit()

    def quit(self):
        """Quit the game"""
        self.running = False
