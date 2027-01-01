"""Place the two continuous routes under the Frontier towns: the rails and the
road.

They are one room, `STAGE`: a train goes from station to station with no
loading zone, and a rider can jump off at any place. Each LDtk level of the
stage is a stretch with land of its own. The first one states the look of the
room, and a stretch that looks different has a `LookZone`.

The parked Number 9 is three rooms of its own, with its own music and its own
fight. No train goes there, so the ring opens there: the freight is a turn of
the ring to the east on the map, with the town over it.
"""

import brake_yard
import cinder_reach
import east_dunes
import glass_flats
import mary_ride
import post_works
import rail_line
import red_mesa
import sage_basin
import salt_speedway
import salt_works
import wreckers_cut
from district_kit import WALL, entity, prop, room, sign, solid, start

TAIL = "frontier_freight_tail"
CARS = "frontier_freight_cars"
HEAD = "frontier_rustler_head"
SIDING = "frontier_belt_siding_platform"
CAPITAL = "frontier_belt_capital_platform"
COPPER = "frontier_belt_copper_platform"
DRY_DOCK = "frontier_belt_dry_dock_platform"
RAIL_CUT = "frontier_capital_rail_cut"

#: The room that all the stretches are.
STAGE = "frontier_belt"

DECK = 608
ROAD = 1408
#: The foot of the view in a stretch with nothing under its road.
HEIGHT = 1536
#: The foot of the stage. The ground goes down to it in each stretch, so a view
#: from a deep one into the next sees rock.
FOOT = rail_line.FOOT
WIDTH = 4096
#: The stretches that have their own land. A module gives the stretch's `RID`,
#: `BIOME` and `HEIGHT` (the foot of its view), and `segment`, which places the
#: stage's edges on it.
LANDS = {land.RID: land for land in (cinder_reach, sage_basin, glass_flats, red_mesa, wreckers_cut, east_dunes, post_works, salt_works, salt_speedway)}
CARS_AT = ((0, 2400), (2400, 2800), (5200, 2400))
WEST = ("frontier_belt_west_salt", "frontier_belt_siding_west")
EAST = (
    SIDING, "frontier_belt_cinder_reach", DRY_DOCK, "frontier_belt_sage_basin",
    "frontier_belt_glass_flats", "frontier_belt_red_mesa", RAIL_CUT, CAPITAL,
    "frontier_belt_capital_freight", "frontier_belt_east_dunes", COPPER, "frontier_belt_outer_salt",
)
LINE = (*WEST, TAIL, CARS, HEAD, *EAST)
#: The stage from west to east.
STRETCHES = rail_line.STRETCHES
assert STRETCHES == (*EAST, *WEST)
#: The west end of the stage on the map, and the freight after its east end.
STAGE_X = -7200
STAGE_WIDTH = len(STRETCHES) * WIDTH
FREIGHT_X = STAGE_X + STAGE_WIDTH
#: Once round the ring.
TURN = STAGE_WIDTH + CARS_AT[-1][0] + CARS_AT[-1][1]
POSITIONS = {
    **{rid: (STAGE_X + i * WIDTH, WIDTH) for i, rid in enumerate(STRETCHES)},
    **{rid: (FREIGHT_X + x, w) for rid, (x, w) in zip((TAIL, CARS, HEAD), CARS_AT)},
}

STOPS = {
    SIDING: (
        (432, "frontier_siding_platform_stairs", "frontier_siding_rail_station", "siding_station_stairs", "up to Halfway Siding"),
        (860, "frontier_clinker_platform_stairs", "frontier_clinker_yard", "yard_from_freight", "up to Clinker Flats"),
    ),
    DRY_DOCK: ((432, "frontier_dry_dock_platform_stairs", "frontier_landing_pad", "dry_dock_station_stairs", "up to Dry Dock"),),
    CAPITAL: ((432, "frontier_capital_platform_stairs", "frontier_capital_terminus", "capital_terminus_stairs", "up to the passenger terminus"),),
    COPPER: ((432, "frontier_copper_platform_stairs", "frontier_capital_copper_ward", "capital_copper_stairs", "up to Copper Ward"),),
}

NAMES = {
    **dict(zip(WEST, ("West Salt Plain", "Siding Dunes"))),
    **dict(zip(EAST, ("Halfway Siding Platform", "Cinder Reach", "Dry Dock Platform", "Sage Basin",
                     "Glass Flats", "Red Mesa", "Capital Rail Cut", "Capital Railway Platform",
                     "Capital Freight Line", "East Dunes", "Copper Ward Platform", "Outer Salt Plain"))),
}

BEESTS = (
    ("strandbeest_dune", 172, 88),
    ("strandbeest_windflower", 142, 132),
    ("strandbeest", 174, 112),
)


def room_of(rid):
    """The room that the level `rid` is, or is a part of."""
    return STAGE if rid in STRETCHES else rid


def seam(rid, layer, side, x, floor):
    index = LINE.index(rid)
    offset, other_side = (-1, "east") if side == "west" else (1, "west")
    target = LINE[(index + offset) % len(LINE)]
    return entity("LoadingZone", x, floor - 96, WALL, 96, activation="EdgeExit",
                  id=f"{rid}_{layer}_{side}", name=f"{layer} {side}", presentation="Continuous",
                  target_room=room_of(target), target_zone=f"{target}_{layer}_{other_side}", bidirectional=True)


def ends(rid, layer, floor, width=WIDTH):
    """The edges of the room that the level is at an end of."""
    if rid in STRETCHES:
        sides = [side for side, end in (("west", STRETCHES[0]), ("east", STRETCHES[-1])) if rid == end]
    else:
        sides = ["west", "east"]
    return [seam(rid, layer, side, 0 if side == "west" else width - WALL, floor) for side in sides]


def desert(rid, width):
    index = LINE.index(rid)
    fauna = []
    for n, x in enumerate(range(848, width - 480, 1192)):
        actor, w, h = BEESTS[(index + n) % len(BEESTS)]
        fauna.append(entity("NpcSpawn", x - w // 2, ROAD - h, w, h, character_id=actor,
                            brain_override="townsfolk_roam"))
    if rid == COPPER:
        fauna.append(entity("NpcSpawn", 2640, ROAD - 100, 128, 100, character_id="camel",
                            brain_override="townsfolk_roam"))
    return [
        solid("desert_road", 0, ROAD, width, (FOOT if rid in STRETCHES else HEIGHT) - ROAD),
        *ends(rid, "road", ROAD, width),
        *fauna,
    ]


def hidden_deck(name, x, y, w, h=12):
    return entity("MovingPlatform", x, y, w, h, id=name, name=name,
                  visual="none", one_way=True, speed=0.0)


def stairs(zone, label, center, floor, target, target_zone):
    return [
        prop(f"{zone}_house", "frontier_capital_loading_bay", center - 105, floor - 150, 210, 150),
        entity("LoadingZone", center - 38, floor - 104, 76, 104, id=zone, name=label,
               activation="Door", presentation="SceneArt", target_room=room_of(target),
               target_zone=target_zone, bidirectional=True),
    ]


def viaduct(width):
    starts = list(range(0, width - 511, 512))
    if starts[-1] + 512 < width:
        starts.append(width - 512)
    return [
        prop(f"rail_span_{x}", "frontier_belt_rail_span", x, 708, 512, 700)
        for x in starts
    ]


def segment(rid):
    """A stretch of the belt: the viaduct, the road and what stands on them.
    The rails end at the parked Number 9, whose walk is at a car's floor."""
    parts = []
    if rid == rail_line.SIDING_WEST:
        x = WIDTH - 608
        parts += [
            prop("parked_coach", "frontier_belt_passenger", x, DECK, 608, 112),
            hidden_deck(f"{rid}_parked_coach_roof", x, DECK, 608),
            *rail_line.parked_car("parked_coach", x, DECK, 608, DECK + 82, f"{rid}_parked_coach_roof"),
            prop("parked_coach_step", "frontier_loose_crate", x - 72, rail_line.RAIL - 64, 64, 64),
            hidden_deck(f"{rid}_parked_coach_step_top", x - 72, rail_line.RAIL - 64, 64),
        ]
    parts += ends(rid, "rail", rail_line.PLATFORM if rid == SIDING else DECK)
    for x, zone, target, target_zone, label in STOPS.get(rid, ()):
        parts += stairs(zone, label, x, rail_line.PLATFORM, target, target_zone)
    if rid in LANDS:
        return LANDS[rid].segment(parts)
    extra = []
    if rid == rail_line.SIDING_WEST:
        extra += brake_yard.things()
    if rid not in STOPS:
        extra.append(prop("mileboard", "frontier_belt_mileboard", 2992, ROAD - 84, 96, 84))
    if rid == CAPITAL:
        # Up the wall that the city stands on, to the arcade of the Lower Wards.
        extra += [prop("desert_ladder", "frontier_life_ladder_514", 3040, ROAD - 526, 64, 538),
                  entity("LoadingZone", 3048, ROAD - 96, 48, 96, id="frontier_capital_desert_ladder", name="up to the Lower Wards",
                         activation="Door", presentation="SceneArt", target_room="frontier_capital_lower_wards",
                         target_zone="lower_wards_desert", bidirectional=True)]
    return [*viaduct(WIDTH), *extra, *parts, *rail_line.railway(rid), *mary_ride.things(rid), *desert(rid, WIDTH)]


def look(rid):
    """The ground of a stretch that is not the desert's."""
    if rid not in LANDS or LANDS[rid].BIOME == BIOME:
        return []
    return [entity("LookZone", 0, 0, WIDTH, FOOT, name=f"{rid}_look", terrain=LANDS[rid].BIOME, bare=False)]


BIOME = "frontier"


def rooms(generator):
    for rid in STRETCHES:
        x, w = POSITIONS[rid]
        first = rid == STRETCHES[0]
        foot = LANDS[rid].HEIGHT if rid in LANDS else HEIGHT
        yield rid, room(rid, [*segment(rid), *look(rid)], at=(x, 0), size=(w, FOOT), area=STAGE,
                        biome=BIOME if first else None, music="halfway_siding" if first else None,
                        bg="#b88a68", title=None, generator=generator, zoom=2.0,
                        extra='backdrop: "frontier_rail_belt",' if first else "",
                        # The view goes on along the stage. Its foot is the stretch's own.
                        camera=dict(clamp_mode="zone_bounds", view_bounds=True, view_bounds_min_x=0.0, view_bounds_min_y=0.0,
                                    view_bounds_max_x=float(STAGE_WIDTH), view_bounds_max_y=float(foot)))
