# Maze: Shadow Runner

A top-down maze game in Python, made with Processing for my Intro to Computer Science course. I built it with my project partner, Jackson Wang. You explore three dark mazes with a torch, find levers to open doors, and try to escape as fast as you can.

![Exploring level 2 with the flashlight on](screenshots/gameplay.png)

## Features

- Three levels, with mazes I designed myself
- Doors that open once you find all of their levers
- A torch that lights the area around you, plus a flashlight you aim with the mouse
- A timer that records your total time

## Controls

| Key | Action |
|---|---|
| W A S D | Move |
| Space (hold) + mouse | Turn on and aim the flashlight |
| P | Pull a lever while standing on it |
| Click | Go through the menus |

## How to run it

1. Install [Processing](https://processing.org/download) and add **Python Mode** from its mode menu.
2. Install the **Sound** library from Processing's library manager.
3. Open `maze_game/maze_game.pyde` and press Run.

The folder must stay named `maze_game`, because Processing needs it to match the file name. The window is 1100 x 1100 pixels. If that's too tall for your screen, change `BLOCK_SIZE` at the top of the code from 100 to 80.

## How it works

Each maze is a grid of 0s (paths) and 1s (walls). The code is split into classes for the levels, doors, levers, player, torch and overall game.

## Credits

Made together with Jackson Wang.

The original class version used Minecraft-style graphics. For this public version, the graphics were replaced with new ones generated with an AI assistant (Claude). The sound effects are from a free online source recommended in class. The font is [Pixelify Sans](https://github.com/eifetx/Pixelify-Sans), used under the SIL Open Font License.
