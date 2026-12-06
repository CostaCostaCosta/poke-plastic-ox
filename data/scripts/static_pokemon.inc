EventScript_RemoveStaticMon::
	fadescreenswapbuffers FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreenswapbuffers FADE_FROM_BLACK
	release
	end

EventScript_MonFlewAway::
	fadescreenswapbuffers FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	fadescreenswapbuffers FADE_FROM_BLACK
	bufferspeciesname STR_VAR_1, VAR_0x8004
	msgbox Text_MonFlewAway
	release
	end

EventScript_AwakenSnorlax::
	message Text_PlayedPokeFlute
	waitmessage
	playfanfare MUS_RG_POKE_FLUTE
	waitfanfare
	msgbox Text_SnorlaxWokeUp
	return

@ Moved here from Route12_Frlg when that map was removed; Route 16 and this file still use them.
Text_SnorlaxWokeUp::
	.string "SNORLAX woke up!\p"
	.string "It attacked in a grumpy rage!$"

Text_SnorlaxReturnedToMountains::
	.string "SNORLAX calmed down.\n"
	.string "It gave a huge yawn…\l"
	.string "And returned to the mountains.$"

Text_WantToUsePokeFlute::
	.string "Want to use the POKé FLUTE?$"

Text_PlayedPokeFlute::
	.string "{PLAYER} played the POKé FLUTE.$"
