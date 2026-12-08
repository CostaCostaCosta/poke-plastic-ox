@ Post-game Eon duo: LATIAS and LATIOS (hand-written; not a generator output).
@
@ FLAG_POX_RAYQUAZA_RESOLVED  RAYQUAZA caught or knocked out in the Dragon's Den
@                             (DragonsDen_Cavern_hns); fleeing doesn't set it
@ FLAG_POX_EON_DUO_RELEASED   the Blackthorn den-door scene has played; both
@                             were added as roamers (special PoxEon_ReleaseRoamers)
@ FLAG_POX_CAUGHT_LATIAS/_LATIOS  set by the engine when a roamer battle ends
@                             in a catch (src/battle_main.c)
@ FLAG_POX_GOT_SOUL_DEW       the SOUL DEW was handed over: by the footprint
@                             researcher in OLDALE TOWN, or by MR. STONE on a
@                             save from before the quest moved (same flag)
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
@ OLDALE TOWN: the footprint researcher gives the SOUL DEW. Entered from his
@ map script with the lock held, once the adventure has started. He needs the
@ Hall of Fame and LATIAS and LATIOS both in the party at that moment
@ (checkspecies reads the party, not the Pokedex); nothing is remembered from
@ one visit to the next except the reward itself.
PoxEon_Researcher::
	goto_if_set FLAG_POX_GOT_SOUL_DEW, PoxEon_ResearcherAfter
	goto_if_unset FLAG_SYS_GAME_CLEAR, PoxEon_ResearcherEarly
	checkspecies SPECIES_LATIAS
	copyvar VAR_0x8008, VAR_RESULT
	checkspecies SPECIES_LATIOS
	copyvar VAR_0x8009, VAR_RESULT
	goto_if_eq VAR_0x8008, FALSE, PoxEon_ResearcherNoLatias
	goto_if_eq VAR_0x8009, FALSE, PoxEon_ResearcherOnlyLatias
	msgbox PoxEon_Text_ResearcherBoth, MSGBOX_DEFAULT
	closemessage
	playse SE_SHINY
	fadescreen FADE_TO_WHITE
	fadescreen FADE_FROM_WHITE
	waitse
	msgbox PoxEon_Text_ResearcherGlow, MSGBOX_DEFAULT
	giveitem ITEM_SOUL_DEW
	goto_if_eq VAR_RESULT, FALSE, PoxEon_ResearcherNoRoom
	setflag FLAG_POX_GOT_SOUL_DEW
	msgbox PoxEon_Text_ResearcherSolved, MSGBOX_DEFAULT
	release
	end

PoxEon_ResearcherNoLatias:
	goto_if_eq VAR_0x8009, TRUE, PoxEon_ResearcherOnlyLatios
	msgbox PoxEon_Text_ResearcherNeither, MSGBOX_DEFAULT
	release
	end

PoxEon_ResearcherOnlyLatios:
	msgbox PoxEon_Text_ResearcherOnlyBlue, MSGBOX_DEFAULT
	release
	end

PoxEon_ResearcherOnlyLatias:
	msgbox PoxEon_Text_ResearcherOnlyRed, MSGBOX_DEFAULT
	release
	end

PoxEon_ResearcherNoRoom:
	msgbox PoxEon_Text_ResearcherNoRoom, MSGBOX_DEFAULT
	release
	end

PoxEon_ResearcherEarly:
	msgbox PoxEon_Text_ResearcherEarly, MSGBOX_DEFAULT
	release
	end

PoxEon_ResearcherAfter:
	msgbox PoxEon_Text_ResearcherAfter, MSGBOX_DEFAULT
	release
	end

@ Optional pointers at him, both silent once the SOUL DEW is given.
@ PROF. BIRCH in FORTREE, after his own business (callable).
PoxEon_BirchHint::
	goto_if_unset FLAG_SYS_GAME_CLEAR, PoxEon_Return
	goto_if_set FLAG_POX_GOT_SOUL_DEW, PoxEon_Return
	getcaughtmon SPECIES_LATIAS
	goto_if_eq VAR_RESULT, FALSE, PoxEon_BirchRumor
	getcaughtmon SPECIES_LATIOS
	goto_if_eq VAR_RESULT, FALSE, PoxEon_BirchRumor
	msgbox PoxEon_Text_BirchBoth, MSGBOX_DEFAULT
	return
PoxEon_BirchRumor:
	msgbox PoxEon_Text_BirchRumor, MSGBOX_DEFAULT
	return

@ The girl across the square in OLDALE. VAR_RESULT is TRUE while she has news.
PoxEon_NeighborHasNews::
	setvar VAR_RESULT, FALSE
	goto_if_unset FLAG_SYS_GAME_CLEAR, PoxEon_Return
	goto_if_set FLAG_POX_GOT_SOUL_DEW, PoxEon_Return
	setvar VAR_RESULT, TRUE
	return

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
	.string "ELDER: The EON POKéMON… Perhaps\n"
	.string "RAYQUAZA drew them here.\p"
	.string "They will roam the whole region\n"
	.string "now. Whoever hopes to find them\l"
	.string "will need patience.\p"
	.string "I hear a researcher down in OLDALE\n"
	.string "TOWN has spent years chasing two\l"
	.string "POKéMON that nobody else can see.\p"
	.string "He may know more about these two\n"
	.string "than he realizes.$"

PoxEon_Text_ResearcherEarly:
	.string "I've been investigating reports of\n"
	.string "two mysterious POKéMON.\p"
	.string "Apparently, they can become\n"
	.string "invisible!\p"
	.string "How am I supposed to study POKéMON\n"
	.string "I can't even see?\p"
	.string "At least they can't leave\n"
	.string "misleading footprints!$"

PoxEon_Text_ResearcherNeither:
	.string "I've made an incredible discovery!\p"
	.string "While investigating sightings of\n"
	.string "two mysterious flying POKéMON, I\l"
	.string "found this unusual gemstone.\p"
	.string "Sometimes it seems to glow for no\n"
	.string "apparent reason.\p"
	.string "I believe it may be connected to\n"
	.string "those two POKéMON.\p"
	.string "One is red, and the other is blue.\p"
	.string "If you ever catch them, please\n"
	.string "bring them here.\p"
	.string "I need to see both the red and\n"
	.string "blue ones to test my theory!$"

PoxEon_Text_ResearcherOnlyBlue:
	.string "That's it! The blue one!\p"
	.string "Look! My gemstone is reacting to\n"
	.string "your POKéMON!\p"
	.string "But something is still missing…\p"
	.string "I need to see the red one as well.\p"
	.string "Please bring them both here\n"
	.string "together!$"

PoxEon_Text_ResearcherOnlyRed:
	.string "That's it! The red one!\p"
	.string "Look! My gemstone is reacting to\n"
	.string "your POKéMON!\p"
	.string "But something is still missing…\p"
	.string "I need to see the blue one as\n"
	.string "well.\p"
	.string "Please bring them both here\n"
	.string "together!$"

PoxEon_Text_ResearcherBoth:
	.string "The red one AND the blue one!\p"
	.string "They're both right here in front\n"
	.string "of me!\p"
	.string "Wait! Look at the gemstone!$"

PoxEon_Text_ResearcherGlow:
	.string "It's glowing!\p"
	.string "I knew it! There really is a\n"
	.string "connection!\p"
	.string "I've read about a mysterious\n"
	.string "gemstone called SOUL DEW that\l"
	.string "possesses a special power when\l"
	.string "held by these POKéMON.\p"
	.string "These must be LATIOS and LATIAS!\p"
	.string "Here, TRAINER. I'd like you to\n"
	.string "have it.$"

PoxEon_Text_ResearcherNoRoom:
	.string "Oh! Your BAG can't fit another\n"
	.string "thing.\p"
	.string "I'll keep the gemstone with my\n"
	.string "sketches. Make some room and come\l"
	.string "straight back!$"

PoxEon_Text_ResearcherSolved:
	.string "I've finally solved a real POKéMON\n"
	.string "mystery!\p"
	.string "PROFESSOR BIRCH is never going to\n"
	.string "believe this!$"

PoxEon_Text_ResearcherAfter:
	.string "To think that my research began\n"
	.string "with a set of footprints…\p"
	.string "And now I've studied two of the\n"
	.string "rarest POKéMON in the world!\p"
	.string "Thank you for helping me make such\n"
	.string "an incredible discovery!$"

PoxEon_Text_BirchRumor:
	.string "BIRCH: A researcher in OLDALE TOWN\n"
	.string "has been studying LATIOS and\l"
	.string "LATIAS.\p"
	.string "He's discovered an unusual\n"
	.string "gemstone that may be connected to\l"
	.string "them.\p"
	.string "If you manage to catch both\n"
	.string "POKéMON, you should pay him a\l"
	.string "visit.$"

PoxEon_Text_BirchBoth:
	.string "BIRCH: You've caught both LATIOS\n"
	.string "and LATIAS?\p"
	.string "That researcher in OLDALE TOWN\n"
	.string "will be delighted!\p"
	.string "You should take both of them to\n"
	.string "see him.$"

PoxEon_Text_OldaleGirl:
	.string "That researcher has been awfully\n"
	.string "excited lately.\p"
	.string "He says he's finally discovered\n"
	.string "something extraordinary!\p"
	.string "You should go speak with him.$"
