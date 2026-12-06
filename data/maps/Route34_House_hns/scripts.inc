Route34_House_hns_MapScripts::
	.byte 0

Route34_House_EventScript_Gardener::
	lock
	faceplayer
	msgbox Route34_House_Text_Gardener, MSGBOX_NPC
	release
	end

Route34_House_Text_Gardener:
	.string "My late husband planted the trees\n"
	.string "past the river, south of here.\p"
	.string "Their leaves stay gold all year.\n"
	.string "He never would tell me his trick.\p"
	.string "Something with a horn moved into\n"
	.string "them. He'd have liked that.$"
