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

## Lugia: The Guardian of the Deep

Module `plastic_ox/alpha/postgame_lugia.py`, scripts `data/scripts/plastic_ox_postgame_lugia.inc`
(prefix `PoxPgLugia_`), harness `plastic_ox/demo/test_postgame_lugia.py`. The MORTY hub is
covered by `plastic_ox/demo/test_postgame_morty.py`.

**Steps**

1. After the Hall of Fame, MORTY stands outside the Ecruteak sage office. With ARTICUNO,
   ZAPDOS and MOLTRES registered as caught he hands over the SILVER WING and, if it has not
   been given with the RAINBOW WING already, the MYSTIC TICKET, and names the deep caves of
   NAVEL ROCK.
2. The CAPTAIN on Lavender's pier lists NAVEL ROCK while the MYSTIC TICKET is in the BAG.
3. Harbor, exterior, entrance, B1F and the fork are walked as in Emerald. No field move is
   needed anywhere on the island.
4. `NavelRock_Down01`: the two tiles beside the ladder down, (4,5) and (5,4), are coordinate
   triggers on `VAR_TEMP_1 == 0`. Without `ITEM_SILVER_WING` in the BAG the player is told
   ONLY THE BEARER OF THE SILVER WING GOES DOWN and walked one step back. With it the trigger
   passes (and disarms for that visit); a line about the wind dropping is shown the first
   time only. The wing is not taken. The RAINBOW WING is not looked at.
5. An inscription on the wall at (4,2) of the same room is the lore touch: LUGIA left its
   tower in Ecruteak for the sea, the three birds answer to it, its feather stayed with the
   sages.
6. Eleven ladder rooms down to `NavelRock_Bottom`: the original Emerald scene (two tremors,
   the cry), then LUGIA at Lv. 100 through `BattleSetup_StartLegendaryBattle` and
   `pox_pg_battle_result`. Won, ran or fled: LUGIA dives, one closing line, GONE is set.
   Caught: CAUGHT is set. A blackout sets neither and returns to the mainland.

**Flags**

| Flag | Meaning |
|---|---|
| `FLAG_POX_PG_GOT_SILVER_WING`, `FLAG_POX_PG_GOT_MYSTIC_TICKET` | set by MORTY (postgame.py) |
| `FLAG_POX_PG_CAUGHT_LUGIA` / `FLAG_POX_PG_GONE_LUGIA` | contract outcome flags |
| `FLAG_POX_PG_SPARE_LUGIA_0` | the wind dropped for the SILVER WING in Down01 (one-time line shown) |
| `FLAG_POX_PG_SPARE_LUGIA_1`, `_2` | unused |
| `FLAG_TEMP_1` on `NavelRock_Bottom` | hides LUGIA; set on transition when CAUGHT or GONE |
| `VAR_TEMP_1` on `NavelRock_Down01` | 0 on map load: gate armed; 1 once the wing has passed |

The vanilla `FLAG_ARRIVED_AT_NAVEL_ROCK`, `FLAG_CAUGHT_LUGIA`, `FLAG_DEFEATED_LUGIA` and
`FLAG_HIDE_LUGIA` are no longer referenced by any map on this side of the island.

**Maps** (all Emerald's own Navel Rock, vanilla layouts; the `NavelRock_*_Frlg` copies stay unused)

| Map | Change |
|---|---|
| `NavelRock_Harbor` | none here (sailor script is postgame.py's `PoxPostgame_Dock1`) |
| `NavelRock_Exterior` | arrival flag script removed |
| `NavelRock_Entrance`, `NavelRock_B1F`, `NavelRock_Fork`, `NavelRock_Down02..Down11` | none: they only hold warps |
| `NavelRock_Down01` | two gate triggers, one inscription |
| `NavelRock_Bottom` | LUGIA's script and hide flag |

There are no wild encounter tables and no trainers on these maps.

**Encounter**: `setwildbattle SPECIES_LUGIA, 100`, then `createmon 1, 0, SPECIES_LUGIA, 100` over
the same slot with 31 IVs (what `setwildbattle` gives) and explicit moves AEROBLAST, HYDRO PUMP,
ANCIENT POWER, RECOVER. All four are Gen 3 LUGIA level-up moves; the generated Lv. 100 set would
have been SWIFT, AEROBLAST, ANCIENT POWER, FUTURE SIGHT.

**Limitations**

- The fork and `NavelRock_Up1` are untouched here: until the Ho-Oh quest's gate lands, the way
  up is open to anyone on the island.
- The closing line after a win or a run does not name the Hall of Fame as the respawn
  condition; it only says LUGIA keeps the deep's own calendar.
- The gate reads the BAG, so a save that somehow holds the SILVER WING without MORTY's flag
  still gets down. Key items cannot be tossed or stored, so the reverse cannot happen.

## Mew: Mr. Fuji's Secret

Source: `plastic_ox/alpha/postgame_mew.py` (scripts in `data/scripts/plastic_ox_postgame_mew.inc`,
prefix `PoxPgMew_`), `src/faraway_island.c`. Harness: `plastic_ox/demo/test_postgame_mew.py`.

| Step | Where | State | What happens |
|---|---|---|---|
| 0. Foreshadowing | Pokémon Mansion 2F, station log `(6,31)` | always (main story) | After the typed log, one folded page in FUJI's hand: an eyelash from an uncharted island, MEW "would not be stored", the house tried to build one, "the second one … left by the roof". MEWTWO is not named; the summit encounter stays unexplained. |
| 1. FUJI confides | FUJI's house, Lavender `(3,3)`, `PoxPgMew_Fuji` | `FLAG_SYS_GAME_CLEAR` and `FLAG_POX_GIFT_FUJI` | Remorse, the island nobody charts, and a request: bring his last records from the Mansion basement (north-wall cabinet in the FILE 3 room). Sets `FLAG_POX_PG_MEW_QUEST`. Talking again repeats the directions. Before the Hall of Fame, or while the EEVEE is still owed, the object runs lavender.py's `PoxLavender_HouseFuji` unchanged. |
| 2. The records | Pokémon Mansion B1F, cabinet `(18,23)`, `PoxPgMew_Records` | `FLAG_POX_PG_MEW_QUEST` | Silent before the quest. Then the nailed drawer gives FUJI's notebooks once: `FLAG_POX_PG_GOT_MEW_RECORDS` (a flag, no item) and "MR. FUJI is waiting … in LAVENDER TOWN". Empty afterwards. |
| 3. The map | FUJI's house | `FLAG_POX_PG_GOT_MEW_RECORDS` | Closure for the Mansion story (he burns the notes), then `ITEM_OLD_SEA_MAP` and `FLAG_POX_PG_GOT_OLD_SEA_MAP`; he points at the CAPTAIN on the pier. A full KEY ITEMS pocket leaves the flag unset, so he offers it again. |
| 4. The ferry | `PlasticOx_Harbor` | Hall of Fame + map in the BAG | `ferry.py` lists FARAWAY ISLAND; arrival `MAP_FARAWAY_ISLAND_ENTRANCE` (13,38). `PoxPostgame_Dock2` sails back. |
| 5. MEW | `FarawayIsland_Interior` | neither CAUGHT nor GONE | Emerald's hide-and-seek, unchanged: the opening scene, MEW fleeing through the grass, `seteventmon SPECIES_MEW, 100`, `BattleSetup_StartLegendaryBattle`, then `pox_pg_battle_result`. |
| 6. Afterwards | FUJI's house | map given | One line each: MEW not met yet (pier, tall grass), GONE (stand in the HALL OF FAME again), CAUGHT. |

Flags: `FLAG_POX_PG_MEW_QUEST`, `FLAG_POX_PG_GOT_MEW_RECORDS`, `FLAG_POX_PG_GOT_OLD_SEA_MAP`,
`FLAG_POX_PG_CAUGHT_MEW`, `FLAG_POX_PG_GONE_MEW`. `FLAG_POX_PG_SPARE_MEW_0..2` are unused.
`FLAG_TEMP_1` is MEW's hide flag on the interior map (set on transition, cleared when MEW is
available; also set by `removeobject` and when MEW's grass is cut).

Outcomes on Faraway Island:

- caught: `FLAG_POX_PG_CAUGHT_MEW`, MEW removed, never returns;
- beaten, the player ran, or MEW left the battle itself: `FLAG_POX_PG_GONE_MEW`, "The MEW flew
  away!", absent until `PoxPostgame_Respawn`. (Emerald let a player who ran walk back in at once;
  the contract's GONE rule replaces that.);
- blackout: neither flag, MEW is there on the next visit;
- cutting the grass MEW stands in: "The feeling of being watched faded…", hidden for this visit
  only (`FLAG_TEMP_1`), neither flag.

Vanilla `FLAG_CAUGHT_MEW`, `FLAG_DEFEATED_MEW`, `FLAG_HIDE_MEW` and
`FLAG_ARRIVED_ON_FARAWAY_ISLAND` are no longer read or written by the two maps or by
`src/faraway_island.c`. `VAR_FARAWAY_ISLAND_STEP_COUNTER` (vanilla save var 0x403A) still drives
the hide-and-seek.

Maps and provenance: `FarawayIsland_Entrance` and `FarawayIsland_Interior` are Emerald's own
maps and layouts (no encounter tables). The entrance sign now reads as the notice FUJI left.
`PokemonMansion_2F_Frlg` / `PokemonMansion_B1F_Frlg` and
`LavenderTown_VolunteerPokemonHouse_Frlg` are the FRLG maps already in use; they gain one
bg event (the cabinet) and two repointed scripts.

Encounter: MEW Lv. 100 from `seteventmon` (fateful-encounter bit set, so it obeys). The engine's
Lv. 100 moveset from the RSE learnset is MEGA PUNCH, METRONOME, PSYCHIC, ANCIENTPOWER (read from
RAM by the harness): all Gen 3-legal, so no explicit moves are set.

Getting back into the Mansion: the SECRET KEY is a key item and still opens the front door at
Cinnabar `(8,3)` (FLY or SURF there). With the switches unpressed the way down is 1F stairs,
2F stairs `(9,3)`, the 3F statue, the hole at `(18..20,18)`, then the B1F stairs; with them
pressed it is the 2F statue first. The 1F back door leads out.

Limitations: the records are a flag, not an item, so nothing shows in the BAG between the
Mansion and Lavender (FUJI and the cabinet both say where things stand). The quest waits for
`FLAG_POX_GIFT_FUJI`: a Champion who never took the EEVEE gets that conversation first. The
harness does not cover a blackout against MEW or the cut-grass case.
