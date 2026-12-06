#!/usr/bin/env python3
"""Battle Frontier (postgame), played in mGBA.

Proves:
* static: the compiled team table matches plastic_ox/frontier/, every house
  lobby runs its own tier desk, the ferry asks for the S.S. TICKET;
* a Champion without the ticket cannot get past Lavender's south road;
* arriving in Pallet as Champion, MOM calls the player over to OAK (once);
* OAK hands over the S.S. TICKET and points south of LAVENDER TOWN;
* with the ticket, the south road runs onto the pier (test_ferry.py sails it
  and walks to every house);
* on the first visit to the RECEPTION GATE, SCOTT hands over the FRONTIER PASS;
  a player who visited before then gets one from the old pass desk;
* a house refuses a party that breaks its tier (Little Cup, PU);
* the BATTLE TOWER is the OU house: a challenge is one battle against a team
  from plastic_ox/frontier/gen3_ou_constructed_225.txt; both sides are level
  100 and the party gets its own levels back afterwards. A win grows the streak
  and pays BP; 35 straight earns the silver symbol and 70 the gold one;
* losing ends the streak and returns the player to the lobby healed, at their
  own levels, without whiting out: the loss goes on the FRONTIER PASS count, not
  the trainer card's whiteouts;
* every other house battles one team from its own pool at level 100, LITTLE CUP
  at level 5 (tier_battles());
* a Lounge 7 SECRET BASE salesman sells a decoration for BP.
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pox_fixtures import ROOT, at, finish_trainer, game, shot  # noqa: E402
from test_sudowoodo_v1 import bag, const, in_battle, settle  # noqa: E402
from walklib import K  # noqa: E402

TEAMS = (ROOT / 'src/data/plastic_ox_frontier_teams.h').read_text()
SET_SPECIES = re.findall(r'^    \{(SPECIES_\w+), ', TEAMS, re.M)
HOUSES = {  # tier: (lobby, attendant tile, stand tile)
    'LC': ('BattleFrontier_BattlePyramidLobby', (7, 12), (7, 13)),
    'PU': ('BattleFrontier_BattlePikeLobby', (5, 5), (5, 6)),
    'OU': ('BattleFrontier_BattleTowerLobby', (6, 5), (6, 6)),
}


def tier_species(tier):
    rows = re.search(r'sPoxFrontierTeams_' + tier.lower() + r'\[\]\[PARTY_SIZE\] =\n\{\n(.*?)\n\};', TEAMS, re.S)[1]
    ids = {int(n) for n in re.findall(r'\d+', rows)}
    return {const(SET_SPECIES[i], 'species.h') for i in ids}


def static_checks():
    subprocess.run([sys.executable, str(ROOT / 'plastic_ox/tools/build_frontier_teams.py'), '--check'], check=True)
    inc = (ROOT / 'data/scripts/plastic_ox_frontier.inc').read_text()
    import json
    for key, (lobby, xy, _) in HOUSES.items():
        objs = json.loads((ROOT / f'data/maps/{lobby}/map.json').read_text())['object_events']
        assert any(o['script'] == f'PoxFrontier_{key}_Attendant' and (o['x'], o['y']) == xy for o in objs), lobby
    strings = re.findall(r'^\w+::\n\t\.string "(.*)\$"', inc, re.M)
    assert len(strings) == len(set(strings)), 'two Frontier lines share their text'
    assert 'clause' not in inc.replace('Baton Pass clause', ''), 'an item/ADV clause is still mentioned'
    assert 'of seven' not in inc and 'Seven straight' not in inc, 'seven-battle round text left over'
    # The salesmen's menu text matches the prices the C table charges.
    c = (ROOT / 'src/plastic_ox_frontier.c').read_text()
    menus = (ROOT / 'src/field_specials.c').read_text()
    for table, menu in (('sSecretBaseFurniture', 'FURNITURE'), ('sSecretBaseGarden', 'GARDEN')):
        prizes = re.findall(r'\{DECOR_(\w+), (\d+)\}', re.search(table + r'\[\] = \{(.*?)\};', c, re.S)[1])
        shown = re.findall(r'COMPOUND_STRING\("(.*?)\{CLEAR_TO \d+\}(\d+)BP"\)',
                           re.search(r'\[SCROLL_MULTI_BF_SECRET_BASE_' + menu + r'\] =\n    \{(.*?)gText_Exit', menus, re.S)[1])
        assert [(d.replace('_', ' ').replace('POKEMON', 'POKéMON'), p) for d, p in prizes] == shown, (menu, prizes, shown)
    for body in strings:
        for line in re.split(r'\\[npl]', body):
            assert len(re.sub(r'\{\w+\}', 'XXXXXXX', line)) <= 36, line
    ferry = (ROOT / 'data/scripts/plastic_ox_ferry.inc').read_text()
    for desk in ('Captain', 'FrontierAttendant'):
        check = re.search(rf'PoxFerry_{desk}::\n(?:\t.*\n)*?\tcheckitem ITEM_SS_TICKET\n\tgoto_if_eq VAR_RESULT, FALSE, PoxFerry_\w+NoTicket\n', ferry)
        assert check, desk
    assert 'setflag FLAG_POX_HIDE_LAVENDER_SNORLAX' in ferry   # Lavender's south-road SNORLAX
    print(f'ok  static: {len(SET_SPECIES)} sets, 7 houses, unique lines, salesman prices, ticket-gated ferry', flush=True)


def drive(g, until, taps=600, no_at=None):
    """Tap A (or B when the text contains no_at) until until(g); returns texts seen."""
    seen = []
    for _ in range(taps):
        t = g.text()
        g.tap(K.KEY_B if no_at and no_at in t else K.KEY_A, hold=1, wait=6)
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if until(g):
            return seen
    shot(g, 'frontier_drive_timeout')
    raise AssertionError(f'drive timed out; texts: {seen[-4:]}')


def idle(g):
    return g.u8(g.syms['sGlobalScriptContextStatus']) == 2 and not in_battle(g)


def south_road(g):
    """Walk down Lavender's south road from the town's lower street."""
    g.warp('LavenderTown_hns', 14, 23)
    settle(g)
    for _ in range(12):
        g.tap(K.KEY_DOWN, hold=17, wait=4)
        if at(g, 'PlasticOx_Harbor'):
            break
    g.frame(120)


def champion():
    g = game()
    g.flag('FLAG_SYS_GAME_CLEAR', True)
    g.flag('FLAG_POX_STORY_STARTER', True)
    g.flag('FLAG_POX_LAB_INTRO', True)
    g.setvar(const_var('VAR_POX_MOM_STATE'), 1)
    return g


def const_var(name):
    return int(re.search(r'#define ' + name + r'\s+(0x[0-9A-Fa-f]+)', (ROOT / 'include/constants/vars.h').read_text())[1], 16)


def handoff():
    g = champion()
    south_road(g)
    assert at(g, 'LavenderTown_hns') and g.state()['y'] == 23, g.describe()
    print('ok  Champion without the ticket: the south road is blocked', flush=True)

    g.warp('PalletTown_Frlg', 10, 9)
    texts = drive(g, idle, taps=300)
    assert any('PROFESSOR OAK called' in t for t in texts), texts
    assert g.flag('FLAG_POX_FRONTIER_MOM_TOLD')
    shot(g, 'frontier_mom')
    g.warp('PalletTown_Frlg', 10, 9)
    g.clear_text()
    texts = drive(g, idle, taps=60)
    assert not any('PROFESSOR OAK called' in t for t in texts), 'MOM called twice'
    print('ok  MOM calls the new Champion over to OAK on reaching Pallet, once', flush=True)

    g.warp('PalletTown_ProfessorOaksLab_Frlg', 6, 5)
    settle(g)
    g.tap(K.KEY_UP, hold=2, wait=8)
    texts = drive(g, idle, taps=400)
    ticket = const('ITEM_SS_TICKET', 'items.h')
    assert bag(g, ticket) == 1, texts
    assert g.flag('FLAG_POX_SS_TICKET')
    assert any('south of LAVENDER' in t for t in texts), texts
    shot(g, 'frontier_oak')
    print('ok  OAK gives the S.S. TICKET and sends the player south of LAVENDER TOWN', flush=True)

    # SNORLAX (POKe FLUTE, test_lavender_snorlax.py) is the road's own gate.
    g.flag('FLAG_POX_HIDE_LAVENDER_SNORLAX', True)
    south_road(g)
    assert at(g, 'PlasticOx_Harbor'), g.describe()
    shot(g, 'frontier_pier')
    print('ok  with the ticket: the south road runs onto the ferry pier', flush=True)


def stand_at_desk(g, tier):
    lobby, _, stand = HOUSES[tier]
    g.flag('FLAG_POX_SS_TICKET', True)
    g.warp(lobby, *stand)
    settle(g)
    assert at(g, lobby), g.describe()
    g.clear_text()
    g.tap(K.KEY_UP, hold=2, wait=8)


def refusals():
    for tier in ('LC', 'PU'):
        g = champion()
        stand_at_desk(g, tier)
        texts = drive(g, idle, taps=300)
        assert any('rules' in t for t in texts) and not in_battle(g), texts
        print(f'ok  {tier} house refuses an over-tier party: {texts[-1]!r}', flush=True)


def party_levels(g):
    stride = g.sizes['gParties'] // 24
    return [g.u8(g.syms['gParties'] + i * stride + 0x54) for i in range(6)]


def party_level(g):
    return max(party_levels(g))


def battle_levels(g):
    """(player battler level, opponent battler level) once the battle asks for an action."""
    for _ in range(2000):
        if g.controller('HandleInputChooseAction'):
            break
        g.tap(K.KEY_A, hold=1, wait=4)
    lay = [g.u32(g.syms['gMetamonTestLayout'] + i * 4) for i in range(16)]
    base = g.syms['gBattleMons']
    return g.u8(base + lay[10] + 2), g.u8(base + lay[6] + lay[10] + 2)  # level follows hp


def whiteouts(g):
    # SaveBlock1.gameStats[GAME_STAT_WHITEOUTS] ^ SaveBlock2.encryptionKey (see test_league.py)
    stat = int(re.search(r'#define GAME_STAT_WHITEOUTS\s+(\d+)', (ROOT / 'include/constants/game_stat.h').read_text())[1])
    sb1 = g.u32(g.syms['gSaveBlock1Ptr'])
    sb2 = g.u32(g.syms['gSaveBlock2Ptr'])
    return g.u32(sb1 + 0x159C + 4 * stat) ^ g.u32(sb2 + 0xAC)


_BP_OFFSET = []


def native(g, fn, var8004=None):
    import struct
    from test_sudowoodo_v1 import opcode, run_code
    code = b''
    if var8004 is not None:
        code += opcode(g, 'setvar') + struct.pack('<HH', 0x8004, var8004)
    assert run_code(g, code + opcode(g, 'callnative') + struct.pack('<I', g.syms[fn] | 1)), fn


def bp(g):
    """frontier.battlePoints, found once by paying a marker amount through the game."""
    sb2 = g.u32(g.syms['gSaveBlock2Ptr'])
    if not _BP_OFFSET:
        before = [g.u16(sb2 + o) for o in range(0, 0xF00, 2)]
        native(g, 'GiveFrontierBattlePoints', 1234)
        hits = [i * 2 for i, v in enumerate(before) if g.u16(sb2 + i * 2) == v + 1234]
        assert len(hits) == 1, hits
        _BP_OFFSET.append(hits[0])
        g.write(sb2 + hits[0], before[hits[0] // 2], 2)
    return g.u16(sb2 + _BP_OFFSET[0])


def set_bp(g, value):
    bp(g)
    g.write(g.u32(g.syms['gSaveBlock2Ptr']) + _BP_OFFSET[0], value, 2)


def challenge(g, win):
    """Talk to the desk in front of the player and play one battle; returns its texts and levels."""
    g.clear_text()
    g.tap(K.KEY_UP, hold=2, wait=8)
    drive(g, in_battle, taps=600)
    assert party_level(g) == 100 and min(l for l in party_levels(g) if l) == 100, party_levels(g)
    levels = battle_levels(g)
    finish_trainer(g, win)
    return drive(g, idle, taps=300), levels


def ou_challenge():
    import struct
    from test_sudowoodo_v1 import opcode, run_code
    g = champion()
    species = tier_species('OU')
    # A level-30 TAUROS in the last slot shows the house lending level 100 and
    # handing the real level back.
    tauros = const('SPECIES_TAUROS', 'species.h')
    assert run_code(g, opcode(g, 'callnative') + struct.pack('<I', g.syms['ScrCmd_createmon'] | 1)
                    + struct.pack('<BBHHI', 0, 5, tauros, 30, 0))
    own = party_levels(g)
    assert own[5] == 30, own
    streak, losses = const_var('VAR_POX_FRONTIER_STREAK_OU'), const_var('VAR_POX_FRONTIER_LOSSES')
    set_bp(g, 0)
    lost_before = whiteouts(g)
    assert lost_before < 100, ('implausible whiteout count; check gameStats offset', lost_before)
    stand_at_desk(g, 'OU')
    drive(g, in_battle, taps=600)
    assert party_levels(g) == [100 if l else 0 for l in own], party_levels(g)
    mine, foe_level = battle_levels(g)
    assert (mine, foe_level) == (100, 100), (mine, foe_level)
    foe = g.u16(g.syms['gBattleMons'] + g.u32(g.syms['gMetamonTestLayout'] + 6 * 4))
    assert foe in species, foe
    finish_trainer(g, True)
    texts = drive(g, idle, taps=300)
    assert at(g, 'BattleFrontier_BattleTowerLobby'), g.describe()
    assert party_levels(g) == own, (party_levels(g), own)
    assert g.var(streak) == 1 and bp(g) == 3, (g.var(streak), bp(g))
    assert g.flag('FLAG_POX_FRONTIER_CLEARED_OU') and any('You won' in t for t in texts), texts
    shot(g, 'frontier_win')
    print(f'ok  OU house (BATTLE TOWER): one battle at level 100 vs an OU pool team; streak 1, 3 BP, levels back to {own}', flush=True)

    g.setvar(streak, 34)
    texts, _ = challenge(g, True)
    assert g.var(streak) == 35 and g.flag('FLAG_SYS_TOWER_SILVER') and not g.flag('FLAG_SYS_TOWER_GOLD'), texts
    assert bp(g) == 3 + 33 and any('silver symbol' in t for t in texts), (bp(g), texts)
    g.setvar(streak, 69)
    texts, _ = challenge(g, True)
    assert g.var(streak) == 70 and g.flag('FLAG_SYS_TOWER_GOLD'), texts
    assert bp(g) == 36 + 63 and any('gold symbol' in t for t in texts), (bp(g), texts)
    assert party_levels(g) == own
    print('ok  35 straight earns the silver symbol (+30 BP), 70 the gold one (+60 BP)', flush=True)

    texts, _ = challenge(g, False)
    assert at(g, 'BattleFrontier_BattleTowerLobby'), g.describe()
    assert any('ends your' in t for t in texts), texts
    assert g.var(streak) == 0 and g.var(losses) == 1, (g.var(streak), g.var(losses))
    assert whiteouts(g) == lost_before, ('a Frontier loss counted as a whiteout', lost_before, whiteouts(g))
    assert party_levels(g) == own, (party_levels(g), own)
    stride = g.sizes['gParties'] // 24
    hp = [g.u16(g.syms['gParties'] + i * stride + 0x56) for i in range(6)]
    assert all(h > 0 for h in hp if h), hp
    assert g.flag('FLAG_SYS_TOWER_GOLD'), 'a loss took the symbol away'
    print('ok  a loss ends the streak, counts on the FRONTIER PASS (not the card whiteouts), heals, restores levels', flush=True)


def tier_battles():
    """One real battle in every other house. The fixture party is over most tiers,
    so the challenge starts past the desk's rules check (refusals() covers that)."""
    from test_sudowoodo_v1 import opcode
    from test_qol import begin_code
    import struct
    for i, tier in enumerate(['LC', 'PU', 'NU', 'RU', 'UU', 'UBERS']):
        g = champion()
        own = party_levels(g)
        g.flag('FLAG_POX_SS_TICKET', True)
        lobby = {'LC': 'BattleFrontier_BattlePyramidLobby', 'PU': 'BattleFrontier_BattlePikeLobby',
                 'NU': 'BattleFrontier_BattleFactoryLobby', 'RU': 'BattleFrontier_BattleArenaLobby',
                 'UU': 'BattleFrontier_BattlePalaceLobby', 'UBERS': 'BattleFrontier_BattleDomeLobby'}[tier]
        g.warp(lobby, *{'LC': (7, 13), 'PU': (5, 6), 'NU': (4, 8), 'RU': (7, 8), 'UU': (5, 7), 'UBERS': (5, 11)}[tier])
        settle(g)
        begin_code(g, opcode(g, 'setvar') + struct.pack('<HH', 0x8004, i)
                   + opcode(g, 'callnative') + struct.pack('<I', g.syms['PoxFrontier_Begin'] | 1)
                   + opcode(g, 'goto') + struct.pack('<I', g.syms[f'PoxFrontier_{tier}_Battle']))
        drive(g, in_battle, taps=600)
        want = 5 if tier == 'LC' else 100
        levels = battle_levels(g)
        assert levels == (want, want), (tier, levels)
        foe = g.u16(g.syms['gBattleMons'] + g.u32(g.syms['gMetamonTestLayout'] + 6 * 4))
        assert foe in tier_species(tier), (tier, foe)
        finish_trainer(g, True)
        texts = drive(g, idle, taps=300)
        assert any('You won' in t for t in texts), (tier, texts)
        assert at(g, lobby) and g.flag(f'FLAG_POX_FRONTIER_CLEARED_{tier}'), tier
        assert g.var(const_var(f'VAR_POX_FRONTIER_STREAK_{tier}')) == 1, tier
        assert party_levels(g) == own, (tier, party_levels(g), own)
        print(f'ok  {tier} house: a {tier} pool team at level {want}, both sides; levels restored after', flush=True)


def scott_pass():
    g = champion()
    g.flag('FLAG_POX_SS_TICKET', True)
    g.setvar(const_var('VAR_HAS_ENTERED_BATTLE_FRONTIER'), 0)
    assert not g.flag('FLAG_SYS_FRONTIER_PASS')
    g.warp('BattleFrontier_ReceptionGate', 4, 13)
    texts = drive(g, idle, taps=400)
    assert any('SCOTT' in t for t in texts) and any('FRONTIER PASS' in t for t in texts), texts
    assert g.flag('FLAG_SYS_FRONTIER_PASS') and g.flag('FLAG_HIDE_BATTLE_FRONTIER_RECEPTION_GATE_SCOTT'), texts
    shot(g, 'frontier_scott_pass')
    print('ok  first visit: SCOTT hands over the FRONTIER PASS and leaves', flush=True)

    # A save from before the pass came back: visited, no pass, no SCOTT in the gate.
    g = champion()
    g.flag('FLAG_POX_SS_TICKET', True)
    g.setvar(const_var('VAR_HAS_ENTERED_BATTLE_FRONTIER'), 1)
    g.warp('BattleFrontier_ReceptionGate', 1, 4)
    settle(g)
    assert g.flag('FLAG_HIDE_BATTLE_FRONTIER_RECEPTION_GATE_SCOTT'), 'SCOTT still standing in the gate'
    g.clear_text()
    g.tap(K.KEY_LEFT, hold=2, wait=8)
    g.tap(K.KEY_A, hold=1, wait=8)
    texts = drive(g, idle, taps=300)
    assert g.flag('FLAG_SYS_FRONTIER_PASS'), texts
    print('ok  an earlier visitor gets the FRONTIER PASS from the old pass desk', flush=True)

    # The pass screen: symbols and the LOSSES count, opened from the start menu.
    g.flag('FLAG_SYS_TOWER_SILVER', True)
    g.flag('FLAG_SYS_PYRAMID_SILVER', True)
    g.flag('FLAG_SYS_PYRAMID_GOLD', True)
    g.setvar(const_var('VAR_POX_FRONTIER_LOSSES'), 7)
    g.tap(K.KEY_START, hold=2, wait=30)
    actions = [g.u8(g.syms['sCurrentStartMenuActions'] + i) for i in range(g.u8(g.syms['sNumStartMenuActions']))]
    player = 4  # MENU_ACTION_PLAYER (src/start_menu.c)
    assert player in actions, actions
    for _ in range(12):
        if g.u8(g.syms['sStartMenuCursorPos']) == actions.index(player):
            break
        g.tap(K.KEY_DOWN, hold=2, wait=10)
    g.tap(K.KEY_A, hold=2, wait=10)
    g.frame(240)
    assert g.u32(g.syms['gMain'] + 4) & ~1 == g.syms['CB2_FrontierPass'] & ~1, 'FRONTIER PASS did not open'
    shot(g, 'frontier_pass_screen')
    g.tap(K.KEY_B, hold=2, wait=10)
    g.frame(120)
    print('ok  the start menu opens the FRONTIER PASS (screenshot: frontier_pass_screen)', flush=True)


def salesman():
    g = champion()
    g.warp('BattleFrontier_Lounge7', 2, 6)
    settle(g)
    set_bp(g, 20)
    g.clear_text()
    g.tap(K.KEY_UP, hold=2, wait=8)
    seen = []
    for _ in range(300):
        g.tap(K.KEY_A, hold=1, wait=8)
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if bp(g) != 20:
            break
    assert bp(g) == 4, (bp(g), seen)    # SMALL DESK, 16 BP
    for _ in range(200):
        if idle(g):
            break
        g.tap(K.KEY_B, hold=1, wait=8)
    assert idle(g), seen
    assert any('SECRET BASE' in t for t in seen), seen
    print('ok  Lounge 7 SECRET BASE salesman: a SMALL DESK for 16 BP', flush=True)


if __name__ == '__main__':
    static_checks()
    handoff()
    scott_pass()
    refusals()
    ou_challenge()
    tier_battles()
    salesman()
    print('PASS: Battle Frontier', flush=True)
