@ Plastic Ox outfit system script commands (src/plastic_ox_outfit.c).
@ Outfit ids are the OUTFIT_* constants in include/constants/outfits.h; every
@ outfit argument also accepts a variable.

	@ Unlocks an outfit for good. VAR_RESULT is TRUE if it was new, FALSE if already owned.
	.macro giveoutfit outfit:req
	callnative ScrCmd_giveoutfit, requests_effects=1
	.2byte \outfit
	.endm

	@ VAR_RESULT is TRUE if the player owns the outfit.
	.macro checkoutfit outfit:req
	callnative ScrCmd_checkoutfit, requests_effects=1
	.2byte \outfit
	.endm

	@ Puts an owned outfit on straight away. VAR_RESULT is FALSE if the player does not own it.
	.macro equipoutfit outfit:req
	callnative ScrCmd_equipoutfit, requests_effects=1
	.2byte \outfit
	.endm

	@ VAR_RESULT is the outfit the player is wearing.
	.macro getoutfit
	callnative ScrCmd_getoutfit, requests_effects=1
	.endm

	@ VAR_RESULT is how many outfits the player owns.
	.macro countoutfits
	callnative ScrCmd_countoutfits, requests_effects=1
	.endm

	@ Copies an outfit's name into STR_VAR_1..3.
	.macro bufferoutfitname stringVar:req, outfit:req
	callnative ScrCmd_bufferoutfitname, requests_effects=1
	stringvar \stringVar
	.2byte \outfit
	.endm

	@ Grants every outfit whose registered unlock flag is now set (badges, League, ...).
	@ VAR_RESULT is the newest one, named in STR_VAR_1, or OUTFIT_NONE if nothing was earned.
	.macro syncoutfitunlocks
	callnative ScrCmd_syncoutfitunlocks, requests_effects=1
	.endm

	@ Writes the worn outfit's graphics id for a PLAYER_AVATAR_STATE_* into a variable,
	@ for objects that stand in for the player.
	@ (state 0 is on foot; the enum is in include/global.fieldmap.h)
	.macro setoutfitgfxvar var:req, state=0
	callnative ScrCmd_setoutfitgfxvar, requests_effects=1
	.2byte \var
	.byte \state
	.endm

	@ Opens the Outfit Box screen and waits for it to close.
	.macro openoutfitmenu
	special OpenOutfitMenuFromScript
	.endm

	@ Gives an outfit with the usual fanfare and message. Does nothing if it is already owned.
	.macro awardoutfit outfit:req
	setvar VAR_0x8004, \outfit
	call PlasticOx_EventScript_AwardOutfit
	.endm

	.macro goto_if_outfit_owned outfit:req, dest:req
	checkoutfit \outfit
	goto_if_eq VAR_RESULT, TRUE, \dest
	.endm

	.macro goto_if_outfit_missing outfit:req, dest:req
	checkoutfit \outfit
	goto_if_eq VAR_RESULT, FALSE, \dest
	.endm
