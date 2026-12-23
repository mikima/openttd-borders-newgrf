#!/usr/bin/env python3
"""Draw the sprites of the border NewGRF: one row per slope, one column per part.

Columns: the four arms from the tile centre to the NE, SE, SW and NW edge, then the
boundary stone. Rows follow the order of the game's ground sprites.
"""
import os

import numpy as np
from PIL import Image, ImageDraw
from nml.palette import raw_palette_data

HERE = os.path.dirname(os.path.abspath(__file__))

W, S, E, N = 1, 2, 4, 8          # raised corners, same bits as the game
STEEP = 16
SLOPES = list(range(15)) + [STEEP | 15 - S, STEEP | 15 - N, STEEP | 15 - E, STEEP | 15 - W]
SPR_W, SPR_H = 64, 64            # size of one sprite
OFS_X, OFS_Y = -31, -31          # position of its top left corner from the tile's north corner
SCALE = 4                        # oversampling
LINE = 1.35                      # half width of the line, in 1/16 of a tile

# Line colours as palette entries, picked by hand: the nearest colour would drift to pink and blue.
SHADES = (.7, .77, .85, .95, 1.1, 1.35, 1.55)    # brightness where the next entry starts
LINE_RED = (42, 180, 181, 181, 182, 183, 164, 165)       # from the darkest slope to the brightest
LINE_SEAM = (42, 42, 180, 180, 181, 182, 183, 164)       # the red where two tiles meet
LINE_WHITE = (8, 10, 11, 12, 13, 14, 15, 15)
STONE_BASE = 17

# Grain, so that the line looks painted on the ground: chance of a darker or lighter pixel.
DARKER, LIGHTER = .25, .10
STONE_GRAIN = .15

# Brightness of the ground under each arm (NE, SE, SW, NW) compared with flat land,
# measured on the grass tiles of OpenGFX 7.1. Slopes not listed are flat. The grass of steep
# slopes is as bright as that of simple ones, so theirs is exaggerated to tell them apart
# (measured: 1.2, .9, 1.5, .73).
LIGHT = {
    W: (1, 1, 1.49, 1.49),
    S: (1, .88, .88, 1),
    S | W: (1.42, 1.42, 1.42, 1.42),
    E: (.73, .73, 1, 1),
    E | W: (.73, .73, 1.5, 1.5),
    E | S: (.75, .75, .75, .75),
    E | S | W: (.9, 1, 1, .9),
    N: (1.22, 1, 1, 1.22),
    N | W: (1.26, 1.26, 1.26, 1.26),
    N | S: (1.22, .88, .88, 1.22),
    N | W | S: (1.5, 1.5, 1, 1),
    N | E: (.8, .8, .8, .8),
    N | E | W: (1, 1.22, 1.22, 1),
    N | E | S: (1, 1, .72, .72),
    STEEP | 15 - S: (1.4, 1.4, 1.4, 1.4),
    STEEP | 15 - N: (.75, .75, .75, .75),
    STEEP | 15 - E: (1.6, 1.6, 1.6, 1.6),
    STEEP | 15 - W: (.65, .65, .65, .65),
}

PALETTE = np.array(raw_palette_data[0]).reshape(256, 3)


def brightness(light: float) -> int:
    """Position in the colour lists for a given light."""
    return sum(light >= limit for limit in SHADES)


def corner_heights(slope: int) -> dict[int, int]:
    h = {c: int(bool(slope & c)) for c in (W, S, E, N)}
    if slope & STEEP:            # the corner opposite the low one is two levels up
        low = next(c for c in h if not h[c])
        h[{W: E, E: W, N: S, S: N}[low]] = 2
    return h


def height(slope: int, x: float, y: float) -> float:
    """Height of the ground in pixels at a point of the tile (0..16)."""
    x, y = min(max(x, 0), 16), min(max(y, 0), 16)
    h = corner_heights(slope)
    raised = [c for c in h if h[c]] or [N]
    odd = raised[0] if len(raised) != 3 or slope & STEEP else next(c for c in h if not h[c])
    if odd in (W, E):            # the two faces meet along the north-south diagonal
        side = h[W] if x >= y else h[E]
        near, far = max(x, y), min(x, y)
        return 8 * (h[N] + (side - h[N]) * near / 16 + (h[S] - side) * far / 16)
    if x + y <= 16:              # along the west-east diagonal
        return 8 * (h[N] + (h[W] - h[N]) * x / 16 + (h[E] - h[N]) * y / 16)
    return 8 * (h[S] + (h[E] - h[S]) * (16 - x) / 16 + (h[W] - h[S]) * (16 - y) / 16)


def screen(slope, x, y):
    """Tile coordinates (0..16, x to the SW and y to the SE) to oversampled sprite pixels."""
    return (((y - x) * 2 - OFS_X + 0.5) * SCALE, (x + y - height(slope, x, y) - OFS_Y) * SCALE)


def reduce(im: Image.Image) -> np.ndarray:
    a = np.array(im).reshape(SPR_H, SCALE, SPR_W, SCALE).swapaxes(1, 2).reshape(SPR_H, SPR_W, -1)
    out = np.zeros((SPR_H, SPR_W), np.uint8)
    for y, x in zip(*np.nonzero((a > 0).sum(axis=2) >= SCALE * SCALE * 0.4)):
        v = a[y, x]
        out[y, x] = np.bincount(v[v > 0]).argmax()
    return out


def arm(slope: int, edge: str) -> np.ndarray:
    im = Image.new("L", (SPR_W * SCALE, SPR_H * SCALE), 0)
    draw = ImageDraw.Draw(im)
    dx, dy = {"NE": (-1, 0), "SE": (0, 1), "SW": (1, 0), "NW": (0, -1)}[edge]

    def point(d, side):
        return screen(slope, 8 + dx * d + abs(dy) * side, 8 + dy * d + abs(dx) * side)

    # Dashes of a quarter of a tile: they continue seamlessly on the next tile.
    # Drawn in short steps, so that the line follows the ground across its width too.
    # They run a little past the edge, or pixels shared by two tiles would stay empty.
    for step in range(17):
        d = step / 2
        paint = 2 if 2 <= d < 6 else 1               # white or red
        draw.polygon([point(d, -LINE), point(d, LINE), point(d + .5, LINE), point(d + .5, -LINE)], fill=paint)
    # A blunt tip past the centre closes the outside of corners.
    draw.polygon([point(0, -LINE), point(-LINE, -LINE / 2), point(-LINE, LINE / 2), point(0, LINE)], fill=1)
    paint = reduce(im)

    # The seam: one pixel along the tile's edge, like the grid on the grass. Only the tile in
    # front marks it, because it is drawn later.
    if edge in ("NE", "NW"):
        for col in np.nonzero(paint.any(axis=0))[0]:
            along = abs(col + OFS_X + .5) / 2
            x, y = (0, along) if edge == "NE" else (along, 0)
            row = int(np.floor(along - height(slope, x, y))) - OFS_Y
            if paint[row, col]:
                paint[row, col] = 3

    light = LIGHT.get(slope, (1, 1, 1, 1))[("NE", "SE", "SW", "NW").index(edge)]
    level = brightness(light)
    rng = np.random.default_rng([slope, "NE SE SW NW".split().index(edge)])
    grain = rng.random(paint.shape)
    levels = np.clip(level - (grain < DARKER) + (grain > 1 - LIGHTER), 0, len(LINE_RED) - 1)
    out = np.choose(paint, [0, np.array(LINE_RED)[levels], np.array(LINE_WHITE)[levels], LINE_SEAM[level]])
    return out.astype(np.uint8)


def stone(slope: int) -> np.ndarray:
    out = np.zeros((SPR_H, SPR_W), np.uint8)
    x, y = 31, 16 - round(height(slope, 8, 8)) - OFS_Y      # foot of the stone
    # The mean, because it stands where the faces meet. It is upright, so in the shade it is
    # only one step darker than on flat land.
    level = max(brightness(np.mean(LIGHT.get(slope, 1))), brightness(1) - 1)
    rng = np.random.default_rng([slope, 4])
    art = (".rrrr.", "rrrrrr", "rrrrrr", "wrrrrw", "wwwwww", "wwwwww", "wwwwww", "wwwwww", "wwwwww", "dwwwwd", ".dddd.")
    for i, row in enumerate(art):
        for j, ch in enumerate(row):
            grain = rng.random() < STONE_GRAIN
            if ch == "r":        # same red as the line, darker on the right
                c = LINE_RED[max(level - (j > 3) - grain, 0)]
            elif ch == "w":      # a little lighter than the line, fading to the right
                c = LINE_WHITE[max(min(level + 1, 6) - (0, 0, 0, 1, 3, 4)[j] - grain, 0)]
            else:
                c = STONE_BASE if ch == "d" else 0
            out[y - len(art) + 2 + i, x - 2 + j] = c
    return out


def main():
    rows = [np.hstack([*(arm(s, e) for e in ("NE", "SE", "SW", "NW")), stone(s)]) for s in SLOPES]
    im = Image.fromarray(np.vstack(rows), "P")
    im.putpalette([int(v) for v in PALETTE.ravel()])
    os.makedirs(os.path.join(HERE, "gfx"), exist_ok=True)
    im.save(os.path.join(HERE, "gfx", "border.png"))


if __name__ == "__main__":
    main()
