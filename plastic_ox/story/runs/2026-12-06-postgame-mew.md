# 2026-12-06 — Postgame Mew: Mr. Fuji's secret

Scope: `plastic_ox/alpha/POSTGAME_LEGENDARIES.md` ("Mew: Mr. Fuji's Secret"); notes touched:
`lavender-town.md`, `cinnabarisland-frlg.md`.

- `plastic_ox/alpha/postgame_mew.py` generates `data/scripts/plastic_ox_postgame_mew.inc` and patches
  FUJI's house, Mansion 2F/B1F and both Faraway Island maps. `src/faraway_island.c` reads the
  contract flags.
- FUJI's postgame lines keep Lavender's register: no exclamation marks, "those men" for Rocket,
  remorse rather than curiosity. Every step names the next place.
- The Mansion page is foreshadowing only: it names MEW, not MEWTWO and not the island.

Verification: `make pox-build`, `make pox-check-static` (only the pre-existing
`audit_trainer_refs` island errors), `plastic_ox/bin/pox-mgba-python plastic_ox/demo/test_postgame_mew.py`
(PASS), `test_lavender.py`, `test_south_isles.py`.

Follow-ups: a blackout against MEW and the cut-grass case are not in the harness.
