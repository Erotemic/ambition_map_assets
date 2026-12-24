#!/usr/bin/env python3
"""Write the rooms of the comet, where one man keeps a house and a lawn: the
first of the Interplanetary Society's voyages
(`docs/planning/engine/continuous-space-travel-spike.md`, S5; the story repo's
`arcs/stargan-voyages.md`, "The Man Who Lives on a Comet").

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/comet/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/comet/make_specs.py --apply  # and makes the rooms

Run it from the repository root.

The world file is `comet.ldtk`. The only way here is through space. The two
rooms join at both ends, so a walk goes all the way round:

  == [ the Lawn ] == [ the Far Side ] == (the Lawn again)

The guests stand at the table from the time that all three are asked
(`comet_guests_ready`) until dinner is over (`comet_dinner_over`). The flags
are set in `dialogue/sandbox/comet.yarn` and in each guest's own node.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
TOOL_SPECS = TOOL_ROOT / "specs"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_comet_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))

from district_kit import WORLDS, edge, ensure_world, make_rooms, prop, resident, room, run, sign, solid, start  # noqa: E402

WORLD = WORLDS / "comet.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/comet/make_specs.py"
UID_OFFSET = 2400000

LAWN = "comet_lawn"
FAR_SIDE = "comet_far_side"
W, H = 2048, 960
FLOOR = 768
ROOMS_AT = {LAWN: (0, 0), FAR_SIDE: (W, 0)}
AT_DINNER = "world.flag_set comet_guests_ready and not world.flag_set comet_dinner_over"

#: Who comes to dinner: the character, its node, and where it stands.
GUESTS = (
    ("npc_frontier_prospector", "comet_elias", 1130),
    ("special_patent_clerk", "comet_clerk", 1220),
    ("green_alien_mechanic", "comet_mechanic", 1310),
    ("npc_anne_druid", "comet_anne", 1400),
    ("npc_carl_stargan", "comet_carl", 1490),
)


def stood(name, kind, x, w, h, floor=FLOOR):
    """A prop that stands on the floor, its left at `x`."""
    return prop(name, kind, x, floor - h, w, h)


def build(rid, other, entities, biome, bg, title):
    e = [
        solid("ground", 0, FLOOR, W, H - FLOOR),
        edge(f"{rid}_west", "west", 0, FLOOR, other, f"{other}_east", h=256),
        edge(f"{rid}_east", "east", W - 16, FLOOR, other, f"{other}_west", h=256),
        *entities,
    ]
    return rid, room(rid, e, at=ROOMS_AT[rid], size=(W, H), biome=biome, music="a_possible_morning", bg=bg,
                     title=title, generator=GENERATOR, extra='\n    backdrop: "space_ice_country",')


def lawn():
    return build(LAWN, FAR_SIDE, [
        start(LAWN, 300, FLOOR),
        stood("fence_west", "frontier_biome_fence", 90, 262, 66),
        stood("mailbox", "noodle_civic_village_mailbox_flag_up", 400, 56, 93),
        stood("house", "hamlet_cottage_a", 500, 392, 308),
        # Its plug goes nowhere.
        stood("lamp", "household_floor_lamp", 930, 54, 112),
        resident("npc_weird_hermit", "comet_hermit", 1040, FLOOR),
        stood("table", "castle_mess_table", 1120, 400, 76),
        *[resident(who, node, x, FLOOR, present_when=AT_DINNER) for who, node, x in GUESTS],
        stood("tree", "fantasy_hobford_apple_tree", 1590, 250, 250),
        stood("sunflowers", "math_biome_flowers_a", 1850, 170, 93),
        *[stood(f"grass_{x}", "hill_wild_grass_tuft", x, 44, 38) for x in (60, 360, 905, 1545, 1800)],
    ], "hobford", "#0a0c16", "THE LAWN")


def far_side():
    return build(FAR_SIDE, LAWN, [
        start(FAR_SIDE, 200, FLOOR),
        solid("rise", 700, FLOOR - 64, 512, 64),
        solid("rise_top", 828, FLOOR - 128, 256, 64),
        stood("telescope", "math_obs_telescope", 890, 110, 167, floor=FLOOR - 128),
        sign("far_sign", 1500, FLOOR - 200, "BACK LAWN (PLANNED)", 300),
        stood("rock_a", "space_asteroid_potato", 330, 200, 148),
        stood("rock_b", "space_asteroid_lobed", 1300, 150, 90),
        stood("rock_c", "space_asteroid_round", 1700, 180, 163),
    ], "frontier_works", "#0a0c16", "THE FAR SIDE")


def main(argv):
    paths = []
    for rid, text in (lawn(), far_side()):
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
