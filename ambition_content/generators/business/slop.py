"""The campus of Slop Solutions, at the west end of Capital, and its works
(`docs/planning/game/business-dimension.md`).

- The campus: the tank farm (a ladder, then the lids), the main over it, and
  the window cleaners' skip up the tower.
- The works: the atrium, three vats that fill, the line of evaluation and what
  comes off it. Over the atrium is the office of the assistant regional
  manager, which nobody has. The skip goes to it and to the high walk.
"""
from __future__ import annotations

from _put import FRONT, art, bays, behind, chest, foe, ladder, lift, on, painted, walk, way_out
from district_kit import WALL, door, edge, entity, ledge, resident, sign, solid, start

CAMPUS = "business_slop_campus"
WORKS = "business_slop_works"

ROOMS_AT = {
    CAMPUS: ((-6784, -704), (2560, 1472)),
    WORKS: ((-7100, -2240), (2864, 1472)),
}

G = 1344
#: The office over the atrium has its assistant regional manager.
PROMOTED = "world.flag_set business_zorlack_promoted"
TANKS = ((150, 1088), (370, 1024), (590, 1088))
#: The works: the floor, the manager's floor, the high walk, the vats, the pit.
FLOOR, OFFICE, WALK = 1376, 896, 704
VATS = (780, 1200, 1620)
PIT = (1980, 2300)

CAMPUS_LADDERS = ladder((288, 1072, 32, 272))


def campus(row, row_zone):
    w, h = ROOMS_AT[CAMPUS][1]
    return [
        art("slop_pipe", 236, 952), art("slop_tanks", 138, 1012), art("slop_tower", 884, 288), art("slop_doors", 1198, 1204), on("slop_fountain", 1760, G), on("slop_lorry", 2140, G),
        *[on("street_lamp", x, G) for x in (820, 1722)],
        solid("paving", 0, G, w, h - G), solid("west_wall", 0, 0, WALL, G), solid("east_wall", w - WALL, 0, WALL, G - 96),
        edge("campus_to_supply", "to Supply Row", w - WALL, G, row, row_zone),
        start(CAMPUS, 2420, G),
        *[ledge(f"tank_{n}", x - 8, top, 196) for n, (x, top) in enumerate(TANKS)],
        ledge("main", 240, 958, 770), ledge("podium", 888, 1088, 824),
        *lift("cleaners_skip", "business_slop_skip", ((920, 1080), (920, 388)), 144, speed=72.0),
        ledge("tower_roof", 984, 372, 632), chest("the cleaners' tin", "currency:80", 1420, 372),
        painted(door("campus_front_door", "into Slop Solutions", 1276, G, WORKS, "works_door")),
        foe(CAMPUS, 0, "npc_ai_slop", 1580, G, 36, 36), foe(CAMPUS, 1, "npc_ai_slop", 1960, G, 36, 36), foe(CAMPUS, 2, "npc_ai_slop", 460, 1024, 36, 36),
    ]


def works():
    w, h = ROOMS_AT[WORKS][1]
    vats = []
    for x in VATS:
        y = FLOOR - 320
        vats += [art("slop_spout", x + 100, WALK + 12), art("slop_fall", x + 106, WALK + 60), art("slop_vat_slop", x, y - 2), art("slop_vat", x - 8, y)]
    return [
        *bays("slop_works_wall", 624, 32, 320, 7), *bays("slop_works_wall", 624, 480, 320, 7), *bays("slop_works_wall", 624, 928, 320, 7),
        *bays("slop_works_wall", 0, 32, 304, 2), *bays("slop_works_wall", 0, 480, 304, 2), *bays("slop_hall_wall", 16, FLOOR - 460, 304, 2),
        *vats,
        art("slop_metrics", 1010, 440), art("slop_office", 60, OFFICE - 176), on("slop_office_desk", 130, OFFICE),
        art("slop_belt", 1930, 1004), on("slop_heap", 2380, FLOOR), art("slop_pool", PIT[0], FLOOR + 32),
        on("associates_plant", 540, FLOOR), on("associates_sofa", 100, FLOOR),
        solid("floor_west", 0, FLOOR, PIT[0], h - FLOOR), solid("floor_east", PIT[1], FLOOR, w - PIT[1], h - FLOOR),
        entity("HazardBlock", PIT[0], h - 32, PIT[1] - PIT[0], 32, name="the overflow"),
        solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, FLOOR - 32), solid("east_wall", w - WALL, 32, WALL, FLOOR - 32),
        way_out("works_door", "out to the campus", 72, FLOOR, CAMPUS, "campus_front_door"),
        start(WORKS, 150, FLOOR),
        # The atrium's ceiling is the floor of the office that nobody has.
        solid("office_floor", WALL, OFFICE, 608, 20),
        sign("works_sign_office", 240, OFFICE - 214, "ASSISTANT REGIONAL MANAGER", 340),
        resident("npc_ninja_shadow_oni_leader_business", "business_zorlack_slop", 340, OFFICE, w=34, h=71, present_when=PROMOTED),
        behind("npc_business_moira_volume", "business_moira", 370, FLOOR), on("slop_reception", 250, FLOOR),
        resident("npc_business_janet", "business_janet_slop", 596, FLOOR, present_when="world.flag_set business_merged"),
        *lift("works_skip", "business_slop_skip", ((698, FLOOR - 8), (698, WALK + 8)), 144),
        # Between the vats, up to their lids; and the grate over the pit.
        *[part for x in (*VATS[1:], VATS[2] + 420) for n, y in enumerate((1264, 1176)) for part in walk("slop", f"vat_step_{x}_{n}", x - 112, y, 100)],
        *[ledge(f"vat_lid_{x}", x - 6, FLOOR - 286, 312) for x in VATS],
        *walk("slop", "pit_grate", 2108, FLOOR, 64, held=False),
        ledge("belt", 1930, 1040, 480),
        *walk("slop", "high_walk", 790, WALK, 1180),
        *walk("slop", "east_step", 2040, 624, 130), *walk("slop", "east_loft", 2230, 544, 420),
        sign("works_sign_line", 2170, 940, "EVALUATION (BY THE CUSTOMER)", 340),
        chest("a quarterly bonus", "currency:90", 2520, 544),
        foe(WORKS, 0, "npc_ai_slop", 1430, WALK, 36, 36), foe(WORKS, 1, "npc_ai_slop", 1760, WALK, 36, 36), foe(WORKS, 2, "npc_ai_slop", 1160, FLOOR, 36, 36),
        foe(WORKS, 3, "npc_ai_slop", 2440, FLOOR, 36, 36), foe(WORKS, 4, "npc_ai_slop", 2330, 544, 36, 36),
    ]


INSIDE = ((WORKS, works, "SLOP SOLUTIONS: THE WORKS", "business_office"),)
