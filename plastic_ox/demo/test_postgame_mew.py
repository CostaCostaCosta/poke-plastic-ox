#!/usr/bin/env python3
"""Postgame Mew questline (MR. FUJI's secret), played in mGBA.

Static part: postgame_mew.install is idempotent; the maps carry the objects
and scripts the module declares; Faraway Island reads only the contract
flags; every line is unique and fits the text box; ENTEI, its sage and the
three ARCHIVE FILES are where they were.

Emulator part, D-pad and A only once the fixture stands in place:

* before the Hall of Fame FUJI says only his main-story lines, the Mansion
  cabinet is inert and the CAPTAIN's chart has no FARAWAY ISLAND, even with an
  OLD SEA MAP in the BAG;
* a Champion whose EEVEE is still waiting gets the EEVEE first, then the quest;
* FUJI confides (FLAG_POX_PG_MEW_QUEST), then repeats where the records are;
* fly to CINNABAR, in through the Mansion's front door with the SECRET KEY,
  up to 3F, the statue switch, down the hole, down to B1F, the cabinet beside
  FILE 3: the records, once (FLAG_POX_PG_GOT_MEW_RECORDS); out the back door;
* save and reload; back in LAVENDER FUJI closes the Mansion story and gives
  the OLD SEA MAP, once (FLAG_POX_PG_GOT_OLD_SEA_MAP);
* the CAPTAIN's chart lists FARAWAY ISLAND, and the ferry lands at (13,38);
* walk up the island into the interior; MEW's opening scene plays and the
  hide-and-seek runs until the player corners it; MEW is Lv. 100;
* running sets GONE: MEW is not there on the next visit; PoxPostgame_Respawn
  brings it back at Lv. 100; beating it sets GONE again; after one more
  respawn a MASTER BALL catches it: CAUGHT, and no respawn brings it back;
* the island sailor sails back to LAVENDER's pier; FUJI's last line follows
  what happened to MEW.

Not covered here: the road from LAVENDER down to the pier (test_ferry.py),
a blackout against MEW, and cutting MEW's grass.
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pox_fixtures  # noqa: E402
from pox_fixtures import ROOT, at, finish_trainer, game, save_reload, shot  # noqa: E402
from test_sudowoodo_v1 import (bag, battle_mon, const, give_item, in_battle, in_overworld, opcode,  # noqa: E402
                               run_code, settle, talk, throw_ball, wait_for_battle)
from test_region_walk import MAPS, current, pathfind  # noqa: E402
from walk_demo import step_toward  # noqa: E402
from walklib import K  # noqa: E402
import test_fly_key as fly  # noqa: E402

sys.path.insert(0, str(ROOT / 'plastic_ox/alpha'))
import postgame_mew as M  # noqa: E402

pox_fixtures.SHOTS = ROOT / 'plastic_ox/demo/shots'
pox_fixtures.SHOTS.mkdir(parents=True, exist_ok=True)

HOUSE, TOWN, PIER = 'LavenderTown_VolunteerPokemonHouse_Frlg', 'LavenderTown_hns', 'PlasticOx_Harbor'
CINNABAR = 'CinnabarIsland_Frlg'
F1, F2, F3, B1 = ('PokemonMansion_%s_Frlg' % f for f in ('1F', '2F', '3F', 'B1F'))
ENTRANCE, INTERIOR = 'FarawayIsland_Entrance', 'FarawayIsland_Interior'
PIER_ARRIVAL, ISLAND_ARRIVAL = (14, 10), (13, 38)
SCENE, NO_SCENE = 80, 10     # frames MEW's opening scene locks the player for (about 110), or doesn't
KEY = {'UP': K.KEY_UP, 'DOWN': K.KEY_DOWN, 'LEFT': K.KEY_LEFT, 'RIGHT': K.KEY_RIGHT}
SPECIES_MEW = const('SPECIES_MEW', 'species.h')
OLD_SEA_MAP = const('ITEM_OLD_SEA_MAP', 'items.h')
QUEST, RECORDS, GOT_MAP = 'FLAG_POX_PG_MEW_QUEST', 'FLAG_POX_PG_GOT_MEW_RECORDS', 'FLAG_POX_PG_GOT_OLD_SEA_MAP'
CAUGHT, GONE = 'FLAG_POX_PG_CAUGHT_MEW', 'FLAG_POX_PG_GONE_MEW'
# The way down with the switches unpressed, and the way out with them pressed
# (stairs are entered sideways; 3F's floor has the hole above the B1F stairs).
MANSION_IN = [('walk', (9, 13)), ('step', 'RIGHT', F2), ('walk', (8, 3)), ('step', 'RIGHT', F3),
              ('walk', (12, 6)), ('switch', 'UP'), ('walk', (18, 17)), ('step', 'DOWN', F1),
              ('walk', (26, 27)), ('step', 'LEFT', B1), ('walk', (M.RECORDS_XY[0], M.RECORDS_XY[1] + 1))]
MANSION_OUT = [('walk', (33, 29)), ('step', 'RIGHT', F1), ('walk', (34, 32)), ('step', 'DOWN', CINNABAR)]


def load(name):
    return json.loads((ROOT / f'data/maps/{name}/map.json').read_text())


def static_checks():
    files = {}

    def read(path):
        return files[path] if path in files else (ROOT / path).read_text()

    M.install(read, files.__setitem__)
    changed = [p for p, body in files.items() if body != (ROOT / p).read_text()]
    assert not changed, ('postgame_mew.install is not applied / not idempotent', changed)
    first = dict(files)
    M.install(read, files.__setitem__)
    assert files == first
    print(f'ok  static: install() rewrites {len(files)} files to exactly what is in the tree, twice', flush=True)

    fuji = [o for o in load(HOUSE)['object_events'] if o['graphics_id'] == 'OBJ_EVENT_GFX_MR_FUJI']
    assert len(fuji) == 1 and fuji[0]['script'] == 'PoxPgMew_Fuji' and fuji[0]['flag'] == 'FLAG_POX_HIDE_HOUSE_FUJI'
    b1 = load(B1)
    signs = {(b['x'], b['y']): b.get('script') for b in b1['bg_events']}
    assert signs[M.RECORDS_XY] == 'PoxPgMew_Records' and signs[(21, 27)] == 'Pox_Archive3'
    assert list(signs.values()).count('PoxPgMew_Records') == 1
    assert [o['script'] for o in b1['object_events'][5:]] == ['PoxIsles_EnteiSage'] * 2
    assert [o.get('local_id') for o in b1['object_events'][5:]] == ['LOCALID_POX_ENTEI_SAGE', 'LOCALID_POX_ENTEI']
    f2 = {(b['x'], b['y']): b.get('script') for b in load(F2)['bg_events']}
    assert f2[M.LOG_XY] == 'PoxPgMew_StationLog' and f2[(25, 4)] == 'Pox_Archive1'
    assert {b.get('script') for b in load(F3)['bg_events']} >= {'Pox_Archive2'}
    print('ok  static: FUJI runs PoxPgMew_Fuji; cabinet + log page on the Mansion maps; ENTEI, sage and FILES 1-3 untouched', flush=True)

    island, dock = load(INTERIOR), load(ENTRANCE)
    assert len(island['object_events']) == 1
    mew = island['object_events'][0]
    assert mew['flag'] == M.HIDE and mew['movement_type'] == 'MOVEMENT_TYPE_COPY_PLAYER_OPPOSITE_IN_GRASS'
    assert mew['script'] == 'FarawayIsland_Interior_EventScript_Mew'
    sailor = [o for o in dock['object_events'] if o.get('local_id') == 'LOCALID_FARAWAY_ISLAND_SAILOR']
    assert len(sailor) == 1 and sailor[0]['script'] == 'PoxPostgame_Dock2'
    text = ''.join((ROOT / f'data/maps/{n}/scripts.inc').read_text() for n in (INTERIOR, ENTRANCE))
    text += (ROOT / 'src/faraway_island.c').read_text()
    for vanilla in ('FLAG_CAUGHT_MEW', 'FLAG_DEFEATED_MEW', 'FLAG_HIDE_MEW', 'FLAG_ARRIVED_ON_FARAWAY_ISLAND', 'LILYCOVE'):
        assert vanilla not in text, vanilla
    assert 'seteventmon SPECIES_MEW, 100\n' in text
    assert 'pox_pg_battle_result FLAG_POX_PG_CAUGHT_MEW, FLAG_POX_PG_GONE_MEW\n' in text
    assert 'FlagGet(FLAG_POX_PG_CAUGHT_MEW)' in text and 'FlagGet(FLAG_POX_PG_GONE_MEW)' in text
    print('ok  static: Faraway Island is the vanilla hide-and-seek at Lv. 100 on CAUGHT/GONE, no vanilla MEW flags left', flush=True)

    inc = (ROOT / M.INC).read_text()
    strings = re.findall(r'^\w+::\n\t\.string "(.*)\$"', inc, re.M)
    assert len(strings) == sum(len(M.parts(label)) for label in M.LINES) == len(set(strings))
    for body in strings:
        assert len(body) <= M.BOX_LIMIT, body      # one box is one gStringVar4 string
        for line in re.split(r'\\[npl]', body):
            assert len(line.replace('{PLAYER}', 'PLAYERX')) <= 36, line
    for label, body in M.LINES.items():
        if label.startswith('Fuji'):
            assert '!' not in body, label    # Lavender keeps its voice down
    learnset = (ROOT / 'src/data/pokemon/level_up_learnsets/gen_3.h').read_text()
    moves = re.findall(r'MOVE_(\w+)\)', re.search(r'sMewLevelUpLearnset\[\] = \{(.*?)LEVEL_UP_END', learnset, re.S)[1])
    assert moves == ['POUND', 'TRANSFORM', 'MEGA_PUNCH', 'METRONOME', 'PSYCHIC', 'ANCIENT_POWER', 'ANCIENTPOWER'], moves
    print(f'ok  static: {len(strings)} unique lines, all within the box; FUJI never raises his voice; RSE learnset for MEW', flush=True)


# --- emulator helpers ---------------------------------------------------------

def here(g):
    s = g.state()
    return s['x'], s['y']


def idle(g):
    return g.u8(g.syms['sGlobalScriptContextStatus']) == 2 and not in_battle(g)


def walk_to(g, x, y, tries=400):
    """A* on the live collision map. Coordinate triggers are walked over, warps are not."""
    name = current(g)
    avoid = {(w['x'], w['y']) for w in MAPS[name]['warp_events']}
    for _ in range(tries):
        if here(g) == (x, y):
            return
        assert current(g) == name, ('unexpected transition', name, g.describe())
        path = pathfind(g, lambda a, b: (a, b) == (x, y), avoid)
        assert path and len(path) > 1, ('no walking path', name, here(g), (x, y))
        try:
            step_toward(g, here(g), path[1])
        except AssertionError:
            g.frame(20)
        for _ in range(200):     # a trigger's script (the island's weather)
            if idle(g):
                break
            g.frame(2)
    shot(g, 'postgame_mew_walk_timeout')
    raise AssertionError(('walk timed out', name, here(g), (x, y), in_battle(g), idle(g), g.text()[:120]))


def step_into(g, direction, dest, tries=14):
    for _ in range(tries):
        g.tap(KEY[direction], hold=20, wait=20)
        if current(g) == dest:
            g.frame(200)
            return
    shot(g, 'postgame_mew_step_into_failed')
    raise AssertionError(('never reached', dest, g.describe()))


def plain(texts):
    """Decoded message boxes as one line of ordinary punctuation."""
    t = ' '.join(texts).replace("\\'", "'").replace('。', '.').replace('？', '?').replace('！', '!')
    return ' '.join(re.sub(r'\{\w+\}|<\w+>', ' ', t).split())


def say(g, direction, max_taps=500):
    return plain(talk(g, KEY[direction], max_taps=max_taps)['text'])


def press(g, direction):
    """Face a tile and press A once; returns whether a script took the input."""
    settle(g)
    g.clear_text()
    g.tap(KEY[direction], hold=2, wait=16)
    g.tap(K.KEY_A, hold=2, wait=10)
    busy = not idle(g) or bool(g.text())
    settle(g)
    return busy


def fuji(g):
    walk_to(g, 3, 4)
    return say(g, 'UP')


def captain(g, pick_island):
    """Talk to the CAPTAIN from the arrival tile. Returns (islands on the chart, texts)."""
    assert at(g, PIER) and here(g) == PIER_ARRIVAL, g.describe()
    g.write(g.syms['gSpecialVar_0x8009'], 0xFFFF, 2)
    g.clear_text()
    g.tap(K.KEY_DOWN, hold=2, wait=16)
    seen = []
    # The script zeroes VAR_0x8009 once the question is fully printed, then
    # counts the islands it puts on the chart.
    for _ in range(300):
        if g.u16(g.syms['gSpecialVar_0x8009']) != 0xFFFF:
            break
        g.tap(K.KEY_A, hold=2, wait=8)
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
    else:
        raise AssertionError(('the CAPTAIN never asked', seen))
    g.frame(60)
    islands = g.u16(g.syms['gSpecialVar_0x8009'])
    shot(g, f'postgame_mew_chart_{islands}')
    # The chart: BATTLE FRONTIER, then the islands, then STAY ASHORE.
    g.tap(K.KEY_DOWN, hold=2, wait=20)
    if not pick_island:
        for _ in range(islands):
            g.tap(K.KEY_DOWN, hold=2, wait=20)
    for _ in range(900):
        g.tap(K.KEY_A, hold=2, wait=12)
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if idle(g) and in_overworld(g):
            break
    g.frame(120)
    return islands, plain(seen)


def mew_object(g):
    base = g.symbol_address('gObjectEvents')
    for i in range(16):
        obj = base + i * 0x24
        if g.u8(obj) & 1 and not g.u8(obj + 2) & 1:
            return obj
    return None


def mew_xy(g):
    obj = mew_object(g)
    return None if obj is None else (g.s16(obj + 0x10) - 7, g.s16(obj + 0x12) - 7)


def enter_interior(g):
    """Walk in through the cave mouth. Returns the frames MEW's opening scene held the player."""
    walk_to(g, 22, 8)
    for _ in range(14):
        g.tap(K.KEY_UP, hold=20, wait=4)
        if current(g) == INTERIOR:
            break
    assert current(g) == INTERIOR, g.describe()
    busy = quiet = 0
    for _ in range(1500):
        g.frame(1)
        if idle(g):
            quiet += 1
            if quiet > 150:
                break
        else:
            busy, quiet = busy + 1, 0
    assert idle(g) and in_overworld(g), 'the interior never released the player'
    return busy


def leave_interior(g):
    walk_to(g, 12, 18)
    step_into(g, 'DOWN', ENTRANCE)


def seek(g, limit=1500):
    """Chase MEW through the grass until A on it starts its script. Returns steps taken."""
    avoid = {(w['x'], w['y']) for w in MAPS[INTERIOR]['warp_events']}
    faces = {(0, -1): 'UP', (0, 1): 'DOWN', (-1, 0): 'LEFT', (1, 0): 'RIGHT'}
    seen_far, steps = False, 0
    for _ in range(limit):
        mew, me = mew_xy(g), here(g)
        assert mew, 'MEW is not on the map'
        delta = (mew[0] - me[0], mew[1] - me[1])
        if delta in faces:
            g.tap(KEY[faces[delta]], hold=2, wait=16)
            if here(g) != me:      # the tap walked: MEW had already slipped off that tile
                steps += 1
                continue
            g.tap(K.KEY_A, hold=2, wait=10)
            if not idle(g):
                assert seen_far, 'MEW never moved away: no hide-and-seek took place'
                return steps
            continue
        seen_far = seen_far or abs(delta[0]) + abs(delta[1]) > 2
        path = pathfind(g, lambda a, b: abs(a - mew[0]) + abs(b - mew[1]) == 1, avoid)
        assert path and len(path) > 1, ('no way to MEW', me, mew)
        try:
            step_toward(g, me, path[1])
            steps += 1
        except AssertionError:
            g.frame(20)
    shot(g, 'postgame_mew_seek_timeout')
    raise AssertionError(('never cornered MEW', here(g), mew_xy(g)))


def battle_starts(g):
    for _ in range(900):
        if in_battle(g):
            break
        g.frame(2)
    assert in_battle(g), ('MEW did not start a battle', g.text())
    assert wait_for_battle(g), 'no action menu'
    foe = battle_mon(g, 1)
    assert foe['species'] == SPECIES_MEW and foe['level'] == 100, foe
    return foe


def back_on_the_map(g):
    seen = []
    for _ in range(1500):
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if in_overworld(g) and idle(g):
            g.frame(30)
            if in_overworld(g) and idle(g):
                g.write(g.syms['gBattleTypeFlags'], 0, 4)   # stale after a battle; the walker reads it
                return plain(seen)
        g.tap(K.KEY_B, hold=1, wait=4)
    shot(g, 'postgame_mew_stuck')
    raise AssertionError(('never returned to the map', g.describe(), seen[-3:]))


def run_away(g):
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
    return g.u8(g.syms['gBattleOutcome'])


def respawn(g):
    """What the Hall of Fame does: PoxLeague_Hall calls PoxPostgame_Respawn."""
    hall = (ROOT / 'data/scripts/plastic_ox_league.inc').read_text()
    assert 'call PoxPostgame_Respawn' in hall
    assert run_code(g, opcode(g, 'call') + struct.pack('<I', g.syms['PoxPostgame_Respawn']) + opcode(g, 'releaseall'))


def champion_fixture():
    g = game()
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    for f in range(0x500, 0x860):       # every trainer already beaten: nobody stops the walk
        g.flag(f, True)
    for f in list(range(0x4A0, 0x4E5)) + list(range(0x4EB, 0x4F0)) + [0x4F9, 0x082, 0x4FA, 0x4FF, 0x91D, 0x91E, 0x91F]:
        g.flag(f, True)
    for n in range(1, 9):
        g.flag(f'FLAG_BADGE{n:02}_GET', True)
    for f in ('FLAG_POX_STORY_STARTER', 'FLAG_POX_LAB_INTRO', 'FLAG_POX_FUJI_RESCUED', 'FLAG_POX_STORY_FUJI',
              'FLAG_POX_GIFT_FUJI', 'FLAG_POX_MANSION_KEY', 'FLAG_POX_ARCHIVE_1', 'FLAG_POX_ARCHIVE_2',
              'FLAG_POX_STORY_MANSION', 'FLAG_POX_SS_TICKET', 'FLAG_POX_HIDE_LAVENDER_SNORLAX'):
        g.flag(f, True)
    # The Mansion's burglars and scientists were beaten on the way to BLAINE's files.
    scripts = ''.join((ROOT / f'data/maps/{n}/scripts.inc').read_text() for n in (F1, F2, F3, B1))
    ids = dict(re.findall(r'^#define (TRAINER_\w+)\s+(\d+)$', (ROOT / 'include/constants/opponents.h').read_text(), re.M))
    trainers = sorted({n for n in re.findall(r'trainerbattle_\w+ (TRAINER_PLASTIC_OX_\w+)', scripts)})
    assert len(trainers) >= 4, trainers
    for name in trainers:
        assert run_code(g, opcode(g, 'settrainerflag') + struct.pack('<H', int(ids[name])))
    give_item(g, const('ITEM_SECRET_KEY', 'items.h'), 1)
    give_item(g, const('ITEM_SS_TICKET', 'items.h'), 1)
    return g


def before_the_hall_of_fame(g):
    assert not g.flag('FLAG_SYS_GAME_CLEAR')
    g.warp(HOUSE, 4, 6)
    said = fuji(g)
    assert 'EEVEE seems lighter' in said and 'MEW' not in said and 'HALL OF FAME' not in said, said
    assert not g.flag(QUEST)
    g.warp(B1, M.RECORDS_XY[0], M.RECORDS_XY[1] + 1)
    assert not press(g, 'UP') and not g.flag(RECORDS), 'the cabinet answered before the quest'
    give_item(g, OLD_SEA_MAP, 1)                      # even with the map: no sailing before the Hall of Fame
    g.warp(PIER, *PIER_ARRIVAL)
    islands, said = captain(g, pick_island=True)
    assert islands == 0 and 'stays tied up' in said and at(g, PIER), (islands, said)
    assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', OLD_SEA_MAP, 1)) and bag(g, OLD_SEA_MAP) == 0
    print('ok  before the Hall of Fame: FUJI says only his story line, the cabinet is inert, no FARAWAY ISLAND on the chart', flush=True)


def fuji_confides(g):
    g.flag('FLAG_SYS_GAME_CLEAR', True)
    g.setvar(int(re.search(r'#define VAR_POX_MOM_STATE\s+(0x[0-9A-Fa-f]+)', (ROOT / 'include/constants/vars.h').read_text())[1], 16), 1)
    # A Champion who never took the EEVEE gets it first; the quest follows.
    g.flag('FLAG_POX_GIFT_FUJI', False)
    g.warp(HOUSE, 4, 6)
    said = fuji(g)
    assert 'EEVEE' in said and 'MEW' not in said and g.flag('FLAG_POX_GIFT_FUJI') and not g.flag(QUEST), said
    said = fuji(g)
    for phrase in ('HALL OF FAME', 'We named it MEW', 'no modern chart', 'MANSION', 'north wall', 'someone I can trust'):
        assert phrase in said, (phrase, said)
    assert g.flag(QUEST) and not g.flag(RECORDS) and bag(g, OLD_SEA_MAP) == 0
    shot(g, 'postgame_mew_fuji')
    said = fuji(g)
    assert 'CINNABAR ISLAND' in said and 'bottom drawer' in said and "BLAINE's key" in said, said
    assert bag(g, OLD_SEA_MAP) == 0 and not g.flag(GOT_MAP)
    print('ok  Champion: EEVEE first if it is still owed, then FUJI confides (MEW_QUEST) and repeats where the records are', flush=True)
    g.warp(PIER, *PIER_ARRIVAL)
    islands, said = captain(g, pick_island=True)
    assert islands == 0 and 'stays tied up' in said and at(g, PIER), (islands, said)
    print('ok  Champion without the OLD SEA MAP: the chart still has no FARAWAY ISLAND', flush=True)


def follow(g, plan):
    for leg in plan:
        if leg[0] == 'walk':
            walk_to(g, *leg[1])
        elif leg[0] == 'step':
            step_into(g, leg[1], leg[2])
        else:
            before = g.flag('FLAG_POKEMON_MANSION_SWITCH_STATE')
            said = say(g, leg[1])
            assert 'secret switch' in said and g.flag('FLAG_POKEMON_MANSION_SWITCH_STATE') != before, said


def mansion(g):
    fly.visit(g, 'MAPSEC_CINNABAR_ISLAND')            # the Champion has been here: BLAINE's badge
    fly.visit(g, 'MAPSEC_LAVENDER_TOWN')
    give_item(g, fly.FLY_KEY, 1)
    fly.register(g)
    fly.fly_to(g, 'MAPSEC_CINNABAR_ISLAND')
    assert at(g, CINNABAR), g.describe()
    walk_to(g, 8, 4)
    step_into(g, 'UP', F1)
    print('ok  flew to CINNABAR and walked in through the Mansion door with the SECRET KEY', here(g), flush=True)
    assert not g.flag('FLAG_POKEMON_MANSION_SWITCH_STATE')
    follow(g, MANSION_IN[:3])
    follow(g, MANSION_IN[3:])
    assert at(g, B1) and here(g) == (M.RECORDS_XY[0], M.RECORDS_XY[1] + 1), g.describe()
    shot(g, 'postgame_mew_cabinet')
    said = say(g, 'UP')
    for phrase in ('nailed shut', 'signed FUJI', "took FUJI's research records", 'LAVENDER TOWN'):
        assert phrase in said, (phrase, said)
    assert g.flag(RECORDS)
    said = say(g, 'UP')
    assert 'drawer is empty' in said and 'took' not in said, said
    print('ok  Mansion 1F -> 2F -> 3F switch -> hole -> B1F on foot; the cabinet gives the records once, then is empty', flush=True)
    follow(g, MANSION_OUT)
    assert at(g, CINNABAR), g.describe()
    print('ok  B1F -> 1F -> the back door -> CINNABAR on foot', here(g), flush=True)


def station_log(g):
    # ENTEI and its sage are still at their table, quest or no quest. With
    # FILE 3 unread the sage only talks, so no battle starts here.
    g.flag('FLAG_POX_STORY_MANSION', False)
    g.warp(B1, 5, 22)
    said = say(g, 'UP')
    assert said and not in_battle(g) and not g.flag('FLAG_POX_CAUGHT_ENTEI'), said
    g.flag('FLAG_POX_STORY_MANSION', True)
    print('ok  Mansion B1F: ENTEI\'s sage still answers from his table:', said[:60], flush=True)
    g.warp(F2, M.LOG_XY[0], M.LOG_XY[1] - 1)
    said = say(g, 'DOWN')
    for phrase in ('STATION LOG', "one page in FUJI's hand", 'we named MEW', 'left by the roof'):
        assert phrase in said, (phrase, said)
    shot(g, 'postgame_mew_station_log')
    print('ok  Mansion 2F: the station log carries the folded page about MEW (readable in the main story)', flush=True)


def map_from_fuji(g):
    fly.fly_to(g, 'MAPSEC_LAVENDER_TOWN')
    walk_to(g, 8, 14)
    step_into(g, 'UP', HOUSE)
    save_reload(g)
    assert at(g, HOUSE) and g.flag(QUEST) and g.flag(RECORDS) and not g.flag(GOT_MAP), g.describe()
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    said = fuji(g)
    for phrase in ('You found them', 'burn them in the stove', 'It can only be met', 'OLD SEA MAP', 'CAPTAIN on the pier south of town'):
        assert phrase in said, (phrase, said)
    assert g.flag(GOT_MAP) and bag(g, OLD_SEA_MAP) == 1
    said = fuji(g)
    assert 'FARAWAY ISLAND' in said and 'tall grass' in said and bag(g, OLD_SEA_MAP) == 1, said
    walk_to(g, 4, 6)
    step_into(g, 'DOWN', TOWN)
    print('ok  flew back, saved and reloaded in FUJI\'s house: closure, the OLD SEA MAP once, then directions to the pier', flush=True)


def sail(g):
    g.warp(PIER, *PIER_ARRIVAL)       # the road down from town is test_ferry.py's
    islands, said = captain(g, pick_island=False)
    assert islands == 1 and 'stays tied up' in said and at(g, PIER), (islands, said)
    islands, said = captain(g, pick_island=True)
    assert islands == 1 and "older than my boat" in said, (islands, said)
    assert at(g, ENTRANCE) and here(g) == ISLAND_ARRIVAL, g.describe()
    assert bag(g, OLD_SEA_MAP) == 1, 'the map was taken'
    shot(g, 'postgame_mew_island_dock')
    print('ok  with the OLD SEA MAP the chart lists FARAWAY ISLAND; STAY ASHORE stays; the ferry lands at (13,38)', flush=True)


def island(g):
    walk_to(g, 3, 33)
    said = say(g, 'UP')
    assert 'let it be someone kind' in said, said
    frames = enter_interior(g)
    assert frames >= SCENE, ('MEW\'s opening scene did not play', frames)
    assert mew_xy(g) == (13, 14), mew_xy(g)
    shot(g, 'postgame_mew_interior')
    steps = seek(g)
    foe = battle_starts(g)
    shot(g, 'postgame_mew_battle')
    names = {const('MOVE_' + m, 'moves.h'): m for m in ('MEGA_PUNCH', 'METRONOME', 'PSYCHIC', 'ANCIENT_POWER')}
    assert sorted(foe['moves']) == sorted(names), foe
    print(f'ok  walked dock -> interior; opening scene ({frames} frames), hide-and-seek for {steps} steps, MEW Lv.{foe["level"]}'
          f' with {[names[m] for m in foe["moves"]]}', flush=True)

    outcome = run_away(g)
    said = back_on_the_map(g)
    assert g.flag(GONE) and not g.flag(CAUGHT), (outcome, said)
    assert 'flew away' in said and mew_object(g) is None, said
    leave_interior(g)
    assert enter_interior(g) < NO_SCENE and mew_object(g) is None, 'MEW was back without a respawn'
    print(f'ok  ran (battle outcome {outcome}): GONE set, MEW flew away and is not there on the next visit', flush=True)

    respawn(g)
    assert not g.flag(GONE) and not g.flag(CAUGHT)
    leave_interior(g)
    assert enter_interior(g) >= SCENE and mew_xy(g) == (13, 14)
    steps = seek(g)
    battle_starts(g)
    finish_trainer(g, True)
    outcome = g.u8(g.syms['gBattleOutcome'])
    said = back_on_the_map(g)
    assert outcome == 1 and g.flag(GONE) and not g.flag(CAUGHT) and mew_object(g) is None, (outcome, said)
    leave_interior(g)
    assert enter_interior(g) < NO_SCENE and mew_object(g) is None
    print(f'ok  PoxPostgame_Respawn brought MEW back at Lv.100 ({steps} steps to find); beating it sets GONE again', flush=True)

    respawn(g)
    leave_interior(g)
    assert enter_interior(g) >= SCENE and mew_xy(g) == (13, 14)
    assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', const('ITEM_POKE_BALL', 'items.h'), 20))
    give_item(g, const('ITEM_MASTER_BALL', 'items.h'), 1)
    seek(g)
    battle_starts(g)
    assert throw_ball(g) == 1
    for _ in range(3000):
        if g.flag(CAUGHT) and in_overworld(g) and idle(g):
            break
        g.tap(K.KEY_B, hold=1, wait=6)
    g.frame(60)
    g.write(g.syms['gBattleTypeFlags'], 0, 4)
    assert g.flag(CAUGHT) and not g.flag(GONE) and mew_object(g) is None
    shot(g, 'postgame_mew_caught')
    stride = g.sizes['gParties'] // 24
    party = [g.party_species(i) for i in range(g.u8(g.syms['gPartiesCount']))]
    where = 'sent to the PC (party full)'
    if SPECIES_MEW in party:
        level = g.u8(g.syms['gParties'] + party.index(SPECIES_MEW) * stride + stride - 16)
        assert level == 100, level
        where = f'in the party at Lv.{level}'
    print('    the caught MEW is', where, flush=True)
    for _ in range(2):                                 # caught is for good, respawn or not
        leave_interior(g)
        assert enter_interior(g) < NO_SCENE and mew_object(g) is None, 'a second MEW'
        respawn(g)
    assert g.flag(CAUGHT) and not g.flag(GONE)
    print('ok  MASTER BALL: CAUGHT set, GONE clear, MEW gone from the grass for good, respawn or not', flush=True)


def sail_home(g):
    leave_interior(g)
    walk_to(g, *ISLAND_ARRIVAL)
    g.clear_text()
    g.tap(K.KEY_DOWN, hold=2, wait=16)
    seen = []
    for _ in range(1500):
        g.tap(K.KEY_A, hold=2, wait=12)
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if at(g, PIER) and idle(g) and in_overworld(g):
            break
    g.frame(120)
    assert at(g, PIER) and here(g) == PIER_ARRIVAL, (g.describe(), seen)
    assert 'LAVENDER TOWN' in plain(seen), seen
    print('ok  walked interior -> dock; the island sailor sails back to LAVENDER\'s pier', flush=True)


def fuji_afterwards(g):
    g.warp(HOUSE, 4, 6)
    said = fuji(g)
    assert 'MEW chose to go with you' in said and bag(g, OLD_SEA_MAP) == 1, said
    g.flag(CAUGHT, False)
    g.flag(GONE, True)
    said = fuji(g)
    assert 'slipped away' in said and 'HALL OF FAME once more' in said, said
    g.flag(GONE, False)
    g.flag(CAUGHT, True)
    print('ok  FUJI afterwards: one line if MEW came along, another (back to the HALL OF FAME) if it got away', flush=True)


def emulator_checks():
    g = champion_fixture()
    before_the_hall_of_fame(g)
    fuji_confides(g)
    station_log(g)
    mansion(g)
    map_from_fuji(g)
    sail(g)
    island(g)
    sail_home(g)
    fuji_afterwards(g)


if __name__ == '__main__':
    static_checks()
    emulator_checks()
    print('PASS: postgame Mew questline', flush=True)
