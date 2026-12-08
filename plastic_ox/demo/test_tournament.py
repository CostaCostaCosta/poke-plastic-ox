#!/usr/bin/env python3
"""Goldenrod Underground tournament acceptance checks on the built ROM.

The tournament hall sits behind the Goldenrod Underground shutter puzzle
(GoldenrodCity_UndergroundSwitches_hns); the old Saffron Underground Path
tunnel is an ordinary road again.

Battle finish injection exercises normal engine callbacks, not battle AI.
Save checks write only the emulator's in-memory flash.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'plastic_ox/tools'))
sys.path.insert(0, str(ROOT / 'plastic_ox/alpha'))
from test_trainer_teams_v2 import parse, parse_mon
import pox_progression as P
from region_geometry import Geometry

TUNNEL = 'UndergroundPath_EastWestTunnel_Frlg'
HALL = 'GoldenrodCity_UndergroundSwitches_hns'
ROUNDS = ['PU', 'NU', 'RU', '1', '2', '3', '4']
# The final match has no prize: the RED ORB it used to give is MR. STONE's now
# (test_groudon_souldew_quests.py). Its replacement is an open design decision.
ITEMS = ['LUCKY_EGG', 'LEFTOVERS', 'TM26', 'GOLD_TEETH', 'WATERFALL_KEY', 'ANCIENT_STEEL_TABLET', None]
GATES = ['FLAG_BADGE01_GET', 'FLAG_BADGE02_GET', 'FLAG_BADGE03_GET', 'FLAG_BADGE04_GET',
         'FLAG_BADGE05_GET', 'FLAG_BADGE06_GET', 'FLAG_POX_LEAGUE_BILL']
POSITIONS = [18, 19, 21, 22, 23, 24, 17]   # actors on row 13; the player talks from row 14
PANELS = {1: 22, 2: 13, 3: 5}               # switch panels on row 1
STAGE = {'PU': ('PU', 20), 'NU': ('NU', 30), 'RU': ('RU', 36), '1': ('UU', 42),
         '2': ('UUBL', 50), '3': ('OU', 55), '4': ('OU', 75)}
PARTIES = ROOT / 'plastic_ox/alpha/tournament/trainers.party'


def static():
    g = Geometry(TUNNEL)
    assert not any(o.get('local_id', '').startswith('LOCALID_POX_TOURNAMENT_') for o in g.data['object_events'])
    blocked = {(o['x'], o['y']) for o in g.data['object_events']}
    assert (75, 4) in g.component((4, 4), blocked=blocked)
    assert (4, 4) in g.component((75, 4), blocked=blocked)
    assert not g.data['coord_events']
    hall = json.loads((ROOT / f'data/maps/{HALL}/map.json').read_text())
    actors = {o['local_id']: (o['x'], o['y']) for o in hall['object_events'] if 'local_id' in o}
    for r, x in zip(ROUNDS[:6], POSITIONS):
        assert actors['LOCALID_POX_TOURNAMENT_' + r] == (x, 13), r
    assert actors['LOCALID_POX_TOURNAMENT_HOST'] == (POSITIONS[-1], 13)
    tunnel = json.loads((ROOT / 'data/maps/GoldenrodCity_UndergroundTunnel_hns/map.json').read_text())
    assert not any('KIMONO' in o['graphics_id'] for o in tunnel['object_events'])
    assert any(b['type'] == 'hidden_item' for b in hall['bg_events'])
    text = (ROOT / 'data/scripts/plastic_ox_tournament.inc').read_text()
    assert 'CHAMPION\\n"\n\t.string "BILL' not in text and not re.search(r'CHAMPION[^$]*BILL', text), 'Mr. Pokemon spoils the Champion'
    assert 'SAFFRON' not in text
    tiers = P.load_tiers()
    for tid, block in parse(PARTIES.read_text()).items():
        mons = [parse_mon(c) for c in block.strip().split('\n\n')[1:]]
        # REX (round six) has carried five Pokemon since the original
        # Saffron tournament; every other tournament/sage party has six.
        assert len(mons) == (5 if tid == 'TRAINER_PLASTIC_OX_TOURNAMENT_3' else 6), (tid, len(mons))
        stage = tid.rsplit('_', 1)[1] if 'TOURNAMENT_' in tid else '2' if 'REGIROCK' in tid or 'REGICE' in tid else '3'
        max_tier, level = STAGE[stage]
        for m in mons:
            assert P.TIER_ORDER.index(tiers[m['species']]) <= P.TIER_ORDER.index(max_tier), (tid, m)
            assert m['level'] == level
            assert len(set(m['moves'])) == 4 and set(m['moves']) <= P.load_gen3_moves()
            assert sum(m['evs'].values()) <= 510 and max(m['evs'].values()) <= 252
            assert m['ability'] and m['nature'] and m['item']
            if 'TOURNAMENT' in tid:
                assert not m['species'].startswith('SPECIES_REGI')
    # Reapplying the overlay must be byte-identical, with no duplicated actors.
    import tournament
    writes = {}
    tournament.install(lambda p: (ROOT / p).read_text(), lambda p, s: writes.__setitem__(p, s))
    # Installer performs sequential reads/writes of Regi objects; model that too.
    writes = {}
    tournament.install(lambda p: writes.get(p, (ROOT / p).read_text()), lambda p, s: writes.__setitem__(p, s))
    # magnet_train.py runs later in region_v7 and adds to New Mauville.
    import magnet_train
    magnet_train.install(lambda p: writes.get(p, (ROOT / p).read_text()), lambda p, s: writes.__setitem__(p, s))
    assert all((ROOT / p).read_text() == s for p, s in writes.items()), [p for p,s in writes.items() if (ROOT/p).read_text()!=s]
    print('PASS: old tunnel cleared and bidirectional, hall actors placed, Kimono gone, no Bill/Saffron in tournament text, no tile triggers, tiers/levels/ADV moves/EVs, no tournament Regis, idempotent overlay', flush=True)


def runtime():
    from test_league import prepare, finish_battle, settle, current, save_continue
    from test_league import trainer_flag as league_trainer_flag
    from pox_fixtures import save_reload
    def trainer_flag(g, tid, value=None):
        # PU/NU/RU ids (994+) sit in the Kanto trainer-flag window, like flags.h's TRAINER_FLAG().
        n = g.const('TRAINER_PLASTIC_OX_' + tid)
        if n >= 975:
            return g.flag(0xB80 + 64 + n - 975, value)
        return league_trainer_flag(g, tid, value)
    from test_sudowoodo_v1 import bag as key_bag, const, give_item, wait_for_battle, in_battle, POCKET_ITEMS, POCKET_TM_HM
    pockets = {'ITEM_LUCKY_EGG': POCKET_ITEMS, 'ITEM_LEFTOVERS': POCKET_ITEMS, 'ITEM_TM26': POCKET_TM_HM}
    names = {v: k for k, v in ((n, const(n, 'items.h')) for n in pockets)}
    def bag(g, item): return key_bag(g, item, pockets.get(names.get(item)) if item in names else 4)
    from test_training_kit import run_code
    from test_qol import opcode
    from walklib import K
    from test_national_park import set_weekday, call
    out = Path('/tmp/pox_tournament_shots'); out.mkdir(exist_ok=True)
    def shot(g, name): g.fb.to_pil().convert('RGB').save(out / (name + '.png'))
    g = prepare((HALL, 18, 14))
    g.flag('FLAG_POX_GOLDENROD_SWITCHES_DONE', True)
    for gate in GATES: g.flag(gate, False)
    def at_actor(x):
        g.write(g.syms['gBattleTypeFlags'], 0, 4)
        g.warp(HALL, x, 14); g.frame(150)
        g.tap(K.KEY_UP, hold=2, wait=12); g.tap(K.KEY_A, hold=2, wait=15)
    def start(x, size=6):
        at_actor(x)
        for _ in range(400):
            g.tap(K.KEY_A, hold=2, wait=10)
            if g.u32(g.syms["gBattleTypeFlags"]) & 8: break
        else: raise AssertionError(("no battle", g.describe()))
        g.frame(240)
        assert g.u8(g.syms['gPartiesCount']+1) == size
    def no_battle(x):
        at_actor(x); settle(g)
        assert not in_battle(g)
    # Even with later badges, the prior round is mandatory.
    for gate in GATES: g.flag(gate, True)
    for x in POSITIONS[1:6]: no_battle(x)
    for gate in GATES: g.flag(gate, False)
    no_battle(POSITIONS[0])
    for i, x, gate, reward in zip(ROUNDS, POSITIONS, GATES, ITEMS):
        no_battle(x)
        g.flag(gate, True)
        size = 5 if i == '3' else 6     # REX has carried five since the Saffron tournament
        start(x, size)
        finish_battle(g, 2); settle(g)
        assert not g.flag('FLAG_POX_TOURNAMENT_REWARD_'+str(i))
        assert not trainer_flag(g, 'TOURNAMENT_'+str(i))
        assert reward is None or bag(g, const('ITEM_'+reward, 'items.h')) == 0
        start(x, size)
        assert g.u16(g.syms['gTrainerBattleParameter']+2) == g.const('TRAINER_PLASTIC_OX_TOURNAMENT_'+str(i))
        shot(g, 'round'+str(i))
        finish_battle(g, 1); settle(g)
        assert g.flag('FLAG_POX_TOURNAMENT_REWARD_'+str(i))
        if reward is not None:
            item = const('ITEM_'+reward, 'items.h')
            assert bag(g, item)==1
        no_battle(x)
        assert reward is None or bag(g, item)==1
        assert bag(g, const('ITEM_RED_ORB', 'items.h')) == 0, 'the tournament gave a RED ORB'
        assert not g.flag('FLAG_POX_STORY_SPACE_CENTER')
        print('PASS: round',i,'gates, battle, reward and revisit',flush=True)
    save_continue(g)
    for i, reward in zip(ROUNDS, ITEMS):
        assert g.flag('FLAG_POX_TOURNAMENT_REWARD_'+str(i))
        assert reward is None or bag(g,const('ITEM_'+reward,'items.h'))==1
        assert trainer_flag(g,'TOURNAMENT_'+str(i))
    shot(g,'saved_rewards')
    print('PASS: loss does not advance; real save/reset/Continue retains all rewards and victories',flush=True)
    g.flag('FLAG_SYS_CLOCK_SET',True)
    g.flag('FLAG_POX_DAILY_PARK_CONTEST',False)
    set_weekday(g,4)
    assert call(g,'PlasticOxContest_CheckEntry')==7
    g.run('Gate_NationalPark_EventScript_WardenTeeth');settle(g)
    assert g.flag('FLAG_POX_WARDEN_GUEST')
    assert bag(g,const('ITEM_GOLD_TEETH','items.h'))==0
    # The Warden now signs his new guest straight in, which can use today's
    # round; what matters here is that the guest pass no longer blocks entry.
    assert call(g,'PlasticOxContest_CheckEntry')!=7
    print('PASS: tournament Gold Teeth returned to the Warden open Thursday contest',flush=True)
    # Winning the tournament no longer puts a RED ORB anywhere: MR. STONE keeps
    # his until REGIROCK, REGICE and REGISTEEL are in the party together.
    g.warp('RustboroCity_DevonCorp_3F',8,4);g.frame(150)
    g.tap(K.KEY_UP,hold=2,wait=12);g.tap(K.KEY_A,wait=20);settle(g)
    assert not g.flag('FLAG_POX_GROUDON_RESEARCH')
    assert bag(g,const('ITEM_RED_ORB','items.h'))==0
    shot(g,'stone')
    print('PASS: all seven rounds won and no RED ORB: Mr. Stone still holds it',flush=True)
    return g


def puzzle():
    """Walk the real shutter puzzle: closed by default, 3 -> 2 -> 1 opens the
    hall and survives a save/Continue, wrong orders do not."""
    from test_league import prepare, settle, current, save_continue
    from test_region_walk import navigate, pathfind
    from test_sudowoodo_v1 import bag, const, POCKET_ITEMS
    from walklib import K
    out = Path('/tmp/pox_tournament_shots'); out.mkdir(exist_ok=True)
    def shot(g, name): g.fb.to_pil().convert('RGB').save(out / (name + '.png'))
    g = prepare((HALL, 34, 4))
    g.flag('FLAG_POX_GOLDENROD_SWITCHES_DONE', False)
    g.warp(HALL, 34, 4); g.frame(150)
    hall = lambda x, y: y == 14 and x == 18
    def reachable():
        return bool(pathfind(g, hall, set()))
    def press(n):
        # Walk, never warp: a map load resets the switches.
        navigate(g, lambda x, y: (x, y) == (PANELS[n], 2))
        g.tap(K.KEY_UP, hold=2, wait=12); g.tap(K.KEY_A, hold=2, wait=20); settle(g)
    def back():
        g.warp(HALL, 25, 5); g.frame(120)
    assert not reachable(), 'hall open before the puzzle'
    for order in [(1,), (2,), (1, 2, 3), (3, 1)]:
        g.warp(HALL, 34, 4); g.frame(120)        # map load resets the switches
        for n in order: press(n)
        assert g.flag('FLAG_TEMP_11') == (1 in order), order   # the panel really toggled
        assert not reachable(), ('wrong order opened the hall', order)
        assert not g.flag('FLAG_POX_GOLDENROD_SWITCHES_DONE')
    g.warp(HALL, 34, 4); g.frame(120)
    for n in (3, 2, 1): press(n)
    assert g.flag('FLAG_POX_GOLDENROD_SWITCHES_DONE')
    navigate(g, hall)
    shot(g, 'hall_reached')
    # The hidden RARE CANDY in the south-west corner.
    candy = const('ITEM_RARE_CANDY', 'items.h'); before = bag(g, candy, POCKET_ITEMS)
    g.warp(HALL, 2, 14); g.frame(120)
    g.tap(K.KEY_LEFT, hold=2, wait=20); g.frame(30); g.tap(K.KEY_A, hold=2, wait=40)
    shot(g, 'candy'); settle(g)
    assert bag(g, candy, POCKET_ITEMS) == before + 1 and g.flag('FLAG_POX_HIDDEN_GOLDENROD_UNDERGROUND_CANDY'), 'hidden RARE CANDY'
    print('PASS: shutters closed by default, wrong orders stay shut, 3-2-1 opens the hall', flush=True)
    save_continue(g)
    g.warp(HALL, 34, 4); g.frame(150)
    back()
    assert reachable(), 'solved route lost after save/Continue'
    g.warp(HALL, 22, 2); g.frame(120)
    g.tap(K.KEY_UP, hold=2, wait=12); g.tap(K.KEY_A, hold=2, wait=20); settle(g)
    back()
    assert reachable(), 'solved switches can be undone'
    print('PASS: solved shutters persist across save/Continue and the panels stay locked', flush=True)
    return g


def downstream():
    from pox_fixtures import Game, save_reload, finish_trainer
    from test_league import finish_battle, trainer_flag, current
    from test_sudowoodo_v1 import (bag, const, give_item, wait_for_battle,
        in_battle, talk, drain, fight, battle_mon, settle, K, opcode, run_code, POCKET_BALLS, in_overworld)
    from test_region_walk import navigate
    g=Game()
    for p in (ROOT / "include/constants").glob("vars*.h"):
        g.defs.update(dict(re.findall(r"^#define\s+(\w+)\s+([^/\n]+)",p.read_text(),re.M)))
    run_code(g,opcode(g,"callnative")+struct.pack("<I",g.syms["GivePlasticOxPlayerParty"]|1)+opcode(g,"releaseall"))
    run_code(g,opcode(g,"setflag")+struct.pack("<H",0xB7F)+opcode(g,"clearflag")+struct.pack("<H",0xB7F))
    give_item(g,const("ITEM_POKE_BALL","items.h"),20)
    for i in range(1,7):g.flag(f'FLAG_BADGE{i:02}_GET',True)
    out=Path('/tmp/pox_tournament_shots');out.mkdir(exist_ok=True)
    def shot(name):g.fb.to_pil().convert('RGB').save(out/(name+'.png'))
    def setvar(name,value):
        run_code(g,opcode(g,'setvar')+struct.pack('<HH',g.const(name),value))
    def interact(mapname,x,y):
        g.warp(mapname,x,y);g.frame(120)
        result=talk(g,K.KEY_UP)
        return result
    g.warp(TUNNEL,4,4);g.frame(120)
    navigate(g,lambda x,y:(x,y)==(75,4))
    navigate(g,lambda x,y:(x,y)==(4,4))
    shot('tunnel_walk')
    print('PASS: walked the full tunnel in both directions before tournament victories',flush=True)
    # Legacy Basement Key and an already-open vanilla save cannot bypass access.
    give_item(g,const('ITEM_BASEMENT_KEY','items.h'))
    setvar('VAR_NEW_MAUVILLE_STATE',2)
    g.warp('Route110',35,25);g.frame(120)
    g.hold(K.KEY_UP,25);g.frame(180)
    assert current(g)=='NewMauville_Entrance',g.state()
    assert g.var(g.const('VAR_NEW_MAUVILLE_STATE'))==0
    navigate(g,lambda x,y:(x,y)==(4,3))
    g.tap(K.KEY_UP,hold=24,wait=45);assert settle(g)
    assert g.var(g.const('VAR_NEW_MAUVILLE_STATE'))==0
    shot('mauville_locked')
    give_item(g,const('ITEM_NEW_MAUVILLE_KEY','items.h'))
    g.flag('FLAG_BADGE06_GET',False)
    g.warp('NewMauville_Entrance',4,3);g.frame(120)
    g.tap(K.KEY_UP,hold=24,wait=45);assert settle(g)
    assert g.var(g.const('VAR_NEW_MAUVILLE_STATE'))==0
    g.flag('FLAG_BADGE06_GET',True)
    g.warp('NewMauville_Entrance',4,3);g.frame(120)
    g.tap(K.KEY_UP,hold=24,wait=45);assert settle(g)
    shot('door_debug')
    assert g.var(g.const('VAR_NEW_MAUVILLE_STATE'))==1,(g.state(),g.text(),bag(g,const('ITEM_NEW_MAUVILLE_KEY','items.h')),g.flag('FLAG_BADGE06_GET'))
    g.hold(K.KEY_UP,24);g.frame(180)
    assert current(g)=='NewMauville_Inside',g.state()
    shot('mauville_inside')
    print('PASS: Route 110 entrance, legacy key/open-state denial, badge/key requirements and interior entry',flush=True)
    # Inside, the generator is cold (state 2). Its red switch stays stuck
    # until RAIKOU's sage is beaten (test_magnet_train.py covers the rest).
    assert g.var(g.const('VAR_NEW_MAUVILLE_STATE'))==2
    g.warp('NewMauville_Inside',33,7);g.frame(120)
    g.tap(K.KEY_UP,hold=24,wait=40);assert settle(g)
    assert g.var(g.const('VAR_NEW_MAUVILLE_STATE'))==2
    assert not in_battle(g) and not trainer_flag(g,'RAIKOU_SAGE')
    g.flag('FLAG_BADGE06_GET',False)
    assert interact('NewMauville_Inside',31,8)['dialogue']
    assert not in_battle(g)
    g.flag('FLAG_BADGE06_GET',True)
    assert interact('NewMauville_Inside',31,8)['battle']
    assert wait_for_battle(g)
    assert g.u16(g.syms['gTrainerBattleParameter']+2)==g.const('TRAINER_PLASTIC_OX_RAIKOU_SAGE')
    assert g.u8(g.syms['gPartiesCount']+1)==6
    stride=g.sizes['gParties']//24
    assert const('SPECIES_RAIKOU','species.h') in [g.box_species(g.syms['gParties']+i*stride) for i in range(6,12)]
    finish_trainer(g,True)
    for _ in range(1200):
        g.tap(K.KEY_A,hold=1,wait=6)
        if in_battle(g) and not (g.u32(g.syms["gBattleTypeFlags"])&8):break
    else:raise AssertionError(("reward did not start",g.text(),trainer_flag(g,"RAIKOU_SAGE")))
    assert wait_for_battle(g)
    assert not (g.u32(g.syms['gBattleTypeFlags'])&8)
    assert battle_mon(g,1)['species']==const('SPECIES_RAIKOU','species.h')
    assert trainer_flag(g,'RAIKOU_SAGE') and not g.flag('FLAG_POX_CAUGHT_RAIKOU')
    shot('raikou_reward')
    fight(g,'run');assert drain(g)
    assert not g.flag('FLAG_POX_CAUGHT_RAIKOU')
    save_reload(g)
    assert trainer_flag(g,'RAIKOU_SAGE')
    assert talk(g,K.KEY_UP)['battle'];assert wait_for_battle(g)
    assert not (g.u32(g.syms['gBattleTypeFlags'])&8)
    ball=const('ITEM_POKE_BALL','items.h');before=bag(g,ball,POCKET_BALLS)
    g.write(g.syms['gActionSelectionCursor'],1)
    g.tap(K.KEY_A,hold=1,wait=60)
    g.write(g.syms['gBagPosition']+5,POCKET_BALLS)
    g.write(g.syms['gBagPosition']+8+2*POCKET_BALLS,0)
    g.frame(60)
    for _ in range(20):
        g.tap(K.KEY_A,hold=2,wait=30)
        if bag(g,ball,POCKET_BALLS)<before:break
    assert bag(g,ball,POCKET_BALLS)==before-1
    for _ in range(2000):
        if in_overworld(g) and g.flag('FLAG_POX_CAUGHT_RAIKOU'):break
        g.tap(K.KEY_B,hold=2,wait=10)
    assert g.u8(g.syms['gBattleOutcome'])==7
    assert drain(g)
    assert g.flag('FLAG_POX_CAUGHT_RAIKOU')
    shot('raikou_caught')
    print('PASS: stuck stop switch, OU gate, six-member Raikou sage battle, flee/save/retry and guaranteed capture',flush=True)
    # Each Regi chamber is opened by its own tablet (see test_ruins_of_alph.py).
    for tablet in ['ROCK','ICE','STEEL']:
        give_item(g,const('ITEM_ANCIENT_'+tablet+'_TABLET','items.h'))
    g.flag('FLAG_BADGE05_GET',False);g.flag('FLAG_BADGE06_GET',False)
    for name in ['Regice','Registeel']:
        g.run('PoxTournament_'+name)
        assert not in_battle(g) and not trainer_flag(g,name.upper()+'_SAGE')
    # The sages stand in the Ruins of Alph back rooms; talk from the tile below each.
    chambers='RuinsOfAlph_PuzzleAndRewardChambers_hns'
    for name,x,y in [('Regirock',20,40),('Regice',20,57),('Registeel',4,57)]:
        g.flag('FLAG_BADGE05_GET',True)
        if name=='Registeel':g.flag('FLAG_BADGE06_GET',True)
        r=interact(chambers,x,y);assert r['battle'],(name,r,g.state());assert wait_for_battle(g)
        assert g.u16(g.syms['gTrainerBattleParameter']+2)==g.const('TRAINER_PLASTIC_OX_'+name.upper()+'_SAGE')
        # The loss whites out home; settle() taps through the arrival script.
        finish_trainer(g,False);assert settle(g)
        assert not trainer_flag(g,name.upper()+'_SAGE')
    print('PASS: per-Regi tablets, UUBL Regirock/Regice and OU-only Registeel sages',flush=True)


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--runtime',action='store_true');parser.add_argument('--downstream',action='store_true');parser.add_argument('--puzzle',action='store_true');args=parser.parse_args()
    static()
    if args.puzzle: puzzle()
    if args.runtime: runtime()
    if args.downstream: downstream()
