BlackthornCity_hns_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, PoxRegion_Arrival_BlackthornCity_hns
	map_script MAP_SCRIPT_ON_FRAME_TABLE, BlackthornCity_OnFrame
	.byte 0

@ PoxRegion_Arrival_BlackthornCity_hns calls PoxEon_BlackthornOnTransition
@ (plastic_ox_eon.inc), which arms the Eon duo scene at the Den door.
BlackthornCity_OnFrame:
	map_script_2 VAR_TEMP_2, 1, PoxEon_BlackthornScene
	.2byte 0

BlackthornCity_EventScript_Npc3::
	lock
	faceplayer
	msgbox BlackthornCity_EventScript_Npc3_Text, MSGBOX_NPC
	release
	end

BlackthornCity_EventScript_Npc4::
	lock
	faceplayer
	msgbox BlackthornCity_EventScript_Npc4_Text, MSGBOX_NPC
	release
	end

BlackthornCity_EventScript_Npc5::
	lock
	faceplayer
	msgbox BlackthornCity_EventScript_Npc5_Text, MSGBOX_NPC
	release
	end

BlackthornCity_EventScript_Npc6::
	lock
	faceplayer
	msgbox BlackthornCity_EventScript_Npc6_Text, MSGBOX_NPC
	release
	end

@ Dragon's Den door (26,12). Before the Hall of Fame the elder stands at
@ (26,13), the only tile in front of the door. Once FLAG_SYS_GAME_CLEAR is set,
@ the town's ON_TRANSITION moves him one tile east, so the door stays open and
@ he stays to talk.
BlackthornCity_EventScript_DenElder::
	lock
	faceplayer
	goto_if_set FLAG_SYS_GAME_CLEAR, BlackthornCity_EventScript_DenElderAside
	msgbox BlackthornCity_EventScript_DenElder_Text, MSGBOX_NPC
	release
	end

BlackthornCity_EventScript_DenElderAside:
	msgbox BlackthornCity_EventScript_DenElderAside_Text, MSGBOX_NPC
	release
	end

BlackthornCity_EventScript_DenElderStepAside::
	setobjectxyperm LOCALID_BLACKTHORN_DEN_ELDER, 27, 13
	setobjectmovementtype LOCALID_BLACKTHORN_DEN_ELDER, MOVEMENT_TYPE_FACE_LEFT
	return

BlackthornCity_EventScript_DenElder_Text:
	.string "This is the DRAGON'S DEN, and I\nhave kept its door for forty years.\pThe POKéMON inside are far too\npowerful. I've turned GYM LEADERS\laround on this step.\pThe only name that opens it is one\nwritten in the HALL OF FAME.$"

BlackthornCity_EventScript_DenElderAside_Text:
	.string "Forty years in that doorway, and\na name in the HALL OF FAME moves\lme one step to the side.\pMy knees have been hoping for\nsomeone like you for years.\pGo on, then. The water inside runs\ncold and deeper than it looks.\pSomething down there has been\nloud lately. I don't ask it why.\pI only sweep the step.$"

BlackthornCity_EventScript_Npc3_Text:
	.string "The feed order comes up from\nROUTE 45 on Tuesdays.\pMiss the truck and the whole town\neats rice until the next one.$"

BlackthornCity_EventScript_Npc4_Text:
	.string "That cave mouth is the long way\ndown into METEOR FALLS.\pThe cold comes up it after dark.\nI'd be through before then.$"

BlackthornCity_EventScript_Npc5_Text:
	.string "I cycle the switchbacks up from\nROUTE 45 every morning. My legs\phave stopped speaking to me.$"

BlackthornCity_EventScript_Npc6_Text:
	.string "I meditate under the falls\nbehind town. The cold water\psharpens the mind.$"
