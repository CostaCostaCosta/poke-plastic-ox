#!/usr/bin/env python3
"""Postgame Ho-Oh questline, played in mGBA: Kimono Girls, RAINBOW WING, Navel Rock summit.

Static part: the five Lv. 100 ADV OU sixes (ids 999-1003) are Gen 3-legal,
each carries its own Eeveelution and none of the other four, no legendaries;
trainers.party carries the authored blocks verbatim; every line of the quest
is unique and fits the text box.

Emulator part, in quest order, walking with the D-pad between stops:
* before the Hall of Fame, and after it without MORTY's challenge flag, all six
  Kimono NPCs say exactly what they say today and nobody battles;
* MORTY (outside the sage office) opens the challenge for a save that already
  has ENTEI, RAIKOU and SUICUNE registered;
* each of the five dancers asks first, can be declined, fights ONE single
  battle with the authored six at Lv. 100 (read from the enemy party in RAM)
  and never battles again; wins are tracked one by one, survive save/reload
  and a later loss; the mistress by the door counts 0..5 and never battles;
* MORTY hands over the RAINBOW WING and MYSTIC TICKET once, not twice;
* Navel Rock Up1: the SILVER WING alone does not open the ladder (both tiles
  beside it turn the player back), the RAINBOW WING does, and the four ladder
  rooms are walked up and down;
* the ferry lists NAVEL ROCK only after the Hall of Fame with the MYSTIC TICKET,
  sails there, the island sailor sails back, and the whole climb from the
  harbor to the summit needs no field move;
* HO-OH is exactly Lv. 100 with its pinned moves; fleeing or winning sets GONE
  and empties the summit until PoxPostgame_Respawn / a cleared GONE flag; a
  blackout sets neither flag; catching sets CAUGHT for good and leaves exactly
  one HO-OH in the player's hands.

Screenshots: plastic_ox/demo/shots/postgame_hooh_*.png
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import pox_fixtures  # noqa: E402
from pox_fixtures import ROOT, at, finish_trainer, game, save_reload, shot as _shot  # noqa: E402
from test_dance_theater import enemy_party  # noqa: E402
from test_sudowoodo_v1 import (bag, battle_mon, const, give_item, in_battle, in_overworld,  # noqa: E402
                               opcode, run_code, settle, throw_ball, wait_for_battle)
from walk_leg1 import navigate  # noqa: E402
from walklib import K  # noqa: E402

SHOTS = ROOT / 'plastic_ox/demo/shots'
THEATER, CITY = 'PlasticOx_DanceTheater', 'EcruteakCity_hns'
PIER, HARBOR = 'PlasticOx_Harbor', 'NavelRock_Harbor'
FORK, TOP = 'NavelRock_Fork', 'NavelRock_Top'
UPS = ['NavelRock_Up1', 'NavelRock_Up2', 'NavelRock_Up3', 'NavelRock_Up4']
PARTY_FILE = ROOT / 'plastic_ox/alpha/postgame_hooh/trainers.party'
EEVEELUTIONS = ['JOLTEON', 'FLAREON', 'VAPOREON', 'ESPEON', 'UMBREON']     # ids 999..1003, contract order
LEGENDARIES = {'ARTICUNO', 'ZAPDOS', 'MOLTRES', 'MEWTWO', 'MEW', 'RAIKOU', 'ENTEI', 'SUICUNE', 'LUGIA', 'HO_OH',
               'CELEBI', 'REGIROCK', 'REGICE', 'REGISTEEL', 'LATIAS', 'LATIOS', 'KYOGRE', 'GROUDON', 'RAYQUAZA',
               'JIRACHI', 'DEOXYS'}
# dancer -> (tile to stand on, key that faces her, a phrase of her ask line, of her beaten line)
STAGE = {
    'JOLTEON': ((7, 4), K.KEY_LEFT, 'spark figure is mine', 'ahead of the beat'),
    'FLAREON': ((13, 4), K.KEY_RIGHT, 'ember figure is not gentle', 'walked through it'),
    'VAPOREON': ((10, 3), K.KEY_UP, 'tide figure is patience', 'rush the tide'),
    'ESPEON': ((8, 4), K.KEY_UP, 'mirror figure hands on', 'broke the chain'),
    'UMBREON': ((12, 4), K.KEY_UP, 'moon figure is danced', 'ended facing you'),
}
MATRON = ((5, 14), K.KEY_DOWN)
COUNTS = ['None of my five girls', 'beaten one of my girls', 'beaten two of my girls', 'beaten three of my girls',
          'beaten four of my girls', 'All five of my girls']
HO_OH_MOVES = ['MOVE_SACRED_FIRE', 'MOVE_RECOVER', 'MOVE_ANCIENT_POWER', 'MOVE_FUTURE_SIGHT']


def shot(g, name):
    pox_fixtures.SHOTS = SHOTS
    SHOTS.mkdir(parents=True, exist_ok=True)
    _shot(g, 'postgame_hooh_' + name)


def plain(t):
    t = t.replace("\\'", "'").replace('。', '.').replace('？', '?').replace('ー', '-').replace('！', '!')
    return ' '.join(re.sub(r'\{\w+\}|<\w+>', ' ', t).split())


def said(texts, phrase):
    return any(phrase in plain(t) for t in texts)


def authored():
    """[(trainer id name, [(species const, level, moves, ability, item)])] from the canonical party file."""
    from test_trainer_teams_v2 import parse, parse_mon, split_block
    blocks = parse(PARTY_FILE.read_text())
    return {tid: (split_block(body)[0], [parse_mon(b) for b in split_block(body)[1]]) for tid, body in blocks.items()}


def static_checks():
    import pox_progression as P
    from test_trainer_teams_v2 import ABILITIES, hidden_power_type, parse
    teams = authored()
    assert list(teams) == ['TRAINER_PLASTIC_OX_KIMONO_PG_' + e for e in EEVEELUTIONS], list(teams)
    opponents = (ROOT / 'include/constants/opponents.h').read_text()
    live = parse((ROOT / 'src/data/trainers.party').read_text())
    canon = parse(PARTY_FILE.read_text())
    strategies = set()
    for n, (tid, (header, mons)) in enumerate(teams.items()):
        own = EEVEELUTIONS[n]
        assert re.search(rf'^#define {tid} {999 + n}$', opponents, re.M), tid
        assert live[tid].strip() == canon[tid].strip(), f'{tid}: trainers.party differs from {PARTY_FILE.name}'
        head = '\n'.join(header)
        assert 'Double Battle: No' in head and 'AI: Basic Trainer / Smart Switching / PP Stall Prevention' in head, head
        species = [m['species'].removeprefix('SPECIES_') for m in mons]
        assert len(mons) == 6 and len(set(species)) == 6, (tid, species)
        assert set(species) & set(EEVEELUTIONS) == {own}, (tid, species)
        assert not set(species) & LEGENDARIES, (tid, species)
        strategies.add(frozenset(species))
        for m in mons:
            sp = m['species']
            assert m['level'] == 100, (tid, sp, m['level'])
            assert P.tier_of(sp) in ('OU', 'UUBL', 'UU', 'RU', 'NU', 'PU'), (sp, P.tier_of(sp))
            assert m['ability'].replace(' ', '_').upper() in ABILITIES[sp], (sp, m['ability'])
            assert sum(m['evs'].values()) <= 510 and max(m['evs'].values()) <= 252, (sp, m['evs'])
            assert m['item'] in ('Leftovers', 'Choice Band'), (sp, m['item'])
            assert len(m['moves']) == 4 and len(set(m['moves'])) == 4, (sp, m['moves'])
            for move in m['moves']:
                ok, why = P.move_legal_adv(sp, move, 100)
                assert ok, (tid, sp, move, why)
        hp = {m['species']: hidden_power_type(m['ivs']) for m in mons if 'MOVE_HIDDEN_POWER' in m['moves']}
        want = {'JOLTEON': {'SPECIES_JOLTEON': 'Grass'}, 'FLAREON': {'SPECIES_FLAREON': 'Grass'},
                'ESPEON': {'SPECIES_ESPEON': 'Fire'}}.get(own, {})
        assert hp == want, (tid, hp)
    # Gen 3 abilities of the five signatures (Flareon has no Guts before Gen 5).
    sig = {m['species']: m['ability'] for _, mons in teams.values() for m in mons
           if m['species'].removeprefix('SPECIES_') in EEVEELUTIONS}
    assert sig == {'SPECIES_JOLTEON': 'Volt Absorb', 'SPECIES_FLAREON': 'Flash Fire', 'SPECIES_VAPOREON': 'Water Absorb',
                   'SPECIES_ESPEON': 'Synchronize', 'SPECIES_UMBREON': 'Synchronize'}, sig
    assert len(strategies) == 5
    # 1004 when the Kimono Girls were the last ids; later trainers (DR. FUJI, 1004) only raise it.
    assert int(re.search(r'^#define TRAINERS_COUNT_EMERALD (\d+)$', opponents, re.M)[1]) >= 1004
    assert int(re.search(r'^#define MAX_TRAINERS_COUNT_EMERALD (\d+)$', opponents, re.M)[1]) >= 1004
    print('ok  static: five Lv. 100 sixes (ids 999-1003), own Eeveelution only, no legendaries, ADV-legal moves', flush=True)

    inc = (ROOT / 'data/scripts/plastic_ox_postgame_hooh.inc').read_text()
    strings = re.findall(r'^\w+::\n\t\.string "(.*)\$"', inc, re.M)
    assert len(strings) == len(set(strings)) == 33, len(strings)
    everything = ''.join((ROOT / f'data/scripts/{f}').read_text() for f in ('plastic_ox_story.inc', 'plastic_ox_postgame.inc'))
    for body in strings:
        assert body not in everything
        for line in re.split(r'\\[npl]', body):
            assert len(line) <= 34, line
    assert inc.count('trainerbattle') == 5 and 'trainerbattle_no_intro' in inc
    matron = inc[inc.index('PoxPgHoOh_Matron::'):inc.index('PoxPgHoOh_GateEast::')]
    assert 'trainerbattle' not in matron
    theater = json.loads((ROOT / f'data/maps/{THEATER}/map.json').read_text())
    kimono = [o['script'] for o in theater['object_events'] if o['script'].startswith('PoxPgHoOh_')]
    assert sorted(kimono) == sorted('PoxPgHoOh_' + n for n in ('Sayo', 'Zuki', 'Naoko', 'Kuni', 'Miki', 'Matron')), kimono
    assert all(o['trainer_type'] == 'TRAINER_TYPE_NONE' for o in theater['object_events'])
    top = (ROOT / f'data/maps/{TOP}/scripts.inc').read_text()
    assert 'setwildbattle SPECIES_HO_OH, 100\n' in top
    assert 'pox_pg_battle_result FLAG_POX_PG_CAUGHT_HO_OH, FLAG_POX_PG_GONE_HO_OH' in top
    for old in ('FLAG_CAUGHT_HO_OH', 'FLAG_DEFEATED_HO_OH', 'FLAG_HIDE_HO_OH'):
        for name in UPS + [TOP]:
            for f in ('map.json', 'scripts.inc'):
                assert old not in (ROOT / f'data/maps/{name}/{f}').read_text(), (name, f, old)
    print(f'ok  static: {len(strings)} unique lines <= 34 chars; six Kimono objects, five battle scripts, the mistress has none;'
          ' summit on the contract flags', flush=True)


# ------------------------------------------------------------------ emulator
def pos(g):
    s = g.state()
    return s['x'], s['y']


def idle(g):
    return g.u8(g.syms['sGlobalScriptContextStatus']) == 2 and not in_battle(g) and in_overworld(g)


def step(g, key, n=1):
    for _ in range(n):
        start = (g.state()['group'], g.state()['num'], pos(g))
        for _ in range(3):
            g.hold(key, 4)
            g.frame(20)
            if (g.state()['group'], g.state()['num'], pos(g)) != start:
                break


def drive(g, until, taps=900, no_at=None, key=K.KEY_A):
    """Tap A (B while the text contains no_at) until until(g); returns the messages seen."""
    seen = []
    for _ in range(taps):
        t = g.text()
        if t and (not seen or seen[-1] != t):
            seen.append(t)
        if until(g):
            return seen
        g.tap(K.KEY_B if no_at and no_at in plain(t) else key, hold=1, wait=6)
    shot(g, 'drive_timeout')
    raise AssertionError(f'drive timed out at {g.describe()}; texts: {seen[-3:]}')


def speak(g, key, no_at=None, taps=900):
    """Face key, press A, play the conversation out. Stops when a battle starts."""
    assert settle(g)
    g.clear_text()
    g.tap(key, hold=2, wait=16)
    g.tap(K.KEY_A, hold=2, wait=16)
    texts = drive(g, lambda g: in_battle(g) or idle(g), taps=taps, no_at=no_at)
    g.frame(20)
    return texts, in_battle(g)


def goto(g, name, x, y):
    assert settle(g)
    g.warp(name, x, y)
    g.frame(60)
    assert settle(g) and at(g, name), g.describe()
    g.write(g.syms['gBattleTypeFlags'], 0, 4)      # stale after a battle; the walkers assert on it


def through(g, warp, dest, key=None):
    """Walk onto a warp tile (pressing key into it if it is a door) and arrive in dest."""
    try:
        navigate(g, warp)
    except AssertionError:
        pass                                     # stepping on a ladder warps mid-walk
    for _ in range(30):
        if at(g, dest):
            break
        if key:
            g.tap(key, hold=8, wait=18)
        g.frame(20)
    g.frame(120)
    assert at(g, dest), ('never reached', dest, g.describe())


def species(name):
    return const('SPECIES_' + name, 'species.h')


def won_flags(g):
    return [e for e in EEVEELUTIONS if g.flag('FLAG_POX_PG_KIMONO_WON_' + e)]


def clear_battle(g):
    assert settle(g)
    g.write(g.syms['gBattleTypeFlags'], 0, 4)


def talk_to(g, who, no_at=None):
    spot, key = MATRON if who == 'MATRON' else STAGE[who][:2]
    navigate(g, spot)
    return speak(g, key, no_at=no_at)


def theater_lines(g):
    """What each of the six says, in story mode; fails if anyone battles."""
    out = {}
    for who in EEVEELUTIONS + ['MATRON']:
        texts, battle = talk_to(g, who)
        assert not battle and texts, (who, texts)
        out[who] = [plain(t) for t in texts]
    return out


def set_caught(g, names):
    from test_pokedex import FLAG_SET_CAUGHT, ROM_SIZE
    code = b''.join(opcode(g, 'callnative') + struct.pack('<IHH', (g.syms['Scrcmd_getsetpokedexflag'] | 1) + ROM_SIZE,
                                                          species(n), FLAG_SET_CAUGHT) for n in names)
    assert run_code(g, code + opcode(g, 'releaseall'))


def kimono(g):
    teams = authored()
    for flag in ('FLAG_POX_STORY_STARTER', 'FLAG_ADVENTURE_STARTED'):
        g.flag(flag, True)

    # 1. Story mode is untouched by either half of the gate.
    goto(g, THEATER, 10, 16)
    base = theater_lines(g)
    assert any('NAOKO' in t for t in base['JOLTEON']), base['JOLTEON']
    g.flag('FLAG_SYS_GAME_CLEAR', True)
    assert theater_lines(g) == base, 'Hall of Fame alone changed the theater'
    g.flag('FLAG_SYS_GAME_CLEAR', False)
    g.flag('FLAG_POX_PG_KIMONO_CHALLENGE', True)
    assert theater_lines(g) == base, 'the challenge flag alone (no Hall of Fame) changed the theater'
    g.flag('FLAG_POX_PG_KIMONO_CHALLENGE', False)
    assert not won_flags(g)
    print('ok  before the Hall of Fame, and after it without the challenge, all six speak their story lines; no battle',
          flush=True)

    # 2. MORTY: intro only without the beasts; with them (already caught) he opens the challenge.
    g.flag('FLAG_SYS_GAME_CLEAR', True)
    goto(g, CITY, 41, 24)
    texts, battle = speak(g, K.KEY_UP)
    assert said(texts, 'You came back as CHAMPION') and not battle, texts
    assert g.flag('FLAG_POX_PG_MORTY_MET') and not g.flag('FLAG_POX_PG_KIMONO_CHALLENGE')
    set_caught(g, ['ENTEI', 'RAIKOU', 'SUICUNE'])
    texts, _ = speak(g, K.KEY_UP)
    assert said(texts, 'KIMONO GIRLS at the DANCE THEATER'), texts
    assert g.flag('FLAG_POX_PG_KIMONO_CHALLENGE') and not g.flag('FLAG_POX_PG_GOT_RAINBOW_WING')
    shot(g, 'morty_challenge')
    print('ok  MORTY: no challenge without the beasts; a save with all three registered gets it on the next talk', flush=True)

    # 3. The mistress explains once, then counts.
    #    A save that danced the main-story troupe battle but never collected the EEVEE gets it first.
    goto(g, THEATER, 10, 16)
    for s in EEVEELUTIONS:
        g.flag('FLAG_POX_KIMONO_' + s, True)
    texts, battle = talk_to(g, 'MATRON')
    assert g.flag('FLAG_POX_GIFT_KIMONO') and said(texts, 'dance partner') and not battle, texts
    assert not g.flag('FLAG_POX_PG_KIMONO_BRIEFED')
    texts, battle = talk_to(g, 'MATRON')
    assert said(texts, 'five figures') and said(texts, COUNTS[0]) and not battle, texts
    assert g.flag('FLAG_POX_PG_KIMONO_BRIEFED')
    shot(g, 'matron')
    texts, battle = talk_to(g, 'MATRON')
    assert not said(texts, 'five figures') and said(texts, COUNTS[0]) and not battle, texts
    print('ok  mistress: explains HO-OH, the rite and the five dancers once, then reports "none beaten"; no battle', flush=True)

    def battle_with(who, win):
        n = EEVEELUTIONS.index(who)
        tid = 'TRAINER_PLASTIC_OX_KIMONO_PG_' + who
        texts, battle = talk_to(g, who)
        assert battle and said(texts, STAGE[who][2]), (who, texts)
        assert g.u16(g.syms['gTrainerBattleParameter'] + 2) == 999 + n, g.u16(g.syms['gTrainerBattleParameter'] + 2)
        types = g.u32(g.syms['gBattleTypeFlags'])
        assert types & 8 and not types & 1, hex(types)               # TRAINER, not DOUBLE
        want = [(species(m['species'].removeprefix('SPECIES_')), 100) for m in teams[tid][1]]
        got = enemy_party(g)
        assert got == want, (who, got, want)
        if who == 'JOLTEON':
            for _ in range(600):
                g.frame(1)
            shot(g, 'battle_sayo')
        finish_trainer(g, win)
        names = ', '.join(m['name'] for m in teams[tid][1])
        return names

    # 4. SAYO: decline, then win.
    texts, battle = talk_to(g, 'JOLTEON', no_at='Shall we?')
    assert not battle and said(texts, "I'll be on this mark") and not won_flags(g), texts
    shot(g, 'stage')
    names = battle_with('JOLTEON', True)
    clear_battle(g)
    assert at(g, THEATER) and won_flags(g) == ['JOLTEON'], won_flags(g)
    texts, battle = talk_to(g, 'JOLTEON')
    assert not battle and said(texts, STAGE['JOLTEON'][3]) and not said(texts, 'Shall we'), texts
    print(f'ok  SAYO: NO declines; YES starts trainer 999, single, all Lv. 100: {names}; her flag alone is set; no rematch',
          flush=True)
    texts, battle = talk_to(g, 'MATRON')
    assert said(texts, COUNTS[1]) and not battle, texts

    # 5. Wins survive save/reload and a loss to the next dancer.
    save_reload(g)
    assert at(g, THEATER) and won_flags(g) == ['JOLTEON'], (g.describe(), won_flags(g))
    battle_with('FLAREON', False)
    assert not at(g, THEATER), ('a loss should black out', g.describe())
    assert won_flags(g) == ['JOLTEON'], won_flags(g)
    lost_to = g.describe()
    goto(g, THEATER, 10, 16)
    texts, battle = talk_to(g, 'MATRON')
    assert said(texts, COUNTS[1]) and not battle, texts
    print(f'ok  SAYO\'s win survives save/reload; losing to ZUKI blacks out ({lost_to}) and keeps it; count still one',
          flush=True)

    # 6. The other four, one at a time, with the count after each.
    for count, who in enumerate(['FLAREON', 'VAPOREON', 'ESPEON', 'UMBREON'], 2):
        names = battle_with(who, True)
        clear_battle(g)
        assert at(g, THEATER) and len(won_flags(g)) == count and who in won_flags(g), (who, won_flags(g))
        texts, battle = talk_to(g, who)
        assert not battle and said(texts, STAGE[who][3]), (who, texts)
        texts, battle = talk_to(g, 'MATRON')
        assert said(texts, COUNTS[count]) and not battle, (count, texts)
        print(f'ok  {teams["TRAINER_PLASTIC_OX_KIMONO_PG_" + who][0][0].splitlines()[0][6:]}: trainer {999 + EEVEELUTIONS.index(who)},'
              f' Lv. 100: {names}; mistress counts {count}', flush=True)
    assert said(texts, 'Go to MORTY') and said(texts, "outside the sages' office"), texts
    shot(g, 'matron_all_five')
    # A save that never heard the briefing still gets the five-win line, not the briefing.
    g.flag('FLAG_POX_PG_KIMONO_BRIEFED', False)
    texts, battle = talk_to(g, 'MATRON')
    assert said(texts, COUNTS[5]) and not said(texts, 'five figures') and not battle, texts
    print('ok  five wins: the mistress sends the player to MORTY outside the sage office; she never battled', flush=True)

    # 7. Out of the door and up the street to MORTY, on foot.
    through(g, (10, 17), CITY, key=K.KEY_DOWN)
    navigate(g, (41, 24))
    wing, ticket = const('ITEM_RAINBOW_WING', 'items.h'), const('ITEM_MYSTIC_TICKET', 'items.h')
    assert bag(g, wing) == 0 and bag(g, ticket) == 0
    texts, _ = speak(g, K.KEY_UP)
    assert said(texts, 'This is the RAINBOW WING') and said(texts, 'summit of NAVEL ROCK'), texts
    assert g.flag('FLAG_POX_PG_GOT_RAINBOW_WING') and g.flag('FLAG_POX_PG_GOT_MYSTIC_TICKET')
    assert bag(g, wing) == 1 and bag(g, ticket) == 1
    shot(g, 'morty_wing')
    texts, _ = speak(g, K.KEY_UP)
    assert bag(g, wing) == 1 and bag(g, ticket) == 1 and not said(texts, 'This is the RAINBOW WING'), texts
    print('ok  theater door -> street -> MORTY on foot: RAINBOW WING + MYSTIC TICKET, once; a second talk gives nothing',
          flush=True)
    goto(g, THEATER, 10, 16)
    texts, battle = talk_to(g, 'MATRON')
    assert said(texts, "ferry from LAVENDER's pier to NAVEL ROCK") and not battle, texts
    for who in EEVEELUTIONS:
        texts, battle = talk_to(g, who)
        assert not battle and said(texts, STAGE[who][3]), (who, texts)
    print('ok  with the wing: the mistress points at the ferry and Navel Rock; all five acknowledge, none re-battles',
          flush=True)

    # 8. A champion who skipped the main-story troupe dance can still have it from NAOKO afterwards.
    for s in EEVEELUTIONS:
        g.flag('FLAG_POX_KIMONO_' + s, False)
    g.flag('FLAG_BADGE02_GET', True)
    texts, battle = talk_to(g, 'VAPOREON')
    troupe = int(re.search(r'#define TRAINER_PLASTIC_OX_KIMONO_TROUPE (\d+)', (ROOT / 'include/constants/opponents.h').read_text())[1])
    assert battle and g.u16(g.syms['gTrainerBattleParameter'] + 2) == troupe, texts
    assert len(enemy_party(g)) == 6 and enemy_party(g)[0][0] == species('EEVEE'), enemy_party(g)
    finish_trainer(g, True)
    clear_battle(g)
    assert all(g.flag('FLAG_POX_KIMONO_' + s) for s in EEVEELUTIONS) and len(won_flags(g)) == 5
    texts, battle = talk_to(g, 'VAPOREON')
    assert not battle and said(texts, STAGE['VAPOREON'][3]), texts
    print('ok  main-story troupe dance (trainer %d, EEVEE lead) is still NAOKO\'s to give when it was skipped' % troupe,
          flush=True)


def gate(g):
    wing, silver = const('ITEM_RAINBOW_WING', 'items.h'), const('ITEM_SILVER_WING', 'items.h')
    assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', wing, 1))
    give_item(g, silver, 1)
    assert bag(g, wing) == 0 and bag(g, silver) == 1
    goto(g, FORK, 5, 7)
    through(g, (4, 6), UPS[0])
    assert pos(g) == (5, 5), pos(g)
    for route, back in (((K.KEY_UP, K.KEY_UP, K.KEY_LEFT), (5, 3)), ((K.KEY_DOWN, K.KEY_LEFT, K.KEY_LEFT), (3, 5))):
        g.clear_text()
        for key in route:
            step(g, key)
        texts = drive(g, idle)
        assert said(texts, 'ANSWERS ONLY THE RAINBOW WING') and said(texts, 'ECRUTEAK'), texts
        assert at(g, UPS[0]) and pos(g) == back, (g.describe(), back)
        if back == (5, 3):
            shot(g, 'gate_shut')
    assert not g.flag('FLAG_POX_PG_NAVEL_SUMMIT_OPENED')
    print('ok  Up1 with only the SILVER WING: both tiles beside the ladder turn the player back and say why', flush=True)
    # Back out to the fork and in again: no lock-in.
    through(g, (5, 5), FORK)
    assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', silver, 1))
    give_item(g, wing, 1)
    step(g, K.KEY_DOWN)
    through(g, (4, 6), UPS[0])
    g.clear_text()
    step(g, K.KEY_UP, 2)
    step(g, K.KEY_LEFT)
    texts = drive(g, idle)
    assert said(texts, 'RAINBOW WING grows warm') and pos(g) == (4, 3) and g.flag('FLAG_POX_PG_NAVEL_SUMMIT_OPENED'), (texts, pos(g))
    shot(g, 'gate_open')
    step(g, K.KEY_LEFT)
    g.frame(120)
    assert at(g, UPS[1]) and pos(g) == (3, 3), g.describe()
    # ...and back down, then up again: the line is not repeated.
    step(g, K.KEY_RIGHT)
    step(g, K.KEY_LEFT)
    g.frame(120)
    assert at(g, UPS[0]) and pos(g) == (3, 3), g.describe()
    g.clear_text()
    step(g, K.KEY_DOWN)
    g.frame(40)
    assert idle(g) and pos(g) == (3, 4) and not g.text(), (pos(g), g.text())
    step(g, K.KEY_UP)
    g.frame(120)
    assert at(g, UPS[1]), g.describe()
    print('ok  Up1 with the RAINBOW WING: one line, the ladder opens; Up1 <-> Up2 walked both ways, no repeat', flush=True)


def climb(g, start=0):
    """From ladder room start+1 (standing where its lower ladder lands) to the summit, on foot."""
    ladders = [(3, 3), (5, 5), (3, 3), (5, 5)]            # each room's way up
    for i in range(start, 4):
        assert at(g, UPS[i]), g.describe()
        through(g, ladders[i], UPS[i + 1] if i < 3 else TOP)
    assert at(g, TOP) and pos(g) == (13, 20), g.describe()


def reenter(g):
    """Down to Up4 and straight back up: a fresh ON_TRANSITION for the summit."""
    through(g, (13, 20), UPS[3], key=K.KEY_DOWN)
    step(g, K.KEY_LEFT)
    step(g, K.KEY_RIGHT)
    g.frame(120)
    assert at(g, TOP), g.describe()


def approach(g):
    """Walk to the trigger tile. Returns True when HO-OH comes down and the battle starts."""
    navigate(g, (12, 11))
    g.clear_text()
    step(g, K.KEY_UP)
    for i in range(2400):
        g.frame(1)
        if i == 420:
            shot(g, 'descent')
        if in_battle(g):
            assert wait_for_battle(g), 'no action menu'
            return True
        if i > 90 and idle(g):
            return False
    raise AssertionError(('descent scene stuck', g.describe()))


def check_ho_oh(g):
    foe = battle_mon(g, 1)
    assert foe['species'] == species('HO_OH') and foe['level'] == 100, foe
    assert foe['moves'] == [const(m, 'moves.h') for m in HO_OH_MOVES], foe['moves']
    types = g.u32(g.syms['gBattleTypeFlags'])
    legendary = int(re.search(r'#define BATTLE_TYPE_LEGENDARY\s+\(1 << (\d+)\)', (ROOT / 'include/constants/battle.h').read_text())[1])
    assert types & (1 << legendary) and not types & 8, hex(types)
    return foe


def after_battle(g):
    texts = drive(g, idle, taps=1500, key=K.KEY_B)
    g.frame(30)
    g.write(g.syms['gBattleTypeFlags'], 0, 4)
    return texts


def empty_summit(g, why):
    reenter(g)
    assert not approach(g), 'HO-OH came down: ' + why
    assert pos(g) == (12, 10) and not g.text(), (pos(g), g.text())


def owned(g, sp):
    party = [g.party_species(i) for i in range(g.count())]
    storage = g.u32(g.syms['gPokemonStoragePtr'])
    box = [g.box_species(storage + 4 + slot * 80) for slot in range(14 * 30) if g.u8(storage + 4 + slot * 80 + 19) & 7 == 2]
    return (party + box).count(sp)


def ferry_and_summit(g):
    wing, ticket = const('ITEM_RAINBOW_WING', 'items.h'), const('ITEM_MYSTIC_TICKET', 'items.h')
    give_item(g, const('ITEM_SS_TICKET', 'items.h'), 1)
    assert bag(g, wing) == 1 and bag(g, ticket) == 1 and bag(g, const('ITEM_SILVER_WING', 'items.h')) == 0

    def captain(choose):
        """Talk to the CAPTAIN; returns (islands on the chart, texts). choose=None stays ashore."""
        assert settle(g)
        g.clear_text()
        g.tap(K.KEY_DOWN, hold=2, wait=16)
        g.tap(K.KEY_A, hold=2, wait=16)
        for _ in range(400):
            if g.task('Task_HandleScrollingMultichoiceInput') or g.task('Task_HandleMultichoiceInput'):
                break
            g.tap(K.KEY_A, hold=1, wait=6)
        else:
            raise AssertionError('the chart never opened: ' + g.text())
        g.frame(30)
        islands = g.u16(g.syms['gSpecialVar_0x8009'])
        if choose is None:
            g.tap(K.KEY_B, hold=2, wait=20)
            return islands, drive(g, idle)
        shot(g, 'ferry_chart')
        for _ in range(choose):
            g.tap(K.KEY_DOWN, hold=2, wait=12)
        g.tap(K.KEY_A, hold=2, wait=20)
        return islands, drive(g, lambda g: not at(g, PIER) and idle(g), taps=2000)

    goto(g, PIER, 14, 10)
    g.flag('FLAG_SYS_GAME_CLEAR', False)
    islands, _ = captain(None)
    assert islands == 0 and at(g, PIER), islands
    g.flag('FLAG_SYS_GAME_CLEAR', True)
    assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', ticket, 1))
    islands, _ = captain(None)
    assert islands == 0 and at(g, PIER), islands
    give_item(g, ticket, 1)
    islands, texts = captain(1)
    g.frame(120)
    assert islands == 1 and said(texts, 'NAVEL ROCK, then'), (islands, texts)
    assert at(g, HARBOR) and pos(g) == (8, 4), g.describe()
    shot(g, 'navel_rock_harbor')
    print('ok  ferry: NAVEL ROCK is off the chart before the Hall of Fame and without the MYSTIC TICKET; with both it sails'
          ' to the island harbor (8,4)', flush=True)
    texts, _ = speak(g, K.KEY_DOWN, taps=2000)
    for _ in range(60):
        if at(g, PIER) and idle(g):
            break
        g.frame(30)
    assert at(g, PIER) and pos(g) == (14, 10), (g.describe(), texts)
    assert bag(g, wing) == 1 and bag(g, ticket) == 1
    print('ok  island sailor sails back to Lavender\'s pier; nothing is taken from the BAG', flush=True)

    # The whole climb on foot, from the harbor to the summit. No field move is used anywhere.
    islands, _ = captain(1)
    g.frame(120)
    assert at(g, HARBOR), g.describe()
    through(g, (8, 2), 'NavelRock_Exterior', key=K.KEY_UP)
    through(g, (10, 10), 'NavelRock_Entrance', key=K.KEY_UP)
    through(g, (10, 5), 'NavelRock_B1F', key=K.KEY_UP)
    through(g, (18, 9), FORK, key=K.KEY_UP)
    through(g, (4, 6), UPS[0], key=K.KEY_UP)
    g.clear_text()
    climb(g)
    assert not g.text(), ('the wing line repeated', g.text())
    shot(g, 'summit')
    print('ok  harbor -> exterior -> entrance -> B1F -> fork -> Up1..Up4 -> summit, walked with the D-pad only', flush=True)

    # Encounter 1: Lv. 100, flee.
    assert not g.flag('FLAG_POX_PG_CAUGHT_HO_OH') and not g.flag('FLAG_POX_PG_GONE_HO_OH')
    assert approach(g), 'HO-OH did not come down'
    foe = check_ho_oh(g)
    shot(g, 'battle')
    lay = [g.u32(g.syms['gMetamonTestLayout'] + i * 4) for i in range(16)]
    for _ in range(40):
        if not in_battle(g):
            break
        if g.controller('HandleInputChooseAction'):
            g.write(g.syms['gBattleMons'] + 6, 9999, 2)       # speed: the escape cannot fail
            g.write(g.syms['gActionSelectionCursor'], 3)
            g.tap(K.KEY_A, hold=1, wait=2)
        for _ in range(400):
            g.tap(K.KEY_B, hold=1, wait=3)
            if not in_battle(g) or g.controller('HandleInputChooseAction'):
                break
    assert not in_battle(g) and g.u8(g.syms['gBattleOutcome']) == 4, g.u8(g.syms['gBattleOutcome'])
    texts = after_battle(g)
    assert said(texts, 'rose into the cloud') and said(texts, 'HALL OF FAME'), texts
    assert g.flag('FLAG_POX_PG_GONE_HO_OH') and not g.flag('FLAG_POX_PG_CAUGHT_HO_OH')
    shot(g, 'flew_away')
    empty_summit(g, 'after fleeing')
    print(f'ok  HO-OH descends: Lv. {foe["level"]}, Sacred Fire / Recover / AncientPower / Future Sight, legendary battle;'
          ' fleeing sets GONE and the summit is empty on return', flush=True)

    # Respawn (the Hall of Fame call) brings it back; a blackout sets neither flag.
    assert run_code(g, opcode(g, 'call') + struct.pack('<I', g.syms['PoxPostgame_Respawn']))
    assert not g.flag('FLAG_POX_PG_GONE_HO_OH')
    reenter(g)
    assert approach(g), 'HO-OH did not return after PoxPostgame_Respawn'
    check_ho_oh(g)
    finish_trainer(g, False)
    assert settle(g)
    assert not at(g, TOP), ('a loss should black out', g.describe())
    assert not g.flag('FLAG_POX_PG_GONE_HO_OH') and not g.flag('FLAG_POX_PG_CAUGHT_HO_OH')
    blackout = g.describe()
    print(f'ok  PoxPostgame_Respawn clears GONE: HO-OH is back at Lv. 100; a blackout ({blackout}) sets neither flag',
          flush=True)

    # Encounter 3: still there after the blackout; winning sets GONE.
    goto(g, UPS[3], 4, 5)
    step(g, K.KEY_RIGHT)
    g.frame(120)
    assert at(g, TOP), g.describe()
    assert approach(g), 'HO-OH gone after a blackout'
    check_ho_oh(g)
    finish_trainer(g, True)
    assert g.u8(g.syms['gBattleOutcome']) == 1, g.u8(g.syms['gBattleOutcome'])
    texts = after_battle(g)
    assert said(texts, 'rose into the cloud'), texts
    assert g.flag('FLAG_POX_PG_GONE_HO_OH') and not g.flag('FLAG_POX_PG_CAUGHT_HO_OH')
    empty_summit(g, 'after winning')
    print('ok  winning sets GONE too; the summit is empty again', flush=True)

    # Encounter 4: a cleared GONE flag brings it back; catching ends it for good.
    g.flag('FLAG_POX_PG_GONE_HO_OH', False)
    assert owned(g, species('HO_OH')) == 0
    assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', const('ITEM_POKE_BALL', 'items.h'), 20))
    give_item(g, const('ITEM_MASTER_BALL', 'items.h'), 1)
    reenter(g)
    assert approach(g), 'HO-OH did not return with GONE cleared'
    check_ho_oh(g)
    assert throw_ball(g) == 1
    for _ in range(3000):
        if g.flag('FLAG_POX_PG_CAUGHT_HO_OH') and in_overworld(g):
            break
        g.tap(K.KEY_B, hold=1, wait=6)
    assert g.flag('FLAG_POX_PG_CAUGHT_HO_OH') and not g.flag('FLAG_POX_PG_GONE_HO_OH'), g.u8(g.syms['gBattleOutcome'])
    texts = after_battle(g)
    assert not said(texts, 'rose into the cloud'), texts
    assert owned(g, species('HO_OH')) == 1, owned(g, species('HO_OH'))
    shot(g, 'caught')
    empty_summit(g, 'after the catch')
    assert run_code(g, opcode(g, 'call') + struct.pack('<I', g.syms['PoxPostgame_Respawn']))
    empty_summit(g, 'after the catch and a respawn')
    assert owned(g, species('HO_OH')) == 1
    print('ok  GONE cleared -> Lv. 100 again; caught: CAUGHT set, GONE clear, one HO-OH owned, summit empty for good'
          ' (even after PoxPostgame_Respawn)', flush=True)

    goto(g, THEATER, 10, 16)
    texts, battle = talk_to(g, 'MATRON')
    assert said(texts, 'HO-OH has chosen to travel') and not battle, texts
    print('ok  the mistress has her epilogue line once HO-OH is caught', flush=True)


def main():
    static_checks()
    if '--static' in sys.argv:
        return
    g = game()
    print('start', g.describe(), flush=True)
    kimono(g)
    gate(g)
    ferry_and_summit(g)
    print('PASS: postgame Ho-Oh questline')


if __name__ == '__main__':
    main()
