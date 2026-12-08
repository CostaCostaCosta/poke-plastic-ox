# 2026-12-08 — oldaletown, ruins of alph, rustboro (Groudon and Soul Dew quests moved)

- Notes: oldaletown.md (footprints man is the SOUL DEW researcher; girl's postgame line),
  ruinsofalph-puzzleandrewardchambers-hns.md (panel inscriptions), ruinsofalph-outside-hns.md
  (copyist row), rustboro-city.md (plot point 6), route119.md (RED ORB step removed),
  fortreecity.md (Birch's pointer)
- Bible: plastic_ox_story_v7.md "Postgame islands" Groudon row; POSTGAME_LEGENDARIES.md Groudon
  steps/flags and a new "Soul Dew" section
- Maps: RustboroCity_DevonCorp_3F (MR. STONE's script label only). No object added or moved; no new map
- Changed: MR. STONE gives the RED ORB to a Champion with REGIROCK, REGICE and REGISTEEL in the
  party together (orb glow, shake); the tournament's final match gives nothing; ONE ISLAND
  needs the orb only (Weather Institute step removed). The OLDALE footprints man gives the SOUL
  DEW for LATIAS and LATIOS in the party together; MR. STONE no longer does. Pointers: Ruins of
  Alph panels and copyist, PROF. BIRCH, the OLDALE girl, the Blackthorn elder's last line
- Flags: none allocated. FLAG_POX_GOT_SOUL_DEW keeps its id and meaning (only who sets it
  changed). The RED ORB's "given" state is the key item in the BAG. FLAG_POX_GROUDON_RESEARCH
  and FLAG_POX_PG_ONE_ISLAND_AUTH are retired in place (ids kept, nothing sets or reads them)
- Generators: tournament/events.inc + tournament.py, ruins_of_alph/*.inc, ferry.py,
  weather_institute.py, postgame_groudon.py, postgame.py (flag comment). plastic_ox_eon.inc,
  OldaleTown/scripts.inc and plastic_ox_professor_starters.inc are hand-written
- Verified: see the PR
- Still open: the tournament's final match needs a replacement prize (PoxTournament_Reward4);
  no quest-marker icon exists in the engine, so neither NPC has one
