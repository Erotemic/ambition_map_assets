#!/usr/bin/env python3
"""Write the two towns of Science, west of the mine yard
(`docs/planning/game/two-towns.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/two_towns/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/two_towns/make_specs.py --apply  # and makes the rooms

Run it from the repository root. One function makes both streets and one makes
both cafes: the towns are the same, except for what `OTHER` says. The floor is
the mine yard's own, and `generators/elemental_mine/` has the yard's side of
the way in.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_two_towns_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_ROOT / "specs"))

from district_kit import WALL, WORLDS, door, edge, ledge, make_rooms, room, run, sign, solid, start  # noqa: E402
from town_kit import Town, chest, scaled, unseen, words  # noqa: E402

WORLD = WORLDS / "science.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/two_towns/make_specs.py"
KIT = Town(HERE / "pieces.json", "study", "study")

EAST, WEST, LINE = "study_east_town", "study_west_town", "study_line"
TW, LW, H, FLOOR = 2400, 960, 832, 704
#: The yard's west side is at world x -4672, and its top at 6880.
AT = {EAST: ((-4672 - TW, 6880), (TW, H)), LINE: ((-4672 - TW - LW, 6880), (LW, H)), WEST: ((-4672 - 2 * TW - LW, 6880), (TW, H)),
      f"{EAST}_cafe": ((-7200, 5600), (1600, 640)), f"{WEST}_cafe": ((-8960, 5600), (1600, 640))}
G = 576
#: What is not the same: who lives there, and what the cook pours.
OTHER = {
    EAST: dict(cook="mabel_trial", gardener="gus_mean", lodgers=("mabel_trial", "gus_mean"), menu="COFFEE", chest=("a control sample", 2)),
    WEST: dict(cook="mavis_trial", gardener="vera_variance", lodgers=("mavis_trial", "vera_variance", "ollie_outlier"), menu="NO COFFEE", chest=("the other control sample", 1)),
}


def street(rid, west, east):
    art, house, f, other = KIT.art, KIT.house, FLOOR, OTHER[rid]
    name, n = other["chest"]
    e = [
        solid("ground", 0, f, TW, H - f), unseen(solid("sky", 0, 0, TW, 16)), *west, *east,
        art("town_sign", 260, f), sign("town_name", 260, f - 120, "TOWN", 190), words("town_rule", 260, f, "PLEASE DO NOT COMPARE", 210),
        *house("house", 560, f), art("bench", 790, f), *house("round_house", 980, f), art("weather_box", 1170, f),
        *house("cafe", 1400, f, "CAFE"), door(f"{rid}_cafe_door", "into the cafe", 1400 - 24, f, f"{rid}_cafe", "cafe_door"),
        *house("house", 1760, f), *[art("planter", x, f) for x in (1950, 2080, 2210)], art("lamp", 440, f), art("lamp", 1620, f),
        words("box_sign", 1170, f, "READ AT NINE", 190),
        start(rid, 1240 if rid == WEST else TW - 160, f),
        *KIT.lives(other["gardener"], 2015, f, 2150, h=72),
        chest(name, "currency:50", 560 if n == 1 else 1760, f - 320),
    ]
    return rid, room(rid, e, at=AT[rid][0], size=(TW, H), biome="eureka", backdrop="eureka_shared_geologic_field", music="graphite_and_rain", bg="#BCD8E4",
                     title="THE TOWN", generator=GENERATOR, zoom=1.4, view_lift=100)


def both_streets():
    side = lambda rid, x: unseen(solid(f"{rid}_over_{x}", x, 16, WALL, FLOOR - 96 - 16))
    yield street(EAST, [side(EAST, 0), edge("east_town_to_line", "to the line", 0, FLOOR, LINE, "line_to_east_town")],
                 [side(EAST, TW - WALL), edge("town_to_yard", "to the Elemental Mine", TW - WALL, FLOOR, "science_mine_yard", "mine_yard_to_town")])
    yield street(WEST, [unseen(solid("west_end", 0, 16, WALL, FLOOR - 16))],
                 [side(WEST, TW - WALL), edge("west_town_to_line", "to the line", TW - WALL, FLOOR, LINE, "line_to_west_town")])


def line():
    f = FLOOR
    e = [
        solid("ground", 0, f, LW, H - f), unseen(solid("sky", 0, 0, LW, 16)), *[unseen(solid(f"over_{x}", x, 16, WALL, f - 96 - 16)) for x in (0, LW - WALL)],
        edge("line_to_west_town", "to the town", 0, f, WEST, "west_town_to_line"), edge("line_to_east_town", "to the town", LW - WALL, f, EAST, "east_town_to_line"),
        *[KIT.art("line_post", x, f) for x in (200, 760)], *KIT.house("study_hut", 480, f), ledge("rung_a", 288, f - 64, 64), ledge("rung_b", 624, f - 204, 64),
        *KIT.lives("dr_blind", 480, f, 600, h=72), start(LINE, 120, f),
        sign("line_sign", 480, f - 152, "OBSERVER. PLEASE WALK PAST NORMALLY.", 250), words("line_post_sign", 800, f, "THE LINE", 140),
        chest("an envelope of petty cash", "currency:60", 480, f - 276),
    ]
    return LINE, room(LINE, e, at=AT[LINE][0], size=(LW, H), biome="eureka", backdrop="eureka_shared_geologic_field", music="graphite_and_rain", bg="#BCD8E4",
                      title="THE LINE", generator=GENERATOR, zoom=1.3, view_lift=100)


def cafe(town):
    rid, g, other = f"{town}_cafe", G, OTHER[town]
    w, h = AT[rid][1]
    e = [
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, g - 32), solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("cafe_door", "out to the street", 96, g, town, f"{town}_cafe_door"), start(rid, 200, g),
        *[scaled("math_cafe_table", x, g, 40) for x in (360, 560)], *[scaled("math_cafe_chair", x, g, 48) for x in (290, 430, 490, 630)],
        scaled("math_cafe_counter", 860, g, 60), scaled("math_cafe_shelf", 860, g - 96, 80),
        ledge("step_a", 672, g - 64, 64), ledge("step_b", 592, g - 128, 80), ledge("gallery", 240, g - 192, 352), scaled("art_library_book_shelves", 320, g - 192, 96),
        *KIT.lives(other["cook"], 800, g, 950, h=72), *KIT.beds(other["lodgers"], 1080, g, 130), *KIT.evenings(other["lodgers"], 340, g, 100),
        sign("menu", 860, g - 220, f"TEA. CAKE. {other['menu']}.", 320), sign("rooms", 1300, g - 200, "ROOMS. THE SAME ROOMS.", 300),
        chest("a tip that is exactly average", "currency:30", 500, g - 192),
    ]
    return rid, room(rid, e, at=AT[rid][0], size=(w, h), biome="eureka", backdrop="interior_enamel_wall", music="graphite_and_rain", bg="#C8D8DC",
                     title="THE CAFE", generator=GENERATOR, zoom=1.15, view_lift=60)


def main(argv):
    paths = []
    for rid, text in (*both_streets(), line(), cafe(EAST), cafe(WEST)):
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
