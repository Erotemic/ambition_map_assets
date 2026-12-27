"""The passenger lines: a track to walk on, the stations, and the trains that
run between them.

Three lines go round the belt from Halfway Siding to the dunes behind it. They
meet at Dry Dock and at the Capital, and the parked Number 9 closes what is
left of the ring. Each line has one train, which goes out and comes back. The
lines have one period, and at a station that two lines share, one train has
left before the other arrives.

The belt is one room (`rail_belt.STAGE`), and each of its LDtk levels is a
stretch of it. A train is a set of moving platforms, one for each surface a
body can stand on. Each has its own copy of the line, moved by its place in the
train. They are all in the stretch where the line begins, and their paths go on
through the stretches after it. The line is a `Shuttle` with waits, so the day
clock says where the train is, and its cars stop together. The art is
`targets/props/frontier_line_train.py`; the heights and lengths are its.
"""

from dataclasses import dataclass

import math

import rail_timetable as timetable
from district_kit import WALL, entity, prop, sign, start

WIDTH = 4096
#: The foot of the belt's stage, under its deepest stretch.
FOOT = 2368
RAIL = 720
#: A car's floor is a small hop above a station platform, so a train that
#: leaves takes only the people who boarded it.
PLATFORM = 620
FLOOR = 608
ROOF = 480
ROAD = 1408
STAIR_FALL = 0.4
#: The opening in the track that the stair goes down through.
HATCH = 64

#: Each surface of the train: its name, its x from the west end of the first coach, its
#: top, its width, and the art that is drawn from it.
#: The first coach is at 0, and an engine is at each end: the one in front
#: works, whichever way the train goes. The one at the east end is `LOCO`.
SURFACES = (
    ("engine_west", -254, 528, 230, "frontier_line_engine_west"),
    ("engine_west_hatch", -252, 492, 56, "none"),
    ("engine_west_cab", -414, 448, 150, "none"),
    ("engine_west_boiler", -714, 528, 300, "none"),
    ("coach_1", 0, FLOOR, 608, "frontier_line_coach_1"),
    ("coach_1_roof", 6, ROOF, 548, "none"),
    ("coach_2", 608, FLOOR, 608, "frontier_line_coach_2"),
    ("coach_2_roof", 614, ROOF, 548, "none"),
    ("flat", 1216, FLOOR, 528, "frontier_line_flat"),
    ("flat_trunk", 1232, 544, 96, "none"),
    ("flat_crates", 1516, 544, 160, "none"),
    ("box", 1744, ROOF, 480, "frontier_line_box"),
)

#: The locomotive at the east end of each train is a person
#: (`frontier_line_locomotives.py`), who stands up at each long stop. They wait
#: until nobody is on them: `drop` or `crush` here changes that.
LOCO = (
    ("loco_tender", 2291, 502, 113, "none"),
    ("loco", 2391, 448, 142, "loco"),
    ("loco_boiler", 2533, 544, 194, "none"),
    ("loco_head", 2727, 527, 101, "none"),
)
LOCO_RIDERS = "wait"
#: The seconds of a stop that one needs, to stand up and to fold.
STANDS_FROM = 9.5

#: Anthony Thracite's cars, from the west end of the first, and his own place.
FREIGHT_CARS = (
    ("logs", 0, FLOOR, 528, "frontier_line_logs"),
    ("logs_top", 44, 544, 396, "none"),
    ("hopper", 528, 512, 480, "frontier_line_hopper"),
    ("tank", 1056, 512, 480, "frontier_line_tank"),
    ("tank_dome", 1256, 480, 80, "none"),
)
#: How much shorter the freight is than a passenger train.
SHORTER = 688


def surfaces(line):
    """The surfaces of the line's train."""
    return (*SURFACES, *((name, x, top, w, f"frontier_loco_{line.engine}" if visual == "loco" else visual)
                         for name, x, top, w, visual in LOCO))


def freight_surfaces():
    west = [(name, x, top, w, "frontier_freight_engine_west" if visual != "none" else visual)
            for name, x, top, w, visual in SURFACES if name.startswith("engine_west")]
    his = [(name, x - SHORTER, top, w, "frontier_loco_anthony_thracite" if visual == "loco" else visual)
            for name, x, top, w, visual in LOCO]
    return (*west, *FREIGHT_CARS, *his)


#: The stretches of the belt's stage, from west to east. The Number 9 is
#: parked between the last and the first.
STRETCHES = (
    "frontier_belt_siding_platform", "frontier_belt_cinder_reach", "frontier_belt_dry_dock_platform",
    "frontier_belt_sage_basin", "frontier_belt_glass_flats", "frontier_belt_red_mesa",
    "frontier_capital_rail_cut", "frontier_belt_capital_platform", "frontier_belt_capital_freight",
    "frontier_belt_east_dunes", "frontier_belt_copper_platform", "frontier_belt_outer_salt",
    "frontier_belt_west_salt", "frontier_belt_siding_west",
)
SIDING, CINDER, DRY_DOCK, _, _, RED_MESA, _, CAPITAL, _, _, COPPER, _, _, SIDING_WEST = STRETCHES

#: Each station: the x of its platform in its stretch and the platform's width,
#: and the x where the west end of a train's first coach stands. At the west
#: edge of the stage the engine in front of it needs room too.
STATIONS = {
    SIDING: (0, 1380, 790),
    CINDER: (224, 720, 264),
    DRY_DOCK: (64, 1380, 214),
    RED_MESA: (1280, 720, 1320),
    CAPITAL: (64, 1380, 214),
    COPPER: (64, 1380, 214),
    SIDING_WEST: (500, 720, 540),
}

ACCELERATION = timetable.ACCELERATION
#: The seconds between two times that a train leaves the same end of its line.
PERIOD = 128


@dataclass(frozen=True)
class Line:
    """`stops` are the stations from west to east and their waits. The wait at
    the west end is `None`: it is what is left of the period."""

    name: str
    speed: int
    stops: tuple
    #: Who pulls it (`_locomotive_liveries.py`).
    engine: str

    @property
    def begins(self):
        """The stretch of its west end, which holds its train."""
        return self.stops[0][0]

    def places(self):
        """`(x, wait)` of the first coach's west end at each stop, from the west end
        of the stretch where the line begins."""
        first = STRETCHES.index(self.begins)
        at = [(STRETCHES.index(rid) - first) * WIDTH + STATIONS[rid][2] for rid, _ in self.stops]
        travel = sum((b - a) / self.speed + self.speed / ACCELERATION for a, b in zip(at, at[1:]))
        waits = [wait for _, wait in self.stops]
        first = PERIOD - 2 * travel - 2 * sum(waits[1:-1]) - waits[-1]
        if first < 6 or any(b - a < self.speed ** 2 / ACCELERATION for a, b in zip(at, at[1:])):
            raise SystemExit(f"{self.name}: the line does not fit in {PERIOD} s ({first:.1f} s at the west end)")
        return list(zip(at, [round(first, 3), *waits[1:]]))


LINES = (
    Line("frontier_siding_line", 420, ((SIDING, None), (CINDER, 8), (DRY_DOCK, 14)), "tomas"),
    Line("frontier_mesa_line", 600, ((DRY_DOCK, None), (RED_MESA, 8), (CAPITAL, 14)), "jack_nimble"),
    Line("frontier_salt_line", 660, ((CAPITAL, None), (COPPER, 8), (SIDING_WEST, 6)), "contrary_mary"),
)

#: The Contrary Mary's box car hums (`mary_ride.py`).
LOOKS = {"frontier_salt_line_box": "frontier_line_humming_box"}

#: Each line's passengers: the character, the place of their seat on the first
#: coach, and the way they face. They talk to each other
#: (`assets/data/overheard.ron`), and to a traveler who asks.
PASSENGERS = {
    "frontier_siding_line": (("piano_tuner", 324, "Right"), ("seed_salesman", 377, "Left")),
    "frontier_mesa_line": (("schoolteacher", 324, "Right"), ("shearer", 377, "Left")),
    "frontier_salt_line": (("salt_raker", 324, "Right"), ("telegraphist", 377, "Left")),
}

_, _, _, SAGE, GLASS, _, RAIL_CUT, _, FREIGHT, EAST_DUNES, _, OUTER_SALT, WEST_SALT, _ = STRETCHES
#: What a rider on the roofs meets. `bridges`: a rider crouches under one, or
#: goes down between the cars. `mail`: a bag that a jump from a roof takes.
TRACKSIDE = {
    SIDING: {"bridges": (2960,)},
    SAGE: {"bridges": (1480,), "mail": ((2900, "currency:25"),)},
    GLASS: {"bridges": (2300,), "mail": ((820, "currency:25"),)},
    RAIL_CUT: {"bridges": (980, 2620)},
    FREIGHT: {"bridges": (3000,), "mail": ((1500, "currency:25"),)},
    EAST_DUNES: {"mail": ((1700, "health:2"),)},
    OUTER_SALT: {"mail": ((1100, "currency:25"), (2700, "currency:25"))},
    WEST_SALT: {"bridges": (1240, 2860)},
}
#: The deck of a low bridge and the foot of its beams. It sweeps a person who
#: stands on a roof (480), and clears a tall one on a tender (528).
BRIDGE_TOP, BRIDGE_FOOT = 376, 436
#: From a low bridge to the ropes that warn of it, on each side: a second at
#: the speed of the fast lines.
WARNING = 620


def hidden(name, x, y, w, h=12, one_way=True):
    return entity("MovingPlatform", x, y, w, h, id=name, name=name, visual="none", one_way=one_way, speed=0.0)


def trains(rid):
    """The trains of the lines that begin in the stretch. A car's id starts
    with its line, so the state of a rail section (`rail_<line>`) holds all of
    the train."""
    made = []
    for line in LINES:
        if line.begins != rid:
            continue
        places = line.places()
        for name, x, top, w, visual in surfaces(line):
            car = f"{line.name}_{name}"
            act = stands_up(line.name) if name.startswith("loco") else {}
            points = ";".join(f"{at + x + w // 2},{top + 8},{wait}" for at, wait in places)
            # The box is where the editor shows the car; in play the clock says.
            shown = max(0, places[0][0] + x)
            made += [
                entity("KinematicPath", shown, top, 16, 16, name=f"{line.name} {name} path", id=f"{car}_path",
                       points=points, speed=line.speed, mode="Shuttle"),
                entity("MovingPlatform", shown, top, w, 16, id=car, name=f"{line.name} {name}",
                       path_id=f"{car}_path", one_way=True, visual=LOOKS.get(car, visual), **act),
            ]
    return made


def stands_up(line):
    return {"stands_up": f"{line}_loco transform robot_idle revert 3.2 {LOCO_RIDERS}"}


#: The second tracks, behind the first, in the x of the stage. A train on one
#: is `RISE` over the track that it lets the others use.
RISE = 88
#: How far a car's floor is from its art, so that no floor of a train that
#: stands on a second track is level with one that goes by in front: such a
#: floor takes the riders off it.
SHIFTS = {FLOOR: -2, 544: 1, 528: -1}
#: More than `ONE_WAY_CROSSING_SLOP` in `ambition_platformer2d_core`.
LEVEL = 9
LOOPS = {
    DRY_DOCK: timetable.Loop(None, STRETCHES.index(DRY_DOCK) * WIDTH + 3300),
    CAPITAL: timetable.Loop(STRETCHES.index(CAPITAL) * WIDTH - 1240, STRETCHES.index(CAPITAL) * WIDTH + 2688),
}
FREIGHT = "frontier_freight_line"
FREIGHT_SPEED = 540
#: Where the west end of its first car stands, in the two stretches.
FREIGHT_AT = {DRY_DOCK: 800, CAPITAL: 300}
#: The seconds it waits at the capital, and the second of the timetable at
#: which it leaves Dry Dock, behind the passenger train.
CAPITAL_WAIT, LEAVES_DRY_DOCK = 23.5, 37.0


def freight_places():
    """`(x at Dry Dock, x at the capital, wait at Dry Dock)`."""
    a, b = (STRETCHES.index(rid) * WIDTH + x for rid, x in FREIGHT_AT.items())
    # A switch goes up as well as along.
    way = b - a + 2 * (math.hypot(timetable.SWITCH, RISE) - timetable.SWITCH)
    travel = way / FREIGHT_SPEED + FREIGHT_SPEED / ACCELERATION
    return a, b, PERIOD - 2 * travel - CAPITAL_WAIT


def runs():
    """All the trains, as `rail_timetable` has them."""
    made = []
    for line in LINES:
        first = STRETCHES.index(line.begins) * WIDTH
        there = [(first + x, wait) for x, wait in line.places()]
        made.append(timetable.Run(line.name, line.speed, (*there, *there[-2:0:-1]), (-714, 2828)))
    a, b, wait = freight_places()
    return [*made, timetable.Run(FREIGHT, FREIGHT_SPEED, ((a, wait), (b, CAPITAL_WAIT)), (-714, 2828 - SHORTER),
                                 aside=True, start=wait - LEAVES_DRY_DOCK)]


timetable.check(runs(), tuple(LOOPS.values()))
for _, _, aside, _, _ in freight_surfaces():
    for name, _, top, _, _ in surfaces(LINES[0]):
        if abs(aside + SHIFTS.get(aside, 0) - RISE - top) < LEVEL:
            raise SystemExit(f"the freight's floor at {aside} is level with {name} when it stands aside")


def freight(rid):
    """Anthony Thracite's train, on the second track at Dry Dock."""
    if rid != DRY_DOCK:
        return []
    begin = STRETCHES.index(rid) * WIDTH
    a, b, wait = freight_places()
    down, up = LOOPS[DRY_DOCK].east - begin, LOOPS[CAPITAL].west - begin
    made = []
    for name, x, top, w, visual in freight_surfaces():
        car, middle, low = f"{FREIGHT}_{name}", x + w / 2, top + 8 + SHIFTS.get(top, 0)
        high = low - RISE
        out = [(down, high), (down + timetable.SWITCH, low), (up, low), (up + timetable.SWITCH, high)]
        points = [(a - begin + middle, high, f"{wait:.6f}"), *out, (b - begin + middle, high, CAPITAL_WAIT), *out[::-1]]
        shown = max(0, a - begin + x)
        made += [
            entity("KinematicPath", shown, top, 16, 16, name=f"{FREIGHT} {name} path", id=f"{car}_path",
                   points=";".join(",".join(str(part) for part in point) for point in points),
                   speed=FREIGHT_SPEED, mode="Timetable", start_offset_seconds=round((wait - LEAVES_DRY_DOCK) % PERIOD, 6)),
            entity("MovingPlatform", shown, top, w, 16, id=car, name=f"{FREIGHT} {name}", path_id=f"{car}_path",
                   one_way=True, visual=visual, **(stands_up(FREIGHT) if name.startswith("loco") else {})),
        ]
    return made


def second_track(rid):
    """What the stretch has of a second track: its bed, its switch, and the
    buffer stop at its end."""
    begin, made = STRETCHES.index(rid) * WIDTH, []

    def bed(x0, x1):
        for x in (*range(x0, x1 - 512, 512), x1 - 512):
            made.append(prop(f"second_track_{x}", "frontier_line_second_track", x, RAIL - RISE - 8, 512, RISE + 8))

    if rid == DRY_DOCK:
        end = LOOPS[rid].east - begin
        bed(0, end)
        made += [prop("second_track_switch", "frontier_line_switch", end, 612, timetable.SWITCH, 108),
                 prop("second_track_end", "frontier_line_buffer_stop", 8, RAIL - RISE - 60, 72, 68)]
    if rid == CAPITAL:
        end = LOOPS[rid].east - begin
        bed(0, end)
        made.append(prop("second_track_end", "frontier_line_buffer_stop", end - 80, RAIL - RISE - 60, 72, 68, flip_x=True))
    if rid == RAIL_CUT:
        switch = LOOPS[CAPITAL].west - begin
        made.append(prop("second_track_switch", "frontier_line_switch", switch, 612, timetable.SWITCH, 108, flip_x=True))
        bed(switch + timetable.SWITCH, WIDTH)
    return made


def names(engine):
    return engine.replace("_", " ").upper()


def board(rid):
    """The board of trains, with who leaves this station and which way."""
    x, w, _ = STATIONS[rid]
    if w != 1380:
        return []
    ways = {"WEST": [], "EAST": []}
    for line in LINES:
        stops = [stop for stop, _ in line.stops]
        if rid in stops[1:]:
            ways["WEST"].append(names(line.engine))
        if rid in stops[:-1]:
            ways["EAST"].append(names(line.engine))
    if rid in LOOPS:
        ways["EAST" if rid == DRY_DOCK else "WEST"].append("ANTHONY THRACITE")
    text = "   ".join(f"{way}: {', '.join(who)}" for way, who in ways.items() if who)
    return [prop("train_board", "frontier_line_timetable", x + 640, PLATFORM - 168, 280, 168),
            sign("train_board_text", x + 780, PLATFORM - 204, text, 620)]


def loco_views(rid):
    """Where a locomotive has time to stand up, the view looks up: it is 600
    high on its feet."""
    first = STRETCHES.index(rid) * WIDTH
    long_stops = [line for line in LINES for x, wait in line.places()
                  if wait >= STANDS_FROM and STRETCHES.index(line.begins) * WIDTH + x == first + STATIONS.get(rid, (0, 0, -1))[2]]
    if not long_stops:
        return []
    x = STATIONS[rid][2] + LOCO[0][1]
    west = min(x, FREIGHT_AT[rid] + LOCO[0][1] - SHORTER) if rid in FREIGHT_AT else x
    return [entity("CameraZone", west - 160, 0, x - west + 860, RAIL, id=f"{rid}_loco_view", name="the locomotive on its feet",
                   mode="Default", priority=1, easing_hz=1.4, zoom=2.35, target_offset_y=-225.0)]


def passengers(rid):
    """The people in the first coach of each train that begins here."""
    made = []
    for line in LINES:
        if line.begins != rid:
            continue
        coach = line.places()[0][0]
        for who, along, facing in PASSENGERS[line.name]:
            made.append(entity("NpcSpawn", coach + along - 14, FLOOR - 48, 28, 48, character_id=f"npc_frontier_{who}",
                               dialogue_id=f"frontier_{who}", prompt="Talk", rides=f"{line.name}_coach_1",
                               pose="chair_sit_idle", facing=facing))
    return made


def trackside(rid):
    """The low bridges with their warning ropes, and the mail cranes."""
    here, made = TRACKSIDE.get(rid, {}), []
    for x in here.get("bridges", ()):
        made += [prop(f"low_bridge_{x}", "frontier_line_low_bridge", x - 80, 340, 160, 380),
                 hidden(f"{rid}_low_bridge_{x}", x - 66, BRIDGE_TOP, 132, BRIDGE_FOOT - BRIDGE_TOP, one_way=False)]
        made += [prop(f"telltale_{at}", "frontier_line_telltale", at - 84, 348, 148, 372) for at in (x - WARNING, x + WARNING)]
    for x, kind in here.get("mail", ()):
        made += [prop(f"mail_crane_{x}", "frontier_line_mail_crane", x - 41, 336, 92, 384),
                 entity("PickupSpawn", x - 12, 392, 24, 24, name="a bag on the mail crane", kind=kind, respawn="Never")]
    return made


def closed(line):
    """The flag that is set while `line` is closed (`world.set_region rail_<line> closed`)."""
    return f"region.rail_{line}.closed"


def signals(rid):
    """At each station, a signal for each line that stops there, on the side
    that its trains leave by. The state of the line sets its arm."""
    x, w, _ = STATIONS[rid]
    made = []
    for line in LINES:
        stops = [stop for stop, _ in line.stops]
        if rid not in stops:
            continue
        east = rid != stops[-1]
        at = x + w - 100 if east else x + 8
        shut, slow = f"world.flag_set {closed(line.name)}", f"world.flag_set region.rail_{line.name}.degraded"
        for aspect, when in (("stop", shut), ("caution", slow), ("clear", f"not {shut} and not {slow}")):
            made.append(prop(f"{line.name}_signal_{aspect}", f"frontier_line_signal_{aspect}", at, 480, 92, 240,
                             flip_x=not east, present_when=when))
    return made


#: Rocq's gang cut a coal wagon loose at Cinder Reach, and the Siding line is
#: closed until the coal is off it (`cutscenes/west.ron`).
SPILL = "world.flag_set coal_at_cinder_reach"


def notice(x, floor):
    """The board that says why the Siding line is closed."""
    return prop("line_notice", "frontier_line_notice", x, floor - 108, 216, 108, present_when=SPILL)


def stair(x):
    """From a platform's east end at `x` down to the road."""
    foot = x + 200 + round((ROAD - PLATFORM) / STAIR_FALL)
    return [
        prop("platform_stair", "frontier_line_stair", x, PLATFORM - 8, 2178, 796),
        entity("SurfaceChain", x, PLATFORM, 16, 16, name="station stair to the road",
               points=f"{x},{PLATFORM}; {x + 200},{PLATFORM}; {foot},{ROAD}",
               boarding="up", fill=False, visual="none"),
        sign("stair_foot", foot - 60, ROAD - 128, "↑  STATION STAIR", 300),
    ]


def track(rid, opening=None):
    """The track's deck, with an opening of `HATCH` at `opening`."""
    if opening is None:
        return [hidden(f"{rid}_track", 0, RAIL, WIDTH)]
    return [hidden(f"{rid}_track_west", 0, RAIL, opening),
            hidden(f"{rid}_track_east", opening + HATCH, RAIL, WIDTH - opening - HATCH)]


def arrival(rid, x, floor):
    """Where a visit to the stretch begins. The stretch's name is the zone, so
    a scene or a test comes to this part of the stage by it
    (`world.travel_players frontier_belt frontier_capital_rail_cut`). The first
    stretch has the stage's own start as well."""
    zone = entity("LoadingZone", x - 24, floor - 96, 48, 96, id=rid, name=rid.replace("_", " "), activation="Door",
                  presentation="SceneArt", target_room="", target_zone="", bidirectional=False)
    return [start(rid, x, floor), zone] if rid == STRETCHES[0] else [zone]


def platform(rid):
    x, w, _ = STATIONS[rid]
    art = "frontier_line_platform" if w == 1380 else "frontier_line_halt"
    return [
        *signals(rid),
        *board(rid),
        prop("station_platform", art, x, PLATFORM - 8, w, 108),
        *([notice(x + 330, PLATFORM)] if rid in (SIDING, DRY_DOCK) else []),
        # Solid: a drop through a car's floor stops on the platform.
        hidden(f"{rid}_platform_deck", x, PLATFORM, w, one_way=False),
        *arrival(rid, x + 176, PLATFORM),
    ]


def halt_steps(rid):
    """The crate between the rails and each end of a halt. A walker on the
    rails goes up over the halt, not under it."""
    x, w, _ = STATIONS[rid]
    return [part for side, at in (("west", x - 64), ("east", x + w)) for part in (
        prop(f"halt_step_{side}", "frontier_loose_crate", at, RAIL - 64, 64, 64),
        hidden(f"{rid}_halt_step_{side}", at, RAIL - 64, 64, 64, one_way=False),
    )]


def railway(rid, begin=None):
    """What the stretch has of the railway. `begin` is where a visit starts, as
    (x, floor), in a stretch with no station; else it is on the rails."""
    return [*line_way(rid, begin), *trackside(rid), *second_track(rid), *trains(rid), *freight(rid), *loco_views(rid),
            *passengers(rid)]


def line_way(rid, begin=None):
    """The stretch's track and station. A long platform has a stair to the
    road, which goes down through the track: a body on the stair must not land
    on the deck. A halt has a crate at each end to step up on."""
    if rid not in STATIONS:
        return [*track(rid), *arrival(rid, *(begin or (176, RAIL)))]
    x, w, _ = STATIONS[rid]
    if w == 1380:
        opening = x + w + 200 + round((RAIL - PLATFORM) / STAIR_FALL)
        return [*platform(rid), *track(rid, opening), *stair(x + w)]
    return [*platform(rid), *track(rid), *halt_steps(rid)]


if __name__ == "__main__":
    for run in runs():
        stops, cycle = run.times()
        at = ", ".join(f"x {x:.0f} from {(come - run.start) % cycle:.1f} to {(go - run.start) % cycle:.1f}" for come, go, x in stops)
        print(f"{run.name} ({cycle:.3f} s): {at}")
