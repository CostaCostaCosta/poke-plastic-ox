"""Postgame Deoxys questline (plastic_ox/alpha/POSTGAME_LEGENDARIES.md).

Owns:

* data/scripts/plastic_ox_postgame_deoxys.inc: the Space Center signal
  scientist (foreshadowing, quest, analysis, AURORA TICKET, forme rig) and the
  Meteor Falls fragment;
* MossdeepCity_SpaceCenter_2F: the duty scientist becomes the signal scientist
  (same object, now standing still at his bench);
* MeteorFalls_1F_1R: the meteorite fragment on the high ground of the first
  hall, shown only while the quest is open (FLAG_TEMP_5, set on transition);
* BirthIsland_Exterior / BirthIsland_Harbor (Emerald): the original triangle
  puzzle, now a Lv. 100 DEOXYS on the contract flags, and no donor leftovers.

Engine side: src/plastic_ox_deoxys.c (party lookup, forme change through the
engine's FORM_CHANGE_ITEM_USE table, the encounter's moves).

Called by postgame.install, which also adds the .inc to data/event_scripts.s.
Runs after weather_institute.py and build_story.py's facility pass; both leave
an object alone when its script is a non-facility Pox_ label.
"""
import json
import textwrap

INC = 'data/scripts/plastic_ox_postgame_deoxys.inc'
P = 'PoxDeoxys_'
LAB = 'MossdeepCity_SpaceCenter_2F'
LAB_OBJECT = 'LOCALID_SPACE_CENTER_2F_SCIENTIST'
LAB_SCRIPT = 'Pox_DeoxysScientist'      # Pox_ prefix: build_story's facility pass keeps it
OLD_LAB_SCRIPTS = ('Pox_Facility_MossdeepCity_SpaceCenter_2F_2', 'Pox_FacilityWorker', LAB_SCRIPT)
LAB_XY = (5, 6)
FALLS = 'MeteorFalls_1F_1R'
FRAGMENT_ID = 'LOCALID_POX_METEOR_FRAGMENT'
FRAGMENT_XY = (12, 21)
FRAGMENT_HIDE = 'FLAG_TEMP_5'           # FLAG_TEMP_1 is COZMO's; nothing else on the map uses temps
ISLAND = 'BirthIsland_Exterior'
HARBOR = 'BirthIsland_Harbor'
DEOXYS_HIDE = 'FLAG_TEMP_1'             # DEOXYS only ever appears through addobject
TRIANGLE_HIDE = 'FLAG_TEMP_2'
CAUGHT, GONE = 'FLAG_POX_PG_CAUGHT_DEOXYS', 'FLAG_POX_PG_GONE_DEOXYS'
QUEST, FRAGMENT, TICKET = 'FLAG_POX_PG_DEOXYS_QUEST', 'FLAG_POX_PG_GOT_METEOR_FRAGMENT', 'FLAG_POX_PG_GOT_AURORA_TICKET'
LEVEL = 100
# The Gen 3 level-up list at Lv. 100 leaves HYPER BEAM, COUNTER, EXTREMESPEED
# and MIRROR COAT. These four are Gen 3 level-up moves of the four formes and
# are set by PoxDeoxys_SetWildMoves (src/plastic_ox_deoxys.c).
MOVES = ('PSYCHO_BOOST', 'SUPERPOWER', 'RECOVER', 'EXTREME_SPEED')
FORMES = ('NORMAL', 'ATTACK', 'DEFENSE', 'SPEED')

LINES = {
    'Foreshadow': "Satellite pictures of the coast came back fuzzy again. We've recalibrated twice this week.|It isn't the dish. Something on the ground pulses on our band every ninety seconds, out of the mountains at METEOR FALLS.|Rocks don't transmit. I've written that in the log three times now.",
    'Ask': "You're the CHAMPION. Good. I need somebody who can walk into METEOR FALLS and walk out again.|That pulse on our band doubled in strength the night you entered the HALL OF FAME. Same ninety seconds. Twice the power.|I've narrowed the bearing to the first hall of the falls, on the high ground above the river. A meteorite, I think, and not an old one.|Go in from ROUTE 115 and climb. Bring me a piece of it.",
    'Reminder': "The pulse still comes from the first hall of METEOR FALLS, on the high ground above the river. ROUTE 115 is the near door.|A fragment will do. I only need it under the receiver.",
    'Analyse': "That's it. Hold it there.|Every receiver in the building just jumped. Give me a minute with it.",
    'Analysed': "It isn't transmitting. It's answering. Something else calls every ninety seconds and this rock repeats it.|With the fragment on my bench I get a second bearing. The lines cross far out at sea, south of LAVENDER TOWN. The charts call it BIRTH ISLAND.|Nothing lives there. Something came down on it the week you became CHAMPION.",
    'GiveTicket': "We keep one of these for survey landings. Nobody has ever used it.",
    'TicketAfter': "Show it to the CAPTAIN on the pier south of LAVENDER TOWN. He sails wherever a ticket says.|I'll keep the fragment shielded here. Go and see what's calling it.",
    'TicketReminder': "The source on BIRTH ISLAND hasn't moved. The CAPTAIN on the pier south of LAVENDER TOWN will take your AURORA TICKET.|If you find a pattern out there, answer it in order and waste no steps. That is all the fragment ever did.",
    'Gone': "BIRTH ISLAND went quiet the hour you sailed back. The fragment on my bench went quiet with it.|The falls went quiet once before. They started again the night a CHAMPION entered the HALL OF FAME.|That's two data points and no theory. I'd keep the AURORA TICKET.",
    'Rig': "So that's what was calling. DEOXYS. It reads the fragment the way we read a dial.|The fragment sits in the shielded rig now. Change the field around it and DEOXYS changes its build to match.|Shall I switch it on?",
    'RigOff': "The rig stays warm. Come back when you want it.",
    'RigNoDeoxys': "The rig does nothing by itself. Bring DEOXYS up here with you and I'll switch it on.",
    'RigWhich': "More than one DEOXYS. I'd like that in writing someday. Which one goes in front of the rig?",
    'RigNotDeoxys': "No response from that one. The rig only gets an answer from DEOXYS.",
    'RigSetting': "Which field setting?",
    'RigSame': "{STR_VAR_1} is already built that way. The needle didn't move.",
    'RigDone': "{STR_VAR_1} took its {STR_VAR_2} FORME.|Same POKéMON, different build. Come back whenever you want another setting.",
    'FragmentFound': "A pitted grey rock lies in the gravel. It is warm, and it hums against your palm.",
    'FragmentAfter': "The hum comes every ninety seconds. The SPACE CENTER in MOSSDEEP CITY will want to see this.",
}


def text(label, body, width=34):
    pages = []
    for paragraph in body.split('|'):
        lines = textwrap.wrap(paragraph, width)
        pages.append(lines[0] + ''.join(('\\n' if i == 0 else '\\l') + line for i, line in enumerate(lines[1:])))
    return f'{P}Text_{label}::\n\t.string "' + '\\p'.join(pages) + '$"\n'


def scripts():
    out = f'''@ Postgame Deoxys questline. Generated by plastic_ox/alpha/postgame_deoxys.py.

@ Space Center 2F: the scientist whose satellite pictures keep coming back
@ fuzzy. Every branch reads current flags, so any save picks up where it is.
{LAB_SCRIPT}::
	goto_if_unset FLAG_POX_TRIGGERS_ENABLED, Pox_End
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, {P}Foreshadow
	goto_if_set {CAUGHT}, {P}Rig
	goto_if_set {TICKET}, {P}TicketReminder
	goto_if_set {FRAGMENT}, {P}Analyse
	goto_if_set {QUEST}, {P}Reminder
	msgbox {P}Text_Ask, MSGBOX_DEFAULT
	setflag {QUEST}
	release
	end

{P}Foreshadow::
	msgbox {P}Text_Foreshadow, MSGBOX_DEFAULT
	release
	end

{P}Reminder::
	msgbox {P}Text_Reminder, MSGBOX_DEFAULT
	release
	end

@ The ticket is handed over before the fragment is taken, so a full BAG
@ leaves the player holding the fragment and able to try again.
{P}Analyse::
	msgbox {P}Text_Analyse, MSGBOX_DEFAULT
	closemessage
	turnobject VAR_LAST_TALKED, DIR_NORTH
	playse SE_PC_ON
	delay 80
	faceplayer
	msgbox {P}Text_Analysed, MSGBOX_DEFAULT
	msgbox {P}Text_GiveTicket, MSGBOX_DEFAULT
	giveitem ITEM_AURORA_TICKET
	goto_if_eq VAR_RESULT, FALSE, {P}Release
	removeitem ITEM_METEORITE
	setflag {TICKET}
	msgbox {P}Text_TicketAfter, MSGBOX_DEFAULT
{P}Release::
	release
	end

{P}TicketReminder::
	goto_if_set {GONE}, {P}GoneLine
	msgbox {P}Text_TicketReminder, MSGBOX_DEFAULT
	release
	end
{P}GoneLine::
	msgbox {P}Text_Gone, MSGBOX_DEFAULT
	release
	end

@ The forme rig. PoxDeoxys_CountInParty: VAR_RESULT = DEOXYS in the party,
@ VAR_0x8004 = slot of the first. PoxDeoxys_ChangeForme: slot VAR_0x8004,
@ forme VAR_0x8005 -> 0 not DEOXYS, 1 changed, 2 already that forme.
{P}Rig::
	msgbox {P}Text_Rig, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, {P}RigOff
	specialvar VAR_RESULT, PoxDeoxys_CountInParty
	goto_if_eq VAR_RESULT, 0, {P}RigNoDeoxys
	goto_if_eq VAR_RESULT, 1, {P}RigSetting
	msgbox {P}Text_RigWhich, MSGBOX_DEFAULT
	special ChoosePartyMon
	goto_if_ge VAR_0x8004, PARTY_SIZE, {P}RigOff
	specialvar VAR_RESULT, PoxDeoxys_IsSelectedDeoxys
	goto_if_eq VAR_RESULT, FALSE, {P}RigNotDeoxys
{P}RigSetting::
	message {P}Text_RigSetting
	waitmessage
''' + ''.join(f'\tdynmultipush {P}Text_Forme{i}, {i}\n' for i in range(len(FORMES))) + f'''	dynmultipush {P}Text_FormeCancel, {len(FORMES)}
	dynmultistack 1, 1, FALSE, 6, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	goto_if_ge VAR_RESULT, {len(FORMES)}, {P}RigOff
	copyvar VAR_0x8005, VAR_RESULT
	specialvar VAR_RESULT, PoxDeoxys_ChangeForme
	goto_if_eq VAR_RESULT, 0, {P}RigNotDeoxys
	goto_if_eq VAR_RESULT, 2, {P}RigSame
	closemessage
	playse SE_M_TELEPORT
	waitse
	msgbox {P}Text_RigDone, MSGBOX_DEFAULT
	release
	end
{P}RigOff::
	msgbox {P}Text_RigOff, MSGBOX_DEFAULT
	release
	end
{P}RigNoDeoxys::
	msgbox {P}Text_RigNoDeoxys, MSGBOX_DEFAULT
	release
	end
{P}RigNotDeoxys::
	msgbox {P}Text_RigNotDeoxys, MSGBOX_DEFAULT
	release
	end
{P}RigSame::
	msgbox {P}Text_RigSame, MSGBOX_DEFAULT
	release
	end

@ Meteor Falls 1F 1R: the fragment exists only between the scientist's
@ request and the pick-up. {FRAGMENT_HIDE} hides it otherwise.
{P}FallsOnTransition::
	setflag {FRAGMENT_HIDE}
	goto_if_unset FLAG_SYS_GAME_CLEAR, {P}FallsArrive
	goto_if_unset {QUEST}, {P}FallsArrive
	goto_if_set {FRAGMENT}, {P}FallsArrive
	clearflag {FRAGMENT_HIDE}
{P}FallsArrive::
	goto PoxRegion_Arrival_{FALLS}

{P}Fragment::
	lock
	msgbox {P}Text_FragmentFound, MSGBOX_DEFAULT
	giveitem ITEM_METEORITE
	goto_if_eq VAR_RESULT, FALSE, {P}Release
	setflag {FRAGMENT}
	removeobject VAR_LAST_TALKED
	msgbox {P}Text_FragmentAfter, MSGBOX_DEFAULT
	release
	end

'''
    for label, body in LINES.items():
        out += text(label, body) + '\n'
    for i, forme in enumerate(FORMES):
        out += f'{P}Text_Forme{i}::\n\t.string "{forme}$"\n\n'
    out += f'{P}Text_FormeCancel::\n\t.string "CANCEL$"\n'
    return out


def island_scripts():
    return f'''{ISLAND}_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, {ISLAND}_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, {ISLAND}_OnResume
	map_script MAP_SCRIPT_ON_RETURN_TO_FIELD, {ISLAND}_OnReturnToField
	.byte 0

@ Plastic Ox postgame (plastic_ox/alpha/postgame_deoxys.py): the Gen III
@ triangle puzzle, with a Lv. {LEVEL} DEOXYS on the shared contract flags.
@ {DEOXYS_HIDE} keeps DEOXYS off the map until the puzzle adds it;
@ {TRIANGLE_HIDE} hides the triangle once DEOXYS is caught or gone.

{ISLAND}_OnReturnToField:
	special SetDeoxysRockPalette
	end

{ISLAND}_OnTransition:
	setvar VAR_DEOXYS_ROCK_STEP_COUNT, 0
	setvar VAR_DEOXYS_ROCK_LEVEL, 0
	setflag {DEOXYS_HIDE}
	setflag {TRIANGLE_HIDE}
	goto_if_set {CAUGHT}, {ISLAND}_EventScript_Complete
	goto_if_set {GONE}, {ISLAND}_EventScript_Complete
	clearflag {TRIANGLE_HIDE}
	clearflag FLAG_DEOXYS_ROCK_COMPLETE
	end

{ISLAND}_OnResume:
	call_if_set FLAG_SYS_CTRL_OBJ_DELETE, {ISLAND}_EventScript_TryRemoveDeoxys
	end

{ISLAND}_EventScript_TryRemoveDeoxys::
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Common_EventScript_NopReturn
	removeobject LOCALID_BIRTH_ISLAND_DEOXYS
	return

{ISLAND}_EventScript_Triangle::
	lock
	faceplayer
	special DoDeoxysRockInteraction
	switch VAR_RESULT
	case DEOXYS_ROCK_FAILED,     {ISLAND}_EventScript_Failed
	case DEOXYS_ROCK_PROGRESSED, {ISLAND}_EventScript_Progressed
	case DEOXYS_ROCK_SOLVED,     {ISLAND}_EventScript_Deoxys
	case DEOXYS_ROCK_COMPLETE,   {ISLAND}_EventScript_Complete
	end

@ The actual rock triangle movement is handled by DoDeoxysRockInteraction.
@ Unless the player has solved the puzzle and needs to encounter Deoxys,
@ there's nothing else the script needs to do.
{ISLAND}_EventScript_Failed::
	release
	end

{ISLAND}_EventScript_Progressed::
	release
	end

{ISLAND}_EventScript_Complete::
	release
	end

{ISLAND}_EventScript_Deoxys::
	waitse
	setfieldeffectargument 0, LOCALID_BIRTH_ISLAND_EXTERIOR_ROCK
	setfieldeffectargument 1, MAP_NUM(MAP_BIRTH_ISLAND_EXTERIOR)
	setfieldeffectargument 2, MAP_GROUP(MAP_BIRTH_ISLAND_EXTERIOR)
	dofieldeffect FLDEFF_DESTROY_DEOXYS_ROCK
	playbgm MUS_RG_ENCOUNTER_DEOXYS, FALSE
	waitfieldeffect FLDEFF_DESTROY_DEOXYS_ROCK
	addobject LOCALID_BIRTH_ISLAND_DEOXYS
	applymovement LOCALID_BIRTH_ISLAND_DEOXYS, {ISLAND}_Movement_DeoxysApproach
	waitmovement 0
	waitse
	playmoncry SPECIES_DEOXYS_NORMAL, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	setvar VAR_LAST_TALKED, LOCALID_BIRTH_ISLAND_DEOXYS
	seteventmon SPECIES_DEOXYS_NORMAL, {LEVEL}
	special PoxDeoxys_SetWildMoves
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	pox_pg_battle_result {CAUGHT}, {GONE}
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, {ISLAND}_EventScript_Complete
	goto_if_eq VAR_RESULT, B_OUTCOME_LOST, {ISLAND}_EventScript_Complete
	goto_if_eq VAR_RESULT, B_OUTCOME_DREW, {ISLAND}_EventScript_Complete
	setvar VAR_0x8004, SPECIES_DEOXYS_NORMAL
	goto Common_EventScript_LegendaryFlewAway
	end

{ISLAND}_Movement_DeoxysApproach:
	walk_slow_down
	walk_slow_down
	walk_slow_down
	walk_slow_down
	walk_slow_down
	walk_slow_down
	walk_slow_down
	step_end
'''


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    # --- Space Center 2F: the duty scientist takes the signal desk ---
    lab = load(LAB)
    found = [o for o in lab['object_events'] if o.get('local_id') == LAB_OBJECT]
    if len(found) != 1 or found[0]['script'] not in OLD_LAB_SCRIPTS:
        raise SystemExit(f'{LAB}: duty scientist not found')
    found[0].update(x=LAB_XY[0], y=LAB_XY[1], movement_type='MOVEMENT_TYPE_FACE_DOWN',
                    movement_range_x=0, movement_range_y=0, script=LAB_SCRIPT, flag='0')
    save(LAB, lab)

    # --- Meteor Falls 1F 1R: the fragment, and the transition that shows it ---
    falls = load(FALLS)
    falls['object_events'] = [o for o in falls['object_events'] if o.get('local_id') != FRAGMENT_ID]
    if any((o['x'], o['y']) == FRAGMENT_XY for o in falls['object_events']):
        raise SystemExit(f'{FALLS}: fragment tile is taken')
    falls['object_events'].append(dict(
        local_id=FRAGMENT_ID, graphics_id='OBJ_EVENT_GFX_METEORITE', x=FRAGMENT_XY[0], y=FRAGMENT_XY[1],
        elevation=3, movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0,
        trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0',
        script=P + 'Fragment', flag=FRAGMENT_HIDE))
    save(FALLS, falls)
    path = f'data/maps/{FALLS}/scripts.inc'
    body = read(path)
    old = f'map_script MAP_SCRIPT_ON_TRANSITION, PoxRegion_Arrival_{FALLS}'
    new = f'map_script MAP_SCRIPT_ON_TRANSITION, {P}FallsOnTransition'
    if new not in body:
        if old not in body:
            raise SystemExit(f'{FALLS}: unexpected map script header')
        put(path, body.replace(old, new, 1))

    # --- Birth Island: contract flags on the two existing objects ---
    island = load(ISLAND)
    for local_id, flag in (('LOCALID_BIRTH_ISLAND_EXTERIOR_ROCK', TRIANGLE_HIDE), ('LOCALID_BIRTH_ISLAND_DEOXYS', DEOXYS_HIDE)):
        found = [o for o in island['object_events'] if o.get('local_id') == local_id]
        if len(found) != 1:
            raise SystemExit(f'{ISLAND}: {local_id} not found')
        found[0]['flag'] = flag
    save(ISLAND, island)
    put(f'data/maps/{ISLAND}/scripts.inc', island_scripts())
    # The harbor sailor is PoxPostgame_Dock0 (postgame.py); the donor script is dead.
    put(f'data/maps/{HARBOR}/scripts.inc', f'{HARBOR}_MapScripts::\n\t.byte 0\n')

    put(INC, scripts())
