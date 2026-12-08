"""Battle Frontier (bible: Postgame — Lavender South Opens).

Each Frontier house holds one ADV tier. A challenge is a single battle (ADV
matches run long) against a team drawn at random from plastic_ox/frontier/
(compiled into src/data/plastic_ox_frontier_teams.h by
plastic_ox/tools/build_frontier_teams.py; src/plastic_ox_frontier.c builds the
parties). The house checks the player's party with the same tier rules as the
gyms, then lends it level 100 (level 5 in LITTLE CUP) for the battle; the
POKeMON get their own levels back afterwards.

Wins build a per-house streak (save vars VAR_POX_FRONTIER_STREAK_*): 35 earns the
house's silver symbol and 70 its gold one, kept in Emerald's FLAG_SYS_*_SILVER/GOLD
flags and shown on the FRONTIER PASS. A loss ends the streak and goes on the pass
(VAR_POX_FRONTIER_LOSSES), not on the trainer card's whiteouts. Each win pays BP,
which the Lounge 7 salesmen and the Exchange Service Corner take for SECRET BASE
decorations.

Access: after the Hall of Fame, MOM calls the player over on returning to
Pallet (or when spoken to at home); OAK hands over the S.S. TICKET and sets
FLAG_POX_SS_TICKET. ferry.py does the rest: Lavender's south road opens, and
the captain on the pier sails ticket holders to the Frontier's dock.

This module installs:
* TRAINER_PLASTIC_OX_FRONTIER_<TIER> (one opponent per house; the party block
  is a placeholder, replaced at battle time);
* the attendants in each house lobby, hiding the vanilla doubles/multis desks;
* data/scripts/plastic_ox_frontier.inc;
* hooks in OAK's lab, MOM's house and Pallet's arrival;
* saves around every battle: switching off mid-battle counts as a loss
  (src/plastic_ox_reset_loss.c);
* the RECEPTION GATE's first visit: SCOTT hands over the FRONTIER PASS (the old
  pass desk hands one to a player who arrived before the pass came back);
* Lounge 7's two move tutors become SECRET BASE salesmen, and the Exchange
  Service Corner's vitamin and hold-item clerks close: BP buys decorations only.
Runs after region generation (it patches the Pallet arrival callback).
"""
import json
import re
from pathlib import Path

FIRST_TRAINER_ID = 968

# New persistent flags (POX_EXT pool; see the plastic-ox-flags skill).
EXT_FLAGS = [
    # Was FLAG_POX_SS_TICKET; the id is unchanged, so old saves keep it.
    ('FLAG_POX_SS_TICKET', 27, "OAK gave the S.S. TICKET; opens Lavender's south road and the ferry (ferry.py)."),
    ('FLAG_POX_FRONTIER_MOM_TOLD', 28, "MOM has sent the new Champion to OAK's lab (Pallet arrival or a talk at home)."),
] + [(f'FLAG_POX_FRONTIER_CLEARED_{key}', 29 + i, f'Frontier: first {key} challenge won (the attendant greets a returning winner).')
     for i, key in enumerate(['LC', 'PU', 'NU', 'RU', 'UU', 'OU', 'UBERS'])]
AI = 'Basic Trainer / Smart Switching / PP Stall Prevention'

# (tier key, display name, house map, house name, attendant, vanilla desks to hide,
#  trainer name, class, pic, gender)
HOUSES = [
    ('LC', 'LITTLE CUP', 'BattleFrontier_BattlePyramidLobby', 'BATTLE PYRAMID',
     'LOCALID_PYRAMID_LOBBY_ATTENDANT', ['LOCALID_PYRAMID_LOBBY_HINT_GIVER'],
     'TIMMY', 'Youngster', 'Youngster', 'Male'),
    ('PU', 'PU', 'BattleFrontier_BattlePikeLobby', 'BATTLE PIKE',
     'LOCALID_PIKE_LOBBY_ATTENDANT', [],
     'BRANT', 'Hiker', 'Hiker', 'Male'),
    ('NU', 'NU', 'BattleFrontier_BattleFactoryLobby', 'BATTLE FACTORY',
     'LOCALID_FACTORY_ATTENDANT_SINGLES', ['LOCALID_FACTORY_ATTENDANT_DOUBLES'],
     'NOELLE', 'Pkmn Breeder', 'Pokemon Breeder F', 'Female'),
    ('RU', 'RU', 'BattleFrontier_BattleArenaLobby', 'BATTLE ARENA',
     'LOCALID_ARENA_ATTENDANT', [],
     'RIKU', 'Black Belt', 'Black Belt', 'Male'),
    ('UU', 'UU', 'BattleFrontier_BattlePalaceLobby', 'BATTLE PALACE',
     'LOCALID_PALACE_ATTENDANT_SINGLES', ['LOCALID_PALACE_ATTENDANT_DOUBLES'],
     'UMA', 'Cooltrainer', 'Cooltrainer F', 'Female'),
    ('UBERS', 'UBERS', 'BattleFrontier_BattleDomeLobby', 'BATTLE DOME',
     'LOCALID_DOME_ATTENDANT_SINGLES', ['LOCALID_DOME_ATTENDANT_DOUBLES'],
     'DOMINIC', 'Cooltrainer', 'Cooltrainer M', 'Male'),
    ('OU', 'OU', 'BattleFrontier_BattleTowerLobby', 'BATTLE TOWER',
     'LOCALID_TOWER_ATTENDANT_SINGLES', ['LOCALID_TOWER_ATTENDANT_DOUBLES',
     'LOCALID_TOWER_ATTENDANT_MULTIS', 'LOCALID_TOWER_ATTENDANT_LINK_MULTIS'],
     'ALDOUS', 'Gentleman', 'Gentleman', 'Male'),
]

# Lounge 7 salesmen: (vanilla tutor script, Plastic Ox script, menu).
SALESMEN = [
    ('BattleFrontier_Lounge7_EventScript_LeftMoveTutor', 'PoxFrontier_FurnitureSalesman', 'SCROLL_MULTI_BF_SECRET_BASE_FURNITURE'),
    ('BattleFrontier_Lounge7_EventScript_RightMoveTutor', 'PoxFrontier_GardenSalesman', 'SCROLL_MULTI_BF_SECRET_BASE_GARDEN'),
]
SALESMAN_GFX = 'OBJ_EVENT_GFX_MART_EMPLOYEE'
# Exchange Service Corner clerks that sold items for BP; BP buys decorations only.
CLOSED_CLERKS = ['BattleFrontier_ExchangeServiceCorner_EventScript_VitaminClerk',
                 'BattleFrontier_ExchangeServiceCorner_EventScript_HoldItemClerk']
# Emerald's SCOTT, who hands over the FRONTIER PASS on the first visit.
SCOTT = {"local_id": "LOCALID_FRONTIER_RECEPTION_SCOTT", "graphics_id": "OBJ_EVENT_GFX_SCOTT", "x": 4, "y": 5,
         "elevation": 3, "movement_type": "MOVEMENT_TYPE_FACE_DOWN", "movement_range_x": 1, "movement_range_y": 1,
         "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": "0", "script": "0x0",
         "flag": "FLAG_HIDE_BATTLE_FRONTIER_RECEPTION_GATE_SCOTT"}

# One welcome per house (no two NPCs share dialogue).
WELCOME = {
    'LC': 'Welcome to the BATTLE PYRAMID.\nThis house holds LITTLE CUP rounds.',
    'PU': 'Welcome to the BATTLE PIKE.\nThis house holds PU rounds.',
    'NU': 'Welcome to the BATTLE FACTORY.\nThis house holds NU rounds.',
    'RU': 'Welcome to the BATTLE ARENA.\nThis house holds RU rounds.',
    'UU': 'Welcome to the BATTLE PALACE.\nThis house holds UU rounds.',
    'UBERS': 'Welcome to the BATTLE DOME.\nThis house holds UBERS rounds.\\pAnything goes here, legends too.',
    'OU': 'Welcome to the BATTLE TOWER.\nThis house holds OU rounds.\\pThe standard game, no legends\nfrom the UBERS list.',
}
CLEARED = {
    'LC': "Your PYRAMID streak stands at\n{STR_VAR_1}. Back for more?",
    'PU': 'The PIKE has you down for a\nstreak of {STR_VAR_1}. Again?',
    'NU': 'A FACTORY streak of {STR_VAR_1}.\nShall we see if it holds?',
    'RU': 'The ARENA crowd counts your\nstreak at {STR_VAR_1}. Another?',
    'UU': 'The PALACE records a streak of\n{STR_VAR_1}. One more battle?',
    'UBERS': 'Your DOME streak is {STR_VAR_1}.\nCare to stretch it?',
    'OU': 'Your TOWER streak is {STR_VAR_1}.\nReady to add to it?',
}
TRAINER_DEFEAT = {
    'LC': 'Small team, big lesson.',
    'PU': 'Not bad. Not bad at all.',
    'NU': 'You read every switch.',
    'RU': 'Clean hits. I yield.',
    'UU': 'Your team was the better one.',
    'UBERS': 'Even legends fall, it seems.',
    'OU': 'Beaten fair and square.',
}


def esc(text):
    """Python newlines -> the script compiler's \\n."""
    return text.replace('\n', '\\n')


def trainer_block(i, house):
    key, _, _, _, _, _, name, cls, pic, gender = house
    return (f'=== TRAINER_PLASTIC_OX_FRONTIER_{key} ===\nName: {name}\nClass: {cls}\nPic: {pic}\n'
            f'Gender: {gender}\nMusic: Intense\nDouble Battle: No\nAI: {AI}\n\n'
            'Magikarp\nLevel: 5\n- Splash\n')


def house_script(i, house):
    """One house's desk. Every line names the house, so no two attendants share text."""
    key, tier, _, name = house[:4]
    t = f'PoxFrontier_{key}'
    level = 5 if key == 'LC' else 100
    texts = {
        'Welcome': WELCOME[key],
        'Again': CLEARED[key],
        'Rules': f'A {name} challenge is one\nbattle. Every POKéMON must be\\l{tier}-legal.\\pYour team battles at level {level},\nthen goes back to its own levels.\\pShall we begin?',
        'Declined': f'The {name} is open\nwhenever you are ready.',
        'Begin': f'Your {name} streak is\n{{STR_VAR_1}}. Here comes your opponent!',
        'Won': f'You won! Your {name}\nstreak is now {{STR_VAR_1}}.\\pYou earned {{STR_VAR_2}} BP. Your POKéMON\nare back to their own levels.',
        'Silver': f"Thirty-five straight! The\n{name} silver symbol\\lis yours. It's on your PASS.",
        'Gold': f"Seventy straight! The {name}\ngold symbol is yours.\\pIt's on your FRONTIER PASS.",
        'Lost': f'That ends your {name}\nstreak. Your POKéMON are healed.\\pThe loss goes on your FRONTIER\nPASS. Come back and try again!',
        'Defeat': TRAINER_DEFEAT[key],
        'RefuseMove': f'The {name} uses\n{tier} rules.\\p{{STR_VAR_1}}\'s {{STR_VAR_2}}\nis banned here.',
        'RefuseItem': f"The {name} uses\n{tier} rules.\\p{{STR_VAR_1}} can't hold\n{{STR_VAR_2}} here.",
        'RefuseSpecies': f'The {name} uses\n{tier} rules.\\p{{STR_VAR_2}} is over the tier.\nPlease leave {{STR_VAR_1}} in the PC.',
        'RefuseDuplicate': f'The {name} uses\n{tier} rules.\\p{{STR_VAR_1}} is a second\n{{STR_VAR_2}}. Only one each.',
        'RefuseAbility': f'The {name} uses\n{tier} rules.\\p{{STR_VAR_1}} has {{STR_VAR_2}}.\nThat ability is banned here.',
        'RefuseBatonPass': f"The {name} uses\n{tier} rules.\\p{{STR_VAR_1}}'s BATON PASS set\nbreaks the Baton Pass clause.",
    }
    end = '\trelease\n\tend\n'
    refuse = ''.join(f'\tgoto_if_eq VAR_RESULT, {n}, {t}_{r}\n' for n, r in
                     [(1, 'RefuseMove'), (2, 'RefuseItem'), (3, 'RefuseSpecies'), (4, 'RefuseDuplicate'), (5, 'RefuseAbility')])
    body = f'''{t}_Attendant::
\tlock
\tfaceplayer
\tsetvar VAR_0x8004, {i}
\tspecial PoxFrontier_BufferStreak
\tcall_if_set FLAG_POX_FRONTIER_CLEARED_{key}, {t}_Again
\tcall_if_unset FLAG_POX_FRONTIER_CLEARED_{key}, {t}_Welcome
\tgoto_if_eq VAR_RESULT, NO, {t}_Declined
\tsetvar VAR_0x8004, {i}
\tspecialvar VAR_RESULT, PoxFrontier_CheckRules
\tgoto_if_ne VAR_RESULT, 0, {t}_Refuse
\tsetvar VAR_0x8004, {i}
\tspecial PoxFrontier_SaveBeforeBattle
\tspecial PoxFrontier_Begin
\tmsgbox {t}_Text_Begin, MSGBOX_DEFAULT
{t}_Battle::
\tspecial PoxFrontier_NextOpponent
\tclosemessage
\tcleartrainerflag TRAINER_PLASTIC_OX_FRONTIER_{key}
\ttrainerbattle_no_intro TRAINER_PLASTIC_OX_FRONTIER_{key}, {t}_Text_Defeat
\tspecialvar VAR_RESULT, GetBattleOutcome
\tgoto_if_ne VAR_RESULT, B_OUTCOME_WON, {t}_Lost
\tspecialvar VAR_RESULT, PoxFrontier_RecordWin
\tspecial PoxFrontier_End
\tsetflag FLAG_POX_FRONTIER_CLEARED_{key}
\tspecial PoxFrontier_SaveAfterBattle
\tgoto_if_eq VAR_RESULT, 1, {t}_Silver  @ POX_FRONTIER_SYMBOL_SILVER
\tgoto_if_eq VAR_RESULT, 2, {t}_Gold  @ POX_FRONTIER_SYMBOL_GOLD
\tmsgbox {t}_Text_Won, MSGBOX_DEFAULT
{end}{t}_Silver::
\tmsgbox {t}_Text_Won, MSGBOX_DEFAULT
\tplayfanfare MUS_OBTAIN_SYMBOL
\tmsgbox {t}_Text_Silver, MSGBOX_DEFAULT
\twaitfanfare
{end}{t}_Gold::
\tmsgbox {t}_Text_Won, MSGBOX_DEFAULT
\tplayfanfare MUS_OBTAIN_SYMBOL
\tmsgbox {t}_Text_Gold, MSGBOX_DEFAULT
\twaitfanfare
{end}{t}_Lost::
\tspecial PoxFrontier_RecordLoss
\tspecial PoxFrontier_End
\tspecial PoxFrontier_SaveAfterBattle
\tmsgbox {t}_Text_Lost, MSGBOX_DEFAULT
{end}{t}_Declined::
\tmsgbox {t}_Text_Declined, MSGBOX_DEFAULT
{end}{t}_Welcome::
\tmsgbox {t}_Text_Welcome, MSGBOX_DEFAULT
\tmsgbox {t}_Text_Rules, MSGBOX_YESNO
\treturn
{t}_Again::
\tmsgbox {t}_Text_Again, MSGBOX_YESNO
\treturn
{t}_Refuse::
{refuse}\tmsgbox {t}_Text_RefuseBatonPass, MSGBOX_DEFAULT
{end}'''
    for r in ('RefuseMove', 'RefuseItem', 'RefuseSpecies', 'RefuseDuplicate', 'RefuseAbility'):
        body += f'{t}_{r}::\n\tmsgbox {t}_Text_{r}, MSGBOX_DEFAULT\n{end}'
    body += '\n' + ''.join(f'{t}_Text_{k}::\n\t.string "{esc(v)}$"\n' for k, v in texts.items()) + '\n'
    return body


COMMON = r'''@ Battle Frontier scripts. Generated by plastic_ox/alpha/frontier.py.

@ Postgame hand-off: MOM -> OAK -> S.S. TICKET -> Lavender's pier (ferry.py).
PoxFrontier_PalletArrival::
	goto_if_unset FLAG_SYS_GAME_CLEAR, PoxFrontier_Return
	goto_if_set FLAG_POX_FRONTIER_MOM_TOLD, PoxFrontier_Return
	goto_if_set FLAG_POX_SS_TICKET, PoxFrontier_Return
	setvar VAR_POX_MOM_STATE, 2
PoxFrontier_Return::
	return

PoxFrontier_PalletFrameTable::
	map_script_2 VAR_POX_MOM_STATE, 2, PoxFrontier_MomCalls
	.2byte 0

PoxFrontier_MomCalls::
	lockall
	setvar VAR_POX_MOM_STATE, 1
	setflag FLAG_POX_FRONTIER_MOM_TOLD
	msgbox PoxFrontier_Text_MomCalls, MSGBOX_DEFAULT
	releaseall
	end

PoxFrontier_MomAtHome::
	goto_if_unset FLAG_SYS_GAME_CLEAR, PoxFrontier_Return
	goto_if_set FLAG_POX_SS_TICKET, PoxFrontier_Return
	setflag FLAG_POX_FRONTIER_MOM_TOLD
	msgbox PoxFrontier_Text_MomAtHome, MSGBOX_DEFAULT
	return

PoxFrontier_Oak::
	goto_if_set FLAG_POX_SS_TICKET, PoxFrontier_OakAfter
	msgbox PoxFrontier_Text_OakInvite, MSGBOX_DEFAULT
	giveitem ITEM_SS_TICKET
	goto_if_eq VAR_RESULT, FALSE, PoxFrontier_OakBagFull
	setflag FLAG_POX_SS_TICKET
	setflag FLAG_POX_FRONTIER_MOM_TOLD
	msgbox PoxFrontier_Text_OakDirections, MSGBOX_DEFAULT
	call PoxPgLugia_OakHint
	release
	end
PoxFrontier_OakBagFull::
	msgbox PoxFrontier_Text_OakBagFull, MSGBOX_DEFAULT
	release
	end
PoxFrontier_OakAfter::
	msgbox PoxFrontier_Text_OakAfter, MSGBOX_DEFAULT
	call PoxPgLugia_OakHint
	setvar VAR_0x8004, 0
	call PoxProf_Talk
	release
	end

@ RECEPTION GATE, first visit: the greeter waves the player to the desk, then
@ SCOTT walks over and hands over the FRONTIER PASS.
PoxFrontier_GateFirstVisit::
	lockall
	setvar VAR_HAS_ENTERED_BATTLE_FRONTIER, 1
	playse SE_PIN
	applymovement LOCALID_FRONTIER_RECEPTION_GREETER, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_FRONTIER_RECEPTION_GREETER, Common_Movement_Delay48
	waitmovement 0
	msgbox PoxFrontier_Text_GateStepUp, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, PoxFrontier_Movement_GateApproachDesk
	waitmovement 0
	msgbox PoxFrontier_Text_GateWelcome, MSGBOX_DEFAULT
	closemessage
	playse SE_PIN
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	applymovement LOCALID_PLAYER, PoxFrontier_Movement_GateFaceScott
	applymovement LOCALID_FRONTIER_RECEPTION_SCOTT, PoxFrontier_Movement_ScottEnter
	waitmovement 0
	msgbox PoxFrontier_Text_ScottHello, MSGBOX_DEFAULT
	call PoxFrontier_GivePass
	msgbox PoxFrontier_Text_ScottBye, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_FRONTIER_RECEPTION_SCOTT, PoxFrontier_Movement_ScottExit
	waitmovement 0
	removeobject LOCALID_FRONTIER_RECEPTION_SCOTT
	releaseall
	end

@ SCOTT only waits in the gate until the first visit.
PoxFrontier_GateTransition::
	goto_if_eq VAR_HAS_ENTERED_BATTLE_FRONTIER, 0, PoxFrontier_Return
	setflag FLAG_HIDE_BATTLE_FRONTIER_RECEPTION_GATE_SCOTT
	return

PoxFrontier_GivePass::
	playfanfare MUS_OBTAIN_ITEM
	message PoxFrontier_Text_ObtainedPass
	waitfanfare
	waitmessage
	setflag FLAG_SYS_FRONTIER_PASS
	msgbox PoxFrontier_Text_PassExplained, MSGBOX_DEFAULT
	return

PoxFrontier_Movement_GateApproachDesk:
	walk_up
	walk_up
	walk_left
	walk_left
	step_end

PoxFrontier_Movement_GateFaceScott:
	delay_16
	delay_16
	delay_16
	delay_8
	walk_in_place_faster_right
	step_end

PoxFrontier_Movement_ScottEnter:
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_left
	step_end

PoxFrontier_Movement_ScottExit:
	walk_right
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

@ The old pass desk: hands a pass to anyone who arrived before SCOTT did,
@ then explains the symbols.
PoxFrontier_GateBoards::
	lock
	faceplayer
	goto_if_set FLAG_SYS_FRONTIER_PASS, PoxFrontier_GateBoardsSymbols
	msgbox PoxFrontier_Text_GateNoPass, MSGBOX_DEFAULT
	call PoxFrontier_GivePass
	release
	end
PoxFrontier_GateBoardsSymbols::
	msgbox PoxFrontier_Text_GateBoards, MSGBOX_DEFAULT
	release
	end

@ Lounge 7: SECRET BASE salesmen, paid in BP (VAR_TEMP_2 = their menu).
PoxFrontier_FurnitureSalesman::
	lock
	faceplayer
	setvar VAR_TEMP_2, SCROLL_MULTI_BF_SECRET_BASE_FURNITURE
	msgbox PoxFrontier_Text_FurnitureHello, MSGBOX_DEFAULT
	goto PoxFrontier_SalesmanOpen

PoxFrontier_GardenSalesman::
	lock
	faceplayer
	setvar VAR_TEMP_2, SCROLL_MULTI_BF_SECRET_BASE_GARDEN
	msgbox PoxFrontier_Text_GardenHello, MSGBOX_DEFAULT
	goto PoxFrontier_SalesmanOpen

PoxFrontier_SalesmanOpen::
	special ShowBattlePointsWindow
PoxFrontier_SalesmanChoose::
	message PoxFrontier_Text_SalesmanWhich
	waitmessage
	copyvar VAR_0x8004, VAR_TEMP_2
	special ShowFrontierExchangeCornerItemIconWindow
	special ShowScrollableMultichoice
	special CloseFrontierExchangeCornerItemIconWindow
	copyvar VAR_0x8004, VAR_TEMP_2
	specialvar VAR_RESULT, PoxFrontier_PickDecorPrize
	goto_if_eq VAR_RESULT, FALSE, PoxFrontier_SalesmanBye
	bufferdecorationname STR_VAR_1, VAR_0x8009
	buffernumberstring STR_VAR_2, VAR_0x8008
	msgbox PoxFrontier_Text_SalesmanConfirm, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PoxFrontier_SalesmanChoose
	specialvar VAR_TEMP_1, GetFrontierBattlePoints
	goto_if_lt VAR_TEMP_1, VAR_0x8008, PoxFrontier_SalesmanShort
	checkdecorspace VAR_0x8009
	goto_if_eq VAR_RESULT, FALSE, PoxFrontier_SalesmanPCFull
	copyvar VAR_0x8004, VAR_0x8008
	special TakeFrontierBattlePoints
	adddecoration VAR_0x8009
	special UpdateBattlePointsWindow
	playse SE_SHOP
	msgbox PoxFrontier_Text_SalesmanSent, MSGBOX_DEFAULT
	goto PoxFrontier_SalesmanChoose
PoxFrontier_SalesmanShort::
	msgbox PoxFrontier_Text_SalesmanShort, MSGBOX_DEFAULT
	goto PoxFrontier_SalesmanChoose
PoxFrontier_SalesmanPCFull::
	msgbox PoxFrontier_Text_SalesmanPCFull, MSGBOX_DEFAULT
PoxFrontier_SalesmanBye::
	msgbox PoxFrontier_Text_SalesmanBye, MSGBOX_DEFAULT
	special CloseBattlePointsWindow
	release
	end

PoxFrontier_Text_GateStepUp::
	.string "Is this your first sailing out?\n"
	.string "Step up to the desk, please.$"

PoxFrontier_Text_GateWelcome::
	.string "Welcome to the BATTLE FRONTIER.\p"
	.string "Your S.S. TICKET is all the\n"
	.string "paperwork we ask for.\p"
	.string "Seven houses, seven tiers, one\n"
	.string "desk in each. A challenge there\l"
	.string "is a single battle.\p"
	.string "The plaza is through the far\n"
	.string "doors. Enjoy your stay.$"

PoxFrontier_Text_ScottHello::
	.string "SCOTT: Well, well! The CHAMPION\n"
	.string "made the crossing!\p"
	.string "I'm SCOTT. I built this place for\n"
	.string "trainers like you. Here, this is\l"
	.string "for you.$"

PoxFrontier_Text_ObtainedPass::
	.string "{PLAYER} obtained the\n"
	.string "FRONTIER PASS.$"

PoxFrontier_Text_PassExplained::
	.string "Win thirty-five straight in a\n"
	.string "house for its silver symbol, and\l"
	.string "seventy for gold.\p"
	.string "The PASS keeps your symbols, your\n"
	.string "BP and every FRONTIER loss.\p"
	.string "Open it where your TRAINER CARD\n"
	.string "used to be on the menu.$"

PoxFrontier_Text_ScottBye::
	.string "SCOTT: Spend your BP in the\n"
	.string "lounges. A SECRET BASE deserves\l"
	.string "nice things. See you around!$"

PoxFrontier_Text_GateNoPass::
	.string "No FRONTIER PASS yet? We issue\n"
	.string "one to every visitor now.$"

PoxFrontier_Text_GateBoards::
	.string "Thirty-five wins in a row earns a\n"
	.string "house's silver symbol. Seventy\l"
	.string "earns its gold one.\p"
	.string "Lose once and that house's streak\n"
	.string "starts over from zero.$"

PoxFrontier_Text_FurnitureHello::
	.string "Desks, chairs, even tents! Fill\n"
	.string "your SECRET BASE, all for BP.$"

PoxFrontier_Text_GardenHello::
	.string "A SECRET BASE needs plants and a\n"
	.string "good mat. I take BP, of course.$"

PoxFrontier_Text_SalesmanWhich::
	.string "What catches your eye?$"

PoxFrontier_Text_SalesmanConfirm::
	.string "{STR_VAR_1} for {STR_VAR_2} BP.\n"
	.string "Shall I ring it up?$"

PoxFrontier_Text_SalesmanSent::
	.string "Done! It's on its way to your PC.$"

PoxFrontier_Text_SalesmanShort::
	.string "You're a few BP short for that\n"
	.string "one, I'm afraid.$"

PoxFrontier_Text_SalesmanPCFull::
	.string "Your PC has no room for more\n"
	.string "decorations right now.$"

PoxFrontier_Text_SalesmanBye::
	.string "Come back when your BP piles up!$"

PoxFrontier_Text_MomCalls::
	.string "MOM: {PLAYER}! Over here!\p"
	.string "The CHAMPION, my own child!\n"
	.string "I watched it all on TV!\p"
	.string "PROFESSOR OAK called, too.\n"
	.string "He wants to see you at his lab.$"

PoxFrontier_Text_MomAtHome::
	.string "MOM: Oh, before I forget!\n"
	.string "PROFESSOR OAK wants to see you.\p"
	.string "He said it was about something\n"
	.string "past LAVENDER TOWN.$"

PoxFrontier_Text_OakInvite::
	.string "OAK: {PLAYER}! CHAMPION!\n"
	.string "I knew you had it in you.\p"
	.string "A champion shouldn't run out of\n"
	.string "challengers. So, take this.$"

PoxFrontier_Text_OakBagFull::
	.string "OAK: Your BAG is full!\n"
	.string "Make some room and come back.$"

PoxFrontier_Text_OakDirections::
	.string "OAK: That S.S. TICKET is good for\n"
	.string "the ferry to the BATTLE FRONTIER.\p"
	.string "Take the road south of LAVENDER\n"
	.string "TOWN down to the pier.\p"
	.string "Show it to the CAPTAIN there.\n"
	.string "He knows where every boat goes.\p"
	.string "Each house on the FRONTIER holds\n"
	.string "a different tier. Try them all!$"

PoxFrontier_Text_OakAfter::
	.string "OAK: The ferry leaves from the pier\n"
	.string "south of LAVENDER TOWN. Off you go!$"
'''



def insert_after(text, anchor, line, path):
    if line in text:
        return text
    if anchor not in text:
        raise SystemExit(f'{path}: no {anchor.strip()!r}')
    return text.replace(anchor, anchor + line, 1)


def install(read, put):
    path = 'include/constants/plastic_ox_flags.h'
    header = read(path)
    block = ''.join(f'// {comment}\n#define {name} (POX_EXT_FLAGS_START + {n})\n' for name, n, comment in EXT_FLAGS)
    begin, end = '// Battle Frontier (plastic_ox/alpha/frontier.py).\n', '// End Battle Frontier flags.\n'
    header = re.sub(re.escape(begin) + '.*?' + re.escape(end) + '\n?', '', header, flags=re.S)
    header = header.replace('#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H',
                            begin + block + end + '\n#endif // GUARD_CONSTANTS_PLASTIC_OX_FLAGS_H')
    put(path, header)

    # Opponents.
    path = 'include/constants/opponents.h'
    text = re.sub(r'#define TRAINER_PLASTIC_OX_FRONTIER_\w+ \d+\n', '', read(path))
    for i, house in enumerate(HOUSES):
        define = f'#define TRAINER_PLASTIC_OX_FRONTIER_{house[0]} {FIRST_TRAINER_ID + i}\n'
        if define not in text:
            text = text.replace('// End Plastic Ox story trainers.', define + '// End Plastic Ox story trainers.')
    last = FIRST_TRAINER_ID + len(HOUSES)
    for constant in ['TRAINERS_COUNT_EMERALD', 'MAX_TRAINERS_COUNT_EMERALD']:
        text = re.sub(r'(#define ' + constant + r'\s+)(\d+)',
                      lambda m: m[1] + str(max(last, int(m[2]))), text)
    put(path, text)

    path = 'src/data/trainers.party'
    text = re.sub(r'=== TRAINER_PLASTIC_OX_FRONTIER_\w+ ===\n.*?(?=\n=== |\Z)', '', read(path), flags=re.S)
    put(path, text.rstrip() + '\n\n' + '\n'.join(trainer_block(i, h) for i, h in enumerate(HOUSES)))

    # House lobbies: the singles desk runs the tier; the other desks close.
    for key, _, house_map, _, attendant, hide, *_ in HOUSES:
        path = f'data/maps/{house_map}/map.json'
        lobby = json.loads(read(path))
        found = set()
        for obj in lobby['object_events']:
            if obj.get('local_id') == attendant:
                obj['script'] = f'PoxFrontier_{key}_Attendant'
                found.add(attendant)
            elif obj.get('local_id') in hide:
                obj['flag'] = 'FLAG_SYS_GAME_CLEAR'
                found.add(obj['local_id'])
        missing = {attendant, *hide} - found
        if missing:
            raise SystemExit(f'{path}: no {sorted(missing)}')
        put(path, json.dumps(lobby, indent=2) + '\n')

    # Scripts.
    body = COMMON + '\n' + ''.join(house_script(i, h) for i, h in enumerate(HOUSES))
    put('data/scripts/plastic_ox_frontier.inc', body)
    text = read('data/event_scripts.s')
    line = '\t.include "data/scripts/plastic_ox_frontier.inc"\n'
    if line not in text:
        text = text.rstrip('\n') + '\n' + line
    put('data/event_scripts.s', text)

    # Reception Gate: the first visit is the greeter's welcome and SCOTT's
    # FRONTIER PASS (PoxFrontier_GateFirstVisit); the old pass desk explains the
    # symbols, and hands a pass to anyone who arrived before SCOTT came back.
    path = 'data/maps/BattleFrontier_ReceptionGate/scripts.inc'
    text = read(path)
    gate = 'BattleFrontier_ReceptionGate_'
    text = re.sub(gate + r'EventScript_FirstTimeEntering::.*?(?=' + gate + 'EventScript_Greeter::)',
                  gate + 'EventScript_FirstTimeEntering::\n\tgoto PoxFrontier_GateFirstVisit\n\n', text, flags=re.S)
    text = re.sub(gate + r'EventScript_FrontierPassGuide::.*?(?=' + gate + 'Text_FirstTimeHereThisWay:)', '', text, flags=re.S)
    # ...and the scene's now-unreferenced text goes with it.
    for label in re.findall('^(' + gate + r'Text_\w+):\n', text, flags=re.M):
        if len(re.findall(r'\b' + label + r'\b', text)) == 1:
            text = re.sub('^' + label + r':\n(?:\t.*\n)*\n?', '', text, flags=re.M)
    if gate + 'EventScript_ScottScene' in text:
        raise SystemExit(f'{path}: Emerald FRONTIER PASS scene still referenced')
    text = insert_after(text, gate + 'OnTransition:\n', '\tcall PoxFrontier_GateTransition\n', path)
    put(path, text.rstrip('\n') + '\n')
    path = 'data/maps/BattleFrontier_ReceptionGate/map.json'
    gate_map = json.loads(read(path))
    if not any(o.get('local_id') == SCOTT['local_id'] for o in gate_map['object_events']):
        gate_map['object_events'].append(dict(SCOTT))
    desks = [o for o in gate_map['object_events']
             if o['script'] in (gate + 'EventScript_FrontierPassGuide', 'PoxFrontier_GateBoards')]
    if len(desks) != 1:
        raise SystemExit(f'{path}: expected one pass desk, found {len(desks)}')
    desks[0]['script'] = 'PoxFrontier_GateBoards'
    put(path, json.dumps(gate_map, indent=2) + '\n')

    # Lounge 7: the move tutors become SECRET BASE salesmen.
    path = 'data/maps/BattleFrontier_Lounge7/map.json'
    lounge = json.loads(read(path))
    for tutor, script, _ in SALESMEN:
        objs = [o for o in lounge['object_events'] if o['script'] in (tutor, script)]
        if len(objs) != 1:
            raise SystemExit(f'{path}: expected one {tutor}, found {len(objs)}')
        objs[0]['script'] = script
        objs[0]['graphics_id'] = SALESMAN_GFX
    put(path, json.dumps(lounge, indent=2) + '\n')
    # Exchange Service Corner: BP no longer buys items.
    path = 'data/maps/BattleFrontier_ExchangeServiceCorner/map.json'
    corner = json.loads(read(path))
    corner['object_events'] = [o for o in corner['object_events'] if o['script'] not in CLOSED_CLERKS]
    put(path, json.dumps(corner, indent=2) + '\n')

    # After the credits the new Champion wakes up in their own room (GameClear in
    # src/post_battle_event_funcs.c); a later whiteout returns to MOM downstairs.
    # Appended last so earlier heal-location ids keep their numbers.
    path = 'src/data/heal_locations.json'
    heal = json.loads(read(path))
    heal['heal_locations'] = [h for h in heal['heal_locations'] if h['id'] != 'HEAL_LOCATION_POX_PLAYERS_ROOM']
    heal['heal_locations'].append(dict(id='HEAL_LOCATION_POX_PLAYERS_ROOM', map='MAP_PALLET_TOWN_PLAYERS_HOUSE_2F', x=6, y=6,
                                       respawn_map='MAP_PALLET_TOWN_PLAYERS_HOUSE_1F', respawn_npc='LOCALID_PLAYERS_HOUSE_1F_MOM',
                                       respawn_x=8, respawn_y=5))
    put(path, json.dumps(heal, indent=2) + '\n')

    # Pallet: MOM calls on arrival (region callback + frame table).
    path = 'data/scripts/plastic_ox_region.inc'
    put(path, insert_after(read(path), 'PoxRegion_Arrival_PalletTown_Frlg::\n',
                           '\tcall PoxFrontier_PalletArrival\n', path))
    path = 'data/maps/PalletTown_Frlg/scripts.inc'
    put(path, insert_after(read(path), '\tmap_script MAP_SCRIPT_ON_TRANSITION, PoxRegion_Arrival_PalletTown_Frlg\n',
                           '\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, PoxFrontier_PalletFrameTable\n', path))
    # MOM at home, before her usual rest.
    path = 'data/maps/PalletTown_PlayersHouse_1F_Frlg/scripts.inc'
    put(path, insert_after(read(path), '\tgoto_if_unset FLAG_POX_STORY_STARTER, PalletTown_Mom_BeforeStarter\n',
                           '\tcall PoxFrontier_MomAtHome\n', path))
    # OAK hands over the invite once the player is Champion.
    path = 'data/scripts/plastic_ox_pallet.inc'
    put(path, insert_after(read(path), 'Pox_Oak::\n    goto_if_unset FLAG_POX_TRIGGERS_ENABLED, Pox_End\n    lock\n    faceplayer\n    call Pox_LabIntroduction\n',
                           '    goto_if_set FLAG_SYS_GAME_CLEAR, PoxFrontier_Oak\n', path))


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[2]
    install(lambda p: (root / p).read_text(),
            lambda p, s: ((root / p).parent.mkdir(parents=True, exist_ok=True),
                          (root / p).write_text(s)))
