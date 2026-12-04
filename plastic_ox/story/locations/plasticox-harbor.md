---
title: Lavender Harbor
slug: plasticox-harbor
kind: Route
act: 6
stage: "Postgame — Lavender South Opens"
depth: supporting
wiki: plasticox-harbor
maps: [PlasticOx_Harbor]
flags: [FLAG_POX_SS_TICKET, FLAG_POX_TRIGGERS_ENABLED]
items: [ITEM_SS_TICKET]
status: implemented
---

# Lavender Harbor

## Snapshot

The end of Lavender's south road: five more rows of the same rock cutting, then
the cliff stops at a rock-rimmed shore and a wooden pier runs out over open
water to a landing where the ferry is tied up. One CAPTAIN, one fisherman, one
boat. It is the postgame's front door and deliberately the plainest place in
the region — after the League there is nothing left to explain, only somewhere
to go.

It is reached on foot. `PlasticOx_Harbor` hangs below `LavenderTown_hns` on an
ordinary map connection (offset 0, the road is columns 13–15 on both maps), so
the walk down from town has no fade, no door and no sign.

## Plot points

1. **Champion-only, by people rather than by portal.** Until OAK hands over the
   S.S. TICKET (`FLAG_POX_SS_TICKET`, `plastic_ox/alpha/frontier.py`) the clerk,
   the fisherman and the kid stand across the road in Lavender at
   `(13..15,24)`. With the ticket the clerk and the kid step to either side of
   the road mouth and the fisherman goes back to the pier.
2. **The CAPTAIN is the whole ferry service.** He stands on the landing at
   `(14,11)`, checks `ITEM_SS_TICKET`, and asks where to. Today his chart has
   one run, the BATTLE FRONTIER; `DESTINATIONS` in `plastic_ox/alpha/ferry.py`
   is the list to extend for the postgame islands.
3. **Boarding is acted out.** The CAPTAIN goes aboard, the player walks over his
   spot to the gangway (from the north, west or east side), the ferry sails east
   and the player lands on the Frontier's dock at `(19,67)`. Coming back, the
   player steps off at `(14,10)` facing him.
4. **Reveal-ladder step 18 is a departure, not a scene.** Nobody here mentions
   the League, the roads, or what the player did. The harbor's job is to make
   leaving feel ordinary.

**Must not:** open before the S.S. TICKET; explain why the ferry stopped or why
it runs again; name Bill, Silph or the system; put a trainer or an item on the
pier; turn the CAPTAIN into a guide to the Frontier.

## Key interactions

| Interaction | Where | Trigger / state | Behavior |
| --- | --- | --- | --- |
| Road from Lavender | north edge, columns 13–15 | map connection | walk in and out; the seam is rock and road on both sides |
| CAPTAIN | `(14,11)` `PoxFerry_Captain` | `ITEM_SS_TICKET` (skipped when `FLAG_POX_TRIGGERS_ENABLED` is unset) | no ticket: "No ticket, no gangway."; ticket: "Where are you bound?" then BATTLE FRONTIER / STAY ASHORE |
| Sailing | landing `(12..16,10..12)`, ferry object at `(15,14)` | BATTLE FRONTIER chosen | CAPTAIN boards, player follows, ferry leaves, warp to `MAP_BATTLE_FRONTIER_OUTSIDE_WEST` `(19,67)` |
| Pier fisherman | `(12,10)` `PoxFerry_PierFisherman` | always | back where he belongs; fish the west side |
| Water | cove `(7..25,6..18)` | Surf / rods | surfable and fishable (`gPoxOUHarbor` rods); sea rocks close the cove, the ferry's berth is solid |

## Dialogue guidance

- **The CAPTAIN** is short, dry and unhurried. He talks about tide, gangways and
  charts, never about destinations' contents. He says "she" for the boat.
- **The fisherman** is the same man who complained at the barrier. Give him the
  small victory and a practical tip, nothing more.
- Exclamation marks stay in Lavender's register: none.

> CAPTAIN: No ticket, no gangway. That's the whole of the rule.

> CAPTAIN: Then she stays tied up. The tide's in no hurry and neither am I.

> FISHERMAN: Cast off the west side. The ferry scares everything on the east.

- **Do not:** have the CAPTAIN praise the Champion, describe the Frontier's
  houses, or hint at islands that are not on his chart yet.

## Inspiration

- **A working ferry slip on a small island line**: one boat, one man who is
  ticket office, deckhand and master, and a timetable everybody knows by heart.
- **Vermilion's pier in Gold and Silver**: a long plank walk with the sea on
  both sides and the ship waiting at the end. The walk is the cutscene.

## Implementation hooks

- Wiki page: `plasticox-harbor.html`.
- Generators: `plastic_ox/alpha/ferry.py` (map events, scripts, Lavender's
  connection and crew, the Frontier dock) and
  `plastic_ox/alpha/build_harbor_pier.py` (the 38×26 layout; Kanto general
  primary tiles only, so it shares Lavender's tilesets).
- Scripts: `data/scripts/plastic_ox_ferry.inc` (generated).
- Old saves: `PlasticOx_Harbor` used to be an indoor terminal entered by two
  coordinate portals. It kept its map number; `PoxFerry_MigrateSave`
  (`src/plastic_ox_frontier.c`, save migration version 3) moves a save made in
  the old room to `(14,9)` and swaps OAK's retired FRONTIER INVITE for the
  S.S. TICKET.
- Test: `plastic_ox/demo/test_ferry.py` (the whole trip on foot, both ways, and
  the old-save migration).

## Open questions

- Which islands join the CAPTAIN's chart, and does each need its own pass
  (the way Emerald's event tickets worked) or only the S.S. TICKET?
- The map shares Lavender's map section, so no name banner shows on the pier.
  A LAVENDER HARBOR section needs a region-map entry.
