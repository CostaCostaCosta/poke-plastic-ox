# Third-party art and music in Plastic Ox

Art and music not made for this project. Record each asset's source here before it ships.

## JESSIE and JAMES (Team Rocket)

| Files | Source |
| --- | --- |
| `graphics/trainers/front_pics/jessie.png`, `graphics/trainers/palettes/jessie.pal` | [Pokemon-Relics-Ultimate](https://github.com/jamesthoward2112-tech/Pokemon-Relics-Ultimate) `graphics/trainers/front_pics/jessie_hns.png`, re-indexed to 16 colours. |
| `graphics/trainers/front_pics/james.png`, `graphics/trainers/palettes/james.pal` | Cropped from the Jessie & James duo portrait in [ROWE-Character-Mode](https://github.com/jbfish00/ROWE-Character-Mode) `graphics/trainers/front_pics/cm_donor_james.png` (columns 36-63, centred on a 64x64 canvas). No solo GBA-style James portrait could be found. |
| `graphics/object_events/pics/people/jessie.png`, `james.png` and `graphics/object_events/palettes/jessie.pal`, `james.pal` | Pokemon-Relics-Ultimate `graphics/object_events/pics/people/rockets/{jessie,james}_hns.png`: nine 16x32 frames, laid out horizontally. |

Pokemon-Relics-Ultimate's `docs/PRL_JESSIE_JAMES_DONOR_CREDITS.md` traces these sprites to the
FireRed hack **Pokémon Team Rocket Jessie & James** by **MrNightology**. It notes that individual
graphic credits and reuse terms were not verified. Neither source repository has a licence file.
Check the terms with the original artists before a public release.

## Ethan and Kris player outfits

| Files | Source |
| --- | --- |
| `graphics/object_events/pics/people/ethan/*.png`, `kris/*.png`, `graphics/object_events/palettes/ethan.pal`, `kris.pal` | [pokehns-expansion](https://github.com/PokemonHnS-Development/pokehns-expansion) `graphics/object_events/pics/people/gold/*_hns.png`, `kris/*_hns.png` and `palettes/{gold,kris}_hns.pal` (checkout `44f50eedef`), re-saved as 4-bit indexed PNGs with the same indices. `acro_bike.png` is cropped to its nine riding frames: the donor's trick frames were blank (Gold) or left-over May art (Kris). The donor's watering and underwater sheets were Brendan/May art and were not imported. |
| `graphics/trainers/front_pics/{ethan,kris}.png`, `graphics/trainers/back_pics/{ethan,kris}.png`, `graphics/trainers/palettes/{ethan,kris}.pal`, `{ethan,kris}_back.pal` | Same repository: `graphics/trainers/front_pics/{gold,kris}_hns.png`, `back_pics/{gold,kris}_hns.png` and their palettes. |

pokehns-expansion has no licence file and its `CREDITS.md` does not name the artist of
these sprites. Check the terms with the Heart & Soul team before a public release.

The outfit system itself is original code. Its structure follows
[mudskipper13's outfit system](https://github.com/mudskipper13/pokeemerald/tree/feature/outfits-system-rhh)
and its recolouring follows the layered-palette idea in
[Emerald Rogue](https://github.com/Pokabbie/pokeemerald-rogue) by Pokabbie; no code or
art was copied from either. Details: `docs/customization.md`.

## HGSS legendary battle music

| Files | Source |
| --- | --- |
| `sound/songs/midi/mus_hg_vs_{entei,raikou,suicune,ho_oh,lugia,kyogre_groudon}.mid` | [pokehns-expansion](https://github.com/PokemonHnS-Development/pokehns-expansion) commit `7be16745f7` ("Ported HGSS music engine-wide", dylanfalzone1). |
| 80 `sound/direct_sound_samples/{hg,dp}_*.wav` added with them; `sound/voicegroups/hg_legend.inc` and its key splits/drumset | Same commit's samples and `voicegroup229`, trimmed by `plastic_ox/tools/port_hgss_songs.py`. The sample set matches CyanSMP64/pokeemerald@`dppt_hgss_music`, credited for Lance's `mus_hg_vs_champion`. |
| `sound/songs/midi/mus_hg_vs_gym_leader.mid` (Johto Gym Leader battle), 3 more samples (`dp_cabassa_16`, `dp_whistle_c5_16`, `hg_choirc5`) and `sound/voicegroups/hg_gym.inc` | Same pokehns-expansion commit and `voicegroup229`, trimmed by `plastic_ox/tools/port_hgss_songs.py`. |

Neither repository has a licence file; the compositions are Nintendo/Game Freak's. Check the
terms with the porters before a public release. Details: `docs/legendary_battle_music.md`.
