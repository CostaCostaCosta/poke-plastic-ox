GoldenrodCity_UndergroundSwitches_hns_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, PoxGoldenrod_Switches_OnLoad
	.byte 0

@ The donor's shutter puzzle, kept in its original 3 -> 2 -> 1 order. The
@ correct order opens shutters 2, 3 and 5, which is the only way down to the
@ tournament hall in the south-east corridor. The converted layout has every
@ shutter baked open, so each load closes them again until the puzzle is
@ solved; after that FLAG_POX_GOLDENROD_SWITCHES_DONE keeps the solved route.
@ Switch progress uses temp flags, which every map load clears.
PoxGoldenrod_Switches_OnLoad::
	goto_if_set FLAG_POX_GOLDENROD_SWITCHES_DONE, PoxGoldenrod_Switches_Solved
	call PoxGoldenrod_Switches_CloseWall1
	call PoxGoldenrod_Switches_CloseWall2
	call PoxGoldenrod_Switches_CloseWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_CloseWall5
	call PoxGoldenrod_Switches_CloseWall6
	end
PoxGoldenrod_Switches_Solved::
	call PoxGoldenrod_Switches_CloseWall1
	call PoxGoldenrod_Switches_OpenWall2
	call PoxGoldenrod_Switches_OpenWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_OpenWall5
	call PoxGoldenrod_Switches_CloseWall6
	end

PoxGoldenrod_Switches_Locked::
	msgbox PoxGoldenrod_Switches_Text_Locked, MSGBOX_DEFAULT
	releaseall
	end

PoxGoldenrod_Switches_Panel1::
	lockall
	goto_if_set FLAG_POX_GOLDENROD_SWITCHES_DONE, PoxGoldenrod_Switches_Locked
	goto_if_set FLAG_TEMP_11, PoxGoldenrod_Switches_Panel1Off
	setflag FLAG_TEMP_11
	goto_if_set FLAG_TEMP_14, PoxGoldenrod_Switches_Panel1Correct
	call PoxGoldenrod_Switches_OpenWall1
	call PoxGoldenrod_Switches_OpenWall2
	call PoxGoldenrod_Switches_OpenWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_CloseWall5
	call PoxGoldenrod_Switches_CloseWall6
	goto PoxGoldenrod_Switches_Panel1Sound
PoxGoldenrod_Switches_Panel1Sound::
	playse SE_BANG
	msgbox PoxGoldenrod_Switches_Text_On1, MSGBOX_DEFAULT
	closemessage
	special DrawWholeMapView
	waitse
	releaseall
	end
PoxGoldenrod_Switches_Panel1Correct::
	setflag FLAG_POX_GOLDENROD_SWITCHES_DONE
	playse SE_CLICK
	msgbox PoxGoldenrod_Switches_Text_On1, MSGBOX_DEFAULT
	closemessage
	call PoxGoldenrod_Switches_CloseWall1
	call PoxGoldenrod_Switches_OpenWall2
	call PoxGoldenrod_Switches_OpenWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_OpenWall5
	call PoxGoldenrod_Switches_CloseWall6
	special DrawWholeMapView
	waitse
	releaseall
	end

PoxGoldenrod_Switches_Panel1Off::
	clearflag FLAG_TEMP_11
	playse SE_BANG
	msgbox PoxGoldenrod_Switches_Text_Off1, MSGBOX_DEFAULT
	closemessage
	call PoxGoldenrod_Switches_CloseWall1
	call PoxGoldenrod_Switches_CloseWall2
	call PoxGoldenrod_Switches_CloseWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_CloseWall5
	call PoxGoldenrod_Switches_CloseWall6
	special DrawWholeMapView
	waitse
	releaseall
	end


PoxGoldenrod_Switches_Panel2::
	lockall
	goto_if_set FLAG_POX_GOLDENROD_SWITCHES_DONE, PoxGoldenrod_Switches_Locked
	goto_if_set FLAG_TEMP_12, PoxGoldenrod_Switches_Panel2Off
	setflag FLAG_TEMP_12
	goto_if_set FLAG_TEMP_11, PoxGoldenrod_Switches_Panel2Wrong
	goto_if_set FLAG_TEMP_13, PoxGoldenrod_Switches_Panel2Correct
	playse SE_BANG
	msgbox PoxGoldenrod_Switches_Text_On2, MSGBOX_DEFAULT
	closemessage
	call PoxGoldenrod_Switches_OpenWall1
	call PoxGoldenrod_Switches_OpenWall2
	call PoxGoldenrod_Switches_OpenWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_CloseWall5
	call PoxGoldenrod_Switches_CloseWall6
	special DrawWholeMapView
	waitse
	releaseall
	end

PoxGoldenrod_Switches_Panel2Wrong::
	clearflag FLAG_TEMP_14
	playse SE_BANG
	msgbox PoxGoldenrod_Switches_Text_On2, MSGBOX_DEFAULT
	closemessage
	call PoxGoldenrod_Switches_OpenWall1
	call PoxGoldenrod_Switches_OpenWall2
	call PoxGoldenrod_Switches_OpenWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_CloseWall5
	call PoxGoldenrod_Switches_CloseWall6
	special DrawWholeMapView
	waitse
	releaseall
	end

PoxGoldenrod_Switches_Panel2Correct::
	setflag FLAG_TEMP_14
	playse SE_CLICK
	msgbox PoxGoldenrod_Switches_Text_On2, MSGBOX_DEFAULT
	closemessage
	call PoxGoldenrod_Switches_CloseWall1
	call PoxGoldenrod_Switches_OpenWall2
	call PoxGoldenrod_Switches_OpenWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_CloseWall5
	call PoxGoldenrod_Switches_CloseWall6
	special DrawWholeMapView
	waitse
	releaseall
	end

PoxGoldenrod_Switches_Panel2Off::
	clearflag FLAG_TEMP_12
	clearflag FLAG_TEMP_14
	playse SE_BANG
	msgbox PoxGoldenrod_Switches_Text_Off2, MSGBOX_DEFAULT
	closemessage
	call PoxGoldenrod_Switches_CloseWall1
	call PoxGoldenrod_Switches_CloseWall2
	call PoxGoldenrod_Switches_CloseWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_CloseWall5
	call PoxGoldenrod_Switches_CloseWall6
	special DrawWholeMapView
	waitse
	releaseall
	end


PoxGoldenrod_Switches_Panel3::
	lockall
	goto_if_set FLAG_POX_GOLDENROD_SWITCHES_DONE, PoxGoldenrod_Switches_Locked
	goto_if_set FLAG_TEMP_13, PoxGoldenrod_Switches_Panel3Off
	setflag FLAG_TEMP_13
	clearflag FLAG_TEMP_14
	playse SE_CLICK
	msgbox PoxGoldenrod_Switches_Text_On3, MSGBOX_DEFAULT
	closemessage
	call PoxGoldenrod_Switches_OpenWall1
	call PoxGoldenrod_Switches_CloseWall2
	call PoxGoldenrod_Switches_CloseWall3
	call PoxGoldenrod_Switches_OpenWall4
	call PoxGoldenrod_Switches_CloseWall5
	call PoxGoldenrod_Switches_CloseWall6
	special DrawWholeMapView
	waitse
	releaseall
	end

PoxGoldenrod_Switches_Panel3Off::
	clearflag FLAG_TEMP_13
	clearflag FLAG_TEMP_14
	playse SE_BANG
	msgbox PoxGoldenrod_Switches_Text_Off3, MSGBOX_DEFAULT
	closemessage
	call PoxGoldenrod_Switches_CloseWall1
	call PoxGoldenrod_Switches_CloseWall2
	call PoxGoldenrod_Switches_CloseWall3
	call PoxGoldenrod_Switches_CloseWall4
	call PoxGoldenrod_Switches_CloseWall5
	call PoxGoldenrod_Switches_CloseWall6
	special DrawWholeMapView
	waitse
	releaseall
	end


@ Wall panels: a way back to the stairs that also resets the switches.
PoxGoldenrod_Switches_Reset::
	lockall
	msgbox PoxGoldenrod_Switches_Text_Reset, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, PoxGoldenrod_Switches_ResetWarp
	closemessage
	releaseall
	end
PoxGoldenrod_Switches_ResetWarp::
	closemessage
	warp MAP_GOLDENROD_CITY_UNDERGROUND_SWITCHES_HNS, 25, 5
	waitstate
	releaseall
	end

PoxGoldenrod_Switches_CloseWall1::
	setmetatile 5, 7, 0x399, TRUE
	setmetatile 6, 7, 0x39A, TRUE
	setmetatile 7, 7, 0x39B, TRUE
	setmetatile 5, 8, 0x3A1, TRUE
	setmetatile 6, 8, 0x3A2, TRUE
	setmetatile 7, 8, 0x3A3, TRUE
	return

PoxGoldenrod_Switches_OpenWall1::
	setmetatile 5, 7, 0x378, FALSE
	setmetatile 6, 7, 0x379, FALSE
	setmetatile 7, 7, 0x37A, FALSE
	setmetatile 5, 8, 0x380, FALSE
	setmetatile 6, 8, 0x381, FALSE
	setmetatile 7, 8, 0x382, FALSE
	return

PoxGoldenrod_Switches_CloseWall2::
	setmetatile 14, 7, 0x399, TRUE
	setmetatile 15, 7, 0x39A, TRUE
	setmetatile 16, 7, 0x39B, TRUE
	setmetatile 14, 8, 0x3A1, TRUE
	setmetatile 15, 8, 0x3A2, TRUE
	setmetatile 16, 8, 0x3A3, TRUE
	return

PoxGoldenrod_Switches_OpenWall2::
	setmetatile 14, 7, 0x378, FALSE
	setmetatile 15, 7, 0x379, FALSE
	setmetatile 16, 7, 0x37A, FALSE
	setmetatile 14, 8, 0x380, FALSE
	setmetatile 15, 8, 0x381, FALSE
	setmetatile 16, 8, 0x382, FALSE
	return

PoxGoldenrod_Switches_CloseWall3::
	setmetatile 23, 7, 0x399, TRUE
	setmetatile 24, 7, 0x39A, TRUE
	setmetatile 25, 7, 0x39B, TRUE
	setmetatile 23, 8, 0x3A1, TRUE
	setmetatile 24, 8, 0x3A2, TRUE
	setmetatile 25, 8, 0x3A3, TRUE
	return

PoxGoldenrod_Switches_OpenWall3::
	setmetatile 23, 7, 0x378, FALSE
	setmetatile 24, 7, 0x379, FALSE
	setmetatile 25, 7, 0x37A, FALSE
	setmetatile 23, 8, 0x380, FALSE
	setmetatile 24, 8, 0x381, FALSE
	setmetatile 25, 8, 0x382, FALSE
	return

PoxGoldenrod_Switches_CloseWall4::
	setmetatile 5, 11, 0x399, TRUE
	setmetatile 6, 11, 0x39A, TRUE
	setmetatile 7, 11, 0x39B, TRUE
	setmetatile 5, 12, 0x3A1, TRUE
	setmetatile 6, 12, 0x3A2, TRUE
	setmetatile 7, 12, 0x3A3, TRUE
	return

PoxGoldenrod_Switches_OpenWall4::
	setmetatile 5, 11, 0x378, FALSE
	setmetatile 6, 11, 0x379, FALSE
	setmetatile 7, 11, 0x37A, FALSE
	setmetatile 5, 12, 0x380, FALSE
	setmetatile 6, 12, 0x381, FALSE
	setmetatile 7, 12, 0x382, FALSE
	return

PoxGoldenrod_Switches_CloseWall5::
	setmetatile 14, 11, 0x399, TRUE
	setmetatile 15, 11, 0x39A, TRUE
	setmetatile 16, 11, 0x39B, TRUE
	setmetatile 14, 12, 0x3A1, TRUE
	setmetatile 15, 12, 0x3A2, TRUE
	setmetatile 16, 12, 0x3A3, TRUE
	return

PoxGoldenrod_Switches_OpenWall5::
	setmetatile 14, 11, 0x378, FALSE
	setmetatile 15, 11, 0x379, FALSE
	setmetatile 16, 11, 0x37A, FALSE
	setmetatile 14, 12, 0x380, FALSE
	setmetatile 15, 12, 0x381, FALSE
	setmetatile 16, 12, 0x382, FALSE
	return

PoxGoldenrod_Switches_CloseWall6::
	setmetatile 23, 11, 0x399, TRUE
	setmetatile 24, 11, 0x39A, TRUE
	setmetatile 25, 11, 0x39B, TRUE
	setmetatile 23, 12, 0x3A1, TRUE
	setmetatile 24, 12, 0x3A2, TRUE
	setmetatile 25, 12, 0x3A3, TRUE
	return

PoxGoldenrod_Switches_OpenWall6::
	setmetatile 23, 11, 0x378, FALSE
	setmetatile 24, 11, 0x379, FALSE
	setmetatile 25, 11, 0x37A, FALSE
	setmetatile 23, 12, 0x380, FALSE
	setmetatile 24, 12, 0x381, FALSE
	setmetatile 25, 12, 0x382, FALSE
	return

PoxGoldenrod_GoldenrodCity_UndergroundSwitches_hns_3::
	msgbox PoxGoldenrod_GoldenrodCity_UndergroundSwitches_hns_3_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_UndergroundSwitches_hns_3_Text:
	.string "These shutters once moved freight.\nOpen one and another drops shut.\pThe panel on the far end is the\none to throw first, I'm sure of it.$"

PoxGoldenrod_GoldenrodCity_UndergroundSwitches_hns_4::
	msgbox PoxGoldenrod_GoldenrodCity_UndergroundSwitches_hns_4_Text, MSGBOX_NPC
	end
PoxGoldenrod_GoldenrodCity_UndergroundSwitches_hns_4_Text:
	.string "Flip the same switches in another\norder and the shutters fall another\pway. I wrote the order down once.\nThen I lost the paper.$"

PoxGoldenrod_UndergroundSwitches_Usher::
	msgbox PoxGoldenrod_UndergroundSwitches_Usher_Text, MSGBOX_NPC
	end
PoxGoldenrod_UndergroundSwitches_Usher_Text:
	.string "Here for MR. POKéMON's tournament?\nThe hall is past the shutters, down\lin the south-east corridor.\pHe says working the switches is\nthe entry exam. Good luck!$"

PoxGoldenrod_GoldenrodCity_UndergroundSwitches_hns_7::
	finditem ITEM_MAX_REVIVE
	end

PoxGoldenrod_GoldenrodCity_UndergroundSwitches_hns_8::
	finditem ITEM_MAX_POTION
	end

PoxGoldenrod_GoldenrodCity_UndergroundSwitches_hns_9::
	finditem ITEM_SMOKE_BALL
	end

PoxGoldenrod_Switches_Text_On1:
	.string "SWITCH 1 turned on.$"
PoxGoldenrod_Switches_Text_On2:
	.string "SWITCH 2 turned on.$"
PoxGoldenrod_Switches_Text_On3:
	.string "SWITCH 3 turned on.$"
PoxGoldenrod_Switches_Text_Off1:
	.string "SWITCH 1 turned off.$"
PoxGoldenrod_Switches_Text_Off2:
	.string "SWITCH 2 turned off.$"
PoxGoldenrod_Switches_Text_Off3:
	.string "SWITCH 3 turned off.$"
PoxGoldenrod_Switches_Text_Locked:
	.string "The switch is taped down. A note\nreads: “Tournament route!”$"
PoxGoldenrod_Switches_Text_Reset:
	.string "Go back to the stairs and\nreset the switches?$"
