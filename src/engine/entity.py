"""
Base entity and sprite classes
"""
import pygame


class Entity:
    """Base class for all game entities"""

    def __init__(self, x, y, width, height):
        """
        Initialize entity

        Args:
            x: X position in world coordinates
            y: Y position in world coordinates
            width: Entity width in pixels
            height: Entity height in pixels
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.velocity_x = 0
        self.velocity_y = 0

    def update(self, dt):
        """
        Update entity logic

        Args:
            dt: Delta time in seconds
        """
        self.x += self.velocity_x * dt
        self.y += self.velocity_y * dt

    def render(self, screen, camera):
        """
        Render entity to screen

        Args:
            screen: Pygame surface to render to
            camera: Camera instance for viewport transformation
        """
        pass

    def get_rect(self):
        """
        Get collision rectangle

        Returns:
            pygame.Rect: Rectangle for collision detection
        """
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def get_center(self):
        """
        Get center position of entity

        Returns:
            tuple: (center_x, center_y)
        """
        return (self.x + self.width // 2, self.y + self.height // 2)

    def clamp_to_bounds(self, min_x, min_y, max_x, max_y):
        """
        Constrain entity position within specified bounds

        Args:
            min_x: Minimum x coordinate
            min_y: Minimum y coordinate
            max_x: Maximum x coordinate
            max_y: Maximum y coordinate
        """
        self.x = max(min_x, min(self.x, max_x - self.width))
        self.y = max(min_y, min(self.y, max_y - self.height))


class SpriteEntity(Entity):
    """Entity with sprite rendering"""

    def __init__(self, x, y, width, height, color=None):
        """
        Initialize sprite entity

        Args:
            x: X position in world coordinates
            y: Y position in world coordinates
            width: Entity width in pixels
            height: Entity height in pixels
            color: RGB tuple for placeholder color (if no sprite loaded)
        """
        super().__init__(x, y, width, height)
        self.color = color or (255, 255, 255)
        self.sprite = None
        self.angle = 0  # Rotation angle in degrees

    def load_sprite(self, sprite_path):
        """
        Load sprite from file

        Args:
            sprite_path: Path to sprite image file
        """
        try:
            self.sprite = pygame.image.load(sprite_path).convert_alpha()
            self.sprite = pygame.transform.scale(self.sprite, (self.width, self.height))
        except pygame.error as e:
            print(f"Failed to load sprite {sprite_path}: {e}")
            self.sprite = None

    def render(self, screen, camera):
        """
        Render sprite entity to screen

        Args:
            screen: Pygame surface to render to
            camera: Camera instance for viewport transformation
        """
        screen_rect = camera.apply(self)

        if self.sprite is not None:
            if self.angle != 0:
                rotated_sprite = pygame.transform.rotate(self.sprite, self.angle)
                rotated_rect = rotated_sprite.get_rect(center=screen_rect.center)
                screen.blit(rotated_sprite, rotated_rect)
            else:
                screen.blit(self.sprite, screen_rect)
        else:
            # Draw placeholder rectangle if no sprite
            pygame.draw.rect(screen, self.color, screen_rect)
