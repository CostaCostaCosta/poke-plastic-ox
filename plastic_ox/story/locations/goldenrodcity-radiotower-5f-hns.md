---
title: Goldenrod Radio Tower 5F
slug: goldenrodcity-radiotower-5f-hns
kind: Building
act: 4
stage: "12 — Saffron opens (optional, after New Mauville's generator wakes)"
depth: supporting
wiki: none
maps: [GoldenrodCity_RadioTower_5F_hns]
also_maps: [GoldenrodCity_RadioTower_1F_hns, GoldenrodCity_RadioTower_2F_hns, GoldenrodCity_RadioTower_3F_hns, GoldenrodCity_RadioTower_4F_hns]
flags: [FLAG_POX_CAUGHT_ZAPDOS, FLAG_POX_BEAT_ZAPDOS_SAGE, FLAG_POX_RADIO_TOP_OPEN, FLAG_POX_CAUGHT_SUICUNE, FLAG_POX_RANG_CLEAR_BELL]
trainers: [TRAINER_PLASTIC_OX_ZAPDOS_SAGE]
items: [ITEM_CLEAR_BELL]
status: implemented
---

# Goldenrod Radio Tower 5F

## Snapshot

The director's floor at the top of the Radio Tower: an office on the west side, a studio on the east, and the mast overhead. For most of the game it is a working building with ordinary people in it. The moment New Mauville's generator wakes, Zapdos lands on the mast and settles in the east studio with a sage behind it; the city flickers, the police close the plaza, and the staff shelter inside. The player arrives by Magnet Train inside the cordon (`magnet_train.py`, story bible "Zapdos"). Catching Zapdos earns the CLEAR BELL, which brings Morty up to the Burned Tower door in Ecruteak.

## Plot points

1. **Three phases.** Every NPC on 1F–5F and in the train station reads `PoxTrain_Phase`: 0 before the generator runs (their ordinary jobs), 1 while Zapdos holds the tower (static, sheltering, the glowing mast), 2 once its sage is beaten or it is caught (the day as a story they tell). Scripts are in `plastic_ox/alpha/goldenrod/GoldenrodCity_RadioTower_*F_hns.inc`.
2. **The stairs.** The 4F guards on both 5F staircases (`LOCALID_POX_RADIO_STUDIO_GUARD` `(19,5)`, `LOCALID_POX_RADIO_AERIAL_GUARD` `(29,5)`) refuse in phase 0. In phase 1 they let the player up for the director and set `FLAG_POX_RADIO_TOP_OPEN`, which hides them for good. Phase 2 also opens them, for a save that never came up.
3. **Zapdos and its sage.** ZAPDOS `(27,7)` with its sage `(27,8)`, both on `PoxRadioTower_ZapdosSage` (`pox_legendary_sage`, `TRAINER_PLASTIC_OX_ZAPDOS_SAGE`, Lv 55, ADV OU). Shown while `VAR_NEW_MAUVILLE_STATE == 3` and `FLAG_POX_CAUGHT_ZAPDOS` is clear; the sage hides once `FLAG_POX_BEAT_ZAPDOS_SAGE` is set and goes home to the Ecruteak sage office `(4,8)`. A knocked-out Zapdos waits here again with no cordon outside.
4. **The engineer** `PoxRadioTower_Engineer` `(30,13)`: clean signal (phase 0); the guest in the east studio and the man in robes (phase 1); the bird still under his mast (sage beaten, Zapdos uncaught); then the CLEAR BELL once Zapdos is caught (dug from the transmitter footing; rang on its own the night Zapdos landed; "old Ecruteak work"), and an after line.
5. **Hand-off.** The bell is for Morty, who has waited under the Burned Tower since badge 3 (`plasticox-burnedtowerb1f`). Nobody here names him.

**Must not:** say "convergence"; name Morty, Suicune or Raikou; make the static a Rocket plot (the Radio Tower takeover is not in v7); open the roof, since there is no roof map.

## Key interactions

| Interaction | Where | Trigger / state | Behavior |
| --- | --- | --- | --- |
| Engineer | `(30,13)` `PoxRadioTower_Engineer` | `VAR_NEW_MAUVILLE_STATE`, `FLAG_POX_BEAT_ZAPDOS_SAGE`, `FLAG_POX_CAUGHT_ZAPDOS`, `checkitem ITEM_CLEAR_BELL` | four lines; gives the CLEAR BELL once Zapdos is caught |
| Zapdos sage | `(27,8)`, ZAPDOS `(27,7)` `PoxRadioTower_ZapdosSage` | shown by the on-transition script | sage battle, then reward capture; `FLAG_POX_CAUGHT_ZAPDOS` |
| Director / producer / visitor | `(11,9)`, `(29,5)`, `(20,12)` | `PoxTrain_Phase` | three lines each; the director asks the player for help in phase 1 |
| 4F stair guards | `(19,5)`, `(29,5)` on 4F | `PoxTrain_Phase` | step aside in phases 1–2 and set `FLAG_POX_RADIO_TOP_OPEN` |
| Sage office | `EcruteakCity_SageOffice2_hns` `(4,8)` | `FLAG_POX_BEAT_ZAPDOS_SAGE` | the Zapdos sage is home and counts toward five |

## Dialogue guidance

- **Staff** are proud, tired professionals. Before: their small jobs. During: frightened but funny, sheltering, nobody on the air. After: the day turned into a story they tell.
- **The engineer** stays dry and technical; **the director** is formal and asks for help once.
- **Do not:** say "convergence"; explain why Zapdos chose the tower beyond "the tallest wire".

## Inspiration

- **Lightning strikes on broadcast masts:** off-air nights, scorched gear, meters reading full with nothing plugged in. It becomes the static and the warm cables.
- **Police cordons around a storm-damaged block:** worried officers, residents kept indoors, one way in. It becomes the plaza line.

## Implementation hooks

- Harnesses: `plastic_ox/demo/test_magnet_train.py` (cordon, train, stairs, 5F), `plastic_ox/demo/test_clear_bell.py` (5F states, bell, Morty).
- Generators: `plastic_ox/alpha/clear_bell.py` (5F actors and engineer), `plastic_ox/alpha/magnet_train.py` (cordon, train, 4F guard ids), `plastic_ox/alpha/goldenrod.py` (floor NPC scripts).

## Open questions

- No wiki page: the floor is reached only through the tower and has no seam of its own. Should the Radio Tower get one page covering 1F–5F?
