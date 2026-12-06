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
     (`FLAG_POX_PG_SPARE_HOOH_1`), reports the count for 0-5 wins, sends the
     player to MORTY outside the sage office at five, points at the ferry and
     Navel Rock once the wing is held, says HO-OH returns after the next Hall
     of Fame when `FLAG_POX_PG_GONE_HO_OH` is set, and has an epilogue once it
     is caught. She never battles and nothing requires talking to her.
   - Main story kept: a pending EEVEE gift is still handed over first, and a
     champion who skipped the optional troupe dance still gets it from NAOKO
     once her own postgame figure is beaten.
3. **MORTY** again: all five WON flags earn the RAINBOW WING (and the MYSTIC
   TICKET if it has not come with the SILVER WING).
4. **Ferry** to Navel Rock (`ferry.py`: Hall of Fame + MYSTIC TICKET), then on
   foot: harbor, exterior, entrance, B1F, fork (all Lugia's, vanilla Emerald
   here), `NavelRock_Up1..Up4`, `NavelRock_Top`. No field move is needed.
5. **`NavelRock_Up1`**: the two tiles beside the ladder ((4,3) and (3,4)) are
   coord events on `VAR_TEMP_1 == 0`. Without `ITEM_RAINBOW_WING` in the BAG the
   player is walked one tile back with a line naming the wing and Ecruteak;
   the SILVER WING and Lugia's flags are never read. With it the triggers
   disarm for the visit; the "wing grows warm" line shows once
   (`FLAG_POX_PG_SPARE_HOOH_0`). Nothing is consumed.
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
`FLAG_POX_PG_SPARE_HOOH_0` = the wing has opened the Up1 ladder (one-time line),
`FLAG_POX_PG_SPARE_HOOH_1` = the mistress has explained the challenge.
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
