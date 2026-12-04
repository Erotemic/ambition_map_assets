#!/usr/bin/env python3
"""Write the door-lock test bed in the sandbox (docs/planning/engine/door-locks.md):
a hall entered from the central hub, with a lever, a barred door, a key door
with its key on the floor (it comes back a few seconds after it is taken),
a barred side exit and a switch that locks the key door again; behind each
door, a small room with the way back, and in the keyed room a second reset
switch, so the key door can be relocked from its far side.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/door_lock_lab/make_specs.py           # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/door_lock_lab/make_specs.py --apply   # and makes the rooms

Run it from the repository root. The locks themselves are the game's rows
(`game/ambition_content/assets/data/door_locks.ron`): the barred door and
the side exit open while the lever is on; the key door takes the key and
stays open until a `ResetDoorLocks` switch clears it.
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
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_door_lock_lab_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))

from district_kit import WALL, WORLDS, door, edge, entity, make_rooms, room, sign, solid, start  # noqa: E402

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/door_lock_lab/make_specs.py"
LAB = "door_lock_lab"
BARRED = "door_lock_lab_barred"
KEYED = "door_lock_lab_keyed"
BEYOND = "door_lock_lab_beyond"
LEVER = "door_lock_lab_lever"
EAST_EXIT = "door_lock_lab_east"
KEY = "barrowwardkey"
#: The hub door that leads here (in the LDtk-owned `central_hub_main` level of
#: the hub room, so its zone is authored there).
HUB, HUB_DOOR = "central_hub_complex", "door_lock_lab_door"
W, SW, H, FLOOR, CEILING = 1280, 480, 320, 256, 64
#: East of every other sandbox room.
AT = (90112, 0)


def shell(width, west_open: bool, east_open: bool):
    """Floor, ceiling and the closed ends of a room."""
    parts = [
        solid("floor", 0, FLOOR, width, H - FLOOR),
        solid("ceiling", 0, 0, width, CEILING),
    ]
    if not west_open:
        parts.append(solid("west wall", 0, CEILING, WALL, FLOOR - CEILING))
    if not east_open:
        parts.append(solid("east wall", width - WALL, CEILING, WALL, FLOOR - CEILING))
    return parts


def specs() -> dict[str, str]:
    lab = shell(W, west_open=False, east_open=True) + [
        door("lab_hub_door", "back to the hub", 40, FLOOR, HUB, HUB_DOOR),
        start(LAB, 140, FLOOR),
        sign("lab sign", 560, CEILING + 16, "The lever lifts the bars. The key opens the chains; a switch locks them again."),
        entity("Switch", 240, FLOOR - 36, 28, 36, id=LEVER, name="the bar lever",
               prompt="Pull the bar lever", action="ToggleFlag"),
        door("lab_barred_door", "the barred door", 400, FLOOR, BARRED, "barred_back"),
        entity("PickupSpawn", 640, FLOOR - 48, 32, 32, name="the bronze ward key",
               kind=f"item:{KEY}", respawn="AfterSeconds", respawn_seconds=3.0, sprite="barrow_ward_key"),
        door("lab_key_door", "the chained door", 840, FLOOR, KEYED, "keyed_back"),
        entity("Switch", 1000, FLOOR - 36, 28, 36, id="door_lock_lab_reset", name="the lock reset",
               prompt="Lock the chained door again", action="ResetDoorLocks"),
        edge(EAST_EXIT, "the barred way east", W - 16, FLOOR, BEYOND, "beyond_west"),
    ]
    barred = shell(SW, west_open=False, east_open=False) + [
        start(BARRED, 240, FLOOR),
        door("barred_back", "back to the lab", 120, FLOOR, LAB, "lab_barred_door"),
    ]
    keyed = shell(SW, west_open=False, east_open=False) + [
        start(KEYED, 240, FLOOR),
        door("keyed_back", "back to the lab", 120, FLOOR, LAB, "lab_key_door"),
        entity("Switch", 320, FLOOR - 36, 28, 36, id="door_lock_lab_keyed_reset", name="the far lock reset",
               prompt="Lock the chained door again", action="ResetDoorLocks", target_encounter="lab_key_door"),
    ]
    beyond = shell(SW, west_open=True, east_open=False) + [
        start(BEYOND, 240, FLOOR),
        edge("beyond_west", "back to the lab", 0, FLOOR, LAB, EAST_EXIT),
    ]
    common = dict(biome="lab", music="tech_bros_disruption", bg="#1c1a22", generator=GENERATOR)
    return {
        LAB: room(LAB, lab, at=AT, size=(W, H), title="Door lock lab", **common),
        BEYOND: room(BEYOND, beyond, at=(AT[0] + W, AT[1]), size=(SW, H), **common),
        BARRED: room(BARRED, barred, at=(AT[0], AT[1] + H + 64), size=(SW, H), **common),
        KEYED: room(KEYED, keyed, at=(AT[0] + SW + 64, AT[1] + H + 64), size=(SW, H), **common),
    }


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
