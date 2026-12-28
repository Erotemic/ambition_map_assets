"""The high country: the way on foot from Dry Dock's lookout to the Capital,
over the mesas that the railway goes under.

The rock has holes that go down to a cave, and the cave breathes out. In the
canyon each stack of rock has such a hole in its top, and its breath throws a
traveler to the next stack. Under the table the cave goes on: jets of the same
air blow along its floor to the canyon. At its far end is a room where the
air is still.

A chimney goes from the table, through the cave, down to the top of Red Mesa.
East of the table a flume carries water to the Capital. A traveler can walk on
it, or go by the dry bed of the stream under it.

The art is `targets/props/frontier_high_country.py`; the numbers are its.
"""

from district_kit import WALL, breakable_wall, edge, entity, ledge, prop, resident, sign, start

import field_site
import landforms

RID = "frontier_high_country"
WIDTH, HEIGHT = 10672, 1536
#: Its west side is the lookout's east side, and its east side is the terminus.
AT = (10800, -1536)
WEST, EAST = 960, 640
#: The canyon's floor, which is the cave's too, and the table's top.
LOW, TABLE = 1424, 512

#: The canyon and the stacks in it: `(x, top)`, each 144 wide.
CANYON = (688, 2144)
STACK = 144
STACKS = ((864, 1056), (1184, 960), (1504, 864), (1824, 960))
RIM = 1024
#: How fast the rock's breath throws a body up: 405 px high, and with the
#: stick held 300 px along.
BREATH = -1350.0
#: The middle of each hole: one near each edge of the canyon, one on each
#: stack, and one on the floor, for who fell.
VENTS = ((648, RIM), *((x + STACK // 2, top) for x, top in STACKS), (2184, 896), (1096, LOW))
VENT = 48

SKYLINE = (
    (0, WEST), (528, RIM), (CANYON[0], LOW),
    *(pair for x, top in STACKS for pair in ((x, top), (x + STACK, LOW))),
    (CANYON[1], 896), (2624, 832), (2704, 768), (2784, 704), (2864, 640), (2944, 576), (3024, TABLE),
    (3920, 448), (4480, TABLE), (5760, LOW),
    # The bed of the stream, up to the Capital.
    (6608, 1360), (6800, 1296), (7008, 1232), (7616, 1168), (7696, 1104), (7776, 1040), (7856, 976),
    (8304, 1008), (8704, 976), (9008, 912), (9104, 848), (9200, 784), (9296, 720), (9392, EAST),
)
TUNNEL = (CANYON[1], 1280, 3760, LOW)
CHAMBER = (3760, 1008, 4720, LOW)
CHIMNEY = (4176, 448, 4304, CHAMBER[1])
HOLE = (4176, LOW, 4304, HEIGHT)
#: The Void Cave: the tear goes up its wall from the outcrop.
STILL = (5040, 832, 5632, LOW)
CACHE = (544, 1296, CANYON[0], LOW)
#: Until Fia takes it, the void is here.
UNTOUCHED = "not world.flag_set west_fia_touched"
HOLLOWS = (
    TUNNEL, CHAMBER, CHIMNEY, HOLE, (CHAMBER[2], 1296, STILL[0], LOW), STILL, (STILL[2], 1280, 5760, LOW), CACHE,
    # The spring.
    (4432, LOW, 4624, 1456),
)
WALKS = (
    # Up each side of the canyon.
    *((696, y, 96) for y in range(1360, RIM, -64)),
    *((2040, y, 96) for y in range(1360, 896, -64)),
    # The chimney, from the cave's floor to the table.
    *((4176 if n % 2 else 4080, y, 96) for n, y in enumerate(range(1360, 1008, -64))),
    *((4176 if n % 2 else 4224, y, 80) for n, y in enumerate(range(976, 448, -64))),
    (4176, 1488, 80),
    # Two planks over the spring.
    (4432, LOW, 96), (4528, LOW, 96),
    # The flume men's scaffold, up the table's east cliff.
    *((5776 if n % 2 else 5872, y, 96) for n, y in enumerate(range(1360, TABLE, -64))),
)
#: Stones to cross the rain's pool on: a routine or a companion does not swim.
STONES = ((8384, 976, 8448, 1008), (8544, 976, 8608, 1008))
#: The jets of the tunnel: the west end of each.
JETS = (2560, 2960, 3360)

#: The flume: the west end and the deck of each span, 512 long. The last one
#: is over a part of the one before it, to end at level ground. One span is
#: gone, and a trolley runs in its place. One has boards that do not hold.
SPAN = 512
FLUME = ((5680, 512), (6192, 512), *((x, 560) for x in (7216, 7728, 8240, 8752, 8880)))
ROTTEN = 7728
GAP = (6704, 7216)
TROLLEY_Y = 536
#: The bents that hold it: `(middle, top, foot)`.
BENTS = ((6192, 512, LOW), (6704, 512, 1360), (7216, 560, 1232), (7728, 560, 1104), (8240, 560, 976), (8752, 560, 976), (9248, 560, 784))


def vents():
    made = []
    for n, (x, top) in enumerate(VENTS, 1):
        made += [prop(f"vent_{n}", "frontier_high_vent", x - 48, top - 248, 96, 256),
                 entity("ReboundPad", x - VENT // 2, top - 16, VENT, 16, name="a breathing hole", impulseX=0, impulseY=BREATH)]
    for n, x in enumerate(JETS, 1):
        made += [prop(f"jet_{n}", "frontier_high_jet", x - 176, LOW - 72, 240, 80),
                 entity("ReboundPad", x, LOW - 16, 48, 16, name="a breath along the floor", impulseX=-620, impulseY=-260)]
    return made


def rock_backs():
    """The far walls of the canyon and of the cave."""
    x0, x1 = CANYON
    # The two pieces meet behind the second stack.
    middle = STACKS[1][0] + STACK // 2
    return [
        prop("canyon_back_west", "frontier_high_canyon_1", x0, 992, middle - x0, LOW - 992),
        prop("canyon_back_east", "frontier_high_canyon_2", middle, 992, x1 - middle, LOW - 992),
        prop("canyon_frame_west", "frontier_high_frame_400", x0, RIM, 112, LOW - RIM),
        prop("canyon_frame_east", "frontier_high_frame_528", x1 - 112, 896, 112, LOW - 896),
        prop("cache_back", "frontier_high_cache", CACHE[0], CACHE[1], 144, 128),
        prop("tunnel_back", "frontier_high_tunnel", TUNNEL[0], TUNNEL[1], TUNNEL[2] - TUNNEL[0], 144),
        prop("chamber_back", "frontier_high_chamber", CHAMBER[0], CHAMBER[1], CHAMBER[2] - CHAMBER[0], LOW - CHAMBER[1]),
        prop("chimney_back", "frontier_high_chimney", CHIMNEY[0], CHIMNEY[1], 128, CHIMNEY[3] - CHIMNEY[1]),
        prop("hole_back", "frontier_high_hole", HOLE[0], LOW, 128, HEIGHT - LOW),
        prop("chamber_frame", "frontier_timber_frame_192", 4080, LOW - 496, 192, 496),
        prop("link_back", "frontier_high_link", CHAMBER[2], 1296, STILL[0] - CHAMBER[2], 128),
        prop("still_back", "frontier_high_still", STILL[0], STILL[1], STILL[2] - STILL[0], LOW - STILL[1]),
        prop("way_out_back", "frontier_high_way_out", STILL[2], 1280, 128, 144),
        *(prop(f"cliff_frame_{y}", "frontier_timber_frame_192", 5776, y, 192, 496) for y in (TABLE, LOW - 496)),
    ]


def flume():
    x, y = GAP[0] + 80, TROLLEY_Y
    return [
        *(prop(f"bent_{at}", f"frontier_flume_bent_{foot - top}", at - 48, top, 96, foot - top) for at, top, foot in BENTS),
        prop("flume_cable", "frontier_flume_cable", GAP[0] - 16, TROLLEY_Y - 152, SPAN + 32, 48),
        *(prop(f"flume_{at}", "frontier_flume_span", at, top - 20, SPAN, 72) for at, top in FLUME),
        *(ledge(f"flume_{at}", at, top, SPAN) for at, top in FLUME if at != ROTTEN),
        ledge("flume_sound_west", ROTTEN, 560, 112), ledge("flume_sound_east", ROTTEN + 400, 560, 112),
        *(entity("BreakablePlatform", ROTTEN + 112 + 96 * n, 560, 96, 16, id=f"flume_boards_{n + 1}", name="soft boards",
                 look="frontier_flume_boards", collision="OneWayUp", trigger="OnStand", max_hp=1.0,
                 respawn="AfterSeconds", respawn_seconds=5.0) for n in range(3)),
        entity("KinematicPath", x, y, 16, 16, name="flume trolley path", id="flume_trolley_path",
               points=f"{x},{y + 8};{GAP[1] - 80},{y + 8}", speed=96, mode="PingPong"),
        entity("MovingPlatform", x - 64, y, 128, 16, id="flume_trolley", name="the flume men's trolley",
               path_id="flume_trolley_path", one_way=True, visual="frontier_flume_trolley"),
        prop("flume_tank", "frontier_flume_tank", 5440, TABLE - 224, 208, 224),
        prop("flume_end_tank", "frontier_flume_tank", 9396, EAST - 224, 208, 224),
    ]


def place():
    return [
        prop("table_arch", "frontier_high_arch", 3264, TABLE - 384, 640, 384),
        # Behind the outcrop, the tear; in front of it, and on each way in, a few loose quads.
        prop("void_tear", "void.tear", STILL[0], STILL[1], STILL[2] - STILL[0], LOW - STILL[1], present_when=UNTOUCHED),
        prop("still_outcrop", "frontier_high_outcrop", 5264, LOW - 168, 176, 168, present_when=UNTOUCHED),
        prop("void_motes_west", "void.motes", 4736, 1300, 288, 116, present_when=UNTOUCHED),
        prop("void_motes_east", "void.motes", STILL[2] - 32, 1284, 150, 132, present_when=UNTOUCHED),
        prop("void_motes_front", "void.motes", 5180, 1180, 340, 236, present_when=UNTOUCHED),
        prop("empty_outcrop", "frontier_high_outcrop_empty", 5264, LOW - 168, 176, 168, present_when="world.flag_set west_fia_touched"),
        entity("WaterVolume", 4432, 1432, 192, 24, id="high_spring", name="the spring"),
        entity("WaterVolume", 8304, 984, 400, 24, id="high_tinaja", name="a pool that the rain left"),
        entity("LightSource", 4224, 1248, 32, 32, name="daylight down the chimney", radius=280, color="#ffe2b0", intensity=0.55),
        entity("LightSource", 5700, 1340, 32, 32, name="daylight at the way out", radius=200, color="#ffd9a0", intensity=0.5),
        breakable_wall("high_cache_wall", CANYON[0] - 48, CACHE[1], 48, LOW - CACHE[1], look="mine_seam_wall", hp=3, name="a cracked bed"),
        landforms.chest("the wind catcher's savings", "currency:120", CACHE[0] + 8, LOW),
        landforms.chest("the surveyors' lunch", "currency:90", 3990, 448),
        landforms.find("a coin on the high stack", "currency:25", STACKS[2][0] + 20, STACKS[2][1]),
        landforms.find("a coin over the second jet", "currency:10", JETS[1] + 24, 1330),
        landforms.find("a flask at the spring", "health:2", 4680, LOW),
        landforms.find("a coin on the soft boards", "currency:25", ROTTEN + 256, 560),
        landforms.find("a coin in the pool", "currency:10", 8496, 1008),
        landforms.enemy("canyon_vulture", "vulture", 1660, 700, 60, 66),
        landforms.enemy("canyon_cat", "cactus_cat", 1660, LOW, 44, 52),
        landforms.enemy("cave_wind", "air_elemental", 3900, LOW, 56, 84),
        landforms.enemy("bed_scorpion", "scorpion_man", 6400, LOW, 56, 76),
        landforms.enemy("bed_bandit", "desert_bandit", 8100, 976, 44, 68),
        entity("NpcSpawn", 7200, 1232 - 100, 128, 100, character_id="strandbeest", brain_override="townsfolk_roam"),
        # In the dry bed, between the road and the railway, where no one looks.
        resident("sasquatch", "frontier_sasquatch", 6900, 1296, w=66, h=116),
        entity("CameraZone", STILL[0] - 16, STILL[1], STILL[2] - STILL[0] + 32, LOW - STILL[1], id="void_cave_view", name="the tear, to its top",
               mode="Default", priority=1, easing_hz=1.2, zoom=1.9, target_offset_y=-150.0),
        sign("high_sign_canyon", 330, WEST - 190, "HIGH ROAD TO THE CAPITAL. HOLD YOUR HAT.", 400),
        sign("high_sign_table", 4240, 448 - 190, "CHIMNEY. RED MESA IS AT THE BOTTOM OF IT.", 400),
        sign("high_sign_flume", 5560, TABLE - 280, "CITY WATER. WALK ON THE BOARDS, NOT IN IT.", 420),
        sign("high_sign_bed", 10000, EAST - 200, "WEST: THE FLUME, THE TABLE, THE LEADEN SADDLE", 440),
    ]


def entities(lookout, terminus):
    """`lookout` and `terminus` are `(room, zone)` of the far side of each edge."""
    return [
        *rock_backs(), *flume(), *landforms.rock("high", WIDTH, HEIGHT, SKYLINE, HOLLOWS, STONES),
        *landforms.walks(WALKS, "frontier_cinder_walk"),
        # The lids of the chimney: down through each, and up.
        ledge("chimney_lid", CHIMNEY[0], CHIMNEY[1], 128), ledge("hole_lid", HOLE[0], HOLE[1], 128),
        *vents(), *place(), *field_site.camp(LOW),
        start(RID, 120, WEST),
        edge("high_country_west", "to the Leaden Saddle", 0, WEST, *lookout),
        edge("high_country_east", "to the Capital", WIDTH - WALL, EAST, *terminus),
        entity("LoadingZone", HOLE[0], HEIGHT - 16, 128, 16, id="high_country_chimney", name="down to Red Mesa",
               activation="EdgeExit", target_room="frontier_belt", target_zone="red_mesa_chimney", bidirectional=True),
    ]
