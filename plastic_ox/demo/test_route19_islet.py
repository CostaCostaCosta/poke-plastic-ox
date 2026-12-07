#!/usr/bin/env python3
"""Route 19's islet grass: surf there from Mossdeep before the Mind Badge and
the Space Center, and meet only MILTANK or TAUROS in it.

Grass: data/layouts/Route19_hns/map.bin (x 10..15, y 52..56, ringed by
beach). Table:
south_isles.py SEA_LAND.

Run:  plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_route19_islet.py
"""
import re

import test_mossdeep_north_road as N
import test_region_walk as W

GRASS = {(12, 52), (13, 52), (10, 53), (11, 53), (12, 53), (13, 53), (14, 53),
         (10, 54), (11, 54), (12, 54), (13, 54), (14, 54), (15, 54),
         (11, 55), (12, 55), (13, 55), (14, 55), (15, 55), (12, 56), (13, 56)}


def species_ids(*names):
    text = (W.ROOT / 'include/constants/species.h').read_text()
    return {int(re.search(rf'\bSPECIES_{n}\s*=\s*(\d+)', text)[1]): n for n in names}


def main():
    wanted = species_ids('MILTANK', 'TAUROS')
    g = W.setup(('MossdeepCity', 28, 17))
    g.test_water = True
    for flag in ('FLAG_BADGE07_GET', 'FLAG_POX_STORY_SPACE_CENTER'):
        g.flag(flag, False)
    g.warp('MossdeepCity', 28, 17)
    g.frame(120)
    N.seam(g, 'N', 'Route19_Frlg')
    W.navigate(g, lambda x, y: (x, y) in GRASS)
    print('PASS reached islet grass', N.at(g), flush=True)
    N.shot(g, 'islet_grass')
    g.write(g.syms['sWildEncountersDisabled'], 0)
    for _ in range(1):
        for _ in range(400):
            s = g.state()
            key = W.KEYS['N' if (s['x'], s['y'] - 1) in GRASS else 'S']
            g.tap(key, hold=16, wait=8)
            if g.u32(g.syms['gBattleTypeFlags']):
                break
        else:
            raise AssertionError('no wild encounter in the islet grass')
        g.frame(400)
        # struct BattlePokemon starts with u16 species; slot 1 is the wild mon.
        species = g.u16(g.syms['gBattleMons'] + battlemon_size())
        assert species in wanted, ('unexpected species in islet grass', species)
        print('PASS wild', wanted[species], flush=True)
        N.shot(g, 'islet_battle')
    print('PASS Route 19 islet grass')


def battlemon_size():
    """sizeof(struct BattlePokemon): gBattleMons (MAX_BATTLERS_COUNT = 4) spans
    up to the next symbol in the linker map."""
    rows = re.findall(r'^\s+0x([0-9a-f]{8,16})\s+(\w+)\s*$', (W.ROOT / 'pokeemerald.map').read_text(), re.M)
    addrs = sorted({int(a, 16) for a, _ in rows})
    base = next(int(a, 16) for a, n in rows if n == 'gBattleMons')
    return (addrs[addrs.index(base) + 1] - base) // 4

if __name__ == '__main__':
    main()
