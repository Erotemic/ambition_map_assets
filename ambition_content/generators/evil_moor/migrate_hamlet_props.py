"""Replace only Lower Godwin's two legacy scenery props with individual props.

Run after publishing the modular targets. Default is a dry run; --apply edits
only the hamlet's scenery instances and preserves the room's ownership status.
Already migrated or partially edited rooms are never silently overwritten.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from make_specs import HAMLET, HAMLET_PIECES, WORLD
from district_scenery import body_box
from ambition_ldtk_tools import generated_record
from ambition_ldtk_tools.area_authoring import build_entity_instance
from ambition_ldtk_tools.edit.set_field import find_level, find_ambition_layer
from ambition_ldtk_tools.ldtk.transaction import LdtkTransaction


# The source snapshot's legacy boxes, in level-local world pixels. Refuse to
# flatten someone else's edited arrangement back to the original layout.
LEGACY = {
    "hamlet_west": (108, 370, 948, 286),
    "hamlet_east": (1124, 405, 1227, 251),
}


def field(inst, name):
    return next((f["__value"] for f in inst.get("fieldInstances", [])
                 if f["__identifier"] == name), None)


def migrate(project, bounds=body_box):
    level = find_level(project, HAMLET)
    layer = find_ambition_layer(level)
    entities = layer["entityInstances"]
    names = {kind for kind, _, _ in HAMLET_PIECES}
    old = [(i, e) for i, e in enumerate(entities)
           if e["__identifier"] == "Prop" and field(e, "kind") in LEGACY]
    new = [e for e in entities
           if e["__identifier"] == "Prop" and field(e, "kind") in names]
    if not old and len(new) == len(names) and {field(e, "kind") for e in new} == names:
        return 0  # Preserve an already rearranged modular scene.
    if new or len(old) != 2 or {field(e, "kind") for _, e in old} != set(LEGACY):
        raise SystemExit("Unexpected or partial hamlet migration; inspect the room in LDtk.")
    for _, e in old:
        if (*e["px"], e["width"], e["height"]) != LEGACY[field(e, "kind")]:
            raise SystemExit("Legacy scenery has been moved or resized; arrange the modular props manually.")
    # Resolve every published sheet before allocating IDs or changing the map.
    specs = []
    for kind, x, y in HAMLET_PIECES:
        bx, by, bw, bh = bounds(kind)
        specs.append({"type": "Prop", "px": [round(x + bx / 2), round(y + by / 2)],
                      "size": [round(bw / 2), round(bh / 2)],
                      "fields": {"name": kind, "kind": kind}})
    grid = int(layer.get("__gridSize", project.get("defaultGridSize", 16)))
    replacements = [build_entity_instance(project, s, grid, level["worldX"], level["worldY"])
                    for s in specs]
    # Preserve the authored draw order within each half, and the relative order
    # of all pre-existing entities (including the standalone bell tower).
    split = next(i for i, (kind, _, _) in enumerate(HAMLET_PIECES) if kind == "hamlet_well")
    groups = {"hamlet_west": replacements[:split], "hamlet_east": replacements[split:]}
    old_indices = {i: field(e, "kind") for i, e in old}
    layer["entityInstances"] = [item for i, e in enumerate(entities)
                                for item in (groups[old_indices[i]] if i in old_indices else [e])]
    return len(replacements)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ldtk", type=Path, default=WORLD)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--list-targets", action="store_true", help="Print the new sprite target names and exit.")
    args = parser.parse_args()
    if args.list_targets:
        print("\n".join(kind for kind, _, _ in HAMLET_PIECES))
        return
    status = dict(generated_record.status(args.ldtk)).get(HAMLET)
    tx = LdtkTransaction(args.ldtk, dry_run=not args.apply, in_place=args.apply)
    count = migrate(tx.project)
    if not count:
        print("Hamlet already modular; no changes.")
        return
    tx.note_changed()
    print(f"Replace two legacy scenery props with {count} independently placeable props.")
    if not args.apply:
        print("Dry run: no files written. Add --apply to migrate.")
        return
    tx.finish(write_message="wrote {path}")
    # Do not erase the evidence of earlier hand edits or change LDtk ownership.
    if status == "generated":
        generated_record.record(args.ldtk, [HAMLET])


if __name__ == "__main__":
    main()
