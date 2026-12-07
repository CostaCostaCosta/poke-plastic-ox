# 2026-12-07 — Postgame Mew: Dr. Fuji, the last guardian

Scope: `plastic_ox/alpha/POSTGAME_LEGENDARIES.md` ("Mew: Dr. Fuji, the Last Guardian"); notes touched:
`lavender-town.md`, `cinnabarisland-frlg.md`, `route24-hns.md`, `mtsilver-1f-waterfallroom-hns.md`;
story bible postgame table (Mew row).

- Replaces the 2026-12-06 version of the quest. `postgame_mew.py` now owns BLAINE at the Mansion
  door, FUJI's absence from Lavender, DR. FUJI on Faraway Island (`TRAINER_PLASTIC_OX_DR_FUJI`,
  id 1004) and the Cerulean Cave guard. The Mansion B1F records cabinet is removed; the 2F log
  page stays.
- One flag, `FLAG_POX_PG_BEAT_DR_FUJI` (the trainer flag), opens MEW and Cerulean Cave.
  `FLAG_POX_PG_MEW_QUEST` and `FLAG_POX_PG_GOT_MEW_RECORDS` are retired, ids kept.
- Dialogue follows the supplied script, cut to the text box. FUJI keeps Lavender's register (no
  exclamation marks). His island speech says he "left MEW to this island" rather than "brought
  MEW here", so it agrees with the Mansion page (only an eyelash ever left the island).
- The party is the supplied ADV Ubers six, Lv. 70 with LATIAS at 72 (RED's convention).

Verification: `make pox-build`, `make pox-check-static`,
`make pox-check-emu TESTS="test_postgame_mew test_cerulean_cave test_route24_cerulean test_ferry test_lavender test_cinnabar_blaine test_south_isles"`.

Later the same day: the battle pic is FRLG's Fame Checker portrait of MR. FUJI
(`TRAINER_PIC_MR_FUJI_FRLG`) instead of `Gentleman`.

Follow-ups: a line for the gym BLAINE
after the quest; a blackout against MEW and the cut-grass case are still not in the harness.
