GoldenrodCity_RadioTower_4F_hns_MapScripts::
	.byte 0

PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_Text:
	.string "We test the signal at dawn, while\n"
	.string "the air is still. The hills out\l"
	.string "west bend everything.$"
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_TextCordon:
	.string "The signal isn't weak, it's too\n"
	.string "strong! Something on the mast is\l"
	.string "pouring power straight into it.$"
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_0_TextAfter:
	.string "Signal's clean from here to the\n"
	.string "coast. Cleaner than before,\l"
	.string "honestly.$"

PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_Text:
	.string "A voice from KANTO came through\n"
	.string "last night, clear as this room.$"
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_TextCordon:
	.string "For a second the static turned into\n"
	.string "voices, every station at once.\l"
	.string "Then a scream. A bird's scream.$"
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_2_TextAfter:
	.string "We picked up a KANTO station last\n"
	.string "night. They were talking about us!$"

PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_Text:
	.string "I save the old broadcasts. One day\n"
	.string "they'll sound like history.$"
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_TextCordon:
	.string "I'm recording the static. Someone\n"
	.string "should remember what today sounded\l"
	.string "like.$"
PoxGoldenrod_GoldenrodCity_RadioTower_4F_hns_3_TextAfter:
	.string "I labeled today's tape “ZAPDOS.”\n"
	.string "The director made me add\l"
	.string "“probably.”$"


@ While ZAPDOS holds the tower (or afterwards, for a save that never came up)
@ the stair guards let the player by and stand aside for good.
PoxGoldenrod_RadioTower_4F_StudioGuard::
	lock
	faceplayer
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_RadioTower_4F_StudioGuardOpen
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_RadioTower_4F_GuardsAfter
	msgbox PoxGoldenrod_RadioTower_4F_StudioGuard_Text, MSGBOX_DEFAULT
	release
	end
PoxGoldenrod_RadioTower_4F_StudioGuardOpen::
	msgbox PoxGoldenrod_RadioTower_4F_StudioGuard_TextOpen, MSGBOX_DEFAULT
	goto PoxGoldenrod_RadioTower_4F_OpenStairs

PoxGoldenrod_RadioTower_4F_AerialGuard::
	lock
	faceplayer
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_RadioTower_4F_AerialGuardOpen
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_RadioTower_4F_AerialGuardAfter
	msgbox PoxGoldenrod_RadioTower_4F_AerialGuard_Text, MSGBOX_DEFAULT
	release
	end
PoxGoldenrod_RadioTower_4F_AerialGuardOpen::
	msgbox PoxGoldenrod_RadioTower_4F_AerialGuard_TextOpen, MSGBOX_DEFAULT
	goto PoxGoldenrod_RadioTower_4F_OpenStairs

PoxGoldenrod_RadioTower_4F_AerialGuardAfter::
	msgbox PoxGoldenrod_RadioTower_4F_AerialGuard_TextAfter, MSGBOX_DEFAULT
	goto PoxGoldenrod_RadioTower_4F_OpenStairs
PoxGoldenrod_RadioTower_4F_GuardsAfter::
	msgbox PoxGoldenrod_RadioTower_4F_Guards_TextAfter, MSGBOX_DEFAULT
PoxGoldenrod_RadioTower_4F_OpenStairs::
	closemessage
	setflag FLAG_POX_RADIO_TOP_OPEN
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_POX_RADIO_STUDIO_GUARD
	removeobject LOCALID_POX_RADIO_AERIAL_GUARD
	fadescreen FADE_FROM_BLACK
	release
	end

PoxGoldenrod_RadioTower_4F_StudioGuard_Text:
	.string "The top floor is closed today.\n"
	.string "Staff only past this point.$"
PoxGoldenrod_RadioTower_4F_AerialGuard_Text:
	.string "The aerial stairs are off limits.\n"
	.string "The crew is working overhead.$"
PoxGoldenrod_RadioTower_4F_StudioGuard_TextOpen:
	.string "The police let you in? …Oh, you\n"
	.string "came on the train. Of course.\p"
	.string "The director's upstairs begging for\n"
	.string "anyone who can handle a POKéMON.\l"
	.string "We'll open both staircases.$"
PoxGoldenrod_RadioTower_4F_AerialGuard_TextOpen:
	.string "It's in the east studio, under the\n"
	.string "mast. The director's been asking\l"
	.string "for a trainer all afternoon.\p"
	.string "We'll clear the stairs. Go on up.$"
PoxGoldenrod_RadioTower_4F_Guards_TextAfter:
	.string "The director says you're welcome\n"
	.string "upstairs any time. We'll stand\l"
	.string "aside.$"
PoxGoldenrod_RadioTower_4F_AerialGuard_TextAfter:
	.string "The crew's done overhead. The\n"
	.string "stairs are yours if you want the\l"
	.string "view.$"
