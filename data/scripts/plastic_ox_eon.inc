@ Post-game Eon duo: LATIAS and LATIOS (hand-written; not a generator output).
@
@ FLAG_POX_RAYQUAZA_RESOLVED  RAYQUAZA caught or knocked out in the Dragon's Den
@                             (DragonsDen_Cavern_hns); fleeing doesn't set it
@ FLAG_POX_EON_DUO_RELEASED   the Blackthorn den-door scene has played; both
@                             were added as roamers (special PoxEon_ReleaseRoamers)
@ FLAG_POX_CAUGHT_LATIAS/_LATIOS  set by the engine when a roamer battle ends
@                             in a catch (src/battle_main.c)
@ FLAG_POX_GOT_SOUL_DEW       MR. STONE (Devon 3F) handed over the SOUL DEW
@
@ A roamer that was knocked out goes inactive; PoxPostgame_Respawn (Hall of
@ Fame) calls PoxEon_ReleaseRoamers, which re-adds any Eon that is neither
@ caught nor already roaming.

@ ---------------------------------------------------------------------------
@ Blackthorn City, outside the Dragon's Den door (26,12).
@ The scene is armed only when the player steps out of the Den door after
@ RAYQUAZA is resolved and before the duo has been released. CLAIR (hidden by
@ FLAG_TEMP_11 otherwise) waits on the shore; the elder has already stepped
@ aside to (27,13) after the Hall of Fame. LATIAS and LATIOS (FLAG_TEMP_12/13)
@ only exist for the scene.
PoxEon_BlackthornOnTransition::
	setflag FLAG_TEMP_11
	setflag FLAG_TEMP_12
	setflag FLAG_TEMP_13
	call_if_set FLAG_POX_RAYQUAZA_RESOLVED, PoxEon_BlackthornArm
	return

PoxEon_BlackthornArm:
	goto_if_set FLAG_POX_EON_DUO_RELEASED, PoxEon_Return
	goto_if_unset FLAG_SYS_GAME_CLEAR, PoxEon_Return
	getplayerxy VAR_0x8004, VAR_0x8005
	goto_if_ne VAR_0x8004, 26, PoxEon_Return
	goto_if_gt VAR_0x8005, 13, PoxEon_Return
	clearflag FLAG_TEMP_11
	setvar VAR_TEMP_2, 1
PoxEon_Return:
	return

PoxEon_BlackthornScene::
	lockall
	setvar VAR_TEMP_2, 0
	getplayerxy VAR_0x8004, VAR_0x8005
	call_if_eq VAR_0x8005, 12, PoxEon_PlayerStepOut
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	delay 20
	applymovement LOCALID_BLACKTHORN_EON_CLAIR, PoxEon_Movement_ClairApproach
	waitmovement 0
	msgbox PoxEon_Text_Clair1, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_BLACKTHORN_DEN_ELDER, Common_Movement_FaceLeft
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox PoxEon_Text_Elder1, MSGBOX_DEFAULT
	closemessage
	@ A rush of wings over the lake.
	playse SE_M_FLY
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	applymovement LOCALID_BLACKTHORN_DEN_ELDER, Common_Movement_FaceDown
	waitmovement 0
	clearflag FLAG_TEMP_12
	clearflag FLAG_TEMP_13
	addobject LOCALID_BLACKTHORN_EON_LATIAS
	addobject LOCALID_BLACKTHORN_EON_LATIOS
	applymovement LOCALID_BLACKTHORN_EON_LATIAS, PoxEon_Movement_LatiasArrive
	applymovement LOCALID_BLACKTHORN_EON_LATIOS, PoxEon_Movement_LatiosArrive
	waitmovement LOCALID_BLACKTHORN_EON_LATIAS
	waitmovement LOCALID_BLACKTHORN_EON_LATIOS
	waitse
	playmoncry SPECIES_LATIAS, CRY_MODE_ENCOUNTER
	applymovement LOCALID_BLACKTHORN_EON_LATIAS, Common_Movement_FaceUp
	waitmoncry
	playmoncry SPECIES_LATIOS, CRY_MODE_ENCOUNTER
	applymovement LOCALID_BLACKTHORN_EON_LATIOS, Common_Movement_FaceUp
	waitmoncry
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	applymovement LOCALID_BLACKTHORN_EON_CLAIR, Common_Movement_ExclamationMark
	applymovement LOCALID_BLACKTHORN_DEN_ELDER, Common_Movement_ExclamationMark
	waitmovement 0
	@ They circle each other once, then split east and west.
	applymovement LOCALID_BLACKTHORN_EON_LATIAS, PoxEon_Movement_LatiasCircle
	applymovement LOCALID_BLACKTHORN_EON_LATIOS, PoxEon_Movement_LatiosCircle
	waitmovement LOCALID_BLACKTHORN_EON_LATIAS
	waitmovement LOCALID_BLACKTHORN_EON_LATIOS
	playse SE_M_FLY
	applymovement LOCALID_BLACKTHORN_EON_LATIAS, PoxEon_Movement_LatiasLeave
	applymovement LOCALID_BLACKTHORN_EON_LATIOS, PoxEon_Movement_LatiosLeave
	waitmovement LOCALID_BLACKTHORN_EON_LATIAS
	waitmovement LOCALID_BLACKTHORN_EON_LATIOS
	removeobject LOCALID_BLACKTHORN_EON_LATIAS
	removeobject LOCALID_BLACKTHORN_EON_LATIOS
	setseenmon SPECIES_LATIAS
	setseenmon SPECIES_LATIOS
	setflag FLAG_POX_EON_DUO_RELEASED
	special PoxEon_ReleaseRoamers
	delay 20
	applymovement LOCALID_BLACKTHORN_EON_CLAIR, Common_Movement_FaceUp
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	msgbox PoxEon_Text_Clair2, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_BLACKTHORN_DEN_ELDER, Common_Movement_FaceLeft
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox PoxEon_Text_Elder2, MSGBOX_DEFAULT
	closemessage
	@ CLAIR heads back to her Gym; nothing is left standing in the way.
	applymovement LOCALID_BLACKTHORN_EON_CLAIR, PoxEon_Movement_ClairLeave
	waitmovement 0
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_BLACKTHORN_EON_CLAIR
	fadescreen FADE_FROM_BLACK
	releaseall
	end

@ The scene actors are never left standing, but each needs a script.
PoxEon_ClairWaiting::
	msgbox PoxEon_Text_Clair1, MSGBOX_NPC
	end

PoxEon_Lati::
	end

PoxEon_PlayerStepOut:
	applymovement LOCALID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	return

PoxEon_Movement_ClairApproach:
	walk_up
	face_up
	step_end

PoxEon_Movement_ClairLeave:
	face_down
	walk_down
	step_end

@ Over the lake: LATIAS from the west, LATIOS from the east, meeting in front
@ of the shore. Scripted moves ignore collision, so the water is no obstacle.
PoxEon_Movement_LatiasArrive:
	walk_fast_right
	walk_fast_right
	walk_fast_right
	face_up
	step_end

PoxEon_Movement_LatiosArrive:
	walk_fast_left
	walk_fast_left
	walk_fast_left
	face_up
	step_end

PoxEon_Movement_LatiasCircle:
	walk_up
	walk_left
	walk_down
	walk_right
	jump_in_place_up
	step_end

PoxEon_Movement_LatiosCircle:
	walk_up
	walk_right
	walk_down
	walk_left
	jump_in_place_up
	step_end

PoxEon_Movement_LatiasLeave:
	walk_faster_left
	walk_faster_left
	walk_faster_left
	walk_faster_left
	walk_faster_left
	walk_faster_left
	walk_faster_left
	walk_faster_left
	walk_faster_left
	walk_faster_left
	step_end

PoxEon_Movement_LatiosLeave:
	walk_faster_right
	walk_faster_right
	walk_faster_right
	walk_faster_right
	walk_faster_right
	walk_faster_right
	walk_faster_right
	walk_faster_right
	walk_faster_right
	walk_faster_right
	step_end

@ ---------------------------------------------------------------------------
@ MR. STONE, Devon Corporation 3F (his office). Before the duo is released,
@ and while the RED ORB / GROUDON errand is still open, he speaks for that
@ quest exactly as before (PoxTournament_Stone).
PoxEon_Stone::
	goto_if_unset FLAG_POX_EON_DUO_RELEASED, PoxTournament_Stone
	checkitem ITEM_RED_ORB
	goto_if_eq VAR_RESULT, FALSE, PoxEon_StoneEon
	goto_if_unset FLAG_POX_PG_CAUGHT_GROUDON, PoxTournament_Stone
PoxEon_StoneEon:
	lockall
	faceplayer
	goto_if_set FLAG_POX_GOT_SOUL_DEW, PoxEon_StoneAfter
	getcaughtmon SPECIES_LATIAS
	goto_if_eq VAR_RESULT, FALSE, PoxEon_StoneHint
	getcaughtmon SPECIES_LATIOS
	goto_if_eq VAR_RESULT, FALSE, PoxEon_StoneHint
	msgbox PoxEon_Text_StoneReward, MSGBOX_DEFAULT
	giveitem ITEM_SOUL_DEW
	goto_if_eq VAR_RESULT, FALSE, PoxEon_StoneNoRoom
	setflag FLAG_POX_GOT_SOUL_DEW
	releaseall
	end

PoxEon_StoneNoRoom:
	msgbox PoxEon_Text_StoneNoRoom, MSGBOX_DEFAULT
	releaseall
	end

PoxEon_StoneHint:
	msgbox PoxEon_Text_StoneHint, MSGBOX_DEFAULT
	releaseall
	end

PoxEon_StoneAfter:
	msgbox PoxEon_Text_StoneAfter, MSGBOX_DEFAULT
	releaseall
	end

PoxEon_Text_Clair1:
	.string "CLAIR: So you've met the dragon\n"
	.string "that rules the skies.\p"
	.string "Even in the DRAGON CLAN, few have\n"
	.string "ever stood in front of RAYQUAZA.$"

PoxEon_Text_Elder1:
	.string "ELDER: Long ago, our ancestors\n"
	.string "spoke of two dragons that\l"
	.string "traveled together under the sky.\p"
	.string "Unlike RAYQUAZA, they seldom show\n"
	.string "themselves to people.\p"
	.string "They wander where they like,\n"
	.string "over mountains and seas.$"

PoxEon_Text_Clair2:
	.string "CLAIR: LATIAS and LATIOS!\n"
	.string "I'd only ever heard the stories!$"

PoxEon_Text_Elder2:
	.string "ELDER: The EON POKéMON…\n"
	.string "Perhaps RAYQUAZA drew them here.\p"
	.string "They will roam the whole region\n"
	.string "now. Whoever hopes to find them\l"
	.string "will need patience.\p"
	.string "MR. STONE of the DEVON\n"
	.string "CORPORATION has studied relics\l"
	.string "tied to legendary POKéMON.\p"
	.string "His office is in RUSTBORO.\n"
	.string "He may know more about these two.$"

PoxEon_Text_StoneHint:
	.string "MR. STONE: Ah, the EON POKéMON!\n"
	.string "I've spent years studying relics\l"
	.string "tied to those two.\p"
	.string "DEVON recovered a rather unusual\n"
	.string "gemstone some time ago. I believe\l"
	.string "it shares a link with LATIAS and\l"
	.string "LATIOS.\p"
	.string "If you manage to catch both of\n"
	.string "them, I'd very much like to hear\l"
	.string "about it.$"

PoxEon_Text_StoneReward:
	.string "MR. STONE: Remarkable! You caught\n"
	.string "both LATIAS and LATIOS!\p"
	.string "The gemstone I mentioned is called\n"
	.string "the SOUL DEW. Legend says it holds\l"
	.string "the crystallized spirit of an EON\l"
	.string "POKéMON.\p"
	.string "Entrusted to LATIAS or LATIOS, it\n"
	.string "draws out extraordinary power.\p"
	.string "I think you've proven yourself its\n"
	.string "rightful keeper. Please, take it.$"

PoxEon_Text_StoneNoRoom:
	.string "MR. STONE: No room in your BAG?\n"
	.string "I'll keep it in the safe here.\l"
	.string "Come back for it anytime.$"

PoxEon_Text_StoneAfter:
	.string "MR. STONE: The bond between a\n"
	.string "TRAINER and their POKéMON is\l"
	.string "something even our finest\l"
	.string "scientists can't fully explain.\p"
	.string "Take good care of LATIAS and\n"
	.string "LATIOS.$"
