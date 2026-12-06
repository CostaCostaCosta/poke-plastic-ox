"""Postgame Mew questline: MR. FUJI's secret (plastic_ox/alpha/POSTGAME_LEGENDARIES.md).

Owns, on top of the maps other modules generate:

* data/scripts/plastic_ox_postgame_mew.inc (everything below, prefix PoxPgMew_);
* LavenderTown_VolunteerPokemonHouse_Frlg: FUJI's object runs PoxPgMew_Fuji.
  Before the Hall of Fame, and until the EEVEE has been handed over, it falls
  straight through to lavender.py's PoxLavender_HouseFuji. Afterwards FUJI
  confides (FLAG_POX_PG_MEW_QUEST), takes the records back and gives the
  OLD SEA MAP (FLAG_POX_PG_GOT_OLD_SEA_MAP);
* PokemonMansion_2F_Frlg: the station log on the desk at (6,31) gains one
  folded page in FUJI's hand, readable in the main story (foreshadowing);
* PokemonMansion_B1F_Frlg: the cabinet at RECORDS_XY in the FILE 3 room. It is
  inert until FUJI asks, then gives the records once
  (FLAG_POX_PG_GOT_MEW_RECORDS). No item: the flag is the record;
* FarawayIsland_Entrance / FarawayIsland_Interior (Emerald): the vanilla
  hide-and-seek, at Lv. 100, on the contract flags. The Entrance sailor's
  script belongs to postgame.py.

src/faraway_island.c reads the same flags (IsMewPlayingHideAndSeek).
Installed by postgame.install, after lavender.py, cinnabar.py and
south_isles.py.
"""
import json
import textwrap

INC = 'data/scripts/plastic_ox_postgame_mew.inc'
P = 'PoxPgMew_'
HOUSE = 'LavenderTown_VolunteerPokemonHouse_Frlg'
MANSION_2F = 'PokemonMansion_2F_Frlg'
MANSION_B1F = 'PokemonMansion_B1F_Frlg'
ENTRANCE = 'FarawayIsland_Entrance'
INTERIOR = 'FarawayIsland_Interior'
LOG_XY = (6, 31)        # 2F: the station log south_isles.py rewrote
RECORDS_XY = (18, 23)   # B1F: cabinet on the north wall of the FILE 3 room
HIDE = 'FLAG_TEMP_1'    # Faraway Island interior only; also read by src/faraway_island.c
LEVEL = 100

LINES = {
    # --- Mansion 2F: one page folded into the station log (main story) ---
    'LogPage': "Folded into the log is one page in FUJI's hand.|We brought a single eyelash back from an island the charts leave out. The POKéMON it came from we named MEW.|MEW would not be stored. Every state we kept of it came back empty.||So this house stopped trying to keep it and began trying to build it. I signed the order.|The second one was stronger than the tanks, and then stronger than the house. It left by the roof.|I will not write down where the island is.",
    # --- Mansion B1F: the records ---
    'RecordsFound': "The bottom drawer is nailed shut. The nails are newer than the cabinet.|Inside is a bundle of notebooks tied with string. Each cover is signed FUJI.",
    'RecordsTaken': "{PLAYER} took FUJI's research records.",
    'RecordsNext': "MR. FUJI is waiting for them at his house in LAVENDER TOWN.",
    'RecordsEmpty': "The bottom drawer is empty. A few bent nails lie in the dust.",
    # --- MR. FUJI. Lavender keeps its voice down: no exclamation marks. ---
    'FujiConfide': "FUJI: They tell me you have stood in the HALL OF FAME. Sit, please. There is something I have told no one.|Many years ago I believed that understanding POKéMON meant uncovering what they were made of.|On a voyage we found one unlike any other. We named it MEW. We should have left with a drawing. We left with a sample.||On CINNABAR our curiosity became ambition, and the ambition made something that suffered. I signed for all of it.|The island is on no modern chart. I promised it would stay that way, and I have kept the only map.||But my last records are still in the POKéMON MANSION. In the basement, the room with the final ARCHIVE FILE, the cabinet against the north wall.|Those men read my old notes back to me for three days. I would not have these read by anyone.|Would you bring them to me. After everything you have done, I think you are someone I can trust.",
    'FujiRemind': "FUJI: The records are in the basement of the POKéMON MANSION on CINNABAR ISLAND.|The room with the final ARCHIVE FILE. The cabinet against the north wall, the bottom drawer.|BLAINE's key still opens the front door. There is no hurry. They have waited this long.",
    'FujiClosure': "FUJI: You found them. Thank you. Give me a moment.|It is all here. The voyage, the sample, the order I signed. Nothing in these should be learned twice.|I will burn them in the stove tonight. After that the house on CINNABAR holds nothing more of mine.||Those men asked how to keep a living thing exactly as it was. MEW was the answer I never gave them. It cannot be kept. It can only be met.|This is the OLD SEA MAP. It is the only chart that shows the island.",
    'FujiNoRoom': "FUJI: Your BAG has no room for it. I will keep it on the shelf until it does.",
    'FujiMapAfter': "Show it to the CAPTAIN on the pier south of town. He will find the heading.|MEW may still be there. If it is, it will hide from you. Do not take that for fear. It is playing.|Go kindly. That is all I ask.",
    'FujiGoSee': "FUJI: The CAPTAIN on the pier south of town can steer by the OLD SEA MAP. FARAWAY ISLAND, the old sailors called it.|If MEW hides, walk slowly and watch the tall grass.",
    'FujiGone': "FUJI: It slipped away from you. It did the same to us for a month.|MEW keeps its own calendar. Stand in the HALL OF FAME once more, and I expect the grass on FARAWAY ISLAND will be moving again.",
    'FujiCaught': "FUJI: So MEW chose to go with you. I thought the house felt lighter.|It was never mine to keep, and it is not yours either. But I think it will stay for as long as you are kind to it.",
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

@ MR. FUJI in his house. Before the Hall of Fame, and until the EEVEE is
@ handed over, this is lavender.py's FUJI and nothing else.
{P}Fuji::
	goto_if_unset FLAG_SYS_GAME_CLEAR, PoxLavender_HouseFuji
	goto_if_unset FLAG_POX_GIFT_FUJI, PoxLavender_HouseFuji
	lock
	faceplayer
	goto_if_set FLAG_POX_PG_GOT_OLD_SEA_MAP, {P}FujiAfter
	goto_if_set FLAG_POX_PG_GOT_MEW_RECORDS, {P}FujiMap
	goto_if_set FLAG_POX_PG_MEW_QUEST, {P}FujiRemind
{say('FujiConfide')}	setflag FLAG_POX_PG_MEW_QUEST
	release
	end
{P}FujiRemind::
	msgbox {P}Text_FujiRemind, MSGBOX_DEFAULT
	release
	end
{P}FujiMap::
{say('FujiClosure')}	giveitem ITEM_OLD_SEA_MAP
	goto_if_eq VAR_RESULT, FALSE, {P}FujiNoRoom
	setflag FLAG_POX_PG_GOT_OLD_SEA_MAP
	msgbox {P}Text_FujiMapAfter, MSGBOX_DEFAULT
	release
	end
{P}FujiNoRoom::
	msgbox {P}Text_FujiNoRoom, MSGBOX_DEFAULT
	release
	end
{P}FujiAfter::
	goto_if_set FLAG_POX_PG_CAUGHT_MEW, {P}FujiCaught
	goto_if_set FLAG_POX_PG_GONE_MEW, {P}FujiGone
	msgbox {P}Text_FujiGoSee, MSGBOX_DEFAULT
	release
	end
{P}FujiGone::
	msgbox {P}Text_FujiGone, MSGBOX_DEFAULT
	release
	end
{P}FujiCaught::
	msgbox {P}Text_FujiCaught, MSGBOX_DEFAULT
	release
	end

@ Mansion 2F: the station log, then the page folded into it.
{P}StationLog::
	lockall
	msgbox PokemonMansion_1F_Text_ChristenedDiscoveredMonMew, MSGBOX_DEFAULT
{say('LogPage')}	releaseall
	end

@ Mansion B1F: nothing to find until FUJI has asked, and only once.
{P}Records::
	goto_if_unset FLAG_SYS_GAME_CLEAR, {P}End
	goto_if_unset FLAG_POX_PG_MEW_QUEST, {P}End
	lockall
	goto_if_set FLAG_POX_PG_GOT_MEW_RECORDS, {P}RecordsEmpty
	msgbox {P}Text_RecordsFound, MSGBOX_DEFAULT
	playfanfare MUS_OBTAIN_ITEM
	message {P}Text_RecordsTaken
	waitmessage
	waitfanfare
	setflag FLAG_POX_PG_GOT_MEW_RECORDS
	msgbox {P}Text_RecordsNext, MSGBOX_DEFAULT
	releaseall
	end
{P}RecordsEmpty::
	msgbox {P}Text_RecordsEmpty, MSGBOX_DEFAULT
	releaseall
{P}End::
	end

'''
    return out + ''.join(text(label) for label in LINES)


# Emerald's Faraway Island with the contract's flags: the hide-and-seek, the
# grass and MEW's movement are untouched (src/faraway_island.c).
ENTRANCE_SCRIPTS = f'''{ENTRANCE}_MapScripts::
	.byte 0

{ENTRANCE}_EventScript_SetCloudsWeather::
	setweather WEATHER_SUNNY_CLOUDS
	doweather
	end

{ENTRANCE}_EventScript_ClearWeather::
	setweather WEATHER_NONE
	doweather
	end

@ The sailor is postgame.py's PoxPostgame_Dock2.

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
NEW_ON_TRANSITION = f'''@ MEW is here iff it is neither caught nor gone (postgame contract). {HIDE}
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


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    def swap(name, pairs):
        path = f'data/maps/{name}/scripts.inc'
        body = read(path)
        for old, new in pairs:
            if new in body:
                continue
            if old not in body:
                raise SystemExit(f'{name}: scripts.inc no longer matches postgame_mew.py')
            body = body.replace(old, new, 1)
        put(path, body)

    # --- MR. FUJI ---
    house = load(HOUSE)
    fuji = [o for o in house['object_events'] if o['graphics_id'] == 'OBJ_EVENT_GFX_MR_FUJI']
    if len(fuji) != 1 or fuji[0]['script'] not in ('PoxLavender_HouseFuji', P + 'Fuji'):
        raise SystemExit(f'{HOUSE}: expected one MR. FUJI running PoxLavender_HouseFuji')
    fuji[0]['script'] = P + 'Fuji'
    save(HOUSE, house)

    # --- Mansion 2F: the page in the station log ---
    floor = load(MANSION_2F)
    log = [b for b in floor['bg_events'] if (b['x'], b['y']) == LOG_XY]
    if len(log) != 1 or log[0].get('script') not in ('PokemonMansion_2F_EventScript_DiaryJuly10th', P + 'StationLog'):
        raise SystemExit(f'{MANSION_2F}: expected the station log at {LOG_XY}')
    log[0]['script'] = P + 'StationLog'
    save(MANSION_2F, floor)

    # --- Mansion B1F: the records cabinet ---
    basement = load(MANSION_B1F)
    basement['bg_events'] = [b for b in basement['bg_events'] if b.get('script') != P + 'Records']
    if any((b['x'], b['y']) == RECORDS_XY for b in basement['bg_events']):
        raise SystemExit(f'{MANSION_B1F}: {RECORDS_XY} is already taken')
    basement['bg_events'].append(dict(type='sign', x=RECORDS_XY[0], y=RECORDS_XY[1], elevation=0,
                                      player_facing_dir='BG_EVENT_PLAYER_FACING_NORTH', script=P + 'Records'))
    save(MANSION_B1F, basement)

    # --- Faraway Island ---
    put(f'data/maps/{ENTRANCE}/scripts.inc', ENTRANCE_SCRIPTS)
    swap(INTERIOR, [(OLD_ON_TRANSITION, NEW_ON_TRANSITION), (OLD_BATTLE, NEW_BATTLE), (OLD_CUT, NEW_CUT)])
    island = load(INTERIOR)
    mew = [o for o in island['object_events'] if o.get('local_id') == 'LOCALID_FARAWAY_ISLAND_MEW']
    if len(island['object_events']) != 1 or len(mew) != 1:
        raise SystemExit(f'{INTERIOR}: expected MEW and nothing else')
    mew[0]['flag'] = HIDE
    save(INTERIOR, island)

    put(INC, scripts())
