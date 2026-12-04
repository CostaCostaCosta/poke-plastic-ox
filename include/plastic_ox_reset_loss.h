#ifndef GUARD_PLASTIC_OX_RESET_LOSS_H
#define GUARD_PLASTIC_OX_RESET_LOSS_H

// Switching off mid-battle is a loss in the battles that matter: gym leaders,
// GIOVANNI, Team Rocket at MT. MOON and the POKeMON TOWER, and Battle Frontier
// challenges. The game is saved silently just before such a battle with
// VAR_POX_PENDING_BATTLE set; the marker is cleared once the battle ends. A
// Continue that finds it still set counts the battle as lost.

// VAR_POX_PENDING_BATTLE values: a trainer id, or this bit plus a Frontier tier.
#define POX_PENDING_FRONTIER 0x8000

// Called as a trainer battle starts / ends (battle_setup.c).
void PoxResetLoss_BeforeTrainerBattle(u16 trainerId);
void PoxResetLoss_AfterTrainerBattle(void);
// Saves the game silently with the marker set to pending (0 clears it).
void PoxResetLoss_Save(u16 pending);
// CB2_ContinueSavedGame: apply the loss for a battle the save never finished.
void PoxResetLoss_OnContinue(void);
bool32 PoxResetLoss_IsGuardedTrainer(u16 trainerId);

#endif // GUARD_PLASTIC_OX_RESET_LOSS_H
