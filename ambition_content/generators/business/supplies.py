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
  (`VACANCY`). The vacancy opens at the end of Zorlack's story with his clan, and stays open
  until someone has the post (`business_vacancy_filled`).
- Inside, the rooms join by their sides (Jon: a door goes into a building, not
  from room to room): the closet is west of the office, the dock is east of the
  warehouse.
- The loading dock opens when Zorlack has the post. Its fight is the last box
  of his rubric but one: then Slop Solutions writes to him.
"""
from __future__ import annotations

from _put import FRONT, art, bays, behind, chest, foe, lift, on, painted, walk, way_out
from district_kit import WALL, door, edge, entity, ledge, resident, sign, solid, start

ROW = "business_supply_row"
SHOP = "business_surprise_supplies"
CLOSET = "business_surprise_closet"
DOCK = "business_loading_dock"

ROOMS_AT = {
    ROW: ((-4224, -448), (2304, 1216)),
    SHOP: ((-4000, -4208), (2048, 1152)),
    CLOSET: ((-4640, -3952), (640, 448)),
    DOCK: ((-1952, -3760), (1792, 768)),
}

#: Nothing sets `zorlack_clan_story_done` yet: it is for the end of his story with the clan
#: (Jon, 2026-12-28: he is only in Pirates and Ninjas until much later).
VACANCY = "world.flag_set zorlack_clan_story_done and not world.flag_set business_vacancy_filled"
#: Zorlack has the post here until Slop Solutions asks for him (`slop.PROMOTED`).
HIRED = "world.flag_set business_vacancy_filled and not world.flag_set business_zorlack_promoted"

#: Zorlack has bought the firm, and Janet has a desk at Slop Solutions.
MERGED = "world.flag_set business_merged"

G = 1088
ROOF, SHOP_ROOF = 576, 704
#: The office over the shop, and the walk to the roof stair.
OFFICE, TOP = 656, 320
RACKS = ((960, G), (1400, G), (1744, G), (1400, 704))
#: The fight for the dock: its waves are in `data/encounters/goblin_encounter.ron`.
TAKEOVER = "business_supplies.takeover"


def row(lane, lane_zone, campus, campus_zone):
    w, h = ROOMS_AT[ROW][1]
    return [
        art("supply_crane", 116, 664), art("supply_crates", 190, 890), art("supply_front", 808, 464), art("supply_shop_door", 1545, 989), art("supply_roof_door", 1184, 494),
        art("supply_sign_goods", 1520, 454), art("supply_sign_box", 1520, 476),
        on("supply_forklift", 652, G), *[on("street_lamp", x, G) for x in (60, 1990, 2190)],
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
        entity("Prop", 1648, G - 60, 44, 60, kind="help_wanted_sign", breakable=False, name="Vacancy sign", present_when=VACANCY),
        entity("Switch", 1648, G - 60, 44, 60, id="vacancy", name="Help Wanted", prop="Vacancy sign",
               prompt="Read the sign", dialogue_id="business_help_wanted", present_when=VACANCY),
        foe(ROW, 0, "paper_tiger", 1120, G, 64, 64), foe(ROW, 1, "hostile_takeover", 860, G, 56, 64),
    ]


def shop():
    w, h = ROOMS_AT[SHOP][1]
    racks = [on("supply_rack", x, foot) for x, foot in RACKS]
    beams = [ledge(f"rack_{x}_{foot}_{n}", x, foot - 384 + 128 * n, 288) for x, foot in RACKS for n in range(3)]
    return [
        *bays("supply_ware_high", 768, 32, 256, 5), *bays("supply_ware_wall", 768, 560, 256, 5),
        *bays("supply_shop_wall", 16, 668, 256, 3), *bays("supply_shop_wall", 16, 236, 256, 3),
        *racks,
        on("supply_shelves", 130, G), on("supply_shelves", 528, G),
        art("supply_bunting", 210, 290), art("supply_rota", 600, 440), on("associates_plant", 110, OFFICE), on("associates_water_cooler", 720, OFFICE), on("associates_coat_rack", 540, OFFICE),
        solid("floor", 0, G, w, h - G), solid("ceiling", 0, 0, w, 32), solid("west_wall_high", 0, 32, WALL, OFFICE - 96 - 32), solid("west_wall", 0, OFFICE, WALL, G - OFFICE), solid("east_wall", w - WALL, 32, WALL, G - 96 - 32),
        solid("over_the_office", WALL, 32, 784, 204), solid("office_floor", WALL, OFFICE, 784, 16),
        solid("shop_partition", 784, OFFICE + 16, 16, G - 128 - OFFICE - 16), solid("office_partition", 784, 236, 16, OFFICE - 128 - 236),
        way_out("shop_door", "out to Supply Row", 72, G, ROW, "supply_shop_door"),
        start(SHOP, 150, G),
        *beams,
        *walk("supply", "office_landing", 800, OFFICE, 136),
        *lift("rack_lift", "business_supply_lift", ((1324, G - 8), (1324, TOP + 16)), 136),
        *walk("supply", "roof_walk", 816, TOP, 420),
        way_out("shop_roof_door", "up to the roof", 890, TOP, ROW, "supply_roof_door"),
        edge("shop_to_closet", "the surprise closet", 0, OFFICE, CLOSET, "closet_to_shop"),
        # A shutter stands in the way to the dock until Zorlack has the post.
        entity("LockWall", w - 48, G - 96, 32, 96, id="shop_dock_shutter", name="the dock's shutter", gated_by="world.flag_set business_vacancy_filled"),
        edge("shop_to_dock", "the loading dock", w - WALL, G, DOCK, "dock_to_shop"),
        behind("npc_business_rhea_ream", "business_rhea", 430, G), on("supply_counter", 330, G),
        resident("npc_ninja_shadow_oni_leader_business", "business_zorlack_supplies", 1716, G, w=34, h=71, present_when=HIRED),
        resident("npc_business_janet", "business_janet", 330, OFFICE, present_when=f"not {MERGED}"), on("supply_janet_desk", 350, OFFICE),
        # Loose over the racks, before the player finds the closet.
        foe(SHOP, 0, "surprise_elemental", 1290, 560, 44, 48),
        chest("a carton that nobody ordered", "currency:60", 1510, 704 - 384),
    ]


#: The top of the lower shelves of the closet (`closet_wall`).
SHELF = 212


def closet():
    w, h = ROOMS_AT[CLOSET][1]
    g = 400
    return [
        art("supply_closet_wall", 16, 32),
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, g - 32), solid("east_wall", w - WALL, 32, WALL, g - 96 - 32),
        edge("closet_to_shop", "back to the office", w - WALL, g, SHOP, "shop_to_closet"),
        start(CLOSET, 560, g),
        # You met it loose in the warehouse. This one of the boxes is not a box.
        foe(CLOSET, 0, "surprise_elemental_box", 236, SHELF, 44, 48),
        chest("the last box on the shelf", "currency:25", 40, g),
    ]


def dock():
    """The loading dock, and the one fight of the firm: hostile takeovers want
    the nine o'clock pallets. The roller doors are shut; they came in anyway.
    The wall shuts the way back while the fight is on, and the bell sets it
    again."""
    w, h = ROOMS_AT[DOCK][1]
    g = 640
    return [
        *bays("supply_ware_wall", 0, 112, 256, 7),
        *[on("supply_dock_door", x, g) for x in (600, 980, 1360)],
        on("supply_forklift", 118, g),
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 112), solid("west_wall", 0, 112, WALL, g - 96 - 112), solid("east_wall", w - WALL, 112, WALL, g - 112),
        edge("dock_to_shop", "back to the warehouse", 0, g, SHOP, "shop_to_dock"),
        start(DOCK, 110, g),
        entity("Switch", 300, g - 32, 24, 32, id="dock_bell", name="the nine o'clock bell", prompt="Ring for the next delivery", action="ResetEncounter", target_encounter=TAKEOVER),
        entity("LockWall", 380, 112, 32, g - 112, id="dock_shutter", name="the dock's shutter"),
        entity("EncounterTrigger", 480, 112, 64, g - 112, id=TAKEOVER, name="the hostile takeover", camera_zoom=1.15, reward="currency:120"),
        *walk("supply", "dock_walk_west", 640, g - 112, 192), *walk("supply", "dock_walk_high", 928, g - 208, 256), *walk("supply", "dock_walk_east", 1280, g - 112, 192),
    ]


INSIDE = ((DOCK, dock, "THE LOADING DOCK", "business_office"), (SHOP, shop, "SURPRISE SUPPLIES", "business_office"), (CLOSET, closet, None, "business_office"))
