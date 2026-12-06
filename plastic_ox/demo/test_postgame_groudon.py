#!/usr/bin/env python3
"""Postgame Groudon questline (The Awakening of the Land), walked in mGBA.

Static part: the island maps carry no Sevii plot, no donor trainers and no
MOLTRES; the generator is idempotent; text is unique and fits the box.

Emulator part, on one Champion save driven with the D-pad and A only:

* MR. STONE reads the RED ORB and sends the player to the Weather Institute,
  then to the pier, without handing anything out twice;
* the CAPTAIN lists ONE ISLAND only after the Hall of Fame, with the RED ORB
  in the BAG and the Institute's authorisation, and sails there; the island
  sailor sails back without asking for anything;
* the outdoor maps are under WEATHER_DROUGHT until GROUDON is caught;
* without SURF the player is turned back at Kindle Road and without STRENGTH
  at the first Ruby Path boulder, and both times walks back to the harbor;
* the summit trail is sealed and no MOLTRES exists on Mt. Ember;
* with the field-move keys the player walks One Island -> Kindle Road ->
  Mt. Ember -> Ruby Path 1F..B5F; the sleeping GROUDON ignores a BAG without
  the RED ORB, wakes for it at exactly Lv. 100 (no Primal form); running and
  winning set GONE and empty the chamber until PoxPostgame_Respawn; catching
  sets CAUGHT for good, across a save and a respawn.

  plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_postgame_groudon.py [stage ...]
"""
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'plastic_ox/alpha'))

SHOTS = ROOT / 'plastic_ox/demo/shots'
TOWN, HARBOR, CENTER = 'OneIsland_Frlg', 'OneIsland_Harbor_Frlg', 'OneIsland_PokemonCenter_1F_Frlg'
BEACH = 'OneIsland_TreasureBeach_Frlg'
ROAD, SPA, EMBER = 'OneIsland_KindleRoad_Frlg', 'OneIsland_KindleRoad_EmberSpa_Frlg', 'MtEmber_Exterior_Frlg'
RUBY = 'MtEmber_RubyPath_%s_Frlg'
PIER = 'PlasticOx_Harbor'
OWNED = [TOWN, HARBOR, CENTER, 'OneIsland_House1_Frlg', 'OneIsland_House2_Frlg', 'OneIsland_TreasureBeach_Frlg',
         ROAD, SPA, EMBER, 'MtEmber_Summit_Frlg', 'MtEmber_SummitPath_1F_Frlg', 'MtEmber_SummitPath_2F_Frlg',
         'MtEmber_SummitPath_3F_Frlg'] + [RUBY % f for f in ('1F', 'B1F', 'B2F', 'B3F', 'B4F', 'B5F', 'B1F_Stairs', 'B2F_Stairs')]
g = None
CAUGHT, GONE, AUTH = 'FLAG_POX_PG_CAUGHT_GROUDON', 'FLAG_POX_PG_GONE_GROUDON', 'FLAG_POX_PG_ONE_ISLAND_AUTH'
WEATHER_DROUGHT = 12


def static_checks():
    load = lambda name: json.loads((ROOT / f'data/maps/{name}/map.json').read_text())
    inc = (ROOT / 'data/scripts/plastic_ox_postgame_groudon.inc').read_text()
    labels = set(re.findall(r'^(\w+)::', inc, re.M))
    allowed = {'EventScript_RockSmash', 'EventScript_StrengthBoulder', 'PoxPostgame_Dock3', '0x0'}
    for name in OWNED:
        data = load(name)
        scripts = (ROOT / f'data/maps/{name}/scripts.inc').read_text()
        assert 'MOLTRES' not in json.dumps(data) and 'MOLTRES' not in scripts, (name, 'MOLTRES')
        for o in data['object_events']:
            assert o['trainer_type'] == 'TRAINER_TYPE_NONE', (name, o)
            assert not any(k in o['graphics_id'] for k in ('ROCKET', 'BILL', 'CELIO', 'RUBY', 'ITEM_BALL')), (name, o)
            if name.endswith('PokemonCenter_2F_Frlg'):
                continue
            assert o['script'] in labels | allowed, (name, o['script'])
        for e in data['coord_events'] + [b for b in data['bg_events'] if b['type'] == 'sign']:
            assert e['script'] in labels or 'Braille' in e['script'], (name, e)
        for word in ('BILL', 'CELIO', 'ROCKET', 'RUBY', 'trainerbattle', 'giveitem', 'VAR_MAP_SCENE', 'setrespawn'):
            assert word not in scripts or name.endswith('B4F_Frlg'), (name, word)
    # mapjson only builds a non-Hoenn FRLG map whose map.json says REGION_HOENN and
    # whose layout is flagged for Emerald; without both the map hangs on load.
    layouts = {l.get('id'): l for l in json.loads((ROOT / 'data/layouts/layouts.json').read_text())['layouts']}
    for name in OWNED + ['OneIsland_PokemonCenter_2F_Frlg']:
        data = load(name)
        assert data.get('region') == 'REGION_HOENN', (name, 'not in the Emerald build')
        assert 'emerald' in layouts[data['layout']].get('include_in_versions', []), (
            data['layout'], 'layout not in the Emerald build: run python3 plastic_ox/alpha/postgame_groudon.py --enable-layouts '
            '(data/layouts/layouts.json is an integration-owned file; see POSTGAME_LEGENDARIES.md)')
    chamber = load(RUBY % 'B5F')
    assert [(o['graphics_id'], o['flag']) for o in chamber['object_events']] == [
        ('OBJ_EVENT_GFX_GROUDON_ASLEEP', 'FLAG_TEMP_1'), ('OBJ_EVENT_GFX_GROUDON_FRONT', 'FLAG_TEMP_2')]
    assert 'setwildbattle SPECIES_GROUDON, 100' in inc and inc.count('setwildbattle') == 1
    assert f'pox_pg_battle_result {CAUGHT}, {GONE}' in inc
    assert 'removeitem' not in inc, 'the RED ORB is never consumed'
    config = (ROOT / 'include/config/species_enabled.h').read_text()
    assert re.search(r'#define P_PRIMAL_REVERSIONS\s+FALSE', config), 'Primal Reversion must stay disabled'
    # MOLTRES stays on the Tin Tower roof.
    assert 'FLAG_POX_CAUGHT_MOLTRES' in (ROOT / 'plastic_ox/alpha/tin_tower.py').read_text()
    # Text: unique lines, 36 columns at most, here and in the tournament hand-off.
    tournament = (ROOT / 'data/scripts/plastic_ox_tournament.inc').read_text()
    assert tournament == (ROOT / 'plastic_ox/alpha/tournament/events.inc').read_text()
    assert 'giveitem ITEM_RED_ORB' in tournament and tournament.count('ITEM_RED_ORB') == 2
    assert 'trainerbattle_single TRAINER_PLASTIC_OX_TOURNAMENT_4, PoxTournament_Text_Intro4, PoxTournament_Text_Defeat4, PoxTournament_Reward4' in tournament
    strings = re.findall(r'^\w+::\n((?:\t\.string ".*"\n)+)', inc, re.M)
    bodies = [''.join(re.findall(r'"(.*)"', s)) for s in strings]
    assert len(bodies) == len(set(bodies)) and len(bodies) > 25, 'two lines share their text'
    for body in bodies + re.findall(r'\.string "(.*)"', tournament):
        for line in re.split(r'\\[npl]', body.rstrip('$')):
            assert len(line.replace('{PLAYER}', 'PLAYERX')) <= 36, line
    assert 'WEATHER INSTITUTE' in tournament and 'ROUTE 119' in tournament
    # Wild tables: Gen 1-3 fire, ground and rock species at Lv. 55-68, only on our maps.
    wild = json.loads((ROOT / 'src/data/wild_encounters.json').read_text())
    # (fishing.py adds rod-only siblings for the coast maps; those are not ours.)
    ours = [e for g in wild['wild_encounter_groups'] for e in g.get('encounters', [])
            if e['base_label'].startswith('gPoxPgGroudon') and set(e) - {'map', 'base_label', 'fishing_mons'}]
    assert len(ours) == 27
    species = {m['species'] for e in ours for f in e.values() if isinstance(f, dict) for m in f['mons']}
    levels = {l for e in ours for f in e.values() if isinstance(f, dict) for m in f['mons'] for l in (m['min_level'], m['max_level'])}
    assert 55 <= min(levels) and max(levels) <= 68, levels
    header = (ROOT / 'include/constants/species.h').read_text()   # National Dex order; DEOXYS is 386
    number = lambda s: int(re.search(r'\b%s\s*=\s*(\d+)' % s, header)[1])
    assert all(number(s) <= 386 for s in species), species
    # The generator is idempotent.
    import postgame_groudon
    writes = {}
    read = lambda p: writes.get(p, (ROOT / p).read_text())
    postgame_groudon.install(read, lambda p, s: writes.__setitem__(p, s))
    changed = [p for p, s in writes.items() if (ROOT / p).read_text() != s]
    assert not changed, ('postgame_groudon.install is not idempotent', changed)
    print(f'ok  static: {len(OWNED)} island maps free of Sevii plot, trainers and MOLTRES; one Lv. 100 encounter on the '
          f'contract flags; Primal Reversion off; {len(bodies)} unique lines; {len(species)} Gen 1-3 wild species at '
          f'Lv. {min(levels)}-{max(levels)}; generator idempotent', flush=True)


# ---------------------------------------------------------------- emulator
def emulator(stages):
    global g
    import pox_fixtures
    from pox_fixtures import at, game, save_reload
    from test_ferry import here, said, step_into, talk, walk_to, native
    from test_frontier import const_var, drive, idle
    from test_region_walk import cross, current, navigate, pathfind, object_tiles
    from test_sudowoodo_v1 import (bag, battle_mon, const, fight, give_item, in_battle, in_overworld, opcode, run_code,
                                   settle, settle_overworld, wait_for_battle, POCKET_BALLS, throw_ball)
    from walklib import K

    RED_ORB = const('ITEM_RED_ORB', 'items.h')
    GROUDON = const('SPECIES_GROUDON', 'species.h')
    SHOTS.mkdir(parents=True, exist_ok=True)

    def shot(name):
        g.fb.to_pil().convert('RGB').save(SHOTS / f'postgame_groudon_{name}.png')

    def item(name, count=1):
        give_item(g, const('ITEM_' + name, 'items.h'), count)

    def take(name, count=1):
        assert run_code(g, opcode(g, 'removeitem') + struct.pack('<HH', const('ITEM_' + name, 'items.h'), count))

    def weather(want=None):
        """Current field weather; with want, give a fade-in up to ten seconds to arrive."""
        for _ in range(60 if want is not None else 1):
            now = g.u8(g.syms['gWeather'] + 528)     # gWeather.currWeather (GetCurrentWeather reads the same byte)
            if want is None or now == want:
                break
            g.frame(10)
        return now

    def reachable(x, y):
        return bool(pathfind(g, lambda a, b: (a, b) == (x, y), set()))

    def enter(key, dest, tries=12):
        step_into(g, key, dest, tries)
        g.frame(60)

    def face_talk(key, **kw):
        return talk(g, key, **kw)

    g = game()
    g.test_water = True
    g.flag('FLAG_POX_STORY_STARTER', True)
    g.flag('FLAG_POX_LAB_INTRO', True)
    g.flag('FLAG_ADVENTURE_STARTED', True)
    g.setvar(const_var('VAR_POX_MOM_STATE'), 1)
    for n in range(1, 9):
        g.flag(f'FLAG_BADGE{n:02}_GET', True)
    item('SS_TICKET')
    g.flag('FLAG_POX_SS_TICKET', True)

    # ---- MR. STONE: the orb's hand-off, in order --------------------------
    def stone():
        g.warp('RustboroCity_DevonCorp_3F', 8, 4)
        settle(g)
        return face_talk(K.KEY_UP)

    def captain():
        """Talk to the CAPTAIN; returns (texts, number of postgame islands on the chart)."""
        g.warp(PIER, 14, 10)
        settle(g)
        texts = face_talk(K.KEY_DOWN, no_at='Where are you bound')
        return texts, g.u16(g.syms['gSpecialVar_0x8009'])

    if 'quest' in stages:
        texts = stone()
        assert said(texts, 'An orb from its legend would help greatly') and not g.flag('FLAG_POX_GROUDON_RESEARCH'), texts
        texts, islands = captain()
        assert islands == 0 and at(g, PIER), (texts, islands)
        print('ok  before the Hall of Fame and without the orb: MR. STONE only wishes for one, the chart has no islands', flush=True)

        # Everything but the Hall of Fame: still nothing.
        item('RED_ORB')
        g.flag(AUTH, True)
        g.flag('FLAG_SYS_GAME_CLEAR', False)
        texts, islands = captain()
        assert islands == 0, 'ONE ISLAND listed before the Hall of Fame'
        g.flag(AUTH, False)
        g.flag('FLAG_SYS_GAME_CLEAR', True)
        print('ok  RED ORB + authorisation without FLAG_SYS_GAME_CLEAR: ONE ISLAND is not on the chart', flush=True)

        texts = stone()
        assert said(texts, 'raised the land out of the sea') and said(texts, 'WEATHER INSTITUTE on ROUTE 119'), texts
        assert g.flag('FLAG_POX_GROUDON_RESEARCH') and bag(g, RED_ORB) == 1
        shot('stone')
        texts = stone()
        assert said(texts, 'Show them the RED ORB before it gets any warmer'), texts
        texts, islands = captain()
        assert islands == 0, 'ONE ISLAND listed without the Institute'
        print('ok  Champion with the RED ORB: MR. STONE sends the player to the WEATHER INSTITUTE on ROUTE 119 '
              '(repeat line differs); no sailing without its authorisation', flush=True)

        g.flag(AUTH, True)      # weather_institute.py (Kyogre quest's module) sets this
        texts = stone()
        assert said(texts, "The ferry at LAVENDER's pier") and said(texts, 'MT. EMBER, on ONE ISLAND'), texts
        take('RED_ORB')
        texts, islands = captain()
        assert islands == 0, 'ONE ISLAND listed without the RED ORB'
        item('RED_ORB')
        texts, islands = captain()
        assert islands == 1 and bag(g, RED_ORB) == 1, (texts, islands)
        print('ok  authorised: MR. STONE points at the pier; the chart lists ONE ISLAND only with the orb in the BAG', flush=True)
    else:
        item('RED_ORB')
        g.flag(AUTH, True)
        g.flag('FLAG_SYS_GAME_CLEAR', True)

    def sail_out():
        g.warp(PIER, 14, 10)
        settle(g)
        g.clear_text()
        g.tap(K.KEY_DOWN, hold=2, wait=10)
        seen = []
        for _ in range(400):
            t = g.text()
            if t and (not seen or seen[-1] != t):
                seen.append(t)
            if 'Where are you bound' in t and g.task('Task_HandleScrollingMultichoiceInput'):
                break
            g.tap(K.KEY_A, hold=1, wait=6)
        else:
            raise AssertionError(('no destination menu', seen))
        g.frame(30)
        shot('ferry_menu')
        g.tap(K.KEY_DOWN, hold=2, wait=20)      # BATTLE FRONTIER, ONE ISLAND, STAY ASHORE
        seen += drive(g, lambda g: at(g, HARBOR) and idle(g), taps=1200)
        g.frame(120)
        assert said(seen, 'CAPTAIN: ONE ISLAND, on the INSTITUTE') and said(seen, 'Keep that orb in your BAG'), seen
        assert here(g) == (8, 5) and bag(g, RED_ORB) == 1, g.describe()

    def sail_back():
        assert at(g, HARBOR)
        walk_to(g, 8, 5)
        texts = face_talk(K.KEY_DOWN, until=lambda g: at(g, PIER) and idle(g), taps=1200)
        g.frame(120)
        assert said(texts, 'Sail back to LAVENDER TOWN') and here(g) == (14, 10), (texts, g.describe())

    def harbor_to_town():
        walk_to(g, 8, 3)
        enter(K.KEY_UP, TOWN)
        assert here(g) == (12, 18), g.describe()

    if 'island' in stages:
        sail_out()
        shot('harbor')
        print('ok  CAPTAIN: ONE ISLAND sails to the island harbor (8,5); the orb stays in the BAG', flush=True)
        sail_back()
        print('ok  island sailor: sails back to the pier at LAVENDER, asking for nothing', flush=True)
        sail_out()
        harbor_to_town()
        assert weather(WEATHER_DROUGHT) == WEATHER_DROUGHT, weather()
        g.frame(200)
        shot('town_drought')
        walk_to(g, 16, 13)
        texts = face_talk(K.KEY_UP)
        assert said(texts, 'MT. EMBER stands at the far end of KINDLE ROAD, east of town') and said(texts, 'SURF'), texts
        walk_to(g, 13, 10)
        texts = face_talk(K.KEY_UP)
        assert said(texts, 'something under it stood up'), texts
        walk_to(g, 14, 14)
        assert said(face_talk(K.KEY_UP), 'KINDLE ROAD: east'), 'town sign'
        print('ok  ONE ISLAND: harsh sunlight (WEATHER_DROUGHT); the old man points east along KINDLE ROAD and names SURF; '
              'legend of the island being raised', flush=True)
        # Pokemon Center: heals, but is not a respawn point.
        heal_before = (g.u16(g.u32(g.syms['gSaveBlock1Ptr']) + 0x1C), )
        walk_to(g, 14, 6)
        enter(K.KEY_UP, CENTER)
        stride = g.sizes['gParties'] // 24
        hp_at = g.syms['gParties'] + stride - 14
        full = g.u16(hp_at + 2)
        g.write(hp_at, 1, 2)
        walk_to(g, 5, 4)
        face_talk(K.KEY_UP, taps=900)
        assert g.u16(hp_at) == full, ('nurse did not heal', g.u16(hp_at), full)
        assert (g.u16(g.u32(g.syms['gSaveBlock1Ptr']) + 0x1C), ) == heal_before, 'the island Center became the respawn point'
        walk_to(g, 4, 7)
        texts = face_talk(K.KEY_LEFT)
        assert said(texts, 'cave on the east face'), texts
        shot('center')
        walk_to(g, 9, 8)
        enter(K.KEY_DOWN, TOWN)
        print('ok  POKeMON CENTER: the nurse heals, the last heal location is untouched, the hiker names the east-face cave', flush=True)
        for door, house, back in (((19, 10), 'OneIsland_House1_Frlg', (4, 6)), ((8, 12), 'OneIsland_House2_Frlg', (4, 6))):
            walk_to(g, *door)
            enter(K.KEY_UP, house)
            if house.endswith('House1_Frlg'):
                walk_to(g, 7, 6)
                texts = face_talk(K.KEY_UP)
                assert said(texts, 'GROUDON pushed this land up out of the seabed'), texts
                shot('house_legend')
            walk_to(g, *back)
            enter(K.KEY_DOWN, TOWN)
        print('ok  both houses open and lead back out; the old woman tells of GROUDON raising the land', flush=True)
        g.test_water = False
        assert not any(reachable(x, 19) for x in range(24)), 'TREASURE BEACH should need SURF from town'

    # ---- no SURF: turned back at Kindle Road, and home again ---------------
    def town_to_road():
        walk_to(g, 23, 12)
        cross(g, 'E', ROAD)
        assert at(g, ROAD) and here(g)[0] <= 1 and here(g)[1] in (132, 133), g.describe()

    def road_to_town():
        walk_to(g, 0, 132)
        cross(g, 'W', TOWN)

    def town_to_harbor():
        walk_to(g, 12, 17)
        enter(K.KEY_DOWN, HARBOR)

    if 'nosurf' in stages:
        if not at(g, TOWN):
            g.warp(TOWN, 12, 17)
            settle(g)
        g.test_water = False
        town_to_road()
        assert weather(WEATHER_DROUGHT) == WEATHER_DROUGHT
        assert not reachable(11, 7), 'MT. EMBER reachable on foot'
        walk_to(g, 3, 132)
        spot = here(g)
        for _ in range(4):
            g.tap(K.KEY_RIGHT, hold=17, wait=8)
        texts = face_talk(K.KEY_RIGHT)
        assert here(g) == spot and at(g, ROAD), ('walked onto the sea without SURF', g.describe(), texts)
        shot('kindle_road_no_surf')
        road_to_town()
        town_to_harbor()
        sail_back()
        print('ok  no SURF: KINDLE ROAD ends at the water (the sea cannot be entered), and the player walks back '
              'to the harbor and sails home', flush=True)
        sail_out()
        harbor_to_town()

    # ---- SURF: Treasure Beach, Kindle Road, Ember Spa, Mt. Ember -----------
    def road_to_ember():
        walk_to(g, 11, 7)
        enter(K.KEY_UP, EMBER)

    def ember_to_ruby():
        walk_to(g, 42, 40)
        enter(K.KEY_UP, RUBY % '1F')
        assert here(g) == (22, 17), g.describe()

    def boulders():
        return sorted(object_tiles(g))

    def strength(key):
        """Face a boulder and answer its prompt; returns the texts."""
        return face_talk(key, taps=900)

    def shove(key, src, dst):
        """Push the boulder at src along key until it rests on dst, one tile a tap."""
        dx, dy = {K.KEY_RIGHT: (1, 0), K.KEY_LEFT: (-1, 0), K.KEY_UP: (0, -1), K.KEY_DOWN: (0, 1)}[key]
        lane = [src]
        while lane[-1] != dst:
            lane.append((lane[-1][0] + dx, lane[-1][1] + dy))
        assert src in object_tiles(g), ('no boulder at', src, boulders())
        for _ in range(6 * len(lane)):
            now = [t for t in lane if t in object_tiles(g)]
            assert len(now) == 1, ('lost the boulder', lane, boulders())
            if now[0] == dst:
                return
            g.tap(key, hold=8, wait=30)
        raise AssertionError(('boulder stuck', src, dst, boulders(), g.describe()))

    if 'nostrength' in stages:
        if not at(g, TOWN):
            g.warp(TOWN, 12, 17)
            settle(g)
        item('SURF_KEY')
        g.test_water = True
        seam = [x for x in range(24) if reachable(x, 19)]
        walk_to(g, seam[0], 19)
        cross(g, 'S', BEACH)
        assert weather(WEATHER_DROUGHT) == WEATHER_DROUGHT
        walk_to(g, 13, 21)
        assert said(face_talk(K.KEY_UP), "The sand's too hot to dig this year"), 'beachcomber'
        shot('treasure_beach')
        walk_to(g, seam[0], 0)
        cross(g, 'N', TOWN)
        print(f'ok  TREASURE BEACH (SURF from town, seam x={seam[0]}): walks both ways under the same harsh sunlight; '
              'no trainer, one beachcomber', flush=True)

        town_to_road()
        walk_to(g, 8, 116)
        assert said(face_talk(K.KEY_UP), 'North: EMBER SPA and MT. EMBER'), 'route sign'
        walk_to(g, 13, 60)
        assert said(face_talk(K.KEY_UP), 'Test it with a toe first'), 'spa sign'
        walk_to(g, 15, 59)
        enter(K.KEY_UP, SPA)
        stride = g.sizes['gParties'] // 24
        hp_at = g.syms['gParties'] + stride - 14
        full = g.u16(hp_at + 2)
        g.write(hp_at, 1, 2)
        navigate(g, lambda x, y: (x, y) == (13, 14))
        g.tap(K.KEY_UP, hold=17, wait=8)
        texts = drive(g, idle, taps=600)
        assert said(texts, 'one degree short of scalding') and g.u16(hp_at) == full, (texts, g.u16(hp_at), full)
        shot('ember_spa')
        walk_to(g, 13, 35)
        enter(K.KEY_DOWN, ROAD)
        print('ok  KINDLE ROAD with SURF: both signs; EMBER SPA opens, its pool heals the party, and the door leads back out', flush=True)

        road_to_ember()
        assert weather(WEATHER_DROUGHT) == WEATHER_DROUGHT
        g.frame(120)
        shot('mt_ember')
        walk_to(g, 29, 46)
        texts = face_talk(K.KEY_UP)
        assert said(texts, 'take the steps east of here') and said(texts, 'summit trail'), texts
        assert not reachable(14, 24) and not reachable(14, 26), 'summit cave reachable from the foot of the mountain'
        print('ok  MT. EMBER: harsh sunlight; the hiker points up the east steps; no walking route to the summit cave', flush=True)

        ember_to_ruby()
        walk_to(g, 1, 2)
        enter(K.KEY_UP, RUBY % 'B1F')
        walk_to(g, 6, 2)
        enter(K.KEY_UP, RUBY % 'B2F')
        walk_to(g, 8, 3)
        before = boulders()
        texts = strength(K.KEY_RIGHT)
        for _ in range(3):
            g.tap(K.KEY_RIGHT, hold=20, wait=30)
        assert boulders() == before and here(g) == (8, 3), ('boulder moved without STRENGTH', texts)
        assert not g.flag('FLAG_SYS_USE_STRENGTH') and not reachable(14, 8), texts
        shot('ruby_path_no_strength')
        # ...and all the way home on foot.
        walk_to(g, 2, 7)
        enter(K.KEY_LEFT, RUBY % 'B1F')
        walk_to(g, 8, 21)
        enter(K.KEY_RIGHT, RUBY % '1F')
        walk_to(g, 22, 16)
        enter(K.KEY_DOWN, EMBER)
        walk_to(g, 28, 47)
        enter(K.KEY_DOWN, ROAD)
        road_to_town()
        town_to_harbor()
        sail_back()
        print('ok  no STRENGTH: Ruby Path 1F and B1F need no field move, the first B2F boulder will not budge, and the '
              'player walks B2F -> B1F -> 1F -> MT. EMBER -> KINDLE ROAD -> ONE ISLAND -> harbor and sails home', flush=True)

    # ---- the sealed summit and MOLTRES ------------------------------------
    if 'summit' in stages:
        g.warp(EMBER, 14, 26)
        settle(g)
        texts = face_talk(K.KEY_UP)
        assert said(texts, 'Fresh rockfall has buried the cave mouth'), texts
        for _ in range(3):
            g.tap(K.KEY_UP, hold=17, wait=8)
        assert here(g) == (14, 26) and not reachable(14, 24), g.describe()
        shot('rockfall')
        for name, spot in (('MtEmber_Summit_Frlg', (9, 14)), ('MtEmber_SummitPath_1F_Frlg', (2, 14)),
                           ('MtEmber_SummitPath_2F_Frlg', (8, 38)), ('MtEmber_SummitPath_3F_Frlg', (3, 4))):
            g.warp(name, *spot)
            settle(g)
            g.frame(60)
            data = json.loads((ROOT / f'data/maps/{name}/map.json').read_text())
            assert object_tiles(g) <= {(o['x'], o['y']) for o in data['object_events']}, (name, object_tiles(g))   # only on-screen objects spawn
            assert all('BOULDER' in o['graphics_id'] or 'ROCK' in o['graphics_id'] for o in data['object_events']), name
        g.warp('MtEmber_Summit_Frlg', 9, 8)
        settle(g)
        assert (9, 6) not in object_tiles(g)
        walk_to(g, 9, 6)
        assert not in_battle(g), ('something still stands on the summit', g.describe())
        shot('summit_empty')
        print('ok  summit: the rockfall seals the only way up; behind it the summit maps hold boulders and rocks only, '
              "and MOLTRES's perch (9,6) is empty ground", flush=True)

    # ---- wild tables: a real encounter on the Ruby Path --------------------
    if 'wild' in stages:
        from test_sudowoodo_v1 import fight as fight_wild
        wild = json.loads((ROOT / 'src/data/wild_encounters.json').read_text())
        table = next(e for grp in wild['wild_encounter_groups'] for e in grp.get('encounters', [])
                     if e['base_label'] == 'gPoxPgGroudonRubyPath1F_Morning')['land_mons']['mons']
        legal = {(const(m['species'], 'species.h'), l) for m in table for l in range(m['min_level'], m['max_level'] + 1)}
        g.warp(RUBY % '1F', 12, 8)
        settle(g)
        g.write(g.syms['sWildEncountersDisabled'], 0)
        for _ in range(400):
            g.tap(K.KEY_LEFT if here(g)[0] > 8 else K.KEY_RIGHT, hold=17, wait=4)
            if in_battle(g):
                break
        assert in_battle(g), 'no wild encounter in 400 steps on Ruby Path 1F'
        assert wait_for_battle(g)
        mon = battle_mon(g, 1)
        assert (mon['species'], mon['level']) in legal, mon
        fight_wild(g, 'run')
        settle_overworld(g)
        g.write(g.syms['sWildEncountersDisabled'], 1)
        g.write(g.syms['gBattleTypeFlags'], 0, 4)
        print(f"ok  wild: Ruby Path 1F rolled species {mon['species']} at Lv. {mon['level']}, in its Lv. 60-68 table", flush=True)

    # ---- STRENGTH: down the Ruby Path to GROUDON ---------------------------
    if 'groudon' in stages:
        from pox_fixtures import finish_trainer
        from test_sudowoodo_v1 import talk as talk_battle, drain
        item('SURF_KEY') if bag(g, const('ITEM_SURF_KEY', 'items.h')) == 0 else None
        item('STRENGTH_KEY')
        g.test_water = True
        if 'nostrength' in stages:
            sail_out()
            harbor_to_town()
            town_to_road()
            road_to_ember()
        else:
            g.warp(EMBER, 28, 47)
            settle(g)
        ember_to_ruby()
        walk_to(g, 1, 2)
        enter(K.KEY_UP, RUBY % 'B1F')
        walk_to(g, 6, 2)
        enter(K.KEY_UP, RUBY % 'B2F')
        # B2F: three boulders.
        walk_to(g, 8, 3)
        texts = strength(K.KEY_RIGHT)
        assert g.flag('FLAG_SYS_USE_STRENGTH'), texts
        shove(K.KEY_RIGHT, (9, 3), (11, 3))
        walk_to(g, 11, 5)
        shove(K.KEY_RIGHT, (12, 5), (13, 5))
        walk_to(g, 12, 3)
        shove(K.KEY_UP, (12, 2), (12, 1))
        shot('ruby_path_b2f')
        walk_to(g, 14, 9)
        enter(K.KEY_LEFT, RUBY % 'B3F')
        # B3F: one boulder aside, one along the long corridor.
        walk_to(g, 9, 4)
        strength(K.KEY_RIGHT)
        assert g.flag('FLAG_SYS_USE_STRENGTH')
        shove(K.KEY_RIGHT, (10, 4), (11, 4))
        walk_to(g, 11, 3)
        shove(K.KEY_DOWN, (11, 4), (11, 5))
        walk_to(g, 16, 13)
        shove(K.KEY_LEFT, (15, 13), (6, 13))
        shot('ruby_path_b3f')
        walk_to(g, 5, 18)
        enter(K.KEY_DOWN, RUBY % 'B4F')
        walk_to(g, 4, 8)
        g.tap(K.KEY_UP, hold=2, wait=10)
        g.tap(K.KEY_A, hold=2, wait=40)
        shot('ruby_path_b4f_braille')
        for _ in range(6):
            g.tap(K.KEY_B, hold=2, wait=20)
        settle(g)
        walk_to(g, 14, 13)
        enter(K.KEY_DOWN, RUBY % 'B5F')
        assert here(g) == (11, 7), g.describe()
        print('ok  STRENGTH: Ruby Path 1F -> B1F -> B2F (3 boulders) -> B3F (2 boulders) -> B4F -> B5F walked and pushed', flush=True)

        chamber = RUBY % 'B5F'

        def reenter():
            g.write(g.syms['gBattleTypeFlags'], 0, 4)
            walk_to(g, 10, 7)
            enter(K.KEY_RIGHT, RUBY % 'B4F')
            walk_to(g, 14, 13)
            enter(K.KEY_DOWN, chamber)

        def groudon_there():
            return (7, 7) in object_tiles(g)

        def wake():
            g.write(g.syms['gBattleTypeFlags'], 0, 4)     # stale after a battle; the walker reads it
            walk_to(g, 7, 8)
            result = talk_battle(g, K.KEY_UP, max_taps=400)
            return result

        def foe():
            assert wait_for_battle(g), 'battle never reached the action menu'
            return battle_mon(g, 1)

        assert groudon_there() and len(object_tiles(g)) == 1, object_tiles(g)
        g.frame(60)
        shot('chamber_asleep')
        walk_to(g, 7, 3)
        texts = face_talk(K.KEY_UP)
        assert said(texts, 'IT RAISED THE LAND') and said(texts, 'ONLY ITS OWN RED LIGHT MAY WAKE IT'), texts
        shot('inscription')
        take('RED_ORB')
        result = wake()
        assert not result['battle'] and said(result['text'], 'Nothing in the BAG seems able to wake it'), result
        assert groudon_there() and not g.flag(GONE) and not g.flag(CAUGHT)
        item('RED_ORB')
        print('ok  chamber: the inscription tells of GROUDON raising the land; without the RED ORB it sleeps on', flush=True)

        # 1. Wake it and black out: neither flag, back on the mainland.
        # (Five in the party, so a caught GROUDON lands in it and can be counted.)
        stride = g.sizes['gParties'] // 24
        for i in range(stride):                # the fixture's surfer (SUICUNE, slot 5) takes slot 4
            g.write(g.syms['gParties'] + 4 * stride + i, g.u8(g.syms['gParties'] + 5 * stride + i))
            g.write(g.syms['gParties'] + 5 * stride + i, 0)
        native(g, 'CalculatePlayerPartyCount')
        party = g.u8(g.syms['gPartiesCount'])
        assert party == 5, party
        result = wake()
        assert result['battle'] and said(result['text'], 'The RED ORB is hot through the BAG') and said(result['text'], 'opened its eyes'), result
        mon = foe()
        assert mon['species'] == GROUDON and mon['level'] == 100, mon
        names = ('REST', 'FISSURE', 'SOLAR_BEAM', 'ERUPTION')     # the Gen 3 Lv. 100 level-up set
        assert mon['moves'] == [const('MOVE_' + n, 'moves.h') for n in names], mon['moves']
        moves = '/'.join(names)
        g.frame(30)
        shot('battle')
        assert bag(g, RED_ORB) == 1
        print(f"ok  the RED ORB (kept, x{bag(g, RED_ORB)}) wakes GROUDON: wild battle, species {mon['species']} (not a Primal form), "
              f"level {mon['level']}, moves {moves}", flush=True)
        finish_trainer(g, False)
        settle(g)
        assert not g.flag(GONE) and not g.flag(CAUGHT), 'a blackout must leave GROUDON where it is'
        assert not any(at(g, name) for name in OWNED), ('blackout stayed on the island', g.describe())
        print(f'ok  blackout: neither flag set, the player wakes at the last mainland heal location ({g.describe()})', flush=True)
        native(g, 'HealPlayerParty')

        # 2. Still there; run: GONE.
        g.warp(chamber, 11, 7)
        settle(g)
        assert groudon_there()
        result = wake()
        assert result['battle'], result
        mon = foe()
        assert mon['species'] == GROUDON and mon['level'] == 100, mon
        fight(g, 'run')
        texts = drive(g, lambda g: idle(g) and in_overworld(g), taps=900)
        g.frame(60)
        assert g.flag(GONE) and not g.flag(CAUGHT), 'running must set GONE only'
        assert said(texts, 'GROUDON sank back into the rock') and said(texts, 'HALL OF FAME'), texts
        assert not object_tiles(g), ('GROUDON still in the chamber', object_tiles(g))
        shot('chamber_empty')
        reenter()
        assert not object_tiles(g)
        result = wake()
        assert not result['battle'] and not result['dialogue'], ('the bare dais still answers', result)
        print('ok  ran: GONE set, GROUDON sinks away with a pointer to the HALL OF FAME, the chamber is empty on re-entry', flush=True)

        # 3. Hall of Fame respawn; win: GONE again.
        g.run('PoxPostgame_Respawn')
        assert not g.flag(GONE)
        reenter()
        assert groudon_there() and len(object_tiles(g)) == 1, object_tiles(g)
        result = wake()
        assert result['battle'], result
        mon = foe()
        assert mon['species'] == GROUDON and mon['level'] == 100, mon
        finish_trainer(g, True)
        texts = drive(g, lambda g: idle(g) and in_overworld(g), taps=900)
        assert g.flag(GONE) and not g.flag(CAUGHT), 'winning must set GONE only'
        assert not object_tiles(g)
        print('ok  PoxPostgame_Respawn brings it back at Lv. 100; defeating it sets GONE and hides it again', flush=True)

        # 4. Respawn by clearing the flag; catch: CAUGHT for good.
        g.flag(GONE, False)
        reenter()
        assert groudon_there() and len(object_tiles(g)) == 1
        take('POKE_BALL', 20)
        item('MASTER_BALL')
        result = wake()
        assert result['battle'], result
        mon = foe()
        assert mon['species'] == GROUDON and mon['level'] == 100, mon
        assert throw_ball(g, POCKET_BALLS) == 1, 'MASTER BALL not thrown'
        for _ in range(3000):
            if in_overworld(g) and g.flag(CAUGHT):
                break
            g.tap(K.KEY_B, hold=2, wait=10)
        assert g.u8(g.syms['gBattleOutcome']) == 7, g.u8(g.syms['gBattleOutcome'])
        texts = drive(g, lambda g: idle(g) and in_overworld(g), taps=900)
        g.frame(60)
        assert g.flag(CAUGHT) and not g.flag(GONE), 'catching must set CAUGHT only'
        assert not object_tiles(g) and bag(g, RED_ORB) == 1
        stride = g.sizes['gParties'] // 24
        species = [g.box_species(g.syms['gParties'] + i * stride) for i in range(g.u8(g.syms['gPartiesCount']))]
        assert g.u8(g.syms['gPartiesCount']) == party + 1 and species.count(GROUDON) == 1, (party, species)
        shot('chamber_caught')
        print(f'ok  caught: CAUGHT set, GONE clear, one GROUDON in the party ({party} -> {party + 1}), the chamber is empty, '
              'the RED ORB is still in the BAG', flush=True)

        save_reload(g)
        g.test_water = True
        g.write(g.syms['sWildEncountersDisabled'], 1)     # the fixture's setting is RAM, lost on reset
        assert g.flag(CAUGHT) and at(g, chamber) and not object_tiles(g), g.describe()
        g.run('PoxPostgame_Respawn')
        reenter()
        assert g.flag(CAUGHT) and not object_tiles(g), 'a caught GROUDON came back'
        result = wake()
        assert not result['battle'] and not result['dialogue'], ('the bare dais still answers', result)
        print('ok  after save/Continue and another PoxPostgame_Respawn the chamber stays empty: caught is for good', flush=True)

        # 5. Home by the stairs loop; the weather has broken.
        g.write(g.syms['gBattleTypeFlags'], 0, 4)
        walk_to(g, 10, 7)
        enter(K.KEY_RIGHT, RUBY % 'B4F')
        walk_to(g, 4, 3)
        enter(K.KEY_UP, RUBY % 'B3F')
        walk_to(g, 14, 13)
        strength(K.KEY_RIGHT)
        shove(K.KEY_RIGHT, (15, 13), (18, 13))
        walk_to(g, 27, 8)
        shove(K.KEY_RIGHT, (28, 8), (29, 8))
        walk_to(g, 27, 12)
        shove(K.KEY_LEFT, (26, 12), (25, 12))
        walk_to(g, 20, 19)
        enter(K.KEY_LEFT, RUBY % 'B1F_Stairs')
        walk_to(g, 2, 5)
        enter(K.KEY_LEFT, RUBY % 'B2F_Stairs')
        walk_to(g, 2, 4)
        enter(K.KEY_LEFT, RUBY % '1F')
        walk_to(g, 22, 16)
        enter(K.KEY_DOWN, EMBER)
        g.frame(300)
        assert weather() != WEATHER_DROUGHT, weather()
        shot('mt_ember_after')
        walk_to(g, 29, 46)
        assert said(face_talk(K.KEY_UP), "The shaking's stopped"), 'hiker after'
        walk_to(g, 28, 47)
        enter(K.KEY_DOWN, ROAD)
        assert weather() != WEATHER_DROUGHT, weather()
        road_to_town()
        g.frame(300)
        assert weather() == 2, weather()     # WEATHER_SUNNY, the map's own
        shot('town_after')
        walk_to(g, 16, 13)
        assert said(face_talk(K.KEY_UP), 'It rained in the night'), 'old man after'
        town_to_harbor()
        sail_back()
        texts = stone()
        assert said(texts, 'GROUDON, asleep in a POKé BALL') or said(texts, 'My records will need a new last page'), texts
        print('ok  way home by the B3F stairs loop; with GROUDON caught the harsh sunlight is gone from MT. EMBER, '
              'KINDLE ROAD and ONE ISLAND, the islanders and MR. STONE say so, and the ferry sails back', flush=True)

    return g


if __name__ == '__main__':
    stages = sys.argv[1:] or ['quest', 'island', 'nosurf', 'nostrength', 'summit', 'wild', 'groudon']
    static_checks()
    try:
        emulator(stages)
    except BaseException:
        if g is not None:
            SHOTS.mkdir(parents=True, exist_ok=True)
            g.fb.to_pil().convert('RGB').save(SHOTS / 'postgame_groudon_failure.png')
            print('FAILED at', g.describe(), 'text:', g.text(), flush=True)
            from test_sudowoodo_v1 import bag as _bag, const as _const, context as _context
            stride = g.sizes['gParties'] // 24
            print('surf key', _bag(g, _const('ITEM_SURF_KEY', 'items.h')), 'ctx', _context(g), 'party hp',
                  [g.u16(g.syms['gParties'] + (i + 1) * stride - 14) for i in range(6)],
                  'avatar flags', g.u8(g.syms['gPlayerAvatar']), flush=True)
        raise
