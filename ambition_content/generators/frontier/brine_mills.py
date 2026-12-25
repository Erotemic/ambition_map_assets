"""The brine mills: the way on foot from Copper Ward to Halfway Siding, over
the lagoon that feeds the salt pans on the plain below.

There are two ways east. The high one is the great wheel, whose tubs go up to
the first mill's gallery, and then a pan of the ropeway to the second mill.
The low one is over the casks that float on the lagoon. The second mill has a
stair down its front, so each way goes back. The third mill lost its cap; its
one pair of arms rocks in the wind, and a traveler can ride it.

The mills keep their salt in a cellar in the cliff, behind a cracked wall.

The art is `targets/props/frontier_windmill_props.py`; the numbers are its.
"""

import math

from district_kit import WALL, breakable_prop, breakable_wall, edge, entity, ledge, prop, sign, start

import landforms

RID = "frontier_brine_mills"
WIDTH, HEIGHT = 8288, 1536
#: Its west side is Copper Ward's east side, and its east side the station's west.
AT = (37856, -1536)
BIOME = "frontier_salt"
ROAD = 640
#: The shore and the islands, the plateau in the east, and the lagoon's top and bed.
SHORE, PLATEAU, BRINE, BED = 1216, 768, 1232, 1344
LAGOONS = ((2496, 3616), (4160, 4960))
CLIFF = 5840
#: Two pans on the plateau, with blocks of salt to cross them.
PAN = (6800, 7184)
PAN_BLOCKS = (6896, 7056)

SKYLINE = (
    (0, ROAD), (512, 704), (608, 768), (704, 832), (800, 896), (1040, 960), (1120, 1024), (1200, 1088), (1280, 1152), (1360, SHORE),
    *(step for x0, x1 in LAGOONS for step in ((x0, BED), (x1, SHORE))),
    (CLIFF, PLATEAU), (PAN[0], 832), (PAN[1], PLATEAU), (7424, 704), (7520, ROAD),
)
CELLAR = (5888, 1040, 6656, SHORE)
CELLAR_DOOR = (CLIFF, 1120, CELLAR[0], SHORE)
SHAFT = (6576, PLATEAU, 6656, CELLAR[1])
HOLLOWS = (CELLAR, CELLAR_DOOR, SHAFT)

#: The west side of each mill's picture, its height, and its gallery. The hub
#: of the sails is 224 in and 108 down; the gallery is 208 down.
MILL_1, MILL_2, RUIN = 2000, 3664, 5104
GALLERY_1, GALLERY_2 = SHORE - 880 + 208, SHORE - 752 + 208

#: The great wheel: its hub, how far out its pins are, and the time of a turn.
#: A tub's floor is 42 under its pin.
WHEEL = (1744, 836)
WHEEL_R, TUBS, TURN_S, TUB_DROP = 300, 8, 18, 42
#: The landing from the wheel to the gallery.
LANDING = MILL_1 - 160

#: The rope: its west end, its length, and the top of its picture. A pan's lid
#: is 84 under the rope.
ROPE_X, ROPE_W, ROPE_Y = MILL_1 + 416, 1280, GALLERY_1 - 98
PAN_DROP = 84
#: The second rope is so far under the first: where two pans meet at one height,
#: the one that comes takes the rider of the one that goes.
SECOND_ROPE = 32

CASKS = (*range(2636, 3600, 176), 4264, 4880)
RAFT = (4424, 4720)
#: The frame against the cliff.
FRAME = (5592, SHORE - 496)

WALKS = (
    (LANDING, GALLERY_1, 192),
    # Down the front of the second mill.
    *((MILL_2 + (232 if n % 2 else 136), y, 96) for n, y in enumerate(range(1152, GALLERY_2, -64))),
    # Up to the arms of the third.
    *((5072 if n % 2 else 4992, y, 96) for n, y in enumerate(range(1152, 832, -64))),
    # Up the cliff.
    *((FRAME[0] + (96 if n % 2 else 0), y, 96) for n, y in enumerate(range(1152, FRAME[1], -64))),
    # Up out of the cellar.
    *((SHAFT[0], y, 80) for y in range(1152, PLATEAU, -64)),
)

#: The boards of the way: `(name, x, floor, width of the board, words)`.
SIGNS = (
    ("mills_sign_west", 260, ROAD, 304, "BRINE MILLS. HALFWAY SIDING, HALFWAY"),
    ("mills_sign_giants", 1530, SHORE, 304, "THESE ARE NOT GIANTS. PLEASE STOP."),
    ("mills_sign_wheel", 940, 896, 304, "SALT RIDES FREE. SO DO YOU."),
    ("mills_sign_ruin", 5500, SHORE, 144, "THIS ONE LOST"),
    ("mills_sign_east", 7760, ROAD, 304, "COPPER WARD. UP IS QUICKER THAN WET"),
)


def path(name, points, speed, mode, **fields):
    x, y = points[0]
    return entity("KinematicPath", round(x), round(y), 16, 16, name=f"{name} path", id=f"{name}_path", speed=speed, mode=mode,
                  points=";".join(f"{px:g},{py:g}" for px, py in points), **fields)


def rider(name, says, points, speed, mode, width, visual, **fields):
    """A platform on a path. The points are those of the middle of its top."""
    middle = [(round(x, 1), round(y + 8, 1)) for x, y in points]
    x, y = middle[0]
    return [path(name, middle, speed, mode, **fields),
            entity("MovingPlatform", round(x) - width // 2, round(y) - 8, width, 16, id=name, name=says, path_id=f"{name}_path",
                   one_way=True, visual=visual)]


def turner(name, says, x, y, width, visual, **turn):
    """A plank that turns on `(x, y)`."""
    return entity("MovingPlatform", x - width // 2, y - 2, width, 4, id=name, name=says, speed=0.0, line=True, visual=visual, **turn)


def wheel():
    x, y = WHEEL
    corners = 32
    ring = [(x + WHEEL_R * math.cos(math.tau * n / corners), y + WHEEL_R * math.sin(math.tau * n / corners) + TUB_DROP) for n in range(corners)]
    # The tubs and the picture of the wheel must keep the same time.
    speed = round(corners * 2 * WHEEL_R * math.sin(math.pi / corners) / TURN_S, 4)
    made = [prop("wheel_stand", "frontier_mill_wheel_stand", x - 176, y - 24, 352, SHORE - y + 24),
            turner("great_wheel", "the great wheel", x, y, 48, "frontier_mill_wheel", spin=360 / TURN_S)]
    for n in range(TUBS):
        at = n * corners // TUBS
        made += rider(f"wheel_tub_{n + 1}", "a tub of the great wheel", [*ring[at:], *ring[:at]], speed, "Loop", 96, "frontier_mill_tub")
    return made


def rope_at(x):
    """The height of the rope: the curve that its picture has."""
    t = (x - ROPE_X) / ROPE_W
    return ROPE_Y + 6 * (1 - t) ** 2 + 236 * t * (1 - t) + 134 * t ** 2


def ropeway():
    ends = (ROPE_X + 80, ROPE_X + ROPE_W - 80)
    way = [(x, rope_at(x) + PAN_DROP) for x in range(ends[0], ends[1] + 1, 80)]
    return [
        *(prop(f"ropeway_rope_{n}", "frontier_mill_rope", ROPE_X, ROPE_Y + down, ROPE_W, 140) for n, down in enumerate((0, SECOND_ROPE), 1)),
        prop("ropeway_post_west", "frontier_mill_post", ROPE_X - 24, GALLERY_1 - 92, 48, 92),
        prop("ropeway_post_east", "frontier_mill_post", ROPE_X + ROPE_W - 24, GALLERY_2 - 92, 48, 92),
        *rider("ropeway_pan_1", "a pan of the ropeway", way, 150, "PingPong", 128, "frontier_mill_pan"),
        *rider("ropeway_pan_2", "a pan of the ropeway", [(x, y + SECOND_ROPE) for x, y in way[::-1]], 150, "PingPong", 128, "frontier_mill_pan"),
    ]


def mills():
    return [
        prop("mill_1", "frontier_mill_880", MILL_1, SHORE - 880, 448, 880),
        prop("mill_2", "frontier_mill_752", MILL_2, SHORE - 752, 448, 752),
        prop("mill_3", "frontier_mill_ruin", RUIN, SHORE - 560, 448, 560),
        ledge("mill_1_gallery", MILL_1 + 32, GALLERY_1, 384),
        ledge("mill_2_gallery", MILL_2 + 32, GALLERY_2, 384),
        turner("mill_1_sails", "the sails of the first mill", MILL_1 + 224, SHORE - 772, 40, "frontier_mill_sails", spin=24.0),
        turner("mill_2_sails", "the sails of the second mill", MILL_2 + 224, SHORE - 644, 40, "frontier_mill_sails", spin=31.0),
        turner("mill_3_arms", "the arms of the third mill", RUIN + 224, SHORE - 452, 448, "frontier_mill_bare_sail", swing=22.0, swing_period=7.0),
    ]


def lagoon():
    made = [entity("WaterVolume", x0, BRINE, x1 - x0, BED - BRINE, id=f"mill_lagoon_{n}", name="the brine lagoon") for n, (x0, x1) in enumerate(LAGOONS, 1)]
    for n, x in enumerate(CASKS, 1):
        # They do not go up and down in step.
        made += rider(f"mill_cask_{n}", "a cask adrift", [(x, BRINE - 6), (x, BRINE - 18)], 7, "PingPong", 72, "frontier_mill_cask",
                      start_offset_seconds=n * 0.7)
    made = [*(prop(f"mill_lagoon_{n}_back", f"frontier_mill_lagoon_{x1 - x0}", x0, SHORE, x1 - x0, BED - SHORE) for n, (x0, x1) in enumerate(LAGOONS, 1)), *made]
    return [*made, *rider("mill_raft", "a salt raft", [(RAFT[0], BRINE - 14), (RAFT[1], BRINE - 14)], 70, "PingPong", 160, "frontier_mill_raft")]


def cellar():
    x0, y0, x1, floor = CELLAR
    sack = lambda n, x: breakable_prop(f"cellar_sack_{n}", "frontier_mill_sack", x, floor, 48, 48, max_hp=1.0, respawn="OnRoomReload")
    return [
        prop("cellar_back", "frontier_mill_cellar", x0, y0, x1 - x0, floor - y0),
        prop("cellar_shaft_back", "frontier_mill_shaft", SHAFT[0], SHAFT[1], 80, SHAFT[3] - SHAFT[1]),
        breakable_wall("mill_cellar_wall", CLIFF, CELLAR_DOOR[1], 48, floor - CELLAR_DOOR[1], look="mine_seam_wall", hp=3, name="a cracked wall"),
        ledge("cellar_lid", SHAFT[0], PLATEAU, 80),
        sack(1, 5990), sack(2, 6046), sack(3, 6420),
        landforms.chest("the millers' savings", "currency:120", 6180, floor),
        landforms.enemy("cellar_salt", "salt_elemental", 6350, floor, 44, 64),
        entity("LightSource", 6136, 1080, 32, 32, name="a lamp in the cellar", radius=240, color="#ffd9a0", intensity=0.6),
    ]


def plateau():
    x0, x1 = PAN
    return [
        prop("plateau_pan_back", "frontier_salt_pan_1", x0, PLATEAU, x1 - x0, 64),
        entity("WaterVolume", x0, PLATEAU + 16, x1 - x0, 48, id="plateau_pan", name="a brine pan"),
        *(part for n, x in enumerate(PAN_BLOCKS, 1) for part in (
            entity("Solid", x, PLATEAU, 64, 64, name=f"plateau_block_{n}"),
            prop(f"plateau_block_{n}_face", "frontier_salt_block_1", x - 8, PLATEAU - 8, 80, 72))),
        *(prop(f"plateau_pump_{x}", "frontier_salt_wind_pump", x, PLATEAU - 416, 192, 416) for x in (6060, 7200)),
        prop("cliff_frame", "frontier_timber_frame_192", *FRAME, 192, 496),
        ledge("cliff_frame_top", *FRAME, 192),
        *(entity("NpcSpawn", x, PLATEAU - 100, 128, 100, character_id="strandbeest", brain_override="townsfolk_roam") for x in (6250, 7270)),
        landforms.enemy("plateau_sodium", "sodium_elemental", 6500, PLATEAU, 40, 60),
        landforms.enemy("plateau_vulture", "vulture", 6980, 540, 60, 66),
    ]


def life():
    loose = lambda name, kind, x, floor, w, h, hp=1.0: breakable_prop(name, f"frontier_mill_{kind}", x, floor, w, h, max_hp=hp, respawn="OnRoomReload")
    return [
        *(loose(f"shore_sack_{n}", "sack", x, floor, 48, 48) for n, (x, floor) in enumerate(((880, 896), (934, 896), (2440, SHORE), (4100, SHORE)), 1)),
        loose("shore_keg", "keg", 985, 896, 96, 64, 2.0),
        # A millstone is a stone. Nobody breaks it.
        prop("spare_stone_1", "frontier_mill_stone", 3990, SHORE - 66, 68, 68), prop("spare_stone_2", "frontier_mill_stone", 5620, SHORE - 66, 68, 68),
        landforms.enemy("shore_salt", "salt_elemental", 2330, SHORE, 44, 64),
        landforms.find("a coin on the high tip", "currency:25", RUIN + 34, 600),
        landforms.find("a coin over the first gallery", "currency:10", MILL_1 + 96, GALLERY_1),
        landforms.find("a coin on the fourth cask", "currency:10", CASKS[3], BRINE - 40),
        landforms.find("a flask at the ruin", "health:2", 5480, SHORE),
        *(part for name, x, floor, wide, text in SIGNS for part in (
            prop(f"{name}_board", f"frontier_salt_board_{wide}", x - wide // 2, floor - 176, wide, 176),
            sign(name, x, floor - 168, text, wide))),
    ]


def entities(ward, station):
    """`ward` and `station` are `(room, zone)` of the far side of each edge."""
    return [
        *mills(), *wheel(), *ropeway(), *cellar(), *plateau(),
        *landforms.rock("mills", WIDTH, HEIGHT, SKYLINE, HOLLOWS),
        *landforms.walks(WALKS, "frontier_cinder_walk"), *lagoon(), *life(),
        start(RID, 120, ROAD),
        edge("brine_mills_west", "to Copper Ward", 0, ROAD, *ward),
        edge("brine_mills_east", "to Halfway Siding", WIDTH - WALL, ROAD, *station),
    ]
