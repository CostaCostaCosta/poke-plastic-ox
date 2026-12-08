#!/usr/bin/env python3
"""MORTY's postgame RAINBOW WING hub (plastic_ox/alpha/postgame.py), played in mGBA.

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_postgame_morty.py [name ...]

Covers PoxPostgame_Morty, PoxPostgame_EcruteakOnTransition,
PoxPostgame_GymOnTransition, PoxPostgame_GymMorty and PoxPostgame_Respawn:

* before the Hall of Fame nobody stands at (41,23) and the gym MORTY still
  gives his badge battle through PoxPostgame_GymMorty -> Pox_Morty;
* after it MORTY stands beside the sage office door (sprite, facing,
  faceplayer), the street passes him on both sides and the door still opens;
* the whole dialogue/state matrix, driven by Pokedex caught bits: no beasts,
  beasts only, the MYSTIC TICKET exactly once (with or after the guide's
  SILVER WING), every status line, the final line, trios caught before the
  Hall of Fame;
* the SILVER WING is not his: ARTICUNO, ZAPDOS and MOLTRES caught change
  nothing he says or gives (the Cherrygrove guide hands it over,
  test_postgame_guide.py);
* with the RAINBOW WING given he leaves the street on the next map load and
  is back in his gym with the epilogue line; the gym MORTY is away while the
  street one is out;
* the real Hall of Fame script (PoxLeague_Hall) clears the six GONE flags and
  keeps CAUGHT;
* one_morty(): from badge 3 until SUICUNE is caught the street MORTY waits;
  only the Clear Bell MORTY shows (under the Burned Tower, or at its door
  while the player holds the CLEAR BELL). The other scenarios start with
  FLAG_POX_CAUGHT_SUICUNE set, as a Champion normally has it.

Setup writes emulator RAM only (flags, Pokedex bits, position).
"""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pox_fixtures  # noqa: E402
from pox_fixtures import ROOT, at, finish_trainer, game, save_reload, shot as _shot  # noqa: E402
from test_frontier import champion, drive, idle  # noqa: E402
from test_sudowoodo_v1 import bag, const, give_item, in_battle, in_overworld, opcode, run_code, settle  # noqa: E402
from test_region_walk import current, navigate, pathfind  # noqa: E402
from test_tin_tower import visible  # noqa: E402
from walklib import K  # noqa: E402

sys.path.insert(0, str(ROOT / 'plastic_ox/alpha'))
from league import BADGES, FLAGS as LEAGUE_FLAGS  # noqa: E402
import postgame  # noqa: E402

pox_fixtures.SHOTS = ROOT / 'plastic_ox/demo/shots'
pox_fixtures.SHOTS.mkdir(parents=True, exist_ok=True)
CITY, GYM, OFFICE, CENTER = 'EcruteakCity_hns', 'EcruteakCity_Gym_hns', 'EcruteakCity_SageOffice1_hns', 'EcruteakCity_PokemonCenter_hns'
TOWER = 'PlasticOx_BurnedTowerB1F'
MORTY_XY, DOOR = (41, 23), (39, 22)
DOOR_MORTY, STREET_MORTY, GYM_MORTY, TOWER_MORTY = 9, 10, 6, 17   # local ids (object order in map.json)
BIRDS, BEASTS = ('ARTICUNO', 'ZAPDOS', 'MOLTRES'), ('ENTEI', 'RAIKOU', 'SUICUNE')
KIMONO = [f'FLAG_POX_PG_KIMONO_WON_{k}' for k in postgame.KIMONO]
SILVER, RAINBOW, TICKET = (const('ITEM_' + n, 'items.h') for n in ('SILVER_WING', 'RAINBOW_WING', 'MYSTIC_TICKET'))
GOT = ('FLAG_POX_PG_GOT_SILVER_WING', 'FLAG_POX_PG_GOT_RAINBOW_WING', 'FLAG_POX_PG_GOT_MYSTIC_TICKET')
# One phrase per line of postgame.LINES, enough to tell them all apart.
SAYS = {
    'intro': 'HO-OH once watched this city',
    'kimono': "The RAINBOW WING isn't mine alone to give",
    'rainbow': 'This is the RAINBOW WING',
    'rainbow_after': 'Carry it to the summit of NAVEL ROCK',
    'ticket': "for anyone holding a MYSTIC TICKET",
    'kimono_only': 'The KIMONO GIRLS are waiting',
    'beasts_only': 'The RAINBOW WING wants ENTEI',
    'final': 'The RAINBOW WING, and in the right hands',
    'gym_done': 'The wing was the last thing the sages were holding',
}
# Nothing MORTY says may touch the other quest.
NOT_HIS = ('LUGIA', 'SILVER WING', 'ARTICUNO', 'ZAPDOS', 'MOLTRES')


def shot(g, name):
    _shot(g, 'postgame_morty_' + name)


def here(g):
    s = g.state()
    return s['x'], s['y']


def walk_to(g, x, y):
    if here(g) != (x, y):
        navigate(g, lambda a, b: (a, b) == (x, y))
    assert here(g) == (x, y), g.describe()


def step_into(g, key, dest, tries=8):
    for _ in range(tries):
        g.tap(key, hold=12, wait=24)
        if current(g) == dest:
            g.frame(200)
            return
    shot(g, 'step_into_failed')
    raise AssertionError(('never reached', dest, g.describe()))


def plain(t):
    t = t.replace("\\'", "'").replace('。', '.').replace('？', '?').replace('ー', '-')
    return ' '.join(re.sub(r'\{\w+\}|<\w+>', ' ', t).split())


def lines(texts):
    """Which of SAYS were said, in order of first appearance."""
    joined = [plain(t) for t in texts]
    found = [(min(i for i, t in enumerate(joined) if phrase in t), key)
             for key, phrase in SAYS.items() if any(phrase in t for t in joined)]
    return [key for _, key in sorted(found)]


def say(g, key, name=None):
    g.clear_text()
    g.tap(key, hold=2, wait=10)
    if name:
        for _ in range(40):
            g.tap(K.KEY_A, hold=1, wait=6)
            if g.text():
                break
        g.frame(40)
        shot(g, name)
    texts = drive(g, idle, taps=900)
    g.frame(40)
    return texts


def talk(g, name=None):
    """Talk to the street MORTY from the tile below him; returns the SAYS keys he said."""
    assert at(g, CITY), g.describe()
    walk_to(g, MORTY_XY[0], MORTY_XY[1] + 1)
    assert STREET_MORTY in visible(g), 'MORTY is not on the street'
    texts = say(g, K.KEY_UP, name)
    assert not [w for w in NOT_HIS if any(w in plain(t) for t in texts)], texts
    return lines(texts)


def catch(g, species):
    code = b''
    for s in species:
        code += opcode(g, 'callnative') + struct.pack('<IHH', g.syms['Scrcmd_getsetpokedexflag'] | 1,
                                                      const('SPECIES_' + s, 'species.h'), 3)   # FLAG_SET_CAUGHT
    assert run_code(g, code)


def items(g):
    return bag(g, SILVER), bag(g, RAINBOW), bag(g, TICKET)


def got(g):
    return tuple(g.flag(f) for f in GOT)


def obj(g, local_id):
    stride = g.sizes['gObjectEvents'] // 16
    for i in range(16):
        base = g.syms['gObjectEvents'] + i * stride
        if g.u8(base) & 1 and g.u8(base + 8) == local_id:
            return dict(gfx=g.u16(base + 4), x=g.s16(base + 0x10) - 7, y=g.s16(base + 0x12) - 7,
                        facing=g.u8(base + 0x18) & 15)
    return None


def city(g, x=MORTY_XY[0], y=MORTY_XY[1] + 1):
    """Setup warp into Ecruteak: a real map load, so the transition script runs."""
    settle(g)
    g.warp(CITY, x, y)
    g.frame(60)
    return visible(g)


def gym(g):
    settle(g)
    g.warp(GYM, 4, 5)
    g.frame(60)
    return visible(g)


def new(clear=True):
    g = champion() if clear else game()
    g.flag('FLAG_POX_CAUGHT_SUICUNE', True)           # the Clear Bell chain is done; see one_morty()
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    return g


def into_center(g):
    """Setup warp to the POKéMON CENTER's doorstep, then in through the door."""
    settle(g)
    g.warp(CITY, 39, 48)
    g.frame(60)
    step_into(g, K.KEY_UP, CENTER)


def reload_city(g):
    """Through the sage office door and back out: two walked map loads."""
    walk_to(g, DOOR[0], DOOR[1] + 1)
    step_into(g, K.KEY_UP, OFFICE)
    step_into(g, K.KEY_DOWN, CITY)
    assert here(g) == (DOOR[0], DOOR[1] + 1), g.describe()
    return visible(g)


# ------------------------------------------------------------------ scenarios
def before_hall():
    g = new(clear=False)
    assert not g.flag('FLAG_SYS_GAME_CLEAR')
    catch(g, BIRDS + BEASTS)                          # even with both trios: nothing before the Hall
    ids = city(g)
    assert STREET_MORTY not in ids, ids
    walk_to(g, *MORTY_XY)                             # his tile is ordinary street
    g.clear_text()
    g.tap(K.KEY_A, hold=2, wait=30)
    assert idle(g) and not g.text()
    assert got(g) == (False,) * 3 and items(g) == (0, 0, 0) and not g.flag('FLAG_POX_PG_MORTY_MET')
    shot(g, 'before_hall')
    print('ok  before the Hall of Fame: nobody at (41,23), even with both trios caught; nothing handed out', flush=True)

    for f in ('FLAG_BADGE01_GET', 'FLAG_BADGE02_GET', 'FLAG_POX_STORY_BURNED_TOWER'):
        g.flag(f, True)
    assert GYM_MORTY in gym(g), visible(g)
    morty = obj(g, GYM_MORTY)
    g.clear_text()
    g.tap(K.KEY_UP, hold=2, wait=10)
    for _ in range(200):
        g.tap(K.KEY_A, hold=2, wait=10)
        if g.u32(g.syms['gBattleTypeFlags']) & 8:
            break
    else:
        raise AssertionError(("MORTY's gym battle never started", g.text()))
    g.frame(180)
    assert g.u16(g.syms['gTrainerBattleParameter'] + 2) == g.const('TRAINER_PLASTIC_OX_MORTY')
    finish_trainer(g, True)
    drive(g, lambda g: idle(g) and in_overworld(g), taps=600)
    assert g.flag('FLAG_BADGE03_GET'), 'no badge after beating MORTY'
    g.write(g.syms['gBattleTypeFlags'], 0, 4)
    texts = say(g, K.KEY_UP)
    assert 'gym_done' not in lines(texts) and texts, texts
    print(f'ok  before badge 3 the gym MORTY {(morty["x"], morty["y"])} battles through PoxPostgame_GymMorty -> '
          'Pox_Morty (TRAINER_PLASTIC_OX_MORTY) and awards badge 3; no epilogue line before the Hall', flush=True)


def presence():
    g = new()
    into_center(g)
    step_into(g, K.KEY_DOWN, CITY)                    # walked door transition into the city
    walk_to(g, 41, 26)                                # objects only spawn near the camera
    assert STREET_MORTY in visible(g), visible(g)
    morty = obj(g, STREET_MORTY)
    man_3 = re.findall(r'^\s+(OBJ_EVENT_GFX_\w+),', (ROOT / 'include/constants/event_objects.h').read_text(), re.M).index('OBJ_EVENT_GFX_MAN_3')
    assert (morty['x'], morty['y']) == MORTY_XY and morty['facing'] == 1, morty     # DIR_SOUTH
    # The street passes on both sides of him and the door is two tiles west.
    for spot in ((40, 23), (42, 23), (40, 24), (42, 24), (44, 23), (36, 23)):
        walk_to(g, *spot)
    facing = {}
    for spot, key, want in (((40, 23), K.KEY_RIGHT, 3), ((42, 23), K.KEY_LEFT, 4), ((41, 24), K.KEY_UP, 1)):
        walk_to(g, *spot)
        texts = say(g, key, 'intro' if not facing else None)
        assert texts, ('MORTY said nothing from', spot)
        facing[spot] = obj(g, STREET_MORTY)['facing']
        assert facing[spot] == want, (spot, facing)
    walk_to(g, 39, 23)
    step_into(g, K.KEY_UP, OFFICE)
    arrived = here(g)
    step_into(g, K.KEY_DOWN, CITY)
    assert here(g) == (39, 23) and STREET_MORTY in visible(g), g.describe()
    ids = gym(g)
    assert GYM_MORTY not in ids, ids
    shot(g, 'gym_empty')
    walk_to(g, 4, 4)                                  # the leader's tile is empty floor
    print(f'ok  after the Hall of Fame: MORTY at {MORTY_XY} (gfx {morty["gfx"]}, OBJ_EVENT_GFX_MAN_3 is {man_3}), '
          f'facing down, turns to the player from west/east/south {facing}; the street passes on both sides; '
          f'the sage office door at {DOOR} opens (office {arrived}) and leads back; the gym MORTY is away', flush=True)
    assert morty['gfx'] == man_3, (morty, man_3)

    # A save that was already postgame: Continue, then the next map load.
    g = new(clear=False)
    into_center(g)
    g.flag('FLAG_SYS_GAME_CLEAR', True)
    g.flag('FLAG_POX_STORY_STARTER', True)
    for f in BADGES:
        g.flag(f, True)
    save_reload(g)
    g.test_water = False
    assert at(g, CENTER), g.describe()
    step_into(g, K.KEY_DOWN, CITY)
    walk_to(g, 41, 26)
    assert STREET_MORTY in visible(g), visible(g)
    assert talk(g) == ['intro']
    print('ok  a postgame save continued in the POKéMON CENTER: MORTY is outside on the next map load', flush=True)


def neither():
    g = new()
    city(g)
    assert talk(g) == ['intro'] and g.flag('FLAG_POX_PG_MORTY_MET')
    assert talk(g) == ['beasts_only']
    assert got(g) == (False,) * 3 and items(g) == (0, 0, 0) and not g.flag('FLAG_POX_PG_KIMONO_CHALLENGE')
    # Two of three beasts is not a trio, and all three birds are not his business.
    catch(g, BIRDS + BEASTS[1:])
    assert talk(g) == ['beasts_only'] and items(g) == (0, 0, 0) and got(g) == (False,) * 3
    print('ok  no beasts: intro once, then "The RAINBOW WING wants ENTEI..."; two of three beasts change nothing, and '
          'ARTICUNO, ZAPDOS and MOLTRES caught earn no SILVER WING and no ticket from MORTY', flush=True)


def beasts_first():
    g = new()
    catch(g, BEASTS)
    city(g)
    assert talk(g, 'kimono') == ['intro', 'kimono']
    assert g.flag('FLAG_POX_PG_KIMONO_CHALLENGE') and got(g) == (False,) * 3 and items(g) == (0, 0, 0)
    assert talk(g) == ['kimono_only']
    for n, flag in enumerate(KIMONO[:4]):             # four of five is not enough
        g.flag(flag, True)
    assert talk(g) == ['kimono_only'] and items(g) == (0, 0, 0)
    print('ok  beasts only: KIMONO_CHALLENGE set, no wing and no ticket; status names the DANCE THEATER; '
          'four Kimono wins are not enough', flush=True)
    g.flag(KIMONO[4], True)
    assert talk(g, 'rainbow') == ['rainbow', 'rainbow_after', 'ticket', 'final']
    assert got(g) == (False, True, True) and items(g) == (0, 1, 1), (got(g), items(g))
    assert talk(g) == ['final'] and items(g) == (0, 1, 1)       # still there until the map reloads
    print('ok  five Kimono wins: RAINBOW WING with the MYSTIC TICKET and the final line in one talk; the SILVER '
          'WING is not needed for him to finish', flush=True)
    finale(g, (0, 1, 1))
    catch(g, BIRDS)                                   # the birds afterwards: still nothing from MORTY
    assert STREET_MORTY not in city(g) and GYM_MORTY in gym(g)
    assert lines(say(g, K.KEY_UP)) == ['gym_done'] and items(g) == (0, 1, 1) and not g.flag(GOT[0])
    print('ok  the birds caught afterwards: MORTY stays in his gym and gives nothing', flush=True)


def finale(g, want):
    ids = reload_city(g)
    assert STREET_MORTY not in ids, ids
    walk_to(g, *MORTY_XY)
    shot(g, 'street_empty')
    assert GYM_MORTY in gym(g), visible(g)
    texts = say(g, K.KEY_UP, 'gym_epilogue')
    assert lines(texts) == ['gym_done'] and not in_battle(g), texts
    assert not [w for w in NOT_HIS if any(w in plain(t) for t in texts)], texts
    assert obj(g, GYM_MORTY)['facing'] == 1
    assert STREET_MORTY not in city(g)
    assert items(g) == want
    print('ok  RAINBOW WING given: final line, MORTY gone from the street on the next map load (door walked), back in '
          'the gym with his epilogue line; nothing given twice', flush=True)


def silver_first():
    """The guide's SILVER WING (and its MYSTIC TICKET) came first: MORTY's side is untouched by it."""
    g = new()
    catch(g, BIRDS)
    city(g)
    assert talk(g) == ['intro'] and talk(g) == ['beasts_only']
    assert got(g) == (False,) * 3 and items(g) == (0, 0, 0)
    give_item(g, SILVER, 1)                           # what PoxPgLugia_Guide leaves behind
    give_item(g, TICKET, 1)
    g.flag(GOT[0], True)
    g.flag(GOT[2], True)
    assert STREET_MORTY in city(g) and GYM_MORTY not in gym(g)
    city(g)
    assert talk(g) == ['beasts_only'] and items(g) == (1, 0, 1)
    save_reload(g)                                    # mid-way: saved standing in front of him
    g.test_water = False
    assert STREET_MORTY in visible(g) and talk(g) == ['beasts_only'] and items(g) == (1, 0, 1)
    print('ok  SILVER WING already held (from the guide): MORTY is still out for the RAINBOW WING and says only '
          '"The RAINBOW WING wants ENTEI..."; holds across save/reload', flush=True)
    catch(g, BEASTS)
    assert talk(g) == ['kimono'] and g.flag('FLAG_POX_PG_KIMONO_CHALLENGE')
    assert talk(g) == ['kimono_only']
    for flag in KIMONO:
        g.flag(flag, True)
    assert talk(g) == ['rainbow', 'rainbow_after', 'final']
    assert got(g) == (True, True, True) and items(g) == (1, 1, 1), (got(g), items(g))
    print('ok  then the beasts: Kimono challenge, RAINBOW WING second with no second ticket, final line in the '
          'same talk', flush=True)
    finale(g, (1, 1, 1))


def both_at_once():
    # Both trios caught before the Hall of Fame: the first talk opens the Kimono challenge only.
    g = new(clear=False)
    catch(g, BIRDS + BEASTS)
    assert STREET_MORTY not in city(g)
    g.flag('FLAG_SYS_GAME_CLEAR', True)
    g.flag('FLAG_POX_STORY_STARTER', True)
    for f in BADGES:
        g.flag(f, True)
    assert STREET_MORTY in city(g)
    assert talk(g) == ['intro', 'kimono']
    assert got(g) == (False,) * 3 and items(g) == (0, 0, 0) and g.flag('FLAG_POX_PG_KIMONO_CHALLENGE')
    assert talk(g) == ['kimono_only']
    print('ok  both trios caught before the Hall of Fame: the first talk opens the Kimono challenge and hands '
          'over nothing', flush=True)
    # A save that already holds everything: one talk hands over the RAINBOW WING.
    g = new()
    catch(g, BIRDS + BEASTS)
    g.flag('FLAG_POX_PG_KIMONO_CHALLENGE', True)
    for flag in KIMONO:
        g.flag(flag, True)
    city(g)
    assert talk(g) == ['intro', 'rainbow', 'rainbow_after', 'ticket', 'final']
    assert got(g) == (False, True, True) and items(g) == (0, 1, 1), (got(g), items(g))
    print('ok  a save that already meets everything: the RAINBOW WING and one ticket in a single talk, then the '
          'final line; no SILVER WING', flush=True)


def respawn():
    g = new(clear=False)
    for f in BADGES + LEAGUE_FLAGS:
        g.flag(f, True)
    gone = [f'FLAG_POX_PG_GONE_{m}' for m in postgame.MONS]
    caught = [f'FLAG_POX_PG_CAUGHT_{m}' for m in postgame.MONS]
    for f in gone + caught[3:5]:
        g.flag(f, True)
    settle(g)
    g.warp('PlasticOx_HallOfFame', 6, 12)
    # The room's ON_FRAME table starts PoxLeague_Hall as soon as the player is in.
    for _ in range(1500):
        g.tap(K.KEY_A, hold=2, wait=10)
        if g.flag('FLAG_SYS_GAME_CLEAR'):
            break
    else:
        raise AssertionError('the Hall of Fame script never reached GameClear')
    assert not any(g.flag(f) for f in gone), [f for f in gone if g.flag(f)]
    assert [g.flag(f) for f in caught] == [False, False, False, True, True, False]
    print('ok  the real Hall of Fame script (PoxLeague_Hall -> PoxPostgame_Respawn) clears all six GONE flags and '
          'keeps CAUGHT', flush=True)


def one_morty():
    """Champion with badge 3 but SUICUNE not caught: exactly one MORTY at a time."""
    def mortys(g):
        door = city(g, 22, 15)                        # beside the tower door (23,15)
        street = city(g)                              # below the office spot (41,23)
        street = set(door) | set(street)
        settle(g)
        g.warp(TOWER, 16, 13)
        g.frame(120)
        tower = TOWER_MORTY in visible(g)
        return DOOR_MORTY in street, STREET_MORTY in street, tower

    g = new()
    g.flag('FLAG_POX_CAUGHT_SUICUNE', False)
    for f in BADGES:
        g.flag(f, True)
    g.flag('FLAG_POX_STORY_BURNED_TOWER', True)
    catch(g, BEASTS[:2])
    assert mortys(g) == (False, False, True), mortys(g)
    shot(g, 'one_morty_tower')
    print('ok  badge 3, SUICUNE not caught, no CLEAR BELL: only the MORTY under the Burned Tower; '
          'the street MORTY waits', flush=True)

    give_item(g, const('ITEM_CLEAR_BELL', 'items.h'))
    assert mortys(g) == (True, False, False), mortys(g)
    print('ok  holding the CLEAR BELL: only the MORTY at the Burned Tower door', flush=True)

    g.flag('FLAG_POX_MORTY_WENT_BELOW', True)
    assert mortys(g) == (False, False, True), mortys(g)
    g.flag('FLAG_POX_RANG_CLEAR_BELL', True)
    assert mortys(g) == (False, False, True), mortys(g)
    print('ok  after the door talk and the bell: still only the MORTY below', flush=True)

    g.flag('FLAG_POX_CAUGHT_SUICUNE', True)
    assert mortys(g) == (False, True, False), mortys(g)
    city(g)
    assert GYM_MORTY not in gym(g)
    city(g)
    catch(g, BEASTS)
    assert talk(g) == ['intro', 'kimono']
    print('ok  SUICUNE caught: the street MORTY is out (the only MORTY; gym empty) and opens the Kimono challenge', flush=True)


SCENARIOS = dict(before_hall=before_hall, presence=presence, neither=neither, beasts_first=beasts_first,
                 silver_first=silver_first, both_at_once=both_at_once, respawn=respawn, one_morty=one_morty)

if __name__ == '__main__':
    for name in sys.argv[1:] or SCENARIOS:
        SCENARIOS[name]()
    print('PASS: postgame MORTY hub (RAINBOW WING only)', flush=True)
