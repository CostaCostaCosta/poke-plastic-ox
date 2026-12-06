# Postgame legendary quests

Six Lv. 100 legendaries, reached from Lavender's pier after the Hall of Fame.
This file is the shared contract for the feature and its reference document.
The story bible still wins on tone; this adds the island content the bible's
"Postgame — Lavender South Opens" section leaves open.

| Pokémon | Quest | Key item | Ferry destination | Encounter map |
|---|---|---|---|---|
| Deoxys | Space Center signal, Meteor Falls fragment | AURORA TICKET | Birth Island | `BirthIsland_Exterior` |
| Groudon | RED ORB (tournament round 4) + Weather Institute | RED ORB | One Island | Mt. Ember (Ruby Path) |
| Kyogre | Weather Institute storm, BLUE ORB in Seafoam | BLUE ORB | Five Island | Marine Cave via the Lost Cave entrance |
| Ho-Oh | Beasts caught, five Kimono Girls, Morty | RAINBOW WING + MYSTIC TICKET | Navel Rock | `NavelRock_Top` |
| Lugia | Birds caught, Morty | SILVER WING + MYSTIC TICKET | Navel Rock | `NavelRock_Bottom` |
| Mew | Mr. Fuji, Mansion records | OLD SEA MAP | Faraway Island | `FarawayIsland_Interior` |

## Rules every questline follows

- **Gate:** nothing below is reachable before `FLAG_SYS_GAME_CLEAR`. Quests are
  independent: none needs another of the six to be caught.
- **State is flags only.** No free save vars remain. Flags are in the
  `EXT_FLAGS` list in `plastic_ox/alpha/postgame.py` (`POX_EXT_FLAGS_START + 192..241`).
  Each questline has three `FLAG_POX_PG_SPARE_<QUEST>_n`; rename one in that list when used.
- **Old saves:** every check reads current state (flags, BAG, Pokédex), so a
  save that already meets a prerequisite progresses on the next talk.
- **Level:** exactly 100, fixed (`setwildbattle`/`seteventmon SPECIES, 100`).
  Mew and Deoxys use `seteventmon` so they obey. No sage, no guaranteed catch
  (the Rayquaza convention), no Primal forms.
- **Battle result:** right after the battle command use
  `pox_pg_battle_result FLAG_POX_PG_CAUGHT_<MON>, FLAG_POX_PG_GONE_<MON>`
  (`asm/macros/plastic_ox_postgame.inc`). Caught sets CAUGHT for good. Won, ran
  or the legendary fled sets GONE. A blackout sets neither, so it stays.
- **Visibility:** the encounter is available iff neither CAUGHT nor GONE is
  set. Hide the object with a `FLAG_TEMP_n` set in the map's ON_TRANSITION.
- **Respawn:** `PoxPostgame_Respawn` (called in `PoxLeague_Hall`) clears the
  six GONE flags at every Hall of Fame entry. CAUGHT is never cleared.
- **Ferry:** `ferry.py DESTINATIONS` lists an island only after the Hall of
  Fame, with its key item in the BAG (and, for the orbs, the Institute's
  authorisation flag). Nothing is consumed. Each island's sailor
  (`PoxPostgame_Dock<n>`) sails back to the pier without asking for anything.
  A blackout returns to the last mainland heal location.
- **Maps:** only existing layouts. No new layouts, tilesets or buildings.
- **Dialogue:** no two NPCs share a line; NPCs are citizens, not narrators.

## Ownership

| Area | Owner |
|---|---|
| `postgame.py`, `plastic_ox_postgame.inc`, flags, items, `ferry.py`, `league.py`, `region_v7.py`, `data/event_scripts.s`, Ecruteak city + gym Morty, harbor sailors' `script` field, this file | integration |
| `postgame_<quest>.py` + `data/scripts/plastic_ox_postgame_<quest>.inc` | that quest |
| Space Center, Meteor Falls, Birth Island | Deoxys |
| `tournament.py` (Mr. Stone), One Island, Kindle Road, Mt. Ember | Groudon |
| `weather_institute.py` (both orb authorisations), Seafoam, Five Island, Lost Cave entrance, Marine Cave | Kyogre |
| Dance Theater, Kimono trainers (ids 999-1003), `NavelRock_Up1..4`, `NavelRock_Top` | Ho-Oh |
| `NavelRock_Exterior/Entrance/B1F/Fork/Down01..11/Bottom` | Lugia |
| Fuji (Lavender), Pokémon Mansion, Faraway Island | Mew |

## Morty and the wings

After the Hall of Fame Morty stands at (41,23) in `EcruteakCity_hns`, beside the
sage office door at (39,22), until both wings are handed over; the gym Morty is
away for exactly that long and has an epilogue line afterwards. `PoxPostgame_Morty`
checks each wing on its own in one conversation:

- Silver Wing: Articuno, Zapdos and Moltres registered as caught.
- Rainbow Wing: Entei, Raikou and Suicune registered as caught sets
  `FLAG_POX_PG_KIMONO_CHALLENGE`; all five `FLAG_POX_PG_KIMONO_WON_*` then earn the wing.
- The Mystic Ticket comes with whichever wing is first, once.

At Navel Rock the Ho-Oh branch checks `ITEM_RAINBOW_WING` in `NavelRock_Up1` and
the Lugia branch checks `ITEM_SILVER_WING` in `NavelRock_Down01`. Neither edits the fork.

## Kyogre: The Awakening of the Sea

Owner files: `plastic_ox/alpha/postgame_kyogre.py` (field), `plastic_ox/alpha/weather_institute.py`
(the Director, for both orbs), `data/scripts/plastic_ox_postgame_kyogre.inc`,
`plastic_ox/demo/test_postgame_kyogre.py`.

### Steps

1. **Foreshadowing (main story).** Institute research file 005 cites old logbooks about POKéMON
   "said to move the climate itself: one that brought the rains, one that dried the seas".
2. **Storm briefing.** After the Hall of Fame the Director (`Route119_WeatherInstitute_1F` (10,5),
   `Pox_WI_Director_Postgame`) describes a storm that has sat over one island for nineteen days and
   sends the player for the BLUE ORB: SEAFOAM ISLANDS, lowest floor, the ledge above the fast
   current. Sets `FLAG_POX_PG_KYOGRE_QUEST`. Needs nothing of Groudon.
3. **The orb.** `SeafoamIslands_B4F_Frlg` (24,2), an item ball beside the current's warning sign
   (`PoxPgKyogre_BlueOrb`). It is there only while KYOGRE_QUEST is set and
   `FLAG_POX_PG_GOT_BLUE_ORB` is not (`FLAG_TEMP_5`, set by the map's ON_TRANSITION, hides it).
   The way in is FireRed's: 1F west door, ladder (31,4), the B1F boulder hole (28,8), ladders
   B2F (32,4) and B3F (29,5). No boulder has to be pushed; ARTICUNO, its sage and the current
   puzzle are untouched. The way out is FireRed's too (Surf from the ledge).
4. **Authorisation.** Back at the Director with `ITEM_BLUE_ORB` in the BAG: sets
   `FLAG_POX_PG_FIVE_ISLAND_AUTH`; "the CAPTAIN at the pier will take you to FIVE ISLAND", then
   north by sea from its harbor and east along the resort coast. A save that already holds the
   orb is briefed and authorised in one conversation.
   The same conversation authorises ONE ISLAND (`FLAG_POX_PG_ONE_ISLAND_AUTH`) whenever
   `ITEM_RED_ORB` is in the BAG, before, after or together with the BLUE ORB. With nothing to do
   he gives one status line per orb (`Pox_WI_PG_BlueStatus`, `Pox_WI_PG_RedStatus`); the
   Groudon quest only reads ONE_ISLAND_AUTH and sets `FLAG_POX_PG_CAUGHT_GROUDON`.
5. **The island.** Ferry to `FiveIsland_Harbor_Frlg` (8,5). Without the SURF KEY the town is all
   there is: Pokémon Center (heals; no `setrespawn`, so a blackout goes back to the mainland),
   two houses, the harbor and its sailor. With it: surf north from the town's west shore into
   WATER LABYRINTH, north again into RESORT GORGEOUS, east to the islet at (64,13), the LOST CAVE
   entrance, down its ladder (5,5) into `MarineCave_Entrance`, on foot round the pool to
   (14,1), `MarineCave_End`. The three outdoor maps are `WEATHER_DOWNPOUR` until
   `FLAG_POX_PG_CAUGHT_KYOGRE` (`PoxPgKyogre_OutdoorOnTransition` then sets `WEATHER_SUNNY`), and
   the islanders change their line with it.
6. **The chamber.** Stepping onto (9,26) below the pool (`PoxPgKyogre_Chamber`): without the orb
   "the pool is black and perfectly still"; with it (checkitem, not consumed) KYOGRE rises and
   an ordinary legendary battle starts: `setwildbattle SPECIES_KYOGRE, 100`,
   `BattleSetup_StartLegendaryBattle`, `pox_pg_battle_result FLAG_POX_PG_CAUGHT_KYOGRE,
   FLAG_POX_PG_GONE_KYOGRE`. `FLAG_TEMP_1` hides the object and `VAR_TEMP_1` arms the step; the
   ON_TRANSITION arms it only while neither flag is set.

### Flags

`FLAG_POX_PG_KYOGRE_QUEST`, `FLAG_POX_PG_GOT_BLUE_ORB`, `FLAG_POX_PG_FIVE_ISLAND_AUTH`,
`FLAG_POX_PG_ONE_ISLAND_AUTH`, `FLAG_POX_PG_CAUGHT_KYOGRE`, `FLAG_POX_PG_GONE_KYOGRE`. Temps:
`FLAG_TEMP_5` (Seafoam B4F), `FLAG_TEMP_1` / `VAR_TEMP_1` (`MarineCave_End`). The three
`FLAG_POX_PG_SPARE_KYOGRE_n` are unused.

### Maps

| Map | Source | Use |
|---|---|---|
| `SeafoamIslands_B4F_Frlg` | FireRed (already in the region) | the orb |
| `FiveIsland_Harbor_Frlg`, `FiveIsland_Frlg`, `FiveIsland_PokemonCenter_1F/2F_Frlg`, `FiveIsland_House1/2_Frlg` | FireRed, Sevii Five Island | harbor and town |
| `FiveIsland_WaterLabyrinth_Frlg`, `FiveIsland_ResortGorgeous_Frlg` | FireRed | the sea road |
| `FiveIsland_LostCave_Entrance_Frlg` | FireRed | its ladder now leads to the Marine Cave |
| `MarineCave_Entrance`, `MarineCave_End` | Emerald | pool room and KYOGRE's chamber |

Cut and left out of the build (still `REGION_KANTO`): `FiveIsland_Meadow_Frlg`,
`FiveIsland_MemorialPillar_Frlg`, `FiveIsland_RocketWarehouse_Frlg`,
`FiveIsland_ResortGorgeous_House_Frlg`, `FiveIsland_LostCave_Room1..14_Frlg`. The town's
Meadow connection, the resort house's door warp and the entrance's Room 1 warp are gone; the
Dive spot under `MarineCave_Entrance` (`setdivewarp`) is gone too. `MarineCave_Entrance` gets
its second cave mouth (11,1)-(11,2) from two `setmetatile` in ON_LOAD; no layout was edited.

**What it took to put FRLG Sevii maps in the Emerald build** (none of them was): `"region":
"REGION_HOENN"` in map.json; their secondary tilesets (`gTileset_SeviiIslands45`,
`gTileset_IslandHarbor_Frlg`) declared in the `#if !IS_FRLG` Plastic Ox blocks of
`src/data/tilesets/{headers,metatiles,graphics}.h`; their `<Map>_MapScripts` labels emitted in
this quest's .inc under `.if !IS_FRLG` (`data/event_scripts.s` includes their own scripts.inc
only for a FRLG build); and `"include_in_versions": ["emerald"]` on six layouts in
`data/layouts/layouts.json` (`postgame_kyogre.enable_layouts`, `python3
plastic_ox/alpha/postgame_kyogre.py --enable-layouts`).

### Encounter

KYOGRE Lv. 100, no held item, the engine's Gen 3 level-up set at that level: REST, SHEER COLD,
DOUBLE-EDGE, WATER SPOUT. `P_PRIMAL_REVERSIONS` is `FALSE` (`include/config/species_enabled.h`),
so `FORM_CHANGE_BATTLE_PRIMAL_REVERSION` is not compiled in and neither the wild KYOGRE nor a
caught one holding the orb reverts.

Wild water (surf 4%, rods 30%): town TENTACRUEL / PELIPPER / WAILMER / MANTINE / LAPRAS 56-66;
LABYRINTH TENTACRUEL / SHARPEDO / MANTINE / WAILORD / GYARADOS 60-68; RESORT PELIPPER /
TENTACRUEL / GOLDUCK / STARMIE / LAPRAS 60-68; Marine Cave pool LANTURN / SEALEO / RELICANTH /
WALREIN / KINGDRA 62-70; rods MAGIKARP, TENTACOOL (OLD), HORSEA, CARVANHA, CHINCHOU (GOOD),
SHARPEDO, SEADRA, LANTURN, GYARADOS, KINGDRA (SUPER) 30-65. The harbor's pier and the
chamber's pool have the rod table only.

### Limitations

- `ITEM_BLUE_ORB` is still upstream's holdable item in the ITEMS pocket (`src/data/items.h`,
  integration-owned): it can be tossed or given to a POKéMON, after which the CAPTAIN and the
  chamber no longer see it and SEAFOAM has no second one. It should be a key item like the RED ORB.
- The WATER LABYRINTH is FireRed's maze: some channels along its north and south edges are
  dead ends. Nothing is one-way.
- A blackout against KYOGRE and the walk out of SEAFOAM were not run in the harness.
- The cut Five Island maps keep their donor scripts and trainers; they are not in the ROM.
