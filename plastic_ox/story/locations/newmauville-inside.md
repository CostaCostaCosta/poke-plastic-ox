---
title: New Mauville
slug: newmauville-inside
kind: Building
act: 3
stage: "11 — Mossdeep and the Space Center (optional, after badge 6)"
depth: supporting
wiki: newmauville-inside
maps: [NewMauville_Inside]
flags: [FLAG_POX_CAUGHT_RAIKOU, FLAG_POX_BEAT_RAIKOU_SAGE, FLAG_BADGE06_GET]
trainers: [TRAINER_PLASTIC_OX_RAIKOU_SAGE]
items: [ITEM_NEW_MAUVILLE_KEY]
status: implemented
---

# New Mauville

## Snapshot

A sealed power plant under Route 110 whose generator went cold years ago, and yet the wires leaving it still carry current to every city. Raikou and Zapdos stand beside the dead machine; their charge is what keeps the region's lamps lit. The Magnet Train needs the plant's steady feed, so it is dead. A sage from the Burned Tower keeps watch. It's an optional legendary home after badge 6: earn Raikou's trust, wake the generator, and watch Zapdos leave for Goldenrod (story bible, "Raikou" and "Zapdos"; code in `plastic_ox/alpha/magnet_train.py`).

## Plot points

1. **Key.** `ITEM_NEW_MAUVILLE_KEY` comes from the STATIONMASTER in `SaffronCity_TrainStation_hns` (`PoxTrain_Stationmaster`): Saffron has power, the rails don't, and the line has always drawn from New Mauville. (It used to be the tournament's OU prize; that is now the STEEL tablet.)
2. **Door.** `NewMauville_Entrance` (owned by the `route110` note) opens only with the key and `FLAG_BADGE06_GET`. Without both, `PoxTournament_ResetMauvilleDoor` keeps it shut.
3. **Cold on arrival.** `PoxTrain_MauvilleOnLoad` moves `VAR_NEW_MAUVILLE_STATE` from 1 (door open) to 2 (generator cold) and shows the cold generator tiles; ZAPDOS `(35,6)` stands by RAIKOU `(31,7)` and the sage `(31,6)`.
4. **The sage explains, then battles.** `PoxTournament_Raikou` → `pox_legendary_sage` (`TRAINER_PLASTIC_OX_RAIKOU_SAGE`): the legends are carrying the region's power; lamps forgive a wild current, a magnet train does not; Raikou has carried enough. Beating the sage earns Raikou (Lv.55, guaranteed catch) and sends the sage home to Ecruteak.
5. **Red switch.** `PoxTrain_RedSwitch` (coord trigger `(33,6)`, state 2) is stuck until `FLAG_POX_BEAT_RAIKOU_SAGE`. Then the generator roars to life (state 3), ZAPDOS bursts up the cooling shaft (white flash, thunder) and an uncaught RAIKOU lies down by the humming machine. ZAPDOS now waits on the Goldenrod Radio Tower (`goldenrodcity-radiotower-5f-hns`).
6. **Voltorb and barriers** are vanilla and stay that way.

**Must not:** make Raikou or the generator evidence for the convergence's cause; turn the plant into a Team Rocket or Silph site; name the other beasts' homes.

## Key interactions

| Interaction | Where | Trigger / state | Behavior |
| --- | --- | --- | --- |
| Sage / Raikou | `(31,6)`, `(31,7)` `PoxTournament_Raikou` | badge 6 + key | power explanation, then the sage battle and the capture |
| Zapdos | `(35,6)` `PoxTrain_MauvilleZapdos` | state 2, Zapdos not met on the tower | cry and one line; no battle here |
| Generator | bg events `(32..35,2..4)` `PoxTrain_Generator` | state 3 or not | cold and dusty, cables warm / humming, current on the rail feed |
| Red switch | `(33,6)` `PoxTrain_RedSwitch` | state 2 | stuck before the sage; afterwards wakes the generator and Zapdos leaves |

## Dialogue guidance

- **The sage** is patient and practical, a wildlife keeper who talks about weather and current, not heat and ash.
- Nobody else speaks here. The plant is empty of people on purpose.

## Inspiration

- **Abandoned substations and Chernobyl-era control rooms:** a machine still running with no operators. It becomes the sage's line about the hum.
- **Raikou's lore as the thunder that fell with the tower:** the beast went looking for its own weather. It becomes "looking for a storm".
- **Wildlife living in human ruins** (storks on power pylons, bats in old bunkers): the animal makes a home of what people left behind. It becomes the sage's pride in Raikou's choice.

## Implementation hooks

- Objects `LOCALID_POX_RAIKOU_SAGE` / `LOCALID_POX_RAIKOU` come from `plastic_ox/alpha/tournament.py`; `LOCALID_POX_MAUVILLE_ZAPDOS`, the switch and generator scripts and the map-script headers from `plastic_ox/alpha/magnet_train.py` (scripts in `magnet_train/events.inc`). Edit there, not in `map.json`.
- `VAR_NEW_MAUVILLE_STATE`: 0 sealed, 1 door open, 2 generator cold, 3 generator running.
- Harness: `plastic_ox/demo/test_magnet_train.py`; `test_tournament.py --downstream` covers the door and the Raikou capture.

## Open questions

- Should the sage get a post-catch line here before leaving, or does their appearance in the Ecruteak office cover it?
- Is badge 6 the right gate, given that the Raikou sage's party is Lv.55 and Raikou is Lv.55 (the same as Registeel)?
