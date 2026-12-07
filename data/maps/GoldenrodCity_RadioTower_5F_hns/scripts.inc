GoldenrodCity_RadioTower_5F_hns_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, PoxRadioTower_OnTransition
	.byte 0

PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_Text:
	.string "DIRECTOR: I approve every program\n"
	.string "that goes out. The music always\l"
	.string "gets the last word.$"
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_TextCordon:
	.string "DIRECTOR: Our engineer says the\n"
	.string "thing in the east studio is a\l"
	.string "POKéMON. A legendary one!\p"
	.string "There's a sage with it telling me\n"
	.string "to be patient, and a city with no\l"
	.string "radio. Can you help us?$"
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_0_TextAfter:
	.string "DIRECTOR: We're back on the air,\n"
	.string "and the static's gone for good.\p"
	.string "Tonight's broadcast is for you.\n"
	.string "Don't worry, I'll leave your name\l"
	.string "out of it.$"

PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_Text:
	.string "PRODUCER: The roof aerial can take\n"
	.string "a lightning strike. We watch the\l"
	.string "gauges all the same.$"
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_TextCordon:
	.string "PRODUCER: The gauges went past red\n"
	.string "an hour ago. I stopped looking.\p"
	.string "It's ZAPDOS. I've seen pictures.\n"
	.string "It's sitting under our mast like\l"
	.string "it's keeping warm.$"
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_4_TextAfter:
	.string "PRODUCER: The gauges read normal.\n"
	.string "I never thought I'd miss being\l"
	.string "scared of them.$"

PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_Text:
	.string "The city sounds different from up\n"
	.string "here. I can hear the traffic.$"
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_TextCordon:
	.string "From this window you can see the\n"
	.string "police line. Nobody's moving.\l"
	.string "The whole plaza's holding its breath.$"
PoxGoldenrod_GoldenrodCity_RadioTower_5F_hns_5_TextAfter:
	.string "Listen: traffic, a bike bell,\n"
	.string "someone selling berries. GOLDENROD\l"
	.string "sounds like itself again.$"

