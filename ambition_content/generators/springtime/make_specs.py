#!/usr/bin/env python3
"""Write the rooms of Springtime, the capital of the Evil dimension
(`docs/planning/game/springtime.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/springtime/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/springtime/make_specs.py --apply  # and makes the rooms

Run it from the repository root. Change the script, not the rooms.

The city is west of Lower Godwin, on the same floor (world y 656), in the
same world file (`evil.ldtk`). The rooms are a loop:

                door [the Academy]   door [the Ministry of Seasons]
                                 |   |
 [ the Gardens ] ======== [ the Avenue ] ==== [ Lower Godwin ]
       | ladder                  |
       |                  door [the State Gallery]
       |                         | door
 [ the Flower Works ] === [ the Unacceptable Art ]

- `evil_springtime_avenue`: the city gate and its perspiration check, then
  the fronts. Their cornices and roofs are a second street over the first.
- `evil_springtime_gardens`: the hedges, the fountain, the pavilion. At the
  west end, behind the last hedge, Nettie Thorne's weed and the hatch.
- `evil_springtime_ministry`: the restricted zone. Guards with eyes
  (`watching_guard`) walk between the cabinets, and the song follows their
  alert. The way over them is the walkway; a window leads out to the roof.
  The city itself is not a place of combat.
- `evil_springtime_academy`: the studio of the robot apprentices.
- `evil_springtime_gallery`: the Leader's own pictures.
- `evil_springtime_cellar`: the pictures that are not allowed, and the crowd.
- `evil_springtime_works`: where the blossom is made; guards.

Lower Godwin and its way west to the avenue are `evil_moor/make_specs.py`'s.

The robot's numbers (`district_kit`): a jump rises 83, a jump and a double
jump 139; a step of 64 is one jump, 128 a double jump.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
#: The shared generator code and the authoring tool stay in the main repo.
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
#: The area specs are made again on each run and not kept: the rooms are the truth.
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_springtime_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_ROOT / "specs"))

from district_kit import WALL, WORLDS, door, pad, edge, entity, ledge, make_rooms, paint, prop, resident, room, run, sign, solid, start  # noqa: E402
from district_scenery import body_box, piece, pixels_per_unit  # noqa: E402

WORLD = WORLDS / "evil.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/springtime/make_specs.py"
HAMLET, HAMLET_X, HAMLET_FLOOR = "evil_lower_godwin", -6800, 656
AVENUE, GARDENS = "evil_springtime_avenue", "evil_springtime_gardens"
ACADEMY, GALLERY = "evil_springtime_academy", "evil_springtime_gallery"
CELLAR, WORKS = "evil_springtime_cellar", "evil_springtime_works"
MINISTRY = "evil_springtime_ministry"

#: The street: its height, and its floor (Lower Godwin's, world y 656).
H, G = 1136, 1008
AVENUE_W, GARDENS_W = 4208, 2800
TOP = HAMLET_FLOOR - G
AVENUE_X = HAMLET_X - AVENUE_W
GARDENS_X = AVENUE_X - GARDENS_W
#: The rooms inside and under: 1600 wide, floor 512.
IN_W, IN_H, IN_G = 1600, 576, 512
UNDER = TOP + H
#: The shaft from the gardens down to the works: the rooms share x.
SHAFT = (200, 264)

#: A gallery waltz, polite and in 6/8. In the basement, the tune of the inn at Godwin.
STREET_MUSIC, CELLAR_MUSIC, WORKS_MUSIC = "oppressive_crush", "crooked_lantern", "military_iron_resolve"
BG = "#A9CBDD"
#: The buildings are too large for the usual view: it is wider here, and it
#: looks up from the street.
INDOORS = dict(zoom=1.3, view_lift=90)
WIDE = dict(zoom=1.7, view_lift=190)

#: Where each building's middle is on the avenue.
X_GALLERY, X_ACADEMY, X_STATUE, X_MINISTRY, X_HOUSE, X_BOOTH, X_GATE = 560, 1420, 1890, 2380, 2950, 3230, 3700
#: The walks of the art (`targets/props/springtime_props.py`).
CORNICE, ROOF, FRONT = 304, 480, 320

#: The top left of each piece's frame from its own ground.
FRAMES = {
    "ministry": (-344, -492), "academy": (-344, -492), "gallery": (-344, -692), "city_gate": (-272, -396),
    "checkpoint": (-80, -152), "house": (-184, -424), "tree": (-128, -264), "flag": (-56, -304), "lamp": (-52, -192),
    "notice_s": (-64, -20), "notice_m": (-104, -20), "notice_l": (-138, -20), "notice_xl": (-176, -20),
    "statue": (-132, -376), "fountain": (-168, -184), "hedge_low": (-96, -68), "hedge_high": (-64, -132),
    "topiary": (-76, -180), "pavilion": (-148, -196), "bed": (-120, -60), "weed": (-34, -84), "bench": (-68, -38),
    "rope": (-76, -60), "belt": (-232, -104), "robot": (-60, -160), "robot_astray": (-60, -160),
    "pic_valley": (-142, -87), "pic_procession": (-122, -72), "pic_leader_house": (-58, -46),
    "pic_leader_hound": (-58, -46), "pic_leader_boat": (-58, -46), "pic_faces": (-87, -67), "pic_storm": (-97, -72),
    "pic_sweat": (-67, -82), "pic_desk": (-92, -67), "empty_nail": (-56, -44),
    "ministry_wall": (0, 0), "cabinet": (-36, -100), "dial": (-106, -106), "leaf": (-42, -114),
    "studio_wall": (0, 0), "gallery_wall": (0, 0), "cellar_wall": (0, 0), "works_wall": (0, 0),
}


def art(kind, x, y, n=""):
    """A piece with its own ground (or a picture's middle) at `x`, `y`."""
    dx, dy = FRAMES[kind]
    return piece(f"springtime_{kind}", x + dx, y + dy, name=f"springtime_{kind}{n and f'_{n}'}")


#: Half of what each board has room for.
BOARDS = {"s": 60, "m": 100, "l": 134, "xl": 172}


def notice(name, x, y, text):
    """A line of writing on the smallest board that holds it, its middle at
    `x`, `y`."""
    wide = 1.06 * sum(4.5 if c in " .,:'()" else 8.6 if c.isupper() or c.isdigit() else 6.6 for c in text)
    kind = next((k for k, half in BOARDS.items() if 2 * half - 14 >= wide), "xl")
    return [art(f"notice_{kind}", x, y, name), sign(name, x, y - 12, text, 2 * BOARDS[kind] - 2)]


def apprentice(kind, x, floor, n=""):
    """A robot at its easel, as tall as a person."""
    bx, by, bw, bh = body_box(f"springtime_{kind}")
    px, k = pixels_per_unit(f"springtime_{kind}"), 0.6
    dx, dy = FRAMES[kind]
    return prop(f"springtime_{kind}{n and f'_{n}'}", f"springtime_{kind}", x + k * (dx + bx / px), floor + k * (dy + by / px), k * bw / px, k * bh / px)


def covered(name, x0, x1, y):
    """A walk on the art: on the 16 grid, and no wider than what it stands on."""
    x0, x1 = -(-x0 // 16) * 16, x1 // 16 * 16
    return unseen(ledge(name, x0, y, x1 - x0))


def unseen(line):
    """A block that a piece of the art draws: it draws nothing itself."""
    return line.replace("fields: ( ", 'fields: ( color: "#00000000", ', 1)


#: The speed of the belt that `springtime_belt` draws, px/s to the right. One
#: loop of the picture (8 frames of 70 ms) takes the buds 56 px along.
BELT_SPEED = 100.0


def belt(name, x0, x1, y):
    """A walk on a belt of the art: it takes what stands on it along."""
    return covered(name, x0, x1, y).replace("fields: ( ", f"fields: ( belt_speed: {BELT_SPEED}, ", 1)


def mark(name, x, floor):
    """A place that a routine names (`npc_lives.ron`)."""
    return entity("DebugLabel", x, floor - 1, 1, 1, name=f"springtime_{name}", category="Custom")


def resident_of_the_day(who, x, floor, other, **fields):
    """A resident at their post, and the other end of their round."""
    return [resident(f"npc_springtime_{who}", f"springtime_{who}", x, floor, brain="walks_to_town", **fields), mark(f"{who}_post", x, floor), mark(f"{who}_round", other, floor)]


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x - 38, floor - 58, 76, 58, name=name, reward=reward)


def enemy(rid, n, character, x, feet, w=32, h=72):
    return entity("EnemySpawn", x, feet - h, w, h, name=f"{rid}_{character}_{n}", brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def build(rid, e, at, size, title, music=STREET_MUSIC, bg=BG, **more):
    return rid, room(rid, e, at=at, size=size, biome="springtime", music=music, bg=bg, title=title, generator=GENERATOR, **{**INDOORS, **more})


def avenue():
    w, rid = AVENUE_W, AVENUE
    fronts = (("gallery", X_GALLERY), ("academy", X_ACADEMY), ("ministry", X_MINISTRY))
    e = [
        *[art("tree", x, G, n) for n, x in enumerate((140, 990, 1740))],
        *[art(kind, x, G) for kind, x in fronts],
        art("house", X_HOUSE, G),
        art("statue", X_STATUE, G),
        art("city_gate", X_GATE, G),
        art("checkpoint", X_BOOTH, G),
        art("hedge_low", X_HOUSE + 144, G),
        *[art("lamp", x, G, n) for n, x in enumerate((180, 940, 1040, 2010))],
        art("flag", X_MINISTRY + 372, G - ROOF + 300),
        solid("ground", 0, G, w, H - G),
        solid("west_wall", 0, 0, WALL, G - 96),
        solid("east_wall", w - WALL, 0, WALL, G - 96),
        edge("avenue_west", "to the Gardens", 0, G, GARDENS, "gardens_east"),
        edge("avenue_east", "out of the city, to Lower Godwin", w - WALL, G, HAMLET, "hamlet_west"),
        start(rid, w - 120, G),
        door("avenue_academy_door", "into the Academy", X_ACADEMY - 24, G, ACADEMY, "academy_door"),
        door("avenue_gallery_door", "into the State Gallery", X_GALLERY - 24, G, GALLERY, "gallery_door"),
        # Up: the hedge, the booth's roof, the house, then the fronts.
        covered("hedge_top", X_HOUSE + 52, X_HOUSE + 236, G - 64),
        covered("booth_roof", X_BOOTH - 70, X_BOOTH + 70, G - 144),
        covered("house_band", X_HOUSE - 160, X_HOUSE + 160, G - 176),
        unseen(ledge("house_balcony", X_HOUSE - 166, G - 256, 96)),
        covered("house_eave", X_HOUSE - 168, X_HOUSE + 168, G - 336),
        *[covered(f"{kind}_cornice", x - FRONT - 16, x + FRONT + 16, G - CORNICE) for kind, x in fronts],
        *[covered(f"{kind}_sign", x - 210, x + 210, G - 368) for kind, x in fronts[1:]],
        ledge("gallery_shelf", X_GALLERY + 208, G - 384, 96),
        *[covered(f"{kind}_roof", x - FRONT + 6, x + FRONT - 6, G - ROOF) for kind, x in fronts],
        unseen(ledge("statue_scaffold", X_STATUE - 58, G - 320, 112)),
        chest("the weather fund", "currency:60", X_MINISTRY, G - ROOF),
        chest("a gilded finial", "currency:80", X_GALLERY + 246, G - ROOF),
        *resident_of_the_day("kerchief", X_BOOTH - 112, G, X_BOOTH - 220),
        # The check that goes badly (`cutscenes/springtime.ron`). The loaf stays.
        *[resident(f"npc_springtime_{who}", f"springtime_{who}", X_BOOTH + dx, G, facing="Left")
          for who, dx in (("trott", 130), ("brow", 260))],
        prop("the_loaf", "noodle_ingredient_bread_loaf", X_BOOTH + 96, G - 22, 40, 22, present_when="world.flag_set springtime_trott_taken"),
        # After the galleries shut, people walk here to be seen.
        *[mark(f"{who}_evening", X_STATUE + side, G) for who, side in (("cartouche", -130), ("frith", 130), ("laurel", 200))],
        door("avenue_ministry_door", "into the Ministry (staff only)", X_MINISTRY - 24, G, MINISTRY, "ministry_door"),
        pad("avenue_ministry_window", "from the Ministry's window", X_MINISTRY + 170, G - ROOF),
        sign("sign_gate", X_GATE, G - 314, "SPRINGTIME", 230),
        sign("sign_gate_low", X_GATE, G - 294, "It is always.", 230),
        *notice("sign_check", X_BOOTH - 6, G - 166, "PLEASE BE DRY"),
        sign("sign_ministry", X_MINISTRY, G - 361, "MINISTRY OF SEASONS", 400),
        sign("sign_ministry_low", X_MINISTRY, G - 343, "Autumn was tried, and found guilty.", 400),
        *notice("sign_ministry_door", X_MINISTRY, G - 146, "Staff only. Closed for spring."),
        sign("sign_statue", X_STATUE, G - 82, "THE LEADER", 124),
        *notice("sign_statue_low", X_STATUE, G - 12, "The likeness is being improved."),
        sign("sign_academy", X_ACADEMY, G - 361, "THE ACADEMY", 400),
        sign("sign_academy_low", X_ACADEMY, G - 343, "Founded before us. Improved since.", 400),
        sign("sign_gallery", X_GALLERY, G - 251, "THE STATE GALLERY", 360),
        sign("sign_gallery_low", X_GALLERY, G - 233, "Silence is included.", 360),
        *notice("sign_election", 990, G - 112, "ELECTION TODAY. RESULTS YESTERDAY."),
    ]
    return build(rid, e, (AVENUE_X, TOP), (w, H), "SPRINGTIME", **WIDE)


#: The hedges of the maze: (middle, kind).
HEDGES = ((520, "high"), (680, "low"), (900, "high"), (1064, "low"))


def gardens():
    w, rid = GARDENS_W, GARDENS
    s0, s1 = SHAFT
    e = [
        *[art("tree", x, G, n) for n, x in enumerate((600, 984, 1660, 1880, 2500, 2660))],
        art("pavilion", 1400, G),
        art("fountain", 2200, G),
        *[art(f"hedge_{kind}", x, G, n) for n, (x, kind) in enumerate(HEDGES)],
        *[art("topiary", x, G, n) for n, x in enumerate((1180, 1620, 1980, 2420))],
        *[art("bed", x, G, n) for n, x in enumerate((1780, 2600))],
        art("bench", 1400, G - 18),
        art("weed", 360, G),
        *[art("lamp", x, G, n) for n, x in enumerate((780, 2060, 2340))],
        solid("ground_west", 0, G, s0, H - G),
        solid("ground", s1, G, w - s1, H - G),
        solid("west_wall", 0, 0, WALL, G),
        solid("east_wall", w - WALL, 0, WALL, G - 96),
        edge("gardens_east", "to the Avenue", w - WALL, G, AVENUE, "avenue_west"),
        entity("LoadingZone", s0, H - 16, s1 - s0, 16, id="gardens_hatch", name="down the gardeners' hatch",
               activation="EdgeExit", target_room=WORKS, target_zone="works_hatch", bidirectional=True),
        start(rid, w - 120, G),
        *[covered(f"hedge_{n}", x - (92 if kind == "low" else 60), x + (92 if kind == "low" else 60), G - (64 if kind == "low" else 128))
          for n, (x, kind) in enumerate(HEDGES[1:])],
        # The last hedge is solid: it is meant to end the walk.
        unseen(solid("last_hedge", HEDGES[0][0] - 56, G - 128, 112, 128)),
        covered("pavilion_step", 1400 - 128, 1400 + 128, G - 16),
        covered("pavilion_roof", 1400 - 140, 1400 + 140, G - 160),
        covered("fountain_rim", 2200 - 160, 2200 + 160, G - 48),
        covered("fountain_bowl", 2200 - 58, 2200 + 58, G - 128),
        chest("the bandstand money", "currency:40", 1400, G - 160),
        *resident_of_the_day("thorne", 420, G, 560),
        *notice("sign_gardens", 2600, G - 90, "KEEP OFF THE SPRING"),
        *notice("sign_fountain", 2200, G - 18, "Do not dab with the water."),
        *notice("sign_topiary", 1620, G - 200, "GOOD DOG (APPROVED)"),
        *notice("sign_staff", 312, G - 170, "STAFF ONLY. IT IS SPRING."),
    ]
    return build(rid, e, (GARDENS_X, TOP), (w, H), "THE GARDENS OF THE PEOPLE", **WIDE)


def inside(rid, wall, bays=1, w=IN_W, west=None, east=None):
    """The shell of a room indoors, with an open end where an exit is."""
    span = w // bays
    return [
        *[art(wall, n * span, 0, n) for n in range(bays)],
        solid("floor", 0, IN_G, w, IN_H - IN_G),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, IN_G - 32 - (96 if west else 0)),
        solid("east_wall", w - WALL, 32, WALL, IN_G - 32 - (96 if east else 0)),
        *([edge(west[0], west[1], 0, IN_G, west[2], west[3])] if west else []),
        *([edge(east[0], east[1], w - WALL, IN_G, east[2], east[3])] if east else []),
    ]


def academy():
    rid, g = ACADEMY, IN_G
    e = [
        *inside(rid, "studio_wall"),
        art("pic_valley", 582, 180), art("pic_procession", 922, 180),
        *[apprentice("robot", x, g, n) for n, x in enumerate((420, 640, 860, 1080))],
        apprentice("robot_astray", 1400, g),
        door("academy_door", "out to the Avenue", 72, g, AVENUE, "avenue_academy_door"),
        start(rid, 180, g),
        *resident_of_the_day("laurel", 262, g, 420),
        *notice("sign_valley", 582, 296, "THE VALLEY, CORRECTED. Apprentice 3"),
        *notice("sign_procession", 922, 296, "ALL TOGETHER. Apprentice 1"),
        *notice("sign_rule", 262, 370, "PAINT WHAT IS BEAUTIFUL. SEE LIST."),
        *notice("sign_astray", 1376, 370, "APPRENTICE 7. TO BE CORRECTED."),
    ]
    return build(rid, e, (-9200, -2400), (IN_W, IN_H), "THE ACADEMY", bg="#D6C4B8")


#: The Ministry: its floor, the cabinets (their middles), the guards' walks and
#: the walkway over them. The walkway is solid, so a guard under it does not
#: see who is on it, and it has gaps where one can.
MIN_W, MIN_H, MIN_G = 2400, 704, 640
CABINETS = (448, 1056, 1664)
BEATS = ((548, 976), (1156, 1584), (1764, 2140))
WALKWAY = ((512, 896), (1024, 1456), (1584, 2000))


def guard(n, x0, x1, floor):
    """A guard who walks from `x0` to `x1` and back, and sees only ahead."""
    path = (f'( type: "KinematicPath", ref: "beat_{n}", px: [{x0}, {floor - 72}], size: [16, 16], fields: ( id: "ministry_beat_{n}", '
            f'name: "guard {n} beat", points: "{x0},{floor - 36};{x1},{floor - 36}", speed: 70.0, mode: "PingPong" ) ),')
    body = (f'( type: "EnemySpawn", px: [{x0 if n % 2 else x1 - 32}, {floor - 72}], size: [32, 72], fields: ( name: "ministry_guard_{n}", '
            f'character_id: "npc_fascist_enforcer", brain_profile: "watching_guard", path_ref: "beat_{n}", respawn: "OnRoomReenter" ) ),')
    return [path, body]


def ministry():
    rid, g, w = MINISTRY, MIN_G, MIN_W
    e = [
        *[art("ministry_wall", n * 800, 0, n) for n in range(3)],
        art("dial", 1256, 250),
        *[art("cabinet", x, g, n) for n, x in enumerate(CABINETS)],
        art("leaf", 2226, g),
        solid("floor", 0, g, w, MIN_H - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        *[unseen(solid(f"cabinet_{n}", x - 32, g - 96, 64, 96)) for n, x in enumerate(CABINETS)],
        *[solid(f"walkway_{n}", x0, g - 224, x1 - x0, 16) for n, (x0, x1) in enumerate(WALKWAY)],
        door("ministry_door", "out to the Avenue", 72, g, AVENUE, "avenue_ministry_door"),
        door("ministry_window", "to the roof", 2300, g, AVENUE, "avenue_ministry_window", bidirectional=False),
        start(rid, 170, g),
        chest("the autumn file", "currency:120", 2070, g),
        *[line for n, (x0, x1) in enumerate(BEATS) for line in guard(n, x0, x1, g)],
        *notice("sign_staff_only", 262, 380, "STAFF ONLY. NO WEATHER."),
        *notice("sign_autumn", 560, 480, "DEPT. OF AUTUMN (TRIED)"),
        *notice("sign_rain", 1050, 480, "DEPT. OF RAIN (SORRY)"),
        *notice("sign_frost", 1850, 480, "DEPT. OF FROST (AWAY)"),
        *notice("sign_dial", 1256, 384, "TODAY: SPRING"),
        *notice("sign_leaf", 2226, 480, "EXHIBIT A: ONE LEAF"),
    ]
    return build(rid, e, (-7400, -2400), (w, MIN_H), "THE MINISTRY OF SEASONS", bg="#9AA898", dangerous=True)


def gallery():
    rid, g = GALLERY, IN_G
    e = [
        *inside(rid, "gallery_wall"),
        art("pic_leader_house", 284, 250), art("pic_leader_hound", 800, 250), art("pic_leader_boat", 1314, 250),
        *[art("rope", x, g, n) for n, x in enumerate((284, 800, 1314))],
        art("bench", 560, g),
        door("gallery_door", "out to the Avenue", 72, g, AVENUE, "avenue_gallery_door"),
        door("gallery_cellar_door", "down to the basement (please do not)", 1480, g, CELLAR, "cellar_stair"),
        start(rid, 180, g),
        *resident_of_the_day("cartouche", 690, g, 860),
        sign("sign_house", 284, 312, "A HOUSE. The Leader.", 260),
        sign("sign_house_low", 284, 334, "Note the confidence of the roof.", 300),
        sign("sign_hound", 800, 312, "BLONDIE. The Leader.", 260),
        sign("sign_hound_low", 800, 334, "All four legs are intended.", 300),
        sign("sign_boat", 1314, 312, "THE SEA, NEARLY. The Leader.", 280),
        sign("sign_boat_low", 1314, 334, "Visitors have wept. (Compulsory.)", 300),
        *notice("sign_down", 1484, 392, "BASEMENT"),
    ]
    return build(rid, e, (-11000, -2400), (IN_W, IN_H), "THE STATE GALLERY", bg="#5A1820")


def cellar():
    rid, g = CELLAR, IN_G
    e = [
        *inside(rid, "cellar_wall", west=("cellar_west", "to the Flower Works", WORKS, "works_east")),
        art("pic_faces", 1130, 250), art("pic_sweat", 910, 250), art("pic_storm", 690, 250), art("pic_desk", 470, 250),
        art("empty_nail", 250, 250),
        *[art("rope", x, g, n) for n, x in enumerate((1130, 690))],
        door("cellar_stair", "up to the State Gallery", 1480, g, GALLERY, "gallery_cellar_door"),
        start(rid, 1420, g),
        *resident_of_the_day("frith", 960, g, 1060, facing="Left"),
        *resident_of_the_day("smudge", 290, g, 400),
        *notice("sign_show", 1388, 200, "EXHIBITION OF UNACCEPTABLE ART"),
        *notice("sign_show_low", 1388, 240, "Extended again, by popular disgust."),
        *notice("sign_faces", 1130, 352, "TWO FRIENDS. Angles."),
        *notice("sign_sweat", 910, 352, "PERSPIRING MAN. Wet."),
        *notice("sign_storm", 690, 352, "TUESDAY. Pending."),
        *notice("sign_desk", 470, 352, "A DESK. We know who."),
        *notice("sign_nail", 250, 316, "(RESERVED)"),
    ]
    return build(rid, e, (AVENUE_X, UNDER), (IN_W, IN_H), "THE EXHIBITION OF UNACCEPTABLE ART", music=CELLAR_MUSIC, bg="#3A3238")


#: The works' catwalk over the belts: (x0, x1, y).
CATWALK = ((520, 648, 384), (680, 1000, 320), (1080, 1400, 320), (1480, 1608, 384), (1760, 2080, 320), (2160, 2288, 384))


def works():
    rid, g, w = WORKS, IN_G, GARDENS_W
    s0, s1 = SHAFT
    e = [
        *inside(rid, "works_wall", 4, w, east=("works_east", "to the basement of the State Gallery", CELLAR, "cellar_west")),
        *[art("belt", x, g, n) for n, x in enumerate((840, 1360, 1980))],
        entity("LoadingZone", s0, 0, s1 - s0, 16, id="works_hatch", name="up the gardeners' hatch",
               activation="EdgeExit", target_room=GARDENS, target_zone="gardens_hatch", bidirectional=True),
        start(rid, 340, g),
        *[belt(f"belt_{n}", x - 224, x + 224, g - 64) for n, x in enumerate((840, 1360, 1980))],
        *[ledge(f"catwalk_{n}", x0, y, x1 - x0) for n, (x0, x1, y) in enumerate(CATWALK)],
        chest("the petal bonus", "currency:70", 1920, 320),
        enemy(rid, 1, "npc_fascist_enforcer", 760, g),
        enemy(rid, 2, "npc_fascist_clubman", 1240, 320),
        enemy(rid, 3, "npc_fascist_swordsman", 1700, g),
        enemy(rid, 4, "npc_fascist_enforcer", 2320, g),
        enemy(rid, 5, "npc_fascist_clubman", 2480, g),
        *notice("sign_works", 440, 176, "FLOWER WORKS"),
        *notice("sign_works_low", 440, 214, "Tomorrow's spring, tonight."),
        *notice("sign_quota", 1360, 176, "BLOSSOM QUOTA: ALL OF IT"),
        *notice("sign_wilt", 2380, 176, "WILTING WILL BE INVESTIGATED"),
    ]
    # The hatch: the shell's ceiling opens over the ladder.
    e = [line for line in e if 'name: "ceiling"' not in line]
    e += [solid("ceiling_west", 0, 0, s0, 32), solid("ceiling", s1, 0, w - s1, 32)]
    return build(rid, e, (GARDENS_X, UNDER), (w, IN_H), "THE FLOWER WORKS", music=WORKS_MUSIC, bg="#2A1E26", dangerous=True)


ROOMS = (avenue, gardens, ministry, academy, gallery, cellar, works)

def main(argv):
    paths = []
    for make in ROOMS:
        rid, text = make()
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        print(path)
        paths.append(path)
    if "--apply" not in argv:
        return 0
    code, out = run("def", "update-entity", "OneWayPlatform", str(WORLD), "--add-field", "belt_speed:Float:", "--in-place")
    if code and "already" not in out:
        print(out)
        return code
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv):
        return code
    for args in ((GARDENS, "Climbable", 1, SHAFT[0] + 16, G - 64, 32, H - G + 64),
                 (WORKS, "Climbable", 1, SHAFT[0] + 16, 0, 32, IN_G)):
        if code := paint(WORLD, *args):
            return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
