#!/usr/bin/env python3
"""Lavender's south-road SNORLAX and the Route 45 shepherd's POKe FLUTE, in mGBA.

* static: Route 103 has no Cinnabar crossing left, Lavender's south road is
  SNORLAX plus two invisible flanks under one hide flag, and the busker and
  SNORLAX lines are unique;
* the SAFFRON busker only points at the shepherd's pipe, never gives the flute;
* the Route 45 shepherd gives the POKe FLUTE before the LEAGUE, once;
* a Champion without the flute finds SNORLAX asleep and the road shut;
* back in LAVENDER the flute wakes SNORLAX, a wild battle starts, the player
  runs, SNORLAX is gone (flag set) and the road runs onto the pier.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pox_fixtures  # noqa: E402
from pox_fixtures import ROOT, at, game, shot  # noqa: E402
from test_frontier import champion, drive, idle  # noqa: E402
from test_sudowoodo_v1 import bag, const, fight, in_battle, return_to_field, settle, wait_for_battle  # noqa: E402
from test_ferry import little_cup_party, said, talk, walk_to  # noqa: E402
from walklib import K  # noqa: E402

pox_fixtures.SHOTS = ROOT / 'plastic_ox/demo/shots/lavender_snorlax'
pox_fixtures.SHOTS.mkdir(parents=True, exist_ok=True)
TOWN, CITY, PIER, ROUTE = 'LavenderTown_hns', 'SaffronCity_hns', 'PlasticOx_Harbor', 'Route45_hns'
FLUTE = const('ITEM_POKE_FLUTE', 'items.h')
BUSKER = (15, 16)
SHEPHERD = (28, 45)


def blocked(g):
    """Try to walk south past y 26 in each lane; the walker ignores invisible objects, so walk for real."""
    for x in (13, 14, 15):
        g.warp(TOWN, x, 25)
        settle(g)
        for _ in range(4):
            g.tap(K.KEY_DOWN, hold=17, wait=4)
        if g.state()['y'] > 25:
            return False
    return True


def static_checks():
    load = lambda name: json.loads((ROOT / f'data/maps/{name}/map.json').read_text())
    r103 = load('Route103')
    scripts = [e.get('script') or '' for f in ('object_events', 'coord_events', 'bg_events') for e in r103[f]]
    assert not any('cinnabar' in s.lower() for s in scripts), 'Route 103 still has a Cinnabar crossing or sign'
    assert 'route103_cinnabar' not in (ROOT / 'data/scripts/plastic_ox_region.inc').read_text()
    town = load(TOWN)
    road = [o for o in town['object_events'] if o['script'] == 'PoxFerry_Snorlax']
    assert sorted((o['x'], o['y']) for o in road) == [(13, 26), (14, 26), (15, 26)], road
    assert all(o['flag'] == 'FLAG_POX_HIDE_LAVENDER_SNORLAX' for o in road)
    assert not [o for o in town['object_events'] if 'Clerk' in o['script'] or 'Kid' in o['script']]
    strings = []
    for inc in ('plastic_ox_ferry.inc', 'plastic_ox_saffron.inc', 'plastic_ox_lavender.inc'):
        strings += re.findall(r'^\w+::\n\t\.string "(.*)\$"', (ROOT / 'data/scripts' / inc).read_text(), re.M)
    assert len(strings) == len(set(strings)), 'two lines share their text'
    print('ok  static: no Route 103 -> Cinnabar crossing; SNORLAX + flanks on (13..15,26); unique lines', flush=True)


def before_league():
    g = game()
    g.flag('FLAG_POX_STORY_STARTER', True)
    g.warp(CITY, BUSKER[0], BUSKER[1] + 1)
    settle(g)
    texts = talk(g, K.KEY_UP)
    assert said(texts, 'station platform') and said(texts, "shepherd's pipe") and bag(g, FLUTE) == 0, texts
    print('ok  the SAFFRON busker points at the shepherd, no flute', flush=True)
    g.warp(ROUTE, SHEPHERD[0], SHEPHERD[1] + 1)
    settle(g)
    texts = talk(g, K.KEY_UP)
    assert said(texts, 'smelling of cave') and said(texts, 'FLUTE'), texts
    assert bag(g, FLUTE) == 1 and g.flag('FLAG_POX_GOT_POKE_FLUTE'), texts
    assert not g.flag('FLAG_SYS_GAME_CLEAR')
    texts = talk(g, K.KEY_UP)
    assert said(texts, 'whistle') and bag(g, FLUTE) == 1, texts
    shot(g, 'snorlax_shepherd')
    print('ok  before the LEAGUE: the Route 45 shepherd hands over the POKe FLUTE, once', flush=True)


def journey():
    g = champion()
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    little_cup_party(g)

    assert blocked(g), ('south road open with SNORLAX asleep', g.describe())
    g.warp(TOWN, 14, 25)
    settle(g)
    texts = talk(g, K.KEY_DOWN)
    assert said(texts, 'asleep across the road') and not in_battle(g), texts
    shot(g, 'snorlax_asleep')
    print('ok  no flute: SNORLAX sleeps across the south road', flush=True)

    g.warp(ROUTE, SHEPHERD[0], SHEPHERD[1] + 1)
    settle(g)
    texts = talk(g, K.KEY_UP)
    assert bag(g, FLUTE) == 1 and g.flag('FLAG_POX_GOT_POKE_FLUTE'), texts
    print('ok  the shepherd hands over the POKe FLUTE', flush=True)

    g.warp(TOWN, 14, 25)
    settle(g)
    g.clear_text()
    g.tap(K.KEY_DOWN, hold=2, wait=10)
    # 400 A-taps is ~27 s: the flute fanfare plus three boxes. A `waitse` after the
    # flute (its song plays on SE2) once held the script for ~50 s.
    assert wait_for_battle(g, timeout=400), ('no battle soon after the flute', g.describe())
    shot(g, 'snorlax_battle')
    fight(g, 'run')
    return_to_field(g)
    texts = drive(g, idle, taps=300)
    assert g.flag('FLAG_POX_HIDE_LAVENDER_SNORLAX'), texts
    assert said(texts, 'road south is clear'), texts
    print('ok  the flute wakes SNORLAX, the battle runs, SNORLAX leaves', flush=True)

    g.write(g.syms['gBattleTypeFlags'], 0, 4)   # the engine leaves the last battle's type flags set
    walk_to(g, 14, 30)
    for _ in range(12):
        g.tap(K.KEY_DOWN, hold=17, wait=4)
        if at(g, PIER):
            break
    assert at(g, PIER), g.describe()
    shot(g, 'snorlax_pier')
    assert not blocked(g), 'SNORLAX came back'
    print('ok  the south road runs onto the pier and stays open on reload', flush=True)


if __name__ == '__main__':
    static_checks()
    before_league()
    journey()
    print('PASS: Lavender SNORLAX and the POKe FLUTE', flush=True)
