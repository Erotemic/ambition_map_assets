"""Add the two already-authored Automaton spawns without replacing LDtk-owned rooms.

Dry run by default; --apply preserves every other entity, layer and ownership
record. The coordinates match make_specs.py. An existing spawn, including one
that has been moved by a level designer, is never repositioned or duplicated.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from ambition_ldtk_tools import generated_record
from ambition_ldtk_tools.area_authoring import build_entity_instance
from ambition_ldtk_tools.edit.set_field import find_level, find_ambition_layer
from ambition_ldtk_tools.ldtk.transaction import LdtkTransaction

WORLD = Path(__file__).resolve().parents[2] / "worlds" / "automaton.ldtk"
SPAWNS = (
    ("automaton_works", {
        "type": "NpcSpawn", "px": [812, 582], "size": [36, 58],
        "fields": {"character_id": "npc_automaton_cafe_keeper", "prompt": "Talk",
                   "dialogue_id": "automaton_cafe_keeper", "brain_override": "stand_still"},
    }),
    ("automaton_life", {
        "type": "EnemySpawn", "px": [1820, 831], "size": [40, 65],
        "fields": {"name": "automaton_life_deadlock_0", "character_id": "deadlock",
                   "brain": "combatant", "respawn": "OnRoomReenter"},
    }),
)


def field(inst, key):
    return next((f["__value"] for f in inst.get("fieldInstances", [])
                 if f["__identifier"] == key), None)


def migrate(project):
    changed = []
    for room, spec in SPAWNS:
        level = find_level(project, room)
        layer = find_ambition_layer(level)
        cid = spec["fields"]["character_id"]
        # Inspect every entity layer, not only the layer we normally author.
        # A designer may already have placed this character elsewhere in the room.
        existing = [e for ly in level.get("layerInstances", [])
                    for e in ly.get("entityInstances", [])
                    if e["__identifier"] in ("EnemySpawn", "NpcSpawn")
                    and field(e, "character_id") == cid]
        if existing:
            print(f"{room}: {cid} already present; preserving {len(existing)} existing instance(s).")
            continue
        grid = int(layer.get("__gridSize", project.get("defaultGridSize", 16)))
        layer["entityInstances"].append(build_entity_instance(
            project, spec, grid, level["worldX"], level["worldY"]))
        changed.append(room)
        print(f"{room}: add {cid} at {spec['px']}.")
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ldtk", type=Path, default=WORLD)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    ownership = dict(generated_record.status(args.ldtk))
    tx = LdtkTransaction(args.ldtk, dry_run=not args.apply, in_place=args.apply)
    changed = migrate(tx.project)
    if not changed:
        print("No missing session spawns.")
        return
    tx.note_changed()
    if not args.apply:
        print("Dry run: no files written. Add --apply to migrate.")
        return
    tx.finish(write_message="wrote {path}")
    # LDtk-owned and hand-edited rooms keep their original ownership and record.
    generated = [rid for rid in changed if ownership.get(rid) == "generated"]
    if generated:
        generated_record.record(args.ldtk, generated)


if __name__ == "__main__":
    main()
