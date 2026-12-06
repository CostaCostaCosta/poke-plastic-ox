Route34_hns_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, PoxRegion_Arrival_Route34_hns
	.byte 0

Route34_EventScript_Npc1::
	lock
	faceplayer
	msgbox Route34_EventScript_Npc1_Text, MSGBOX_NPC
	release
	end

Route34_EventScript_Npc2::
	lock
	faceplayer
	msgbox Route34_EventScript_Npc2_Text, MSGBOX_NPC
	release
	end

Route34_EventScript_Npc3::
	lock
	faceplayer
	msgbox Route34_EventScript_Npc3_Text, MSGBOX_NPC
	release
	end

Route34_EventScript_Npc4::
	lock
	faceplayer
	msgbox Route34_EventScript_Npc4_Text, MSGBOX_NPC
	release
	end

Route34_EventScript_Npc7::
	lock
	faceplayer
	msgbox Route34_EventScript_Npc7_Text, MSGBOX_NPC
	release
	end

Route34_EventScript_Npc10::
	lock
	faceplayer
	msgbox Route34_EventScript_Npc10_Text, MSGBOX_NPC
	release
	end

Route34_EventScript_Npc11::
	lock
	faceplayer
	msgbox Route34_EventScript_Npc11_Text, MSGBOX_NPC
	release
	end

@ The day-care house at (33,31) is the Route 117 interior, re-homed here.
@ The keeper only swaps his idle line; every other state uses the engine's
@ shared day-care script (data/scripts/day_care.inc).
@ Called from the generated arrival callback (region_v7.py). Same logic as
@ Route117_OnTransition: FLAG_TEMP_1/2 hide the yard objects unless filled.
Route34_EventScript_ShowDaycareMons::
	setflag FLAG_TEMP_1
	setflag FLAG_TEMP_2
	getdaycaregfx VAR_OBJ_GFX_ID_0, VAR_OBJ_GFX_ID_1, VAR_TEMP_0, VAR_TEMP_1
	switch VAR_RESULT
	case 2, Route34_EventScript_ShowDaycareMon1
	case 1, Route34_EventScript_ShowDaycareMon0
	return

Route34_EventScript_ShowDaycareMon1:
	special SetDaycareCompatibilityString
	call_if_eq VAR_RESULT, PARENTS_INCOMPATIBLE, Route34_EventScript_DaycareMonIncompatible
	call_if_eq VAR_RESULT, PARENTS_MED_COMPATIBILITY, Route34_EventScript_DaycareMonMedCompatibility
	call_if_eq VAR_RESULT, PARENTS_MAX_COMPATIBILITY, Route34_EventScript_DaycareMonMaxCompatibility
	clearflag FLAG_TEMP_2
Route34_EventScript_ShowDaycareMon0:
	clearflag FLAG_TEMP_1
	return

Route34_EventScript_DaycareMonIncompatible:
	setobjectmovementtype LOCALID_ROUTE34_DAYCARE_MON_0, MOVEMENT_TYPE_FACE_DOWN_UP_AND_LEFT
	setobjectmovementtype LOCALID_ROUTE34_DAYCARE_MON_1, MOVEMENT_TYPE_FACE_DOWN_UP_AND_RIGHT
	return

Route34_EventScript_DaycareMonMedCompatibility:
	setobjectmovementtype LOCALID_ROUTE34_DAYCARE_MON_0, MOVEMENT_TYPE_FACE_DOWN_AND_RIGHT
	setobjectmovementtype LOCALID_ROUTE34_DAYCARE_MON_1, MOVEMENT_TYPE_FACE_DOWN_AND_LEFT
	return

Route34_EventScript_DaycareMonMaxCompatibility:
	setobjectmovementtype LOCALID_ROUTE34_DAYCARE_MON_0, MOVEMENT_TYPE_WALK_IN_PLACE_RIGHT
	setobjectmovementtype LOCALID_ROUTE34_DAYCARE_MON_1, MOVEMENT_TYPE_WALK_IN_PLACE_LEFT
	return

Route34_EventScript_DaycareMan::
	lock
	faceplayer
	specialvar VAR_RESULT, GetDaycareState
	goto_if_ne VAR_RESULT, DAYCARE_NO_MONS, Route117_EventScript_DaycareMan
	msgbox Route34_Text_DaycareManIdle, MSGBOX_DEFAULT
	release
	end

@ The sisters among the golden trees south of the river: talking to either
@ starts one double battle against both (three Pokemon each).
Route34_EventScript_TwinsA::
	lock
	faceplayer
	goto_if_defeated TRAINER_PLASTIC_OX_ROUTE34_MAI, Route34_EventScript_TwinsA_After
	msgbox Route34_Text_MaiIntro, MSGBOX_DEFAULT
	goto Route34_EventScript_TwinsBattle

Route34_EventScript_TwinsB::
	lock
	faceplayer
	goto_if_defeated TRAINER_PLASTIC_OX_ROUTE34_SAYA, Route34_EventScript_TwinsB_After
	msgbox Route34_Text_SayaIntro, MSGBOX_DEFAULT
	goto Route34_EventScript_TwinsBattle

Route34_EventScript_TwinsBattle::
	closemessage
	trainerbattle_two_trainers TRAINER_PLASTIC_OX_ROUTE34_MAI, Route34_Text_MaiDefeat, TRAINER_PLASTIC_OX_ROUTE34_SAYA, Route34_Text_SayaDefeat
	release
	end

Route34_EventScript_TwinsA_After::
	msgbox Route34_Text_MaiAfter, MSGBOX_DEFAULT
	release
	end

Route34_EventScript_TwinsB_After::
	msgbox Route34_Text_SayaAfter, MSGBOX_DEFAULT
	release
	end

Route34_EventScript_Sign1::
	msgbox Route34_EventScript_Sign1_Text, MSGBOX_SIGN
	end

Route34_EventScript_Sign2::
	msgbox Route34_EventScript_Sign2_Text, MSGBOX_SIGN
	end

Route34_EventScript_Sign3::
	msgbox Route34_EventScript_Sign3_Text, MSGBOX_SIGN
	end

Route34_EventScript_Sign4::
	msgbox Route34_EventScript_Sign4_Text, MSGBOX_SIGN
	end

Route34_EventScript_Npc1_Text:
	.string "Down south the grass turns tropical.\nSame planet, apparently.$"

Route34_EventScript_Npc2_Text:
	.string "I train here because the wild POKEMON\nargue about which region they're in.$"

Route34_EventScript_Npc3_Text:
	.string "Race you to HOENN! It's that way.\nOr that way. It's always that way.$"

Route34_EventScript_Npc4_Text:
	.string "My RATTATA knows a shortcut through\nthe woods that skips three towns.$"

Route34_EventScript_Npc7_Text:
	.string "Keep east for GOLDENROD... or was it\nRUSTBORO? The signs gave up.$"

Route34_EventScript_Npc10_Text:
	.string "I patrol from the DAY CARE to\nthe GOLDENROD gate. Mostly I\phand back dropped POKé BALLS.$"

Route34_EventScript_Npc11_Text:
	.string "I nap here. The border runs right\nthrough my blanket.$"

Route34_Text_DaycareManIdle:
	.string "Half the road leaves a POKéMON\n"
	.string "with us on the way to the falls.\p"
	.string "My wife does the paperwork inside.\n"
	.string "I just watch the yard and count heads.\p"
	.string "Leave us two that get along, and\n"
	.string "you'll have an EGG in a hundred steps.$"

Route34_EventScript_Sign1_Text:
	.string "ROUTE 34\nNorth: ILEX FOREST. South: anywhere.$"

Route34_EventScript_Sign2_Text:
	.string "ROUTE 34\nDAY-CARE: now serving both regions.$"

Route34_EventScript_Sign3_Text:
	.string "ROUTE 34\nGOLDENROD CITY straight ahead.$"

Route34_EventScript_Sign4_Text:
	.string "ROUTE 34\nWatch for trainers crossing regions.$"

Route34_Text_MaiIntro:
	.string "MAI: Somebody actually swam over!\n"
	.string "SAYA: Then they swam over to battle.\p"
	.string "MAI: Two of us, so you face both.$"

Route34_Text_SayaIntro:
	.string "SAYA: A visitor in the grove?\n"
	.string "MAI: Don't let them leave yet!\p"
	.string "SAYA: We battle as a pair. Ready?$"

Route34_Text_MaiDefeat:
	.string "MAI: My garden team, wilted\n"
	.string "in one afternoon...$"

Route34_Text_SayaDefeat:
	.string "SAYA: My bugs never lose in\n"
	.string "the shade. It isn't even sunny!$"

Route34_Text_MaiAfter:
	.string "MAI: The gold trees drop a POKéMON\n"
	.string "with a big horn if you HEADBUTT them.\p"
	.string "SAYA wants one. I want a nap.$"

Route34_Text_SayaAfter:
	.string "SAYA: Every one of these golden trees\n"
	.string "has a horned bug living in it.\p"
	.string "Knock first. It's only polite.$"
