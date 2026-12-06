MossdeepCity_House3_MapScripts::
	.byte 0

MossdeepCity_House3_EventScript_OldRodFisherman::
	lock
	faceplayer
	goto_if_set FLAG_RECEIVED_OLD_ROD, MossdeepCity_House3_EventScript_OldRodAlreadyGave
	goto_if_unset FLAG_BADGE06_GET, MossdeepCity_House3_EventScript_OldRodNotReady
	msgbox MossdeepCity_House3_Text_OldRodFisherman, MSGBOX_DEFAULT
	giveitem ITEM_OLD_ROD
	goto_if_eq VAR_RESULT, FALSE, MossdeepCity_House3_EventScript_OldRodBagFull
	setflag FLAG_RECEIVED_OLD_ROD
	msgbox MossdeepCity_House3_Text_ReceivedOldRod, MSGBOX_DEFAULT
	release
	end

MossdeepCity_House3_EventScript_OldRodAlreadyGave::
	msgbox MossdeepCity_House3_Text_OldRodAfter, MSGBOX_DEFAULT
	release
	end

MossdeepCity_House3_EventScript_OldRodNotReady::
	msgbox MossdeepCity_House3_Text_OldRodNotReady, MSGBOX_DEFAULT
	release
	end

MossdeepCity_House3_EventScript_OldRodBagFull::
	msgbox MossdeepCity_House3_Text_OldRodBagFull, MSGBOX_DEFAULT
	release
	end

MossdeepCity_House3_Text_OldRodFisherman:
	.string "Thirty years I've fished off the\n"
	.string "steps out front, and I've caught\n"
	.string "mostly MAGNEMITE.\p"
	.string "I've hung the line up for good.\n"
	.string "Take this OLD ROD off my hands.$"

MossdeepCity_House3_Text_ReceivedOldRod:
	.string "{PLAYER} received the OLD ROD!$"

MossdeepCity_House3_Text_OldRodBagFull:
	.string "Make room in your KEY ITEMS pocket,\n"
	.string "then come back for the OLD ROD.$"

MossdeepCity_House3_Text_OldRodAfter:
	.string "Try it in the tide pools past the\n"
	.string "SPACE CENTER. Watch your footing.$"

MossdeepCity_House3_Text_OldRodNotReady:
	.string "Hold on there.\p"
	.string "Nobody on this island fishes before\n"
	.string "they've proven something at the GYM.\p"
	.string "TATE & LIZA live above the sign.$"
