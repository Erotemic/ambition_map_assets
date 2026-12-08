#!/usr/bin/env python3
"""Copy the Science orchard and its standing surfaces to the practice arena."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "tools" / "ambition_ldtk_tools"))

from ambition_ldtk_tools.area_authoring import build_entity_instance, load_project
from ambition_ldtk_tools.edit.set_field import find_ambition_layer, find_level
from ambition_ldtk_tools.edit.intgrid import find_intgrid_layer
from ambition_ldtk_tools.edit.move import apply_move
from ambition_ldtk_tools.ldtk.paths import default_worlds_dir
from ambition_ldtk_tools.ldtk.transaction import LdtkTransaction


def field(entity, name):
    return next((f["__value"] for f in entity["fieldInstances"] if f["__identifier"] == name), None)


def orchard_entities(level):
    entities = find_ambition_layer(level)["entityInstances"]
    trees = [e for e in entities if e["__identifier"] == "Prop"
             and (field(e, "name") or "").startswith("shoulders_apple_tree_")]

    def inside_tree(apple):
        x, y = apple["px"]
        return any(tx <= x < tx + tree["width"] and ty <= y < ty + tree["height"]
                   for tree in trees for tx, ty in [tree["px"]])

    return trees + [e for e in entities if e["__identifier"] == "GroundItem"
                    and field(e, "name") == "apple" and inside_tree(e)]


def spec(entity):
    return dict(type=entity["__identifier"], px=entity["px"],
                size=[entity["width"], entity["height"]], fields={
                    f["__identifier"]: f["__value"] for f in entity["fieldInstances"]
                    if f["__value"] is not None
                })


def key(item):
    fields = item["fields"]
    return item["type"], fields.get("id", fields.get("name"))


def main():
    worlds = default_worlds_dir()
    science = find_level(load_project(worlds / "science.ldtk"), "gnu_ton_shoulders")
    transaction = LdtkTransaction(worlds / "sandbox.ldtk", in_place=True)
    project = transaction.project
    practice = find_level(project, "gnu_ton_arena")
    source = find_intgrid_layer(science, "Collision")
    dest = find_intgrid_layer(practice, "Collision")
    if source["__gridSize"] != dest["__gridSize"] or source["__cHei"] != dest["__cHei"]:
        raise SystemExit("The arena collision grids have different scales or heights.")
    for row in range(dest["__cHei"]):
        for column in range(dest["__cWid"]):
            current = row * dest["__cWid"] + column
            original = row * source["__cWid"] + column
            if source["intGridCsv"][original] == 2:
                if dest["intGridCsv"][current] not in (0, 2):
                    raise SystemExit(f"A tree platform overlaps a solid cell at {column}, {row}.")
                dest["intGridCsv"][current] = 2
            elif dest["intGridCsv"][current] == 2:
                dest["intGridCsv"][current] = 0

    entities = find_ambition_layer(practice)["entityInstances"]
    existing = orchard_entities(practice)
    desired = [spec(e) for e in orchard_entities(science)]
    for item in desired:
        if "id" in item["fields"]:
            item["fields"]["id"] = f"practice_{item['fields']['id']}"
    by_key = {key(spec(entity)): entity for entity in existing}
    for item in desired:
        entity = by_key.pop(key(item), None)
        if entity is not None and spec(entity)["fields"] == item["fields"]:
            if spec(entity) != item:
                apply_move(entity, item["px"], item["size"], dest["__gridSize"],
                           practice["worldX"], practice["worldY"])
            continue
        if entity is not None:
            entities.remove(entity)
        entities.append(build_entity_instance(project, item, dest["__gridSize"],
                                              practice["worldX"], practice["worldY"]))
    for obsolete in by_key.values():
        entities.remove(obsolete)
    transaction.finish(noop_message="The practice orchard matches Science.", write_message="Updated {path}")


if __name__ == "__main__":
    main()
