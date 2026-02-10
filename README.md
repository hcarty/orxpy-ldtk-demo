# Platformer demo using orx, LDtk, and pocketpy

This is a demo project showing one possible way to combine the [orx game engine](https://orx-project.org/), the [LDtk level editor](https://ldtk.io/), and the [pocketpy Python interpreter](https://pocketpy.dev/) to make a heavily data driven character controller for a platformer.

![Screenshot of the project running](screenshot.png)

There is a web build available at <https://mulethief.com/games/orxpy-ldtk-demo/>

## What's in the project?

- [testpy.ldtk](data/map/testpy.ldtk) is the LDtk world that for this project.
- [pyldtk.py](data/python/pyldtk.py) is the main Python entrypoint for the game
- [pyldtk.ini](data/config/pyldtk.ini) contains the data driving the character controller, the map, the scene layout, and the orx engine
- [ldtk.py](data/python/ldtk.py) is a slightly modified version of the Python loader available from the [LDtk website](https://ldtk.io/api/#Python)
- [ldtkimport.py](data/python/ldtkimport.py) contains the code to create orx objects from the data imported using the `ldtk.py` module, including a `LdtkMap` class which is referenced in `pyldtk.py` to auto-load the LDtk world included in this demo. This module is a good place to start customizing if you want to change how LDtk levels, layers, tiles, and entities are imported into the orx engine.
- [player.py](data/python/player.py) contains the player movement and control logic for the playable platformer character in this demo. The `Player` class defined in this module reads all of the adjustable parameters in this demo live from the orx config system, allowing for easy real-time adjustments to the behavior and feel of the player's movement.
- [hud.py](data/python/hud.py) contains the code that controls the runtime config parameter adjustments that affect player movement.
