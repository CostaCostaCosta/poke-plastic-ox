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

## Deoxys: The Extraterrestrial Signal

Owner files: `plastic_ox/alpha/postgame_deoxys.py` (map patches and
`data/scripts/plastic_ox_postgame_deoxys.inc`), `src/plastic_ox_deoxys.c`
(four specials, declared at the end of `data/specials.inc`), harness
`plastic_ox/demo/test_postgame_deoxys.py`.

### Steps

1. **Foreshadowing (main story).** The Space Center 2F duty scientist
   (`LOCALID_SPACE_CENTER_2F_SCIENTIST`, now standing at `(5,6)`, script
   `Pox_DeoxysScientist`) keeps his fuzzy-satellite-pictures line and adds that
   something pulses on the Center's band every ninety seconds from the
   mountains at Meteor Falls.
2. **Request.** After `FLAG_SYS_GAME_CLEAR` the same scientist asks for a piece
   of the meteorite and says where: the first hall of Meteor Falls, on the high
   ground above the river, in from Route 115. Sets `FLAG_POX_PG_DEOXYS_QUEST`.
3. **Fragment.** `MeteorFalls_1F_1R` `(12,21)`, object
   `LOCALID_POX_METEOR_FRAGMENT` (`OBJ_EVENT_GFX_METEORITE`). It is hidden by
   `FLAG_TEMP_5`, which `PoxDeoxys_FallsOnTransition` clears only when the Hall
   of Fame and QUEST flags are set and the fragment has not been taken. Picking
   it up gives `ITEM_METEORITE` and sets `FLAG_POX_PG_GOT_METEOR_FRAGMENT`.
   The tile is a plain walk from the Route 115 door: no Surf, no other field
   move. Jirachi's chamber (`MeteorFalls_B1F_2R`) is not touched.
4. **Analysis.** Back on 2F the scientist reads the fragment, names Birth
   Island, gives `ITEM_AURORA_TICKET` and only then takes the METEORITE
   (`removeitem`), so a full BAG leaves the player able to try again. Sets
   `FLAG_POX_PG_GOT_AURORA_TICKET`. Afterwards he points at the CAPTAIN on the
   pier south of Lavender Town and hints at the puzzle ("answer it in order and
   waste no steps").
5. **Ferry.** `ferry.py` already lists BIRTH ISLAND for a Champion holding the
   ticket; `PoxPostgame_Dock0` sails back.
6. **Puzzle and battle.** `BirthIsland_Exterior` keeps the Gen III triangle
   (`DoDeoxysRockInteraction`, the eleven touches, the step limits, the palette
   steps, `FLDEFF_DESTROY_DEOXYS_ROCK`, the approach and the cry). The battle is
   `seteventmon SPECIES_DEOXYS_NORMAL, 100`, then `PoxDeoxys_SetWildMoves`,
   `BattleSetup_StartLegendaryBattle` and
   `pox_pg_battle_result FLAG_POX_PG_CAUGHT_DEOXYS, FLAG_POX_PG_GONE_DEOXYS`.
   Won, ran or fled shows the stock "flew away" line.
7. **While it is gone** the scientist says the signal went quiet once before
   and came back the night a Champion entered the Hall of Fame.
8. **Forme rig.** Once `FLAG_POX_PG_CAUGHT_DEOXYS` is set the scientist offers
   his shielded rig (the fragment he kept): NORMAL / ATTACK / DEFENSE / SPEED /
   CANCEL. One DEOXYS in the party is taken automatically; with several the
   party screen (`ChoosePartyMon`) asks which. `PoxDeoxys_ChangeForme` steps
   the engine's own `FORM_CHANGE_ITEM_USE` / `ITEM_METEORITE` cycle
   (`form_change_tables.h`) through `TryFormChange` until the chosen forme is
   reached, so only the species and the recalculated stats change. The fragment
   is handed over, not kept: the METEORITE is in the BAG only between steps 3
   and 4, when the player cannot yet own a DEOXYS, so formes can only be changed
   in the Space Center. The rig is free and unlimited.

### Flags, vars, maps

| | |
|---|---|
| Contract flags | `FLAG_POX_PG_DEOXYS_QUEST`, `_GOT_METEOR_FRAGMENT`, `_GOT_AURORA_TICKET`, `_CAUGHT_DEOXYS`, `_GONE_DEOXYS` |
| Spare flags | `FLAG_POX_PG_SPARE_DEOXYS_0..2`: none used |
| Temp flags | `MeteorFalls_1F_1R`: `FLAG_TEMP_5` (fragment). `BirthIsland_Exterior`: `FLAG_TEMP_1` (DEOXYS, shown only by `addobject`), `FLAG_TEMP_2` (triangle, hidden while CAUGHT or GONE) |
| Vanilla ids still used by the puzzle | `FLAG_DEOXYS_ROCK_COMPLETE` (0x8D4), `VAR_DEOXYS_ROCK_STEP_COUNT` (0x4034), `VAR_DEOXYS_ROCK_LEVEL` (0x4035); all read by `src/field_specials.c`, none shared with a Plastic Ox id |
| Vanilla ids no longer used by a reachable map | `FLAG_BATTLED_DEOXYS`, `FLAG_DEFEATED_DEOXYS`, `FLAG_HIDE_DEOXYS`, `FLAG_HIDE_BIRTH_ISLAND_DEOXYS_TRIANGLE`, `FLAG_MAP_SCRIPT_CHECKED_DEOXYS` |
| Maps | `MossdeepCity_SpaceCenter_2F` (Emerald), `MeteorFalls_1F_1R` (Emerald), `BirthIsland_Harbor` and `BirthIsland_Exterior` (Emerald). The FRLG copies `BirthIsland_*_Frlg` stay unreachable and untouched |

### Encounter

DEOXYS (Normal Forme), Lv. 100, event mon (obeys). The Gen 3 level-up list
would leave HYPER BEAM, COUNTER, EXTREMESPEED and MIRROR COAT at Lv. 100, so the
moves are set explicitly: PSYCHO BOOST, SUPERPOWER, RECOVER, EXTREMESPEED. All
four are Gen 3 level-up moves of DEOXYS's formes.

### Limitations

- The rig changes party DEOXYS only; boxed ones must be withdrawn first.
- Changing forme does not touch moves, as in Gen III.
- `ITEM_METEORITE` still has the engine's bag use (forme change). It cannot
  matter in play, because the item leaves the BAG before the ticket is given.
- The blackout case returns to the last heal location like any other battle.
