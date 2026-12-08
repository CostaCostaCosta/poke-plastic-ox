---
title: Ruins of Alph Chambers
slug: ruinsofalph-puzzleandrewardchambers-hns
kind: Dungeon
act: 3
stage: "Act III side area — the dig reopens after Cinnabar"
depth: supporting
wiki: ruinsofalph-puzzleandrewardchambers-hns
maps: [RuinsOfAlph_PuzzleAndRewardChambers_hns]
also_maps: [RuinsOfAlph_WordsRoom1_hns, RuinsOfAlph_WordsRoom2_hns, RuinsOfAlph_WordsRoom3_hns, RuinsOfAlph_WordsRoom4_hns]
flags: [FLAG_POX_CAUGHT_REGIROCK, FLAG_POX_CAUGHT_REGICE, FLAG_POX_CAUGHT_REGISTEEL]
trainers: [TRAINER_PLASTIC_OX_REGIROCK_SAGE, TRAINER_PLASTIC_OX_REGICE_SAGE, TRAINER_PLASTIC_OX_REGISTEEL_SAGE]
items: [ITEM_ANCIENT_ROCK_TABLET, ITEM_ANCIENT_ICE_TABLET, ITEM_ANCIENT_STEEL_TABLET]
status: implemented
---

# Ruins of Alph Chambers

## Snapshot

Four brick rooms on one map, each entered from its own door on the dig site. Three have a back wall that opens for one ancient tablet, and behind it a second room where a sage keeps watch beside a Regi. These are the Regis that used to sit in the Route 127 island caves; their tablets, badge gates and caught flags are unchanged. At the top of each back room is a floor hole that drops through a bare Words Room into the hall below (`ruinsofalph-b1f-hns`). The donor's sliding puzzles and their trapdoors, item balls and statue text are gone.

## Plot points

1. **A wall that takes a tablet.** Each chamber's back wall is plain until the player carries its tablet; then the doorway is open when the room loads. North chamber `(21,1)`: `ITEM_ANCIENT_ROCK_TABLET`. South-west `(5,18)`: `ITEM_ANCIENT_STEEL_TABLET`. South-east `(21,18)`: `ITEM_ANCIENT_ICE_TABLET`. Examining the wall describes the hollow, or the open doorway.
2. **The sage decides, not the door.** In the back room the sage and the Regi share one script. Without the tablet, or below the badge gate (5 for Regirock and Regice, 6 for Registeel), the answer is "the ancient power remains sealed". With both, the sage battles; beating the sage earns the catch, and `FLAG_POX_CAUGHT_REGIROCK` / `_REGICE` / `_REGISTEEL` removes both for good and sends the sage home to Ecruteak.
3. **The fourth room is the open one.** The west chamber has the same panel but no Regi. Its back wall `(5,1)` stands open and the floor hole in its back room `(4,36)`/`(5,36)` is the unguarded way down to the hall. It is there so the site is not a checklist.
4. **A Regi rests beside its hole.** The holes in the three Regi rooms (north `(20,36)`/`(21,36)`, south-west `(4,53)`/`(5,53)`, south-east `(20,53)`/`(21,53)`) are solid while the Regi is there and open when the room next loads after that Regi's caught flag is set. Each hole drops into its own Words Room, whose only way on is a second hole into the hall. The drop is one-way; the hall's stair leads back to the dig site.
5. **The panels speak once a tablet is near.** Each Regi chamber's tile panel shows one line of inscription while that chamber's tablet is carried (north: "THE STONE REMEMBERS THE LAND BEFORE MAN."; south-east: "THE ICE PRESERVES THE MEMORY OF THE WORLD."; south-west: "THE METAL CONCEALS THE FIRE BENEATH."). The west panel carries the last line once any tablet is: "WHEN THE THREE GUARDIANS STAND TOGETHER, THE CRIMSON STONE SHALL REVEAL THE ORIGIN OF LAND." This is the Groudon quest's foreshadowing (`plastic_ox/alpha/POSTGAME_LEGENDARIES.md`); reading it is never required.
6. **Must not:** start a sliding puzzle, mention a report or a Pokédex upgrade, or name GROUDON, the RED ORB or MR. STONE on a wall.

## Key interactions

| Interaction | Where | Trigger / state | Current behavior | Target behavior |
| --- | --- | --- | --- | --- |
| Back wall, north | `(21,1)` → back room `(20,43)` | `ITEM_ANCIENT_ROCK_TABLET` held | open doorway on load; sealed text without it | keep |
| Back wall, south-west | `(5,18)` → back room `(4,60)` | `ITEM_ANCIENT_STEEL_TABLET` held | open doorway on load; sealed text without it | keep |
| Back wall, south-east | `(21,18)` → back room `(20,60)` | `ITEM_ANCIENT_ICE_TABLET` held | open doorway on load; sealed text without it | keep |
| Regirock and sage | `(21,37)`, `(20,39)` | tablet + `FLAG_BADGE05_GET` | sage battle `TRAINER_PLASTIC_OX_REGIROCK_SAGE`, then Regirock Lv. 50 | keep |
| Registeel and sage | `(5,54)`, `(4,56)` | tablet + `FLAG_BADGE06_GET` | sage battle `TRAINER_PLASTIC_OX_REGISTEEL_SAGE`, then Registeel Lv. 55 | keep |
| Regice and sage | `(21,54)`, `(20,56)` | tablet + `FLAG_BADGE05_GET` | sage battle `TRAINER_PLASTIC_OX_REGICE_SAGE`, then Regice Lv. 50 | keep |
| West back wall | `(5,1)` → back room `(4,43)` | always | open doorway | keep |
| West floor hole | `(4,36)`/`(5,36)` | always | falls to `RuinsOfAlph_WordsRoom1_hns`, then its hole `(17,14)` to the hall | keep |
| Regi floor holes | north `(20,36)`/`(21,36)`, south-west `(4,53)`/`(5,53)`, south-east `(20,53)`/`(21,53)` | that room's caught flag | solid until caught; then falls to Words Room 4 / 3 / 2 and on to the hall | keep |
| Tile panels | `(20,5)`/`(21,5)`, `(4,5)`/`(5,5)`, `(4,22)`/`(5,22)`, `(20,22)`/`(21,22)` | that chamber's tablet (west: any tablet) | solid; a description without the tablet, the inscription with it; no puzzle | keep |

## Dialogue guidance

- The walls and panels are described the way a careful visitor would: what the surface looks like, what has been done to it. The four inscriptions are the only voice from the stone, in capitals, one line each.
- The sages keep the lines they had on Route 127; "these inscriptions led me here" suits the ruins better than it suited the caves.

## Inspiration

- **Sealed side rooms in real tombs:** a blocked doorway with a recess cut for something that is no longer there.

## Implementation hooks

- Converted map from `plastic_ox/alpha/import_ruins_of_alph.py` (donor `RuinsOfAlph_PuzzleAndRewardChambers_hns`); actors, wall signs and scripts from `plastic_ox/alpha/ruins_of_alph.py` and `plastic_ox/alpha/ruins_of_alph/RuinsOfAlph_PuzzleAndRewardChambers_hns.inc`.
- The battle scripts are unchanged in `plastic_ox/alpha/tournament/events.inc` (`data/scripts/plastic_ox_tournament.inc`); `plastic_ox/alpha/tournament.py` now only clears the Regis out of `DesertRuins`, `IslandCave` and `AncientTomb`.
- Demo checks: `plastic_ox/demo/test_ruins_of_alph.py`; `plastic_ox/demo/test_regi_caves.py` covers the emptied Route 127 caves.

## Open questions

- Should the three tablets be spent when their wall opens, or stay key items as now?
- Resolved 2026-12-08: the four panels carry the guardians' inscriptions.
- A Regi's floor hole opens when the room next loads, not the moment it is caught. Good enough, or should the catch script redraw it?
