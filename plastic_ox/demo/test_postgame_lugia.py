#!/usr/bin/env python3
"""Postgame LUGIA: Navel Rock's ground floor, the SILVER WING descent and the
Lv. 100 encounter, played in mGBA (plastic_ox/alpha/postgame_lugia.py).

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_postgame_lugia.py [static|journey|blackout]

journey() is one continuous trip with the D-pad and A/B only:

* the CAPTAIN's chart: NAVEL ROCK is absent before the Hall of Fame (even with
  the MYSTIC TICKET) and without the ticket after it; with both, he sails;
* harbor -> exterior -> entrance -> B1F -> fork on foot, no field move;
* the up branch (reported, not owned here) and the descent gate in Down01:
  no wing and the RAINBOW WING alone are turned back from both tiles beside
  the ladder; the SILVER WING opens it, is not consumed, and the line about
  the wind is said once;
* eleven ladders down; LUGIA is Lv. 100 with its Gen 3 moves; running sets
  GONE and hides it, also across a save/reload and a walk out and back;
  PoxPostgame_Respawn brings it back at Lv. 100; winning sets GONE again; a
  cleared GONE flag brings it back; catching sets CAUGHT for good and no
  respawn returns it;
* back up all eleven ladders, and the island sailor sails to Lavender's pier.

blackout(): losing to LUGIA sets neither flag and returns the player to the
mainland heal location; LUGIA is still there afterwards.

Setup writes emulator RAM only (flags, items, position); never ROM or saves.
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pox_fixtures  # noqa: E402
from pox_fixtures import ROOT, at, finish_trainer, save_reload, shot as _shot  # noqa: E402
from test_frontier import champion, drive, idle  # noqa: E402
from test_sudowoodo_v1 import (bag, battle_mon, const, give_item, in_battle, in_overworld, opcode,  # noqa: E402
                               run_code, settle, throw_ball, wait_for_battle)
from test_region_walk import MAPS, BYID, current, navigate, pathfind  # noqa: E402
from test_tin_tower import visible  # noqa: E402
from walklib import K  # noqa: E402

pox_fixtures.SHOTS = ROOT / 'plastic_ox/demo/shots'
pox_fixtures.SHOTS.mkdir(parents=True, exist_ok=True)
PIER, HARBOR, FORK, GATE_ROOM, BOTTOM = 'PlasticOx_Harbor', 'NavelRock_Harbor', 'NavelRock_Fork', 'NavelRock_Down01', 'NavelRock_Bottom'
DOWN = [f'NavelRock_Down{n:02}' for n in range(1, 12)]
WALK_IN = ['NavelRock_Exterior', 'NavelRock_Entrance', 'NavelRock_B1F', FORK]
OWNED = [HARBOR, *WALK_IN, *DOWN, BOTTOM]
PIER_ARRIVAL, ISLAND_ARRIVAL = (14, 10), (8, 4)
LADDER, GATE_TILES = (5, 5), {(4, 5): (K.KEY_RIGHT, (3, 5)), (5, 4): (K.KEY_DOWN, (5, 3))}
LUGIA_XY, LUGIA_ID = (11, 13), 1
MOVES = ('MOVE_AEROBLAST', 'MOVE_HYDRO_PUMP', 'MOVE_ANCIENT_POWER', 'MOVE_RECOVER')
ITEM = {n: const('ITEM_' + n, 'items.h') for n in ('SS_TICKET', 'MYSTIC_TICKET', 'SILVER_WING', 'RAINBOW_WING',
                                                    'POKE_BALL', 'MASTER_BALL')}
LUGIA = const('SPECIES_LUGIA', 'species.h')
KEY_OF = {(1, 0): K.KEY_RIGHT, (-1, 0): K.KEY_LEFT, (0, 1): K.KEY_DOWN, (0, -1): K.KEY_UP}


def shot(g, name):
    _shot(g, 'postgame_lugia_' + name)


def static_checks():
    inc = (ROOT / 'data/scripts/plastic_ox_postgame_lugia.inc').read_text()
    strings = re.findall(r'^\w+::\n\t\.string "(.*)\$"', inc, re.M)
    assert len(strings) == len(set(strings)) >= 4
    for body in strings:
        for line in re.split(r'\\[npl]', body):
            assert len(line.replace('{PLAYER}', 'XXXXXXX')) <= 36, line
    vanilla = re.compile(r'FLAG_(ARRIVED_AT_NAVEL_ROCK|CAUGHT_LUGIA|DEFEATED_LUGIA|HIDE_LUGIA|CAUGHT_HO_OH|DEFEATED_HO_OH|HIDE_HO_OH)\b')
    for name in OWNED:
        data = MAPS[name]
        body = json.dumps(data) + (ROOT / f'data/maps/{name}/scripts.inc').read_text()
        assert not vanilla.search(body), (name, vanilla.search(body)[0])
        assert not [o for o in data['object_events'] if o['trainer_type'] != 'TRAINER_TYPE_NONE'], name
    assert not vanilla.search(inc)
    # Every way onto the ladder down crosses a gate trigger.
    room = MAPS[GATE_ROOM]
    assert (room['warp_events'][1]['x'], room['warp_events'][1]['y']) == LADDER
    layout = next(l for l in json.loads((ROOT / 'data/layouts/layouts.json').read_text())['layouts'] if l.get('id') == room['layout'])
    w = layout['width']
    blocks = struct.unpack('<%dH' % (w * layout['height']), (ROOT / layout['blockdata_filepath']).read_bytes())
    beside = {(LADDER[0] + dx, LADDER[1] + dy) for dx, dy in KEY_OF}
    open_beside = {(x, y) for x, y in beside if not (blocks[y * w + x] >> 10) & 3}
    triggers = {(c['x'], c['y']): c for c in room['coord_events']}
    assert open_beside == set(triggers) == set(GATE_TILES), (open_beside, sorted(triggers))
    assert all(c['var'] == 'VAR_TEMP_1' and c['var_value'] == '0' and c['script'].startswith('PoxPgLugia_Gate')
               for c in triggers.values())
    gate = inc[inc.index('PoxPgLugia_GateCheck::'):inc.index('PoxPgLugia_Inscription::')]
    assert 'checkitem ITEM_SILVER_WING' in gate and 'RAINBOW' not in gate and 'removeitem' not in inc
    assert not MAPS[FORK]['coord_events'] and not MAPS[FORK]['object_events'], 'the fork itself is not gated'
    lugia = MAPS[BOTTOM]['object_events']
    assert len(lugia) == 1 and lugia[0]['script'] == 'PoxPgLugia_Lugia' and lugia[0]['flag'] == 'FLAG_TEMP_1'
    assert (lugia[0]['x'], lugia[0]['y']) == LUGIA_XY
    battle = inc[inc.index('PoxPgLugia_Lugia::'):inc.index('PoxPgLugia_Left::')]
    assert 'setwildbattle SPECIES_LUGIA, 100\n' in battle and 'createmon 1, 0, SPECIES_LUGIA, 100,' in battle
    assert 'pox_pg_battle_result FLAG_POX_PG_CAUGHT_LUGIA, FLAG_POX_PG_GONE_LUGIA' in battle
    learnset = re.search(r'sLugiaLevelUpLearnset\[\] = \{(.*?)\};', (ROOT / 'src/data/pokemon/level_up_learnsets/gen_3.h').read_text(), re.S)[1]
    assert all(m + ')' in learnset for m in MOVES), 'explicit moves must be Gen 3 LUGIA level-up moves'
    enc = json.loads((ROOT / 'src/data/wild_encounters.json').read_text())['wild_encounter_groups'][0]['encounters']
    # Rod tables for the island's fishable water are fishing.py's (BORROWED).
    assert not [e for e in enc if BYID.get(e['map']) in OWNED and set(e) - {'map', 'base_label', 'fishing_mons'}], \
        'no land or surf tables on the Lugia side of Navel Rock'
    print(f'ok  static: {len(strings)} unique lines, no vanilla flags or trainers on {len(OWNED)} maps, '
          'ladder ringed by SILVER WING triggers, fork ungated, LUGIA Lv. 100 with Gen 3 moves', flush=True)


# ------------------------------------------------------------------ helpers
def here(g):
    s = g.state()
    return s['x'], s['y']


def walk_to(g, x, y):
    if here(g) != (x, y):
        navigate(g, lambda a, b: (a, b) == (x, y))
    assert here(g) == (x, y), g.describe()


def step_into(g, key, dest, tries=12):
    for _ in range(tries):
        g.tap(key, hold=20, wait=20)
        if current(g) == dest:
            g.frame(200)
            return
    shot(g, 'step_into_failed')
    raise AssertionError(('never reached', dest, g.describe()))


def try_step(g, key, dest, target=None, tries=6):
    """Press key one tile at a time until the map is dest; stop early on target."""
    for _ in range(tries):
        g.tap(key, hold=12, wait=24)
        if current(g) == dest:
            g.frame(200)
            return True
        if target and here(g) == target:
            break
    return False


def take_warp(g, dest):
    """Walk to the warp of the current map that leads to dest, and through it."""
    name = current(g)
    warp = next(w for w in MAPS[name]['warp_events'] if BYID[w['dest_map']] == dest)
    target = (warp['x'], warp['y'])
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        spot = (target[0] - dx, target[1] - dy)
        if not (spot == here(g) or pathfind(g, lambda a, b: (a, b) == spot, set())):
            continue
        walk_to(g, *spot)
        if try_step(g, KEY_OF[(dx, dy)], dest, target):
            return
        if here(g) == target:                 # an arrow warp: it is left in its own direction
            if try_step(g, KEY_OF[(dx, dy)], dest, tries=3):
                return
    shot(g, 'take_warp_failed')
    raise AssertionError(('no way through the warp', name, dest, g.describe()))


def say(g, key, until=idle, taps=600, no_at=None):
    g.clear_text()
    g.tap(key, hold=2, wait=10)
    texts = drive(g, until, taps=taps, no_at=no_at)
    g.frame(40)
    return texts


def said(texts, phrase):
    def plain(t):
        t = t.replace("\\'", "'").replace('。', '.').replace('？', '?')
        return ' '.join(re.sub(r'\{\w+\}|<\w+>', ' ', t).split())
    return any(phrase in plain(t) for t in texts)


def take(g, item, count=1):
    assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', ITEM[item], count))


def give(g, item):
    give_item(g, ITEM[item], 1)


def captain(g, pick):
    """Talk to the CAPTAIN from the arrival tile; press DOWN pick times in his menu, then A.

    Returns (islands on the chart, texts)."""
    assert at(g, PIER) and here(g) == PIER_ARRIVAL, g.describe()
    g.clear_text()
    g.tap(K.KEY_DOWN, hold=2, wait=10)
    for _ in range(400):
        if g.task('Task_HandleMultichoiceInput') or g.task('Task_HandleScrollingMultichoiceInput'):
            break
        g.tap(K.KEY_A, hold=1, wait=6)
    else:
        raise AssertionError(('the CAPTAIN never asked', g.text()))
    g.frame(30)
    islands = g.u16(g.syms['gSpecialVar_0x8009'])
    shot(g, f'chart_{islands}')
    for _ in range(pick):
        g.tap(K.KEY_DOWN, hold=2, wait=12)
    g.tap(K.KEY_A, hold=2, wait=12)
    texts = drive(g, lambda g: idle(g) and in_overworld(g), taps=1500)
    g.frame(120)
    return islands, texts


def back_on_the_map(g):
    for _ in range(1500):
        if in_overworld(g) and idle(g):
            g.frame(30)
            # The engine leaves the last battle's type flags set; the walker
            # reads them as "a battle started under my feet".
            g.write(g.syms['gBattleTypeFlags'], 0, 4)
            return
        g.tap(K.KEY_B, hold=1, wait=4)
    shot(g, 'stuck')
    raise AssertionError(('never returned to the map', g.describe(), g.text()))


def flee(g):
    for _ in range(60):
        if not in_battle(g):
            break
        if g.controller('HandleInputChooseAction'):
            g.write(g.syms['gActionSelectionCursor'], 3)
            g.tap(K.KEY_A, hold=1, wait=2)
        for _ in range(400):
            g.tap(K.KEY_B, hold=1, wait=3)
            if not in_battle(g) or g.controller('HandleInputChooseAction'):
                break
    assert not in_battle(g), 'could not flee'


def flags(g):
    return g.flag('FLAG_POX_PG_CAUGHT_LUGIA'), g.flag('FLAG_POX_PG_GONE_LUGIA')


def meet_lugia(g):
    """Walk up to LUGIA, start the scene, and return the enemy battle mon."""
    assert at(g, BOTTOM) and LUGIA_ID in visible(g), (g.describe(), visible(g))
    walk_to(g, LUGIA_XY[0], LUGIA_XY[1] + 1)
    shot(g, 'lugia')
    g.clear_text()
    g.tap(K.KEY_UP, hold=2, wait=10)
    for _ in range(900):
        if in_battle(g):
            break
        g.tap(K.KEY_A, hold=1, wait=6)
    assert in_battle(g) and wait_for_battle(g), 'the LUGIA scene never reached a battle'
    foe = battle_mon(g, 1)
    assert foe['species'] == LUGIA and foe['level'] == 100, foe
    assert foe['moves'] == [const(m, 'moves.h') for m in MOVES], foe
    assert foe['ivs'] == [31] * 6, foe
    return foe


def leave_and_return(g):
    """Up the last ladder and back down: a real map reload."""
    take_warp(g, DOWN[-1])
    take_warp(g, BOTTOM)


def absent(g, why):
    assert at(g, BOTTOM) and LUGIA_ID not in visible(g), (why, visible(g))
    walk_to(g, LUGIA_XY[0], LUGIA_XY[1] + 1)
    g.clear_text()
    g.tap(K.KEY_UP, hold=2, wait=10)
    g.tap(K.KEY_A, hold=2, wait=30)
    assert idle(g) and not in_battle(g) and not g.text(), (why, g.text())


def respawn(g):
    g.run('PoxPostgame_Respawn', limit=240)


# ------------------------------------------------------------------ journey
def setup():
    g = champion()
    g.test_water = False                      # the walker may not Surf: no field move is needed
    g.write(g.syms['sWildEncountersDisabled'], 1)
    g.flag('FLAG_POX_HIDE_LAVENDER_SNORLAX', True)
    g.flag('FLAG_POX_SS_TICKET', True)
    give(g, 'SS_TICKET')
    return g


def ferry(g):
    g.flag('FLAG_SYS_GAME_CLEAR', False)
    give(g, 'MYSTIC_TICKET')
    g.warp(PIER, *PIER_ARRIVAL)
    settle(g)
    islands, texts = captain(g, 1)            # second row is STAY ASHORE when no island is listed
    assert islands == 0 and at(g, PIER) and said(texts, 'stays tied up'), (islands, texts, g.describe())
    print('ok  before the Hall of Fame: MYSTIC TICKET in the BAG, NAVEL ROCK is not on the chart', flush=True)
    g.flag('FLAG_SYS_GAME_CLEAR', True)
    take(g, 'MYSTIC_TICKET')
    islands, texts = captain(g, 1)
    assert islands == 0 and at(g, PIER) and said(texts, 'stays tied up'), (islands, texts, g.describe())
    print('ok  Champion without the MYSTIC TICKET: NAVEL ROCK is not on the chart', flush=True)
    give(g, 'MYSTIC_TICKET')
    islands, texts = captain(g, 2)            # FRONTIER, NAVEL ROCK, STAY ASHORE
    assert islands == 1 and at(g, PIER) and said(texts, 'stays tied up'), (islands, texts, g.describe())
    islands, texts = captain(g, 1)
    assert islands == 1 and said(texts, 'NAVEL ROCK, then'), (islands, texts)
    assert at(g, HARBOR) and here(g) == ISLAND_ARRIVAL, g.describe()
    assert bag(g, ITEM['MYSTIC_TICKET']) == 1 and bag(g, ITEM['SS_TICKET']) == 1, 'a ticket was taken'
    shot(g, 'harbor')
    print('ok  Champion with the MYSTIC TICKET: NAVEL ROCK is the one island listed; the ferry lands at its harbor '
          f'{here(g)}, tickets kept', flush=True)


def walk_in(g):
    for dest in WALK_IN:
        take_warp(g, dest)
        if dest == 'NavelRock_Exterior':
            shot(g, 'exterior')
            assert not g.flag('FLAG_ARRIVED_AT_NAVEL_ROCK'), 'vanilla arrival flag set'
    assert at(g, FORK), g.describe()
    shot(g, 'fork_bottom')
    print('ok  harbor -> exterior -> entrance -> B1F -> fork on foot (no Surf, no field move)', flush=True)


def up_branch(g):
    take_warp(g, 'NavelRock_Up1')
    arrived = here(g)
    take_warp(g, FORK)
    print(f'ok  fork: the up branch is open in this tree (Up1 at {arrived}; its RAINBOW WING gate is the Ho-Oh '
          'quest\'s) and leads back to the fork', flush=True)


def refused(g, why):
    assert at(g, GATE_ROOM), g.describe()
    for tile, (key, back) in GATE_TILES.items():
        walk_to(g, 4, 4)
        g.clear_text()
        navigate(g, lambda a, b: (a, b) == tile)
        g.frame(40)
        shot(g, 'gate_refused')
        texts = drive(g, idle, taps=300)
        g.frame(30)
        assert said(texts, 'ONLY THE BEARER OF THE SILVER WING GOES DOWN'), (why, tile, texts)
        assert at(g, GATE_ROOM) and here(g) == back, (why, tile, g.describe())
    assert not g.flag('FLAG_POX_PG_NAVEL_DESCENT_OPENED')
    print(f'ok  Down01, {why}: turned back from both tiles beside the ladder with the SILVER WING line', flush=True)


def gate(g):
    take_warp(g, GATE_ROOM)
    assert here(g) == (3, 3), g.describe()
    assert bag(g, ITEM['SILVER_WING']) == 0 and bag(g, ITEM['RAINBOW_WING']) == 0
    refused(g, 'no wing')
    walk_to(g, 4, 3)
    texts = say(g, K.KEY_UP)
    assert said(texts, 'LEFT ITS TOWER IN ECRUTEAK FOR THE SEA') and said(texts, 'ICE, STORM AND FLAME ANSWER'), texts
    shot(g, 'inscription')
    print('ok  Down01 inscription: LUGIA left Ecruteak for the sea; the three birds answer to it', flush=True)
    give(g, 'RAINBOW_WING')
    refused(g, 'RAINBOW WING only')
    take(g, 'RAINBOW_WING')
    give(g, 'SILVER_WING')
    for n, (tile, (key, back)) in enumerate(GATE_TILES.items()):
        walk_to(g, 4, 4)
        g.clear_text()
        navigate(g, lambda a, b: (a, b) == tile)
        g.frame(20)
        texts = drive(g, idle, taps=300) if not idle(g) else []
        assert here(g) == tile, (tile, g.describe())
        if n == 0:
            assert said(texts, 'The wind up the ladder shaft drops'), texts
            assert g.flag('FLAG_POX_PG_NAVEL_DESCENT_OPENED')
            shot(g, 'gate_open')
        else:
            assert not texts, ('the wind line was said twice', texts)
    assert bag(g, ITEM['SILVER_WING']) == 1, 'the SILVER WING was consumed'
    step_into(g, K.KEY_DOWN, DOWN[1])
    print('ok  Down01, SILVER WING only: both tiles let the player through, the wind line is said once, '
          'the wing stays in the BAG, the ladder leads to Down02', flush=True)


def descend(g):
    for dest in DOWN[2:] + [BOTTOM]:
        take_warp(g, dest)
    assert at(g, BOTTOM), g.describe()
    g.frame(60)
    shot(g, 'bottom')
    print(f'ok  Down02 .. Down11 -> the bottom chamber at {here(g)}; LUGIA is waiting', flush=True)


def encounter(g):
    assert flags(g) == (False, False)
    # 1. Run.
    foe = meet_lugia(g)
    shot(g, 'battle')
    flee(g)
    back_on_the_map(g)
    assert flags(g) == (False, True), flags(g)
    assert said([g.text()], 'LUGIA dove into the black water'), g.text()
    shot(g, 'left')
    absent(g, 'after running')
    save_reload(g)
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    absent(g, 'after running, save and reload')
    leave_and_return(g)
    absent(g, 'after running and re-entering')
    print(f'ok  LUGIA Lv. {foe["level"]}, 31 IVs, AEROBLAST / HYDRO PUMP / ANCIENT POWER / RECOVER; running sets GONE '
          'only and hides it (same visit, save/reload, re-entry)', flush=True)
    # 2. The Hall of Fame's respawn brings it back; win.
    respawn(g)
    assert flags(g) == (False, False), flags(g)
    absent(g, 'respawned but the map not reloaded')
    leave_and_return(g)
    meet_lugia(g)
    finish_trainer(g, True)
    back_on_the_map(g)
    assert flags(g) == (False, True), flags(g)
    absent(g, 'after winning')
    leave_and_return(g)
    absent(g, 'after winning and re-entering')
    print('ok  PoxPostgame_Respawn clears GONE: LUGIA is back at Lv. 100 on the next visit; winning sets GONE only', flush=True)
    # 3. A cleared GONE flag brings it back; catch.
    g.flag('FLAG_POX_PG_GONE_LUGIA', False)
    leave_and_return(g)
    take(g, 'POKE_BALL', 20)
    give_item(g, ITEM['MASTER_BALL'], 1)
    meet_lugia(g)
    assert throw_ball(g) == 1
    for _ in range(3000):
        if g.flag('FLAG_POX_PG_CAUGHT_LUGIA') and in_overworld(g):
            break
        g.tap(K.KEY_B, hold=1, wait=6)
    back_on_the_map(g)
    assert flags(g) == (True, False), flags(g)
    storage = g.u32(g.syms['gPokemonStoragePtr'])
    box = [g.box_species(storage + 4 + slot * 80) for slot in range(30) if g.u8(storage + 4 + slot * 80 + 19) & 7 == 2]
    assert box.count(LUGIA) == 1, box
    shot(g, 'caught')
    absent(g, 'after the catch')
    respawn(g)
    leave_and_return(g)
    absent(g, 'caught, after a respawn and re-entry')
    assert flags(g) == (True, False), flags(g)
    print('ok  a cleared GONE flag brings LUGIA back; caught sets CAUGHT only, one LUGIA in the PC, and no respawn '
          'or re-entry returns it', flush=True)


def sail_home(g):
    for dest in DOWN[::-1]:
        take_warp(g, dest)
    assert at(g, GATE_ROOM), g.describe()
    # Coming up the ladder the triggers pass silently.
    g.clear_text()
    g.tap(K.KEY_LEFT, hold=17, wait=30)       # onto the west trigger; the walker routes around triggers
    assert here(g) == (4, 5) and idle(g) and not g.text(), (g.describe(), g.text())
    take_warp(g, FORK)
    assert not g.text(), g.text()
    for dest in ['NavelRock_B1F', 'NavelRock_Entrance', 'NavelRock_Exterior', HARBOR]:
        take_warp(g, dest)
    walk_to(g, *ISLAND_ARRIVAL)
    texts = say(g, K.KEY_DOWN, no_at='Shall I take you back')
    assert said(texts, 'The boat stays as long as you do') and at(g, HARBOR), texts
    take(g, 'MYSTIC_TICKET')
    take(g, 'SS_TICKET')
    texts = say(g, K.KEY_DOWN, until=lambda g: at(g, PIER) and idle(g), taps=1500)
    g.frame(120)
    assert said(texts, 'The rock hums') and here(g) == PIER_ARRIVAL, (texts, g.describe())
    shot(g, 'home')
    print('ok  all the way back up on foot; the island sailor asks, takes NO for an answer, and sails to '
          'Lavender\'s pier with no ticket in the BAG', flush=True)


def journey():
    g = setup()
    ferry(g)
    walk_in(g)
    up_branch(g)
    gate(g)
    descend(g)
    encounter(g)
    sail_home(g)


def blackout():
    g = setup()
    give(g, 'MYSTIC_TICKET')
    give(g, 'SILVER_WING')
    heal = re.findall(r'^\s+(HEAL_LOCATION_\w+),', (ROOT / 'include/constants/heal_locations.h').read_text(), re.M).index('HEAL_LOCATION_LAVENDER_TOWN')
    assert run_code(g, opcode(g, 'setrespawn') + struct.pack('<H', heal))
    g.warp(DOWN[-1], 3, 3)
    settle(g)
    take_warp(g, BOTTOM)
    meet_lugia(g)
    finish_trainer(g, False)
    back_on_the_map(g)
    assert not current(g).startswith('NavelRock'), g.describe()
    assert 'Lavender' in current(g), g.describe()
    assert flags(g) == (False, False), flags(g)
    where = g.describe()
    g.warp(DOWN[-1], 3, 3)
    settle(g)
    take_warp(g, BOTTOM)
    meet_lugia(g)
    print(f'ok  blackout against LUGIA: neither flag set, the player wakes on the mainland ({where}); '
          'LUGIA is still at the bottom at Lv. 100', flush=True)


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else 'all'
    static_checks()
    if only in ('all', 'journey'):
        journey()
    if only in ('all', 'blackout'):
        blackout()
    if only != 'static':
        print('PASS: postgame LUGIA', flush=True)
