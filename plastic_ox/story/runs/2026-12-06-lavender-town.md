# 2026-12-06 lavender-town (+ saffroncity-hns, route103)

- Lavender's south road: the clerk / fisherman / kid barrier is replaced by a
  sleeping SNORLAX at (14,24) with invisible flanks at (13,24) and (15,24)
  (`PoxFerry_Snorlax`, ferry.py). The POKé FLUTE wakes it for a Lv. 50 wild
  battle; `FLAG_POX_HIDE_LAVENDER_SNORLAX` keeps all three gone.
- SAFFRON: new station busker at (15,16) (`PoxSaffron_Busker`, saffron.py).
  Before `FLAG_SYS_GAME_CLEAR` he talks about the sleeper; afterwards he gives
  `ITEM_POKE_FLUTE` once (`FLAG_POX_GOT_POKE_FLUTE`). Keeps the bible's
  "Lavender south belongs to the postgame".
- Route 103 -> Cinnabar portal and its sign retired (region_v7.py). Lavender's
  road-directions NPC now points at the sea road from Pallet.
- Dialogue: 4 busker lines, 5 SNORLAX lines, pier fisherman rewritten; the
  crew's 5 old lines are gone. audit_npc_dialogue: 0 duplicates.
- Tests: plastic_ox/demo/test_lavender_snorlax.py (new); test_ferry,
  test_frontier, test_region_walk, test_league, test_saffron updated.
