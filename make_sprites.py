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
LINE = 1.1                       # half width of the line, in 1/16 of a tile
RED, WHITE, GREY, DARK = (200, 28, 28), (244, 244, 244), (168, 168, 168), (72, 72, 72)

PALETTE = np.array(raw_palette_data[0]).reshape(256, 3)


def colour(rgb) -> int:
    """Nearest palette entry, leaving out transparency, company colours and animated entries."""
    d = ((PALETTE - rgb) ** 2).sum(axis=1).astype(float)
    d[[0, *range(1, 10), *range(0xC6, 0xCE), *range(0xD7, 256)]] = np.inf
    return int(d.argmin())


def corner_heights(slope: int) -> dict[int, int]:
    h = {c: int(bool(slope & c)) for c in (W, S, E, N)}
    if slope & STEEP:            # the corner opposite the low one is two levels up
        low = next(c for c in h if not h[c])
        h[{W: E, E: W, N: S, S: N}[low]] = 2
    return h


def surface(slope: int):
    """Height in pixels of the centre and of the middle of each edge."""
    h = corner_heights(slope)
    raised = sum(v > 0 for v in h.values())
    if slope & STEEP or raised == 3:
        centre = 8
    elif slope in (W | S, S | E, E | N, N | W):
        centre = 4
    else:                        # flat, one corner, or two opposite corners
        centre = 0
    edges = {"NE": 4 * (h[N] + h[E]), "SE": 4 * (h[S] + h[E]), "SW": 4 * (h[S] + h[W]), "NW": 4 * (h[N] + h[W])}
    return centre, edges


def screen(x, y, z):
    """Tile coordinates (0..16, x to the SW and y to the SE) to oversampled sprite pixels."""
    return (((y - x) * 2 - OFS_X + 0.5) * SCALE, (x + y - z - OFS_Y) * SCALE)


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
    centre, edges = surface(slope)
    dx, dy = {"NE": (-1, 0), "SE": (0, 1), "SW": (1, 0), "NW": (0, -1)}[edge]
    # Dashes of a quarter of a tile: they continue seamlessly on the next tile.
    for a, b, rgb in ((0, 2, RED), (2, 6, WHITE), (6, 8, RED)):
        pts = []
        for d, side in ((a, -LINE), (a, LINE), (b, LINE), (b, -LINE)):
            z = centre + (edges[edge] - centre) * d / 8
            pts.append(screen(8 + dx * d + abs(dy) * side, 8 + dy * d + abs(dx) * side, z))
        draw.polygon(pts, fill=colour(rgb))
    return reduce(im)


def stone(slope: int) -> np.ndarray:
    out = np.zeros((SPR_H, SPR_W), np.uint8)
    x, y = 31, 16 - surface(slope)[0] - OFS_Y      # foot of the stone
    c = {".": 0, "r": colour(RED), "w": colour(WHITE), "g": colour(GREY), "d": colour(DARK)}
    art = (".rrrr.", "rrrrrr", "rrrrrr", "wwwwgg", "wwwwgg", "wwwwgg", "wwwwgg", "wwwwgg", "wwwwgg", "dwwwgd", ".dddd.")
    for i, row in enumerate(art):
        for j, ch in enumerate(row):
            out[y - len(art) + 2 + i, x - 2 + j] = c[ch]
    return out


def main():
    rows = [np.hstack([*(arm(s, e) for e in ("NE", "SE", "SW", "NW")), stone(s)]) for s in SLOPES]
    im = Image.fromarray(np.vstack(rows), "P")
    im.putpalette([int(v) for v in PALETTE.ravel()])
    os.makedirs(os.path.join(HERE, "gfx"), exist_ok=True)
    im.save(os.path.join(HERE, "gfx", "border.png"))


if __name__ == "__main__":
    main()
