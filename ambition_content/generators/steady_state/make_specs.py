#!/usr/bin/env python3
"""Write Steady State, the town under the tree, east of the Cell-ular Arena
(`docs/planning/game/automaton-dimension.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/steady_state/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/steady_state/make_specs.py --apply  # and makes the rooms

Run it from the repository root. The street is at the ground of the arena, and
`generators/automaton/` has the arena's side of the way in. The tree goes up
out of the room: its last branch is a climb of sixteen.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_steady_state_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_ROOT / "specs"))

from district_kit import WALL, WORLDS, door, edge, ledge, make_rooms, room, run, sign, solid, start  # noqa: E402
from town_kit import Town, chest, scaled, unseen, words  # noqa: E402

WORLD = WORLDS / "automaton.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/steady_state/make_specs.py"
TOWN = Town(HERE / "pieces.json", "steady", "steady")
STREET, LOAF = "steady_state_street", "steady_state_loaf_house"
W, H, FLOOR, G = 3200, 1664, 1536, 576
#: The arena's east side is at world x 6848, and its ground at 768.
AT = {STREET: ((6848, 768 - FLOOR), (W, H)), LOAF: ((6848, 1040), (1600, 640))}
TREE = 1600
ALL = ("lo_loaf", "bea_hive", "tubb", "perry_odd", "gran_toad")


def street():
    art, house, lives, f = TOWN.art, TOWN.house, TOWN.lives, FLOOR
    e = [
        solid("ground", 0, f, W, H - f), unseen(solid("west_over", 0, 0, WALL, f - 96)), unseen(solid("east_end", W - WALL, 0, WALL, f)),
        edge("steady_to_arena", "west, to the Cell-ular Arena", 0, f, "automaton_arena", "arena_to_steady"), start(STREET, 120, f),
        art("sign_post", 230, f), sign("town_name", 230, f - 128, "STEADY STATE", 200), words("town_rule", 230, f, "TWO OR THREE NEIGHBOURS, PLEASE", 190),
        *house("house_tub", 520, f), *house("house_loaf", 880, f), door("street_loaf_door", "into the loaf house", 880 - 24, f, LOAF, "loaf_door"),
        *house("bread_stall", 1160, f), art("lamp", 1310, f),
        # The roots, and then the branches.
        ledge("root_step", TREE - 176, f - 64, 64), ledge("root_west", TREE - 112, f - 120, 48), ledge("root_east", TREE + 64, f - 120, 48), *house("tree", TREE, f),
        words("tree_sign", TREE, f, "TOP: PROVEN. NOT FOUND.", 150),
        art("bench", 1960, f), art("lamp", 2080, f), *house("house_hive", 2320, f), *house("house_boat", 2760, f), art("lamp", 3040, f),
        *lives("lo_loaf", 1160, f, 1020, h=72), *lives("tubb", 1420, f, 1780, h=72), *lives("gran_toad", 1960, f, 2020, h=68),
        *lives("bea_hive", 2480, f, 2160, h=72), *lives("perry_odd", 2560, f, 2960, h=76),
        chest("a lunch from a long time ago", "currency:100", TREE - 180, f - 1360), chest("a house nobody is next to", "currency:40", 2840, f - 320),
    ]
    return STREET, room(STREET, e, at=AT[STREET][0], size=(W, H), biome="automaton_life", backdrop="automaton_life_open_field", music="still_life_with_gliders", bg="#1C1838",
                        title="STEADY STATE", generator=GENERATOR, zoom=1.45, view_lift=110)


def loaf_house():
    w, h = AT[LOAF][1]
    g = G
    e = [
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, g - 32), solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("loaf_door", "out to the street", 96, g, STREET, "street_loaf_door"), start(LOAF, 200, g),
        TOWN.art("bench", 420, g), scaled("math_cafe_counter", 640, g, 60), ledge("crumb_a", 272, g - 64, 64), ledge("crumb_b", 352, g - 128, 64), ledge("shelf", 432, g - 192, 336),
        *TOWN.evenings(ALL, 300, g, 70), *TOWN.beds(ALL, 860, g, 132),
        sign("loaf_sign", 560, g - 300, "SEVEN CELLS. NO CRUSTS LEFT OVER.", 400), sign("loaf_beds", 1180, g - 200, "QUIET. THREE TO A ROW.", 300),
        chest("the corner that fell off", "currency:40", 700, g - 192),
    ]
    return LOAF, room(LOAF, e, at=AT[LOAF][0], size=(w, h), biome="automaton_life", backdrop="automaton_life_lattice", music="still_life_with_gliders", bg="#2A2448",
                      title="THE LOAF HOUSE", generator=GENERATOR, zoom=1.15, view_lift=60)


def main(argv):
    paths = []
    for rid, text in (street(), loaf_house()):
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
