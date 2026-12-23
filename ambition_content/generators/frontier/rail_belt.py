"""Place the two continuous routes under the Frontier towns."""

import cinder_reach
import glass_flats
import rail_line
import red_mesa
import sage_basin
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

DECK = 608
ROAD = 1408
HEIGHT = 1536
WIDTH = 4096
#: The stretches that have their own land. A module gives the room's `RID`,
#: `HEIGHT` and `BIOME`, and `segment`, which places the room's edges on it.
LANDS = {land.RID: land for land in (cinder_reach, sage_basin, glass_flats, red_mesa, wreckers_cut)}
CARS_AT = ((0, 2400), (2400, 2800), (5200, 2400))
WEST = ("frontier_belt_west_salt", "frontier_belt_siding_west")
EAST = (
    SIDING, "frontier_belt_cinder_reach", DRY_DOCK, "frontier_belt_sage_basin",
    "frontier_belt_glass_flats", "frontier_belt_red_mesa", RAIL_CUT, CAPITAL,
    "frontier_belt_capital_freight", "frontier_belt_east_dunes", COPPER, "frontier_belt_outer_salt",
)
LINE = (*WEST, TAIL, CARS, HEAD, *EAST)
POSITIONS = {
    **{rid: (-14800 - len(WEST) * WIDTH + i * WIDTH, WIDTH) for i, rid in enumerate(WEST)},
    **{rid: (-14800 + x, w) for rid, (x, w) in zip((TAIL, CARS, HEAD), CARS_AT)},
    **{rid: (-7200 + i * WIDTH, WIDTH) for i, rid in enumerate(EAST)},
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


def seam(rid, layer, side, x, floor):
    index = LINE.index(rid)
    offset, other_side = (-1, "east") if side == "west" else (1, "west")
    target = LINE[(index + offset) % len(LINE)]
    return entity("LoadingZone", x, floor - 96, WALL, 96, activation="EdgeExit",
                  id=f"{rid}_{layer}_{side}", name=f"{layer} {side}", presentation="Continuous",
                  target_room=target, target_zone=f"{target}_{layer}_{other_side}", bidirectional=True)


def desert(rid, width):
    index = LINE.index(rid)
    fauna = []
    for n, x in enumerate(range(848, width - 480, 1192)):
        actor, w, h = BEESTS[(index + n) % len(BEESTS)]
        fauna.append(entity("NpcSpawn", x - w // 2, ROAD - h, w, h, character_id=actor,
                            brain_override="townsfolk_roam"))
    if rid == "frontier_belt_east_dunes":
        fauna.append(entity("NpcSpawn", 1438, ROAD - 26, 36, 26, character_id="jackalope",
                            brain_override="townsfolk_roam"))
    if rid == COPPER:
        fauna.append(entity("NpcSpawn", 2640, ROAD - 100, 128, 100, character_id="camel",
                            brain_override="townsfolk_roam"))
    return [
        solid("desert_road", 0, ROAD, width, HEIGHT - ROAD),
        seam(rid, "road", "west", 0, ROAD),
        seam(rid, "road", "east", width - WALL, ROAD),
        *fauna,
    ]


def hidden_deck(name, x, y, w, h=12):
    return entity("MovingPlatform", x, y, w, h, id=name, name=name,
                  visual="none", one_way=True, speed=0.0)


def stairs(zone, label, center, floor, target, target_zone):
    return [
        prop(f"{zone}_house", "frontier_capital_loading_bay", center - 105, floor - 150, 210, 150),
        entity("LoadingZone", center - 38, floor - 104, 76, 104, id=zone, name=label,
               activation="Door", presentation="SceneArt", target_room=target,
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
    west = rail_line.PLATFORM if rid == SIDING else rail_line.RAIL
    seams = [seam(rid, "rail", "west", 0, west)]
    if rid == rail_line.SIDING_WEST:
        x = WIDTH - 608
        seams += [
            prop("parked_coach", "frontier_belt_passenger", x, DECK, 608, 112),
            hidden_deck(f"{rid}_parked_coach_roof", x, DECK, 608),
            prop("parked_coach_step", "frontier_loose_crate", x - 72, rail_line.RAIL - 64, 64, 64),
            hidden_deck(f"{rid}_parked_coach_step_top", x - 72, rail_line.RAIL - 64, 64),
            seam(rid, "rail", "east", WIDTH - WALL, DECK),
        ]
    else:
        seams.append(seam(rid, "rail", "east", WIDTH - WALL, rail_line.RAIL))
    for x, zone, target, target_zone, label in STOPS.get(rid, ()):
        seams += stairs(zone, label, x, rail_line.PLATFORM, target, target_zone)
    if rid in LANDS:
        return LANDS[rid].segment([
            *seams, seam(rid, "road", "west", 0, ROAD), seam(rid, "road", "east", WIDTH - WALL, ROAD),
        ])
    extra = []
    if rid not in STOPS:
        extra.append(prop("mileboard", "frontier_belt_mileboard", 2992, ROAD - 84, 96, 84))
    if rid == "frontier_belt_capital_freight":
        extra.append(entity("NpcSpawn", 1616, rail_line.RAIL - 30, 32, 30, character_id="crow",
                            brain_override="stand_still"))
    return [*viaduct(WIDTH), *extra, *seams, *rail_line.railway(rid), *desert(rid, WIDTH)]


def rooms(generator):
    for rid in (*WEST, *EAST):
        x, w = POSITIONS[rid]
        backdrop = "frontier_rail_belt_city" if rid in (CAPITAL, COPPER, "frontier_belt_capital_freight") else "frontier_rail_belt"
        yield rid, room(rid, segment(rid), at=(x, 0), size=(w, LANDS[rid].HEIGHT if rid in LANDS else HEIGHT),
                        biome=LANDS[rid].BIOME if rid in LANDS else "frontier",
                        music="halfway_siding", bg="#b88a68", title=None, generator=generator, zoom=2.0,
                        extra=f'backdrop: "{backdrop}",')
