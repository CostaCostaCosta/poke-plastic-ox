@ The Magnet Train line. Installed by plastic_ox/alpha/magnet_train.py.
@ SAFFRON's STATIONMASTER -> NEW MAUVILLE KEY -> RAIKOU's sage -> the generator
@ wakes and ZAPDOS flies to the GOLDENROD RADIO TOWER -> police cordon -> RAIL
@ PASS -> the train runs inside the cordon -> ZAPDOS and its sage on 5F.

@ VAR_RESULT: 0 before the generator runs, 1 while ZAPDOS holds the tower
@ (cordon up), 2 once its sage is beaten or it is caught.
PoxTrain_Phase::
	setvar VAR_RESULT, 0
	goto_if_ne VAR_NEW_MAUVILLE_STATE, 3, PoxTrain_PhaseEnd
	setvar VAR_RESULT, 2
	goto_if_set FLAG_POX_BEAT_ZAPDOS_SAGE, PoxTrain_PhaseEnd
	goto_if_set FLAG_POX_CAUGHT_ZAPDOS, PoxTrain_PhaseEnd
	setvar VAR_RESULT, 1
PoxTrain_PhaseEnd::
	return

PoxTrain_Release::
	release
	end

@ ---- SAFFRON station ----

PoxTrain_Stationmaster::
	lock
	faceplayer
	checkitem ITEM_NEW_MAUVILLE_KEY
	goto_if_eq VAR_RESULT, FALSE, PoxTrain_StationmasterKey
	goto_if_ne VAR_NEW_MAUVILLE_STATE, 3, PoxTrain_StationmasterWaiting
	checkitem ITEM_RAIL_PASS
	goto_if_eq VAR_RESULT, FALSE, PoxTrain_StationmasterPass
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxTrain_StationmasterCordon
	msgbox PoxTrain_Text_StationmasterAfter, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_StationmasterKey::
	msgbox PoxTrain_Text_StationmasterKey, MSGBOX_DEFAULT
	giveitem ITEM_NEW_MAUVILLE_KEY
	goto_if_eq VAR_RESULT, FALSE, PoxTrain_Release
	msgbox PoxTrain_Text_StationmasterDoor, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_StationmasterWaiting::
	msgbox PoxTrain_Text_StationmasterWaiting, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_StationmasterPass::
	msgbox PoxTrain_Text_StationmasterHum, MSGBOX_DEFAULT
	giveitem ITEM_RAIL_PASS
	goto_if_eq VAR_RESULT, FALSE, PoxTrain_Release
	call PoxTrain_Phase
	goto_if_ne VAR_RESULT, 1, PoxTrain_StationmasterPassQuiet
	msgbox PoxTrain_Text_StationmasterNews, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_StationmasterPassQuiet::
	msgbox PoxTrain_Text_StationmasterPassQuiet, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_StationmasterCordon::
	msgbox PoxTrain_Text_StationmasterCordon, MSGBOX_DEFAULT
	goto PoxTrain_Release

@ Each gate attendant stands in the one gap in the counter; the player talks
@ from the tile below and arrives on that same tile at the other end.
PoxTrain_SaffronGate::
	lock
	faceplayer
	checkitem ITEM_RAIL_PASS
	goto_if_eq VAR_RESULT, FALSE, PoxTrain_SaffronGateNoPass
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxTrain_SaffronGateCordon
	msgbox PoxTrain_Text_SaffronGateBoard, MSGBOX_YESNO
	goto PoxTrain_SaffronGateAnswer
PoxTrain_SaffronGateCordon::
	msgbox PoxTrain_Text_SaffronGateCordon, MSGBOX_YESNO
PoxTrain_SaffronGateAnswer::
	goto_if_eq VAR_RESULT, NO, PoxTrain_SaffronGateDecline
	msgbox PoxTrain_Text_SaffronGateDepart, MSGBOX_DEFAULT
	call PoxTrain_Depart
	warp MAP_GOLDENROD_CITY_TRAIN_STATION_HNS, 16, 21
	waitstate
	end
PoxTrain_SaffronGateNoPass::
	goto_if_eq VAR_NEW_MAUVILLE_STATE, 3, PoxTrain_SaffronGateNeedPass
	msgbox PoxTrain_Text_SaffronGateDark, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_SaffronGateNeedPass::
	msgbox PoxTrain_Text_SaffronGateNeedPass, MSGBOX_DEFAULT
	goto PoxTrain_Release

PoxTrain_GoldenrodGate::
	lock
	faceplayer
	checkitem ITEM_RAIL_PASS
	goto_if_eq VAR_RESULT, FALSE, PoxTrain_GoldenrodGateNoPass
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxTrain_GoldenrodGateCordon
	msgbox PoxTrain_Text_GoldenrodGateBoard, MSGBOX_YESNO
	goto PoxTrain_GoldenrodGateAnswer
PoxTrain_GoldenrodGateCordon::
	msgbox PoxTrain_Text_GoldenrodGateCordon, MSGBOX_YESNO
PoxTrain_GoldenrodGateAnswer::
	goto_if_eq VAR_RESULT, NO, PoxTrain_GoldenrodGateDecline
	msgbox PoxTrain_Text_GoldenrodGateDepart, MSGBOX_DEFAULT
	call PoxTrain_Depart
	warp MAP_SAFFRON_CITY_TRAIN_STATION_HNS, 16, 21
	waitstate
	end
PoxTrain_GoldenrodGateNoPass::
	goto_if_eq VAR_NEW_MAUVILLE_STATE, 3, PoxTrain_GoldenrodGateNeedPass
	msgbox PoxTrain_Text_GoldenrodGateDark, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_GoldenrodGateNeedPass::
	msgbox PoxTrain_Text_GoldenrodGateNeedPass, MSGBOX_DEFAULT
	goto PoxTrain_Release

PoxTrain_SaffronGateDecline::
	msgbox PoxTrain_Text_SaffronGateDecline, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_GoldenrodGateDecline::
	msgbox PoxTrain_Text_GoldenrodGateDecline, MSGBOX_DEFAULT
	goto PoxTrain_Release

PoxTrain_Depart::
	closemessage
	playse SE_DOOR
	fadescreen FADE_TO_BLACK
	playse SE_TRUCK_MOVE
	delay 60
	playse SE_TRUCK_STOP
	waitse
	return

PoxTrain_SaffronGrandmother::
	lock
	faceplayer
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxTrain_SaffronGrandmotherCordon
	goto_if_eq VAR_RESULT, 2, PoxTrain_SaffronGrandmotherAfter
	msgbox PoxTrain_Text_SaffronGrandmother, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_SaffronGrandmotherCordon::
	msgbox PoxTrain_Text_SaffronGrandmotherCordon, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_SaffronGrandmotherAfter::
	msgbox PoxTrain_Text_SaffronGrandmotherAfter, MSGBOX_DEFAULT
	goto PoxTrain_Release

PoxTrain_SaffronCommuter::
	lock
	faceplayer
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxTrain_SaffronCommuterCordon
	goto_if_eq VAR_RESULT, 2, PoxTrain_SaffronCommuterAfter
	msgbox PoxTrain_Text_SaffronCommuter, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_SaffronCommuterCordon::
	msgbox PoxTrain_Text_SaffronCommuterCordon, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_SaffronCommuterAfter::
	msgbox PoxTrain_Text_SaffronCommuterAfter, MSGBOX_DEFAULT
	goto PoxTrain_Release

@ ---- NEW MAUVILLE ----

@ Opening the door leaves state 1; inside, the generator has been cold all
@ along (state 2) until the player restarts it (state 3).
PoxTrain_MauvilleOnLoad::
	call_if_eq VAR_NEW_MAUVILLE_STATE, 1, PoxTrain_MauvilleCold
	call_if_ne VAR_NEW_MAUVILLE_STATE, 3, PoxTrain_GeneratorOffTiles
	call_if_eq VAR_NEW_MAUVILLE_STATE, 3, PoxTrain_GeneratorOnTiles
	end
PoxTrain_MauvilleCold::
	setvar VAR_NEW_MAUVILLE_STATE, 2
	return

@ Temp flag 3 hides ZAPDOS once the generator runs (or once it was met on the
@ tower in an older save).
PoxTrain_MauvilleOnTransition::
	call_if_eq VAR_NEW_MAUVILLE_STATE, 3, PoxTrain_HideMauvilleZapdos
	call_if_set FLAG_POX_BEAT_ZAPDOS_SAGE, PoxTrain_HideMauvilleZapdos
	call_if_set FLAG_POX_CAUGHT_ZAPDOS, PoxTrain_HideMauvilleZapdos
	goto NewMauville_Inside_OnTransition
PoxTrain_HideMauvilleZapdos::
	setflag FLAG_TEMP_3
	return

PoxTrain_GeneratorOffTiles::
	setmetatile 32, 2, METATILE_BikeShop_Generator_Off_Tile0, TRUE
	setmetatile 33, 2, METATILE_BikeShop_Generator_Off_Tile1, TRUE
	setmetatile 34, 2, METATILE_BikeShop_Generator_Off_Tile2, TRUE
	setmetatile 35, 2, METATILE_BikeShop_Generator_Off_Tile3, TRUE
	setmetatile 32, 3, METATILE_BikeShop_Generator_Off_Tile4, TRUE
	setmetatile 33, 3, METATILE_BikeShop_Generator_Off_Tile5, TRUE
	setmetatile 34, 3, METATILE_BikeShop_Generator_Off_Tile6, TRUE
	setmetatile 35, 3, METATILE_BikeShop_Generator_Off_Tile7, TRUE
	return

@ The layout's own (running) generator tiles, with the switch pressed down.
PoxTrain_GeneratorOnTiles::
	setmetatile 33, 6, METATILE_BikeShop_Button_Pressed, FALSE
	setmetatile 32, 2, 0x2D8, TRUE
	setmetatile 33, 2, 0x2D9, TRUE
	setmetatile 34, 2, 0x2DA, TRUE
	setmetatile 35, 2, 0x2DB, TRUE
	setmetatile 32, 3, 0x2E0, TRUE
	setmetatile 33, 3, 0x2E1, TRUE
	setmetatile 34, 3, 0x2E2, TRUE
	setmetatile 35, 3, 0x2E3, TRUE
	return

PoxTrain_Generator::
	lockall
	goto_if_eq VAR_NEW_MAUVILLE_STATE, 3, PoxTrain_GeneratorRunning
	msgbox PoxTrain_Text_GeneratorCold, MSGBOX_DEFAULT
	releaseall
	end
PoxTrain_GeneratorRunning::
	msgbox PoxTrain_Text_GeneratorRunning, MSGBOX_DEFAULT
	releaseall
	end

PoxTrain_MauvilleZapdos::
	lock
	playmoncry SPECIES_ZAPDOS, CRY_MODE_NORMAL
	msgbox PoxTrain_Text_MauvilleZapdos, MSGBOX_DEFAULT
	waitmoncry
	release
	end

@ The switch only fires while the generator is cold (state 2). RAIKOU's sage
@ must be beaten first; then the machine wakes and ZAPDOS leaves.
PoxTrain_RedSwitch::
	lockall
	goto_if_unset FLAG_POX_BEAT_RAIKOU_SAGE, PoxTrain_RedSwitchStuck
	msgbox PoxTrain_Text_SwitchClick, MSGBOX_DEFAULT
	closemessage
	setvar VAR_NEW_MAUVILLE_STATE, 3
	call PoxTrain_GeneratorOnTiles
	special DrawWholeMapView
	playse SE_M_THUNDER_WAVE
	setvar VAR_0x8004, 2
	setvar VAR_0x8005, 2
	setvar VAR_0x8006, 16
	setvar VAR_0x8007, 3
	special ShakeCamera
	waitstate
	msgbox PoxTrain_Text_SwitchRoar, MSGBOX_DEFAULT
	closemessage
	call_if_unset FLAG_TEMP_3, PoxTrain_ZapdosLeaves
	goto_if_set FLAG_POX_CAUGHT_RAIKOU, PoxTrain_RedSwitchEnd
	playmoncry SPECIES_RAIKOU, CRY_MODE_NORMAL
	msgbox PoxTrain_Text_RaikouSettles, MSGBOX_DEFAULT
	waitmoncry
PoxTrain_RedSwitchEnd::
	releaseall
	end
PoxTrain_RedSwitchStuck::
	msgbox PoxTrain_Text_SwitchStuck, MSGBOX_DEFAULT
	releaseall
	end

PoxTrain_ZapdosLeaves::
	playmoncry SPECIES_ZAPDOS, CRY_MODE_ENCOUNTER
	applymovement LOCALID_POX_MAUVILLE_ZAPDOS, PoxTrain_ZapdosRears
	waitmovement 0
	waitmoncry
	playse SE_THUNDER
	fadescreenspeed FADE_TO_WHITE, 2
	fadescreenspeed FADE_FROM_WHITE, 2
	applymovement LOCALID_POX_MAUVILLE_ZAPDOS, PoxTrain_ZapdosFlies
	waitmovement 0
	removeobject LOCALID_POX_MAUVILLE_ZAPDOS
	setflag FLAG_TEMP_3
	playse SE_THUNDER2
	msgbox PoxTrain_Text_ZapdosGone, MSGBOX_DEFAULT
	closemessage
	return

PoxTrain_ZapdosRears:
	face_left
	jump_in_place_left
	jump_in_place_left
	step_end

PoxTrain_ZapdosFlies:
	face_up
	walk_faster_up
	walk_faster_up
	walk_faster_up
	walk_faster_up
	walk_faster_up
	walk_faster_up
	walk_faster_up
	step_end

@ ---- GOLDENROD: the cordon ----

@ Temp flag 6 hides the officers when there is no cordon; temp flag 7 keeps
@ the plaza residents indoors while there is one.
PoxTrain_GoldenrodOnTransition::
	call PoxTrain_Phase
	call_if_ne VAR_RESULT, 1, PoxTrain_HideCordon
	call_if_eq VAR_RESULT, 1, PoxTrain_ClearPlaza
	goto PoxRegion_Arrival_GoldenrodCity_hns
PoxTrain_HideCordon::
	setflag FLAG_TEMP_6
	return
PoxTrain_ClearPlaza::
	setflag FLAG_TEMP_7
	return

@ VAR_RESULT after PoxTrain_Side: 1 when the player stands inside the line.
PoxTrain_Side::
	getplayerxy VAR_0x8004, VAR_0x8005
	setvar VAR_RESULT, 0
	goto_if_ge VAR_0x8004, 27, PoxTrain_SideEnd
	setvar VAR_RESULT, 1
PoxTrain_SideEnd::
	return

PoxTrain_Officer1::
	lock
	faceplayer
	call PoxTrain_Side
	goto_if_eq VAR_RESULT, 1, PoxTrain_Officer1In
	msgbox PoxTrain_Text_Officer1, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_Officer1In::
	msgbox PoxTrain_Text_Officer1In, MSGBOX_DEFAULT
	goto PoxTrain_Release

PoxTrain_Officer2::
	lock
	faceplayer
	call PoxTrain_Side
	goto_if_eq VAR_RESULT, 1, PoxTrain_Officer2In
	msgbox PoxTrain_Text_Officer2, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_Officer2In::
	msgbox PoxTrain_Text_Officer2In, MSGBOX_DEFAULT
	goto PoxTrain_Release

PoxTrain_Officer3::
	lock
	faceplayer
	call PoxTrain_Side
	goto_if_eq VAR_RESULT, 1, PoxTrain_Officer3In
	msgbox PoxTrain_Text_Officer3, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_Officer3In::
	msgbox PoxTrain_Text_Officer3In, MSGBOX_DEFAULT
	goto PoxTrain_Release

PoxTrain_Officer4::
	lock
	faceplayer
	call PoxTrain_Side
	goto_if_eq VAR_RESULT, 1, PoxTrain_Officer4In
	msgbox PoxTrain_Text_Officer4, MSGBOX_DEFAULT
	goto PoxTrain_Release
PoxTrain_Officer4In::
	msgbox PoxTrain_Text_Officer4In, MSGBOX_DEFAULT
	goto PoxTrain_Release

@ Street residents: a line for the cordon and one for after, otherwise their
@ usual line. The plaza resident (Npc21) is indoors during the cordon.
PoxTrain_Street8::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxTrain_Street8_Cordon
	goto_if_eq VAR_RESULT, 2, PoxTrain_Street8_After
	goto GoldenrodCity_EventScript_Npc8
PoxTrain_Street8_Cordon:
	msgbox PoxTrain_Text_Street8Cordon, MSGBOX_NPC
	end
PoxTrain_Street8_After:
	msgbox PoxTrain_Text_Street8After, MSGBOX_NPC
	end

PoxTrain_Street7::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxTrain_Street7_Cordon
	goto_if_eq VAR_RESULT, 2, PoxTrain_Street7_After
	goto GoldenrodCity_EventScript_Npc7
PoxTrain_Street7_Cordon:
	msgbox PoxTrain_Text_Street7Cordon, MSGBOX_NPC
	end
PoxTrain_Street7_After:
	msgbox PoxTrain_Text_Street7After, MSGBOX_NPC
	end

PoxTrain_Street19::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxTrain_Street19_Cordon
	goto_if_eq VAR_RESULT, 2, PoxTrain_Street19_After
	goto GoldenrodCity_EventScript_Npc19
PoxTrain_Street19_Cordon:
	msgbox PoxTrain_Text_Street19Cordon, MSGBOX_NPC
	end
PoxTrain_Street19_After:
	msgbox PoxTrain_Text_Street19After, MSGBOX_NPC
	end

PoxTrain_Street4::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 1, PoxTrain_Street4_Cordon
	goto_if_eq VAR_RESULT, 2, PoxTrain_Street4_After
	goto GoldenrodCity_EventScript_Npc4
PoxTrain_Street4_Cordon:
	msgbox PoxTrain_Text_Street4Cordon, MSGBOX_NPC
	end
PoxTrain_Street4_After:
	msgbox PoxTrain_Text_Street4After, MSGBOX_NPC
	end

PoxTrain_Street21::
	call PoxTrain_Phase
	goto_if_eq VAR_RESULT, 2, PoxTrain_Street21_After
	goto GoldenrodCity_EventScript_Npc21
PoxTrain_Street21_After:
	msgbox PoxTrain_Text_Street21After, MSGBOX_NPC
	end

@ ---- Text ----

PoxTrain_Text_StationmasterKey::
	.string "STATIONMASTER: Look at this hall.\n"
	.string "Lamps lit, clocks ticking, and not\l"
	.string "one train all week.\p"
	.string "SAFFRON has power. Every street\n"
	.string "lamp is burning. But the rails are\l"
	.string "dead, and I can't tell you why.\p"
	.string "The MAGNET TRAIN never ran off the\n"
	.string "city mains. It has its own feed,\l"
	.string "from a plant down in HOENN.\p"
	.string "NEW MAUVILLE. They sealed it years\n"
	.string "ago, and the line ran on anyway.\l"
	.string "Until last week.\p"
	.string "You look like you can handle a\n"
	.string "dark basement. Take the old\l"
	.string "maintenance key and go and see.$"

PoxTrain_Text_StationmasterDoor::
	.string "STATIONMASTER: The door is off\n"
	.string "ROUTE 110, under the cycling road.\p"
	.string "If the generator's down, see if\n"
	.string "it'll start again. The rails will\l"
	.string "tell me before you can.$"

PoxTrain_Text_StationmasterWaiting::
	.string "STATIONMASTER: Still dead. I put\n"
	.string "my ear to the rail every morning.\p"
	.string "NEW MAUVILLE, off ROUTE 110. If\n"
	.string "that generator wakes, I'll know.$"

PoxTrain_Text_StationmasterHum::
	.string "STATIONMASTER: Did you feel it?\n"
	.string "The rails started humming, and the\l"
	.string "whole board lit up at once!\p"
	.string "You woke the generator, didn't you?\n"
	.string "Then the first ride is yours. Here,\l"
	.string "a RAIL PASS. Good for life.$"

PoxTrain_Text_StationmasterNews::
	.string "STATIONMASTER: One more thing.\n"
	.string "GOLDENROD telephoned.\p"
	.string "Something came down on their RADIO\n"
	.string "TOWER in a flash of lightning, the\l"
	.string "minute our rails came back.\p"
	.string "The police have closed the streets\n"
	.string "around the tower and the station.\l"
	.string "Nobody gets in on foot.\p"
	.string "But our platform there opens inside\n"
	.string "their line. Show the gate your pass.$"

PoxTrain_Text_StationmasterPassQuiet::
	.string "STATIONMASTER: Show the gate your\n"
	.string "pass, and ride to GOLDENROD any\l"
	.string "hour of the day.$"

PoxTrain_Text_StationmasterCordon::
	.string "STATIONMASTER: GOLDENROD's still\n"
	.string "closed off, they tell me. Our\l"
	.string "platform is the only way past the\l"
	.string "police line.\p"
	.string "Whatever's sitting on that tower,\n"
	.string "be careful with it.$"

PoxTrain_Text_StationmasterAfter::
	.string "STATIONMASTER: Every train on time,\n"
	.string "both ways. I'd forgotten how loud\l"
	.string "this hall gets.\p"
	.string "The whole line owes you one, and\n"
	.string "the line never forgets a debt.$"

PoxTrain_Text_SaffronGateDark::
	.string "ATTENDANT: No service today. The\n"
	.string "line has no power, and the board\l"
	.string "just says “until further notice.”$"

PoxTrain_Text_SaffronGateNeedPass::
	.string "ATTENDANT: Service is back! But I\n"
	.string "need to see a RAIL PASS. The\l"
	.string "STATIONMASTER has them.$"

PoxTrain_Text_SaffronGateBoard::
	.string "ATTENDANT: MAGNET TRAIN for\n"
	.string "GOLDENROD CITY. Will you board?$"

PoxTrain_Text_SaffronGateCordon::
	.string "ATTENDANT: GOLDENROD's under police\n"
	.string "orders, but the platform is still\l"
	.string "ours. Will you board for GOLDENROD?$"

PoxTrain_Text_GoldenrodGateDark::
	.string "ATTENDANT: The trains are suspended\n"
	.string "for now. I polish the platform\l"
	.string "anyway. Habit.$"

PoxTrain_Text_GoldenrodGateNeedPass::
	.string "ATTENDANT: The line's live again!\n"
	.string "I'll need a RAIL PASS, though.\l"
	.string "SAFFRON's STATIONMASTER issues them.$"

PoxTrain_Text_GoldenrodGateBoard::
	.string "ATTENDANT: MAGNET TRAIN for\n"
	.string "SAFFRON CITY. Will you board?$"

PoxTrain_Text_GoldenrodGateCordon::
	.string "ATTENDANT: The police won't let a\n"
	.string "soul out on foot. The train's the\l"
	.string "only way. Board for SAFFRON?$"

PoxTrain_Text_SaffronGateDecline::
	.string "ATTENDANT: Whenever you're ready.\n"
	.string "There's one every hour.$"

PoxTrain_Text_GoldenrodGateDecline::
	.string "ATTENDANT: Suit yourself. I'll\n"
	.string "keep the doors warm.$"

PoxTrain_Text_SaffronGateDepart::
	.string "ATTENDANT: Thank you. Please stand\n"
	.string "clear of the doors.$"

PoxTrain_Text_GoldenrodGateDepart::
	.string "ATTENDANT: All aboard for SAFFRON!\n"
	.string "Mind the gap as you step in.$"

PoxTrain_Text_SaffronGrandmother::
	.string "My grandson works in GOLDENROD.\n"
	.string "I come down every morning in case\l"
	.string "the trains are back. Not yet.$"

PoxTrain_Text_SaffronGrandmotherCordon::
	.string "The trains are back, and now\n"
	.string "GOLDENROD is closed! My grandson\l"
	.string "says the RADIO TOWER keeps flashing.$"

PoxTrain_Text_SaffronGrandmotherAfter::
	.string "I rode to GOLDENROD and back twice\n"
	.string "today, just because I could.$"

PoxTrain_Text_SaffronCommuter::
	.string "My office moved to GOLDENROD last\n"
	.string "spring. Then the line went quiet.\l"
	.string "That's a long walk to a desk.$"

PoxTrain_Text_SaffronCommuterCordon::
	.string "First train in a week, and I still\n"
	.string "can't reach my desk. Police tape\l"
	.string "all round the RADIO TOWER.$"

PoxTrain_Text_SaffronCommuterAfter::
	.string "SAFFRON to GOLDENROD before my\n"
	.string "coffee goes cold. Civilization!$"

PoxTrain_Text_GeneratorCold::
	.string "The generator is cold. Dust lies\n"
	.string "thick on its controls.\p"
	.string "Yet the cables running out of it\n"
	.string "are warm, and humming faintly.$"

PoxTrain_Text_GeneratorRunning::
	.string "The generator hums steadily.\n"
	.string "Current is flowing out along the\l"
	.string "old rail feed.$"

PoxTrain_Text_MauvilleZapdos::
	.string "ZAPDOS stares down at you. Sparks\n"
	.string "crawl along its feathers.\p"
	.string "It won't leave the cold machine\n"
	.string "while the wires still need it.$"

PoxTrain_Text_SwitchStuck::
	.string "{PLAYER} stepped on the switch.\p"
	.string "…It's stuck fast. Static crackles\n"
	.string "around your shoes.\p"
	.string "SAGE: Not yet. RAIKOU will not let\n"
	.string "the machine wake until it trusts\l"
	.string "you. Come and speak with me.$"

PoxTrain_Text_SwitchClick::
	.string "{PLAYER} stepped on the switch.\p"
	.string "Click…\p"
	.string "… … … … … … … …\n"
	.string "… … … … … … … …$"

PoxTrain_Text_SwitchRoar::
	.string "The generator shuddered, coughed,\n"
	.string "and roared to life!$"

PoxTrain_Text_ZapdosGone::
	.string "ZAPDOS burst up the old cooling\n"
	.string "shaft and was gone, north toward\l"
	.string "the cities and their towers.$"

PoxTrain_Text_RaikouSettles::
	.string "RAIKOU lay down beside the humming\n"
	.string "machine, as if listening to rain.$"

PoxTrain_Text_Officer1::
	.string "OFFICER: Sorry, the RADIO TOWER\n"
	.string "block is closed. Lightning keeps\l"
	.string "hitting the plaza.$"

PoxTrain_Text_Officer1In::
	.string "OFFICER: You came in on the train?\n"
	.string "Then you're on the wrong side of my\l"
	.string "line. Keep clear of that tower!$"

PoxTrain_Text_Officer2::
	.string "OFFICER: There's something sitting\n"
	.string "on the RADIO TOWER's mast. The staff\l"
	.string "are sheltering inside till it goes.$"

PoxTrain_Text_Officer2In::
	.string "OFFICER: The director phoned down\n"
	.string "asking for a trainer. If that's\l"
	.string "you, the stairs are inside.$"

PoxTrain_Text_Officer3::
	.string "OFFICER: Nobody crosses on foot.\n"
	.string "The train station's inside the line\l"
	.string "too, and the trains are dead.\p"
	.string "Unless SAFFRON's got them running,\n"
	.string "nobody's getting in there.$"

PoxTrain_Text_Officer3In::
	.string "OFFICER: The train's your way out\n"
	.string "when you're done. We can't lift the\l"
	.string "line until that thing's gone.$"

PoxTrain_Text_Officer4::
	.string "OFFICER: Fifteen years I've walked\n"
	.string "this beat. Never once closed the\l"
	.string "plaza for the weather.$"

PoxTrain_Text_Officer4In::
	.string "OFFICER: Every time it shrieks, the\n"
	.string "street lamps flare. Be careful up\l"
	.string "there, kid.$"

PoxTrain_Text_Street8Cordon::
	.string "I saw it land! A huge yellow bird,\n"
	.string "right on top of the RADIO TOWER.\l"
	.string "Then the whole sky went white!$"

PoxTrain_Text_Street8After::
	.string "The police went home. I wish the\n"
	.string "big yellow bird had stayed longer.$"

PoxTrain_Text_Street7Cordon::
	.string "The radio's nothing but static. Mom\n"
	.string "says lightning's hit the tower six\l"
	.string "times since lunch.$"

PoxTrain_Text_Street7After::
	.string "The radio's back! The DJ keeps\n"
	.string "playing thunder sound effects.\l"
	.string "He thinks he's funny.$"

PoxTrain_Text_Street19Cordon::
	.string "My salon lights keep flickering.\n"
	.string "Half a perm came out lovely. The\l"
	.string "other half came out electric.$"

PoxTrain_Text_Street19After::
	.string "The lights are steady again.\n"
	.string "Perfect weather for a fresh perm.$"

PoxTrain_Text_Street4Cordon::
	.string "Sixty years in GOLDENROD, and I've\n"
	.string "never seen the police close the\l"
	.string "tower plaza. Not once.$"

PoxTrain_Text_Street4After::
	.string "They opened the plaza again. The\n"
	.string "pigeons got back before we did.$"

PoxTrain_Text_Street21After::
	.string "They let us back into the plaza.\n"
	.string "I found three scorch marks in the\l"
	.string "paving. I'm keeping them.$"
