# Postgame legendary quests

Six Lv. 100 legendaries, reached from Lavender's pier after the Hall of Fame.
This file is the shared contract for the feature and its reference document.
The story bible still wins on tone; this adds the island content the bible's
"Postgame — Lavender South Opens" section leaves open.

| Pokémon | Quest | Key item | Ferry destination | Encounter map |
|---|---|---|---|---|
| Deoxys | Space Center signal, Meteor Falls fragment | AURORA TICKET | Birth Island | `BirthIsland_Exterior` |
| Groudon | REGIROCK, REGICE and REGISTEEL shown together to MR. STONE, who gives the RED ORB | RED ORB | One Island | Mt. Ember (Ruby Path) |
| Kyogre | Weather Institute storm, BLUE ORB in Seafoam | BLUE ORB | Five Island | Marine Cave via the Lost Cave entrance |
| Ho-Oh | Beasts caught, five Kimono Girls, Morty | RAINBOW WING + MYSTIC TICKET | Navel Rock | `NavelRock_Top` |
| Lugia | Birds caught, the old guide in Cherrygrove | SILVER WING + MYSTIC TICKET | Navel Rock | `NavelRock_Bottom` |
| Mew | Blaine at the Mansion door, then Dr. Fuji (trainer battle) on the island | OLD SEA MAP | Faraway Island | `FarawayIsland_Interior` |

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
  Fame, with its key item in the BAG (and, for the BLUE ORB, the Institute's
  authorisation flag). Nothing is consumed. Each island's sailor
  (`PoxPostgame_Dock<n>`) sails back to the pier without asking for anything.
  A blackout returns to the last mainland heal location.
- **Maps:** only existing layouts. No new layouts, tilesets or buildings. The
  FRLG donors (One Island, Mt. Ember, Five Island) were in `data/maps` but not in
  the Emerald ROM; their quest modules put them there (`REGION_HOENN`, tileset
  declarations, script labels) and `postgame.install` calls each module's
  `enable_layouts` for `data/layouts/layouts.json`.
- **Fishing:** every reachable map with fishable water needs a rod table
  (`test_fishing.py`). Five Island's are `postgame_kyogre.py`'s; the other islands
  borrow that table through `fishing.py BORROWED`.
- **Orbs:** the RED ORB and BLUE ORB are both key items (the BLUE ORB was upstream's
  holdable item; `src/data/items.h`). `P_PRIMAL_REVERSIONS` is `FALSE`.
- **Dialogue:** no two NPCs share a line; NPCs are citizens, not narrators.

## Ownership

| Area | Owner |
|---|---|
| `postgame.py`, `plastic_ox_postgame.inc`, flags, items, `ferry.py`, `league.py`, `region_v7.py`, `data/event_scripts.s`, Ecruteak city + gym Morty, harbor sailors' `script` field, this file | integration |
| `postgame_<quest>.py` + `data/scripts/plastic_ox_postgame_<quest>.inc` | that quest |
| Space Center, Meteor Falls, Birth Island | Deoxys |
| `tournament.py` (Mr. Stone), One Island, Kindle Road, Mt. Ember | Groudon |
| `weather_institute.py` (the BLUE ORB authorisation), Seafoam, Five Island, Lost Cave entrance, Marine Cave | Kyogre |
| Dance Theater, Kimono trainers (ids 999-1003), `NavelRock_Up1..4`, `NavelRock_Top` | Ho-Oh |
| `NavelRock_Exterior/Entrance/B1F/Fork/Down01..11/Bottom` | Lugia |
| Blaine (Cinnabar), Fuji (Lavender, Faraway Island), Cerulean Cave guard | Mew |

## Morty and the Rainbow Wing

After the Hall of Fame Morty stands at (41,23) in `EcruteakCity_hns`, beside the
sage office door at (39,22), until the RAINBOW WING is handed over; the gym Morty is
away for exactly that long and has an epilogue line afterwards. `PoxPostgame_Morty`
is Ho-Oh's quest only:

- Entei, Raikou and Suicune registered as caught sets `FLAG_POX_PG_KIMONO_CHALLENGE`;
  all five `FLAG_POX_PG_KIMONO_WON_*` then earn the RAINBOW WING.
- The Mystic Ticket comes with whichever wing is first, once: from Morty, or from the
  Cherrygrove guide with the SILVER WING (same `FLAG_POX_PG_GOT_MYSTIC_TICKET`).
- He never mentions Lugia, the SILVER WING or the three birds, and never reads them.
  The SILVER WING is the Cherrygrove guide's (see Lugia below). Until 2026-12-08 Morty
  gave both wings; a save from then that already holds the RAINBOW WING finds him back
  in his gym, and one that holds only his SILVER WING still finds him on the street.

Before the Hall of Fame the gym Morty is untouched (`PoxPostgame_GymMorty` falls
through to `Pox_Morty`). Verified by `plastic_ox/demo/test_postgame_morty.py`.

One Morty at a time: from badge 3 until Suicune is caught (`FLAG_POX_CAUGHT_SUICUNE`)
Morty belongs to the Clear Bell chain (`clear_bell.py`). He waits in
`PlasticOx_BurnedTowerB1F`, or at the Burned Tower door while the player holds the
CLEAR BELL. For that span the street Morty stays hidden.
`PoxPostgame_EcruteakOnTransition` runs first and then chains to
`PoxClearBell_EcruteakOnTransition`. Verified by `test_postgame_morty.py one_morty`.

At Navel Rock the Ho-Oh branch checks `ITEM_RAINBOW_WING` in `NavelRock_Up1` and
the Lugia branch checks `ITEM_SILVER_WING` in `NavelRock_Down01`. Neither edits the fork.
Either wing's MYSTIC TICKET reaches the island; each wing opens only its own ladder.

## Lugia: The Guardian of the Deep

Module `plastic_ox/alpha/postgame_lugia.py`, scripts `data/scripts/plastic_ox_postgame_lugia.inc`
(prefix `PoxPgLugia_`). Harnesses: `plastic_ox/demo/test_postgame_guide.py` (the guide, OAK,
the boy, the CAPTAIN's rumour) and `plastic_ox/demo/test_postgame_lugia.py` (the island).
MORTY has no part in this quest.

**The guide.** The old guide at (57,8) in `CherrygroveCity_hns` is a retired sailor. In his
youth a storm caught his ship off Navel Rock, an enormous white Pokémon rose out of the sea,
the storm passed, and he found a silver feather on deck. He has never known the Pokémon's
name. His opening running-shoes speech (`Pox_Cherrygrove`, `build_story.py`) mentions his
sailing days and nothing else; once the shoes are given, `Pox_Cherrygrove` jumps to
`PoxPgLugia_Guide`, which reads state in this order:

| State | He says / does |
|---|---|
| `FLAG_POX_PG_CAUGHT_LUGIA` | closing line: he finally knows its name |
| `FLAG_POX_PG_GOT_SILVER_WING` | points at Lavender's pier (and retries the MYSTIC TICKET if it did not fit) |
| no `FLAG_SYS_GAME_CLEAR` | a short waiting line; nothing is handed over, whatever is caught |
| Champion, not all of ARTICUNO / ZAPDOS / MOLTRES registered as caught | the short storm story |
| Champion, all three registered as caught | the full story, `giveitem ITEM_SILVER_WING`, the send-off, then the MYSTIC TICKET unless `FLAG_POX_PG_GOT_MYSTIC_TICKET` is set |

The birds are read from the Pokédex (`getcaughtmon`), never from the party or PC. Nothing but
the guide has to be spoken to. No new flag: 219 and 220 are the ones MORTY used to set.

**Pointers (all optional).** `PoxPgLugia_QuestOpen` returns TRUE while the wing is waiting
(Champion, three birds caught, wing not given).

- PROF. OAK (`PoxFrontier_Oak` calls `PoxPgLugia_OakHint` after his S.S. TICKET lines and
  before the starter reward talk): the birds "share a connection with another powerful
  POKéMON" until all three are caught, then the old sailor in CHERRYGROVE CITY; silent once
  the wing is given.
- The boy at (48,12) in Cherrygrove says the old man is talking about the sea again while
  `QuestOpen` is TRUE.
- The pier CAPTAIN (`ferry.py`) mentions NAVEL ROCK and an old sailor from CHERRYGROVE CITY
  before his chart while `QuestOpen` is TRUE.
- There is no quest-marker system in the engine, so there is no icon over the guide.

**Steps**

1. Hall of Fame; ARTICUNO, ZAPDOS and MOLTRES registered as caught.
2. The guide in Cherrygrove hands over the SILVER WING and, unless the RAINBOW WING already
   brought it, the MYSTIC TICKET. The CAPTAIN on Lavender's pier lists NAVEL ROCK while the
   MYSTIC TICKET is in the BAG.
3. Harbor, exterior, entrance, B1F and the fork are walked as in Emerald. No field move is
   needed anywhere on the island.
4. `NavelRock_Down01`: the two tiles beside the ladder down, (4,5) and (5,4), are coordinate
   triggers on `VAR_TEMP_1 == 0`. Without `ITEM_SILVER_WING` in the BAG the player is told
   ONLY THE BEARER OF THE SILVER WING GOES DOWN and walked one step back. With it the trigger
   passes (and disarms for that visit); a line about the wind dropping is shown the first
   time only. The wing is not taken. The RAINBOW WING is not looked at.
5. An inscription on the wall at (4,2) of the same room is the lore touch: LUGIA left its
   tower in Ecruteak for the sea, the three birds answer to it, and it let one feather fall
   on the water.
6. Eleven ladder rooms down to `NavelRock_Bottom`: the original Emerald scene (two tremors,
   the cry), then LUGIA at Lv. 100 through `BattleSetup_StartLegendaryBattle` and
   `pox_pg_battle_result`. Won, ran or fled: LUGIA dives, one closing line, GONE is set.
   Caught: CAUGHT is set. A blackout sets neither and returns to the mainland.

**Flags**

| Flag | Meaning |
|---|---|
| `FLAG_POX_PG_GOT_SILVER_WING` | set by the Cherrygrove guide (saves from before 2026-12-08: by MORTY; same id, same meaning) |
| `FLAG_POX_PG_GOT_MYSTIC_TICKET` | set with the first wing, by the guide or by MORTY |
| `FLAG_POX_PG_CAUGHT_LUGIA` / `FLAG_POX_PG_GONE_LUGIA` | contract outcome flags |
| `FLAG_POX_PG_NAVEL_DESCENT_OPENED` | the wind dropped for the SILVER WING in Down01 (one-time line shown) |
| `FLAG_POX_PG_SPARE_LUGIA_1`, `_2` | unused |
| `FLAG_TEMP_1` on `NavelRock_Bottom` | hides LUGIA; set on transition when CAUGHT or GONE |
| `VAR_TEMP_1` on `NavelRock_Down01` | 0 on map load: gate armed; 1 once the wing has passed |

The vanilla `FLAG_ARRIVED_AT_NAVEL_ROCK`, `FLAG_CAUGHT_LUGIA`, `FLAG_DEFEATED_LUGIA` and
`FLAG_HIDE_LUGIA` are no longer referenced by any map on this side of the island.

**Maps** (all Emerald's own Navel Rock, vanilla layouts; the `NavelRock_*_Frlg` copies stay unused)

| Map | Change |
|---|---|
| `CherrygroveCity_hns` | the boy's script calls `PoxPgLugia_QuestOpen`; the guide's object and position are unchanged |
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
- The guide's SILVER WING speech does not show a "glowing" line at LUGIA itself; the wing's
  reaction is the existing one-time line at the Down01 ladder (it goes cold as the wind drops).
- A save in which MORTY had already handed over the SILVER WING keeps it: the guide sees
  flag 219 and goes straight to his after-line.
- The gate reads the BAG, so a save that somehow holds the SILVER WING without the GOT flag
  still gets down. Key items cannot be tossed or stored, so the reverse cannot happen.

## Mew: Dr. Fuji, the Last Guardian

Source: `plastic_ox/alpha/postgame_mew.py` (scripts in `data/scripts/plastic_ox_postgame_mew.inc`,
prefix `PoxPgMew_`; party in `plastic_ox/alpha/postgame_mew/trainers.party`), `src/faraway_island.c`.
Harness: `plastic_ox/demo/test_postgame_mew.py`. This replaces the first version of the quest
(FUJI confides, Mansion records, map from FUJI), which shipped on 2026-12-06.

The line is also the gate on Cerulean Cave: **DR. FUJI beaten → Cerulean Cave open → RED beaten →
MEWTWO**. Catching MEW is never required.

| Step | Where | State | What happens |
|---|---|---|---|
| 0. Foreshadowing | Pokémon Mansion 2F, station log `(6,31)` | always (main story) | After the typed log, one folded page in FUJI's hand: an eyelash from an uncharted island, MEW "would not be stored", the house tried to build one, "the second one … left by the roof". |
| 1. Breadcrumb (optional) | Cerulean Cave mouth, `CeruleanCity_Frlg` `(1,13)`, `PoxPgMew_CaveGuard` | Hall of Fame, DR. FUJI not beaten | The guard no longer leaves at the Hall of Fame. He congratulates the Champion, says a former researcher had the cave restricted and points at BLAINE on CINNABAR. Before the Hall of Fame he keeps his old line. |
| 2. BLAINE and the map | `CinnabarIsland_Frlg` `(9,4)`, beside the Mansion door, `PoxPgMew_Blaine` | Hall of Fame + `FLAG_BADGE05_GET`, DR. FUJI not beaten | BLAINE stands outside the Mansion (and is away from his gym for exactly that long). He and FUJI studied MEW here on GIOVANNI's money and made MEWTWO; FUJI asked him to pass on the OLD SEA MAP. `ITEM_OLD_SEA_MAP`, `FLAG_POX_PG_GOT_OLD_SEA_MAP`, once; a full pocket leaves the flag unset. Afterwards he sends the player to LAVENDER. |
| 3. FUJI is gone | FUJI's house, Lavender | map given, DR. FUJI not beaten | `PoxPgMew_HouseOnTransition` hides FUJI. The girl says he left restless for "one last" visit; the youngster says he chartered a boat south of town. Neither names MEW, the island or a battle. |
| 4. The ferry | `PlasticOx_Harbor` | Hall of Fame + map in the BAG | `ferry.py` lists FARAWAY ISLAND; the CAPTAIN recognises the chart ("an elderly gentleman … these very same coordinates"). Arrival `MAP_FARAWAY_ISLAND_ENTRANCE` (13,38). `PoxPostgame_Dock2` sails back at any time. The map is never taken. Once DR. FUJI is beaten the CAPTAIN uses his ordinary line. |
| 5. DR. FUJI | `FarawayIsland_Entrance` `(22,9)`, `PoxPgMew_DrFuji` | DR. FUJI not beaten | He stands on the one tile that leads to the forest mouth `(22,7)`. First talk: his history, MEWTWO in Cerulean Cave, his request to the League, his old companions (`FLAG_POX_PG_FUJI_MET`); then `trainerbattle_no_intro TRAINER_PLASTIC_OX_DR_FUJI`. A loss whites out and changes nothing; on the next visit he gives one short line and battles again. A win sets `FLAG_POX_PG_BEAT_DR_FUJI`, he gives his closing speech and leaves (fade, `removeobject`). |
| 6. MEW | `FarawayIsland_Interior` | DR. FUJI beaten, neither CAUGHT nor GONE | Emerald's hide-and-seek, unchanged: the opening scene, MEW fleeing through the grass, `seteventmon SPECIES_MEW, 100`, `BattleSetup_StartLegendaryBattle`, then `pox_pg_battle_result`. Before DR. FUJI is beaten MEW's object stays hidden even if the player were placed inside. |
| 7. Cerulean Cave | `CeruleanCity_Frlg` | DR. FUJI beaten | `CeruleanCity_OnTransition` moves the guard to `(2,13)`. He has word from DR. FUJI, mentions a young man in a red cap, and the mouth `(1,12)` is open. RED and MEWTWO (`MtSilver_SummitDay_hns`) are unchanged. |
| 8. Home | FUJI's house | DR. FUJI beaten | FUJI is back (`PoxPgMew_Fuji`): the island, peace, the League informed. With MEW in the party he greets it; if MEW got away he adds the Hall of Fame hint. The girl and the youngster say he is home. BLAINE is back in his gym with his usual lines. |

### DR. FUJI (superboss)

`TRAINER_PLASTIC_OX_DR_FUJI` = 1004, name `DR. FUJI`, class `{PKMN} TRAINER`, pic `Mr Fuji Frlg`
(`graphics/trainers/front_pics/mr_fuji_frlg.png`: FireRed/LeafGreen's 64x64 Fame Checker portrait of
MR. FUJI, from pret/pokefirered `graphics/fame_checker/mr_fuji.png`), AI `Basic Trainer / Smart Switching / PP Stall Prevention` under the
metamon trainer AI like every other trainer battle. Battle music: MEW's theme (`MUS_VS_MEW`)
through `GetTrainerLegendarySpecies`, the way RED plays MEWTWO's. Singles, ADV Ubers:

| Pokémon | Item | Nature / EVs | Moves |
|---|---|---|---|
| Groudon (Lv. 70) | Leftovers | Impish, 252 HP / 4 Def / 252 SpD | Earthquake, Hidden Power (Ghost), Rest, Bulk Up |
| Lugia (Lv. 70) | Leftovers | Bold, 252 HP / 52 Def / 204 Spe, 0 Atk IV | Toxic, Reflect, Recover, Whirlwind |
| Ho-Oh (Lv. 70) | Leftovers | Sassy, 252 HP / 124 Def / 132 SpD | Sacred Fire, Toxic, Recover, Shadow Ball |
| Blissey (Lv. 70) | Leftovers | Calm, 252 Def / 112 SpD / 144 Spe, 0 Atk IV | Toxic, Light Screen, Soft-Boiled, Aromatherapy |
| Forretress (Lv. 70) | Leftovers | Impish, 252 HP / 4 Def / 252 SpD | Hidden Power (Fire), Explosion, Rapid Spin, Spikes |
| Latias (Lv. 72) | Soul Dew | Timid, 252 HP / 116 SpD / 140 Spe, 0 Atk IV | Dragon Claw, Roar, Recover, Calm Mind |

Levels follow RED (70, ace 72); as with every trainer, the engine raises them to the player's
highest level when that is higher (`src/battle_main.c`). Hidden Power types come from the IVs
(Groudon 30 Def / 30 SpD, Forretress 30 Atk / 30 SpA / 30 Spe).

### Flags

- `FLAG_POX_PG_GOT_OLD_SEA_MAP`: BLAINE handed the map over. FUJI is away from Lavender from
  here until he is beaten.
- `FLAG_POX_PG_BEAT_DR_FUJI` (`POX_EXT_FLAGS_START + 239`): the trainer flag of ID 1004
  (`TRAINER_FLAG` in `include/constants/flags.h`), so the battle sets it. It alone opens MEW and
  Cerulean Cave, brings FUJI home and sends BLAINE back to his gym.
- `FLAG_POX_PG_FUJI_MET` (+240): the long speech has been heard; only shortens a rematch.
- `FLAG_POX_PG_CAUGHT_MEW`, `FLAG_POX_PG_GONE_MEW`: the contract flags, unchanged.
- `FLAG_POX_PG_MEW_QUEST` (+221) and `FLAG_POX_PG_GOT_MEW_RECORDS` (+222) are retired: old saves
  may carry them, nothing reads them, do not reuse the ids. `FLAG_POX_PG_SPARE_MEW_2` is unused.
- Temp flags, set on map transition: `FLAG_TEMP_1` hides MEW (interior), `FLAG_TEMP_2` hides the
  Mansion BLAINE (Cinnabar) and the island FUJI (entrance), `FLAG_TEMP_3` hides the gym BLAINE.

FUJI is never in two places: the house object hides from the map until the win, and the island
object hides from the win on.

Saves from the first version: a save that already holds the map (from FUJI) finds FUJI on the
island; one that already caught MEW still has to beat him for Cerulean Cave; one that was
mid-quest gets the map from BLAINE.

Outcomes with MEW on Faraway Island:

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
maps and layouts (no encounter tables); the entrance gains one object (FUJI) and its sign reads
as the notice FUJI left. No map is new.

Encounter: MEW Lv. 100 from `seteventmon` (fateful-encounter bit set, so it obeys). The engine's
Lv. 100 moveset from the RSE learnset is MEGA PUNCH, METRONOME, PSYCHIC, ANCIENTPOWER (read from
RAM by the harness): all Gen 3-legal, so no explicit moves are set.

Limitations and deviations:

- BLAINE waits at the Mansion only for a Champion who holds his badge; without it he stays in
  his gym and the quest cannot start.
- While FUJI stands on `(22,9)` the cloud-weather trigger on that tile cannot fire; the two
  triggers further down the path still do.
- FUJI leaves the island as soon as he is beaten (fade), so he is already home when the player
  gets back; there is no walk-off animation.
- The gym BLAINE has no line of his own about the quest afterwards.
- The harness does not cover a blackout against MEW or the cut-grass case.

## Ho-Oh: The Legend of the Burned Tower

Source: `plastic_ox/alpha/postgame_hooh.py` (scripts in
`data/scripts/plastic_ox_postgame_hooh.inc`, parties in
`plastic_ox/alpha/postgame_hooh/trainers.party`). Harness:
`plastic_ox/demo/test_postgame_hooh.py`.

### Steps

1. **MORTY** (`EcruteakCity_hns` (41,23), integration's `PoxPostgame_Morty`): with
   ENTEI, RAIKOU and SUICUNE registered as caught he sets
   `FLAG_POX_PG_KIMONO_CHALLENGE` and names the Dance Theater.
2. **Dance Theater** (`PlasticOx_DanceTheater`, the build_story room on the HNS
   Ecruteak theater layout; no new object, sprite or tile). The six existing
   Kimono objects run wrapper scripts that fall straight through to their
   build_story scripts unless `FLAG_POX_TRIGGERS_ENABLED`, `FLAG_SYS_GAME_CLEAR`
   and `FLAG_POX_PG_KIMONO_CHALLENGE` are all set.
   - Five dancers, each: yes/no, one single battle (`trainerbattle_no_intro`,
     never line of sight), `FLAG_POX_PG_KIMONO_WON_<EEVEELUTION>` set as the
     next script command after the win, an acknowledging line from then on, no
     rematch. A loss blacks out before the flag and keeps the other wins.
     SAYO (Jolteon, (6,4)), ZUKI (Flareon, (14,4)), NAOKO (Vaporeon, (10,2)),
     KUNI (Espeon, (8,3)), MIKI (Umbreon, (12,3)).
   - The sixth is the troupe's mistress by the door ((5,15), the old woman who
     gives the EEVEE and already speaks of "my five girls"). She explains
     HO-OH, the tower and the five figures once
     (`FLAG_POX_PG_KIMONO_BRIEFED`), reports the count for 0-5 wins, sends the
     player to MORTY outside the sage office at five, points at the ferry and
     Navel Rock once the wing is held, says HO-OH returns after the next Hall
     of Fame when `FLAG_POX_PG_GONE_HO_OH` is set, and has an epilogue once it
     is caught. She never battles and nothing requires talking to her.
   - Main story kept: a pending EEVEE gift is still handed over first, and a
     champion who skipped the optional troupe dance still gets it from NAOKO
     once her own postgame figure is beaten.
3. **MORTY** again: all five WON flags earn the RAINBOW WING (and the MYSTIC
   TICKET if the Cherrygrove guide's SILVER WING has not brought it already).
4. **Ferry** to Navel Rock (`ferry.py`: Hall of Fame + MYSTIC TICKET), then on
   foot: harbor, exterior, entrance, B1F, fork (all Lugia's, vanilla Emerald
   here), `NavelRock_Up1..Up4`, `NavelRock_Top`. No field move is needed.
5. **`NavelRock_Up1`**: the two tiles beside the ladder ((4,3) and (3,4)) are
   coord events on `VAR_TEMP_1 == 0`. Without `ITEM_RAINBOW_WING` in the BAG the
   player is walked one tile back with a line naming the wing and Ecruteak;
   the SILVER WING and Lugia's flags are never read. With it the triggers
   disarm for the visit; the "wing grows warm" line shows once
   (`FLAG_POX_PG_NAVEL_SUMMIT_OPENED`). Nothing is consumed.
6. **`NavelRock_Top`**: the Emerald descent scene unchanged (trigger at (12,10)),
   then `setwildbattle SPECIES_HO_OH, 100`, `createmon` to pin the moves,
   `BattleSetup_StartLegendaryBattle`, `pox_pg_battle_result`. HO-OH's object is
   hidden by `FLAG_TEMP_1` and the trigger disarmed in ON_TRANSITION whenever
   CAUGHT or GONE is set. Won/ran: it flies off with a line saying when it
   returns. The vanilla `FLAG_CAUGHT_HO_OH`/`FLAG_DEFEATED_HO_OH`/`FLAG_HIDE_HO_OH`
   are no longer referenced. The hidden SACRED ASH on the path is kept.

### Flags

`FLAG_POX_PG_KIMONO_CHALLENGE`, `FLAG_POX_PG_GOT_RAINBOW_WING` (MORTY sets),
`FLAG_POX_PG_KIMONO_WON_{JOLTEON,FLAREON,VAPOREON,ESPEON,UMBREON}`,
`FLAG_POX_PG_CAUGHT_HO_OH`, `FLAG_POX_PG_GONE_HO_OH`. Spares used:
`FLAG_POX_PG_NAVEL_SUMMIT_OPENED` = the wing has opened the Up1 ladder (one-time line),
`FLAG_POX_PG_KIMONO_BRIEFED` = the mistress has explained the challenge.
`FLAG_POX_PG_SPARE_HOOH_2` is unused. Trainer ids 999-1003 fall in the
`POX_KANTO_TRAINER_FLAGS` window, so the engine also sets its own win flags;
the scripts read only the WON flags above.

### Maps

| Map | Source | Change |
|---|---|---|
| `PlasticOx_DanceTheater` | build_story room on `LAYOUT_ECRUTEAK_CITY_THEATER_HNS` (Heart & Soul) | six object `script` fields |
| `NavelRock_Up1` | Emerald | two coord events |
| `NavelRock_Up2..Up4` | Emerald | none (they hold nothing but ladders) |
| `NavelRock_Top` | Emerald | `scripts.inc` generated; HO-OH's hide flag is `FLAG_TEMP_1` |

### Encounter

HO-OH, Lv. 100, plain wild legendary battle. The engine's Lv. 100 level-up set
would be Swift / Sacred Fire / AncientPower / Future Sight; Swift is swapped
for Recover (its Lv. 33 Gen 3 level-up move, and part of the original Lv. 70
Navel Rock set), giving **Sacred Fire / Recover / AncientPower / Future
Sight**. All four are Gen 3 level-up moves.

### Kimono teams

Lv. 100, ADV OU, AI `Basic Trainer / Smart Switching / PP Stall Prevention`
(the Champion / tournament round 4 line; metamon drives ordinary single
battles as everywhere else). `ou_base_teams_v2.txt` does not exist in this
repository or its history; the source is
`plastic_ox/frontier/gen3_ou_constructed_225.txt`. Changes common to all five:
Lv. 100, party order (hazard or fastest lead first, the Eeveelution last),
`Hidden Power [X]` written as explicit IVs. The teams sit outside every story
checkpoint (the postgame cap is 64), so they are `KEEP_AS_IS` in
`apply_trainer_teams_v2.py` and their legality is checked by the harness.

| id | Dancer | Source team | Strategy | Changes |
|---|---|---|---|---|
| 999 | SAYO | ADV-OU-CONSTRUCTED-0060 | Sand + Spikes offense: Cloyster, Tyranitar, Gengar, Starmie, Breloom, Jolteon | none (the source already runs Jolteon: Thunderbolt / HP Grass / Substitute / Toxic) |
| 1000 | ZUKI | ADV-OU-CONSTRUCTED-0052 | Triple Choice Band with Magneton trapping: Aerodactyl, Metagross, Swampert, Magneton, Salamence, Flareon | Charizard -> Flareon (Flash Fire, Modest, 252 HP / 252 SpA / 4 SpD, Leftovers: Fire Blast / HP Grass / Wish / Protect). Same special Fire slot; it absorbs the Fire attacks aimed at Metagross and Magneton and passes Wish to the Band users |
| 1001 | NAOKO | ADV-OU-CONSTRUCTED-0204 | Stall with trapping: Forretress, Blissey, Snorlax, Dugtrio, Metagross, Vaporeon | Milotic -> Vaporeon (Water Absorb, Bold, 252 HP / 252 Def / 4 SpD: Surf / Ice Beam / Wish / Protect), the same bulky Water slot; Dugtrio's Substitute -> Aerial Ace (a Choice Band user locked into Substitute does nothing) |
| 1002 | KUNI | ADV-OU-CONSTRUCTED-0109 | Set-up with Baton Pass: Cloyster, Salamence, Swampert, Gyarados, Milotic, Espeon | Starmie -> Espeon (Synchronize, Timid, 4 HP / 252 SpA / 252 Spe: Calm Mind / Psychic / HP Fire / Baton Pass), the fast special slot; Cloyster keeps the team's Rapid Spin |
| 1003 | MIKI | ADV-OU-CONSTRUCTED-0168 | Spikes + Toxic residual damage behind Mean Look: Skarmory, Starmie, Claydol, Breloom, Dugtrio, Umbreon | Snorlax -> Umbreon (Synchronize, Calm, 252 HP / 128 Def / 128 SpD: Mean Look / Toxic / Wish / Protect), the special wall slot; Dugtrio's Substitute -> Aerial Ace |

### Limitations

- Flareon runs Flash Fire: Guts is not a Gen 3 Flareon ability. Wish on
  Vaporeon, Flareon and Umbreon is the Gen 3 event Eevee move.
- The trainer classes are the dancers' existing ones (Cooltrainer, Lady,
  Beauty, Psychic, Hex Maniac), so prize money follows those classes.
- There is no sign at the summit while HO-OH is away; the fly-away line and
  the mistress say it returns after the next Hall of Fame entry.
- Navel Rock has no location note; the Dance Theater row is in
  `plastic_ox/story/locations/ecruteakcity-hns.md`.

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
   With nothing to do he gives the storm's status line (`Pox_WI_PG_BlueStatus`). He no longer
   reads the RED ORB: since 2026-12-08 the Groudon quest runs through MR. STONE alone and
   `FLAG_POX_PG_ONE_ISLAND_AUTH` is retired (never set, never read).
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

## Groudon: The Awakening of the Land

Module `plastic_ox/alpha/postgame_groudon.py` (scripts: `data/scripts/plastic_ox_postgame_groudon.inc`),
MR. STONE's hand-off in `plastic_ox/alpha/tournament/events.inc`, the Ruins of Alph pointers in
`plastic_ox/alpha/ruins_of_alph/`, harnesses `plastic_ox/demo/test_postgame_groudon.py` (the island)
and `plastic_ox/demo/test_groudon_souldew_quests.py` (MR. STONE, the ruins).

### Steps

1. **The legend.** Long ago a people who studied how the land was made found three POKéMON of
   stone, ice and metal that answered a crimson gemstone, feared what the stone could wake, and
   hid the three in what became the RUINS OF ALPH. The stone was lost, found again by an
   expedition, and ended up in MR. STONE's collection, unidentified. The game tells it in pieces:
   - each Regi chamber's tile panel shows one line while that chamber's tablet is carried
     (ROCK: "THE STONE REMEMBERS THE LAND BEFORE MAN." ICE: "THE ICE PRESERVES THE MEMORY OF THE
     WORLD." STEEL: "THE METAL CONCEALS THE FIRE BENEATH."); the west chamber's panel carries
     the last line once any tablet is ("WHEN THE THREE GUARDIANS STAND TOGETHER, THE CRIMSON
     STONE SHALL REVEAL THE ORIGIN OF LAND.");
   - the research centre's epigrapher (`PoxRuins_Epigrapher`): carvings she cannot read ->
     the inscriptions and MR. STONE's gemstones (any tablet) -> "take them to MR. STONE in
     RUSTBORO CITY" (all three Regis registered) -> the orb -> GROUDON.
   None of it has to be read or heard. The tournament still gives the tablets; that is unchanged.
2. **MR. STONE** (Devon 3F, `PoxTournament_Stone`). In order: GROUDON caught -> closing line; RED
   ORB in the BAG -> "the ferry captain at LAVENDER TOWN's pier has my letter"; before the Hall of
   Fame -> the hint (or, with a Regi in the party, "not for anyone less than a CHAMPION"); as
   Champion he counts REGIROCK, REGICE and REGISTEEL **in the party** (`checkspecies`):
   none, and not all three registered -> the hint; none, all three registered -> "I cannot
   examine a POKéDEX entry"; one or two -> a present / missing roll-call and "all three at the
   same time"; three -> the stone flares (`DoOrbEffect`, `SE_ORB`, `ShakeCamera`), he names
   GROUDON, MT. EMBER and the RED ORB and gives it (`giveitem ITEM_RED_ORB`).
   The orb is a key item, so "in the BAG" is "already given": a save that got it from the
   tournament's old final prize is never offered a second one. The Regis are not needed again.
3. **The tournament's final match** (`TRAINER_PLASTIC_OX_TOURNAMENT_4`, needs `FLAG_POX_LEAGUE_BILL`)
   keeps its battle and `FLAG_POX_TOURNAMENT_REWARD_4` and gives nothing. A replacement prize
   is an open decision. The Weather Institute has no part in this quest any more.
4. **Ferry.** `ferry.py` lists ONE ISLAND after the Hall of Fame with the orb in the BAG and
   nothing else; arrival `MAP_ONE_ISLAND_HARBOR` (8,5). The harbor sailor (`PoxPostgame_Dock3`) sails back.
5. **One Island -> Kindle Road -> Mt. Ember.** The town's old man names KINDLE ROAD and SURF, the
   Center's hiker and the hiker at the foot of MT. EMBER name the east-face cave (Ruby Path, (42,39)).
6. **Ruby Path** 1F -> B1F -> B2F -> B3F -> B4F -> B5F. GROUDON sleeps on the dais where the RUBY
   sat, `MtEmber_RubyPath_B5F_Frlg` (7,7). `checkitem ITEM_RED_ORB` (never consumed) wakes it
   ("The RED ORB is glowing intensely! The ground begins to tremble…"; no party check):
   `setwildbattle SPECIES_GROUDON, 100`, `BattleSetup_StartLegendaryBattle`,
   `pox_pg_battle_result FLAG_POX_PG_CAUGHT_GROUDON, FLAG_POX_PG_GONE_GROUDON`.

### Flags

| Flag | Meaning |
|---|---|
| `ITEM_RED_ORB` in the BAG | the quest's "orb given" state: a key item, so it never leaves. No flag was added |
| `FLAG_POX_PG_ONE_ISLAND_AUTH` | retired 2026-12-08 (was: set by the Weather Institute). Nothing sets or reads it |
| `FLAG_POX_PG_CAUGHT_GROUDON` | caught: chamber empty for good, harsh sunlight ends, islanders' second lines |
| `FLAG_POX_PG_GONE_GROUDON` | won / ran: chamber empty until `PoxPostgame_Respawn` |
| `FLAG_POX_GROUDON_RESEARCH` | retired 2026-12-08 (was: MR. STONE has read the orb once) |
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

- The tournament's final match (round 4) gives no prize since the RED ORB moved to MR. STONE.
  Its replacement is an open design decision (`PoxTournament_Reward4`).
- No fly spot, no respawn point and no mart on the island.
- The summit maps stay in the ROM, sealed and empty.
- The rockfall uses the breakable-rock sprite with its own message; ROCK SMASH does nothing to it.

## Soul Dew: the Oldale footprint researcher

Not one of the six, and not a way to reach LATIAS or LATIOS: a reward for having both. Scripts in
`data/scripts/plastic_ox_eon.inc` (hand-written), harness `plastic_ox/demo/test_groudon_souldew_quests.py`.

- **Who.** The footprints man in OLDALE (`LOCALID_FOOTPRINTS_MAN`, (8,9)). Until the adventure
  starts he blocks the road as before. Afterwards, before the Hall of Fame, he admits the prints
  were his own and adds that he is now after two POKéMON that turn invisible.
- **Postgame.** He has found a gemstone he thinks belongs to them and speaks by what is in the
  party right then (`checkspecies`, never the Pokédex, nothing remembered between visits):
  neither -> "I need to see both the red and blue ones"; LATIOS only -> "the red one as well";
  LATIAS only -> "the blue one as well"; both -> the gemstone glows (`SE_SHINY`, a white flash),
  he names LATIOS, LATIAS and the SOUL DEW and gives it. He uses colours, not names, until then.
- **State.** `FLAG_POX_GOT_SOUL_DEW` (ext 57, unchanged id), set only after `giveitem` succeeds;
  a full BAG leaves it clear and he keeps the stone. It is the same flag MR. STONE used to set,
  so a save that had the SOUL DEW from him gets the closing line and no second one, wherever
  the item is now. Once set, the closing line wins over every party state.
- **Pointers, all optional and silent once the flag is set:** PROF. BIRCH in FORTREE after his
  starter business (`PoxEon_BirchHint`; a more direct line once both are registered), the girl
  across the square in OLDALE, and the Blackthorn elder's last line in the Eon scene.
- MR. STONE no longer mentions the Eon duo or the SOUL DEW.

## Verification

Run on the integrated branch (`agent/postgame-legendaries`):

- `make pox-build`, `make pox-check-static` (all passed).
- `plastic_ox/demo/test_postgame_{deoxys,groudon,kyogre,hooh,lugia,morty,mew}.py`:
  one harness per questline plus the Morty hub. Each walks its quest in the real
  ROM: locked before the Hall of Fame, every step, the ferry there and back, the
  Lv. 100 encounter, caught / won / ran / blackout, respawn, save and reload.
- Regressions: `test_ferry`, `test_dance_theater`, `test_ecruteak_*`,
  `test_tournament --runtime`, `test_weather_institute`, `test_seafoam`,
  `test_seafoam_puzzle`, `test_lavender`, `test_south_isles`, `test_league`,
  `test_fishing`, `test_story`, `test_dragons_den`, `test_frontier`,
  `test_cinnabar_blaine`.

## Known limitations

- Both wings wait on Suicune for a Champion who has badge 3 but has not caught it
  (see "Morty and the wings").
- `OBJ_EVENT_GFX_MAN_3` is Morty's sprite everywhere in Plastic Ox; there is no
  dedicated Morty overworld sprite.
- The RAINBOW WING and SILVER WING reuse the Pretty Feather icon with two palettes.
- The sixth Kimono NPC is the troupe's mistress (old-woman sprite), not a sixth
  kimono sprite.
- `ou_base_teams_v2.txt` is not in the repository. The Kimono teams come from
  `plastic_ox/frontier/gen3_ou_constructed_225.txt` with one Eeveelution swapped
  into each (see the Ho-Oh section).
- The islands have no fly spot, mart or respawn point: a blackout returns to the
  last mainland heal location.
- Mansion records are a flag, not a BAG item.
