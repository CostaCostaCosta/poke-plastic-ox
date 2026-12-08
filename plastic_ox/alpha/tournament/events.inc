@ Authored tournament scripts. Installed by plastic_ox/alpha/tournament.py.
PoxTournament_Host::
	lockall
	faceplayer
	call PoxTournament_OwedWaterfallKey

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_PU, PoxTournament_HostPU

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_NU, PoxTournament_HostNU

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_RU, PoxTournament_HostRU

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_1, PoxTournament_Host1

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_2, PoxTournament_Host2

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_3, PoxTournament_Host3

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_4, PoxTournament_Host4

	msgbox PoxTournament_Text_Done, MSGBOX_DEFAULT
	goto PoxTournament_End

@ The UUBL prize used to be the STEEL tablet. A save that won round five
@ before the change gets the WATERFALL KEY from the host instead.
PoxTournament_OwedWaterfallKey::
	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_2, PoxTournament_OwedNothing
	checkitem ITEM_WATERFALL_KEY
	goto_if_eq VAR_RESULT, TRUE, PoxTournament_OwedNothing
	msgbox PoxTournament_Text_OwedWaterfallKey, MSGBOX_DEFAULT
	giveitem ITEM_WATERFALL_KEY
PoxTournament_OwedNothing::
	return

PoxTournament_HostPU::
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_PU, PoxTournament_RewardPU

	goto_if_set FLAG_BADGE01_GET, PoxTournament_ReadyPU
	msgbox PoxTournament_Text_NextPU, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_ReadyPU::
	msgbox PoxTournament_Text_ReadyPU, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_HostNU::
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_NU, PoxTournament_RewardNU

	goto_if_set FLAG_BADGE02_GET, PoxTournament_ReadyNU
	msgbox PoxTournament_Text_NextNU, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_ReadyNU::
	msgbox PoxTournament_Text_ReadyNU, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_HostRU::
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_RU, PoxTournament_RewardRU

	goto_if_set FLAG_BADGE03_GET, PoxTournament_ReadyRU
	msgbox PoxTournament_Text_NextRU, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_ReadyRU::
	msgbox PoxTournament_Text_ReadyRU, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Host1::
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_1, PoxTournament_Reward1

	msgbox PoxTournament_Text_Next1, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Host2::
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_2, PoxTournament_Reward2

	goto_if_set FLAG_BADGE05_GET, PoxTournament_Ready2
	msgbox PoxTournament_Text_Next2, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_Ready2::
	msgbox PoxTournament_Text_Ready2, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Host3::
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_3, PoxTournament_Reward3

	goto_if_set FLAG_BADGE06_GET, PoxTournament_Ready3
	msgbox PoxTournament_Text_Next3, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_Ready3::
	msgbox PoxTournament_Text_Ready3, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Host4::
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_4, PoxTournament_Reward4

	goto PoxTournament_Check4

PoxTournament_RoundPU::
	lockall
	faceplayer
	goto_if_set FLAG_POX_TOURNAMENT_REWARD_PU, PoxTournament_Won
	goto_if_unset FLAG_BADGE01_GET, PoxTournament_WaitPU
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_PU, PoxTournament_RewardPU
	msgbox PoxTournament_Text_AskPU, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PoxTournament_End
	trainerbattle_single TRAINER_PLASTIC_OX_TOURNAMENT_PU, PoxTournament_Text_IntroPU, PoxTournament_Text_DefeatPU, PoxTournament_RewardPU
	goto PoxTournament_RewardPU
PoxTournament_RewardPU::
	giveitem ITEM_LUCKY_EGG
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_End
	setflag FLAG_POX_TOURNAMENT_REWARD_PU
	msgbox PoxTournament_Text_RewardPU, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_WaitPU::
	msgbox PoxTournament_Text_WaitPU, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_RoundNU::
	lockall
	faceplayer
	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_PU, PoxTournament_Order
	goto_if_set FLAG_POX_TOURNAMENT_REWARD_NU, PoxTournament_Won
	goto_if_unset FLAG_BADGE02_GET, PoxTournament_WaitNU
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_NU, PoxTournament_RewardNU
	msgbox PoxTournament_Text_AskNU, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PoxTournament_End
	trainerbattle_single TRAINER_PLASTIC_OX_TOURNAMENT_NU, PoxTournament_Text_IntroNU, PoxTournament_Text_DefeatNU, PoxTournament_RewardNU
	goto PoxTournament_RewardNU
PoxTournament_RewardNU::
	giveitem ITEM_LEFTOVERS
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_End
	setflag FLAG_POX_TOURNAMENT_REWARD_NU
	msgbox PoxTournament_Text_RewardNU, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_WaitNU::
	msgbox PoxTournament_Text_WaitNU, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_RoundRU::
	lockall
	faceplayer
	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_NU, PoxTournament_Order
	goto_if_set FLAG_POX_TOURNAMENT_REWARD_RU, PoxTournament_Won
	goto_if_unset FLAG_BADGE03_GET, PoxTournament_WaitRU
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_RU, PoxTournament_RewardRU
	msgbox PoxTournament_Text_AskRU, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PoxTournament_End
	trainerbattle_single TRAINER_PLASTIC_OX_TOURNAMENT_RU, PoxTournament_Text_IntroRU, PoxTournament_Text_DefeatRU, PoxTournament_RewardRU
	goto PoxTournament_RewardRU
PoxTournament_RewardRU::
	giveitem ITEM_TM26
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_End
	setflag FLAG_POX_TOURNAMENT_REWARD_RU
	msgbox PoxTournament_Text_RewardRU, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_WaitRU::
	msgbox PoxTournament_Text_WaitRU, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Round1::
	lockall
	faceplayer
PoxTournament_Check1::

	goto_if_set FLAG_POX_TOURNAMENT_REWARD_1, PoxTournament_Won
	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_RU, PoxTournament_Order
	goto_if_unset FLAG_BADGE04_GET, PoxTournament_Wait1
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_1, PoxTournament_Reward1
	msgbox PoxTournament_Text_Ask1, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PoxTournament_End
	trainerbattle_single TRAINER_PLASTIC_OX_TOURNAMENT_1, PoxTournament_Text_Intro1, PoxTournament_Text_Defeat1, PoxTournament_Reward1
	goto PoxTournament_Reward1
PoxTournament_Reward1::
	giveitem ITEM_GOLD_TEETH
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_End
	setflag FLAG_POX_TOURNAMENT_REWARD_1
	msgbox PoxTournament_Text_Reward1, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_Wait1::
	msgbox PoxTournament_Text_Wait1, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Round2::
	lockall
	faceplayer
PoxTournament_Check2::

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_1, PoxTournament_Order

	goto_if_set FLAG_POX_TOURNAMENT_REWARD_2, PoxTournament_Won
	goto_if_unset FLAG_BADGE05_GET, PoxTournament_Wait2
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_2, PoxTournament_Reward2
	msgbox PoxTournament_Text_Ask2, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PoxTournament_End
	trainerbattle_single TRAINER_PLASTIC_OX_TOURNAMENT_2, PoxTournament_Text_Intro2, PoxTournament_Text_Defeat2, PoxTournament_Reward2
	goto PoxTournament_Reward2
PoxTournament_Reward2::
	giveitem ITEM_WATERFALL_KEY
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_End
	setflag FLAG_POX_TOURNAMENT_REWARD_2
	msgbox PoxTournament_Text_Reward2, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_Wait2::
	msgbox PoxTournament_Text_Wait2, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Round3::
	lockall
	faceplayer
PoxTournament_Check3::

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_2, PoxTournament_Order

	goto_if_set FLAG_POX_TOURNAMENT_REWARD_3, PoxTournament_Won
	goto_if_unset FLAG_BADGE06_GET, PoxTournament_Wait3
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_3, PoxTournament_Reward3
	msgbox PoxTournament_Text_Ask3, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PoxTournament_End
	trainerbattle_single TRAINER_PLASTIC_OX_TOURNAMENT_3, PoxTournament_Text_Intro3, PoxTournament_Text_Defeat3, PoxTournament_Reward3
	goto PoxTournament_Reward3
PoxTournament_Reward3::
	checkitem ITEM_ANCIENT_STEEL_TABLET
	goto_if_eq VAR_RESULT, TRUE, PoxTournament_Reward3Held
	giveitem ITEM_ANCIENT_STEEL_TABLET
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_End
PoxTournament_Reward3Held::
	setflag FLAG_POX_TOURNAMENT_REWARD_3
	msgbox PoxTournament_Text_Reward3, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_Wait3::
	msgbox PoxTournament_Text_Wait3, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Round4::
	lockall
	faceplayer
PoxTournament_Check4::

	goto_if_unset FLAG_POX_TOURNAMENT_REWARD_3, PoxTournament_Order

	goto_if_set FLAG_POX_TOURNAMENT_REWARD_4, PoxTournament_Won
	goto_if_unset FLAG_POX_LEAGUE_BILL, PoxTournament_Wait4
	goto_if_defeated TRAINER_PLASTIC_OX_TOURNAMENT_4, PoxTournament_Reward4
	msgbox PoxTournament_Text_Ask4, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, PoxTournament_End
	trainerbattle_single TRAINER_PLASTIC_OX_TOURNAMENT_4, PoxTournament_Text_Intro4, PoxTournament_Text_Defeat4, PoxTournament_Reward4
	goto PoxTournament_Reward4
@ The final match has no prize of its own yet: the RED ORB it used to give is
@ MR. STONE's to give now. The flag still records the win.
PoxTournament_Reward4::
	setflag FLAG_POX_TOURNAMENT_REWARD_4
	msgbox PoxTournament_Text_Reward4, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_Wait4::
	msgbox PoxTournament_Text_Wait4, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Order::
	msgbox PoxTournament_Text_Order, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_Won::
	msgbox PoxTournament_Text_Won, MSGBOX_DEFAULT
PoxTournament_End::
	releaseall
	end

PoxTournament_Text_NextPU::
	.string "MR. POKéMON: Welcome to my little\n"
	.string "tournament under GOLDENROD!\p"
	.string "I collect curiosities, and the\n"
	.string "battle records of rising stars.\p"
	.string "Seven rounds, one per tier. Win\n"
	.string "each in order for a prize from\l"
	.string "my collection!\p"
	.string "Earn your first BADGE, then try\n"
	.string "TOBY and his PU team.$"

PoxTournament_Text_ReadyPU::
	.string "MR. POKéMON: Welcome to my little\n"
	.string "tournament under GOLDENROD!\p"
	.string "I collect curiosities, and the\n"
	.string "battle records of rising stars.\p"
	.string "Seven rounds, one per tier. Win\n"
	.string "each in order for a prize from\l"
	.string "my collection!\p"
	.string "TOBY opens with a PU team. He is\n"
	.string "the camper right beside me.$"

PoxTournament_Text_NextNU::
	.string "MR. POKéMON: A fine start!\p"
	.string "HANA brings an NU team. Beat\n"
	.string "WHITNEY first, then face her.$"

PoxTournament_Text_ReadyNU::
	.string "MR. POKéMON: WHITNEY's BADGE!\n"
	.string "HANA is ready with her NU team.\p"
	.string "She is second in our line.$"

PoxTournament_Text_NextRU::
	.string "MR. POKéMON: Two rounds won!\p"
	.string "MILO plays RU. Earn MORTY's\n"
	.string "BADGE in ECRUTEAK, then return.$"

PoxTournament_Text_ReadyRU::
	.string "MR. POKéMON: MORTY's BADGE!\n"
	.string "MILO is waiting with his RU team,\l"
	.string "just past the item on the floor.$"

PoxTournament_Text_AskPU::
	.string "TOBY: Round one, PU rules!\n"
	.string "Want to give it a go?$"

PoxTournament_Text_AskNU::
	.string "HANA: Round two. My NU team\n"
	.string "picnics on tougher grass. Ready?$"

PoxTournament_Text_AskRU::
	.string "MILO: Round three, RU. I foresaw\n"
	.string "you coming. Shall we?$"

PoxTournament_Text_IntroPU::
	.string "TOBY: Here goes!$"

PoxTournament_Text_IntroNU::
	.string "HANA: Don't hold back!$"

PoxTournament_Text_IntroRU::
	.string "MILO: Exactly as I saw it.$"

PoxTournament_Text_DefeatPU::
	.string "Aw, I need a bigger campfire.$"

PoxTournament_Text_DefeatNU::
	.string "That was a full basket of wins!$"

PoxTournament_Text_DefeatRU::
	.string "I did not see that coming.$"

PoxTournament_Text_WaitPU::
	.string "TOBY: Come back with a BADGE.\n"
	.string "Then we'll battle PU style.$"

PoxTournament_Text_WaitNU::
	.string "HANA: WHITNEY's BADGE first,\n"
	.string "then it's you and my NU team.$"

PoxTournament_Text_WaitRU::
	.string "MILO: Earn MORTY's BADGE first.\n"
	.string "Our RU match will keep.$"

PoxTournament_Text_RewardPU::
	.string "MR. POKéMON: Your first prize,\n"
	.string "a LUCKY EGG! Partners who hold it\l"
	.string "learn more from every battle.\p"
	.string "Come back after WHITNEY for\n"
	.string "round two.$"

PoxTournament_Text_RewardNU::
	.string "MR. POKéMON: LEFTOVERS, for you!\n"
	.string "A partner holding them nibbles\l"
	.string "its way back to health.\p"
	.string "MILO waits for round three once\n"
	.string "you have MORTY's BADGE.$"

PoxTournament_Text_RewardRU::
	.string "MR. POKéMON: TM26, EARTHQUAKE!\n"
	.string "Felt one rattle this hall once.\p"
	.string "Next is IRIS and my oddest\n"
	.string "curio. Earn four BADGES first.$"

PoxTournament_Text_Next1::
	.string "MR. POKéMON: Three rounds down!\n"
	.string "IRIS is next, with a UU team.\p"
	.string "Her prize is my oddest curio: a set\n"
	.string "of solid-gold dentures!\p"
	.string "A sailor sold them to me at a stall\n"
	.string "right here in the UNDERGROUND.\p"
	.string "Earn four BADGES and beat her,\n"
	.string "and they are yours!$"

PoxTournament_Text_Next2::
	.string "MR. POKéMON: Four fine victories!\p"
	.string "CEDRIC is our UUBL challenger.\n"
	.string "He will face you after BLAINE.\p"
	.string "His prize is the WATERFALL KEY.\n"
	.string "A river guide traded it to me for\l"
	.string "a jar of very old honey.$"

PoxTournament_Text_Next3::
	.string "MR. POKéMON: Five wins already!\p"
	.string "Beat TATE and LIZA at MOSSDEEP,\n"
	.string "then try REX and his OU team.\p"
	.string "His prize is an ancient tablet\n"
	.string "cast in STEEL. Something old is\l"
	.string "sealed behind it.$"

PoxTournament_Text_Ask1::
	.string "IRIS: Ready for round four?\n"
	.string "Six partners, one shared purpose!$"

PoxTournament_Text_Ask2::
	.string "CEDRIC: Round five calls for poise.\n"
	.string "Shall we test your UUBL team?$"

PoxTournament_Text_Ask3::
	.string "REX: OU leaves no room for slack!\n"
	.string "Ready for round six?$"

PoxTournament_Text_Ask4::
	.string "MR. POKéMON: A CHAMPION at last!\p"
	.string "My rare partners are more than\n"
	.string "exhibits. Care for the final match?$"

PoxTournament_Text_Intro1::
	.string "IRIS: Every partner has a role!$"

PoxTournament_Text_Intro2::
	.string "CEDRIC: Let us begin!$"

PoxTournament_Text_Intro3::
	.string "REX: Show me your best!$"

PoxTournament_Text_Intro4::
	.string "MR. POKéMON: What a discovery!$"

PoxTournament_Text_Defeat1::
	.string "A beautifully balanced performance!$"

PoxTournament_Text_Defeat2::
	.string "An excellent answer to my tactics!$"

PoxTournament_Text_Defeat3::
	.string "That tablet is yours, fair and square!$"

PoxTournament_Text_Defeat4::
	.string "The finest entry in my records!$"

PoxTournament_Text_Wait1::
	.string "IRIS: Earn your fourth BADGE first.\n"
	.string "Then bring your UU partners here.$"

PoxTournament_Text_Wait2::
	.string "CEDRIC: Defeat BLAINE first.\n"
	.string "Then our UUBL round can begin.$"

PoxTournament_Text_Wait3::
	.string "REX: Defeat TATE and LIZA first.\n"
	.string "Then come back for our OU match.$"

PoxTournament_Text_Wait4::
	.string "MR. POKéMON: Six wins! Splendid!\p"
	.string "Go and prove yourself at the\n"
	.string "POKéMON LEAGUE. Come back as\l"
	.string "CHAMPION, and we shall battle.$"

PoxTournament_Text_Reward1::
	.string "MR. POKéMON: The GOLD TEETH are\n"
	.string "yours! Look inside the plate.\p"
	.string "“Property of the SAFARI ZONE\n"
	.string "WARDEN.” Fancy that!\p"
	.string "He runs a Bug-Catching Contest at\n"
	.string "NATIONAL PARK every Thursday.\p"
	.string "Bring his teeth back, and he'll\n"
	.string "put you on his guest list.\p"
	.string "Return after BLAINE for round five.$"

PoxTournament_Text_Reward2::
	.string "MR. POKéMON: The WATERFALL KEY!\p"
	.string "Carry it, and any partner that\n"
	.string "knows WATERFALL can climb a fall\l"
	.string "outside battle, BADGE or no BADGE.\p"
	.string "Return after TATE and LIZA\n"
	.string "for the sixth round.$"

PoxTournament_Text_OwedWaterfallKey::
	.string "MR. POKéMON: Ah, before I forget!\n"
	.string "I've changed the UUBL prize since\l"
	.string "you won it. You should have the\l"
	.string "new one as well.$"

PoxTournament_Text_Reward3::
	.string "MR. POKéMON: The STEEL tablet!\n"
	.string "Its seal waits in a chamber at\l"
	.string "the RUINS OF ALPH, off ROUTE 36.\p"
	.string "Become CHAMPION, then return\n"
	.string "for my own challenge!$"

PoxTournament_Text_Reward4::
	.string "A CHAMPION's battle, start to\n"
	.string "finish! I shall remember it.\p"
	.string "I have no curiosity left that is\n"
	.string "worthy of it. Your name heads my\l"
	.string "records. That will have to do.$"

PoxTournament_Text_Order::
	.string "Finish the preceding round first.\n"
	.string "MR. POKéMON will explain.$"

PoxTournament_Text_Won::
	.string "Your victory is in our records!\n"
	.string "Speak with MR. POKéMON.$"

PoxTournament_Text_Done::
	.string "MR. POKéMON: All seven rounds!\n"
	.string "Your record is a treasure.\p"
	.string "My shelves are open to you\n"
	.string "whenever you pass through\l"
	.string "GOLDENROD.$"

@ The STATIONMASTER's key opens the plant. The sage explains who is keeping the
@ lights on, then battles; beating them lets the red switch wake the generator
@ (plastic_ox/alpha/magnet_train/events.inc).
PoxTournament_Raikou::
	lockall
	goto_if_unset FLAG_BADGE06_GET, PoxTournament_LegendLocked
	checkitem ITEM_NEW_MAUVILLE_KEY
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_LegendLocked
	goto PoxTournament_RaikouBattle
pox_legendary_sage PoxTournament_RaikouBattle, TRAINER_PLASTIC_OX_RAIKOU_SAGE, SPECIES_RAIKOU, 55, FLAG_POX_CAUGHT_RAIKOU, LOCALID_POX_RAIKOU_SAGE, LOCALID_POX_RAIKOU, PoxTournament_Text_Raikou, PoxTournament_Text_RaikouSageDefeat
PoxTournament_LegendLocked::
	msgbox PoxTournament_Text_Seal, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Regirock::
	lockall
	checkitem ITEM_ANCIENT_ROCK_TABLET
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_LegendLocked
	goto_if_unset FLAG_BADGE05_GET, PoxTournament_LegendLocked
	goto PoxTournament_RegirockBattle
pox_legendary_sage PoxTournament_RegirockBattle, TRAINER_PLASTIC_OX_REGIROCK_SAGE, SPECIES_REGIROCK, 50, FLAG_POX_CAUGHT_REGIROCK, LOCALID_POX_REGIROCK_SAGE, LOCALID_POX_REGIROCK, PoxTournament_Text_Regi, PoxTournament_Text_SageDefeat

PoxTournament_Regice::
	lockall
	checkitem ITEM_ANCIENT_ICE_TABLET
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_LegendLocked
	goto_if_unset FLAG_BADGE05_GET, PoxTournament_LegendLocked
	goto PoxTournament_RegiceBattle
pox_legendary_sage PoxTournament_RegiceBattle, TRAINER_PLASTIC_OX_REGICE_SAGE, SPECIES_REGICE, 50, FLAG_POX_CAUGHT_REGICE, LOCALID_POX_REGICE_SAGE, LOCALID_POX_REGICE, PoxTournament_Text_Regi, PoxTournament_Text_SageDefeat

PoxTournament_Registeel::
	lockall
	checkitem ITEM_ANCIENT_STEEL_TABLET
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_LegendLocked
	goto_if_unset FLAG_BADGE06_GET, PoxTournament_LegendLocked
	goto PoxTournament_RegisteelBattle
pox_legendary_sage PoxTournament_RegisteelBattle, TRAINER_PLASTIC_OX_REGISTEEL_SAGE, SPECIES_REGISTEEL, 55, FLAG_POX_CAUGHT_REGISTEEL, LOCALID_POX_REGISTEEL_SAGE, LOCALID_POX_REGISTEEL, PoxTournament_Text_Regi, PoxTournament_Text_SageDefeat

@ MR. STONE, Devon 3F. The crimson stone in his collection is the RED ORB; it
@ answers REGIROCK, REGICE and REGISTEEL. He hands it over once, to a Champion
@ whose party holds all three at the same time (checkspecies reads the party,
@ not the Pokedex). The RED ORB is a key item that never leaves the BAG, so
@ holding it is the "already given" state: a save that got the orb from the
@ tournament's old final prize is never offered a second one.
PoxTournament_Stone::
	lockall
	faceplayer
	goto_if_set FLAG_POX_PG_CAUGHT_GROUDON, PoxTournament_StoneCaught
	checkitem ITEM_RED_ORB
	goto_if_eq VAR_RESULT, TRUE, PoxTournament_StoneSail
	call PoxTournament_StoneCountRegis
	goto_if_unset FLAG_SYS_GAME_CLEAR, PoxTournament_StoneEarly
	goto_if_eq VAR_0x8008, 3, PoxTournament_StoneResonance
	goto_if_ne VAR_0x8008, 0, PoxTournament_StoneSome
	getcaughtmon SPECIES_REGIROCK
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_StoneWait
	getcaughtmon SPECIES_REGICE
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_StoneWait
	getcaughtmon SPECIES_REGISTEEL
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_StoneWait
	msgbox PoxTournament_Text_StoneBringAll, MSGBOX_DEFAULT
	goto PoxTournament_End

@ VAR_0x8008 = how many of the three are in the party. STR_VAR_1..3 say, for
@ REGIROCK, REGICE and REGISTEEL in that order, whether each one is.
PoxTournament_StoneCountRegis::
	setvar VAR_0x8008, 0
	bufferstring STR_VAR_1, PoxTournament_Text_StoneAbsent
	bufferstring STR_VAR_2, PoxTournament_Text_StoneAbsent
	bufferstring STR_VAR_3, PoxTournament_Text_StoneAbsent
	checkspecies SPECIES_REGIROCK
	call_if_eq VAR_RESULT, TRUE, PoxTournament_StoneHasRegirock
	checkspecies SPECIES_REGICE
	call_if_eq VAR_RESULT, TRUE, PoxTournament_StoneHasRegice
	checkspecies SPECIES_REGISTEEL
	call_if_eq VAR_RESULT, TRUE, PoxTournament_StoneHasRegisteel
	return
PoxTournament_StoneHasRegirock::
	addvar VAR_0x8008, 1
	bufferstring STR_VAR_1, PoxTournament_Text_StonePresent
	return
PoxTournament_StoneHasRegice::
	addvar VAR_0x8008, 1
	bufferstring STR_VAR_2, PoxTournament_Text_StonePresent
	return
PoxTournament_StoneHasRegisteel::
	addvar VAR_0x8008, 1
	bufferstring STR_VAR_3, PoxTournament_Text_StonePresent
	return

@ Before the Hall of Fame: the hint, or a word of caution if a Regi is here.
PoxTournament_StoneEarly::
	goto_if_eq VAR_0x8008, 0, PoxTournament_StoneWait
	msgbox PoxTournament_Text_StoneEarly, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_StoneWait::
	msgbox PoxTournament_Text_Stone, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_StoneSome::
	msgbox PoxTournament_Text_StoneSome, MSGBOX_DEFAULT
	goto PoxTournament_End

@ All three at once: the stone glows red (the orb effect, centred), the room
@ shakes, and MR. STONE names it.
PoxTournament_StoneResonance::
	msgbox PoxTournament_Text_StoneExamine, MSGBOX_DEFAULT
	closemessage
	delay 20
	playse SE_ORB
	setvar VAR_RESULT, 2
	special DoOrbEffect
	waitstate
	delay 60
	special FadeOutOrbEffect
	playse SE_M_EARTHQUAKE
	setvar VAR_0x8004, 1
	setvar VAR_0x8005, 1
	setvar VAR_0x8006, 8
	setvar VAR_0x8007, 5
	special ShakeCamera
	waitstate
	waitse
	msgbox PoxTournament_Text_StoneRevelation, MSGBOX_DEFAULT
	giveitem ITEM_RED_ORB
	goto_if_eq VAR_RESULT, FALSE, PoxTournament_End
	msgbox PoxTournament_Text_StoneSendOff, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_StoneSail::
	msgbox PoxTournament_Text_StoneSail, MSGBOX_DEFAULT
	goto PoxTournament_End
PoxTournament_StoneCaught::
	msgbox PoxTournament_Text_StoneCaught, MSGBOX_DEFAULT
	goto PoxTournament_End

PoxTournament_Text_Raikou::
	.string "SAGE: You came about the trains.\n"
	.string "Look at that generator. Cold for\l"
	.string "years, and still every city in\l"
	.string "the region keeps its lights.\p"
	.string "That is them. When the tower woke\n"
	.string "them, RAIKOU and ZAPDOS came here,\l"
	.string "and the old wires drink their\l"
	.string "charge.\p"
	.string "They carry the region's power on\n"
	.string "their backs. Lamps forgive a wild\l"
	.string "current. A magnet train does not.\p"
	.string "MORTY sent me to keep watch. RAIKOU\n"
	.string "has carried enough. Show it a\l"
	.string "trainer worth trusting!$"

PoxTournament_Text_RaikouSageDefeat::
	.string "SAGE: Go on, then. Step on the red\n"
	.string "switch. Let the machine carry it.$"

PoxTournament_Text_Regi::
	.string "These inscriptions led me here.\p"
	.string "Show this ancient POKéMON\n"
	.string "that it can trust you!$"

PoxTournament_Text_SageDefeat::
	.string "You have earned its trust.$"

PoxTournament_Text_Seal::
	.string "The ancient power remains sealed.\n"
	.string "Return when you are ready.$"

PoxTournament_Text_Stone::
	.string "MR. STONE: My son STEVEN and I\n"
	.string "have collected many unusual stones\l"
	.string "over the years.\p"
	.string "But there is one stone that has\n"
	.string "always puzzled us.\p"
	.string "It occasionally emits tremendous\n"
	.string "amounts of energy, yet our\l"
	.string "researchers cannot explain why.\p"
	.string "The archaeologists at the RUINS OF\n"
	.string "ALPH believe their recent\l"
	.string "discoveries may hold the answer.\p"
	.string "If you encounter the three\n"
	.string "legendary guardians, I would very\l"
	.string "much like to examine them.$"

PoxTournament_Text_StoneEarly::
	.string "MR. STONE: Good gracious! The\n"
	.string "crimson stone in my cabinet has\l"
	.string "not sat still since you walked in.\p"
	.string "Something in your party is calling\n"
	.string "to it.\p"
	.string "I dare not open that cabinet for\n"
	.string "anyone less than a CHAMPION. Come\l"
	.string "back when the POKéMON LEAGUE is\l"
	.string "behind you.$"

PoxTournament_Text_StoneSome::
	.string "MR. STONE: The crimson stone is\n"
	.string "stirring! One moment, let me look\l"
	.string "at your party.\p"
	.string "REGIROCK: {STR_VAR_1}. REGICE:\n"
	.string "{STR_VAR_2}. REGISTEEL: {STR_VAR_3}.\p"
	.string "A flicker, and no more. I need to\n"
	.string "examine all three guardians at the\l"
	.string "same time.\p"
	.string "Please bring REGIROCK, REGICE and\n"
	.string "REGISTEEL here together, in your\l"
	.string "party.$"

PoxTournament_Text_StonePresent::
	.string "here$"

PoxTournament_Text_StoneAbsent::
	.string "missing$"

PoxTournament_Text_StoneBringAll::
	.string "MR. STONE: You have caught all\n"
	.string "three of the legendary guardians?\l"
	.string "Splendid!\p"
	.string "But I cannot examine a POKéDEX\n"
	.string "entry. The stone only answers the\l"
	.string "POKéMON themselves.\p"
	.string "I need REGIROCK, REGICE and\n"
	.string "REGISTEEL here in your party, all\l"
	.string "three at once.$"

PoxTournament_Text_StoneExamine::
	.string "MR. STONE: REGIROCK, REGICE and\n"
	.string "REGISTEEL, all three in one room!\p"
	.string "Let me bring the crimson stone out\n"
	.string "of its cabinet. Steady, now…$"

PoxTournament_Text_StoneRevelation::
	.string "MR. STONE: Extraordinary!\p"
	.string "All three POKéMON are reacting to\n"
	.string "the stone!\p"
	.string "I've never seen anything like it!\p"
	.string "Our instruments are detecting an\n"
	.string "identical energy signature far\l"
	.string "beyond the mainland.\p"
	.string "It appears to originate from MT.\n"
	.string "EMBER, on ONE ISLAND.\p"
	.string "Ancient records describe a POKéMON\n"
	.string "capable of raising entire\l"
	.string "continents from the sea.\p"
	.string "Its name was GROUDON.\p"
	.string "I believe what we have here is the\n"
	.string "legendary RED ORB!$"

PoxTournament_Text_StoneSendOff::
	.string "MR. STONE: I'll inform the ferry\n"
	.string "captain in LAVENDER TOWN of our\l"
	.string "discovery.\p"
	.string "You've earned the trust of the\n"
	.string "three ancient guardians.\p"
	.string "I can think of no TRAINER better\n"
	.string "suited to investigate this\l"
	.string "phenomenon.\p"
	.string "But be careful. Some forces of\n"
	.string "nature are beyond even our\l"
	.string "understanding.$"

PoxTournament_Text_StoneSail::
	.string "MR. STONE: The RED ORB answers MT.\n"
	.string "EMBER, on ONE ISLAND.\p"
	.string "The ferry captain at LAVENDER\n"
	.string "TOWN's pier has my letter. He\l"
	.string "sails there for anyone carrying\l"
	.string "the orb.\p"
	.string "The guardians have done their\n"
	.string "part. They needn't make the\l"
	.string "crossing with you.$"

PoxTournament_Text_StoneCaught::
	.string "MR. STONE: So the legend was true!\p"
	.string "GROUDON really does exist!\p"
	.string "To think that the stones we've\n"
	.string "spent our lives studying could\l"
	.string "reveal such an extraordinary\l"
	.string "discovery…\p"
	.string "Thank you, TRAINER.\p"
	.string "You've helped us uncover a\n"
	.string "remarkable chapter in the history\l"
	.string "of our world.$"

PoxTournament_Text_Ready2::
	.string "MR. POKéMON: BLAINE's BADGE!\n"
	.string "CEDRIC is ready for round five.\p"
	.string "He is the gentleman next to IRIS.\n"
	.string "His UUBL team awaits you!$"

PoxTournament_Text_Ready3::
	.string "MR. POKéMON: MOSSDEEP's BADGE!\n"
	.string "REX is ready for round six.\p"
	.string "Find him at the far end of our\n"
	.string "line of challengers. Good luck!$"
