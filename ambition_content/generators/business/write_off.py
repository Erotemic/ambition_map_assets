"""The Write-Off, under Exchange Street, its pawn shop, and the Paper Trail,
the tunnel that goes west from it under Records & Processing and comes up in
Founders' Plaza (`docs/planning/game/business-dimension.md`).

    [ Founders' Plaza ]        [ Records ] ==== [ Exchange Street ]
          | door                  (its shredder)        | through the floor
    [ the Paper Trail ] ============================ [ the Write-Off ]
                                                           | door
                                                     [ the pawn shop ]
"""
from __future__ import annotations

from _put import FRONT, art, bays, behind, chest, floor_way, foe, left, on, painted, walk, way_out
from district_kit import WALL, door, edge, ledge, resident, solid, start, supports

QUARTER = "business_write_off"
PAWN = "business_pawn_shop"
TRAIL = "business_paper_trail"

ROOMS_AT = {
    QUARTER: ((5120, 768), (2560, 1152)),
    PAWN: ((5680, 1984), (1152, 640)),
    TRAIL: ((2560, 1280), (2560, 640)),
}

G = 1024
STAIR = (1360, 1488)


def quarter(street, street_zone):
    w, h = ROOMS_AT[QUARTER][1]
    return [
        *bays("slum_back", 0, 32, 640, 4),
        art("slum_west", 108, 362), art("slum_east", 1688, 326), art("pawn_front", 548, 636), art("pawn_sign", 1086, 786),
        art("slum_linen", 462, 470), art("slum_drip", 1190, 828), art("slum_drip", 2330, 640), on("slum_shack", 2292, G, 160), on("slum_rubbish", 1110, G, 60),
        *[on("street_lamp", x, G, 136) for x in (52, 1620)],
        solid("ground", 0, G, w, h - G), solid("west_wall", 0, 32, WALL, G - 96 - 32), solid("east_wall", w - WALL, 32, WALL, G - 32),
        # The city above is the ceiling, but for the stair.
        solid("ceiling_west", 0, 0, STAIR[0], 32), solid("ceiling_east", STAIR[1], 0, w - STAIR[1], 32),
        floor_way("write_off_to_exchange", "up to Exchange Street", STAIR[0], 0, STAIR[1] - STAIR[0], street, street_zone),
        edge("write_off_to_trail", "to the Paper Trail", 0, G, TRAIL, "trail_to_write_off"),
        start(QUARTER, 1300, G),
        *[ledge(f"stair_{n}", 1424 if n % 2 else 1296, y, 128) for n, y in enumerate(range(960, 0, -64))], supports(1296, 48, 256, G - 48),
        *walk("iron", "bin", 1000, 912, 100), ledge("pawn_name", 552, 798, 536), *walk("iron", "pawn_bracket", 1092, 716, 80), ledge("pawn_roof", 552, 640, 536),
        *walk("iron", "west_escape", 492, 552, 64), ledge("west_roof", 112, 448, 376), chest("the rent, for the rent collector", "currency:65", 300, 448),
        *[part for n, y in enumerate((912, 800, 688, 576, 480)) for part in walk("iron", f"east_escape_{n}", 1632, y, 64)], ledge("east_roof", 1692, 384, 576),
        ledge("shack_roof", 2300, 896, 210), chest("someone else's savings", "currency:50", 2130, 384),
        painted(door("write_off_pawn_door", "into the pawn shop", 932, G, PAWN, "pawn_door")),
        foe(QUARTER, 0, "loan_shark", 420, G, 48, 84), foe(QUARTER, 1, "loan_shark", 1960, G, 48, 84), foe(QUARTER, 2, "vulture", 1900, 300, 60, 66),
    ]


def pawn():
    w, h = ROOMS_AT[PAWN][1]
    g = 576
    return [
        *bays("pawn_wall", 0, g - 496, 288, 4), art("pawn_shelves", 190, 250), art("pawn_wall_goods", 540, 180), art("pawn_clocks", 930, 150),
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, g - 496), solid("west_wall", 0, 80, WALL, g - 80), solid("east_wall", w - WALL, 80, WALL, g - 80),
        way_out("pawn_door", "out to the Write-Off", 72, g, QUARTER, "write_off_pawn_door"),
        start(PAWN, 150, g),
        *behind("npc_iomal_underfoot", "business_iomal", 690, g, up=32, face="Left"), on("pawn_counter", 560, g, 80, **FRONT),
        left(resident("npc_business_vig", "business_vig", 990, g, w=36, h=76)),
    ]


def trail(plaza, plaza_zone):
    w, h = ROOMS_AT[TRAIL][1]
    g = 512
    return [
        *bays("trail_wall", 0, 96, 320, 8), *bays("trail_tubes", 0, 166, 640, 4), art("trail_shreds", 1260, 112), on("trail_heap", 1210, g, 104), on("trail_cart", 520, g, 72), on("trail_cart", 1980, g, 72),
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 96), solid("west_wall", 0, 96, WALL, g - 96), solid("east_wall", w - WALL, 96, WALL, g - 96 - 96),
        way_out("trail_door", "up to Founders' Plaza", 80, g, plaza, plaza_zone),
        edge("trail_to_write_off", "to the Write-Off", w - WALL, g, QUARTER, "write_off_to_trail"),
        start(TRAIL, 150, g),
        ledge("heap", 1286, 432, 148), *walk("iron", "tube_walk", 1470, 320, 420), ledge("cart_1", 536, 454, 130), ledge("cart_2", 1996, 454, 130),
        chest("a bearer bond, in strips", "currency:40", 1760, 320),
        foe(TRAIL, 0, "paper_tiger", 900, g, 64, 64), foe(TRAIL, 1, "paper_tiger", 2280, g, 64, 64),
    ]


INSIDE = ((PAWN, pawn, "THE PAWN SHOP", "business_office"),)
