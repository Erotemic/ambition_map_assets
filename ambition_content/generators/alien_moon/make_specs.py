#!/usr/bin/env python3
"""Write the rooms of the alien moon, the second moon of the Western's gas
giant (`docs/planning/engine/continuous-space-travel-spike.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/alien_moon/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/alien_moon/make_specs.py --apply  # and makes the rooms

Run it from the repository root.

The world file is `alien_moon.ldtk`. The way here is through the sky: no gate
and no door leads to it, and nothing in the story depends on it. All of the
game's aliens live here until their own places are settled (Jon, 2026-12-23),
so a resident says its lines from the Hall of Characters.

The moon is small. Its two rooms join at both ends, so a walk east comes back
round to where it began:

  == [ the Landing Flats ] == [ the Crater Shelves ] == (the Flats again)

The robot's numbers (`district_kit`): a jump rises 83, a jump and a double
jump 139; a step of 64 is one jump, 128 a double jump.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
TOOL_SPECS = TOOL_ROOT / "specs"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_alien_moon_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))

from district_kit import WORLDS, edge, ensure_world, entity, ledge, make_rooms, room, run, sign, solid, start  # noqa: E402

WORLD = WORLDS / "alien_moon.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/alien_moon/make_specs.py"
UID_OFFSET = 2300000

FLATS = "alien_moon_flats"
SHELVES = "alien_moon_shelves"
W, H = 2816, 960
FLOOR = 768
ROOMS_AT = {FLATS: (0, 0), SHELVES: (W, 0)}

#: Each resident: the character, where it stands, and its box.
FLATS_CAST = (
    ("little_green_man", 420, FLOOR, 32, 56),
    ("green_alien_mechanic", 760, FLOOR, 32, 56),
    ("little_green_man", 1290, FLOOR - 128, 32, 56),
    ("green_alien_raygunner", 1700, FLOOR, 32, 56),
    ("grey_alien", 2060, FLOOR, 32, 64),
    ("grey_alien_researcher", 2300, FLOOR, 32, 64),
    ("grey_alien_psychic", 2540, FLOOR, 32, 64),
)
SHELVES_CAST = (
    ("amoeboid", 360, FLOOR, 48, 48),
    ("amoeboid_sentinel", 640, FLOOR, 48, 56),
    ("brain_alien", 1060, FLOOR - 128, 40, 56),
    ("brain_alien_psychic", 1380, FLOOR - 256, 40, 56),
    ("npc_lacuna_alien", 1640, FLOOR, 40, 64),
    ("npc_riffle_alien", 1950, FLOOR, 40, 64),
    ("npc_shiverstack", 2240, FLOOR, 48, 64),
    ("npc_triped_walker", 2540, FLOOR, 48, 72),
)


#: Not here while the comet has its guests (`comet/make_specs.py`, `AT_DINNER`).
NOT_AT_DINNER = "not world.flag_set comet_guests_ready or world.flag_set comet_dinner_over"


def alien(character, x, floor, w, h):
    """An alien that keeps its own habits and says its own Hall lines."""
    fields = {"present_when": NOT_AT_DINNER} if character == "green_alien_mechanic" else {}
    return entity("NpcSpawn", x - w // 2, floor - h, w, h, character_id=character, prompt="Talk",
                  dialogue_id=f"hall_{character}", **fields)


def build(rid, west, east, entities, title):
    """A room of the ring: `west` and `east` are the rooms at its two ends."""
    e = [
        solid("ground", 0, FLOOR, W, H - FLOOR),
        edge(f"{rid}_west", "west", 0, FLOOR, west, f"{west}_east", h=256),
        edge(f"{rid}_east", "east", W - 16, FLOOR, east, f"{east}_west", h=256),
        *entities,
    ]
    return rid, room(rid, e, at=ROOMS_AT[rid], size=(W, H), biome="frontier_works", music="halfway_siding", bg="#101018",
                     title=title, generator=GENERATOR,
                     extra='\n    backdrop: "space_giant_over_regolith",')


def flats():
    return build(FLATS, SHELVES, SHELVES, [
        start(FLATS, 1000, FLOOR),
        # A low rise with a lookout on it.
        solid("rise", 1120, FLOOR - 64, 384, 64),
        solid("rise_top", 1200, FLOOR - 128, 224, 64),
        sign("flats_sign", 1000, FLOOR - 260, "VISITORS: PLEASE STATE YOUR PLANET", 420),
        *[alien(*row) for row in FLATS_CAST],
    ], "THE LITTLE MOON")


def shelves():
    return build(SHELVES, FLATS, FLATS, [
        start(SHELVES, 200, FLOOR),
        # Shelves of a crater wall, a double jump apart.
        solid("shelf_foot", 880, FLOOR - 64, 128, 64),
        solid("low_shelf", 960, FLOOR - 128, 256, 128),
        solid("high_shelf", 1216, FLOOR - 256, 288, 256),
        ledge("shelf_step", 1504, FLOOR - 128, 112),
        sign("shelves_sign", 1360, FLOOR - 420, "THE NICE VIEW", 240),
        *[alien(*row) for row in SHELVES_CAST],
    ], "THE CRATER SHELVES")


def main(argv):
    paths = []
    for rid, text in (flats(), shelves()):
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
