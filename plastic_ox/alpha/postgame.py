"""Postgame legendary quests: shared pieces (plastic_ox/alpha/POSTGAME_LEGENDARIES.md).

Owns:

* data/scripts/plastic_ox_postgame.inc: PoxPostgame_Respawn (called from the
  Hall of Fame), MORTY's wing hub outside the Ecruteak sage office and his
  gym epilogue;
* EcruteakCity_hns: the postgame MORTY beside the sage office door. He stands
  there from the Hall of Fame until both wings are handed over, except from
  badge 3 until SUICUNE is caught, while clear_bell.py's MORTY is at the
  Burned Tower (door or B1F); the gym MORTY is away for that whole span;
* the five island sailors' return sailing to Lavender's pier (the outbound
  chart is ferry.py's DESTINATIONS).

The six questlines live in postgame_<mon>.py, installed right after this.
Installed after ferry.py by region_v7.apply_region.
"""
import json
import re
import textwrap

P = 'PoxPostgame_'
CITY = 'EcruteakCity_hns'
GYM = 'EcruteakCity_Gym_hns'
MORTY_XY = (41, 23)            # sage office door is (39,22); row 23 is open street
HIDE = 'FLAG_TEMP_6'           # set on transition; not otherwise used on either map
MONS = ('DEOXYS', 'GROUDON', 'KYOGRE', 'HO_OH', 'LUGIA', 'MEW')
KIMONO = ('JOLTEON', 'FLAREON', 'VAPOREON', 'ESPEON', 'UMBREON')
QUESTS = ('deoxys', 'groudon', 'kyogre', 'hooh', 'lugia', 'mew')
PIER = ('MAP_PLASTIC_OX_HARBOR', 14, 10)

# Allocated from +192: +52..+63 are left for work in flight on other branches.
# The SPARE flags belong to the named questline; rename one here when used.
EXT_FLAGS = [
    ('FLAG_POX_PG_CAUGHT_DEOXYS', 192, "Postgame legendary caught: never respawns."),
    ('FLAG_POX_PG_CAUGHT_GROUDON', 193, "Postgame legendary caught: never respawns."),
    ('FLAG_POX_PG_CAUGHT_KYOGRE', 194, "Postgame legendary caught: never respawns."),
    ('FLAG_POX_PG_CAUGHT_HO_OH', 195, "Postgame legendary caught: never respawns."),
    ('FLAG_POX_PG_CAUGHT_LUGIA', 196, "Postgame legendary caught: never respawns."),
    ('FLAG_POX_PG_CAUGHT_MEW', 197, "Postgame legendary caught: never respawns."),
    ('FLAG_POX_PG_GONE_DEOXYS', 198, "Postgame legendary defeated or fled: hidden until PoxPostgame_Respawn (next Hall of Fame)."),
    ('FLAG_POX_PG_GONE_GROUDON', 199, "Postgame legendary defeated or fled: hidden until PoxPostgame_Respawn (next Hall of Fame)."),
    ('FLAG_POX_PG_GONE_KYOGRE', 200, "Postgame legendary defeated or fled: hidden until PoxPostgame_Respawn (next Hall of Fame)."),
    ('FLAG_POX_PG_GONE_HO_OH', 201, "Postgame legendary defeated or fled: hidden until PoxPostgame_Respawn (next Hall of Fame)."),
    ('FLAG_POX_PG_GONE_LUGIA', 202, "Postgame legendary defeated or fled: hidden until PoxPostgame_Respawn (next Hall of Fame)."),
    ('FLAG_POX_PG_GONE_MEW', 203, "Postgame legendary defeated or fled: hidden until PoxPostgame_Respawn (next Hall of Fame)."),
    ('FLAG_POX_PG_DEOXYS_QUEST', 204, "Space Center scientist asked for the Meteor Falls fragment."),
    ('FLAG_POX_PG_GOT_METEOR_FRAGMENT', 205, "Meteorite fragment picked up."),
    ('FLAG_POX_PG_GOT_AURORA_TICKET', 206, "Space Center handed over the AURORA TICKET."),
    ('FLAG_POX_PG_ONE_ISLAND_AUTH', 207, "Weather Institute authorised the One Island sailing (RED ORB shown)."),
    ('FLAG_POX_PG_KYOGRE_QUEST', 208, "Weather Institute briefed the player on the storm and the BLUE ORB."),
    ('FLAG_POX_PG_GOT_BLUE_ORB', 209, "BLUE ORB picked up in the Seafoam Islands."),
    ('FLAG_POX_PG_FIVE_ISLAND_AUTH', 210, "Weather Institute authorised the Five Island sailing (BLUE ORB shown)."),
    ('FLAG_POX_PG_MORTY_MET', 211, "MORTY outside the sage office gave his introduction."),
    ('FLAG_POX_PG_KIMONO_CHALLENGE', 212, "MORTY sent the player to the Kimono Girls (beasts caught)."),
    ('FLAG_POX_PG_KIMONO_WON_JOLTEON', 213, "Postgame Kimono Girl (JOLTEON) beaten."),
    ('FLAG_POX_PG_KIMONO_WON_FLAREON', 214, "Postgame Kimono Girl (FLAREON) beaten."),
    ('FLAG_POX_PG_KIMONO_WON_VAPOREON', 215, "Postgame Kimono Girl (VAPOREON) beaten."),
    ('FLAG_POX_PG_KIMONO_WON_ESPEON', 216, "Postgame Kimono Girl (ESPEON) beaten."),
    ('FLAG_POX_PG_KIMONO_WON_UMBREON', 217, "Postgame Kimono Girl (UMBREON) beaten."),
    ('FLAG_POX_PG_GOT_RAINBOW_WING', 218, "MORTY gave the RAINBOW WING."),
    ('FLAG_POX_PG_GOT_SILVER_WING', 219, "MORTY gave the SILVER WING."),
    ('FLAG_POX_PG_GOT_MYSTIC_TICKET', 220, "MORTY gave the MYSTIC TICKET (with the first wing)."),
    ('FLAG_POX_PG_MEW_QUEST', 221, "Retired (first Mew questline: MR. FUJI asked for the Mansion records). Do not reuse."),
    ('FLAG_POX_PG_GOT_MEW_RECORDS', 222, "Retired (first Mew questline: Mansion records picked up). Do not reuse."),
    ('FLAG_POX_PG_GOT_OLD_SEA_MAP', 223, "BLAINE handed over the OLD SEA MAP outside the Pokemon Mansion; MR. FUJI leaves Lavender."),
    ('FLAG_POX_PG_SPARE_DEOXYS_0', 224, "Spare for the deoxys questline; rename when used."),
    ('FLAG_POX_PG_SPARE_DEOXYS_1', 225, "Spare for the deoxys questline; rename when used."),
    ('FLAG_POX_PG_SPARE_DEOXYS_2', 226, "Spare for the deoxys questline; rename when used."),
    ('FLAG_POX_PG_SPARE_GROUDON_0', 227, "Spare for the groudon questline; rename when used."),
    ('FLAG_POX_PG_SPARE_GROUDON_1', 228, "Spare for the groudon questline; rename when used."),
    ('FLAG_POX_PG_SPARE_GROUDON_2', 229, "Spare for the groudon questline; rename when used."),
    ('FLAG_POX_PG_SPARE_KYOGRE_0', 230, "Spare for the kyogre questline; rename when used."),
    ('FLAG_POX_PG_SPARE_KYOGRE_1', 231, "Spare for the kyogre questline; rename when used."),
    ('FLAG_POX_PG_SPARE_KYOGRE_2', 232, "Spare for the kyogre questline; rename when used."),
    ('FLAG_POX_PG_NAVEL_SUMMIT_OPENED', 233, "Navel Rock Up1: the RAINBOW WING stilled the wind (one-time line shown)."),
    ('FLAG_POX_PG_KIMONO_BRIEFED', 234, "Dance Theater: the mistress explained the Kimono challenge."),
    ('FLAG_POX_PG_SPARE_HOOH_2', 235, "Spare for the hooh questline; rename when used."),
    ('FLAG_POX_PG_NAVEL_DESCENT_OPENED', 236, "Navel Rock Down01: the SILVER WING stilled the wind (one-time line shown)."),
    ('FLAG_POX_PG_SPARE_LUGIA_1', 237, "Spare for the lugia questline; rename when used."),
    ('FLAG_POX_PG_SPARE_LUGIA_2', 238, "Spare for the lugia questline; rename when used."),
    ('FLAG_POX_PG_BEAT_DR_FUJI', 239, "DR. FUJI beaten on Faraway Island (TRAINER_PLASTIC_OX_DR_FUJI's trainer flag): opens MEW and Cerulean Cave."),
    ('FLAG_POX_PG_FUJI_MET', 240, "DR. FUJI told his story on Faraway Island; a rematch after a loss skips it."),
    ('FLAG_POX_PG_SPARE_MEW_2', 241, "Spare for the mew questline; rename when used."),
]

# Island docks: map dir, sailor match, ship local id (None: fade and warp), ask line.
DOCKS = [
    ('BirthIsland_Harbor', 'LOCALID_BIRTH_ISLAND_SAILOR', 'LOCALID_BIRTH_ISLAND_SS_TIDAL', 'MAP_BIRTH_ISLAND_HARBOR',
     "Nothing grows here and nothing lands here but us.|Back to the pier at LAVENDER TOWN?"),
    ('NavelRock_Harbor', 'LOCALID_NAVEL_ROCK_SAILOR', 'LOCALID_NAVEL_ROCK_SS_TIDAL', 'MAP_NAVEL_ROCK_HARBOR',
     "The rock hums when the swell comes in. I keep the engine warm.|Shall I take you back to LAVENDER TOWN?"),
    ('FarawayIsland_Entrance', 'LOCALID_FARAWAY_ISLAND_SAILOR', 'LOCALID_FARAWAY_ISLAND_SS_TIDAL', 'MAP_FARAWAY_ISLAND_ENTRANCE',
     "I couldn't find this place twice without that map of yours.|Ready to sail for LAVENDER TOWN?"),
    ('OneIsland_Harbor_Frlg', 'OBJ_EVENT_GFX_SAILOR_FRLG', None, None,
     "The deck's hot enough to fry on. I'd not stay longer than you must.|Sail back to LAVENDER TOWN?"),
    ('FiveIsland_Harbor_Frlg', 'OBJ_EVENT_GFX_SAILOR_FRLG', None, None,
     "I've bailed her twice since we tied up. This rain has no bottom.|Sail back to LAVENDER TOWN?"),
]

LINES = {
    'MortyIntro': "MORTY: You came back as CHAMPION. I thought the street felt different.|I'm out here because the sages' records don't agree with what I saw under the tower, and I read better in daylight.|Two great birds once kept this city. HO-OH watched from the TIN TOWER. LUGIA roosted where the BURNED TOWER stands, before the fire.|When the tower burned, HO-OH gave three lives back, ENTEI, RAIKOU and SUICUNE, and left. LUGIA went down into the sea. The records say ARTICUNO, ZAPDOS and MOLTRES still answer to it.|Each left a feather with the sages. A RAINBOW WING for whoever earns the three beasts' trust. A SILVER WING for whoever settles the three birds.|Catch all three of either and come and find me. I'd like to hand these to someone who won't frame them.",
    'MortyKimono': "MORTY: ENTEI, RAIKOU and SUICUNE, all three with you. HO-OH made them, so it will have noticed.|The RAINBOW WING isn't mine alone to give. The KIMONO GIRLS at the DANCE THEATER kept HO-OH's rites long before the sages kept records.|Five of them battle. Beat all five and the wing is yours. They won't go easy on a CHAMPION.",
    'MortySilver': "MORTY: ARTICUNO, ZAPDOS and MOLTRES, and the weather hasn't come apart. LUGIA would call that settled.|This is the SILVER WING. It has sat in a drawer in there for longer than the GYM has stood.",
    'MortySilverAfter': "It should let you down to where LUGIA rests, in the deep caves of NAVEL ROCK.",
    'MortyRainbow': "MORTY: All five. NAOKO sent word before you reached the door.|This is the RAINBOW WING. I have wanted to see HO-OH my whole life. I think it's right that you go instead.",
    'MortyRainbowAfter': "Carry it to the summit of NAVEL ROCK. HO-OH will know it.",
    'MortyTicket': "And you'll want this. The captain at LAVENDER's pier sails to NAVEL ROCK for anyone holding a MYSTIC TICKET.",
    'MortyNeither': "MORTY: The RAINBOW WING wants ENTEI, RAIKOU and SUICUNE caught. The SILVER WING wants ARTICUNO, ZAPDOS and MOLTRES.|Either order. They never waited on each other, and neither should you.",
    'MortyKimonoAndBirds': "MORTY: The KIMONO GIRLS are waiting at the DANCE THEATER. All five, then back to me.|The SILVER WING is a separate matter: ARTICUNO, ZAPDOS and MOLTRES, whenever you like.",
    'MortyKimonoOnly': "MORTY: That leaves HO-OH. The KIMONO GIRLS are waiting at the DANCE THEATER. All five, then back to me.",
    'MortyBeastsOnly': "MORTY: That leaves HO-OH. Catch ENTEI, RAIKOU and SUICUNE and we'll talk about the RAINBOW WING.",
    'MortyBirdsOnly': "MORTY: That leaves LUGIA. Catch ARTICUNO, ZAPDOS and MOLTRES and the SILVER WING is yours.",
    'MortyFinal': "MORTY: Both wings, and both in the right hands.|NAVEL ROCK is a ferry ride from LAVENDER. HO-OH keeps the summit and LUGIA the deep.|I'm going back to my GYM. It's dark enough in there to think.",
    'MortyGymDone': "MORTY: The wings were the last thing the sages were holding for anyone.|If you meet HO-OH on NAVEL ROCK, don't tell me what it looked like. I'd like to keep guessing.",
    'DockBoard': "Mind your step, then. We cast off as soon as you're aboard.",
    'DockStay': "Take your time. The boat stays as long as you do.",
}


def text(label, body):
    pages = []
    for paragraph in body.split('|'):
        lines = textwrap.wrap(paragraph, 34)
        pages.append(lines[0] + ''.join(('\\n' if i == 0 else '\\l') + line for i, line in enumerate(lines[1:])))
    return f'{P}Text_{label}::\n\t.string "' + '\\p'.join(pages) + '$"\n'


def caught(species, miss):
    return ''.join(f'\tgetcaughtmon SPECIES_{s}\n\tgoto_if_eq VAR_RESULT, FALSE, {miss}\n' for s in species)


def scripts():
    out = f'''@ Postgame legendary quests: shared scripts. Generated by plastic_ox/alpha/postgame.py.

@ Called from the Hall of Fame: legendaries that were beaten or ran come back.
{P}Respawn::
''' + ''.join(f'\tclearflag FLAG_POX_PG_GONE_{m}\n' for m in MONS) + f'''	@ LATIAS / LATIOS knocked out as roamers roam again (plastic_ox_eon.inc).
	special PoxEon_ReleaseRoamers
	return

@ Ecruteak: MORTY stands by the sage office from the Hall of Fame until both
@ wings are handed over. {HIDE} hides him otherwise. From badge 3 until SUICUNE
@ is caught MORTY is busy with the Clear Bell (under the Burned Tower, or at
@ its door while the player holds the bell), so the street MORTY waits too:
@ only one MORTY at a time.
{P}EcruteakOnTransition::
	setflag {HIDE}
	goto_if_unset FLAG_SYS_GAME_CLEAR, {P}EcruteakArrive
	goto_if_unset FLAG_BADGE03_GET, {P}EcruteakWings
	goto_if_unset FLAG_POX_CAUGHT_SUICUNE, {P}EcruteakArrive
{P}EcruteakWings::
	goto_if_unset FLAG_POX_PG_GOT_RAINBOW_WING, {P}EcruteakShowMorty
	goto_if_unset FLAG_POX_PG_GOT_SILVER_WING, {P}EcruteakShowMorty
	goto {P}EcruteakArrive
{P}EcruteakShowMorty::
	clearflag {HIDE}
{P}EcruteakArrive::
	goto PoxClearBell_EcruteakOnTransition

@ The gym MORTY is out for exactly as long as the street MORTY is in.
{P}GymOnTransition::
	goto_if_unset FLAG_SYS_GAME_CLEAR, {P}GymEnd
	goto_if_unset FLAG_POX_PG_GOT_RAINBOW_WING, {P}GymHideMorty
	goto_if_unset FLAG_POX_PG_GOT_SILVER_WING, {P}GymHideMorty
{P}GymEnd::
	end
{P}GymHideMorty::
	setflag {HIDE}
	end

{P}GymMorty::
	goto_if_unset FLAG_SYS_GAME_CLEAR, Pox_Morty
	goto_if_unset FLAG_POX_PG_GOT_RAINBOW_WING, Pox_Morty
	goto_if_unset FLAG_POX_PG_GOT_SILVER_WING, Pox_Morty
	msgbox {P}Text_MortyGymDone, MSGBOX_NPC
	end

@ VAR_0x8008 counts what this conversation moved forward. Each wing is checked
@ on its own, so both can be handed over in one visit and neither waits on
@ the other.
{P}Morty::
	lock
	faceplayer
	setvar VAR_0x8008, 0
	call_if_unset FLAG_POX_PG_MORTY_MET, {P}MortyIntro
	call {P}MortyLugia
	call {P}MortyHoOh
	goto_if_eq VAR_0x8008, 0, {P}MortyStatus
	goto_if_unset FLAG_POX_PG_GOT_RAINBOW_WING, {P}MortyRelease
	goto_if_unset FLAG_POX_PG_GOT_SILVER_WING, {P}MortyRelease
	msgbox {P}Text_MortyFinal, MSGBOX_DEFAULT
{P}MortyRelease::
	release
	end

{P}MortyIntro::
	msgbox {P}Text_MortyIntro, MSGBOX_DEFAULT
	setflag FLAG_POX_PG_MORTY_MET
	setvar VAR_0x8008, 1
	return

{P}MortyLugia::
	goto_if_set FLAG_POX_PG_GOT_SILVER_WING, {P}Return
{caught(('ARTICUNO', 'ZAPDOS', 'MOLTRES'), P + 'Return')}	msgbox {P}Text_MortySilver, MSGBOX_DEFAULT
	giveitem ITEM_SILVER_WING
	goto_if_eq VAR_RESULT, FALSE, {P}Return
	setflag FLAG_POX_PG_GOT_SILVER_WING
	setvar VAR_0x8008, 1
	msgbox {P}Text_MortySilverAfter, MSGBOX_DEFAULT
	goto {P}MortyTicket

{P}MortyHoOh::
	goto_if_set FLAG_POX_PG_GOT_RAINBOW_WING, {P}Return
	goto_if_set FLAG_POX_PG_KIMONO_CHALLENGE, {P}MortyKimonoDone
{caught(('ENTEI', 'RAIKOU', 'SUICUNE'), P + 'Return')}	setflag FLAG_POX_PG_KIMONO_CHALLENGE
	setvar VAR_0x8008, 1
	msgbox {P}Text_MortyKimono, MSGBOX_DEFAULT
	return
{P}MortyKimonoDone::
''' + ''.join(f'\tgoto_if_unset FLAG_POX_PG_KIMONO_WON_{k}, {P}Return\n' for k in KIMONO) + f'''	msgbox {P}Text_MortyRainbow, MSGBOX_DEFAULT
	giveitem ITEM_RAINBOW_WING
	goto_if_eq VAR_RESULT, FALSE, {P}Return
	setflag FLAG_POX_PG_GOT_RAINBOW_WING
	setvar VAR_0x8008, 1
	msgbox {P}Text_MortyRainbowAfter, MSGBOX_DEFAULT
	goto {P}MortyTicket

@ The MYSTIC TICKET rides along with whichever wing comes first.
{P}MortyTicket::
	goto_if_set FLAG_POX_PG_GOT_MYSTIC_TICKET, {P}Return
	msgbox {P}Text_MortyTicket, MSGBOX_DEFAULT
	giveitem ITEM_MYSTIC_TICKET
	goto_if_eq VAR_RESULT, FALSE, {P}Return
	setflag FLAG_POX_PG_GOT_MYSTIC_TICKET
{P}Return::
	return

{P}MortyStatus::
	goto_if_set FLAG_POX_PG_GOT_RAINBOW_WING, {P}MortyStatusBirds
	goto_if_set FLAG_POX_PG_GOT_SILVER_WING, {P}MortyStatusHoOh
	goto_if_set FLAG_POX_PG_KIMONO_CHALLENGE, {P}MortyStatusKimonoAndBirds
	msgbox {P}Text_MortyNeither, MSGBOX_DEFAULT
	release
	end
{P}MortyStatusKimonoAndBirds::
	msgbox {P}Text_MortyKimonoAndBirds, MSGBOX_DEFAULT
	release
	end
{P}MortyStatusBirds::
	goto_if_set FLAG_POX_PG_GOT_SILVER_WING, {P}MortyStatusFinal
	msgbox {P}Text_MortyBirdsOnly, MSGBOX_DEFAULT
	release
	end
{P}MortyStatusHoOh::
	goto_if_set FLAG_POX_PG_KIMONO_CHALLENGE, {P}MortyStatusKimono
	msgbox {P}Text_MortyBeastsOnly, MSGBOX_DEFAULT
	release
	end
{P}MortyStatusKimono::
	msgbox {P}Text_MortyKimonoOnly, MSGBOX_DEFAULT
	release
	end
{P}MortyStatusFinal::
	msgbox {P}Text_MortyFinal, MSGBOX_DEFAULT
	release
	end

@ Island docks: the sailing home never asks for a ticket, so nobody is
@ stranded by an empty BAG.
'''
    for i, (name, sailor, ship, map_id, _) in enumerate(DOCKS):
        out += f'''{P}Dock{i}::
	lock
	faceplayer
	msgbox {P}Text_Dock{i}, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, {P}DockStay
	msgbox {P}Text_DockBoard, MSGBOX_DEFAULT
	closemessage
'''
        if ship:
            out += f'''	applymovement VAR_LAST_TALKED, Common_Movement_WalkInPlaceFasterDown
	waitmovement 0
	delay 30
	hideobjectat {sailor}, {map_id}
	setvar VAR_0x8004, {ship}
	call Common_EventScript_FerryDepartIsland
'''
        out += f'''	warp {PIER[0]}, {PIER[1]}, {PIER[2]}
	waitstate
	release
	end
'''
    out += f'''{P}DockStay::
	msgbox {P}Text_DockStay, MSGBOX_DEFAULT
	release
	end

'''
    for label, body in LINES.items():
        out += text(label, body) + '\n'
    for i, dock in enumerate(DOCKS):
        out += text(f'Dock{i}', dock[4]) + '\n'
    return out


def include(read, put, line, before=None):
    text_ = read('data/event_scripts.s')
    if line in text_:
        return
    put('data/event_scripts.s', text_.rstrip('\n') + '\n' + line)


def install(read, put):
    def load(name):
        return json.loads(read(f'data/maps/{name}/map.json'))

    def save(name, data):
        put(f'data/maps/{name}/map.json', json.dumps(data, indent=2) + '\n')

    path = 'include/constants/plastic_ox_flags.h'
    flags = read(path)
    block = ''.join(f'// {comment}\n#define {name} (POX_EXT_FLAGS_START + {n})\n' for name, n, comment in EXT_FLAGS)
    begin, end = '// Postgame legendary quests (plastic_ox/alpha/postgame.py).\n', '// End postgame legendary flags.\n'
    flags = re.sub(re.escape(begin) + '.*?' + re.escape(end) + '\n?', '', flags, flags=re.S)
    guard = '#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H'
    put(path, flags.replace(guard, begin + block + end + '\n' + guard))

    def header(name, old, new):
        path = f'data/maps/{name}/scripts.inc'
        body = read(path)
        if new in body:
            return
        if old not in body:
            raise SystemExit(f'{name}: unexpected map script header')
        put(path, body.replace(old, new, 1))

    # --- Ecruteak: MORTY beside the sage office door ---
    city = load(CITY)
    city['object_events'] = [o for o in city['object_events'] if o.get('local_id') != 'LOCALID_POX_SAGE_MORTY']
    city['object_events'].append(dict(
        local_id='LOCALID_POX_SAGE_MORTY', graphics_id='OBJ_EVENT_GFX_MAN_3', x=MORTY_XY[0], y=MORTY_XY[1],
        elevation=0, movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0,
        trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0', script=P + 'Morty', flag=HIDE))
    save(CITY, city)
    # clear_bell.py (installed earlier) owns the header first; chain after it.
    header(CITY, 'map_script MAP_SCRIPT_ON_TRANSITION, PoxClearBell_EcruteakOnTransition',
           f'map_script MAP_SCRIPT_ON_TRANSITION, {P}EcruteakOnTransition')

    # --- the gym MORTY steps out while the street MORTY is in ---
    gym = load(GYM)
    leaders = [o for o in gym['object_events'] if o.get('script') in ('Pox_Morty', P + 'GymMorty')]
    if len(leaders) != 1:
        raise SystemExit(f'{GYM}: expected one MORTY, found {len(leaders)}')
    leaders[0].update(script=P + 'GymMorty', flag=HIDE)
    save(GYM, gym)
    header(GYM, f'{GYM}_MapScripts::\n\t.byte 0',
           f'{GYM}_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, {P}GymOnTransition\n\t.byte 0')

    # --- island docks: every sailor sails home to Lavender's pier ---
    for i, (name, sailor, _, _, _) in enumerate(DOCKS):
        dock = load(name)
        found = [o for o in dock['object_events'] if sailor in (o.get('local_id'), o.get('graphics_id'))]
        if len(found) != 1:
            raise SystemExit(f'{name}: expected one sailor, found {len(found)}')
        found[0]['script'] = f'{P}Dock{i}'
        save(name, dock)

    put('data/scripts/plastic_ox_postgame.inc', scripts())
    include(read, put, '\t.include "data/scripts/plastic_ox_postgame.inc"\n')

    # --- the six questlines ---
    import importlib
    for quest in QUESTS:
        module = importlib.import_module('postgame_' + quest)
        module.install(read, put)
        # The FRLG island layouts join the Emerald build (layouts.json is shared).
        if hasattr(module, 'enable_layouts'):
            module.enable_layouts(read, put)
        include(read, put, f'\t.include "data/scripts/plastic_ox_postgame_{quest}.inc"\n')


if __name__ == '__main__':
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    install(lambda p: (root / p).read_text() if (root / p).exists() else '',
            lambda p, s: ((root / p).parent.mkdir(parents=True, exist_ok=True), (root / p).write_text(s)))
