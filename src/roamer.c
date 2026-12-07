#include "global.h"
#include "event_data.h"
#include "ow_abilities.h"
#include "pokemon.h"
#include "random.h"
#include "roamer.h"
#include "constants/plastic_ox_flags.h"

#define LOC_GROUP(id) ((id) >> 8)
#define LOC_NUM(id) ((id) & 0xFF)

enum
{
    MAP_GRP, // map group
    MAP_NUM, // map number
};

#define ROAMER(index) (GetRoamer(index))

// Plastic Ox: slot 0 keeps its vanilla SaveBlock1 home. The other slots are
// appended to SaveBlock3 (poxRoamers) so raising ROAMER_COUNT does not shift
// any saved SaveBlock1 field; an old save without the block reads it as
// zeroed (inactive) the first time it is touched.
#define POX_ROAMERS_MAGIC 0x504F5852 // "POXR"

struct Roamer *GetRoamer(u32 index)
{
    if (index < ROAMER_COUNT_SB1)
        return &gSaveBlock1Ptr->roamer[index];
    if (gSaveBlock3Ptr->poxRoamersMagic != POX_ROAMERS_MAGIC)
    {
        memset(gSaveBlock3Ptr->poxRoamers, 0, sizeof(gSaveBlock3Ptr->poxRoamers));
        gSaveBlock3Ptr->poxRoamersMagic = POX_ROAMERS_MAGIC;
    }
    return &gSaveBlock3Ptr->poxRoamers[index - ROAMER_COUNT_SB1];
}
EWRAM_DATA static u8 sLocationHistory[ROAMER_COUNT][3][2] = {0};
EWRAM_DATA static u8 sRoamerLocation[ROAMER_COUNT][2] = {0};
EWRAM_DATA u8 gEncounteredRoamerIndex = 0;

// Plastic Ox: the location sets are built from the region's real routes,
// which span several map groups, so each entry is a full map id
// (MAP_GROUP << 8 | MAP_NUM). See plastic_ox/tools/gen_roamer_locations.py.
// Engine requirements (softlocks otherwise), checked by that generator:
//   - at least 2 location sets start with a different map;
//   - every location set has at least 3 unique maps.
#include "data/pox_roamer_locations.h"
#define NUM_LOCATION_SETS (ARRAY_COUNT(sRoamerLocations) - 1)
#define NUM_LOCATIONS_PER_SET (ARRAY_COUNT(sRoamerLocations[0]))

void DeactivateAllRoamers(void)
{
    u32 i;

    for (i = 0; i < ROAMER_COUNT; i++)
        SetRoamerInactive(i);
}

static void ClearRoamerLocationHistory(u32 roamerIndex)
{
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sLocationHistory[roamerIndex]); i++)
    {
        sLocationHistory[roamerIndex][i][MAP_GRP] = 0;
        sLocationHistory[roamerIndex][i][MAP_NUM] = 0;
    }
}

void MoveAllRoamersToOtherLocationSets(void)
{
    u32 i;

    for (i = 0; i < ROAMER_COUNT; i++)
        RoamerMoveToOtherLocationSet(i);
}

void MoveAllRoamers(void)
{
    u32 i;

    for (i = 0; i < ROAMER_COUNT; i++)
        RoamerMove(i);
}

static void CreateInitialRoamerMon(u8 index, enum Species species, u8 level)
{
    ClearRoamerLocationHistory(index);
    u32 personality = GetMonPersonality(species,
        GetSynchronizedGender(ROAMER_ORIGIN, species),
        GetSynchronizedNature(ROAMER_ORIGIN, species),
        RANDOM_UNOWN_LETTER);
    CreateMonWithIVs(&gParties[B_TRAINER_OPPONENT_A][0], species, level, personality, OTID_STRUCT_PLAYER_ID, MAX_PER_STAT_IVS);
    GiveMonInitialMoveset(&gParties[B_TRAINER_OPPONENT_A][0]);
    ROAMER(index)->ivs = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_IVS);
    ROAMER(index)->personality = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_PERSONALITY);
    ROAMER(index)->species = species;
    ROAMER(index)->level = level;
    ROAMER(index)->statusA = 0;
    ROAMER(index)->statusB = 0;
    ROAMER(index)->hp = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_MAX_HP);
    ROAMER(index)->cool = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_COOL);
    ROAMER(index)->beauty = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_BEAUTY);
    ROAMER(index)->cute = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_CUTE);
    ROAMER(index)->smart = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_SMART);
    ROAMER(index)->tough = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_TOUGH);
    ROAMER(index)->shiny = GetMonData(&gParties[B_TRAINER_OPPONENT_A][0], MON_DATA_IS_SHINY);
    ROAMER(index)->active = TRUE;
    {
        u16 loc = sRoamerLocations[Random() % NUM_LOCATION_SETS][0];
        sRoamerLocation[index][MAP_GRP] = LOC_GROUP(loc);
        sRoamerLocation[index][MAP_NUM] = LOC_NUM(loc);
    }
}

static u8 GetFirstInactiveRoamerIndex(void)
{
    u32 i;

    for (i = 0; i < ROAMER_COUNT; i++)
    {
        if (!ROAMER(i)->active)
            return i;
    }
    return ROAMER_COUNT;
}

bool8 TryAddRoamer(enum Species species, u8 level)
{
    u8 index = GetFirstInactiveRoamerIndex();

    if (index < ROAMER_COUNT)
    {
        // Create the roamer and stop searching
        CreateInitialRoamerMon(index, species, level);
        return TRUE;
    }

    // Maximum active roamers found: do nothing and let the calling function know
    return FALSE;
}

// gSpecialVar_0x8004 here corresponds to the options in the multichoice MULTI_TV_LATI (0 for 'Red', 1 for 'Blue')
void InitRoamer(void)
{
    if (gSpecialVar_0x8004 == 0) // Red
        TryAddRoamer(SPECIES_LATIAS, 40);
    else
        TryAddRoamer(SPECIES_LATIOS, 40);
}

void UpdateLocationHistoryForRoamer(void)
{
    u32 i;

    for (i = 0; i < ROAMER_COUNT; i++)
    {
        sLocationHistory[i][2][MAP_GRP] = sLocationHistory[i][1][MAP_GRP];
        sLocationHistory[i][2][MAP_NUM] = sLocationHistory[i][1][MAP_NUM];

        sLocationHistory[i][1][MAP_GRP] = sLocationHistory[i][0][MAP_GRP];
        sLocationHistory[i][1][MAP_NUM] = sLocationHistory[i][0][MAP_NUM];

        sLocationHistory[i][0][MAP_GRP] = gSaveBlock1Ptr->location.mapGroup;
        sLocationHistory[i][0][MAP_NUM] = gSaveBlock1Ptr->location.mapNum;
    }
}

void RoamerMoveToOtherLocationSet(u32 roamerIndex)
{
    u16 cur, loc;

    if (!ROAMER(roamerIndex)->active)
        return;

    // Choose a location set that starts with a map
    // different from the roamer's current map
    cur = (sRoamerLocation[roamerIndex][MAP_GRP] << 8) | sRoamerLocation[roamerIndex][MAP_NUM];
    do
    {
        loc = sRoamerLocations[Random() % NUM_LOCATION_SETS][0];
    } while (loc == cur);
    sRoamerLocation[roamerIndex][MAP_GRP] = LOC_GROUP(loc);
    sRoamerLocation[roamerIndex][MAP_NUM] = LOC_NUM(loc);
}

void RoamerMove(u32 roamerIndex)
{
    u8 locSet = 0;

    if ((Random() % 16) == 0)
    {
        RoamerMoveToOtherLocationSet(roamerIndex);
    }
    else
    {
        if (!ROAMER(roamerIndex)->active)
            return;

        u16 cur = (sRoamerLocation[roamerIndex][MAP_GRP] << 8) | sRoamerLocation[roamerIndex][MAP_NUM];
        u16 old = (sLocationHistory[roamerIndex][2][MAP_GRP] << 8) | sLocationHistory[roamerIndex][2][MAP_NUM];

        while (locSet < NUM_LOCATION_SETS)
        {
            // Find the location set that starts with the roamer's current map
            if (cur == sRoamerLocations[locSet][0])
            {
                u16 loc;
                // Choose a new map (excluding the first) within this set
                // Also exclude a map if the roamer was there 2 moves ago
                do
                {
                    loc = sRoamerLocations[locSet][(Random() % (NUM_LOCATIONS_PER_SET - 1)) + 1];
                } while (loc == old || loc == MAP_UNDEFINED);
                sRoamerLocation[roamerIndex][MAP_GRP] = LOC_GROUP(loc);
                sRoamerLocation[roamerIndex][MAP_NUM] = LOC_NUM(loc);
                return;
            }
            locSet++;
        }
    }
}

bool8 IsRoamerAt(u32 roamerIndex, u8 mapGroup, u8 mapNum)
{
    if (ROAMER(roamerIndex)->active && mapGroup == sRoamerLocation[roamerIndex][MAP_GRP] && mapNum == sRoamerLocation[roamerIndex][MAP_NUM])
        return TRUE;
    else
        return FALSE;
}

void CreateRoamerMonInstance(u32 roamerIndex)
{
    u32 status = ROAMER(roamerIndex)->statusA + (ROAMER(roamerIndex)->statusB << 8);
    struct Pokemon *mon = &gParties[B_TRAINER_OPPONENT_A][0];
    ZeroEnemyPartyMons();
    CreateMonWithIVsPersonality(mon, ROAMER(roamerIndex)->species, ROAMER(roamerIndex)->level, ROAMER(roamerIndex)->ivs, ROAMER(roamerIndex)->personality);
    SetMonData(mon, MON_DATA_STATUS, &status);
    SetMonData(mon, MON_DATA_HP, &ROAMER(roamerIndex)->hp);
    SetMonData(mon, MON_DATA_COOL, &ROAMER(roamerIndex)->cool);
    SetMonData(mon, MON_DATA_BEAUTY, &ROAMER(roamerIndex)->beauty);
    SetMonData(mon, MON_DATA_CUTE, &ROAMER(roamerIndex)->cute);
    SetMonData(mon, MON_DATA_SMART, &ROAMER(roamerIndex)->smart);
    SetMonData(mon, MON_DATA_TOUGH, &ROAMER(roamerIndex)->tough);
    SetMonData(mon, MON_DATA_IS_SHINY, &ROAMER(roamerIndex)->shiny);
}

bool8 TryStartRoamerEncounter(void)
{
    u32 i;

    for (i = 0; i < ROAMER_COUNT; i++)
    {
        if (IsRoamerAt(i, gSaveBlock1Ptr->location.mapGroup, gSaveBlock1Ptr->location.mapNum) == TRUE && (Random() % 4) == 0)
        {
            CreateRoamerMonInstance(i);
            gEncounteredRoamerIndex = i;
            return TRUE;
        }
    }
    return FALSE;
}

void UpdateRoamerHPStatus(struct Pokemon *mon)
{
    u32 status = GetMonData(mon, MON_DATA_STATUS);

    ROAMER(gEncounteredRoamerIndex)->hp = GetMonData(mon, MON_DATA_HP);
    ROAMER(gEncounteredRoamerIndex)->statusA = status;
    ROAMER(gEncounteredRoamerIndex)->statusB = status >> 8;

    RoamerMoveToOtherLocationSet(gEncounteredRoamerIndex);
}

void SetRoamerInactive(u32 roamerIndex)
{
    ROAMER(roamerIndex)->active = FALSE;
}

void GetRoamerLocation(u32 roamerIndex, u8 *mapGroup, u8 *mapNum)
{
    *mapGroup = sRoamerLocation[roamerIndex][MAP_GRP];
    *mapNum = sRoamerLocation[roamerIndex][MAP_NUM];
}

// Plastic Ox: the Eon duo (data/scripts/plastic_ox_eon.inc).
#define POX_EON_LEVEL 60

static bool32 IsSpeciesRoaming(enum Species species)
{
    u32 i;

    for (i = 0; i < ROAMER_COUNT; i++)
    {
        if (ROAMER(i)->active && ROAMER(i)->species == species)
            return TRUE;
    }
    return FALSE;
}

static void PoxEon_TryRelease(enum Species species, u16 caughtFlag)
{
    if (!FlagGet(caughtFlag) && !IsSpeciesRoaming(species))
        TryAddRoamer(species, POX_EON_LEVEL);
}

// Dragon's Den cutscene: both start roaming. Hall of Fame: one that was
// knocked out (inactive, never caught) roams again. Never adds a duplicate.
void PoxEon_ReleaseRoamers(void)
{
    if (!FlagGet(FLAG_POX_EON_DUO_RELEASED))
        return;
    PoxEon_TryRelease(SPECIES_LATIAS, FLAG_POX_CAUGHT_LATIAS);
    PoxEon_TryRelease(SPECIES_LATIOS, FLAG_POX_CAUGHT_LATIOS);
}

// Called when a roamer battle ends in a catch.
void PoxEon_OnRoamerCaught(enum Species species)
{
    if (species == SPECIES_LATIAS)
        FlagSet(FLAG_POX_CAUGHT_LATIAS);
    else if (species == SPECIES_LATIOS)
        FlagSet(FLAG_POX_CAUGHT_LATIOS);
}
