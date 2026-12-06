#!/usr/bin/env python3
"""Postgame Kyogre questline (The Awakening of the Sea), played in mGBA.

Static part: the FIVE ISLAND donors are in the Emerald build (region, layouts,
tilesets, map scripts), the cut maps are unreachable, the island is one land
component around the harbor without Surf, every line is unique and fits.

Emulator part, one Champion's save, D-pad and A/B only between setup warps:

* before the Hall of Fame the Director has nothing to say about storms, the
  BLUE ORB is not in SEAFOAM and the CAPTAIN does not list FIVE ISLAND even
  with the orb and the authorisation forced;
* after it: storm briefing (FLAG_POX_PG_KYOGRE_QUEST), the orb appears on
  SEAFOAM B4F's ledge and is walked to from the 1F west entrance (ladder,
  boulder hole, two ladders), picked up once, and the Director authorises
  FIVE ISLAND; a save that already holds an orb is briefed and authorised in
  one conversation; the RED ORB is authorised on its own, in either order;
* the CAPTAIN lists FIVE ISLAND only with flag + orb, sails there, and the
  island sailor sails back;
* without the SURF KEY the town, its Center and the harbor are all there is,
  and the sailor still sails home; with it the sea road is surfed harbor ->
  WATER LABYRINTH -> RESORT GORGEOUS -> LOST CAVE entrance -> Marine Cave ->
  chamber, in heavy rain outdoors;
* in the chamber nothing rises without the orb; with it KYOGRE is exactly
  Lv. 100, an ordinary (non-Primal) legendary battle; running and winning set
  GONE and hide it, PoxPostgame_Respawn brings it back at Lv. 100, catching
  sets CAUGHT for good, stops the rain, and nothing comes back afterwards;
* the way back is surfed to the harbor and sailed home; a native
  save/reset/Continue keeps it all.

Not covered: a blackout against KYOGRE (the shared macro leaves both flags
unset), and the walk out of SEAFOAM after taking the orb (FireRed's own way
out, by Surf from the ledge).
"""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / 'plastic_ox/alpha'))

import postgame_kyogre as K_  # noqa: E402

P = K_.P
PIER, PIER_XY = 'PlasticOx_Harbor', (14, 10)
INSTITUTE = 'Route119_WeatherInstitute_1F'
SEAFOAM = ['SeafoamIslands_%s_Frlg' % f for f in ('1F', 'B1F', 'B2F', 'B3F', 'B4F')]
QUEST, GOT, AUTH, RED_AUTH = ('FLAG_POX_PG_KYOGRE_QUEST', 'FLAG_POX_PG_GOT_BLUE_ORB',
                              'FLAG_POX_PG_FIVE_ISLAND_AUTH', 'FLAG_POX_PG_ONE_ISLAND_AUTH')
CAUGHT, GONE = 'FLAG_POX_PG_CAUGHT_KYOGRE', 'FLAG_POX_PG_GONE_KYOGRE'
WEATHER_SUNNY, WEATHER_DOWNPOUR = 2, 13
B_OUTCOME_WON, B_OUTCOME_RAN, B_OUTCOME_CAUGHT = 1, 4, 7


def load(name):
    return json.loads((ROOT / f'data/maps/{name}/map.json').read_text())


# ------------------------------------------------------------------ static
def static_checks():
    layouts = {l['id']: l for l in json.loads((ROOT / 'data/layouts/layouts.json').read_text())['layouts'] if 'id' in l}
    missing = [i for i in K_.LAYOUTS if 'emerald' not in layouts[i].get('include_in_versions', [])]
    assert not missing, ('FIVE ISLAND layouts are not in the Emerald build; run '
                         'python3 plastic_ox/alpha/postgame_kyogre.py --enable-layouts', missing)
    for name in K_.BUILT:
        assert load(name)['region'] == 'REGION_HOENN', name
    for path in ('headers.h', 'metatiles.h', 'graphics.h'):
        body = (ROOT / 'src/data/tilesets' / path).read_text()
        block = body[body.index(K_.TILESET_BLOCK):]
        block = block[:block.index('#endif')]
        for tileset in K_.TILESETS:
            assert '_%s' % tileset in block, (path, tileset)
    inc = (ROOT / K_.INC).read_text()
    for name in K_.BUILT:
        assert f'{name}_MapScripts::' in inc, name
    print('ok  static: nine FIVE ISLAND maps are in the Emerald build (region, layouts, tilesets, map scripts)', flush=True)

    # Nothing built leads to a map that was cut, and nothing donor is left on the built ones.
    ids = {load(n)['id']: n for n in list(K_.BUILT) + [K_.POOL, K_.CHAMBER]}
    union = '\n'.join((ROOT / f'data/maps/{n}/map.json').read_text() for n in ids.values())
    for name in ids.values():
        data = load(name)
        for dest in [w['dest_map'] for w in data['warp_events']] + [c['map'] for c in data.get('connections') or []]:
            assert dest in ids or dest in ('MAP_UNION_ROOM_FRLG', 'MAP_TRADE_CENTER_FRLG'), (name, dest)
        assert not any(o['trainer_type'] != 'TRAINER_TYPE_NONE' for o in data['object_events']), name
    for word in ('Selphy', 'SELPHY', 'Rocket', 'EggGentleman', 'FLAG_HIDE_RESORT', 'FLAG_HIDE_FIVE',
                 'FLAG_HIDE_MARINE', 'FLAG_HIDE_POSTGAME', 'FLAG_HIDDEN_ITEM', 'FLAG_DEFEATED_KYOGRE'):
        assert word not in union, word
    assert load('FiveIsland_Meadow_Frlg')['region'] == 'REGION_KANTO'
    assert load(K_.LOST)['warp_events'][1]['dest_map'] == 'MAP_MARINE_CAVE_ENTRANCE'
    assert load(K_.POOL)['warp_events'][1] == dict(x=K_.POOL_DOOR[0], y=K_.POOL_DOOR[1], elevation=3,
                                                   dest_map='MAP_FIVE_ISLAND_LOST_CAVE_ENTRANCE', dest_warp_id='1')
    assert 'setdivewarp' not in (ROOT / f'data/maps/{K_.POOL}/scripts.inc').read_text()
    print('ok  static: no warp or connection into a cut map, no donor trainers, Selphy, Rockets, vanilla flags or Dive warp', flush=True)

    # Without Surf the harbor door, the Center and both houses are one piece of land, and the sea road is not on it.
    from region_geometry import Geometry
    town = Geometry(K_.TOWN)
    land = town.component((12, 13))
    for w in town.data['warp_events']:
        assert {(w['x'], w['y'] + 1), (w['x'], w['y'] - 1)} & land, w
    assert not any(y == 0 for _, y in land), 'the town reaches the WATER LABYRINTH on foot'
    assert any(y == 0 for _, y in town.component((12, 13), water=True)), 'no sea road north'
    resort = Geometry(K_.RESORT)
    cave = next((w['x'], w['y']) for w in resort.data['warp_events'])
    assert not any(y == 19 for _, y in resort.component((cave[0], cave[1] + 1))), 'LOST CAVE is reachable without Surf'
    assert any(y == 19 and x < 24 for x, y in resort.component((cave[0], cave[1] + 1), water=True))
    assert (14, 2) in Geometry(K_.POOL).component((K_.POOL_DOOR[0], K_.POOL_DOOR[1] + 1)), 'the Marine Cave needs more than walking'
    assert K_.TRIGGER in Geometry(K_.CHAMBER).component((19, 4)), 'the chamber needs more than walking'
    print('ok  static: no Surf -> town, Center, houses and harbor only; with Surf the sea road; the caves are walked', flush=True)

    strings = re.findall(r'^(\w+)::\n\t\.string "(.*)\$"', inc, re.M)
    wi = (ROOT / 'data/scripts/plastic_ox_weather_institute.inc').read_text()
    strings += re.findall(r'^(Pox_Text_WI_PG_\w+)::\n\t\.string "(.*)\$"', wi, re.M)
    bodies = [b for _, b in strings]
    assert len(bodies) == len(set(bodies)) and len(bodies) >= 29, len(bodies)
    for label, body in strings:
        for line in re.split(r'\\[npl]', body):
            assert len(line) <= 36, (label, line)
    assert subprocess.run([sys.executable, str(ROOT / 'plastic_ox/alpha/weather_institute.py'), '--check']).returncode == 0
    enc = json.loads((ROOT / 'src/data/wild_encounters.json').read_text())['wild_encounter_groups'][0]['encounters']
    for map_id, (label, _) in K_.SURF.items():
        table = [e for e in enc if e['map'] == map_id]
        assert len(table) == 1 and table[0]['base_label'] == label, map_id
        assert min(m['min_level'] for m in table[0]['water_mons']['mons']) >= 55
        assert len(table[0]['fishing_mons']['mons']) == 10
    for map_id, label in K_.RODS_ONLY.items():
        table = [e for e in enc if e['map'] == map_id]
        assert len(table) == 1 and set(table[0]) == {'map', 'base_label', 'fishing_mons'} and table[0]['base_label'] == label
    print(f'ok  static: {len(bodies)} unique lines within the box, Institute generator current, four Lv.55+ surf tables '
          'with rods, rod tables for the harbor and the chamber', flush=True)


# ---------------------------------------------------------------- emulator
def emulator_checks(only):
    import pox_fixtures
    from pox_fixtures import game, at, shot, save_reload
    from test_sudowoodo_v1 import (bag, const, give_item, in_battle, in_overworld, opcode, run_code, settle,
                                   wait_for_battle, battle_mon, throw_ball, CHARMAP, POCKET_ITEMS, POCKET_KEY_ITEMS)
    from test_region_walk import cross, current, navigate
    from walk_demo import object_tiles
    from walklib import K

    pox_fixtures.SHOTS = ROOT / 'plastic_ox/demo/shots'
    pox_fixtures.SHOTS.mkdir(parents=True, exist_ok=True)
    item = lambda name: const(name, 'items.h')
    BLUE, RED, SURF_KEY = item('ITEM_BLUE_ORB'), item('ITEM_RED_ORB'), item('ITEM_SURF_KEY')
    KYOGRE = const('SPECIES_KYOGRE', 'species.h')
    MOVES = {const('MOVE_' + m, 'moves.h') for m in ('REST', 'SHEER_COLD', 'DOUBLE_EDGE', 'WATER_SPOUT')}

    g = game()
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    for name in ('FLAG_POX_STORY_STARTER', 'FLAG_ADVENTURE_STARTED', 'FLAG_POX_LAB_INTRO', 'FLAG_POX_STORY_WEATHER',
                 'FLAG_POX_STORY_SPACE_CENTER', 'FLAG_POX_HIDE_LAVENDER_SNORLAX'):
        g.flag(name, True)
    for n in range(1, 9):
        g.flag(f'FLAG_BADGE{n:02}_GET', True)
    give_item(g, item('ITEM_SS_TICKET'), 1)
    stride = g.sizes['gParties'] // 24

    def here():
        s = g.state()
        return s['x'], s['y']

    def idle():
        return g.u8(g.syms['sGlobalScriptContextStatus']) == 2 and in_overworld(g)

    def message():
        """The whole message buffer (SudoGame.text stops at 400 characters)."""
        addr, out = g.syms['gStringVar4'], []
        for i in range(1000):
            b = g.u8(addr + i)
            if b == 0xFF:
                break
            out.append(CHARMAP.get(b, '<%02X>' % b))
        return ''.join(out)

    def plain(texts):
        joined = ' '.join(texts).replace("\\'", "'")
        for wide, narrow in (('。', '.'), ('？', '?'), ('！', '!'), ('POKひMON', 'POKéMON')):
            joined = joined.replace(wide, narrow)
        return ' '.join(re.sub(r'\\[nlp]|\{\w+\}|<\w+>', ' ', joined).split())

    def drive(until, taps=900, key=K.KEY_A):
        seen = []
        for _ in range(taps):
            if until():
                return plain(seen)
            g.tap(key, hold=1, wait=6)
            t = message()
            if t and (not seen or seen[-1] != t):
                seen.append(t)
        shot(g, 'postgame_kyogre_timeout')
        raise AssertionError(('drive timed out', g.describe(), plain(seen)[-300:]))

    def say(key, taps=900):
        """Face key, press A and play the conversation out; '' when nothing answers."""
        settle(g)
        g.clear_text()
        g.tap(key, hold=2, wait=16)
        g.tap(K.KEY_A, hold=2, wait=2)
        for _ in range(40):
            if not idle():
                break
            g.frame(1)
        else:
            return ''
        return drive(lambda: idle() or in_battle(g), taps)

    def walk_to(x, y):
        navigate(g, lambda a, b: (a, b) == (x, y))
        assert here() == (x, y), g.describe()

    def step_into(key, dest, tries=12):
        for _ in range(tries):
            g.tap(key, hold=20, wait=20)
            if current(g) == dest:
                g.frame(240)
                assert idle(), (dest, 'arrival script still running')
                return
        shot(g, 'postgame_kyogre_step_failed')
        raise AssertionError(('never reached', dest, g.describe()))

    def script(code):
        assert run_code(g, code), 'fixture script did not finish'

    def take(what, count=1):
        script(opcode(g, 'removeitem') + struct.pack('<HH', what, count))

    def orbs():
        return bag(g, BLUE, POCKET_ITEMS) + max(bag(g, BLUE, POCKET_KEY_ITEMS), 0)

    def weather():
        return g.u8(g.u32(g.syms['gSaveBlock1Ptr']) + 0x2E)

    def director():
        g.warp(INSTITUTE, 10, 6)
        g.frame(60)
        return say(K.KEY_UP)

    def captain_chart():
        """Talk to the CAPTAIN until his chart is up; returns the number of islands on it."""
        g.warp(PIER, *PIER_XY)
        g.frame(60)
        g.clear_text()
        g.tap(K.KEY_DOWN, hold=2, wait=10)
        for _ in range(300):
            if g.task('Task_HandleMultichoiceInput') or g.task('Task_HandleScrollingMultichoiceInput'):
                break
            g.tap(K.KEY_A, hold=1, wait=10)
        else:
            raise AssertionError(('the chart never opened', message()))
        g.frame(40)
        assert 'Where are you bound' in plain([message()]), message()
        return g.u16(g.syms['gSpecialVar_0x8009'])

    def close_chart():
        text = drive(idle, key=K.KEY_B)
        assert 'stays tied up' in text and at(g, PIER), text

    # ---- 1. before the Hall of Fame ----
    def before():
        assert not g.flag('FLAG_SYS_GAME_CLEAR')
        text = director()
        assert 'MOSSDEEP' in text and 'storm' not in text and not g.flag(QUEST), text
        g.warp(K_.SEAFOAM, K_.ORB_XY[0] + 2, K_.ORB_XY[1])
        g.frame(60)
        assert K_.ORB_XY not in object_tiles(g), 'the BLUE ORB is out before the briefing'
        walk_to(*K_.ORB_XY)
        # Even a save that somehow holds the orb and the authorisation cannot sail before the Hall of Fame.
        give_item(g, BLUE, 1)
        g.flag(AUTH, True)
        assert captain_chart() == 0
        close_chart()
        take(BLUE)
        g.flag(AUTH, False)
        assert orbs() == 0
        print('ok  before the Hall of Fame: no briefing, no orb in SEAFOAM, no FIVE ISLAND on the chart', flush=True)

    # ---- 2. the Institute and the orb ----
    def institute():
        g.flag('FLAG_SYS_GAME_CLEAR', True)
        text = director()
        assert 'nineteen days' in text and 'BLUE ORB' in text and 'SEAFOAM ISLANDS' in text, text
        assert 'RED ORB' not in text and 'GROUDON' not in text, text
        assert g.flag(QUEST) and not g.flag(AUTH) and not g.flag(RED_AUTH)
        shot(g, 'postgame_kyogre_director')
        text = director()
        assert 'has not moved' in text and 'fast current' in text and 'embers' in text, text
        assert not g.flag(AUTH) and not g.flag(RED_AUTH)
        assert captain_chart() == 0
        close_chart()
        print('ok  Director: storm briefing sets KYOGRE_QUEST, points at SEAFOAM, needs nothing of GROUDON; '
              'no orb -> reminder, chart unchanged', flush=True)

    def seafoam():
        g.flag('FLAG_SYS_GAME_CLEAR', True)
        g.flag(QUEST, True)
        one, b1, b2, b3, b4 = SEAFOAM
        g.warp(one, 6, 20)                 # inside the west door, where the ROUTE 20 landing lets a Champion in
        g.frame(60)
        walk_to(31, 5)
        step_into(K.KEY_UP, b1)            # ladder (31,4)
        walk_to(28, 9)
        step_into(K.KEY_UP, b2)            # the boulder hole at (28,8)
        walk_to(32, 5)
        step_into(K.KEY_UP, b3)            # ladder (32,4)
        walk_to(30, 5)
        step_into(K.KEY_LEFT, b4)          # ladder (29,5)
        g.frame(60)
        assert K_.ORB_XY in object_tiles(g), 'no BLUE ORB on the ledge'
        walk_to(K_.ORB_XY[0] + 1, K_.ORB_XY[1])
        shot(g, 'postgame_kyogre_orb')
        text = say(K.KEY_LEFT)
        assert 'BLUE ORB' in text.upper() and 'WEATHER INSTITUTE' in text, text
        assert orbs() == 1 and g.flag(GOT)
        g.frame(30)
        assert K_.ORB_XY not in object_tiles(g)
        walk_to(31, 5)
        step_into(K.KEY_RIGHT, b3)         # back up the ladder (32,5)
        walk_to(30, 5)
        step_into(K.KEY_LEFT, b4)
        g.frame(60)
        assert K_.ORB_XY not in object_tiles(g) and orbs() == 1, 'a second BLUE ORB'
        walk_to(*K_.ORB_XY)
        print('ok  SEAFOAM: 1F west door -> ladder -> boulder hole -> two ladders -> the ledge; '
              'the orb is taken once and is not there on the next visit', flush=True)

    def authorise():
        g.flag('FLAG_SYS_GAME_CLEAR', True)
        if not orbs():
            give_item(g, BLUE, 1)
            g.flag(GOT, True)
        # An older save: orb already in the BAG, never briefed.
        g.flag(QUEST, False)
        text = director()
        assert 'nineteen days' in text and 'FIVE ISLAND' in text and 'LAVENDER TOWN' in text, text
        assert g.flag(QUEST) and g.flag(AUTH) and not g.flag(RED_AUTH)
        text = director()
        assert 'still sits over FIVE ISLAND' in text and 'embers' in text, text
        # The RED ORB alone, before any briefing.
        g.flag(QUEST, False)
        g.flag(AUTH, False)
        take(BLUE)
        give_item(g, RED, 1)
        text = director()
        assert 'nineteen days' in text and 'ONE ISLAND' in text and 'MT. EMBER' in text, text
        assert g.flag(QUEST) and g.flag(RED_AUTH) and not g.flag(AUTH)
        # ... and then the BLUE ORB.
        give_item(g, BLUE, 1)
        text = director()
        assert 'answering that storm' in text and 'nineteen days' not in text and 'second orb' not in text, text
        assert g.flag(AUTH)
        text = director()
        assert 'still sits over FIVE ISLAND' in text and 'still running hot' in text, text
        # Both orbs at once on a save that has done neither.
        for f in (QUEST, AUTH, RED_AUTH):
            g.flag(f, False)
        text = director()
        assert 'nineteen days' in text and 'answering that storm' in text and 'second orb' in text, text
        assert g.flag(QUEST) and g.flag(AUTH) and g.flag(RED_AUTH)
        take(RED)
        g.flag(RED_AUTH, False)
        assert orbs() == 1
        print('ok  Director: orb in the BAG -> FIVE ISLAND authorised (old save: briefed and authorised at once); '
              'RED ORB -> ONE ISLAND on its own, before, after or together', flush=True)

    # ---- 3. the ferry ----
    def ferry():
        g.flag('FLAG_SYS_GAME_CLEAR', True)
        g.flag(QUEST, True)
        if not orbs():
            give_item(g, BLUE, 1)
        g.flag(AUTH, False)
        assert captain_chart() == 0, 'FIVE ISLAND listed without the authorisation'
        close_chart()
        g.flag(AUTH, True)
        take(BLUE)
        assert captain_chart() == 0, 'FIVE ISLAND listed without the orb'
        close_chart()
        give_item(g, BLUE, 1)
        assert captain_chart() == 1
        shot(g, 'postgame_kyogre_chart')
        g.tap(K.KEY_DOWN, hold=2, wait=12)     # BATTLE FRONTIER, then FIVE ISLAND
        g.tap(K.KEY_A, hold=2, wait=12)
        text = drive(lambda: at(g, K_.HARBOR) and idle(), taps=1500)
        g.frame(120)
        assert 'FIVE ISLAND, on the INSTITUTE' in text, text
        assert here() == (8, 5) and orbs() == 1, g.describe()
        shot(g, 'postgame_kyogre_harbor')
        print('ok  CAPTAIN: FIVE ISLAND only with authorisation and orb; sails to the island harbor (8,5); orb kept', flush=True)
        g.clear_text()
        g.tap(K.KEY_DOWN, hold=2, wait=10)
        text = drive(lambda: at(g, PIER) and idle(), taps=1500)
        g.frame(120)
        assert 'Sail back to LAVENDER TOWN' in text and here() == PIER_XY, (text, g.describe())
        print('ok  island sailor sails back to the pier', flush=True)

    # ---- 4. the island ----
    def to_harbor():
        g.flag('FLAG_SYS_GAME_CLEAR', True)
        g.flag(QUEST, True)
        g.flag(AUTH, True)
        if not orbs():
            give_item(g, BLUE, 1)
            g.flag(GOT, True)
        g.warp(K_.HARBOR, 8, 5)
        g.frame(60)

    def no_surf():
        to_harbor()
        assert bag(g, SURF_KEY) == 0
        walk_to(8, 3)
        step_into(K.KEY_UP, K_.TOWN)
        assert weather() == WEATHER_DOWNPOUR, weather()
        g.frame(200)
        shot(g, 'postgame_kyogre_town')
        walk_to(9, 5)
        text = say(K.KEY_LEFT)
        assert 'LABYRINTH is north' in text and 'east end' in text, text
        walk_to(9, 3)
        before_xy = here()
        for _ in range(4):
            g.tap(K.KEY_UP, hold=10, wait=10)
            g.tap(K.KEY_A, hold=2, wait=30)
            settle(g)
        assert here() == before_xy and current(g) == K_.TOWN, ('surfed without the SURF KEY', g.describe())
        walk_to(18, 7)
        step_into(K.KEY_UP, K_.CENTER)
        walk_to(7, 4)
        text = say(K.KEY_UP)
        assert 'POKéMON' in text, text
        shot(g, 'postgame_kyogre_center')
        walk_to(7, 7)
        step_into(K.KEY_DOWN, K_.TOWN)
        walk_to(12, 7)
        step_into(K.KEY_UP, K_.HOUSE1)
        step_into(K.KEY_DOWN, K_.TOWN)
        walk_to(22, 10)
        step_into(K.KEY_UP, K_.HOUSE2)
        step_into(K.KEY_DOWN, K_.TOWN)
        walk_to(12, 13)
        step_into(K.KEY_DOWN, K_.HARBOR)
        walk_to(8, 5)
        g.clear_text()
        g.tap(K.KEY_DOWN, hold=2, wait=10)
        drive(lambda: at(g, PIER) and idle(), taps=1500)
        g.frame(120)
        assert here() == PIER_XY, g.describe()
        print('ok  no SURF KEY: harbor -> town (heavy rain) -> Center (NURSE) -> both houses -> harbor -> sailed home; '
              'the shore does not let the player onto the water', flush=True)

    crossings = {}      # the LABYRINTH's channels do not all join: come back the way we went

    def sea_road_out():
        to_harbor()
        if bag(g, SURF_KEY) == 0:
            give_item(g, SURF_KEY, 1)
        g.test_water = True
        walk_to(8, 3)
        step_into(K.KEY_UP, K_.TOWN)
        navigate(g, lambda x, y: y == 0)
        crossings['town'] = here()[0]
        cross(g, 'N', K_.LABYRINTH)
        assert here()[0] == crossings['town'] + 48, g.describe()
        assert weather() == WEATHER_DOWNPOUR
        shot(g, 'postgame_kyogre_labyrinth')
        navigate(g, lambda x, y: y == 0 and x >= 48)
        crossings['labyrinth'] = here()[0]
        cross(g, 'N', K_.RESORT)
        assert here()[0] == crossings['labyrinth'] - 48, g.describe()
        assert weather() == WEATHER_DOWNPOUR
        walk_to(39, 10)
        shot(g, 'postgame_kyogre_resort')
        text = say(K.KEY_UP)
        assert 'east islet' in text and 'breathing' in text, text
        for _ in range(3):
            g.tap(K.KEY_UP, hold=17, wait=8)
        assert current(g) == K_.RESORT and here() == (39, 10), 'the shut resort house let the player in'
        walk_to(64, 14)
        shot(g, 'postgame_kyogre_islet')
        step_into(K.KEY_UP, K_.LOST)
        shot(g, 'postgame_kyogre_lost_cave')
        walk_to(5, 6)
        step_into(K.KEY_UP, K_.POOL)
        shot(g, 'postgame_kyogre_marine_cave')
        assert here() in (K_.POOL_DOOR, (K_.POOL_DOOR[0], K_.POOL_DOOR[1] + 1)), g.describe()
        print('ok  with the SURF KEY: harbor -> town -> WATER LABYRINTH -> RESORT GORGEOUS (rain all the way, house shut) '
              '-> islet -> LOST CAVE entrance -> ladder -> Marine Cave', here(), flush=True)

    def into_chamber():
        g.test_water = False               # the caves are walked
        walk_to(14, 2)
        step_into(K.KEY_UP, K_.CHAMBER)
        walk_to(K_.TRIGGER[0], K_.TRIGGER[1] + 1)

    def out_of_chamber():
        walk_to(19, 4)
        for _ in range(3):                           # one tile, onto the exit mat (20,4): it leaves southwards
            if here() == (20, 4):
                break
            g.hold(K.KEY_RIGHT, 4)
            g.frame(20)
        assert here() == (20, 4), g.describe()
        step_into(K.KEY_DOWN, K_.POOL)

    def kyogre_visible():
        return (9, 22) in object_tiles(g) or any(y in (23, 24, 25) and x == 9 for x, y in object_tiles(g))

    def step_on_trigger():
        """Step up onto the tile below the pool; True when a script answers."""
        g.clear_text()
        g.tap(K.KEY_UP, hold=17, wait=1)
        for _ in range(90):
            if not idle():
                break
            g.frame(1)
        assert here() == K_.TRIGGER, g.describe()
        return not idle()

    def start_battle():
        assert step_on_trigger(), 'the step by the pool did nothing'
        text = drive(lambda: in_battle(g) or kyogre_visible(), taps=900)
        assert 'BLUE ORB is shining' in text and kyogre_visible() and not in_battle(g), text
        g.frame(100)
        shot(g, 'postgame_kyogre_rises')
        drive(lambda: in_battle(g), taps=900)
        assert wait_for_battle(g), 'no action menu'
        foe = battle_mon(g, 1)
        level = g.u8(g.syms['gParties'] + 6 * stride + stride - 16)
        assert foe['species'] == KYOGRE and foe['level'] == 100 and level == 100, (foe, level)
        assert set(foe['moves']) == MOVES and foe['item'] == 0, foe
        consts = (ROOT / 'include/constants/battle.h').read_text()
        bit = lambda n: 1 << int(re.search(rf'#define {n}\s+\(1 << (\d+)\)', consts)[1])
        types = g.u32(g.syms['gBattleTypeFlags'])
        assert types & bit('BATTLE_TYPE_LEGENDARY') and not types & bit('BATTLE_TYPE_LEGENDARY_REWARD'), hex(types)
        return foe

    def boost():
        lay = [g.u32(g.syms['gMetamonTestLayout'] + i * 4) for i in range(16)]
        mon = g.syms['gBattleMons']
        for off in range(2, 12, 2):
            g.write(mon + off, 999, 2)
        return lay, mon

    def after_battle():
        text = drive(idle, taps=1500, key=K.KEY_B)
        g.frame(60)
        assert at(g, K_.CHAMBER) and here() == K_.TRIGGER, g.describe()
        # The engine leaves the last battle's type flags set; the walker reads them as a battle under its feet.
        g.write(g.syms['gBattleTypeFlags'], 0, 4)
        return text

    def quiet_chamber(why):
        """KYOGRE is not there and the step does nothing."""
        assert not kyogre_visible(), why
        g.tap(K.KEY_DOWN, hold=17, wait=10)
        assert not step_on_trigger(), why
        assert message() == '' and not in_battle(g) and not kyogre_visible(), (why, message())

    def respawn():
        script(opcode(g, 'call') + struct.pack('<I', g.syms['PoxPostgame_Respawn']))

    def chamber():
        # (continues from sea_road_out: the player stands in the Marine Cave)
        assert current(g) == K_.POOL, g.describe()
        into_chamber()
        assert not kyogre_visible(), 'KYOGRE is up before the orb woke it'
        shot(g, 'postgame_kyogre_chamber')
        # No orb: nothing rises.
        take(BLUE)
        assert step_on_trigger(), 'the step by the pool did nothing'
        text = drive(idle, taps=300)
        assert 'perfectly still' in text and not in_battle(g) and not kyogre_visible(), text
        assert not g.flag(CAUGHT) and not g.flag(GONE)
        give_item(g, BLUE, 1)
        g.tap(K.KEY_DOWN, hold=17, wait=10)
        print('ok  chamber without the BLUE ORB: the pool stays still', flush=True)

        # Battle 1: run.
        foe = start_battle()
        shot(g, 'postgame_kyogre_battle')
        boost()
        for _ in range(40):
            if not in_battle(g):
                break
            if g.controller('HandleInputChooseAction'):
                boost()
                g.write(g.syms['gActionSelectionCursor'], 3)
                g.tap(K.KEY_A, hold=1, wait=2)
            for _ in range(400):
                g.tap(K.KEY_B, hold=1, wait=3)
                if not in_battle(g) or g.controller('HandleInputChooseAction'):
                    break
        assert not in_battle(g) and g.u8(g.syms['gBattleOutcome']) == B_OUTCOME_RAN, g.u8(g.syms['gBattleOutcome'])
        text = after_battle()
        assert 'sank back under the pool' in text, text
        assert g.flag(GONE) and not g.flag(CAUGHT) and orbs() == 1
        quiet_chamber('after running')
        print(f"ok  the orb wakes KYOGRE: Lv.{foe['level']}, legendary battle, not Primal, moves REST / SHEER COLD / "
              'DOUBLE-EDGE / WATER SPOUT; running sets GONE and it is gone', flush=True)
        out_of_chamber()
        into_chamber()
        quiet_chamber('GONE, next visit')
        respawn()
        assert not g.flag(GONE)
        out_of_chamber()
        into_chamber()

        # Battle 2: win.
        start_battle()
        for _ in range(4000):
            if not in_battle(g):
                break
            if g.controller('HandleInputChooseAction'):
                lay, mon = boost()
                g.write(mon + lay[6] + lay[10], 1, 2)                       # KYOGRE at 1 HP
                g.write(mon + lay[7], const('MOVE_AERIAL_ACE', 'moves.h'), 2)
                g.write(mon + lay[12], 30)
                g.write(g.syms['gActionSelectionCursor'], 0)
                g.tap(K.KEY_A, hold=1, wait=4)
            elif g.controller('HandleInputChooseMove'):
                g.write(g.syms['gMoveSelectionCursor'], 0)
                g.tap(K.KEY_A, hold=1, wait=4)
            else:
                g.tap(K.KEY_B, hold=1, wait=4)
        assert not in_battle(g) and g.u8(g.syms['gBattleOutcome']) == B_OUTCOME_WON, g.u8(g.syms['gBattleOutcome'])
        after_battle()
        assert g.flag(GONE) and not g.flag(CAUGHT)
        quiet_chamber('after winning')
        print('ok  PoxPostgame_Respawn brings KYOGRE back at Lv.100; beating it sets GONE again', flush=True)
        respawn()
        out_of_chamber()
        into_chamber()

        # Battle 3: catch.
        take(item('ITEM_POKE_BALL'), 20)
        give_item(g, item('ITEM_MASTER_BALL'), 1)
        start_battle()
        assert throw_ball(g) == 1
        for _ in range(3000):
            if g.flag(CAUGHT) and idle():
                break
            g.tap(K.KEY_B, hold=1, wait=6)
        g.frame(60)
        assert g.u8(g.syms['gBattleOutcome']) == B_OUTCOME_CAUGHT
        g.write(g.syms['gBattleTypeFlags'], 0, 4)
        assert g.flag(CAUGHT) and not g.flag(GONE) and orbs() == 1
        assert at(g, K_.CHAMBER) and here() == K_.TRIGGER
        shot(g, 'postgame_kyogre_caught')
        quiet_chamber('after the catch')
        respawn()
        out_of_chamber()
        into_chamber()
        quiet_chamber('caught, after a respawn')
        assert g.flag(CAUGHT) and not g.flag(GONE)
        print('ok  caught: CAUGHT set, GONE clear, orb kept; no KYOGRE on the next visit or after PoxPostgame_Respawn', flush=True)

    def sea_road_back():
        out_of_chamber()
        walk_to(K_.POOL_DOOR[0], K_.POOL_DOOR[1] + 1)
        step_into(K.KEY_UP, K_.LOST)
        walk_to(5, 7)
        step_into(K.KEY_DOWN, K_.RESORT)
        assert weather() == WEATHER_SUNNY, weather()
        g.test_water = True
        shot(g, 'postgame_kyogre_clear_sky')
        walk_to(39, 10)
        text = say(K.KEY_UP)
        assert 'stopped breathing' in text, text
        walk_to(crossings['labyrinth'] - 48, 19)
        cross(g, 'S', K_.LABYRINTH)
        assert weather() == WEATHER_SUNNY
        walk_to(crossings['town'] + 48, 19)
        cross(g, 'S', K_.TOWN)
        assert weather() == WEATHER_SUNNY
        g.frame(60)
        walk_to(12, 13)
        step_into(K.KEY_DOWN, K_.HARBOR)
        walk_to(8, 5)
        g.clear_text()
        g.tap(K.KEY_DOWN, hold=2, wait=10)
        drive(lambda: at(g, PIER) and idle(), taps=1500)
        g.frame(120)
        assert here() == PIER_XY, g.describe()
        print('ok  the way back: chamber -> Marine Cave -> LOST CAVE -> RESORT (clear sky) -> LABYRINTH -> town -> '
              'harbor -> pier', flush=True)
        save_reload(g)
        assert at(g, PIER) and g.flag(CAUGHT) and g.flag(AUTH) and g.flag(GOT) and g.flag(QUEST) and not g.flag(GONE)
        assert orbs() == 1
        text = director()
        assert 'broke the hour' in text, text
        assert captain_chart() == 1          # the island stays on the chart
        close_chart()
        print('ok  save/reset/Continue keeps the quest; the Director reports the storm broken; FIVE ISLAND still sails', flush=True)

    sections = dict(before=before, institute=institute, seafoam=seafoam, authorise=authorise, ferry=ferry,
                    no_surf=no_surf, sea_road_out=sea_road_out, chamber=chamber, sea_road_back=sea_road_back)
    for name, run in sections.items():
        if only in ('all', name) or (only == 'island' and name in ('sea_road_out', 'chamber', 'sea_road_back')):
            run()


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else 'all'
    static_checks()
    if only != 'static':
        emulator_checks(only)
    print('PASS: postgame Kyogre questline' + ('' if only == 'all' else f' ({only})'), flush=True)
