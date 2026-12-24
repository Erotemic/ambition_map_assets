"""The salt works on the Outer Salt Plain: brine pans, a mine carved out of
salt, and a chain of buckets.

The road crosses two pans on blocks of salt. The brine is deep: a traveler who
cannot swim goes back to the bank. East of the works the ground is cut away in
a quarry. Its steps go up on the east side only, so a traveler who goes west
takes the buckets, which never stop, or goes in at the quarry's foot and
through the mine to the pump shaft. The buckets go on up to the rails.

The miners carved a chapel in the salt. A swimmer finds the way that the brine
takes, from the second pan to the west end of the mine.

The art is `targets/props/frontier_salt_works.py`; the numbers are its.
"""

import math

from district_kit import entity, prop, sign, solid, water

import landforms
import rail_line

RID = rail_line.OUTER_SALT
WIDTH = 4096
#: The foot of the view.
HEIGHT = 2176
BIOME = "frontier_salt"
ROAD = 1408
#: The floor of the mine and of the quarry.
FLOOR = 1856
#: The top of the brine in the pans.
BRINE = 1424

#: Each pan: its sides, its bed, and the first x of each block of salt in it.
BLOCK = 64
PANS = (
    (352, 736, 1472, (448, 608)),
    (832, 1280, 1520, (944, 1104)),
)

#: The quarry, and the steps up its east side.
QUARRY = (2880, 3504)
STEP = 64
STEPS_X = 3120

#: The mine: its long gallery, the chapel in it, and the shaft of the pump.
GALLERY = (1536, 1728, 2880, FLOOR)
CHAPEL = (2112, 1568, 2720, FLOOR)
SHAFT = (1664, ROAD, 1744, 1728)
#: The way of the brine: down from the second pan, along, and up into the west
#: end of the gallery, with one pocket of air on the way.
SUMP = (1024, 1520, 1104, 2064)
TUNNEL = (1104, 1936, 1632, 2064)
POCKET = (1264, 1840, 1424, 1936)
SHELF = (1344, 1920, 1424, 1984)
POOL = (1536, FLOOR, 1632, 1936)

SKYLINE = (
    (0, ROAD),
    *(step for x0, x1, bed, _ in PANS for step in ((x0, bed), (x1, ROAD))),
    (QUARRY[0], FLOOR), *((STEPS_X + STEP * n, FLOOR - STEP * (n + 1)) for n in range(7)),
)
HOLLOWS = (GALLERY, CHAPEL, SHAFT, SUMP, TUNNEL, POCKET, POOL)
OUTCROPS = (SHELF,)

WALKS = (
    # Up the pump's shaft.
    *((SHAFT[0], y, 80) for y in range(ROAD, FLOOR, 64)),
    # The chapel's galleries, up to the lamp.
    *((CHAPEL[0], y, 96) for y in (1792, 1664)),
    *((CHAPEL[2] - 96, y, 96) for y in (1792, 1664)),
    (CHAPEL[0] + 96, 1728, 80), (CHAPEL[2] - 176, 1728, 80),
)

#: The bucket chain: the middles of its two sides, the top and the foot of its
#: loop, how many buckets it has, and how fast they go.
CHAIN_X = (3012, 3084)
CHAIN_TOP, CHAIN_FOOT = 776, 1792
BUCKET = 64
BUCKETS = 10
CHAIN_SPEED = 90
#: The picture of the chain and of its frame.
FRAME = (2960, 712, 176, FLOOR - 712)

#: The heaps of raked salt: `(foot, top, foot)`.
HEAPS = ((1808, 1968, 2128), (3840, 3944, 4048))
HEAP_HIGH = {1968: 80, 3944: 52}

#: The drying house, and the tops of the sacks, the porch and the roof.
HOUSE = (2336, 1216, 448, 192)
SACKS, PORCH, ROOF = 1344, 1280, 1216


#: The boards by the road: `(name, x, width of the board, words)`.
SIGNS = (
    ("salt_sign_west", 180, 304, "SALT WORKS. DO NOT LICK THE ROAD"),
    ("salt_sign_pan", 784, 144, "NO SNAILS"),
    ("salt_sign_quarry", 3672, 304, "BUCKETS DO NOT STOP FOR ANYONE"),
)


def viaduct():
    out = [
        prop("quarry_back", "frontier_salt_quarry", QUARRY[0], ROAD, QUARRY[1] - QUARRY[0], FLOOR - ROAD),
        *(prop(f"pan_{n}_back", f"frontier_salt_pan_{n}", x0, ROAD, x1 - x0, bed - ROAD) for n, (x0, x1, bed, _) in enumerate(PANS, 1)),
    ]
    gaps = [(x0, x1) for x0, x1, _, _ in PANS] + [QUARRY]
    for x in range(0, WIDTH, 512):
        out += [prop(f"rail_pier_{pier}", "frontier_line_pier", pier - 6, ROAD - 8, 44, 648)
                for pier in (x + 12, x + 470) if any(a - 44 < pier < b for a, b in gaps)]
        out.append(prop(f"rail_span_{x}", "frontier_belt_rail_span", x, 708, 512, 700))
    return out


def pans():
    made = []
    for n, (x0, x1, bed, blocks) in enumerate(PANS, 1):
        made.append(water(f"salt_pan_{n}", x0, BRINE, x1 - x0, bed - BRINE))
        for m, x in enumerate(blocks, 1):
            made += [solid(f"salt_block_{n}_{m}", x, ROAD, BLOCK, bed - ROAD),
                     prop(f"salt_block_{n}_{m}_face", f"frontier_salt_block_{n}", x - 8, ROAD - 8, BLOCK + 16, bed - ROAD + 8)]
    return [
        *made,
        water("salt_sump", SUMP[0], SUMP[1], SUMP[2] - SUMP[0], SUMP[3] - SUMP[1]),
        water("salt_tunnel", TUNNEL[0], TUNNEL[1], TUNNEL[2] - TUNNEL[0], TUNNEL[3] - TUNNEL[1]),
        water("salt_pool", POOL[0], POOL[1] + 16, POOL[2] - POOL[0], POOL[3] - POOL[1] - 16),
    ]


def mine():
    x0, y0, x1, y1 = GALLERY
    mid = (CHAPEL[0] + CHAPEL[2]) // 2
    return [
        prop("mine_back_west", "frontier_salt_mine", x0, y0, CHAPEL[0] - x0, y1 - y0),
        prop("mine_back_east", "frontier_salt_mine_end", CHAPEL[2], y0, x1 - CHAPEL[2], y1 - y0),
        prop("shaft_back", "frontier_salt_shaft", SHAFT[0], ROAD, SHAFT[2] - SHAFT[0], SHAFT[3] - ROAD),
        prop("chapel_back", "frontier_salt_chapel", CHAPEL[0], CHAPEL[1], CHAPEL[2] - CHAPEL[0], CHAPEL[3] - CHAPEL[1]),
        prop("sump_back", "frontier_salt_sump", SUMP[0], SUMP[1], SUMP[2] - SUMP[0], SUMP[3] - SUMP[1]),
        prop("tunnel_back", "frontier_salt_tunnel", TUNNEL[0], POCKET[1], TUNNEL[2] - TUNNEL[0], TUNNEL[3] - POCKET[1]),
        *(prop(f"chapel_lamp_{side}", "frontier_salt_lamp", mid + at - 64, CHAPEL[1], 128, 112) for side, at in (("west", -124), ("east", 124))),
        prop("pillar_of_salt", "frontier_salt_pillar", mid - 88, FLOOR - 136, 80, 136),
        prop("mine_cart", "frontier_salt_cart", 1888, FLOOR - 64, 96, 64),
        landforms.chest("what a swimmer finds", "currency:120", SHELF[0] + 2, SHELF[1]),
        landforms.chest("the miners' plate", "currency:80", CHAPEL[2] - 86, 1664),
        prop("the_shovel", "frontier_salt_shovel", 2800, FLOOR - 72, 48, 72),
        sign("salt_shovel", 2790, FLOOR - 84, "FOUND: ONE SHOVEL. FELL SINCE TUESDAY.", 260),
        sign("salt_pillar", mid + 40, FLOOR - 96, "SHE LOOKED BACK", 160),
        landforms.enemy("mine_salt_west", "salt_elemental", 1990, FLOOR, 44, 64),
        landforms.enemy("mine_salt_east", "salt_elemental", 2620, FLOOR, 44, 64),
        landforms.find("a coin on the west gallery", "currency:10", CHAPEL[0] + 40, 1664),
        landforms.find("a flask in the gallery", "health:2", 1840, FLOOR),
    ]


def loop():
    """The path of a bucket's middle: up the west side, over the top wheel,
    down the east side and under the foot wheel."""
    (west, east), r = CHAIN_X, (CHAIN_X[1] - CHAIN_X[0]) / 2
    mid = (west + east) / 2
    turn = lambda a, y: (round(mid + r * math.cos(a), 1), round(y - r * math.sin(a), 1))
    over = [turn(math.pi * (1 - n / 8), CHAIN_TOP + r) for n in range(9)]
    under = [turn(-math.pi * n / 8, CHAIN_FOOT - r) for n in range(9)]
    return [*over, *under]


def loop_from(points, along):
    """The same loop, begun `along` px after its first point. A path has no
    phase of its own in the map, so each bucket's path begins where it does."""
    points = [*points, points[0]]
    for n, (a, b) in enumerate(zip(points, points[1:])):
        step = math.dist(a, b)
        if along < step:
            k = along / step
            start = (round(a[0] + (b[0] - a[0]) * k, 1), round(a[1] + (b[1] - a[1]) * k, 1))
            return [start, *points[n + 1:-1], *points[:n + (k > 0)]]
        along -= step
    raise SystemExit("the place is past the end of the loop")


def buckets():
    points = loop()
    length = sum(math.dist(a, b) for a, b in zip(points, [*points[1:], points[0]]))
    made = [prop("bucket_chain", "frontier_salt_chain", *FRAME)]
    for n in range(BUCKETS):
        name = f"salt_bucket_{n + 1}"
        path = loop_from(points, length * n / BUCKETS)
        x, y = path[0]
        made += [
            entity("KinematicPath", round(x), round(y), 16, 16, name=f"{name} path", id=f"{name}_path", speed=CHAIN_SPEED,
                   mode="Loop", points=";".join(f"{px:g},{py:g}" for px, py in path)),
            entity("MovingPlatform", round(x) - BUCKET // 2, round(y) - 8, BUCKET, 16, id=name, name="a salt bucket",
                   path_id=f"{name}_path", one_way=True, visual="frontier_salt_bucket"),
        ]
    return made


def heaps():
    return [entity("SurfaceChain", a, ROAD - HEAP_HIGH[top] - 16, 16, 16, name=f"a heap of salt {n}", fill=True,
                   points="; ".join(f"{x},{y}" for x, y in ((a - 16, ROAD), (a, ROAD), (top - (top - a) * 3 // 10, ROAD - HEAP_HIGH[top] * 85 // 100), (top, ROAD - HEAP_HIGH[top]),
                                                           (top + (b - top) * 3 // 10, ROAD - HEAP_HIGH[top] * 85 // 100), (b, ROAD), (b + 16, ROAD))))
            for n, (a, top, b) in enumerate(HEAPS, 1)]


def house():
    x, y, w, h = HOUSE
    return [
        prop("salt_house", "frontier_salt_house", x - 48, y - 48, w + 96, h + 48),
        rail_line.hidden("salt_house_sacks", x - 48, SACKS, 96),
        rail_line.hidden("salt_house_porch", x + 16, PORCH, 112),
        rail_line.hidden("salt_house_roof", x + 112, ROOF, w - 128),
        landforms.chest("the raker's savings", "currency:60", x + w - 112, ROOF),
    ]


def life():
    return [
        prop("wind_pump_west", "frontier_salt_wind_pump", 1328, ROAD - 416, 192, 416),
        prop("pump_shed", "frontier_salt_pump", 1600, ROAD - 112, 208, 112),
        *(prop(f"salt_crust_{x}", f"frontier_salt_crust_{n % 2 + 1}", x, ROAD - 6, 192, 24)
          for n, x in enumerate((32, 1536, 2128, 2688, 3600))),
        landforms.enemy("salt_plain_sodium", "sodium_elemental", 2220, ROAD, 40, 60),
        landforms.enemy("salt_plain_vulture", "vulture", 1100, 1180, 60, 66),
        landforms.enemy("salt_plain_salt", "salt_elemental", 3560, ROAD, 44, 64),
        landforms.find("a coin on a block of salt", "currency:10", 976, ROAD),
        landforms.find("a coin on a heap", "currency:10", 1968, ROAD - HEAP_HIGH[1968]),
        *(part for name, x, wide, text in SIGNS for part in (
            prop(f"{name}_board", f"frontier_salt_board_{wide}", x - wide // 2, ROAD - 176, wide, 176),
            sign(name, x, ROAD - 168, text, wide))),
    ]


def segment(seams):
    """The stretch's entities. `seams` are the edges of the stage that it is at."""
    return [
        *viaduct(), *mine(), *pans(), *landforms.rock("salt", WIDTH, rail_line.FOOT, SKYLINE, HOLLOWS, OUTCROPS),
        *landforms.walks(WALKS, "frontier_cinder_walk"), *heaps(), *house(), *buckets(), *seams, *rail_line.railway(RID), *life(),
    ]
