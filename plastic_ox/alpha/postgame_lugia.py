"""Postgame Lugia questline: The Guardian of the Deep
(plastic_ox/alpha/POSTGAME_LEGENDARIES.md).

The old guide in Cherrygrove, a retired sailor, hands over the SILVER WING
(and the MYSTIC TICKET if the RAINBOW WING has not brought it already) once
the player is Champion with ARTICUNO, ZAPDOS and MOLTRES registered as caught;
the ferry (ferry.py) sails to Navel Rock. MORTY (postgame.py) has no part in
it. This module owns the guide's quest, its three optional pointers, the
shared island's ground floor and the descent:

* CherrygroveCity_hns: Pox_Cherrygrove (build_story.py) hands the guide over
  to PoxPgLugia_Guide once the running shoes are given. State is read from the Hall of
  Fame flag, the Pokedex and the two GOT flags; nothing new is allocated;
* pointers, none of them required: PROF. OAK (PoxPgLugia_OakHint, called from
  frontier.py's postgame OAK), the pier CAPTAIN (PoxPgLugia_QuestOpen, read by
  ferry.py) and the boy near the guide (PoxPgLugia_Neighbor);

* NavelRock_Exterior: the vanilla FLAG_ARRIVED_AT_NAVEL_ROCK transition is
  dropped (nothing reads it here);
* NavelRock_Down01: the ladder down is ringed by two coordinate triggers that
  need the SILVER WING in the BAG (nothing is taken); an inscription on the
  wall says why. The fork itself and the way up are not gated here (the
  RAINBOW WING gate is the Ho-Oh quest's, in NavelRock_Up1);
* NavelRock_Bottom: the original LUGIA scene at Lv. 100 with the contract's
  CAUGHT/GONE flags. FLAG_TEMP_1 hides it, set on transition.

Entrance, B1F, Fork and Down02..Down11 carry no events beyond their warps and
are left as they are. Called by postgame.install.
"""
import json
import textwrap

P = 'PoxPgLugia_'
INC = 'data/scripts/plastic_ox_postgame_lugia.inc'
EXTERIOR, GATE_ROOM, BOTTOM = 'NavelRock_Exterior', 'NavelRock_Down01', 'NavelRock_Bottom'
HIDE = 'FLAG_TEMP_1'                      # not otherwise used on NavelRock_Bottom
GATE_VAR = 'VAR_TEMP_1'                   # 0 on every map load: the gate is armed
GATE_SEEN = 'FLAG_POX_PG_NAVEL_DESCENT_OPENED'   # the wind dropped for the SILVER WING (one-time line)
# The ladder down is (5,5); it can only be stepped on from these two tiles.
# (x, y, script suffix, the step back)
GATE_TILES = ((4, 5, 'West', 'walk_left'), (5, 4, 'North', 'walk_up'))
TOWN = 'CherrygroveCity_hns'
BIRDS = ('ARTICUNO', 'ZAPDOS', 'MOLTRES')
GOT_WING, GOT_TICKET = 'FLAG_POX_PG_GOT_SILVER_WING', 'FLAG_POX_PG_GOT_MYSTIC_TICKET'
INSCRIPTION = (4, 2)                      # wall above the middle of the room
LEVEL = 100
# Lv. 100 level-up would be SWIFT / AEROBLAST / ANCIENT POWER / FUTURE SIGHT.
# All four below are Gen 3 LUGIA level-up moves.
MOVES = ('MOVE_AEROBLAST', 'MOVE_HYDRO_PUMP', 'MOVE_ANCIENT_POWER', 'MOVE_RECOVER')

LINES = {
    'GateShut': "A hard, cold wind pours up the ladder shaft and pushes {PLAYER} back from the edge.|Words are cut into the rock above it: ONLY THE BEARER OF THE SILVER WING GOES DOWN.",
    'GateOpen': "The wind up the ladder shaft drops away to nothing.|The SILVER WING in the BAG has gone cold to the touch.",
    'Inscription': "An inscription, worn smooth by salt:|THE SILVER ONE LEFT ITS TOWER IN ECRUTEAK FOR THE SEA.|ICE, STORM AND FLAME ANSWER WHEN IT CALLS.|ONE FEATHER IT LET FALL ON THE WATER. BEAR IT DOWN, OR GO BACK UP.",
    # The Cherrygrove guide. Before the Hall of Fame he only has his shoes.
    'GuideEarly': "GUIDE: Those shoes have plenty of road left in them.|Come back when you've seen more of the world than I have. Then I'll have a sea story worth your time.",
    'GuideStory': "GUIDE: Many years ago, my ship was caught in a terrible storm.|Just when I thought all was lost, an enormous white POKéMON emerged from beneath the waves.|I've spent my life wondering what it was.|Some say it shares a connection with the three legendary birds of KANTO.",
    'GuideOffer': "GUIDE: What's this?|You've encountered ARTICUNO, ZAPDOS, and MOLTRES?|All three of them!|Then perhaps you're the TRAINER I've been waiting for.|Long ago, I sailed into the waters surrounding a place called NAVEL ROCK.|A terrible storm nearly swallowed my ship.|But from beneath the waves emerged an enormous white POKéMON.|I had never seen anything like it.|When the storm subsided, I found this feather aboard my ship.|I've kept it with me ever since.",
    'GuideSendOff': "I believe that POKéMON still resides somewhere beneath NAVEL ROCK.|Perhaps a TRAINER who has earned the trust of the three legendary birds will be able to find it.|Speak with the ferry captain in LAVENDER TOWN.|And if you do encounter that magnificent POKéMON, give it my thanks.",
    'GuideTicket': "Ah, and take my old MYSTIC TICKET. No captain sails for NAVEL ROCK without seeing one.",
    'GuideBagFull': "GUIDE: Your BAG has no room for it! Clear some space and come back.",
    'GuideAfter': "GUIDE: NAVEL ROCK lies a long way south of the pier at LAVENDER TOWN. The captain there knows the heading.|Keep that feather close. I'd wager it remembers the way down better than I do.",
    'GuideDone': "GUIDE: So you've finally met that POKéMON...|LUGIA, you say?|After all these years, I finally know its name.|Thank you, TRAINER.|You've brought an old sailor's greatest adventure to a wonderful conclusion.",
    'Neighbor': "The old man over there has been talking about his days at sea again.|He seems particularly interested in the legendary bird POKéMON of KANTO.|Maybe you should speak with him!",
    'OakBirds': "OAK: ARTICUNO, ZAPDOS, and MOLTRES...|These three legendary POKéMON are said to share a connection with another powerful POKéMON that lives deep beneath the sea.",
    'OakSailor': "OAK: You've caught all three legendary birds of KANTO!|Remarkable!|That reminds me of an old sailor I once spoke with in CHERRYGROVE CITY.|He claimed to have encountered an enormous POKéMON beneath the waves.|At the time, I couldn't explain his story. But perhaps there was more to it than I realized.|You should pay him a visit.",
    'Left': "LUGIA dove into the black water and did not surface.|The SILVER WING is still cold. The deep keeps its own calendar, and LUGIA will keep to it.",
}


def text(label, body):
    pages = []
    for paragraph in body.split('|'):
        lines = textwrap.wrap(paragraph, 34)
        pages.append(lines[0] + ''.join(('\\n' if i == 0 else '\\l') + line for i, line in enumerate(lines[1:])))
    return f'{P}Text_{label}::\n\t.string "' + '\\p'.join(pages) + '$"\n'


def birds(miss):
    return ''.join(f'\tgetcaughtmon SPECIES_{b}\n\tgoto_if_eq VAR_RESULT, FALSE, {miss}\n' for b in BIRDS)


def quest():
    return f'''@ The SILVER WING quest: the old guide in Cherrygrove. Needs the Hall of Fame
@ and ARTICUNO, ZAPDOS and MOLTRES registered as caught (Pokedex, not party).

@ VAR_RESULT is TRUE while the guide has the SILVER WING to hand over. The
@ optional pointers (OAK, the pier CAPTAIN, the boy in Cherrygrove) read it.
{P}QuestOpen::
	setvar VAR_RESULT, FALSE
	goto_if_unset FLAG_SYS_GAME_CLEAR, {P}Return
	goto_if_set {GOT_WING}, {P}Return
{birds(P + 'QuestShut')}	return
{P}QuestShut::
	setvar VAR_RESULT, FALSE
{P}Return::
	return

@ Entered from the guide's story beat (build_story.py, lockall held) once the
@ running shoes are given. (No script names in these comments:
@ audit_npc_dialogue.py follows every label it reads, comments included.)
{P}Guide::
	faceplayer
	goto_if_set FLAG_POX_PG_CAUGHT_LUGIA, {P}GuideDone
	goto_if_set {GOT_WING}, {P}GuideAfter
	goto_if_unset FLAG_SYS_GAME_CLEAR, {P}GuideEarly
{birds(P + 'GuideStory')}	msgbox {P}Text_GuideOffer, MSGBOX_DEFAULT
	giveitem ITEM_SILVER_WING
	goto_if_eq VAR_RESULT, FALSE, {P}GuideBagFull
	setflag {GOT_WING}
	msgbox {P}Text_GuideSendOff, MSGBOX_DEFAULT
	call {P}GuideTicket
	releaseall
	end
{P}GuideEarly::
	msgbox {P}Text_GuideEarly, MSGBOX_DEFAULT
	releaseall
	end
{P}GuideStory::
	msgbox {P}Text_GuideStory, MSGBOX_DEFAULT
	releaseall
	end
{P}GuideBagFull::
	msgbox {P}Text_GuideBagFull, MSGBOX_DEFAULT
	releaseall
	end
@ A ticket that did not fit the first time is offered again here.
{P}GuideAfter::
	call {P}GuideTicket
	msgbox {P}Text_GuideAfter, MSGBOX_DEFAULT
	releaseall
	end
{P}GuideDone::
	msgbox {P}Text_GuideDone, MSGBOX_DEFAULT
	releaseall
	end
@ The MYSTIC TICKET comes with whichever wing is first (MORTY's RAINBOW WING
@ sets the same flag).
{P}GuideTicket::
	goto_if_set {GOT_TICKET}, {P}Return
	msgbox {P}Text_GuideTicket, MSGBOX_DEFAULT
	giveitem ITEM_MYSTIC_TICKET
	goto_if_eq VAR_RESULT, FALSE, {P}Return
	setflag {GOT_TICKET}
	return

@ The boy near the guide, while the wing is waiting.
{P}Neighbor::
	msgbox {P}Text_Neighbor, MSGBOX_DEFAULT
	release
	end

@ PROF. OAK after the Hall of Fame (called from frontier.py's postgame OAK):
@ the birds until the SILVER WING is handed over, then nothing.
{P}OakHint::
	goto_if_set {GOT_WING}, {P}Return
{birds(P + 'OakBirds')}	msgbox {P}Text_OakSailor, MSGBOX_DEFAULT
	return
{P}OakBirds::
	msgbox {P}Text_OakBirds, MSGBOX_DEFAULT
	return

'''


def scripts():
    shake = '''	playse SE_THUNDERSTORM_STOP
	setvar VAR_0x8004, 0  @ vertical pan
	setvar VAR_0x8005, 3  @ horizontal pan
	setvar VAR_0x8006, 4  @ num shakes
	setvar VAR_0x8007, 2  @ shake delay
	special ShakeCamera
	delay 30
'''
    ivs = ', '.join(f'{stat}Iv=MAX_PER_STAT_IVS' for stat in ('hp', 'atk', 'def', 'speed', 'spAtk', 'spDef'))
    moves = ', '.join(f'move{i + 1}={m}' for i, m in enumerate(MOVES))
    out = f'''@ Postgame Lugia questline. Generated by plastic_ox/alpha/postgame_lugia.py.

@ NavelRock_Down01: the ladder down needs the SILVER WING in the BAG. Nothing
@ is taken. {GATE_VAR} is 0 on every map load; a pass sets it for this visit.
'''
    for _, _, side, step in GATE_TILES:
        out += f'''{P}Gate{side}::
	lockall
	call {P}GateCheck
	goto_if_eq VAR_RESULT, TRUE, {P}GateEnd
	applymovement LOCALID_PLAYER, {P}Movement_Back{side}
	waitmovement 0
	releaseall
	end
'''
    out += f'''{P}GateEnd::
	releaseall
	end

{P}GateCheck::
	checkitem ITEM_SILVER_WING
	goto_if_eq VAR_RESULT, FALSE, {P}GateShut
	setvar {GATE_VAR}, 1
	goto_if_set {GATE_SEEN}, {P}GatePass
	setflag {GATE_SEEN}
	msgbox {P}Text_GateOpen, MSGBOX_DEFAULT
	closemessage
{P}GatePass::
	setvar VAR_RESULT, TRUE
	return
{P}GateShut::
	msgbox {P}Text_GateShut, MSGBOX_DEFAULT
	closemessage
	setvar VAR_RESULT, FALSE
	return

'''
    for _, _, side, step in GATE_TILES:
        out += f'''{P}Movement_Back{side}:
	{step}
	step_end
'''
    out += f'''
{P}Inscription::
	msgbox {P}Text_Inscription, MSGBOX_SIGN
	end

@ NavelRock_Bottom: LUGIA is there unless it is caught, or gone until the next
@ Hall of Fame (PoxPostgame_Respawn).
{P}BottomOnTransition::
	goto_if_set FLAG_POX_PG_CAUGHT_LUGIA, {P}BottomHide
	goto_if_set FLAG_POX_PG_GONE_LUGIA, {P}BottomHide
	end
{P}BottomHide::
	setflag {HIDE}
	end

{P}BottomOnResume::
	call_if_set FLAG_SYS_CTRL_OBJ_DELETE, {P}TryRemoveLugia
	end
{P}TryRemoveLugia::
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Common_EventScript_NopReturn
	removeobject LOCALID_NAVEL_ROCK_LUGIA
	return

{P}Lugia::
	lock
	faceplayer
	waitse
	delay 20
{shake}{shake}	delay 50
	waitse
	playmoncry SPECIES_LUGIA, CRY_MODE_ENCOUNTER
	waitmoncry
	delay 20
	setwildbattle SPECIES_LUGIA, {LEVEL}
	createmon 1, 0, SPECIES_LUGIA, {LEVEL}, {ivs}, {moves}
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	pox_pg_battle_result FLAG_POX_PG_CAUGHT_LUGIA, FLAG_POX_PG_GONE_LUGIA
	goto_if_set FLAG_POX_PG_GONE_LUGIA, {P}Left
	release
	end
{P}Left::
	fadescreenswapbuffers FADE_TO_BLACK
	removeobject LOCALID_NAVEL_ROCK_LUGIA
	fadescreenswapbuffers FADE_FROM_BLACK
	msgbox {P}Text_Left, MSGBOX_DEFAULT
	release
	end

'''
    return out + quest() + ''.join(text(k, v) + '\n' for k, v in LINES.items())


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    # --- arrival: no vanilla arrival flag ---
    put(f'data/maps/{EXTERIOR}/scripts.inc', f'{EXTERIOR}_MapScripts::\n\t.byte 0\n')

    # --- the descent gate and its inscription ---
    room = load(GATE_ROOM)
    room['coord_events'] = [c for c in room['coord_events'] if not c.get('script', '').startswith(P)] + [
        dict(type='trigger', x=x, y=y, elevation=3, var=GATE_VAR, var_value='0', script=f'{P}Gate{side}')
        for x, y, side, _ in GATE_TILES]
    room['bg_events'] = [b for b in room['bg_events'] if not b.get('script', '').startswith(P)] + [
        dict(type='sign', x=INSCRIPTION[0], y=INSCRIPTION[1], elevation=0,
             player_facing_dir='BG_EVENT_PLAYER_FACING_NORTH', script=P + 'Inscription')]
    save(GATE_ROOM, room)

    # --- LUGIA ---
    bottom = load(BOTTOM)
    lugia = [o for o in bottom['object_events'] if o.get('local_id') == 'LOCALID_NAVEL_ROCK_LUGIA']
    if len(lugia) != 1 or len(bottom['object_events']) != 1:
        raise SystemExit(f'{BOTTOM}: expected LUGIA alone')
    lugia[0].update(script=P + 'Lugia', flag=HIDE)
    save(BOTTOM, bottom)
    put(f'data/maps/{BOTTOM}/scripts.inc', f'''{BOTTOM}_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, {P}BottomOnTransition
	map_script MAP_SCRIPT_ON_RESUME, {P}BottomOnResume
	.byte 0
''')

    # --- Cherrygrove: the boy near the guide points at him while the wing waits ---
    path = f'data/maps/{TOWN}/scripts.inc'
    body = read(path)
    hook = f'\tcall {P}QuestOpen\n\tgoto_if_eq VAR_RESULT, TRUE, {P}Neighbor\n'
    if hook not in body:
        head = 'CherrygroveCity_EventScript_Boy::\n\tlock\n\tfaceplayer\n'
        if head not in body:
            raise SystemExit(f'{TOWN}: unexpected boy script')
        put(path, body.replace(head, head + hook, 1))

    put(INC, scripts())


if __name__ == '__main__':
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    install(lambda p: (root / p).read_text() if (root / p).exists() else '',
            lambda p, s: ((root / p).parent.mkdir(parents=True, exist_ok=True), (root / p).write_text(s)))
