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

## Groudon: The Awakening of the Land

Module `plastic_ox/alpha/postgame_groudon.py` (scripts: `data/scripts/plastic_ox_postgame_groudon.inc`),
the orb hand-off in `plastic_ox/alpha/tournament/events.inc`, harness
`plastic_ox/demo/test_postgame_groudon.py`.

### Steps

1. **RED ORB.** MR. POKéMON, tournament round 4 (`TRAINER_PLASTIC_OX_TOURNAMENT_4`, needs
   `FLAG_POX_LEAGUE_BILL`) still hands over `ITEM_RED_ORB` once (`FLAG_POX_TOURNAMENT_REWARD_4`);
   battle and reward are unchanged. He and the host's closing line point at MR. STONE.
2. **MR. STONE** (Devon 3F, `PoxTournament_Stone`) reads the orb, sets `FLAG_POX_GROUDON_RESEARCH`
   as before and sends the player to the WEATHER INSTITUTE on ROUTE 119. His line follows the
   state: no orb / first reading / "go to the Institute" / authorised ("the ferry at LAVENDER's
   pier") / GROUDON caught. He only checks the BAG, so a save that already holds the orb progresses.
3. **Weather Institute** (`weather_institute.py`, Kyogre's module) sets `FLAG_POX_PG_ONE_ISLAND_AUTH`.
4. **Ferry.** `ferry.py` lists ONE ISLAND after the Hall of Fame with the orb in the BAG and the
   authorisation; arrival `MAP_ONE_ISLAND_HARBOR` (8,5). The harbor sailor (`PoxPostgame_Dock3`) sails back.
5. **One Island -> Kindle Road -> Mt. Ember.** The town's old man names KINDLE ROAD and SURF, the
   Center's hiker and the hiker at the foot of MT. EMBER name the east-face cave (Ruby Path, (42,39)).
6. **Ruby Path** 1F -> B1F -> B2F -> B3F -> B4F -> B5F. GROUDON sleeps on the dais where the RUBY
   sat, `MtEmber_RubyPath_B5F_Frlg` (7,7). `checkitem ITEM_RED_ORB` (never consumed) wakes it:
   `setwildbattle SPECIES_GROUDON, 100`, `BattleSetup_StartLegendaryBattle`,
   `pox_pg_battle_result FLAG_POX_PG_CAUGHT_GROUDON, FLAG_POX_PG_GONE_GROUDON`.

### Flags

| Flag | Meaning |
|---|---|
| `FLAG_POX_PG_ONE_ISLAND_AUTH` | set by the Weather Institute; read by the ferry and MR. STONE |
| `FLAG_POX_PG_CAUGHT_GROUDON` | caught: chamber empty for good, harsh sunlight ends, islanders' second lines |
| `FLAG_POX_PG_GONE_GROUDON` | won / ran: chamber empty until `PoxPostgame_Respawn` |
| `FLAG_POX_GROUDON_RESEARCH` (existing) | MR. STONE has read the orb once |
| `FLAG_TEMP_1`, `FLAG_TEMP_2` (B5F only) | hide the sleeping / the woken GROUDON object |

`FLAG_POX_PG_SPARE_GROUDON_0..2` are unused.

### Maps (all FRLG donor maps and layouts, geometry untouched)

| Map | Now |
|---|---|
| `OneIsland_Frlg`, `OneIsland_Harbor_Frlg` | two townspeople, two signs; BILL and the arrival cutscene removed |
| `OneIsland_House1_Frlg`, `OneIsland_House2_Frlg` | open; the old couple tell the GROUDON legend |
| `OneIsland_PokemonCenter_1F_Frlg` (+ `_2F`, unchanged) | nurse heals, no `setrespawn`; BILL, CELIO and the network-machine plot removed |
| `OneIsland_TreasureBeach_Frlg` | swimmer removed, beachcomber kept, hidden items kept (real flags) |
| `OneIsland_KindleRoad_Frlg` | 13 trainers and 3 item balls removed; rocks and signs kept |
| `OneIsland_KindleRoad_EmberSpa_Frlg` | two bathers; the pool still heals; HM06 man and the rest removed |
| `MtEmber_Exterior_Frlg` | Rockets, 3 trainers, move tutor, 3 item balls and the password triggers removed; Ruby Path mouth always open; rockfall object at (14,25) seals the summit cave |
| `MtEmber_SummitPath_1F..3F_Frlg`, `MtEmber_Summit_Frlg` | unreachable; MOLTRES object and script removed (Plastic Ox's MOLTRES is `tin_tower.py`'s) |
| `MtEmber_RubyPath_1F/B1F/B2F/B3F/B1F_Stairs/B2F_Stairs_Frlg` | unchanged obstacles; the RUBY script removed |
| `MtEmber_RubyPath_B4F_Frlg` | unchanged (braille alphabet room) |
| `MtEmber_RubyPath_B5F_Frlg` | GROUDON; the braille wall is now a readable inscription about it raising the land |

Item balls on these maps were removed because their FRLG hide flags are `0` in this tree
(`include/constants/flags.h`): they would respawn on every visit.

**Build membership.** These maps were not in the ROM at the shared base: mapjson drops a
non-Hoenn map and an FRLG layout that is not flagged for Emerald, and their tilesets and map
scripts were FRLG-only. `install()` sets `"region": "REGION_HOENN"` on the 22 maps, the module's
`.inc` includes their `scripts.inc` (instead of `data/event_scripts.s`), and
`src/data/tilesets/{headers,metatiles,graphics}.h` define `gTileset_SeviiIslands123`,
`gTileset_MtEmber` and `gTileset_IslandHarbor_Frlg` in the Emerald block. The 21 layouts need
`"include_in_versions": ["emerald"]` in `data/layouts/layouts.json`:
`python3 plastic_ox/alpha/postgame_groudon.py --enable-layouts` (or `postgame_groudon.enable_layouts(read, put)`).

### Environment

- `WEATHER_DROUGHT` on One Island, Treasure Beach, Kindle Road and Mt. Ember's exterior, set in
  ON_TRANSITION while `FLAG_POX_PG_CAUGHT_GROUDON` is clear (`battle_util.c` turns that field weather into sun in battle).
- Wild tables `gPoxPgGroudon*` (`src/data/wild_encounters.json`, inserted after the Dragon's Den
  tables): Lv. 55-68 Gen 1-3 fire, ground and rock species on Treasure Beach, Kindle Road, Mt.
  Ember's exterior and Ruby Path 1F-B3F and both stair rooms. B4F and B5F have none.
- Field moves: Kindle Road needs SURF (SURF KEY and a POKéMON that knows it) twice; Ruby Path B2F
  and B3F need STRENGTH (STRENGTH KEY). No ROCK SMASH rock is on the way. Without either the
  player is stopped on the near side and walks back to the harbor; boulders reset on re-entry.

### Encounter

GROUDON, Lv. 100, engine-generated Gen 3 level-up set: REST, FISSURE, SOLAR BEAM, ERUPTION
No explicit moves are set. No Primal Reversion: `P_PRIMAL_REVERSIONS` is
`FALSE` (`include/config/species_enabled.h`), which compiles the
`FORM_CHANGE_BATTLE_PRIMAL_REVERSION` row out of `sGroudonFormChangeTable`, and the RED ORB is a
key item that cannot be held.

### Limitations

- The Weather Institute scene is Kyogre's; this quest only reads its flag.
- No fly spot, no respawn point and no mart on the island.
- The summit maps stay in the ROM, sealed and empty.
- The rockfall uses the breakable-rock sprite with its own message; ROCK SMASH does nothing to it.
