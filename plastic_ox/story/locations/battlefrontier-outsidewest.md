---
title: Battle Frontier Outside West
slug: battlefrontier-outsidewest
kind: Route
act: 6
stage: "Postgame — Battle Frontier"
depth: supporting
wiki: battlefrontier-outsidewest
maps: [BattleFrontier_OutsideWest]
also_maps: [BattleFrontier_ReceptionGate, BattleFrontier_RankingHall]
flags: [FLAG_POX_SS_TICKET, FLAG_SYS_GAME_CLEAR, FLAG_POX_TRIGGERS_ENABLED]
items: [ITEM_SS_TICKET]
status: drafted
---

# Battle Frontier Outside West

## Snapshot

The postgame's front square: a paved resort plaza of fountains, scoreboards, and eleven doors, reached only by the ferry from `PlasticOx_Harbor` (Lavender's pier), which lands on the dock at `(19,67)` once OAK has handed the Champion the S.S. TICKET (`FLAG_POX_SS_TICKET`). Nothing here advances the badge spine — the player arrives as Champion and is immediately just another competitor with a lanyard. The emotional note is *holiday crowd*: a place built entirely for people who came to compete, and therefore a place where nobody lives.

## Plot points

1. **Champion-only arrival — reveal-ladder step 18.** The CAPTAIN on Lavender's pier (`PoxFerry_Captain`, `plastic_ox/alpha/ferry.py`) checks `ITEM_SS_TICKET` and sails here; the player steps onto the dock at `(19,67)`, in front of the attendant at `(19,68)` and the moored ferry. From the dock it is a plain walk east to the Reception Gate's south door `(26,65)`; nothing on the landing teleports. The hand-off: after the Hall of Fame, MOM calls the player over on reaching Pallet (or at home), and OAK gives the S.S. TICKET (`plastic_ox/alpha/frontier.py`). There is no second entrance.
2. **The square is a wayfinding problem.** Three facility signs (Dome `(15,18)`, Pike `(45,30)`, Factory `(16,43)`), a Mart at `(51,51)`, lounges, Scott's house at `(44,5)`, Artisan Cave at `(39,55)`, and the Reception Gate at `(26,61)`/`(26,65)`. The hub's only narrative job is telling 25 strangers apart and pointing at doors.
3. **The crowd is donor Emerald, unrewritten.** The Dome Ace fan trio at `(12,9)`, `(12,10)`, `(11,10)` argue about being noticed; `LOCALID_FRONTIER_MANIAC_1` and `_2` at `(13,44)`/`(14,44)` share one string verbatim; the man at `(8,5)` explains that the fans were "obliterated by this certain TRAINER at a tournament". All of it assumes a Hoenn celebrity circuit v7 does not have.
4. **The dock sails one way: back.** The attendant at `(19,68)` (`PoxFerry_FrontierAttendant`) checks `ITEM_SS_TICKET`, asks once, boards the player on the ferry at `(20,70)` and lands them on Lavender's pier. Emerald's Slateport and Lilycove sailings are gone.
5. **Reception Gate: a welcome and SCOTT's pass.** On the first visit the greeter waves the player to the desk and explains the place, then SCOTT walks over and hands over the FRONTIER PASS (`PoxFrontier_GateFirstVisit`). The pass holds each house's silver (35 straight wins) and gold (70) symbol, the player's BP and the count of Frontier losses; Frontier losses never reach the trainer card's whiteouts. The old pass desk at `(0,4)` explains the symbols and issues a pass to anyone who visited before SCOTT came back. The facility guide and rules guide (`8,11`, `8,4`) still teach Emerald's rules; the Ranking Hall attendant at `(24,13)` still calls the records "immortal TRAINERS".

**Must not:** open before the Champion is recorded; let a Frontier NPC explain the convergence or Bill; treat Symbols as badges or as story progression; treat Slateport or Lilycove as reachable destinations without a decision; put a Rocket here; invent a Frontier Brain the rest of v7 does not support.

## Key interactions

| Interaction | Where | Trigger / state | Current behavior | Target behavior |
| --- | --- | --- | --- | --- |
| Ferry landing | dock `(19,67)` | arriving from Lavender's pier | the player steps off facing the attendant; the ferry is moored at `(20,70)` | shipped 2026-12-04 |
| Reception Gate doors | `(26,61)`, `(26,65)` | always | warp to `BattleFrontier_ReceptionGate` warps 1 and 0 | keep; the pair is a gate, so make one enter and one exit visually |
| First visit | `BattleFrontier_ReceptionGate`, on entry | `VAR_HAS_ENTERED_BATTLE_FRONTIER` 0 | greeter waves the player to the desk; SCOTT hands over the FRONTIER PASS and leaves | shipped 2026-12-04 |
| Reception greeter | `BattleFrontier_ReceptionGate` `(0,11)` | always | "The front lines of POKéMON battling!" | keep the welcome, cut the slogan |
| Pass desk | `BattleFrontier_ReceptionGate` `(0,4)` | always | issues a FRONTIER PASS if the player has none, otherwise explains silver (35) and gold (70) symbols | shipped 2026-12-04 |
| Facility guide | `BattleFrontier_ReceptionGate` `(8,11)` | always | lists facilities | keep; he is the only NPC who should enumerate doors |
| Dome Ace fans | `(12,9)`, `(12,10)`, `(11,10)` | always | three-way celebrity quarrel | keep the quarrel, localise the idol or cut the title |
| Maniac brothers | `(13,44)`, `(14,44)` | always | identical "big scary guy said he'd lend us POKéMON" text twice | give one brother the doubt and the other the plan |
| Former trainers | `(8,5)` `LOCALID_FRONTIER_MAN_4` | always | fans were "obliterated by this certain TRAINER" | retarget: a local final they lost, not a vanished circuit |
| Fisherman | `(31,31)` | always | would rather fish; "you can't catch anything here" | keep; it is the only line that admits the plaza is sterile |
| Ferry attendant | `(19,68)` `PoxFerry_FrontierAttendant` | `ITEM_SS_TICKET` | "This sailing is for the pier at LAVENDER TOWN." YES boards and sails to `MAP_PLASTIC_OX_HARBOR` `(14,10)`; NO gets the last-sailing line | shipped 2026-12-04 |
| Ranking Hall attendant | `BattleFrontier_RankingHall` `(24,13)` | always | "immortal TRAINERS who left great records" | keep; add what the player's own record would look like |

## Dialogue guidance

- **Reception staff speak in catalogues**: facility, queue, rules, pass. Teala-voiced, brisk, faintly bored.
- **Competitors speak in goals and grievances** — a Symbol, a bad draw, a rival who did not show. None of them know or care that the player is Champion.
- **The fan trio** are the square's comic engine: loud, certain, and arguing about nothing. They may keep the celebrity frame only if a decision is made about who the Dome Ace is.
- **The harbor attendant** is the one person with a schedule, and therefore the one person who can say when the postgame ends.
- No one here discusses the mainland's story. This is a resort; the war is over and it never reached the island.

> RECEPTION GUIDE: Tower, Dome, Palace, Arena, Factory, Pike, Pyramid. Seven doors, seven sets of rules, one pass. I can explain any of them, but not all of them twice.

> LASS: I said one Symbol before I go home. That was nine days ago. My ferry is tomorrow.

> FAN: He looked left. Left! Do you understand what that means? Half this plaza was standing to his right.

> HARBOR ATTENDANT: Last sailing is at six. If you miss it, the lounge has chairs and the vending machine has opinions.

> FAT MAN: A girl at the Pike once told me to stop eating. I think about that every time I open a bag of crisps. Crunch.

- **Do not:** reveal anything about Bill or the system; imply the Frontier is why the region converged; let anyone call Symbols badges; write Hoenn place-lore as if the player has been there; make the plaza poor or rustic — it is maintained and staffed.

## Inspiration

- **British seaside piers and Japanese resort arcades**: everything is paid for by people queueing. Converts into ticket windows, a lost-property desk, and staff who close one counter at a time.
- **A multi-day sports convention**: lanyards, brackets taped inside glass, a scoreboard no one has updated since morning. The Reception Gate becomes registration and the Ranking Hall becomes the honours board.
- **Cricket pavilion honours boards**: names in gold by year. The Ranking Hall's whole emotional payload is a list the player is not on yet.
- **Ferry terminals with a last-sailing board**: the attendant's schedule is the postgame's clock and the natural place to ask "when do I leave".
- **Stage-door autograph hunters**: the Dome Ace trio, converted from Emerald's celebrity gag into resort regulars who have made one competitor into their entire social life.

## Implementation hooks

- Wiki page: `battlefrontier-outsidewest.html`.
- Maps: `BattleFrontier_OutsideWest` (`MAP_BATTLE_FRONTIER_OUTSIDE_WEST`), `BattleFrontier_ReceptionGate` (`MAP_BATTLE_FRONTIER_RECEPTION_GATE`), `BattleFrontier_RankingHall` (`MAP_BATTLE_FRONTIER_RANKING_HALL`); 47 `BattleFrontier_*` maps exist behind the square's doors.
- Scripts: `data/maps/BattleFrontier_OutsideWest/scripts.inc`, `data/maps/BattleFrontier_ReceptionGate/scripts.inc`, `data/maps/BattleFrontier_RankingHall/scripts.inc`, `data/scripts/plastic_ox_ferry.inc` (the dock attendant), `data/scripts/plastic_ox_frontier.inc` (the Reception Gate welcome and the houses).
- Gates: `FLAG_POX_SS_TICKET` from OAK (after `FLAG_SYS_GAME_CLEAR`) opens Lavender's south road; the CAPTAIN and the dock attendant check `ITEM_SS_TICKET`; `FLAG_POX_TRIGGERS_ENABLED` unset skips both for the relaxed build.
- Houses (`plastic_ox/alpha/frontier.py`): each lobby's singles desk runs one-battle challenges in one ADV tier against teams from `plastic_ox/frontier/`, with the party lent level 100 (level 5 in the Pyramid) and handed its own levels back afterwards — Pyramid LC, Pike PU, Factory NU, Arena RU, Palace UU, Dome Ubers, Tower OU. The desk checks the party with the gym tier rules (Tower: the Saffron/Blackthorn OU check; Dome: clauses only); `FLAG_POX_FRONTIER_CLEARED_LC` … `FLAG_POX_FRONTIER_CLEARED_OU` / `_UBERS` record each first win. Streaks live in `VAR_POX_FRONTIER_STREAK_LC` … `VAR_POX_FRONTIER_STREAK_OU`, losses in `VAR_POX_FRONTIER_LOSSES`; symbols reuse Emerald's per-facility silver/gold flags (`FLAG_SYS_TOWER_SILVER` … `FLAG_SYS_PYRAMID_GOLD`) for the building each house occupies. A win pays 3 BP (+30 for a silver symbol, +60 for gold). The game saves silently before and after each challenge battle; switching off mid-battle counts as a loss on Continue (`VAR_POX_PENDING_BATTLE`, `src/plastic_ox_reset_loss.c`, which also guards gym leaders, GIOVANNI and the MT. MOON / POKéMON TOWER Rockets). The Reception Gate's facility guide names each house's tier, and the rules guide explains levels, streaks and the reset rule. The doubles/multis desks and the Pyramid hint giver are hidden.
- BP: buys SECRET BASE decorations only: the Exchange Service Corner's two doll clerks, and two salesmen in Lounge 7 (furniture; plants and mats) who replaced Emerald's move tutors. The corner's vitamin and hold-item clerks are gone.
- Items: `ITEM_SS_TICKET` is the ferry's only check; OAK gives it (`PoxFrontier_Oak`). The FRONTIER INVITE item is retired; old saves trade it for the ticket on Continue.
- Test: `plastic_ox/demo/test_ferry.py` walks dock → Reception Gate → all seven houses (West and East) → dock and sails both ways; `plastic_ox/demo/test_frontier.py` covers the rounds.
- Known gaps: the entire crowd is unrewritten Emerald, including a duplicated Maniac string and a celebrity frame with no v7 owner; the houses run Plastic Ox tier challenges, but their lobby crowds and the battle rooms behind them are still vanilla Emerald.

## Open questions

- Keep the Frontier as playable legacy Emerald content (facilities, Symbols, rental stock) or re-theme it as a v7 postgame hub with its own rewards? Nothing in v7 writes new content for it today.
- Resolved 2026-12-04: the ferry sails Lavender's pier ↔ this dock only, on OAK's S.S. TICKET. Further destinations join the CAPTAIN's chart (`plasticox-harbor.md`).
- Who is the Dome Ace in this world? The fan trio only works if there is a named local competitor, and no v7 character is currently cast for it.
- Resolved 2026-12-04: SCOTT is back in the Reception Gate for the first visit and hands over the FRONTIER PASS (symbols, BP, losses; no battle replays). Scott's house at `(44,5)` is still vanilla.
- Are the two Maniacs deliberately identical (twins finishing each other's sentences) or an import artefact to fix? Their text is byte-identical.
