"""Sage Basin: a sunken basin full of thorns, and the herd that walks in it.

The road goes down into the basin and ends at the thorns. Three sage
tortoises go to and fro through them, each on its own stretch, and their backs
are as wide as a wagon. A traveler rides from one to the next. Two knolls of
rock stand out of the thorns between them.

A traveler who does not want to ride goes under the thorns, by the burrow that
the tortoises dug. On the east side a scaffold goes up the cliff to the road;
beside its foot, cut brush hides the mouth of a hollow.

The art is `targets/props/frontier_sage_basin.py`; the numbers are its.
"""

from district_kit import breakable_wall, entity, prop, resident, sign

import landforms
import rail_line

RID = rail_line.SAGE
WIDTH = 4096
#: The foot of the view.
HEIGHT = 2368
BIOME = "frontier"
ROAD = 1408
RAIL = 720
FLOOR = 1984
#: The burrow's floor and roof, and its pits.
BURROW, BURROW_ROOF = 2208, 2096
WEST_PIT, EAST_PIT = (1120, 1200), (2864, 2944)
CLIFF, CLIFF_TOP = 3104, 1728
#: The outlaws' hollow in the cliff, behind the brush.
HOLLOW = (3152, 1808, 3632, FLOOR)

SKYLINE = (
    (0, ROAD),
    # The road's steps down into the basin.
    (400, 1472), (480, 1536), (560, 1600), (656, 1664), (736, 1728), (832, 1792), (912, 1856), (1008, 1920), (1088, FLOOR),
    # The knolls, each with a step at its side.
    (1712, 1936), (1744, 1888), (1824, FLOOR), (2240, 1936), (2272, 1888), (2352, FLOOR),
    # The cliff, and the road's steps up its back.
    (CLIFF, CLIFF_TOP), (3200, 1664), (3280, 1600), (3376, 1536), (3472, 1472), (3568, ROAD),
)
HOLLOWS = (
    (WEST_PIT[0], FLOOR, WEST_PIT[1], BURROW), (EAST_PIT[0], FLOOR, EAST_PIT[1], BURROW),
    (WEST_PIT[0], BURROW_ROOF, EAST_PIT[1], BURROW),
    # The nest.
    (1904, 2048, 2192, BURROW),
    (CLIFF, FLOOR - 112, HOLLOW[0], FLOOR), HOLLOW,
)
WALKS = (
    *((x, y, 80) for x in (WEST_PIT[0], EAST_PIT[0]) for y in (2144, 2080, 2032)),
    # The scaffold on the cliff.
    (3024, 1920, 80), (2944, 1856, 80), (3024, 1792, 80),
    # The bridge inspector's tower: more than one jump between its walks.
    *((1984, y, 112) for y in (1728, 1632, 1536, 1440)),
)
#: The thorns, from x to x, and how high they hurt.
THORNS = ((1216, 1712), (1824, 2240), (2352, 2848))
THORN_HEIGHT = 64

#: The herd: the first and last x of each tortoise's middle. The stretches are
#: one length and the second tortoise walks against the others, so at each end
#: of its walk its back touches the back of one of them. The width of a back,
#: its height over the ground, and the pace.
HERD = ((1200, 1648), (1820, 2268), (2440, 2888))
BACK, BACK_HEIGHT, PACE = 176, 122, 84


def viaduct():
    """The rail spans, and their piers down to the basin's floor."""
    out = []
    for x in range(0, WIDTH, 512):
        out += [prop(f"rail_pier_{pier}", "frontier_line_pier", pier - 6, ROAD - 8, 44, 648)
                for pier in (x + 12, x + 470) if 400 < pier < 3568]
        out.append(prop(f"rail_span_{x}", "frontier_belt_rail_span", x, 708, 512, 700))
    return [*out, prop("inspection_tower", "frontier_timber_frame_112", 1984, 1440, 112, 576)]


def herd():
    made = []
    top = FLOOR - BACK_HEIGHT
    for n, (west, east) in enumerate(HERD, 1):
        name = f"sage_tortoise_{n}"
        ends = (east, west) if n == 2 else (west, east)
        made += [
            entity("KinematicPath", west, top, 16, 16, name=f"{name} path", id=f"{name}_path",
                   points=";".join(f"{x},{top + 8}" for x in ends), speed=PACE, mode="PingPong"),
            entity("MovingPlatform", ends[0] - BACK // 2, top, BACK, 16, id=name, name="a sage tortoise",
                   path_id=f"{name}_path", one_way=True, visual="frontier_sage_tortoise"),
        ]
    return made


def thorns():
    made = []
    for n, (x0, x1) in enumerate(THORNS):
        half = (x1 - x0) // 2
        made += [entity("DamageVolume", x0 + half * k, FLOOR - THORN_HEIGHT, half, THORN_HEIGHT, name=f"the thorn brake {n + 1} {k + 1}",
                        damage=1.0, look=f"frontier_sage_thorns_{(n + k) % 3 + 1}") for k in (0, 1)]
    return made


def hollow():
    x, y, east, floor = HOLLOW
    return [
        prop("hollow_back", "frontier_sage_hollow", x, y, east - x, floor - y),
        prop("outlaw_camp", "frontier_sage_camp", x + 70, floor - 120, 320, 120),
        # The camp is drawn 1.08 times its art; so are its fire and washing.
        prop("outlaw_campfire", "frontier_sage_campfire", x + 205, floor - 43, 52, 39),
        prop("outlaw_washing", "frontier_sage_washing", x + 125, floor - 97, 214, 69),
        breakable_wall("sage_brush_wall", CLIFF, floor - 112, 64, 112, look="frontier_sage_brush_wall", hp=1, name="cut brush"),
        landforms.chest("the gang's savings", "currency:90", x + 396, floor),
        # Its owners, while the sheriff wants a word (`cutscenes/west.ron`).
        *(resident(who, "basin_outlaws", at, floor, w=w, h=h,
                   present_when="world.flag_set west_witnesses_wanted and not world.flag_set west_warrant_read")
          for who, at, w, h in (("npc_rocq", x + 128, 64, 168), ("npc_peyote_lean", x + 330, 36, 68))),
    ]


def life():
    clumps = ((70, ROAD, 0), (250, ROAD, 1), (590, 1600, 0), (850, 1792, 0), (1030, 1920, 0), (1784, 1888, 0),
              (2312, 1888, 0), (3150, CLIFF_TOP, 1), (3420, 1536, 0), (3680, ROAD, 1), (3890, ROAD, 0))
    sizes = (("low", 68, 37), ("high", 96, 57))
    return [
        *(prop(f"sage_{x}", f"frontier_sage_clump_{name}", x - w // 2, floor - h, w, h)
          for x, floor, size in clumps for name, w, h in (sizes[size],)),
        landforms.enemy("basin_vulture", "vulture", 2320, 1500, 60, 66),
        landforms.enemy("burrow_mite_west", "npc_exploding_mite", 1560, BURROW, 38, 66),
        landforms.enemy("burrow_mite_east", "npc_exploding_mite", 2560, BURROW, 38, 66),
        landforms.enemy("basin_sentry", "one_armed_bandit", 3330, 1600, 48, 70),
        landforms.find("a coin on the west knoll", "currency:10", 1784, 1888),
        landforms.find("a coin on the east knoll", "currency:10", 2312, 1888),
        landforms.find("a flask in the burrow", "health:2", 1380, BURROW),
        landforms.chest("what the egg thief dropped", "currency:60", 2010, BURROW),
        landforms.chest("the bridge inspector's dinner pail", "currency:80", 2002, 1440),
        sign("sage_sign_west", 230, ROAD - 170, "SAGE BASIN. THE HERD HAS RIGHT OF WAY.", 340),
        sign("sage_sign_thorns", 960, 1856 - 150, "THORNS. RIDE OVER OR CRAWL UNDER.", 300),
        sign("sage_sign_east", 3800, ROAD - 170, "BASIN ROAD. NO WAGONS.", 260),
    ]


def segment(seams):
    """The stretch's entities. `seams` are the edges of the stage that it is at."""
    return [
        *viaduct(), *hollow(), *landforms.rock("sage", WIDTH, rail_line.FOOT, SKYLINE, HOLLOWS), *landforms.walks(WALKS, "frontier_cinder_walk"),
        *herd(), *thorns(), *seams, *rail_line.railway(RID), *life(),
    ]
