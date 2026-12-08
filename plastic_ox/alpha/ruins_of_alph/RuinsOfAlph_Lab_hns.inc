RuinsOfAlph_Lab_hns_MapScripts::
	.byte 0

@ Plastic Ox: the research centre. No fossil reviver; two staff and a table of casts.
PoxRuins_Archivist::
	msgbox PoxRuins_Text_Archivist, MSGBOX_NPC
	end

PoxRuins_Text_Archivist:
	.string "Fourteen crates from CINNABAR and\n"
	.string "not one index among them.\p"
	.string "Whoever packed these filed the\n"
	.string "papers by weight.$"

@ The epigrapher follows the RED ORB quest without being part of it: once a
@ tablet has opened a chamber she reads the new inscriptions and points at
@ MR. STONE; with all three Regis registered she says to take them to him.
PoxRuins_Epigrapher::
	lock
	faceplayer
	goto_if_set FLAG_POX_PG_CAUGHT_GROUDON, PoxRuins_EpigrapherGroudon
	checkitem ITEM_RED_ORB
	goto_if_eq VAR_RESULT, TRUE, PoxRuins_EpigrapherOrb
	call PoxRuins_AnyTablet
	goto_if_eq VAR_RESULT, FALSE, PoxRuins_EpigrapherBefore
	getcaughtmon SPECIES_REGIROCK
	goto_if_eq VAR_RESULT, FALSE, PoxRuins_EpigrapherInscriptions
	getcaughtmon SPECIES_REGICE
	goto_if_eq VAR_RESULT, FALSE, PoxRuins_EpigrapherInscriptions
	getcaughtmon SPECIES_REGISTEEL
	goto_if_eq VAR_RESULT, FALSE, PoxRuins_EpigrapherInscriptions
	msgbox PoxRuins_Text_EpigrapherGuardians, MSGBOX_DEFAULT
	release
	end

PoxRuins_EpigrapherBefore:
	msgbox PoxRuins_Text_Epigrapher, MSGBOX_DEFAULT
	release
	end

PoxRuins_EpigrapherInscriptions:
	msgbox PoxRuins_Text_EpigrapherInscriptions, MSGBOX_DEFAULT
	release
	end

PoxRuins_EpigrapherOrb:
	msgbox PoxRuins_Text_EpigrapherOrb, MSGBOX_DEFAULT
	release
	end

PoxRuins_EpigrapherGroudon:
	msgbox PoxRuins_Text_EpigrapherGroudon, MSGBOX_DEFAULT
	release
	end

PoxRuins_Text_Epigrapher:
	.string "I copy the wall carvings. I can\n"
	.string "tell you every shape there is.\p"
	.string "What they say is another job, and\n"
	.string "nobody has applied for it.$"

PoxRuins_Text_EpigrapherInscriptions:
	.string "These inscriptions are unlike\n"
	.string "anything we've discovered before.\p"
	.string "They describe three legendary\n"
	.string "guardians and a mysterious crimson\l"
	.string "stone.\p"
	.string "DEVON CORPORATION has been helping\n"
	.string "us study the minerals recovered\l"
	.string "from these ruins.\p"
	.string "Their president, MR. STONE, has\n"
	.string "quite a collection of unusual\l"
	.string "gemstones.\p"
	.string "I wonder if he might know\n"
	.string "something about this mysterious\l"
	.string "stone.$"

PoxRuins_Text_EpigrapherGuardians:
	.string "You've caught all three of the\n"
	.string "legendary guardians?\p"
	.string "Incredible!\p"
	.string "You should take them to MR. STONE\n"
	.string "in RUSTBORO CITY.\p"
	.string "I believe they may hold the answer\n"
	.string "to a mystery that has puzzled us\l"
	.string "for years.$"

PoxRuins_Text_EpigrapherOrb:
	.string "MR. STONE wrote to us. The crimson\n"
	.string "stone in the inscriptions is real,\l"
	.string "and you are carrying it!\p"
	.string "THE ORIGIN OF LAND. I copied that\n"
	.string "line four times to be sure of it.\p"
	.string "Wherever the RED ORB leads you,\n"
	.string "please tell me what you find.$"

PoxRuins_Text_EpigrapherGroudon:
	.string "GROUDON! So that is what the three\n"
	.string "guardians were set here to keep\l"
	.string "hidden.\p"
	.string "The people who cut these walls\n"
	.string "were afraid of it, and they wrote\l"
	.string "it all down anyway.\p"
	.string "I finally know what the carvings\n"
	.string "say. Now I have to copy every one\l"
	.string "of them again.$"

PoxRuins_Casts::
	msgbox PoxRuins_Text_Casts, MSGBOX_SIGN
	end

PoxRuins_Text_Casts:
	.string "Plaster casts of shells from the\n"
	.string "pond bed. The label says the real\p"
	.string "ones are out on loan.$"
