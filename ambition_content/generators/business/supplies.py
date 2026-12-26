"""Supply Row and Surprise Supplies, west of Arm's Length Lane
(`docs/planning/game/business-dimension.md`).

    [the closet]
         | door
    [ Surprise Supplies ]
      | roof    | shop door
    [ Supply Row: the yard and its crane | the warehouse | the shop ] ==== [ the lane ]

- The yard's crates go up to the pallet lift of the crane, and the lift goes to
  the roof. The front of the shop is a climb of its own.
- Inside, the racks of the warehouse are the way from the shop to the office
  over it and to the roof stair.
- The HELP WANTED sign is on the pavement only while the vacancy is open
  (`VACANCY`). The vacancy opens with the ninja village's rank, and stays open
  until someone has the post (`business_vacancy_filled`).
"""
from __future__ import annotations

from _put import FRONT, art, bays, behind, chest, foe, lift, on, painted, walk, way_out
from district_kit import WALL, door, edge, ledge, resident, sign, solid, start

ROW = "business_supply_row"
SHOP = "business_surprise_supplies"
CLOSET = "business_surprise_closet"

ROOMS_AT = {
    ROW: ((-4224, -448), (2304, 1216)),
    SHOP: ((-4000, -1664), (2048, 1152)),
    CLOSET: ((-4000, -2176), (640, 448)),
}

VACANCY = "world.flag_set ninja_village_rank_awarded and not world.flag_set business_vacancy_filled"
#: Zorlack has the post here until Slop Solutions asks for him (`slop.PROMOTED`).
HIRED = "world.flag_set business_vacancy_filled and not world.flag_set business_zorlack_promoted"

G = 1088
ROOF, SHOP_ROOF = 576, 704
#: The office over the shop, and the walk to the roof stair.
OFFICE, TOP = 656, 320
RACKS = ((960, G), (1400, G), (1744, G), (1400, 704))


def row(lane, lane_zone, campus, campus_zone):
    w, h = ROOMS_AT[ROW][1]
    return [
        art("supply_crane", 116, 664), art("supply_crates", 190, 890), art("supply_front", 808, 464),
        art("supply_sign_goods", 1520, 454), art("supply_sign_box", 1520, 476),
        on("supply_forklift", 652, G, 80), *[on("street_lamp", x, G, 136) for x in (60, 1990, 2190)],
        solid("paving", 0, G, w, h - G),
        solid("west_wall", 0, 0, WALL, G - 96), solid("east_wall", w - WALL, 0, WALL, G - 96),
        edge("supply_to_campus", "to Slop Solutions", 0, G, campus, campus_zone),
        edge("supply_to_lane", "to Arm's Length Lane", w - WALL, G, lane, lane_zone),
        start(ROW, 2120, G),
        ledge("crates_1", 200, 1024, 150), ledge("crates_2", 350, 960, 130), ledge("crates_3", 480, 896, 140), ledge("crane_beam", 120, 668, 686),
        *lift("yard_lift", "business_supply_lift", ((704, 880), (704, 592)), 136),
        ledge("roof", 812, ROOF, 592), ledge("stair_hut", 1160, 468, 116),
        painted(door("supply_roof_door", "down into the warehouse", 1190, ROOF, SHOP, "shop_roof_door")),
        painted(door("supply_shop_door", "into Surprise Supplies", 1561, G, SHOP, "shop_door")),
        ledge("awning", 1418, 960, 524), ledge("sign_rail", 1416, 882, 528), ledge("sign_top", 1416, 798, 528), ledge("shop_roof", 1400, SHOP_ROOF, 568),
        ledge("carton", 1572, 590, 236), chest("a free sample", "currency:35", 1652, 590),
        resident("help_wanted_sign", "business_help_wanted", 1670, G, w=44, h=60, present_when=VACANCY),
        foe(ROW, 0, "paper_tiger", 1080, G, 64, 64),
    ]


def shop():
    w, h = ROOMS_AT[SHOP][1]
    racks = [on("supply_rack", x, foot, 384) for x, foot in RACKS]
    beams = [ledge(f"rack_{x}_{foot}_{n}", x, foot - 384 + 128 * n, 288) for x, foot in RACKS for n in range(3)]
    return [
        *bays("supply_ware_high", 768, 32, 256, 5), *bays("supply_ware_wall", 768, 560, 256, 5),
        *bays("supply_shop_wall", 16, 668, 256, 3), *bays("supply_shop_wall", 16, 236, 256, 3),
        *racks,
        on("supply_shelves", 130, G, 176), on("supply_shelves", 528, G, 176),
        art("supply_bunting", 210, 290), art("supply_rota", 600, 440), on("associates_plant", 40, OFFICE, 96), on("associates_water_cooler", 720, OFFICE, 84), on("associates_coat_rack", 540, OFFICE, 92),
        solid("floor", 0, G, w, h - G), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, G - 32), solid("east_wall", w - WALL, 32, WALL, G - 32),
        solid("over_the_office", WALL, 32, 784, 204), solid("office_floor", WALL, OFFICE, 784, 16),
        solid("shop_partition", 784, OFFICE + 16, 16, G - 128 - OFFICE - 16), solid("office_partition", 784, 236, 16, OFFICE - 128 - 236),
        way_out("shop_door", "out to Supply Row", 72, G, ROW, "supply_shop_door"),
        start(SHOP, 150, G),
        *beams,
        *walk("supply", "office_landing", 800, OFFICE, 136),
        *lift("rack_lift", "business_supply_lift", ((1324, G - 8), (1324, TOP + 16)), 136),
        *walk("supply", "roof_walk", 816, TOP, 420),
        way_out("shop_roof_door", "up to the roof", 890, TOP, ROW, "supply_roof_door"),
        door("shop_closet_door", "the surprise closet", 880, G, CLOSET, "closet_door"),
        sign("shop_sign_closet", 880, G - 150, "SURPRISE CLOSET", 200),
        *behind("npc_business_rhea_ream", "business_rhea", 430, G, up=32), on("supply_counter", 330, G, 78, **FRONT),
        resident("npc_ninja_shadow_oni_leader", "business_zorlack_supplies", 1716, G, w=34, h=71, present_when=HIRED),
        resident("npc_business_janet", "business_janet", 330, OFFICE), on("supply_janet_desk", 350, OFFICE, 74, **FRONT),
        chest("a carton that nobody ordered", "currency:60", 1510, 704 - 384),
    ]


def closet():
    w, h = ROOMS_AT[CLOSET][1]
    g = 400
    return [
        art("supply_closet_wall", 16, 32),
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, g - 32), solid("east_wall", w - WALL, 32, WALL, g - 32),
        way_out("closet_door", "back to the warehouse", 80, g, SHOP, "shop_closet_door"),
        start(CLOSET, 130, g),
        foe(CLOSET, 0, "surprise_elemental", 400, 260, 48, 48), foe(CLOSET, 1, "surprise_elemental", 520, 330, 48, 48),
        chest("the last box on the shelf", "currency:25", 540, g),
    ]


INSIDE = ((SHOP, shop, "SURPRISE SUPPLIES", "business_office"), (CLOSET, closet, None, "business_office"))
