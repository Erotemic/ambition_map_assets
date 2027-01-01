#!/usr/bin/env python3
"""Write the rooms of the Frontier dimension: Dry Dock, the spaceport town in
the Leaden Saddle, and Marshal Gallus's Ore Corral
(`docs/planning/game/leadensaddle.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/frontier/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/frontier/make_specs.py --apply  # and makes the rooms
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/frontier/make_specs.py --apply --hall  # add the Hall door

Run it from the repository root. Change the script, not the rooms.

The world file is `frontier.ldtk`. The gate (address LEADENSADDLE) stands on
Pad Three. The pass runs west to east; the outdoor rooms join by edges, and
the two buildings (the saloon, the livery) by doors:

                          door           door
                   [The Wet Whistle] [the livery]
                                |       |
 [Pad Three] ==== [      Main Street      ] ==== [the refinery] ==== [the Ore Corral] -grille-> [the lookout]

- `frontier_landing_pad`: the gate and its terminal on the apron, the
  clerk's booth (its roof a step up), a stack of cargo boxes, the cargo deck
  of the freighter on the next pad.
- `frontier_main_street`: a boardwalk each side (one small step up), the
  porch roofs over it, the water tower in the middle, the saloon's door and
  the livery's, the Marshal's ordinances on a board.
- `frontier_wet_whistle`, `frontier_livery`: the two interiors, each a
  balcony or a hayloft up.
- `frontier_refinery`: the flank of the east mesa, in terraces joined by
  slopes (the ground climbs 320 from west to east), pipe racks and the
  cracking tower's platforms over the terraces. The Marshal's posse
  (chickens).
- `frontier_ore_corral`: the arena. A level yard, a loading dock each side
  one jump up, a catwalk over each a double jump up. The way on to the
  lookout is behind a grille that the Marshal's defeat opens
  (`boss.cleared frontier.marshal_gallus`).
- `frontier_saddle_lookout`: the mesa path and survey decks lead to the summit.
- `frontier_high_country` (`high_country.py`): the canyon, the table with the
  cave under it, and the flume to the Capital.
- `hall_marshal_gallus_corral`: the practice corral in
  `hall_of_bosses.ldtk` (placement `hall.marshal_gallus`), and
  `hall_rocq_box_car`, the practice Rocq on his box car (`hall.rocq`).

The robot's numbers (`district_kit`): a jump rises 83, a jump and a double
jump 139; a step of 64 is one jump.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
#: The shared generator code and the authoring tool stay in the main repo.
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
TOOL_SPECS = TOOL_ROOT / "specs"
#: The area specs are made again on each run and not kept: the rooms are the truth.
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_frontier_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))
sys.path.insert(0, str(TOOL_SPECS / "gate_network"))
sys.path.insert(0, str(HERE))

from district_kit import HALL_OF_BOSSES_LDTK, WALL, WORLDS, add_entities, breakable_prop, door, edge, ensure_world, entity, held, ledge, make_rooms, prop, resident, room, run, sign, solid, start  # noqa: E402

import capital  # noqa: E402
import capital_wards  # noqa: E402
import gates  # noqa: E402
import high_belt  # noqa: E402
import high_country  # noqa: E402
import brine_mills  # noqa: E402
import gate_night  # noqa: E402
import night_mail  # noqa: E402
import rail_belt  # noqa: E402
import rail_line  # noqa: E402
from blurbs import BLURB  # noqa: E402
from props import REFINERY_STEPS, scenery  # noqa: E402

WORLD = WORLDS / "frontier.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/frontier/make_specs.py"
UID_OFFSET = 1500000

PAD = "frontier_landing_pad"
MAIN = "frontier_main_street"
WHISTLE = "frontier_wet_whistle"
LIVERY = "frontier_livery"
REFINERY = "frontier_refinery"
CORRAL = "frontier_ore_corral"
LOOKOUT = "frontier_saddle_lookout"
HALL_CORRAL = "hall_marshal_gallus_corral"
HALL_CORRAL_ENTRY = "hall_marshal_gallus_corral_entry"
HALL = "hall_of_bosses"
HALL_DOOR = "hall_to_marshal_gallus_portal"
HALL_SWITCH = "hall_marshal_gallus_life_switch"
HALL_PLACEMENT = "hall.marshal_gallus"
HALL_BOX_CAR = "hall_rocq_box_car"
HALL_ROOMS = (HALL_CORRAL, HALL_BOX_CAR)

# The first slice west of Dry Dock
# (`docs/planning/game/techno-western-frontier-first-slice.md`): Halfway
# Siding, the auxiliary gate town on the gulch rim; the Number 9 ore freight
# on the gulch floor, robbed by the Rustler; Clinker Flats down the line,
# which joins Dry Dock's Pad Three by the railhead.
STATION = "frontier_siding_station"
SIDING_STREET = "frontier_siding_street"
INN = "frontier_lie_down_inn"
TRESTLE = "frontier_siding_trestle"
SPROCKET = "frontier_sprocket_row"
SIDING_RAIL_STATION = "frontier_siding_rail_station"
TAIL = "frontier_freight_tail"
CARS = "frontier_freight_cars"
HEAD = "frontier_rustler_head"
YARD = "frontier_clinker_yard"
WORKS = "frontier_clinker_works"
ROW = "frontier_clinker_row"
RAILHEAD = "frontier_clinker_railhead"

#: The Marshal's placement. His defeat is saved under this id, and it opens
#: the corral's grille (`boss.cleared <id>`).
PLACEMENT = "frontier.marshal_gallus"

BG = "#3A2418"
#: The rooms name the Frontier's cue; `music_cues.ron` binds each room to
#: its section (the town, the saloon, the refinery, the mesa top).
TOWN_MUSIC = "leaden_saddle"
SALOON_MUSIC = TOWN_MUSIC
REFINERY_MUSIC = TOWN_MUSIC
#: The first slice's cues: the siding (its platform, the inn, the trestle,
#: Sprocket Row), the freight (the cars, the Rustler) and Clinker Flats (the
#: works, the Row); `music_cues.ron` binds each room to its section.
SIDING_MUSIC = "halfway_siding"
FREIGHT_MUSIC = "the_rustler"
FLATS_MUSIC = "clinker_flats"
#: Each room: where it is on the flat map, and its size. The outdoor rooms
#: are side by side as they are walked, their floors at one height where
#: they join; the interiors are above the street.
ROOMS_AT = {
    PAD: ((0, -768), (2000, 768)),
    MAIN: ((2000, -768), (2800, 768)),
    WHISTLE: ((2400, -1568), (1280, 576)),
    LIVERY: ((4000, -1568), (1120, 576)),
    REFINERY: ((4800, -960), (2800, 960)),
    CORRAL: ((7600, -960), (1600, 640)),
    LOOKOUT: ((9200, -960), (1600, 640)),
    high_country.RID: (high_country.AT, (high_country.WIDTH, high_country.HEIGHT)),
    brine_mills.RID: (brine_mills.AT, (brine_mills.WIDTH, brine_mills.HEIGHT)),
    high_belt.RID: (high_belt.AT, (high_belt.WIDTH, high_belt.HEIGHT)),
    night_mail.RID: (night_mail.AT, (night_mail.WIDTH, night_mail.HEIGHT)),
    gate_night.RID: (gate_night.AT, (gate_night.WIDTH, gate_night.HEIGHT)),
    HALL_CORRAL: ((0, 0), (1600, 640)),
    HALL_BOX_CAR: ((14480, 0), (2400, 768)),
    # The first slice: the siding on the rim, the trestle down to the gulch
    # floor, the freight under it, Clinker Flats and up to the pad. The tall
    # rooms hold two levels. The ring opens at the freight's head, so the
    # siding is at the east end of the map, over the freight, and Clinker Flats
    # is at the west end (`rail_belt.STAGE`).
    SIDING_RAIL_STATION: ((rail_belt.FREIGHT_X + 4400, -1536), (2880, 768)),
    STATION: ((rail_belt.FREIGHT_X - 4000, -1536), (1600, 768)),
    SIDING_STREET: ((rail_belt.FREIGHT_X - 2400, -1536), (2400, 768)),
    INN: ((rail_belt.FREIGHT_X - 2400, -2400), (1280, 576)),
    TRESTLE: ((rail_belt.FREIGHT_X, -1536), (2400, 1536)),
    SPROCKET: ((rail_belt.FREIGHT_X + 2400, -1536), (2000, 768)),
    TAIL: ((rail_belt.FREIGHT_X, 0), (2400, rail_belt.HEIGHT)),
    CARS: ((rail_belt.FREIGHT_X + 2400, 0), (2800, rail_belt.HEIGHT)),
    HEAD: ((rail_belt.FREIGHT_X + 5200, 0), (2400, rail_belt.HEIGHT)),
    YARD: ((-7200, -1536), (2400, 1536)),
    WORKS: ((-4800, -1536), (2400, 768)),
    ROW: ((-4800, -768), (2400, 768)),
    RAILHEAD: ((-2400, -1536), (2400, 1536)),
}

#: The street's floor, and the boardwalk one small step over it.
STREET = 640
PAD_LOAD_PATH = (
    ("cargo_scale", 544, 640, 576),
    ("arrivals_loading_walk", 848, 976, 528),
    ("cargo_loading_walk", 1200, 1296, 512),
    ("freighter_service_landing", 1752, 1848, 512),
    ("freighter_service_step", 1840, 1952, 576),
)
TOWER_SERVICE_PATH = (
    ("pump_supply_crate", 1616, 1712, 544),
    ("pump_lower_walk", 1584, 1680, 464),
    ("pump_upper_walk", 1456, 1568, 416),
)
BOARDWALK = STREET - 32
#: The corral: its floor 64 over the room's bottom (the Rhai script's
#: `FLOOR_INSET`), the docks a jump over it, the catwalks a double jump over them.
CORRAL_FLOOR = 576
DOCK = CORRAL_FLOOR - 64
CATWALK = DOCK - 128
DOCK_W = 224
#: The Marshal's body box (`boss_sheets.ron`: the frame is drawn 5/3 of it tall).
MARSHAL_W, MARSHAL_H = 96, 140

#: The steepest a path may climb (Hobford's rule): about 23 degrees.
MAX_SLOPE = 0.42
SLOPE_STUB = 32


def slope(name, x0, y0, x1, y1):
    """A path that climbs or falls, west to east, as the hill it is (filled
    under). Each end meets the flat top of a block."""
    if x1 <= x0 or abs(y1 - y0) > MAX_SLOPE * (x1 - x0):
        raise SystemExit(f"{name}: ({x0},{y0}) to ({x1},{y1}) is steeper than {MAX_SLOPE} or not west to east")
    if any(v % 16 for v in (x0, y0, x1, y1)):
        raise SystemExit(f"{name}: ({x0},{y0}) to ({x1},{y1}) has an end off the 16 px grid")
    points = f"{x0 - SLOPE_STUB},{y0}; {x0},{y0}; {x1},{y1}; {x1 + SLOPE_STUB},{y1}"
    return entity("SurfaceChain", x0, min(y0, y1) - 16, 16, 16, name=name, points=points, fill=True)


def side_walls(w, h, west, east):
    """The side walls of an outdoor room, over the floor where each side's
    edge stands (`None`: a whole wall, no edge on that side)."""
    out = []
    for side, x, floor in (("west", 0, west), ("east", w - WALL, east)):
        out.append(solid(f"{side}_wall", x, 0, WALL, (floor - 96) if floor is not None else h))
    return out


def blurb(rid, x):
    """The room's blurb (`blurbs.py`): two lines under its title."""
    out = []
    for n, text in enumerate(BLURB[rid]):
        w = len(text) * 9 + 24
        out.append(entity("DebugLabel", x - w // 2, 64 + n * 24, w, 24, name=f"{rid}_blurb_{n}", text=text, category="Room"))
    return out


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x, floor - 58, 76, 58, name=name, reward=reward)


def chicken(rid, n, x, floor, hen=False):
    """One of the Marshal's posse: a game chicken that runs straight at you."""
    character = "chicken_hen" if hen else "chicken"
    return entity("EnemySpawn", x - 16, floor - 48, 32, 48, name=f"{rid}_{character}_{n}", brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def vertical_edge(zone, name, x0, x1, y, to_room, to_zone, height=16):
    """An edge exit across the top (`y` 0) or the bottom of a room."""
    return entity("LoadingZone", x0, y, x1 - x0, height, id=zone, name=name, activation="EdgeExit", target_room=to_room,
                  target_zone=to_zone, bidirectional=True)


def ramp(name, x0, y0, x1, y1):
    """A road on trestles that climbs or falls west to east (not filled under:
    the street goes on beneath it). A walker on the street steps onto its
    foot only holding up."""
    if x1 <= x0 or abs(y1 - y0) > MAX_SLOPE * (x1 - x0):
        raise SystemExit(f"{name}: ({x0},{y0}) to ({x1},{y1}) is steeper than {MAX_SLOPE} or not west to east")
    points = f"{x0},{y0}; {x1},{y1}"
    return entity("SurfaceChain", x0, min(y0, y1) - 16, 16, 16, name=name, points=points, fill=False, boarding="up")


def build(rid, e, title, music, dangerous=False, biome="frontier", extra="", back=()):
    at, size = ROOMS_AT[rid]
    text = room(rid, [*back, *scenery(rid), *e, *blurb(rid, size[0] // 2)], at=at, size=size, biome=biome, music=music, bg=BG, title=title,
                generator=GENERATOR, dangerous=dangerous, extra=extra)
    return rid, text


def landing_pad():
    rid = PAD
    w, h = ROOMS_AT[rid][1]
    floor = STREET
    e = [
        solid("apron", 0, floor, w, h - floor),
        *side_walls(w, h, floor, floor),
        edge("pad_from_railhead", "west down the line", 0, floor, RAILHEAD, "railhead_to_pad"),
        # The gate (LEADENSADDLE) and its terminal: the way in and the way home.
        *gates.as_ron(gates.ring("Pad Three Gate", "frontier_pad_gate", 96, floor, "the gate")),
        *gates.as_ron(gates.terminal("Pad Three Gate", "frontier_gate_terminal", 400, floor)),
        *rail_belt.stairs("dry_dock_station_stairs", "down to the railway platform", 1424, floor,
                           rail_belt.DRY_DOCK, "frontier_dry_dock_platform_stairs"),
        rail_line.notice(1100, floor),
        start(rid, 540, floor),
        sign("pad_sign_name", 300, floor - 360, "PAD THREE", 220),
        sign("pad_sign_toll", 300, floor - 330, "ORDINANCE 2: GATE TOLL, PAYABLE TO THE MARSHAL", 520),
        # The clerk's booth; its flat roof is a step for the bold.
        ledge("booth_roof", 640, floor - 112, 208),
        sign("pad_sign_booth", 744, floor - 152, "ARRIVALS", 140),
        # Dolores Pike, the clerk, at the booth's window.
        resident("npc_frontier_clerk", "frontier_clerk", 700, floor),
        # Cargo containers in a stack (their tops are ledges, so the art
        # draws the boxes): one jump, then one more, up to the freighter's
        # open cargo deck on the next pad.
        ledge("box_low_west", 1008, floor - 64, 128),
        ledge("box_high", 1072, floor - 128, 128),
        ledge("box_low_east", 1200, floor - 64, 112),
        ledge("freighter_cargo_deck", 1328, floor - 192, 400),
        *[ledge(name, left, top, right - left) for name, left, right, top in PAD_LOAD_PATH],
        sign("pad_sign_ship", 1528, floor - 290, "HOLD 2: FEED, BOLTS, MAIL", 300),
        edge("pad_to_street", "into town", w - WALL, floor, MAIN, "street_from_pad"),
    ]
    return build(rid, e, "PAD THREE", TOWN_MUSIC)


#: Not here while the comet has its guests (`comet/make_specs.py`, `AT_DINNER`).
NOT_AT_DINNER = "not world.flag_set comet_guests_ready or world.flag_set comet_dinner_over"


def main_street():
    rid = MAIN
    w, h = ROOMS_AT[rid][1]
    floor = STREET
    porch = BOARDWALK - 112
    tower = porch - 96
    e = [
        solid("street", 0, floor, w, h - floor),
        *side_walls(w, h, floor, floor),
        edge("street_from_pad", "to Pad Three", 0, floor, PAD, "pad_to_street"),
        edge("street_to_refinery", "to the refinery", w - WALL, floor, REFINERY, "refinery_from_street"),
        start(rid, 100, floor),
        resident("npc_frontier_deputy", "frontier_deputy", 1148, floor,
                 id="street_deputy", facing="Right"),
        breakable_prop("street_fire_bucket", "western_bucket", 1244, floor, 28, 32,
                       max_hp=1.0, respawn="OnRoomReload", draw="Structure"),
        sign("ordinance_7", 1320, floor - 100, "7. DAMAGE TO THE FIRE BUCKET COSTS THREE COINS.", 520),
        # The boardwalks in front of the shops, and the porch roofs over them.
        solid("boardwalk_west", 160, BOARDWALK, 960, floor - BOARDWALK),
        solid("boardwalk_east", 1616, BOARDWALK, 1040, floor - BOARDWALK),
        ledge("porch_saloon", 208, porch, 400),
        ledge("porch_store", 672, porch, 400),
        ledge("porch_livery", 1664, porch, 432),
        ledge("porch_assay", 2160, porch, 432),
        *[ledge(name, left, top, right - left) for name, left, right, top in TOWER_SERVICE_PATH],
        # The water tower in the middle of the street, its walk a double
        # jump over the porch roofs' height, reached from the store's porch.
        ledge("water_tower_walk", 1200, tower, 240),
        chest("a strongbox someone hid up the water tower", "currency:30", 1282, tower),
        # The saloon and the livery: buildings, so their ways in are doors.
        door("street_saloon_door", "into The Wet Whistle", 392, BOARDWALK, WHISTLE, "whistle_door"),
        sign("street_sign_saloon", 416, porch - 32, "THE WET WHISTLE", 240),
        door("street_livery_door", "into the livery", 1880, BOARDWALK, LIVERY, "livery_door"),
        sign("street_sign_livery", 1904, porch - 32, "BELL'S LIVERY: MULES BY THE DAY", 340),
        sign("street_sign_store", 872, porch - 32, "DRY GOODS AND PARTS", 260),
        sign("street_sign_assay", 2376, porch - 32, "ASSAY OFFICE", 200),
        # The Marshal's ordinances on a board by the water tower.
        sign("ordinance_title", 1320, floor - 200, "ORDINANCES OF DRY DOCK, BY ORDER OF THE MARSHAL", 520),
        sign("ordinance_1", 1320, floor - 172, "1. DAWN IS WHEN THE MARSHAL'S WHISTLE BLOWS.", 480),
        sign("ordinance_4", 1320, floor - 148, "4. NO TRAVELLERS PAST THE REFINERY AFTER THE WHISTLE.", 560),
        sign("ordinance_9", 1320, floor - 124, "9. NOBODY CROWS BUT THE MARSHAL.", 380),
    ]
    return build(rid, e, "MAIN STREET, DRY DOCK", TOWN_MUSIC)


def interior_shell(w, h, floor):
    return [
        solid("floor", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, floor - 32),
        solid("east_wall", w - WALL, 32, WALL, floor - 32),
    ]


def whistle_trio(y):
    """The trio of the Wet Whistle on its stage at `y`, and what they play
    (`npc_lives.ron`, `bands.ron`). They rest on the stage, before noon."""
    spot = lambda name, x: entity("DebugLabel", x, y - 1, 1, 1, name=name, text="")
    trio = (("pianist", 1088, 72), ("drummer", 1180, 64), ("bassist", 1236, 72))
    return [
        prop("whistle_stage_piano", "saloon_upright_piano", 1016, y - 72, 60, 72, draw="Structure"),
        prop("whistle_stage_drums", "saloon_drum_kit", 1112, y - 66, 78, 66, draw="Structure"),
        spot("whistle_stage_bass", 1222),
        spot("whistle_stage_arrival", 1090),
        entity("GroundItem", 1198, y - 14, 48, 14, name="Bass guitar", id="whistle_loose_bass", held_item="band_bass"),
        *[row for role, x, h in trio for row in (
            spot(f"whistle_{role}_rest", x),
            resident(f"npc_frontier_{role}", f"frontier_{role}", x, y, brain="keeps_to_its_tasks", h=h))],
    ]


def saloon_dressing(floor, balcony):
    """The Wet Whistle, furthest back first: each piece is a prop of its own
    (`targets/props/frontier_saloon_props.py`), so move or repeat it here.

    What a brawl would break, breaks: glass, chairs, tables and the Marshal's
    picture. They are back when the room loads again."""
    count = iter(range(1000))

    def put(kind, x, y, w, h, **fields):
        return prop(f"{kind}_{next(count)}", kind, x, y, w, h, draw="Structure", **fields)

    def loose(kind, x, y, w, h, hp=1, name=None, **fields):
        return breakable_prop(name or f"whistle_{kind.removeprefix('saloon_')}_{next(count)}", kind, x, y + h, w, h, max_hp=float(hp),
                              respawn="OnRoomReload", draw="Structure", **fields)

    def light(name, x, y, radius, color="#ffc981", intensity=0.7):
        return entity("LightSource", x - 16, y - 16, 32, 32, name=name, radius=radius, color=color, intensity=intensity)

    stage = floor - 48
    return [
        # The land outside shows in the windows of the gallery.
        *[put("saloon_wall_window_bay" if i in (1, 2, 3) else "saloon_wall_bay", 16 + 192 * i, 32, 192, 480) for i in range(6)],
        *[part for x in (266, 458, 650) for part in (loose("saloon_pane", x + 8, 204, 60, 96), put("saloon_window", x, 196, 76, 116))],
        # The last bay, cut by the east wall.
        put("saloon_wall_bay", 1072, 32, 192, 480),
        *[put("saloon_pilaster", x, 32, 26, 480) for x in (227, 751, 989)],
        put("saloon_price_board", 110, 108, 660, 44),
        put("saloon_departures", 120, 196, 88, 62),
        loose("saloon_marshal_portrait", 482, 392, 54, 68),
        # Its foot is behind the bar.
        put("saloon_back_bar", 768, 204, 232, 262),
        loose("saloon_mirror", 838, 272, 92, 128, name="whistle_mirror"),
        put("saloon_till", 894, 379, 32, 32),
        *[loose(f"saloon_bottles_{kind}", x, 204 + shelf - 34, 40, 34) for kind, x, shelf in (
            ("rye", 781, 121), ("gin", 781, 161), ("port", 781, 201),
            ("gin", 947, 121), ("rye", 947, 161), ("coolant", 947, 201))],
        # The gallery, its posts, and the walk from it to the bar.
        *[put("saloon_rail", 240 + 128 * i, balcony - 34, 128, 34) for i in range(4)],
        *[put("saloon_post", x, balcony, 16, floor - balcony) for x in (240, 408, 576, 728)],
        *[put("saloon_knee", x, balcony + 6, 34, 34) for x in (255, 423, 591)],
        put("saloon_knee", 695, balcony + 6, 34, 34, flip_x=True),
        put("saloon_post", 684, floor - 80, 16, 80),
        put("saloon_bar_counter", 776, floor - 48, 216, 48),
        put("saloon_beer_tap", 806, floor - 78, 28, 30),
        *[loose("saloon_mug", x, floor - 62, 11, 14) for x in (842, 857)],
        loose("saloon_egg_jar", 932, floor - 71, 17, 23),
        *[loose("saloon_card_table", x, floor - 32, 84, 32, hp=2) for x in (300, 544)],
        *[loose("saloon_chair", x, floor - 38, 25, 38, flip_x=turned) for x, turned in ((282, False), (377, True), (526, False), (621, True))],
        put("saloon_spittoon", 752, floor - 16, 20, 16),
        # The stage.
        put("saloon_drape", 1004, stage - 268, 64, 270),
        put("saloon_drape", 1200, stage - 268, 64, 270, flip_x=True),
        put("saloon_valance", 1002, stage - 284, 264, 66),
        put("saloon_notice", 1008, stage - 192, 248, 30),
        put("saloon_stage_front", 1002, stage - 1, 264, 50),
        *[put("saloon_footlight", x, stage - 11, 16, 12) for x in (1098, 1188)],
        *[put("saloon_wheel_lamp", x, 32, 160, 108) for x in (412, 804)],
        light("whistle_lamp_gallery", 492, 100, 300),
        light("whistle_lamp_bar", 884, 100, 300),
        light("whistle_lamp_stage", 1134, stage - 60, 210, "#ffd9a0"),
        light("whistle_coolant", 967, 396, 80, "#6fe3da", 0.4),
    ]


def wet_whistle():
    rid = WHISTLE
    w, h = ROOMS_AT[rid][1]
    floor = 512
    balcony = floor - 160
    e = saloon_dressing(floor, balcony) + interior_shell(w, h, floor) + [
        door("whistle_door", "out to Main Street", 64, floor, MAIN, "street_saloon_door"),
        start(rid, 150, floor),
        # Mae behind the bar; Elias at a table.
        resident("npc_frontier_barkeep", "frontier_barkeep", 884, floor),
        resident("npc_frontier_prospector", "frontier_prospector", 380, floor, present_when=NOT_AT_DINNER),
        # The evening of the date (`cutscenes/west.ron`): where Fia and Galwah
        # stand, and the two at the back table.
        *(entity("DebugLabel", x, floor - 24, 1, 1, name=name, text="") for name, x in (("whistle_galwah", 706), ("whistle_fia", 746))),
        *(resident(who, says, x, floor, w=w, h=h,
                   present_when="world.flag_set west_date_agreed and not world.flag_set west_date_over")
          for who, says, x, w, h in (("card_shark", "whistle_card_shark", 496, 36, 76), ("loan_shark", "whistle_loan_shark", 588, 44, 84))),
        # The entrance steps and the bar lead up to the gallery.
        ledge("whistle_entry_step", 144, 448, 80),
        ledge("whistle_entry_landing", 176, 400, 64),
        ledge("whistle_stair", 672, floor - 80, 104),
        ledge("whistle_bar", 776, floor - 48, 216),
        ledge("whistle_balcony", 240, balcony, 512),
        # The stage at the east end, where the piano is.
        solid("whistle_stage", 1008, floor - 48, w - WALL - 1008, 48),
        *whistle_trio(floor - 48),
        sign("whistle_sign_drinks", 440, 120, "WATER 2  -  COFFEE 3  -  WHISKEY 5  -  COOLANT (DO NOT DRINK) 1", 640),
        sign("whistle_sign_piano", 1132, floor - 235, "PLEASE DO NOT SHOOT THE PIANO", 300),
    ]
    e = held(e, "oak", only=("whistle_entry_step", "whistle_entry_landing"))
    return build(rid, e, "THE WET WHISTLE", SALOON_MUSIC, biome="frontier_interior",
                 extra='\n    backdrop: "frontier",')


def furnisher(rid, floor):
    """`put` a piece of `targets/props/frontier_furniture_props.py` in a room,
    its foot `up` over the floor; `loose` one that breaks; hang a `lamp`."""
    count = iter(range(1000))
    look = lambda kind: kind if kind.startswith("workshop_") else f"western_{kind}"

    def put(kind, x, up, pw, ph, **fields):
        return prop(f"{rid}_{kind}_{next(count)}", look(kind), x, floor - up - ph, pw, ph, draw="Structure", **fields)

    def loose(kind, x, up, pw, ph, hp=1):
        return breakable_prop(f"{rid}_{kind}_{next(count)}", look(kind), x, floor - up, pw, ph, max_hp=float(hp),
                              respawn="OnRoomReload", draw="Structure")

    def lamp(x, up, radius, intensity=0.6):
        return entity("LightSource", x - 16, floor - up - 16, 32, 32, name=f"{rid}_lamp_{next(count)}", radius=radius,
                      color="#ffc981", intensity=intensity)

    return put, loose, lamp


def livery_dressing(floor, loft):
    """Bell's Livery: two mules look out of three stalls, the hay is on the
    loft, and the tack is under it."""
    put, loose, lamp = furnisher(LIVERY, floor)
    up = floor - loft
    return [
        *[put("barn_wall", 16 + 136 * i, 0, 136, 480) for i in range(8)],
        put("board", 34, floor - 146, 532, 32),
        put("workshop_bay_door", 30, 0, 116, 140),
        put("mule_brown", 174, 48, 54, 66),
        put("mule_grey", 392, 48, 54, 66, flip_x=True),
        *[put("stall", x, 0, 104, 92) for x in (148, 252, 356)],
        put("harness", 584, 30, 60, 66),
        put("saddle", 660, 0, 52, 44),
        put("trough", 770, 0, 84, 28),
        *[put("post", x, 0, 14, up - 26) for x in (566, 742, 906, 1022)],
        put("gallery", 560, up - 30, 160, 30), put("gallery", 720, up - 30, 160, 30), put("gallery", 880, up - 30, 160, 30),
        *[put("bale", x, up + y, 48, 32) for x, y in ((596, 0), (646, 0), (880, 0), (930, 0), (980, 0), (904, 32), (954, 32), (928, 64))],
        put("tack_box", 464, 0, 48, 64),
        *[put("bale", x, y, 48, 32) for y in (0, 32) for x in (1008, 1056)],
        *[put("hay", x, 0, 72, 14) for x in (232, 560, 850, 930)],
        put("hay", 700, up, 72, 14),
        loose("bucket", 722, 0, 18, 22), loose("bucket", 866, 0, 18, 22),
        loose("lantern", 640, up - 70, 20, 40), loose("lantern", 830, up - 70, 20, 40),
        put("lantern", 300, 180, 20, 40),
        lamp(650, up - 58, 230), lamp(840, up - 58, 230), lamp(310, 192, 320),
    ]


def livery():
    rid = LIVERY
    w, h = ROOMS_AT[rid][1]
    floor = 512
    loft = floor - 128
    e = livery_dressing(floor, loft) + interior_shell(w, h, floor) + [
        capital.threshold("livery_door", "out to Main Street", 88, MAIN, "street_livery_door", floor),
        start(rid, 150, floor),
        ledge("livery_west_step", 464, floor - 64, 48),
        # Gus Bell, by the stalls.
        resident("npc_frontier_liveryman", "frontier_liveryman", 300, floor),
        ledge("livery_hayloft", 560, loft, 480),
        resident("mechanical_bull", "frontier_mechanical_bull", 785, loft, w=120, h=86),
        ledge("livery_east_bales", 1008, floor - 64, w - WALL - 1008),
        sign("livery_sign_rules", 300, 120, "MULES BY THE DAY. RETURN WITH THE SAME NUMBER OF LEGS.", 560),
    ]
    climb = '( kind: "Ladder", px: [528, 352], size: [32, 160] )'
    return build(rid, e, "BELL'S LIVERY", TOWN_MUSIC, biome="frontier_interior",
                 extra=f"\n    intgrid: (climbable: [{climb}]),")


def refinery():
    rid = REFINERY
    w, h = ROOMS_AT[rid][1]
    west, t1, t2, shelf = 832, 704, 576, 512
    e = [
        *side_walls(w, h, west, shelf),
        edge("refinery_from_street", "back to Main Street", 0, west, MAIN, "street_to_refinery"),
        edge("refinery_to_corral", "on to the Ore Corral", w - WALL, shelf, CORRAL, "corral_from_refinery"),
        start(rid, 120, west),
        solid("gate_yard", 0, west, 400, h - west),
        # Ruth Harlan, the night-shift foreman, at the foot of the road.
        resident("npc_frontier_foreman", "frontier_foreman", 290, west),
        slope("lower_road", 400, west, 800, t1),
        solid("terrace_tanks", 800, t1, 480, h - t1),
        slope("upper_road", 1280, t1, 1600, t2),
        solid("terrace_tower", 1600, t2, 560, h - t2),
        solid("corral_shelf", 2160, shelf, w - 2160, h - shelf),
        # The walkway crosses from the tanks to the upper road.
        ledge("pipe_rack_walk", 880, t1 - 128, 720),
        # A hot grate in the tank terrace road: steam escapes through it and
        # burns. It sits 40 pixels past the road foot and 40 pixels west of
        # the chickens, so the landing and the NPC path stay clear. Jump the
        # span; the pipe rack walk above is a one-way platform and does not
        # block the jump.
        entity("DamageVolume", 840, t1 - 16, 160, 16, name="refinery_hot_grate", damage=1.0,
               look="surface_grate_active"),
        # The cracking tower's platforms over the upper terrace.
        ledge("tower_platform_low", 1696, t2 - 128, 208),
        ledge("tower_platform_high", 1824, t2 - 256, 176),
        chest("the night shift's tip jar", "currency:40", 1874, t2 - 256),
        chicken(rid, 1, 1040, t1),
        chicken(rid, 2, 1120, t1, hen=True),
        chicken(rid, 3, 1760, t2),
        chicken(rid, 4, 2040, t2, hen=True),
        chicken(rid, 5, 2440, shelf),
        sign("refinery_sign_name", 600, west - 260, "DRY DOCK REFINERY  -  NO OPEN FLAME", 440),
        sign("refinery_sign_shift", 1440, t1 - 300, "THE SHIFT STARTS AT THE WHISTLE", 360),
        sign("refinery_sign_corral", 2480, shelf - 200, "ORE CORRAL  -  MARSHAL'S BUSINESS", 360),
    ]
    e.extend(ledge(f"refinery_step_{i}", x, y, 72) for i, (x, y) in enumerate(REFINERY_STEPS))
    return build(rid, e, "THE REFINERY", REFINERY_MUSIC, dangerous=True, biome="frontier_refinery")


def corral_floor_plan(rid, placement, west_way):
    """The corral: the yard, the two docks and their catwalks, the Marshal.
    The main game's and the hall's copy share it. `west_way` is the entity
    of the way in on the west dock."""
    w, h = ROOMS_AT[rid][1]
    return [
        solid("yard", 0, CORRAL_FLOOR, w, h - CORRAL_FLOOR),
        solid("west_wall", 0, 0, WALL, DOCK - 96),
        solid("west_dock", WALL, DOCK, DOCK_W, CORRAL_FLOOR - DOCK),
        solid("east_dock", w - WALL - DOCK_W, DOCK, DOCK_W, CORRAL_FLOOR - DOCK),
        # The catwalks stop short of the walls: the east one must clear the
        # lintel over the corral's gate.
        ledge("west_catwalk", 96, CATWALK, 256),
        ledge("east_catwalk", w - 96 - 256, CATWALK, 256),
        west_way,
        start(rid, 200, DOCK),
        entity("BossSpawn", w // 2 - MARSHAL_W // 2, CORRAL_FLOOR - MARSHAL_H, MARSHAL_W, MARSHAL_H, name="Marshal Gallus",
               brain="PhaseScript:marshal_gallus", encounter_id=placement),
    ]


def ore_corral():
    rid = CORRAL
    w, h = ROOMS_AT[rid][1]
    grille_x = w - WALL - 64
    e = corral_floor_plan(rid, PLACEMENT, edge("corral_from_refinery", "back to the refinery", 0, DOCK, REFINERY,
                                               "refinery_to_corral")) + [
        solid("east_wall", w - WALL, 0, WALL, DOCK - 96),
        # The way in shuts behind the player while the Marshal fights, so a
        # knockback cannot carry them out by the west edge; it is open while
        # he sleeps and again once he falls.
        entity("LockWall", WALL, DOCK - 112, WALL, 112, id="corral_west_gate", name="the corral's west gate",
               gated_by=f"boss.at_rest {PLACEMENT}", look="temple_gate_iron"),
        # The corral's gate to the mesa top, shut until the Marshal falls.
        entity("LockWall", grille_x, DOCK - 112, WALL, 112, id="corral_lookout_grille", name="the corral's gate",
               gated_by=f"boss.cleared {PLACEMENT}", look="temple_gate_iron"),
        solid("grille_lintel", grille_x, 0, WALL, DOCK - 112),
        edge("corral_to_lookout", "up to the lookout", w - WALL, DOCK, LOOKOUT, "lookout_from_corral"),
    ]
    return build(rid, e, "THE ORE CORRAL", REFINERY_MUSIC, dangerous=True, biome="frontier_refinery")


def hall_corral():
    """The Hall of Bosses' copy of the corral: a practice Marshal of its own
    (`hall.marshal_gallus`), its door back to the hall and no way on."""
    rid = HALL_CORRAL
    w, h = ROOMS_AT[rid][1]
    e = corral_floor_plan(rid, HALL_PLACEMENT, door(HALL_CORRAL_ENTRY, "back to the hall", 48, DOCK, HALL, HALL_DOOR)) + [
        solid("east_wall", w - WALL, 0, WALL, CORRAL_FLOOR),
        solid("west_wall_low", 0, DOCK - 96, WALL, 96),
    ]
    at, size = ROOMS_AT[rid]
    text = room(rid, scenery(rid) + e, at=at, size=size, biome="frontier_refinery", music=REFINERY_MUSIC, bg=BG,
                title="MARSHAL GALLUS (PRACTICE)", generator=GENERATOR, dangerous=True,
                extra="\n    practice: true,")
    return rid, text


def hall_box_car():
    """The Hall of Bosses' copy of Rocq's box car: the tail of the freight,
    parked, with the door on its flat car."""
    rid = HALL_BOX_CAR
    at, size = ROOMS_AT[rid]
    w, h = size
    e = scenery(TAIL) + [clear(line) for line in tail_cars(w)] + [
        clear(solid("boarding_step", WALL, FLAT, 32 - WALL, 16)),
        solid("west_wall", 0, 0, WALL, h), solid("east_wall", w - WALL, 0, WALL, h),
        solid("trackbed", WALL, 720, w - 2 * WALL, h - 720),
        entity("BossSpawn", 1256 - 48, 480 - 140, 96, 140, name="Rocq", brain="PhaseScript:rocq", encounter_id="hall.rocq"),
        door(f"{rid}_entry", "back to the hall", 2260, FLAT, HALL, "hall_to_rocq_portal"),
        start(rid, 2190, FLAT),
    ]
    text = room(rid, e, at=at, size=size, biome="frontier", music=FREIGHT_MUSIC, bg=BG, title="ROCQ (PRACTICE)",
                generator=GENERATOR, dangerous=True, extra=f"\n    practice: true,{TAIL_LADDERS}")
    return rid, text


def saddle_lookout():
    rid = LOOKOUT
    w, h = ROOMS_AT[rid][1]
    low, top = DOCK, DOCK - 128
    e = [
        *side_walls(w, h, low, top),
        edge("lookout_east", "on over the canyon", w - WALL, top, high_country.RID, "high_country_west"),
        edge("lookout_from_corral", "down to the corral", 0, low, CORRAL, "corral_to_lookout"),
        start(rid, 120, low),
        *high_belt.foot(rid, 162, low),
        solid("mesa_shelf", 0, low, 480, h - low),
        slope("summit_path", 480, low, 800, top),
        solid("summit", 800, top, w - 800, h - top),
        ledge("survey_west_deck", 272, 448, 128),
        ledge("survey_middle_deck", 448, 384, 144),
        ledge("survey_rim_deck", 640, 320, 176),
        ledge("lookout_roof", 880, 272, 240),
        chest("the gate tolls", "currency:150", 1340, top),
        sign("lookout_sign", 1100, top - 240, "THE LEADEN SADDLE: THE TOWN, THE PADS, THE PASS", 520),
    ]
    return build(rid, e, "THE MESA TOP", TOWN_MUSIC)


def high_road():
    e = high_country.entities((LOOKOUT, "lookout_east"), (capital.TERMINUS, f"{capital.TERMINUS}_west"))
    rid = high_country.RID
    return rid, room(rid, [*e, *blurb(rid, 2800)], at=high_country.AT, size=(high_country.WIDTH, high_country.HEIGHT), biome="frontier",
                     music="halfway_siding", bg=BG, title="The High Country", generator=GENERATOR, dangerous=True, zoom=2.0,
                     extra='\n    backdrop: "frontier_rail_belt",')


def high_line():
    rid = high_belt.RID
    return rid, room(rid, [*high_belt.entities(), *blurb(rid, 3700)], at=high_belt.AT, size=(high_belt.WIDTH, high_belt.HEIGHT),
                     biome=high_belt.BIOME, music="one_click_missing", bg="#1e1446", title="The High Belt", generator=GENERATOR, dangerous=True, zoom=2.0,
                     extra='\n    backdrop: "frontier_orbit",')


def night_mail_train():
    rid = night_mail.RID
    return rid, room(rid, night_mail.entities(), at=night_mail.AT, size=(night_mail.WIDTH, night_mail.HEIGHT), biome="frontier",
                     music="the_rustler", bg=BG, title="The Night Mail", generator=GENERATOR, dangerous=True, zoom=1.9,
                     extra='\n    backdrop: "frontier_rail_belt",')


def gate_by_night():
    rid = gate_night.RID
    return rid, room(rid, gate_night.entities(), at=gate_night.AT, size=(gate_night.WIDTH, gate_night.HEIGHT), biome="frontier",
                     music="leaden_saddle", bg="#634852", title="The Iron Road Gate, by Night", generator=GENERATOR, dangerous=True, zoom=1.9,
                     extra='\n    backdrop: "frontier_capital",')


def mill_road():
    e = brine_mills.entities((capital.COPPER_WARD, f"{capital.COPPER_WARD}_east"), (STATION, "station_west"))
    rid = brine_mills.RID
    return rid, room(rid, [*e, *blurb(rid, 1300)], at=brine_mills.AT, size=(brine_mills.WIDTH, brine_mills.HEIGHT), biome=brine_mills.BIOME,
                     music="halfway_siding", bg=BG, title="The Brine Mills", generator=GENERATOR, dangerous=True, zoom=2.0,
                     extra='\n    backdrop: "frontier_rail_belt",')


# ---------------------------------------------------------------------------
# The first slice: Halfway Siding, the Number 9 freight, Clinker Flats
# ---------------------------------------------------------------------------

#: The siding's floor, its platform and boardwalks a step over it, the porch
#: roofs (as Dry Dock's street).
RIM = STREET


def siding_station():
    """The auxiliary gate (SIDING) and its terminal on the apron at the west
    end, the rail halt's platform and station house, the agent at her
    window."""
    rid = STATION
    w, h = ROOMS_AT[rid][1]
    floor = RIM
    platform = floor - 32
    e = [
        solid("apron", 0, floor, w, h - floor),
        edge("station_west", "to the brine mills", 0, floor, brine_mills.RID, "brine_mills_east"),
        *gates.as_ron(gates.ring("Halfway Siding Gate", "frontier_siding_gate", 96, floor, "the gate")),
        *gates.as_ron(gates.terminal("Halfway Siding Gate", "frontier_siding_terminal", 420, floor)),
        start(rid, 520, floor),
        sign("station_sign_gate", 633, 419, "SIDING GATE", 150),
        sign("station_sign_rest", 633, 449, "INN TO THE EAST", 154),
        # Level ground between the east ramp and the street edge: a walker
        # plans its way out from a floor, not from the foot of a slope.
        slope("station_west_ramp", 544, floor, 640, platform),
        solid("station_platform", 640, platform, 720, floor - platform),
        slope("station_east_ramp", 1360, platform, 1456, floor),
        ledge("station_roof", 720, platform - 160, 480),
        ledge("baggage_table", 576, platform - 48, 64),
        ledge("baggage_awning", 640, platform - 112, 96),
        ledge("trunks_low", 1232, platform - 48, 96),
        ledge("trunks_high", 1280, platform - 112, 96),
        sign("station_sign_name", 960, 385, "HALFWAY SIDING", 260),
        sign("station_sign_times", 1360, 405, "NO. 9 ORE FREIGHT TO THE GULCH   9:40", 396),
        # Augusta Pell, the agent, at the ticket window.
        resident("npc_frontier_station_agent", "frontier_station_agent", 900, platform),
        # The night of the operation, and what it leaves.
        *(resident(who, "siding_waits", x, y, w=36, h=h, present_when="world.flag_set west_at_the_siding and not world.flag_set west_independent")
          for who, x, y, h in (("npc_oiler", 350, floor, 69), ("npc_fia_touched", 500, floor, 64), ("npc_frontier_sheriff", 556, floor - 4, 66),
                               ("npc_frontier_engine_driver", 740, platform, 66), ("npc_authority_soldier", 800, platform, 70))),
        rail_line.hidden("siding_stand", 340, floor, 160),
        prop("siding_stream", "frontier_high_stream", 430, floor - 100, 66, 48, present_when="world.flag_set west_void_stream", flip_x=True),
        prop("siding_sovereign", "workshop_sovereign", 431, floor - 86, 42, 34, present_when="world.flag_set west_independent"),
        prop("siding_banner", "frontier_west_banner", 700, platform - 176, 56, 134, present_when="world.flag_set west_independent"),
        entity("DebugLabel", 360, floor - 24, 1, 1, name="alice_station_rest", text=""),
        entity("DebugLabel", 440, floor - 24, 1, 1, name="bob_station_rest", text=""),
        edge("station_to_street", "into town", w - WALL, floor, SIDING_STREET, "street_from_station", h=floor),
    ]
    return build(rid, e, "HALFWAY SIDING STATION", SIDING_MUSIC, biome="frontier_siding")


def siding_street():
    """The one street: the inn (a door), the mercantile, the windmill and its
    trough, the telegraph office, the signpost to the trestle."""
    rid = SIDING_STREET
    w, h = ROOMS_AT[rid][1]
    floor = RIM
    walk = floor - 32
    porch = walk - 112
    e = [
        solid("street", 0, floor, w, h - floor),
        solid("east_wall", w - WALL, 0, WALL, floor - 96),
        edge("street_from_station", "to the station", 0, floor, STATION, "station_to_street", h=floor),
        edge("street_to_trestle", "to the trestle", w - WALL, floor, TRESTLE, "trestle_from_street"),
        start(rid, 48, floor),
        # Keep the gate party on level ground until each body clears the arrival.
        slope("inn_ramp", 128, floor, 208, walk),
        solid("boardwalk_west", 208, walk, 880, floor - walk),
        slope("mercantile_ramp", 1088, walk, 1168, floor),
        slope("telegraph_ramp", 1360, floor, 1440, walk),
        solid("boardwalk_east", 1440, walk, 720, floor - walk),
        slope("trestle_road_ramp", 2160, walk, 2240, floor),
        ledge("porch_inn", 200, porch, 440),
        ledge("porch_store", 700, porch, 360),
        ledge("porch_telegraph", 1460, porch, 320),
        ledge("mercantile_supply_crate", 992, walk - 48, 80),
        ledge("telegraph_wire_reels", 1408, walk - 48, 64),
        ledge("telegraph_service_walk", 1392, porch, 64),
        ledge("windmill_platform", 1136, porch - 64, 208),
        chest("a coffee tin of coins on the windmill", "currency:15", 1206, porch - 64),
        door("street_inn_door", "into The Lie-Down Inn", 396, walk, INN, "inn_door"),
        sign("street_sign_inn", 420, porch - 44, "THE LIE-DOWN INN", 240),
        sign("street_sign_store", 880, porch - 44, "HALFWAY MERCANTILE", 240),
        sign("street_sign_telegraph", 1620, porch - 44, "TELEGRAPH", 160),
        sign("street_sign_post_1", 2064, 428, "SPROCKET ROW OVER THE TRESTLE", 410),
        sign("street_sign_post_2", 2064, 458, "RAIL TO DRY DOCK", 346),
    ]
    ladder = "\n    intgrid: (climbable: [(kind: \"Ladder\", px: [1344, 400], size: [32, 240])]),"
    return build(rid, e, "HALFWAY SIDING", SIDING_MUSIC, biome="frontier_siding", extra=ladder)


def inn_dressing(floor):
    """The Lie-Down Inn: Pearl's desk, the cots with their buckets, and the
    gallery of the rooms upstairs."""
    put, loose, lamp = furnisher(INN, floor)
    window = lambda x: (put("workshop_home_pane", x + 66, 140, 76, 116), put("workshop_home_window", x + 58, 132, 92, 132),
                        put("workshop_curtain", x + 42, 130, 36, 142), put("workshop_curtain", x + 130, 130, 36, 142, flip_x=True))
    bays = [16 + 208 * i for i in range(6)]
    return [
        *[put("inn_window_wall" if i == 0 else "inn_wall", x, 0, 208, 480) for i, x in enumerate(bays)],
        *window(bays[0]),
        put("board", 296, 366, 528, 32),
        put("workshop_street_door", 50, 0, 76, 104),
        put("umbrellas", 142, 0, 24, 46),
        put("tall_clock", 178, 0, 28, 92),
        put("keys", 262, 112, 72, 54),
        put("desk", 232, 0, 128, 44),
        put("desk_things", 234, 44, 52, 26),
        put("linen_chest", 368, 0, 80, 64),
        # The gallery, and the doors on it.
        *[put(f"flat_door_{color}", x, 128, 64, 104) for color, x in (("blue", 1008), ("green", 1100), ("red", 1190))],
        *[put("post", x, 0, 14, 98) for x in (466, 756, 1060, 1248)],
        *[put("gallery", 464 + 200 * i, 98, 200, 30) for i in range(4)],
        *[put("rail", 464 + 100 * i, 128, 100, 34) for i in range(5)],
        *[put("rail", 1096 + 84 * i, 128, 84, 34) for i in range(2)],
        put("towels", 800, 128, 84, 34),
        put("board", 566, 172, 420, 32),
        # The ward.
        *[put(f"cot_{color}", x, 0, 108, 54) for color, x in (("blue", 526), ("green", 646), ("clay", 766))],
        *[put("screen", x, 10, 40, 88) for x in (622, 742)],
        *[loose("bucket", x, 0, 18, 22) for x in (508, 636, 756, 878)],
        put("palm", 916, 0, 44, 84),
        put("linen_chest", 976, 0, 112, 64),
        *[put("sconce", x, 60, 24, 34) for x in (904, 1104)],
        lamp(300, 60, 220), lamp(916, 80, 200), lamp(1116, 80, 200), lamp(640, 260, 260, 0.4),
    ]


def lie_down_inn():
    """The recovery inn: the desk, a row of cots for the gate-sick (Alice and
    Bob on two of them), the stair to the rooms upstairs."""
    rid = INN
    w, h = ROOMS_AT[rid][1]
    floor = 512
    e = inn_dressing(floor) + interior_shell(w, h, floor) + [
        capital.threshold("inn_door", "out to the street", 88, SIDING_STREET, "street_inn_door", floor),
        start(rid, 150, floor),
        # Pearl Featherstone at her desk; where Alice and Bob rest when they
        # have walked here from the station.
        resident("npc_frontier_innkeeper", "frontier_innkeeper", 300, floor),
        entity("DebugLabel", 700, floor - 24, 1, 1, name="alice_inn_rest", text=""),
        entity("DebugLabel", 820, floor - 24, 1, 1, name="bob_inn_rest", text=""),
        ledge("linen_chest", 368, floor - 64, 80),
        ledge("inn_stair", 976, floor - 64, 112),
        ledge("inn_gallery", 464, floor - 128, w - WALL - 464),
        entity("ShrineSpawn", 1168, floor - 76, 48, 76, id="inn_recharge", name="Inn charger"),
        prop("inn_charger_slate", "workshop_slate_96", 1144, 400, 96, 32),
        sign("inn_charger_sign", 1192, 404, "CHARGER", 80),
        sign("inn_sign_rates", 560, 120, "ROOMS BY THE HOUR. A BUCKET WITH EVERY COT.", 520),
        sign("inn_sign_quiet", 776, 312, "QUIET PLEASE: GUESTS ARE GATE-SICK", 320),
    ]
    return build(rid, e, "THE LIE-DOWN INN", SIDING_MUSIC, biome="frontier_interior")


#: The trestle's deck, as the street's floor; the loose planks over the hole.
DECK = RIM
PLANKS_X0, PLANKS_X1 = 1120, 1280
WEST_HATCH, EAST_HATCH = 544, 1792
#: Where the scenes of `cutscenes/west.ron` put people on the deck.
TRESTLE_MARKS = {
    "bob_trestle_wait": 400, "trestle_bob_near": 1060,
    "planks_west": 1180, "planks_middle": 1200, "planks_east": 1220,
    "trestle_driver_near": 1340, "trestle_fireman_near": 1400, "trestle_heaver_near": 1460,
    "trestle_driver_far": 2060, "trestle_fireman_far": 2130, "trestle_heaver_far": 2200,
}
HATCH_WIDTH = 64
INSPECTION_WALK = 848


#: The Number 9 freight under the trestle (story mechanics SM1, cut T1): its
#: cars are moving platforms that ride one closed track, along the gulch and
#: back under the room, so a body that drops through the planks can land on
#: a car and ride it. Each car has its own copy of the track that starts one
#: car further along, so the cars keep their spacing.
FREIGHT_CARS = 4
FREIGHT_CAR_SIZE = (320, 32)
FREIGHT_SPACING = 360
FREIGHT_SPEED = 240
FREIGHT_TOP = 1100


def freight_under_trestle(w, h):
    car_w, car_h = FREIGHT_CAR_SIZE
    y = FREIGHT_TOP + car_h // 2
    west, east, under = -2 * car_w, w + 2 * car_w, h + 600
    e = []
    for n in range(FREIGHT_CARS):
        # Each car starts inside the room; its track runs on past the east
        # wall, under the room and back in from the west.
        x = car_w // 2 + 40 + n * FREIGHT_SPACING
        path_id = f"{TRESTLE}_freight_track_{n}"
        points = f"{x},{y};{east},{y};{east},{under};{west},{under};{west},{y}"
        e += [
            entity("KinematicPath", 0, y - 8, w, 16, name=f"freight track {n}",
                   id=path_id, points=points, speed=FREIGHT_SPEED, mode="Timetable"),
            entity("MovingPlatform", x - car_w // 2, y - car_h // 2, car_w, car_h, id=f"{TRESTLE}_freight_car_{n}",
                   name=f"freight car {n}", path_id=path_id, one_way=True, visual="history_rail_wagon"),
        ]
    return e


def siding_trestle():
    """The rail trestle's road deck over the gulch. Its loose planks (a
    one-way floor: a body that drops through them falls) are over the gulch
    floor, where the Number 9 freight passes: the bottom of the room is the
    way down onto it."""
    rid = TRESTLE
    w, h = ROOMS_AT[rid][1]
    exit_depth = 384
    e = [
        solid("deck_west_end", 0, DECK, WEST_HATCH, 32),
        solid("deck_west_span", WEST_HATCH + HATCH_WIDTH, DECK, PLANKS_X0 - WEST_HATCH - HATCH_WIDTH, 32),
        solid("deck_east_span", PLANKS_X1, DECK, EAST_HATCH - PLANKS_X1, 32),
        solid("deck_east_end", EAST_HATCH + HATCH_WIDTH, DECK, w - EAST_HATCH - HATCH_WIDTH, 32),
        ledge("west_inspection_hatch", WEST_HATCH, DECK, HATCH_WIDTH),
        ledge("east_inspection_hatch", EAST_HATCH, DECK, HATCH_WIDTH),
        # Loose: the story takes them out from under Scout
        # (`cutscenes/west.ron`, `world.erase`), and a hit does not.
        entity("BreakablePlatform", PLANKS_X0, DECK, PLANKS_X1 - PLANKS_X0, 16, id="trestle_loose_planks", name="loose planks",
               look="frontier_trestle_planks", collision="OneWayUp", trigger="OnHit", max_hp=9999.0),
        # A plank's mark is on the deck's line: `actor.landed_at` reads it.
        *(entity("DebugLabel", x, DECK - (1 if name.startswith("planks") else 24), 1, 1, name=name, text="")
          for name, x in TRESTLE_MARKS.items()),
        solid("west_inspection_walk", WEST_HATCH - 16, INSPECTION_WALK, PLANKS_X0 - WEST_HATCH + 32, 16),
        solid("east_inspection_walk", PLANKS_X1 - 16, INSPECTION_WALK, EAST_HATCH + HATCH_WIDTH + 32 - PLANKS_X1, 16),
        *side_walls(w, h, DECK, DECK),
        edge("trestle_from_street", "back to the siding", 0, DECK, SIDING_STREET, "street_to_trestle"),
        edge("trestle_to_sprocket", "on to Sprocket Row", w - WALL, DECK, SPROCKET, "sprocket_from_trestle"),
        # A falling body must stay in the exit zone while the room loads.
        vertical_edge("trestle_to_freight", "down onto the freight", WALL, w - WALL, h - exit_depth,
                      TAIL, "freight_from_trestle", height=exit_depth),
        start(rid, 120, DECK),
        sign("trestle_sign_name", 600, DECK - 200, "THE HALFWAY TRESTLE: 300 FEET TO THE GULCH FLOOR", 520),
        sign("trestle_sign_planks", PLANKS_X0 + 80, DECK - 120, "LOOSE PLANKS. STEP LIGHTLY.", 300),
        sign("trestle_sign_sprocket", 2100, DECK - 200, "SPROCKET ROW", 200),
        *freight_under_trestle(w, h),
    ]
    ladders = f"""
    intgrid: (climbable: [
        (kind: "Ladder", px: [{WEST_HATCH + 16}, 608], size: [32, 240]),
        (kind: "Ladder", px: [{EAST_HATCH + 16}, 608], size: [32, 240]),
    ]),"""
    return build(rid, e, "THE HALFWAY TRESTLE", SIDING_MUSIC, biome="frontier_siding", extra=ladders)


def sprocket_row():
    """The mechanics' street, with a raised route from the garage to the yard."""
    rid = SPROCKET
    w, h = ROOMS_AT[rid][1]
    floor = RIM
    e = [
        solid("street", 0, floor, w, h - floor),
        *side_walls(w, h, floor, floor),
        edge("sprocket_from_trestle", "back over the trestle", 0, floor, TRESTLE, "trestle_to_sprocket"),
        start(rid, 100, floor),
        sign("sprocket_sign_arch", 240, floor - 250, "SPROCKET ROW: FITTERS, SMITHS, MECHANICS", 460),
        ledge("garage_workbench", 544, floor - 48, 112),
        ledge("garage_trolley", 944, floor - 48, 80),
        ledge("hoist_beam", 672, floor - 128, 288),
        ledge("transfer_walk", 992, floor - 144, 208),
        resident("npc_frontier_mechanic", "frontier_mechanic", 760, floor),
        sign("sprocket_sign_garage", 780, floor - 260, "HETTIE GIMBAL: REPAIRS OF ALL KINDS", 400),
        ledge("yard_parts_rack", 1216, floor - 64, 96),
        solid("boiler", 1312, floor - 112, 176, 48),
        ledge("yard_valve_bench", 1488, floor - 64, 96),
        resident("train_robber", "frontier_train_robber", 1730, floor, w=220, h=132),
        edge("sprocket_to_capital", "east down the capital line", w - WALL, floor,
             SIDING_RAIL_STATION, "rail_station_from_sprocket"),
        sign("sprocket_sign_capital", 1800, floor - 230, "PASSENGER STATION  →", 310),
    ]
    return build(rid, e, "SPROCKET ROW", SIDING_MUSIC, biome="frontier_siding")


def siding_rail_station():
    rid = SIDING_RAIL_STATION
    w, h = ROOMS_AT[rid][1]
    floor = RIM
    e = [
        solid("station_road", 0, floor, w, h - floor),
        *side_walls(w, h, floor, None),
        edge("rail_station_from_sprocket", "back to Sprocket Row", 0, floor, SPROCKET, "sprocket_to_capital"),
        prop("siding_rail_depot", "frontier_belt_station_house", 860, floor - 320, 1248, 320),
        *rail_belt.stairs("siding_station_stairs", "down to the railway platform", 1880, floor,
                           rail_belt.SIDING, "frontier_siding_platform_stairs"),
        start(rid, 360, floor),
        # The Number 12's bay, and the three who ran her.
        prop("empty_engine_bay", "frontier_empty_engine_bay", 280, floor - 208, 448, 208),
        *(resident(f"npc_frontier_{who}", f"frontier_{who}", x, floor)
          for who, x in (("engine_driver", 340), ("engine_fireman", 500), ("coal_heaver", 660))),
        *(entity("DebugLabel", x, floor - 24, 1, 1, name=name, text="")
          for name, x in (("bay_driver", 340), ("bay_fireman", 500), ("bay_heaver", 660))),
        rail_line.notice(1560, floor),
        sign("siding_departures", 1880, floor - 166, "PLATFORM STAIRS  ↓", 260),
    ]
    at, size = ROOMS_AT[rid]
    return rid, room(rid, e, at=at, size=size, biome="frontier_siding", music=SIDING_MUSIC,
                     bg=BG, title="HALFWAY SIDING · PASSENGER STATION", generator=GENERATOR, zoom=2.16)

# The freight: the cars stand over the desert road.
UNDERFRAME = 672


def car(name, x0, x1, top):
    """A car's body, from its roof (or deck) down to its underframe."""
    return solid(name, x0, top, x1 - x0, UNDERFRAME - top)


def sliding_crate(rid, n, x, deck, dx, speed=70.0):
    """A crate loose on a flat car's deck: the shaking slides it `dx` and back."""
    return entity("MovingPlatform", x, deck - 64, 64, 64, id=f"{rid}_loose_crate_{n}", name=f"a loose crate {n}",
                  sweep_dx=float(dx), speed=speed, visual="frontier_loose_crate")


def clear(line):
    """`line`, a solid that the art of the train draws: no rock shows past the
    round end of a tank."""
    return line.replace("fields: ( ", 'fields: ( color: "#00000000", ', 1) if line.lstrip().startswith('( type: "Solid"') and "color:" not in line else line


def build_freight(rid, e, title, music=FREIGHT_MUSIC, extra=""):
    w, _ = ROOMS_AT[rid][1]
    ground = set(rail_belt.desert(rid, w))
    e = [line if line in ground else clear(line) for line in e]
    return build(rid, e, title, music, dangerous=True, back=rail_belt.viaduct(w),
                 extra=f'\n    backdrop: "frontier_rail_belt",{extra}')


FLAT = 608


def tail_cars(w):
    """What can be stood on of the freight's tail: its caboose, two loading cars and a flat car."""
    return [
        car("caboose_rear_deck", 32, 128, FLAT),
        car("caboose", 128, 480, 512),
        solid("cupola", 160, 448, 140, 64),
        solid("caboose_gangway", 480, FLAT, 64, 16),
        solid("box_car_1_roof", 544, 480, 480, 16),
        entity("Cabin", 544, 496, 480, 112, id="frontier_box_car_1", doors="Both"),
        car("box_car_1_deck", 544, 1024, FLAT),
        solid("box_car_gangway", 1024, FLAT, 64, 16),
        solid("box_car_2_roof", 1088, 480, 480, 16),
        entity("Cabin", 1088, 496, 480, 112, id="frontier_box_car_2", doors="Both"),
        car("box_car_2_deck", 1088, 1568, FLAT),
        solid("flat_car_gangway", 1568, FLAT, 80, 16),
        car("flat_car_1", 1648, w, FLAT),
        solid("crates_low", 1760, FLAT - 64, 128, 64),
        solid("crates_high", 1888, FLAT - 128, 80, 128),
    ]


TAIL_LADDERS = """
    intgrid: (climbable: [
        (kind: "Ladder", px: [480, 448], size: [32, 160]),
        (kind: "Ladder", px: [1040, 448], size: [32, 160]),
        (kind: "Ladder", px: [1584, 448], size: [32, 160]),
    ]),"""


def freight_tail():
    """The caboose, two loading cars, and a flat car to the east."""
    rid = TAIL
    w, h = ROOMS_AT[rid][1]
    e = rail_belt.desert(rid, w) + [
        solid("caboose_boarding_step", 0, FLAT, 32, 16),
        rail_belt.seam(rid, "rail", "west", 0, FLAT),
        vertical_edge("freight_from_trestle", "up to the trestle", WALL, w - WALL, 0, TRESTLE, "trestle_to_freight"),
        *tail_cars(w),
        # Rocq, on the roof under the trestle's hole, while Scout's fall is
        # the story (`cutscenes/west.ron`).
        entity("BossSpawn", 1256 - 48, 480 - 140, 96, 140, name="Rocq", brain="PhaseScript:rocq", encounter_id="frontier.rocq",
               present_when="world.flag_set west_fell_from_the_bridge and not world.flag_set west_thrown_from_the_freight",
               wakes_when="world.flag_set west_rocq_fight"),
        sliding_crate(rid, 1, 2080, FLAT, 200),
        start(rid, 1200, 480),
        # Hollis Teague, the brakeman, on the caboose's roof.
        resident("npc_frontier_brakeman", "frontier_brakeman", 380, 512),
        edge("freight_tail_to_cars", "along the train", w - WALL, FLAT, CARS, "freight_cars_from_tail"),
    ]
    return build_freight(rid, e, "THE NUMBER 9 FREIGHT", extra=TAIL_LADDERS)


def freight_cars():
    """The tank and ore cars, a guarded roof over a sorting car, and a flat car."""
    rid = CARS
    w, h = ROOMS_AT[rid][1]
    e = rail_belt.desert(rid, w) + [
        edge("freight_cars_from_tail", "back along the train", 0, FLAT, TAIL, "freight_tail_to_cars"),
        car("flat_car_1_end", 0, 360, FLAT),
        car("tank_car", 424, 904, 560),
        solid("tank_dome", 620, 512, 80, 48),
        car("ore_car_west", 960, 992, 560),
        solid("ore_car_bed", 992, 624, 432, UNDERFRAME - 624),
        solid("ore_car_east", 1424, 560, 32, UNDERFRAME - 560),
        solid("ore_gangway", 1456, FLAT, 48, 16),
        solid("sorting_car_roof", 1504, 496, 496, 16),
        entity("Cabin", 1504, 512, 496, 96, id="frontier_box_car_3", doors="Both"),
        car("sorting_car_deck", 1504, 2000, FLAT),
        entity("EnemySpawn", 1730 - 24, 496 - 70, 48, 70, name=f"{rid}_one_armed_bandit_0", brain="combatant",
               character_id="one_armed_bandit", respawn="OnRoomReenter"),
        solid("sorting_car_gangway", 2000, FLAT, 80, 16),
        car("flat_car_2", 2080, w, FLAT),
        solid("crates_stack", 2560, FLAT - 64, 128, 64),
        sliding_crate(rid, 1, 2140, FLAT, 300, 90.0),
        start(rid, 120, FLAT),
        edge("freight_cars_to_head", "on to the head of the train", w - WALL, FLAT, HEAD, "rustler_head_from_cars"),
    ]
    ladders = """
    intgrid: (climbable: [
        (kind: "Ladder", px: [1472, 464], size: [32, 144]),
        (kind: "Ladder", px: [2016, 464], size: [32, 144]),
    ]),"""
    return build_freight(rid, e, "THE NUMBER 9 FREIGHT", extra=ladders)


def rustler_head():
    """The head of the train: the flat car's end, the first box car, then the
    Rustler (the outlaw engine that has taken the train): its tender, its cab,
    its boiler and domes, the pilot beam over the rails. Off its front is
    Clinker Flats' yard."""
    rid = HEAD
    w, h = ROOMS_AT[rid][1]
    e = rail_belt.desert(rid, w) + [
        edge("rustler_head_from_cars", "back along the train", 0, FLAT, CARS, "freight_cars_to_head"),
        car("flat_car_2_end", 0, 300, FLAT),
        solid("crate_step", 180, FLAT - 64, 80, 64),
        rail_line.hidden("box_car_4_roof", 364, 480, 480),
        *rail_line.parked_car("frontier_box_car_4", 364, 480, 480, FLAT, "box_car_4_roof"),
        entity("EnemySpawn", 605 - 37, 480 - 96, 74, 96, name=f"{rid}_multi_armed_bandit_0", brain="combatant",
               character_id="multi_armed_bandit", respawn="OnRoomReenter"),
        car("rustler_tender", 896, 1312, 528),
        ledge("tender_hatch", 1184, 480, 112),
        # Peyote Lean, the outlaw who rides with Marshal Gallus, keeps the
        # tender: he sees anyone who comes up the train, and shoots.
        entity("EnemySpawn", 1150 - 16, 528 - 48, 32, 48, name=f"{rid}_peyote_lean", brain="combatant",
               character_id="npc_peyote_lean", respawn="OnRoomReenter"),
        solid("rustler_cab_roof", 1312, 432, 240, 16),
        car("rustler_cab_floor", 1312, 1504, 528),
        entity("SurfaceChain", 1504, 496, 16, 16, name="rustler_footplate_ramp",
               points="1472,528; 1504,528; 1552,512; 1584,512", visual="none"),
        ledge("rustler_service_step", 1552, 464, 64),
        car("rustler_boiler", 1552, 2160, 512),
        solid("steam_dome", 1700, 464, 80, 48),
        solid("sand_dome", 1880, 472, 60, 40),
        solid("smokestack", 2040, 384, 60, 128),
        car("rustler_pilot", 2160, w, FLAT),
        start(rid, 120, FLAT),
        rail_belt.seam(rid, "rail", "east", w - WALL, FLAT),
    ]
    return build_freight(rid, e, "THE RUSTLER")


#: Clinker Flats' two levels, in the tall rooms' coordinates: the street (the
#: Row's, the pad's) and the works' floor, 768 over it.
FLATS_LOW = 1408
FLATS_HIGH = 640


def clinker_yard():
    """The loading dock and the two levels of the yard."""
    rid = YARD
    w, h = ROOMS_AT[rid][1]
    dock = FLATS_LOW - 32
    road_x0, road_x1 = 496, 2384
    hatch_y = 1024
    e = [
        solid("ground", 0, FLATS_LOW, w, h - FLATS_LOW),
        solid("dock", 0, dock, 448, FLATS_LOW - dock),
        solid("west_wall", 0, 0, WALL, dock - 96),
        solid("east_wall_mid", w - WALL, FLATS_HIGH + 16, WALL, FLATS_LOW - 96 - FLATS_HIGH - 16),
        solid("east_wall_top", w - WALL, 0, WALL, FLATS_HIGH - 96),
        *rail_belt.stairs("yard_from_freight", "down to the railway platform", 170, dock,
                           rail_belt.SIDING, "frontier_clinker_platform_stairs"),
        edge("yard_to_row", "on to the Row", w - WALL, FLATS_LOW, ROW, "row_from_yard"),
        edge("yard_to_works", "on to the works", w - WALL, FLATS_HIGH, WORKS, "works_from_yard"),
        start(rid, 200, dock),
        ramp("tipple_road", road_x0, FLATS_LOW, 1424, hatch_y),
        ledge("tipple_inspection_hatch", 1424, hatch_y, 32),
        ramp("tipple_road_east", 1456, hatch_y, road_x1, FLATS_HIGH),
        solid("tipple_floor", road_x1, FLATS_HIGH, w - road_x1, 16),
        ledge("tipple_inspection_landing", 1456, 1088, 144),
        # Lou Shunter, the yardmaster, on the dock.
        resident("npc_frontier_yardmaster", "frontier_yardmaster", 330, dock, brain="walks_to_town"),
        entity("DebugLabel", 330, dock - 1, 1, 1, name="west_yardmaster_post", text="", category="Custom"),
        entity("DebugLabel", 430, dock - 1, 1, 1, name="west_yardmaster_round", text="", category="Custom"),
        sign("yard_sign_name", 300, dock - 300, "CLINKER FLATS. YARD LIMIT.", 320),
        sign("yard_sign_tipple", 1500, 900, "TIPPLE ROAD: TO THE WORKS", 300),
    ]
    ladder = "\n    intgrid: (climbable: [(kind: \"Ladder\", px: [1424, 976], size: [32, 432])]),"
    return build(rid, e, "CLINKER FLATS YARD", FLATS_MUSIC, dangerous=True, biome="frontier_works", extra=ladder)


def clinker_works():
    """The smelter floor and the crane's two gantries."""
    rid = WORKS
    w, h = ROOMS_AT[rid][1]
    floor = FLATS_HIGH
    e = [
        solid("works_floor", 0, floor, w, h - floor),
        *side_walls(w, h, floor, floor),
        edge("works_from_yard", "back to the yard", 0, floor, YARD, "yard_to_works"),
        edge("works_to_railhead", "on to the railhead", w - WALL, floor, RAILHEAD, "railhead_from_works"),
        start(rid, 100, floor),
        ledge("crane_loading_step", 608, floor - 64, 96),
        ledge("crane_gantry_west", 720, floor - 128, 464),
        ledge("crane_gantry_east", 1200, floor - 192, 368),
        chest("a pay packet left on the gantry", "currency:25", 1360, floor - 192),
        # Magda Ferro, the crane driver, at the foot of her crane.
        resident("npc_frontier_crane_driver", "frontier_crane_driver", 1700, floor),
        sign("works_sign_name", 400, floor - 320, "CLINKER FLATS SMELTER WORKS", 360),
        sign("works_sign_slag", 1100, floor - 300, "HOT SLAG. KEEP OFF THE POTS.", 320),
        # The works' own machine stands on the furnace-side floor: a guide
        # frame with one moving head. The head alone is the DamageVolume;
        # it presses from above the player's head down to flush with the
        # floor. Cross while the head is up, or walk around the frame.
        # Frame and head use the sprite renderer's native crusher assembly
        # sizes (crusher_hazards: 160x192 frame, 128x48 head) so the art and
        # the boxes agree. Head centers sit at the canonical frame-local REST
        # (80,80) and EXTENDED (80,168): retracted, the head clears the floor
        # by 88 and the 48-tall player by 40; extended, its bottom is flush
        # with the floor.
        prop("works_ore_press_frame", "crusher_ore_housing", 320, floor - 192, 160, 192),
        entity("DamageVolume", 336, floor - 136, 128, 48, name="works_ore_press", damage=1.0,
               path_points="400,528;400,616", path_speed=100.0, path_mode="PingPong",
               look="crusher_ore_head"),
    ]
    ladder = "\n    intgrid: (climbable: [(kind: \"Ladder\", px: [1568, 416], size: [32, 224])]),"
    return build(rid, e, "THE SMELTER WORKS", FLATS_MUSIC, dangerous=True, biome="frontier_works", extra=ladder)


def clinker_row():
    """The street goes past the pump. A drying deck connects the roofs."""
    rid = ROW
    w, h = ROOMS_AT[rid][1]
    floor = RIM
    hump = floor - 64
    e = [
        solid("row", 0, floor, w, h - floor),
        *side_walls(w, h, floor, floor),
        edge("row_from_yard", "back to the yard", 0, floor, YARD, "yard_to_row"),
        edge("row_to_railhead", "on to the railhead", w - WALL, floor, RAILHEAD, "railhead_from_row"),
        start(rid, 100, floor),
        ledge("wash_stand_west", 144, floor - 64, 80),
        ledge("shack_roof_1", 240, floor - 112, 320),
        ledge("shack_roof_2", 600, floor - 96, 240),
        ledge("drying_walk_west", 864, floor - 96, 144),
        ledge("drying_deck", 1040, floor - 128, 320),
        ledge("drying_walk_east", 1392, floor - 96, 184),
        slope("cinders_up", 896, floor, 1104, hump),
        solid("cinders_top", 1104, hump, 192, floor - hump),
        slope("cinders_down", 1296, hump, 1504, floor),
        ledge("shack_roof_3", 1600, floor - 112, 280),
        ledge("shack_roof_4", 1960, floor - 96, 280),
        ledge("wash_stand_east", 2264, floor - 64, 80),
        # Ida Soames, who does the Row's washing.
        resident("npc_frontier_laundress", "frontier_laundress", 1200, hump),
        sign("row_sign_name", 400, floor - 144, "THE ROW", 144),
        sign("row_sign_laundry", 1740, floor - 170, "WASHING DONE", 260),
        sign("row_sign_soot", 1740, floor - 142, "SOOT NOT GUARANTEED OUT.", 260),
    ]
    return build(rid, e, "THE ROW", FLATS_MUSIC, dangerous=True, biome="frontier_works")


def clinker_railhead():
    """The street goes below the tramway. Signal steps connect the two routes."""
    rid = RAILHEAD
    w, h = ROOMS_AT[rid][1]
    grade_x0, grade_x1 = 160, 2208
    signal_x0, signal_x1, signal_y = 1360, 1472, 1120
    e = [
        solid("ground", 0, FLATS_LOW, w, h - FLATS_LOW),
        solid("west_wall_top", 0, 0, WALL, FLATS_HIGH - 96),
        solid("west_wall_mid", 0, FLATS_HIGH + 16, WALL, FLATS_LOW - 96 - FLATS_HIGH - 16),
        solid("east_wall", w - WALL, 0, WALL, FLATS_LOW - 96),
        edge("railhead_from_works", "back to the works", 0, FLATS_HIGH, WORKS, "works_to_railhead"),
        edge("railhead_from_row", "back to the Row", 0, FLATS_LOW, ROW, "row_to_railhead"),
        edge("railhead_to_pad", "east to Dry Dock", w - WALL, FLATS_LOW, PAD, "pad_from_railhead"),
        start(rid, 100, FLATS_LOW),
        solid("grade_head", 0, FLATS_HIGH, grade_x0, 16),
        ramp("tramway_grade", grade_x0, FLATS_HIGH, signal_x0, signal_y),
        ledge("signal_landing", signal_x0, signal_y, signal_x1 - signal_x0),
        ramp("tramway_grade_east", signal_x1, signal_y, grade_x1, FLATS_LOW),
        ledge("signal_step_low", 1568, 1344, 128),
        ledge("signal_step_lower", 1504, 1280, 128),
        ledge("signal_step_upper", 1440, 1216, 128),
        ledge("signal_step_high", 1376, 1152, 128),
        sign("railhead_sign_line", 2200, FLATS_LOW - 200, "DRY DOCK AND THE PADS: EAST", 320),
        sign("railhead_sign_grade", 400, FLATS_HIGH - 6, "OLD TRAMWAY GRADE", 260),
    ]
    return build(rid, e, "CLINKER FLATS RAILHEAD", FLATS_MUSIC, dangerous=True, biome="frontier_works")


SLICE_ROOMS = (siding_station, siding_street, lie_down_inn, siding_trestle, sprocket_row, freight_tail, freight_cars,
               rustler_head, clinker_works, clinker_yard, clinker_row, clinker_railhead)

ROOMS = (wet_whistle, livery, landing_pad, main_street, refinery, ore_corral, saddle_lookout, high_road, mill_road, high_line, night_mail_train, gate_by_night, hall_corral, hall_box_car) + SLICE_ROOMS


def hall_door(zone, name, at, room_id, entry, switch, switch_at, placement):
    """The Hall of Bosses' door to one practice room, and the life switch beside it."""
    return f"""# The Hall of Bosses' door to its copy of {name}'s arena. Written by
# {GENERATOR}.
level_id: {HALL}
entities:
  - type: LoadingZone
    px: [{at[0]}, {at[1]}]
    size: [48, 96]
    fields:
      id: {zone}
      name: "to {name}"
      activation: Door
      target_room: {room_id}
      target_zone: {entry}
      bidirectional: true
  - type: Switch
    px: [{switch_at[0]}, {switch_at[1]}]
    size: [24, 32]
    fields:
      id: {switch}
      name: "{name} life switch"
      prompt: "Revive or defeat {name}"
      target_encounter: {placement}
      action: BossLife
"""


#: By the life switch, which nothing else names: a practice room names its door.
HALL_DOORS = {
    HALL_SWITCH: hall_door(HALL_DOOR, "Marshal Gallus", (1330, 384), HALL_CORRAL, HALL_CORRAL_ENTRY,
                         HALL_SWITCH, (1390, 448), HALL_PLACEMENT),
    # On the first upper walk, beside the Clockwork Warden's door.
    "hall_rocq_life_switch": hall_door("hall_to_rocq_portal", "Rocq", (148, 240), HALL_BOX_CAR, f"{HALL_BOX_CAR}_entry",
                                     "hall_rocq_life_switch", (196, 304), "hall.rocq"),
}


def main(argv):
    # --rooms=rid[,rid...] regenerates only those rooms, so a one-room change
    # does not rewrite the whole district's specs.
    requested = {rid for arg in argv if arg.startswith("--rooms=") for rid in arg.split("=", 1)[1].split(",")}
    paths = []
    made = set()
    specs = [*capital.rooms(GENERATOR), *capital_wards.rooms(GENERATOR, (capital.MARKET, "capital_market_lower_wards")),
             *(make() for make in ROOMS),
             *rail_belt.rooms(GENERATOR), siding_rail_station()]
    for rid, text in specs:
        made.add(rid)
        if requested and rid not in requested:
            continue
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        print(path)
        paths.append(path)
    if unknown := requested - made:
        raise SystemExit(f"Unknown room: {sorted(unknown)}")
    if "--apply" not in argv:
        return 0
    if code := ensure_world(WORLD, UID_OFFSET):
        return code
    # A world made from the sandbox's defs has no `dangerous` level field.
    code, out = run("level", "add-field-def", "dangerous", "--type", "Bool", "--default", "false", "--doc",
                    "Out of town: an NPC on the player's side joins the player's fights here (RoomMetadata::dangerous).",
                    str(WORLD), "--in-place")
    if code and "already" not in out:
        return code
    # Nor has its SurfaceChain the `fill` field the slopes use (Hobford's
    # rooms added it to fantasy.ldtk the same way).
    code, out = run("def", "update-entity", "SurfaceChain", str(WORLD), "--add-field", "fill:Bool:false", "--in-place")
    if code and "already" not in out and "duplicate" not in out.lower():
        return code
    # The works' ore press skins its head with crusher_ore_head; the
    # DamageVolume def carries no look field, so add the same optional
    # nullable String the noodle and fantasy worlds have.
    code, out = run("def", "update-entity", "DamageVolume", str(WORLD), "--add-field", "look:String:", "--in-place")
    if code and "already" not in out and "duplicate" not in out.lower():
        return code
    # A stretch of the belt's stage has a view of its own depth.
    code, out = run("def", "update-entity", "CameraZone", str(WORLD), "--add-field", "view_bounds:Bool:false",
                    *(part for end in ("min_x", "min_y", "max_x", "max_y") for part in ("--add-field", f"view_bounds_{end}:Float:")), "--in-place")
    if code and "already" not in out and "duplicate" not in out.lower():
        return code
    # The yard bell and the blasting box light their picture, and act once.
    for field in ("prop", "requires", "otherwise", "dialogue_id"):
        code, out = run("def", "update-entity", "Switch", str(WORLD), "--add-field", f"{field}:String:", "--in-place")
        if code and "already" not in out and "duplicate" not in out.lower():
            return code
    # Casks that do not go up and down in step (`brine_mills.lagoon`).
    run("def", "update-entity", "OneWayPlatform", str(WORLD), "--add-field", "belt_speed:Float:", "--in-place")
    code, out = run("def", "update-entity", "KinematicPath", str(WORLD), "--add-field", "start_offset_seconds:Float:", "--in-place")
    if code and "already" not in out and "duplicate" not in out.lower():
        return code
    # What shows the state of the railway (`rail_line.signals`, the coal at Cinder Reach).
    for what in ("Prop", "BreakablePlatform"):
        code, out = run("def", "update-entity", what, str(WORLD), "--add-field", "present_when:String:", "--in-place")
        if code and "already" not in out and "duplicate" not in out.lower():
            return code
    keep_position = "--relayout" not in argv
    if code := make_rooms(WORLD, [path for path in paths if path.stem not in HALL_ROOMS], keep_position=keep_position):
        return code
    hall_paths = [path for path in paths if path.stem in HALL_ROOMS]
    if hall_paths:
        # A new practice room and the hall's door to it name each other, so the
        # room does not pass alone. The world is validated after both.
        made = make_rooms(HALL_OF_BOSSES_LDTK, hall_paths, keep_position=keep_position)
        if made and "--hall" not in argv:
            return made
    if "--hall" in argv:
        for switch, yaml in HALL_DOORS.items():
            if code := add_entities(yaml, HALL_OF_BOSSES_LDTK, SPEC_OUT / f"{switch}.yaml", unless=switch):
                return code
    if hall_paths or "--hall" in argv:
        code, _ = run("validate", str(HALL_OF_BOSSES_LDTK))
        if code:
            return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
