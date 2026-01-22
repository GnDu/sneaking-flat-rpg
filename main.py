"""
Sneaky RPG Maker - Stealth-focused top-down 2D RPG game maker
Main entry point for the application
"""
import sys
import argparse
from src.engine.game import Game


def main():
    parser = argparse.ArgumentParser(description='Sneaky RPG Maker - Stealth-focused 2D RPG Maker')
    parser.add_argument('--editor', action='store_true', help='Launch the level editor')
    parser.add_argument('--play', type=str, help='Play a specific level file')

    args = parser.parse_args()

    if args.editor:
        print("Launching editor...")
        # TODO: Launch editor
    elif args.play:
        print(f"Playing level: {args.play}")
        # TODO: Launch game with level
    else:
        # Launch the game
        game = Game()
        game.run()


if __name__ == '__main__':
    main()
