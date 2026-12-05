#ifndef GUARD_PLASTIC_OX_FRONTIER_H
#define GUARD_PLASTIC_OX_FRONTIER_H

// Plastic Ox Battle Frontier: each house runs one-battle challenges in one ADV
// tier, against teams from plastic_ox/frontier/ (compiled by
// plastic_ox/tools/build_frontier_teams.py). The party battles at level 100
// (5 in LITTLE CUP) and gets its own levels back afterwards. Wins build a
// per-house streak: 35 earns the silver symbol and 70 the gold one, shown on the
// FRONTIER PASS. Scripts pass the tier in VAR_0x8004; the numbers must match
// plastic_ox/alpha/frontier.py.
enum PoxFrontierTier
{
    POX_FRONTIER_TIER_LC,
    POX_FRONTIER_TIER_PU,
    POX_FRONTIER_TIER_NU,
    POX_FRONTIER_TIER_RU,
    POX_FRONTIER_TIER_UU,
    POX_FRONTIER_TIER_UBERS,  // BATTLE DOME
    POX_FRONTIER_TIER_OU,     // BATTLE TOWER
    POX_FRONTIER_TIER_COUNT,
};

#define POX_FRONTIER_LEVEL 100
#define POX_FRONTIER_LC_LEVEL 5
#define POX_FRONTIER_SILVER_STREAK 35
#define POX_FRONTIER_GOLD_STREAK 70
#define POX_FRONTIER_MAX_STREAK 9999
// BP for a win, and the bonus when the win earns a symbol.
#define POX_FRONTIER_WIN_BP 3
#define POX_FRONTIER_SILVER_BONUS_BP 30
#define POX_FRONTIER_GOLD_BONUS_BP 60

// PoxFrontier_RecordWin results.
#define POX_FRONTIER_SYMBOL_NONE   0
#define POX_FRONTIER_SYMBOL_SILVER 1
#define POX_FRONTIER_SYMBOL_GOLD   2

// True while a challenge is running: losses return to the script instead of whiting
// out, earn no experience and do not count as whiteouts on the trainer card.
bool32 PoxFrontier_IsActive(void);
// True for the seven TRAINER_PLASTIC_OX_FRONTIER_* opponents.
bool32 PoxFrontier_IsTrainer(u16 trainerNum);
// The Lounge 7 secret base salesmen's menus (SCROLL_MULTI_BF_SECRET_BASE_*).
u16 PoxFrontier_DecorAt(u32 menu, u32 selection);
const u8 *PoxFrontier_DecorDescription(u32 menu);
// A Frontier battle abandoned by switching off (plastic_ox_reset_loss.c).
void PoxFrontier_CountAbandonedLoss(u8 tier);
// Fills party with the team chosen by PoxFrontier_NextOpponent; returns its size.
u8 PoxFrontier_CreateParty(struct Pokemon *party);
// One-time fix-up for saves from before the ferry rework (CB2_ContinueSavedGame):
// swaps OAK's retired FRONTIER INVITE for the S.S. TICKET and moves a save made
// inside the old harbor terminal onto the pier that replaced it.
void PoxFerry_MigrateSave(void);

#endif // GUARD_PLASTIC_OX_FRONTIER_H
