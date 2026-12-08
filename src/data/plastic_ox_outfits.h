// Plastic Ox outfit registry. One entry per OUTFIT_* id (include/constants/outfits.h).
//
// .layers says which indices of each 16-colour palette belong to the skin, hair,
// primary and secondary clothing layers. The sprites were not drawn for layered
// recolouring, so only indices used by one material are listed; a layer left at 0
// is simply not recoloured in that picture.

#define B(n) (1 << (n))

#define LAYERS_BRENDAN {B(1) | B(2) | B(3), B(9) | B(14), B(12) | B(13), B(10) | B(11)}
#define LAYERS_MAY     {B(1) | B(2) | B(3), B(7),         B(12) | B(13), B(10) | B(11)}
// Red and Leaf share one overworld palette, which their back pics also use.
#define LAYERS_FRLG_OW {B(2) | B(3),        B(1),         B(11) | B(12), B(5) | B(7)}

// diver: whose diving sprite to use. Only the Emerald pair have one; it is a wetsuit
// silhouette on its own palette, so it serves any outfit.
#define OUTFIT_AVATAR_EMERALD(who, diver)                             \
    {                                                                  \
        [PLAYER_AVATAR_STATE_NORMAL]     = OBJ_EVENT_GFX_##who##_NORMAL,     \
        [PLAYER_AVATAR_STATE_MACH_BIKE]  = OBJ_EVENT_GFX_##who##_MACH_BIKE,  \
        [PLAYER_AVATAR_STATE_ACRO_BIKE]  = OBJ_EVENT_GFX_##who##_ACRO_BIKE,  \
        [PLAYER_AVATAR_STATE_SURFING]    = OBJ_EVENT_GFX_##who##_SURFING,    \
        [PLAYER_AVATAR_STATE_UNDERWATER] = OBJ_EVENT_GFX_##diver##_UNDERWATER, \
        [PLAYER_AVATAR_STATE_FIELD_MOVE] = OBJ_EVENT_GFX_##who##_FIELD_MOVE, \
        [PLAYER_AVATAR_STATE_FISHING]    = OBJ_EVENT_GFX_##who##_FISHING,    \
        [PLAYER_AVATAR_STATE_WATERING]   = OBJ_EVENT_GFX_##who##_WATERING,   \
        [PLAYER_AVATAR_STATE_VSSEEKER]   = OBJ_EVENT_GFX_##who##_FIELD_MOVE, \
    }

#define OUTFIT_AVATAR_FRLG(who, diver)                                      \
    {                                                                  \
        [PLAYER_AVATAR_STATE_NORMAL]     = OBJ_EVENT_GFX_##who##_NORMAL,     \
        [PLAYER_AVATAR_STATE_MACH_BIKE]  = OBJ_EVENT_GFX_##who##_BIKE,       \
        [PLAYER_AVATAR_STATE_ACRO_BIKE]  = OBJ_EVENT_GFX_##who##_ACRO_BIKE,  \
        [PLAYER_AVATAR_STATE_SURFING]    = OBJ_EVENT_GFX_##who##_SURF,       \
        [PLAYER_AVATAR_STATE_UNDERWATER] = OBJ_EVENT_GFX_##diver##_UNDERWATER, \
        [PLAYER_AVATAR_STATE_FIELD_MOVE] = OBJ_EVENT_GFX_##who##_FIELD_MOVE, \
        [PLAYER_AVATAR_STATE_FISHING]    = OBJ_EVENT_GFX_##who##_FISH,       \
        [PLAYER_AVATAR_STATE_WATERING]   = OBJ_EVENT_GFX_##who##_WATERING,   \
        [PLAYER_AVATAR_STATE_VSSEEKER]   = OBJ_EVENT_GFX_##who##_VS_SEEKER,  \
    }

const struct Outfit gOutfits[OUTFIT_COUNT] =
{
    [OUTFIT_NONE] =
    {
        .name = COMPOUND_STRING("-"),
        .desc = COMPOUND_STRING(""),
        .hidden = TRUE,
        .defaultForGender = GENDER_COUNT,
    },
    [OUTFIT_BRENDAN] =
    {
        .name = COMPOUND_STRING("Hoenn Runner"),
        .desc = COMPOUND_STRING("A sporty outfit with a white knit hat,\nmade for long runs between towns."),
        .palettes = {gObjectEventPal_Brendan, gTrainerPalette_Brendan, gTrainerPalette_Brendan},
        .layers = {LAYERS_BRENDAN, LAYERS_BRENDAN, LAYERS_BRENDAN},
        .avatarGfx = OUTFIT_AVATAR_EMERALD(BRENDAN, BRENDAN),
        .decoratingGfx = OBJ_EVENT_GFX_BRENDAN_DECORATING,
        .trainerPic = TRAINER_PIC_BRENDAN,
        .starter = TRUE,
        .defaultForGender = MALE,
    },
    [OUTFIT_MAY] =
    {
        .name = COMPOUND_STRING("Hoenn Breeze"),
        .desc = COMPOUND_STRING("A light outfit with a bandanna and a\nwaist bag, ready for any weather."),
        .palettes = {gObjectEventPal_May, gTrainerPalette_May, gTrainerPalette_May},
        .layers = {LAYERS_MAY, LAYERS_MAY, LAYERS_MAY},
        .avatarGfx = OUTFIT_AVATAR_EMERALD(MAY, MAY),
        .decoratingGfx = OBJ_EVENT_GFX_MAY_DECORATING,
        .trainerPic = TRAINER_PIC_MAY,
        .starter = TRUE,
        .defaultForGender = FEMALE,
    },
    [OUTFIT_RED] =
    {
        .name = COMPOUND_STRING("Kanto Classic"),
        .desc = COMPOUND_STRING("A cap, a vest and a stuffed backpack.\nThe look of a Pallet Town original."),
        .palettes = {gObjectEventPal_PlayerFrlg, gTrainerPalette_Red, gTrainerBackPicPalette_Red},
        .layers = {
            [OUTFIT_PAL_OVERWORLD] = LAYERS_FRLG_OW,
            // The front pic draws hair with the same index as the skin's outline, so hair is left alone there.
            [OUTFIT_PAL_FRONT]     = {B(1) | B(2) | B(3), 0, B(12) | B(13), B(5) | B(6) | B(7)},
            [OUTFIT_PAL_BACK]      = LAYERS_FRLG_OW,
        },
        .avatarGfx = OUTFIT_AVATAR_FRLG(RED, BRENDAN),
        .decoratingGfx = OBJ_EVENT_GFX_RED_WATERING,
        .trainerPic = TRAINER_PIC_RED,
        .starter = TRUE,
        .defaultForGender = GENDER_COUNT,
    },
    [OUTFIT_LEAF] =
    {
        .name = COMPOUND_STRING("Kanto Sunhat"),
        .desc = COMPOUND_STRING("A wide sunhat and a shoulder bag for\nroute walks under the Kanto sun."),
        .palettes = {gObjectEventPal_PlayerFrlg, gTrainerPalette_Leaf, gTrainerBackPicPalette_Leaf},
        .layers = {
            [OUTFIT_PAL_OVERWORLD] = LAYERS_FRLG_OW,
            [OUTFIT_PAL_FRONT]     = {B(1) | B(2) | B(3), 0, B(12) | B(13), B(5) | B(6) | B(7)},
            [OUTFIT_PAL_BACK]      = LAYERS_FRLG_OW,
        },
        .avatarGfx = OUTFIT_AVATAR_FRLG(GREEN, MAY),
        .decoratingGfx = OBJ_EVENT_GFX_GREEN_WATERING,
        .trainerPic = TRAINER_PIC_LEAF,
        .starter = TRUE,
        .defaultForGender = GENDER_COUNT,
    },
    [OUTFIT_ETHAN] =
    {
        .name = COMPOUND_STRING("Johto Trailhead"),
        .desc = COMPOUND_STRING("A backwards cap and a zip jacket, the\nway New Bark Town kids wear them."),
        .palettes = {gObjectEventPal_Ethan, gTrainerPalette_Ethan, gTrainerBackPicPalette_Ethan},
        .layers = {
            [OUTFIT_PAL_OVERWORLD] = {B(2) | B(3),          B(5) | B(6), B(11) | B(12), B(13) | B(14)},
            [OUTFIT_PAL_FRONT]     = {B(7) | B(9) | B(10),  B(1) | B(3), B(11) | B(14), B(4) | B(5)},
            [OUTFIT_PAL_BACK]      = {B(9) | B(11) | B(15), B(3) | B(5), B(6) | B(7),   B(4) | B(8)},
        },
        .avatarGfx = OUTFIT_AVATAR_EMERALD(ETHAN, BRENDAN),
        .decoratingGfx = OBJ_EVENT_GFX_ETHAN_DECORATING,
        .trainerPic = TRAINER_PIC_ETHAN,
        .starter = TRUE,
        .defaultForGender = GENDER_COUNT,
    },
    [OUTFIT_KRIS] =
    {
        .name = COMPOUND_STRING("Johto Crystal"),
        .desc = COMPOUND_STRING("A cycling jacket and a bright cap that\nturn heads from Cherrygrove to Olivine."),
        .palettes = {gObjectEventPal_Kris, gTrainerPalette_Kris, gTrainerBackPicPalette_Kris},
        .layers = {
            [OUTFIT_PAL_OVERWORLD] = {B(2) | B(3),         B(5) | B(6) | B(8), B(11) | B(12),         B(13) | B(14)},
            [OUTFIT_PAL_FRONT]     = {B(4) | B(7) | B(12), B(8) | B(13),       B(5) | B(11),          B(1) | B(6)},
            [OUTFIT_PAL_BACK]      = {B(10) | B(11),       B(6) | B(7) | B(8), B(12) | B(13) | B(14), B(1) | B(2)},
        },
        .avatarGfx = OUTFIT_AVATAR_EMERALD(KRIS, MAY),
        .decoratingGfx = OBJ_EVENT_GFX_KRIS_DECORATING,
        .trainerPic = TRAINER_PIC_KRIS,
        .starter = TRUE,
        .defaultForGender = GENDER_COUNT,
    },
};

#undef B
#undef LAYERS_BRENDAN
#undef LAYERS_MAY
#undef LAYERS_FRLG_OW
#undef OUTFIT_AVATAR_EMERALD
#undef OUTFIT_AVATAR_FRLG
