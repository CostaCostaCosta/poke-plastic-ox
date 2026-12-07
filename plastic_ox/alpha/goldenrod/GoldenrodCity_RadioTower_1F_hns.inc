GoldenrodCity_RadioTower_1F_hns_MapScripts::
	.byte 0

PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_Text:
	.string "My dad reads the weather report.\n"
	.string "I get to press the button that\l"
	.string "plays the thunder sound.$"
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_TextCordon:
	.string "We're not allowed near the windows.\n"
	.string "The real thunder's louder than my\l"
	.string "button. Way louder.$"
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_0_TextAfter:
	.string "Dad's forecast just says “clear”\n"
	.string "now. I kind of miss the thunder.$"

PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_Text:
	.string "RECEPTION: Song requests go in the\n"
	.string "box. Big letters, please. The DJs\l"
	.string "read them out at nine.$"
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_TextCordon:
	.string "RECEPTION: The phones haven't\n"
	.string "stopped. Everyone wants to know why\l"
	.string "the radio only plays static.$"
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_1_TextAfter:
	.string "RECEPTION: The request box is full.\n"
	.string "Half of them ask for “the thunder\l"
	.string "bird song.” We don't have one.$"

PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_Text:
	.string "The evening news runs at six. We\n"
	.string "read every name twice, so nobody\l"
	.string "hears their own name wrong.$"
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_TextCordon:
	.string "We're off the air. First time in my\n"
	.string "career. The newsroom's just sitting\l"
	.string "in the dark, listening to it hum.$"
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_3_TextAfter:
	.string "Tonight's lead story writes itself.\n"
	.string "I only wish we'd got a photograph.$"

PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_Text:
	.string "Welcome to GOLDENROD RADIO TOWER!\n"
	.string "The studios are upstairs. Please\l"
	.string "mind the cables on every floor.$"
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_TextCordon:
	.string "The tower's closed to visitors. How\n"
	.string "did you even get in? …The train?\l"
	.string "Well. The director's upstairs.$"
PoxGoldenrod_GoldenrodCity_RadioTower_1F_hns_4_TextAfter:
	.string "Tours start again tomorrow. Every\n"
	.string "visitor asks to see the roof. The\l"
	.string "answer is still no.$"

