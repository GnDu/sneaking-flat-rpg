"""
Game state manager for handling different game states
"""
from enum import Enum, auto


class GameStateType(Enum):
    """Different states the game can be in"""
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    EDITOR = auto()
    QUIT = auto()


class GameState:
    """Base class for game states"""

    def __init__(self, game):
        self.game = game

    def enter(self):
        """Called when entering this state"""
        pass

    def exit(self):
        """Called when exiting this state"""
        pass

    def update(self, dt):
        """Update state logic"""
        pass

    def render(self, screen):
        """Render state"""
        pass

    def handle_event(self, event):
        """Handle pygame events"""
        pass


class GameStateManager:
    """Manages game state transitions"""

    def __init__(self):
        self.states = {}
        self.current_state = None

    def add_state(self, state_type, state):
        """
        Add a state to the manager

        Args:
            state_type: A GameStateType enum value identifying this state
            state: A GameState instance to be managed
        """
        self.states[state_type] = state

    def change_state(self, state_type):
        """
        Change to a different state

        Args:
            state_type: A GameStateType enum value for the state to switch to
        """
        if self.current_state is not None:
            self.current_state.exit()

        self.current_state = self.states.get(state_type)

        if self.current_state is not None:
            self.current_state.enter()

    def update(self, dt):
        """Update current state"""
        if self.current_state is not None:
            self.current_state.update(dt)

    def render(self, screen):
        """Render current state"""
        if self.current_state is not None:
            self.current_state.render(screen)

    def handle_event(self, event):
        """Handle events for current state"""
        if self.current_state is not None:
            self.current_state.handle_event(event)
