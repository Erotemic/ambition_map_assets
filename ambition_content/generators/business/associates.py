"""Arm's Length Lane, west of Founders' Plaza, and the firm that has its
tallest building: Sybil & Associates
(`docs/planning/game/business-dimension.md`).

              [the room behind the files]--[ the offices ]
                                               |     \\ door, to the roof
                               [ the lobby ]---+      \\
                                    | door             \\
    [ Arm's Length Lane:  the brokerage  |  the firm, its billboard ] ==== [ Founders' Plaza ]

- The lane has two ways up to the billboard. One is outside: the
  brokerage's awning, sill, balcony and roof, then the fire escape. The other
  is through the firm.
- The lobby's stair goes up to the offices by the east side.
- The offices are four floors round a paternoster: open cars on a chain that
  does not stop, up the west side and down the east. Each floor is also one
  jump at a time from the next by what stands on it: the practice seats, the
  files, the back of the dining-room set.
- The bookcase on the west wall of the top floor breaks. Behind it is a room
  that the firm does not mention, and neither does any sign or line.

All the staff are Sybil, each in the clothes of its job (`npc_sybil_*`). No
text says so.
"""
from __future__ import annotations

from district_kit import WALL, breakable_wall, door, edge, entity, ledge, resident, solid, start
from district_scenery import foot, piece

from _put import painted

LANE = "business_arms_length_lane"
LOBBY = "business_associates_lobby"
OFFICES = "business_associates_offices"
PRIVATE = "business_associates_private"

#: Where each room is on the flat map, and its size.
ROOMS_AT = {
    LANE: ((-1920, -704), (1920, 1472)),
    LOBBY: ((-1728, -1408), (1536, 640)),
    OFFICES: ((-192, -2320), (1536, 1312)),
    PRIVATE: ((-832, -2432), (640, 448)),
}

LANE_FLOOR = 1344
ROOF = 480
LOBBY_FLOOR = 576
LANDING = 320
#: The offices' floors, from the way in to her own.
FLOORS = (1232, 912, 592, 272)
#: The two halves of each floor, and the shaft between them.
WEST, EAST = (WALL, 616), (920, 1520)
#: The paternoster: the middles of its two sides, and of its ends. At the foot
#: the floor of a car is level with the first floor.
UP_X, DOWN_X = 688, 848
TOP_Y, FOOT_Y = 168, 1240
CARS, CAR_W, CAR_SPEED = 6, 112, 64.0
PRIVATE_FLOOR = 384


def art(kind, x, y, **fields):
    return piece(f"business_{kind}", x, y, **fields)


def on(kind, x, floor, **fields):
    """A thing of the firm's, its left at `x`, on `floor`."""
    return art(f"associates_{kind}", x, round(floor - foot(f"business_associates_{kind}")), name=f"associates_{kind}_{x}_{floor}", **fields)


#: A thing that stands in front of everyone, the player also: a rope, a ring.
#: A counter or a desk hides its clerk and not the player: its row in
#: `prop_sheets/business.ron` has `over: Actors`, and it needs no `FRONT`.
FRONT = {"draw": "Enclosure"}


def hidden_edge(zone, x, floor, to_room, to_zone):
    """A side exit with no marker and no words: the room does not mention it."""
    return entity("LoadingZone", x, floor - 96, 16, 96, id=zone, name=zone, activation="EdgeExit", presentation="SceneArt",
                  target_room=to_room, target_zone=to_zone, bidirectional=True)


def street_door(*args):
    """A way out of the firm: the door of the street side, seen from inside."""
    return door(*args).replace('activation: "Door"', 'activation: "Door", presentation: "SceneLabel", door_skin: "business"')


def staff(dialogue, x, floor, facing="Right", who=None, **rest):
    """One of her bodies. Each job has clothes of its own (`npc_sybil_*`)."""
    line = resident(f"npc_sybil_{who}" if who else "npc_sybil", dialogue, x, floor, **rest)
    return line if facing == "Right" else line.replace("brain_override:", f'facing: "{facing}", brain_override:')


def asleep(x, floor):
    """The main one, in the tank. Nobody can reach her to talk; she talks in
    her sleep (her barks)."""
    return entity("NpcSpawn", x - 16, floor - 64, 32, 64, character_id="npc_sybil_tank", brain_override="stand_still")


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x, floor - 58, 76, 58, name=name, reward=reward)


def lane(plaza, plaza_zone, row, row_zone):
    w, h = ROOMS_AT[LANE][1]
    g = LANE_FLOOR
    return [
        art("lane_brokerage", 60, 952), art("lane_door", 335, 1238),
        art("associates_fire_escape", 632, 512),
        art("associates_front", 744, 464), art("associates_front_doors", 1192, 1244),
        art("associates_roof_hut", 784, 356), art("associates_roof_door", 820, 387),
        art("associates_billboard", 936, 136),
        solid("paving", 0, g, w, h - g),
        solid("west_wall", 0, 0, WALL, g - 96),
        solid("east_wall", w - WALL, 0, WALL, g - 96),
        edge("lane_to_supply", "to Supply Row", 0, g, row, row_zone),
        edge("lane_to_plaza", "to Founders' Plaza", w - WALL, g, plaza, plaza_zone),
        start(LANE, 1780, g),
        painted(door("lane_loop_door", "into the Loop", 337, g, "business_the_loop", "loop_door")),
        # The brokerage: a jump and a double jump to its awning.
        ledge("broker_awning", 120, 1216, 440),
        ledge("broker_sill", 116, 1136, 200),
        ledge("broker_balcony", 368, 1056, 212),
        ledge("broker_roof", 82, 976, 524),
        *[ledge(f"escape_{n}", 640, y, 120) for n, y in enumerate((896, 832, 752, 688, 608, 544))],
        # The firm.
        painted(door("lane_front_door", "into Sybil & Associates", 1216, g, LOBBY, "lobby_door")),
        ledge("canopy", 1100, 1216, 280),
        ledge("roof", 754, ROOF, 972),
        painted(door("lane_roof_door", "down into the offices", 828, ROOF, OFFICES, "offices_roof_door")),
        ledge("billboard_walk", 944, 416, 720),
        *[ledge(f"billboard_rung_{n}", 1656, y, 84) for n, y in enumerate((352, 288, 224, 160))],
        ledge("billboard_top", 952, 144, 704),
        chest("the sign painter's tin", "currency:45", 1540, 144),
    ]


def lobby():
    w, h = ROOMS_AT[LOBBY][1]
    g = LOBBY_FLOOR
    return [
        *[art("associates_lobby_bay", 16 + 301 * n, 32, name=f"lobby_bay_{n}") for n in range(5)],
        art("associates_stairwell", 968, 284),
        on("plant", 164, g), on("sofa", 232, g), on("sofa", 380, g), on("plant", 526, g),
        on("plant", 830, g), on("coat_rack", 896, g),
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall_upper", w - WALL, 32, WALL, LANDING - 96 - 32),
        solid("east_wall_lower", w - WALL, LANDING, WALL, g - LANDING),
        street_door("lobby_door", "out to Arm's Length Lane", 72, g, LANE, "lane_front_door"),
        start(LOBBY, 150, g),
        # The stair, one jump to each landing.
        ledge("stair_1", 972, 512, 132), ledge("stair_2", 1100, 448, 132), ledge("stair_3", 1228, 384, 132), ledge("stair_4", 1356, LANDING, 164),
        edge("lobby_to_offices", "up to the offices", w - WALL, LANDING, OFFICES, "offices_from_lobby"),
        staff("business_sybil_client", 330, g, who="client", brain="walks_to_town"),
        staff("business_sybil_reception", 700, g, facing="Left", who="reception", brain="walks_to_town"),
        staff("business_sybil_stair", 948, g, facing="Left", who="guard", brain="walks_to_town"),
        *[entity("DebugLabel", x, g - 1, 1, 1, name=f"associates_{name}", text="")
          for name, x in (("chairs", 330), ("desk", 700), ("files", 590), ("stair", 948), ("door", 210))],
        on("reception", 592, g),
    ]


def paternoster():
    """The cars, each on its own copy of one loop, evenly along it."""
    corners = ((UP_X, FOOT_Y), (UP_X, TOP_Y), (DOWN_X, TOP_Y), (DOWN_X, FOOT_Y))
    sides = list(zip(corners, corners[1:] + corners[:1]))
    lengths = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in sides]
    out = []
    for n in range(CARS):
        along = sum(lengths) * (n + 0.35) / CARS
        side = 0
        while along >= lengths[side]:
            along -= lengths[side]
            side += 1
        (ax, ay), (bx, by) = sides[side]
        x = round(ax + (bx - ax) * along / lengths[side])
        y = round(ay + (by - ay) * along / lengths[side])
        way = [(x, y)] + [sides[(side + k) % 4][1] for k in range(4)]
        path_id = f"associates_paternoster_path_{n}"
        out += [
            entity("KinematicPath", UP_X, TOP_Y, DOWN_X - UP_X, FOOT_Y - TOP_Y, name=f"the paternoster's loop {n}", id=path_id,
                   points=";".join(f"{px},{py}" for px, py in way), speed=CAR_SPEED, mode="Loop"),
            entity("MovingPlatform", x - CAR_W // 2, y - 8, CAR_W, 16, id=f"associates_paternoster_{n}", name=f"the paternoster, car {n}",
                   path_id=path_id, one_way=True, visual="business_paternoster_car"),
        ]
    return out


def offices():
    w, h = ROOMS_AT[OFFICES][1]
    f1, f2, f3, f4 = FLOORS
    walls = [art("associates_shaft", 616, 32 + 320 * n, name=f"shaft_{n}") for n in range(3)] + [art("associates_shaft", 616, f1 + 32 - 320, name="shaft_3")]
    for side, (x0, _x1) in (("west", WEST), ("east", EAST)):
        for k in range(2):
            walls.append(art("associates_top_bay", x0 + 300 * k, 32, name=f"bay_{side}_{k}_4"))
            walls += [art("associates_office_bay", x0 + 300 * k, top + 24, name=f"bay_{side}_{k}_{top}") for top in (f4, f3, f2)]
        walls += [art("associates_slab", x0, y, name=f"slab_{side}_{y}") for y in (f4, f3, f2)]
    return [
        *walls,
        *[art("associates_print", x, y, name=f"print_{x}_{y}") for x, y in ((300, 1010), (1204, 690), (278, 74))],
        # First floor: a practice audience. Second: places held in a queue, and
        # the files. Third: Sunday dinner. Fourth: the owner.
        art("associates_risers", 944, 960), on("spotlight", 440, f1), on("coat_rack", 100, f1), on("plant", 546, f1),
        art("associates_cabinets", 16, 640), on("counter_window", 1392, f2), on("plant", 540, f2),
        on("home_flat", 150, f3), on("dinner", 186, f3), on("plant", 546, f3), art("associates_set_flats", 960, 320),
        on("microphone", 130, f4), on("water_cooler", 960, f4), on("sofa", 1060, f4), on("plant", 1240, f4),
        # The floors: solid at the way in, with a pit for the cars to turn in;
        # the others are one-way.
        solid("floor_west", 0, f1, 616, h - f1),
        solid("pit", 616, f1 + 32, 304, h - f1 - 32),
        solid("floor_east", 920, f1, w - 920, h - f1),
        *[ledge(f"floor_{side}_{n}", x0, y, x1 - x0) for n, y in enumerate((f2, f3, f4), 2) for side, (x0, x1) in (("west", WEST), ("east", EAST))],
        solid("ceiling", 0, 0, w, 32),
        # The west wall: open for the lobby's stair, and behind the bookcase.
        solid("west_wall_top", 0, 32, WALL, f4 - 96 - 32),
        solid("west_wall", 0, f4, WALL, f1 - 96 - f4),
        solid("east_wall", w - WALL, 32, WALL, f1 - 32),
        edge("offices_from_lobby", "down to the lobby", 0, f1, LOBBY, "lobby_to_offices"),
        hidden_edge("offices_to_private", 0, f4, PRIVATE, "private_from_offices"),
        breakable_wall("business_associates_files", WALL, f4 - 112, 32, 112, look="business_associates_bookcase", hp=3, name="case files"),
        solid("bookcase_lintel", WALL, 32, 32, f4 - 112 - 32),
        start(OFFICES, 90, f1),
        street_door("offices_roof_door", "up to the roof", 1400, f4, LANE, "lane_roof_door"),
        *paternoster(),
        # The practice seats and the lamps over them.
        ledge("riser_1", 960, 1168, 160), ledge("riser_2", 1120, 1104, 160), ledge("riser_3", 1280, 1040, 224), ledge("riser_lamps", 1136, 976, 120),
        # The files.
        ledge("files_1", 360, 848, 120), ledge("files_2", 240, 784, 120), ledge("files_3", 120, 720, 120), ledge("files_4", WALL, 656, 104),
        # The back of the set.
        ledge("set_1", 972, 528, 136), ledge("set_2", 1104, 464, 112), ledge("set_3", 1224, 400, 112), ledge("set_4", 1344, 336, 144),
        staff("business_sybil_director", 330, f1, who="director"),
        *[staff("business_sybil_audience", x, y, facing="Left", who=who) for x, y, who in ((1040, 1168, "blue"), (1200, 1104, "rose"), (1340, 1040, "green"), (1450, 1040, "red"))],
        *[staff("business_sybil_queue", x, f2, who=who) for x, who in ((1040, "green"), (1130, "red"), (1220, "blue"), (1310, "rose"))],
        *[on("rope", x, f2, **FRONT) for x in (980, 1060, 1140, 1220, 1300)],
        staff("business_sybil_mother", 172, f3, who="mother"), staff("business_sybil_brother", 396, f3, facing="Left", who="brother"),
        staff("business_sybil_owner", 520, f4), on("desk", 316, f4),
        chest("petty cash", "currency:30", 40, 656),
    ]


#: The west side of the tank, in the private room.
TANK_X = 66


def private():
    w, h = ROOMS_AT[PRIVATE][1]
    g = PRIVATE_FLOOR
    return [
        art("associates_private_wall", 16, 32),
        # The one tank, sealed: walls and a lid that nobody goes through, and in
        # it a small step under the main Sybil. The cables go into her hair.
        on("tank_back", TANK_X - 34, g), art("associates_tank_feed", TANK_X + 50, g - 352, name="associates_tank_feed_116_168"), on("tank_wires", TANK_X + 50, g - 46),
        on("tank_bubbles", TANK_X + 50, g - 48), on("tank_front", TANK_X + 38, g),
        art("associates_tank_lamps", TANK_X + 54, g - 48, name="associates_tank_lamps_120_352"), on("tank_slot", TANK_X + 92, g - 211),
        on("readout", TANK_X + 216, g),
        solid("tank_west", TANK_X + 42, g - 224, 8, 224), solid("tank_east", TANK_X + 170, g - 224, 8, 224),
        solid("tank_lid", TANK_X + 50, g - 224, 120, 16), ledge("tank_step", TANK_X + 94, g - 64, 32),
        asleep(TANK_X + 110, g - 64),
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 96 - 32),
        hidden_edge("private_from_offices", w - WALL, g, OFFICES, "offices_to_private"),
        start(PRIVATE, 560, g),
        chest("a sealed envelope", "currency:80", 440, g),
    ]


#: Room -> (its entities but for the lane's, its title, its biome).
INSIDE = ((LOBBY, lobby, "SYBIL & ASSOCIATES", "business_office"), (OFFICES, offices, "SYBIL & ASSOCIATES: THE OFFICES", "business_office"),
          (PRIVATE, private, None, "business_office"))
