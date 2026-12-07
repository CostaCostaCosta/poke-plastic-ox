#!/usr/bin/env python3
"""Magnet Train line: SAFFRON's STATIONMASTER, NEW MAUVILLE's cold generator
with RAIKOU and ZAPDOS, ZAPDOS flying to the GOLDENROD RADIO TOWER, the police
cordon, the RAIL PASS and the train that runs inside the cordon.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_magnet_train.py

Setup writes emulator RAM only (flags, vars, items, position); never ROM or
saves. Doors, the train exits and the switch are walked with the D-pad.
"""
import json
import re
import sys
from pathlib import Path

from pox_fixtures import game, at
from test_sudowoodo_v1 import K, talk, wait_for_battle, battle_mon, const, give_item, bag, settle
from test_tin_tower import visible
from walk_leg1 import navigate

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / 'plastic_ox/demo/shots'
STATION = 'SaffronCity_TrainStation_hns'
GOLD_STATION = 'GoldenrodCity_TrainStation_hns'
CITY = 'GoldenrodCity_hns'
PLANT = 'NewMauville_Inside'
RADIO4, RADIO5 = 'GoldenrodCity_RadioTower_4F_hns', 'GoldenrodCity_RadioTower_5F_hns'
KEY = const('ITEM_NEW_MAUVILLE_KEY', 'items.h')
PASS = const('ITEM_RAIL_PASS', 'items.h')
BELL = const('ITEM_CLEAR_BELL', 'items.h')


def var_id(name):
    return int(re.search(r'#define ' + name + r'\s+(0x[0-9A-Fa-f]+)',
                         (ROOT / 'include/constants/vars.h').read_text())[1], 16)


STATE = var_id('VAR_NEW_MAUVILLE_STATE')


def obj(map_name, match):
    """Object-event id (1-based list position) of the object whose local_id or script is match."""
    events = json.loads((ROOT / f'data/maps/{map_name}/map.json').read_text())['object_events']
    return next(i for i, o in enumerate(events, 1) if match in (o.get('local_id'), o['script']))


def shot(g, name):
    SHOTS.mkdir(parents=True, exist_ok=True)
    g.fb.to_pil().convert('RGB').save(SHOTS / f'magnet_train_{name}.png')


def text_of(r):
    return ' '.join(r['text']).replace('\n', ' ')


def wait_at(g, name, frames=900):
    for _ in range(frames // 10):
        g.frame(10)
        if g.state() and at(g, name) and settle(g, 1):
            g.frame(30)
            return True
    return False


def pos(g):
    s = g.state()
    return s['x'], s['y']


def setup(g, state=0, key=False, rail=False, beaten=False, caught=False, raikou=False):
    g.flag('FLAG_BADGE06_GET', True)
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.setvar(STATE, state)
    g.flag('FLAG_POX_BEAT_RAIKOU_SAGE', raikou)
    g.flag('FLAG_POX_BEAT_ZAPDOS_SAGE', beaten or caught)
    g.flag('FLAG_POX_CAUGHT_ZAPDOS', caught)
    if key and not bag(g, KEY):
        give_item(g, KEY)
    if rail and not bag(g, PASS):
        give_item(g, PASS)


def test_station_and_key():
    g = game()
    setup(g)
    g.warp('SaffronCity_hns', 17, 16)
    g.frame(120)
    navigate(g, (17, 15))
    g.walk('UP', expect_map=None, timeout=120)
    assert wait_at(g, STATION), g.describe()
    shot(g, 'station')
    navigate(g, (20, 23))
    r = talk(g, K.KEY_RIGHT)
    assert 'Obtained the New Mauville Key' in text_of(r) and bag(g, KEY) == 1, r
    r = talk(g, K.KEY_RIGHT)
    assert 'ear to the rail' in text_of(r), r
    navigate(g, (16, 21))
    r = talk(g, K.KEY_UP)
    assert 'No service' in text_of(r), r
    navigate(g, (16, 25))
    g.walk('DOWN', timeout=120)
    assert wait_at(g, 'SaffronCity_hns') and pos(g) == (17, 15), g.describe()
    print('ok  SAFFRON station door both ways; STATIONMASTER gives the NEW MAUVILLE KEY; no trains yet', flush=True)


def test_plant_cold_with_two_legends():
    g = game()
    setup(g, state=1, key=True)
    g.warp(PLANT, 33, 8)
    g.frame(120)
    assert g.var(STATE) == 2, g.var(STATE)
    ids = visible(g)
    want = {obj(PLANT, 'LOCALID_POX_RAIKOU'), obj(PLANT, 'LOCALID_POX_RAIKOU_SAGE'),
            obj(PLANT, 'LOCALID_POX_MAUVILLE_ZAPDOS')}
    assert want <= ids, (want, ids)
    assert g.metatile_at(32, 2)[0] == 0x2F0, hex(g.metatile_at(32, 2)[0])
    shot(g, 'plant_cold')
    navigate(g, (33, 7))
    g.walk('UP', target=(33, 6))
    r = talk(g, 0)
    assert g.var(STATE) == 2, g.var(STATE)
    print('ok  generator starts cold with RAIKOU, ZAPDOS and the sage; switch stuck before the sage', flush=True)
    navigate(g, (32, 6))
    r = talk(g, K.KEY_LEFT)
    assert 'region keeps its lights' in text_of(r), r
    assert r['battle'] and wait_for_battle(g), r
    print('ok  RAIKOU sage explains the legends power the region, then battles', flush=True)


def test_switch_wakes_generator():
    g = game()
    setup(g, state=2, key=True, raikou=True)
    g.warp(PLANT, 33, 8)
    g.frame(120)
    zapdos = obj(PLANT, 'LOCALID_POX_MAUVILLE_ZAPDOS')
    assert zapdos in visible(g)
    navigate(g, (33, 7))
    g.core.set_keys(K.KEY_UP)
    g.frame(20)
    g.core.clear_keys(K.KEY_UP)
    seen = []
    for _ in range(120):
        g.frame(20)
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if 'burst up' in t:
            shot(g, 'zapdos_gone')
        g.tap(K.KEY_A, hold=2, wait=10)
        if g.var(STATE) == 3 and settle(g, 1):
            break
    settle(g)
    text = ' '.join(seen).replace('\n', ' ')
    assert g.var(STATE) == 3, (g.var(STATE), text)
    assert 'roared to life' in text and 'burst up' in text, text
    assert zapdos not in visible(g), visible(g)
    assert g.metatile_at(32, 2)[0] == 0x2D8, hex(g.metatile_at(32, 2)[0])
    g.warp(PLANT, 33, 8)
    g.frame(120)
    assert zapdos not in visible(g) and g.metatile_at(32, 2)[0] == 0x2D8
    print('ok  after the sage the switch wakes the generator and ZAPDOS flies off; it stays on', flush=True)


def test_cordon():
    g = game()
    officers = [obj(CITY, f'LOCALID_POX_CORDON_{i}') for i in range(1, 5)]
    plaza = obj(CITY, 'PoxTrain_Street21')
    setup(g, state=2)
    g.warp(CITY, 30, 23)
    g.frame(120)
    assert not set(officers) & visible(g) and plaza in visible(g), visible(g)
    setup(g, state=3)
    g.warp(CITY, 30, 23)
    g.frame(120)
    ids = visible(g)
    assert set(officers) <= ids and plaza not in ids, ids
    navigate(g, (28, 23))
    shot(g, 'cordon')
    g.walk('LEFT', target=(26, 23), timeout=120)
    assert pos(g) == (28, 23), pos(g)
    r = talk(g, K.KEY_LEFT)
    assert 'sitting' in text_of(r), r
    navigate(g, (28, 24))
    r = talk(g, K.KEY_LEFT)
    assert 'SAFFRON' in text_of(r), r
    setup(g, state=3, beaten=True)
    g.warp(CITY, 30, 23)
    g.frame(120)
    assert not set(officers) & visible(g), visible(g)
    print('ok  ZAPDOS on the tower closes the plaza; beating its sage lifts the cordon for good', flush=True)


def test_pass_ride_and_tower():
    g = game()
    setup(g, state=3, key=True)
    g.warp(STATION, 20, 23)
    g.frame(120)
    r = talk(g, K.KEY_RIGHT)
    assert 'RAIL PASS' in text_of(r) and 'telephoned' in text_of(r) and bag(g, PASS) == 1, r
    navigate(g, (16, 21))
    r = talk(g, K.KEY_UP)
    assert 'police' in text_of(r), r
    assert wait_at(g, GOLD_STATION) and pos(g) == (16, 21), g.describe()
    print('ok  STATIONMASTER gives the RAIL PASS; the train runs SAFFRON -> GOLDENROD', flush=True)
    navigate(g, (16, 25))
    g.walk('DOWN', timeout=120)
    assert wait_at(g, CITY) and pos(g)[0] < 27, g.describe()
    shot(g, 'inside_cordon')
    navigate(g, (26, 23))
    r = talk(g, K.KEY_RIGHT)
    assert 'director' in text_of(r), r
    navigate(g, (16, 23))
    g.walk('UP', timeout=120)
    assert wait_at(g, 'GoldenrodCity_RadioTower_1F_hns'), g.describe()
    print('ok  GOLDENROD platform lets out inside the cordon; the RADIO TOWER door is reachable', flush=True)
    g.warp(RADIO4, 19, 6)
    g.frame(120)
    r = talk(g, K.KEY_UP)
    assert 'train' in text_of(r), r
    assert g.flag('FLAG_POX_RADIO_TOP_OPEN')
    g.frame(60)
    for key in (K.KEY_UP, K.KEY_RIGHT):  # onto the stair tile, then climb it
        g.tap(key, hold=12, wait=100)
    assert wait_at(g, RADIO5), g.describe()
    g.warp(RADIO5, 27, 9)
    g.frame(120)
    ids = visible(g)
    assert {obj(RADIO5, 'LOCALID_POX_ZAPDOS'), obj(RADIO5, 'LOCALID_POX_ZAPDOS_SAGE')} <= ids, ids
    shot(g, 'zapdos_tower')
    r = talk(g, K.KEY_UP)
    assert 'tallest' in text_of(r) and r['battle'] and wait_for_battle(g), r
    print('ok  4F guards open the stairs; ZAPDOS and its sage wait on 5F and the sage battles', flush=True)


def test_ride_back():
    g = game()
    setup(g, state=3, key=True, rail=True)
    g.warp(GOLD_STATION, 16, 22)
    g.frame(120)
    navigate(g, (16, 21))
    r = talk(g, K.KEY_UP)
    assert 'SAFFRON' in text_of(r), r
    assert wait_at(g, STATION) and pos(g) == (16, 21), g.describe()
    print('ok  the train runs GOLDENROD -> SAFFRON', flush=True)


def test_after():
    g = game()
    setup(g, state=3, key=True, rail=True, beaten=True)
    g.flag('FLAG_POX_RADIO_TOP_OPEN', True)
    g.warp(RADIO5, 29, 13)
    g.frame(120)
    ids = visible(g)
    assert obj(RADIO5, 'LOCALID_POX_ZAPDOS') in ids and obj(RADIO5, 'LOCALID_POX_ZAPDOS_SAGE') not in ids, ids
    r = talk(g, K.KEY_RIGHT)
    assert 'calmer' in text_of(r), r
    setup(g, state=3, caught=True)
    g.warp(RADIO5, 29, 13)
    g.frame(120)
    r = talk(g, K.KEY_RIGHT)
    assert 'footing' in text_of(r) and bag(g, BELL) == 1, r
    g.warp(STATION, 20, 23)
    g.frame(120)
    r = talk(g, K.KEY_RIGHT)
    assert 'on time' in text_of(r), r
    print('ok  a knocked-out ZAPDOS waits on 5F without the cordon; caught, the engineer gives the CLEAR BELL', flush=True)


def test_waterfall_key():
    """The UUBL prize: holding the WATERFALL KEY unlocks Waterfall without badge 8."""
    import struct
    from test_qol import opcode
    from test_sudowoodo_v1 import run_code
    g = game()
    g.flag('FLAG_BADGE08_GET', False)
    fall = 7                              # FIELD_MOVE_WATERFALL (include/constants/field_move.h)
    run_code(g, opcode(g, 'setmonmove') + bytes([0, 0]) + struct.pack('<H', const('MOVE_WATERFALL', 'moves.h')))

    def holder():
        g.write(g.syms['gSpecialVar_Result'], 0xFFFF, 2)
        run_code(g, opcode(g, 'checkfieldmove') + bytes([fall, 1]))
        return g.u16(g.syms['gSpecialVar_Result'])
    assert holder() == 6, 'Waterfall usable without badge 8 or key'
    give_item(g, const('ITEM_WATERFALL_KEY', 'items.h'))
    assert holder() == 0, holder()
    print('ok  WATERFALL KEY unlocks Waterfall outside battle without badge 8', flush=True)


if __name__ == '__main__':
    tests = [test_waterfall_key, test_station_and_key, test_plant_cold_with_two_legends, test_switch_wakes_generator,
             test_cordon, test_pass_ride_and_tower, test_ride_back, test_after]
    only = sys.argv[1:]
    for t in tests:
        if not only or t.__name__ in only:
            t()
    print('Magnet Train: PASS', flush=True)
