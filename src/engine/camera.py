"""
Camera system for following the player and managing viewport
"""
import pygame
from src.engine.config import SCREEN_WIDTH, SCREEN_HEIGHT, CAMERA_SMOOTHING


class Camera:
    """Camera that follows a target with smooth movement"""

    def __init__(self, width, height):
        """
        Initialize camera

        Args:
            width: Width of the game world
            height: Height of the game world
        """
        self.width = width
        self.height = height
        self.x = 0
        self.y = 0
        self.target = None

    def set_target(self, target):
        """
        Set the entity for the camera to follow

        Args:
            target: Entity with x and y attributes to follow
        """
        self.target = target

    def update(self, dt):
        """
        Update camera position to follow target

        Args:
            dt: Delta time in seconds
        """
        if self.target is None:
            return

        # Calculate target position (center target on screen)
        target_x = self.target.x - SCREEN_WIDTH // 2
        target_y = self.target.y - SCREEN_HEIGHT // 2

        # Smooth camera movement (lerp)
        self.x += (target_x - self.x) * CAMERA_SMOOTHING
        self.y += (target_y - self.y) * CAMERA_SMOOTHING

        # Clamp camera to world bounds
        self.x = max(0, min(self.x, self.width - SCREEN_WIDTH))
        self.y = max(0, min(self.y, self.height - SCREEN_HEIGHT))

    def apply(self, entity):
        """
        Get the screen position for an entity

        Args:
            entity: Entity with x and y attributes

        Returns:
            pygame.Rect: Screen position relative to camera
        """
        return pygame.Rect(
            entity.x - int(self.x),
            entity.y - int(self.y),
            entity.width if hasattr(entity, 'width') else 32,
            entity.height if hasattr(entity, 'height') else 32
        )

    def apply_pos(self, x, y):
        """
        Convert world position to screen position

        Args:
            x: World x coordinate
            y: World y coordinate

        Returns:
            tuple: (screen_x, screen_y)
        """
        return (x - int(self.x), y - int(self.y))

    def world_to_screen(self, x, y):
        """
        Convert world coordinates to screen coordinates

        Args:
            x: World x coordinate
            y: World y coordinate

        Returns:
            tuple: (screen_x, screen_y)
        """
        return self.apply_pos(x, y)

    def screen_to_world(self, x, y):
        """
        Convert screen coordinates to world coordinates

        Args:
            x: Screen x coordinate
            y: Screen y coordinate

        Returns:
            tuple: (world_x, world_y)
        """
        return (x + int(self.x), y + int(self.y))
