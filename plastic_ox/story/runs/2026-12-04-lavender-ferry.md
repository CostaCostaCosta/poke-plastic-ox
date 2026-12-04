# 2026-12-04 — lavender-ferry

- Notes: plastic_ox/story/locations/plasticox-harbor.md (new, implemented),
  lavender-town.md, battlefrontier-outsidewest.md
- Maps: LavenderTown_hns, PlasticOx_Harbor, BattleFrontier_OutsideWest,
  BattleFrontier_ReceptionGate
- Changed: the Lavender -> ferry -> Battle Frontier route is walked, not teleported.
  - OAK gives the S.S. TICKET instead of the FRONTIER INVITE; the invite item is removed
    (ITEM id 893 freed). FLAG_POX_FRONTIER_INVITE is renamed FLAG_POX_SS_TICKET, same id.
  - Lavender's coordinate portal at (19,22) and its sign are gone. With the ticket the
    clerk and the kid step to (12,23)/(16,23) and the fisherman moves to the pier; the
    south road crosses a map connection (offset 0) into PlasticOx_Harbor.
  - PlasticOx_Harbor is now an outdoor pier (new 38x26 HNS layout, Kanto general primary
    tiles only) instead of the Slateport terminal room with two floor portals. Same map
    number. The CAPTAIN at (14,11) checks the ticket and offers BATTLE FRONTIER / STAY
    ASHORE; DESTINATIONS in ferry.py is where further islands go.
  - Battle Frontier dock: the portal trigger at (26,66) in front of the Reception Gate
    door (which made the plaza unreachable) and its sign are gone; the ferry is shown
    again; the attendant sails back to Lavender's pier instead of Slateport/Lilycove.
  - Reception Gate: Emerald's FRONTIER PASS hand-out, its guide desk and SCOTT's cameo
    are replaced by a short welcome (no Symbols or points exist for a pass to hold).
  - Save migration version 3 (CB2_ContinueSavedGame -> PoxFerry_MigrateSave): FRONTIER
    INVITE -> S.S. TICKET; a save made in the old terminal resumes on the pier.
- Generators: new plastic_ox/alpha/ferry.py and build_harbor_pier.py; frontier.py and
  region_v7.py edited (the lavender_harbor / harbor_frontier trails are removed).
  LavenderTown_hns/map.json and plastic_ox_region.inc had earlier drift: only this
  change's part was applied. BattleFrontier_OutsideWest/map.json and
  PlasticOx_Harbor/map.json no longer drift (baseline shrunk by two).
- Flags: none new.
- Verified: see the PR's Verification list (test_ferry, test_frontier, test_region_walk
  postgame, test_lavender, test_league, test_fishing, pox-check-static).
- Still open: the pier has no map-name banner of its own; the Reception Gate's facility
  and rules guides and the whole plaza crowd are still vanilla Emerald text.
