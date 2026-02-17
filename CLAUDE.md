# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Sneaky RPG Maker is a stealth-focused top-down 2D RPG game maker built with Python and Pygame. The project uses pygame-ce (Community Edition) for rendering, pytmx for tilemap support, and numpy for stealth mechanics calculations.

### Core Gameplay Philosophy

- Genre: 2D top-down JRPG with stealth mechanics
- Perspective: Top-down orthogonal view
- Stealth System: Real-time detection and awareness mechanics (not turn-based)
- Inspiration: RPG Maker-style structure with enhanced stealth gameplay

### Engine Capabilities

- Tile-based map editor
- Event scripting system
- Custom asset pipeline (sprites, tilesets, animations)
- Save/load system
- Audio management (music, sound effects)

## Design Philosophy

This engine aims to bridge classic JRPG storytelling with modern stealth gameplay. The stealth should feel dynamic and reactive, not scripted. Players should be able to:

- Scout areas before engaging
- Create diversions and manipulate enemy positions
- Learn enemy patterns through observation
- Feel tension and reward for successful infiltration

## Development Guidelines

### Code Style

- Use clear, descriptive variable and function names
- Comment complex stealth calculations and AI logic
- Modular design for easy extension and modification
- Separate game logic from rendering

### Performance Considerations

- Optimize vision cone calculations (only check active enemies)
- Use spatial partitioning for collision and detection
- Cache frequently accessed data
- Limit active AI agents based on camera view

### Stealth System Design Notes

- Detection should feel fair and predictable
- Visual feedback is crucial (show detection meters, vision cones in debug)
- Allow multiple approaches (pure stealth, combat, hybrid)
- Consider difficulty scaling through detection sensitivity

## Running the Application

Run the game:
```bash
python main.py
```

Launch the level editor (not yet implemented):
```bash
python main.py --editor
```

Play a specific level (not yet implemented):
```bash
python main.py --play path/to/level.json
```

## Development Setup

Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Linux/macOS
```

Install dependencies:
```bash
pip install -r requirements.txt
```

## Architecture

### Game Loop and State Management

The game uses a state machine pattern managed by `GameStateManager` (src/engine/game_state.py). Game states inherit from the `GameState` base class and implement:
- `enter()` - initialization when state becomes active
- `exit()` - cleanup when leaving state
- `update(dt)` - logic updates with delta time
- `render(screen)` - drawing to screen
- `handle_event(event)` - pygame event processing

States are registered with `GameStateType` enum values (MENU, PLAYING, PAUSED, EDITOR, QUIT) and transitioned via `state_manager.change_state()`.

The main game loop in `Game.run()` (src/engine/game.py) handles:
1. Event processing (delegates to current state)
2. State updates with delta time
3. State rendering
4. FPS capping at 60 FPS

### Entity System

The entity hierarchy uses composition:
- `Entity` - base class with position, velocity, collision rect
- `SpriteEntity` - adds sprite rendering with rotation support
- `Player` - keyboard-controlled entity with normalized diagonal movement

All entities:
- Use world coordinates (not screen coordinates)
- Update via `update(dt)` with delta time in seconds
- Render via `render(screen, camera)` where camera handles viewport transformation

### Camera System

The `Camera` class (src/engine/camera.py) provides:
- Smooth following with configurable smoothing factor (CAMERA_SMOOTHING)
- World bounds clamping to prevent viewing outside game world
- Coordinate transformations between world and screen space via `apply()`, `world_to_screen()`, and `screen_to_world()`

The camera centers its target entity on screen and uses lerp for smooth movement.

### Configuration

All game constants are centralized in `src/engine/config.py`:
- Display settings (resolution, FPS, window title)
- Player settings (speed, size)
- Camera settings (smoothing factor)
- Tile size (32x32 default)
- Color definitions
- DEBUG_MODE flag for toggling debug overlays

### Module Organization

- `src/engine/` - Core game loop, entity system, camera, state management
- `src/stealth/` - Stealth mechanics (vision cones, detection, AI) - placeholder
- `src/editor/` - Level editor tools - placeholder
- `src/ui/` - UI components - placeholder
- `src/utils/` - Utility functions - placeholder

## Key Implementation Details

- Movement uses velocity-based physics with delta time for frame-rate independence
- Diagonal movement is normalized by multiplying by 0.7071 (1/√2)
- Player rotation angle calculated from movement input using atan2
- Camera smoothing uses linear interpolation: `pos += (target - pos) * smoothing`
- Sprites fall back to colored rectangles if image loading fails

## Takeaways

### Architectural Principles

**Separation of Concerns**:
- Entities (Player, Enemy, etc.) handle their own behavior - input, movement, internal state
- Game states (PlayingState, etc.) orchestrate game rules - boundaries, collisions, win/lose conditions
- Systems (Camera, Physics, etc.) provide services without enforcing game-specific rules
- **Pitfall to avoid**: Don't add world/camera/boundary knowledge to entity classes

**Where Constraints Belong**:
- Entities provide *capabilities* (methods that can be called) without automatically enforcing world rules
- Game states apply *constraints* by calling entity methods after updates
- **Example**: `Entity.clamp_to_bounds()` exists but isn't called automatically - `PlayingState.update()` decides when to apply it
- **Pitfall to avoid**: Don't hardcode world-specific constraints in base classes or reusable components

**State Manager as Orchestrator**:
- Game states own world-level data (dimensions, level info, game rules)
- Game states coordinate between systems (player updates → apply bounds → update camera)
- This is where multi-system logic lives
- **Pitfall to avoid**: Don't scatter game rules across entity classes or create circular dependencies between systems

**Design Question to Ask**: "Who should know about this?" If it involves multiple systems or is context-specific, it belongs in the game state, not in the entity.

