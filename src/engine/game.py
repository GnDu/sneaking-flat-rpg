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


class PlayingState(GameState):
    """Main playing state"""

    def __init__(self, game):
        super().__init__(game)
        self.camera = None
        self.player = None
        self.entities = []
        self.world_width = 0
        self.world_height = 0

    def enter(self):
        """Initialize playing state"""
        # Set world dimensions
        self.world_width = 1600
        self.world_height = 1200

        # Create player at center of world
        self.player = Player(400, 300)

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
        # Get keyboard state
        keys = pygame.key.get_pressed()

        # Update player
        self.player.handle_input(keys)
        self.player.update(dt)

        # Constrain player to world bounds
        self.player.clamp_to_bounds(0, 0, self.world_width, self.world_height)

        # Update other entities
        for entity in self.entities:
            if entity != self.player:
                entity.update(dt)

        # Update camera
        self.camera.update(dt)

    def render(self, screen):
        """Render game"""
        screen.fill(BLACK)

        # Draw background grid (for visual reference)
        self._draw_grid(screen)

        # Render all entities
        for entity in self.entities:
            entity.render(screen, self.camera)

        # Draw debug info
        if DEBUG_MODE:
            self._draw_debug_info(screen)

    def _draw_grid(self, screen):
        """Draw a grid for visual reference"""
        grid_color = (30, 30, 30)
        tile_size = 32

        # Calculate visible grid range
        start_x = int(self.camera.x // tile_size) * tile_size
        start_y = int(self.camera.y // tile_size) * tile_size
        end_x = start_x + SCREEN_WIDTH + tile_size
        end_y = start_y + SCREEN_HEIGHT + tile_size

        # Draw vertical lines
        for x in range(start_x, end_x, tile_size):
            screen_x, _ = self.camera.apply_pos(x, 0)
            pygame.draw.line(screen, grid_color, (screen_x, 0), (screen_x, SCREEN_HEIGHT))

        # Draw horizontal lines
        for y in range(start_y, end_y, tile_size):
            _, screen_y = self.camera.apply_pos(0, y)
            pygame.draw.line(screen, grid_color, (0, screen_y), (SCREEN_WIDTH, screen_y))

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
