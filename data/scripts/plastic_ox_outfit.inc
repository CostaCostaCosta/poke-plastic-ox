@ Plastic Ox outfit system: shared scripts. Commands are in asm/macros/plastic_ox_outfit.inc.

@ call with VAR_0x8004 = OUTFIT_* (use the awardoutfit macro). VAR_RESULT is TRUE if the
@ outfit was new. An outfit the player already owns is skipped silently, so a reward
@ script can run again without giving anything twice.
PlasticOx_EventScript_AwardOutfit::
	giveoutfit VAR_0x8004
	goto_if_eq VAR_RESULT, FALSE, PlasticOx_EventScript_AwardOutfit_End
	bufferoutfitname STR_VAR_1, VAR_0x8004
	playfanfare MUS_OBTAIN_ITEM
	message PlasticOx_Text_ObtainedOutfit
	waitfanfare
	waitmessage
	msgbox PlasticOx_Text_OutfitStored, MSGBOX_DEFAULT
	setvar VAR_RESULT, TRUE
PlasticOx_EventScript_AwardOutfit_End:
	return

@ call after a milestone flag is set (badge, Hall of Fame, ...) to hand out every outfit
@ registered against a flag that is now set.
PlasticOx_EventScript_AwardEarnedOutfits::
	syncoutfitunlocks
	goto_if_eq VAR_RESULT, OUTFIT_NONE, PlasticOx_EventScript_AwardOutfit_End
	playfanfare MUS_OBTAIN_ITEM
	message PlasticOx_Text_ObtainedOutfit
	waitfanfare
	waitmessage
	msgbox PlasticOx_Text_OutfitStored, MSGBOX_DEFAULT
	return

PlasticOx_Text_ObtainedOutfit:
	.string "{PLAYER} received the\n{STR_VAR_1} outfit!$"

PlasticOx_Text_OutfitStored:
	.string "{PLAYER} put the outfit away\nin the OUTFIT BOX.$"
