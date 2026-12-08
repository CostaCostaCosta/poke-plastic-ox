#!/usr/bin/env python3
"""The SILVER WING quest: the old guide in Cherrygrove, played in mGBA
(plastic_ox/alpha/postgame_lugia.py; hooks in build_story.py, frontier.py, ferry.py).

    plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_postgame_guide.py [name ...]

* shoes(): the opening talk still gives the running shoes once; its speech
  mentions his sailing days and names neither LUGIA, NAVEL ROCK nor the wing;
* before_hall(): before the Hall of Fame he hands over nothing, even with
  ARTICUNO, ZAPDOS and MOLTRES caught;
* story(): Champion without all three birds: the short storm story, nothing
  given; the boy nearby keeps his own line;
* wing(): Champion with the three birds (Pokedex bits only: none in the party
  or PC), without talking to OAK or anyone else first: the boy points at the
  guide; the guide gives the SILVER WING and the MYSTIC TICKET once; a second
  talk and a save/reload give nothing more; the boy goes back to his line;
* ticket_once(): MORTY's RAINBOW WING already brought the ticket: the guide
  gives the wing alone;
* done(): with LUGIA caught he has his closing line;
* oak(): PROF. OAK's postgame talk adds the birds line, then the old sailor
  line once all three are caught, then nothing once the wing is given; his
  S.S. TICKET hand-over and the starter reward talk still run;
* captain(): the pier CAPTAIN mentions the old sailor only while the wing is
  waiting; the wing's ticket puts NAVEL ROCK on his chart.

The descent gate and LUGIA itself are test_postgame_lugia.py's; the summit
gate and HO-OH are test_postgame_hooh.py's. Setup writes emulator RAM only.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pox_fixtures  # noqa: E402
from pox_fixtures import ROOT, at, game, save_reload, shot as _shot  # noqa: E402
from test_frontier import champion, drive, idle  # noqa: E402
from test_sudowoodo_v1 import bag, const, give_item, in_overworld, settle  # noqa: E402
from test_region_walk import navigate  # noqa: E402
from test_postgame_morty import catch  # noqa: E402
from walklib import K  # noqa: E402

pox_fixtures.SHOTS = ROOT / 'plastic_ox/demo/shots'
pox_fixtures.SHOTS.mkdir(parents=True, exist_ok=True)
TOWN, LAB, PIER = 'CherrygroveCity_hns', 'PalletTown_ProfessorOaksLab_Frlg', 'PlasticOx_Harbor'
GUIDE, BOY, OAK = (57, 8), (48, 12), (6, 4)
BIRDS = ('ARTICUNO', 'ZAPDOS', 'MOLTRES')
SILVER, RAINBOW, TICKET, SS = (const('ITEM_' + n, 'items.h') for n in ('SILVER_WING', 'RAINBOW_WING', 'MYSTIC_TICKET', 'SS_TICKET'))
GOT_WING, GOT_TICKET = 'FLAG_POX_PG_GOT_SILVER_WING', 'FLAG_POX_PG_GOT_MYSTIC_TICKET'
SAYS = {
    'shoes': 'These shoes are made for running',
    'sailing': 'I sailed the seas of KANTO and JOHTO',
    'early': 'Those shoes have plenty of road left',
    'story': 'Many years ago, my ship was caught',
    'offer': "perhaps you're the TRAINER I've been waiting for",
    'feather': 'When the storm subsided, I found',      # the text reader cuts this long speech just after
    'send_off': 'Speak with the ferry captain in LAVENDER TOWN',
    'ticket': 'take my old MYSTIC TICKET',
    'after': 'Keep that feather close',
    'done': 'After all these years, I finally know its name',
    'boy': 'goes UPHILL into mountains',
    'boy_hint': 'talking about his days at sea again',
    'oak_invite': "A champion shouldn't run out of challengers",
    'oak_directions': 'That S.S. TICKET is good for the ferry',
    'oak_after': 'The ferry leaves from the pier',
    'oak_birds': 'share a connection with another powerful',
    'oak_sailor': 'an old sailor I once spoke with in CHERRYGROVE CITY',
    'captain_rumor': 'few sailors have ever visited',
}


def shot(g, name):
    _shot(g, 'postgame_guide_' + name)


def plain(t):
    t = t.replace("\\'", "'").replace('。', '.').replace('？', '?').replace('ー', '-')
    return ' '.join(re.sub(r'\{\w+\}|<\w+>', ' ', t).split())


def lines(texts):
    joined = [plain(t) for t in texts]
    found = [(min((i, t.index(phrase)) for i, t in enumerate(joined) if phrase in t), key)
             for key, phrase in SAYS.items() if any(phrase in t for t in joined)]
    return [key for _, key in sorted(found)]


def here(g):
    s = g.state()
    return s['x'], s['y']


def talk(g, who, name=None):
    """Walk to the tile below who and talk upwards; returns (SAYS keys, raw texts)."""
    spot = (who[0], who[1] + 1)
    if here(g) != spot:
        navigate(g, lambda a, b: (a, b) == spot)
    assert here(g) == spot, g.describe()
    g.clear_text()
    g.tap(K.KEY_UP, hold=2, wait=10)
    if name:
        for _ in range(40):
            g.tap(K.KEY_A, hold=1, wait=6)
            if g.text():
                break
        g.frame(40)
        shot(g, name)
    texts = drive(g, lambda g: idle(g) and in_overworld(g), taps=1500)
    g.frame(40)
    assert texts, ('nobody answered at', who)
    return lines(texts), texts


def said(g, who, name=None):
    return talk(g, who, name)[0]


def town(g, clear=True):
    g.flag('FLAG_POX_STORY_CHERRYGROVE', True)        # the shoes are long given
    g.flag('FLAG_SYS_B_DASH', True)
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    settle(g)
    g.warp(TOWN, GUIDE[0], GUIDE[1] + 2)
    g.frame(60)
    assert at(g, TOWN), g.describe()
    return g


def ask_captain(g, pick):
    """Talk to the CAPTAIN from the arrival tile; DOWN pick times in his chart, then A.

    Returns (islands on the chart, every text from the first word on)."""
    assert at(g, PIER) and here(g) == (14, 10), g.describe()
    before = []
    g.clear_text()
    g.tap(K.KEY_DOWN, hold=2, wait=10)
    for _ in range(400):
        if g.task('Task_HandleMultichoiceInput') or g.task('Task_HandleScrollingMultichoiceInput'):
            break
        t = g.text()
        if t and (not before or before[-1] != t):
            before.append(t)
        g.tap(K.KEY_A, hold=1, wait=6)
    else:
        raise AssertionError(('the CAPTAIN never asked', g.text()))
    g.frame(30)
    islands = g.u16(g.syms['gSpecialVar_0x8009'])
    for _ in range(pick):
        g.tap(K.KEY_DOWN, hold=2, wait=12)
    g.tap(K.KEY_A, hold=2, wait=12)
    after = drive(g, lambda g: idle(g) and in_overworld(g), taps=1500)
    g.frame(120)
    return islands, before + after


def items(g):
    return bag(g, SILVER), bag(g, TICKET)


def got(g):
    return g.flag(GOT_WING), g.flag(GOT_TICKET)


def fresh(clear):
    g = champion() if clear else game()
    g.flag('FLAG_POX_STORY_STARTER', True)
    return g


# ------------------------------------------------------------------ scenarios
def shoes():
    g = fresh(False)
    town(g)
    g.flag('FLAG_POX_STORY_CHERRYGROVE', False)
    g.flag('FLAG_SYS_B_DASH', False)
    keys, texts = talk(g, GUIDE, 'shoes')
    assert keys == ['shoes', 'sailing'], (keys, texts)
    assert g.flag('FLAG_SYS_B_DASH') and g.flag('FLAG_POX_STORY_CHERRYGROVE')
    spoken = ' '.join(plain(t) for t in texts)
    assert not [w for w in ('LUGIA', 'NAVEL', 'SILVER', 'WING') if w in spoken], spoken
    assert 'ROUTE 2' in spoken, 'the directions north are still in the speech'
    assert said(g, GUIDE) == ['early'] and items(g) == (0, 0)
    print('ok  first visit: the shoes speech (FLAG_SYS_B_DASH, one-shot flag) now mentions his sailing days and '
          'names no LUGIA, NAVEL ROCK or wing; the second talk is his own waiting line', flush=True)


def before_hall():
    g = fresh(False)
    catch(g, BIRDS)
    town(g)
    assert said(g, GUIDE) == ['early'] and said(g, BOY) == ['boy']
    assert items(g) == (0, 0) and got(g) == (False, False)
    print('ok  before the Hall of Fame, three birds caught: no story, no SILVER WING, no ticket; the boy has no hint',
          flush=True)


def story():
    g = fresh(True)
    town(g)
    assert said(g, GUIDE, 'story') == ['story'] and said(g, BOY) == ['boy']
    catch(g, BIRDS[:2])
    assert said(g, GUIDE) == ['story'] and said(g, BOY) == ['boy']
    assert items(g) == (0, 0) and got(g) == (False, False)
    print('ok  Champion with none or two of the birds: the short storm story, nothing handed over, no hint from '
          'the boy', flush=True)


def wing():
    g = fresh(True)
    catch(g, BIRDS)                                   # Pokedex only: none of them is in the party or the PC
    town(g)
    assert said(g, BOY, 'boy_hint') == ['boy_hint']
    assert items(g) == (0, 0)
    keys, texts = talk(g, GUIDE, 'offer')
    assert keys == ['offer', 'feather', 'send_off', 'ticket'], (keys, texts)
    assert items(g) == (1, 1) and got(g) == (True, True), (items(g), got(g))
    assert said(g, GUIDE) == ['after'] and items(g) == (1, 1)
    assert said(g, BOY) == ['boy']
    save_reload(g)
    g.test_water = False
    assert said(g, GUIDE) == ['after'] and items(g) == (1, 1)
    print('ok  Champion with ARTICUNO, ZAPDOS and MOLTRES registered (not carried), OAK never spoken to: the boy '
          'points at the guide; the guide tells the whole story and gives the SILVER WING and the MYSTIC TICKET; '
          'a second talk and a save/reload give nothing more; the boy drops the hint', flush=True)
    g.flag('FLAG_POX_PG_GONE_LUGIA', True)            # beaten or fled is not caught
    assert said(g, GUIDE) == ['after']
    g.flag('FLAG_POX_PG_CAUGHT_LUGIA', True)
    assert said(g, GUIDE, 'done') == ['done'] and items(g) == (1, 1)
    print('ok  LUGIA beaten or fled: nothing new; LUGIA caught: "After all these years, I finally know its name"',
          flush=True)


def ticket_once():
    g = fresh(True)
    catch(g, BIRDS)
    give_item(g, RAINBOW, 1)                          # MORTY's side came first
    give_item(g, TICKET, 1)
    g.flag('FLAG_POX_PG_GOT_RAINBOW_WING', True)
    g.flag(GOT_TICKET, True)
    town(g)
    assert said(g, GUIDE) == ['offer', 'feather', 'send_off']
    assert items(g) == (1, 1) and bag(g, RAINBOW) == 1 and got(g) == (True, True)
    print('ok  RAINBOW WING first: the guide gives the SILVER WING alone, the one MYSTIC TICKET stays one', flush=True)
    # A save from before this change: MORTY handed over the SILVER WING.
    g = fresh(True)
    catch(g, BIRDS)
    give_item(g, SILVER, 1)
    give_item(g, TICKET, 1)
    g.flag(GOT_WING, True)
    g.flag(GOT_TICKET, True)
    town(g)
    assert said(g, GUIDE) == ['after'] and said(g, BOY) == ['boy'] and items(g) == (1, 1)
    print('ok  an older save whose SILVER WING came from MORTY: no second wing, no hint, the guide points at the '
          'pier', flush=True)


def oak():
    def ask(g, name=None):
        settle(g)
        g.warp(LAB, OAK[0], OAK[1] + 1)
        g.frame(60)
        return said(g, OAK, name)

    def hints(keys):
        return [k for k in keys if k.startswith('oak_')]

    g = fresh(True)
    first = ask(g)
    assert hints(first) == ['oak_invite', 'oak_directions', 'oak_birds'], first
    assert bag(g, SS) == 1 and g.flag('FLAG_POX_SS_TICKET')
    again = ask(g, 'oak_birds')
    assert hints(again) == ['oak_after', 'oak_birds'], again
    print('ok  OAK after the Hall of Fame: the S.S. TICKET hand-over is unchanged and the birds line follows it, '
          'on the first talk and after', flush=True)
    catch(g, BIRDS)
    assert hints(ask(g, 'oak_sailor')) == ['oak_after', 'oak_sailor']
    assert items(g) == (0, 0) and got(g) == (False, False), 'OAK only points the way'
    g.flag(GOT_WING, True)
    done = ask(g)
    assert hints(done) == ['oak_after'], done
    print('ok  three birds caught: OAK sends the player to the old sailor in CHERRYGROVE CITY and gives nothing; '
          'once the SILVER WING is handed over he says neither line', flush=True)
    # The starter reward talk still follows (PoxProf_Talk): same closing text with and without the hint.
    g2 = fresh(True)
    g2.flag('FLAG_POX_SS_TICKET', True)
    g2.flag(GOT_WING, True)
    settle(g2)
    g2.warp(LAB, OAK[0], OAK[1] + 1)
    g2.frame(60)
    plain_tail = [plain(t) for t in talk(g2, OAK)[1]]
    g3 = fresh(True)
    g3.flag('FLAG_POX_SS_TICKET', True)
    settle(g3)
    g3.warp(LAB, OAK[0], OAK[1] + 1)
    g3.frame(60)
    hint_tail = [plain(t) for t in talk(g3, OAK)[1]]
    assert plain_tail and plain_tail[-1] == hint_tail[-1] and len(hint_tail) > len(plain_tail), (plain_tail, hint_tail)
    print(f'ok  OAK\'s starter reward talk still closes the conversation: "{plain_tail[-1][:60]}..."', flush=True)


def captain():
    g = fresh(True)
    g.test_water = False
    g.write(g.syms['sWildEncountersDisabled'], 1)
    g.flag('FLAG_POX_HIDE_LAVENDER_SNORLAX', True)
    g.flag('FLAG_POX_SS_TICKET', True)
    give_item(g, SS, 1)
    settle(g)
    g.warp(PIER, 14, 10)
    settle(g)
    islands, texts = ask_captain(g, 1)                # FRONTIER, STAY ASHORE
    assert islands == 0 and 'captain_rumor' not in lines(texts) and 'stays tied up' in plain(' '.join(texts)), texts
    catch(g, BIRDS)
    islands, texts = ask_captain(g, 1)
    assert islands == 0 and lines(texts)[0] == 'captain_rumor' and at(g, PIER), texts
    assert 'stays tied up' in plain(' '.join(texts)), texts
    shot(g, 'captain_rumor')
    print('ok  pier CAPTAIN: no rumour without the three birds; with them (and no SILVER WING yet) he mentions '
          'NAVEL ROCK and the old sailor from CHERRYGROVE CITY, and the island is not on his chart yet', flush=True)
    # What the guide hands over: the wing and the ticket, nothing from MORTY.
    give_item(g, SILVER, 1)
    give_item(g, TICKET, 1)
    g.flag(GOT_WING, True)
    g.flag(GOT_TICKET, True)
    islands, texts = ask_captain(g, 2)                # FRONTIER, NAVEL ROCK, STAY ASHORE
    assert islands == 1 and 'captain_rumor' not in lines(texts) and at(g, PIER), (islands, texts)
    assert bag(g, RAINBOW) == 0 and not g.flag('FLAG_POX_PG_GOT_RAINBOW_WING') and not g.flag('FLAG_POX_PG_MORTY_MET')
    islands, texts = ask_captain(g, 1)
    assert islands == 1 and at(g, 'NavelRock_Harbor'), (islands, g.describe())
    print('ok  with the guide\'s SILVER WING and MYSTIC TICKET alone (MORTY never met): the rumour stops, NAVEL ROCK '
          'is on the chart and the ferry lands at its harbor', flush=True)


SCENARIOS = dict(shoes=shoes, before_hall=before_hall, story=story, wing=wing, ticket_once=ticket_once, oak=oak,
                 captain=captain)

if __name__ == '__main__':
    for name in sys.argv[1:] or SCENARIOS:
        SCENARIOS[name]()
    print('PASS: postgame guide (SILVER WING)', flush=True)
