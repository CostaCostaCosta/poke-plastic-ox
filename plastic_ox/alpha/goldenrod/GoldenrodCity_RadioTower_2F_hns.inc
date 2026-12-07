GoldenrodCity_RadioTower_2F_hns_MapScripts::
	.byte 0

PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_Text:
	.string "I write the station jingles. They\n"
	.string "follow me home and hum along in\l"
	.string "the shower.$"
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_TextCordon:
	.string "Every speaker in the building is\n"
	.string "humming the same note. It isn't\l"
	.string "one of my jingles.$"
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_0_TextAfter:
	.string "I wrote a jingle about a bird that\n"
	.string "sat on a radio tower. The director\l"
	.string "said absolutely not.$"

PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_Text:
	.string "I answer the quiz phones. One man\n"
	.string "calls every day with the same wrong\l"
	.string "answer. I'd miss him if he stopped.$"
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_TextCordon:
	.string "The quiz phones ring and ring, and\n"
	.string "when I pick up there's only\l"
	.string "crackling. Nobody on the line.$"
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_2_TextAfter:
	.string "My wrong-answer man called again!\n"
	.string "He said he'd missed us. Wrong again;\l"
	.string "we never went anywhere.$"

PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_Text:
	.string "I read listener letters on air.\n"
	.string "Today's is from a SLOWPOKE owner.\l"
	.string "It took him a year to write.$"
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_TextCordon:
	.string "Letters keep coming: “Is the tower\n"
	.string "haunted?” I'd answer on air, if we\l"
	.string "had any air.$"
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_7_TextAfter:
	.string "A letter from SAFFRON says their\n"
	.string "trains came back the same night we\l"
	.string "did. Funny timing, that.$"

PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_Text:
	.string "A loose cable can ruin a whole\n"
	.string "show. I check every plug before\l"
	.string "lunch, and again after.$"
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_TextCordon:
	.string "Every cable in this room is warm.\n"
	.string "I unplugged the lot, and the meters\l"
	.string "still read full power.$"
PoxGoldenrod_GoldenrodCity_RadioTower_2F_hns_8_TextAfter:
	.string "The meters read normal again. I\n"
	.string "checked every plug twice anyway.$"

