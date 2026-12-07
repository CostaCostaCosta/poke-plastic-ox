"""Postgame Mew questline: DR. FUJI, the last guardian (plastic_ox/alpha/POSTGAME_LEGENDARIES.md).

Hall of Fame -> BLAINE outside the Pokemon Mansion gives the OLD SEA MAP ->
MR. FUJI has left Lavender -> the CAPTAIN sails to Faraway Island -> DR. FUJI
blocks the way to MEW and battles (ADV Ubers six) -> MEW's hide-and-seek and
Cerulean Cave both open on FLAG_POX_PG_BEAT_DR_FUJI, which is DR. FUJI's own
trainer flag (include/constants/flags.h TRAINER_FLAG).

Owns, on top of the maps other modules generate:

* data/scripts/plastic_ox_postgame_mew.inc (everything below, prefix PoxPgMew_);
* CinnabarIsland_Frlg: BLAINE at the Mansion door from the Hall of Fame (and
  his own badge) until DR. FUJI is beaten; CinnabarIsland_Gym_Frlg: the gym
  BLAINE is away for exactly that long;
* LavenderTown_VolunteerPokemonHouse_Frlg: FUJI is away from the OLD SEA MAP
  until he is beaten; the girl and the youngster say so, and say he is back;
* FarawayIsland_Entrance: DR. FUJI on the one-tile neck below the forest
  mouth, the trainer battle, the notice by the landing;
  FarawayIsland_Interior (Emerald): the vanilla hide-and-seek at Lv. 100 on
  the contract flags, only once DR. FUJI is beaten;
* CeruleanCity_Frlg: the Cerulean Cave guard stays after the Hall of Fame,
  points at BLAINE, and steps aside once DR. FUJI is beaten;
* PokemonMansion_2F_Frlg: the page in FUJI's hand folded into the station log
  (main-story foreshadowing). The first questline's records cabinet on B1F is
  removed;
* TRAINER_PLASTIC_OX_DR_FUJI (party in plastic_ox/alpha/postgame_mew/trainers.party).

The Entrance sailor's script belongs to postgame.py and the CAPTAIN's chart to
ferry.py. src/faraway_island.c reads the contract flags. Installed by
postgame.install, after lavender.py, cinnabar.py, south_isles.py and ferry.py.
"""
import json
import re
import textwrap
from pathlib import Path

BASE = Path(__file__).with_suffix('')
INC = 'data/scripts/plastic_ox_postgame_mew.inc'
P = 'PoxPgMew_'
HOUSE = 'LavenderTown_VolunteerPokemonHouse_Frlg'
CINNABAR = 'CinnabarIsland_Frlg'
GYM = 'CinnabarIsland_Gym_Frlg'
CERULEAN = 'CeruleanCity_Frlg'
MANSION_2F = 'PokemonMansion_2F_Frlg'
MANSION_B1F = 'PokemonMansion_B1F_Frlg'
ENTRANCE = 'FarawayIsland_Entrance'
INTERIOR = 'FarawayIsland_Interior'
LOG_XY = (6, 31)        # 2F: the station log south_isles.py rewrote
BLAINE_XY = (9, 4)      # Cinnabar: beside the Mansion door (8,3)
FUJI_XY = (22, 9)       # Faraway Island: the only tile leading to the forest mouth (22,7)
GUARD_XY = (1, 13)      # Cerulean: in front of the cave mouth (1,12)
GUARD_ASIDE = (2, 13)
HIDE = 'FLAG_TEMP_1'    # Faraway Island interior only; also read by src/faraway_island.c
NPC_HIDE = 'FLAG_TEMP_2'    # set on transition: hides the Mansion BLAINE / the island FUJI
BLAINE_OUT = 'FLAG_TEMP_3'  # set on transition while BLAINE is at the Mansion; hides the gym BLAINE
BEAT = 'FLAG_POX_PG_BEAT_DR_FUJI'
GOT_MAP = 'FLAG_POX_PG_GOT_OLD_SEA_MAP'
TRAINER = ('TRAINER_PLASTIC_OX_DR_FUJI', 1004)
LEVEL = 100

LINES = {
    # --- Mansion 2F: one page folded into the station log (main story) ---
    'LogPage': "Folded into the log is one page in FUJI's hand.|We brought a single eyelash back from an island the charts leave out. The POKéMON it came from we named MEW.|MEW would not be stored. Every state we kept of it came back empty.||So this house stopped trying to keep it and began trying to build it. I signed the order.|The second one was stronger than the tanks, and then stronger than the house. It left by the roof.|I will not write down where the island is.",
    # --- Cerulean Cave guard, from the Hall of Fame on ---
    'GuardChampion': "Congratulations on becoming the CHAMPION!|Unfortunately, I can't let you into this cave just yet.|An extraordinarily powerful POKéMON has been found deep inside. A former researcher has asked the LEAGUE to restrict access until further notice.||I hear BLAINE on CINNABAR ISLAND knows something about this POKéMON. Perhaps you should speak with him.",
    'GuardOpen': "We've received word from DR. FUJI. You're free to enter, CHAMPION.|Although, you're not the first TRAINER to venture inside. A young man wearing a red cap entered recently. He hardly said a word.|Be careful in there.",
    # --- BLAINE at the Mansion door ---
    'Blaine': "BLAINE: Hah! CHAMPION! I was hoping you would come by.|Many years ago, this mansion was home to a remarkable research project. An old friend and I studied a POKéMON said to hold the secrets of all POKéMON life.||With GIOVANNI's money behind us, we tried to create the world's strongest POKéMON.|Our ambition got the better of us. You can see what remains of our work.||My colleague never forgave himself for what happened here. You know him as MR. FUJI. Back then, we called him DR. FUJI.|Lately there are reports of a powerful POKéMON living deep within CERULEAN CAVE. FUJI believes it may be the very POKéMON we created all those years ago.||He visited me not long ago and asked that I give you this.",
    'BlaineMap': "BLAINE: That map is one of the few records of our research to survive. FUJI has kept it hidden for many years.|Why he wants you to have it now, I cannot say.|Take it to LAVENDER TOWN. I'm sure he has something to tell you.",
    'BlaineNoRoom': "BLAINE: Your BAG is full! Make room. I'm not carrying FUJI's map around this island another day.",
    'BlaineWait': "BLAINE: Take the OLD SEA MAP to LAVENDER TOWN. FUJI wouldn't have parted with it without a reason.|Me? I'll stand here a while longer. This old house and I have things to say to each other.",
    # --- FUJI's house while he is away, and once he is back ---
    'GirlAway': "MR. FUJI? I'm afraid he's not here.|He left not long ago. I haven't seen him this restless in years.|He said there was somewhere he needed to visit one last time.",
    'YoungsterAway': "I heard MR. FUJI chartered a boat south of town.|He didn't tell us where he was going. Perhaps the CAPTAIN knows something?",
    'GirlBack': "MR. FUJI came home with sand in his shoes. He hums while he feeds everyone now.",
    'YoungsterBack': "MR. FUJI is back from his trip. He won't say where the boat took him, but he sleeps past dawn these days.",
    # --- DR. FUJI on Faraway Island. FUJI keeps his voice down: no exclamation marks. ---
    'FujiStory': "FUJI: So, BLAINE gave you the map. I thought you might find your way here.|It has been many years since I last set foot on this island.|Long before you knew me, I was a researcher. I traveled the world studying POKéMON, searching for the secrets of life itself.||When we discovered MEW, I believed those secrets were finally within our grasp.|But our desire for knowledge became a desire for power. What we created brought suffering to the very POKéMON we sought to understand.||I left MEW to this island so that it might live peacefully, far from people like the man I once was.|For many years, I believed that keeping this island hidden was the only way to protect it.||Recently, I learned that MEWTWO had survived and taken refuge in CERULEAN CAVE.|I asked the POKéMON LEAGUE to seal the entrance. I feared that someone might seek to exploit its power once again.|But I have grown old. I cannot remain the guardian of these secrets forever.",
    'FujiChallenge': "In my younger days, I traveled with some extraordinary POKéMON. Together, we visited places few people have ever seen.|Though I abandoned my research, my companions never abandoned me.||There is one last thing I must ask of you. I would like to battle alongside them one last time.|Show me what you and your POKéMON have learned on your journey, CHAMPION.",
    'FujiRematch': "FUJI: You came back. I am glad of it.|My companions are rested, and I hope yours are too. Once more, then, CHAMPION.",
    'FujiDefeat': "Wonderful. Truly wonderful.",
    'FujiAfter': "FUJI: I had almost forgotten what it felt like to battle alongside my old friends.|There was a time when I believed that the strength of a POKéMON could be measured and manufactured. How foolish I was.|You have given an old man a memory he will treasure.||MEW lives just beyond here. Whether it chooses to accompany you is a decision that belongs to MEW alone.|As for MEWTWO, I will inform the LEAGUE that you may enter CERULEAN CAVE. I believe you are someone I can trust.||If you encounter MEWTWO, please remember… it never asked to be created.",
    # --- MR. FUJI, home again ---
    'FujiHome': "FUJI: It was good to see that island again.|For many years, I thought of it as a place where I had left my past behind. Now, I think of it as a place where I finally made peace with it.|The LEAGUE has been informed that you may enter CERULEAN CAVE. Thank you, CHAMPION.",
    'FujiMew': "FUJI: Ah… my old friend. After all these years, you haven't changed at all.|I'm glad you've found someone to share your adventures with. Take good care of one another.",
    'FujiGone': "FUJI: So MEW slipped away from you. It did the same to us for a month.|MEW keeps its own calendar. Stand in the HALL OF FAME once more, and I expect the grass on FARAWAY ISLAND will be moving again.",
    # --- Faraway Island: the notice by the landing ---
    'Sign': "The paint has faded almost to nothing.|“…6th day. We take nothing more from this island.|If anyone lands here again, let it be someone kind. With that hope I leave. F…”",
}


# '|' starts a new page, '||' a new message box: one box is one string in
# gStringVar4, so a long speech is several of them.
BOX_LIMIT = 380


def parts(label):
    chunks = LINES[label].split('||')
    return [(f'{P}Text_{label}' + (str(i + 1) if len(chunks) > 1 else ''), chunk) for i, chunk in enumerate(chunks)]


def text(label):
    out = ''
    for name, chunk in parts(label):
        pages = []
        for paragraph in chunk.split('|'):
            lines = textwrap.wrap(paragraph, 34)
            pages.append(lines[0] + ''.join(('\\n' if i == 0 else '\\l') + line for i, line in enumerate(lines[1:])))
        body = '\\p'.join(pages)
        if len(body) > BOX_LIMIT:
            raise SystemExit(f'{name}: {len(body)} characters in one message box')
        out += f'{name}::\n\t.string "{body}$"\n\n'
    return out


def say(label):
    return ''.join(f'\tmsgbox {name}, MSGBOX_DEFAULT\n' for name, _ in parts(label))


def scripts():
    out = f'''@ Postgame Mew questline. Generated by plastic_ox/alpha/postgame_mew.py.
@ {BEAT} is DR. FUJI's trainer flag: it opens MEW and Cerulean Cave.

@ ---- Cerulean Cave mouth ----
{P}CaveGuard::
	lock
	faceplayer
	goto_if_set {BEAT}, {P}CaveGuardOpen
	goto_if_set FLAG_SYS_GAME_CLEAR, {P}CaveGuardChampion
	msgbox CeruleanCity_Text_CaveClosedUntilHallOfFame, MSGBOX_DEFAULT
	release
	end
{P}CaveGuardChampion::
{say('GuardChampion')}	release
	end
{P}CaveGuardOpen::
{say('GuardOpen')}	release
	end
@ Called from CeruleanCity_OnTransition once DR. FUJI is beaten.
{P}CaveGuardAside::
	setobjectxyperm LOCALID_CERULEAN_CAVE_GUARD, {GUARD_ASIDE[0]}, {GUARD_ASIDE[1]}
	return

@ ---- Cinnabar: BLAINE at the Mansion door ----
@ {BLAINE_OUT} is set while he is out here: Champion, his badge won, DR. FUJI
@ not yet beaten. The gym BLAINE hides on it; the Mansion BLAINE on {NPC_HIDE}.
{P}BlaineWhere::
	clearflag {BLAINE_OUT}
	setflag {NPC_HIDE}
	goto_if_unset FLAG_SYS_GAME_CLEAR, Common_EventScript_NopReturn
	goto_if_unset FLAG_BADGE05_GET, Common_EventScript_NopReturn
	goto_if_set {BEAT}, Common_EventScript_NopReturn
	setflag {BLAINE_OUT}
	clearflag {NPC_HIDE}
	return
{P}CinnabarOnTransition::
	call {P}BlaineWhere
	goto PoxRegion_Arrival_CinnabarIsland_Frlg
{P}GymOnTransition::
	call {P}BlaineWhere
	end
{P}Blaine::
	lock
	faceplayer
	goto_if_set {GOT_MAP}, {P}BlaineWait
{say('Blaine')}	giveitem ITEM_OLD_SEA_MAP
	goto_if_eq VAR_RESULT, FALSE, {P}BlaineNoRoom
	setflag {GOT_MAP}
{say('BlaineMap')}	release
	end
{P}BlaineNoRoom::
	msgbox {P}Text_BlaineNoRoom, MSGBOX_DEFAULT
	release
	end
{P}BlaineWait::
	msgbox {P}Text_BlaineWait, MSGBOX_DEFAULT
	release
	end

@ ---- FUJI's house ----
@ lavender.py's rule first (FUJI is home once rescued), then: away from the
@ OLD SEA MAP until he is beaten on the island.
{P}HouseOnTransition::
	call_if_unset FLAG_POX_FUJI_RESCUED, PoxLavender_HideHouseFuji
	call_if_set FLAG_POX_FUJI_RESCUED, PoxLavender_ShowHouseFuji
	call_if_set {GOT_MAP}, {P}HouseFujiAway
	end
{P}HouseFujiAway::
	goto_if_set {BEAT}, Common_EventScript_NopReturn
	setflag FLAG_POX_HIDE_HOUSE_FUJI
	return
@ Until he is beaten (and while the EEVEE is still owed) this is lavender.py's FUJI.
{P}Fuji::
	goto_if_unset {BEAT}, PoxLavender_HouseFuji
	goto_if_unset FLAG_POX_GIFT_FUJI, PoxLavender_HouseFuji
	lock
	faceplayer
	msgbox {P}Text_FujiHome, MSGBOX_DEFAULT
	checkspecies SPECIES_MEW
	goto_if_eq VAR_RESULT, TRUE, {P}FujiMew
	goto_if_set FLAG_POX_PG_CAUGHT_MEW, {P}FujiEnd
	goto_if_unset FLAG_POX_PG_GONE_MEW, {P}FujiEnd
	msgbox {P}Text_FujiGone, MSGBOX_DEFAULT
{P}FujiEnd::
	release
	end
{P}FujiMew::
	msgbox {P}Text_FujiMew, MSGBOX_DEFAULT
	release
	end
'''
    for who in ('Girl', 'Youngster'):
        out += f'''{P}House{who}::
	goto_if_unset {GOT_MAP}, PoxLavender_House{who}
	lock
	faceplayer
	goto_if_set {BEAT}, {P}House{who}Back
{say(who + 'Away')}	release
	end
{P}House{who}Back::
	msgbox {P}Text_{who}Back, MSGBOX_DEFAULT
	release
	end
'''
    out += f'''
@ ---- Faraway Island: DR. FUJI ----
{P}IslandOnTransition::
	call_if_set {BEAT}, {P}IslandFujiGone
	end
{P}IslandFujiGone::
	setflag {NPC_HIDE}
	return
@ A loss whites out before the script resumes, so everything after the battle
@ is the win. The trainer flag ({BEAT}) is set by the battle itself; the
@ setflag only spells it out.
{P}DrFuji::
	lock
	faceplayer
	goto_if_set FLAG_POX_PG_FUJI_MET, {P}DrFujiRematch
{say('FujiStory')}{say('FujiChallenge')}	setflag FLAG_POX_PG_FUJI_MET
	goto {P}DrFujiBattle
{P}DrFujiRematch::
	msgbox {P}Text_FujiRematch, MSGBOX_DEFAULT
{P}DrFujiBattle::
	trainerbattle_no_intro {TRAINER[0]}, {P}Text_FujiDefeat
	setflag {BEAT}
{say('FujiAfter')}	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_POX_FARAWAY_FUJI
	fadescreen FADE_FROM_BLACK
	release
	end

@ Mansion 2F: the station log, then the page folded into it.
{P}StationLog::
	lockall
	msgbox PokemonMansion_1F_Text_ChristenedDiscoveredMonMew, MSGBOX_DEFAULT
{say('LogPage')}	releaseall
	end

'''
    return out + ''.join(text(label) for label in LINES)


# Emerald's Faraway Island with the contract's flags: the hide-and-seek, the
# grass and MEW's movement are untouched (src/faraway_island.c).
ENTRANCE_SCRIPTS = f'''{ENTRANCE}_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, {P}IslandOnTransition
	.byte 0

{ENTRANCE}_EventScript_SetCloudsWeather::
	setweather WEATHER_SUNNY_CLOUDS
	doweather
	end

{ENTRANCE}_EventScript_ClearWeather::
	setweather WEATHER_NONE
	doweather
	end

@ The sailor is postgame.py's PoxPostgame_Dock2; DR. FUJI is {P}DrFuji.

{ENTRANCE}_EventScript_Sign::
	msgbox {P}Text_Sign, MSGBOX_SIGN
	end
'''

OLD_ON_TRANSITION = f'''{INTERIOR}_OnTransition:
	setvar VAR_FARAWAY_ISLAND_STEP_COUNTER, 0
	setvar VAR_TEMP_1, 1
	call_if_unset FLAG_CAUGHT_MEW, {INTERIOR}_EventScript_TryShowMew
	end

{INTERIOR}_EventScript_TryShowMew::
	goto_if_set FLAG_DEFEATED_MEW, Common_EventScript_NopReturn
	clearflag FLAG_HIDE_MEW
	setvar VAR_TEMP_1, 0
	return
'''
# What the first questline wrote (no DR. FUJI gate).
PREV_ON_TRANSITION = f'''@ MEW is here iff it is neither caught nor gone (postgame contract). {HIDE}
@ hides it for this visit; PoxPostgame_Respawn clears GONE at the Hall of Fame.
{INTERIOR}_OnTransition:
	setvar VAR_FARAWAY_ISLAND_STEP_COUNTER, 0
	setvar VAR_TEMP_1, 1
	setflag {HIDE}
	call_if_unset FLAG_POX_PG_CAUGHT_MEW, {INTERIOR}_EventScript_TryShowMew
	end

{INTERIOR}_EventScript_TryShowMew::
	goto_if_set FLAG_POX_PG_GONE_MEW, Common_EventScript_NopReturn
	clearflag {HIDE}
	setvar VAR_TEMP_1, 0
	return
'''
NEW_ON_TRANSITION = f'''@ MEW is here iff DR. FUJI is beaten and it is neither caught nor gone
@ (postgame contract). {HIDE} hides it for this visit; PoxPostgame_Respawn
@ clears GONE at the Hall of Fame.
{INTERIOR}_OnTransition:
	setvar VAR_FARAWAY_ISLAND_STEP_COUNTER, 0
	setvar VAR_TEMP_1, 1
	setflag {HIDE}
	call_if_unset FLAG_POX_PG_CAUGHT_MEW, {INTERIOR}_EventScript_TryShowMew
	end

{INTERIOR}_EventScript_TryShowMew::
	goto_if_unset {BEAT}, Common_EventScript_NopReturn
	goto_if_set FLAG_POX_PG_GONE_MEW, Common_EventScript_NopReturn
	clearflag {HIDE}
	setvar VAR_TEMP_1, 0
	return
'''
OLD_BATTLE = f'''	seteventmon SPECIES_MEW, 30
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, {INTERIOR}_EventScript_MewDefeated
	goto_if_eq VAR_RESULT, B_OUTCOME_RAN, {INTERIOR}_EventScript_PlayerOrMewRan
	goto_if_eq VAR_RESULT, B_OUTCOME_PLAYER_TELEPORTED, {INTERIOR}_EventScript_PlayerOrMewRan
	goto_if_eq VAR_RESULT, B_OUTCOME_MON_TELEPORTED, {INTERIOR}_EventScript_PlayerOrMewRan
	setflag FLAG_CAUGHT_MEW
	release
	end

{INTERIOR}_EventScript_MewDefeated::
	setflag FLAG_DEFEATED_MEW
	setvar VAR_0x8004, SPECIES_MEW
	goto Common_EventScript_LegendaryFlewAway
	end

{INTERIOR}_EventScript_PlayerOrMewRan::
	setvar VAR_0x8004, SPECIES_MEW
	goto Common_EventScript_LegendaryFlewAway
	end
'''
NEW_BATTLE = f'''	seteventmon SPECIES_MEW, {LEVEL}
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	@ Caught: CAUGHT for good. Beaten, fled from, or MEW itself left: GONE
	@ until the next Hall of Fame. A blackout never gets here.
	pox_pg_battle_result FLAG_POX_PG_CAUGHT_MEW, FLAG_POX_PG_GONE_MEW
	goto_if_set FLAG_POX_PG_GONE_MEW, {INTERIOR}_EventScript_MewGone
	release
	end

{INTERIOR}_EventScript_MewGone::
	setvar VAR_0x8004, SPECIES_MEW
	goto Common_EventScript_LegendaryFlewAway
	end
'''
# Cutting MEW's grass ends this visit's game only: neither CAUGHT nor GONE.
OLD_CUT = '\tfadescreenswapbuffers FADE_TO_BLACK\n\tsetflag FLAG_HIDE_MEW\n'
NEW_CUT = f'\tfadescreenswapbuffers FADE_TO_BLACK\n\tsetflag {HIDE}\n'

# Cerulean Cave mouth: the guard no longer leaves at the Hall of Fame.
OLD_CERULEAN_TRANSITION = '''	call_if_unset FLAG_GOT_SS_TICKET, CeruleanCity_EventScript_BlockExits
	end
'''
NEW_CERULEAN_TRANSITION = f'''	call_if_unset FLAG_GOT_SS_TICKET, CeruleanCity_EventScript_BlockExits
	call_if_set {BEAT}, {P}CaveGuardAside
	end
'''
OLD_GUARD = '''@ Plastic Ox: the post-game Cerulean Cave (the Mt. Silver interior) opens
@ here, at its FRLG mouth; this guard hides on FLAG_SYS_GAME_CLEAR.
CeruleanCity_EventScript_CeruleanCaveGuard::
	lock
	faceplayer
	msgbox CeruleanCity_Text_CaveClosedUntilHallOfFame, MSGBOX_NPC
	release
	end
'''
NEW_GUARD = f'''@ Plastic Ox: the post-game Cerulean Cave (the Mt. Silver interior) opens
@ here, at its FRLG mouth. The guard blocks it until DR. FUJI is beaten on
@ Faraway Island, then steps aside. The script is postgame_mew.py's; its
@ name stays out of this comment because audit_npc_dialogue.py reads tokens.
CeruleanCity_EventScript_CeruleanCaveGuard::
	goto {P}CaveGuard
'''


def install_trainer(read, put):
    """Same shape as postgame_hooh.install_trainers."""
    name, number = TRAINER
    path = 'include/constants/opponents.h'
    s = read(path)
    define = f'#define {name} {number}\n'
    if define not in s:
        s = s.replace('// End Plastic Ox story trainers.', define + '// End Plastic Ox story trainers.')
    for c in ['TRAINERS_COUNT_EMERALD', 'MAX_TRAINERS_COUNT_EMERALD']:
        s = re.sub(r'(#define ' + c + r'\s+)(\d+)', lambda m: m[1] + str(max(number + 1, int(m[2]))), s)
    put(path, s)
    s = read('src/data/trainers.party')
    block = r'=== ' + name + r' ===\n.*?(?=\n=== |\Z)'
    new = re.search(block, (BASE / 'trainers.party').read_text(), flags=re.S)[0].rstrip()
    if re.search(block, s, flags=re.S):
        s = re.sub(block, lambda m: new + re.search(r'\n*\Z', m[0])[0], s, flags=re.S)
    else:
        s = s.rstrip() + '\n\n' + new + '\n'
    put('src/data/trainers.party', s)


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    def swap(name, pairs):
        """pairs: (accepted old texts, new text)."""
        path = f'data/maps/{name}/scripts.inc'
        body = read(path)
        for olds, new in pairs:
            if new in body:
                continue
            old = next((o for o in olds if o in body), None)
            if old is None:
                raise SystemExit(f'{name}: scripts.inc no longer matches postgame_mew.py')
            body = body.replace(old, new, 1)
        put(path, body)

    def person(local_id, gfx, xy, script, flag):
        return dict(local_id=local_id, graphics_id=gfx, x=xy[0], y=xy[1], elevation=3,
                    movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0,
                    trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0', script=script, flag=flag)

    def place(name, obj):
        data = load(name)
        data['object_events'] = [o for o in data['object_events'] if o.get('local_id') != obj['local_id']]
        if any((o['x'], o['y']) == (obj['x'], obj['y']) for o in data['object_events']):
            raise SystemExit(f"{name}: ({obj['x']},{obj['y']}) is already taken")
        data['object_events'].append(obj)
        save(name, data)

    install_trainer(read, put)

    # --- Cerulean Cave mouth ---
    city = load(CERULEAN)
    guard = [o for o in city['object_events'] if o.get('local_id') == 'LOCALID_CERULEAN_CAVE_GUARD']
    if len(guard) != 1 or (guard[0]['x'], guard[0]['y']) != GUARD_XY:
        raise SystemExit(f'{CERULEAN}: expected the cave guard at {GUARD_XY}')
    guard[0]['flag'] = '0'
    save(CERULEAN, city)
    swap(CERULEAN, [((OLD_CERULEAN_TRANSITION,), NEW_CERULEAN_TRANSITION), ((OLD_GUARD,), NEW_GUARD)])

    # --- Cinnabar: BLAINE at the Mansion door, and out of his gym meanwhile ---
    place(CINNABAR, person('LOCALID_POX_MANSION_BLAINE', 'OBJ_EVENT_GFX_BLAINE', BLAINE_XY, P + 'Blaine', NPC_HIDE))
    swap(CINNABAR, [(('map_script MAP_SCRIPT_ON_TRANSITION, PoxRegion_Arrival_CinnabarIsland_Frlg\n',),
                     f'map_script MAP_SCRIPT_ON_TRANSITION, {P}CinnabarOnTransition\n')])
    gym = load(GYM)
    leader = [o for o in gym['object_events'] if o['script'] == 'Pox_Blaine']
    if len(leader) != 1:
        raise SystemExit(f'{GYM}: expected one BLAINE running Pox_Blaine')
    leader[0]['flag'] = BLAINE_OUT
    save(GYM, gym)
    swap(GYM, [((f'{GYM}_MapScripts::\n\tmap_script MAP_SCRIPT_ON_LOAD, CinnabarIsland_Gym_OnLoad\n',),
                f'{GYM}_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, {P}GymOnTransition\n'
                '\tmap_script MAP_SCRIPT_ON_LOAD, CinnabarIsland_Gym_OnLoad\n')])

    # --- FUJI's house ---
    house = load(HOUSE)
    fuji = [o for o in house['object_events'] if o['graphics_id'] == 'OBJ_EVENT_GFX_MR_FUJI']
    if len(fuji) != 1 or fuji[0]['script'] not in ('PoxLavender_HouseFuji', P + 'Fuji'):
        raise SystemExit(f'{HOUSE}: expected one MR. FUJI running PoxLavender_HouseFuji')
    fuji[0]['script'] = P + 'Fuji'
    for who in ('Girl', 'Youngster'):
        found = [o for o in house['object_events'] if o['script'] in (f'PoxLavender_House{who}', f'{P}House{who}')]
        if len(found) != 1:
            raise SystemExit(f'{HOUSE}: expected one House{who}')
        found[0]['script'] = f'{P}House{who}'
    save(HOUSE, house)
    swap(HOUSE, [(('map_script MAP_SCRIPT_ON_TRANSITION, PoxLavender_HouseOnTransition\n',),
                  f'map_script MAP_SCRIPT_ON_TRANSITION, {P}HouseOnTransition\n')])

    # --- Mansion 2F: the page in the station log ---
    floor = load(MANSION_2F)
    log = [b for b in floor['bg_events'] if (b['x'], b['y']) == LOG_XY]
    if len(log) != 1 or log[0].get('script') not in ('PokemonMansion_2F_EventScript_DiaryJuly10th', P + 'StationLog'):
        raise SystemExit(f'{MANSION_2F}: expected the station log at {LOG_XY}')
    log[0]['script'] = P + 'StationLog'
    save(MANSION_2F, floor)

    # --- Mansion B1F: the first questline's records cabinet is gone ---
    basement = load(MANSION_B1F)
    basement['bg_events'] = [b for b in basement['bg_events'] if b.get('script') != P + 'Records']
    save(MANSION_B1F, basement)

    # --- Faraway Island ---
    put(f'data/maps/{ENTRANCE}/scripts.inc', ENTRANCE_SCRIPTS)
    place(ENTRANCE, person('LOCALID_POX_FARAWAY_FUJI', 'OBJ_EVENT_GFX_MR_FUJI', FUJI_XY, P + 'DrFuji', NPC_HIDE))
    swap(INTERIOR, [((OLD_ON_TRANSITION, PREV_ON_TRANSITION), NEW_ON_TRANSITION),
                    ((OLD_BATTLE,), NEW_BATTLE), ((OLD_CUT,), NEW_CUT)])
    island = load(INTERIOR)
    mew = [o for o in island['object_events'] if o.get('local_id') == 'LOCALID_FARAWAY_ISLAND_MEW']
    if len(island['object_events']) != 1 or len(mew) != 1:
        raise SystemExit(f'{INTERIOR}: expected MEW and nothing else')
    mew[0]['flag'] = HIDE
    save(INTERIOR, island)

    put(INC, scripts())
