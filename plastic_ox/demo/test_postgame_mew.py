#!/usr/bin/env python3
"""Postgame Mew questline (DR. FUJI, the last guardian), played in mGBA.

Static part: postgame_mew.install is idempotent; the maps carry the objects
and scripts the module declares; DR. FUJI stands on the only tile that leads
to the forest mouth; his party is the six the design names; Faraway Island
reads only the contract flags; every line is unique and fits the text box.

Emulator part, D-pad and A only once the fixture stands in place:

* before the Hall of Fame: FUJI is home with his main-story line, the cave
  guard gives the old closure line and blocks the mouth, nobody stands at the
  Mansion door, and the chart has no FARAWAY ISLAND even with a map in the BAG;
* Champion: the guard names BLAINE and CINNABAR and still blocks the mouth;
* BLAINE at the Mansion door (not in his gym) tells the story and gives the
  OLD SEA MAP once; save and reload;
* Lavender: FUJI is gone, the girl and the youngster say so and point south;
* the CAPTAIN recognises the chart; the ferry lands at (13,38); the sailor
  takes the player home again before FUJI is ever spoken to, and back;
* warping into the interior shows no MEW (no sequence break);
* DR. FUJI at (22,9): the long speech, then GROUDON (authored Lv. 70). A loss whites
  out with nothing lost; back on the island he gives the short line; a win
  sets FLAG_POX_PG_BEAT_DR_FUJI and he leaves; save and reload;
* MEW's opening scene and hide-and-seek, Lv. 100; run, respawn, beat, respawn,
  MASTER BALL (as before);
* home: FUJI is back with his new lines (and the MEW line if MEW is in the
  party), the two children say he is back, BLAINE is in his gym again;
* Cerulean: the guard has stepped aside, mentions the red cap, and the mouth
  leads into the cave; the CAPTAIN's line for a return trip.

Not covered here: the road from LAVENDER down to the pier (test_ferry.py),
RED and MEWTWO themselves (test_cerulean_cave.py), a blackout against MEW,
and cutting MEW's grass.
"""
import json
import re
import struct
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pox_fixtures  # noqa: E402
from pox_fixtures import ROOT, at, finish_trainer, game, save_reload, shot  # noqa: E402
from test_sudowoodo_v1 import (bag, battle_mon, const, give_item, in_battle, in_overworld, opcode,  # noqa: E402
                               run_code, settle, talk, throw_ball, wait_for_battle)
from test_region_walk import MAPS, current, pathfind  # noqa: E402
from walk_demo import step_toward  # noqa: E402
from walklib import K  # noqa: E402

sys.path.insert(0, str(ROOT / 'plastic_ox/alpha'))
import postgame_mew as M  # noqa: E402

pox_fixtures.SHOTS = ROOT / 'plastic_ox/demo/shots'
pox_fixtures.SHOTS.mkdir(parents=True, exist_ok=True)

HOUSE, TOWN, PIER = 'LavenderTown_VolunteerPokemonHouse_Frlg', 'LavenderTown_hns', 'PlasticOx_Harbor'
CINNABAR, GYM = 'CinnabarIsland_Frlg', 'CinnabarIsland_Gym_Frlg'
CERULEAN, CAVE = 'CeruleanCity_Frlg', 'MtSilver_1F_WaterfallRoom_hns'
F2, B1 = 'PokemonMansion_2F_Frlg', 'PokemonMansion_B1F_Frlg'
F1, F3 = 'PokemonMansion_1F_Frlg', 'PokemonMansion_3F_Frlg'
ENTRANCE, INTERIOR = 'FarawayIsland_Entrance', 'FarawayIsland_Interior'
PIER_ARRIVAL, ISLAND_ARRIVAL = (14, 10), (13, 38)
SCENE, NO_SCENE = 80, 10     # frames MEW's opening scene locks the player for (about 110), or doesn't
KEY = {'UP': K.KEY_UP, 'DOWN': K.KEY_DOWN, 'LEFT': K.KEY_LEFT, 'RIGHT': K.KEY_RIGHT}
SPECIES_MEW = const('SPECIES_MEW', 'species.h')
OLD_SEA_MAP = const('ITEM_OLD_SEA_MAP', 'items.h')
GOT_MAP, BEAT, MET = 'FLAG_POX_PG_GOT_OLD_SEA_MAP', 'FLAG_POX_PG_BEAT_DR_FUJI', 'FLAG_POX_PG_FUJI_MET'
CAUGHT, GONE = 'FLAG_POX_PG_CAUGHT_MEW', 'FLAG_POX_PG_GONE_MEW'
PARTY = ['Groudon', 'Lugia', 'Ho-Oh', 'Blissey', 'Forretress', 'Latias']


def load(name):
    return json.loads((ROOT / f'data/maps/{name}/map.json').read_text())


def island_reach(block=None):
    """Land tiles of the island entrance reachable on foot from the landing."""
    layout = next(l for l in json.loads((ROOT / 'data/layouts/layouts.json').read_text())['layouts']
                  if l.get('id') == 'LAYOUT_FARAWAY_ISLAND_ENTRANCE')
    data, w, h = (ROOT / layout['blockdata_filepath']).read_bytes(), layout['width'], layout['height']

    def land(x, y):
        if not (0 <= x < w and 0 <= y < h):
            return False
        v = struct.unpack_from('<H', data, 2 * (y * w + x))[0]
        return (v >> 10) & 3 == 0 and v >> 12 in (0, 3)
    seen, queue = {ISLAND_ARRIVAL}, deque([ISLAND_ARRIVAL])
    while queue:
        x, y = queue.popleft()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in seen and n != block and land(*n):
                seen.add(n)
                queue.append(n)
    return seen


def approach():
    """The tile next to DR. FUJI on the landing side, and the key that faces him."""
    reach = island_reach(M.FUJI_XY)
    x, y = M.FUJI_XY
    for (dx, dy), key in (((0, 1), 'UP'), ((-1, 0), 'RIGHT'), ((1, 0), 'LEFT')):
        if (x + dx, y + dy) in reach:
            return (x + dx, y + dy), key
    raise AssertionError('no way to DR. FUJI from the landing')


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

    house = load(HOUSE)
    fuji = [o for o in house['object_events'] if o['graphics_id'] == 'OBJ_EVENT_GFX_MR_FUJI']
    assert len(fuji) == 1 and fuji[0]['script'] == 'PoxPgMew_Fuji' and fuji[0]['flag'] == 'FLAG_POX_HIDE_HOUSE_FUJI'
    assert {'PoxPgMew_HouseGirl', 'PoxPgMew_HouseYoungster', 'PoxLavender_HouseBoy'} <= {o['script'] for o in house['object_events']}
    b1 = load(B1)
    signs = {(b['x'], b['y']): b.get('script') for b in b1['bg_events']}
    assert 'PoxPgMew_Records' not in signs.values() and signs[(21, 27)] == 'Pox_Archive3'
    assert [o['script'] for o in b1['object_events'][5:]] == ['PoxIsles_EnteiSage'] * 2
    f2 = {(b['x'], b['y']): b.get('script') for b in load(F2)['bg_events']}
    assert f2[M.LOG_XY] == 'PoxPgMew_StationLog' and f2[(25, 4)] == 'Pox_Archive1'
    door = [o for o in load(CINNABAR)['object_events'] if o.get('local_id') == 'LOCALID_POX_MANSION_BLAINE']
    assert len(door) == 1 and (door[0]['x'], door[0]['y'], door[0]['flag']) == (*M.BLAINE_XY, M.NPC_HIDE)
    leader = [o for o in load(GYM)['object_events'] if o['script'] == 'Pox_Blaine']
    assert len(leader) == 1 and leader[0]['flag'] == M.BLAINE_OUT
    guard = [o for o in load(CERULEAN)['object_events'] if o.get('local_id') == 'LOCALID_CERULEAN_CAVE_GUARD']
    assert len(guard) == 1 and (guard[0]['x'], guard[0]['y'], guard[0]['flag']) == (*M.GUARD_XY, '0')
    print('ok  static: FUJI and the two children run PoxPgMew scripts; BLAINE at the door, gym BLAINE hides on it; '
          'the cave guard never leaves; the records cabinet is gone, ENTEI and the FILES untouched', flush=True)

    island, dock = load(INTERIOR), load(ENTRANCE)
    assert len(island['object_events']) == 1
    mew = island['object_events'][0]
    assert mew['flag'] == M.HIDE and mew['movement_type'] == 'MOVEMENT_TYPE_COPY_PLAYER_OPPOSITE_IN_GRASS'
    assert mew['script'] == 'FarawayIsland_Interior_EventScript_Mew'
    sailor = [o for o in dock['object_events'] if o.get('local_id') == 'LOCALID_FARAWAY_ISLAND_SAILOR']
    assert len(sailor) == 1 and sailor[0]['script'] == 'PoxPostgame_Dock2'
    doctor = [o for o in dock['object_events'] if o.get('local_id') == 'LOCALID_POX_FARAWAY_FUJI']
    assert len(doctor) == 1 and (doctor[0]['x'], doctor[0]['y'], doctor[0]['flag']) == (*M.FUJI_XY, M.NPC_HIDE)
    assert doctor[0]['script'] == 'PoxPgMew_DrFuji' and doctor[0]['graphics_id'] == 'OBJ_EVENT_GFX_MR_FUJI'
    mouths = {(w['x'], w['y']) for w in dock['warp_events']}
    assert mouths & island_reach() and not mouths & island_reach(M.FUJI_XY), 'DR. FUJI does not close the way to the forest'
    assert ISLAND_ARRIVAL in island_reach(M.FUJI_XY) and approach()
    text = ''.join((ROOT / f'data/maps/{n}/scripts.inc').read_text() for n in (INTERIOR, ENTRANCE))
    text += (ROOT / 'src/faraway_island.c').read_text()
    for vanilla in ('FLAG_CAUGHT_MEW', 'FLAG_DEFEATED_MEW', 'FLAG_HIDE_MEW', 'FLAG_ARRIVED_ON_FARAWAY_ISLAND', 'LILYCOVE'):
        assert vanilla not in text, vanilla
    assert 'seteventmon SPECIES_MEW, 100\n' in text
    assert f'::\n\tgoto_if_unset {BEAT}, Common_EventScript_NopReturn\n' in text
    assert 'pox_pg_battle_result FLAG_POX_PG_CAUGHT_MEW, FLAG_POX_PG_GONE_MEW\n' in text
    assert 'FlagGet(FLAG_POX_PG_CAUGHT_MEW)' in text and 'FlagGet(FLAG_POX_PG_GONE_MEW)' in text
    print('ok  static: DR. FUJI stands on the only tile to the forest mouth; the interior is the vanilla hide-and-seek '
          'at Lv. 100 on BEAT/CAUGHT/GONE, no vanilla MEW flags left', flush=True)

    name, number = M.TRAINER
    assert f'#define {name} {number}\n' in (ROOT / 'include/constants/opponents.h').read_text()
    flags = (ROOT / 'include/constants/flags.h').read_text()
    header = (ROOT / 'include/constants/plastic_ox_flags.h').read_text()
    offset = re.search(rf'#define {BEAT} \(POX_EXT_FLAGS_START \+ (\d+)\)', header)[1]
    assert f'(id) == {number}) ? (POX_EXT_FLAGS_START + {offset})' in flags, 'TRAINER_FLAG does not map DR. FUJI to BEAT'
    block = re.search(rf'=== {name} ===\n(.*?)(?=\n=== |\Z)', (ROOT / 'src/data/trainers.party').read_text(), re.S)[1]
    assert 'Name: DR. FUJI\n' in block and 'Pic: Mr Fuji Frlg\n' in block
    assert (ROOT / 'graphics/trainers/front_pics/mr_fuji_frlg.png').exists()
    assert re.findall(r'^([A-Z][\w-]+)(?: \(F\))? @ ', block, re.M) == PARTY, block
    assert f'case {name}:' in (ROOT / 'src/plastic_ox_battle_music.c').read_text()
    print(f'ok  static: {name} = {number}, its trainer flag is {BEAT}, party {PARTY}', flush=True)

    inc = (ROOT / M.INC).read_text()
    strings = re.findall(r'^\w+::\n\t\.string "(.*)\$"', inc, re.M)
    assert len(strings) == sum(len(M.parts(label)) for label in M.LINES) == len(set(strings))
    for body in strings:
        assert len(body) <= M.BOX_LIMIT, body      # one box is one gStringVar4 string
        for line in re.split(r'\\[npl]', body):
            assert len(line.replace('{PLAYER}', 'PLAYERX')) <= 36, line
    for label, body in M.LINES.items():
        if label.startswith('Fuji'):
            assert '!' not in body, label    # FUJI keeps his voice down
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
    give_item(g, const('ITEM_SECRET_KEY', 'items.h'), 1)
    give_item(g, const('ITEM_SS_TICKET', 'items.h'), 1)
    return g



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



def absent(g, direction):
    """Nobody answers from the tile the player faces."""
    return not press(g, direction)


def guard(g):
    """Stand under the cave mouth, talk north, then try to walk in. Returns (texts, entered)."""
    g.warp(CERULEAN, M.GUARD_XY[0], M.GUARD_XY[1] + 1)
    said = ''
    if not g.flag(BEAT):
        said = say(g, 'UP')
    else:
        g.warp(CERULEAN, M.GUARD_ASIDE[0], M.GUARD_ASIDE[1] + 1)
        said = say(g, 'UP')
        g.warp(CERULEAN, M.GUARD_XY[0], M.GUARD_XY[1] + 1)
    for _ in range(6):
        g.tap(K.KEY_UP, hold=20, wait=20)
        if at(g, CAVE):
            g.frame(200)
            return said, True
    return said, False


def talk_into_battle(g, direction):
    settle(g)
    g.clear_text()
    g.tap(KEY[direction], hold=2, wait=16)
    seen = []
    for _ in range(2500):
        if in_battle(g):
            break
        g.tap(K.KEY_A, hold=2, wait=8)
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
    assert in_battle(g), ('no battle', seen[-2:])
    assert wait_for_battle(g), 'no action menu'
    return plain(seen)


def after_battle(g):
    """Drive the script that resumes after a won trainer battle; returns its text."""
    seen, quiet = [], 0
    for _ in range(4000):
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if in_overworld(g) and idle(g):
            quiet += 1
            if quiet > 30:
                break
            g.frame(2)
            continue
        quiet = 0
        g.tap(K.KEY_A, hold=1, wait=4)
    assert in_overworld(g) and idle(g), ('the script never ended', seen[-2:])
    g.write(g.syms['gBattleTypeFlags'], 0, 4)
    return plain(seen)


def quiet_walks(g):
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)


def before_the_hall_of_fame(g):
    assert not g.flag('FLAG_SYS_GAME_CLEAR')
    g.warp(HOUSE, 4, 6)
    said = fuji(g)
    assert 'EEVEE seems lighter' in said and 'MEW' not in said and 'HALL OF FAME' not in said, said
    said, entered = guard(g)
    assert 'HALL OF FAME' in said and 'CINNABAR' not in said and not entered, (said, entered)
    g.warp(CINNABAR, M.BLAINE_XY[0], M.BLAINE_XY[1] + 1)
    assert absent(g, 'UP'), 'BLAINE is at the Mansion before the Hall of Fame'
    give_item(g, OLD_SEA_MAP, 1)                      # even with the map: no sailing before the Hall of Fame
    g.warp(PIER, *PIER_ARRIVAL)
    islands, said = captain(g, pick_island=True)
    assert islands == 0 and 'stays tied up' in said and at(g, PIER), (islands, said)
    assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', OLD_SEA_MAP, 1)) and bag(g, OLD_SEA_MAP) == 0
    print('ok  before the Hall of Fame: FUJI is home, the guard gives the old line and blocks the mouth, '
          'nobody at the Mansion door, no FARAWAY ISLAND on the chart', flush=True)


def champion(g):
    g.flag('FLAG_SYS_GAME_CLEAR', True)
    g.setvar(int(re.search(r'#define VAR_POX_MOM_STATE\s+(0x[0-9A-Fa-f]+)', (ROOT / 'include/constants/vars.h').read_text())[1], 16), 1)
    g.warp(PIER, *PIER_ARRIVAL)
    islands, said = captain(g, pick_island=True)
    assert islands == 0 and 'stays tied up' in said and at(g, PIER), (islands, said)
    g.warp(HOUSE, 4, 6)
    said = fuji(g)
    assert 'EEVEE seems lighter' in said and 'island' not in said, said
    print('ok  Champion without the OLD SEA MAP: FUJI is still home, the chart still has no FARAWAY ISLAND', flush=True)


def breadcrumb(g):
    said, entered = guard(g)
    for phrase in ('becoming the CHAMPION', 'former researcher', 'BLAINE on CINNABAR ISLAND'):
        assert phrase in said, (phrase, said)
    assert not entered and at(g, CERULEAN), g.describe()
    shot(g, 'postgame_mew_guard')
    print('ok  Champion at Cerulean Cave: the guard names BLAINE on CINNABAR and still blocks the mouth', flush=True)


def blaine(g):
    g.warp(GYM, 5, 5)
    assert absent(g, 'UP'), 'BLAINE is in his gym while he should be at the Mansion'
    g.warp(CINNABAR, M.BLAINE_XY[0], M.BLAINE_XY[1] + 1)
    shot(g, 'postgame_mew_blaine')
    said = say(g, 'UP', max_taps=900)
    for phrase in ('I was hoping you would come by', 'GIOVANNI', 'we called him DR. FUJI', 'CERULEAN CAVE',
                   'kept it hidden for many years', 'Take it to LAVENDER TOWN'):
        assert phrase in said, (phrase, said)
    assert g.flag(GOT_MAP) and bag(g, OLD_SEA_MAP) == 1
    said = say(g, 'UP')
    assert "wouldn't have parted with it" in said and bag(g, OLD_SEA_MAP) == 1, said
    save_reload(g)
    quiet_walks(g)
    assert at(g, CINNABAR) and g.flag(GOT_MAP) and bag(g, OLD_SEA_MAP) == 1, g.describe()
    said = say(g, 'UP')
    assert "wouldn't have parted with it" in said and bag(g, OLD_SEA_MAP) == 1, said
    print('ok  BLAINE at the Mansion door (gym empty): the story, the OLD SEA MAP once, the same after save and reload', flush=True)


def lavender_away(g):
    g.warp(HOUSE, 4, 6)
    walk_to(g, 3, 4)
    assert absent(g, 'UP'), 'FUJI is home and on the island at once'
    walk_to(g, 7, 3)
    said = say(g, 'UP')
    assert 'restless' in said and 'one last time' in said and 'MEW' not in said, said
    walk_to(g, 4, 5)
    said = say(g, 'LEFT')
    assert 'chartered a boat south of town' in said and 'CAPTAIN' in said and 'MEW' not in said, said
    print('ok  Lavender with the map: FUJI is gone; the girl says he left, the youngster points at the boat', flush=True)


def sail(g, line):
    g.warp(PIER, *PIER_ARRIVAL)       # the road down from town is test_ferry.py's
    islands, said = captain(g, pick_island=True)
    assert islands == 1 and line in said, (islands, said)
    assert at(g, ENTRANCE) and here(g) == ISLAND_ARRIVAL, g.describe()
    assert bag(g, OLD_SEA_MAP) == 1, 'the map was taken'


def sail_home(g):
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


def first_landing(g):
    g.warp(PIER, *PIER_ARRIVAL)
    islands, said = captain(g, pick_island=False)
    assert islands == 1 and 'stays tied up' in said and at(g, PIER), (islands, said)
    sail(g, 'very same coordinates')
    shot(g, 'postgame_mew_island_dock')
    walk_to(g, 3, 33)
    said = say(g, 'UP')
    assert 'let it be someone kind' in said, said
    sail_home(g)
    assert not g.flag(MET) and not g.flag(BEAT)
    sail(g, 'very same coordinates')
    print('ok  the CAPTAIN knows the chart; landed at (13,38), read the notice, sailed home without meeting FUJI, and back', flush=True)


def sealed(g):
    g.warp(INTERIOR, 12, 18)
    g.frame(200)
    assert idle(g) and mew_object(g) is None, 'MEW is there before DR. FUJI is beaten'
    g.warp(ENTRANCE, *ISLAND_ARRIVAL)
    print('ok  placed inside the forest by the fixture: no MEW and no opening scene before DR. FUJI is beaten', flush=True)


def lose(g):
    tile, key = approach()
    walk_to(g, *tile)
    shot(g, 'postgame_mew_dr_fuji')
    said = talk_into_battle(g, key)
    for phrase in ('BLAINE gave you the map', 'I was a researcher', 'MEWTWO had survived', 'seal the entrance',
                   'my companions never abandoned me', 'one last time'):
        assert phrase in said, (phrase, said)
    foe = battle_mon(g, 1)
    # Authored at Lv. 70; trainers never fall below the player's highest level (src/battle_main.c).
    assert foe['species'] == const('SPECIES_GROUDON', 'species.h') and foe['level'] >= 70, foe
    assert foe['ivs'] == [31, 31, 30, 31, 31, 30], foe      # HP Atk Def Spe SpA SpD: Hidden Power Ghost
    shot(g, 'postgame_mew_dr_fuji_battle')
    finish_trainer(g, False)
    assert not at(g, ENTRANCE) and not g.flag(BEAT) and g.flag(MET) and bag(g, OLD_SEA_MAP) == 1, g.describe()
    print(f'ok  DR. FUJI tells his story and leads GROUDON (Lv.{foe["level"]}, Hidden Power Ghost IVs); losing whites out with the map kept and nothing set but MET', flush=True)
    return foe


def win(g):
    assert settle(g, 2000), 'the whiteout script never ended'      # the whiteout has healed the party
    sail(g, 'very same coordinates')
    tile, key = approach()
    walk_to(g, *tile)
    said = talk_into_battle(g, key)
    assert 'You came back' in said and 'I was a researcher' not in said, said
    finish_trainer(g, True)
    said = after_battle(g)
    for phrase in ('battle alongside my old friends', 'MEW lives just beyond here', 'you may enter CERULEAN CAVE',
                   'it never asked to be created'):
        assert phrase in said, (phrase, said)
    assert g.flag(BEAT) and at(g, ENTRANCE), g.describe()
    save_reload(g)
    quiet_walks(g)
    assert at(g, ENTRANCE) and g.flag(BEAT) and g.flag(GOT_MAP), g.describe()
    walk_to(g, M.FUJI_XY[0], M.FUJI_XY[1] - 1)       # straight over the tile he stood on
    print('ok  back after the loss: the short line, the win sets BEAT, FUJI speaks and leaves; '
          'saved, reloaded, and walked over his tile', flush=True)


def mew(g):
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
    # Fixture: free the sixth party slot so the caught MEW travels with the player.
    stride = g.sizes['gParties'] // 24
    if g.u8(g.syms['gPartiesCount']) == 6:
        for off in range(0, stride, 4):
            g.write(g.syms['gParties'] + 5 * stride + off, 0, 4)
        g.write(g.syms['gPartiesCount'], 5)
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


def home(g):
    leave_interior(g)
    sail_home(g)
    g.warp(HOUSE, 4, 6)
    said = fuji(g)
    for phrase in ('good to see that island again', 'made peace with it', 'you may enter CERULEAN CAVE'):
        assert phrase in said, (phrase, said)
    party = [g.party_species(i) for i in range(g.u8(g.syms['gPartiesCount']))]
    if SPECIES_MEW in party:
        assert 'my old friend' in said and "haven't changed at all" in said, said
        g.write(g.syms['gParties'] + party.index(SPECIES_MEW) * (g.sizes['gParties'] // 24), 0, 4)   # personality 0 breaks the checksum:
        g.write(g.syms['gPartiesCount'], len(party) - 1)                                             # MEW is out of the party
        said = fuji(g)
    assert 'my old friend' not in said, said
    g.flag(CAUGHT, False)
    g.flag(GONE, True)
    said = fuji(g)
    assert 'slipped away' in said and 'HALL OF FAME once more' in said, said
    g.flag(GONE, False)
    g.flag(CAUGHT, True)
    walk_to(g, 7, 3)
    girl = say(g, 'UP')
    walk_to(g, 4, 5)
    boy = say(g, 'LEFT')
    assert 'sand in his shoes' in girl and 'back from his trip' in boy, (girl, boy)
    print('ok  sailed home: FUJI is back with his new lines' + (', greets MEW when it is in the party' if SPECIES_MEW in party else '')
          + ', has the HALL OF FAME hint when it got away, and the children say he is home', flush=True)
    g.warp(CINNABAR, M.BLAINE_XY[0], M.BLAINE_XY[1] + 1)
    assert absent(g, 'UP'), 'BLAINE is still at the Mansion door'
    g.warp(GYM, 5, 5)
    assert not absent(g, 'UP'), 'BLAINE is not back in his gym'
    settle(g)
    print('ok  CINNABAR afterwards: nobody at the Mansion door, BLAINE answers in his gym', flush=True)


def cave(g):
    said, entered = guard(g)
    for phrase in ('word from DR. FUJI', "free to enter", 'red cap', 'Be careful in there'):
        assert phrase in said, (phrase, said)
    assert entered and at(g, CAVE), g.describe()
    shot(g, 'postgame_mew_cave')
    print('ok  Cerulean Cave: the guard has stepped aside, mentions the red cap, and the mouth leads inside', flush=True)


def revisit(g):
    sail(g, 'older than my boat')
    walk_to(g, M.FUJI_XY[0], M.FUJI_XY[1] - 1)
    assert enter_interior(g) < NO_SCENE and mew_object(g) is None
    print('ok  FARAWAY ISLAND again: the CAPTAIN\'s ordinary line, no FUJI on the path, no second MEW', flush=True)


def emulator_checks():
    g = champion_fixture()
    before_the_hall_of_fame(g)
    champion(g)
    breadcrumb(g)
    station_log(g)
    blaine(g)
    lavender_away(g)
    first_landing(g)
    sealed(g)
    lose(g)
    win(g)
    mew(g)
    home(g)
    cave(g)
    revisit(g)


if __name__ == '__main__':
    static_checks()
    emulator_checks()
    print('PASS: postgame Mew questline', flush=True)
