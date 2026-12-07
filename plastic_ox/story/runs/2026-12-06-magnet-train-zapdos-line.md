# 2026-12-06 — Magnet Train line: New Mauville, Raikou, Zapdos and the Goldenrod cordon

**Scope:** rework the New Mauville key → Raikou → generator → Zapdos → Clear Bell chain into a Magnet Train story; swap the tournament's UUBL and OU prizes.

## Done
- New `plastic_ox/alpha/magnet_train.py` (+ `magnet_train/events.inc`), hooked last in `region_v7.py`.
- New map `SaffronCity_TrainStation_hns` (reuses the Goldenrod station layout) behind Saffron's north door `(17,14)`. The STATIONMASTER gives the NEW MAUVILLE KEY, then the RAIL PASS once the generator runs; gate attendants in both stations ride the train.
- New Mauville starts cold (`VAR_NEW_MAUVILLE_STATE` 2) with RAIKOU, ZAPDOS and the sage. The sage explains the legends are powering the region and battles; the red switch then wakes the generator (state 3) and ZAPDOS flies off.
- Goldenrod: four officers close the Radio Tower / station plaza while ZAPDOS holds the tower; plaza residents stay inside; nearby residents, the station and every Radio Tower NPC (1F–5F) have before / during / after lines. 4F guards open the stairs (`FLAG_POX_RADIO_TOP_OPEN`). Beating ZAPDOS's sage lifts the cordon; a knocked-out ZAPDOS waits on 5F again without one.
- `clear_bell.py`: ZAPDOS shows at state 3 (no Space Center check); new engineer and sage text.
- Items `ITEM_WATERFALL_KEY` (896, unlocks Waterfall like the other field keys) and `ITEM_RAIL_PASS` (897).
- Tournament: UUBL (round 5) now gives the WATERFALL KEY, OU (round 6) the ANCIENT STEEL TABLET. Saves that won round 5 before get the key from MR. POKéMON.
- Story bible "Raikou" and "Zapdos" sections rewritten; location notes for New Mauville, Radio Tower 5F, Saffron, Goldenrod and Mossdeep updated.
- Fixed stale lead-species asserts in `test_clear_bell.py` (Milotic, Salamence) and the Raikou slot check in `test_tournament.py`.

## Verification
- `make pox-build`, `make pox-check-static` (pass; no new generator drift).
- mGBA: `test_magnet_train.py` (new), `test_clear_bell.py`, `test_tournament.py --runtime --downstream`, `test_goldenrod.py`, and test_saffron's city / Dojo / Silph / whiteout walks.

## Follow-ups
- `test_saffron.py`'s `static_checks()` asserts an old Giovanni team and fails on master too.
- `test_goldenrod.py` replays `clear_bell.install`, which stops at Ecruteak's header because `postgame.py` rewraps it later; the test now tolerates that.
