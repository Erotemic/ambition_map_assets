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

East of the hill the lower city goes down again: homes, the records facility,
and the prison. A door in the port's wall goes down to the street that is under
the port now, and that comes out on the western shore.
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

from district_kit import WALL, WORLDS, door, edge, ledge, make_rooms, room, run, sign, solid, start, water  # noqa: E402
from town_kit import Town, chest, scaled, spot, unseen, words  # noqa: E402

WORLD = WORLDS / "authority.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/goodhart/make_specs.py"
CITY = Town(HERE / "pieces.json", "goodhart", "goodhart")

STREET, ROOMS_IN, KITCHEN, GATEHOUSE = "goodhart_old_street", "goodhart_rooms", "goodhart_kitchen", "goodhart_gatehouse"
AT = {STREET: ((5440, 0), (4400, 1152)), ROOMS_IN: ((5440, 1232), (1600, 640)), KITCHEN: ((7120, 1232), (1600, 640)), GATEHOUSE: ((8800, 1232), (1600, 640))}
TERRACES, HOME, RECORDS, PRISON, UNDER, SHORE = "goodhart_terraces", "goodhart_terrace_home", "goodhart_records", "goodhart_prison", "goodhart_under_port", "goodhart_shore"
AT |= {TERRACES: ((9840, 0), (3600, 1152)), HOME: ((10480, 1232), (1600, 640)), RECORDS: ((12160, 1232), (2000, 1152)), PRISON: ((9680, 2464), (2400, 832)),
       UNDER: ((3840, 1952), (2400, 896)), SHORE: ((1040, 1952), (2800, 1024))}
NEIGHBOURS = ("paige_turner", "newt_matic", "len_ient", "gerry_mander")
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
        unseen(solid("west_over", 0, 0, WALL, PORT - 96)), unseen(solid("east_over", w - WALL, 0, WALL, HILL - 96)),
        edge("street_to_terraces", "on to the lower city", w - WALL, HILL, TERRACES, "terraces_to_street"),
        door("street_under_door", "down under the port", 1190, PORT, UNDER, "under_door"), words("street_sign_under", 1214, PORT, "MIND THE OLD STREET", 130),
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
        *house("gatehouse", 4120, HILL), art("lamp", 3900, HILL), 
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


def _inside(rid, e, title, out_zone, to_zone, *, backdrop, music, bg, to_room=STREET, out="out to the street", floor=G):
    w, h = AT[rid][1]
    e = [
        solid("floor", 0, floor, w, h - floor), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, floor - 32), solid("east_wall", w - WALL, 32, WALL, floor - 32),
        door(out_zone, out, 96, floor, to_room, to_zone), start(rid, 200, floor), *e,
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
    return _inside(ROOMS_IN, e, "MA SCUTES' ROOMS", "rooms_door", "street_rooms_door", backdrop="interior_empty_plaster", music="a_possible_morning", bg="#5C4A34")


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


def terraces():
    """The lower city: homes, then the records facility, then the prison."""
    w, h = AT[TERRACES][1]
    art, house, lives = CITY.art, CITY.house, CITY.lives
    top, mid, low = HILL, 768, 960
    ground = lambda name, x0, x1, y: solid(name, x0, y, x1 - x0, h - y)
    e = [
        ground("top", 0, 900, top), *[ground(f"down_{n}", 900 + 80 * n, 980 + 80 * n, top + 64 * (n + 1)) for n in range(4)],
        ground("mid", 1220, 2300, mid), *[ground(f"lower_{n}", 2300 + 80 * n, 2380 + 80 * n, mid + 64 * (n + 1)) for n in range(3)], ground("low", 2540, w, low),
        unseen(solid("west_over", 0, 0, WALL, top - 96)), unseen(solid("east_end", w - WALL, 0, WALL, low)),
        edge("terraces_to_street", "back to the old street", 0, top, STREET, "street_to_terraces"),
        *house("house_d", 260, top), *house("home", 640, top), art("lamp", 430, top), art("planter", 840, top),
        door("terraces_home_door", "into the shared house", 640 - 24, top, HOME, "home_door"),
        *house("records", 1640, mid, "RECORDS"), art("lamp", 1270, mid), art("lamp", 1976, mid), *house("house_a", 2150, mid),
        door("terraces_records_door", "into the records facility", 1640 - 24, mid, RECORDS, "records_door"),
        *house("prison", 3060, low), art("lamp", 2640, low), art("planter", 3420, low), art("planter", 2720, low),
        door("terraces_prison_door", "into the prison", 3060 - 24, low, PRISON, "prison_door"),
        # Over the steps, from roof to roof.
        ledge("line_a", 944, top - 96, 96), ledge("line_b", 1168, top - 96, 96), ledge("line_c", 2400, mid - 256, 96), ledge("line_d", 2608, mid - 224, 96),
        start(TERRACES, 120, top),
        *lives("gerry_mander", 2050, mid, 2240),
        words("terraces_sign_prison", 3060, low, "CITY PRISON", 180),
        words("terraces_sign_steps", 1060, top, "STEPS CLIMBED TODAY: TARGET MET", 170),
        words("terraces_sign_records", 1640, mid, "99.8% OF RECORDS ARE COUNTED", 450),
        chest("a landlord's deposit", "currency:50", 2150, mid - 320), chest("what was thrown over the wall", "currency:80", 3060, low - 410),
    ]
    return TERRACES, room(TERRACES, e, at=AT[TERRACES][0], size=(w, h), biome="authority", backdrop="goodhart_old_city", music="a_possible_morning", bg="#AFC6EA",
                          title="GOODHART, THE LOWER CITY", generator=GENERATOR, zoom=1.45, view_lift=120)


def home():
    g = G
    e = [
        scaled("math_cafe_table", 480, g, 40), *[scaled("math_cafe_chair", x, g, 48) for x in (410, 550)], scaled("household_floor_lamp", 320, g, 90), scaled("art_library_book_shelves", 680, g, 110),
        ledge("stair", 760, g - 64, 80), ledge("stair_b", 680, g - 128, 80), ledge("landing", 260, g - 192, 400), scaled("art_costume_trunk", 560, g - 192, 52),
        *CITY.beds(NEIGHBOURS, 920, g, 140), *CITY.evenings(NEIGHBOURS, 360, g, 100),
        sign("home_rota", 480, g - 130, "WASHING UP: everybody has done the most", 420),
        sign("home_score", 1180, g - 230, "QUIETEST SLEEPER, NINTH WEEK: the room with nobody in it", 560),
        chest("the kitty", "currency:40", 340, g - 192),
    ]
    return _inside(HOME, e, "THE SHARED HOUSE", "home_door", "terraces_home_door", backdrop="interior_empty_plaster", music="a_possible_morning", bg="#5C4A34", to_room=TERRACES, out="out to the terrace")


def records():
    """Files up to the roof, and the tubes that are the quick way between them."""
    g = AT[RECORDS][1][1] - 64
    art = CITY.art
    low, mid, high = g - 256, g - 512, g - 768
    e = [
        art("tubes", 1780, g), art("tubes", 1780, g - 320), art("tubes", 1780, g - 640), art("sorter", 1560, g), *[art("computer", x, g) for x in (1180, 1290)],
        *[art("files", x, g) for x in (420, 600)], scaled("business_records_desk", 860, g, 52),
        # Three galleries of files, and the steps between them.
        ledge("gallery_low", 320, low, 880), *[art("files", x, low) for x in (420, 600, 780)],
        ledge("gallery_mid", 800, mid, 880), *[art("files", x, mid) for x in (980, 1160, 1340)],
        ledge("gallery_high", 320, high, 880), *[art("files", x, high) for x in (420, 600)], art("computer", 760, high),
        *[ledge(f"step_low_{n}", x, g - 64 * (n + 1), 80) for n, x in enumerate((960, 1056, 1216))],
        *[ledge(f"step_mid_{n}", x, low - 64 * (n + 1), 80) for n, x in enumerate((1216, 1312, 1408))],
        *[ledge(f"step_high_{n}", x, mid - 64 * (n + 1), 80) for n, x in enumerate((720, 624, 1216))],
        *CITY.lives("paige_turner", 800, g, 1040), *CITY.lives("newt_matic", 1480, g, 1680),
        sign("records_welcome", 860, g - 150, "RECORDS. Ask for one by its number. To find the number, ask for its record.", 720),
        sign("records_tubes", 1560, g - 246, "OUT / IN / ELSEWHERE", 220),
        sign("records_low", 600, low - 250, "A TO A", 120), sign("records_mid", 1160, mid - 250, "A, CONTINUED", 160), sign("records_high", 600, high - 250, "MISCELLANEOUS (B TO Z)", 260),
        chest("petty cash, in triplicate", "currency:60", 1580, mid), chest("the record of this chest", "currency:90", 1080, high),
    ]
    return _inside(RECORDS, e, "THE RECORDS FACILITY", "records_door", "terraces_records_door", backdrop="authority_address_hall", music="terms_and_conditions", bg="#8C7C5C", to_room=TERRACES, out="out to the terrace", floor=g)


def prison():
    """An ordinary prison: a desk, a room for visits, two tiers of cells and a table."""
    g = AT[PRISON][1][1] - 64
    art = CITY.art
    tier = g - 224
    e = [
        scaled("business_records_desk", 420, g, 52), *[scaled("court_bench", x, g, 46) for x in (260, 560)],
        *[art("visiting", x, g) for x in (780, 980)],
        *[art("cell", x, g) for x in (1300, 1510, 1720)], *[art("cell", x, tier) for x in (1300, 1510, 1720, 1930)], ledge("tier", 1184, tier, 1016),
        *[ledge(f"tier_step_{n}", x, g - 64 * (n + 1), 80) for n, x in enumerate((2240, 2144, 2240))],
        scaled("math_cafe_table", 1990, g, 40), *[scaled("math_cafe_chair", x, g, 48) for x in (1920, 2060)], scaled("art_library_book_shelves", 2160, g, 84),
        *CITY.lives("len_ient", 360, g, 640), *CITY.lives("robin_banks", 1960, g, 1560, brain="keeps_to_its_tasks"),
        sign("prison_visits", 880, g - 130, "VISITS: every day but the day you came", 400),
        sign("prison_desk", 420, g - 120, "ESCAPES THIS YEAR: 0 (please do not spoil it)", 460),
        sign("prison_tier", 1620, tier - 190, "CELLS 5 TO 8. VIEW OF THE HARBOUR: one", 420),
        chest("a file, in a cake", "currency:60", 2100, tier),
    ]
    return _inside(PRISON, e, "THE CITY PRISON", "prison_door", "terraces_prison_door", backdrop="authority_empty_hall", music="between_objectives", bg="#6C7078", to_room=TERRACES, out="out to the terrace", floor=g)


def under_port():
    """The street that the port was built over. Its doors are still here."""
    w, h = AT[UNDER][1]
    art = CITY.art
    high, low, roof = 576, 704, 160
    e = [
        solid("roof", 0, 0, w, roof), solid("east_wall", w - WALL, roof, WALL, high - roof), solid("west_over", 0, roof, WALL, low - 96 - roof),
        solid("street_high", 1400, high, w - 1400, h - high), solid("street_step", 1320, high + 64, 80, h - high - 64), solid("street_low", 0, low, 1320, h - low),
        edge("under_to_shore", "out to the shore", 0, low, SHORE, "shore_to_under"), door("under_door", "up to the old street", w - 120, high, STREET, "street_under_door"),
        *[art("old_arch", x, y) for x, y in ((1980, high), (1600, high), (1100, low), (700, low), (300, low))],
        *[unseen(ledge(f"arch_top_{n}", x - 128, y - 256, 256)) for n, (x, y) in enumerate(((1980, high), (1600, high), (1100, low), (700, low), (300, low)))],
        *[art("lost_door", x, y) for x, y in ((1790, high), (900, low), (500, low))], art("lamp", 2150, high), art("lamp", 1420, high), art("lamp", 1190, low), art("lamp", 120, low),
        ledge("arch_step", 1408, high - 64, 64), ledge("arch_step_b", 1344, high - 128, 64), ledge("arch_step_c", 1408, high - 192, 64), ledge("arch_bridge", 1264, low - 256, 64),
        start(UNDER, w - 200, high), *CITY.lives("dora_jarr", 1750, high, 1860, brain="keeps_to_its_tasks"),
        words("under_sign_street", 1600, high, "LOW TAIL STREET, 2 TO 40", 130), words("under_sign_above", 900, low, "ABOVE YOU: BAGGAGE RECLAIM 9", 320),
        chest("forty years of post", "currency:70", 300, low - 256),
    ]
    return UNDER, room(UNDER, e, at=AT[UNDER][0], size=(w, h), biome="authority_hall", backdrop="math_tiled_undercroft", music="between_objectives", bg="#2C3038",
                       title="LOW TAIL STREET, UNDER THE PORT", generator=GENERATOR, zoom=1.25, view_lift=60)


def shore():
    """A short rocky shore with no tide. It is a mediocre beach, and people like it."""
    w, h = AT[SHORE][1]
    art = CITY.art
    path, beach, bed, sea = 704, 768, 960, 784
    stones = ((720, 96, 752), (560, 96, 736), (376, 128, 704))
    e = [
        solid("path", 1500, path, w - 1500, h - path), solid("beach", 900, beach, 600, h - beach), solid("bed", 0, bed, 900, h - bed), solid("shelf", 820, 848, 80, bed - 848),
        unseen(solid("west_end", 0, 0, WALL, bed)), unseen(solid("east_over", w - WALL, 0, WALL, path - 96)),
        edge("shore_to_under", "in under the port", w - WALL, path, UNDER, "under_to_shore"), water("goodhart_western_water", WALL, sea, 900 - WALL, bed - sea),
        *[solid(f"stone_{n}", x, y, wide, bed - y) for n, (x, wide, y) in enumerate(stones)],
        art("rock_high", 2560, path), art("rock_low", 2440, path), art("rock_low", 1580, path), art("rock_high", 1040, beach), art("rock_low", 950, beach, 1),
        *[art("bathing_hut", x, path) for x in (1980, 2130)], *[art("deck_chair", x, beach) for x in (1180, 1260)], art("lamp", 2300, path),
        # Up over the huts to the place with the view.
        ledge("view_step", 2352, path - 64, 64), ledge("view_step_b", 2240, path - 128, 64), unseen(ledge("huts", 1936, path - 160, 240)), ledge("view", 1712, path - 208, 160),
        start(SHORE, w - 160, path), *CITY.lives("cliff_edge", 1380, beach, 1120, brain="keeps_to_its_tasks"),
        words("shore_sign_tide", 1660, path, "HIGH WATER: HERE. LOW WATER: HERE.", 120), words("shore_sign_sand", 1220, beach, "THE SAND (do not take any)", 130),
        words("shore_sign_huts", 2055, path, "HUTS: one in, one out", 190),
        chest("a swimmer's savings", "currency:80", 440, stones[2][2]), chest("somebody's good view", "currency:40", 1792, path - 208),
    ]
    return SHORE, room(SHORE, e, at=AT[SHORE][0], size=(w, h), biome="cove", backdrop="goodhart_western_shore", music="a_possible_morning", bg="#9CC4E8",
                       title="THE WESTERN SHORE", generator=GENERATOR, zoom=1.35, view_lift=80)


ROOMS = (old_street, rooms, kitchen, gatehouse, terraces, home, records, prison, under_port, shore)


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
