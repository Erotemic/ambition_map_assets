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
#: works, whichever way the train goes.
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
    ("engine", 2248, 528, 230, "frontier_line_engine"),
    ("engine_hatch", 2420, 492, 56, "none"),
    ("engine_cab", 2488, 448, 150, "none"),
    ("engine_boiler", 2638, 528, 300, "none"),
)

#: The locomotive at the east end of the Siding line is the Train Robber's kin:
#: a robot that stands up at each long stop (`frontier_line_robber.py`). It
#: waits until nobody is on it: `drop` or `crush` here changes that.
ROBBER = (
    ("robber_tender", 2291, 502, 113, "none"),
    ("robber", 2391, 448, 142, "frontier_line_robber"),
    ("robber_boiler", 2533, 544, 194, "none"),
    ("robber_head", 2727, 527, 101, "none"),
)
ROBBER_RIDERS = "wait"


def surfaces(line):
    """The surfaces of the line's train: which engine is at its east end."""
    if line.name != "frontier_siding_line":
        return SURFACES
    return tuple(one for one in SURFACES if one[0] not in ("engine", "engine_hatch", "engine_cab", "engine_boiler")) + ROBBER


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

#: `STOP_ACCELERATION` in `ambition_platformer2d_core::kinematic_path`.
ACCELERATION = 160
#: The seconds between two times that a train leaves the same end of its line.
PERIOD = 128


@dataclass(frozen=True)
class Line:
    """`stops` are the stations from west to east and their waits. The wait at
    the west end is `None`: it is what is left of the period."""

    name: str
    speed: int
    stops: tuple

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
    Line("frontier_siding_line", 420, ((SIDING, None), (CINDER, 8), (DRY_DOCK, 14))),
    Line("frontier_mesa_line", 600, ((DRY_DOCK, None), (RED_MESA, 8), (CAPITAL, 14))),
    Line("frontier_salt_line", 600, ((CAPITAL, None), (COPPER, 8), (SIDING_WEST, 6))),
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
            act = {}
            if name.startswith("robber"):
                act = {"stands_up": f"{line.name}_robber transform robot_idle revert 3.2 {ROBBER_RIDERS}"}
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


def robber_views(rid):
    """Where the Siding line's locomotive has time to stand up, the view looks
    up: it is 600 high on its feet."""
    line = LINES[0]
    if rid not in (line.stops[0][0], line.stops[-1][0]):
        return []
    x = STATIONS[rid][2] + ROBBER[0][1]
    return [entity("CameraZone", x - 160, 0, 860, RAIL, id=f"{rid}_robber_view", name="the locomotive on its feet",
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
    return [*line_way(rid, begin), *trackside(rid), *trains(rid), *robber_views(rid), *passengers(rid)]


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
