#!/usr/bin/env python3
"""Build two Sandbox rooms for combat review."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from ambition_ldtk_tools import generated_record, ron_parse
from ambition_ldtk_tools.area_authoring import compile_area_create_plan
from ambition_ldtk_tools.edit.postprocess import finish_prepared_edit
from ambition_ldtk_tools.ldtk.transaction import LdtkTransaction
from district_kit import WORLDS, edge, ledge, resident, room, selected_rooms, sign, solid, start

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/npc_combat_review/make_specs.py"
WIDTH, HEIGHT, FLOOR = 960, 464, 400
CYCLOPS = "npc_review_cyclops"
DRAKE = "npc_review_drake"


def specs():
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
        other_room = DRAKE if left else CYCLOPS
        entities.append(edge(
            f"{room_id}_edge", "next review room", WIDTH - 16 if left else 0,
            FLOOR, other_room, f"{other_room}_edge",
        ))
        yield room_id, room(
            room_id, entities, at=(97536 + index * WIDTH, 0),
            size=(WIDTH, HEIGHT), title=f"Combat review / {character}",
            biome="basement", music="tech_bros_disruption", bg="#1e1a1a",
            generator=GENERATOR,
        )


def main():
    tx = LdtkTransaction(WORLD, in_place=True)
    existing = {level["identifier"]: level for level in tx.project["levels"]}
    owned = set(generated_record.load(WORLD)["ldtk_owned"])
    requested = selected_rooms()
    if requested is not None and requested.isdisjoint({CYCLOPS, DRAKE}):
        return 0
    made = {}
    for room_id, text in specs():
        if room_id in owned:
            continue
        if room_id in existing and "--overwrite-hand-edits" not in sys.argv[1:]:
            if reason := generated_record.check(WORLD, existing[room_id]):
                raise SystemExit(reason)
        plan, _, _ = compile_area_create_plan(
            tx.project, ron_parse.load(text), replace_existing=True,
        )
        tx.note_changed(plan.apply(tx.project))
        made[room_id] = GENERATOR

    # Validate the two exits in the same edit.
    if result := finish_prepared_edit(tx, validate=True, schema=None):
        return result
    generated_record.record(WORLD, list(made), made)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
