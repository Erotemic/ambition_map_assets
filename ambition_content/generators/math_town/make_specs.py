#!/usr/bin/env python3
"""Write the rooms of the Math dimension's town, and the gate that leads to it.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/math_town/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/math_town/make_specs.py --apply  # and makes the rooms
    ... make_specs.py --apply --rooms=math_mobius_mine   # one room (`level regenerate math_mobius_mine`)

Run it from the repository root.

The Math dimension is its own world file, `math.ldtk`: one world file is one
dimension. Its town is the hub of the open world (the crowned jewel); it lives
on a torus glued to the rest of the dimension, and the wrap is a later
discovery (docs/storylines/cannon_expansions.md, D5-D7). These are its first
rooms:

- `math_gate_hall`: the gate hall, a vaulted undercroft at the west end of
  the street, under the aqueduct (theme `math_undercroft`). Travellers to
  and from the dimension arrive by the gate, which stands in its cradle
  (`gate_cradle`: a plinth with stairs, walked on zero-speed platforms) in
  the middle of the floor. Its east end opens on the street, floors level:
  the town is a walk from the gate, not a climb (Jon, 2026-12-04).
  Townsfolk wander (`townsfolk_roam`).
- `math_hotel_square`: the square between the Gate Hall and Euclid Street.
  The aqueduct crosses above the hotel front.
- `math_aqueduct_end`: the aqueduct's deck over the hall's roof, between
  Hotel Square and Zeno's Aqueduct.
- `math_town_street`: the street at the foot of the terraces. Ledges climb
  the cliff to the first terrace and on to the second.
- Inside three of its houses (Jon, 2026-10-22: "Enterable interiors"; theme
  `math_interior`, furniture `targets/props/math_town_interiors.py`):
  `math_cafe` on the first terrace, `math_surveyors_office` on the second,
  `math_observatory` on the summit. Each is entered by the door its house
  front paints; the room's door is drawn over the painted one, as tall.

The hall's gate is a dialed ring of the gate network (address TANGENT,
`data/gate_network.ron`), with its terminal beside the cradle; LEGAL, the
way home, is written on it.

And in the Home dimension, in `gate_stack_lower` (the gate
station by the creator's lab), Ring 7: a dialed ring tuned to the Math line
only, powered through its breaker (`math_gate_switch`), with its own
terminal. `specs/gate_network/make_gates.py` turns an old Gate 7 into it.
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
#: The shared generator code and the authoring tool stay in the main repo.
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
TOOL_SPECS = TOOL_ROOT / "specs"
#: The area specs are made again on each run and not kept: the rooms are the truth.
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_math_town_specs"
SPEC_OUT.mkdir(exist_ok=True)
TOOLS = TOOL_ROOT
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from ambition_ldtk_tools.ldtk.locate import find_world  # noqa: E402
from ambition_ldtk_tools.ldtk.paths import default_worlds_dir  # noqa: E402

sys.path.insert(0, str(TOOL_SPECS / "gate_network"))
sys.path.insert(0, str(TOOL_SPECS))
import gates  # noqa: E402
import haunted_wing  # noqa: E402
import shifting_wing  # noqa: E402
from district_kit import HALL_OF_BOSSES_LDTK, breakable_prop, entity, make_rooms, paint_text, run, supports  # noqa: E402
from district_kit import prop as district_prop  # noqa: E402
from district_scenery import HEIGHT_CM, UNITS_PER_CM, units  # noqa: E402

MATH_LDTK = default_worlds_dir() / "math.ldtk"

BIOME = "math_town"
MUSIC = "math_town_day"
#: Monty Carlo's game show: the ballroom and the closets behind its doors,
#: so the show's music carries through a door into what it hides.
SHOW_MUSIC = "the_cost_is_correct"
BG = "#BFD7EE"
WALL = 16

#: The ids the engine side names (`ambition_content::math_town`).
SWITCH = "math_gate_switch"
HOME_ZONE = "math_gate_home_zone"
MATH_ZONE = "math_gate_return_zone"
HOME_RING, HOME_PORTAL = "Math Gate Ring (Home)", "Math Gate Portal (Home)"
MATH_RING, MATH_PORTAL = "Math Gate Ring (Math)", "Math Gate Portal (Math)"
HALL, STREET = "math_gate_hall", "math_town_street"
HOTEL_SQUARE = "math_hotel_square"
COMMONS, GARDENS = "math_tessellation_commons", "math_counting_gardens"
ZENO = "math_zeno_aqueduct"
LOBBY, CORRIDOR, LIFT = "math_hotel_lobby", "math_hotel_corridor", "math_hotel_lift"
#: The hotel's numbered rooms are not rooms of this file: the game resolves
#: each from its address (`ambition_content::hotel::source`), and these are
#: the templates it makes them from. The corridor above is floor 0's, off
#: the lobby (`hotel/floor/0`); every other floor's corridor is `FLOOR`'s,
#: with the lift's landing at its west end. The hotel is a helix, unrolled:
#: each floor's corridor climbs a stair at its east end into the next
#: floor's west end, so a walker holding right goes up floor after floor.
FLOOR = "math_hotel_floor"
GUEST_ROOM, GUEST_TWIN, GUEST_SUITE = "math_hotel_guest_room", "math_hotel_guest_room_twin", "math_hotel_guest_suite"
#: The named guests' rooms on floor 0 (rooms 3, 4 and 6): the game puts
#: these templates at those numbers.
ROOM_BARBER, ROOM_FURRIER, ROOM_GORAS = "math_hotel_room_barber", "math_hotel_room_furrier", "math_hotel_room_goras"
#: Room 8675309, a long way up: the band that plays there.
ROOM_TWIN_PRIMES = "math_hotel_room_twin_primes"
#: The rooms of numbers that a player may know (`hotel::source` `RESIDENTS`).
ROOM_HITCHHIKER = "math_hotel_room_hitchhiker"
ROOM_GROTENDECK = "math_hotel_room_grotendeck"
ROOM_RAT = "math_hotel_room_rat"
ROOM_BOOKS = "math_hotel_room_books"
ROOM_TECH_BRO = "math_hotel_room_tech_bro"
ROOM_PRINCE = "math_hotel_room_prince"
ROOM_CALCULATOR = "math_hotel_room_calculator"
ROOM_DEAD_COW = "math_hotel_room_dead_cow"
ROOM_OVERFLOW = "math_hotel_room_overflow"
ROOM_MONSTER = "math_hotel_room_monster"
ROOM_CURVE = "math_hotel_room_curve"
KNOWN_NUMBERS = (ROOM_HITCHHIKER, ROOM_GROTENDECK, ROOM_RAT, ROOM_BOOKS, ROOM_TECH_BRO, ROOM_PRINCE, ROOM_CALCULATOR, ROOM_DEAD_COW, ROOM_OVERFLOW, ROOM_MONSTER, ROOM_CURVE)
GIRDLE_APARTMENT, COURTYARD = "math_hotel_girdle_apartment", "math_hotel_courtyard"
#: The addresses the authored rooms lead to.
HOTEL_GROUND_FLOOR = "hotel/floor/0"
#: The hotel's ballroom (a game show of three doors) and the closets behind
#: its doors: a goat, a car, a goat.
BALLROOM = "math_hotel_ballroom"
#: The Hall of Bosses' practice copy of the stage, with only A NEW CAR on it,
#: behind a door of the hall (Jon, 2026-11-11: every boss has a copy there).
HALL_STAGE = "hall_new_car_stage"
HALL_STAGE_DOOR = "hall_to_new_car"
HALL_STAGE_RETURN = "hall_new_car_return"
HALL_NEW_CAR = "hall.new_car"
BOSS_HALL = "hall_of_bosses"
#: Out of town east of the summit (Jon, 2026-10-30: "out of town zones with
#: enemies"): the Fractal Woods.
WOODS = "math_fractal_woods"
#: Under the woods, down a hole in their floor (a ladder down it).
MINE = "math_mobius_mine"
#: West of the mine on its floor, under the woods: the great tree's roots,
#: and a knot of them over a hole up into the woods (x0, x1, the woods' x),
#: shut until the lever below is pulled (a shortcut opened from below).
ROOTS = "math_fractal_roots"
KNOT = (800, 864)
KNOT_LEVER = "math_roots_knot_lever"
#: West of the roots, behind the cracked wall over their way west (a
#: breakable wall: hit it; broken for good in the save): the conjectures.
CONJECTURES = "math_conjectures"
#: East of the woods by a side exit, floors level: the Fibonacci Meadow.
MEADOW = "math_fibonacci_meadow"
TAKAGI_ASCENT = "math_takagi_ascent"
TAKAGI_SADDLE = "math_takagi_saddle"
CANTOR_GORGE = "math_cantor_gorge"
MOUNTAIN_COLLISION = HERE.parents[4] / "tools" / "ambition_editor" / "authoring" / "math_mountains_v12_collision.json"
#: Under the gate hall, down a hole in its floor (a ladder down it).
HANOI = "math_tower_of_hanoi"
DOWNTOWN = "math_downtown"
DOWNTOWN_WIDTH = 1984
#: The aqueduct's deck over the gate hall's roof, from the street to Zeno's.
AQUEDUCT_END = "math_aqueduct_end"
CAFE, OFFICE, OBSERVATORY = "math_cafe", "math_surveyors_office", "math_observatory"

#: Each room: where it is in the world, and its size.
#: Where the buildings' insides are in the world (y).
INSIDES_Y = 2400
HOTEL_SQUARE_X, HOTEL_SQUARE_W = 1712, 1600
STREET_X = HOTEL_SQUARE_X + HOTEL_SQUARE_W
STREET_W, COMMONS_W, GARDENS_W = 3200, 1792, 1920
COMMONS_X = STREET_X + STREET_W
GARDENS_X = COMMONS_X + COMMONS_W
WOODS_X = GARDENS_X + GARDENS_W
MEADOW_X = WOODS_X + 2560
MEADOW_W = 2400
MEADOW_FLOOR = 704
MOUNTAIN_FLOOR_Y = 560
TAKAGI_ZERO_Y = 1472
CANTOR_ZERO_Y = 1408
TAKAGI_WEST, TAKAGI_CREST, TAKAGI_EAST = -384, 1856, 4272
CANTOR_MOUTH, CANTOR_SEAM, CANTOR_EAST = 0, 240, 2080
TAKAGI_SUMMIT = 1152
MOUNTAIN_BOTTOM = 192
TAKAGI_X = MEADOW_X + MEADOW_W
SADDLE_X = TAKAGI_X + TAKAGI_CREST - TAKAGI_WEST
CANTOR_X = SADDLE_X + TAKAGI_EAST - TAKAGI_CREST + CANTOR_SEAM - CANTOR_MOUTH
#: The hole in the gate hall's floor down to the Tower of Hanoi (hall x),
#: between the Manifest Office's booth and the west ledge, out of the way
#: from the gate to the street.
HANOI_SHAFT = (264, 328)
#: The same hole in the Tower of Hanoi's vault (its x), by its east wall.
HANOI_SHAFT_BELOW = (1488, 1552)
#: The gate hall, west of the street, its floor the street's.
HALL_X = HOTEL_SQUARE_X - 1600

ROOMS_AT = {
    HALL: (HALL_X, 1600, 768),
    # Over the hall's roof, as tall as the deck is high (the street's deck).
    AQUEDUCT_END: (HALL_X, 1600, 576),
    HOTEL_SQUARE: (HOTEL_SQUARE_X, HOTEL_SQUARE_W, 1344),
    STREET: (STREET_X, STREET_W, 1344),
    COMMONS: (COMMONS_X, COMMONS_W, 640),
    GARDENS: (GARDENS_X, GARDENS_W, 640),
    # Each room is about as tall as the camera shows over a body on its floor.
    CAFE: (5100, 960, 448),
    OFFICE: (6200, 1120, 448),
    OBSERVATORY: (7500, 800, 704),
    # Out of town, west of the street along the aqueduct (Jon, 2026-10-30:
    # "out of town zones with enemies").
    ZENO: (HALL_X - 3200, 3200, 896),
    # Hylbert's Hotel (Jon, 2026-10-30): its lobby, and the corridor east of
    # it, its floor level with the lobby's.
    LOBBY: (8500, 1280, 576),
    # A corridor is a stair's rise taller than a room, and its floor a
    # stair's rise deeper: the camera follows a walker up the stair, free of
    # the room's top and bottom, and holds the walker's place on screen into
    # the next floor's corridor.
    CORRIDOR: (8500 + 1280, 1600, 448 + 2 * 96),
    # The lift cabin has a door to the landing at each stop.
    LIFT: (11600, 640, 448),
    # The ballroom, through a door west of the front desk: one game-show
    # stage, the shape of the screen, so the camera shows all of it: the
    # three doors, the host, and the whole of A NEW CAR's charge
    # (`docs/planning/game/monty-show-exhibition.md`).
    BALLROOM: (12400, 1440, 800),
    # The game copies these hotel templates to each address.
    FLOOR: (16400, 1600, 448 + 2 * 96),
    GUEST_ROOM: (18112, 960, 448),
    GUEST_TWIN: (19168, 960, 448),
    GUEST_SUITE: (20224, 1440, 448),
    GIRDLE_APARTMENT: (21760, 1280, 448),
    COURTYARD: (23152, 1600, 576),
    ROOM_BARBER: (24864, 960, 448),
    ROOM_FURRIER: (25936, 960, 448),
    ROOM_GORAS: (27008, 960, 448),
    ROOM_TWIN_PRIMES: (28080, 960, 448),
    ROOM_HITCHHIKER: (29152, 960, 448),
    ROOM_GROTENDECK: (30224, 960, 448),
    ROOM_RAT: (31296, 960, 448),
    ROOM_BOOKS: (32368, 960, 448),
    ROOM_TECH_BRO: (33440, 960, 448),
    ROOM_PRINCE: (34512, 960, 448),
    ROOM_CALCULATOR: (35584, 1440, 448),
    ROOM_DEAD_COW: (37136, 960, 448),
    ROOM_OVERFLOW: (38208, 1280, 640),
    ROOM_MONSTER: (39600, 1120, 576),
    ROOM_CURVE: (40832, 960, 448),
    # The practice stage has a wing past each wall (`STAGE_WING`).
    HALL_STAGE: (6016, 1440 + 2 * 160, 800),
    # 160 wider than its art at the east end: ground past the mine's hole for
    # whoever comes in from the meadow (the hole was 48 from the edge, and
    # an arrival fell straight down it).
    WOODS: (WOODS_X, 2560, 768),
    # Under the woods' east end: its shaft (x 96..160) under their hole.
    MINE: (WOODS_X + 2288 - 96, 1600, 640),
    HANOI: (HALL_X + HANOI_SHAFT[0] - HANOI_SHAFT_BELOW[0], 1600, 768),
    DOWNTOWN: (HALL_X + HANOI_SHAFT[0] - HANOI_SHAFT_BELOW[0] - DOWNTOWN_WIDTH, DOWNTOWN_WIDTH, 768),
    # West of the mine, its floor the mine's.
    ROOTS: (WOODS_X + 2288 - 96 - 1600, 1600, 640),
    # At the west end of the woods, west of the roots.
    CONJECTURES: (WOODS_X, 592, 640),
    MEADOW: (MEADOW_X, MEADOW_W, 768),
    TAKAGI_ASCENT: (TAKAGI_X, TAKAGI_CREST - TAKAGI_WEST, TAKAGI_ZERO_Y + MOUNTAIN_BOTTOM),
    TAKAGI_SADDLE: (SADDLE_X, CANTOR_X - SADDLE_X, TAKAGI_ZERO_Y + MOUNTAIN_BOTTOM),
    CANTOR_GORGE: (CANTOR_X, CANTOR_EAST - CANTOR_SEAM, CANTOR_ZERO_Y + MOUNTAIN_BOTTOM),
}
#: Vertical room positions. Rooms touch at their edge exits.
ROOMS_Y = {
    # The hall's floor (64 over its bottom) is the street's (STREET_Y).
    HALL: ROOMS_AT[STREET][2] - ROOMS_AT[HALL][2],
    # The buildings' insides (doors: anywhere in the world) are under the
    # town, out of the way of the woods east of the summit.
    **{rid: INSIDES_Y for rid in (CAFE, OFFICE, OBSERVATORY, LOBBY, LIFT, BALLROOM,
                                  GUEST_ROOM, GUEST_TWIN, GUEST_SUITE, GIRDLE_APARTMENT,
                                  ROOM_BARBER, ROOM_FURRIER, ROOM_GORAS, ROOM_TWIN_PRIMES, *KNOWN_NUMBERS)},
    FLOOR: INSIDES_Y + (576 - 64) - (448 + 96 - 64),  # the floor's top, as before
    COURTYARD: INSIDES_Y - 128,
    CORRIDOR: INSIDES_Y + (576 - 64) - (448 + 96 - 64),  # the floor's top, as before
    # The woods' floor (y 704) level with the summit (the street's y 560).
    WOODS: 560 - 704,
    # Right under the woods (their floor's foot, y 768 there).
    MINE: 560 - 704 + 768,
    ROOTS: 560 - 704 + 768,
    CONJECTURES: 560 - 704 + 768,
    # Right under the gate hall.
    HANOI: ROOMS_AT[STREET][2],
    DOWNTOWN: ROOMS_AT[STREET][2],
    # Level with the woods, east of them.
    MEADOW: MOUNTAIN_FLOOR_Y - MEADOW_FLOOR,
    TAKAGI_ASCENT: MOUNTAIN_FLOOR_Y - TAKAGI_ZERO_Y,
    TAKAGI_SADDLE: MOUNTAIN_FLOOR_Y - TAKAGI_ZERO_Y,
    CANTOR_GORGE: MOUNTAIN_FLOOR_Y - CANTOR_ZERO_Y,
}

ROOMS_AT.update(haunted_wing.ROOMS_AT)
ROOMS_Y.update(haunted_wing.ROOMS_Y)
ROOMS_AT.update(shifting_wing.ROOMS_AT)
ROOMS_Y.update(shifting_wing.ROOMS_Y)

HOTEL_BACKDROPS = {
    LOBBY: "hotel_reception_depth",
    LIFT: "hotel_reception_depth",
    CORRIDOR: "hotel_corridor_depth",
    FLOOR: "hotel_corridor_depth",
    GUEST_ROOM: "hotel_numbered_depth",
    GUEST_TWIN: "hotel_numbered_depth",
    GUEST_SUITE: "hotel_numbered_depth",
    ROOM_BARBER: "hotel_numbered_depth",
    ROOM_FURRIER: "hotel_numbered_depth",
    ROOM_GORAS: "hotel_numbered_depth",
    ROOM_TWIN_PRIMES: "hotel_numbered_depth",
    **dict.fromkeys(KNOWN_NUMBERS, "hotel_numbered_depth"),
    GIRDLE_APARTMENT: "hotel_numbered_depth",
    COURTYARD: "hotel_garden_depth",
    BALLROOM: "hotel_theatre_depth",
    HALL_STAGE: "hotel_theatre_depth",
    **dict.fromkeys(haunted_wing.ROOMS_AT, "hotel_spectral_depth"),
    **dict.fromkeys(shifting_wing.ROOMS_AT, "hotel_spectral_depth"),
}

#: Pixels of a town prop's frame to one world unit, for a sheet that does not
#: state it (`math_town_facades.PX`, `math_town_terraces.PX`).
PROP_PX = {"math_olive": 4, "math_tessellation_pavilion": 4}


#: What stands on a piece stands at its top. The writing desk's top is under
#: its letter rack.
DESK_TOP, NIGHTSTAND_TOP, KITCHEN_TABLE_TOP = units(78), units(64), units(74)
#: The bottom of a picture over the panels of a room of the hotel.
PICTURE = 120


def prop_px(kind):
    """Pixels of `kind`'s published frame to one world unit."""
    if kind in HEIGHT_CM:
        return body_box(kind)[3] / (HEIGHT_CM[kind] * UNITS_PER_CM)
    from district_scenery import pixels_per_unit

    return pixels_per_unit(kind) or PROP_PX.get(kind, 2)


def solid(name, x, y, w, h):
    return f'( type: "Solid", px: [{x}, {y}], size: [{w}, {h}], fields: ( name: "{name}" ) ),'


def ledge(name, x, y, w):
    return f'( type: "OneWayPlatform", px: [{x}, {y}], size: [{w}, 16], fields: ( name: "{name}" ) ),'


def light(name, x, y, radius, color, intensity):
    """A lamp's light centred on (x, y): what a night street's veil draws
    round it at High and Ultra (`LightSource`; `daylight.rs`)."""
    return (f'( type: "LightSource", px: [{round(x) - 16}, {round(y) - 16}], size: [32, 32], fields: ( '
            f'name: "{name}", radius: {float(radius)}, color: "{color}", intensity: {intensity} ) ),')


#: A lit window's light, and a vault lamp's: warm, a window's softer and
#: shorter than a lamp's.
WINDOW_LIGHT = (64, "#ffcc80", 0.7)
VAULT_LIGHT = (150, "#ffc070", 0.9)


def label(name, x, y, text, w=420):
    return f'( type: "DebugLabel", px: [{x}, {y}], size: [{w}, 24], fields: ( name: "{name}", text: "{text}", category: "Custom" ) ),'


def edge(zone, name, x, y, h, to_room, to_zone, *, scene_art=False, continuous=False):
    presentation = ', presentation: "Continuous"' if continuous else (', presentation: "SceneArt"' if scene_art else "")
    return (f'( type: "LoadingZone", px: [{x}, {y}], size: [16, {h}], fields: ( id: "{zone}", name: "{name}", '
            f'activation: "EdgeExit", target_room: "{to_room}", target_zone: "{to_zone}", bidirectional: true{presentation} ) ),')


def shaft_exit(zone, name, shaft, y, to_room, to_zone):
    x0, x1 = shaft
    return (f'( type: "LoadingZone", px: [{x0}, {y}], size: [{x1 - x0}, {WALL}], fields: ( id: "{zone}", name: "{name}", '
            f'activation: "EdgeExit", target_room: "{to_room}", target_zone: "{to_zone}", bidirectional: true ) ),')


def gate(ring, portal, zone, x, floor, to_room, to_zone, name):
    """A gate ring standing on the floor at `x` (its left edge), its portal
    in it, and the door of the portal (`specs/gate_network/gates.py`)."""
    (_, _, top, _, _, _), _, (_, zx, _, zw, zh, _) = gates.ring("", zone, x, floor, name)
    r = gates.RING
    return [
        f'( type: "Prop", px: [{x}, {top}], size: [{r}, {r}], fields: ( name: "{ring}", kind: "triangle_gate_ring" ) ),',
        f'( type: "Prop", px: [{x}, {top}], size: [{r}, {r}], fields: ( name: "{portal}", kind: "triangle_gate_portal" ) ),',
        (f'( type: "LoadingZone", px: [{zx}, {top}], size: [{zw}, {zh}], fields: ( id: "{zone}", name: "{name}", '
         f'activation: "Door", target_room: "{to_room}", target_zone: "{to_zone}", bidirectional: false, '
         f'presentation: "SceneArt" ) ),'),
    ]


#: The rooms out of town: an NPC on the player's side joins the player's
#: fights there (`RoomMetadata::dangerous`).
DANGEROUS = {"math_zeno_aqueduct", *haunted_wing.ROOMS_AT, *shifting_wing.ROOMS_AT}


def room(rid, entities, label_text, theme=BIOME, *, bg=BG, music=MUSIC, zoom=None, camera_offset=None, practice=False, backdrop=None, paint=()):
    world_x, w, h = ROOMS_AT[rid]
    danger = "\n    dangerous: true," if rid in DANGEROUS else ""
    if practice:
        danger += "\n    practice: true,"
    world_y = ROOMS_Y.get(rid, 0)
    zoomed = f", zoom: {zoom}" if zoom else ""
    offset = f", target_offset_y: {camera_offset}" if camera_offset is not None else ""
    # The room's ladders are painted as it is made (`PAINT`), so the room made
    # alone (`level regenerate`) keeps them.
    painted = paint_text([
        *((layer, value, px, size) for room_id, layer, value, px, size in PAINT if room_id == rid),
        *paint,
    ])
    fixtures = [
        f'( type: "CameraZone", px: [0, 0], size: [{w}, {h}], fields: ( id: "{rid}_camera", name: "{rid}_camera", mode: "Default"{zoomed}{offset} ) ),',
    ]
    if label_text:
        fixtures.append(label(f"{rid}_label", 70, 40, label_text, min(900, w - 140)))
    body = "\n        ".join(entities + fixtures)
    backdrop = backdrop or HOTEL_BACKDROPS.get(rid)
    backdrop_field = f'\n    backdrop: "{backdrop}",' if backdrop else ""
    return f"""// Written by game/ambition_map_assets/ambition_content/generators/math_town/make_specs.py. Change the script, not this file.
(
    id: "{rid}",
    level_id: "{rid}",
    world_x: {world_x},
    world_y: {world_y},
    px_wid: {w},
    px_hei: {h},
    fill_collision: "empty",
    bg_color: "{bg}",
    biome: "{theme}",
    parallax_theme: "{theme}",
    music_track: "{music}",{danger}{backdrop_field}{painted}
    entities: [
        {body}
    ],
    connect_to: [],
)
"""


def wanderer(name, character, x, floor, h=64, dialogue=None, brain="townsfolk_roam"):
    """A townsperson who walks about the room and pays the player no mind,
    and says `dialogue` when spoken to."""
    del name  # An NpcSpawn has no name field; the character is its name.
    talk = f', dialogue_id: "{dialogue}"' if dialogue else ""
    return (f'( type: "NpcSpawn", px: [{x}, {floor - h}], size: [32, {h}], fields: ( '
            f'character_id: "{character}", brain_override: "{brain}"{talk} ) ),')


def line(name, points, boarding="auto"):
    """A walkable line the room's art draws (a stair, a ramp): a hidden
    `SurfaceChain`, one-way, ridden by every body that walks
    (`walkable_lines`). `boarding: "up"` is a stair beside other ground: a
    body steps onto it from that ground only while it holds up."""
    pts = "; ".join(f"{round(x)},{round(y)}" for x, y in points)
    x0, y0 = points[0]
    extra = ', boarding: "up"' if boarding == "up" else ""
    return (f'( type: "SurfaceChain", px: [{round(x0)}, {round(y0) - 16}], size: [16, 16], fields: ( name: "{name}", '
            f'points: "{pts}", closed: false, visual: "none"{extra} ) ),')


def still(name, x, y, w, h):
    """A zero-speed one-way platform with no picture: a tread of the
    cradle's stairs, or its plinth (the cradle prop draws them)."""
    return (f'( type: "MovingPlatform", px: [{x}, {y}], size: [{w}, {h}], fields: ( id: "{name}", name: "{name}", '
            f'speed: 0.0, visual: "none", one_way: true ) ),')


#: The gate cradle (`targets/props/gate_cradle.py`): its size in world units,
#: its plinth, and its stairs. The numbers are the art's.
CRADLE_W, CRADLE_H = 480, 212
PLINTH_W, PLINTH_H = 288, 48
STEP_RUN, STEP_RISE = 8, 4
STEPS = PLINTH_H // STEP_RISE


def cradle(prefix, cx, floor):
    """The cradle centred on `cx`, and the line a body walks over it: up the
    stair at one end, across the plinth, down the stair at the other.
    Returns the entities and the top of the plinth."""
    x0 = cx - CRADLE_W // 2
    p0, p1 = cx - PLINTH_W // 2, cx + PLINTH_W // 2
    top = floor - PLINTH_H
    run = STEPS * STEP_RUN
    e = [f'( type: "Prop", px: [{x0}, {floor - CRADLE_H}], size: [{CRADLE_W}, {CRADLE_H}], fields: ( name: "{prefix} Cradle", kind: "gate_cradle" ) ),',
         line(f"{prefix}_cradle_walk", [(p0 - run, floor), (p0, top), (p1, top), (p1 + run, floor)])]
    return e, top


def gate_hall():
    """The gate hall: a vaulted undercroft at the street's west end, under
    the aqueduct. The gate stands in its cradle in the middle of the floor,
    with stairs up to its plinth; galleries along the walls; the street
    through the east end, floors level; a hole in the floor by the west wall,
    and a ladder down it to the Tower of Hanoi. The Manifest Office's booth,
    the customs desk for axioms, the departures board, a porter's cart,
    polyhedral lamps."""
    rid = HALL
    _, w, h = ROOMS_AT[rid]
    floor = h - 64
    cx = w // 2
    stand, plinth = cradle("math_gate", cx, floor)
    e = [
        # The arrivals hall's furniture (`targets/props/math_hall_props.py`,
        # drawn on this room's numbers): first, so it draws behind the gate.
        # East of the arch only the short lamp: the departures board is under it.
        *[framed(f"hall_lamp_{n}", f"math_{solid_kind}_lamp", x - 64, 48)
          for n, (solid_kind, x) in enumerate((("cube", 200), ("octahedron", 480), ("icosahedron", 930), ("cube", 1235)))],
        *[framed(f"hall_banner_{glyph}", f"math_{glyph}_banner", x - 46, 48) for glyph, x in (("pi", 340), ("infinity", 800), ("sigma", 1070))],
        framed("hall_west", "math_hall_west", 16, 300),
        framed("hall_east", "math_hall_east", 1150, 300),
        solid("floor_west", 0, floor, HANOI_SHAFT[0], 64),
        solid("floor_east", HANOI_SHAFT[1], floor, w - HANOI_SHAFT[1], 64),
        shaft_exit(f"{rid}_down", "down to the Tower of Hanoi", HANOI_SHAFT, h - WALL, HANOI, f"{HANOI}_up"),
        solid("vault", 0, 0, w, 48),
        solid("west_wall", 0, 48, WALL, floor - 48),
        # The east wall, open on the floor to the street.
        solid("east_wall", w - WALL, 48, WALL, floor - 112 - 48),
        edge(f"{rid}_east", "out to Hotel Square", w - WALL, floor - 96, 96, HOTEL_SQUARE, f"{HOTEL_SQUARE}_west"),
        f'( type: "PlayerStart", px: [{cx - 330}, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        *stand,
        *gate(MATH_RING, MATH_PORTAL, MATH_ZONE, cx - gates.RING // 2, plinth, "", "", "the gate"),
        # The ring's terminal, on the floor east of the cradle.
        *gates.as_ron(gates.terminal("Math Gate (Math)", "math_gate_terminal", cx + 260, floor)),
        # Galleries along the walls, and the ledges up to them.
        ledge("west_ledge", 336, floor - 96, 96),
        ledge("west_gallery", 64, floor - 192, 352),
        ledge("east_ledge", w - 432, floor - 96, 96),
        ledge("east_gallery", w - 416, floor - 192, 352),
        wanderer("traveller_trent", "npc_trent", 220, floor, dialogue="trent"),
        wanderer("traveller_walter", "npc_walter", 1180, floor, dialogue="walter"),
        wanderer("porter_beaver", "npc_busy_beaver", 1320, floor, 48, dialogue="busy_beaver"),
        # Over the west gallery, hovering low: the snakes on a Cartesian plane,
        # come through the gate from Mary-O's land (`math.yarn` `hall_cartesian_snakes`).
        f'( type: "NpcSpawn", px: [220, {floor - 192 - 56}], size: [48, 32], fields: ( character_id: "npc_snakes_on_a_cartesian_plane", prompt: "Talk", dialogue_id: "hall_cartesian_snakes", brain_override: "stand_still" ) ),',
        label("hall_sign_gate", cx - 150, floor - 300, "GATE OF THE MATH DIMENSION", 300),
        label("hall_sign_axioms", 64, floor - 236, "Arrivals: please declare all axioms", 380),
        label("hall_sign_infinity", w - 444, floor - 236, "Infinity is not a valid destination", 380),
        label("hall_sign_manifest", 40, floor - 40, "<- Manifest Office (closed for recounting)", 420),
        label("hall_sign_street", w - 286, floor - 136, "Hotel Square and Euclid Street →", 256),
        label("hall_sign_hanoi", HANOI_SHAFT[0] - 40, floor - 136, "Tower of Hanoi ↓", 150),
    ]
    return rid, room(rid, e, "The gate hall of the Math town.", theme="math_undercroft")


def door(zone, name, x, floor, to_room, to_zone, *, scene_art=False, height=96, width=48):
    presentation = ', presentation: "SceneArt"' if scene_art else ""
    return (f'( type: "LoadingZone", px: [{x}, {floor - height}], size: [{width}, {height}], fields: ( id: "{zone}", name: "{name}", '
            f'activation: "Door", target_room: "{to_room}", target_zone: "{to_zone}", bidirectional: true{presentation} ) ),')


def body_box(kind):
    """The body box of `kind`'s published sheet in frame pixels, (x, y, w, h):
    where its art is in its frame (the accepted publication's)."""
    from district_scenery import body_box as published_body_box

    return published_body_box(kind)


def framed(name, kind, fx, fy, *, flip_x=False):
    """Prop `kind` whose FRAME's top left is at (fx, fy): the prop's box is
    the art's body box in the frame. `flip_x` mirrors the art in its box."""
    bx, by, bw, bh = body_box(kind)
    mirrored = ", flip_x: true" if flip_x else ""
    px = prop_px(kind)
    return (f'( type: "Prop", px: [{round(fx + bx / px)}, {round(fy + by / px)}], '
            f'size: [{round(bw / px)}, {round(bh / px)}], fields: ( name: "{name}", kind: "{kind}"{mirrored} ) ),')


def standing(name, kind, x, floor, *, flip_x=False):
    """Prop `kind` with the left of its art at `x` and its art's bottom on
    `floor`. Returns the entity and the top left of its frame."""
    bx, by, bw, bh = body_box(kind)
    px = prop_px(kind)
    fx, fy = x - bx / px, floor - (by + bh) / px
    return framed(name, kind, fx, fy, flip_x=flip_x), (fx, fy)


#: Where each house front's art draws a place to stand, as (x0, x1, y) in
#: frame units (`targets/props/math_town_facades.py`, the house's margin
#: included). The numbers are the art's: change them with it.
HOUSE_WALKS = {
    "math_house_rose": [(21, 197, 22)],
    "math_house_dome": [(90, 144, 172)],
    "math_house_tower": [(40, 128, 220)],
    "math_house_flat": [(21, 127, 24)],
}


#: Door centre and height within each facade frame.
HOUSE_DOORS = {
    "math_house_gable": (24 + 170 - 42, 96),
    "math_house_arcade": (24 + 2.5 * 210 / 4, 96),
    "math_observatory": (24 + 190 / 2, 92),
}

#: The width to the height of the door the game draws (`DOOR_SPRITE_ASPECT`).
DOOR_ASPECT = 126 / 242


#: The windows lit at night in each house front, as the middle of the glass
#: (x, y) in frame units (`math_town_facades.py`, the house's margin
#: included): the lower floors, where people sit in the evening, the cafe
#: all lit, and the observatory's dimmed for the telescope. The numbers are
#: the art's: change them with it.
HOUSE_LIGHTS = {
    "math_house_rose": [(64, 270), (154, 185)],
    "math_house_dome": [(76, 229)],
    "math_house_tower": [(84, 275), (84, 185)],
    "math_house_shop": [(80, 252)],
    "math_house_gable": [(64, 187), (64, 114), (154, 114)],
    "math_house_flat": [(74, 146)],
    "math_house_arcade": [(102.8, 107), (155.2, 107)],
    "math_observatory": [(64, 134), (174, 134)],
}
#: The observatory keeps its windows dim: red light, for eyes on the stars.
OBSERVATORY_LIGHT = (80, "#ff9a70", 0.5)
#: The lit window of a cliff home (`math_town_terraces._cliff_home`), and a
#: passage bay's vault lamp and lit window (`_tunnel_bay`), frame units.
CLIFF_HOME_LIGHTS = {"wide": (75, 38), "narrow": (38, 86)}
BAY_LAMP, BAY_WINDOW = (80, 15), (114, 54)


def facade_door(zone, name, cx, floor, h, to_room, to_zone, *, scene_art=False):
    """Place a loading door at the opening in a facade."""
    w = round(h * DOOR_ASPECT)
    return door(zone, name, round(cx - w / 2), floor, to_room, to_zone,
                width=w, height=h, scene_art=scene_art)


def house(prefix, kind, x, floor):
    """The front of house `kind` with the left of its art at `x`, standing on
    `floor`, and a still one-way platform on each place its art draws to
    stand on."""
    prop, (fx, fy) = standing(prefix, kind, x, floor)
    e = [prop]
    for i, (x0, x1, y) in enumerate(HOUSE_WALKS.get(kind, [])):
        e.append(still(f"{prefix}_walk_{i}", round(fx + x0), round(fy + y), round(x1 - x0), 4))
    glow = OBSERVATORY_LIGHT if kind == "math_observatory" else WINDOW_LIGHT
    for i, (wx, wy) in enumerate(HOUSE_LIGHTS.get(kind, [])):
        e.append(light(f"{prefix}_window_{i}", fx + wx, fy + wy, *glow))
    return e


#: The street room, from the bottom: the street, the first terrace, the
#: second, the summit; each cliff's foot; the passage under the first
#: terrace; the aqueduct's deck.
STREET_Y, T1, T2, SUMMIT = 1280, 1024, 784, 560
CLIFF1, CLIFF2, CLIFF3 = 1760, 2400, 2880
TUNNEL_TOP = STREET_Y - 96
DECK = SUMMIT

GATE_STAIR_X = 56
GATE_STAIR_LEFT, GATE_STAIR_RIGHT = GATE_STAIR_X + 72, GATE_STAIR_X + 452
GATE_STAIR_TOP = STREET_Y - 761
GATE_STAIR_RISE, GATE_STAIR_FLIGHTS = 144, 5
HOTEL_DOOR_X = 754
HOTEL_THRESHOLD_Y = STREET_Y - 24

#: The aqueduct (`math_town_terraces`): a span's width, and which span stands
#: on which ground.
SPAN_W = 160
#: The switchback stair (`math_town_terraces`): the left of its frame, its
#: landing, and where flight 2 leaves the landing. The numbers are the art's:
#: change them with it.
STAIR_X = CLIFF1 - 320
# Flight 2 starts half a tread in: a body as wide as a person can stand on the
# landing beside the parapet and not on flight 2, and go on down flight 1.
LANDING_W, F2_X0 = 64, 320 - 32 * 9 + 16
#: The ladders: (name, x, top, bottom). Painted on the `Climbable` layer.
LADDERS = [
    ("terrace_2", CLIFF2 - 48, T2 - 16, T1),
    ("summit", CLIFF3 - 48, SUMMIT - 16, T2),
]


def foot(x):
    """The ground under `x`: the street, the first terrace or the second."""
    return STREET_Y if x < CLIFF1 else T1 if x < CLIFF2 else T2


def street():
    """The town climbs: the street, a stair to the first terrace, ladders to
    the second and to the summit, and an aqueduct whose deck crosses the whole
    town from the summit. The street goes on under the first terrace in a
    vaulted passage to the aqueduct foundations."""
    rid = STREET
    _, w, h = ROOMS_AT[rid]
    e = [
        solid("street", 0, STREET_Y, w, h - STREET_Y),
        solid("terrace_1", CLIFF1, T1, w - CLIFF1, TUNNEL_TOP - T1),
        solid("terrace_2", CLIFF2, T2, w - CLIFF2, T1 - T2),
        solid("summit", CLIFF3, SUMMIT, w - CLIFF3, T2 - SUMMIT),
        edge(f"{rid}_aqueduct_west", "over Hotel Square", 0, 0, DECK, HOTEL_SQUARE, f"{HOTEL_SQUARE}_deck_east", continuous=True),
        edge(f"{rid}_west", "back to Hotel Square", 0, DECK + 4, STREET_Y - DECK - 4, HOTEL_SQUARE, f"{HOTEL_SQUARE}_east", continuous=True),
        edge(f"{rid}_summit_east", "to Tessellation Commons", w - WALL, 0, SUMMIT, COMMONS, f"{COMMONS}_west", continuous=True),
        solid("passage_end", w - WALL - 48, TUNNEL_TOP, WALL + 48, STREET_Y - TUNNEL_TOP),
        f'( type: "PlayerStart", px: [160, {STREET_Y - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        label("street_sign_hall", 40, STREET_Y - 116, "← Gate Hall", 144),
    ]
    # Furthest back first (the room's scenery draws in the order it is
    # listed): the aqueduct, behind everything.
    for i in range(CLIFF3 // SPAN_W):
        x = i * SPAN_W
        ground = foot(x + 8)
        kind = {STREET_Y: "street", T1: "t1", T2: "t2"}[ground]
        e.append(framed(f"aqueduct_span_{i:02d}", f"math_aqueduct_span_{kind}", x, DECK))
    e.append(still("aqueduct_deck", WALL, DECK, CLIFF3 - WALL, 4))
    # The passage under the first terrace, its mouth and its end wall.
    for i in range((w - CLIFF1) // 160):
        bay_x = CLIFF1 + i * 160
        e.append(framed(f"passage_bay_{i}", "math_tunnel_bay", bay_x, TUNNEL_TOP))
        e.append(light(f"passage_bay_{i}_lamp", bay_x + BAY_LAMP[0], TUNNEL_TOP + BAY_LAMP[1], *VAULT_LIGHT))
        e.append(light(f"passage_bay_{i}_window", bay_x + BAY_WINDOW[0], TUNNEL_TOP + BAY_WINDOW[1], *WINDOW_LIGHT))
    e.append(framed("passage_mouth", "math_tunnel_mouth", CLIFF1 - 16, STREET_Y - 112))
    e.append(framed("passage_end_wall", "math_tunnel_end_wall", w - WALL - 48, TUNNEL_TOP))
    e.append(framed("gate_bluff_stair", "math_gate_bluff_stair", GATE_STAIR_X, GATE_STAIR_TOP))
    for i in range(GATE_STAIR_FLIGHTS):
        bottom = STREET_Y - i * GATE_STAIR_RISE
        left_y, right_y = (bottom - GATE_STAIR_RISE, bottom) if i % 2 == 0 else (bottom, bottom - GATE_STAIR_RISE)
        e.append(line(f"gate_bluff_flight_{i}", [
            (GATE_STAIR_X + 36, left_y), (GATE_STAIR_LEFT, left_y),
            (GATE_STAIR_RIGHT, right_y), (GATE_STAIR_X + 503, right_y),
        ]))
    e.append(label("aqueduct_stair_sign", 484, STREET_Y - 142, "Aqueduct stairs ↑", 180))
    e.append(label("aqueduct_deck_sign", 48, DECK - 126, "← Hotel Square and Zeno’s Aqueduct", 288))
    # Homes in the rock of each cliff.
    for name, kind, x, y in [
        ("rock_home_t1_a", "wide", 1960, T1 + 40),
        ("rock_home_t1_b", "narrow", 2620, T1 + 36),
        ("rock_home_t2_a", "wide", 2470, T2 + 88),
        ("rock_home_t2_b", "narrow", 3010, T2 + 72),
        ("rock_home_summit", "wide", 2960, SUMMIT + 100),
    ]:
        e.append(framed(name, f"math_cliff_home_{kind}", x, y))
        wx, wy = CLIFF_HOME_LIGHTS[kind]
        e.append(light(f"{name}_window", x + wx, y + wy, *WINDOW_LIGHT))
    # The stair: its picture, and two lines: the landing with flight 1 down
    # to the foot of the cliff, and flight 2 up to the terrace. Both are
    # boarded holding up, so the street goes on past the foot of the stair and
    # the landing on down flight 1.
    e.append(framed("switchback_stair", "math_switchback_stair", STAIR_X, T1))
    landing_y = T1 + 128
    # Leave room to turn at the foot. A tall walker cannot start the
    # climb from inside the low passage under the terrace.
    e.append(line("stair_flight_1", [(STAIR_X, landing_y), (STAIR_X + LANDING_W, landing_y),
                                     (CLIFF1 - 64, STREET_Y - 32), (CLIFF1 - 32, STREET_Y)], "up"))
    e.append(line("stair_flight_2", [(STAIR_X + F2_X0, landing_y), (CLIFF1, T1)], "up"))
    # The parapet at the open end of the landing (the art's).
    e.append(solid("stair_parapet", STAIR_X, landing_y - 48, 16, 48))
    # The houses: the street's, then the first terrace's, the surveyor's
    # office on the second, the observatory on the summit.
    # Each entrance has its own door at the facade opening.
    for prefix, kind, x, ground, room_id in [
        ("cafe_house", "math_house_gable", CLIFF1 + 48, T1, CAFE),
        ("surveyors_office", "math_house_arcade", CLIFF2 + 48, T2, OFFICE),
        ("observatory", "math_observatory", CLIFF3 + 52, SUMMIT, OBSERVATORY),
    ]:
        _, (fx, _fy) = standing(prefix, kind, x, ground)
        cx, door_h = HOUSE_DOORS[kind]
        e.append(facade_door(f"{room_id}_street", f"into the {room_id.removeprefix('math_').replace('_', ' ')}", fx + cx, ground, door_h, room_id, f"{room_id}_door"))
    e += [
        *house("rose_house", "math_house_rose", 610, STREET_Y),
        *house("dome_house", "math_house_dome", 833, STREET_Y),
        *house("tower_house", "math_house_tower", 1082, STREET_Y),
        *house("shop_house", "math_house_shop", 1280, STREET_Y),
        *house("cafe_house", "math_house_gable", CLIFF1 + 48, T1),
        *house("narrow_house", "math_house_flat", CLIFF1 + 280, T1),
        *house("surveyors_office", "math_house_arcade", CLIFF2 + 48, T2),
        *house("observatory", "math_observatory", CLIFF3 + 52, SUMMIT),
    ]
    for name, kind, x, ground in [
        ("cypress_shaft", "math_cypress", 48, STREET_Y),
        ("olive_street", "math_olive", 1490, STREET_Y),
        ("olive_terrace", "math_olive", CLIFF1 + 420, T1),
        ("cypress_terrace", "math_cypress", CLIFF1 + 520, T1),
        ("cypress_office", "math_cypress", CLIFF2 + 340, T2),
    ]:
        e.append(standing(name, kind, x, ground)[0])
    # Townsfolk: the Math dimension's own.
    e += [
        wanderer("townsperson_peggy", "npc_peggy", 680, STREET_Y, brain="walks_to_town", dialogue="peggy"),
        entity("DebugLabel", 640, STREET_Y - 1, 1, 1, name="peggy_west", text=""), entity("DebugLabel", 820, STREET_Y - 1, 1, 1, name="peggy_east", text=""),
        wanderer("townsperson_victor", "npc_victor", 1040, STREET_Y, brain="walks_to_town", dialogue="victor"),
        entity("DebugLabel", 1000, STREET_Y - 1, 1, 1, name="victor_west", text=""), entity("DebugLabel", 1230, STREET_Y - 1, 1, 1, name="victor_east", text=""),
        wanderer("townsperson_lovelace", "npc_data_lovelace", 1420, STREET_Y, brain="walks_to_town", dialogue="data_lovelace"),
        entity("DebugLabel", 1300, STREET_Y - 1, 1, 1, name="lovelace_west", text=""), entity("DebugLabel", 1420, STREET_Y - 1, 1, 1, name="lovelace_east", text=""),
        wanderer("townsperson_olivia", "npc_olivia", CLIFF1 + 60, T1, brain="walks_to_town", dialogue="olivia"),
        entity("DebugLabel", 1850, T1 - 1, 1, 1, name="olivia_west", text=""), entity("DebugLabel", 2100, T1 - 1, 1, 1, name="olivia_east", text=""),
        # Canter and Hylbert are at work inside, and Erdish is at the cafe.
        wanderer("townsperson_leib", "npc_leib_knives", CLIFF2 + 120, T2, brain="walks_to_town", dialogue="leib_knives"),
        entity("DebugLabel", 2480, T2 - 1, 1, 1, name="leib_west", text=""), entity("DebugLabel", 2700, T2 - 1, 1, 1, name="leib_east", text=""),
        wanderer("stargazer_hypatia", "npc_hypatia_prime", CLIFF3 + 60, SUMMIT, brain="walks_to_town", dialogue="hypatia_prime"),
        entity("DebugLabel", 2950, SUMMIT - 1, 1, 1, name="hypatia_west", text=""), entity("DebugLabel", 3090, SUMMIT - 1, 1, 1, name="hypatia_east", text=""),
        label("street_sign", 180, STREET_Y - 300, "Euclid Street (the long way round)", 380),
        label("passage_sign", w - 300, TUNNEL_TOP + 12, "Aqueduct foundations", 240),
        label("office_sign", CLIFF2 + 60, T2 - 300, "Surveyor's Office", 240),
        label("observatory_sign", CLIFF3 + 60, SUMMIT - 270, "Observatory", 200),
    ]
    return rid, room(rid, e, "The town of the Math dimension: the street under the terraces.")


def east_district(rid, west, west_zone, east, east_zone):
    """Connect the district's public walk to its two neighbors."""
    _, w, h = ROOMS_AT[rid]
    return [
        solid("district_ground", 0, SUMMIT, w, h - SUMMIT),
        edge(f"{rid}_west", "west along the high road", 0, 0, SUMMIT, west, west_zone, continuous=True),
        edge(f"{rid}_east", "east along the high road", w - WALL, 0, SUMMIT, east, east_zone, continuous=True),
        f'( type: "PlayerStart", px: [130, {SUMMIT - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
    ]


def keeper(who, x, floor, other):
    """A resident of the country, and the two ends of their round (`npc_lives.ron`)."""
    return [
        f'( type: "NpcSpawn", px: [{x - 16}, {floor - 64}], size: [32, 64], fields: ( character_id: "npc_math_{who}", '
        f'brain_override: "keeps_to_its_tasks", prompt: "Talk", dialogue_id: "math_{who}" ) ),',
        *[f'( type: "DebugLabel", px: [{at}, {floor - 1}], size: [1, 1], fields: ( name: "math_{who}_{end}", text: "", category: "Custom" ) ),'
          for end, at in (("post", x), ("round", other))],
    ]


def find(name, reward, x, floor):
    """A chest with its middle at `x`."""
    return f'( type: "ChestSpawn", px: [{x - 38}, {floor - 58}], size: [76, 58], fields: ( name: "{name}", reward: "{reward}" ) ),'


def tessellation_commons():
    """Place cupolas and public walks on the ridge east of Euclid Street."""
    rid = COMMONS
    e = east_district(rid, STREET, f"{STREET}_summit_east", GARDENS, f"{GARDENS}_west")
    e += [
        *house("commons_west_cupola", "math_house_dome", 158, SUMMIT),
        *house("commons_east_cupola", "math_house_dome", 1390, SUMMIT),
        *house("commons_bookstall", "math_house_shop", 1134, SUMMIT),
        framed("commons_west_pavilion", "math_tessellation_pavilion", 386, SUMMIT - 200),
        framed("commons_east_pavilion", "math_tessellation_pavilion", 730, SUMMIT - 200),
        framed("commons_walkway", "math_commons_walkway", 208, SUMMIT - 196),
        line("commons_gallery_walk", [(208, SUMMIT), (386, SUMMIT - 164),
                                      (990, SUMMIT - 164), (1138, SUMMIT)]),
        still("commons_gallery_step_west", 330, SUMMIT - 83, 75, 4),
        still("commons_gallery_step_east", 986, SUMMIT - 83, 80, 4),
        standing("commons_west_olive", "math_olive", 85, SUMMIT)[0],
        standing("commons_east_olive", "math_olive", 1644, SUMMIT)[0],
        *keeper("tess_elation", 1060, SUMMIT, 900),
        find("the piece that fits nowhere", "currency:60", 1510, SUMMIT),
        label("commons_entry_sign", 128, SUMMIT - 162, "Tessellation Commons", 290),
        label("commons_walk_sign", 542, SUMMIT - 192, "The Upper Gallery", 230),
        label("commons_east_sign", 1470, SUMMIT - 108, "Counting Gardens →", 252),
    ]
    return rid, room(rid, e, "Tessellation Commons", zoom=1.0)


def counting_gardens():
    """Set out groups of trees behind a terraced public path."""
    rid = GARDENS
    e = east_district(rid, COMMONS, f"{COMMONS}_east", WOODS, f"{WOODS}_west")
    terraces = [(270, 208, 48), (538, 242, 96), (852, 250, 144), (1184, 360, 96)]
    for number, (x, width, rise) in enumerate(terraces, 1):
        floor = SUMMIT - rise
        e.append(solid(f"garden_bank_{number}", x, floor, width, SUMMIT - floor))
        for tree in range(number):
            left = x + (tree + .5) * width / number - 36
            kind = "math_olive" if number % 2 else "math_cypress"
            e.append(standing(f"garden_tree_{number}_{tree+1}", kind, left, floor)[0])
    e += [
        framed("gardens_west_shelter", "math_tessellation_pavilion", 15, SUMMIT - 200),
        framed("gardens_east_shelter", "math_tessellation_pavilion", 1602, SUMMIT - 200),
        framed("garden_walkway", "math_garden_walkway", 132, SUMMIT - 185),
        line("garden_upper_walk", [(132, SUMMIT), (236, SUMMIT - 56), (426, SUMMIT - 56),
                                  (504, SUMMIT - 105), (728, SUMMIT - 105), (816, SUMMIT - 153),
                                  (1110, SUMMIT - 153), (1198, SUMMIT - 105), (1544, SUMMIT - 105),
                                  (1660, SUMMIT)]),
        *keeper("adam_upp", 480, SUMMIT, 250),
        find("a basket of primes", "currency:53", 1364, SUMMIT - 96),
        label("garden_entry_sign", 42, SUMMIT - 218, "Counting Gardens", 270),
        label("garden_east_sign", 1608, SUMMIT - 220, "Fractal Woods →", 200),
    ]
    return rid, room(rid, e, "Counting Gardens", zoom=1.0)


# ---- Inside the houses ---------------------------------------------------------
#
# Each room is one screen: a tiled floor, plaster walls and a ceiling (theme
# `math_interior`), its furniture as props (`math_town_interiors`), and the door
# back out at its west end. The heights of the walks the art draws are the
# art's (`math_town_interiors.COUNTER_H`, `GALLERY_FLOOR`, `PLATFORM_FLOOR`).
INTERIOR = "math_interior"
INSIDE_FLOOR = 64
INSIDE_CEILING = 32
COUNTER_H, GALLERY_FLOOR, PLATFORM_FLOOR, PIECE_MARGIN = 40, 90, 60, 6


def shell(rid):
    """A room's floor, walls and ceiling, its camera, and its door out at its
    west end. Returns the entities and its floor."""
    _, w, h = ROOMS_AT[rid]
    floor = h - INSIDE_FLOOR
    street_zone = f"{rid}_street"
    return [
        solid("floor", 0, floor, w, INSIDE_FLOOR),
        solid("ceiling", 0, 0, w, INSIDE_CEILING),
        solid("west_wall", 0, INSIDE_CEILING, WALL, floor - INSIDE_CEILING),
        solid("east_wall", w - WALL, INSIDE_CEILING, WALL, floor - INSIDE_CEILING),
        door(f"{rid}_door", "out to the street", 40, floor, STREET, street_zone),
    ], floor


def piece(name, kind, x, bottom, *, flip_x=False):
    """Furniture `kind` with the left of its drawing at `x` and its foot at
    `bottom`: the piece's frame has `PIECE_MARGIN` round the drawing."""
    return standing(name, kind, x, bottom, flip_x=flip_x)[0]


def cafe():
    """The cafe of the first terrace, "The Convergent Series": windows on the
    terrace, the menu, three marble tables, the counter (walked on) with its
    espresso machine, the shelf of jars, lamps. Erdish drinks the coffee;
    Emmy Noether keeps the counter."""
    rid = CAFE
    e, floor = shell(rid)
    _, w, _h = ROOMS_AT[rid]
    counter_x = 620
    e.insert(0, f'( type: "Prop", px: [0, 24], size: [{w}, 368], fields: ( name: "cafe_wall", kind: "math_cafe_wall", draw: "Structure" ) ),')
    e += [
        f'( type: "PlayerStart", px: [96, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        *[piece(f"cafe_lamp_{tag}", "math_cafe_lamp", x, INSIDE_CEILING + 131) for tag, x in (("west", 266), ("middle", 463), ("counter", 610))],
        piece("cafe_window_west", "math_cafe_window", 140, floor - 150),
        piece("cafe_menu", "math_cafe_menu", 330, floor - 190),
        piece("cafe_window_east", "math_cafe_window", 500, floor - 150),
        piece("cafe_shelf", "math_cafe_shelf", 650, floor - 200),
        # A table for two, one for a reader alone, and one whose second chair
        # has been taken to the counter.
        piece("cafe_table_a", "math_cafe_table", 188, floor),
        piece("cafe_chair_a_west", "math_cafe_chair", 163, floor),
        piece("cafe_chair_a_east", "math_cafe_chair", 219, floor, flip_x=True),
        piece("cafe_table_b", "math_cafe_table", 356, floor),
        piece("cafe_chair_b_east", "math_cafe_chair", 388, floor, flip_x=True),
        piece("cafe_table_c", "math_cafe_table", 494, floor),
        piece("cafe_chair_c_west", "math_cafe_chair", 468, floor),
        piece("cafe_chair_c_east", "math_cafe_chair", 545, floor),
        piece("cafe_counter", "math_cafe_counter", counter_x, floor),
        still("cafe_counter_top", counter_x, floor - COUNTER_H, 220, 4),
        wanderer("cafe_erdish", "npc_erdish", 300, floor, dialogue="erdish"),
        wanderer("cafe_noether", "npc_emmy_noether", counter_x + 240, floor, dialogue="emmy_noether_cafe"),
        entity("DebugLabel", counter_x + 240, floor - 24, 1, 1, name="cafe_emmy", text=""),
        # Where the people of the street stand for their hour in the cafe.
        *[entity("DebugLabel", x, floor - 1, 1, 1, name=f"cafe_{who}", text="")
          for who, x in (("peggy", 262), ("victor", 332), ("olivia", 430), ("lovelace", 452), ("leib", 590), ("hypatia", 440))],
    ]
    return rid, room(rid, e, "The Convergent Series: the cafe of the first terrace.", theme=INTERIOR, backdrop="window_terrace")


def surveyors_office():
    """The Surveyor's Office: the great map of the town on the wall, the
    drafting table, the cabinet of drawers, the theodolite, and the gallery
    of rolled maps up its ladder (walked on). Canter works here."""
    rid = OFFICE
    e, floor = shell(rid)
    _, w, _h = ROOMS_AT[rid]
    gallery_x = w - WALL - 380
    gallery_top = floor - 300 + GALLERY_FLOOR
    e += [
        f'( type: "PlayerStart", px: [96, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        piece("office_map", "math_office_map", 130, floor - 120),
        piece("office_map_shelves", "math_office_map_shelves", gallery_x, floor),
        supports(gallery_x + 20, gallery_top - 16, 360, floor - gallery_top + 16),  # the gallery
        still("office_gallery_floor", gallery_x + 20, gallery_top, 380 - 20, 4),
        piece("office_drafting", "math_office_drafting", 470, floor),
        piece("office_cabinet", "math_office_cabinet", 620, floor),
        piece("office_theodolite", "math_office_theodolite", 104, floor),
        wanderer("office_canter", "npc_georg_canter", 420, floor, dialogue="georg_canter"),
        entity("DebugLabel", 580, floor - 1, 1, 1, name="olivia_home", text=""),
        entity("DebugLabel", 700, floor - 1, 1, 1, name="leib_home", text=""),
    ]
    return rid, room(rid, e, "The Surveyor's Office of the second terrace.", theme=INTERIOR)


def observatory():
    """The Observatory on the summit: the dome open on the night, the brass
    telescope on its pier pointing up the slit, the platform up its stair
    (walked on), the star chart and the astronomer's desk; Johannes Kepplar
    at the telescope."""
    rid = OBSERVATORY
    _, w, h = ROOMS_AT[rid]
    floor = h - INSIDE_FLOOR
    dome_h = 260
    e = [
        solid("floor", 0, floor, w, INSIDE_FLOOR),
        solid("west_wall", 0, dome_h, WALL, floor - dome_h),
        solid("east_wall", w - WALL, dome_h, WALL, floor - dome_h),
        door(f"{rid}_door", "out to the summit", 40, floor, STREET, f"{rid}_street"),
        f'( type: "PlayerStart", px: [96, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        piece("obs_dome", "math_obs_dome", 0, 416),
        piece("obs_chart", "math_obs_chart", 110, floor - 150),
        piece("obs_desk", "math_obs_desk", 100, floor),
        piece("obs_telescope", "math_obs_telescope", 250, floor),
    ]
    # The platform at the east wall, and its stair up from the floor: the
    # stair's line, then the platform's.
    platform_w = 420
    px0 = w - WALL - platform_w
    top = floor - 260 + PLATFORM_FLOOR
    stair_top = px0 + round(platform_w * 0.55)
    e += [
        piece("obs_platform", "math_obs_platform", px0, floor),
        line("obs_stair", [(px0 + 6, floor), (stair_top, top), (w - WALL, top)], "up"),
        # Hylbert keeps his hotel's desk now (`hotel_lobby`); Kepplar keeps
        # the telescope (`math.yarn` `observatory_kepplar`).
        f'( type: "NpcSpawn", px: [190, {floor - 64}], size: [32, 64], fields: ( character_id: "npc_math_kepplar", prompt: "Talk", dialogue_id: "observatory_kepplar", brain_override: "stand_still" ) ),',
        entity("DebugLabel", 300, floor - 1, 1, 1, name="hypatia_home", text=""),
    ]
    return rid, room(rid, e, "The Observatory on the summit.", theme=INTERIOR)


# ---- Out of town ---------------------------------------------------------------

#: Zeno's Aqueduct: the town's aqueduct goes on west to its reservoir. Its
#: deck is the street's (y 560); the valley under it is at y 832. Its piers
#: stand half as far apart each time (`ZENO_PIERS`), so the dam is always
#: just a little further: the art is `targets/props/math_zeno_props.py`, drawn
#: on these numbers.
ZENO_FLOOR = 832
ZENO_DAM_X = 1920
ZENO_PIERS = [ZENO_DAM_X + (3200 - ZENO_DAM_X) / 2**k for k in range(9)]
#: The reservoir behind the dam, and The Limit, the island at its far end.
ZENO_WATER_TOP = 624
ZENO_ISLAND = (176, 560, 600)
#: The top lefts of the art's frames (`math_zeno_props.PIECES`).
ZENO_AQUEDUCT_FRAME = (ZENO_DAM_X - 80, DECK - 200)
ZENO_RESERVOIR_FRAME = (0, ZENO_ISLAND[2] - 200)


def zeno_enemy(n, character, x, feet_y, w, h, brain, profile=None):
    extra = f', brain_profile: "{profile}"' if profile else ""
    return (f'( type: "EnemySpawn", px: [{x}, {feet_y - h}], size: [{w}, {h}], fields: ( name: "{ZENO}_{character}_{n}", '
            f'brain: "{brain}", character_id: "{character}", respawn: "OnRoomReenter"{extra} ) ),')


def zeno_aqueduct():
    """Out of town: the aqueduct's deck goes on west from the street to the
    dam of the town's reservoir, over a valley. The piers close up toward the
    dam by halves, and their signs count it: half way, three quarters, seven
    eighths. Mites and slugs live in the valley, an owl on a pier and a mite
    on the deck. Behind the dam the reservoir, and at its far end The Limit,
    an island with a gazebo. A ladder goes from the valley up to the deck."""
    rid = ZENO
    _, w, h = ROOMS_AT[rid]
    g = ZENO_FLOOR
    ix0, ix1, itop = ZENO_ISLAND
    e = [
        framed("zeno_reservoir", "math_zeno_reservoir", *ZENO_RESERVOIR_FRAME),
        framed("zeno_aqueduct", "math_zeno_aqueduct", *ZENO_AQUEDUCT_FRAME),
        solid("valley", ZENO_DAM_X, g, w - ZENO_DAM_X, h - g),
        solid("reservoir_bed", 0, g, ZENO_DAM_X, h - g),
        solid("west_wall", 0, 0, WALL, g),
        solid("east_wall_low", w - WALL, DECK + 16, WALL, g - DECK - 16),
        edge(f"{rid}_east", "along the aqueduct, back to town", w - WALL, 0, DECK, AQUEDUCT_END, f"{AQUEDUCT_END}_west", continuous=True),
        ledge("deck", ZENO_DAM_X, DECK, w - ZENO_DAM_X - WALL),
        f'( type: "PlayerStart", px: [{w - 200}, {DECK - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        solid("dam", ZENO_DAM_X - 64, DECK, 64, g - DECK),
        f'( type: "WaterVolume", px: [{WALL}, {ZENO_WATER_TOP}], size: [{ZENO_DAM_X - 64 - WALL}, {g - ZENO_WATER_TOP}], fields: ( id: "{rid}_reservoir", name: "the reservoir" ) ),',
        solid("the_limit", ix0, itop, ix1 - ix0, g - itop),
        label(f"{rid}_dam_sign", ZENO_DAM_X - 120, DECK - 120, "THE RESERVOIR (arrived, in the limit)", 380),
        label(f"{rid}_limit_sign", (ix0 + ix1) // 2 - 150, itop - 170, "THE LIMIT", 300),
        # Zeno, on the deck between the 7/8 and 3/4 piers: always halfway
        # to the reservoir (`math.yarn` `zeno_halfway`).
        f'( type: "NpcSpawn", px: [{2150 - 16}, {DECK - 64}], size: [32, 64], fields: ( character_id: "npc_math_zeno", '
        f'brain_override: "stand_still", prompt: "Talk", dialogue_id: "zeno_halfway" ) ),',
        # The enemies of the valley and the deck.
        zeno_enemy(1, "npc_dividing_mite", 2320, g, 40, 52, "dividing_mite"),
        zeno_enemy(2, "npc_dividing_mite", 2760, g, 40, 52, "dividing_mite"),
        zeno_enemy(3, "npc_puppy_slug", 2540, g, 28, 44, "combatant", "patroller"),
        zeno_enemy(4, "npc_puppy_slug", 2980, g, 28, 44, "combatant", "patroller"),
        zeno_enemy(5, "npc_exploding_mite", 2420, DECK, 38, 66, "exploding_mite"),
        zeno_enemy(6, "owl", round(ZENO_PIERS[1]) - 18, DECK - 40, 36, 48, "combatant"),
    ]
    # The fraction over each pier, counted from the town.
    for k, x in enumerate(ZENO_PIERS[1:6], start=1):
        e.append(label(f"{rid}_pier_{k}", round(x) - 60, DECK - 70 - 26 * (k % 2), f"{2**k - 1}/{2**k} of the way", 120))
    return rid, room(rid, e, "Zeno's Aqueduct: the reservoir is just a little further.")


# ---- Hylbert's Hotel ------------------------------------------------------------

#: The corridor's doors, every 240 from x 160 (the art's), each with its
#: number over it.
#: The numbered doors of a corridor (x of each middle), west to east.
CORRIDOR_DOORS = [300 + 174 * k for k in range(6)]
#: The stair at a corridor's east end: it climbs STAIR_RISE over STAIR_RUN
#: from STAIR_X0, onto a landing STAIR_TOP wide at the east edge, where the
#: next floor's corridor starts (its west end, at its own floor).
STAIR_RISE, STAIR_RUN, STAIR_TOP = 96, 256, 112
STAIR_X0 = 1600 - STAIR_TOP - STAIR_RUN
#: Over the level part of a corridor, its ceiling is a stair's rise lower
#: than over the stair (the stairwell).
CORRIDOR_SOFFIT = INSIDE_CEILING + STAIR_RISE
#: The height of a corridor's edge zones: a body's, so an arrival through one
#: stands on the floor (an edge arrival is at the zone's middle).
EDGE_H = 48
#: The opening over a corridor's edge zone: room for a body's head.
EDGE_OPENING = 64


#: The lobby's door to the haunted spectral wing: a dark arch between the
#: street door and the ballroom (`math_hotel_props.py` paints it).
LOBBY_SPECTRAL_X, LOBBY_SPECTRAL_W = 980, 56


def floor_tiles(w, floor):
    """A hotel room's floor art: the floor tile repeated across the room
    (`prop_sheets.ron` gives its repeat), drawn in front of bodies like the
    floor it shows."""
    return [district_prop("floor_tile", "math_hotel_floor_tile", 0, floor, w, 64, draw="Enclosure")]


def hotel_lobby():
    """Place the desk and the doors to the wings and the ground floor."""
    rid = LOBBY
    _, w, h = ROOMS_AT[rid]
    floor = h - INSIDE_FLOOR
    e = [
        f'( type: "Prop", px: [16, {INSIDE_CEILING}], size: [{w - 32}, {floor - INSIDE_CEILING}], fields: ( name: "hotel_lobby_room", kind: "math_hotel_lobby_room" ) ),',
        solid("floor", 0, floor, w, INSIDE_FLOOR),
        *floor_tiles(w, floor),
        solid("ceiling", 0, 0, w, INSIDE_CEILING),
        solid("west_wall", 0, INSIDE_CEILING, WALL, floor - INSIDE_CEILING),
        solid("east_wall", w - WALL, INSIDE_CEILING, WALL, floor - 96 - INSIDE_CEILING - 16),
        door(f"{rid}_door", "out to Hotel Square", 40, floor, HOTEL_SQUARE, f"{rid}_street", height=114),
        edge(f"{rid}_east", "to rooms 1 to 6", w - WALL, floor - EDGE_H, EDGE_H, HOTEL_GROUND_FLOOR, "corridor_west", continuous=True),
        pad(f"{rid}_staff", "staff door", 876, floor - 120, 60, 120, "Door",
            presentation="SceneArt"),
        door(f"{rid}_spectral", "into the haunted spectral wing", LOBBY_SPECTRAL_X, floor,
             haunted_wing.LANDING, f"{haunted_wing.LANDING}_entry", width=LOBBY_SPECTRAL_W, height=126, scene_art=True),
        door(f"{rid}_ballroom", "to the ballroom", 280, floor, BALLROOM, f"{BALLROOM}_door", width=88, height=120),
        f'( type: "PlayerStart", px: [120, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        still("hotel_desk_top", 520, floor - 48, 240, 4),
        piece("hotel_lobby_chair", "math_hotel_chair", 400, floor),
        wanderer("hotel_hylbert", "npc_davy_hylbert", 640, floor, dialogue="davy_hylbert"),
        entity("DebugLabel", 470, floor - 1, 1, 1, name="peggy_home", text=""),
        entity("DebugLabel", 830, floor - 1, 1, 1, name="victor_home", text=""),
        entity("DebugLabel", 1120, floor - 1, 1, 1, name="lovelace_home", text=""),
        (f'( type: "NpcSpawn", px: [224, {floor - 64}], size: [32, 64], fields: ( character_id: "npc_hotel_bellhop", '
         'prompt: "Talk", dialogue_id: "hotel_bellhop" ) ),'),
        # The register on the desk: how the hotel numbers a guest who asked
        # for a formula instead of a number (Girdle's: the Gödel number of
        # his formula, symbol codes as prime powers).
        # The UI font has no ∃, so the register writes E for it.
        label("hotel_register", 470, floor - 250, "REGISTER  □=1 E=2 x=3 G=4 (=5 )=6  ·  primes 2 3 5 7 11 13 17", 360),
        label("hotel_register_girdle", 470, floor - 222, "Girdle: room □ E x G ( x ), one prime a symbol", 360),
        # The guest directory: who lives where, and how to get there.
        f'( type: "Prop", px: [180, 150], size: [260, 180], fields: ( name: "hotel_directory", kind: "math_hotel_directory" ) ),',
        label("hotel_directory_barber", 196, 196, "3 · the paradox barber", 230),
        label("hotel_directory_furrier", 196, 224, "4 · Joseph Furrier", 230),
        label("hotel_directory_goras", 196, 252, "6 · Python Goras", 230),
        label("hotel_directory_girdle", 196, 280, "Girdle · ask at the desk", 230),
        label("hotel_directory_way", 196, 308, "Floor 0 and lift →", 230),
    ]
    return rid, room(rid, e, None, theme=INTERIOR)


def pad(zone, name, x, y, w, h, activation, *, presentation=None, skin=None):
    """A zone with no authored target: the game states where it leads
    (`ambition_content::hotel::source`)."""
    look = f', presentation: "{presentation}"' if presentation else ""
    if skin:
        look += f', door_skin: "{skin}"'
    return (f'( type: "LoadingZone", px: [{x}, {y}], size: [{w}, {h}], fields: ( id: "{zone}", name: "{name}", '
            f'activation: "{activation}"{look} ) ),')


#: A floor's lift doors, near the west end of its corridor (x, width), past
#: the way in from the floor below.
LIFT_LANDING_X, LIFT_LANDING_W = 120, 88


def lift_doors(name, zone_x, floor):
    """The lift's doors over a lift door zone (88 wide at `zone_x`): brass,
    with the floor indicator over them. The game shows them open or shut as
    the lift's state says (`ambition_content::presentation::hotel_lift`)."""
    return (f'( type: "Prop", px: [{zone_x - 16}, {floor - 200}], size: [120, 200], '
            f'fields: ( name: "{name}", kind: "math_hotel_lift_doors" ) ),')


def call_button(name, x, floor):
    """A landing's call button beside its lift doors, at hand height: the
    game lights it while the landing has a call."""
    return (f'( type: "Prop", px: [{x}, {floor - 112}], size: [24, 40], '
            f'fields: ( name: "{name}", kind: "math_hotel_call_button" ) ),')


def corridor_shell(rid, *, ground):
    """A floor's corridor: the art, its floor, walls and ceiling, its six
    numbered doors (drawn) with their signs, the floor's sign (the game
    writes it), and the stair at its east end. Its west end is the way in
    from the floor below (floor 0's: from the lobby); its east end, at the
    top of the stair, the way on to the floor above. The lift landing is
    near the west end of each floor. On the last floor in budget the
    game walls the way east up (`ambition_content::hotel::source`)."""
    _, w, h = ROOMS_AT[rid]
    floor = h - INSIDE_FLOOR - STAIR_RISE
    top = floor - STAIR_RISE
    stair_x1 = STAIR_X0 + STAIR_RUN
    e = [
        f'( type: "Prop", px: [0, {INSIDE_CEILING}], size: [{w}, {floor - INSIDE_CEILING}], fields: ( name: "hotel_corridor_room", kind: "math_hotel_corridor_room" ) ),',
        solid("floor", 0, floor, w, INSIDE_FLOOR + STAIR_RISE),
        f'( type: "Prop", px: [0, {floor}], size: [{w}, {INSIDE_FLOOR + STAIR_RISE}], fields: ( name: "hotel_corridor_floor", kind: "math_hotel_corridor_floor", draw: "Enclosure" ) ),',
        solid("ceiling", 0, 0, w, INSIDE_CEILING),
        solid("soffit", 0, INSIDE_CEILING, STAIR_X0, CORRIDOR_SOFFIT - INSIDE_CEILING),
        # The stair: a walkable line from the corridor's floor to the
        # landing, and the landing (solid to the floor under it).
        line("corridor_stair", [(STAIR_X0, floor), (stair_x1, top)]),
        # Under the stair: solid steps 16 under its line (a walker's box
        # never touches them), so nothing gets beneath the stair: the gaps
        # (at most 12 + 16) are lower than a body.
        *[solid(f"under_stair_{k}", STAIR_X0 + 32 * k, floor - 12 * k + 16, 32, 12 * k - 16)
          for k in range(2, STAIR_RUN // 32)],
        solid("stair_landing", stair_x1, top, w - stair_x1, floor - top),
        solid("east_wall", w - WALL, INSIDE_CEILING, WALL, top - 96 - INSIDE_CEILING),
        solid("east_lintel", w - WALL, top - 96, WALL, 96 - EDGE_OPENING),
        # Edge zones a body tall: an arrival through one stands on the floor.
        pad("corridor_east", "up the stair to the next floor", w - 16, top - EDGE_H, 16, EDGE_H, "EdgeExit", presentation="Continuous"),
        solid("west_wall", 0, CORRIDOR_SOFFIT, WALL, floor - EDGE_OPENING - CORRIDOR_SOFFIT),
        label("corridor_sign", w // 2 - 250, CORRIDOR_SOFFIT + 20, "Floor n · rooms 6n+1 to 6n+6", 300),
        # Where each end of the corridor leads (the game writes the floors).
        label("stair_up_sign", w - 200, top - 196, "Floor n+1 ▲", 180),
        label("stair_down_sign", 2, floor - 150, "▼ Floor n−1", 100),
        f'( type: "PlayerStart", px: [{LIFT_LANDING_X + LIFT_LANDING_W + 40}, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        pad("lift_landing", "into the lift", LIFT_LANDING_X, floor - 156, LIFT_LANDING_W, 156, "Door",
            presentation="SceneArt"),
        lift_doors("landing_lift_doors", LIFT_LANDING_X, floor),
        call_button("landing_call_button", LIFT_LANDING_X + LIFT_LANDING_W + 8, floor),
    ]
    if ground:
        e += [pad("corridor_west", "back to the lobby", 0, floor - EDGE_H, 16, EDGE_H, "EdgeExit", presentation="Continuous")]
    else:
        e += [pad("corridor_west", "down the stair to the floor below", 0, floor - EDGE_H, 16, EDGE_H, "EdgeExit",
                  presentation="Continuous")]
    for k, x in enumerate(CORRIDOR_DOORS):
        # A drawn door: the corridor art paints none at the numbered doors.
        e.append(pad(f"guest_door_{k}", "a guest room", x - 24, floor - 126, 48, 126, "Door",
                     presentation="SceneLabel", skin="math_interior"))
        e.append(label(f"guest_door_sign_{k}", x - 60, floor - 176, "n" if k == 0 else f"n+{k}", 120))
    # Housekeeping, between the last two doors: the game keeps them on the
    # floors it chooses by number (`ambition_content::hotel::source`).
    cart_x = (CORRIDOR_DOORS[4] + CORRIDOR_DOORS[5]) // 2 - 62
    e.append(piece("housekeeping_cart", "math_hotel_housekeeping_cart", cart_x, floor))
    e.append(f'( type: "NpcSpawn", px: [{cart_x + 50}, {floor - 64}], size: [32, 64], fields: ( character_id: "npc_hotel_housekeeper", '
             f'brain_override: "stand_still", prompt: "Talk", dialogue_id: "hotel_housekeeper" ) ),')
    # The guest who can not find room 404, at its door (the second of its
    # floor): the game keeps them on that floor only.
    if not ground:
        e.append(guest("npc_hotel_guest_tourist", "hotel_lost_at_404", CORRIDOR_DOORS[1] + 56, floor))
    return e, floor


def hotel_corridor():
    """Floor 0's corridor, off the lobby: rooms 1 to 6 (the named guests
    are in theirs: rooms 3, 4 and 6) and the service trolley. Its west end
    is the lobby; its stair climbs to floor 1."""
    rid = CORRIDOR
    e, floor = corridor_shell(rid, ground=True)
    e += [framed("hotel_service_trolley", "math_hotel_trolley", CORRIDOR_DOORS[2] + 42, floor - 49)]
    return rid, room(rid, e, "Hylbert's Hotel: floor 0. There is always one more room.", theme=INTERIOR)


def hotel_floor():
    """Every other floor's corridor (a template): the way in from the floor
    below, the lift's landing, six numbered doors and the stair up."""
    rid = FLOOR
    e, _floor = corridor_shell(rid, ground=False)
    return rid, room(rid, e, "Hylbert's Hotel: a floor. There is always one more room.", theme=INTERIOR)


#: The wallpapers of the guest rooms (`math_hotel_furniture.py`).
PAPERS = ("claret", "green", "blue")


def pick(group, variant, kind, x, bottom, k=0):
    """Furniture `kind` that is one variant of a room's `group`: the game
    keeps one variant of each group, chosen by the room's number
    (`ambition_content::hotel::source` `furnish`). Every prop of the chosen
    variant stays; the other variants' props go."""
    return piece(f"pick.{group}.{variant}.{k}", kind, x, bottom)


WALL_Z = -64
#: The court behind the guest rooms' arches, well back, so that it moves
#: behind the glass as the camera passes.
COURT_VIEW_Z = -420
COURT_VIEW = (640, 360)
#: The arch in each tile of a guest room's wall: its middle, one per 320.
ARCH_PERIOD, ARCH_MIDDLE = 320, 160
FLOOR_FRONT_Z = 3
COURTYARD_TREE_Z = -32
FLOOR_TILE_WIDTH = 320


def scenery_card(name, kind, x, y, w, h, depth, **fields):
    return entity("SceneryCard", x, y, w, h, id=name, kind=kind, depth=float(depth), **fields)


def tiled_card(name, kind, x, y, width, height, depth, period, **fields):
    """Repeat from the room origin and clip to the requested width."""
    left = x // period * period
    tiles = (x + width - left + period - 1) // period
    span = tiles * period
    clip = f"{(x - left) / span:.8f},0,{(x + width - left) / span:.8f},1"
    return scenery_card(name, kind, left, y, span, height, depth, repeat_x=tiles, clip=clip, **fields)


def recessed_wall(name, kind, width, top, floor, period):
    """Extend the wall past the sides and under the floor joint."""
    bleed = -WALL_Z
    return tiled_card(name, kind, -bleed, top, width + 2 * bleed, floor - top,
                      WALL_Z, period, skirt=float(bleed), foot=0.99)


def wing_section(floor):
    """The length of the wall's picture: 9/4 of the height it is drawn at."""
    return round(floor * 9 / 4)


def wing_wall(rid, width, floor):
    """The spectral wing's wall: a section of four bays, one window in it."""
    return recessed_wall(f"{rid}_wall", "hylbert_wallpaper_panel", width, 0, floor, wing_section(floor))


def on_wall(name, kind, x, y, w, h):
    """A prop that belongs to a recessed wall. It stands in the wall, not on
    the play plane, so the camera moves the two as one."""
    return (f'( type: "Prop", px: [{x}, {y}], size: [{w}, {h}], '
            f'fields: ( name: "{name}", kind: "{kind}", scenery_depth: {float(WALL_Z + 1)} ) ),')


def wing_door(zone, x, floor):
    """The painted door for the zone 48 wide at `x`."""
    return on_wall(f"{zone}_art", "hylbert_room_door", x - 12, floor - 126, 72, 126)


def wing_sconces(rid, width, floor):
    """A sconce on each pilaster: they stand between the bays of the wall."""
    bay = wing_section(floor) / 4
    return [on_wall(f"{rid}_sconce_{k}", "hylbert_wall_sconce", round(k * bay) - 18, floor - 200, 36, 54)
            for k in range(1, int((width - 60) / bay) + 1)]


def recessed_floor(rid, name, kind, width, floor):
    """Join the floor face to the wall with a horizontal card."""
    bleed = -WALL_Z
    return [
        entity("Solid", 0, floor, width, INSIDE_FLOOR, name="floor", color="#00000000"),
        district_prop(name, kind, 0, floor, width, INSIDE_FLOOR,
                      draw="Enclosure", scenery_depth=float(FLOOR_FRONT_Z)),
        tiled_card(f"{rid}_floor_surface", kind, -bleed, floor, width + 2 * bleed, FLOOR_FRONT_Z - WALL_Z,
                   FLOOR_FRONT_Z, FLOOR_TILE_WIDTH, plane="xz"),
    ]


def walls(rid, w, floor, paper):
    """A guest room's walls, ceiling to floor: the paper `paper`, or (None)
    every paper as a variant of the group `paper`."""
    def wall(name, paper):
        return recessed_wall(name, f"math_hotel_wall_{paper}", w, 0, floor, 320)
    if paper:
        return [wall(f"{rid}_wall", paper)]
    return [wall(f"pick.paper.{paper}.{rid}", paper) for paper in PAPERS]


def night_court(rid, w, floor):
    """The hotel's own wings by night, behind every arch of the room."""
    tile_w, tile_h = COURT_VIEW
    return tiled_card(f"{rid}_court", "math_hotel_night_court", -tile_w, floor - tile_h - 60, w + 2 * tile_w, tile_h,
                      COURT_VIEW_Z, tile_w)


def curtains(name, arch, floor):
    """Curtains on the wall's arch number `arch`, counted from the west."""
    return piece(name, "math_hotel_window", ARCH_MIDDLE + ARCH_PERIOD * arch - 68, floor - 178)


def guest_shell(rid, paper=None):
    """A guest room (a template): its walls (`paper`, or a choice of every
    paper), floor and ceiling, its door back to the corridor at its west
    end, and its number over the door."""
    _, w, h = ROOMS_AT[rid]
    floor = h - INSIDE_FLOOR
    return [
        night_court(rid, w, floor),
        *walls(rid, w, floor, paper),
        *recessed_floor(rid, "floor_tile", "math_hotel_floor_tile", w, floor),
        solid("ceiling", 0, 0, w, INSIDE_CEILING),
        solid("west_wall", 0, INSIDE_CEILING, WALL, floor - INSIDE_CEILING),
        solid("east_wall", w - WALL, INSIDE_CEILING, WALL, floor - INSIDE_CEILING),
        pad("guest_room_door", "to the corridor", 40, floor - 126, 48, 126, "Door",
            presentation="SceneLabel", skin="math_interior"),
        # The room's number and its card, over the door, clear of the
        # furniture beside it (which is under them).
        label("guest_room_sign", 0, floor - 236, "Room n", 128),
        f'( type: "PlayerStart", px: [120, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
    ], floor


def apple(name, x, floor_y):
    """An apple to pick up: the room's own, kept in the save once taken."""
    return (f'( type: "GroundItem", px: [{x}, {floor_y - 16}], size: [14, 16], fields: ( id: "{name}", '
            f'name: "an apple", held_item: "apple" ) ),')


def occupant(x, floor):
    """An ordinary room's occupancy (the game chooses it from the room's
    number): the guest's luggage (a suitcase on its rack, or a trunk), which
    the game takes away from a vacant room, and the card on the door side
    that says which. No named person is in an ordinary room: each named
    guest has one room."""
    return [pick("luggage", "rack", "math_hotel_luggage", x, floor),
            pick("luggage", "trunk", "math_hotel_trunk", x - 6, floor),
            label("guest_room_state", 0, floor - 212, "Do not disturb", 128)]


#: The hotel's guests (`character_catalog.ron`, tag `hotel_guest`): a pool.
#: Each occupied guest room keeps one of them, chosen by its number
#: (`ambition_content::hotel::source` `furnish`); a vacant room keeps none.
GUEST_POOL = ("traveller", "tourist", "delegate", "night_owl", "card_player", "insomniac", "gentleman_horse", "homing_pigeon")


def guest_pool(x, floor):
    """Every guest of the pool at `x`: the game keeps at most one."""
    return [(f'( type: "NpcSpawn", px: [{x}, {floor - 64}], size: [32, 64], fields: ( character_id: "npc_hotel_guest_{k}", '
             f'prompt: "Talk", dialogue_id: "hotel_guest_{k}" ) ),') for k in GUEST_POOL]

def bedside(x, floor, name):
    """A nightstand at `x` with its lamp and an apple on it."""
    top = floor - NIGHTSTAND_TOP
    return [piece(f"{name}_nightstand", "math_hotel_nightstand", x, floor),
            piece(f"{name}_lamp", "math_hotel_table_lamp", x + 1, top),
            apple(f"{name}_apple", x + 15, top)]


def west_and_art(floor):
    """The groups every ordinary room has by its door: a wardrobe or a
    washstand, and over the writing place a painting (one of three)."""
    return [
        pick("west", "wardrobe", "math_hotel_wardrobe", 112, floor),
        pick("west", "washstand", "math_hotel_washstand", 118, floor),
        pick("art", "harbour", "math_hotel_painting_harbour", 262, floor - PICTURE),
        pick("art", "hylbert", "math_hotel_painting_hylbert", 272, floor - PICTURE),
        pick("art", "proof", "math_hotel_painting_proof", 268, floor - PICTURE),
    ]


def seat(x, floor):
    """The group `seat` at `x`: a writing desk with its telephone and chair,
    or an armchair and a standard lamp."""
    return [
        pick("seat", "desk", "math_hotel_writing_desk", x, floor),
        pick("seat", "desk", "math_hotel_telephone", x + 70, floor - DESK_TOP, k=2),
        pick("seat", "desk", "math_hotel_desk_chair", x + 40, floor, k=1),
        pick("seat", "armchair", "math_hotel_armchair", x + 10, floor),
        pick("seat", "armchair", "math_hotel_floor_lamp", x + 68, floor, k=1),
    ]


def guest_room():
    """An ordinary guest room (a template): by the door a wardrobe or a
    washstand; a desk or an armchair under a painting; a nightstand; a
    double bed (claret or green); a window over the radiator; the guest's
    luggage. The game chooses each group's variant by the room's number."""
    rid = GUEST_ROOM
    e, floor = guest_shell(rid)
    e += [
        *west_and_art(floor),
        *seat(250, floor),
        *bedside(436, floor, "guest"),
        pick("bed", "claret", "math_hotel_bed_double_claret", 472, floor),
        pick("bed", "green", "math_hotel_bed_double_green", 472, floor),
        curtains("guest_window", 2, floor),
        piece("guest_radiator", "math_hotel_radiator", 761, floor),
        *occupant(850, floor),
        *guest_pool(380, floor),
    ]
    return rid, room(rid, e, None, theme=INTERIOR)


def guest_room_twin():
    """A twin room (a template): two single beds (blue or cream) with a
    nightstand between them, a painting between the arches, a desk or an armchair,
    the guest's luggage."""
    rid = GUEST_TWIN
    e, floor = guest_shell(rid)
    e += [
        pick("west", "wardrobe", "math_hotel_wardrobe", 112, floor),
        pick("west", "washstand", "math_hotel_washstand", 118, floor),
        pick("bed", "blue", "math_hotel_bed_single_blue", 278, floor),
        pick("bed", "blue", "math_hotel_bed_single_blue", 446, floor, k=1),
        pick("bed", "cream", "math_hotel_bed_single_cream", 278, floor),
        pick("bed", "cream", "math_hotel_bed_single_cream", 446, floor, k=1),
        *bedside(400, floor, "twin"),
        pick("art", "harbour", "math_hotel_painting_harbour", 284, floor - PICTURE),
        pick("art", "hylbert", "math_hotel_painting_hylbert", 294, floor - PICTURE),
        pick("art", "proof", "math_hotel_painting_proof", 290, floor - PICTURE),
        *seat(660, floor),
        *occupant(850, floor),
        *guest_pool(560, floor),
    ]
    return rid, room(rid, e, None, theme=INTERIOR)


def guest_suite():
    """A suite (a template, for a perfect square): a sitting room (a window
    over the radiator, an armchair, a desk, a portrait of the proprietor),
    the dressing corner, and the bedroom beyond (a double bed, claret or
    green)."""
    rid = GUEST_SUITE
    e, floor = guest_shell(rid)
    e += [
        curtains("suite_window", 0, floor),
        piece("suite_radiator", "math_hotel_radiator", 121, floor),
        piece("suite_armchair", "math_hotel_armchair", 320, floor),
        piece("suite_lamp", "math_hotel_floor_lamp", 382, floor),
        piece("suite_desk", "math_hotel_writing_desk", 480, floor),
        piece("suite_telephone", "math_hotel_telephone", 550, floor - DESK_TOP),
        piece("suite_chair", "math_hotel_desk_chair", 520, floor),
        piece("suite_portrait", "math_hotel_painting_hylbert", 506, floor - PICTURE),
        piece("suite_wardrobe", "math_hotel_wardrobe", 700, floor),
        piece("suite_washstand", "math_hotel_washstand", 790, floor),
        *bedside(940, floor, "suite"),
        pick("bed", "claret", "math_hotel_bed_double_claret", 976, floor),
        pick("bed", "green", "math_hotel_bed_double_green", 976, floor),
        piece("suite_bedside_east", "math_hotel_nightstand", 1120, floor),
        piece("suite_bedside_east_lamp", "math_hotel_table_lamp", 1121, floor - NIGHTSTAND_TOP),
        piece("suite_painting", "math_hotel_painting_harbour", 1010, floor - PICTURE),
        piece("suite_trunk", "math_hotel_trunk", 1300, floor),
        label("suite_sign", 222, 80, "A SQUARE SUITE: n = k × k", 196),
    ]
    return rid, room(rid, e, None, theme=INTERIOR)


def resident_room(rid, character, dialogue, paper, pieces):
    """A named guest's room on floor 0 (a template the game puts at that
    guest's number): the guest, at home, on the paper `paper`, and the
    room's furniture, (name, kind, x) on the floor or (name, kind, x, bottom)."""
    e, floor = guest_shell(rid, paper)
    for name, kind, x, *bottom in pieces:
        e.append(piece(name, kind, x, floor - (bottom[0] if bottom else 0)))
    e.append(apple(f"{rid}_apple", 400, floor))
    e.append(f'( type: "NpcSpawn", px: [480, {floor - 64}], size: [32, 64], fields: ( character_id: "{character}", '
             f'brain_override: "stand_still", prompt: "Talk", dialogue_id: "{dialogue}" ) ),')
    return rid, room(rid, e, None, theme=INTERIOR)


def room_barber():
    """Room 3: the paradox barber, who shaves every guest who does not
    shave himself: his washstand and its mirror, the chair he shaves in."""
    return resident_room(ROOM_BARBER, "npc_paradox_barber", "hotel_paradox_barber", "claret",
                         [("barber_lamp", "math_hotel_floor_lamp", 300), ("barber_washstand", "math_hotel_washstand", 590),
                          ("barber_chair", "math_hotel_armchair", 690), ("barber_radiator", "math_hotel_radiator", 830)])


def room_furrier():
    """Room 4: Joseph Furrier: his wardrobe of furs, his bed, a painting of
    the waves."""
    return resident_room(ROOM_FURRIER, "npc_joseph_furrier", "hotel_joseph_furrier", "green",
                         [("furrier_wardrobe", "math_hotel_wardrobe", 180), ("furrier_trunk", "math_hotel_trunk", 300),
                          ("furrier_nightstand", "math_hotel_nightstand", 590), ("furrier_lamp", "math_hotel_table_lamp", 591, NIGHTSTAND_TOP),
                          ("furrier_bed", "math_hotel_bed_double_claret", 626),
                          ("furrier_painting", "math_hotel_painting_harbour", 660, PICTURE)])


def room_goras():
    """Room 6: Python Goras: his writing desk and its proofs, a window over
    the radiator."""
    return resident_room(ROOM_GORAS, "npc_python_goras", "hotel_python_goras", "blue",
                         [("goras_desk", "math_hotel_writing_desk", 250), ("goras_chair", "math_hotel_desk_chair", 292),
                          ("goras_proof", "math_hotel_painting_proof", 276, PICTURE), ("goras_lamp", "math_hotel_floor_lamp", 640),
                          ("goras_window", "math_hotel_window", 732, 178), ("goras_radiator", "math_hotel_radiator", 761)])


def room_twin_primes():
    """Room 8675309: The Twin Primes, who play all day and all night
    (`npc_lives.ron`, `twin_primes_room`). The beds are against the walls, the
    telephone does not stop ringing, and somebody wrote on the wallpaper."""
    rid = ROOM_TWIN_PRIMES
    e, floor = guest_shell(rid, "green")
    mark = lambda name, x: entity("DebugLabel", x, floor - 1, 1, 1, name=name, text="")
    e += [
        piece("twin_desk", "math_hotel_writing_desk", 150, floor),
        piece("twin_telephone", "math_hotel_telephone", 220, floor - DESK_TOP),
        label("twin_wall_note", 292, floor - 176, "For a good prime, call 8675309", 210),
        piece("twin_lamp_west", "math_hotel_floor_lamp", 350, floor),
        entity("Prop", 530, floor - 64, 76, 64, name="twin_stage_drums", kind="twin_primes_drum_kit", draw="Structure"),
        mark("twin_stage_arrival", 450),
        mark("twin_stage_bass", 496),
        mark("twin_stage_guitar", 668),
        entity("GroundItem", 471, floor - 14, 48, 14, name="Terry's bass", id="twin_loose_bass", held_item="twin_bass"),
        entity("GroundItem", 648, floor - 14, 40, 14, name="Perry's guitar", id="twin_loose_guitar", held_item="twin_guitar"),
        piece("twin_lamp_east", "math_hotel_floor_lamp", 724, floor),
        piece("twin_bed", "math_hotel_bed_single_blue", 772, floor),
        apple(f"{rid}_apple", 200, floor - DESK_TOP),
    ]
    for who, x in (("connie_composite", 560), ("terry_prime", 496), ("perry_prime", 668)):
        e += [mark(f"twin_{who}_rest", x),
              f'( type: "NpcSpawn", px: [{x - 16}, {floor - 64}], size: [32, 64], fields: ( character_id: "npc_twin_{who}", '
              f'brain_override: "keeps_to_its_tasks", prompt: "Talk", dialogue_id: "hotel_twin_{who}" ) ),']
    return rid, room(rid, e, None, theme=INTERIOR)


def guest(character, dialogue, x, floor, **fields):
    """A guest who stands with the middle at `x`."""
    return entity("NpcSpawn", x - 16, floor - 64, 32, 64, character_id=character, brain_override="stand_still",
                  prompt="Talk", dialogue_id=dialogue, **fields)


def room_hitchhiker():
    """Room 42: a man in a dressing gown who has his towel."""
    e, floor = guest_shell(ROOM_HITCHHIKER, "blue")
    e += [*bedside(560, floor, "hitchhiker"), piece("hitchhiker_bed", "math_hotel_bed_single_cream", 598, floor),
          piece("hitchhiker_luggage", "math_hotel_luggage", 250, floor),
          guest("npc_hotel_hitchhiker", "hotel_room_42", 430, floor)]
    return ROOM_HITCHHIKER, room(ROOM_HITCHHIKER, e, None, theme=INTERIOR)


def room_grotendeck():
    """Room 57: Herman While, who printed that 57 is prime, and Alexander
    Grotendeck, of whom it is only said (Jon, 2026-12-23)."""
    e, floor = guest_shell(ROOM_GROTENDECK, "claret")
    e += [piece("grotendeck_desk", "math_hotel_writing_desk", 250, floor), piece("grotendeck_chair", "math_hotel_desk_chair", 292, floor),
          piece("grotendeck_proof", "math_hotel_painting_proof", 276, floor - PICTURE), piece("grotendeck_trunk", "math_hotel_trunk", 640, floor),
          piece("grotendeck_lamp", "math_hotel_floor_lamp", 720, floor), guest("npc_hotel_grotendeck", "hotel_room_57", 470, floor, facing="Right"),
          guest("npc_hotel_herman_while", "hotel_room_57_while", 556, floor, facing="Left")]
    return ROOM_GROTENDECK, room(ROOM_GROTENDECK, e, None, theme=INTERIOR)


def room_rat():
    """Room 101: a chair, and a rat."""
    e, floor = guest_shell(ROOM_RAT, "green")
    e += [piece("rat_chair", "math_hotel_desk_chair", 460, floor), guest("giant_rat", "hotel_room_101", 640, floor, facing="Left")]
    return ROOM_RAT, room(ROOM_RAT, e, None, theme=INTERIOR)


def room_books():
    """Room 451: books, on fire. The props' names bind the fire
    (`ignition_looks.ron`, `prop_placements`)."""
    e, floor = guest_shell(ROOM_BOOKS, "claret")
    e += [entity("Prop", x, floor - h, h // 2, h, id=f"hotel_burning_books_{k}", name=f"hotel_burning_books_{k}", kind="art_book_tower")
          for k, (x, h) in enumerate(((452, 150), (380, 104), (536, 122), (320, 64), (604, 72)))]
    return ROOM_BOOKS, room(ROOM_BOOKS, e, None, theme=INTERIOR)


def room_tech_bro():
    """Room 1337: a founder who is here for the number."""
    e, floor = guest_shell(ROOM_TECH_BRO, "blue")
    e += [piece("tech_bro_desk", "math_hotel_writing_desk", 260, floor), piece("tech_bro_chair", "math_hotel_desk_chair", 302, floor),
          piece("tech_bro_armchair", "math_hotel_armchair", 640, floor), piece("tech_bro_lamp", "math_hotel_floor_lamp", 702, floor),
          guest("npc_tech_bro_disruptor", "hotel_room_1337", 500, floor)]
    return ROOM_TECH_BRO, room(ROOM_TECH_BRO, e, None, theme=INTERIOR)


def room_prince():
    """Room 9001: a prince who had room 9000, until a new guest came."""
    e, floor = guest_shell(ROOM_PRINCE, "blue")
    e += [piece("prince_trunk", "math_hotel_trunk", 230, floor), piece("prince_luggage", "math_hotel_luggage", 330, floor),
          piece("prince_bed", "math_hotel_bed_double_claret", 640, floor), guest("npc_hotel_prince_fajita", "hotel_room_9001", 510, floor)]
    return ROOM_PRINCE, room(ROOM_PRINCE, e, None, theme=INTERIOR)


#: Who is in room 58008, from the west. Two of them talk (`overheard.ron`,
#: `hotel_calculator`).
#: The women of room 58008. Each has her stool and her own places to stand
#: (`npc_lives.ron`, `calc_<name>_day`).
CALCULATOR_GUESTS = ("reyes", "grandmother", "coulomba", "echo", "tea_keeper", "boudic_car", "celeste", "frida")


def room_calculator():
    """Room 58008: eight women who typed the number and turned the calculator
    over. They sit at one long table with tea, and walk about the room."""
    e, floor = guest_shell(ROOM_CALCULATOR, "green")
    table_x, top = 520, floor - 36
    place = lambda name, x: label(name, x, floor - 1, "", 1).replace("size: [1, 24]", "size: [1, 1]")  # noqa: E731
    e += [piece("calculator_lamp", "math_hotel_floor_lamp", 1060, floor),
          piece("calculator_armchair", "math_hotel_armchair", 1290, floor), piece("calculator_trunk", "math_hotel_trunk", 200, floor)]
    # Tavern tables end to end, each as wide as its drawing at this height.
    e += [entity("Prop", table_x + 8 + 84 * k, top, 84, 36, name="calc_table" if k == 2 else f"calc_table_{k}", kind="port_tavern_table")
          for k in range(5)]
    e += [entity("Prop", x, top - h, w, h, name=f"calculator_{kind.removeprefix('port_tavern_')}_{x}", kind=kind)
          for kind, w, h, xs in (("port_tavern_mug", 12, 12, (540, 606, 678, 750, 828, 896, 922)), ("port_tavern_meal", 34, 12, (630, 776, 848)))
          for x in xs]
    for k, who in enumerate(CALCULATOR_GUESTS):
        seat = table_x + 20 + 56 * k
        e += [entity("Prop", seat - 15, floor - 22, 30, 22, name=f"calc_seat_{k + 1}", kind="port_tavern_stool", draw="Structure"),
              entity("NpcSpawn", seat - 16, floor - 64, 32, 64, character_id=f"npc_hotel_58008_{who}", brain_override="keeps_to_its_tasks",
                     prompt="Talk", dialogue_id=f"hotel_58008_{who}")]
    e += [place(f"calc_{spot}_{n}", x + 44 * (n - 1)) for spot, x in (("trunk", 300), ("window", 430), ("lamp", 990), ("armchair", 1200)) for n in (1, 2)]
    return ROOM_CALCULATOR, room(ROOM_CALCULATOR, e, None, theme=INTERIOR)


def room_dead_cow():
    """Room 3735928559, which is DEADBEEF in base sixteen."""
    e, floor = guest_shell(ROOM_DEAD_COW, "green")
    e += [piece("dead_cow_bed", "math_hotel_bed_double_green", 640, floor), piece("dead_cow_lamp", "math_hotel_floor_lamp", 250, floor),
          entity("NpcSpawn", 430, floor - 64, 64, 64, character_id="cow", brain_override="stand_still", prompt="Look",
                 dialogue_id="hotel_dead_cow", pose="death_idle")]
    return ROOM_DEAD_COW, room(ROOM_DEAD_COW, e, None, theme=INTERIOR)


def room_overflow():
    """Room 2^64 - 1: Overflow, and the space for the fight."""
    e, floor = guest_shell(ROOM_OVERFLOW, "blue")
    e += [entity("BossSpawn", 640, 340, 150, 145, name="Overflow", brain="PhaseScript:overflow_boss", encounter_id="hotel.overflow")]
    return ROOM_OVERFLOW, room(ROOM_OVERFLOW, e, None, theme=INTERIOR)


def room_monster():
    """The room of the order of the monster group: Monster."""
    e, floor = guest_shell(ROOM_MONSTER, "claret")
    e += [piece("monster_armchair", "math_hotel_armchair", 260, floor), piece("monster_lamp", "math_hotel_floor_lamp", 324, floor),
          piece("monster_bed", "math_hotel_bed_double_claret", 800, floor), guest("npc_monster", "hotel_monster", 600, floor)]
    return ROOM_MONSTER, room(ROOM_MONSTER, e, None, theme=INTERIOR)


def room_curve():
    """Room 25519: Edward and Montgomery, who share a secret."""
    e, floor = guest_shell(ROOM_CURVE, "blue")
    e += [piece("curve_desk", "math_hotel_writing_desk", 250, floor), piece("curve_lamp", "math_hotel_floor_lamp", 350, floor),
          piece("curve_trunk", "math_hotel_trunk", 700, floor),
          guest("npc_hotel_edward", "hotel_room_25519", 440, floor, facing="Right"),
          guest("npc_hotel_montgomery", "hotel_room_25519", 560, floor, facing="Left")]
    return ROOM_CURVE, room(ROOM_CURVE, e, None, theme=INTERIOR)


KNOWN_NUMBER_ROOMS = (room_hitchhiker, room_grotendeck, room_rat, room_books, room_tech_bro, room_prince, room_calculator, room_dead_cow,
                      room_overflow, room_monster, room_curve)


def girdle_apartment():
    """Girdle's apartment (a template the game puts at his number): the
    kitchen, his table of notes, his bed, and the door to the courtyard
    where the orange trees grow."""
    rid = GIRDLE_APARTMENT
    e, floor = guest_shell(rid, "green")
    _, w, _h = ROOMS_AT[rid]
    e += [
        piece("girdle_dresser", "math_hotel_dresser", 150, floor),
        piece("girdle_stove", "math_hotel_stove", 290, floor),
        piece("girdle_table", "math_hotel_kitchen_table", 420, floor),
        piece("girdle_chair", "math_hotel_desk_chair", 502, floor),
        apple("girdle_orange", 482, floor - KITCHEN_TABLE_TOP),
        piece("girdle_lamp", "math_hotel_floor_lamp", 660, floor),
        piece("girdle_desk", "math_office_drafting", 720, floor),
        piece("girdle_bed", "math_hotel_bed_single_cream", 930, floor),
        pad("courtyard_door", "out to the courtyard", w - 96, floor - 126, 48, 126, "Door",
            presentation="SceneLabel", skin="math_interior"),
        label("girdle_door_sign", w - 230, floor - 200, "Courtyard: the orange trees →", 220),
        label("girdle_notes", 700, 80, "□ E x G(x)  (under these axioms)", 300),
        (f'( type: "NpcSpawn", px: [620, {floor - 64}], size: [32, 64], fields: ( character_id: "npc_girdle", '
         'brain_override: "stand_still", prompt: "Talk", dialogue_id: "hotel_girdle" ) ),'),
    ]
    return rid, room(rid, e, None, theme=INTERIOR)


def courtyard():
    """A row of the courtyard behind Girdle's apartment (a template): a
    walled garden of orange trees in terracotta planters, lanterns on the
    wall, the hotel's own wings beyond it, and a gate back to the apartment
    in every row. West and east are the next rows, as far as there are
    numbers."""
    rid = COURTYARD
    _, w, h = ROOMS_AT[rid]
    floor = h - 64
    wall_height = 220
    e = [
        recessed_wall("courtyard_wall", "math_hotel_courtyard_wall", w, floor - wall_height, floor, 320),
        *recessed_floor(rid, "courtyard_ground", "math_hotel_courtyard_ground", w, floor),
        solid("sky", 0, 0, w, 16),
        pad("courtyard_west", "the row before", 0, floor - 96, 16, 96, "EdgeExit", presentation="SceneArt"),
        pad("courtyard_east", "the next row", w - WALL, floor - 96, 16, 96, "EdgeExit", presentation="SceneArt"),
        pad("courtyard_door", "back to the apartment", 120, floor - 126, 48, 126, "Door",
            presentation="SceneLabel", skin="math_interior"),
        label("courtyard_sign", 30, floor - 232, "To the apartment", 200),
        f'( type: "PlayerStart", px: [200, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
    ]
    for k, x in enumerate(range(300, w - 200, 280)):
        form, wide, tall = ("tall", 140, 270) if k % 2 else ("round", 170, 230)
        e.append(scenery_card(f"courtyard_tree_{k}", f"math_hotel_orange_tree_{form}",
                              x, floor - tall, wide, tall, COURTYARD_TREE_Z))
    return rid, room(rid, e, None, theme=INTERIOR)


#: The cabin's inside (x0, x1): the rest of its room is the shaft's walls. As
#: `CABIN_X0`, `CABIN_X1` in `math_hotel_props.py`.
CABIN_X0, CABIN_X1 = 128, 512


def hotel_lift():
    """The lift's cabin, a room of its own (Jon, 2026-12-10: "You enter the
    lift (which should just be a room)"). One cabin stops at every floor: its
    doors open on the landing of the floor it stands at
    (`ambition_content::hotel::lift`). Its panel opens the keypad: go to a
    floor, or find a room. The doors are in the middle, and the panel is to
    their right (Jon, 2026-12-23)."""
    rid = LIFT
    _, w, h = ROOMS_AT[rid]
    floor = h - INSIDE_FLOOR
    height = floor - INSIDE_CEILING
    door_x = (CABIN_X0 + CABIN_X1) // 2 - 44
    panel_x = 424
    e = [
        f'( type: "Prop", px: [{CABIN_X0}, {INSIDE_CEILING}], size: [{CABIN_X1 - CABIN_X0}, {height}], fields: ( name: "lift_cabin", kind: "math_hotel_lift_cabin" ) ),',
        solid("floor", 0, floor, w, INSIDE_FLOOR),
        *floor_tiles(w, floor),
        solid("ceiling", 0, 0, w, INSIDE_CEILING),
        solid("west_wall", 0, INSIDE_CEILING, CABIN_X0, height),
        solid("east_wall", CABIN_X1, INSIDE_CEILING, w - CABIN_X1, height),
        # The live route follows the cabin's stop. The default is floor 0.
        door(f"{rid}_door", "out of the lift", door_x, floor, HOTEL_GROUND_FLOOR, "lift_landing",
             width=88, height=156, scene_art=True),
        lift_doors("cabin_lift_doors", door_x, floor),
        f'( type: "PlayerStart", px: [{CABIN_X0 + 48}, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        # The panel is what a body works: it opens the keypad for the body
        # that pressed it.
        piece("lift_panel", "math_hotel_lift_panel", panel_x, floor - 42),
        (f'( type: "Switch", px: [{panel_x}, {floor - 64}], size: [68, 64], fields: ( id: "hotel_lift_panel", '
         'name: "the lift panel", prompt: "Choose a floor", action: "Activate", target_encounter: "", prop: "lift_panel" ) ),'),
    ]
    return rid, room(rid, e, None, theme=INTERIOR)


#: The stage (`math_ballroom_props.py` draws on these numbers): each
#: alcove's centre, its half width and its top; the header over it, which
#: the raised panel rolls up behind; and the frame of bulbs round it.
ALCOVES = (540, 880, 1220)
ALCOVE_HALF, ALCOVE_TOP = 150, 526
HEADER_TOP, HEADER_HALF, HEADER_BOTTOM = 288, 160, 540
LIGHTS_HALF = 176
#: The game show's flags. `math.yarn` deals a round: the door that hides the
#: car (`monty_car_is_N`), the contestant's pick and the door the host will
#: open, then the final door. The room story (`rhai/monty_show.rhai`) opens
#: the doors on stage and sets what stands behind each: a goat, the parked
#: car of a lost round, or the prize car of a won one, which wakes when its
#: reveal is over (`monty_car_go`).
MONTY_OPEN, MONTY_GOAT, MONTY_CAR = "monty_open_{}", "monty_goat_{}", "monty_car_{}"
MONTY_WON = "monty_won"
MONTY_PRIZE = "monty_prize_{}"
MONTY_CAR_GO = "monty_car_go"
#: The prize car of door n (its save key) and its body box.
NEW_CAR = "hylbert_hotel.new_car_{}"
NEW_CAR_SIZE = (290, 68)
#: Behind a door: the goat, and the parked car (w, h).
SHOW_GOAT = (100, 80)
SHOW_CAR = (210, 90)
#: The prize case west of the doors (x, w, h on the floor) and the chest in
#: it, on the case's base, inside the case on each side so that a body
#: outside does not touch it.
PRIZE_CASE = (150, 96, 88)
PRIZE_CHEST = (160, 76, 58)
PRIZE_BASE = 10
#: Where the host stands, between the prize case and the doors.
MONTY_X = 300


def lock_wall(wall_id, name, x, y, w, h, gated_by, look):
    """A `LockWall` drawn with the sheet `look` that stands until `gated_by`
    is true (or, when `gated_by` starts with `not`, while it is true)."""
    return (f'( type: "LockWall", px: [{x}, {y}], size: [{w}, {h}], fields: ( id: "{wall_id}", name: "{name}", '
            f'gated_by: "{gated_by}", look: "{look}" ) ),')


def prop(name, kind, x, y, w, h):
    return f'( type: "Prop", px: [{x}, {y}], size: [{w}, {h}], fields: ( name: "{name}", kind: "{kind}" ) ),'


def prize(character, dialogue, prompt, cx, size, floor, flag):
    """What stands behind a door: an actor on the stage only while the
    round's `flag` is set (`present_when`: it arrives and leaves while the
    room is live)."""
    w, h = size
    return (f'( type: "NpcSpawn", px: [{cx - w // 2}, {floor - h}], size: [{w}, {h}], fields: ( character_id: "{character}", '
            f'prompt: "{prompt}", dialogue_id: "{dialogue}", present_when: "world.flag_set {flag}", arrives_in: "Behind" ) ),')


def new_car(n, floor):
    """The prize car of door n: a boss placement on the stage while the
    contestant has won the car behind door n, asleep until its reveal is
    over."""
    w, h = NEW_CAR_SIZE
    cx = ALCOVES[n - 1]
    return (f'( type: "BossSpawn", px: [{cx - w // 2}, {floor - h}], size: [{w}, {h}], '
            f'fields: ( name: "A NEW CAR!", brain: "PhaseScript:new_car", encounter_id: "{NEW_CAR.format(n)}", '
            f'present_when: "world.flag_set {MONTY_PRIZE.format(n)}", wakes_when: "world.flag_set {MONTY_CAR_GO}", '
            f'arrives_in: "Behind" ) ),')


#: How far past each wall of the practice stage its wings reach
#: (`math_ballroom_props.py` `WING_W`). A portal's window in a wall shows
#: over the wing behind it; with no wing the wall is the room's edge and the
#: camera shows a sliver of the window, or nothing past the room.
STAGE_WING = 160


def stage_shell(rid, floor, wing=0):
    """The stage's backdrop, floor, ceiling and walls, `wing` in from each
    end of the room; the floor and ceiling run on under the wings."""
    _, w, _ = ROOMS_AT[rid]
    stage_w = w - 2 * wing
    e = [
        prop("show_stage", "math_show_stage", wing + 16, INSIDE_CEILING, stage_w - 32, floor - INSIDE_CEILING),
        solid("floor", 0, floor, w, INSIDE_FLOOR),
        solid("ceiling", 0, 0, w, INSIDE_CEILING),
        solid("west_wall", wing, INSIDE_CEILING, WALL, floor - INSIDE_CEILING),
        solid("east_wall", w - wing - WALL, INSIDE_CEILING, WALL, floor - INSIDE_CEILING),
    ]
    if wing:
        e += [
            prop("show_wing_west", "math_show_wing_west", 0, INSIDE_CEILING, wing, floor - INSIDE_CEILING),
            prop("show_wing_east", "math_show_wing_east", w - wing, INSIDE_CEILING, wing, floor - INSIDE_CEILING),
        ]
    return e


def stage_doors(floor, wing=0):
    """Each door's panel, its header and its bulbs, in that order, so each
    draws over the one before."""
    e = []
    for n, cx in enumerate((x + wing for x in ALCOVES), 1):
        e += [
            prop(f"show_panel_{n}", f"math_show_panel_{n}", cx - ALCOVE_HALF, ALCOVE_TOP, 2 * ALCOVE_HALF, floor - ALCOVE_TOP),
            prop(f"show_header_{n}", f"math_show_header_{n}", cx - HEADER_HALF, HEADER_TOP, 2 * HEADER_HALF, HEADER_BOTTOM - HEADER_TOP),
            prop(f"show_lights_{n}", "math_show_lights", cx - LIGHTS_HALF, HEADER_BOTTOM - 24, 2 * LIGHTS_HALF, floor - HEADER_BOTTOM + 24),
        ]
    return e


def hotel_ballroom():
    """The hotel's ballroom, made a game-show stage: three numbered doors in
    the back wall, each a roller panel over an alcove, and the host. A round
    is a show: the host opens a goat door, the contestant stays or switches,
    and the final door goes up on a goat or on A NEW CAR, which drives out
    and is fought on this stage. A winner takes the chest in the prize case.
    Out of the lobby by the door west of the desk."""
    rid = BALLROOM
    _, w, h = ROOMS_AT[rid]
    floor = h - INSIDE_FLOOR
    e = stage_shell(rid, floor) + [
        door(f"{rid}_door", "back to the lobby", 40, floor, LOBBY, f"{LOBBY}_ballroom"),
        f'( type: "PlayerStart", px: [120, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        label("ballroom_sign", ALCOVES[1] - 280, 210, "TONIGHT: PICK A DOOR. THEN SWITCH. ALWAYS SWITCH.", 560),
        label("ballroom_sign_prize", PRIZE_CASE[0] - 20, floor - PRIZE_CASE[2] - 40, "TONIGHT'S PRIZE", 140),
        # The prize case: it opens when a round is won, and the next round
        # shuts it.
        (f'( type: "ChestSpawn", px: [{PRIZE_CHEST[0]}, {floor - PRIZE_BASE - PRIZE_CHEST[2]}], size: [{PRIZE_CHEST[1]}, {PRIZE_CHEST[2]}], '
         f'fields: ( name: "the prize money", reward: "currency:200" ) ),'),
        lock_wall("math_hotel_prize_case", "the prize case", PRIZE_CASE[0], floor - PRIZE_CASE[2], PRIZE_CASE[1], PRIZE_CASE[2],
                  f"world.flag_set {MONTY_WON}", "math_prize_case"),
        # The host, west of the doors (`math.yarn` `hotel_monty_carlo`).
        f'( type: "NpcSpawn", px: [{MONTY_X - 16}, {floor - 64}], size: [32, 64], fields: ( character_id: "npc_math_monty", '
        f'brain_override: "stand_still", prompt: "Talk", dialogue_id: "hotel_monty_carlo" ) ),',
    ]
    # Behind each door, what the round put there, which arrives behind the
    # playable plane (`arrives_in`); then the door's panel, its header and
    # its bulbs, in that order, so each draws over the one before. They are
    # drawn over those backdrop bodies and under the cast (`prop_sheets.ron`
    # `over: BackdropBodies`), so the player and the host are in front.
    for n, cx in enumerate(ALCOVES, 1):
        e += [
            prize("npc_math_goat", "hotel_show_goat", "Look at the goat", cx, SHOW_GOAT, floor, MONTY_GOAT.format(n)),
            prize("npc_math_car", "hotel_show_car", "Look at the car", cx, SHOW_CAR, floor, MONTY_CAR.format(n)),
            new_car(n, floor),
        ]
    e += stage_doors(floor)
    # The camera is a little closer than the stage: at 1.6 times the
    # player's view it shows 1280 by 720 of the 1440 by 800 room.
    return rid, room(rid, e, "Hylbert's Hotel: the ballroom. Tonight: three doors.", theme=INTERIOR, music=SHOW_MUSIC, zoom=1.6)


def hall_stage():
    """The Hall of Bosses' copy of the stage: no host and no show, only
    A NEW CAR in front of the middle door, which wakes when the player comes
    near. Its door goes back to the hall."""
    rid = HALL_STAGE
    _, w, h = ROOMS_AT[rid]
    floor = h - INSIDE_FLOOR
    cw, ch = NEW_CAR_SIZE
    wing = STAGE_WING
    e = stage_shell(rid, floor, wing) + stage_doors(floor, wing) + [
        door(HALL_STAGE_RETURN, "back to the hall", wing + 40, floor, BOSS_HALL, HALL_STAGE_DOOR),
        f'( type: "PlayerStart", px: [{wing + 120}, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        (f'( type: "BossSpawn", px: [{wing + ALCOVES[1] - cw // 2}, {floor - ch}], size: [{cw}, {ch}], '
         f'fields: ( name: "A NEW CAR!", brain: "PhaseScript:new_car", encounter_id: "{HALL_NEW_CAR}" ) ),'),
    ]
    return rid, room(rid, e, "A NEW CAR! (practice)", theme=INTERIOR, music=SHOW_MUSIC, zoom=1.6, practice=True)


#: The hall's door to the practice stage and the switch that revives or
#: defeats its car, on the hall's floor east of the overflow door.
HALL_STAGE_DOOR_YAML = f"""# Written by game/ambition_map_assets/ambition_content/generators/math_town/make_specs.py. Change the script, not this file.
level_id: {BOSS_HALL}
entities:
  - type: LoadingZone
    px: [1508, 384]
    size: [48, 96]
    fields:
      id: {HALL_STAGE_DOOR}
      name: "to A NEW CAR!"
      activation: Door
      target_room: {HALL_STAGE}
      target_zone: {HALL_STAGE_RETURN}
      bidirectional: true
  - type: Switch
    px: [1566, 448]
    size: [24, 32]
    fields:
      id: hall_new_car_life_switch
      name: "A NEW CAR! life switch"
      prompt: "Revive or defeat A NEW CAR!"
      target_encounter: {HALL_NEW_CAR}
      action: BossLife
"""


#: The woods (the art, `targets/props/math_woods_props.py`, is drawn on
#: these): the ground, the great tree's limbs walked on (x0, x1, y).
WOODS_FLOOR = 704
WOODS_LIMBS = ((540, 700, 592), (720, 880, 480), (560, 720, 368), (660, 800, 256))


def woods_enemy(n, character, x, feet_y, w, h, brain, profile=None):
    extra = f', brain_profile: "{profile}"' if profile else ""
    return (f'( type: "EnemySpawn", px: [{x}, {feet_y - h}], size: [{w}, {h}], fields: ( name: "{WOODS}_{character}_{n}", '
            f'brain: "{brain}", character_id: "{character}", respawn: "OnRoomReenter"{extra} ) ),')


def fractal_woods():
    """Out of town east of the summit: the Fractal Woods. The great fractal
    tree to climb by its limbs (a chest at the top), a hedge clipped to a
    Koch curve, a Sierpinski rock, a topiary of the Mandelbrot set; puppy
    slugs and dividing mites."""
    rid = WOODS
    _, w, h = ROOMS_AT[rid]
    g = WOODS_FLOOR
    west_top = ROOMS_Y.get(GARDENS, 0) - ROOMS_Y[rid]
    e = [
        # The far forest is the room's scenery (`math_fractal_woods_layered`,
        # `ambition_content/room_scenery.json`): its trees stand
        # at their own depths, so the old painted far-tree strips are gone.
        framed("woods_tree", "woods_great_tree", 420, 20),
        framed("woods_things", "woods_curiosities", 1080, 400),
        # The ground, and the hole down to the mine: a ladder down it
        # (`PAINT`), its bottom the way down.
        solid("ground_west", 0, g, KNOT[0], h - g),
        solid("ground_middle", KNOT[1], g, WOODS_HOLE[0] - KNOT[1], h - g),
        solid("ground_east", WOODS_HOLE[1], g, w - WOODS_HOLE[1], h - g),
        # Under the great tree, the knot of its roots over a hole down to
        # them: shut until the lever under it is pulled; a ladder (`PAINT`).
        framed("woods_root_hole", "woods_root_hole", KNOT[0], g),
        (f'( type: "LockWall", px: [{KNOT[0]}, {g}], size: [{KNOT[1] - KNOT[0]}, {h - g}], fields: ( id: "math_woods_root_knot", '
         f'name: "a knot of roots", gated_by: "world.switch_on {KNOT_LEVER}", look: "woods_root_knot" ) ),'),
        (f'( type: "LoadingZone", px: [{KNOT[0]}, {h - 16}], size: [{KNOT[1] - KNOT[0]}, 16], fields: ( id: "{rid}_roots", '
         f'name: "down among the roots", activation: "EdgeExit", target_room: "{ROOTS}", target_zone: "{ROOTS}_knot", bidirectional: true ) ),'),
        (f'( type: "LoadingZone", px: [{WOODS_HOLE[0]}, {h - 16}], size: [{WOODS_HOLE[1] - WOODS_HOLE[0]}, 16], fields: ( id: "{rid}_shaft", '
         f'name: "down the mine shaft", activation: "EdgeExit", target_room: "{MINE}", target_zone: "{MINE}_shaft", bidirectional: true ) ),'),
        label("woods_sign_mine", WOODS_HOLE[0] - 180, g - 120, "THE MOBIUS MINE: one side only", 260),
        solid("west_wall", 0, 0, WALL, west_top),
        edge(f"{rid}_west", "back to Counting Gardens", 0, west_top, g - west_top, GARDENS, f"{GARDENS}_east", continuous=True),
        edge(f"{rid}_east", "on to the Fibonacci Meadow", w - WALL, 0, g, MEADOW, f"{MEADOW}_west", continuous=True),
        f'( type: "PlayerStart", px: [100, {g - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        *[ledge(f"limb_{i}", x0, y, x1 - x0) for i, (x0, x1, y) in enumerate(WOODS_LIMBS)],
        # Ivo, the groundskeeper, by the way in (`math.yarn` `woods_ivo`).
        f'( type: "NpcSpawn", px: [{320 - 16}, {g - 64}], size: [32, 64], fields: ( character_id: "npc_math_ivo", '
        f'brain_override: "stand_still", prompt: "Talk", dialogue_id: "woods_ivo" ) ),',
        f'( type: "ChestSpawn", px: [{WOODS_LIMBS[3][0] + 30}, {WOODS_LIMBS[3][2] - 58}], size: [76, 58], fields: ( name: "the self-similar acorn", reward: "currency:75" ) ),',
        label("woods_sign", 160, g - 220, "THE FRACTAL WOODS: every tree a forest, every branch a tree", 520),
        label("woods_sign_koch", 1010, g - 150, "KOCH HEDGE: infinitely long. Please do not trim.", 420),
        label("woods_sign_mandel", 1830, g - 320, "MANDELBROT BUSH: zoom in for more bush", 400),
        woods_enemy(1, "npc_puppy_slug", 1000, g, 28, 44, "combatant", "patroller"),
        woods_enemy(2, "npc_puppy_slug", 1760, g, 28, 44, "combatant", "patroller"),
        woods_enemy(3, "npc_dividing_mite", 1380, g, 40, 52, "dividing_mite"),
        # Mid-woods, not by the way in from the meadow.
        woods_enemy(4, "npc_dividing_mite", 1560, g, 40, 52, "dividing_mite"),
    ]
    return rid, room(rid, e, "The Fractal Woods: it goes all the way down.", backdrop="math_fractal_woodland")


#: The woods' hole down to the mine (x0, x1).
WOODS_HOLE = (2288, 2352)
#: The mine (`math_mine_props.py` draws on these): its floor and the
#: ceiling's underside, both walked on; its shaft; the half twist.
MINE_FLOOR, MINE_CEIL = 576, 64
MINE_SHAFT = (96, 160)
MINE_TWIST_X = 1480


def mine_enemy(n, character, x, feet_y, w, h, brain):
    return (f'( type: "EnemySpawn", px: [{x}, {feet_y - h}], size: [{w}, {h}], fields: ( name: "{MINE}_{character}_{n}", '
            f'brain: "{brain}", character_id: "{character}", respawn: "OnRoomReenter" ) ),')


def mobius_mine():
    """Under the woods, down the shaft: a mine with one side. At its far end
    the half twist (a switch) turns its gravity over, and the way back is
    the ceiling, where the coins are; its twin on the ceiling turns it back.
    Felix Kleinbottle mines it."""
    rid = MINE
    _, w, h = ROOMS_AT[rid]
    g, top = MINE_FLOOR, MINE_CEIL
    s0, s1 = MINE_SHAFT
    e = [
        framed("mine_tunnel", "mine_tunnel", 16, 0),
        solid("floor", 0, g, w, h - g),
        solid("ceiling_west", 0, 0, s0, top),
        solid("ceiling_east", s1, 0, w - s1, top),
        solid("west_wall", 0, top, WALL, g - 112 - top),
        edge(f"{rid}_west", "west among the roots", 0, g - 96, 96, ROOTS, f"{ROOTS}_east"),
        solid("east_wall", w - WALL, top, WALL, g - top),
        (f'( type: "LoadingZone", px: [{s0}, 0], size: [{s1 - s0}, 16], fields: ( id: "{rid}_shaft", name: "up the shaft to the woods", '
         f'activation: "EdgeExit", target_room: "{WOODS}", target_zone: "{WOODS}_shaft", bidirectional: true ) ),'),
        f'( type: "PlayerStart", px: [220, {g - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        f'( type: "NpcSpawn", px: [{380 - 16}, {g - 64}], size: [32, 64], fields: ( character_id: "npc_math_kleinbottle", '
        f'brain_override: "stand_still", prompt: "Talk", dialogue_id: "mine_kleinbottle" ) ),',
        (f'( type: "Switch", px: [{MINE_TWIST_X}, {g - 32}], size: [24, 32], fields: ( id: "mine_half_twist", name: "the half twist", '
         f'prompt: "Give it a half twist", action: "FlipGravity" ) ),'),
        (f'( type: "Switch", px: [{MINE_TWIST_X}, {top}], size: [24, 32], fields: ( id: "mine_half_twist_back", name: "the half twist, the other side", '
         f'prompt: "Twist it back", action: "FlipGravity" ) ),'),
        *[f'( type: "PickupSpawn", px: [{x}, {top}], size: [24, 24], fields: ( name: "{rid}_ceiling_coin_{i}", kind: "currency:5" ) ),'
          for i, x in enumerate(range(560, 1400, 120))],
        label("mine_sign", 300, 120, "THE MOBIUS MINE: one side, no waiting", 380),
        label("mine_sign_twist", MINE_TWIST_X - 100, g - 120, "THE HALF TWIST", 220),
        mine_enemy(1, "npc_dividing_mite", 820, g, 40, 52, "dividing_mite"),
        mine_enemy(2, "npc_dividing_mite", 1180, g, 40, 52, "dividing_mite"),
        # Campaign B18, resized after review: a floor-mounted circular saw in
        # the open mining passage between the two mites. 64x64 is a single-jump
        # obstacle, so the half-twist gravity switch (1480) stays reachable with
        # the existing movement. The published 128x128 frame scales to the AABB;
        # the rotor spins in idle, the AABB is the hazard. It clears the spawn
        # (220), Kleinbottle (364) and both mites (820, 1180).
        f'( type: "DamageVolume", px: [1012, {g - 64}], size: [64, 64], '
        f'fields: ( name: "the mine circular saw", damage: 1.0, look: "circular_saw_math" ) ),',
    ]
    return rid, room(rid, e, "The Mobius Mine.")


def fractal_roots():
    """West of the mine on its floor, under the woods: the great fractal
    tree's roots, each branch a smaller root, all the way down; toadstools
    in a sunflower's spiral, a vein of crystal in a Sierpinski triangle. Up
    a shaft at the west end to the knot under the tree (the lever by it)."""
    rid = ROOTS
    world_x, w, h = ROOMS_AT[rid]
    g, top = MINE_FLOOR, MINE_CEIL
    s0, s1 = KNOT[0] + ROOMS_AT[WOODS][0] - world_x, KNOT[1] + ROOMS_AT[WOODS][0] - world_x
    e = [
        framed("roots_west", "roots_west", 16, 16),
        framed("roots_east", "roots_east", 800, 16),
        solid("floor", 0, g, w, h - g),
        solid("ceiling_west", 0, 0, s0, top),
        solid("ceiling_east", s1, 0, w - s1, top),
        solid("west_wall", 0, top, WALL, g - 112 - top),
        # The way west, cracked over (`secret_`: the map shows the
        # conjectures only once they are found).
        (f'( type: "BreakablePlatform", px: [{WALL}, {g - 112}], size: [32, 112], fields: ( id: "math_roots_cracked_wall", '
         f'name: "a cracked wall, chalk dust in the crack", max_hp: 3.0, respawn: "Persistent", collision: "Solid", trigger: "OnHit", '
         f'look: "roots_cracked_wall", reward: "Currency", reward_amount: 2, break_banner: true ) ),'),
        edge(f"secret_{rid}_west", "through the cracked wall", 0, g - 96, 96, CONJECTURES, f"secret_{CONJECTURES}_east"),
        solid("east_wall", w - WALL, top, WALL, g - 112 - top),
        edge(f"{rid}_east", "east into the mine", w - WALL, g - 96, 96, MINE, f"{MINE}_west"),
        (f'( type: "LoadingZone", px: [{s0}, 0], size: [{s1 - s0}, 16], fields: ( id: "{rid}_knot", name: "up through the knot to the woods", '
         f'activation: "EdgeExit", target_room: "{WOODS}", target_zone: "{WOODS}_roots", bidirectional: true ) ),'),
        (f'( type: "Switch", px: [{s1 + 40}, {g - 32}], size: [24, 32], fields: ( id: "{KNOT_LEVER}", name: "the knot\'s lever", '
         f'prompt: "Pull the lever", action: "ToggleFlag", target_encounter: "" ) ),'),
        f'( type: "PlayerStart", px: [{s1 + 120}, {g - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        label("roots_sign", 560, 100, "THE ROOTS: self-similar at every scale (mind your head at every scale)", 560),
        label("roots_sign_spiral", 1080, g - 180, "TOADSTOOLS: 89 of them. Count again.", 360),
        f'( type: "ChestSpawn", px: [1500, {g - 58}], size: [76, 58], fields: ( name: "a root of unity", reward: "currency:60" ) ),',
        mine_enemy(10, "npc_dividing_mite", 700, g, 40, 52, "dividing_mite").replace(MINE, ROOTS, 1),
        (f'( type: "EnemySpawn", px: [1000, {g - 44}], size: [28, 44], fields: ( name: "{ROOTS}_npc_puppy_slug_11", '
         f'brain: "combatant", character_id: "npc_puppy_slug", respawn: "OnRoomReenter" ) ),'),
    ]
    return rid, room(rid, e, "The Roots: it goes all the way down.")


def conjectures():
    """Behind the roots' cracked wall: a cellar chalked over with the problems
    nobody has solved (the zeta zeros on their line, Collatz's 27, the twin
    primes, Goldbach). PROOF LEFT AS AN EXERCISE."""
    rid = CONJECTURES
    _, w, h = ROOMS_AT[rid]
    g, top = MINE_FLOOR, MINE_CEIL
    e = [
        framed("conjectures_room", "conjectures_room", 16, 16),
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, top),
        solid("west_wall", 0, top, WALL, g - top),
        solid("east_wall", w - WALL, top, WALL, g - 112 - top),
        edge(f"secret_{rid}_east", "back through the cracked wall", w - WALL, g - 96, 96, ROOTS, f"secret_{ROOTS}_west"),
        f'( type: "PlayerStart", px: [{w - 120}, {g - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        f'( type: "ChestSpawn", px: [240, {g - 58}], size: [76, 58], fields: ( name: "a proof (it is wrong)", reward: "currency:120" ) ),',
        label("conjectures_sign", 70, 90, "THE CONJECTURES: solutions welcome, by post", 452),
        # Who keeps them: a parody of Fermat, short of a margin (`math.yarn`).
        f'( type: "NpcSpawn", px: [384, {g - 64}], size: [32, 64], fields: ( character_id: "npc_math_fermette", prompt: "Talk", dialogue_id: "conjectures_fermette", brain_override: "stand_still" ) ),',
    ]
    return rid, room(rid, e, "The Conjectures.")


#: The Tower of Hanoi (`math_hanoi_props.py` draws on these): the needles,
#: the disks, the height of a disk and the width of each, and the needle's
#: frame about its foot (x0, y0, x1, y1). The numbers are the art's: change
#: them with it.
HANOI_NEEDLES = (360, 800, 1240)
HANOI_DISKS = 64
HANOI_DISK_H = 8
HANOI_NEEDLE_FRAME = (-14, -554, 14, 0)
#: How many moves the monks have made (`math.yarn` `hanoi_lucas` says it).
HANOI_MOVES = 555_039


def hotel_square():
    """Place the hotel on level ground on the east side of the gate hall."""
    rid = HOTEL_SQUARE
    _, w, h = ROOMS_AT[rid]
    portico_x = HOTEL_DOOR_X - 210
    e = [
        solid("square_ground", 0, STREET_Y, w, h - STREET_Y),
        still("square_aqueduct_walk", 0, DECK, w, 4),
        edge(f"{rid}_west", "back to the Gate Hall", 0, STREET_Y - 96, 96, HALL, f"{HALL}_east"),
        edge(f"{rid}_east", "to Euclid Street", w - WALL, DECK + 4, STREET_Y - DECK - 4, STREET, f"{STREET}_west", continuous=True),
        edge(f"{rid}_deck_west", "along the aqueduct to Zeno", 0, 0, DECK, AQUEDUCT_END, f"{AQUEDUCT_END}_east", continuous=True),
        edge(f"{rid}_deck_east", "along the aqueduct to Euclid Street", w - WALL, 0, DECK,
             STREET, f"{STREET}_aqueduct_west", continuous=True),
        f'( type: "PlayerStart", px: [80, {STREET_Y - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        f'( type: "CameraZone", px: [0, {STREET_Y - 176}], size: [377, 176], fields: ( '
        f'id: "{rid}_vista", name: "Hotel Square approach", mode: "Default", priority: 12, zoom: 3.68, '
        'target_offset_y: -346.0, easing_hz: 2.2 ) ),',
        *[framed(f"square_aqueduct_{i}", "math_grand_hotel_aqueduct", x, DECK)
          for i, x in enumerate(range(0, w, 320))],
        framed("hotel_west_orangery", "math_grand_hotel_orangery", 32, STREET_Y - 166),
        framed("hotel_east_orangery", "math_grand_hotel_orangery", 1240, STREET_Y - 166),
        framed("hotel_front", "math_grand_hotel_front", HOTEL_DOOR_X - 628, STREET_Y - 472),
        framed("hotel_portico", "math_grand_hotel_portico", portico_x, STREET_Y - 224),
        framed("hotel_doors", "math_grand_hotel_doors", portico_x + 147, STREET_Y - 100),
        line("hotel_entry_steps", [(portico_x + 64, STREET_Y), (portico_x + 102, HOTEL_THRESHOLD_Y),
                                  (portico_x + 318, HOTEL_THRESHOLD_Y), (portico_x + 356, STREET_Y)]),
        door(f"{LOBBY}_street", "into Hylbert’s Hotel", HOTEL_DOOR_X - 53, HOTEL_THRESHOLD_Y,
             LOBBY, f"{LOBBY}_door", width=106, height=121, scene_art=True),
        piece("hotel_planter_west", "math_hotel_planter", HOTEL_DOOR_X - 170, STREET_Y),
        piece("hotel_planter_east", "math_hotel_planter", HOTEL_DOOR_X + 160, STREET_Y),
        light("hotel_entry_west_lantern", HOTEL_DOOR_X - 91, STREET_Y - 74, 129, "#ffce8e", 0.9),
        light("hotel_entry_east_lantern", HOTEL_DOOR_X + 91, STREET_Y - 74, 129, "#ffce8e", 0.9),
        *[light(f"hotel_facade_lamp_{i}", HOTEL_DOOR_X + dx, STREET_Y - dy, 146, "#f9c691", 0.76)
          for i, (dx, dy) in enumerate(((-480, 167), (480, 167), (-260, 277), (260, 277), (0, 309)))],
    ]
    return rid, room(rid, e, "", zoom=2.65, camera_offset=-194.0, backdrop="math_hotel_square")


def aqueduct_end():
    """Join the square's upper walk to Zeno's aqueduct."""
    rid = AQUEDUCT_END
    _, w, h = ROOMS_AT[rid]
    e = [
        solid("deck", 0, DECK, w, h - DECK),
        edge(f"{rid}_west", "along the aqueduct to Zeno", 0, 0, DECK, ZENO, f"{ZENO}_east", continuous=True),
        edge(f"{rid}_east", "over Hotel Square", w - WALL, 0, DECK, HOTEL_SQUARE, f"{HOTEL_SQUARE}_deck_west", continuous=True),
        f'( type: "PlayerStart", px: [{w // 2}, {DECK - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        label(f"{rid}_sign", 180, DECK - 132, "← Zeno’s Aqueduct", 280),
    ]
    return rid, room(rid, e, "Gate Aqueduct")


def hanoi_disk_width(size):
    """The width of disk `size` (1 the smallest)."""
    return 32 + 6 * size


def hanoi_stacks(moves, disks=HANOI_DISKS):
    """The disks on each needle after `moves` moves of the shortest solution
    (all the disks from the first needle to the last), each needle's bottom
    up, by size. Disk d has moved (moves + 2^(d-1)) // 2^d times, always the
    same way round: one needle on when (disks - d) is odd, else two."""
    stacks = ([], [], [])
    for d in range(disks, 0, -1):
        moved = (moves + (1 << (d - 1))) >> d
        stacks[moved * (1 if (disks - d) % 2 else 2) % 3].append(d)
    return stacks


def downtown():
    """The exchange doubles the return on each step to the west."""
    rid = DOWNTOWN
    _, w, h = ROOMS_AT[rid]
    floor = h - 64
    roof = floor - 338
    gallery = floor - 164
    e = [
        solid("paving", 0, floor, w, h - floor),
        solid("west_wall", 0, 0, WALL, floor),
        solid("east_wall", w - WALL, 0, WALL, floor - 112),
        edge(f"{rid}_east", "to the Tower of Hanoi", w - WALL, floor - 112, 112, HANOI, f"{HANOI}_west"),
        f'( type: "PlayerStart", px: [{w - 110}, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        *house("exchange_arcade", "math_house_arcade", 72, floor),
        *house("exchange_bank", "math_house_rose", 440, floor),
        *house("exchange_clock", "math_house_tower", 675, floor),
        *house("exchange_till", "math_house_flat", 850, floor),
        *house("exchange_shop", "math_house_shop", 1070, floor),
        *house("exchange_brokers", "math_house_gable", 1330, floor),
        standing("exchange_olive_west", "math_olive", 316, floor)[0],
        standing("exchange_olive_east", "math_olive", 1820, floor)[0],
        framed("exchange_walk", "math_commons_walkway", 858, floor - 196),
        line("exchange_gallery", [(858, floor), (1036, gallery), (1640, gallery), (1788, floor)]),
        still("exchange_step_west", 980, floor - 83, 75, 4),
        still("exchange_step_east", 1636, floor - 83, 80, 4),
        label("exchange_sign", 1230, floor - 268, "The Doubling Exchange", 248),
        label("exchange_return", 1730, floor - 120, "Tower of Hanoi →", 218),
        f'( type: "ChestSpawn", px: [490, {roof - 58}], size: [76, 58], fields: ( name: "compound interest", reward: "currency:64" ) ),',
    ]
    # Each coin marks the next place to put the feet.
    for i, (x, y) in enumerate(((1760, floor - 31), (1600, gallery), (1328, gallery),
                                 (1064, gallery), (903, floor - 228), (743, floor - 260))):
        e.append(f'( type: "PickupSpawn", px: [{x - 12}, {y - 42}], size: [24, 24], fields: ( '
                 f'name: "exchange_coin_{i}", kind: "currency:{2 ** i}" ) ),')
    return rid, room(rid, e, "Downtown, the Doubling Exchange", zoom=1.0)


def tower_of_hanoi():
    """Under the gate hall: the Tower of Hanoi. Three diamond needles and
    the 64 golden disks on them, each needle and each disk a prop; the
    puzzle part done. Each disk is walked on (a hidden line at its top), so
    each stack is a climb; a chest on the tallest. Brother Lucas
    keeps the count. When the last disk is moved, the world ends."""
    rid = HANOI
    _, w, h = ROOMS_AT[rid]
    floor = h - 64
    e = [
        framed("hanoi_temple", "hanoi_temple", 16, 48),
        solid("floor", 0, floor, w, 64),
        solid("vault_west", 0, 0, HANOI_SHAFT_BELOW[0], 48),
        solid("vault_east", HANOI_SHAFT_BELOW[1], 0, w - HANOI_SHAFT_BELOW[1], 48),
        shaft_exit(f"{rid}_up", "up to the gate hall", HANOI_SHAFT_BELOW, 0, HALL, f"{HALL}_down"),
        solid("west_wall", 0, 48, WALL, floor - 48 - 112),
        edge(f"{rid}_west", "to downtown", 0, floor - 112, 112, DOWNTOWN, f"{DOWNTOWN}_east"),
        label("hanoi_downtown", 32, floor - 144, "← Downtown", 172),
        solid("east_wall", w - WALL, 48, WALL, floor - 48),
        f'( type: "PlayerStart", px: [{w - 200}, {floor - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
    ]
    # The needles first: the room's scenery draws in its order, and a disk is
    # in front of its needle.
    fx0, fy0 = HANOI_NEEDLE_FRAME[:2]
    e += [framed(f"hanoi_needle_{n}", "hanoi_needle", nx + fx0, floor + fy0) for n, nx in enumerate(HANOI_NEEDLES)]
    stacks = hanoi_stacks(HANOI_MOVES)
    for nx, stack in zip(HANOI_NEEDLES, stacks):
        for i, size in enumerate(stack):
            dw, top = hanoi_disk_width(size), floor - HANOI_DISK_H * (i + 1)
            kind = f"hanoi_disk_{size:02d}"
            # A disk's top is a hidden walkable line, not a OneWayPlatform:
            # that is painted on the 16-unit collision grid, and the disks
            # are 8 high.
            e += [entity("Prop", nx - dw // 2, top, dw, HANOI_DISK_H, name=kind, kind=kind),
                  line(f"{kind}_top", [(nx - dw // 2, top), (nx + dw // 2, top)])]
    # The chest on the top disk of the tallest stack, beside its needle.
    top = floor - HANOI_DISK_H * len(stacks[0])
    e += [
        f'( type: "ChestSpawn", px: [{HANOI_NEEDLES[0] - 79}, {top - 58}], size: [76, 58], fields: ( name: "a golden offcut", reward: "currency:64" ) ),',
        # Brother Lucas, by the middle needle (`math.yarn` `hanoi_lucas`).
        f'( type: "NpcSpawn", px: [{1020 - 16}, {floor - 64}], size: [32, 64], fields: ( character_id: "npc_math_lucas", '
        f'brain_override: "stand_still", prompt: "Talk", dialogue_id: "hanoi_lucas" ) ),',
        label("hanoi_sign", 560, 76, "WHEN THE LAST DISK IS MOVED, THE WORLD ENDS", 480),
        label("hanoi_sign_count", 560, 108, f"Moves left: {2 ** HANOI_DISKS - 1 - HANOI_MOVES:,}", 480),
    ]
    return rid, room(rid, e, "The Tower of Hanoi.", theme="math_undercroft")


#: The meadow (`math_meadow_props.py` draws on these): the ground, the
#: squares (x0, side; their tops walked), the ledge up to the last.
MEADOW_SQUARES = ((900, 32), (932, 32), (964, 64), (1028, 96), (1124, 160), (1284, 256))
MEADOW_LEDGE = (1222, 1282, 496)
# Eight escaped rabbits, real peaceful actors on the walk plane.
MEADOW_RABBIT_X = (1620, 1750, 1800, 1990, 2040, 2160, 2290, 2340)


def walk(name, x, y, w):
    """A one-way walk the room's art draws: a still platform, no picture."""
    return (f'( type: "MovingPlatform", px: [{x}, {y}], size: [{w}, 16], fields: ( id: "{name}", name: "{name}", '
            f'speed: 0.0, visual: "none", one_way: true ) ),')


def meadow_enemy(n, character, x, feet_y, w, h, brain, profile=None):
    extra = f', brain_profile: "{profile}"' if profile else ""
    return (f'( type: "EnemySpawn", px: [{x}, {feet_y - h}], size: [{w}, {h}], fields: ( name: "{MEADOW}_{character}_{n}", '
            f'brain: "{brain}", character_id: "{character}", respawn: "OnRoomReenter"{extra} ) ),')


def fibonacci_meadow():
    """Out of town east of the woods: the Fibonacci Meadow. Farmer Fibbs's
    cottage and his counting board; garden plots in squares of 1, 1, 2, 3,
    5 and 8, a quarter of the golden spiral in each, their tops a stair (a
    chest on the eight); sunflowers seeded at the golden angle, the rabbit
    hutch bursting; dividing mites, which do not add up."""
    rid = MEADOW
    _, w, h = ROOMS_AT[rid]
    g = MEADOW_FLOOR
    x8, s8 = MEADOW_SQUARES[-1]
    e = [
        framed("meadow_farm", "meadow_farm", 90, 420),
        framed("meadow_squares", "meadow_squares", 890, 440),
        framed("meadow_field", "meadow_field", 1590, 380),
        solid("ground", 0, g, w, h - g),
        edge(f"{rid}_west", "back to the Fractal Woods", 0, 0, g, WOODS, f"{WOODS}_east", continuous=True),
        edge(f"{rid}_east", "to the Takagi Mountains", w - WALL, 0, g, TAKAGI_ASCENT, f"{TAKAGI_ASCENT}_west", continuous=True),
        f'( type: "PlayerStart", px: [260, {g - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
        *[walk(f"square_{i}", x0, g - side, side) for i, (x0, side) in enumerate(MEADOW_SQUARES)],
        walk("square_ledge", MEADOW_LEDGE[0], MEADOW_LEDGE[2], MEADOW_LEDGE[1] - MEADOW_LEDGE[0]),
        # Farmer Fibbs by his counting board (`math.yarn` `meadow_fibbs`).
        f'( type: "NpcSpawn", px: [{600 - 16}, {g - 64}], size: [32, 64], fields: ( character_id: "npc_math_fibbs", '
        f'brain_override: "stand_still", prompt: "Talk", dialogue_id: "meadow_fibbs" ) ),',
        f'( type: "ChestSpawn", px: [{x8 + 90}, {g - s8 - 58}], size: [76, 58], fields: ( name: "the golden ratio", reward: "currency:162" ) ),',
        label("meadow_sign", 160, 300, "THE FIBONACCI MEADOW: each month, the last two months", 520),
        label("meadow_sign_spiral", 900, 380, "GOLDEN SPIRAL (unrolled for your convenience)", 400),
        label("meadow_sign_hutch", 1830, 470, "RABBITS: do not add", 240),
        *[f'( type: "NpcSpawn", px: [{x}, {g - 20}], size: [28, 20], fields: ( character_id: "rabbit", '
          f'brain_override: "patrol_peaceful", patrol_radius: 32.0, prompt: "Inspect", dialogue_id: "hall_rabbit", requires_facing: false ) ),'
          for x in MEADOW_RABBIT_X],
        meadow_enemy(1, "npc_dividing_mite", 1700, g, 40, 52, "dividing_mite"),
        meadow_enemy(2, "npc_dividing_mite", 2100, g, 40, 52, "dividing_mite"),
        meadow_enemy(3, "npc_puppy_slug", 2240, g, 28, 44, "combatant", "patroller"),
    ]
    return rid, room(rid, e, "The Fibonacci Meadow: it adds up.", backdrop="scenery_math_fibonacci_meadow")


def mountain_room(rid, spans, zero_y, spawn_x, spawn_y, exits, extra=()):
    """Convert the study rectangles to room-local Collision cells."""
    proposal = json.loads(MOUNTAIN_COLLISION.read_text())
    if proposal["grid"] != WALL or proposal["rectangle_order"] != ["left", "right", "top", "bottom"]:
        raise ValueError(f"Unexpected collision format in {MOUNTAIN_COLLISION}")
    paint = []
    offset = 0
    for section, west, east in spans:
        for left, right, top, bottom in proposal[section]["solids"]:
            left, right = max(left, west), min(right, east)
            if left < right:
                paint.append(("Collision", 1, (offset + left - west, zero_y - top), (right - left, top - bottom)))
        offset += east - west
    _, width, _ = ROOMS_AT[rid]
    entities = [
        f'( type: "PlayerStart", px: [{spawn_x}, {zero_y - spawn_y - 46}], size: [28, 46], fields: ( name: "{rid}_spawn" ) ),',
    ]
    for side, title, landing_y, target, open_sky in exits:
        x = 0 if side == "west" else width - WALL
        target_side = "east" if side == "west" else "west"
        floor = zero_y - landing_y
        top = max(0, ROOMS_Y[target] - ROOMS_Y[rid]) if open_sky else floor - 96
        entities.append(edge(f"{rid}_{side}", title, x, top, floor - top, target,
                             f"{target}_{target_side}", continuous=True))
    return rid, room(rid, entities + list(extra), "", paint=paint, backdrop=f"scenery_{rid}")


def mountain_enemy(rid, n, x, feet_y):
    return (f'( type: "EnemySpawn", px: [{x}, {feet_y - 52}], size: [40, 52], fields: ( name: "{rid}_mite_{n}", '
            f'brain: "dividing_mite", character_id: "npc_dividing_mite", respawn: "OnRoomReenter" ) ),')


def takagi_ascent():
    return mountain_room(TAKAGI_ASCENT, [("takagi", TAKAGI_WEST, TAKAGI_CREST)], TAKAGI_ZERO_Y, 144, 0, (
        ("west", "back to the Fibonacci Meadow", 0, MEADOW, True),
        ("east", "across the Takagi summit", TAKAGI_SUMMIT, TAKAGI_SADDLE, True),
    ), (
        find("half of a climber's lunch", "health:2", 1290, 928), mountain_enemy(TAKAGI_ASCENT, 1, 300, 1472),
    ))


def takagi_saddle():
    spans = [("takagi", TAKAGI_CREST, TAKAGI_EAST), ("cantor", CANTOR_MOUTH, CANTOR_SEAM)]
    return mountain_room(TAKAGI_SADDLE, spans, TAKAGI_ZERO_Y, 48, TAKAGI_SUMMIT, (
        ("west", "back across the Takagi summit", TAKAGI_SUMMIT, TAKAGI_ASCENT, True),
        ("east", "to Cantor Gorge", 0, CANTOR_GORGE, False),
    ), (
        *keeper("tanya_gent", 720, 416, 790), mountain_enemy(TAKAGI_SADDLE, 1, 1450, 992), mountain_enemy(TAKAGI_SADDLE, 2, 2180, 1472),
    ))


def cantor_gorge():
    return mountain_room(CANTOR_GORGE, [("cantor", CANTOR_SEAM, CANTOR_EAST)], CANTOR_ZERO_Y, 80, 0, (
        ("west", "back to the Takagi Mountains", 0, TAKAGI_SADDLE, False),
    ), (
        # The low road ends at Dusty's camp. The two tops are the reward of the climb up the knot.
        *keeper("dusty_third", 1480, 1408, 1640), mountain_enemy(CANTOR_GORGE, 1, 240, 1408),
        find("what was left of the middle", "currency:243", 968, 320), find("the other uncountable half", "currency:81", 368, 320),
        label("gorge_sign_east", 1560, 1408 - 150, "THE ROAD WAS HERE. SO WAS THE MIDDLE THIRD.", 250),
    ))


# Move the east rooms before the rooms that use their old positions.
ROOMS = (cantor_gorge, takagi_saddle, takagi_ascent, fibonacci_meadow, fractal_woods, mobius_mine, fractal_roots, conjectures,
         counting_gardens, tessellation_commons, street, hotel_square, aqueduct_end, zeno_aqueduct, gate_hall,
         cafe, surveyors_office, observatory, hotel_lobby, hotel_corridor, hotel_lift,
         hotel_ballroom, hotel_floor, guest_room, guest_room_twin, guest_suite, girdle_apartment, courtyard,
         room_barber, room_furrier, room_goras, room_twin_primes, *KNOWN_NUMBER_ROOMS, hall_stage, tower_of_hanoi, downtown)
ROOMS += haunted_wing.builders(sys.modules[__name__])
ROOMS += shifting_wing.builders(sys.modules[__name__])

#: What is painted on an IntGrid layer of a room as it is made (`room`):
#: (room, layer, value, px, size).
PAINT = [(STREET, "Climbable", 1, (x, top), (32, bottom - top)) for _name, x, top, bottom in LADDERS] + [
    # The ladder down the hole in the gate hall's floor to the Tower of Hanoi.
    (HALL, "Climbable", 1, (HANOI_SHAFT[0] + 16, ROOMS_AT[HALL][2] - 128), (32, 128)),
    (HANOI, "Climbable", 1, (HANOI_SHAFT_BELOW[0] + 16, 0), (32, ROOMS_AT[HANOI][2] - 64)),
    # The ladder up to the office's gallery, at its west end (the art's).
    (OFFICE, "Climbable", 1, (ROOMS_AT[OFFICE][1] - WALL - 380 - 8, ROOMS_AT[OFFICE][2] - INSIDE_FLOOR - 300 + GALLERY_FLOOR - 16), (32, 300 - GALLERY_FLOOR + 16)),
    # Zeno's: up the first pier from the valley to the deck (the art's).
    (ZENO, "Climbable", 1, (3200 - WALL - 96, DECK - 16), (32, ZENO_FLOOR - DECK + 16)),
    # The mine's ladder up its shaft to the woods, and on up their hole.
    (MINE, "Climbable", 1, (112, 0), (32, MINE_FLOOR)),
    (WOODS, "Climbable", 1, (WOODS_HOLE[0] + 16, WOODS_FLOOR - 64), (32, 768 - WOODS_FLOOR + 64)),
    # Down the knot's hole (over the floor, as the mine's), and up the roots' shaft.
    (WOODS, "Climbable", 1, (KNOT[0] + 16, WOODS_FLOOR - 64), (32, 768 - WOODS_FLOOR + 64)),
    (ROOTS, "Climbable", 1, (KNOT[0] + ROOMS_AT[WOODS][0] - ROOMS_AT[ROOTS][0] + 16, 0), (32, MINE_FLOOR)),
]


def home_gate_yaml() -> str:
    """Ring 7 in `gate_stack_lower`: the ring, its portal, its zone, its
    breaker and its terminal, on the floor east of the old gate."""
    floor = 736
    x = 1102
    r, zw = gates.RING, gates.ZONE_W
    top = floor - r
    terminal = gates.as_yaml("gate_stack_lower", gates.terminal("Ring 7 (Home)", "ring7_terminal", 1430, floor)).split("entities:\n", 1)[1]
    return f"""# Written by game/ambition_map_assets/ambition_content/generators/math_town/make_specs.py. Change the script, not this file.
# Ring 7 of the gate station: the Math line.
level_id: gate_stack_lower
entities:
  - type: Prop
    px: [{x}, {top}]
    size: [{r}, {r}]
    fields: {{name: "{HOME_RING}", kind: triangle_gate_ring}}
  - type: Prop
    px: [{x}, {top}]
    size: [{r}, {r}]
    fields: {{name: "{HOME_PORTAL}", kind: triangle_gate_portal}}
  - type: LoadingZone
    px: [{x + (r - zw) // 2}, {top}]
    size: [{zw}, {r}]
    fields:
      id: {HOME_ZONE}
      name: ring 7
      activation: Door
      target_room: ""
      target_zone: ""
      bidirectional: false
  - type: Switch
    px: [{x + 296}, {floor - 32}]
    size: [24, 32]
    fields:
      id: {SWITCH}
      name: Ring 7 breaker
      prompt: Throw the breaker
      action: ResetEncounter
      target_encounter: ""
  - type: DebugLabel
    px: [{x - 20}, {top - 32}]
    size: [260, 24]
    fields:
      name: gate_stack_sign_gate_seven
      text: "RING 7: the Math line (power: the breaker)"
      category: Custom
{terminal}"""


MANIFEST_LABEL_DELETE = """# Written by game/ambition_map_assets/ambition_content/generators/math_town/make_specs.py. Change the script, not this file.
# The old "Manifest Office (TBD)" sign stood where Gate 7 stands; the Manifest
# Office is in the Math dimension now, on the gate square.
level_id: gate_stack_lower
deletes:
  - target: {identifier: DebugLabel, match: {name: gate_stack_manifest_label}}
"""


def main(argv):
    made = []
    for build in ROOMS:
        rid, text = build()
        path = SPEC_OUT / f"{rid}_area.ron"
        path.write_text(text)
        made.append(path)
        print(path)
    gate_path = HERE / "home_gate.yaml"
    gate_path.write_text(home_gate_yaml())
    print(gate_path)
    if "--apply" in argv:
        stack_world = find_world("gate_stack_lower", directory=default_worlds_dir())
        code, _ = run("level", "add-field-def", "backdrop", "--type", "String",
                      "--doc", "Backdrop recipe for the room.", str(MATH_LDTK), "--in-place")
        if code:
            return code
        # B18: the mine's circular saw skins its damage volume with
        # circular_saw_math; the DamageVolume def carries no look field, so add
        # the same optional nullable String the other hazard worlds have.
        code, out = run("def", "update-entity", "DamageVolume", str(MATH_LDTK),
                        "--add-field", "look:String:", "--in-place")
        if code and "already" not in out and "duplicate" not in out.lower():
            return code
        for field in ("draw:String:", "scenery_depth:Float:", "flip_x:Bool:"):
            code, out = run("def", "update-entity", "Prop", str(MATH_LDTK),
                            "--add-field", field, "--in-place")
            if code and "already" not in out and "duplicate" not in out.lower():
                return code
        # A door of the hotel draws a door skin (`LoadingZonePresentation::SceneDoor`).
        code, out = run("def", "update-entity", "LoadingZone", str(MATH_LDTK),
                        "--add-field", "door_skin:String:", "--in-place")
        if code and "already" not in out and "duplicate" not in out.lower():
            return code
        # Each room's doors name the other rooms and the Home gate, so the
        # worlds are not whole until all are made: until then it is enough
        # that each room was written. The last command's check is the one
        # that must pass. `--rooms=a,b` makes only those rooms.
        hall_path = SPEC_OUT / f"{HALL_STAGE}_area.ron"
        if code := make_rooms(MATH_LDTK, [path for path in made if path != hall_path]):
            return code
        if code := make_rooms(HALL_OF_BOSSES_LDTK, [hall_path], keep_position=True):
            return code
        if HOME_ZONE not in stack_world.read_text():
            if "gate_stack_manifest_label" in stack_world.read_text():
                delete = HERE / "home_gate_manifest_sign_delete.yaml"
                delete.write_text(MANIFEST_LABEL_DELETE)
                code, _ = run("entity", "delete", str(delete), "--ldtk", str(stack_world), "--in-place")
                if code != 0:
                    return code
            code, _ = run("entity", "add", str(gate_path), "--ldtk", str(stack_world), "--in-place")
            if code != 0:
                return code
        if HALL_STAGE_DOOR not in HALL_OF_BOSSES_LDTK.read_text():
            door_path = SPEC_OUT / "hall_new_car_door.yaml"
            door_path.write_text(HALL_STAGE_DOOR_YAML)
            code, _ = run("entity", "add", str(door_path), "--ldtk", str(HALL_OF_BOSSES_LDTK), "--in-place")
            if code != 0:
                return code
        for world in (MATH_LDTK, stack_world, HALL_OF_BOSSES_LDTK):
            code, _ = run("validate", str(world))
            if code != 0:
                return code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
