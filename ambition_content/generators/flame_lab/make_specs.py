"""Build the Flame Lab and its door in the Sandbox basement."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from district_kit import WORLDS, door, edge, entity, make_rooms, prop, resident, room, sign, solid, start
from ambition_ldtk_tools.edit import entities

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/flame_lab/make_specs.py"
LAB = "flame_lab"
WIND = "flame_lab_wind"
WIDTH, HEIGHT, FLOOR = 1280, 352, 288
X = 93696


def spec():
    floor = solid("floor", 0, FLOOR, WIDTH, HEIGHT - FLOOR)
    ceiling = solid("ceiling", 0, 0, WIDTH, 32)
    common = dict(size=(WIDTH, HEIGHT), music="tech_bros_disruption", generator=GENERATOR, zoom=0.84)
    still = [
        floor, ceiling, solid("west wall", 0, 32, 32, FLOOR - 32),
        start(LAB, 152, FLOOR),
        door("flame_lab_entry", "to basement hub", 64, FLOOR, "central_hub_complex", "flame_lab_door"),
        sign("still air sign", 286, 74, "Still air. Use F3 → Ignition to light Scout."),
        sign("swatch sign", 578, 115, "Warm, cold and Void"),
        prop("warm fire", "breakable_wood_crate", 466, FLOOR - 44, 44, 44, id="flame_lab_warm"),
        prop("cold fire", "breakable_wood_crate", 548, FLOOR - 44, 44, 44, id="flame_lab_cold"),
        prop("Void fire", "breakable_wood_crate", 630, FLOOR - 44, 44, 44, id="flame_lab_void"),
        resident("npc_flying_shark", "hall_npc_burning_flying_shark", 866, FLOOR, w=112),
        edge("flame_lab_east", "crosswind runway", WIDTH - 16, FLOOR, WIND, "flame_lab_west"),
    ]
    wind = [
        floor, ceiling, solid("east wall", WIDTH - 32, 32, 32, FLOOR - 32),
        solid("portal test wall", 624, 96, 32, 176),
        start(WIND, 128, FLOOR),
        edge("flame_lab_west", "still air", 0, FLOOR, LAB, "flame_lab_east"),
        sign("crosswind sign", 283, 72, "Crosswind. Run in both directions."),
        sign("portal sign", 920, 72, "Jump into either side of the portal wall."),
        entity("Portal", 606, 150, 18, 92, id="flame_lab_portal_a", name="Flame Lab", color="purple", normal="left", link="flame_lab_pair"),
        entity("Portal", 656, 150, 18, 92, id="flame_lab_portal_b", name="Flame Lab", color="purple", normal="right", link="flame_lab_pair"),
        prop("Void fire on a light backdrop", "breakable_wood_crate", 427, FLOOR - 44, 44, 44, id="flame_lab_void_light"),
    ]
    return {
        LAB: room(LAB, still, at=(X, 0), biome="lab", bg="#202333", title="Flame Lab", **common),
        WIND: room(WIND, wind, at=(X + WIDTH, 0), biome="lab", parallax_theme="interior_empty_plaster",
                   bg="#ddd3bc", title="Flame Lab Crosswind", **common),
    }


def main():
    with TemporaryDirectory(prefix="ambition-flame-lab-") as directory:
        output = Path(directory)
        rooms = []
        for name, text in spec().items():
            path = output / f"{name}.ron"
            path.write_text(text)
            rooms.append(path)
        result = make_rooms(WORLD, rooms)
        if result != 0:
            return result
        project = entities.load_project(WORLD)
        basement = entities.find_ambition_layer(entities.find_level(project, "central_hub_basement"))
        for placed in basement["entityInstances"]:
            if any(field["__value"] == "flame_lab_door" for field in placed["fieldInstances"]):
                return 0
        hub_door = output / "hub_door.json"
        hub_door.write_text(json.dumps({
            "level_id": "central_hub_basement",
            "entities": [{"type": "LoadingZone", "px": [1000, 832], "size": [48, 96], "fields": {
                "id": "flame_lab_door", "name": "Flame Lab", "activation": "Door",
                "target_room": LAB, "target_zone": "flame_lab_entry", "bidirectional": True,
            }}],
        }))
        return entities.main([str(hub_door), "--ldtk", str(WORLD), "--in-place"])


if __name__ == "__main__":
    raise SystemExit(main())
