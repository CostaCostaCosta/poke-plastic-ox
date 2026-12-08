#ifndef GUARD_CONSTANTS_OUTFITS_H
#define GUARD_CONSTANTS_OUTFITS_H

// Plastic Ox outfit system. Outfit ids are save data (one ownership bit each):
// append new outfits, never renumber or reuse an id. Register the outfit itself
// in src/data/plastic_ox_outfits.h.
#define OUTFIT_NONE     0
#define OUTFIT_BRENDAN  1
#define OUTFIT_MAY      2
#define OUTFIT_RED      3
#define OUTFIT_LEAF     4
#define OUTFIT_ETHAN    5
#define OUTFIT_KRIS     6
#define OUTFIT_COUNT    7

// Ownership bits reserved in SaveBlock3. Raising this is a save format change.
#define OUTFIT_SAVE_CAPACITY 64

// Recolourable layers. Colour index 0 on any layer keeps the outfit's own colours.
#define OUTFIT_LAYER_SKIN       0
#define OUTFIT_LAYER_HAIR       1
#define OUTFIT_LAYER_PRIMARY    2
#define OUTFIT_LAYER_SECONDARY  3
#define OUTFIT_LAYER_COUNT      4

#endif // GUARD_CONSTANTS_OUTFITS_H
