#!/usr/bin/env python3
"""Write the rooms of Administration, the Gate Authority's capital
(`docs/planning/game/administration-dimension.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/authority/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/authority/make_specs.py --apply  # and makes the rooms

Run it from the repository root. Change the script, not the rooms.

The world file is `authority.ldtk`. The gate (address LEGAL, the one
address every terminal posts) stands in the Concourse. The Concourse and the Plaza join by an edge; the Manifest
Office is a room you go into, so its way in is a door:

 [ the Concourse ] ==== [ Authority Plaza ] ==== the old street (`generators/goodhart/`)
   (the baggage              |
    hall below)            door
                      [ the Manifest Office ]

Under the catwalk of the Concourse, two doors go to the rooms for travelers:
the travel office, with the medical store behind it, and the transfer lounge.

- `authority_concourse`: the gate and terminal; the information booth and
  Ottilie; the catwalk of freight (a chest on it). A grate in the floor over
  the stairwell; under the floor, the baggage hall: the conveyor, the claw,
  the carts and Bertram at Lost Baggage.
- `authority_plaza`: the clock arcade, its steps up to the balcony and
  Gatekeeper Imre at the podium; the blossom tree on its planter (a chest on
  its bough); the notice board; the Manifest Office's door; the Iron
  Bastion, the foot of the Military Tower, and its door.
- `authority_manifest_office`: the take-a-number machine and the board,
  the chairs, the counter and the Registrar, the filing cabinets (a chest
  on top).

The capital is safe: nothing in it fights. The robot's numbers
(`district_kit`): a jump rises 83, a jump and a double jump 139; a step of
64 is one jump, 128 a double jump.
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
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_authority_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))
sys.path.insert(0, str(TOOL_SPECS / "gate_network"))
sys.path.insert(0, str(HERE))

from district_kit import WALL, WORLDS, pad, door, edge, ensure_world, entity, ledge, make_rooms, resident, room, run, sign, solid, start  # noqa: E402

import gates  # noqa: E402
from town_kit import Town, scaled, spot, words  # noqa: E402
from blurbs import BLURB  # noqa: E402
from district_scenery import piece  # noqa: E402
from props import (bench, lamp, scenery, office_chair_row, office_service_counter,
                   office_stamp, office_cabinet, office_file_tray)  # noqa: E402

WORLD = WORLDS / "authority.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/authority/make_specs.py"
UID_OFFSET = 1800000

CONCOURSE = "authority_concourse"
PLAZA = "authority_plaza"
OFFICE = "authority_manifest_office"
HOLDING = "authority_holding"
TRAVEL, LOUNGE, STORE = "authority_travel_office", "authority_transfer_lounge", "authority_medical_store"
CITY = Town(None, "goodhart", "goodhart")

BG = "#AFC6EA"
MUSIC = "terms_and_conditions"

#: Each room: where it is on the flat map, and its size. The Concourse and
#: the Plaza are side by side, their floors at one height where they join;
#: the Manifest Office is above the Plaza.
ROOMS_AT = {
    HOLDING: ((3200, -1700), (1200, 768)),
    CONCOURSE: ((0, 0), (2400, 1088)),
    PLAZA: ((2400, 0), (3040, 768)),
    OFFICE: ((3200, -800), (1600, 768)),
    TRAVEL: ((0, -800), (1600, 768)),
    STORE: ((1680, -800), (1200, 768)),
    LOUNGE: ((0, -1696), (2400, 768)),
}

#: The Concourse (`targets/props/authority_props.py` draws to these).
FLOOR = 640
SLAB = 64
HALL_FLOOR = 1024
CATWALK = (960, 1720, 512)
STAIR_GAP = (1800, 2140)
STEPS = ((1936, 2048, 704), (2040, 2140, 768), (1940, 2040, 832), (1840, 1940, 896), (1740, 1840, 960))
LIFT_SHAFT = (1120, 1280)
CONVEYOR = (300, LIFT_SHAFT[0], 984)
#: The doors under the catwalk.
TRAVEL_DOOR_X, LOUNGE_DOOR_X = 1330, 1640
#: Authority Plaza.
BALCONY = (16, 520, 448)
PLAZA_STEPS = ((520, 600, 512), (600, 680, 576))
CLOCK_WALK = (512, 1056, 448)
PLANTER = (1040, 1360, 576)
BENCHES = (940, 1360)  # left seat edges; bench() owns height and width
PLAZA_LAMPS = (840, 1580)  # pole centres; lamp() owns the emitter offset
BOUGH = (1120, 1280, 448)
GARDEN_PERCH = (1280, 1392, 512)
OFFICE_DOOR_X = 2206
#: The Iron Bastion's arched door (`authority_bastion_props.py` DOOR_X is its
#: middle): the way up into the Military Tower.
TOWER_DOOR_X = 2696
TOWER = "military_tower"
#: The Manifest Office.
CHAIRS = (420, 820, 615)
SORTING_COUNTER = (896, 1232, 584)
CABINETS = ((1240, 1400, 512), (1400, 1584, 384))
FILE_TRAY = (1312, 1392, 448)


def blurb(rid, x):
    """The room's blurb (`blurbs.py`): two lines under its title."""
    out = []
    for n, text in enumerate(BLURB[rid]):
        w = len(text) * 9 + 24
        out.append(entity("DebugLabel", x - w // 2, 64 + n * 24, w, 24, name=f"{rid}_blurb_{n}", text=text, category="Room"))
    return out


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x, floor - 58, 76, 58, name=name, reward=reward)


def build(rid, e, title, biome):
    at, size = ROOMS_AT[rid]
    text = room(rid, scenery(rid) + e + blurb(rid, size[0] // 2), at=at, size=size, biome=biome, music=MUSIC, bg=BG, title=title,
                generator=GENERATOR)
    return rid, text


def concourse():
    rid = CONCOURSE
    w, h = ROOMS_AT[rid][1]
    g0, g1 = STAIR_GAP
    c0, c1, walk = CATWALK
    b0, b1, belt = CONVEYOR
    lift_west, lift_east = LIFT_SHAFT
    e = [
        # The Concourse's floor, open over the stairwell; the baggage hall's
        # floor under it.
        solid("floor_west", 0, FLOOR, lift_west, SLAB),
        solid("floor_middle", lift_east, FLOOR, g0 - lift_east, SLAB),
        solid("floor_east", g1, FLOOR, w - g1, SLAB),
        solid("hall_floor", 0, HALL_FLOOR, w, h - HALL_FLOOR),
        solid("west_wall", 0, 0, WALL, HALL_FLOOR),
        solid("east_wall", w - WALL, 0, WALL, FLOOR - 96),
        solid("east_wall_low", w - WALL, FLOOR + SLAB, WALL, HALL_FLOOR - FLOOR - SLAB),
        pad("baggage_vent", "from the holding room", 1720, HALL_FLOOR),
        edge("concourse_to_plaza", "east, to Authority Plaza", w - WALL, FLOOR, PLAZA, "plaza_to_concourse"),
        # The gate (LEGAL) and its terminal.
        *gates.as_ron(gates.ring("Concourse Gate", "authority_concourse_gate", 96, FLOOR, "the gate")),
        *gates.as_ron(gates.terminal("Concourse Gate", "authority_gate_terminal", 400, FLOOR)),
        start(rid, 540, FLOOR),
        sign("concourse_sign_gate", 300, FLOOR - 360, "LEGAL: THE CONCOURSE", 300),
        # Information.
        # The gate specialist minds the dialer, clear of the ring's way out.
        resident("npc_authority_gate_specialist", "concourse_gate_specialist", 485, FLOOR),
        resident("npc_authority_soldier_female", "concourse_trooper", 600, FLOOR),
        resident("npc_authority_information", "authority_information", 760, FLOOR, brain="goes_on_its_way"),
        entity("DebugLabel", 760, FLOOR - 1, 1, 1, name="concourse_information_desk", text=""),
        sign("concourse_sign_information", 760, 380, "INFORMATION", 200),
        # The catwalk of freight.
        ledge("catwalk", c0, walk, c1 - c0),
        chest("a lost umbrella", "currency:30", 1080, walk),
        # Under the catwalk: the rooms for travelers.
        door("concourse_travel_door", "into the travel office", TRAVEL_DOOR_X, FLOOR, TRAVEL, "travel_door"),
        door("concourse_lounge_door", "into the transfer lounge", LOUNGE_DOOR_X, FLOOR, LOUNGE, "lounge_door"),
        # The grate over the stairwell, and the steps down.
        ledge("stairwell_grate", g0, FLOOR, g1 - g0),
        *[ledge(f"stair_{n}", x0, top, x1 - x0) for n, (x0, x1, top) in enumerate(STEPS)],
        sign("concourse_sign_baggage", (g0 + g1) // 2, FLOOR - 60, "BAGGAGE BELOW", 200),
        # The baggage hall.
        ledge("conveyor", b0, belt, b1 - b0),
        ledge("baggage_lift_grate", lift_west, FLOOR, lift_east - lift_west),
        entity("MovingPlatform", lift_west + 4, belt, lift_east - lift_west - 8, 16,
               id="authority_concourse_baggage_lift", name="the baggage lift",
               speed=105.0, lift_dy=float(FLOOR - belt), one_way=True, visual="authority_baggage_lift"),
        sign("baggage_sign_lift", (lift_west + lift_east) // 2, 824, "BAGGAGE LIFT", 150),
        sign("baggage_sign_sentience", 750, 744, "ORGANIC TRAVELLERS' BAGS: PLEASE DECLARE ANY SENTIENCE", 540),
        sign("baggage_sign_lost", 1440, 744, "LOST BAGGAGE", 200),
        resident("npc_authority_baggage", "authority_baggage", 1440, HALL_FLOOR),
        chest("a bag that is not yours", "currency:35", 1620, HALL_FLOOR),
    ]
    return build(rid, e, "THE CONCOURSE", "authority_hall")


def plaza():
    rid = PLAZA
    w, h = ROOMS_AT[rid][1]
    b0, b1, balcony = BALCONY
    p0, p1, ptop = PLANTER
    o0, o1, bough = BOUGH
    w0, w1, walk_top = CLOCK_WALK
    g0, g1, perch_top = GARDEN_PERCH
    e = [
        solid("floor", 0, FLOOR, w, h - FLOOR),
        solid("west_wall", 0, 0, WALL, FLOOR - 96),
        solid("east_wall", w - WALL, 0, WALL, FLOOR - 96),
        edge("plaza_to_street", "to the old street", w - WALL, FLOOR, "goodhart_old_street", "street_to_plaza"),
        sign("plaza_sign_street", w - 150, FLOOR - 142, "THE OLD CITY", 160),
        edge("plaza_to_concourse", "west, to the Concourse", 0, FLOOR, CONCOURSE, "concourse_to_plaza"),
        start(rid, 120, FLOOR),
        # The street passes under the clock stairs and the raised walk.
        *[ledge(f"arcade_step_{n}", x0, top, x1 - x0) for n, (x0, x1, top) in enumerate(PLAZA_STEPS)],
        ledge("arcade_balcony", b0, balcony, b1 - b0),
        ledge("clock_walk", w0, walk_top, w1 - w0),
        resident("npc_authority_gatekeeper", "authority_gatekeeper", 330, balcony),
        sign("plaza_sign_authority", 268, 100, "THE GATE AUTHORITY", 320),
        # The blossom tree: its planter, the benches, and a step to the bough.
        solid("planter", p0, ptop, p1 - p0, FLOOR - ptop),
        *[e for n, x in enumerate(BENCHES) for e in bench(f"bench_{n}", x, FLOOR)],
        *[e for n, x in enumerate(PLAZA_LAMPS) for e in lamp(f"plaza_lamp_{n}", x, FLOOR, bannered=True)],
        ledge("garden_perch", g0, perch_top, g1 - g0),
        ledge("blossom_bough", o0, bough, o1 - o0),
        chest("a pressed blossom", "currency:30", 1162, bough),
        # The notice board.
        sign("plaza_notice_kevin", 1820, 472, "LOST: ONE DIMENSION. ANSWERS TO KEVIN.", 340),
        sign("plaza_notice_gates", 1820, 512, "UNLICENSED GATES ARE NOT GATES.", 340),
        sign("plaza_notice_legal", 1820, 552, "THE ONLY ADDRESS YOU NEED IS LEGAL.", 340),
        # The Manifest Office's door.
        door("plaza_office_door", "into the Manifest Office", OFFICE_DOOR_X, FLOOR, OFFICE, "office_door"),
        sign("plaza_sign_office", 2230, 316, "THE MANIFEST OFFICE", 240),
        door("plaza_holding_door", "into the holding room", 2440, FLOOR, HOLDING, "holding_door"),
        sign("plaza_sign_holding", 2464, FLOOR - 142, "HOLDING", 128),
        # The Iron Bastion, the foot of the Military Tower: its own door.
        entity("LoadingZone", TOWER_DOOR_X, FLOOR - 96, 48, 96, id="plaza_tower_door",
               name="into the Military Tower", activation="Door", target_room=TOWER,
               target_zone="military_tower_entry", bidirectional=True, presentation="SceneArt"),
        sign("plaza_sign_bastion", 2720, 120, "THE IRON BASTION", 280),
        resident("npc_authority_patrol", "plaza_bastion_sentry", 2830, FLOOR),
    ]
    return build(rid, e, "AUTHORITY PLAZA", "authority")


def manifest_office():
    rid = OFFICE
    w, h = ROOMS_AT[rid][1]
    a0, a1, seat = CHAIRS
    c0, c1, counter_top = SORTING_COUNTER
    t0, t1, tray_top = FILE_TRAY
    e = [
        solid("floor", 0, FLOOR, w, h - FLOOR),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, FLOOR - 32),
        solid("east_wall", w - WALL, 32, WALL, FLOOR - 32),
        door("office_door", "out to Authority Plaza", 64, FLOOR, PLAZA, "plaza_office_door"),
        start(rid, 150, FLOOR),
        sign("office_sign_ticket", 260, 448, "TAKE A NUMBER", 200),
        sign("office_sign_serving", 650, 238, "NOW SERVING: 4,096", 240),
        *office_chair_row("chairs", a0, a1, seat, FLOOR),
        *office_service_counter("sorting_counter", c0, c1, counter_top, FLOOR),
        office_stamp("registrar_stamp", 1160, counter_top),
        resident("npc_authority_registrar", "authority_registrar", 1060, FLOOR),
        sign("office_sign_corrected", 1160, 420, "CORRECTED", 160),
        *[part for n, (x0, x1, top) in enumerate(CABINETS)
          for part in office_cabinet(f"cabinet_{n}", x0, x1, top, FLOOR,
                                      size=("low", "tall")[n])],
        *office_file_tray("extended_file_tray", t0, t1, tray_top),
        chest("a corrected record", "currency:40", 1450, CABINETS[1][2]),
    ]
    return build(rid, e, "THE MANIFEST OFFICE", "authority_hall")


def holding():
    w, h = ROOMS_AT[HOLDING][1]
    e = [
        solid("floor", 0, FLOOR, w, h - FLOOR),
        solid("west_wall", 0, 0, WALL, FLOOR),
        solid("east_wall", w - WALL, 0, WALL, FLOOR - 64),
        door("holding_door", "out to the Plaza", 64, FLOOR, PLAZA, "plaza_holding_door"),
        resident("npc_authority_soldier", "law_authority_desk", 330, FLOOR),
        entity("DebugLabel", 600, FLOOR - 32, 1, 1, name="holding_desk_bars", text=""),
        sign("holding_fines", 128, FLOOR - 180, "FINES · CONFESSIONS · LOST PROPERTY (SEE BAGGAGE)", 470),
        solid("holding_lintel", 640, 0, 16, FLOOR - 144),
        entity("Solid", 640, FLOOR - 144, 16, 144, name="holding_bars", color="#00000000"),
        entity("Prop", 640, FLOOR - 144, 16, 144, name="cell bars", kind="temple_gate_iron"),
        sign("holding_property", 680, FLOOR - 180, "PROPERTY: PLEASE KEEP IT. WE HAVE NO FORM FOR IT.", 456),
        start(HOLDING, 800, FLOOR),
        entity("Prop", 900, FLOOR - 48, 142, 48, kind="ranger_station_cot", name="Cell cot"),
        entity("Switch", 900, FLOOR - 48, 142, 48, id="holding_cot", name="Cell cot",
               prop="Cell cot", prompt="Sit on the cot", dialogue_id="law_authority_cot"),
        # A breakable prop has no collision. The grate must block the full vent.
        solid("vent_lintel", 1090, 0, 94, FLOOR - 96),
        entity("BreakablePlatform", 1090, FLOOR - 96, 24, 96, id="holding_grate", name="loose grate",
               max_hp=1.0, respawn="OnRoomReload", collision="Solid", trigger="OnHit", look="port_drain_grate"),
        entity("LoadingZone", 1184, FLOOR - 64, 16, 64, id="holding_vent", name="to the baggage hall",
               activation="EdgeExit", target_room=CONCOURSE, target_zone="baggage_vent", bidirectional=False),
    ]
    return build(HOLDING, e, "THE HOLDING ROOM", "authority_hall")


def _indoors(rid, e, title, backdrop, music=MUSIC):
    """A room for travelers: a floor, a ceiling and two walls, with no climb for a guard."""
    at, (w, h) = ROOMS_AT[rid]
    e = [
        solid("floor", 0, FLOOR, w, h - FLOOR), solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, FLOOR - 32), solid("east_wall", w - WALL, 32, WALL, FLOOR - 32), *e,
    ]
    return rid, room(rid, e, at=at, size=(w, h), biome="authority_hall", backdrop=backdrop, music=music, bg=BG, title=title,
                     generator=GENERATOR, zoom=1.4, view_lift=90)


#: The rows of the departure board: where to, and what the board says of it.
DEPARTURES = ("HOBFORD . . . . . . WHEN WELL", "EUREKA . . . . . . . WHEN WELL", "HALFWAY SIDING . . VIA HERE", "MATH TOWN . . . . . ONE SEAT, AISLE", "PIRATE PORT . . . AT OWN RISK")


def departure_board(name, x, y, rows=DEPARTURES):
    """The hung board with its top left at `x`, `y`, and a sign on each of its rows."""
    return [piece("authority_departure_board", x, y, name=name), sign(f"{name}_head", x + 250, y + 28, "DEPARTURES", 200),
            *[sign(f"{name}_row_{n}", x + 244, y + 60 + 31 * n, text, 440) for n, text in enumerate(rows)]]


def travel_office():
    """Where a traveler buys a permission. The filing cabinets are a climb to the board."""
    f = FLOOR
    e = [
        door("travel_door", "out to the Concourse", 64, f, CONCOURSE, "concourse_travel_door"), start(TRAVEL, 150, f),
        piece("authority_ticket_dispenser", 180, f - 158), sign("travel_sign_ticket", 216, f - 192, "TAKE A NUMBER", 150),
        *office_chair_row("travel_chairs", 300, 550, f - 25, f),
        *departure_board("travel_board", 330, 270),
        *office_service_counter("travel_counter", 880, 1216, f - 56, f),
        *CITY.lives("tess_tination", 1040, f, 1150, brain="keeps_to_its_tasks"),
        sign("travel_sign_desk", 1048, f - 236, "PERMISSIONS, ROUTES, CONDOLENCES", 330),
        sign("travel_sign_rule", 1048, f - 212, "One crossing a day. Your stomach is not exempt.", 420),
        *office_cabinet("travel_cabinet_low", 1260, 1420, f - 128, f, size="low"),
        ledge("travel_shelf", 1120, 384, 128), ledge("travel_shelf_end", 896, 320, 160),
        chest("a refund nobody claimed", "currency:45", 940, 320),
        door("travel_store_door", "into the medical store", 1480, f, STORE, "store_door"),
        sign("travel_sign_store", 1490, f - 142, "MEDICAL STORE", 150),
    ]
    return _indoors(TRAVEL, e, "THE TRAVEL OFFICE", "interior_waiting_room")


def transfer_lounge():
    """Where people wait to be well between two crossings. A gallery over the beds is for the well."""
    f = FLOOR
    beds = ("wendy_stops", "hugh_gurgle")
    pails = (502, 642, 782, 1730, 2010)
    e = [
        door("lounge_door", "out to the Concourse", 64, f, CONCOURSE, "concourse_lounge_door"), start(LOUNGE, 150, f),
        sign("lounge_sign", 330, f - 300, "TRANSFER LOUNGE: REST BETWEEN WORLDS", 380),
        *CITY.beds(beds, 380, f, 140), *[scaled("lodging_cot_rust", x, f, 42) for x in (712, 852)],
        *[piece("authority_sick_pail", x - 16, f - 34, name=f"lounge_pail_{x}") for x in pails],
        *CITY.evenings(beds, 900, f, 90),
        spot("goodhart_wendy_stops_post", 980, f), spot("goodhart_wendy_stops_round", 1130, f),
        spot("goodhart_hugh_gurgle_post", 1560, f), spot("goodhart_hugh_gurgle_round", 1690, f),
        resident("npc_goodhart_wendy_stops", "goodhart_wendy_stops", 980, f, brain="keeps_to_its_tasks"),
        resident("npc_goodhart_hugh_gurgle", "goodhart_hugh_gurgle", 1560, f, brain="keeps_to_its_tasks"),
        *departure_board("lounge_board", 1040, 270),
        *office_chair_row("lounge_chairs", 1480, 1680, f - 25, f), *office_chair_row("lounge_chairs_b", 1780, 1980, f - 25, f),
        piece("authority_tea_trolley", 1290, f - 82, name="lounge_trolley"),
        *CITY.lives("pepper_mint", 1250, f, 1420, brain="keeps_to_its_tasks"),
        sign("lounge_menu", 1336, f - 116, "DRY TOAST 20 · FLAT GINGER 20", 290),
        sign("lounge_sign_pails", 800, f - 130, "PAILS ARE NOT LUGGAGE", 230),
        # The stairs are at the far end, so that nobody ill goes up them.
        *[ledge(f"gallery_step_{n}", x, f - 64 * (n + 1), 80) for n, x in enumerate((2240, 2128, 2240))],
        ledge("gallery", 1680, f - 256, 528), sign("lounge_sign_gallery", 1900, f - 400, "THE UPPER DECK (for those who can look down)", 420),
        chest("somebody's lunch, untouched", "currency:55", 1740, f - 256),
    ]
    return _indoors(LOUNGE, e, "THE TRANSFER LOUNGE", "interior_plain_service_room", music="between_objectives")


def medical_store():
    """A store behind a customs counter: a case goes out when it has its stamp."""
    f = FLOOR
    e = [
        door("store_door", "out to the travel office", 64, f, TRAVEL, "travel_store_door"), start(STORE, 150, f),
        *office_chair_row("store_chairs", 170, 270, f - 25, f),
        *[piece("authority_medical_shelves", x, f - 196, name=f"store_shelves_{x}") for x in (760, 960)],
        *office_service_counter("customs_counter", 340, 676, f - 56, f), office_stamp("customs_stamp", 580, f - 56),
        piece("authority_medical_case", 420, f - 56 - 42, name="the waiting case"),
        spot("store_case", 452, f),
        *CITY.lives("phil_script", 620, f, 860, brain="keeps_to_its_tasks"),
        sign("store_sign", 508, f - 236, "MEDICAL STORE", 180), sign("store_rule", 508, f - 212, "NO STAMP, NO CASE. NO CASE, NO STAMP.", 380),
        sign("store_sign_shelves", 960, f - 228, "BLOOD IS TO REST ONE DAY AFTER A CROSSING. SO ARE YOU.", 440),
        *[scaled("authority_freight_crate_small", x, f, 36, n) for n, x in enumerate((700, 738))],
        ledge("store_shelf", 720, f - 260, 420), chest("a sweet for being brave", "item:healthcell", 1060, f - 260), ledge("store_step", 656, f - 128, 80),
    ]
    return _indoors(STORE, e, "THE MEDICAL STORE", "interior_enamel_wall")


ROOMS = (concourse, plaza, manifest_office, holding, travel_office, transfer_lounge, medical_store)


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
    if code := ensure_world(WORLD, UID_OFFSET):
        return code
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv):
        return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
