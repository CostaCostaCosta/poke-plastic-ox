GoldenrodCity_RadioTower_3F_hns_MapScripts::
	.byte 0

PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_Text:
	.string "My sound board has forty sliders.\n"
	.string "I'm only allowed to touch four.$"
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_TextCordon:
	.string "All forty sliders on my board moved\n"
	.string "by themselves. I'm not touching any\l"
	.string "of them now.$"
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_0_TextAfter:
	.string "The board's back to normal. I've\n"
	.string "labeled the four sliders I'm\l"
	.string "allowed to touch. In red.$"

PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_Text:
	.string "My sister calls in every Friday,\n"
	.string "and I always play her favorite\l"
	.string "song. Don't tell the director.$"
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_TextCordon:
	.string "I can't get a line out to call my\n"
	.string "sister. She'll think the whole\l"
	.string "tower fell down.$"
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_1_TextAfter:
	.string "I played my sister's song on the\n"
	.string "first broadcast back. She cried.\l"
	.string "So did I, a little.$"

PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_Cordon
	goto_if_eq VAR_RESULT, 2, PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_After
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_Cordon:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_TextCordon, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_After:
	msgbox PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_TextAfter, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_Text:
	.string "The lottery numbers come in sealed\n"
	.string "envelopes. I've never once peeked.$"
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_TextCordon:
	.string "The lottery envelopes are locked\n"
	.string "in the safe. Lightning won't get\l"
	.string "them. Probably.$"
PoxGoldenrod_GoldenrodCity_RadioTower_3F_hns_2_TextAfter:
	.string "We drew tonight's lottery by hand.\n"
	.string "The machine still smells scorched.$"

