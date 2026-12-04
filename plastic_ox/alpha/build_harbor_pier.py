#!/usr/bin/env python3
"""Build the PlasticOx_Harbor layout (Lavender's postgame ferry pier).

Lavender Town's south road runs off the bottom of its map. This layout hangs
below it on an ordinary map connection: the canyon road continues for five
rows, the cliff ends in a rock-rimmed shore, and a wooden pier runs out to a
landing where the ferry is moored. It uses only Kanto_General_Hns primary
metatiles, so it shares Lavender's tilesets and the seam is drawn natively.

    python3 plastic_ox/alpha/build_harbor_pier.py           # write the layout
    python3 plastic_ox/alpha/build_harbor_pier.py --check   # verify it is current

Events, scripts and the connection itself come from plastic_ox/alpha/ferry.py.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'data/layouts/LavenderTown_hns/map.bin'   # 38 x 31
OUT = ROOT / 'data/layouts/PlasticOx_Harbor'
WIDTH, HEIGHT = 38, 26
SOURCE_WIDTH, SOURCE_ROW = 38, 30

# Kanto_General_Hns primary metatiles.
ROCK = 0x071
WATER = 0x12B
RIM_CORNER, RIM_TOP, RIM_LEFT = 0x120, 0x123, 0x129
PIER_TL, PIER_T, PIER_TR = 0x1BD, 0x1BE, 0x1BF
PIER_L, PIER_M, PIER_R = 0x1C5, 0x1C6, 0x1C7
PIER_BL, PIER_B, PIER_BR = 0x1CD, 0x1CE, 0x1CF
ROCK_A = ((0x110, 0x111), (0x118, 0x119))   # 2x2 sea rocks
ROCK_B = ((0x1CB, 0x1CC), (0x1D3, 0x1D4))

SOLID, ELEV_WATER, ELEV_LAND = 1 << 10, 1 << 12, 3 << 12

CANYON_ROWS = 5            # rows 0..4 repeat Lavender's last row
SHORE_X = 6                # the cove's west rim
STEM = (13, 14, 15)        # pier columns, in line with Lavender's road
STEM_ROWS = range(5, 10)
LANDING = range(12, 17)    # the wider landing at the pier's end
LANDING_ROWS = range(10, 13)
# Surf and fishing stay inside this box; sea rocks mark its edge.
SURF_X, SURF_Y = range(7, 26), range(6, 19)
# The ferry (object at 15,14) is moored here; nobody surfs through its hull.
BERTH_X, BERTH_Y = range(11, 20), range(13, 16)


def build():
    source = struct.unpack(f'<{SOURCE_WIDTH * 31}H', SOURCE.read_bytes())
    canyon = source[SOURCE_ROW * SOURCE_WIDTH:(SOURCE_ROW + 1) * SOURCE_WIDTH]
    grid = [[SOLID | ELEV_LAND | ROCK] * WIDTH for _ in range(HEIGHT)]
    for y in range(CANYON_ROWS):
        grid[y] = list(canyon)
    for y in range(CANYON_ROWS, HEIGHT):
        for x in range(SHORE_X, WIDTH):
            open_water = x in SURF_X and y in SURF_Y and not (x in BERTH_X and y in BERTH_Y)
            tile = WATER
            if y == CANYON_ROWS:
                tile = RIM_CORNER if x == SHORE_X else RIM_TOP
            elif x == SHORE_X:
                tile = RIM_LEFT
            rim = tile != WATER
            grid[y][x] = ELEV_WATER | tile | (0 if open_water and not rim else SOLID)

    def rock(x, y, kind):
        for dy in range(2):
            for dx in range(2):
                if 0 <= x + dx < WIDTH and 0 <= y + dy < HEIGHT:
                    grid[y + dy][x + dx] = SOLID | ELEV_WATER | kind[dy][dx]

    # South edge of the surf box, zigzagging like the donor port's breakwater.
    for i, x in enumerate(range(7, 27, 2)):
        rock(x, 19 + i % 2, ROCK_B if i % 2 == 0 else ROCK_A)
    # East edge.
    for i, y in enumerate(range(6, 19, 2)):
        rock(26 + i % 2, y, ROCK_A if i % 2 == 0 else ROCK_B)

    walk = ELEV_LAND
    for y in STEM_ROWS:
        for x, tile in zip(STEM, (PIER_L, PIER_M, PIER_R)):
            grid[y][x] = walk | tile
    for y in LANDING_ROWS:
        for x in LANDING:
            if y == LANDING_ROWS[0] and x not in STEM:
                tile = PIER_TL if x == LANDING[0] else PIER_TR if x == LANDING[-1] else PIER_T
            else:
                tile = PIER_L if x == LANDING[0] else PIER_R if x == LANDING[-1] else PIER_M
            grid[y][x] = walk | tile
    y = LANDING_ROWS[-1] + 1
    for x in LANDING:
        tile = PIER_BL if x == LANDING[0] else PIER_BR if x == LANDING[-1] else PIER_B
        grid[y][x] = SOLID | ELEV_WATER | tile

    blocks = [b for row in grid for b in row]
    return struct.pack(f'<{len(blocks)}H', *blocks), struct.pack('<4H', *[ROCK] * 4)


def main():
    blocks, border = build()
    files = {OUT / 'map.bin': blocks, OUT / 'border.bin': border}
    if '--check' in sys.argv:
        stale = [str(p.relative_to(ROOT)) for p, data in files.items() if not p.exists() or p.read_bytes() != data]
        if stale:
            sys.exit('harbor pier layout needs rebuilding: ' + ', '.join(stale))
        print('harbor pier layout current')
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for path, data in files.items():
        path.write_bytes(data)
    print(f'wrote {OUT.relative_to(ROOT)} ({WIDTH}x{HEIGHT})')


if __name__ == '__main__':
    main()
