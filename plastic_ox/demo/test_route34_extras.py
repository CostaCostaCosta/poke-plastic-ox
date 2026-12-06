#!/usr/bin/env python3
"""Route 34 (Saffron's north road): house, day-care door, sisters, golden trees.

Proves in the real ROM:

  * the day-care door (33,31) is reached on foot from the Saffron gatehouse
    and entered with the D-pad;
  * the old locked house (23,50) is reached through the new fence gap at
    (24,54), its door leads into Route34_House_hns, the gardener talks, and the
    exit returns to Route 34 below the door;
  * the three talking POKé BALL objects are gone;
  * talking to either sister by the golden trees starts ONE double battle
    against both MAI (994) and SAYA (995), three Pokémon each;
  * once both are beaten, talking no longer starts a battle;
  * HEADBUTT on the golden trees (rows 77+) always gives HERACROSS; the
    generic trees up the road never do.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_route34_extras.py

Only emulator RAM is changed; player saves are never written.
"""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_region_walk as W  # noqa: E402
from test_story import StoryGame, ROOT  # noqa: E402
from test_gen2_trees import run_code, item_id, opcode, interact  # noqa: E402
from walklib import K  # noqa: E402

SPECIES_HERACROSS = 214
BATTLE_TYPE_DOUBLE = 1 << 0
BATTLE_TYPE_TWO_OPPONENTS = 1 << 15


def static_checks():
    r34 = json.loads((ROOT / 'data/maps/Route34_hns/map.json').read_text())
    assert not [o for o in r34['object_events'] if o['graphics_id'] == 'OBJ_EVENT_GFX_POKE_BALL'], 'talking balls remain'
    house = [i for i, w in enumerate(r34['warp_events']) if (w['x'], w['y']) == (23, 50)]
    assert house and r34['warp_events'][house[0]]['dest_map'] == 'MAP_ROUTE34_HOUSE_HNS'
    room = json.loads((ROOT / 'data/maps/Route34_House_hns/map.json').read_text())
    assert all(w['dest_map'] == 'MAP_ROUTE34_HNS' and int(w['dest_warp_id']) == house[0] for w in room['warp_events'])
    layout = (ROOT / 'src/data/region_map/region_map_layout.h').read_text()
    assert 'MAPSEC_ROUTE_5,' not in layout.split('sRegionMap_MapSectionLayout')[1].split('};')[0], 'fly map still shows ROUTE 5'
    print('ok  static: balls gone, house warp pair, fly map has no ROUTE 5', flush=True)


def here(g):
    s = g.state()
    return W.current(g), (s['x'], s['y'])


def walk_in(g, goal, key, dest):
    W.navigate(g, lambda x, y: (x, y) == goal)
    for _ in range(6):
        g.tap(key, hold=16, wait=40)
        if W.current(g) == dest:
            g.frame(120)
            return
    raise AssertionError(('door did not open', goal, dest, here(g)))


def walking():
    g = W.setup(('Route34_hns', 31, 66))
    g.test_water = False
    g.warp('Route34_hns', 31, 66)
    g.frame(60)
    walk_in(g, (33, 32), K.KEY_UP, 'Route117_PokemonDayCare')
    print('ok  walked from the Saffron gatehouse into the day-care:', here(g), flush=True)
    g.warp('Route34_hns', 31, 66)
    g.frame(60)
    walk_in(g, (23, 51), K.KEY_UP, 'Route34_House_hns')
    print('ok  walked through the fence gap into the house:', here(g), flush=True)
    W.navigate(g, lambda x, y: (x, y) == (4, 5))
    g.tap(K.KEY_UP, hold=2, wait=20)
    g.tap(K.KEY_A, hold=2, wait=90)
    talked = g.u16(g.syms['gSpecialVar_LastTalked'])
    assert talked == 1 and g.u8(g.syms['sGlobalScriptContextStatus']) != 2, ('gardener not talked to', talked)
    print(g.shot('route34_house_gardener'), flush=True)
    for _ in range(30):
        g.tap(K.KEY_B, hold=2, wait=10)
    W.navigate(g, lambda x, y: (x, y) == (4, 7))
    for _ in range(6):
        g.tap(K.KEY_DOWN, hold=16, wait=40)
        if W.current(g) == 'Route34_hns':
            break
    g.frame(120)
    assert here(g) == ('Route34_hns', (23, 51)), here(g)
    print('ok  gardener talks; exit returns to Route 34 at (23, 51)', flush=True)
    return g


def sisters(g):
    g.warp('Route34_hns', 24, 84)
    g.frame(60)
    g.tap(K.KEY_RIGHT, hold=2, wait=20)
    for _ in range(200):
        g.tap(K.KEY_A, hold=2, wait=10)
        if g.u32(g.syms['gBattleTypeFlags']):
            break
    flags = g.u32(g.syms['gBattleTypeFlags'])
    assert flags & BATTLE_TYPE_DOUBLE and flags & BATTLE_TYPE_TWO_OPPONENTS, hex(flags)
    p = g.syms['gTrainerBattleParameter']
    ids = {g.const('TRAINER_PLASTIC_OX_ROUTE34_MAI'), g.const('TRAINER_PLASTIC_OX_ROUTE34_SAYA')}
    size = g.sizes['gTrainerBattleParameter']
    a = g.u16(p + 2)
    b = next((g.u8(p + o) | g.u8(p + o + 1) << 8 for o in range(4, size - 1)
              if (g.u8(p + o) | g.u8(p + o + 1) << 8) in ids - {a}), None)
    g.frame(600)
    stride = g.sizes['gParties'] // 24
    enemy = g.syms['gParties'] + 6 * stride
    species = []
    for i in range(6, 24):
        mon = g.syms['gParties'] + i * stride
        if g.u8(mon + 19) & 7 == 2:
            species.append((i, g.box_species(mon)))
    print(g.shot('route34_sisters_double'), flush=True)
    assert {a, b} == ids, (a, b, ids)
    assert len(species) == 6, species
    print('ok  sisters: one double battle vs two trainers', hex(flags), 'params', a, b, ids, 'enemy', species, flush=True)


def sisters_beaten():
    g = W.setup(('Route34_hns', 24, 84))
    base = g.const('POX_KANTO_TRAINER_FLAGS_START') - g.const('POX_KANTO_TRAINER_ID_START')
    for t in ('TRAINER_PLASTIC_OX_ROUTE34_MAI', 'TRAINER_PLASTIC_OX_ROUTE34_SAYA'):
        g.flag(base + g.const(t), True)
    g.warp('Route34_hns', 24, 84)
    g.frame(60)
    g.tap(K.KEY_RIGHT, hold=2, wait=20)
    for _ in range(60):
        g.tap(K.KEY_A, hold=2, wait=10)
        assert not g.u32(g.syms['gBattleTypeFlags']), 'beaten sisters battled again'
    print('ok  beaten sisters only talk', flush=True)


def headbutt(name, stand, key, target):
    g = StoryGame()
    g.run('Pox_Squirtle')
    g.warp(name, *stand)
    g.tap(key, hold=2, wait=20)
    assert g.behavior_at(*target)[0] == 240, ('not a headbutt tree', target)
    run_code(g, opcode(g, 'additem') + struct.pack('<HH', item_id('HEADBUTT_KEY'), 1))
    g.write(g.syms['sWildEncountersDisabled'], 0)
    g.tap(K.KEY_A, hold=2, wait=60)
    for _ in range(200):
        g.tap(K.KEY_A, hold=2, wait=10)
        if g.u32(g.syms['gBattleTypeFlags']):
            break
    else:
        raise AssertionError(('headbutt gave no battle', target))
    g.frame(180)
    stride = g.sizes['gParties'] // 24
    return g.box_species(g.syms['gParties'] + 6 * stride)


def trees():
    for stand, key, target in [((24, 86), K.KEY_DOWN, (24, 87)), ((28, 84), K.KEY_DOWN, (28, 85)),
                               ((20, 80), K.KEY_DOWN, (20, 81)), ((25, 86), K.KEY_DOWN, (25, 87))]:
        sp = headbutt('Route34_hns', stand, key, target)
        assert sp == SPECIES_HERACROSS, ('golden tree gave', sp, target)
        print('ok  golden tree', target, '-> HERACROSS', flush=True)
    for i in range(4):
        sp = headbutt('Route34_hns', (26, 27), K.KEY_UP, (26, 26))
        assert sp != SPECIES_HERACROSS, 'generic tree gave HERACROSS'
        print('ok  generic tree (26, 26) ->', sp, flush=True)


if __name__ == '__main__':
    static_checks()
    g = walking()
    sisters(g)
    sisters_beaten()
    trees()
    print('PASS route 34 extras', flush=True)
