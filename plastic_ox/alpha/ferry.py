"""Lavender's south road, the harbor pier and the ferry (bible: Postgame —
Lavender South Opens).

The route is walked, not teleported:

* OAK's S.S. TICKET (frontier.py, FLAG_POX_SS_TICKET) makes the three people
  across Lavender's south road stand aside (the fisherman goes back to the
  pier).
* The road leaves the bottom of LavenderTown_hns on a map connection into
  PlasticOx_Harbor, an outdoor pier built by build_harbor_pier.py from the
  tiles Lavender already uses.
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

# The captain's chart: (label, text shown on choosing it, map constant, x, y).
# Every row needs the S.S. TICKET; add an item check in captain() for a
# destination that needs its own pass.
DESTINATIONS = [
    ('BATTLE FRONTIER', "The BATTLE FRONTIER it is. Mind the gap, she rides low at this tide.",
     'MAP_BATTLE_FRONTIER_OUTSIDE_WEST', *FRONTIER_ARRIVAL),
]

# Lavender's road crew once the ticket is out (they block (13..15,24) before).
CREW = {  # role: (local id, x, y, movement)
    'Clerk': ('LOCALID_POX_LAVENDER_CLERK', 12, 23, 'MOVEMENT_TYPE_FACE_RIGHT'),
    'Kid': ('LOCALID_POX_LAVENDER_KID', 16, 23, 'MOVEMENT_TYPE_FACE_LEFT'),
}

LINES = {
    # Lavender keeps its voice down: no exclamation marks north of the pier.
    'LavenderClerk': "An S.S. TICKET. So the PROFESSOR's word still gets a boat out of bed.|Road's open. The CAPTAIN is at the end of the pier. He decides when she sails, not me.",
    'LavenderKid': "The big boat is really down there. I counted nine windows.|When I'm CHAMPION I'm sitting at the very front.",
    'PierFisherman': "They took the barrier down, so I'm back where I belong.|Cast off the west side. The ferry scares everything on the east.",
    'CaptainNoTicket': "CAPTAIN: No ticket, no gangway. That's the whole of the rule.|PROF. OAK in PALLET TOWN vouches for my passengers. Talk to him.",
    'CaptainWhereTo': "CAPTAIN: An S.S. TICKET, and OAK's own hand on it. That'll do.|Where are you bound?",
    'CaptainStay': "CAPTAIN: Then she stays tied up. The tide's in no hurry and neither am I.",
    'CaptainMore': "The FRONTIER is the only run on my chart today. Find me a chart for somewhere else and we'll talk.",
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
    options = ''.join(f'{P}Text_Option{i}, ' for i in range(len(DESTINATIONS)))
    cases = ''.join(f'\tcase {i}, {P}Sail{i}\n' for i in range(len(DESTINATIONS)))
    body = f'''{P}Captain::
	lock
	faceplayer
	goto_if_unset FLAG_POX_TRIGGERS_ENABLED, {P}CaptainAsk
	checkitem ITEM_SS_TICKET
	goto_if_eq VAR_RESULT, FALSE, {P}CaptainNoTicket
{P}CaptainAsk::
	message {P}Text_CaptainWhereTo
	waitmessage
	dynmultichoice 1, 1, FALSE, 6, 0, DYN_MULTICHOICE_CB_NONE, {options}{P}Text_OptionStay
	switch VAR_RESULT
{cases}	msgbox {P}Text_CaptainStay, MSGBOX_DEFAULT
'''
    if len(DESTINATIONS) == 1:
        body += f'\tmsgbox {P}Text_CaptainMore, MSGBOX_DEFAULT\n'
    body += f'''	release
	end
{P}CaptainNoTicket::
	msgbox {P}Text_CaptainNoTicket, MSGBOX_DEFAULT
	release
	end
'''
    for i, (_, _, dest, x, y) in enumerate(DESTINATIONS):
        body += f'''{P}Sail{i}::
	msgbox {P}Text_Sail{i}, MSGBOX_DEFAULT
	call {P}BoardAtPier
	warp {dest}, {x}, {y}
	waitstate
	release
	end
'''
    return body


def scripts():
    crew = ''.join(f'\tsetobjectxyperm {lid}, {x}, {y}\n\tsetobjectmovementtype {lid}, {move}\n'
                   for lid, x, y, move in CREW.values())
    out = f'''@ Lavender's pier and the ferry. Generated by plastic_ox/alpha/ferry.py.

@ Lavender's on-transition hook: the road crew stand aside for ticket holders.
{P}LavenderArrival::
	goto_if_unset FLAG_POX_TRIGGERS_ENABLED, {P}OpenSouthRoad
	goto_if_unset FLAG_POX_SS_TICKET, {P}Return
{P}OpenSouthRoad::
{crew}{P}Return::
	return

{P}LavenderClerk::
	goto_if_unset FLAG_POX_SS_TICKET, PoxLavender_Clerk
	msgbox {P}Text_LavenderClerk, MSGBOX_NPC
	end

{P}LavenderKid::
	goto_if_unset FLAG_POX_SS_TICKET, PoxLavender_Kid
	msgbox {P}Text_LavenderKid, MSGBOX_NPC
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

    # --- Lavender: the south road is a connection, the crew can step aside ---
    town = load(TOWN)
    town['connections'] = [c for c in town.get('connections') or [] if c['map'] != HARBOR_ID]
    town['connections'].append(dict(map=HARBOR_ID, offset=0, direction='down'))
    stale = ('PoxRegion_lavender_harbor', 'PoxRegion_harbor_frontier')
    for field in ('object_events', 'coord_events', 'bg_events'):
        town[field] = [e for e in town[field] if not (e.get('script') or '').startswith(stale)]
    found = set()
    for obj in town['object_events']:
        role = obj['script'].replace('PoxLavender_', '').replace(P + 'Lavender', '')
        if role in CREW:
            obj['local_id'] = CREW[role][0]
            obj['script'] = P + 'Lavender' + role
            found.add(role)
        elif role == 'Fisherman':
            # Back on the pier (PierFisherman) once the road is open.
            obj['flag'] = 'FLAG_POX_SS_TICKET'
            found.add(role)
    missing = {*CREW, 'Fisherman'} - found
    if missing:
        raise SystemExit(f'{TOWN}: no south-road {sorted(missing)}')
    save(TOWN, town)
    # The donor's placeholder guards are long recast (lavender.py); their
    # scripts went with frontier.py's old stand-aside lines.
    path = f'data/maps/{TOWN}/scripts.inc'
    put(path, re.sub(r'\nLavenderTown_EventScript_SouthRoadClosed.*\Z', '\n', read(path), flags=re.S).rstrip('\n') + '\n')
    path = 'data/scripts/plastic_ox_region.inc'
    hook, line = f'PoxRegion_Arrival_{TOWN}::\n', f'\tcall {P}LavenderArrival\n'
    region = read(path)
    if hook not in region:
        raise SystemExit(f'{path}: no {hook.strip()}')
    if line not in region:
        put(path, region.replace(hook, hook + line, 1))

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
