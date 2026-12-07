# christmas tree

a small fun project. an animated christmas tree in python, inspired by a reel i saw. built with pygame.

snow falls on a dark night, then the tree grows from the ground. a red ribbon, a star, ornaments and gifts show up one by one. everything is drawn with tiny text characters and the tree slowly rotates.

## run it

needs python and pygame.

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # windows powershell
pip install pygame
python christmas_tree.py
```

## controls

- `R`: replay
- `SPACE`: pause rotation
- `ESC`: quit

## notes

- made just for fun, not a polished project.
- if it lags, lower `FONT_SIZE` or the point counts in the code.
