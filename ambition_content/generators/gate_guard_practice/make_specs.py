#!/usr/bin/env python3
"""Build the practice room for the gate guards.

Three guards hold one road. A service drain goes under them, deeper than the
distance at which they notice a body, and comes up behind them. So a player
can fight the group or go past it.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/gate_guard_practice/make_specs.py
"""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from ambition_ldtk_tools import generated_record, ron_parse
from ambition_ldtk_tools.area_authoring import compile_area_create_plan
from ambition_ldtk_tools.edit.postprocess import finish_prepared_edit
from ambition_ldtk_tools.ldtk.transaction import LdtkTransaction
from district_kit import WORLDS, entity, ledge, room, selected_rooms, sign, solid, start

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/gate_guard_practice/make_specs.py"
ROOM = "gate_guard_practice"
WIDTH, HEIGHT = 2400, 816
ROAD, DRAIN = 400, 752
#: The two hatches, 120 px wide. Each is farther from every guard than that
#: guard's `aggro_radius` in `character_catalog.ron`, with its spread of a fifth.
HATCHES = (480, 1840)
POST_TOP = ROAD - 144
STEP = 72


def guard(character, profile, height, x, feet):
    return entity("EnemySpawn", x - 16, feet - height, 32, height, name=f"{ROOM}_{character}",
                  character_id=character, brain_profile=profile, respawn="OnRoomReenter")


def spec():
    west, east = HATCHES
    entities = [
        solid("west road", 0, ROAD, west, HEIGHT - ROAD),
        solid("road over the drain", west + 120, ROAD, east - west - 120, 240),
        solid("east road", east + 120, ROAD, WIDTH - east - 120, HEIGHT - ROAD),
        solid("drain floor", west, DRAIN, east + 120 - west, HEIGHT - DRAIN),
        solid("ceiling", 0, 0, WIDTH, 16),
        solid("west wall", 0, 16, 16, ROAD - 16),
        solid("east wall", WIDTH - 16, 16, 16, ROAD - 16),
        start(ROOM, 160, ROAD),
        ledge("post step", 1062, ROAD - STEP, 88),
        ledge("guard post", 1150, POST_TOP, 160),
        guard("npc_authority_patrol", "gate_guard", 69, 1000, ROAD),
        guard("npc_authority_soldier", "gate_guard", 70, 1080, ROAD),
        # At the lip: farther back, its shots end in its own post. Under the
        # post is cover.
        guard("npc_authority_soldier_female", "gate_guard_post", 68, 1172, POST_TOP),
        sign("drain sign", west + 60, ROAD - 150, "SERVICE DRAIN", 220),
        sign("gate sign", 2180, ROAD - 150, "GATE", 220),
    ]
    for side, x in zip(("west", "east"), HATCHES, strict=True):
        entities += [ledge(f"{side} hatch", x, ROAD, 120)]
        entities += [ledge(f"{side} rung {n}", x, DRAIN - STEP * n, 120) for n in range(1, 5)]
    return room(ROOM, entities, at=(97536, 1024), size=(WIDTH, HEIGHT), title="Practice / Gate guards",
                biome="frontier_siding", music="tech_bros_disruption", bg="#6b5a48", generator=GENERATOR,
                extra="\n    practice: true,")


def main():
    requested = selected_rooms()
    if requested is not None and ROOM not in requested:
        return 0
    tx = LdtkTransaction(WORLD, in_place=True)
    existing = {level["identifier"]: level for level in tx.project["levels"]}
    if ROOM in set(generated_record.load(WORLD)["ldtk_owned"]):
        return 0
    if ROOM in existing and "--overwrite-hand-edits" not in sys.argv[1:]:
        if reason := generated_record.check(WORLD, existing[ROOM]):
            raise SystemExit(reason)
    plan, _, _ = compile_area_create_plan(tx.project, ron_parse.load(spec()), replace_existing=True)
    tx.note_changed(plan.apply(tx.project))
    if result := finish_prepared_edit(tx, validate=True, schema=None):
        return result
    generated_record.record(WORLD, [ROOM], {ROOM: GENERATOR})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
