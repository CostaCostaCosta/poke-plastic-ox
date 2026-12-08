#!/usr/bin/env python3
"""The Groudon and Soul Dew postgame quests, as a player meets them (mGBA).

Static part: the tournament's final match no longer gives the RED ORB and is
otherwise unchanged; MR. STONE is the only script that gives it; the SOUL DEW
is only given in OLDALE; the ferry asks ONE ISLAND for nothing but the orb;
the Weather Institute no longer handles the RED ORB.

Emulator part, on one save, talking with the D-pad and A:

* MR. STONE (Devon 3F): hint before the Hall of Fame, a word of caution if a
  Regi is with the player; as Champion the hint, "bring all three" when they
  are only in the Pokedex, a present/missing roll-call for a partial party,
  and with REGIROCK, REGICE and REGISTEEL together the RED ORB, exactly once.
  A save that already carries the orb (the old tournament prize) gets none.
  The pier lists ONE ISLAND for the orb alone; MR. STONE and the Ruins of
  Alph epigrapher change their lines once GROUDON is caught;
* Ruins of Alph: each Regi chamber's panel shows its inscription while its
  tablet is carried, the west panel the last line; the epigrapher follows
  the quest (carvings / inscriptions / all three caught / orb / GROUDON);
* OLDALE: the footprint researcher foreshadows before the Hall of Fame, then
  asks for both, the red one, or the blue one by what is in the party (never
  by the Pokedex, never remembering an earlier visit), keeps the SOUL DEW
  when the BAG is full, gives exactly one, and has a closing line; an old
  save whose flag is set gets the closing line and no item. The girl and
  PROF. BIRCH point at him until then; neither has to be spoken to.

  plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_groudon_souldew_quests.py [--static] [stone ruins oldale]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / 'plastic_ox/alpha'))

DEVON3, OLDALE, LAB, CHAMBERS, PIER = ('RustboroCity_DevonCorp_3F', 'OldaleTown', 'RuinsOfAlph_Lab_hns',
                                       'RuinsOfAlph_PuzzleAndRewardChambers_hns', 'PlasticOx_Harbor')
REGIS = ('REGIROCK', 'REGICE', 'REGISTEEL')


def read(path):
    return (ROOT / path).read_text()


def static_checks():
    tournament = read('data/scripts/plastic_ox_tournament.inc')
    assert tournament == read('plastic_ox/alpha/tournament/events.inc')
    round4 = tournament[tournament.index('PoxTournament_Round4::'):tournament.index('PoxTournament_Order::')]
    assert 'giveitem' not in round4 and 'setflag FLAG_POX_TOURNAMENT_REWARD_4' in round4
    assert 'trainerbattle_single TRAINER_PLASTIC_OX_TOURNAMENT_4' in round4 and 'FLAG_POX_LEAGUE_BILL' in round4
    for prize in ('GOLD_TEETH', 'WATERFALL_KEY', 'ANCIENT_STEEL_TABLET', 'ANCIENT_ROCK_TABLET', 'ANCIENT_ICE_TABLET',
                  'NEW_MAUVILLE_KEY'):
        assert 'ITEM_' + prize in tournament, prize
    assert tournament.count('giveitem ITEM_RED_ORB') == 1
    stone = tournament[tournament.index('PoxTournament_Stone::'):tournament.index('PoxTournament_Text_Raikou::')]
    assert stone.index('checkitem ITEM_RED_ORB') < stone.index('giveitem ITEM_RED_ORB')
    assert all(f'checkspecies SPECIES_{r}' in stone for r in REGIS) and 'FLAG_SYS_GAME_CLEAR' in stone
    print('ok  static: round 4 keeps its battle, gate and flag and gives nothing; the other prizes are intact; '
          'MR. STONE checks the party and the BAG before the one giveitem', flush=True)

    givers = sorted(str(p.relative_to(ROOT)) for d in ('data/maps', 'data/scripts') for p in (ROOT / d).rglob('*.inc')
                    if 'giveitem ITEM_RED_ORB' in p.read_text(errors='replace'))
    assert givers == ['data/scripts/plastic_ox_tournament.inc'], givers
    eon = read('data/scripts/plastic_ox_eon.inc')
    assert eon.count('giveitem ITEM_SOUL_DEW') == 1 and 'MR. STONE:' not in eon
    researcher = eon[eon.index('PoxEon_Researcher::'):eon.index('PoxEon_BirchHint::')]
    assert researcher.index('goto_if_set FLAG_POX_GOT_SOUL_DEW') < researcher.index('checkspecies')
    assert researcher.index('giveitem ITEM_SOUL_DEW') < researcher.index('setflag FLAG_POX_GOT_SOUL_DEW')
    assert 'getcaughtmon' not in researcher and 'ITEM_RED_ORB' not in eon and 'REGI' not in researcher
    for label in ('Early', 'Neither', 'OnlyBlue', 'OnlyRed', 'Both'):      # colours, not names, until the stone glows
        body = re.search(rf'^PoxEon_Text_Researcher{label}:\n((?:\t\.string .*\n)+)', eon, re.M)[1]
        assert 'LATI' not in body, label
    office = json.loads(read(f'data/maps/{DEVON3}/map.json'))
    assert [o['script'] for o in office['object_events']] == ['PoxTournament_Stone']
    town = json.loads(read(f'data/maps/{OLDALE}/map.json'))
    assert [o['graphics_id'] for o in town['object_events'] if o.get('local_id') == 'LOCALID_FOOTPRINTS_MAN'] == ['OBJ_EVENT_GFX_MANIAC']
    print('ok  static: one RED ORB giver, one SOUL DEW giver (flag set only after the item is in the BAG); '
          'the researcher never reads the Pokedex, the orb or the Regis', flush=True)

    ferry = read('data/scripts/plastic_ox_ferry.inc')
    push = ferry[ferry.index('PoxFerry_Push2::'):ferry.index('PoxFerry_Push3::')]
    assert 'ITEM_RED_ORB' in push and 'FLAG_SYS_GAME_CLEAR' in push and 'ONE_ISLAND_AUTH' not in ferry
    institute = read('data/scripts/plastic_ox_weather_institute.inc')
    assert 'RED_ORB' not in institute and 'ONE_ISLAND_AUTH' not in institute and 'ITEM_BLUE_ORB' in institute
    groudon = read('data/scripts/plastic_ox_postgame_groudon.inc')
    assert 'setwildbattle SPECIES_GROUDON, 100' in groudon and 'checkspecies' not in groudon
    flags = read('include/constants/plastic_ox_flags.h')
    for name, number in (('FLAG_POX_GOT_SOUL_DEW', 'POX_EXT_FLAGS_START + 57'), ('FLAG_POX_PG_ONE_ISLAND_AUTH', 'POX_EXT_FLAGS_START + 207'),
                         ('FLAG_POX_GROUDON_RESEARCH', 'POX_EVENT_FLAGS_START + 35'), ('FLAG_POX_TOURNAMENT_REWARD_4', 'POX_EVENT_FLAGS_START + 30')):
        assert re.search(rf'^#define {name} \({re.escape(number)}\)', flags, re.M), name
    mine = re.findall(r'^PoxTournament_Text_(?:Stone\w*|Reward4|Done)::\n((?:\t\.string ".*"\n)+)', tournament, re.M)
    assert len(mine) == 13, len(mine)
    for path, source in [('tournament', ''.join(mine))] + [(p, read(p)) for p in (
            'data/scripts/plastic_ox_eon.inc', f'data/maps/{LAB}/scripts.inc', f'data/maps/{CHAMBERS}/scripts.inc')]:
        for body in re.findall(r'\.string "(.*)"', source):
            for line in re.split(r'\\[npl]', body.rstrip('$')):
                width = len(re.sub(r'\{STR_VAR_\d\}', 'missing', line.replace('{PLAYER}', 'PLAYERX')))
                assert width <= 36, (path, line)
    print('ok  static: ONE ISLAND needs the Hall of Fame and the orb only; the Institute keeps the BLUE ORB alone; '
          'GROUDON Lv. 100 reads no party; flag ids unchanged; text fits the box', flush=True)


def emulator(stages):
    import struct
    from pox_fixtures import at, game, shot
    from test_ferry import said, talk, native
    from test_postgame_deoxys import party
    from test_sudowoodo_v1 import bag, const, give_item, opcode, run_code, settle, pocket, POCKET_ITEMS
    from walklib import K

    g = game()
    species = lambda n: const('SPECIES_' + n, 'species.h')
    item = lambda n: const('ITEM_' + n, 'items.h')
    RED_ORB, SOUL_DEW = item('RED_ORB'), item('SOUL_DEW')
    MACHOP = species('MACHOP')

    def caught(*names):
        for n in names:
            assert run_code(g, opcode(g, 'callnative') + struct.pack('<IHH', g.syms['Scrcmd_getsetpokedexflag'] | 1, species(n), 3))

    def bring(*names):
        party(g, [(MACHOP, 20)] + [(species(n), 50) for n in names])

    def take(name):
        assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', item(name), 1))

    def speak(map_name, x, y, key, taps=900):
        g.warp(map_name, x, y)
        g.frame(90)
        settle(g)
        texts = talk(g, key, taps=taps)
        settle(g)
        return texts

    for f in ('FLAG_POX_STORY_STARTER', 'FLAG_POX_LAB_INTRO', 'FLAG_ADVENTURE_STARTED', 'FLAG_POX_TRIGGERS_ENABLED'):
        g.flag(f, True)
    g.flag('FLAG_SYS_GAME_CLEAR', False)

    # -------------------------------------------------------- Ruins of Alph
    # (Runs first: it needs a Pokedex without the Regis, and a party POKéMON registers itself.)
    if 'ruins' in stages:
        g.flag('FLAG_SYS_GAME_CLEAR', True)
        bring()
        tablets = {'North': ('ROCK', (20, 6), 'no longer move', 'THE STONE REMEMBERS THE LAND BEFORE MAN'),
                   'SouthWest': ('STEEL', (4, 23), 'survey number', 'THE METAL CONCEALS THE FIRE BENEATH'),
                   'SouthEast': ('ICE', (20, 23), 'flaked away', 'THE ICE PRESERVES THE MEMORY OF THE WORLD')}
        epigrapher = lambda: speak(LAB, 7, 5, K.KEY_RIGHT)
        assert said(epigrapher(), 'I copy the wall carvings')
        assert said(speak(CHAMBERS, 4, 6, K.KEY_UP), 'DO NOT SLIDE')
        for where, (word, (x, y), before, after) in tablets.items():
            assert said(speak(CHAMBERS, x, y, K.KEY_UP), before), where
        for where, (word, (x, y), before, after) in tablets.items():
            give_item(g, item(f'ANCIENT_{word}_TABLET'), 1)
            texts = speak(CHAMBERS, x, y, K.KEY_UP)
            assert said(texts, after), (where, texts)
            others = [v for k, v in tablets.items() if k != where]
            if word == 'ROCK':
                assert all(said(speak(CHAMBERS, *o[1], K.KEY_UP), o[2]) for o in others), 'a panel read without its tablet'
        texts = speak(CHAMBERS, 4, 6, K.KEY_UP)
        assert said(texts, 'WHEN THE THREE GUARDIANS STAND TOGETHER') and said(texts, 'THE ORIGIN OF LAND'), texts
        shot(g, 'quests_ruins_panel')
        print('ok  Ruins of Alph: each Regi panel shows its inscription only while its tablet is carried; the west '
              'panel carries the last line once a tablet is', flush=True)
        texts = epigrapher()
        assert said(texts, 'three legendary guardians and a mysterious crimson stone') and said(texts, 'MR. STONE'), texts
        caught('REGIROCK', 'REGICE')
        assert said(epigrapher(), 'unlike anything')
        caught('REGISTEEL')
        texts = epigrapher()
        assert said(texts, "You've caught all three of the legendary guardians") and said(texts, 'MR. STONE in RUSTBORO CITY'), texts
        give_item(g, RED_ORB, 1)
        assert said(epigrapher(), 'you are carrying it')
        g.flag('FLAG_POX_PG_CAUGHT_GROUDON', True)
        assert said(epigrapher(), 'what the three guardians were set here to keep hidden')
        g.flag('FLAG_POX_PG_CAUGHT_GROUDON', False)
        take('RED_ORB')
        print('ok  epigrapher: carvings -> inscriptions and MR. STONE -> "take them to RUSTBORO" with all three '
              'registered -> the orb -> GROUDON', flush=True)

    # ------------------------------------------------------------ MR. STONE
    def stone():
        return speak(DEVON3, 8, 4, K.KEY_UP)

    def chart():
        g.warp(PIER, 14, 10)
        g.frame(90)
        settle(g)
        talk(g, K.KEY_DOWN, no_at='Where are you bound')
        n = g.u16(g.syms['gSpecialVar_0x8009'])
        for _ in range(40):
            g.tap(K.KEY_B, hold=2, wait=10)
        settle(g)
        return n

    if 'stone' in stages:
        give_item(g, item('SS_TICKET'), 1)
        g.flag('FLAG_POX_SS_TICKET', True)
        g.flag('FLAG_SYS_GAME_CLEAR', False)
        bring()
        texts = stone()
        assert said(texts, 'one stone that has always puzzled us') and said(texts, 'RUINS OF ALPH'), texts
        if 'ruins' not in stages:               # Regis not yet registered: a Champion gets the same hint
            g.flag('FLAG_SYS_GAME_CLEAR', True)
            texts = stone()
            assert said(texts, 'If you encounter the three legendary guardians'), texts
            g.flag('FLAG_SYS_GAME_CLEAR', False)
        bring(*REGIS)
        texts = stone()
        assert said(texts, 'anyone less than a CHAMPION') and bag(g, RED_ORB) == 0, texts
        print('ok  MR. STONE before the Hall of Fame: the hint; with all three Regis he waits for a CHAMPION, no orb', flush=True)

        g.flag('FLAG_SYS_GAME_CLEAR', True)
        bring()
        caught(*REGIS)
        texts = stone()
        assert said(texts, 'The stone only answers') and said(texts, 'all three at once') and bag(g, RED_ORB) == 0, texts
        bring('REGIROCK', 'REGICE')
        texts = stone()
        assert said(texts, 'REGIROCK: here. REGICE: here. REGISTEEL: missing.'), texts
        assert said(texts, 'all three guardians at the same time') and bag(g, RED_ORB) == 0, texts
        bring('REGISTEEL')
        texts = stone()
        assert said(texts, 'REGIROCK: missing. REGICE: missing. REGISTEEL: here.') and bag(g, RED_ORB) == 0, texts
        assert chart() == 0, 'ONE ISLAND on the chart without the orb'
        print('ok  Champion: owned-but-boxed Regis get "bring all three"; a partial party gets a present/missing '
              'roll-call; showing them on separate visits gives nothing; no sailing', flush=True)

        bring('REGICE', 'REGISTEEL', 'REGIROCK')
        g.warp(DEVON3, 8, 4)
        g.frame(90)
        settle(g)
        texts = talk(g, K.KEY_UP, taps=1500)
        shot(g, 'quests_stone_orb')
        settle(g)
        assert said(texts, 'Extraordinary') and said(texts, 'are reacting to the stone') and said(texts, 'MT. EMBER, on ONE ISLAND'), texts
        assert said(texts, 'ferry captain in LAVENDER TOWN'), texts   # (the reader keeps ~300 characters of a message)
        assert bag(g, RED_ORB) == 1
        texts = stone()
        assert said(texts, 'He sails there for anyone carrying the orb') and bag(g, RED_ORB) == 1, texts
        bring()
        assert said(stone(), "They needn't make the crossing with you") and bag(g, RED_ORB) == 1
        assert not g.flag('FLAG_POX_PG_ONE_ISLAND_AUTH') and not g.flag('FLAG_POX_GROUDON_RESEARCH')
        assert chart() == 1, 'ONE ISLAND not on the chart with the RED ORB'
        g.flag('FLAG_SYS_GAME_CLEAR', False)
        assert chart() == 0
        g.flag('FLAG_SYS_GAME_CLEAR', True)
        print('ok  all three in the party (any order): the stone flares, MR. STONE names GROUDON and MT. EMBER and '
              'gives one RED ORB; again with or without the Regis: no second orb; the pier lists ONE ISLAND for the '
              'orb alone (no Institute flag), and only for a Champion', flush=True)

        # An older save: the orb came from the tournament.
        g.flag('FLAG_POX_TOURNAMENT_REWARD_4', True)
        bring(*REGIS)
        assert said(stone(), 'He sails there for anyone carrying the orb') and bag(g, RED_ORB) == 1
        g.flag('FLAG_POX_PG_CAUGHT_GROUDON', True)
        texts = stone()
        assert said(texts, 'So the legend was true') and said(texts, 'GROUDON really does exist') and bag(g, RED_ORB) == 1, texts
        g.flag('FLAG_POX_PG_CAUGHT_GROUDON', False)
        print('ok  a save that already holds the orb is offered no second one; GROUDON caught: closing line', flush=True)
        take('RED_ORB')
        g.flag('FLAG_POX_TOURNAMENT_REWARD_4', False)

    # --------------------------------------------------------------- OLDALE
    if 'oldale' in stages:
        researcher = lambda: speak(OLDALE, 9, 9, K.KEY_LEFT)
        girl = lambda: speak(OLDALE, 15, 11, K.KEY_RIGHT)
        def dew():
            """SOUL DEWs in the BAG (0, 1 or 2+), asked of the game itself with checkitem."""
            n = 0
            for qty in (1, 2):
                assert run_code(g, opcode(g, 'checkitem') + struct.pack('<HH', SOUL_DEW, qty))
                n += g.u16(g.syms['gSpecialVar_Result'])
            return n
        g.flag('FLAG_SYS_GAME_CLEAR', False)
        g.flag('FLAG_POX_GOT_SOUL_DEW', False)
        bring('LATIAS', 'LATIOS')
        texts = researcher()
        assert said(texts, 'they were only my own footprints') and said(texts, 'they can become invisible'), texts
        assert said(texts, "At least they can't leave misleading footprints") and dew() == 0
        assert said(girl(), 'saving my progress')
        print('ok  OLDALE before the Hall of Fame: his own footprints, then the two POKéMON he cannot see; '
              'no SOUL DEW even with both in the party', flush=True)

        g.flag('FLAG_SYS_GAME_CLEAR', True)
        bring()
        texts = researcher()
        assert said(texts, 'I found this unusual gemstone') and said(texts, 'One is red, and the other is blue'), texts
        assert not said(texts, 'LATIOS') and not said(texts, 'LATIAS'), texts
        assert said(girl(), 'That researcher has been awfully excited lately')
        caught('LATIAS', 'LATIOS')
        assert said(researcher(), 'One is red, and the other is blue'), 'the Pokedex satisfied him'
        bring('LATIOS')
        texts = researcher()
        assert said(texts, 'The blue one') and said(texts, 'I need to see the red one as well'), texts
        bring('LATIAS')
        texts = researcher()
        assert said(texts, 'The red one') and said(texts, 'I need to see the blue one as well'), texts
        assert dew() == 0 and not g.flag('FLAG_POX_GOT_SOUL_DEW')
        bring()
        assert said(researcher(), 'One is red, and the other is blue') and dew() == 0
        print('ok  Champion: neither -> both colours asked for (no species named); LATIOS only -> the red one; '
              'LATIAS only -> the blue one; owning both in the Pokedex or showing them one visit apart gives nothing', flush=True)

        bring('LATIOS', 'LATIAS')
        slots, cap = pocket(g, POCKET_ITEMS)
        ids = [g.u16(slots + 4 * i) for i in range(cap)]
        key = g.u16(slots + 4 * ids.index(0) + 2)
        saved = [(g.u16(slots + 4 * i), g.u16(slots + 4 * i + 2)) for i in range(cap)]
        for i in range(cap):
            g.write(slots + 4 * i, 1 + i if 1 + i != SOUL_DEW else 200, 2)
            g.write(slots + 4 * i + 2, 999 ^ key, 2)
        texts = researcher()
        assert said(texts, 'The red one AND the blue one') and said(texts, 'Make some room'), texts
        assert not g.flag('FLAG_POX_GOT_SOUL_DEW')
        for i, (it, qty) in enumerate(saved):
            g.write(slots + 4 * i, it, 2)
            g.write(slots + 4 * i + 2, qty, 2)
        texts = researcher()
        shot(g, 'quests_oldale_soul_dew')
        assert said(texts, "It's glowing") and said(texts, 'These must be LATIOS and LATIAS'), texts
        assert said(texts, 'finally solved a real') and said(texts, 'PROFESSOR BIRCH is never going to believe this'), texts
        assert g.flag('FLAG_POX_GOT_SOUL_DEW') and dew() == 1, (g.flag('FLAG_POX_GOT_SOUL_DEW'), dew(), texts)
        texts = researcher()
        assert said(texts, 'my research began with a set of footprints') and dew() == 1, texts
        bring()
        assert said(researcher(), 'studied two of the rarest') and dew() == 1
        assert said(girl(), 'saving my progress')
        print('ok  both in the party: full BAG -> he keeps it, flag unset; then one SOUL DEW and the flag; after that '
              'the closing line whatever the party; the girl stops pointing at him', flush=True)

        # An older save: MR. STONE gave it, and it is now held or stored.
        assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', SOUL_DEW, 1)) and dew() == 0
        bring('LATIAS', 'LATIOS')
        assert said(researcher(), 'my research began with a set of footprints') and dew() == 0
        bring()
        assert not said(stone(), 'SOUL DEW') and dew() == 0
        print('ok  old save (flag set, item not in the BAG): closing line, no second SOUL DEW; MR. STONE has none', flush=True)

        # PROF. BIRCH, FORTREE: his own business first, then the pointer.
        birch = lambda: speak('FortreeCity_House3', 4, 4, K.KEY_RIGHT)
        texts = birch()
        assert said(texts, 'HOENN') and not said(texts, 'OLDALE'), texts
        g.flag('FLAG_POX_GOT_SOUL_DEW', False)
        texts = birch()
        assert said(texts, "You've caught both LATIOS and LATIAS") and said(texts, 'take both of them to see him'), texts
        g.flag('FLAG_SYS_GAME_CLEAR', False)
        assert not said(birch(), 'OLDALE')
        g.flag('FLAG_SYS_GAME_CLEAR', True)
        g.flag('FLAG_POX_GOT_SOUL_DEW', True)
        print('ok  PROF. BIRCH: starter talk unchanged, then (Champion, SOUL DEW not yet given) the OLDALE pointer; '
              'silent before the Hall of Fame and after the reward', flush=True)
    print('\nPASS: Groudon and Soul Dew quests', flush=True)


if __name__ == '__main__':
    static_checks()
    if '--static' not in sys.argv:
        emulator([a for a in sys.argv[1:] if not a.startswith('-')] or ['stone', 'ruins', 'oldale'])
