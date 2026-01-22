"""
Player character with movement controls
"""
import pygame
from src.engine.entity import SpriteEntity
from src.engine.config import PLAYER_SPEED, PLAYER_SIZE


class Player(SpriteEntity):
    """Player character controlled by keyboard"""

    def __init__(self, x, y):
        """
        Initialize player

        Args:
            x: Starting x position
            y: Starting y position
        """
        super().__init__(x, y, PLAYER_SIZE, PLAYER_SIZE, color=(0, 255, 0))
        self.speed = PLAYER_SPEED
        self.input_x = 0
        self.input_y = 0

    def handle_input(self, keys):
        """
        Handle keyboard input for movement

        Args:
            keys: Pygame key state from pygame.key.get_pressed()
        """
        self.input_x = 0
        self.input_y = 0

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.input_y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.input_y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.input_x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.input_x += 1

        # Normalize diagonal movement
        if self.input_x != 0 and self.input_y != 0:
            self.input_x *= 0.7071  # 1/sqrt(2)
            self.input_y *= 0.7071

    def update(self, dt):
        """
        Update player position

        Args:
            dt: Delta time in seconds
        """
        self.velocity_x = self.input_x * self.speed
        self.velocity_y = self.input_y * self.speed

        # Update position from velocity
        super().update(dt)

        # Update rotation to face movement direction
        if self.input_x != 0 or self.input_y != 0:
            import math
            self.angle = math.degrees(math.atan2(-self.input_y, self.input_x))
