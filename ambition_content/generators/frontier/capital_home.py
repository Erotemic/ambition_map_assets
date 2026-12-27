"""Oiler's building in the capital: the shop, the stair, and the family's
rooms on the loft, where Scout has a cot.

The art is in pieces (`targets/props/frontier_workshop_props.py`), furthest
back first, so move or repeat a piece here. The windows are openings: the city
behind the room shows in them.
"""

from district_kit import WALL, breakable_prop, entity, prop, resident, solid, start
from rail_line import hidden

ROOM = "frontier_capital_workshop"
SIZE = (1760, 1152)
#: The shop's floor, the loft's, and the walks between them.
FLOOR, LOFT, GANTRY = 1072, 512, 880
LOFT_END = 976
#: The stair: its foot, past which there is room to turn round.
FOOT = 1656
BAY = 192

#: What Scout keeps on the shelf over the cot: `(kind, size, since)`.
KEEPSAKES = (
    ("workshop_keep_coal", (22, 18), "west_line_clear"),
    ("workshop_keep_star", (20, 22), "west_bear_in_custody"),
    ("workshop_keep_card", (20, 24), "west_date_over"),
    ("workshop_keep_damper", (24, 20), "west_wagon_mended"),
    ("workshop_keep_declaration", (24, 26), "west_galwah_died"),
)


def dressing():
    count = iter(range(1000))

    def put(kind, x, y, w, h, **fields):
        return prop(f"{kind}_{next(count)}", f"workshop_{kind}", x, y, w, h, draw="Structure", **fields)

    def loose(kind, x, y, w, h, hp=1, look=None):
        return breakable_prop(f"shop_{kind}_{next(count)}", look or f"workshop_{kind}", x, y + h, w, h, max_hp=float(hp),
                              respawn="OnRoomReload", draw="Structure")

    def light(name, x, y, radius, color="#ffc981", intensity=0.6):
        return entity("LightSource", x - 16, y - 16, 32, 32, name=name, radius=radius, color=color, intensity=intensity)

    bays = [16 + BAY * i for i in range(9)]
    lower, under = FLOOR - 528, LOFT + 34
    shop_lights = [(x, lower) for x in (bays[1], bays[3], bays[5])] + [(x, 16) for x in (bays[6], bays[7])]
    home_lights = (bays[1], bays[3])
    return [
        # The brick, up to the roof where there is no loft.
        *[put("window_bay" if (x, lower) in shop_lights else "wall_bay", x, lower, BAY, 528) for x in bays],
        *[put("window_bay" if (x, 16) in shop_lights else "wall_bay", x, 16, BAY, 528) for x in bays[5:]],
        *[part for x, y in shop_lights for part in (loose("pane", x + 38, y + 150, 116, 168), put("window", x + 30, y + 142, 132, 184))],
        *[put("column", x, lower, 24, 528) for x in (196, 580, 964, 1348, 1732)],
        *[put("column", x, 16, 24, 528) for x in (1348, 1732)],
        # The loft's paper and boards.
        *[put("home_window_bay" if x in home_lights else "home_wall_bay", x, 16, BAY, 496) for x in bays[:5]],
        *[part for x in home_lights for part in (
            loose("home_pane", x + 58, 266, 76, 116), put("home_window", x + 50, 258, 92, 132),
            put("curtain", x + 34, 250, 36, 142), put("curtain", x + 122, 250, 36, 142, flip_x=True))],
        put("column", 964, 16, 24, 496),
        *[put("loft_edge", x, LOFT, BAY, 34) for x in bays[:5]],
        # The shop, from the street door to the loading bay.
        put("street_door", 70, FLOOR - 104, 76, 104),
        put("coat_pegs", 184, FLOOR - 122, 62, 54),
        put("stove", 308, under, 40, 526),
        put("tools_oiler", 424, FLOOR - 124, 70, 45),
        put("hoist_pump", 610, under, 96, 286),
        put("sandbag", 700, FLOOR - 128, 44, 104, present_when="world.flag_set west_fia_practices and not world.flag_set west_sandbag_split"),
        put("sandbag_split", 700, FLOOR - 128, 44, 104, present_when="world.flag_set west_sandbag_split"),
        prop("bench_sovereign", "workshop_sovereign", 440, FLOOR - 101, 42, 34, draw="Structure",
             present_when="world.flag_set west_fia_home and not world.flag_set west_sovereign_on"),
        put("oiler_bench", 390, FLOOR - 69, 126, 69),
        put("tools_fia", 912, FLOOR - 128, 70, 45),
        put("fia_bench", 872, FLOOR - 72, 132, 72),
        put("parts_shelf", 1140, FLOOR - 121, 88, 121),
        put("bay_door", 1290, FLOOR - 140, 116, 140),
        put("gantry", 762, GANTRY, 352, 40),
        *[put("bracket_shelf", x, y, 160, 36) for x, y in ((588, FLOOR - 64), (610, GANTRY + 64))],
        *[put("pendant_lamp", x, under, 40, 171) for x in (433, 918)],
        # The family's rooms, from Scout's cot to the head of the stair.
        put("keepsake_shelf", 30, 380, 120, 22),
        *[put(kind.removeprefix("workshop_"), 40 + 27 * i, 381 - h, w, h, present_when=f"world.flag_set {since}")
          for i, (kind, (w, h), since) in enumerate(KEEPSAKES)],
        put("chalk_ring", 440, 344, 94, 74),
        put("pendant_lamp", 635, 16, 40, 171),
        prop("scout_cot", "workshop_scout_cot", 36, LOFT - 74, 108, 74, draw="Structure"),
        prop("fia_bed", "workshop_bed_fia", 196, LOFT - 54, 108, 54, draw="Structure", present_when="not world.flag_set west_doctor_out"),
        prop("galwah_bed", "workshop_bed_galwah", 196, LOFT - 74, 108, 74, draw="Structure", present_when="world.flag_set west_doctor_out"),
        prop("doctor_case", "workshop_doctor_case", 356, LOFT - 26, 36, 26, draw="Structure",
             present_when="world.flag_set west_doctor_out and world.flag_set west_errand_case"),
        prop("oiler_bed", "workshop_bed_oiler", 436, LOFT - 54, 108, 54, draw="Structure"),
        put("rug", 592, LOFT - 7, 126, 8),
        put("supper_table", 609, LOFT - 30, 92, 30),
        put("supper", 620, LOFT - 44, 70, 15),
        loose("chair", 582, LOFT - 37, 24, 37, look="saloon_chair"),
        put("range", 776, 16, 60, 496),
        # The kettle on the range steams.
        prop("range_steam", "workshop_range_steam", 782, 408, 26, 46, draw="Structure"),
        put("dresser", 852, LOFT - 95, 60, 95),
        loose("plates", 858, LOFT - 95 + 22 - 16, 48, 16),
        loose("mugs", 858, LOFT - 95 + 38 - 14, 48, 14),
        # The stair stands in front of all of it.
        put("stair", LOFT_END, LOFT - 44, FOOT - LOFT_END, FLOOR - LOFT + 44),
        light("shop_lamp_oiler", 453, 720, 290),
        light("shop_lamp_fia", 938, 720, 290),
        light("shop_fire", 328, 1046, 110, "#ff9a4a"),
        light("home_lamp", 655, 190, 300),
        light("home_fire", 794, 488, 110, "#ff9a4a"),
        light("scout_charge", 56, LOFT - 72, 60, "#6fe3da", 0.4),
    ]


def workshop(threshold, market, salvage):
    w, h = SIZE
    label = lambda name, x, floor: entity("DebugLabel", x, floor - 24, 1, 1, name=name, text="")
    return [
        *dressing(),
        solid("floor", 0, FLOOR, w, h - FLOOR),
        solid("west_wall", 0, 0, WALL, FLOOR),
        solid("east_wall", w - WALL, 0, WALL, FLOOR),
        solid("ceiling", 0, 0, w, WALL),
        start(ROOM, 800, FLOOR),
        threshold("capital_shop_market", "out to Terrace Market", 108, market, "capital_market_shop", FLOOR),
        threshold("capital_shop_salvage", "out to the salvage yard", 1348, salvage, "capital_salvage_shop", FLOOR),
        hidden("shop_practice", 500, FLOOR, 260),
        hidden("shop_loft", WALL, LOFT, LOFT_END - WALL),
        hidden("shop_gantry_1", 588, FLOOR - 64, 160),
        hidden("shop_gantry_2", 610, GANTRY + 64, 160),
        hidden("shop_gantry_3", 762, GANTRY, 352),
        entity("SurfaceChain", LOFT_END, LOFT - 16, 16, 16, name="shop_stair",
               points=f"{LOFT_END},{LOFT}; {FOOT},{FLOOR}", fill=False),
        # Until the player gets to the West he is at the Drain Market.
        resident("npc_oiler", "capital_oiler", 398, FLOOR, brain="walks_to_town", w=36, h=69, present_when="world.flag_set intro_siding_arrival_seen"),
        label("shop_oiler", 398, FLOOR),
        label("shop_counter", 300, FLOOR),
        resident("npc_fia", "capital_fia", 888, FLOOR, brain="walks_to_town", w=34, h=64),
        label("shop_fia", 888, FLOOR),
        label("shop_parts", 1160, FLOOR),
        label("shop_brackets", 690, FLOOR),
        # The end of the gantry, by the window that Galwah comes in at.
        label("shop_window", 1072, GANTRY),
        # Supper: at the range, at the table and by the window.
        label("home_oiler", 800, LOFT),
        label("home_fia", 700, LOFT),
        label("home_galwah", 480, LOFT),
        label("home_scout", 610, LOFT),
        # Fia as she comes home from the outcrop (`cutscenes/west.ron`).
        resident("npc_fia_touched", "capital_fia_touched", 700, LOFT, brain="walks_to_town", w=34, h=64, present_when="world.flag_set west_fia_home"),
        resident("npc_capital_doctor", "errand_waiting", 336, LOFT, w=36, h=65, present_when="world.flag_set west_doctor_out"),
        resident("npc_frontier_sheriff", "capital_sheriff", 690, FLOOR, w=36, h=66,
                 present_when="world.flag_set west_line_clear and not world.flag_set west_witnesses_agreed"),
        # Again with the verdict, until he is back in the yard.
        resident("npc_frontier_sheriff", "capital_sheriff", 690, FLOOR, w=36, h=66,
                 present_when="world.flag_set west_rode_the_mary and not world.flag_set west_bear_over_the_horizon"),
    ]
