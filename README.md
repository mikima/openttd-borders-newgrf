# Borders – NewGRF for OpenTTD

![A border across the hills, with a junction and a few boundary stones](screenshot.png)

1×1 objects for marking borders on the map: a red and white line with small boundary
stones that looks painted on the ground. Prototype, tested with OpenTTD 16.0.

- Follows the terrain on any slope, without changing it.
- Joins up with neighbouring border tiles by itself.
- Takes light and shade from the slope, like the grass.

## Usage

1. Download `confini.grf` from the [latest release](https://github.com/mikima/openttd-borders-newgrf/releases/latest),
   copy it to `~/Documents/OpenTTD/newgrf/` (macOS) and restart the game.
2. Activate "Borders (prototype)" in **NewGRF settings** before creating or loading the map.
3. Place it from the object window, class "Borders".

Anyone who plays the scenario needs the same NewGRF.

The names in the game are in English and Italian, depending on the game's language.

## Border types

| Object | Stone |
|---|---|
| Border (stones at corners) | at corners and junctions |
| Border with stone | always |
| Border without stone | never |

The three types join up with each other, so you can mix them along the same line.
A tile on its own always shows the stone, otherwise it would be invisible.

A diagonal border is made of steps, so nearly every tile is a corner. There the type
without stone works best, with a "with stone" tile here and there, as in the picture.

## "Can be removed during the game" parameter

| | Off (default) | On |
|---|---|---|
| Demolish the border | no | yes |
| Build roads and rails over it | no | yes, the line breaks there |
| Change the terrain under it | no | yes |
| Build bridges over it | yes | yes |

This applies to borders without an owner, that is, those placed in the scenario editor or
by a script. A company can still demolish the ones it builds itself during the game.
In the scenario editor they can always be removed.

When off, a border is a barrier: leave gaps where roads and railways need to pass.

## Limitations

- It only joins up along the sides of the tiles, not diagonally.
- On snow the white blends into the ground, and mostly the red dashes stand out.
- It cannot be placed on water.

## Building

You need Python 3.10 or later with numpy. To install NML (the compiler) and Pillow, and build:

```bash
pip install -r requirements.txt numpy
python3 make_sprites.py
nmlc --grf confini.grf confini.nml
```

`make_sprites.py` draws `gfx/border.png`, `confini.nml` describes the objects, and `lang/`
holds the English and Italian texts.

## License

[GNU General Public License, version 2](LICENSE), the same as OpenTTD.
