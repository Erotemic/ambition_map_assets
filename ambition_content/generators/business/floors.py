"""Two houses of business behind street doors: the trading floor of the
Exchange, and the Loop behind the brokerage of Arm's Length Lane
(`docs/planning/game/business-dimension.md`).

- The trading floor: the pit's steps, the galleries, and hostile takeovers.
- The Loop: four firms, each of which consults for the next. Trays carry one
  report round and round past them. No firm has another client.
"""
from __future__ import annotations

from _put import FRONT, art, bays, behind, chest, foe, on, walk, way_out
from district_kit import WALL, entity, ledge, solid, start

FLOOR = "business_trading_floor"
LOOP = "business_the_loop"

ROOMS_AT = {
    FLOOR: ((5296, -3104), (2240, 1184)),
    LOOP: ((-2432, -2912), (1536, 1248)),
}

STREET, LANE = "business_exchange_street", "business_arms_length_lane"

G = 1120
GALLERY = 576
PITS = (400, 1300)
#: The Loop: the ground, and the two storeys over it.
LG, L2, L3 = 1184, 800, 416
UP_X, DOWN_X, TOP_Y = 544, 992, 392
TRAYS, TRAY_W, TRAY_SPEED = 6, 104, 58.0


def trading_floor():
    w, h = ROOMS_AT[FLOOR][1]
    pits = []
    for x in PITS:
        pits += [ledge(f"pit_{x}_{n}", x + 60 * (2 - n), G - 48 * (n + 1), 560 - 120 * (2 - n)) for n in range(3)]
    return [
        *bays("floor_hall", 0, 32, 320, 7), *bays("floor_hall", 0, 576, 320, 7),
        art("floor_board", 760, 110), *[on("floor_pit", x, G, 144) for x in PITS], on("floor_bell", 1070, G, 130),
        solid("floor", 0, G, w, h - G), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, G - 32), solid("east_wall", w - WALL, 32, WALL, G - 32),
        way_out("floor_door", "out to Exchange Street", 72, G, STREET, "exchange_floor_door"),
        start(FLOOR, 150, G), *pits,
        *[part for n, (x, y) in enumerate(((1000, 864), (1130, 752), (1000, 656))) for part in walk("gilt", f"step_{n}", x, y, 116)],
        *walk("gilt", "gallery_west", WALL, GALLERY, 900), *walk("gilt", "gallery_east", 1190, GALLERY, 1034),
        *[on("floor_slips", x, G, 22, **FRONT) for x in (190, 900, 1880)],
        chest("the closing price", "currency:85", 2100, GALLERY),
        foe(FLOOR, 0, "hostile_takeover", 660, G, 56, 64), foe(FLOOR, 1, "hostile_takeover", 1240, G, 56, 64), foe(FLOOR, 2, "hostile_takeover", 1700, GALLERY, 56, 64), foe(FLOOR, 3, "market_bull", 2020, G, 110, 72),
    ]


def trays():
    """The trays, each on its own copy of one loop, evenly along it."""
    corners = ((UP_X, LG - 20), (UP_X, TOP_Y), (DOWN_X, TOP_Y), (DOWN_X, LG - 20))
    sides = list(zip(corners, corners[1:] + corners[:1]))
    lengths = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in sides]
    out = []
    for n in range(TRAYS):
        along, side = sum(lengths) * (n + .4) / TRAYS, 0
        while along >= lengths[side]:
            along -= lengths[side]
            side += 1
        (ax, ay), (bx, by) = sides[side]
        x, y = round(ax + (bx - ax) * along / lengths[side]), round(ay + (by - ay) * along / lengths[side])
        way = [(x, y)] + [sides[(side + k) % 4][1] for k in range(4)]
        path = f"business_loop_path_{n}"
        out += [entity("KinematicPath", UP_X, TOP_Y, DOWN_X - UP_X, LG - 20 - TOP_Y, name=f"the way of the report {n}", id=path, points=";".join(f"{p},{q}" for p, q in way), speed=TRAY_SPEED, mode="Loop"),
                entity("MovingPlatform", x - TRAY_W // 2, y - 8, TRAY_W, 16, id=f"business_loop_tray_{n}", name=f"the report, tray {n}", path_id=path, one_way=True, visual="business_loop_tray")]
    return out


def the_loop():
    w, h = ROOMS_AT[LOOP][1]
    firm = lambda k, who, x, floor, face: [*behind(f"npc_business_{who}", f"business_{who}", x, floor, face=face), on(f"loop_desk_{k}", x - 75, floor, 76)]
    return [
        *[part for y in (32, 416, 800) for part in bays("loop_wall", 0, y, 256, 6)],
        art("loop_ring", 618, 610),
        solid("floor", 0, LG, w, h - LG), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, LG - 32), solid("east_wall", w - WALL, 32, WALL, LG - 32),
        way_out("loop_door", "out to Arm's Length Lane", 72, LG, LANE, "lane_loop_door"),
        start(LOOP, 150, LG),
        *[part for side, x, q in (("west", WALL, 464), ("east", 1056, 464)) for n, y in enumerate((L2, L3)) for part in walk("wood", f"storey_{side}_{n}", x, y, q)],
        *trays(),
        # Each one looks at the next.
        *firm(1, "connie_sultan", 330, LG, "Right"), *firm(2, "reed_commend", 250, L2, "Right"), *firm(3, "phil_d_back", 1290, L2, "Left"), *firm(4, "cy_kull", 1210, LG, "Left"),
        on("associates_plant", 440, LG, 96), on("associates_plant", 1400, LG, 96), on("associates_water_cooler", 1080, L2, 84),
        chest("a finding, unread", "currency:55", 120, L3), chest("an invoice to nobody", "currency:55", 1400, L3),
    ]


INSIDE = ((FLOOR, trading_floor, "THE TRADING FLOOR", "business_office"), (LOOP, the_loop, "THE LOOP", "business_office"))
