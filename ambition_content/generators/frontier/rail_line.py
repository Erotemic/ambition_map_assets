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

import rail_timetable as timetable
from district_kit import entity, prop, sign, start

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
#: The first coach is at 0, and an engine is at each end (`LOCO`, `LOCO_WEST`):
#: the one in front works, whichever way the train goes.
SURFACES = (
    ("coach_1", 0, FLOOR, 560, "frontier_line_coach_1"),
    ("coach_1_gangway", 560, FLOOR, 48, "none"),
    ("coach_1_brake", 572, 526, 24, "none"),
    ("coach_1_roof", 6, ROOF, 548, "none"),
    ("coach_2", 608, FLOOR, 560, "frontier_line_coach_2"),
    ("coach_2_gangway", 1168, FLOOR, 48, "none"),
    ("coach_2_brake", 1180, 526, 24, "none"),
    ("coach_2_roof", 614, ROOF, 548, "none"),
    ("flat", 1216, FLOOR, 528, "frontier_line_flat"),
    ("flat_trunk", 1232, 544, 96, "none"),
    ("flat_crates", 1516, 544, 160, "none"),
    ("box", 1744, ROOF, 480, "frontier_line_box"),
)

#: The locomotive at each end of a train is a person
#: (`frontier_line_locomotives.py`), who stands up at each long stop. They wait
#: until nobody is on them: `drop` or `crush` here changes that.
LOCO = (
    ("loco_tender", 2291, 502, 113, "none"),
    ("loco", 2391, 448, 142, "loco"),
    ("loco_boiler", 2533, 544, 194, "none"),
    ("loco_head", 2727, 527, 101, "none"),
)
#: The one at the west end is the same machine, in a mirror about the middle of
#: the cars. On a line with one locomotive (`turning`), it is the same person,
#: who has gone round to that end.
CARS = 2224
LOCO_WEST = tuple((name.replace("loco", "west_loco"), CARS - x - w, top, w, visual) for name, x, top, w, visual in LOCO)
LOCO_RIDERS = "wait"
#: The seconds of a stop that one needs, to stand up and to fold.
STANDS_FROM = 9.5
#: How long the one locomotive of a train is at a stop before it goes to the
#: other end: it stands up, and there is time for a word. Those who are still
#: on it when it must go fall off.
TURNS_AFTER = 6.5
#: What it needs at the other end, to fold and make steam.
TURNED_BEFORE = 5.0
#: Those who go over their train on the jets in their shoes (`robot_fly`, and
#: `flies` in the game's `platform_looks.ron`), and how long each is at a stop before
#: it goes, and after it has landed. The others walk.
FLIES = {
    "jack_nimble": (5.0, 4.6, "robot_fly"),
    "tomas": (TURNS_AFTER, TURNED_BEFORE, "jet_fly"),
}

#: Anthony Thracite's cars, from the west end of the first, and his own place.
#: His train goes round the High Belt (`high_belt.py`).
FREIGHT_CARS = (
    ("coach_1", 0, FLOOR, 560, "frontier_line_coach_1"),
    ("coach_1_gangway", 560, FLOOR, 48, "none"),
    ("coach_1_brake", 572, 526, 24, "none"),
    ("coach_1_roof", 6, ROOF, 548, "none"),
    ("logs", 608, FLOOR, 528, "frontier_line_logs"),
    ("logs_top", 652, 544, 396, "none"),
    ("hopper", 1136, 512, 480, "frontier_line_hopper"),
    ("tank", 1664, 512, 480, "frontier_line_tank"),
    ("tank_dome", 1864, 480, 80, "none"),
)
#: How much shorter the freight is than a passenger train.
SHORTER = 80


def surfaces(line):
    """The surfaces of the line's train, without a locomotive that goes round it
    (`turning`)."""
    if line.engine_west is None:
        return SURFACES
    return (*pulled_by(line.engine_west, LOCO_WEST), *SURFACES, *pulled_by(line.engine, LOCO))


def pulled_by(who, parts):
    """A locomotive's surfaces, with the look of the person that it is."""
    return tuple((name, x, top, w, f"frontier_loco_{who}" if visual == "loco" else visual)
                 for name, x, top, w, visual in parts)


def freight_surfaces():
    his = [(name, x - SHORTER, top, w, visual) for name, x, top, w, visual in pulled_by("anthony_thracite", LOCO)]
    return (*pulled_by("wee_willie_clinker", LOCO_WEST), *FREIGHT_CARS, *his)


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
PERIOD = 138


@dataclass(frozen=True)
class Line:
    """`stops` are the stations from west to east and their waits. The wait at
    the west end is `None`: it is what is left of the period."""

    name: str
    speed: int
    stops: tuple
    #: Who pulls it east, and who pulls it west (`_locomotive_liveries.py`).
    #: With nobody for the west, the one gets up at each end of the line and
    #: walks to the other end of the train, or flies there (`FLIES`).
    engine: str
    engine_west: str | None = None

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
    Line("frontier_siding_line", 420, ((SIDING, None), (CINDER, 8), (DRY_DOCK, 29)), "tomas"),
    Line("frontier_mesa_line", 600, ((DRY_DOCK, None), (RED_MESA, 8), (CAPITAL, 19.4)), "jack_nimble"),
    Line("frontier_salt_line", 660, ((CAPITAL, None), (COPPER, 8), (SIDING_WEST, 10)), "contrary_mary", "humpty_dumper"),
)

#: The Contrary Mary's box car hums (`mary_ride.py`).
LOOKS = {"frontier_salt_line_box": "frontier_line_humming_box"}

#: Each line's conductor, on their feet in the second coach. They are named
#: after people who told the stories of another railway.
CONDUCTORS = {
    "frontier_siding_line": "gorge_carline",
    "frontier_mesa_line": "alec_boltwin",
    "frontier_salt_line": "pierce_brassman",
}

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


def parked_car(name, x, top, width, deck, roof):
    """The two end platforms and the cabin between them. The prop has the same name."""
    return [
        hidden(name + "_west", x, deck, 40),
        hidden(name + "_deck", x + 40, deck, width - 80),
        hidden(name + "_east", x + width - 40, deck, 40),
        entity("Cabin", x + 40, top + 12, width - 80, deck - top - 12,
               id=name, doors="Both", roof=roof, floor=name + "_deck"),
    ]


def train(name, parts, places, speed, down=0):
    """A train: its cars and their paths. `places` are the `(x, wait)` of the
    west end of its first car, and `down` is how far its rail is under `RAIL`.
    A car's id starts with the line, so the state of a rail section
    (`rail_<line>`) holds all of the train."""
    made = []
    for part, x, top, w, visual in parts:
        car, y = f"{name}_{part}", top + down
        points = ";".join(f"{at + x + w // 2},{y + 8},{wait}" for at, wait in places)
        if part in ("coach_1", "coach_2"):
            made.append(entity("Cabin", max(0, places[0][0] + x), y - 112, w, 112,
                               id=car + "_inside", rides=car, floor=car, roof=car + "_roof",
                               doors="Right" if part == "coach_1" else "Both"))
        # The box is where the editor shows the car; in play the clock says.
        shown = max(0, places[0][0] + x)
        made += [
            entity("KinematicPath", shown, y, 16, 16, name=f"{name} {part} path", id=f"{car}_path",
                   points=points, speed=speed, mode="Shuttle"),
            entity("MovingPlatform", shown, y, w, 16, id=car, name=f"{name} {part}", path_id=f"{car}_path",
                   one_way=True, visual=LOOKS.get(car, visual), **(stands_up(name, part) if "loco" in part else {})),
        ]
    return made


def turning(line):
    """The one locomotive of the line's train, which goes round it at each end of
    the line. Its way is a loop: out at the east end of the cars, on foot along
    them, and back at the west end. The loop takes as long as the way of the
    cars, so they leave together."""
    made, places = [], line.places()
    after, before, row = FLIES.get(line.engine, (TURNS_AFTER, TURNED_BEFORE, "robot_walk"))
    for part, x, top, w, visual in pulled_by(line.engine, LOCO):
        car, y = f"{line.name}_{part}", top + 8
        other = CARS - x - w
        walk = (x - other) / line.speed + line.speed / ACCELERATION

        def end(at, wait, first, then):
            rest = wait - after - walk
            if rest < before:
                raise SystemExit(f"{line.name}: {line.engine} has {rest:.1f} s to fold at the other end, and needs {before}")
            return [(at + first, after), (at + then, round(rest, 6))]

        middle = places[1:-1]
        legs = [*end(*places[0], other, x), *((at + x, wait) for at, wait in middle),
                *end(*places[-1], x, other), *((at + other, wait) for at, wait in reversed(middle))]
        walks = (0, len(middle) + 2)
        shown = places[0][0] + x
        made += [
            entity("KinematicPath", shown, top, 16, 16, name=f"{line.name} {part} path", id=f"{car}_path",
                   points=";".join(f"{at + w // 2},{y},{wait}" for at, wait in legs), speed=line.speed, mode="Timetable"),
            entity("MovingPlatform", shown, top, w, 16, id=car, name=f"{line.name} {part}", path_id=f"{car}_path", one_way=True,
                   visual=visual, stands_up=f"{stands_up(line.name, part)['stands_up']} {row} {','.join(map(str, walks))}"),
        ]
    return made


def trains(rid):
    """The trains of the lines that begin in the stretch."""
    return [part for line in LINES if line.begins == rid
            for part in (*train(line.name, surfaces(line), line.places(), line.speed),
                         *(turning(line) if line.engine_west is None else ()))]


def stands_up(line, part):
    group = "west_loco" if part.startswith("west") else "loco"
    return {"stands_up": f"{line}_{group} transform robot_idle revert 3.2 {LOCO_RIDERS}"}


def runs():
    """All the trains, as `rail_timetable` has them."""
    made = []
    for line in LINES:
        first = STRETCHES.index(line.begins) * WIDTH
        there = [(first + x, wait) for x, wait in line.places()]
        made.append(timetable.Run(line.name, line.speed, (*there, *there[-2:0:-1]), (-604, 2828)))
    return made


# There is one track, and no train waits beside it: a train behind a train, or
# a second bed behind the first, is only noise in the picture. More traffic
# gets a line of its own at another height, as the High Belt is.
timetable.check(runs())


#: The large stations, by the names of their boards.
BOARDS = {SIDING: "siding", DRY_DOCK: "dry_dock", CAPITAL: "capital", COPPER: "copper"}


def board(rid):
    """The board of trains (`frontier_line_freight.BOARDS`). In the window of
    each row the game counts down to the time that the train leaves that way
    (`rendering/train_times.rs`). The rows are in the order of the lines. It is
    over the roofs of a train that stands in front of it."""
    if rid not in BOARDS:
        return []
    x, top = STATIONS[rid][0] + 640, PLATFORM - 328
    leaving = [(line.name, way) for line in LINES for stops in [[stop for stop, _ in line.stops]]
               for way, among in (("west", stops[1:]), ("east", stops[:-1])) if rid in among]
    return [prop("train_board", f"frontier_line_timetable_{BOARDS[rid]}", x, top, 280, 328),
            *(sign(f"train_board_time_{n}", x + 229, top + 64 + n * 27, f"{{train {line}_coach_1 {way}}}", 54)
              for n, (line, way) in enumerate(leaving))]


def loco_view(name, x, rail, w=860):
    """Where the locomotive at `x` stands up, the view looks up: it is 600
    high on its feet."""
    return entity("CameraZone", x - 160, 0, w, rail, id=f"{name}_loco_view", name="the locomotive on its feet",
                  mode="Default", priority=1, easing_hz=1.4, zoom=2.35, target_offset_y=-225.0)


def loco_views(rid):
    first = STRETCHES.index(rid) * WIDTH
    long_stops = [line for line in LINES for x, wait in line.places()
                  if wait >= STANDS_FROM and STRETCHES.index(line.begins) * WIDTH + x == first + STATIONS.get(rid, (0, 0, -1))[2]]
    east = [loco_view(rid, STATIONS[rid][2] + LOCO[0][1], RAIL)] if long_stops else []
    return east + loco_views_west(rid)


def loco_views_west(rid):
    """The same at the west ends. The one there can stand in the stretch before
    its station's."""
    here, made = STRETCHES.index(rid) * WIDTH, []
    ends = {STRETCHES.index(line.begins) * WIDTH + x for line in LINES for x, wait in line.places() if wait >= STANDS_FROM}
    for at in sorted(ends):
        x0, x1 = max(at - 740, here), min(at - 100, here + WIDTH)
        # The end of the platform sees it too, from the next stretch.
        if x1 - x0 > 60:
            made.append(loco_view(f"{rid}_west", x0 - here + 160, RAIL, x1 - x0))
    return made


def person(who, car, x, floor, facing, **fields):
    """Someone on a train: they ride on `car`."""
    return entity("NpcSpawn", x - 14, floor - 48, 28, 48, character_id=f"npc_frontier_{who}", dialogue_id=f"frontier_{who}",
                  prompt="Talk", rides=car, facing=facing, **fields)


def voice(who, line, parts, at, rail, short=0):
    """The locomotive `who` of the train `line`, to talk to while they stand:
    `parts` are their surfaces (`LOCO`), and `at` is where the train's first
    car is. The train is what is drawn."""
    name, x, _, w, _ = next(part for part in parts if part[4] == "loco")
    who = {"tomas": "tomas_thomas"}.get(who, who)
    return entity("NpcSpawn", max(0, at + x - short) + w // 2 - 14, rail - 48, 28, 48, character_id=f"npc_frontier_{who}",
                  dialogue_id=f"frontier_{who}", prompt="Talk", voice_of=f"{line}_{name}")


def passengers(rid):
    """The people in the first coach of each train that begins here, and its
    conductor in the second. Its two locomotives are people too."""
    made = []
    for line in LINES:
        if line.begins != rid:
            continue
        coach = line.places()[0][0]
        for who, along, facing in PASSENGERS[line.name]:
            made.append(person(who, f"{line.name}_coach_1", coach + along, FLOOR, facing, pose="chair_sit_idle"))
        made.append(person(CONDUCTORS[line.name], f"{line.name}_coach_2", coach + 608 + 110, FLOOR, "Left"))
        made.append(voice(line.engine, line.name, LOCO, coach, RAIL))
        if line.engine_west is not None:
            made.append(voice(line.engine_west, line.name, LOCO_WEST, coach, RAIL))
    return made


def low_bridge(name, x, down=0):
    """A low bridge, and the ropes that warn of it on each side."""
    return [prop(f"low_bridge_{x}", "frontier_line_low_bridge", x - 80, 340 + down, 160, 380),
            hidden(f"{name}_low_bridge_{x}", x - 66, BRIDGE_TOP + down, 132, BRIDGE_FOOT - BRIDGE_TOP, one_way=False),
            *(prop(f"telltale_{at}", "frontier_line_telltale", at - 84, 348 + down, 148, 372) for at in (x - WARNING, x + WARNING))]


def mail_crane(x, kind, down=0):
    return [prop(f"mail_crane_{x}", "frontier_line_mail_crane", x - 41, 336 + down, 92, 384),
            entity("PickupSpawn", x - 12, 392 + down, 24, 24, name="a bag on the mail crane", kind=kind, respawn="Never")]


def trackside(rid):
    """The low bridges with their warning ropes, and the mail cranes."""
    here = TRACKSIDE.get(rid, {})
    return [part for x in here.get("bridges", ()) for part in low_bridge(rid, x)] + \
           [part for x, kind in here.get("mail", ()) for part in mail_crane(x, kind)]


def signals(rid):
    """At each station, a signal for each line that stops there, on the side
    that its trains leave by. It is at stop until a train is about to leave,
    and at stop again when the train has passed. A closed line keeps it there."""
    x, w, _ = STATIONS[rid]
    made = []
    for line in LINES:
        stops = [stop for stop, _ in line.stops]
        if rid not in stops:
            continue
        east = rid != stops[-1]
        at = x + w - 100 if east else x + 8
        slow = f"world.flag_set region.rail_{line.name}.degraded"
        go = f"world.flag_set train.{line.name}_coach_1.{'east' if east else 'west'}.clear"
        for aspect, when in (("stop", f"not {go}"), ("caution", f"{go} and {slow}"), ("clear", f"{go} and not {slow}")):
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


def step(name, at, down=0):
    """The crate between the rails and the end of a halt. A walker on the
    rails goes up over the halt, not under it."""
    return [prop(f"{name}_step", "frontier_loose_crate", at, RAIL + down - 64, 64, 64),
            hidden(f"{name}_step_top", at, RAIL + down - 64, 64, 64, one_way=False)]


def halt_steps(rid):
    x, w, _ = STATIONS[rid]
    return [*step(f"{rid}_west", x - 64), *step(f"{rid}_east", x + w)]


def railway(rid, begin=None):
    """What the stretch has of the railway. `begin` is where a visit starts, as
    (x, floor), in a stretch with no station; else it is on the rails."""
    return [*line_way(rid, begin), *trackside(rid), *trains(rid), *loco_views(rid),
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
