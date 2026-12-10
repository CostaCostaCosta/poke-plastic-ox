#!/usr/bin/env python3
"""Lavender's ferry and the Battle Frontier, walked end to end in mGBA.

One continuous Champion's trip, with the D-pad and the A button only:

* a sleeping SNORLAX lies across Lavender's south road and there is no way
  past it (test_lavender_snorlax.py wakes it with the POKe FLUTE);
* OAK hands over the S.S. TICKET (not the retired FRONTIER INVITE);
* fly to LAVENDER TOWN, SNORLAX gone, walk down the south road, over the map seam and
  out along the pier;
* the CAPTAIN asks where to: STAY ASHORE keeps the player on the pier, BATTLE
  FRONTIER boards the ferry and lands on the Frontier's dock;
* from the dock through the RECEPTION GATE, then on foot to all seven houses,
  West and East: each door leads to its lobby, each desk starts its own tier's
  round, a real battle is won, and the door leads back out;
* the dock attendant sails back to the pier, and the pier leads back up into
  LAVENDER TOWN.

legacy_save() covers saves from before the rework: a FRONTIER INVITE becomes an
S.S. TICKET on Continue, and a save made inside the old indoor terminal resumes
on the pier.
"""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pox_fixtures  # noqa: E402
from pox_fixtures import ROOT, at, finish_trainer, save_reload, shot  # noqa: E402
from test_frontier import champion, const_var, drive, idle, tier_species  # noqa: E402
from test_sudowoodo_v1 import bag, const, give_item, in_battle, opcode, run_code, settle  # noqa: E402
from test_region_walk import cross, current, navigate, pathfind  # noqa: E402
from walklib import K  # noqa: E402
import test_fly_key as fly  # noqa: E402

pox_fixtures.SHOTS = ROOT / 'plastic_ox/demo/shots/ferry'
pox_fixtures.SHOTS.mkdir(parents=True, exist_ok=True)   # shots/ is gitignored: absent in a fresh checkout
TOWN, PIER, DOCK, EAST = 'LavenderTown_hns', 'PlasticOx_Harbor', 'BattleFrontier_OutsideWest', 'BattleFrontier_OutsideEast'
GATE = 'BattleFrontier_ReceptionGate'
SS_TICKET = const('ITEM_SS_TICKET', 'items.h')
LEGACY_INVITE = 893
ARRIVAL = (14, 10)   # on the pier, facing the CAPTAIN (ferry.py PIER_ARRIVAL)
# (tier, house, outdoor map, door, lobby tile below the desk, lobby tile above the exit mat)
HOUSES = [
    ('UBERS', 'BattleFrontier_BattleDomeLobby', DOCK, (19, 17), (5, 11), (11, 15)),
    ('NU', 'BattleFrontier_BattleFactoryLobby', DOCK, (11, 38), (4, 8), (9, 10)),
    ('PU', 'BattleFrontier_BattlePikeLobby', DOCK, (42, 27), (5, 6), (5, 11)),
    ('OU', 'BattleFrontier_BattleTowerLobby', EAST, (16, 14), (6, 6), (12, 8)),
    ('RU', 'BattleFrontier_BattleArenaLobby', EAST, (39, 29), (7, 8), (7, 11)),
    ('UU', 'BattleFrontier_BattlePalaceLobby', EAST, (45, 56), (5, 7), (12, 10)),
    ('LC', 'BattleFrontier_BattlePyramidLobby', EAST, (58, 14), (7, 13), (7, 16)),
]


def static_checks():
    subprocess.run([sys.executable, str(ROOT / 'plastic_ox/alpha/build_harbor_pier.py'), '--check'], check=True)
    load = lambda name: json.loads((ROOT / f'data/maps/{name}/map.json').read_text())
    town, pier, dock = load(TOWN), load(PIER), load(DOCK)
    assert dict(map='MAP_PLASTIC_OX_HARBOR', offset=0, direction='down') in town['connections']
    assert pier['connections'] == [dict(map='MAP_LAVENDER_TOWN_HNS', offset=0, direction='up')]
    for name, data in ((TOWN, town), (PIER, pier), (DOCK, dock)):
        scripts = [e.get('script') or '' for f in ('object_events', 'coord_events', 'bg_events') for e in data[f]]
        assert not any('harbor' in s for s in scripts), (name, 'still has a harbor portal or its sign')
    assert not pier['coord_events'] and not pier['warp_events'] and not dock['coord_events']
    assert 'ITEM_FRONTIER_INVITE' not in (ROOT / 'include/constants/items.h').read_text()
    assert 'FRONTIER_INVITE' not in (ROOT / 'data/scripts/plastic_ox_frontier.inc').read_text()
    inc = (ROOT / 'data/scripts/plastic_ox_ferry.inc').read_text()
    strings = re.findall(r'^\w+::\n\t\.string "(.*)\$"', inc, re.M)
    assert len(strings) == len(set(strings)), 'two ferry lines share their text'
    for body in strings:
        for line in re.split(r'\\[npl]', body):
            assert len(line) <= 36, line
    print(f'ok  static: pier layout current, Lavender<->pier connection, no portals, {len(strings)} unique lines', flush=True)


def here(g):
    s = g.state()
    return s['x'], s['y']


def walk_to(g, x, y):
    navigate(g, lambda a, b: (a, b) == (x, y))
    assert here(g) == (x, y), g.describe()


def step_into(g, key, dest, tries=12):
    """Hold a direction until the map changes (a door, an exit mat or a seam)."""
    for _ in range(tries):
        g.tap(key, hold=20, wait=20)
        if current(g) == dest:
            g.frame(200)
            return
    shot(g, 'ferry_step_into_failed')
    raise AssertionError(('never reached', dest, g.describe()))


def talk(g, key, until=idle, taps=600, no_at=None):
    g.clear_text()
    g.tap(key, hold=2, wait=10)
    texts = drive(g, until, taps=taps, no_at=no_at)
    g.frame(40)
    return texts


def said(texts, phrase):
    """True when a decoded message contains phrase (line and page breaks ignored)."""
    def plain(t):
        t = t.replace("\\'", "'").replace('。', '.').replace('？', '?')
        return ' '.join(re.sub(r'\{\w+\}|<\w+>', ' ', t).split())
    return any(phrase in plain(t) for t in texts)


def native(g, name, payload=b''):
    run_code(g, opcode(g, 'callnative') + struct.pack('<I', g.syms[name] | 1) + payload)


def little_cup_party(g):
    """One MACHOP: Little Cup species are legal in every house."""
    native(g, 'ZeroPlayerPartyMons')
    native(g, 'ScrCmd_createmon', struct.pack('<BBHHI', 0, 0, const('SPECIES_MACHOP', 'species.h'), 50, 0))
    native(g, 'CalculatePlayerPartyCount')
    assert g.u8(g.syms['gPartiesCount']) == 1, 'fixture party'


def closed_road(g):
    g.warp(TOWN, 14, 21)
    settle(g)
    for x in (13, 14, 15):   # the walker ignores SNORLAX's invisible flanks, so walk for real
        g.warp(TOWN, x, 25)
        settle(g)
        for _ in range(4):
            g.tap(K.KEY_DOWN, hold=17, wait=4)
        assert here(g)[1] == 25, ('south road open with SNORLAX asleep', g.describe())
    walk_to(g, 14, 25)
    texts = talk(g, K.KEY_DOWN)
    assert said(texts, 'asleep across the road') and not in_battle(g), texts
    shot(g, 'ferry_road_closed')
    print('ok  no flute: SNORLAX blocks the south road', flush=True)


def ticket_from_oak(g):
    g.warp('PalletTown_Frlg', 16, 15)
    drive(g, idle, taps=300)   # MOM calls the new Champion over
    walk_to(g, 16, 14)
    step_into(g, K.KEY_UP, 'PalletTown_ProfessorOaksLab_Frlg')
    walk_to(g, 6, 5)
    texts = talk(g, K.KEY_UP)
    assert bag(g, SS_TICKET) == 1, texts
    assert bag(g, LEGACY_INVITE) == 0
    assert g.flag('FLAG_POX_SS_TICKET')
    assert said(texts, 'S.S. TICKET') and said(texts, 'CAPTAIN'), texts
    shot(g, 'ferry_oak')
    walk_to(g, 6, 11)
    step_into(g, K.KEY_DOWN, 'PalletTown_Frlg')
    print('ok  OAK hands over the S.S. TICKET and points at the CAPTAIN on the pier', flush=True)


def fly_to_lavender(g):
    give_item(g, fly.FLY_KEY, 1)
    fly.register(g)
    fly.fly_to(g, 'MAPSEC_LAVENDER_TOWN')
    assert at(g, TOWN), g.describe()
    print('ok  flew to LAVENDER TOWN', here(g), flush=True)


def road_to_pier(g):
    walk_to(g, 14, 30)
    cross(g, 'S', PIER)
    assert here(g)[0] == 14, g.describe()
    shot(g, 'ferry_seam')
    walk_to(g, *ARRIVAL)
    shot(g, 'ferry_pier')
    print('ok  SNORLAX gone: the road runs over the seam and onto the pier', flush=True)


def sail_to_frontier(g):
    texts = talk(g, K.KEY_DOWN, no_at='Where are you bound')
    assert said(texts, 'stays tied up') and at(g, PIER) and here(g) == ARRIVAL, (texts, g.describe())
    print('ok  CAPTAIN: STAY ASHORE keeps the player on the pier', flush=True)
    for spot, key in (((13, 11), K.KEY_RIGHT), ((15, 11), K.KEY_LEFT), (ARRIVAL, K.KEY_DOWN)):
        walk_to(g, *spot)
        texts = talk(g, key, until=lambda g: at(g, DOCK) and idle(g), taps=1200)
        g.frame(120)
        assert said(texts, 'BATTLE FRONTIER it is'), texts
        assert here(g) == (19, 67), g.describe()
        if spot != ARRIVAL:
            # Sail straight back to board from the next side.
            talk(g, K.KEY_DOWN, until=lambda g: at(g, PIER) and idle(g), taps=1200)
            g.frame(120)
            assert here(g) == ARRIVAL, g.describe()
    shot(g, 'ferry_frontier_dock')
    print('ok  CAPTAIN: BATTLE FRONTIER boards from the west, east and north and lands on the dock', flush=True)


def through_the_gate(g):
    walk_to(g, 26, 66)
    step_into(g, K.KEY_UP, GATE)
    texts = drive(g, idle, taps=900)   # first visit: the greeter's welcome, then SCOTT's pass
    assert said(texts, 'Welcome to the BATTLE FRONTIER') and said(texts, 'S.S. TICKET'), texts
    assert said(texts, 'SCOTT') and said(texts, 'FRONTIER PASS') and g.flag('FLAG_SYS_FRONTIER_PASS'), texts
    assert here(g) == (2, 11), g.describe()   # walked to the desk by the greeter
    g.frame(60)
    shot(g, 'ferry_gate')
    walk_to(g, 4, 2)
    step_into(g, K.KEY_UP, DOCK)
    assert here(g)[1] < 62, g.describe()
    print('ok  dock -> RECEPTION GATE -> the Frontier plaza, no portal in the way', here(g), flush=True)


def to_map(g, outdoor):
    if current(g) == outdoor:
        return
    info = g.mapheader_info()
    if outdoor == EAST:
        navigate(g, lambda x, y: x == info['w'] - 1)
        cross(g, 'E', EAST)
    else:
        navigate(g, lambda x, y: x == 0)
        cross(g, 'W', DOCK)


def visit(g, tier, lobby, outdoor, door, desk, mat):
    to_map(g, outdoor)
    walk_to(g, door[0], door[1] + 1)
    step_into(g, K.KEY_UP, lobby)
    walk_to(g, *desk)
    texts = talk(g, K.KEY_UP, until=in_battle)
    assert said(texts, 'This house holds'), (tier, texts)
    for _ in range(2000):
        if g.controller('HandleInputChooseAction'):
            break
        g.tap(K.KEY_A, hold=1, wait=4)
    foe = g.u16(g.syms['gBattleMons'] + g.u32(g.syms['gMetamonTestLayout'] + 6 * 4))
    assert foe in tier_species(tier), (tier, foe)
    finish_trainer(g, True)
    texts = drive(g, idle, taps=300)
    assert said(texts, 'You won'), (tier, texts)   # a challenge is one battle
    assert current(g) == lobby, g.describe()
    # The engine leaves the last battle's type flags set; the walker reads them
    # as "a battle started under my feet".
    g.write(g.syms['gBattleTypeFlags'], 0, 4)
    walk_to(g, *mat)
    step_into(g, K.KEY_DOWN, outdoor)
    assert here(g) == (door[0], door[1] + 1), (tier, g.describe())
    print(f'ok  {tier}: walked in, the desk ran a {tier} battle, walked out', flush=True)


def sail_home(g):
    to_map(g, DOCK)
    walk_to(g, 26, 60)
    step_into(g, K.KEY_DOWN, GATE)
    walk_to(g, 4, 12)
    step_into(g, K.KEY_DOWN, DOCK)
    walk_to(g, 19, 67)
    texts = talk(g, K.KEY_DOWN, no_at='Would you like')
    assert said(texts, 'Last sailing') and at(g, DOCK), texts
    texts = talk(g, K.KEY_DOWN, until=lambda g: at(g, PIER) and idle(g), taps=1200)
    g.frame(120)
    assert here(g) == ARRIVAL, g.describe()
    shot(g, 'ferry_home')
    walk_to(g, 14, 0)
    cross(g, 'N', TOWN)
    walk_to(g, 14, 22)
    print('ok  dock attendant sails back to the pier; the pier walks back up into LAVENDER TOWN', flush=True)


def journey():
    g = champion()
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    little_cup_party(g)
    closed_road(g)
    ticket_from_oak(g)
    g.flag('FLAG_POX_HIDE_LAVENDER_SNORLAX', True)   # woken in test_lavender_snorlax.py
    fly_to_lavender(g)
    road_to_pier(g)
    sail_to_frontier(g)
    through_the_gate(g)
    for house in HOUSES:
        visit(g, *house)
    sail_home(g)


def key_slots(g):
    pocket = g.syms['gBagPockets'] + 4 * (g.sizes['gBagPockets'] // 5)
    return g.u32(pocket), g.u8(pocket + 4)


def legacy_save():
    """A save from before the rework: FRONTIER INVITE in the BAG, parked in the old terminal."""
    g = champion()
    version = const_var('VAR_POX_SAVE_MIGRATION_VERSION')
    g.flag('FLAG_POX_SS_TICKET', True)
    give_item(g, const('ITEM_TOWN_MAP', 'items.h'), 1)
    slots, capacity = key_slots(g)
    slot = next(i for i in range(capacity) if g.u16(slots + 4 * i) == const('ITEM_TOWN_MAP', 'items.h'))
    g.write(slots + 4 * slot, LEGACY_INVITE, 2)   # same slot, same (encrypted) quantity of one
    assert bag(g, SS_TICKET) == 0
    g.warp(PIER, 10, 13)                           # a floor tile of the old room; water now
    assert g.setvar(version, 2) and g.var(version) == 2
    save_reload(g)
    assert at(g, PIER) and here(g) == (14, 9), g.describe()
    assert bag(g, SS_TICKET) == 1 and bag(g, LEGACY_INVITE) == 0
    slots, capacity = key_slots(g)
    assert LEGACY_INVITE not in [g.u16(slots + 4 * i) for i in range(capacity)]
    # The migration runs to the current version (overworld.c), whatever that is by now.
    latest = int(re.search(r'#define POX_SAVE_MIGRATION_VERSION (\d+)', (ROOT / 'src/overworld.c').read_text())[1])
    assert g.var(version) == latest >= 3, g.var(version)
    g.test_water = False
    walk_to(g, *ARRIVAL)
    texts = talk(g, K.KEY_DOWN, no_at='Where are you bound')
    assert said(texts, 'Where are you bound'), texts
    shot(g, 'ferry_legacy_save')
    print('ok  old save: FRONTIER INVITE -> S.S. TICKET, old terminal -> pier, the CAPTAIN takes the ticket', flush=True)


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else 'all'
    static_checks()
    if only in ('all', 'journey'):
        journey()
    if only in ('all', 'legacy'):
        legacy_save()
    print('PASS: Lavender ferry and Battle Frontier walk', flush=True)
