# 2026-12-08 — cherrygrovecity-hns (Lugia quest moved to the guide)

- Note: plastic_ox/story/locations/cherrygrovecity-hns.md (plot point 7 and the guide/boy rows added; status unchanged)
- Bible: plastic_ox_story_v7.md "Postgame islands" now has the guide, not Morty, giving the SILVER WING
- Maps: CherrygroveCity_hns (boy's script only; no object moved), no Navel Rock map touched
- Changed: Morty is RAINBOW WING only (no Lugia, bird or SILVER WING lines; leaves the street once
  the RAINBOW WING is given). The Cherrygrove guide gives the SILVER WING + MYSTIC TICKET to a
  Champion with the three birds registered as caught; closing line once LUGIA is caught. Optional
  pointers: OAK's postgame talk, the pier CAPTAIN, the boy at (48,12). Down01 inscription no
  longer says the feather stayed with the sages. The CAPTAIN's Navel Rock line drops "ECRUTEAK's seal".
- Flags: none allocated. 219 (GOT_SILVER_WING) and 220 (GOT_MYSTIC_TICKET) keep id and meaning;
  only who sets them changed, so older saves carry over.
- Generators: postgame.py, postgame_lugia.py, ferry.py, frontier.py, build_story.py (beat() takes
  done=). plastic_ox_story.inc is baselined drift: only the Pox_Cherrygrove block was regenerated.
- Verified: mGBA test_postgame_guide (new), test_postgame_morty, test_postgame_lugia,
  test_postgame_hooh, test_frontier, test_legendary_music, test_story gates
- Still open: no quest-marker icon exists in the engine, so the guide has none; no "SILVER WING is
  glowing" line at LUGIA (the Down01 ladder line is the wing's reaction); the dead
  CherrygroveCity_EventScript_GuideGent label is still in the map's scripts.inc
