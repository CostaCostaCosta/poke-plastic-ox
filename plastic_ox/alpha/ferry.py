"""Lavender's south road, the harbor pier and the ferry (bible: Postgame —
Lavender South Opens).

The route is walked, not teleported:

* A sleeping SNORLAX lies across Lavender's south road (13..15,24). The POKe
  FLUTE (a SAFFRON busker hands it over after the LEAGUE, saffron.py) wakes
  it for a battle; FLAG_POX_HIDE_LAVENDER_SNORLAX keeps it gone after that.
* The road leaves the bottom of LavenderTown_hns on a map connection into
  PlasticOx_Harbor, an outdoor pier built by build_harbor_pier.py from the
  tiles Lavender already uses.
* OAK's S.S. TICKET (frontier.py, FLAG_POX_SS_TICKET) is still what the
  CAPTAIN checks.
* The CAPTAIN at the end of the pier checks the ticket, asks where to, and the
  ferry sails. DESTINATIONS is his chart; add a row to open another island.
* The attendant on the Battle Frontier's dock sails the player back.

PlasticOx_Harbor keeps its map number (it used to be an indoor terminal entered
by two coordinate portals); CB2_ContinueSavedGame moves a save made inside the
old room onto the pier.

Installed after frontier.py by region_v7.apply_region.
Story source: plastic_ox/story/locations/lavender-town.md and
battlefrontier-outsidewest.md.
"""
import json
import re
import textwrap

P = 'PoxFerry_'
TOWN = 'LavenderTown_hns'
HARBOR = 'PlasticOx_Harbor'
HARBOR_ID = 'MAP_PLASTIC_OX_HARBOR'
FRONTIER = 'BattleFrontier_OutsideWest'
LAYOUT = dict(id='LAYOUT_PLASTIC_OX_HARBOR', name='PlasticOx_Harbor_Layout', width=38, height=26,
              primary_tileset='gTileset_Kanto_General_Hns', secondary_tileset='gTileset_LavenderTown_Hns',
              border_filepath='data/layouts/PlasticOx_Harbor/border.bin',
              blockdata_filepath='data/layouts/PlasticOx_Harbor/map.bin',
              layout_version='hns', include_in_versions=['emerald'])

# Pier geometry (build_harbor_pier.py): the stem is x 13..15, the landing
# x 12..16, y 10..12. The ferry is moored against the landing's south edge, so
# its cabin overlaps the last row the way the S.S. TIDAL does at every dock.
CAPTAIN = (14, 11)
SHIP = (15, 14)
PIER_ARRIVAL = (14, 10)        # stepping off the ferry, facing the captain
FRONTIER_ARRIVAL = (19, 67)    # the Frontier dock, facing its attendant

# The captain's chart: (label, text shown on choosing it, map constant, x, y,
# key item, flag). Every row needs the S.S. TICKET. A row with a key item is a
# postgame island (plastic_ox/alpha/POSTGAME_LEGENDARIES.md): it is on the
# menu only after the Hall of Fame, while the item is in the BAG and, if a
# flag is named, once that flag is set. Nothing is taken from the BAG. The
# islands' sailors sail back (postgame.py DOCKS).
DESTINATIONS = [
    ('BATTLE FRONTIER', "The BATTLE FRONTIER it is. Mind the gap, she rides low at this tide.",
     'MAP_BATTLE_FRONTIER_OUTSIDE_WEST', *FRONTIER_ARRIVAL, None, None),
    ('BIRTH ISLAND', "An AURORA TICKET. I've carried that heading in my head for years and never once had a fare for it.",
     'MAP_BIRTH_ISLAND_HARBOR', 8, 4, 'ITEM_AURORA_TICKET', None),
    ('ONE ISLAND', "ONE ISLAND, on the INSTITUTE's say-so. Keep that orb in your BAG and off my compass.",
     'MAP_ONE_ISLAND_HARBOR', 8, 5, 'ITEM_RED_ORB', 'FLAG_POX_PG_ONE_ISLAND_AUTH'),
    ('FIVE ISLAND', "FIVE ISLAND, on the INSTITUTE's say-so. Oilskins are in the locker. You'll want them.",
     'MAP_FIVE_ISLAND_HARBOR', 8, 5, 'ITEM_BLUE_ORB', 'FLAG_POX_PG_FIVE_ISLAND_AUTH'),
    ('NAVEL ROCK', "A MYSTIC TICKET, and older than my boat by the look of it. NAVEL ROCK, then. She's a long pull south.",
     'MAP_NAVEL_ROCK_HARBOR', 8, 4, 'ITEM_MYSTIC_TICKET', None),
    ('FARAWAY ISLAND', "What's this? An old sea chart?|Well, I'll be! An elderly gentleman had me take him to these very same coordinates not long ago.|It's a remote island, far beyond our usual routes. He asked me to bring along anyone carrying this map.",
     'MAP_FARAWAY_ISLAND_ENTRANCE', 13, 38, 'ITEM_OLD_SEA_MAP', None),
]
# Destination map -> (flag, line): once the flag is set the captain says this
# line instead of the row's own (postgame_mew.py: DR. FUJI is home again).
LATER = {'MAP_FARAWAY_ISLAND_ENTRANCE': ('FLAG_POX_PG_BEAT_DR_FUJI',
                                         "That map's older than my boat. Hold it where I can see it and I'll steer by it.")}
STAY = 99   # menu id of STAY ASHORE; B gives MULTI_B_PRESSED, which also stays

# The south road is x 13..15 at y 24. SNORLAX lies in the middle; an object
# only blocks its own tile, so two invisible stand-ins under its bulk close the
# lanes either side. All three share the hide flag.
SNORLAX = ('LOCALID_POX_LAVENDER_SNORLAX', 14, 24)
SNORLAX_FLANKS = (('LOCALID_POX_LAVENDER_SNORLAX_W', 13, 24), ('LOCALID_POX_LAVENDER_SNORLAX_E', 15, 24))
SNORLAX_LEVEL = 50
SNORLAX_FLAG = 'FLAG_POX_HIDE_LAVENDER_SNORLAX'   # saffron.py EXT_FLAGS

LINES = {
    # Lavender keeps its voice down: no exclamation marks north of the pier.
    'SnorlaxAsleep': "A huge POKéMON is asleep across the road, snoring like a tide coming in.|It isn't going anywhere.",
    'SnorlaxAsk': "A huge POKéMON is asleep across the road.|Play the POKé FLUTE?",
    'SnorlaxFlute': "{PLAYER} played the POKé FLUTE.",
    'SnorlaxWoke': "SNORLAX woke up. It doesn't look happy about it.",
    'SnorlaxGone': "SNORLAX lumbered off toward the hills. The road south is clear.",
    'PierFisherman': "That big sleeper has finally rolled off the road, so I'm back where I belong.|Cast off the west side. The ferry scares everything on the east.",
    'CaptainNoTicket': "CAPTAIN: No ticket, no gangway. That's the whole of the rule.|PROF. OAK in PALLET TOWN vouches for my passengers. Talk to him.",
    'CaptainWhereTo': "CAPTAIN: An S.S. TICKET, and OAK's own hand on it. That'll do.|Where are you bound?",
    # Optional pointer at the Cherrygrove guide (postgame_lugia.py): said while the
    # three birds are caught and the SILVER WING is not yet handed over.
    'CaptainRumor': "CAPTAIN: There's an island called NAVEL ROCK that few sailors have ever visited.|I once met an old sailor from CHERRYGROVE CITY who claimed to have seen something extraordinary there.",
    'CaptainStay': "CAPTAIN: Then she stays tied up. The tide's in no hurry and neither am I.",
    'CaptainMore': "The FRONTIER is the only run on my chart today. Find me a chart for somewhere else and we'll talk.",
    'CaptainMoreIslands': "My chart has room on it yet. Bring me a ticket or a heading I don't have and we'll talk.",
    'OptionStay': 'STAY ASHORE',
    'FrontierNoTicket': "I'm sorry, the ferry is for S.S. TICKET holders. Yours must be in another BAG.",
    'FrontierAsk': "May I see your S.S. TICKET? Thank you.|This sailing is for the pier at LAVENDER TOWN. Would you like to board?",
    'FrontierBoard': "Then please step aboard. We cast off as soon as you're on deck.",
    'FrontierStay': "Last sailing is at six. If you miss it, the lounge has chairs and the vending machine has opinions.",
}


def text(label, body):
    if '|' not in body and len(body) <= 16:   # menu labels
        return f'{P}Text_{label}::\n\t.string "{body}$"\n'
    pages = []
    for paragraph in body.split('|'):
        lines = textwrap.wrap(paragraph, 34)
        # Two lines to a box; a longer paragraph scrolls instead of paging.
        pages.append(lines[0] + ''.join(('\\n' if i == 0 else '\\l') + line for i, line in enumerate(lines[1:])))
    return f'{P}Text_{label}::\n\t.string "' + '\\p'.join(pages) + '$"\n'


def captain():
    pushes = ''
    for i, (_, _, _, _, _, item, flag) in enumerate(DESTINATIONS):
        pushes += f'\tcall {P}Push{i}\n' if item else f'\tdynmultipush {P}Text_Option{i}, {i}\n'
    cases = ''.join(f'\tcase {i}, {P}Sail{i}\n' for i in range(len(DESTINATIONS)))
    body = f'''{P}Captain::
	lock
	faceplayer
	goto_if_unset FLAG_POX_TRIGGERS_ENABLED, {P}CaptainAsk
	checkitem ITEM_SS_TICKET
	goto_if_eq VAR_RESULT, FALSE, {P}CaptainNoTicket
{P}CaptainAsk::
	call PoxPgLugia_QuestOpen
	call_if_eq VAR_RESULT, TRUE, {P}CaptainRumor
	message {P}Text_CaptainWhereTo
	waitmessage
	setvar VAR_0x8009, 0
{pushes}	dynmultipush {P}Text_OptionStay, {STAY}
	dynmultistack 1, 1, FALSE, 6, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	switch VAR_RESULT
{cases}	msgbox {P}Text_CaptainStay, MSGBOX_DEFAULT
	goto_if_ne VAR_0x8009, 0, {P}CaptainMoreIslands
	msgbox {P}Text_CaptainMore, MSGBOX_DEFAULT
	release
	end
{P}CaptainMoreIslands::
	msgbox {P}Text_CaptainMoreIslands, MSGBOX_DEFAULT
	release
	end
{P}CaptainNoTicket::
	msgbox {P}Text_CaptainNoTicket, MSGBOX_DEFAULT
	release
	end
{P}CaptainRumor::
	msgbox {P}Text_CaptainRumor, MSGBOX_DEFAULT
	return
'''
    # VAR_0x8009 counts the islands on today's menu.
    for i, (_, _, _, _, _, item, flag) in enumerate(DESTINATIONS):
        if not item:
            continue
        body += f'''{P}Push{i}::
	goto_if_unset FLAG_SYS_GAME_CLEAR, {P}PushEnd
	checkitem {item}
	goto_if_eq VAR_RESULT, FALSE, {P}PushEnd
'''
        if flag:
            body += f'\tgoto_if_unset {flag}, {P}PushEnd\n'
        body += f'''	dynmultipush {P}Text_Option{i}, {i}
	addvar VAR_0x8009, 1
	return
'''
    body += f'''{P}PushEnd::
	return
'''
    for i, (_, _, dest, x, y, _, _) in enumerate(DESTINATIONS):
        body += f'{P}Sail{i}::\n'
        if dest in LATER:
            body += f'''	goto_if_set {LATER[dest][0]}, {P}Sail{i}Later
	msgbox {P}Text_Sail{i}, MSGBOX_DEFAULT
	goto {P}Sail{i}Board
{P}Sail{i}Later::
	msgbox {P}Text_Sail{i}Later, MSGBOX_DEFAULT
	goto {P}Sail{i}Board
'''
        else:
            body += f'\tmsgbox {P}Text_Sail{i}, MSGBOX_DEFAULT\n'
        body += f'''{P}Sail{i}Board::
	call {P}BoardAtPier
	warp {dest}, {x}, {y}
	waitstate
	release
	end
'''
    return body


def scripts():
    flanks = ''.join(f'\tremoveobject {lid}\n' for lid, _, _ in SNORLAX_FLANKS)
    out = f'''@ Lavender's pier and the ferry. Generated by plastic_ox/alpha/ferry.py.

@ Lavender's south road: SNORLAX (and its two invisible flanks) until the
@ POKe FLUTE wakes it.
{P}Snorlax::
	lock
	faceplayer
	checkitem ITEM_POKE_FLUTE
	goto_if_eq VAR_RESULT, FALSE, {P}SnorlaxAsleep
	msgbox {P}Text_SnorlaxAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, {P}SnorlaxRelease
	message {P}Text_SnorlaxFlute
	waitmessage
	playfanfare MUS_RG_POKE_FLUTE
	waitfanfare
	msgbox {P}Text_SnorlaxWoke, MSGBOX_DEFAULT
	closemessage
	setwildbattle SPECIES_SNORLAX, {SNORLAX_LEVEL}
	playmoncry SPECIES_SNORLAX, CRY_MODE_ENCOUNTER
	setflag {SNORLAX_FLAG}
	dowildbattle
	removeobject {SNORLAX[0]}
{flanks}	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, {P}SnorlaxRelease
	msgbox {P}Text_SnorlaxGone, MSGBOX_DEFAULT
{P}SnorlaxRelease::
	release
	end
{P}SnorlaxAsleep::
	msgbox {P}Text_SnorlaxAsleep, MSGBOX_DEFAULT
	release
	end

{P}PierFisherman::
	msgbox {P}Text_PierFisherman, MSGBOX_NPC
	end

{captain()}
@ The captain goes aboard, the player follows over his spot to the gangway
@ and the ferry leaves. The player may be north, west or east of him.
{P}BoardAtPier::
	closemessage
	applymovement LOCALID_POX_FERRY_CAPTAIN, Common_Movement_WalkInPlaceFasterDown
	waitmovement 0
	delay 30
	hideobjectat LOCALID_POX_FERRY_CAPTAIN, {HARBOR_ID}
	call_if_eq VAR_FACING, DIR_SOUTH, {P}BoardFromNorth
	call_if_eq VAR_FACING, DIR_EAST, {P}BoardFromWest
	call_if_eq VAR_FACING, DIR_WEST, {P}BoardFromEast
	delay 30
	hideplayer
	setvar VAR_0x8004, LOCALID_POX_FERRY_SHIP
	call Common_EventScript_FerryDepart
	return
{P}BoardFromNorth::
	applymovement LOCALID_PLAYER, {P}Movement_BoardFromNorth
	waitmovement 0
	return
{P}BoardFromWest::
	applymovement LOCALID_PLAYER, {P}Movement_BoardFromWest
	waitmovement 0
	return
{P}BoardFromEast::
	applymovement LOCALID_PLAYER, {P}Movement_BoardFromEast
	waitmovement 0
	return
{P}Movement_BoardFromNorth:
	walk_down
	walk_down
	step_end
{P}Movement_BoardFromWest:
	walk_right
	walk_down
	step_end
{P}Movement_BoardFromEast:
	walk_left
	walk_down
	step_end

@ Battle Frontier dock: the return sailing.
{P}FrontierAttendant::
	lock
	faceplayer
	goto_if_unset FLAG_POX_TRIGGERS_ENABLED, {P}FrontierAsk
	checkitem ITEM_SS_TICKET
	goto_if_eq VAR_RESULT, FALSE, {P}FrontierNoTicket
{P}FrontierAsk::
	msgbox {P}Text_FrontierAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, {P}FrontierStay
	msgbox {P}Text_FrontierBoard, MSGBOX_DEFAULT
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_WalkInPlaceFasterDown
	waitmovement 0
	delay 30
	hideobjectat LOCALID_FRONTIER_FERRY_ATTENDANT, MAP_BATTLE_FRONTIER_OUTSIDE_WEST
	setvar VAR_0x8004, LOCALID_FRONTIER_SS_TIDAL
	call Common_EventScript_FerryDepartIsland
	warp {HARBOR_ID}, {PIER_ARRIVAL[0]}, {PIER_ARRIVAL[1]}
	waitstate
	release
	end
{P}FrontierStay::
	msgbox {P}Text_FrontierStay, MSGBOX_DEFAULT
	release
	end
{P}FrontierNoTicket::
	msgbox {P}Text_FrontierNoTicket, MSGBOX_DEFAULT
	release
	end

'''
    out += ''.join(text(k, v) + '\n' for k, v in LINES.items())
    for i, (label, line, *_) in enumerate(DESTINATIONS):
        out += text(f'Option{i}', label) + '\n' + text(f'Sail{i}', 'CAPTAIN: ' + line) + '\n'
        if DESTINATIONS[i][2] in LATER:
            out += text(f'Sail{i}Later', 'CAPTAIN: ' + LATER[DESTINATIONS[i][2]][1]) + '\n'
    return out


def person(gfx, x, y, script, local_id=None, movement='MOVEMENT_TYPE_FACE_UP', elevation=3, flag='0'):
    obj = dict(graphics_id=gfx, x=x, y=y, elevation=elevation, movement_type=movement,
               movement_range_x=0, movement_range_y=0, trainer_type='TRAINER_TYPE_NONE',
               trainer_sight_or_berry_tree_id='0', script=script, flag=flag)
    if local_id:
        obj = dict(local_id=local_id, **obj)
    return obj


def include(read, put, line):
    text_ = read('data/event_scripts.s')
    if line not in text_:
        put('data/event_scripts.s', text_.rstrip('\n') + '\n' + line)


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    # --- the pier layout (binaries from build_harbor_pier.py) ---
    path = 'data/layouts/layouts.json'
    layouts = json.loads(read(path))
    layouts['layouts'] = [l for l in layouts['layouts'] if l.get('id') != LAYOUT['id']] + [LAYOUT]
    put(path, json.dumps(layouts, indent=2) + '\n')

    # --- Lavender: the south road is a connection, SNORLAX lies across it ---
    town = load(TOWN)
    town['connections'] = [c for c in town.get('connections') or [] if c['map'] != HARBOR_ID]
    town['connections'].append(dict(map=HARBOR_ID, offset=0, direction='down'))
    stale = ('PoxRegion_lavender_harbor', 'PoxRegion_harbor_frontier')
    for field in ('object_events', 'coord_events', 'bg_events'):
        town[field] = [e for e in town[field] if not (e.get('script') or '').startswith(stale)]
    # The old road crew (clerk, fisherman, kid) gave way to SNORLAX.
    crew = ('PoxFerry_LavenderClerk', 'PoxFerry_LavenderKid', 'PoxLavender_Fisherman',
            'PoxLavender_Clerk', 'PoxLavender_Kid', P + 'Snorlax')
    town['object_events'] = [o for o in town['object_events'] if o.get('script') not in crew]
    def sleeper(lid, x, y, gfx, movement):
        return dict(local_id=lid, graphics_id=gfx, x=x, y=y, elevation=3, movement_type=movement,
                    movement_range_x=0, movement_range_y=0, trainer_type='TRAINER_TYPE_NONE',
                    trainer_sight_or_berry_tree_id='0', script=P + 'Snorlax', flag=SNORLAX_FLAG)
    town['object_events'].append(sleeper(*SNORLAX, 'OBJ_EVENT_GFX_SNORLAX', 'MOVEMENT_TYPE_FACE_DOWN'))
    town['object_events'] += [sleeper(lid, x, y, 'OBJ_EVENT_GFX_SNORLAX', 'MOVEMENT_TYPE_INVISIBLE')
                              for lid, x, y in SNORLAX_FLANKS]
    save(TOWN, town)
    # The donor's placeholder guards are long recast (lavender.py); their
    # scripts went with frontier.py's old stand-aside lines.
    path = f'data/maps/{TOWN}/scripts.inc'
    put(path, re.sub(r'\nLavenderTown_EventScript_SouthRoadClosed.*\Z', '\n', read(path), flags=re.S).rstrip('\n') + '\n')
    # The crew's old stand-aside hook is gone with the crew.
    path = 'data/scripts/plastic_ox_region.inc'
    put(path, read(path).replace(f'\tcall {P}LavenderArrival\n', ''))

    # --- the pier ---
    harbor = load(HARBOR)
    harbor.update(
        layout=LAYOUT['id'], music='MUS_RG_VERMILLION', region_map_section='MAPSEC_LAVENDER_TOWN',
        weather='WEATHER_SUNNY', map_type='MAP_TYPE_ROUTE', allow_cycling=True, allow_escaping=False,
        allow_running=True, show_map_name=False,
        connections=[dict(map='MAP_LAVENDER_TOWN_HNS', offset=0, direction='up')],
        object_events=[
            person('OBJ_EVENT_GFX_CAPTAIN', *CAPTAIN, P + 'Captain', 'LOCALID_POX_FERRY_CAPTAIN'),
            dict(local_id='LOCALID_POX_FERRY_SHIP', graphics_id='OBJ_EVENT_GFX_SS_TIDAL', x=SHIP[0], y=SHIP[1],
                 elevation=1, movement_type='MOVEMENT_TYPE_FACE_RIGHT', movement_range_x=0, movement_range_y=0,
                 trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0', script='0x0', flag='0'),
            person('OBJ_EVENT_GFX_FISHERMAN', 12, 10, P + 'PierFisherman', movement='MOVEMENT_TYPE_FACE_LEFT'),
        ],
        warp_events=[], coord_events=[], bg_events=[])
    save(HARBOR, harbor)

    # --- the Frontier dock: no portal, the attendant sails back ---
    dock = load(FRONTIER)
    for field in ('object_events', 'coord_events', 'bg_events'):
        dock[field] = [e for e in dock[field] if not (e.get('script') or '').startswith(stale)]
    found = set()
    for obj in dock['object_events']:
        if obj.get('local_id') == 'LOCALID_FRONTIER_FERRY_ATTENDANT':
            obj['script'] = P + 'FrontierAttendant'
            found.add('attendant')
        elif obj.get('local_id') == 'LOCALID_FRONTIER_SS_TIDAL':
            obj['flag'] = '0'   # the ferry is real again: show it at the dock
            found.add('ship')
    if found != {'attendant', 'ship'}:
        raise SystemExit(f'{FRONTIER}: dock objects missing ({sorted(found)})')
    save(FRONTIER, dock)
    # Drop Emerald's Slateport/Lilycove sailing; the text labels stay unused.
    path = f'data/maps/{FRONTIER}/scripts.inc'
    put(path, re.sub(r'BattleFrontier_OutsideWest_EventScript_FerryAttendant::.*?'
                     r'(?=BattleFrontier_OutsideWest_EventScript_BattleDomeSign::)', '', read(path), flags=re.S))

    put('data/scripts/plastic_ox_ferry.inc', scripts())
    include(read, put, '\t.include "data/scripts/plastic_ox_ferry.inc"\n')


if __name__ == '__main__':
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    install(lambda p: (root / p).read_text() if (root / p).exists() else '',
            lambda p, s: ((root / p).parent.mkdir(parents=True, exist_ok=True), (root / p).write_text(s)))
