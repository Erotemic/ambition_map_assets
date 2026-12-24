"""Glass Flats: sand that lightning melted to glass, over two deep pits.

The road crosses the pits on panes. A pane holds a traveler who keeps going,
and breaks under one who stands. A new one is there a little later: the sand
is still hot. The first pit has one layer of panes and an easy way out. The
second has two layers, and beds of broken glass under them.

A cave joins the pits under the ground between them. Balls of the charge go
up and down in it, and a sheet of cloudy glass closes the store of the people
who quarry the panes. Their hoist goes from the road to a tower, and from its
top a traveler can reach the rails.

The art is `targets/props/frontier_glass_flats.py`; the numbers are its.
"""

from district_kit import breakable_wall, entity, prop, sign, solid

import landforms
import rail_line

RID = rail_line.GLASS
WIDTH = 4096
#: The foot of the view.
HEIGHT = 2176
BIOME = "frontier"
ROAD = 1408
RAIL = 720
FLOOR = 1856
WEST_PIT, EAST_PIT = (512, 1360), (2256, 3280)
#: A pane, and the glass head of the column between two of them.
PANE, HEAD = 144, 32
LOWER = 1600
#: The cave, its ways up into the pits, and the store with its own way in.
CAVE = (560, 1888, 2880, 2016)
WELLS = ((688, FLOOR, 768, 1888), (2800, FLOOR, 2880, 1888))
STORE = (1616, 1712, 1968, 1840)
STORE_WAY = (1616, 1840, 1712, 1888)
#: The hoist's cable (`CABLE`, `CABLE_ENDS`), its stake on the road, and the
#: first and last x of the middle of the pane that hangs from it.
CABLE_AT = (1408, 688)
CABLE_LOW, CABLE_HIGH = (1432, 1372), (2178, 712)
PULLEY = 72
HOIST = (1520, 2056)
TOWER = 2128


def pit(x0, x1):
    """The floor of a pit, and the steps up its east side."""
    return ((x0, FLOOR), *((x1 - 64 * n, ROAD + 64 * n) for n in range(6, 0, -1)), (x1, ROAD))


SKYLINE = ((0, ROAD), *pit(*WEST_PIT), *pit(*EAST_PIT))
HOLLOWS = (CAVE, *WELLS, STORE, STORE_WAY)
#: The timber walks. `(x, y, width)`.
WALKS = (
    # Up the west side of each pit.
    *((x + 8, y, 96) for x in (WEST_PIT[0], EAST_PIT[0]) for y in range(1472, FLOOR, 64)),
    # Out of the cave, to a lid level with the floor of the pit, and up into
    # the store.
    *((x, y, 80) for x, _, _, _ in WELLS for y in (FLOOR, 1904, 1952)),
    (STORE[0], 1952, 96), (STORE[0], 1888, 96),
    # The hoist's tower.
    *((TOWER + 8, y, 96) for y in (768, 832, 896)),
)


def viaduct():
    out = [prop("west_pit_back", "frontier_glass_pit_west", WEST_PIT[0], ROAD, WEST_PIT[1] - WEST_PIT[0], CAVE[1] - ROAD),
           prop("east_pit_back", "frontier_glass_pit_east", EAST_PIT[0], ROAD, EAST_PIT[1] - EAST_PIT[0], CAVE[1] - ROAD)]
    for x in range(0, WIDTH, 512):
        out += [prop(f"rail_pier_{pier}", "frontier_line_pier", pier - 6, ROAD - 8, 44, 648)
                for pier in (x + 12, x + 470) if any(a - 44 < pier < b for a, b in (WEST_PIT, EAST_PIT))]
        out.append(prop(f"rail_span_{x}", "frontier_belt_rail_span", x, 708, 512, 700))
    return [*out, *(prop(f"walk_frame_{x}", "frontier_timber_frame_112", x, y, 112, 576)
                    for x, y in ((WEST_PIT[0], 1472), (EAST_PIT[0], 1472), (TOWER, 832)))]


def pane(name, x, y):
    return entity("BreakablePlatform", x, y, PANE, 16, id=name, name="a pane of the flats", look="frontier_glass_pane",
                  collision="OneWayUp", trigger="OnStand", max_hp=1.0, respawn="AfterSeconds", respawn_seconds=4.0)


def panes():
    """The panes over each pit, and the columns that hold them."""
    made = []
    for side, (x0, x1) in (("west", WEST_PIT), ("east", EAST_PIT)):
        for n, x in enumerate(range(x0, x1, PANE + HEAD)):
            made.append(pane(f"glass_pane_{side}_{n + 1}", x, ROAD))
            if x + PANE < x1:
                made += [prop(f"glass_column_{side}_{n + 1}", "frontier_glass_column", x + PANE + HEAD // 2 - 40, ROAD, 80, 464),
                         solid(f"glass_head_{side}_{n + 1}", x + PANE, ROAD, HEAD, 16)]
    made += [pane(f"glass_pane_lower_{n}", EAST_PIT[0] + n * (PANE + HEAD), LOWER) for n in (1, 2, 3)]
    return made


def hazards():
    beds = [entity("DamageVolume", x, FLOOR - 40, 160, 40, name=f"broken panes {n}", damage=1.0, look=f"frontier_glass_shards_{n % 2 + 1}")
            for n, x in enumerate((816, 2400, 2576), 1)]
    top, bottom = CAVE[1] + 24, CAVE[3] - 24
    sparks = [entity("DamageVolume", x - 16, (top if n % 2 else bottom) - 16, 32, 32, name=f"a ball of charge {n}", damage=1.0,
                     look="frontier_glass_spark", path_speed=96.0, path_mode="PingPong",
                     path_points=f"{x},{top};{x},{bottom}" if n % 2 else f"{x},{bottom};{x},{top}")
              for n, x in enumerate((1040, 1216, 1392, 2080, 2256, 2432), 1)]
    return beds + sparks


def cave():
    x0, y0, x1, y1 = CAVE
    return [
        *(prop(f"cave_back_{x}", f"frontier_glass_cave_{n % 2 + 1}", x, y0, 464, y1 - y0) for n, x in enumerate(range(x0, x1, 464))),
        prop("store_back", "frontier_glass_store", STORE[0], STORE[1], STORE[2] - STORE[0], 176),
        breakable_wall("glass_store_wall", STORE_WAY[2], STORE[1], 48, STORE[3] - STORE[1], look="frontier_glass_wall", hp=2, name="a sheet of cloudy glass"),
        landforms.chest("the glass cutters' takings", "currency:90", STORE[0] + 176, STORE[3]),
    ]


def hoist():
    slope = (CABLE_HIGH[1] - CABLE_LOW[1]) / (CABLE_HIGH[0] - CABLE_LOW[0])
    ends = [(x, round(CABLE_LOW[1] + (x - CABLE_LOW[0]) * slope) + PULLEY) for x in HOIST]
    (x, y), name = ends[0], "glass_hoist"
    return [
        prop("hoist_cable", "frontier_glass_cable", *CABLE_AT, 816, 720),
        entity("KinematicPath", x, y, 16, 16, name=f"{name} path", id=f"{name}_path",
               points=";".join(f"{px},{py + 8}" for px, py in ends), speed=110, mode="PingPong"),
        entity("MovingPlatform", x - 64, y, 128, 16, id=name, name="the glass cutters' hoist", path_id=f"{name}_path",
               one_way=True, visual="frontier_glass_hoist"),
        prop("pane_rack", "frontier_glass_rack", 1840, ROAD - 104, 176, 104),
    ]


def life():
    return [
        *(prop(f"glaze_{x}", f"frontier_glass_glaze_{n % 2 + 1}", x, ROAD - 4, 224, 20)
          for n, x in enumerate((64, 288, 1552, 2008, 3344, 3568, 3808))),
        landforms.enemy("flats_vulture", "vulture", 2760, 1180, 60, 66),
        landforms.enemy("flats_cat", "cactus_cat", 1700, ROAD, 44, 52),
        landforms.enemy("cave_bolt", "lightning_elemental", 1800, CAVE[3], 38, 70),
        landforms.enemy("flats_sentry", "one_armed_bandit", 3560, ROAD, 48, 70),
        landforms.find("a coin on the fourth column", "currency:10", 2976, ROAD),
        landforms.find("a coin on a lower pane", "currency:10", 2680, LOWER),
        landforms.find("a flask in the cave", "health:2", 2600, CAVE[3]),
        landforms.chest("the crane hand's lunch", "currency:80", TOWER + 18, 832),
        sign("glass_sign_west", 260, ROAD - 170, "GLASS FLATS. KEEP WALKING.", 300),
        sign("glass_sign_quarry", 1930, ROAD - 170, "PANES CUT TO ORDER. MIND THE CABLE.", 320),
        sign("glass_sign_east", 3500, ROAD - 170, "GLASS FLATS. DO NOT STOP TO READ THIS ON THE GLASS.", 440),
    ]


def segment(seams):
    """The stretch's entities. `seams` are the edges of the stage that it is at."""
    return [
        *viaduct(), *cave(), *panes(), *landforms.rock("glass", WIDTH, rail_line.FOOT, SKYLINE, HOLLOWS),
        *landforms.walks(WALKS, "frontier_cinder_walk"), *hoist(), *hazards(), *seams, *rail_line.railway(RID), *life(),
    ]
