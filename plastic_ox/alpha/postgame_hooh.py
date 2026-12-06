"""Postgame Ho-Oh questline (plastic_ox/alpha/POSTGAME_LEGENDARIES.md).

Owns, on top of what postgame.py and build_story.py generate:

* PlasticOx_DanceTheater: once MORTY has set FLAG_POX_PG_KIMONO_CHALLENGE
  (after the Hall of Fame) the five dancers each offer one Lv. 100 ADV OU
  battle and the troupe's mistress by the door keeps count. Before that every
  object falls through to its build_story script, untouched.
* TRAINER_PLASTIC_OX_KIMONO_PG_* (ids 999-1003); parties are authored in
  plastic_ox/alpha/postgame_hooh/trainers.party.
* NavelRock_Up1: the ladder to the summit answers only the RAINBOW WING.
* NavelRock_Top: the original HO-OH descent, at Lv. 100, on the contract's
  CAUGHT/GONE flags.

Called by postgame.install, which also adds the .inc to data/event_scripts.s.
"""
import json
import re
import textwrap
from pathlib import Path

BASE = Path(__file__).with_suffix('')
INC = 'data/scripts/plastic_ox_postgame_hooh.inc'
P = 'PoxPgHoOh_'
THEATER = 'PlasticOx_DanceTheater'
UP1 = 'NavelRock_Up1'
TOP = 'NavelRock_Top'
HIDE = 'FLAG_TEMP_1'                       # NavelRock_Top: HO-OH's object
GATE_SEEN = 'FLAG_POX_PG_NAVEL_SUMMIT_OPENED'     # the wing opened the ladder shaft (line shown once)
BRIEFED = 'FLAG_POX_PG_KIMONO_BRIEFED'       # the mistress explained the challenge
TRAINER_FIRST = 999
STORY_FLAGS = ['FLAG_POX_KIMONO_' + s for s in ('VAPOREON', 'JOLTEON', 'FLAREON', 'ESPEON', 'UMBREON')]
HO_OH_MOVES = ('MOVE_SACRED_FIRE', 'MOVE_RECOVER', 'MOVE_ANCIENT_POWER', 'MOVE_FUTURE_SIGHT')

# Eeveelution (contract order) -> dancer, build_story script she falls back
# to, and her four lines: ask (yes/no), declined, beaten in battle, afterwards.
DANCERS = {
    'JOLTEON': ('Sayo', 'Pox_KimonoJolteon',
                "SAYO: The spark figure is mine. No circle this time and no EEVEE to open it. My six against yours.|I won't hold the tempo down for a CHAMPION. Shall we?",
                "SAYO: Then go and stretch. I'll be on this mark.",
                "Out of step, and I never saw where.",
                "SAYO: You were ahead of the beat the whole way. That's the spark figure answered.|The others won't start until you speak to them."),
    'FLAREON': ('Zuki', 'Pox_KimonoFlareon',
                "ZUKI: The ember figure is not gentle. It leans on you with its whole weight, and whatever fire you throw at it, it keeps.|If you've come for HO-OH's wing you'll take the heat first. Ready?",
                "ZUKI: The brazier will still be lit. Come back when you are.",
                "The ember's out. You put it out fairly.",
                "ZUKI: I gave you everything the ember figure has and you walked through it.|HO-OH's fire is kinder than mine. You'll manage."),
    'VAPOREON': ('Naoko', 'Pox_KimonoTroupe',
                 "NAOKO: I call the figures, so I know what MORTY asked of you. The tide figure is patience.|My VAPOREON and I will outlast you if you let us. Will you dance it?",
                 "NAOKO: The tide comes back in. So may you.",
                 "The tide has gone out. Well danced.",
                 "NAOKO: You never once tried to rush the tide. That is the whole figure.|When all five of us have lost, MORTY will hear of it from me."),
    'ESPEON': ('Kuni', 'Pox_KimonoEspeon',
               "KUNI: The mirror figure hands on whatever it gathers. What my ESPEON builds, another of mine will finish.|I already know you'll say yes. Say it anyway?",
               "KUNI: Hm. Wrong for once. I'll wait.",
               "I saw this ending. I hoped I'd misread it.",
               "KUNI: You broke the chain before it reached its end. Nobody does that twice by luck.|The mirror figure is yours."),
    'UMBREON': ('Miki', 'Pox_KimonoUmbreon',
                "MIKI: The moon figure is danced with the lamps out. You don't see it working until it has.|My UMBREON won't let you leave the floor early. Do you still want it?",
                "MIKI: Sensible. It's a long figure.",
                "The lamps are back on, and you're still standing.",
                "MIKI: The moon step ends facing the tower. Tonight it ended facing you.|That's the moon figure done. I won't ask you to dance it twice."),
}
MATRON_STORY = 'Pox_Kimono'
COUNT_LINES = [
    "None of my five girls has been beaten yet. All five are waiting on the stage.",
    "You have beaten one of my girls. Four are still waiting on the stage.",
    "You have beaten two of my girls. Three are still waiting for you.",
    "You have beaten three of my girls. Two are still waiting for you.",
    "You have beaten four of my girls. One is still waiting, and she watched the other four lose.",
    "All five of my girls, each beaten on her own. HO-OH's rite has not been answered like that since the tower burned.|Go to MORTY. He is outside the sages' office here in ECRUTEAK, pretending to read. He holds the RAINBOW WING for you.",
]
LINES = {
    'MatronBrief': "MORTY sent you, then. He was right to. The wing was never his alone to hand over.|HO-OH watched this city from its tower. When the tower burned the sages kept the records. We kept the steps.|The rite has five figures: spark, ember, tide, mirror and moon. Each of my five girls holds one, and each will test you alone.|SAYO's JOLTEON strikes first. ZUKI's FLAREON burns slowly. NAOKO's VAPOREON outlasts. KUNI's ESPEON hands its strength on. MIKI's UMBREON holds you where you stand.|This is not the dance they do for visitors. Speak to each of them on the stage when you are ready.|Rest between them if you need to. The rite has no clock.",
    'MatronWing': "The RAINBOW WING is where it belongs. Take the ferry from LAVENDER's pier to NAVEL ROCK and climb to the summit.|When HO-OH comes down, stand still. The girls and I will be facing that way.",
    'MatronGone': "HO-OH left NAVEL ROCK, then. It does that.|It circles back to its roost whenever the LEAGUE seats its CHAMPION in the HALL OF FAME again. Keep the wing.",
    'MatronCaught': "The girls felt it before the ferry was back. HO-OH has chosen to travel with someone again.|Bring it past the theater some evening. We would dance the old steps for it once.",
    'GateShut': "A hot wind pours down the ladder shaft and turns {PLAYER} back.|Cut into the rock beside the rungs: THE SUMMIT ANSWERS ONLY THE RAINBOW WING. ECRUTEAK KEEPS ITS RITE.",
    'GateOpen': "The RAINBOW WING grows warm in the BAG. The wind in the ladder shaft dies away.",
    'FlewAway': "HO-OH rose into the cloud and was gone.|The RAINBOW WING is still warm. HO-OH returns to this roost whenever a CHAMPION is seated in the HALL OF FAME.",
}


def text(label, body):
    pages = []
    for paragraph in body.split('|'):
        lines = textwrap.wrap(paragraph, 34)
        pages.append(lines[0] + ''.join(('\\n' if i == 0 else '\\l') + line for i, line in enumerate(lines[1:])))
    return f'{P}Text_{label}::\n\t.string "' + '\\p'.join(pages) + '$"\n'


def guards(story):
    """Before the challenge (or in a harness without triggers) the object runs
    its build_story script exactly as it always has."""
    return (f'\tgoto_if_unset FLAG_POX_TRIGGERS_ENABLED, {story}\n'
            f'\tgoto_if_unset FLAG_SYS_GAME_CLEAR, {story}\n'
            f'\tgoto_if_unset FLAG_POX_PG_KIMONO_CHALLENGE, {story}\n')


def dancer_script(species):
    name, story = DANCERS[species][:2]
    won = f'FLAG_POX_PG_KIMONO_WON_{species}'
    out = f'{P}{name}::\n' + guards(story)
    if species == 'VAPOREON':
        # NAOKO also calls the main-story troupe dance. A player who skipped it
        # can still have it (and the EEVEE) once her own figure is answered.
        out += f'\tgoto_if_unset {won}, {P}{name}Offer\n'
        out += ''.join(f'\tgoto_if_unset {f}, {story}\n' for f in STORY_FLAGS)
        out += f'{P}{name}Offer::\n'
    return out + f'''	lock
	faceplayer
	goto_if_set {won}, {P}{name}Beaten
	msgbox {P}Text_{name}Ask, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, {P}{name}Later
	trainerbattle_no_intro TRAINER_PLASTIC_OX_KIMONO_PG_{species}, {P}Text_{name}Defeat
	setflag {won}
{P}{name}Beaten::
	msgbox {P}Text_{name}Beaten, MSGBOX_DEFAULT
	release
	end
{P}{name}Later::
	msgbox {P}Text_{name}Later, MSGBOX_DEFAULT
	release
	end

'''


def scripts():
    out = '''@ Postgame Ho-Oh questline. Generated by plastic_ox/alpha/postgame_hooh.py.

@ ---- Ecruteak Dance Theater: the five figures, one dancer at a time ----
@ Talk, yes/no, one single battle. The win flag is set the moment the battle
@ is won; a loss blacks out before it and keeps the earlier wins.
'''
    for species in DANCERS:
        out += dancer_script(species)
    out += f'''@ The troupe's mistress keeps count and never battles. MORTY reads the five
@ flags himself, so nothing here is required for the wing. A pending EEVEE
@ gift (main story) still comes first.
{P}Matron::
{guards(MATRON_STORY)}	goto_if_set FLAG_POX_GIFT_KIMONO, {P}MatronTalk
''' + ''.join(f'\tgoto_if_unset {f}, {P}MatronTalk\n' for f in STORY_FLAGS) + f'''	goto {MATRON_STORY}
{P}MatronTalk::
	lock
	faceplayer
	goto_if_set FLAG_POX_PG_CAUGHT_HO_OH, {P}MatronCaught
	goto_if_set FLAG_POX_PG_GOT_RAINBOW_WING, {P}MatronWing
	setvar VAR_0x8008, 0
''' + ''.join(f'\tcall_if_set FLAG_POX_PG_KIMONO_WON_{s}, {P}MatronCount\n' for s in DANCERS) + f'''	goto_if_eq VAR_0x8008, 5, {P}MatronReport
	goto_if_set {BRIEFED}, {P}MatronReport
	msgbox {P}Text_MatronBrief, MSGBOX_DEFAULT
	setflag {BRIEFED}
{P}MatronReport::
	switch VAR_0x8008
''' + ''.join(f'\tcase {n}, {P}MatronSay{n}\n' for n in range(1, 6)) + ''.join(f'''{P}MatronSay{n}::
	msgbox {P}Text_MatronCount{n}, MSGBOX_DEFAULT
	release
	end
''' for n in range(6)) + f'''{P}MatronCount::
	addvar VAR_0x8008, 1
	return
{P}MatronWing::
	goto_if_set FLAG_POX_PG_GONE_HO_OH, {P}MatronGone
	msgbox {P}Text_MatronWing, MSGBOX_DEFAULT
	release
	end
{P}MatronGone::
	msgbox {P}Text_MatronGone, MSGBOX_DEFAULT
	release
	end
{P}MatronCaught::
	msgbox {P}Text_MatronCaught, MSGBOX_DEFAULT
	release
	end

@ ---- Navel Rock, first ladder room: the way up answers the RAINBOW WING ----
@ The room is 3x3; (4,3) and (3,4) are the only tiles beside the ladder at
@ (3,3). VAR_TEMP_1 disarms both once the wing has been checked this visit.
{P}GateEast::
	lockall
	checkitem ITEM_RAINBOW_WING
	goto_if_eq VAR_RESULT, TRUE, {P}GateOpen
	msgbox {P}Text_GateShut, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, {P}Movement_BackEast
	waitmovement 0
	releaseall
	end
{P}GateSouth::
	lockall
	checkitem ITEM_RAINBOW_WING
	goto_if_eq VAR_RESULT, TRUE, {P}GateOpen
	msgbox {P}Text_GateShut, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, {P}Movement_BackSouth
	waitmovement 0
	releaseall
	end
{P}GateOpen::
	setvar VAR_TEMP_1, 1
	goto_if_set {GATE_SEEN}, {P}GateEnd
	setflag {GATE_SEEN}
	msgbox {P}Text_GateOpen, MSGBOX_DEFAULT
{P}GateEnd::
	releaseall
	end
{P}Movement_BackEast:
	walk_right
	step_end
{P}Movement_BackSouth:
	walk_down
	step_end

'''
    for species, (name, _, ask, later, defeat, beaten) in DANCERS.items():
        for label, body in (('Ask', ask), ('Later', later), ('Defeat', defeat), ('Beaten', beaten)):
            out += text(name + label, body) + '\n'
    for n, body in enumerate(COUNT_LINES):
        out += text(f'MatronCount{n}', body) + '\n'
    for label, body in LINES.items():
        out += text(label, body) + '\n'
    return out


def top_scripts():
    """NavelRock_Top/scripts.inc: the Emerald descent scene, kept beat for
    beat; only the level, the moves and the flags are Plastic Ox's."""
    moves = ', '.join(f'move{i + 1}={m}' for i, m in enumerate(HO_OH_MOVES))
    return f'''@ Generated by plastic_ox/alpha/postgame_hooh.py (postgame Ho-Oh questline).
NavelRock_Top_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, NavelRock_Top_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, NavelRock_Top_OnResume
	.byte 0

@ HO-OH is here iff it is neither caught nor gone. {HIDE} hides its object
@ and VAR_TEMP_1 disarms the trigger on the path.
NavelRock_Top_OnTransition:
	setvar VAR_TEMP_1, 1
	setflag {HIDE}
	goto_if_set FLAG_POX_PG_CAUGHT_HO_OH, NavelRock_Top_EventScript_End
	goto_if_set FLAG_POX_PG_GONE_HO_OH, NavelRock_Top_EventScript_End
	setvar VAR_TEMP_1, 0
	clearflag {HIDE}
NavelRock_Top_EventScript_End:
	end

NavelRock_Top_OnResume:
	call_if_set FLAG_SYS_CTRL_OBJ_DELETE, NavelRock_Top_EventScript_TryRemoveHoOh
	end

NavelRock_Top_EventScript_TryRemoveHoOh::
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, Common_EventScript_NopReturn
	removeobject LOCALID_NAVEL_ROCK_HO_OH
	return

NavelRock_Top_EventScript_HoOh::
	lockall
	setvar VAR_TEMP_1, 1
	special SpawnCameraObject
	setvar VAR_0x8004, 3  @ num loops
	setvar VAR_0x8005, 35 @ delay
	special LoopWingFlapSE
	applymovement LOCALID_NAVEL_ROCK_HO_OH, NavelRock_Top_Movement_HoOhAppear
	applymovement LOCALID_CAMERA, NavelRock_Top_Movement_CameraPanUp
	waitmovement 0
	delay 50
	setweather WEATHER_NONE
	doweather
	waitse
	playmoncry SPECIES_HO_OH, CRY_MODE_ENCOUNTER
	delay 30
	waitmoncry
	delay 60
	setvar VAR_0x8004, 3  @ num loops
	setvar VAR_0x8005, 35 @ delay
	special LoopWingFlapSE
	applymovement LOCALID_CAMERA, NavelRock_Top_Movement_CameraPanDown
	applymovement LOCALID_NAVEL_ROCK_HO_OH, NavelRock_Top_Movement_HoOhApproach
	waitmovement 0
	special RemoveCameraObject
	setwildbattle SPECIES_HO_OH, 100
	createmon 1, 0, SPECIES_HO_OH, 100, {moves}
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	setvar VAR_LAST_TALKED, LOCALID_NAVEL_ROCK_HO_OH
	pox_pg_battle_result FLAG_POX_PG_CAUGHT_HO_OH, FLAG_POX_PG_GONE_HO_OH
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, NavelRock_Top_EventScript_Release
	goto_if_eq VAR_RESULT, B_OUTCOME_LOST, NavelRock_Top_EventScript_Release
	goto_if_eq VAR_RESULT, B_OUTCOME_DREW, NavelRock_Top_EventScript_Release
	fadescreenswapbuffers FADE_TO_BLACK
	removeobject LOCALID_NAVEL_ROCK_HO_OH
	fadescreenswapbuffers FADE_FROM_BLACK
	msgbox {P}Text_FlewAway, MSGBOX_DEFAULT
NavelRock_Top_EventScript_Release:
	releaseall
	end

NavelRock_Top_Movement_CameraPanUp:
	walk_up
	walk_up
	walk_up
	step_end

NavelRock_Top_Movement_CameraPanDown:
	delay_16
	delay_16
	walk_down
	walk_down
	walk_down
	step_end

NavelRock_Top_Movement_HoOhApproach:
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_in_place_down
	delay_16
	delay_16
	step_end

NavelRock_Top_Movement_HoOhAppear:
	delay_16
	delay_16
	walk_in_place_down
	walk_in_place_down
	walk_in_place_down
	walk_in_place_down
	step_end
'''


def install_trainers(read, put):
    path = 'include/constants/opponents.h'
    s = read(path)
    for i, species in enumerate(DANCERS, TRAINER_FIRST):
        define = f'#define TRAINER_PLASTIC_OX_KIMONO_PG_{species} {i}\n'
        if define not in s:
            s = s.replace('// End Plastic Ox story trainers.', define + '// End Plastic Ox story trainers.')
    top = TRAINER_FIRST + len(DANCERS)
    for c in ['TRAINERS_COUNT_EMERALD', 'MAX_TRAINERS_COUNT_EMERALD']:
        s = re.sub(r'(#define ' + c + r'\s+)(\d+)', lambda m: m[1] + str(max(top, int(m[2]))), s)
    put(path, s)
    # Same shape as tournament.py: replace each party where it stands so a
    # re-run changes nothing and later appends keep their place.
    s = read('src/data/trainers.party')
    block = r'=== TRAINER_PLASTIC_OX_KIMONO_PG_%s ===\n.*?(?=\n=== |\Z)'
    ours = (BASE / 'trainers.party').read_text()
    missing = []
    for species in DANCERS:
        new = re.search(block % species, ours, flags=re.S)[0].rstrip()
        if re.search(block % species, s, flags=re.S):
            s = re.sub(block % species, lambda m: new + re.search(r'\n*\Z', m[0])[0], s, flags=re.S)
        else:
            missing.append(new)
    if missing:
        s = s.rstrip() + '\n\n' + '\n\n'.join(missing) + '\n'
    put('src/data/trainers.party', s)


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    install_trainers(read, put)

    # --- Dance Theater: the same seven objects, six of them on our scripts ---
    wrap = {story: P + name for name, story, *_ in DANCERS.values()}
    wrap[MATRON_STORY] = P + 'Matron'
    theater = load(THEATER)
    found = set()
    for o in theater['object_events']:
        if o['script'] in wrap:
            o['script'] = wrap[o['script']]
        if o['script'] in wrap.values():
            found.add(o['script'])
    if found != set(wrap.values()):
        raise SystemExit(f'{THEATER}: missing Kimono objects {sorted(set(wrap.values()) - found)}')
    save(THEATER, theater)

    # --- Navel Rock Up1: both tiles beside the ladder check the wing ---
    up1 = load(UP1)
    gates = {(4, 3): P + 'GateEast', (3, 4): P + 'GateSouth'}
    up1['coord_events'] = [c for c in up1['coord_events'] if c.get('script') not in gates.values()] + [
        dict(type='trigger', x=x, y=y, elevation=3, var='VAR_TEMP_1', var_value='0', script=script)
        for (x, y), script in gates.items()]
    save(UP1, up1)

    # --- Navel Rock summit: contract flags instead of the vanilla ones ---
    top = load(TOP)
    birds = [o for o in top['object_events'] if o.get('local_id') == 'LOCALID_NAVEL_ROCK_HO_OH']
    if len(birds) != 1:
        raise SystemExit(f'{TOP}: expected one HO-OH, found {len(birds)}')
    birds[0]['flag'] = HIDE
    save(TOP, top)
    put(f'data/maps/{TOP}/scripts.inc', top_scripts())

    put(INC, scripts())
