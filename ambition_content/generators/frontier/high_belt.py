"""The High Belt: a railway round the planet, above the towns and the air.

It has one track and one train, which goes from Saddle High by the coaling stage
to Capital High and back: Anthony Thracite pulls it east, and Wee Willie Clinker
pulls it west. A lift goes up to each end of it:
from the mesa top over Dry Dock, and from Civic Heights in the capital. The
freight has this line for itself, so it does not stand behind the passenger
trains on the ground.

The cars and their heights are `rail_line`'s; the rail here is `DOWN` lower, to
leave room for a locomotive on its feet and for the coal moon. The art is
`targets/props/frontier_high_belt.py` and `frontier_coal_moon.py`.
"""

import bucket_chain
import rail_line

from district_kit import WALL, breakable_wall, entity, prop, sign, solid, start

RID = "frontier_high_belt"
WIDTH, HEIGHT = 16384, 1632
#: Over the capital's wards on the map.
AT = (0, -12288)
#: It is over the sky that joins the rooms of the country, so it takes no part
#: in it: an `_interior` has no opening to the sky and no weather.
BIOME = "frontier_interior"

DOWN = 400
RAIL, PLATFORM = rail_line.RAIL + DOWN, rail_line.PLATFORM + DOWN
SPAN, DECK = 512, 1380
LINE, SPEED = "frontier_high_line", 560
#: Where the west end of its first car stands: at the two ends, and under the
#: chute of the coaling stage.
WEST, COALING, EAST = 1500, 7300, 13500
COALING_WAIT, EAST_WAIT = 8, 20


def places():
    """`(x, wait)` of the first car at each stop. The wait at the west end is
    what is left of the period that all the trains have."""
    travel = sum((b - a) / SPEED + SPEED / rail_line.ACCELERATION for a, b in ((WEST, COALING), (COALING, EAST)))
    west = rail_line.PERIOD - 2 * travel - 2 * COALING_WAIT - EAST_WAIT
    assert min(west, EAST_WAIT) >= rail_line.STANDS_FROM, "he has no time to stand up at an end of the line"
    return (WEST, round(west, 3)), (COALING, COALING_WAIT), (EAST, EAST_WAIT)


LOOKOUT, HEIGHTS = "frontier_saddle_lookout", "frontier_capital_heights"

BRIDGES = (5200, 10900)
MAIL = ((6120, "currency:25"), (10320, "currency:25"), (11900, "health:2"))
SUN_MILLS = (2960, 6300, 10460, 11560)


def cable(name, x, top, foot):
    """The lift's cables from `top` to `foot`. The pieces lap, because a piece
    keeps its shape."""
    return [prop(f"{name}_cable_{i}", "frontier_high_cable", x - 20, foot - 128 * (i + 1), 40, 128)
            for i in range((foot - top) // 128)] + [prop(f"{name}_cable_end", "frontier_high_cable", x - 20, top, 40, 128)]


def lift(zone, label, x, floor, target, target_zone):
    """The lift's cage and its way through. Its cables are apart (`cable`)."""
    return [
        prop(f"{zone}_house", "frontier_high_lift", x - 105, floor - 280, 210, 280),
        entity("LoadingZone", x - 38, floor - 104, 76, 104, id=zone, name=label, activation="Door", presentation="SceneArt",
               target_room=target, target_zone=target_zone, bidirectional=True),
    ]


def foot(room, x, floor):
    """The foot of the lift, in the room `room` on the ground."""
    zone = f"{room}_high_lift"
    return [*cable(zone, x, 0, floor - 244), *lift(zone, "up to the High Belt", x, floor, RID, f"high_belt_{room}"),
            sign(f"{zone}_sign", x, floor - 312, "THE HIGH BELT  ↑", 260)]


#: From the west end of a station's decks to its glass roof: the arch is at its
#: highest over the engine that stands up in front of the first car.
ROOF_IN = 220


def lift_at(first):
    return first - DECK - 104 + ROOF_IN + 170


def station(room, name, first):
    """A high station: a boarding deck beside the first cars, and one to the
    west of it with the lift, under a glass roof."""
    hall = first - DECK - 104
    zone, at = f"high_belt_{room}", lift_at(first)
    return [
        prop(f"{zone}_shed", "frontier_high_shed", hall + ROOF_IN, 90 + DOWN, DECK, 630),
        *(prop(f"{zone}_deck_{n}", "frontier_high_platform", hall + n * DECK, PLATFORM - 8, DECK, 108) for n in range(2)),
        rail_line.hidden(f"{zone}_deck", hall, PLATFORM, DECK * 2, one_way=False),
        *lift(zone, "down to the ground", at, PLATFORM, room, f"{room}_high_lift"),
        sign(f"{zone}_name", hall + ROOF_IN + DECK // 2, 90 + DOWN + 212, name, 420),
        *(rail_line.step(f"{zone}_{side}", x, DOWN) for side, x in (("west", hall - 64), ("east", hall + DECK * 2)) if x >= WALL),
    ]


#: The coal works, from the halt to the moon: a tower with three landings and
#: a chain of buckets, the rim of the bin, a belt that runs against the traveler,
#: and the mine. The heights are those of the art, over the rail at 720.
TOWER, BIN, BELT, MOON = 8000, 8486, 8850, 9000
RIM, BELT_LONG, BELT_SPEED = 162, 610, -100.0
#: What is solid in the moon (x, y, w, h), from its west end, and its landings.
ROCK = ((60, 176, 1060, 160), (112, -180, 178, 200), (290, -10, 570, 30), (400, -180, 590, 40), (990, -180, 160, 342))
LANDINGS = ((930, 104, 60), (870, 46, 54), (290, -66, 52), (348, -123, 52))
SEAM = 620


def coal_works():
    walk = rail_line.hidden
    belt = entity("OneWayPlatform", BELT, RIM + DOWN, BELT_LONG, 16, name="coal_belt", belt_speed=BELT_SPEED, color="#00000000")
    return [
        prop("coal_moon", "frontier_coal_moon", MOON, DOWN - 312, 1260, 1032),
        prop("coal_moon_banner", "frontier_coal_banner", MOON + 756, DOWN - 304, 88, 76),
        *(walk(f"coal_moon_rock_{n}", MOON + x, y + DOWN, w, h, one_way=False) for n, (x, y, w, h) in enumerate(ROCK)),
        walk("coal_moon_floor", BELT + BELT_LONG, RIM + DOWN, MOON + 990 - BELT - BELT_LONG, 16, one_way=False),
        *(walk(f"coal_moon_landing_{n}", MOON + x, y + DOWN, w) for n, (x, y, w) in enumerate(LANDINGS)),
        breakable_wall("coal_moon_seam", MOON + SEAM, DOWN - 140, 48, 130, look="mine_seam_wall", hp=3, name="a seam of moon coal"),
        *(entity("PickupSpawn", MOON + x, y + DOWN - 40, 24, 24, name=name, kind=kind, respawn="Never")
          for name, kind, x, y in (("a tin on the miners' shelf", "health:2", 720, 162), ("the miners' pay", "currency:50", 1080, -180))),
        sign("coal_moon_sign", TOWER + 100, 330 + DOWN, "THE COAL MOON  ↑", 260),
        prop("coal_belt_art", "frontier_coal_belt", BELT, 138 + DOWN, BELT_LONG, 62),
        belt,
        prop("coal_tower", "frontier_coal_tower", TOWER, 72 + DOWN, 500, 648),
        walk("coal_tower_deck", TOWER, PLATFORM, 200, one_way=False),
        *(walk(f"coal_tower_landing_{n}", TOWER + x, y + DOWN, w) for n, (x, y, w) in enumerate(((140, 556, 106), (24, 492, 106), (140, 428, 106), (400, RIM, 100)))),
        prop("coaling_stage", "frontier_high_bunker", BIN, 96 + DOWN, 380, 624),
        walk("coal_bin_rim", BIN + 12, RIM + DOWN, 356),
        # It falls while his hopper is under the chute.
        prop("coal_pour", "frontier_coal_pour", BIN + 140, 442 + DOWN, 100, 80, present_when=f"world.flag_set train.{LINE}_coach_1.here"),
        *bucket_chain.buckets("coal_bucket", "a coal bucket", "frontier_coal_bucket", (TOWER + 290, TOWER + 362), 130 + DOWN, 424 + DOWN, 4, 70),
    ]


def flat(parts):
    """`parts` with the lists in it opened."""
    return [p for part in parts for p in (part if isinstance(part, list) else [part])]


def entities():
    tender = rail_line.LOCO[0][1] - rail_line.SHORTER
    return flat([
        solid("west_end", 0, 0, WALL, HEIGHT),
        solid("east_end", WIDTH - WALL, 0, WALL, HEIGHT),
        *(prop(f"sun_mill_{x}", "frontier_high_sun_mill", x, RAIL - 484, 260, 484) for x in SUN_MILLS),
        # The cables go down behind the girder.
        *(part for x in (WEST, EAST) for part in cable(f"high_belt_lift_{x}", lift_at(x), RAIL + 8, HEIGHT)),
        *(prop(f"span_{x}", "frontier_high_span", x, RAIL - 4, SPAN, 272) for x in range(0, WIDTH, SPAN)),
        # Solid: under it there is only the planet.
        rail_line.hidden("high_belt_track", 0, RAIL, WIDTH, 64, one_way=False),
        *station(LOOKOUT, "SADDLE HIGH", WEST),
        *station(HEIGHTS, "CAPITAL HIGH", EAST),
        *coal_works(),
        prop("coaling_halt", "frontier_line_halt", COALING - 20, PLATFORM - 8, 720, 108),
        rail_line.hidden("coaling_halt_deck", COALING - 20, PLATFORM, 720, one_way=False),
        *(rail_line.step(f"coaling_{side}", x, DOWN) for side, x in (("west", COALING - 84), ("east", TOWER + 200))),
        *(rail_line.low_bridge(RID, x, DOWN) for x in BRIDGES),
        *(rail_line.mail_crane(x, kind, DOWN) for x, kind in MAIL),
        *rail_line.train(LINE, rail_line.freight_surfaces(), places(), SPEED, DOWN),
        rail_line.person("ringold_starr", f"{LINE}_coach_1", WEST + 200, rail_line.FLOOR + DOWN, "Left"),
        rail_line.voice("anthony_thracite", LINE, rail_line.LOCO, WEST, RAIL, rail_line.SHORTER),
        rail_line.voice("wee_willie_clinker", LINE, rail_line.LOCO_WEST, WEST, RAIL),
        *(rail_line.loco_view(f"high_belt_{side}", x + tender, RAIL) for side, x in (("west", WEST), ("east", EAST))),
        *(rail_line.loco_view(f"high_belt_{side}_willie", x - 580, RAIL, 640) for side, x in (("west", WEST), ("east", EAST))),
        start(RID, WEST - DECK + 200, PLATFORM),
    ])
