"""The Capital Freight Line: the parcel works in the arches of the viaduct, and
the Dead Letter Office under it.

The road goes in at one door of the sorting hall and out at the other. In the
hall is a bank of bins, so the way is up the parcels and from the top of one
cabinet to the next. Trays on an overhead rail go across too. A traveler who
falls into a bin goes where the letters go: down a shaft, onto the heap of all
that nobody could deliver.

There are two ways out of the office. The west shaft has walks up to the hall.
The pneumatic tube takes a letter, or a traveler, up to the rails. Outside, a
stair goes up the west end of the hall to its roof, and the letters of the sign
go on up to the rails.

The art is `targets/props/frontier_post_works.py`; the numbers are its.
"""

from district_kit import breakable_prop, entity, ledge, prop, sign

import landforms
import mary_ride
import rail_line

RID = rail_line.FREIGHT
WIDTH = 4096
#: The foot of the view.
HEIGHT = 1984
BIOME = "frontier"
ROAD = 1408

#: The hall, from its west wall to its east wall, and its roof.
HALL = (640, 944, 2560, ROAD)
WALL, DOOR = 32, 96
#: The tops of the cabinets, and the bank of bins: where it begins, how wide a
#: bin is, and how wide the cabinet after it is.
SILL = 1152
BANK, BANK_END = 1488, 2224
BINS = tuple(BANK + 96 + 160 * n for n in range(4))
BIN = 96
WORDS = ("LATE", "LOST", "LOVE", "BILLS")
#: The stacks of parcels at each end of the bank: `(x, how many)`.
STACKS = ((1232, 1), (1296, 2), (1360, 3), (1424, 4), (2224, 3), (2288, 2), (2352, 1))
#: The trays: the height of their tops, their number, the lane of their
#: middles, and their speed. The two mouths are over the ends of the lane.
TRAY, TRAYS, LANE, TRAY_SPEED = 1080, 5, (1168, 2416), 90
MOUTHS = (LANE[0] - 64, LANE[1] - 64)
#: The press: where its head goes, and the gallery that it goes to.
PRESS, PRESS_STOPS = 912, (1344, SILL)
GALLERY = (688, SILL, 144)

#: The office, its floor, the shaft with the walks, and the tube with the pit
#: that its capsule stands in.
FLOOR = 1856
OFFICE = (960, 1536, 2720, FLOOR)
SHAFT = (992, ROAD, 1088, 1536)
TUBE = (2608, ROAD, 2704, 1536)
PIT = (TUBE[0], FLOOR, TUBE[2], 1920)
SKYLINE = ((0, ROAD),)
HOLLOWS = (OFFICE, SHAFT, TUBE, PIT, *((x, ROAD, x + BIN, 1536) for x in BINS))
WALKS = tuple((SHAFT[0] + 8, y, 80) for y in range(1792, 1407, -64))
#: The stair up the west end of the hall.
STAIR = tuple((536 + 16 * (n % 2), y, 80) for n, y in enumerate(range(1342, 1000, -66)))
#: The sign on the roof: each letter, its x and its top.
LETTERS = (("p", 1120, 880), ("o", 1232, 832), ("s", 1344, 784), ("t", 1456, 768))

#: The gantry: the feet of its two ramps, its flat, and how high that is.
RAMPS, GANTRY = (2880, 3904), (3264, 1216, 3520)


def hall():
    x0, roof, x1, floor = HALL
    made = [
        prop("hall_back_west", "frontier_post_hall_west", x0, roof, 944, floor - roof),
        prop("hall_back_east", "frontier_post_hall_east", x0 + 944, roof, 976, floor - roof),
        prop("hall_clock", "frontier_post_clock", 1000, roof + 96, 96, 96),
        *(prop(f"hall_cornice_{x}", "frontier_post_cornice", x, roof - 8, 480, 48) for x in range(x0, x1, 480)),
        rail_line.hidden("hall_roof", x0, roof, x1 - x0),
    ]
    for side, x in (("west", x0), ("east", x1 - WALL)):
        made += [prop(f"hall_end_{side}", "frontier_post_end_wall", x - 16, roof, 64, floor - roof - DOOR),
                 rail_line.hidden(f"hall_end_{side}", x, roof, WALL, floor - roof - DOOR, one_way=False)]
    return made


def bank():
    made = [prop("bins", "frontier_post_bins", BANK, SILL, BANK_END - BANK, ROAD - SILL)]
    ends = [BANK, *(x + BIN for x in BINS)]
    for n, (a, b) in enumerate(zip(ends, [*BINS, BANK_END])):
        made.append(rail_line.hidden(f"cabinet_{n}", a, SILL, b - a, ROAD - SILL, one_way=False))
    for x, word in zip(BINS, WORDS):
        made += [prop(f"bin_shaft_{x}", "frontier_post_shaft", x, ROAD, BIN, 128),
                 sign(f"bin_{word.lower()}", x + BIN // 2, SILL + 200, word, 80)]
    for x, count in STACKS:
        made += [prop(f"parcel_{x}_{n}", f"frontier_post_parcel_{(x // 64 + 3 * n) % 4 + 1}", x, ROAD - 64 * (n + 1), 64, 64) for n in range(count)]
        made.append(rail_line.hidden(f"parcels_{x}", x, ROAD - 64 * count, 64, 64 * count, one_way=False))
    return made


def trays():
    x0, x1 = LANE
    return [
        *(entity("MovingPlatform", round(x0 + (x1 - x0) * n / TRAYS) - 44, TRAY, 88, 12, id=f"post_tray_{n + 1}", name="a tray of the overhead rail",
                 loop_dx=float(x1 - x0), loop_min_x=float(x0), speed=TRAY_SPEED, one_way=True, visual="frontier_post_tray") for n in range(TRAYS)),
        prop("mouth_west", "frontier_post_mouth", MOUTHS[0], 996, 128, 160),
        prop("mouth_east", "frontier_post_mouth", MOUTHS[1], 996, 128, 160, flip_x=True),
    ]


def press():
    low, high = PRESS_STOPS
    x, y, w = GALLERY
    return [
        prop("press", "frontier_post_press", PRESS - 72, HALL[1] + 60, 144, 404),
        entity("KinematicPath", PRESS, high, 16, 16, name="press path", id="post_press_path", speed=110, mode="Shuttle",
               points=f"{PRESS},{low + 8},3;{PRESS},{high + 8},2"),
        entity("MovingPlatform", PRESS - 48, low, 96, 16, id="post_press", name="the postmark press",
               path_id="post_press_path", one_way=True, visual="frontier_post_press_head"),
        prop("gallery", "frontier_post_gallery", x, y - 8, w, 72),
        ledge("press_gallery", x, y, w),
        landforms.chest("a parcel with no name", "currency:90", x + 12, y),
    ]


def office():
    x0, y0, x1, y1 = OFFICE
    capsule = TUBE[0] + 8
    heap = ((16, 120), (110, 78), (192, 24), (560, 24), (650, 78), (736, 120))
    return [
        prop("office_back_west", "frontier_post_office_west", x0, y0, 880, y1 - y0),
        prop("office_back_east", "frontier_post_office_east", x0 + 880, y0, 880, y1 - y0),
        prop("shaft_back", "frontier_post_shaft", SHAFT[0], ROAD, BIN, 128),
        prop("tube_back", "frontier_post_shaft", TUBE[0], ROAD, BIN, 128),
        prop("letter_heap", "frontier_post_heap", BANK, y1 - 120, 752, 120),
        entity("SurfaceChain", BANK + 16, y1 - 104, 16, 16, name="the heap of dead letters", fill=False, visual="none",
               points="; ".join(f"{BANK + x},{y1 - 120 + y}" for x, y in heap)),
        prop("tube", "frontier_post_tube", TUBE[0] - 16, y1 - 1168, 128, 1168),
        ledge("tube_cover", TUBE[0], ROAD, BIN),
        entity("MovingPlatform", capsule, y1, 80, 16, id="post_capsule", name="the capsule of the tube",
               lift_dy=float(rail_line.RAIL - y1), speed=400.0, one_way=True, visual="frontier_post_capsule"),
        *board("tube_sign", 2500, y1, 176, "LETTERS ONLY"),
        sign("dead_letter_office", 1272, 1548, "DEAD LETTER OFFICE", 300),
        landforms.chest("what was never sent", "currency:70", 1112, y1),
        landforms.find("a flask that came back", "health:2", 2676, y1),
        landforms.find("a coin on the heap", "currency:10", BANK + 376, y1 - 96),
        landforms.enemy("office_tiger", "paper_tiger", 1330, y1, 64, 64),
        landforms.enemy("office_moth_west", "silk_moth", 1440, 1640, 34, 34),
        landforms.enemy("office_moth_east", "silk_moth", 2330, 1660, 34, 34),
    ]


def roof():
    _, y, _, _ = HALL
    return [part for letter, x, top in LETTERS for part in (
        prop(f"sign_{letter}", f"frontier_post_letter_{letter}", x, top, 96, y - top),
        rail_line.hidden(f"sign_{letter}", x, top, 96),
    )]


def yard():
    (west, east), (g0, top, g1) = RAMPS, GANTRY
    return [
        prop("mail_coach", "frontier_post_coach", g0, ROAD - 144, 256, 144),
        prop("ramp_west", "frontier_post_ramp", west - 8, ROAD - 208, 400, 208),
        prop("gantry", "frontier_post_gantry", g0, ROAD - 208, g1 - g0, 208),
        prop("ramp_east", "frontier_post_ramp", g1 - 8, ROAD - 208, 400, 208, flip_x=True),
        entity("SurfaceChain", west, ROAD - 16, 16, 16, name="the loading ramps", boarding="up", fill=False, visual="none",
               points=f"{west},{ROAD}; {g0},{top}; {g1},{top}; {east},{ROAD}"),
        landforms.find("a coin on the gantry", "currency:10", g0 + 128, top),
        entity("NpcSpawn", 1616, rail_line.RAIL - 30, 32, 30, character_id="crow", brain_override="stand_still"),
        landforms.find("a coin on the roof", "currency:10", 2380, HALL[1]),
        *board("post_sign_west", 280, ROAD, 304, "PARCELS IN. SOME PARCELS OUT"),
        *board("post_sign_east", 3992, ROAD, 176, "NO RETURNS"),
        *(breakable_prop(f"fragile_{n}", "frontier_post_fragile", x, floor, 64, 56, max_hp=2.0, respawn="OnRoomReload")
          for n, (x, floor) in enumerate(((1140, ROAD), (3044, ROAD), (3110, ROAD), (3176, ROAD), (g0 + 16, top), (g1 - 84, top), (1960, HALL[1])), 1)),
        landforms.enemy("hall_tiger", "paper_tiger", 2460, ROAD, 64, 64),
    ]


def board(name, x, floor, wide, text):
    return [prop(f"{name}_board", f"frontier_post_board_{wide}", x - wide // 2, floor - 176, wide, 176),
            sign(name, x, floor - 168, text, wide)]


def segment(seams):
    """The stretch's entities. `seams` are the edges of the stage that it is at."""
    return [
        *(prop(f"rail_span_{x}", "frontier_belt_rail_span", x, 708, 512, 700) for x in range(0, WIDTH, 512)),
        *hall(), *bank(), *office(), *landforms.rock("post", WIDTH, rail_line.FOOT, SKYLINE, HOLLOWS),
        *landforms.walks((*WALKS, *STAIR), "frontier_cinder_walk"), *press(), *trays(), *roof(), *yard(),
        *seams, *rail_line.railway(RID), *mary_ride.things(RID),
    ]
