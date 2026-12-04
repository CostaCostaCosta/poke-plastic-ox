// Plastic Ox: switching off mid-battle counts as a loss. See
// include/plastic_ox_reset_loss.h.
#include "global.h"
#include "battle_setup.h"
#include "data.h"
#include "new_game.h"
#include "event_data.h"
#include "overworld.h"
#include "plastic_ox_frontier.h"
#include "plastic_ox_reset_loss.h"
#include "save.h"
#include "fieldmap.h"
#include "constants/opponents.h"
#include "constants/trainers.h"


// Story fights outside the gyms where a reset is a loss.
static const u16 sGuardedStoryTrainers[] = {
    TRAINER_PLASTIC_OX_GIOVANNI,
    TRAINER_PLASTIC_OX_MOON_TEAM_ROCKET_GRUNT,
    TRAINER_PLASTIC_OX_MOON_TEAM_ROCKET_GRUNT_2,
    TRAINER_PLASTIC_OX_MOON_TEAM_ROCKET_GRUNT_3,
    TRAINER_PLASTIC_OX_MOON_TEAM_ROCKET_GRUNT_4,
    TRAINER_PLASTIC_OX_TOWERGRUNT1,
    TRAINER_PLASTIC_OX_TOWERGRUNT2,
    TRAINER_PLASTIC_OX_TOWERGRUNT3,
};

bool32 PoxResetLoss_IsGuardedTrainer(u16 trainerId)
{
    u32 i;
    enum TrainerClassID trainerClass;

    if (trainerId == 0 || trainerId >= TRAINERS_COUNT || PoxFrontier_IsTrainer(trainerId))
        return FALSE;
    trainerClass = GetTrainerClassFromId(trainerId);
    if (trainerClass == TRAINER_CLASS_LEADER)
        return TRUE;
    for (i = 0; i < ARRAY_COUNT(sGuardedStoryTrainers); i++)
    {
        if (sGuardedStoryTrainers[i] == trainerId)
            return TRUE;
    }
    return FALSE;
}

void PoxResetLoss_Save(u16 pending)
{
    VarSet(VAR_POX_PENDING_BATTLE, pending);
    SaveMapView();
    if (gDifferentSaveFile == TRUE)
    {
        TrySavingData(SAVE_OVERWRITE_DIFFERENT_FILE);
        gDifferentSaveFile = FALSE;
    }
    else
    {
        TrySavingData(SAVE_NORMAL);
    }
}

void PoxResetLoss_BeforeTrainerBattle(u16 trainerId)
{
    if (PoxResetLoss_IsGuardedTrainer(trainerId))
        PoxResetLoss_Save(trainerId);
}

// The outcome is real now (a loss already counted as a whiteout); the marker
// only has to outlive a switch-off, so clearing it in RAM is enough.
void PoxResetLoss_AfterTrainerBattle(void)
{
    if (!(VarGet(VAR_POX_PENDING_BATTLE) & POX_PENDING_FRONTIER))
        VarSet(VAR_POX_PENDING_BATTLE, 0);
}

void PoxResetLoss_OnContinue(void)
{
    u16 pending = VarGet(VAR_POX_PENDING_BATTLE);

    if (pending == 0)
        return;
    if (pending & POX_PENDING_FRONTIER)
        PoxFrontier_CountAbandonedLoss(pending & ~POX_PENDING_FRONTIER);
    else
        IncrementGameStat(GAME_STAT_WHITEOUTS);
    VarSet(VAR_POX_PENDING_BATTLE, 0);
}
