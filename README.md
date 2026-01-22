# Sneaky RPG Maker

A stealth-focused top-down 2D RPG game maker built with Python and Pygame.

## Features

- Top-down 2D gameplay with sprite-based graphics
- Stealth mechanics (vision cones, line of sight, detection system)
- Level editor for creating custom maps
- Tilemap support using Tiled map editor files

## Project Structure

```
sneaky-rpg-maker/
├── main.py              # Main entry point
├── requirements.txt     # Python dependencies
├── src/
│   ├── engine/         # Core game engine (rendering, game loop, camera)
│   ├── editor/         # Level editor tools
│   ├── stealth/        # Stealth mechanics (vision, detection, AI)
│   ├── ui/             # UI components
│   ├── utils/          # Utility functions
│   └── assets/         # Game assets
│       ├── sprites/    # Character and object sprites
│       ├── maps/       # Level maps
│       └── sounds/     # Audio files
└── tests/              # Unit tests

```

## Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Linux/macOS
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Launch the level editor:
```bash
python main.py --editor
```

Play a level:
```bash
python main.py --play path/to/level.json
```

## Technologies

- **pygame-ce**: Modern Pygame for 2D rendering
- **pytmx**: Tilemap support for Tiled editor files
- **numpy**: Efficient calculations for stealth mechanics
