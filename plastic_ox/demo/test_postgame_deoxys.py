#!/usr/bin/env python3
"""Postgame DEOXYS questline, played in mGBA with the D-pad and the A button.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_postgame_deoxys.py [static|before|quest|formes|all]

before: a seven-badge player gets only the scientist's foreshadowing, finds no
  fragment in Meteor Falls, and the CAPTAIN does not list BIRTH ISLAND even
  with an AURORA TICKET in the BAG.
quest: one Champion's trip. Space Center (walked in from MOSSDEEP CITY) ->
  Meteor Falls on foot from ROUTE 115, no field move -> Space Center analysis
  and the AURORA TICKET -> the pier -> BIRTH ISLAND -> the triangle puzzle ->
  a Lv. 100 DEOXYS. Run, then win (both set GONE and empty the island),
  PoxPostgame_Respawn brings it back at Lv. 100, catching it sets CAUGHT for
  good, the sailor sails home. Also: a save that already holds the fragment
  flag goes straight to the analysis.
formes: the Space Center rig. Species and stats change; everything else on the
  POKeMON is byte-identical; cancel, no DEOXYS, two DEOXYS (party screen),
  a non-DEOXYS pick, save/reload and a real PC deposit/withdraw.

Setup writes emulator RAM only (flags, party, position); never ROM or saves.
"""
import json
import re
import struct
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'alpha'))
import pox_fixtures  # noqa: E402
from pox_fixtures import ROOT, at, finish_trainer, game, save_reload, shot as _shot  # noqa: E402
from test_frontier import champion, drive, idle  # noqa: E402
from test_ferry import here, native, said, step_into, talk, walk_to  # noqa: E402
from test_sudowoodo_v1 import (bag, battle_mon, const, give_item, in_battle, in_overworld,  # noqa: E402
                               opcode, run_code, settle, throw_ball, wait_for_battle)
from test_region_walk import current  # noqa: E402
from test_tin_tower import visible  # noqa: E402
from walklib import K  # noqa: E402
import postgame_deoxys as quest_module  # noqa: E402

pox_fixtures.SHOTS = ROOT / 'plastic_ox/demo/shots'
pox_fixtures.SHOTS.mkdir(parents=True, exist_ok=True)

CITY, LAB1, LAB2 = 'MossdeepCity', 'MossdeepCity_SpaceCenter_1F', 'MossdeepCity_SpaceCenter_2F'
ROUTE, FALLS = 'Route115', 'MeteorFalls_1F_1R'
PIER, HARBOR, ISLAND = 'PlasticOx_Harbor', 'BirthIsland_Harbor', 'BirthIsland_Exterior'
CENTER = 'MossdeepCity_PokemonCenter_1F'
ARRIVAL = (14, 10)
QUEST, FRAGMENT, TICKET = 'FLAG_POX_PG_DEOXYS_QUEST', 'FLAG_POX_PG_GOT_METEOR_FRAGMENT', 'FLAG_POX_PG_GOT_AURORA_TICKET'
CAUGHT, GONE = 'FLAG_POX_PG_CAUGHT_DEOXYS', 'FLAG_POX_PG_GONE_DEOXYS'
ITEM = lambda name: const('ITEM_' + name, 'items.h')
SPECIES = lambda name: const('SPECIES_' + name, 'species.h')
FORMES = [SPECIES('DEOXYS_NORMAL'), SPECIES('DEOXYS_ATTACK'), SPECIES('DEOXYS_DEFENSE'), SPECIES('DEOXYS_SPEED')]
MOVES = [const('MOVE_' + m, 'moves.h') for m in quest_module.MOVES]
# src/field_specials.c: sDeoxysRockCoords and sStoneMaxStepCounts.
ROCK = [(15, 12), (11, 14), (15, 8), (19, 14), (12, 11), (18, 11), (15, 14), (11, 14), (19, 14), (15, 15), (15, 10)]
LIMIT = [4, 8, 8, 8, 4, 4, 4, 6, 3, 3]
VAR_ROCK_LEVEL = 0x4035
DIRS = {(0, -1): K.KEY_UP, (0, 1): K.KEY_DOWN, (-1, 0): K.KEY_LEFT, (1, 0): K.KEY_RIGHT}


def shot(g, name):
    _shot(g, 'postgame_deoxys_' + name)


def load(name):
    return json.loads((ROOT / f'data/maps/{name}/map.json').read_text())


def local_id(name, wanted):
    return next(i + 1 for i, o in enumerate(load(name)['object_events']) if o.get('local_id') == wanted)


FRAGMENT_OBJ = local_id(FALLS, 'LOCALID_POX_METEOR_FRAGMENT')
TRIANGLE_OBJ = local_id(ISLAND, 'LOCALID_BIRTH_ISLAND_EXTERIOR_ROCK')
DEOXYS_OBJ = local_id(ISLAND, 'LOCALID_BIRTH_ISLAND_DEOXYS')


# ------------------------------------------------------------------ static
def static_checks():
    tree = {}
    read = lambda p: tree[p] if p in tree else ((ROOT / p).read_text() if (ROOT / p).exists() else '')
    quest_module.install(read, tree.__setitem__)
    stale = [p for p, body in tree.items() if (ROOT / p).read_text() != body]
    assert not stale, ('postgame_deoxys.install is not applied / not idempotent', stale)
    again = dict(tree)
    quest_module.install(read, tree.__setitem__)
    assert tree == again
    inc = (ROOT / quest_module.INC).read_text()
    strings = re.findall(r'^\w+::\n\t\.string "(.*)\$"', inc, re.M)
    assert len(strings) == len(set(strings)), 'two lines share their text'
    for body in strings:
        for line in re.split(r'\\[npl]', body):
            assert len(line) <= 36, line
    island = (ROOT / f'data/maps/{ISLAND}/scripts.inc').read_text()
    for dead in ('FLAG_BATTLED_DEOXYS', 'FLAG_DEFEATED_DEOXYS', 'FLAG_HIDE_DEOXYS', 'FLAG_HIDE_BIRTH_ISLAND',
                 'FLAG_MAP_SCRIPT_CHECKED_DEOXYS', ', 30\n'):
        assert dead not in island + json.dumps(load(ISLAND)), dead
    assert f'seteventmon SPECIES_DEOXYS_NORMAL, 100' in island and f'pox_pg_battle_result {CAUGHT}, {GONE}' in island
    lab = [o for o in load(LAB2)['object_events'] if o['script'] == quest_module.LAB_SCRIPT]
    assert len(lab) == 1, 'one signal scientist'
    falls = [o for o in load(FALLS)['object_events'] if o['script'] == 'PoxDeoxys_Fragment']
    assert len(falls) == 1 and falls[0]['flag'] == quest_module.FRAGMENT_HIDE, 'one fragment'
    assert [o['script'] for o in load('MeteorFalls_B1F_2R')['object_events']].count('PoxMeteorFalls_JirachiSage') == 2
    print(f'ok  static: install applied and idempotent, {len(strings)} unique lines <= 36 chars, '
          'island on contract flags at Lv. 100, one scientist, one fragment, JIRACHI chamber untouched', flush=True)


# ------------------------------------------------------------------ helpers
def plain(texts):
    return ' '.join(' '.join(re.sub(r'\{\w+\}|<\w+>', ' ', t.replace("\\'", "'")).split()) for t in texts)


def party(g, species_levels):
    """Replace the party. No HM move anywhere: the quest must not need one."""
    native(g, 'ZeroPlayerPartyMons')
    for slot, (species, level) in enumerate(species_levels):
        native(g, 'ScrCmd_createmon', struct.pack('<BBHHI', 0, slot, species, level, 0))
    native(g, 'CalculatePlayerPartyCount')
    assert g.u8(g.syms['gPartiesCount']) == len(species_levels), 'fixture party'


def mon_addr(g, slot):
    return g.syms['gParties'] + slot * (g.sizes['gParties'] // 24)


def snapshot(g, addr, in_party=True):
    """Decode one POKeMON. 'rest' is every stored byte except the species bits,
    the checksum and (party only) the derived stats: header, the four decrypted
    substructs (exp, moves, PP, EVs, IVs, held item, ability, met data...)."""
    pid, ot = g.u32(addr), g.u32(addr + 4)
    header = bytes(g.u8(addr + i) for i in range(32))
    words = [g.u32(addr + 32 + 4 * i) ^ pid ^ ot for i in range(12)]
    growth = 3 * g.u8(g.syms['sSubstructOffsets'] + pid % 24)
    species = words[growth] & 2047
    words[growth] &= ~2047
    out = dict(species=species, pid=pid, ot=ot, checksum=header[28:30],
               rest=header[:28] + header[30:] + struct.pack('<12I', *words))
    if in_party:
        out.update(status=g.u32(addr + 80), level=g.u8(addr + 84), hp=g.u16(addr + 86),
                   stats=[g.u16(addr + 88 + 2 * i) for i in range(6)])   # maxHP atk def spe spa spd
    return out


def party_species(g):
    return [snapshot(g, mon_addr(g, i))['species'] for i in range(g.u8(g.syms['gPartiesCount']))]


def box_species(g):
    storage = g.u32(g.syms['gPokemonStoragePtr']) + 4
    return [snapshot(g, storage + 80 * i, False)['species'] for i in range(30 * 14)
            if g.u8(storage + 80 * i + 19) & 7 == 2]


def deoxys_count(g):
    return sum(s in FORMES for s in party_species(g) + box_species(g))


def menu(g, index, cancel=False):
    """Pick an entry of the open scrolling multichoice (or press B)."""
    for _ in range(600):
        if g.task('Task_HandleScrollingMultichoiceInput'):
            break
        g.tap(K.KEY_A, hold=1, wait=6)
    assert g.task('Task_HandleScrollingMultichoiceInput'), 'no menu'
    g.frame(20)
    for _ in range(index):
        g.tap(K.KEY_DOWN, hold=2, wait=12)
    g.tap(K.KEY_B if cancel else K.KEY_A, hold=2, wait=12)


def gone(g, task):
    for _ in range(300):
        if not g.task(task):
            return
        g.frame(2)
    raise AssertionError(('prompt did not close', task))


def converse(g, key, picks=(), until=idle, taps=900, snap=None):
    """Talk; each pick is ('yes'|'no'|('menu', n)|('menu', 'B')|('party', slot)|('party', 'B'))."""
    g.clear_text()
    g.tap(key, hold=2, wait=10)
    seen, picks, quiet = [], list(picks), 0
    for _ in range(taps):
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
            quiet = 0
            if snap and snap[0] in plain([t]):
                g.frame(50)
                shot(g, snap[1])
                snap = None
        if picks and picks[0] in ('yes', 'no') and g.task('Task_HandleYesNoInput'):
            g.frame(10)
            g.tap(K.KEY_A if picks.pop(0) == 'yes' else K.KEY_B, hold=2, wait=12)
            gone(g, 'Task_HandleYesNoInput')
        elif picks and picks[0][0] == 'menu' and g.task('Task_HandleScrollingMultichoiceInput'):
            what = picks.pop(0)[1]
            menu(g, 0 if what == 'B' else what, cancel=what == 'B')
            gone(g, 'Task_HandleScrollingMultichoiceInput')
        elif picks and picks[0][0] == 'party' and g.task('Task_HandleChooseMonInput'):
            what = picks.pop(0)[1]
            g.frame(40)
            if what == 'B':
                g.tap(K.KEY_B, hold=2, wait=20)
            else:
                for _ in range(what):
                    g.tap(K.KEY_DOWN, hold=2, wait=12)
                assert g.u8(g.syms['gPartyMenu'] + 9) == what, 'party cursor'
                g.tap(K.KEY_A, hold=2, wait=20)
            gone(g, 'Task_HandleChooseMonInput')
        elif picks and picks[0][0] == 'menu' and quiet < 15:
            # A menu opens by itself after its prompt; an A pressed on the frame it
            # appears would take its first entry. Only press A at a text box that waits.
            g.frame(7)
            quiet += 1
        else:
            g.tap(K.KEY_A, hold=1, wait=6)
            quiet = 0
        if not picks and until(g) and in_overworld(g):
            g.frame(40)
            return plain(seen)
    shot(g, 'converse_timeout')
    raise AssertionError(('conversation did not end', seen[-3:], picks))


def into_lab(g):
    """MOSSDEEP CITY street -> Space Center 1F -> the stairs -> beside the scientist on 2F."""
    g.warp(CITY, 64, 17)
    settle(g)
    walk_to(g, 64, 16)
    step_into(g, K.KEY_UP, LAB1)
    walk_to(g, 13, 2)
    step_into(g, K.KEY_UP, LAB2)
    walk_to(g, 4, 6)


def scientist(g, picks=(), snap=None):
    assert at(g, LAB2) and here(g) == (4, 6), g.describe()
    return converse(g, K.KEY_RIGHT, picks, snap=snap)


def into_falls(g):
    g.warp(ROUTE, 27, 39)
    settle(g)
    walk_to(g, 27, 38)
    step_into(g, K.KEY_UP, FALLS)
    walk_to(g, 12, 22)


def out_of_falls(g):
    walk_to(g, 6, 38)
    step_into(g, K.KEY_DOWN, ROUTE)


def captain(g, pick):
    """Second entry of the CAPTAIN's chart: BIRTH ISLAND when listed, else STAY ASHORE."""
    g.warp(PIER, 14, 8)
    settle(g)
    walk_to(g, *ARRIVAL)
    return converse(g, K.KEY_DOWN, [('menu', pick)], taps=1500)


def run_script(g, label):
    assert run_code(g, opcode(g, 'call') + struct.pack('<I', g.syms[label])), label


# ------------------------------------------------------------------ before
def before_hall_of_fame():
    g = game()
    for n in range(1, 8):
        g.flag(f'FLAG_BADGE{n:02}_GET', True)
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.flag('FLAG_POX_HIDE_LAVENDER_SNORLAX', True)
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    assert not g.flag('FLAG_SYS_GAME_CLEAR')
    into_lab(g)
    said_ = scientist(g, snap=('fuzzy again', 'foreshadow'))
    assert 'fuzzy again' in said_ and "Rocks don't transmit" in said_ and 'METEOR FALLS' in said_, said_
    assert 'CHAMPION' not in said_ and not g.flag(QUEST)
    assert scientist(g) == said_ and not g.flag(QUEST)
    print('ok  before the Hall of Fame: the 2F scientist only foreshadows (fuzzy pictures, a pulse from METEOR FALLS)', flush=True)

    g.flag(QUEST, True)             # even a stray quest flag must not open it before the Hall of Fame
    into_falls(g)
    assert FRAGMENT_OBJ not in visible(g), visible(g)
    g.tap(K.KEY_UP, hold=12, wait=20)
    assert here(g) == (12, 21), ('fragment tile should be empty floor', here(g))
    assert bag(g, ITEM('METEORITE')) == 0 and not g.flag(FRAGMENT)
    g.flag(QUEST, False)
    print('ok  before the Hall of Fame: no fragment in Meteor Falls, its tile is plain floor', flush=True)

    give_item(g, ITEM('SS_TICKET'))
    give_item(g, ITEM('AURORA_TICKET'))
    said_ = captain(g, 1)
    assert at(g, PIER) and here(g) == ARRIVAL and 'AURORA' not in said_, (said_, g.describe())
    print('ok  before the Hall of Fame: the CAPTAIN does not list BIRTH ISLAND, even with an AURORA TICKET', flush=True)


# ------------------------------------------------------------------ puzzle
def island_grid(g):
    info = g.mapheader_info()
    return {(x, y) for x in range(info['w']) for y in range(info['h']) if not g.collision_at(x, y)[0]}


def shortest(open_tiles, start, goal, blocked):
    prev, todo = {start: None}, deque([start])
    while todo:
        p = todo.popleft()
        if p == goal:
            path = []
            while p is not None:
                path.append(p)
                p = prev[p]
            return path[::-1]
        for d in DIRS:
            n = (p[0] + d[0], p[1] + d[1])
            if n in open_tiles and n != blocked and n not in prev:
                prev[n] = p
                todo.append(n)
    return None


def plan(open_tiles, start):
    """A standing tile beside each rock position, every leg within its step limit."""
    def search(level, pos):
        if level == len(ROCK):
            return []
        rock = ROCK[level]
        for d in DIRS:
            stand = (rock[0] - d[0], rock[1] - d[1])
            path = shortest(open_tiles, pos, stand, rock) if stand in open_tiles else None
            if path is None or (level and len(path) - 1 > LIMIT[level - 1]):
                continue
            rest = search(level + 1, stand)
            if rest is not None:
                return [(path, DIRS[d])] + rest
        return None
    return search(0, start)


def step(g, to):
    x, y = here(g)
    key = DIRS[(to[0] - x, to[1] - y)]
    for _ in range(4):
        g.tap(key, hold=12, wait=14)
        if here(g) == to:
            return
    raise AssertionError(('step failed', (x, y), to, here(g)))


def solve_triangle(g):
    """Walk the original eleven-touch solution; returns in the DEOXYS battle."""
    assert at(g, ISLAND), g.describe()
    legs = plan(island_grid(g), here(g))
    assert legs, 'no solution inside the step limits'
    for level, (path, facing) in enumerate(legs):
        for tile in path[1:]:
            step(g, tile)
        assert TRIANGLE_OBJ in visible(g), ('triangle missing', level, visible(g))
        g.tap(facing, hold=4, wait=12)
        assert here(g) == path[-1], ('walked into the rock', level)
        if level == 0:
            shot(g, 'triangle')
        g.tap(K.KEY_A, hold=2, wait=10)
        if level < len(ROCK) - 1:
            for _ in range(400):
                g.frame(4)
                if idle(g):
                    break
            assert g.var(VAR_ROCK_LEVEL) == level + 1, ('puzzle reset', level, g.var(VAR_ROCK_LEVEL))
    shown = 0
    for _ in range(3000):
        g.frame(2)
        shown += DEOXYS_OBJ in visible(g)
        if shown == 60:
            shot(g, 'appears')
        if in_battle(g):
            break
    assert in_battle(g) and wait_for_battle(g), 'solving the triangle did not start the battle'
    foe = battle_mon(g, 1)
    assert foe['species'] == FORMES[0] and foe['level'] == 100, foe
    assert foe['moves'] == MOVES, (foe['moves'], MOVES)
    enemy = snapshot(g, g.syms['gParties'] + 6 * (g.sizes['gParties'] // 24))
    assert enemy['species'] == FORMES[0] and enemy['level'] == 100, enemy
    return foe


def harbor_to_island(g):
    assert at(g, HARBOR), g.describe()
    walk_to(g, 8, 3)
    step_into(g, K.KEY_UP, ISLAND)
    walk_to(g, 15, 20)


def island_to_harbor(g):
    walk_to(g, 15, 23)
    step_into(g, K.KEY_DOWN, HARBOR)


def island_is_empty(g):
    """Walk up to where the triangle starts: nothing there, nothing to press."""
    walk_to(g, 15, 13)
    assert not {TRIANGLE_OBJ, DEOXYS_OBJ} & visible(g), visible(g)
    g.clear_text()
    g.tap(K.KEY_UP, hold=4, wait=10)
    g.tap(K.KEY_A, hold=2, wait=30)
    assert idle(g) and not in_battle(g)
    walk_to(g, 15, 12)       # the triangle's own tile is free floor


def boost(g):
    """The player's side cannot lose or be outrun; the battle itself is real."""
    lay = [g.u32(g.syms['gMetamonTestLayout'] + i * 4) for i in range(16)]
    mon = g.syms['gBattleMons']
    for off in range(2, 12, 2):
        g.write(mon + off, 9999, 2)


def flee(g):
    for _ in range(40):
        if not in_battle(g):
            break
        if g.controller('HandleInputChooseAction'):
            boost(g)
            g.write(g.syms['gActionSelectionCursor'], 3)
            g.tap(K.KEY_A, hold=1, wait=2)
        for _ in range(400):
            g.tap(K.KEY_B, hold=1, wait=3)
            if not in_battle(g) or g.controller('HandleInputChooseAction'):
                break
    assert not in_battle(g), 'could not flee'
    assert g.u8(g.syms['gBattleOutcome']) == 4, g.u8(g.syms['gBattleOutcome'])   # B_OUTCOME_RAN


def after_battle(g):
    texts = drive(g, lambda g: idle(g) and in_overworld(g), taps=900)
    g.frame(60)
    g.write(g.syms['gBattleTypeFlags'], 0, 4)
    return plain(texts)


# ------------------------------------------------------------------ quest
def questline():
    g = champion()
    g.flag('FLAG_POX_HIDE_LAVENDER_SNORLAX', True)
    g.flag('FLAG_POX_STORY_SPACE_CENTER', True)
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    party(g, [(SPECIES('MACHAMP'), 100)])
    give_item(g, ITEM('SS_TICKET'))

    said_ = captain(g, 1)
    assert at(g, PIER) and 'AURORA' not in said_, said_
    print('ok  Champion without the AURORA TICKET: BIRTH ISLAND is not on the chart', flush=True)

    # 2. the request
    into_lab(g)
    said_ = scientist(g, snap=("You're the CHAMPION", 'request'))
    assert "You're the CHAMPION" in said_ and 'first hall of the falls' in said_ and 'ROUTE 115' in said_, said_
    assert g.flag(QUEST) and not g.flag(FRAGMENT)
    said_ = scientist(g)
    assert 'A fragment will do' in said_ and 'METEOR FALLS' in said_ and "You're the CHAMPION" not in said_, said_
    print('ok  after the Hall of Fame the scientist asks for the Meteor Falls fragment (QUEST set), then repeats where', flush=True)

    # 3. the fragment, on foot from Route 115 with no field move
    into_falls(g)
    assert FRAGMENT_OBJ in visible(g), visible(g)
    shot(g, 'fragment')
    g.tap(K.KEY_UP, hold=12, wait=20)
    assert here(g) == (12, 22), 'the fragment is solid'
    said_ = converse(g, K.KEY_UP, snap=('pitted grey rock', 'fragment_found'))
    assert 'pitted grey rock' in said_ and 'SPACE CENTER in MOSSDEEP CITY' in said_, said_
    assert g.flag(FRAGMENT) and bag(g, ITEM('METEORITE')) == 1
    assert FRAGMENT_OBJ not in visible(g)
    out_of_falls(g)
    into_falls(g)
    assert FRAGMENT_OBJ not in visible(g) and bag(g, ITEM('METEORITE')) == 1
    out_of_falls(g)
    print('ok  Meteor Falls: walked in from ROUTE 115 with no field move, picked the fragment up once '
          '(METEORITE in the BAG), walked out; it does not come back', flush=True)

    # 4. analysis and the ticket
    into_lab(g)
    said_ = scientist(g, snap=("It's answering", 'analysis'))
    assert "It's answering" in said_ and 'BIRTH ISLAND' in said_ and 'pier south of LAVENDER TOWN' in said_, said_
    assert g.flag(TICKET) and bag(g, ITEM('AURORA_TICKET')) == 1 and bag(g, ITEM('METEORITE')) == 0
    shot(g, 'ticket')
    said_ = scientist(g)
    assert "hasn't moved" in said_ and 'answer it in order' in said_, said_
    assert bag(g, ITEM('AURORA_TICKET')) == 1
    print('ok  the scientist keeps the fragment, names BIRTH ISLAND and hands over one AURORA TICKET; '
          'afterwards he points at the pier', flush=True)

    # 5. the ferry
    said_ = captain(g, 1)
    assert 'AURORA TICKET' in said_ and at(g, HARBOR) and here(g) == (8, 4), (said_, g.describe())
    assert bag(g, ITEM('AURORA_TICKET')) == 1
    shot(g, 'harbor')
    print('ok  the CAPTAIN lists BIRTH ISLAND for a Champion with the ticket and lands on its dock; the ticket is kept', flush=True)

    # 6. the puzzle; run away
    harbor_to_island(g)
    foe = solve_triangle(g)
    shot(g, 'battle')
    print(f"ok  triangle solved in the original eleven touches -> wild DEOXYS Lv. {foe['level']} with "
          f"{', '.join(quest_module.MOVES)}", flush=True)
    flee(g)
    said_ = after_battle(g)
    assert 'flew away' in said_, said_
    assert g.flag(GONE) and not g.flag(CAUGHT)
    island_is_empty(g)
    island_to_harbor(g)
    harbor_to_island(g)
    island_is_empty(g)
    shot(g, 'gone')
    print('ok  ran: GONE set, CAUGHT clear, DEOXYS and the triangle are gone, also after leaving and coming back', flush=True)

    # sail home and ask the scientist
    island_to_harbor(g)
    walk_to(g, 8, 4)
    said_ = converse(g, K.KEY_DOWN, ['no'])
    assert at(g, HARBOR) and 'LAVENDER' in said_, said_
    said_ = converse(g, K.KEY_DOWN, ['yes'], until=lambda g: at(g, PIER) and idle(g), taps=1500)
    g.frame(120)
    assert at(g, PIER) and here(g) == ARRIVAL, g.describe()
    print('ok  the island sailor: NO stays, YES sails back to the pier without asking for anything', flush=True)
    into_lab(g)
    said_ = scientist(g)
    assert 'went quiet' in said_ and 'HALL OF FAME' in said_, said_
    print('ok  with DEOXYS gone the scientist says the signal returned once before, at a Hall of Fame entry', flush=True)

    # respawn, then win
    run_script(g, 'PoxPostgame_Respawn')
    assert not g.flag(GONE)
    said_ = captain(g, 1)
    assert at(g, HARBOR), g.describe()
    harbor_to_island(g)
    foe = solve_triangle(g)
    finish_trainer(g, True)
    assert g.u8(g.syms['gBattleOutcome']) == 1, g.u8(g.syms['gBattleOutcome'])   # B_OUTCOME_WON
    said_ = after_battle(g)
    assert 'flew away' in said_, said_
    assert g.flag(GONE) and not g.flag(CAUGHT)
    island_is_empty(g)
    print('ok  PoxPostgame_Respawn brought the puzzle and a Lv. 100 DEOXYS back; winning sets GONE and empties the island again', flush=True)

    # respawn by a cleared flag, then black out: neither flag, so it waits
    g.flag(GONE, False)
    island_to_harbor(g)
    harbor_to_island(g)
    solve_triangle(g)
    finish_trainer(g, False)
    drive(g, lambda g: idle(g) and in_overworld(g), taps=900)
    g.write(g.syms['gBattleTypeFlags'], 0, 4)
    assert g.u8(g.syms['gBattleOutcome']) == 2, g.u8(g.syms['gBattleOutcome'])   # B_OUTCOME_LOST
    assert not g.flag(GONE) and not g.flag(CAUGHT) and not at(g, ISLAND) and not at(g, HARBOR), g.describe()
    print('ok  a cleared GONE flag also respawns it; blacking out sets neither flag and leaves the island for the mainland '
          f'({current(g)})', flush=True)
    native(g, 'HealPlayerParty')
    captain(g, 1)
    assert at(g, HARBOR), g.describe()
    harbor_to_island(g)
    assert deoxys_count(g) == 0
    poke, master = ITEM('POKE_BALL'), ITEM('MASTER_BALL')
    assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', poke, 20))
    give_item(g, master, 1)
    foe = solve_triangle(g)
    assert throw_ball(g) == 1
    for _ in range(3000):
        if g.flag(CAUGHT) and in_overworld(g) and idle(g):
            break
        g.tap(K.KEY_B, hold=1, wait=6)
    g.frame(60)
    g.write(g.syms['gBattleTypeFlags'], 0, 4)
    assert g.flag(CAUGHT) and not g.flag(GONE), g.u8(g.syms['gBattleOutcome'])
    assert party_species(g) == [SPECIES('MACHAMP'), FORMES[0]] and deoxys_count(g) == 1, party_species(g)
    mine = snapshot(g, mon_addr(g, 1))
    assert mine['level'] == 100, mine
    island_is_empty(g)
    shot(g, 'caught')
    run_script(g, 'PoxPostgame_Respawn')
    island_to_harbor(g)
    harbor_to_island(g)
    island_is_empty(g)
    assert g.flag(CAUGHT) and deoxys_count(g) == 1
    save_reload(g)
    assert at(g, ISLAND) and g.flag(CAUGHT) and deoxys_count(g) == 1
    g.test_water = False
    island_is_empty(g)
    print('ok  after the blackout the puzzle is waiting again; caught: CAUGHT set, one Lv. 100 DEOXYS in the party, the island '
          'stays empty after PoxPostgame_Respawn, a return trip and a save/reload', flush=True)

    # the rig, on the DEOXYS that was really caught
    into_lab(g)
    before = snapshot(g, mon_addr(g, 1))
    said_ = scientist(g, ['yes', ('menu', 3)], snap=('Which field setting', 'rig'))
    after = snapshot(g, mon_addr(g, 1))
    assert 'what was calling' in said_ and 'SPEED FORME' in said_, said_
    assert after['species'] == FORMES[3] and after['rest'] == before['rest'] and after['stats'][3] > before['stats'][3]
    print('ok  with DEOXYS caught the same scientist runs the forme rig: the caught DEOXYS took its SPEED FORME', flush=True)


def old_save():
    """A Champion's save that already holds the fragment flag, never having been asked."""
    g = champion()
    g.test_water = False
    g.flag(FRAGMENT, True)
    give_item(g, ITEM('METEORITE'))
    into_lab(g)
    said_ = scientist(g)
    assert 'BIRTH ISLAND' in said_ and g.flag(TICKET) and bag(g, ITEM('AURORA_TICKET')) == 1, said_
    assert bag(g, ITEM('METEORITE')) == 0
    g.flag(CAUGHT, True)
    said_ = scientist(g, ['no'])
    assert 'Shall I switch it on' in said_ and 'stays warm' in said_, said_
    print('ok  a save already past a step picks up there: fragment flag -> analysis and ticket; CAUGHT -> the rig', flush=True)


# ------------------------------------------------------------------ formes
def fixture_deoxys(g, slot, forme=0):
    """A DEOXYS with a held item, a nature (10 = TIMID), EVs, an IV and a move of its own."""
    flags = 1 << 0 | 1 << 2 | 1 << 6 | 1 << 8 | 1 << 11 | 1 << 17
    native(g, 'ScrCmd_createmon', struct.pack('<BBHHI', 0, slot, FORMES[forme], 73, flags)
           + struct.pack('<6H', ITEM('LEFTOVERS'), 10, 252, 100, 7,
                         const('MOVE_SHADOW_BALL', 'moves.h')))
    native(g, 'CalculatePlayerPartyCount')


def same_mon(a, b):
    assert a['rest'] == b['rest'], 'stored data changed besides the species'
    assert (a['pid'], a['ot'], a['level'], a['hp'], a['status']) == (b['pid'], b['ot'], b['level'], b['hp'], b['status'])


def formes():
    g = champion()
    g.test_water = False
    g.flag(TICKET, True)
    g.flag(CAUGHT, True)
    party(g, [(SPECIES('MACHAMP'), 60)])
    into_lab(g)

    said_ = scientist(g, ['yes'])
    assert 'Bring DEOXYS up here' in said_, said_
    print('ok  rig without a DEOXYS in the party: a plain line, nothing changes', flush=True)

    fixture_deoxys(g, 1)
    base = snapshot(g, mon_addr(g, 1))
    assert base['species'] == FORMES[0] and base['level'] == 73
    seen = {0: base}
    for forme, name in ((1, 'ATTACK'), (2, 'DEFENSE'), (3, 'SPEED'), (0, 'NORMAL')):
        said_ = scientist(g, ['yes', ('menu', forme)], snap=('ATTACK FORME', 'rig_attack') if forme == 1 else None)
        now = snapshot(g, mon_addr(g, 1))
        assert f'{name} FORME' in said_, said_
        assert now['species'] == FORMES[forme], (name, now['species'])
        same_mon(base, now)
        seen[forme] = now
        assert party_species(g) == [SPECIES('MACHAMP'), FORMES[forme]] and deoxys_count(g) == 1
    hp, atk, dfn, spe, spa, spd = range(6)
    assert len({s['stats'][hp] for s in seen.values()}) == 1, 'HP is the same in every forme'
    assert seen[1]['stats'][atk] > seen[0]['stats'][atk] > seen[2]['stats'][atk]
    assert seen[2]['stats'][dfn] > seen[0]['stats'][dfn] > seen[1]['stats'][dfn]
    assert seen[3]['stats'][spe] > seen[0]['stats'][spe] > seen[2]['stats'][spe]
    assert seen[0]['stats'] == base['stats'] and seen[0]['checksum'] == base['checksum']
    print('ok  rig: NORMAL -> ATTACK -> DEFENSE -> SPEED -> NORMAL changes species and stats '
          f"(atk {[seen[f]['stats'][atk] for f in range(4)]}, def {[seen[f]['stats'][dfn] for f in range(4)]}, "
          f"spe {[seen[f]['stats'][spe] for f in range(4)]}); personality, OT, nickname, level, exp, moves, PP, "
          'EVs, IVs, held item, HP and status are byte-identical; back in NORMAL the POKeMON is bit-for-bit the original', flush=True)

    for picks, why in ((['no'], 'NO'), (['yes', ('menu', 4)], 'CANCEL'), (['yes', ('menu', 'B')], 'B')):
        said_ = scientist(g, picks)
        assert 'stays warm' in said_ and snapshot(g, mon_addr(g, 1)) == base, (why, said_)
    said_ = scientist(g, ['yes', ('menu', 0)])
    assert 'already built that way' in said_ and snapshot(g, mon_addr(g, 1)) == base, said_
    print('ok  rig: NO, CANCEL and B leave DEOXYS alone; choosing its current forme says so', flush=True)

    # two DEOXYS: the party screen decides
    fixture_deoxys(g, 2)
    second = snapshot(g, mon_addr(g, 2))
    assert party_species(g) == [SPECIES('MACHAMP'), FORMES[0], FORMES[0]], party_species(g)
    said_ = scientist(g, ['yes', ('party', 2), ('menu', 2)], snap=('Choose a POK', 'rig_two'))
    assert 'Which one' in said_ and 'DEFENSE FORME' in said_, said_
    assert snapshot(g, mon_addr(g, 1)) == base, 'the other DEOXYS changed'
    now = snapshot(g, mon_addr(g, 2))
    assert now['species'] == FORMES[2]
    same_mon(second, now)
    said_ = scientist(g, ['yes', ('party', 0)])
    assert 'No response from that one' in said_, said_
    said_ = scientist(g, ['yes', ('party', 'B')])
    assert 'stays warm' in said_, said_
    assert party_species(g) == [SPECIES('MACHAMP'), FORMES[0], FORMES[2]] and deoxys_count(g) == 2
    print('ok  two DEOXYS: the party screen picks which one; a non-DEOXYS pick and backing out change nothing', flush=True)

    # persistence
    kept = snapshot(g, mon_addr(g, 2))
    save_reload(g)
    assert at(g, LAB2) and snapshot(g, mon_addr(g, 2)) == kept and snapshot(g, mon_addr(g, 1)) == base
    print('ok  the DEFENSE forme survives a save and reload unchanged', flush=True)
    pc_round_trip(g, kept)


def pc_round_trip(g, kept):
    """Deposit party slot 2 in the real PC and withdraw it again."""
    from test_region_walk import BEHAVIORS
    g.test_water = False
    g.warp(CENTER, 7, 6)
    settle(g)
    info = g.mapheader_info()
    pc = next((x, y) for y in range(info['h']) for x in range(info['w']) if BEHAVIORS[g.behavior_at(x, y)[0]] == 'MB_PC')
    walk_to(g, pc[0], pc[1] + 1)
    # The save blocks move in RAM whenever the heap is reset: read the pointer every time.
    storage = lambda: g.u32(g.syms['gPokemonStoragePtr']) + 4
    boxed = lambda: [i for i in range(30 * 14) if g.u8(storage() + 80 * i + 19) & 7 == 2]
    assert not boxed()

    def open_storage(option):
        g.tap(K.KEY_UP, hold=2, wait=10)
        for _ in range(400):                       # "booted up the PC", then SOMEONE'S PC
            if g.task('Task_PCMainMenu'):
                break
            g.tap(K.KEY_A, hold=1, wait=8)
        assert g.task('Task_PCMainMenu'), 'storage menu did not open'
        g.frame(60)
        for _ in range(option):
            g.tap(K.KEY_DOWN, hold=2, wait=12)
        g.tap(K.KEY_A, hold=2, wait=12)
        for _ in range(600):
            g.frame(2)
            if not g.task('Task_PCMainMenu') and not in_overworld(g):
                break
        g.frame(400)                               # the box slides in before it takes input

    def close_storage():
        for _ in range(40):                        # B: "Exit from the BOX?", A: YES
            if in_overworld(g):
                break
            g.tap(K.KEY_B, hold=2, wait=40)
            g.tap(K.KEY_A, hold=2, wait=60)
        for _ in range(60):                        # back at the PC menu: B logs off
            if idle(g):
                break
            g.tap(K.KEY_B, hold=2, wait=20)
        g.frame(60)
        assert idle(g) and in_overworld(g), 'PC did not close'

    open_storage(1)                                # DEPOSIT POKeMON: cursor starts on party slot 0
    shot(g, 'pc_deposit')
    g.tap(K.KEY_DOWN, hold=2, wait=20)
    g.tap(K.KEY_DOWN, hold=2, wait=20)
    g.tap(K.KEY_A, hold=2, wait=40)                # the POKeMON's menu
    shot(g, 'pc_deposit_menu')
    for _ in range(12):                            # DEPOSIT, then the box prompt
        g.tap(K.KEY_A, hold=2, wait=40)
        if boxed():
            break
    assert len(boxed()) == 1, 'deposit did not happen'
    g.frame(300)
    slot = boxed()[0]
    in_box = snapshot(g, storage() + 80 * slot, False)
    assert in_box['species'] == FORMES[2] and in_box['rest'] == kept['rest'], 'boxed DEOXYS differs'
    close_storage()
    assert party_species(g) == [SPECIES('MACHAMP'), FORMES[0]] and deoxys_count(g) == 2, party_species(g)
    open_storage(0)                                # WITHDRAW POKeMON: cursor on the box's first slot
    shot(g, 'pc_withdraw')
    g.tap(K.KEY_A, hold=2, wait=60)                # MOVE / SUMMARY / WITHDRAW / ...
    g.tap(K.KEY_DOWN, hold=2, wait=30)
    g.tap(K.KEY_DOWN, hold=2, wait=30)
    shot(g, 'pc_withdraw_menu')
    g.tap(K.KEY_A, hold=2, wait=60)
    for _ in range(300):                           # the party panel slides in, the POKeMON walks over
        if not boxed():
            break
        g.frame(2)
    assert not boxed(), ('withdraw did not happen', boxed(), party_species(g), g.u8(g.syms['gPartiesCount']))
    g.frame(300)                                   # the POKeMON is still travelling to the party
    close_storage()
    back = snapshot(g, mon_addr(g, 2))
    assert party_species(g) == [SPECIES('MACHAMP'), FORMES[0], FORMES[2]] and deoxys_count(g) == 2, (party_species(g), box_species(g))
    assert back == kept, 'DEOXYS changed across the PC'
    print('ok  PC: the DEFENSE-forme DEOXYS is deposited and withdrawn through the storage screen and comes back '
          'identical (species, stats and all stored data); no extra DEOXYS anywhere', flush=True)


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else 'all'
    static_checks()
    if only in ('all', 'before'):
        before_hall_of_fame()
    if only in ('all', 'quest'):
        questline()
        old_save()
    if only in ('all', 'formes'):
        formes()
    print('PASS: postgame DEOXYS questline', flush=True)
