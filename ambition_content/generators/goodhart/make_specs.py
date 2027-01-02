#!/usr/bin/env python3
"""Write the old city of Goodhart, which the Gateport has not eaten yet
(`docs/planning/game/administration-dimension.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/goodhart/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/goodhart/make_specs.py --apply  # and makes the rooms

Run it from the repository root. The port itself (the Concourse, the Plaza and
the offices) is `generators/authority/`; both write `authority.ldtk`.

The old street starts at the plaza's east side, at the plaza's height. It goes
down to the market and up again to the gatehouse, so its floors are at four
heights:

    0 to 1360      640   the lodging house, the house that the port cut, the port's wall
    1680 to 2880   960   the market and the kitchen
    3200 to 3700   640   the stone crocodile
    3860 to 4400   512   the gatehouse
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_goodhart_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_ROOT / "specs"))

from district_kit import WALL, WORLDS, door, edge, ledge, make_rooms, room, run, sign, solid, start  # noqa: E402
from town_kit import Town, chest, scaled, spot, unseen, words  # noqa: E402

WORLD = WORLDS / "authority.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/goodhart/make_specs.py"
CITY = Town(HERE / "pieces.json", "goodhart", "goodhart")

STREET, ROOMS_IN, KITCHEN, GATEHOUSE = "goodhart_old_street", "goodhart_rooms", "goodhart_kitchen", "goodhart_gatehouse"
AT = {STREET: ((5440, 0), (4400, 1152)), ROOMS_IN: ((5440, 1232), (1600, 640)), KITCHEN: ((7120, 1232), (1600, 640)), GATEHOUSE: ((8800, 1232), (1600, 640))}
#: The floors of the street.
PORT, MARKET, TERRACE, HILL = 640, 960, 640, 512
G = 576
LODGERS = ("ma_scutes", "norma_gauge", "mrs_tureen", "vatt")


def old_street():
    w, h = AT[STREET][1]
    art, house, lives = CITY.art, CITY.house, CITY.lives
    ground = lambda name, x0, x1, y: solid(name, x0, y, x1 - x0, h - y)
    e = [
        ground("port_end", 0, 1360, PORT), *[ground(f"down_{n}", 1360 + 80 * n, 1440 + 80 * n, PORT + 64 * (n + 1)) for n in range(4)],
        ground("market", 1680, 2880, MARKET), *[ground(f"up_{n}", 2880 + 80 * n, 2960 + 80 * n, MARKET - 64 * (n + 1)) for n in range(4)],
        ground("terrace", 3200, 3700, TERRACE), ground("hill_step", 3700, 3860, TERRACE - 64), ground("hill", 3860, w, HILL),
        unseen(solid("west_over", 0, 0, WALL, PORT - 96)), unseen(solid("east_end", w - WALL, 0, WALL, HILL)),
        edge("street_to_plaza", "back to Authority Plaza", 0, PORT, "authority_plaza", "plaza_to_street"),
        # The end that the port has reached.
        *house("rooms", 300, PORT, "ROOMS"), *house("cut_house", 720, PORT), art("port_wall", 970, PORT), art("port_wall", 1240, PORT),
        unseen(ledge("port_wall_top", 840, PORT - 448, 528)), art("lamp", 530, PORT), art("planter", 96, PORT),
        door("street_rooms_door", "into the lodging house", 300 - 24, PORT, ROOMS_IN, "rooms_door"),
        # The market, in the low place between the two.
        *house("kitchen", 1880, MARKET, "KITCHEN"), *house("house_b", 2300, MARKET), *house("house_a", 2660, MARKET),
        *house("stall_fruit", 2150, MARKET), *house("stall_jars", 2400, MARKET), *house("stall_dumplings", 2640, MARKET), art("tank", 2810, MARKET), art("lamp", 1700, MARKET),
        door("street_kitchen_door", "into the kitchen", 1880 - 24, MARKET, KITCHEN, "kitchen_door"),
        # From the lodging house to the roofs of the market, over the steps.
        ledge("line_a", 1424, PORT - 48, 96), ledge("line_b", 1584, PORT - 16, 80), ledge("line_c", 2096, MARKET - 400, 64), ledge("line_d", 2448, MARKET - 400, 64),
        # The terrace and the hill.
        art("crocodile", 3340, TERRACE), *house("house_c", 3540, TERRACE), art("planter", 3240, TERRACE),
        *house("gatehouse", 4120, HILL), art("lamp", 3900, HILL), art("planter", 4340, HILL),
        door("street_gatehouse_door", "into the old gatehouse", 4120 - 24, HILL, GATEHOUSE, "gatehouse_door"),
        start(STREET, 120, PORT),
        *lives("ma_scutes", 430, PORT, 250), *lives("norma_gauge", 1480, 768, 1600), *lives("mrs_tureen", 2560, MARKET, 2700),
        words("street_sign_rooms", 300, PORT, "BEDS, BASKING, BREAKFAST", 600),
        words("street_sign_port", 1105, PORT, "GATEPORT EXPANSION, PHASE 9. THANK YOU FOR YOUR HOUSE.", 400),
        words("street_sign_market", 2400, MARKET, "OLD MARKET: no stamps needed", 180),
        words("street_sign_croc", 3340, TERRACE, "SHE LAID THE FIRST STREET. PLEASE SIT ELSEWHERE.", 170),
        words("street_sign_gate", 4120, HILL, "THE OLD GATEHOUSE", 440),
        chest("the last tenant's rent", "currency:60", 1240, PORT - 448), chest("a market day's takings", "currency:60", 2300, MARKET - 480), chest("an offering", "currency:40", 4240, HILL - 320),
    ]
    return STREET, room(STREET, e, at=AT[STREET][0], size=(w, h), biome="authority", backdrop="goodhart_old_city", music="a_possible_morning", bg="#AFC6EA",
                        title="GOODHART, THE OLD STREET", generator=GENERATOR, zoom=1.45, view_lift=120)


def _inside(rid, e, title, out_zone, to_zone, *, backdrop, music, bg):
    w, h = AT[rid][1]
    e = [
        solid("floor", 0, G, w, h - G), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, G - 32), solid("east_wall", w - WALL, 32, WALL, G - 32),
        door(out_zone, "out to the street", 96, G, STREET, to_zone), start(rid, 200, G), *e,
    ]
    return rid, room(rid, e, at=AT[rid][0], size=(w, h), biome="authority_hall", backdrop=backdrop, music=music, bg=bg, title=title, generator=GENERATOR, zoom=1.15, view_lift=60)


def rooms():
    g = G
    e = [
        *[scaled("math_cafe_table", x, g, 40) for x in (460,)], *[scaled("math_cafe_chair", x, g, 48) for x in (390, 530)], scaled("household_floor_lamp", 620, g, 90), scaled("household_ceramic_lamp", 300, g, 50),
        ledge("stair", 720, g - 64, 80), ledge("stair_b", 800, g - 128, 80), ledge("landing", 320, g - 192, 464), scaled("art_library_book_shelves", 440, g - 192, 96), scaled("art_costume_trunk", 620, g - 192, 52),
        *CITY.beds(LODGERS, 920, g, 140), *CITY.evenings(LODGERS, 380, g, 100),
        sign("rooms_sign", 520, g - 350, "MA SCUTES' ROOMS: third generation, second address", 500),
        sign("rooms_rule", 1180, g - 230, "THE SUN LAMP IS SHARED. TEN MINUTES EACH.", 420),
        chest("a forwarding address", "currency:40", 700, g - 192),
    ]
    return _inside(ROOMS_IN, e, "MA SCUTES' ROOMS", "rooms_door", "street_rooms_door", backdrop="interior_domestic_room", music="a_possible_morning", bg="#5C4A34")


def kitchen():
    g = G
    e = [
        scaled("math_cafe_counter", 1080, g, 60), scaled("math_cafe_shelf", 1080, g - 96, 80), CITY.art("tank", 1400, g), *[scaled("math_cafe_table", x, g, 40) for x in (360, 560)],
        *[scaled("math_cafe_chair", x, g, h) for x, h in ((300, 30), (420, 48), (500, 48), (630, 72))],
        ledge("pipe_step", 760, g - 64, 80), ledge("pipe_step_b", 840, g - 128, 80), ledge("pipe", 400, g - 192, 424), *[scaled("fracture_olive_jar", x, g - 192, 48) for x in (440, 500)],
        *CITY.lives("vatt", 1000, g, 1180),
        sign("kitchen_menu", 1080, g - 250, "TODAY: GREEN. ALSO: OTHER PEOPLE'S DINNERS.", 440),
        sign("kitchen_chairs", 460, g - 120, "CHAIRS IN FOUR SIZES. ASK FOR A FIFTH.", 380),
        chest("a tip, in nine currencies", "currency:50", 620, g - 192),
    ]
    return _inside(KITCHEN, e, "THE TANK KITCHEN", "kitchen_door", "street_kitchen_door", backdrop="interior_enamel_wall", music="crooked_lantern", bg="#3C5448")


def gatehouse():
    g = G
    e = [
        CITY.art("crocodile", 1180, g), *[scaled("court_bench", x, g, 46) for x in (460, 680)], scaled("gate_dialer_triangle", 900, g, 64), scaled("business_records_desk", 320, g, 52),
        ledge("loft_step", 976, g - 64, 80), ledge("loft_step_b", 896, g - 128, 80), ledge("loft", 400, g - 192, 480), *[scaled("eureka_patent_cabinets", x, g - 192, 100) for x in (480,)],
        *CITY.lives("croke", 560, g, 800, brain="keeps_to_its_tasks"),
        sign("gatehouse_sign", 640, g - 340, "THE FIRST CROSSING: eleven people, one goat, no forms", 540),
        sign("gatehouse_dialer", 900, g - 100, "THE OLD DIALER (still polite)", 300), sign("gatehouse_croc", 1180, g - 150, "PATIENCE", 140),
        chest("a pilgrim's coin", "currency:60", 760, g - 192),
    ]
    return _inside(GATEHOUSE, e, "THE OLD GATEHOUSE", "gatehouse_door", "street_gatehouse_door", backdrop="interior_lancet_windows", music="between_objectives", bg="#3C4460")


ROOMS = (old_street, rooms, kitchen, gatehouse)


def main(argv):
    paths = []
    for make in ROOMS:
        rid, text = make()
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        paths.append(path)
    print(f"{len(paths)} specs in {SPEC_OUT}")
    if "--apply" not in argv:
        return 0
    code, _ = run("level", "add-field-def", "backdrop", "--type", "String", "--doc",
                  "The recipe of room_themes.json that stands behind the room, when it is not that of its theme.", str(WORLD), "--in-place")
    if code:
        return code
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv):
        return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
