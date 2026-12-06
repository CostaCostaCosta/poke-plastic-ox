@ Shared tail for the six postgame legendary battles
@ (plastic_ox/alpha/POSTGAME_LEGENDARIES.md). Use straight after the battle
@ command. Caught: sets \caught_flag for good. Won, ran or the legendary fled:
@ sets \gone_flag, which PoxPostgame_Respawn clears at the next Hall of Fame.
@ A blackout never reaches here, so the legendary simply stays.
@ VAR_RESULT still holds the B_OUTCOME_* value afterwards.
	.macro pox_pg_battle_result caught_flag:req, gone_flag:req
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, _PoxPg_Caught_\@
	goto_if_eq VAR_RESULT, B_OUTCOME_LOST, _PoxPg_Done_\@
	goto_if_eq VAR_RESULT, B_OUTCOME_DREW, _PoxPg_Done_\@
	setflag \gone_flag
	goto _PoxPg_Done_\@
_PoxPg_Caught_\@:
	setflag \caught_flag
_PoxPg_Done_\@:
	.endm
