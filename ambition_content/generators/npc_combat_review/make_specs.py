#!/usr/bin/env python3
"""Build two Sandbox rooms for combat review."""

import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from district_kit import WORLDS, edge, ledge, make_rooms, resident, room, sign, solid, start

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/npc_combat_review/make_specs.py"
WIDTH, HEIGHT, FLOOR = 960, 464, 400
CYCLOPS = "npc_review_cyclops"
DRAKE = "npc_review_drake"


def specs(*, connected):
    for index, (room_id, character, height, width) in enumerate(
        ((CYCLOPS, "cyclops", 130, 80), (DRAKE, "drake", 88, 104))
    ):
        left = index == 0
        entities = [
            solid("floor", 0, FLOOR, WIDTH, HEIGHT - FLOOR),
            solid("outer wall", 0 if left else WIDTH - 16, 0, 16, FLOOR),
            solid("ceiling", 0, 0, WIDTH, 16),
            start(room_id, 192, FLOOR),
            resident(character, f"hall_{character}", 480, FLOOR, w=width, h=height),
            ledge("lower step", 640, FLOOR - 72, 112),
            ledge("upper platform", 752, FLOOR - 144, 144),
            sign("review sign", 192, 192, f"Combat review / {character}"),
        ]
        if connected:
            entities.append(edge(
                f"{room_id}_edge", "next review room", WIDTH - 16 if left else 0,
                FLOOR, DRAKE if left else CYCLOPS,
                f"{DRAKE if left else CYCLOPS}_edge",
            ))
        yield room_id, room(
            room_id, entities, at=(97536 + index * WIDTH, 0),
            size=(WIDTH, HEIGHT), title=f"Combat review / {character}",
            biome="basement", music="tech_bros_disruption", bg="#1e1a1a",
            generator=GENERATOR,
        )


if __name__ == "__main__":
    levels = {level["identifier"] for level in json.loads(WORLD.read_text())["levels"]}
    missing = {CYCLOPS, DRAKE} - levels
    with tempfile.TemporaryDirectory(prefix="ambition-npc-combat-review-") as directory:
        if missing:
            # Both rooms must exist before the editor can validate either exit.
            paths = []
            for room_id, text in specs(connected=False):
                if room_id in missing:
                    path = Path(directory) / f"{room_id}.ron"
                    path.write_text(text)
                    paths.append(path)
            if result := make_rooms(WORLD, paths, rooms=missing):
                raise SystemExit(result)
        paths = []
        for room_id, text in specs(connected=True):
            path = Path(directory) / f"{room_id}.ron"
            path.write_text(text)
            paths.append(path)
        raise SystemExit(make_rooms(WORLD, paths))
