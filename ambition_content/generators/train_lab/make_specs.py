#!/usr/bin/env python3
"""Write the train test bed in the sandbox (story mechanics SM1 cut T2): two
rooms side by side, and one train that runs east through both of them and
back under their floors.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/train_lab/make_specs.py           # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/train_lab/make_specs.py --apply   # and makes the rooms

Run it from the repository root. The app test
`story_mechanics_land::a_rider_crosses_into_the_next_room_on_its_car`
plays it.

Each room holds its own copy of the one track, moved by the room's place:
the track is on a timetable (`mode: "Timetable"`), so both copies of the car
are at one world place at one time. A rider that the car carries into the
east room's edge exit at deck height arrives in the next room on the same
car.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
TOOL_SPECS = TOOL_ROOT / "specs"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_train_lab_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))

from district_kit import WALL, WORLDS, edge, entity, make_rooms, room, sign, solid, start  # noqa: E402

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/train_lab/make_specs.py"
WEST = "train_lab_west"
EAST = "train_lab_east"
W, H = 1600, 640
FLOOR = 576
#: The car's top, its size and speed.
DECK = 448
CAR_W, CAR_H = 320, 32
SPEED = 200
#: East of every other sandbox room.
AT = (190000, 0)
#: The one track in the west room's coordinates: east along the deck height
#: through both rooms, down under the floors, west, and up again.
TRACK = ((-400, DECK + CAR_H // 2), (2 * W + 400, DECK + CAR_H // 2), (2 * W + 400, H + 400), (-400, H + 400))


def track(rid, shift):
    """The room's copy of the track and the car on it, `shift` east of the
    west room."""
    points = ";".join(f"{x - shift},{y}" for x, y in TRACK)
    path_id = f"{rid}_track"
    return [
        entity("KinematicPath", 0, DECK, 64, 16, name=f"{rid} track", id=path_id, points=points,
               speed=SPEED, mode="Timetable"),
        # The box is where the editor shows the car; in play the car stands
        # where the timetable puts it.
        entity("MovingPlatform", 100, DECK, CAR_W, CAR_H, id=f"{rid}_car",
               name="lab car", path_id=path_id, one_way=True, visual="history_rail_wagon"),
    ]


def specs() -> dict[str, str]:
    west = [
        solid("floor", 0, FLOOR, W, H - FLOOR),
        solid("west wall", 0, 0, WALL, FLOOR),
        start(WEST, 200, FLOOR),
        sign("lab sign", 300, 280, "Ride the car east, into the next room", 520),
        edge("west_to_east_floor", "on, on foot", W - 16, FLOOR, EAST, "east_from_west_floor"),
        edge("west_to_east_deck", "on, on the car", W - 16, DECK, EAST, "east_from_west_deck"),
        *track(WEST, 0),
    ]
    east = [
        solid("floor", 0, FLOOR, W, H - FLOOR),
        solid("east wall", W - WALL, 0, WALL, FLOOR),
        start(EAST, 200, FLOOR),
        edge("east_from_west_floor", "back, on foot", 0, FLOOR, WEST, "west_to_east_floor"),
        edge("east_from_west_deck", "back, on the car", 0, DECK, WEST, "west_to_east_deck"),
        *track(EAST, W),
    ]
    common = dict(biome="lab", music="tech_bros_disruption", bg="#1c1a22", generator=GENERATOR)
    return {
        WEST: room(WEST, west, at=AT, size=(W, H), title="Train lab", **common),
        EAST: room(EAST, east, at=(AT[0] + W, AT[1]), size=(W, H), **common),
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
