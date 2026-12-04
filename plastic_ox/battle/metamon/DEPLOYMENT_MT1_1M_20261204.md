# Gabby & Ty mt1 1M student deployment (2026-12-04)

The production ROM now links the Gabby & Ty `mt1` student at update 20000, replacing
`r2b-1m-42m` update 30000 (DEPLOYMENT_R2B_1M_20261117.md). Same 1,011,355-parameter 1M
architecture, schema `7c511a49…d4ea`, legal argmax, FP32 recurrent state and public
observation adapter. mt1 was distilled offline from a mewstruck self-play teacher
(non-OU tiers) and policy-10208 (OU), on about 4M decisions per corpus.

| Item | Value |
| --- | --- |
| Export | `gabby-and-ty/artifacts/distill/exports/mt1-1m-0020000/student-int8.bin` |
| Export SHA-256 | `4a8cb9295b9dc73e11a4d3d73f4ca1a3c5eabcb5362b71322ed5c9d2c356cfcd` |
| Checkpoint SHA-256 | `e2a913437ff6acbc01480922bc4b1183796859babafb31bdd9d112cc2b9cced0` |
| `model/weights.bin` SHA-256 | `158a54786b25ab64bd9795e2a71c6249f354fa532ba76fd5c7fe2fa74b10c875` |
| ROM SHA-256 (`f52d38dc70` + this change) | `0ddd90a0b8d071706f8344f05bb7f6c32199c815daa59df843ec0c449ee1727e` |

## Strength (Showdown simulator only)

INT8 mt1 vs the previously deployed INT8 student, 256 pairs (1,024 games) per tier,
fresh seed 20261204, development teams, 95% intervals:

| Tier | Score |
| --- | --- |
| RU | 0.958 (0.941–0.973) |
| PU | 0.907 (0.883–0.930) |
| Ubers | 0.906 (0.881–0.928) |
| NU | 0.898 (0.872–0.923) |
| LC | 0.895 (0.870–0.918) |
| UU | 0.875 (0.845–0.904) |
| UUBL | 0.827 (0.793–0.860) |
| OU (index teams) | 0.526 (0.486–0.565) |
| OU (teams-v3) | 0.532 (0.495–0.570) |

Clearly stronger in the seven non-OU tiers; OU is at parity. FP-vs-INT8 argmax
agreement of the export is 95.2% (previous export 95.5%). No strength
measurement has been made on the ROM's own battle engine.

## Verification

- **Native vs reference (`verify.py`):** 32 held-out validation episodes (16 OU, 16 non-OU),
  1,731 decisions, 99.83% legal argmax agreement; max logit error 0.0363, max hidden
  error 0.0102 (gates 0.05/0.02); invalid-input and action-mask checks passed.
- **Importer:** 14/14 importer/heap tests pass. The linked `gMmWeights` in
  `pokeemerald.gba` matches `model/weights.bin` byte for byte. Note: running
  `import_model.py --output model` writes `#include "runtime.h"`; `model.c` must keep
  `#include "../runtime.h"`, so this change leaves `model.c` untouched.
- **Kernel timing in mGBA (eight fixtures from this model):** median 2.720 s Thumb from ROM,
  2.372 s ARM/IWRAM; host logits and hidden state matched exactly. Run `benchmark.py
  --output` against the verify output directory so its fixtures match the weights.
- **Integration in mGBA:** 10/10 privacy cases; 16/16 own Hidden Power types; two complete
  trainer battles (32 and 30 decisions, about 228 frames each, fault 0); Rustboro gym
  (56 decisions, fault 0, PASS). The five-turn `smoke.py` ran three turns at about 227
  frames, then stopped when the player's Skarmory fainted: the script has no
  switch-in handling. That is a harness gap, not a model fault.

Logs are in `gabby-and-ty/artifacts/distill/rom-deploy-mt1-1m-20261204/`.
