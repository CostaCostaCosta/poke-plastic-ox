# Route trainer pacing

Each route below has exactly one six-Pokémon boss. Other trainers use two or three species absent from that boss. Dialogue and trainer wiring are unchanged. Authored minimum levels never fall below the preceding gym segment; existing scaling to the strongest player Pokémon remains active.

| Area | Boss | Boss levels | Other party sizes |
| --- | --- | --- | --- |
| Route101 | ROUTE101 | 4–4 | Only trainer |
| Route1_Frlg | ROUTE1 | 6–6 | Only trainer |
| Route2_Frlg | ROUTE2_WADE | 9–9 | 3 |
| Route31_hns | ROUTE31 | 9–9 | Only trainer |
| Route104 | ROUTE104 | 10–10 | Only trainer |
| Route29_hns | ROUTE29 | 5–5 | 3 |
| IlexForest_hns | ROUTE_ILEX | 9–9 | 2, 2 |
| Route46_hns | ROUTE46 | 10–10 | 2 |
| Route24_hns | ROUTE24_ROCKET | 12–12 | 3 |
| Route25_hns | ROUTE25 | 12–12 | 3, 2, 3, 2, 3, 2 |
| Route44_hns | ROUTE44 | 13–13 | 3, 2, 3, 2, 3, 2 |
| Route33_hns | PU_ROUTE33 | 17–17 | Only trainer |
| Route35_hns | PU_ROUTE35 | 20–20 | Only trainer |
| Route36_hns | PU_ROUTE36 | 21–21 | 2 |
| Route37_hns | JOHTO_GREG | 22–22 | 3 |
| NationalPark_Normal_hns | PU_PARK | 20–20 | 3, 2, 3 |
| Route21_North_Frlg | WADE | 41–41 | 3, 2, 3 |
| Route21_South_Frlg | CLAUDE | 42–42 | 3, 2, 3, 2 |
| PlasticOx_Route20West | DEAN | 42–42 | 3, 2, 3 |
| PlasticOx_Route20East | BARRY | 47–47 | 3, 2 |
| Route45_hns | LENNY | 55–55 | 3, 2 |

Route 103 has no six-Pokémon boss: every trainer there (Daisy the Lass, May, and the retained Emerald trainers) has two to four LC Pokémon at levels 5–7.

Mt. Moon follows the same policy across all floors. The final Rocket on the main B2F path (Grunt1 at 12,20, before Miguel and the tablets) is the six-Pokémon boss at level 16. All other Mt. Moon trainers, including Miguel and retained legacy Rocket parties, have 2–3 species absent from that boss. Levels stay between the progression floor of 13 and the cap of 20. Dialogue is unchanged.

## Route tier pass (2026-12-07)

Every route trainer now draws from its own route's encounter table, evolved as
far as the checkpoint's tier and level cap allow, at that segment's level band.
Route 44 is the exception: its grass is Surf-gated, so its trainers keep the
neighbouring Route 46 / Mt. Moon species. Surplus trainers are hidden, and a
few roadside NPCs on near-empty routes now battle when talked to
(`plastic_ox/alpha/route_trainers.py`). Trainer Pokémon with no `Happiness:`
line fight at 255 friendship (`src/battle_main.c`).

| Area | Segment | Trainers | Levels |
| --- | --- | --- | --- |
| Route101 | LC | 1 (Youngster, talk to battle) | 4 |
| Route103 | LC | 6 (Andrew, Rhett, Pete hidden) | 5–7 |
| Route104 (north) | LC | boss + Ivan, Gina & Mia, Winston | 9–10 |
| Route24_hns | LC | Rocket boss + Worker (talk to battle) | 11–12 |
| Route34_hns | OU | Mai & Saya + Larry, Carol (talk to battle) | 50–51 |
| Route35_hns | NU | boss + Drew, Joey (talk to battle) | 20 |
| Route119 | RU (pre-Winona) | 6: Catherine boss, Hideo, Hugh, Jackson, Brent, Taylor | 31–35 |
| Route110 | UU (post-Winona) | 6: Jaclyn boss, Dale, Edward, Timmy, Isabel, Joseph | 37–40 |
| Route8_Frlg | UU | 5: Rich (Walter) boss, Julia, Megan, Glenn, Ricardo | 38–41 |
| Route19_Frlg | UUBL | 5: Douglas boss, Richard, Matthew, David, Tony | 46–49 |
| Route115 | OU | 6: Koichi boss, Timothy, Kyra, Nob, Cyndy, Marlene | 52–55 |

Route 8 and Route 19 reuse unused Emerald trainer ids (south_isles.SEA_TRAINERS);
the battle shows the Emerald trainer's name and class with the FRLG dialogue.
