"""The East Dunes: a dune that has buried a grand hotel to its eaves.

The road goes up the long side of the dune to the hotel's roof. The bell
cupola is now the front door. Inside, a traveler goes down through the attic
and the guests' floor to the lobby, and out by the street door on the side
that the wind keeps clear. The lift still runs. The fire escape goes down the
same wall outside, and the water tank on the roof is the way up to the rails.
The cellar joins the lobby to a coal chute in the street.

East of the hotel is a lower dune. A sand yacht goes over it, and from its
deck a traveler can reach the backbone of what swam here.

The art is `targets/props/frontier_dunes.py`; the numbers are its.
"""

from district_kit import breakable_wall, entity, ledge, prop, sign

import landforms
import rail_line

RID = rail_line.EAST_DUNES
WIDTH = 4096
#: The foot of the view.
HEIGHT = 1664
BIOME = "frontier_dunes"
ROAD = 1408
CREST = 896

#: The hotel's inside, the tops of its floors, and how thick they are.
WEST, EAST = 1728, 2640
ATTIC, UPPER = 1040, 1216
ROOF_DEEP, SLAB, WALL = 32, 16, 32
#: The holes in the floors, 80 wide, and the shaft of the lift.
ROOF_HOLE, ATTIC_HOLE, UPPER_HOLE = 1888, 2256, 1824
HOLE = 80
SHAFT = (2496, 2608)
#: The balcony's door and the street's, in the east wall: the top of each.
BALCONY_DOOR, STREET_DOOR = 1120, 1312

#: The cellar, its shaft to the lobby, the coal chute, and the boards that
#: close its west end.
CELLAR = (1664, 1440, 2896, 1568)
LOBBY_WELL, CHUTE = 2160, 2816
BOARDS = 1776

SKYLINE = ((0, ROAD), (1632, CREST), (EAST, ROAD))
HOLLOWS = (
    (WEST, CREST, EAST, ROAD), CELLAR,
    (LOBBY_WELL, ROAD, LOBBY_WELL + HOLE, CELLAR[1]), (CHUTE, ROAD, CHUTE + HOLE, CELLAR[1]),
)
WALKS = tuple((x, y, 80) for x, tops in (
    (ROOF_HOLE, (CREST, 944, 992)),
    (ATTIC_HOLE, (ATTIC, 1104, 1160)),
    (UPPER_HOLE, (UPPER, 1280, 1344)),
    (LOBBY_WELL, (ROAD, 1456, 1512)),
    (CHUTE, (ROAD, 1456, 1512)),
) for y in tops)

#: The ground under each dune's line, from west to east.
WEST_DUNE = ((224, ROAD), (416, 1360), (1344, 976), (1536, 912), (1632, CREST))
EAST_DUNE = ((2944, ROAD), (3104, 1360), (3296, 1280), (3392, 1264), (3488, 1280), (3680, 1360), (3840, ROAD))

#: The fire escape: its landings are 80 wide, on two sides of its frame.
ESCAPE = 2640
LANDINGS = tuple((ESCAPE + (8 if n % 2 == 0 else 104), 1344 - 64 * n) for n in range(8))

#: The tank on the roof: its crate, its lid, and the rails over them.
TANK = 2432
CRATE_TOP, LID = 832, 768

#: The yacht's deck and its height over the sand.
DECK, RIDE = 160, 72
#: The backbone of the sea beast: its picture's place, and the part of it that
#: is flat. It is out of reach from the sand.
BONES = (3192, 1096)
SPINE = (BONES[0] + 96, 208, BONES[1] + 24)

#: From a dune's line to the feet of a body that starts over it.
CLEAR = 12


def dune(name, line):
    (x0, y0), (x1, y1) = line[0], line[-1]
    points = ((x0 - 32, y0), *line, (x1 + 32, y1))
    return entity("SurfaceChain", x0, min(y0, y1) - 16, 16, 16, name=name, fill=True,
                  points="; ".join(f"{x},{y}" for x, y in points))


def height(line, x):
    """The top of a dune at `x`. A body that starts on it starts `CLEAR` over it."""
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        if x0 <= x <= x1:
            return round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    raise SystemExit(f"{x} is not on the dune")


def hotel():
    def slab(name, x0, x1, y, deep=SLAB):
        return rail_line.hidden(f"hotel_{name}", x0, y, x1 - x0, deep, one_way=False)

    lift = (SHAFT[0] + SHAFT[1]) // 2
    return [
        prop("hotel", "frontier_dunes_hotel", WEST, CREST, EAST - WEST, ROAD - CREST),
        slab("roof_west", WEST, ROOF_HOLE, CREST, ROOF_DEEP),
        slab("roof_east", ROOF_HOLE + HOLE, EAST, CREST, ROOF_DEEP),
        slab("attic_west", WEST, ATTIC_HOLE, ATTIC),
        slab("attic_east", ATTIC_HOLE + HOLE, SHAFT[0], ATTIC),
        slab("upper_west", WEST, UPPER_HOLE, UPPER),
        slab("upper_east", UPPER_HOLE + HOLE, SHAFT[0], UPPER),
        slab("wall_high", EAST - WALL, EAST, CREST + ROOF_DEEP, BALCONY_DOOR - CREST - ROOF_DEEP),
        slab("wall_low", EAST - WALL, EAST, UPPER, STREET_DOOR - UPPER),
        # The lift stops at each floor, and a hop takes a guest over its sill.
        entity("KinematicPath", lift, ATTIC, 16, 16, name="hotel_lift path", id="hotel_lift_path", speed=90, mode="Shuttle",
               points=";".join(f"{lift},{y},{wait}" for y, wait in ((ATTIC + 8, 3), (UPPER + 8, 2), (ROAD - 4, 3)))),
        entity("MovingPlatform", lift - 48, ATTIC, 96, 16, id="hotel_lift", name="the hotel's lift", path_id="hotel_lift_path",
               one_way=True, visual="frontier_dunes_lift"),
        prop("hotel_cupola", "frontier_dunes_cupola", ROOF_HOLE - 24, CREST - 112, 128, 112),
        prop("hotel_letters", "frontier_dunes_letters", 1984, CREST - 84, 448, 84),
        prop("hotel_tank", "frontier_dunes_tank", TANK, CREST - 128, 178, 128),
        ledge("hotel_tank_crate", TANK, CRATE_TOP, 64),
        ledge("hotel_tank_lid", TANK + 64, LID, 108),
        prop("hotel_fire_escape", "frontier_dunes_fire_escape", ESCAPE, CREST, 192, 512),
        *(ledge(f"hotel_landing_{n + 1}", x, y, 80) for n, (x, y) in enumerate(LANDINGS)),
    ]


def cellar():
    x0, _, _, floor = CELLAR
    return [
        *(prop(f"cellar_back_{n}", f"frontier_dunes_cellar_{tag}", x0 + 416 * n, ROAD, 416, 160) for n, tag in enumerate(("racks", "casks", "racks"))),
        breakable_wall("cellar_boards", BOARDS, CELLAR[1], 48, floor - CELLAR[1], look="frontier_dunes_boards", hp=2, name="boards with sand behind them"),
        landforms.chest("the hotel's safe deposits", "currency:90", x0 + 16, floor),
    ]


def far_dune():
    sail = [(x, height(EAST_DUNE, x) - RIDE + 8) for x, _ in EAST_DUNE]
    deck = sail[0][0] - DECK // 2
    return [
        prop("sea_beast", "frontier_dunes_bones", *BONES, 424, 208),
        ledge("sea_beast_spine", *SPINE[::2], SPINE[1]),
        entity("KinematicPath", sail[0][0], sail[0][1], 16, 16, name="sand_yacht path", id="sand_yacht_path", speed=130, mode="PingPong",
               points=";".join(f"{x},{y}" for x, y in sail)),
        entity("MovingPlatform", deck, sail[0][1] - 8, DECK, 16, id="sand_yacht", name="the sand yacht", path_id="sand_yacht_path",
               one_way=True, visual="frontier_dunes_yacht"),
        landforms.chest("what the sea beast ate", "currency:80", SPINE[0] + 66, SPINE[2]),
        # Where Papa Bear came down (`cutscenes/west.ron`).
        prop("bear_hole", "frontier_dunes_bear_hole", 3850, ROAD - 144, 208, 144, present_when="world.flag_set west_bear_over_the_horizon"),
    ]


def life():
    verse = ((470, "THE ROAD WAS LONG"), (730, "THE SUN WAS HOT"), (990, "WE HAD A POOL"), (1250, "BUT NOW WE'VE NOT"))
    # The outer edges of the posts are 83 pixels from the center.
    # Put both feet at least 6 pixels into the sand.
    boards = [(x, max(height(WEST_DUNE, x + dx) for dx in (-83, 83)) + 6, text) for x, text in verse]
    boards.append((1700, CREST + 24, "CHECK IN AT THE ROOF"))
    floor = CELLAR[3]
    return [
        *(part for n, (x, foot, text) in enumerate(boards) for part in (
            prop(f"dune_board_{n + 1}", "frontier_dunes_verse", x - 116, foot - 200, 232, 200),
            sign(f"dune_verse_{n + 1}", x, foot - 182, text, 220))),
        sign("dune_lift", 2100, UPPER - 144, "LIFT TO ALL FLOORS THAT ARE LEFT", 280),
        sign("dune_checkout", 2184, 1244, "CHECK OUT BEFORE THE SAND DOES", 280),
        sign("dune_yacht", 2990, ROAD - 250, "YACHT CLUB. MEMBERS BRING SAND.", 300),
        entity("NpcSpawn", 230, ROAD - 100, 128, 100, character_id="camel", brain_override="townsfolk_roam"),
        landforms.enemy("dune_bandit", "desert_bandit", 860, height(WEST_DUNE, 860) - CLEAR, 40, 58),
        landforms.enemy("dune_cat", "cactus_cat", 1300, height(WEST_DUNE, 1300) - CLEAR, 44, 52),
        landforms.enemy("attic_scarab", "scarab_beetle", 2130, ATTIC, 44, 28),
        landforms.enemy("corridor_gambler", "snake_eyes", 2100, UPPER, 60, 38),
        landforms.enemy("lobby_looter", "desert_bandit", 2360, ROAD, 40, 58),
        landforms.enemy("cellar_scarab_west", "scarab_beetle", 2060, floor, 44, 28),
        landforms.enemy("cellar_scarab_east", "scarab_beetle", 2560, floor, 44, 28),
        landforms.enemy("dune_scorpion", "scorpion_man", 3440, height(EAST_DUNE, 3440) - CLEAR, 60, 72),
        landforms.find("a coin in the attic", "currency:10", 1780, ATTIC),
        landforms.find("a tip in the corridor", "currency:10", 2420, UPPER),
        landforms.find("a flask behind the desk", "health:2", 2140, ROAD),
        landforms.find("a coin by the casks", "currency:10", 2700, floor),
    ]


def segment(seams):
    """The stretch's entities. `seams` are the edges of the stage that it is at."""
    return [
        *(prop(f"rail_span_{x}", "frontier_belt_rail_span", x, 708, 512, 700) for x in range(0, WIDTH, 512)),
        *hotel(), *cellar(), *landforms.rock("dunes", WIDTH, rail_line.FOOT, SKYLINE, HOLLOWS),
        dune("the hotel dune", WEST_DUNE), dune("the far dune", EAST_DUNE),
        *landforms.walks(WALKS, "frontier_cinder_walk"), *far_dune(), *seams, *rail_line.railway(RID), *life(),
    ]
