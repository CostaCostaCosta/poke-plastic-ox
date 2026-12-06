"""Postgame Groudon questline: The Awakening of the Land
(plastic_ox/alpha/POSTGAME_LEGENDARIES.md).

MR. POKeMON's RED ORB (tournament.py, round 4) goes to MR. STONE and then to
the Weather Institute, whose authorisation (FLAG_POX_PG_ONE_ISLAND_AUTH,
weather_institute.py) puts ONE ISLAND on the ferry chart (ferry.py). This
module owns the island itself:

* One Island, its harbor, houses, Pokemon Center and Treasure Beach, Kindle
  Road, Ember Spa and Mt. Ember (all FRLG donor maps) are stripped of the
  Sevii plot (BILL, CELIO, the Rockets, the RUBY, donor trainers, the move
  tutor, HM06) and re-voiced. Item balls go too: their FRLG hide flags are 0
  in this tree, so they would never stay taken.
* The outdoor maps burn under WEATHER_DROUGHT until GROUDON is caught.
* The summit trail is under a rockfall and the vanilla MOLTRES is removed
  (Plastic Ox's MOLTRES lives on the Tin Tower roof, tin_tower.py).
* GROUDON sleeps in the deepest Ruby Path chamber (where the RUBY sat). The
  RED ORB wakes it for a Lv. 100 battle on the contract flags.

None of these maps was in the Emerald build before: install() sets their
region to REGION_HOENN (mapjson drops other regions' maps) and the .inc
includes their scripts.inc. Their FRLG layouts also need
"include_in_versions": ["emerald"] in data/layouts/layouts.json, which is
integration's file: enable_layouts() / `--enable-layouts` does that and
install() does not. The three tilesets are opted in by hand in
src/data/tilesets/{headers,metatiles,graphics}.h.

Called by postgame.install, which also includes the .inc. Idempotent.
"""
import json
import textwrap

INC = 'data/scripts/plastic_ox_postgame_groudon.inc'
P = 'PoxPgGroudon_'
CAUGHT, GONE = 'FLAG_POX_PG_CAUGHT_GROUDON', 'FLAG_POX_PG_GONE_GROUDON'
HIDE_ASLEEP, HIDE_AWAKE = 'FLAG_TEMP_1', 'FLAG_TEMP_2'   # Ruby Path B5F only
LEVEL = 100
CHAMBER = 'MtEmber_RubyPath_B5F_Frlg'
GROUDON_XY = (7, 7)            # on the dais where the RUBY sat (a solid tile)
ROCKFALL_XY = (14, 25)         # the only tile that reaches the summit cave mouth (14,24)
MAPS = ['OneIsland_Frlg', 'OneIsland_Harbor_Frlg', 'OneIsland_House1_Frlg', 'OneIsland_House2_Frlg',
        'OneIsland_PokemonCenter_1F_Frlg', 'OneIsland_PokemonCenter_2F_Frlg', 'OneIsland_TreasureBeach_Frlg',
        'OneIsland_KindleRoad_Frlg', 'OneIsland_KindleRoad_EmberSpa_Frlg', 'MtEmber_Exterior_Frlg',
        'MtEmber_Summit_Frlg', 'MtEmber_SummitPath_1F_Frlg', 'MtEmber_SummitPath_2F_Frlg', 'MtEmber_SummitPath_3F_Frlg',
        'MtEmber_RubyPath_1F_Frlg', 'MtEmber_RubyPath_B1F_Frlg', 'MtEmber_RubyPath_B1F_Stairs_Frlg',
        'MtEmber_RubyPath_B2F_Frlg', 'MtEmber_RubyPath_B2F_Stairs_Frlg', 'MtEmber_RubyPath_B3F_Frlg',
        'MtEmber_RubyPath_B4F_Frlg', 'MtEmber_RubyPath_B5F_Frlg']

# NPC lines. 'A|B' pages; a tuple is (until GROUDON is caught, afterwards).
NPCS = {
    'TownOldMan': ("The well went dry the week the mountain started to hum. We carry water up from the harbor now.|If the heat is what brought you, MT. EMBER stands at the far end of KINDLE ROAD, east of town. Part of the road is under the sea, so bring something that can SURF.",
                   "It rained in the night. First rain since spring, and the well is filling.|KINDLE ROAD still runs east to MT. EMBER, if you want to see where the heat used to come from."),
    'TownBaldingMan': ("My grandmother said this island wasn't here until something under it stood up.|I took that for a children's story. Then the tide pools boiled.",
                       "My grandmother said this island wasn't here until something under it stood up.|The tide pools have gone cold again. I think she'd have liked to be told she was right."),
    'House1OldMan': "From this window you can watch MT. EMBER. It used to smoke a little on clear days. This year it has glowed at night.",
    'House1OldWoman': "The old people say GROUDON pushed this land up out of the seabed, grew tired, and lay down inside the mountain to sleep.|Nobody ever said what happens when it turns over.",
    'House2Lass': "My tomato plants went from seedlings to compost in four days. I stopped watering. It only made steam.",
    'CenterBoy': "The road burned my feet right through my sandals. I'm staying in here until it's winter.",
    'CenterHiker': "I came to climb MT. EMBER. The summit trail is under a rockfall, so that's that.|There is a cave on the east face, up the steps from the foot of the mountain. The heat rolls out of it like an oven door left open.",
    'CenterGirl': "The nurse says heatstroke isn't a status condition. My MACHOP disagrees.",
    'BeachBoy': ("Things wash up on this beach. Pearls, bottle glass, once a whole boot.|The sand's too hot to dig this year. I just look.",
                 "Things wash up on this beach. Pearls, bottle glass, once a whole boot.|The sand's cool enough to dig again. Try near the rocks."),
    'SpaOldMan': "Forty years I've soaked here and it has never run this hot. Good for the joints. Bad for staying awake.",
    'SpaOldWoman': "This spring comes up from under MT. EMBER. Whatever warms the mountain warms my bath, and I'm not complaining yet.",
    'EmberHiker': ("The ground's been shaking since spring. It brought the whole summit trail down in one go.|If it's the heat you're after, take the steps east of here. The cave at the top of them wasn't open last year.",
                   "The shaking's stopped. I slept a whole night through for the first time since spring.|The summit trail's still buried, mind."),
}
SIGNS = {
    'TownSign': "ONE ISLAND|Harbor: south. KINDLE ROAD: east.",
    'CenterSign': "ONE ISLAND POKéMON CENTER|Shade and cold water inside.",
    'CenterMachine': "A link terminal for the island's PC network. The screen reads:|NO CARRIER. CABINET TEMPERATURE HIGH.",
    'RoadSign': "KINDLE ROAD|North: EMBER SPA and MT. EMBER.",
    'SpaSign': "EMBER SPA|Water straight from the mountain. Test it with a toe first.",
    'Rockfall': "Fresh rockfall has buried the cave mouth. The summit trail is closed.",
    'Inscription': "Rows of dots are cut into the rock. Below them, in a later hand, someone carved words:|IT RAISED THE LAND, AND THE LAND MADE IT TIRED. IT SLEEPS UNDER THE FIRE. ONLY ITS OWN RED LIGHT MAY WAKE IT.",
}
LINES = {
    'SpaHeal': "The water is one degree short of scalding. {PLAYER} and the POKéMON came out fully rested.",
    'Asleep': "A vast shape lies folded into the rock, asleep. The heat coming off it is steady, like a kiln.|Nothing in the BAG seems able to wake it.",
    'OrbGlows': "The RED ORB is hot through the BAG. Its light climbs the chamber walls.",
    'Wakes': "The rock is breathing. GROUDON has opened its eyes.",
    'Caught': "The chamber is cooling. Somewhere above, the wind has turned to come off the sea.",
    'Gone': "GROUDON sank back into the rock and the RED ORB went dull.|They say old things stir again each time a CHAMPION enters the HALL OF FAME.",
}

WILD_ANCHOR = 'gPoxDragonsDenCavern_Night'


def mons(*rows):
    return [dict(min_level=lo, max_level=hi, species='SPECIES_' + s) for s, lo, hi in rows]


# Lv. 55-68 fire, ground and rock species from Gen 1-3. (map, label, fields)
COAST_WATER = mons(('CORSOLA', 55, 60), ('CORSOLA', 58, 62), ('RELICANTH', 58, 62), ('CORSOLA', 60, 64), ('RELICANTH', 60, 65))
RUBY_LAND = mons(('SLUGMA', 60, 62), ('GRAVELER', 60, 62), ('MAGCARGO', 62, 64), ('RHYHORN', 60, 62), ('GRAVELER', 62, 64),
                 ('TORKOAL', 62, 64), ('ONIX', 62, 64), ('LAIRON', 62, 64), ('RHYDON', 64, 66), ('MAGCARGO', 64, 66),
                 ('RHYDON', 66, 68), ('CAMERUPT', 66, 68))
RUBY_SMASH = mons(('GEODUDE', 55, 60), ('GRAVELER', 60, 64), ('SLUGMA', 58, 62), ('MAGCARGO', 62, 66), ('NOSEPASS', 60, 64))
WILD = [
    ('MAP_ONE_ISLAND_TREASURE_BEACH', 'TreasureBeach', dict(
        land_mons=(14, mons(('SANDSHREW', 55, 57), ('TRAPINCH', 55, 57), ('SANDSLASH', 58, 60), ('BALTOY', 56, 58), ('SANDSLASH', 60, 62),
                            ('VIBRAVA', 58, 60), ('BALTOY', 58, 60), ('CLAYDOL', 60, 62), ('VIBRAVA', 60, 62), ('CLAYDOL', 62, 64),
                            ('MAROWAK', 62, 64), ('MAROWAK', 64, 66))),
        water_mons=(4, COAST_WATER))),
    ('MAP_ONE_ISLAND_KINDLE_ROAD', 'KindleRoad', dict(
        land_mons=(14, mons(('PONYTA', 56, 58), ('GEODUDE', 55, 57), ('NUMEL', 56, 58), ('PONYTA', 58, 60), ('GRAVELER', 58, 60),
                            ('SLUGMA', 56, 58), ('RAPIDASH', 60, 62), ('SANDSLASH', 58, 60), ('CAMERUPT', 60, 62), ('RAPIDASH', 62, 64),
                            ('GROWLITHE', 60, 62), ('MAGMAR', 62, 64))),
        water_mons=(4, COAST_WATER),
        rock_smash_mons=(20, RUBY_SMASH))),
    ('MAP_MT_EMBER_EXTERIOR', 'MtEmberExterior', dict(
        land_mons=(14, mons(('PONYTA', 58, 60), ('SLUGMA', 58, 60), ('NUMEL', 58, 60), ('RAPIDASH', 60, 62), ('MAGCARGO', 60, 62),
                            ('VULPIX', 58, 60), ('CAMERUPT', 62, 64), ('HOUNDOUR', 58, 60), ('TORKOAL', 62, 64), ('HOUNDOOM', 62, 64),
                            ('MAGMAR', 64, 66), ('MAGMAR', 66, 68))),
        rock_smash_mons=(20, RUBY_SMASH))),
] + [(f'MAP_MT_EMBER_RUBY_PATH_{floor}', 'RubyPath' + floor.title().replace('_', ''),
      dict(land_mons=(7, RUBY_LAND), rock_smash_mons=(20, RUBY_SMASH)))
     for floor in ('1F', 'B1F', 'B2F', 'B3F', 'B1F_STAIRS', 'B2F_STAIRS')]


def text(label, body):
    pages = []
    for paragraph in body.split('|'):
        lines = textwrap.wrap(paragraph, 34)
        pages.append(lines[0] + ''.join(('\\n' if i == 0 else '\\l') + line for i, line in enumerate(lines[1:])))
    return f'{P}Text_{label}::\n\t.string "' + '\\p'.join(pages) + '$"\n'


def scripts():
    out = f'''@ Postgame Groudon questline: The Awakening of the Land.
@ Generated by plastic_ox/alpha/postgame_groudon.py.

@ The island's FRLG maps are in the Emerald build (region REGION_HOENN in
@ their map.json), so their map scripts are compiled here: data/event_scripts.s
@ only includes them for an FRLG build.
.if !IS_FRLG
''' + ''.join(f'\t.include "data/maps/{name}/scripts.inc"\n' for name in MAPS) + f'''.endif

@ One Island's outdoor maps: harsh sunlight until GROUDON is caught.
{P}OutdoorTransition::
	call {P}Weather
	end

{P}Weather::
	goto_if_set {CAUGHT}, {P}Return
	setweather WEATHER_DROUGHT
{P}Return::
	return

@ Mt. Ember: the same weather, and the Ruby Path mouth at (42,39) stands open
@ (FRLG opens it during the Sevii plot).
{P}EmberOnLoad::
	setmetatile 42, 39, METATILE_MtEmber_CaveEntrance, FALSE
	end

@ Ember Spa: the pool still heals, once per visit (VAR_TEMP_1).
{P}SpaHeal::
	lockall
	fadescreen FADE_TO_WHITE
	special HealPlayerParty
	fadescreen FADE_FROM_WHITE
	msgbox {P}Text_SpaHeal, MSGBOX_DEFAULT
	setvar VAR_TEMP_1, 1
	releaseall
	end

@ Ruby Path B5F. The sleeping GROUDON ({HIDE_ASLEEP}) is there iff neither
@ {CAUGHT} nor {GONE} is set; the woken one ({HIDE_AWAKE}) only exists
@ between the RED ORB's light and the end of the battle.
{P}ChamberTransition::
	setflag {HIDE_AWAKE}
	goto_if_set {CAUGHT}, {P}ChamberEmpty
	goto_if_set {GONE}, {P}ChamberEmpty
	end
{P}ChamberEmpty::
	setflag {HIDE_ASLEEP}
	end

{P}Groudon::
	lockall
	checkitem ITEM_RED_ORB
	goto_if_eq VAR_RESULT, FALSE, {P}GroudonAsleep
	msgbox {P}Text_OrbGlows, MSGBOX_DEFAULT
	closemessage
	fadeoutbgm 1
	setvar VAR_0x8004, 1
	setvar VAR_0x8005, 1
	setvar VAR_0x8006, 8
	setvar VAR_0x8007, 5
	special ShakeCamera
	waitstate
	fadescreenspeed FADE_TO_WHITE, 2
	removeobject LOCALID_POX_PG_GROUDON_ASLEEP
	addobject LOCALID_POX_PG_GROUDON
	fadescreenspeed FADE_FROM_WHITE, 2
	waitse
	playmoncry SPECIES_GROUDON, CRY_MODE_ENCOUNTER
	msgbox {P}Text_Wakes, MSGBOX_DEFAULT
	waitmoncry
	closemessage
	setwildbattle SPECIES_GROUDON, {LEVEL}
	special BattleSetup_StartLegendaryBattle
	pox_pg_battle_result {CAUGHT}, {GONE}
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, {P}GroudonCaught
	goto_if_set {GONE}, {P}GroudonGone
	releaseall
	end
{P}GroudonAsleep::
	msgbox {P}Text_Asleep, MSGBOX_DEFAULT
	releaseall
	end
{P}GroudonCaught::
	call {P}GroudonLeaves
	msgbox {P}Text_Caught, MSGBOX_DEFAULT
	releaseall
	end
{P}GroudonGone::
	call {P}GroudonLeaves
	msgbox {P}Text_Gone, MSGBOX_DEFAULT
	releaseall
	end
{P}GroudonLeaves::
	fadescreenswapbuffers FADE_TO_BLACK
	removeobject LOCALID_POX_PG_GROUDON
	fadescreenswapbuffers FADE_FROM_BLACK
	return

'''
    out += f'''{P}Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end

'''
    for label, body in NPCS.items():
        if isinstance(body, tuple):
            out += f'''{P}{label}::
	goto_if_set {CAUGHT}, {P}{label}After
	msgbox {P}Text_{label}, MSGBOX_NPC
	end
{P}{label}After::
	msgbox {P}Text_{label}After, MSGBOX_NPC
	end

'''
        else:
            out += f'{P}{label}::\n\tmsgbox {P}Text_{label}, MSGBOX_NPC\n\tend\n\n'
    for label in SIGNS:
        out += f'{P}{label}::\n\tmsgbox {P}Text_{label}, MSGBOX_SIGN\n\tend\n\n'
    for label, body in NPCS.items():
        if isinstance(body, tuple):
            out += text(label, body[0]) + '\n' + text(label + 'After', body[1]) + '\n'
        else:
            out += text(label, body) + '\n'
    for label, body in {**SIGNS, **LINES}.items():
        out += text(label, body) + '\n'
    return out


def header(name, *map_scripts):
    return f'{name}_MapScripts::\n' + ''.join(f'\tmap_script {kind}, {label}\n' for kind, label in map_scripts) + '\t.byte 0\n'


def obj(gfx, x, y, script, flag='0', local_id=None, elevation=3, movement='MOVEMENT_TYPE_FACE_DOWN'):
    o = dict(graphics_id='OBJ_EVENT_GFX_' + gfx, x=x, y=y, elevation=elevation, movement_type=movement,
             movement_range_x=0, movement_range_y=0, trainer_type='TRAINER_TYPE_NONE',
             trainer_sight_or_berry_tree_id='0', script=script, flag=flag)
    return dict(local_id=local_id, **o) if local_id else o


def sign(x, y, script, facing='BG_EVENT_PLAYER_FACING_ANY'):
    return dict(type='sign', x=x, y=y, elevation=0, player_facing_dir=facing, script=script)


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    def keep(data, people, obstacles=()):
        """Keep the people at the given tiles (re-scripted, as plain NPCs) and
        the obstacles with the given scripts; drop every other object."""
        kept = []
        for o in data['object_events']:
            at = (o['x'], o['y'])
            if at in people and 'GROUDON' not in o['graphics_id'] and o['script'] not in obstacles:
                o.update(script=P + people[at], flag='0', trainer_type='TRAINER_TYPE_NONE',
                         trainer_sight_or_berry_tree_id='0')
                if 'WANDER' in o['movement_type']:      # nobody strays into a one-tile lane
                    o['movement_type'] = 'MOVEMENT_TYPE_LOOK_AROUND'
                kept.append(o)
            elif o['script'] in obstacles:
                kept.append(o)
        missing = set(people) - {(o['x'], o['y']) for o in kept}
        if missing:
            raise SystemExit(f"{data['id']}: no object at {sorted(missing)}")
        data['object_events'] = kept

    def resign(data, signs):
        """Point the signs at the given tiles at our scripts; other bg events stay."""
        for b in data['bg_events']:
            if b['type'] == 'sign' and (b['x'], b['y']) in signs:
                b['script'] = P + signs[(b['x'], b['y'])]
        missing = set(signs) - {(b['x'], b['y']) for b in data['bg_events'] if b['type'] == 'sign'}
        if missing:
            raise SystemExit(f"{data['id']}: no sign at {sorted(missing)}")

    def scripts_inc(name, *map_scripts):
        put(f'data/maps/{name}/scripts.inc', header(name, *map_scripts))

    weather = ('MAP_SCRIPT_ON_TRANSITION', P + 'OutdoorTransition')
    rocks = ('EventScript_RockSmash', 'EventScript_StrengthBoulder')

    # --- One Island: town, harbor, houses, Pokemon Center ---
    town = load('OneIsland_Frlg')
    keep(town, {(16, 12): 'TownOldMan', (13, 9): 'TownBaldingMan'})
    resign(town, {(14, 13): 'TownSign', (15, 6): 'CenterSign'})
    save('OneIsland_Frlg', town)
    scripts_inc('OneIsland_Frlg', weather)

    # The sailor's script belongs to postgame.py; only the donor arrival scene goes.
    scripts_inc('OneIsland_Harbor_Frlg')

    house = load('OneIsland_House1_Frlg')
    keep(house, {(4, 5): 'House1OldMan', (7, 5): 'House1OldWoman'})
    save('OneIsland_House1_Frlg', house)
    scripts_inc('OneIsland_House1_Frlg')
    house = load('OneIsland_House2_Frlg')
    keep(house, {(9, 4): 'House2Lass'})
    save('OneIsland_House2_Frlg', house)
    scripts_inc('OneIsland_House2_Frlg')

    # No setrespawn: a blackout returns to the last mainland heal location.
    center = load('OneIsland_PokemonCenter_1F_Frlg')
    nurse = [o for o in center['object_events'] if o.get('local_id') == 'LOCALID_ONE_ISLAND_NURSE']
    keep(center, {(6, 8): 'CenterBoy', (3, 7): 'CenterHiker', (7, 4): 'CenterGirl'})
    nurse[0]['script'] = P + 'Nurse'
    center['object_events'] = nurse + center['object_events']
    center['coord_events'] = []
    for b in center['bg_events']:
        b['script'] = P + 'CenterMachine'
    save('OneIsland_PokemonCenter_1F_Frlg', center)
    scripts_inc('OneIsland_PokemonCenter_1F_Frlg', ('MAP_SCRIPT_ON_RESUME', 'CableClub_OnResume'))

    # --- Treasure Beach: the beachcomber stays, the swimmer goes ---
    beach = load('OneIsland_TreasureBeach_Frlg')
    keep(beach, {(13, 20): 'BeachBoy'})
    save('OneIsland_TreasureBeach_Frlg', beach)
    scripts_inc('OneIsland_TreasureBeach_Frlg', weather)

    # --- Kindle Road and Ember Spa ---
    road = load('OneIsland_KindleRoad_Frlg')
    keep(road, {}, rocks)
    resign(road, {(8, 115): 'RoadSign', (13, 59): 'SpaSign'})
    save('OneIsland_KindleRoad_Frlg', road)
    scripts_inc('OneIsland_KindleRoad_Frlg', weather)

    spa = load('OneIsland_KindleRoad_EmberSpa_Frlg')
    keep(spa, {(11, 13): 'SpaOldMan', (20, 7): 'SpaOldWoman'})
    for c in spa['coord_events']:
        c['script'] = P + 'SpaHeal'
    save('OneIsland_KindleRoad_EmberSpa_Frlg', spa)
    scripts_inc('OneIsland_KindleRoad_EmberSpa_Frlg')

    # --- Mt. Ember: Rockets, trainers and the tutor go; the summit is sealed ---
    ember = load('MtEmber_Exterior_Frlg')
    ember['object_events'] = [o for o in ember['object_events'] if o.get('local_id') != 'LOCALID_POX_PG_ROCKFALL']
    keep(ember, {(29, 45): 'EmberHiker'}, rocks)
    ember['object_events'].append(obj('BREAKABLE_ROCK_FRLG', *ROCKFALL_XY, P + 'Rockfall', local_id='LOCALID_POX_PG_ROCKFALL'))
    ember['coord_events'] = []
    save('MtEmber_Exterior_Frlg', ember)
    scripts_inc('MtEmber_Exterior_Frlg', weather, ('MAP_SCRIPT_ON_LOAD', P + 'EmberOnLoad'))

    summit = load('MtEmber_Summit_Frlg')
    summit['object_events'] = [o for o in summit['object_events'] if 'MOLTRES' not in o['graphics_id']]
    save('MtEmber_Summit_Frlg', summit)
    scripts_inc('MtEmber_Summit_Frlg')

    # --- Ruby Path: the RUBY's boulder id goes with the RUBY; GROUDON in the chamber ---
    b3f = load('MtEmber_RubyPath_B3F_Frlg')
    for o in b3f['object_events']:
        o.pop('local_id', None)
    save('MtEmber_RubyPath_B3F_Frlg', b3f)
    scripts_inc('MtEmber_RubyPath_B3F_Frlg')

    chamber = load(CHAMBER)
    chamber['object_events'] = [
        obj('GROUDON_ASLEEP', *GROUDON_XY, P + 'Groudon', HIDE_ASLEEP, 'LOCALID_POX_PG_GROUDON_ASLEEP', elevation=0),
        obj('GROUDON_FRONT', *GROUDON_XY, P + 'Groudon', HIDE_AWAKE, 'LOCALID_POX_PG_GROUDON', elevation=0),
    ]
    chamber['bg_events'] = [sign(7, 2, P + 'Inscription', 'BG_EVENT_PLAYER_FACING_NORTH')]
    save(CHAMBER, chamber)
    scripts_inc(CHAMBER, ('MAP_SCRIPT_ON_TRANSITION', P + 'ChamberTransition'))

    # --- wild tables ---
    path = 'src/data/wild_encounters.json'
    wild = json.loads(read(path))
    group = next(g for g in wild['wild_encounter_groups'] if g['label'] == 'gWildMonHeaders')
    # A rod-only sibling of one of these tables is fishing.py's (BORROWED). It
    # sits straight after the timed tables it belongs to; keep it there.
    mine = [e for e in group['encounters'] if e['base_label'].startswith('gPoxPgGroudon')]
    siblings = {e['base_label']: e for e in mine if set(e) <= {'map', 'base_label', 'fishing_mons'}}
    group['encounters'] = [e for e in group['encounters'] if not e['base_label'].startswith('gPoxPgGroudon')]
    ours = []
    for map_id, label, fields in WILD:
        for suffix in ('Morning', 'Day', 'Night'):
            entry = dict(map=map_id, base_label=f'gPoxPgGroudon{label}_{suffix}')
            for field, (rate, table) in fields.items():
                entry[field] = dict(encounter_rate=rate, mons=[dict(m) for m in table])
            ours.append(entry)
        if f'gPoxPgGroudon{label}' in siblings:
            ours.append(siblings[f'gPoxPgGroudon{label}'])
    # After the Dragon's Den tables, not at the end: league.py keeps the
    # Victory Road table last and other modules append there.
    labels = [e['base_label'] for e in group['encounters']]
    at = labels.index(WILD_ANCHOR) + 1 if WILD_ANCHOR in labels else len(labels)
    group['encounters'][at:at] = ours
    put(path, json.dumps(wild, indent=2) + '\n')

    # --- mapjson drops a non-Hoenn map from the Emerald build (as south_isles.py
    # notes for ROUTE 20): every island map joins the build here. Their FRLG
    # layouts need the matching flag in data/layouts/layouts.json: enable_layouts.
    for name in MAPS:
        data = load(name)
        data['region'] = 'REGION_HOENN'
        save(name, data)

    put(INC, scripts())


def layout_ids(read):
    return sorted({json.loads(read(f'data/maps/{name}/map.json'))['layout'] for name in MAPS})


def enable_layouts(read, put):
    """Flag the island maps' FRLG layouts for the Emerald build. layouts.json
    is integration's file, so install() leaves it alone: postgame.install (or
    `postgame_groudon.py --enable-layouts`) calls this."""
    path = 'data/layouts/layouts.json'
    layouts = json.loads(read(path))
    wanted = set(layout_ids(read))
    for layout in layouts['layouts']:
        if layout.get('id') in wanted and layout.get('layout_version') == 'frlg':
            layout['include_in_versions'] = sorted(set(layout.get('include_in_versions', [])) | {'emerald'})
    put(path, json.dumps(layouts, indent=2) + '\n')


if __name__ == '__main__':
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    io = (lambda p: (root / p).read_text(), lambda p, s: (root / p).write_text(s))
    if '--enable-layouts' in sys.argv:
        enable_layouts(*io)
        print('\n'.join(layout_ids(io[0])))
    else:
        install(*io)
