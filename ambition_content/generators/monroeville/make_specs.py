#!/usr/bin/env python3
"""Write Monroeville, the town west of Jean's garden
(`docs/planning/game/monroeville.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/monroeville/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/monroeville/make_specs.py --apply  # and makes the rooms

Run it from the repository root. The street meets the garden at the garden's
own floor (`generators/primeval_jean/`), so that generator's garden is made
again here: each of the two sides names the other.
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_monroeville_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_ROOT / "specs"))

from district_kit import WALL, WORLDS, door, edge, ledge, make_rooms, prop, room, run, sign, solid, start  # noqa: E402
from town_kit import Town, chest, scaled, unseen, words  # noqa: E402

_jean = importlib.util.spec_from_file_location("primeval_jean", HERE.parent / "primeval_jean" / "make_specs.py")
jean = importlib.util.module_from_spec(_jean)
_jean.loader.exec_module(jean)

WORLD = WORLDS / "dinosaur.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/monroeville/make_specs.py"
TOWN = Town(HERE / "pieces.json", "monroeville", "monroeville")

STREET, HALL, DINER, REX, DUCKLING = "monroeville_street", "monroeville_hall", "monroeville_diner", "monroeville_rex_house", "monroeville_duckling_house"
SW, SH, FLOOR = 4480, 1024, 960
#: The garden's west side is at world x 17760, and its floor at 480.
AT = {STREET: ((17760 - SW, 480 - FLOOR), (SW, SH)),
      **{rid: ((46000 + 1680 * n, 480), (1600, 720)) for n, rid in enumerate((HALL, DINER, REX, DUCKLING))}}
G = 656


def street():
    art, house, lives, f = TOWN.art, TOWN.house, TOWN.lives, FLOOR
    e = [
        solid("ground", 0, f, SW, SH - f), unseen(solid("west_end", 0, 0, WALL, f)), unseen(solid("sky", 0, 0, SW, 16)),
        unseen(solid("east_over", SW - WALL, 16, WALL, f - 464 - 16)),
        edge("street_to_garden", "to Jean's house", SW - WALL, f, jean.GARDEN, "jeans_garden_west", open_from=f - 464),
        # The west end: the fence, and what it is for.
        art("fence", 164, f), art("gate", 440, f), art("fence", 740, f),
        sign("gate_sign", 440, f - 166, "SHUT IT", 84), words("fence_sign", 760, f, "THEY HAVE WORKED OUT THE FIRST BOLT. USE BOTH.", 300),
        # The middle of the town.
        *house("hall", 1060, f, "TOWN HALL"), art("notice_board", 1330, f), *house("finch_terrace", 1540, f), *house("diner", 1880, f, "BIG LOU'S"),
        art("street_lamp", 860, f), art("street_lamp", 2080, f),
        words("board_sign", 1330, f, "LAWNS: TWO INCHES. NECKS: BY ARRANGEMENT.", 190), words("terrace_sign", 1540, f, "FINCH TERRACE, 1 TO 11", 400),
        door("street_hall_door", "into the town hall", 1060 - 24, f, HALL, "hall_door"), door("street_diner_door", "into the diner", 1880 - 24, f, DINER, "diner_door"),
        *house("giant_house", 2500, f), ledge("gutter", 2064, f - 240, 64), ledge("drainpipe", 2096, f - 320, 48),
        door("street_rex_door", "through the small door", 2500 - 128 - 24, f, REX, "rex_door"), art("letter_boxes", 2930, f),
        # The park, which is a park.
        art("park_sign", 3120, f), art("bench", 3340, f), art("bird_bath", 3560, f), art("hedge", 3690, f), art("street_lamp", 3220, f),
        sign("park_name", 3120, f - 116, "JURASSIC", 180), words("park_rule", 3340, f, "A TOWN PARK. NO RUNNING, NO STAMPING, NO BEES.", 230),
        *house("duckling_house", 3990, f, "R. DUCKLING"), art("hedge", 4290, f),
        door("street_duckling_door", "into Duckling's house", 3990 - 24, f, DUCKLING, "duckling_door"),
        words("duckling_note", 4270, f, "AWAY ON FIELD WORK. THE HEDGE IS BEING MEASURED.", 150),
        start(STREET, SW - 200, f),
        *lives("dot_hedges", 1420, f, 1200, h=54), *lives("wendell", 3460, f, 3620, h=72), *lives("pip", 2240, f, 2800, h=45),
        *lives("rosalind", 2660, f, 2760, h=112), *lives("button", 2420, f, 2580, h=43),
        chest("Button's box", "currency:60", 2700, f - 400), chest("the minutes of a long meeting", "currency:40", 1060, f - 320),
        chest("a ball that went over", "currency:40", 3990, f - 320),
    ]
    return STREET, room(STREET, e, at=AT[STREET][0], size=(SW, SH), biome="primeval", backdrop="window_jungle", music="liberated_dinosaur_stomp", bg="#9CC4D8",
                        title="MONROEVILLE", generator=GENERATOR, zoom=1.5, view_lift=110)


def _inside(rid, e, title, out_zone, to_zone, *, backdrop, bg):
    w, h = AT[rid][1]
    e = [solid("floor", 0, G, w, h - G), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, G - 32), solid("east_wall", w - WALL, 32, WALL, G - 32),
         door(out_zone, "out to the street", 96, G, STREET, to_zone), start(rid, 200, G), *e]
    return rid, room(rid, e, at=AT[rid][0], size=(w, h), biome="primeval", parallax_theme="fantasy_timber_interior", backdrop=backdrop,
                     music="liberated_dinosaur_stomp", bg=bg, title=title, generator=GENERATOR, zoom=1.2, view_lift=70)


def cot(who, x, y, w=104, h=42, kind="rust"):
    return prop(f"monroeville_{who}_cot", f"lodging_cot_{kind}", x, y - h, w, h, draw="Structure", breakable=False)


def hall():
    g = G
    e = [
        TOWN.art("notice_board", 360, g), scaled("business_records_desk", 620, g, 60), *[scaled("court_bench", x, g, h) for x, h in ((840, 34), (1000, 62), (1210, 104))],
        ledge("step_a", 496, g - 64, 80), ledge("step_b", 416, g - 128, 80), ledge("dots_floor", 560, g - 208, 640), ledge("step_c", 480, g - 176, 64),
        scaled("art_library_book_shelves", 1120, g - 208, 96), scaled("household_ceramic_lamp", 620, g - 208, 40),
        cot("dot_hedges", 700, g - 208, 76, 32, "plum"), cot("pip", 860, g - 208, 60, 26, "moss"),
        *TOWN.evenings(("dot_hedges", "wendell"), 760, g, 200),
        sign("hall_sign", 800, g - 400, "MONROEVILLE HOMEOWNERS: MEETING TONIGHT, AS EVERY NIGHT", 620), sign("hall_benches", 1020, g - 140, "S       M       L", 400),
        chest("the biscuit fund", "currency:30", 1000, g - 208),
    ]
    return _inside(HALL, e, "TOWN HALL", "hall_door", "street_hall_door", backdrop="window_jungle", bg="#4C3430")


def diner():
    g = G
    e = [
        TOWN.art("counter", 820, g), *[scaled("math_cafe_chair", x, g, h) for x, h in ((330, 28), (420, 50), (540, 96))], scaled("math_cafe_shelf", 1060, g - 96, 90),
        ledge("shelf_a", 944, g - 80, 64), ledge("shelf_b", 1008, g - 160, 80), ledge("shelf_top", 640, g - 224, 384), scaled("fracture_olive_jar", 720, g - 224, 44), scaled("fracture_olive_jar", 780, g - 224, 44),
        cot("big_lou", 1300, g, 190, 66, "slate"),
        *TOWN.lives("big_lou", 1120, g, 1220, h=110), *TOWN.evenings(("big_lou",), 1180, g), *TOWN.evenings(("pip", "button", "rosalind"), 380, g, 90),
        sign("diner_menu", 820, g - 360, "PANCAKES: BUTTON, PLATE, BATH", 380), sign("diner_rule", 430, g - 150, "SIT WHERE YOUR FEET TOUCH", 300),
        chest("a tip for a very small egg", "currency:40", 920, g - 224),
    ]
    return _inside(DINER, e, "BIG LOU'S", "diner_door", "street_diner_door", backdrop="window_jungle", bg="#3C4C44")


def rex():
    g = G
    e = [
        scaled("math_cafe_table", 560, g, 128), scaled("math_cafe_chair", 380, g, 190), scaled("math_cafe_chair", 730, g, 190), scaled("household_floor_lamp", 1500, g, 240),
        ledge("chair_seat", 336, g - 80, 96), ledge("table_top", 464, g - 128, 192), ledge("chair_back", 752, g - 176, 48), ledge("mantel", 832, g - 240, 288),
        scaled("art_library_book_shelves", 1010, g, 240), cot("rosalind", 1200, g, 200, 76, "plum"), cot("button", 860, g - 240, 60, 26, "moss"),
        sign("rex_sign", 560, g - 380, "HEIGHT CHART: BUTTON 1, BUTTON 2, BUTTON 3, MUM'S KNEE", 560),
        chest("a tooth, and what it was worth", "currency:30", 1040, g - 240),
    ]
    return _inside(REX, e, "THE REX HOUSE", "rex_door", "street_rex_door", backdrop="window_jungle", bg="#34445C")


def duckling():
    g = G
    e = [
        scaled("business_records_desk", 420, g, 60), *[scaled("art_library_book_shelves", x, g, 110) for x in (620, 740)], scaled("household_floor_lamp", 880, g, 96),
        ledge("book_a", 800, g - 64, 64), ledge("book_b", 704, g - 112, 80), ledge("study", 320, g - 192, 368), scaled("eureka_patent_cabinets", 400, g - 192, 100),
        cot("wendell", 1240, g, 120, 46, "moss"),
        sign("duckling_plans", 480, g - 330, "FIG. 41: THE SHED. FIG. 42: THE SHED, AGAIN.", 460), sign("duckling_back", 1290, g - 130, "W.'S ROOM. KNOCK, THEN WAIT.", 320),
        chest("a colander, not worn", "currency:40", 580, g - 192),
    ]
    return _inside(DUCKLING, e, "DUCKLING'S HOUSE", "duckling_door", "street_duckling_door", backdrop="window_jungle", bg="#5C4438")


def main(argv):
    specs = [make() for make in (street, hall, diner, rex, duckling)] + [(jean.GARDEN, jean.garden())]
    paths = []
    for rid, text in specs:
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        paths.append(path)
    print(f"{len(paths)} specs in {SPEC_OUT}")
    if "--apply" not in argv:
        return 0
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv):
        return code
    return run("validate", str(WORLD))[0]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
