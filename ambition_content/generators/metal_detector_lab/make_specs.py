#!/usr/bin/env python3
"""Write the metal-detector test bed in the sandbox (story mechanics SM19):
one field with two finds buried in its floor. A buried find is a breakable
with the look `buried` (not drawn) and a reward; the Metal Detector beeps
faster near one, and a low hit where it sings digs it up.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/metal_detector_lab/make_specs.py --apply

Run it from the repository root. The app test
`story_mechanics_land::a_buried_find_is_dug_up_where_the_detector_sings`
plays it.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
TOOL_SPECS = TOOL_ROOT / "specs"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_metal_detector_lab_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))

from district_kit import WALL, WORLDS, entity, make_rooms, room, sign, solid, start  # noqa: E402

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/metal_detector_lab/make_specs.py"
LAB = "metal_detector_lab"
W, H, FLOOR = 1600, 480, 416
#: East of the train lab.
AT = (194000, 0)
#: Each find: its id, its middle, and the coins it holds.
FINDS = (("metal_detector_lab_ring", 700, 25), ("metal_detector_lab_buckle", 1250, 10))
#: A piece of terrain the Void can erase.
BOULDER = "metal_detector_lab_boulder"


def buried(id, x, coins):
    """A find in the floor: its top 4 px over the floor, not drawn."""
    return entity("BreakablePlatform", x - 24, FLOOR - 4, 48, 24, id=id, name=id.replace("_", " "),
                  max_hp=1.0, respawn="Persistent", collision="OneWayUp", trigger="OnHit", look="buried",
                  reward="Currency", reward_amount=coins)


def specs() -> dict[str, str]:
    lab = [
        solid("floor", 0, FLOOR, W, H - FLOOR),
        solid("west wall", 0, 0, WALL, FLOOR),
        solid("east wall", W - WALL, 0, WALL, FLOOR),
        start(LAB, 160, FLOOR),
        sign("lab sign", 260, 200, "Something is buried here. Dig where the detector sings.", 560),
        *(buried(id, x, coins) for id, x, coins in FINDS),
        # Erasable terrain (story mechanics SM7): a wall that stands until
        # `world.erase metal_detector_lab_boulder` and returns on
        # `actor.restore metal_detector_lab_boulder`.
        entity("LockWall", 1400, FLOOR - 160, 48, 160, id=BOULDER, name="erasable boulder",
               gated_by=f"world.flag_set erased_{BOULDER}"),
        # A stationary Void (story mechanics SM7): what enters it, other than
        # a player, is removed (`removal_` names a removal volume).
        entity("DamageVolume", 960, FLOOR - 128, 96, 128, name="removal_lab_void", damage=0.0),
    ]
    return {LAB: room(LAB, lab, at=AT, size=(W, H), title="Metal detector lab", biome="lab",
                      music="tech_bros_disruption", bg="#1c1a22", generator=GENERATOR)}


def main(argv: list[str]) -> int:
    paths = []
    for rid, text in specs().items():
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        paths.append(path)
        print(f"wrote {path}")
    if "--apply" in argv:
        return make_rooms(WORLD, paths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
