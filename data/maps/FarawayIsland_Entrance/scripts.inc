FarawayIsland_Entrance_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, PoxPgMew_IslandOnTransition
	.byte 0

FarawayIsland_Entrance_EventScript_SetCloudsWeather::
	setweather WEATHER_SUNNY_CLOUDS
	doweather
	end

FarawayIsland_Entrance_EventScript_ClearWeather::
	setweather WEATHER_NONE
	doweather
	end

@ The sailor is postgame.py's PoxPostgame_Dock2; DR. FUJI is PoxPgMew_DrFuji.

FarawayIsland_Entrance_EventScript_Sign::
	msgbox PoxPgMew_Text_Sign, MSGBOX_SIGN
	end
