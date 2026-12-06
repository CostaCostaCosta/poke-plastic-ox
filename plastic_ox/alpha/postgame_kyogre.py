"""Postgame Kyogre questline: The Awakening of the Sea
(plastic_ox/alpha/POSTGAME_LEGENDARIES.md).

The WEATHER INSTITUTE's Director (weather_institute.py) starts and steers the
quest; this module owns everything in the field:

* SeafoamIslands_B4F_Frlg: the BLUE ORB on the ledge above the fast current
  (the room FRLG's ladders reach without the boulder puzzle). It is there only
  between FLAG_POX_PG_KYOGRE_QUEST and FLAG_POX_PG_GOT_BLUE_ORB.
* FIVE ISLAND (FRLG donors): the harbor, the town with its Pokemon Center and
  two houses, WATER LABYRINTH, RESORT GORGEOUS and the LOST CAVE entrance, cut
  down to the storm: no Sevii plot, no donor trainers, heavy rain outdoors
  until KYOGRE is caught. The Meadow, Memorial Pillar, Rocket Warehouse,
  Selphy's house and the Lost Cave rooms are cut off and stay out of the build.
* The LOST CAVE entrance's ladder now leads down to Emerald's MarineCave_Entrance
  (a cave mouth the map script opens in its north wall; the Dive spot is not
  used) and on to MarineCave_End, where the BLUE ORB wakes KYOGRE: Lv. 100,
  FLAG_POX_PG_CAUGHT_KYOGRE / FLAG_POX_PG_GONE_KYOGRE.
* Surf and rod tables for the island's water.

None of the FIVE ISLAND donors was in the Emerald build. Four things put a
FRLG map there, and install() does the three that are this quest's to do:

* its map.json says REGION_HOENN (mapjson drops REGION_KANTO maps);
* its secondary tileset is declared outside `#if IS_FRLG` (TILESETS, added to
  the "Plastic Ox v7 native FRLG route assets" blocks of src/data/tilesets/);
* its <Map>_MapScripts label is assembled: data/event_scripts.s only includes
  these maps' scripts.inc under `.if IS_FRLG` and is a shared file, so the
  Emerald labels live in this quest's .inc under `.if !IS_FRLG` and each
  map's scripts.inc keeps the FRLG-only copy;
* its layout carries "include_in_versions": ["emerald"]. data/layouts/layouts.json
  is a shared file, so install() leaves it alone: enable_layouts() does it,
  run by hand (python3 plastic_ox/alpha/postgame_kyogre.py --enable-layouts)
  until the integration branch carries the change. Without it the build
  still succeeds but the island's layouts are missing from the ROM.

Installed by postgame.install. Idempotent.
"""
import json
import re
import textwrap

P = 'PoxPgKyogre_'
INC = 'data/scripts/plastic_ox_postgame_kyogre.inc'

SEAFOAM = 'SeafoamIslands_B4F_Frlg'
ORB_XY = (24, 2)               # the ledge above the fast current (its sign is at 30,2)
ORB_HIDE = 'FLAG_TEMP_5'       # set on transition; B4F uses no other FLAG_TEMP

TOWN = 'FiveIsland_Frlg'
HARBOR = 'FiveIsland_Harbor_Frlg'
CENTER = 'FiveIsland_PokemonCenter_1F_Frlg'
CENTER_2F = 'FiveIsland_PokemonCenter_2F_Frlg'
HOUSE1 = 'FiveIsland_House1_Frlg'
HOUSE2 = 'FiveIsland_House2_Frlg'
LABYRINTH = 'FiveIsland_WaterLabyrinth_Frlg'
RESORT = 'FiveIsland_ResortGorgeous_Frlg'
LOST = 'FiveIsland_LostCave_Entrance_Frlg'
POOL = 'MarineCave_Entrance'
CHAMBER = 'MarineCave_End'
# FRLG donors that join the Emerald build (mapjson drops REGION_KANTO maps).
BUILT = (TOWN, HARBOR, CENTER, CENTER_2F, HOUSE1, HOUSE2, LABYRINTH, RESORT, LOST)
OUTDOORS = (TOWN, LABYRINTH, RESORT)
# Their layouts (see the module docstring and enable_layouts).
LAYOUTS = ('LAYOUT_FIVE_ISLAND', 'LAYOUT_ISLAND_HARBOR_FRLG', 'LAYOUT_HOUSE3_FRLG',
           'LAYOUT_FIVE_ISLAND_WATER_LABYRINTH', 'LAYOUT_FIVE_ISLAND_RESORT_GORGEOUS',
           'LAYOUT_FIVE_ISLAND_LOST_CAVE_ENTRANCE')
# Secondary tilesets those layouts need that only the FRLG build declared.
TILESETS = ('SeviiIslands45', 'IslandHarbor_Frlg')
TILESET_BLOCK = '#if !IS_FRLG // Plastic Ox v7 native FRLG route assets'
RAIN = 'WEATHER_DOWNPOUR'

# MarineCave_Entrance: the way up to the LOST CAVE entrance is a second cave
# mouth in the north wall, drawn by the map's ON_LOAD (no layout change).
# The two metatiles are those of the room's own exit at (14,0)-(14,1).
POOL_DOOR = (11, 2)
POOL_DOOR_TILES = ((11, 1, '0x2FE', 'TRUE'), (11, 2, '0x306', 'FALSE'))   # arch, mouth
KYOGRE_HIDE = 'FLAG_TEMP_1'
KYOGRE = 'LOCALID_MARINE_CAVE_KYOGRE'
TRIGGER = (9, 26)

LINES = {
    'OrbTaken': "The orb is colder than the cave, and heavier than it looks.|The DIRECTOR at the WEATHER INSTITUTE asked to see it.",
    'TownSign': "FIVE ISLAND|Harbor: south. Sea road: north.",
    'TownFisher': "Nineteen days of this. The fish went deep on the second and haven't come back up.|If you're crossing, the LABYRINTH is north off this shore and the resort is north again. The cave everyone whispers about is at the resort's east end.",
    'TownKid': "I count between the thunder. It used to be forty. Now it's twelve.",
    'TownWorker': "The MEADOW road slid into the sea the first week. I stand here so nobody finds that out in the dark.",
    'TownFisherDone': "First dry morning in weeks and the fish are back on the surface. I've nothing to complain about, and I don't like it.",
    'TownKidDone': "No thunder at all today. I counted to a thousand to be sure.",
    'TownWorkerDone': "Rain's stopped, road's still gone. They'll send someone to rebuild it once the forms dry out.",
    'House1': "My husband fishes off the west shore in any weather. I've stopped drying his coat. I just hang it up wet.",
    'House2': "Forty years I've kept a rain gauge on that sill. It overflowed on the third day, so now I measure in buckets.",
    'CenterGuest': "I came for the resort. I've spent the week in here with one magazine, and I know its crossword by heart.",
    'CenterCook': "The supply boat has turned back twice. NURSE and I are down to rice and whatever the fisherman lands.",
    'ResortSign': "RESORT GORGEOUS|Closed until the weather turns.",
    'Caretaker': "The owners left on the last dry boat. I stayed to board the windows.|The cave on the east islet has been breathing since the storm came. Cold air, in and out, slow as something asleep.",
    'CaretakerDone': "The cave stopped breathing the same hour the rain did. I've taken two boards off the windows. No hurry on the rest.",
    'NoOrb': "The pool is black and perfectly still.|Whatever lies under it has no reason to rise.",
    'OrbWakes': "The BLUE ORB is shining through your BAG.|The pool begins to turn.",
    'Caught': "The pool has gone still.|Far overhead, the drumming on the rock has stopped.",
    'Gone': "KYOGRE sank back under the pool.|Overhead, the drumming on the rock goes on.",
}

# Surf: 60 / 30 / 5 / 4 / 1 percent. Rods: two OLD, three GOOD, five SUPER slots.
SURF = {
    'MAP_FIVE_ISLAND': ('gPoxPgFiveIsland', [
        ('TENTACRUEL', 58, 62), ('PELIPPER', 58, 62), ('WAILMER', 56, 60), ('MANTINE', 60, 64), ('LAPRAS', 62, 66)]),
    'MAP_FIVE_ISLAND_WATER_LABYRINTH': ('gPoxPgWaterLabyrinth', [
        ('TENTACRUEL', 60, 64), ('SHARPEDO', 60, 64), ('MANTINE', 60, 64), ('WAILORD', 62, 66), ('GYARADOS', 64, 68)]),
    'MAP_FIVE_ISLAND_RESORT_GORGEOUS': ('gPoxPgResortGorgeous', [
        ('PELIPPER', 60, 64), ('TENTACRUEL', 60, 64), ('GOLDUCK', 60, 64), ('STARMIE', 62, 66), ('LAPRAS', 64, 68)]),
    'MAP_MARINE_CAVE_ENTRANCE': ('gPoxPgMarineCave', [
        ('LANTURN', 62, 66), ('SEALEO', 62, 66), ('RELICANTH', 62, 66), ('WALREIN', 64, 68), ('KINGDRA', 66, 70)]),
}
# Fishable water with no Surf to it: off the harbor's pier, and KYOGRE's own pool.
RODS_ONLY = {
    'MAP_FIVE_ISLAND_HARBOR': 'gPoxPgFiveIslandHarbor',
    'MAP_MARINE_CAVE_END': 'gPoxPgMarineCaveEnd',
}
FISHING = [('MAGIKARP', 30, 35), ('TENTACOOL', 30, 35),
           ('HORSEA', 40, 45), ('CARVANHA', 40, 45), ('CHINCHOU', 40, 45),
           ('SHARPEDO', 55, 60), ('SEADRA', 55, 60), ('LANTURN', 55, 60), ('GYARADOS', 58, 62), ('KINGDRA', 60, 65)]


def text(label, body):
    pages = []
    for paragraph in body.split('|'):
        lines = textwrap.wrap(paragraph, 34)
        pages.append(lines[0] + ''.join(('\\n' if i == 0 else '\\l') + line for i, line in enumerate(lines[1:])))
    return f'{P}Text_{label}::\n\t.string "' + '\\p'.join(pages) + '$"\n'


def sign(label, body):
    """A two-line sign: '|' is the line break, nothing is wrapped."""
    return f'{P}Text_{label}::\n\t.string "' + '\\n'.join(body.split('|')) + '$"\n'


def talker(name):
    """An islander with one line while it rains and another once KYOGRE is caught."""
    return f'''{P}{name}::
	lock
	faceplayer
	goto_if_set FLAG_POX_PG_CAUGHT_KYOGRE, {P}{name}Done
	msgbox {P}Text_{name}, MSGBOX_DEFAULT
	release
	end
{P}{name}Done::
	msgbox {P}Text_{name}Done, MSGBOX_DEFAULT
	release
	end

'''


# <Map>_MapScripts of the FRLG donors (see the module docstring).
MAP_SCRIPTS = {
    TOWN: (('MAP_SCRIPT_ON_TRANSITION', P + 'OutdoorOnTransition'),),
    LABYRINTH: (('MAP_SCRIPT_ON_TRANSITION', P + 'OutdoorOnTransition'),),
    RESORT: (('MAP_SCRIPT_ON_TRANSITION', P + 'OutdoorOnTransition'),),
    HARBOR: (),
    CENTER: (('MAP_SCRIPT_ON_RESUME', 'CableClub_OnResume'),),    # no setrespawn: a blackout goes back to the mainland
    CENTER_2F: (('MAP_SCRIPT_ON_FRAME_TABLE', 'CableClub_OnFrame_Frlg'),
                ('MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE', 'CableClub_OnWarp_Frlg'),
                ('MAP_SCRIPT_ON_LOAD', 'CableClub_OnLoad_Frlg'),
                ('MAP_SCRIPT_ON_TRANSITION', 'CableClub_OnTransition_Frlg')),
    HOUSE1: (),
    HOUSE2: (),
    LOST: (),
}


def header(name, *map_scripts):
    lines = ''.join(f'\tmap_script {kind}, {label}\n' for kind, label in map_scripts)
    return f'{name}_MapScripts::\n{lines}\t.byte 0\n'


def scripts():
    out = f'''@ Postgame Kyogre questline. Generated by plastic_ox/alpha/postgame_kyogre.py.

@ Map scripts of the FIVE ISLAND donors. data/event_scripts.s includes their
@ own scripts.inc only for a FRLG build.
.if !IS_FRLG
''' + '\n'.join(header(name, *MAP_SCRIPTS[name]) for name in BUILT) + f'''.endif

@ Seafoam B4F: the BLUE ORB lies on the ledge above the fast current from the
@ Director's briefing until it is picked up. {ORB_HIDE} hides it otherwise.
{P}SeafoamOnTransition::
	setflag {ORB_HIDE}
	goto_if_unset FLAG_POX_PG_KYOGRE_QUEST, SeafoamIslands_B4F_OnTransition
	goto_if_set FLAG_POX_PG_GOT_BLUE_ORB, SeafoamIslands_B4F_OnTransition
	clearflag {ORB_HIDE}
	goto SeafoamIslands_B4F_OnTransition

{P}BlueOrb::
	finditem ITEM_BLUE_ORB
	goto_if_eq VAR_0x8007, FALSE, {P}End
	setflag FLAG_POX_PG_GOT_BLUE_ORB
	lockall
	msgbox {P}Text_OrbTaken, MSGBOX_DEFAULT
	releaseall
{P}End::
	end

@ FIVE ISLAND outdoors: the maps' own weather is the storm. It lifts for good
@ once KYOGRE is caught.
{P}OutdoorOnTransition::
	goto_if_unset FLAG_POX_PG_CAUGHT_KYOGRE, {P}End
	setweather WEATHER_SUNNY
	end

{P}TownSign::
	msgbox {P}Text_TownSign, MSGBOX_SIGN
	end

{P}ResortSign::
	msgbox {P}Text_ResortSign, MSGBOX_SIGN
	end

{P}House1::
	msgbox {P}Text_House1, MSGBOX_NPC
	end

{P}House2::
	msgbox {P}Text_House2, MSGBOX_NPC
	end

{P}CenterGuest::
	msgbox {P}Text_CenterGuest, MSGBOX_NPC
	end

{P}CenterCook::
	msgbox {P}Text_CenterCook, MSGBOX_NPC
	end

{P}Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end

'''
    out += ''.join(talker(name) for name in ('TownFisher', 'TownKid', 'TownWorker', 'Caretaker'))
    out += f'''@ MarineCave_Entrance: the passage up to the LOST CAVE entrance.
{P}PoolOnLoad::
''' + ''.join(f'\tsetmetatile {x}, {y}, {tile}, {solid}\n' for x, y, tile, solid in POOL_DOOR_TILES) + f'''	end

@ MarineCave_End. {KYOGRE_HIDE} keeps KYOGRE under the pool until the BLUE
@ ORB wakes it; VAR_TEMP_1 arms the step in front of the pool while KYOGRE is
@ neither caught nor gone.
{P}ChamberOnTransition::
	setflag {KYOGRE_HIDE}
	setvar VAR_TEMP_1, 0
	goto_if_set FLAG_POX_PG_CAUGHT_KYOGRE, {P}End
	goto_if_set FLAG_POX_PG_GONE_KYOGRE, {P}End
	setvar VAR_TEMP_1, 1
	end

@ Coming back from the battle screen: a caught KYOGRE is not drawn again.
{P}ChamberOnResume::
	call_if_set FLAG_SYS_CTRL_OBJ_DELETE, {P}ChamberTryRemove
	end

{P}ChamberTryRemove::
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Common_EventScript_NopReturn
	removeobject {KYOGRE}
	return

{P}Chamber::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_FaceUp
	waitmovement 0
	checkitem ITEM_BLUE_ORB
	goto_if_eq VAR_RESULT, FALSE, {P}ChamberNoOrb
	msgbox {P}Text_OrbWakes, MSGBOX_DEFAULT
	closemessage
	setvar VAR_TEMP_1, 0
	playse SE_M_EARTHQUAKE
	setvar VAR_0x8004, 1  @ vertical pan
	setvar VAR_0x8005, 1  @ horizontal pan
	setvar VAR_0x8006, 8  @ num shakes
	setvar VAR_0x8007, 5  @ shake delay
	special ShakeCamera
	waitstate
	waitse
	clearflag {KYOGRE_HIDE}
	addobject {KYOGRE}
	applymovement {KYOGRE}, {P}Movement_KyogreRises
	waitmovement 0
	waitse
	playmoncry SPECIES_KYOGRE, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setvar VAR_LAST_TALKED, {KYOGRE}
	setwildbattle SPECIES_KYOGRE, 100
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	pox_pg_battle_result FLAG_POX_PG_CAUGHT_KYOGRE, FLAG_POX_PG_GONE_KYOGRE
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, {P}ChamberCaught
	goto_if_eq VAR_RESULT, B_OUTCOME_LOST, {P}ChamberRelease
	goto_if_eq VAR_RESULT, B_OUTCOME_DREW, {P}ChamberRelease
	fadescreenswapbuffers FADE_TO_BLACK
	removeobject {KYOGRE}
	fadescreenswapbuffers FADE_FROM_BLACK
	msgbox {P}Text_Gone, MSGBOX_DEFAULT
	releaseall
	end
{P}ChamberCaught::
	msgbox {P}Text_Caught, MSGBOX_DEFAULT
{P}ChamberRelease::
	releaseall
	end
{P}ChamberNoOrb::
	msgbox {P}Text_NoOrb, MSGBOX_DEFAULT
	releaseall
	end

{P}Movement_KyogreRises:
	init_affine_anim
	walk_down_start_affine
	delay_16
	delay_16
	walk_down_affine
	delay_16
	delay_16
	walk_down_affine
	step_end

'''
    for label, body in LINES.items():
        out += (sign if label.endswith('Sign') else text)(label, body) + '\n'
    return out


def person(gfx, x, y, script, movement='MOVEMENT_TYPE_FACE_DOWN', flag='0', local_id=None, elevation=3, rng=(0, 0)):
    obj = dict(graphics_id=gfx, x=x, y=y, elevation=elevation, movement_type=movement,
               movement_range_x=rng[0], movement_range_y=rng[1], trainer_type='TRAINER_TYPE_NONE',
               trainer_sight_or_berry_tree_id='0', script=script, flag=flag)
    return dict(local_id=local_id, **obj) if local_id else obj


def board(x, y, script):
    return dict(type='sign', x=x, y=y, elevation=0, player_facing_dir='BG_EVENT_PLAYER_FACING_ANY', script=script)


def mons(rows):
    return [dict(min_level=lo, max_level=hi, species='SPECIES_' + s) for s, lo, hi in rows]


def install_encounters(read, put):
    path = 'src/data/wild_encounters.json'
    data = json.loads(read(path))
    table = next(g for g in data['wild_encounter_groups'] if g['label'] == 'gWildMonHeaders')['encounters']
    # New tables go in after SEAFOAM's, which no generator moves. The tail of
    # the list is rebuilt by south_isles.py and fishing.py on every
    # build_story run, so an appended table would change place.
    tables = [(m, label, surf) for m, (label, surf) in SURF.items()] + [(m, label, None) for m, label in RODS_ONLY.items()]
    for map_id, label, surf in tables:
        entry = dict(map=map_id, base_label=label)
        if surf:
            entry['water_mons'] = dict(encounter_rate=4, mons=mons(surf))
        entry['fishing_mons'] = dict(encounter_rate=30, mons=mons(FISHING))
        slot = next((i for i, e in enumerate(table) if e.get('base_label') == label), None)
        if slot is not None:
            table[slot] = entry
            continue
        anchors = [i for i, e in enumerate(table)
                   if e.get('map') == 'MAP_SEAFOAM_ISLANDS_B4F' or e.get('base_label', '').startswith('gPoxPg')]
        table.insert(anchors[-1] + 1 if anchors else len(table), entry)
    put(path, json.dumps(data, indent=2) + '\n')


def install_tilesets(read, put):
    """Declare TILESETS for the Emerald build: a copy of each FRLG declaration
    goes into the file's Plastic Ox block. A tileset another module already
    declared there is left alone."""
    patterns = {
        'src/data/tilesets/headers.h': r'const struct Tileset gTileset_%s =\n\{.*?\n\};\n',
        'src/data/tilesets/metatiles.h': r'const u16 gMetatiles_%s\[\] = [^\n]*\nconst u16 gMetatileAttributes_%s\[\] = [^\n]*\n',
        'src/data/tilesets/graphics.h': r'const u32 gTilesetTiles_%s\[\] = [^\n]*\n\nconst u16 gTilesetPalettes_%s\[\]\[16\] =\n\{.*?\n\};\n',
    }
    for path, pattern in patterns.items():
        body = read(path)
        start = body.index(TILESET_BLOCK)
        end = body.index('#endif', start)
        for name in TILESETS:
            found = re.findall(pattern % ((name,) * pattern.count('%s')), body, re.S)
            if len(found) > 1:
                continue
            if len(found) != 1 or body.index(found[0]) > start:
                raise SystemExit(f'{path}: FRLG declaration of {name} not found')
            body = body[:end] + f'// FIVE ISLAND (postgame_kyogre.py)\n{found[0]}\n' + body[end:]
            end = body.index('#endif', start)
        put(path, body)


def enable_layouts(read, put):
    """Shared-file change (see the module docstring): not called by install()."""
    path = 'data/layouts/layouts.json'
    layouts = json.loads(read(path))
    for layout in layouts['layouts']:
        if layout.get('id') in LAYOUTS:
            layout['include_in_versions'] = sorted(set(layout.get('include_in_versions', [])) | {'emerald'})
    put(path, json.dumps(layouts, indent=2) + '\n')


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    def script_file(name, *map_scripts):
        put(f'data/maps/{name}/scripts.inc', header(name, *map_scripts))

    install_tilesets(read, put)

    # --- Seafoam B4F: the BLUE ORB ---
    cave = load(SEAFOAM)
    cave['object_events'] = [o for o in cave['object_events'] if o.get('script') != P + 'BlueOrb']
    cave['object_events'].append(person('OBJ_EVENT_GFX_ITEM_BALL', *ORB_XY, P + 'BlueOrb', flag=ORB_HIDE,
                                        local_id='LOCALID_POX_PG_BLUE_ORB', elevation=4))
    save(SEAFOAM, cave)
    path = f'data/maps/{SEAFOAM}/scripts.inc'
    body = read(path)
    old = 'map_script MAP_SCRIPT_ON_TRANSITION, SeafoamIslands_B4F_OnTransition'
    new = f'map_script MAP_SCRIPT_ON_TRANSITION, {P}SeafoamOnTransition'
    if new not in body:
        if old not in body:
            raise SystemExit(f'{SEAFOAM}: unexpected map script header')
        put(path, body.replace(old, new, 1))

    # --- the FRLG donors join the Emerald build ---
    for name in BUILT:
        data = load(name)
        data['region'] = 'REGION_HOENN'
        if name in OUTDOORS:
            data['weather'] = RAIN
        save(name, data)
    # Their scripts.inc is assembled for a FRLG build only; the Emerald labels
    # are in this quest's .inc (MAP_SCRIPTS).
    for name in BUILT:
        script_file(name, *MAP_SCRIPTS[name])

    # --- FIVE ISLAND: the town keeps its harbor, Center and two houses ---
    town = load(TOWN)
    town['connections'] = [c for c in town['connections'] if c['map'] == 'MAP_FIVE_ISLAND_WATER_LABYRINTH']
    town['object_events'] = [
        person('OBJ_EVENT_GFX_FISHER', 8, 5, P + 'TownFisher', 'MOVEMENT_TYPE_FACE_LEFT'),
        person('OBJ_EVENT_GFX_BUG_CATCHER_FRLG', 16, 10, P + 'TownKid', 'MOVEMENT_TYPE_LOOK_AROUND'),
        person('OBJ_EVENT_GFX_WORKER_M', 23, 12, P + 'TownWorker', 'MOVEMENT_TYPE_FACE_LEFT'),
    ]
    town['bg_events'] = [board(20, 8, P + 'TownSign')]
    save(TOWN, town)

    center = load(CENTER)
    nurse = next(o for o in center['object_events'] if o.get('local_id') == 'LOCALID_FIVE_ISLAND_NURSE')
    nurse['script'] = P + 'Nurse'
    center['object_events'] = [
        nurse,
        person('OBJ_EVENT_GFX_COOLTRAINER_F', 9, 4, P + 'CenterGuest', 'MOVEMENT_TYPE_FACE_UP'),
        person('OBJ_EVENT_GFX_CHEF', 4, 8, P + 'CenterCook', 'MOVEMENT_TYPE_FACE_RIGHT'),
    ]
    save(CENTER, center)

    for name, gfx, x, y, movement, script in (
            (HOUSE1, 'OBJ_EVENT_GFX_WOMAN_3_FRLG', 10, 2, 'MOVEMENT_TYPE_FACE_UP', 'House1'),
            (HOUSE2, 'OBJ_EVENT_GFX_OLD_MAN_1', 2, 3, 'MOVEMENT_TYPE_FACE_DOWN', 'House2')):
        house = load(name)
        house['object_events'] = [person(gfx, x, y, P + script, movement)]
        save(name, house)

    # --- the sea road: WATER LABYRINTH and RESORT GORGEOUS, emptied ---
    sea = load(LABYRINTH)
    sea['object_events'] = []
    save(LABYRINTH, sea)

    resort = load(RESORT)
    # The caretaker stands on the resort's doorstep (39,9): the house is shut.
    resort['object_events'] = [person('OBJ_EVENT_GFX_GENTLEMAN_FRLG', 39, 9, P + 'Caretaker')]
    resort['warp_events'] = [w for w in resort['warp_events'] if w['dest_map'] == 'MAP_FIVE_ISLAND_LOST_CAVE_ENTRANCE']
    resort['bg_events'] = [board(42, 9, P + 'ResortSign')]
    save(RESORT, resort)

    # --- cut off: Meadow side, Selphy's house (their maps stay out of the build) ---
    meadow = load('FiveIsland_Meadow_Frlg')
    meadow['connections'] = [c for c in meadow['connections'] if c['map'] != 'MAP_FIVE_ISLAND']
    save('FiveIsland_Meadow_Frlg', meadow)
    villa = load('FiveIsland_ResortGorgeous_House_Frlg')
    villa['warp_events'] = []
    save('FiveIsland_ResortGorgeous_House_Frlg', villa)

    # --- LOST CAVE entrance: the ladder goes down to the Marine Cave ---
    lost = load(LOST)
    lost['warp_events'][1].update(dest_map='MAP_MARINE_CAVE_ENTRANCE', dest_warp_id='1')
    save(LOST, lost)

    pool = load(POOL)
    pool['warp_events'] = [pool['warp_events'][0],
                           dict(x=POOL_DOOR[0], y=POOL_DOOR[1], elevation=3,
                                dest_map='MAP_FIVE_ISLAND_LOST_CAVE_ENTRANCE', dest_warp_id='1')]
    save(POOL, pool)
    # No setdivewarp: the Dive spot under this pool is not part of Plastic Ox.
    script_file(POOL, ('MAP_SCRIPT_ON_LOAD', P + 'PoolOnLoad'))

    chamber = load(CHAMBER)
    kyogre = [o for o in chamber['object_events'] if o.get('local_id') == KYOGRE]
    if len(kyogre) != 1:
        raise SystemExit(f'{CHAMBER}: expected one KYOGRE, found {len(kyogre)}')
    kyogre[0].update(flag=KYOGRE_HIDE, movement_range_x=0, movement_range_y=0)
    chamber['object_events'] = kyogre
    chamber['coord_events'] = [dict(type='trigger', x=TRIGGER[0], y=TRIGGER[1], elevation=3,
                                    var='VAR_TEMP_1', var_value='1', script=P + 'Chamber')]
    save(CHAMBER, chamber)
    script_file(CHAMBER, ('MAP_SCRIPT_ON_RESUME', P + 'ChamberOnResume'),
                ('MAP_SCRIPT_ON_TRANSITION', P + 'ChamberOnTransition'))

    install_encounters(read, put)
    put(INC, scripts())


if __name__ == '__main__':
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    io = (lambda p: (root / p).read_text() if (root / p).exists() else '',
          lambda p, s: ((root / p).parent.mkdir(parents=True, exist_ok=True), (root / p).write_text(s)))
    if '--enable-layouts' in sys.argv:
        enable_layouts(*io)
    else:
        install(*io)
