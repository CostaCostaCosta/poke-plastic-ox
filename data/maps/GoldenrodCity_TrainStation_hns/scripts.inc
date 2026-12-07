GoldenrodCity_TrainStation_hns_MapScripts::
	.byte 0

PoxGoldenrod_GoldenrodCity_TrainStation_hns_1::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_After
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_After:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_Text:
	.string "My ticket is years old. I keep it\n"
	.string "in my coat, just in case.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_TextCordon:
	.string "A train came in empty and opened\n"
	.string "its doors. Then the police said\l"
	.string "we mayn't step outside.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_1_TextAfter:
	.string "Twenty years I kept this ticket.\n"
	.string "The conductor punched it today\l"
	.string "without a word. Marvelous.$"

PoxGoldenrod_GoldenrodCity_TrainStation_hns_2::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_After
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_After:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_Text:
	.string "Repairs move slowly underground.\n"
	.string "The crews send notes each week.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_TextCordon:
	.string "From the platform you can see the\n"
	.string "RADIO TOWER's mast. It's glowing.\l"
	.string "Masts shouldn't glow.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_2_TextAfter:
	.string "The crews say the old plant in\n"
	.string "HOENN is feeding the line again.\l"
	.string "First time in years.$"

PoxGoldenrod_GoldenrodCity_TrainStation_hns_3::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_After
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_After:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_Text:
	.string "I carried freight here for years.\n"
	.string "Walking home feels too quiet.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_TextCordon:
	.string "The freight car's stuck half\n"
	.string "loaded, and nobody's allowed out\l"
	.string "to unload it.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_3_TextAfter:
	.string "Freight's moving again. My back\n"
	.string "has already started complaining.$"

PoxGoldenrod_GoldenrodCity_TrainStation_hns_4::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_After
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_After:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_Text:
	.string "I used to meet my sister here.\n"
	.string "Now she comes by road.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_TextCordon:
	.string "My sister rode the first train in,\n"
	.string "and now we're both stuck here till\l"
	.string "the police lift the line.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_4_TextAfter:
	.string "My sister rides the noon train\n"
	.string "now. I'm early every day.$"

PoxGoldenrod_GoldenrodCity_TrainStation_hns_5::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_After
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_After:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_Text:
	.string "The station clock still runs.\n"
	.string "I make sure it stays right.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_TextCordon:
	.string "Every time the tower flashes, the\n"
	.string "station clock skips a minute. I've\l"
	.string "reset it nine times.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_5_TextAfter:
	.string "The clock hasn't skipped once\n"
	.string "since the tower went quiet.$"

PoxGoldenrod_GoldenrodCity_TrainStation_hns_7::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_After
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_After:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_Text:
	.string "When service returns, I'll sit by\n"
	.string "the window all day.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_TextCordon:
	.string "The train came back and I can't\n"
	.string "even ride it! The police said\l"
	.string "“stay put,” so I'm putting.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_7_TextAfter:
	.string "I rode to SAFFRON with my face on\n"
	.string "the window. You could see three\l"
	.string "routes go by!$"

PoxGoldenrod_GoldenrodCity_TrainStation_hns_8::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_After
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_After:
	msgbox PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_Text:
	.string "I drew the old rail map. The lines\n"
	.string "still make sense to me.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_TextCordon:
	.string "I sense something huge above the\n"
	.string "city. Not cruel. Just restless.$"
PoxGoldenrod_GoldenrodCity_TrainStation_hns_8_TextAfter:
	.string "I redrew the rail map. Same lines,\n"
	.string "but now they go somewhere again.$"

