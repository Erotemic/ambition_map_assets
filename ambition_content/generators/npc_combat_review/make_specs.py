#!/usr/bin/env python3
"""Build the Sandbox rooms for combat review."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from ambition_ldtk_tools import generated_record, ron_parse
from ambition_ldtk_tools.area_authoring import compile_area_create_plan
from ambition_ldtk_tools.edit.postprocess import finish_prepared_edit
from ambition_ldtk_tools.ldtk.transaction import LdtkTransaction
from district_kit import WORLDS, edge, entity, ledge, resident, room, selected_rooms, sign, solid, start

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/npc_combat_review/make_specs.py"
WIDTH, HEIGHT, FLOOR = 960, 464, 400
ROOMS = (
    ("npc_review_cyclops", "cyclops", 130, 80),
    ("npc_review_drake", "drake", 88, 104),
    ("npc_review_kobold", "kobold_spearman", 54, 32),
)
GOBLIN_ROOMS = (
    ("npc_review_raider", "npc_lab_raider", 48, 32),
    ("npc_review_forest_spear", "npc_goblin_forest_spear", 48, 32),
    ("npc_review_goblin_brute", "npc_goblin_brute", 56, 32),
)


def specs():
    rooms = ROOMS + GOBLIN_ROOMS
    for index, (room_id, character, height, width) in enumerate(rooms):
        if index < len(ROOMS):
            body = resident(character, f"hall_{character}", 480, FLOOR, w=width, h=height)
        else:
            body = entity(
                "EnemySpawn", 480 - width // 2, FLOOR - height, width, height,
                name=character, character_id=character, respawn="OnRoomReenter",
            )
        entities = [
            solid("floor", 0, FLOOR, WIDTH, HEIGHT - FLOOR),
            solid("ceiling", 0, 0, WIDTH, 16),
            start(room_id, 192, FLOOR),
            body,
            ledge("lower step", 640, FLOOR - 72, 112),
            ledge("upper platform", 752, FLOOR - 144, 144),
            sign("review sign", 192, 192, f"Combat review / {character}"),
        ]
        for step, x in ((-1, 0), (1, WIDTH - 16)):
            neighbor = index + step
            if 0 <= neighbor < len(rooms):
                other_room = rooms[neighbor][0]
                inward = "west" if step < 0 else "east"
                outward = "east" if step < 0 else "west"
                # Keep the original zone IDs between the first two rooms.
                origin_id = f"{room_id}_edge" if index + neighbor == 1 else f"{room_id}_{inward}"
                destination_id = f"{other_room}_edge" if index + neighbor == 1 else f"{other_room}_{outward}"
                entities.append(edge(origin_id, "next review room", x, FLOOR, other_room, destination_id))
            else:
                entities.append(solid("outer wall", x, 0, 16, FLOOR))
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
    if requested is not None and requested.isdisjoint(room_id for room_id, *_ in ROOMS + GOBLIN_ROOMS):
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

    # Validate the exits in the same edit.
    if result := finish_prepared_edit(tx, validate=True, schema=None):
        return result
    generated_record.record(WORLD, list(made), made)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
