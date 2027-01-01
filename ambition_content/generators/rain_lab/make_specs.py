"""Build the Rain Lab and its door on the lower walk of the Sandbox hub."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from district_kit import WORLDS, run, door, entity, make_rooms, prop, room, sign, solid, start
from ambition_ldtk_tools.edit.set_field import find_ambition_layer, find_level

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/rain_lab/make_specs.py"
LAB = "rain_lab"
W, H, FLOOR = 1088, 496, 432


def spec():
    pieces = [
        solid("floor", 0, FLOOR, W, H - FLOOR),
        solid("west wall", 0, 0, 32, FLOOR),
        solid("east wall", W - 32, 0, 32, FLOOR),
        start(LAB, 536, FLOOR),
        door("rain_lab_entry", "Sandbox basement", 64, FLOOR, "central_hub_complex", "rain_lab_door"),
        sign("instructions", 544, 74, "Start with drizzle. Clear the sky to draw again.", 740),
    ]
    # Leave the top open to the sky. Both pictures sit above the travellers.
    for x, kind, title in [(340, "chalk_sketch", "Open to the rain"), (748, "chalk_portrait", "Under glass")]:
        pieces.append(prop(title, kind, x - 180, 118, 360, 208, id=kind, draw="Structure"))
        pieces.append(sign(kind, x, 335, title, 300))
    for x, sky, label in [(310, "clear", "Clear and redraw"), (544, "drizzle", "Drizzle"), (778, "storm", "Storm")]:
        pieces.append(entity("Switch", x - 12, FLOOR - 32, 24, 32, id=f"rain_lab_{sky}",
                             name=label, prompt=label, action="ToggleFlag",
                             on_activate=f"world.set_region weather_rain_lab {sky}"))
    return room(LAB, pieces, at=(196000, 0), size=(W, H), biome="lab", parallax_theme=LAB,
                backdrop="hobford", title="Rain Lab", music="tech_bros_disruption",
                zoom=0.80, view_lift=116, bg="#29374a", generator=GENERATOR)


def main():
    with TemporaryDirectory(prefix="ambition-rain-lab-") as directory:
        out = Path(directory)
        path = out / f"{LAB}.ron"
        path.write_text(spec())
        # The flat walk has a gap between the breakables and switch doors.
        basement = find_ambition_layer(find_level(json.loads(WORLD.read_text()), "central_hub_basement"))
        if not any(field["__value"] == "rain_lab_door" for placed in basement["entityInstances"]
               for field in placed["fieldInstances"]):
            hub = out / "hub_door.json"
            hub.write_text(json.dumps({
                "level_id": "central_hub_basement",
                "entities": [{"type": "LoadingZone", "px": [1290, 832], "size": [48, 96], "fields": {
                    "id": "rain_lab_door", "name": "Rain Lab", "activation": "Door",
                    "target_room": LAB, "target_zone": "rain_lab_entry", "bidirectional": True,
                }}],
            }))
            code, _ = run("entity", "add", str(hub), "--ldtk", str(WORLD), "--no-validate")
            if code:
                return code
        return make_rooms(WORLD, [path])


if __name__ == "__main__":
    raise SystemExit(main())
