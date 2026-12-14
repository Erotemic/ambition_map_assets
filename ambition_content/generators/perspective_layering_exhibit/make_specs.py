#!/usr/bin/env python3
"""Build the Sandbox exhibit for scenery depth."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from district_kit import SANDBOX_LDTK, ledge, make_rooms, room, sign, solid, start
from district_scenery import piece

ID = "perspective_layering_exhibit"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/perspective_layering_exhibit/make_specs.py"
WIDTH, HEIGHT, FLOOR = 1360, 640, 544


def main():
    entities = [
        solid("terrace floor", 0, FLOOR, WIDTH, HEIGHT - FLOOR),
        solid("west wall", 0, 0, 16, FLOOR),
        solid("east wall", WIDTH - 16, 0, 16, FLOOR),
        start(ID, WIDTH // 2 - 120, FLOOR),
        ledge("west lookout", 232, FLOOR - 64, 144),
        ledge("east lookout", 984, FLOOR - 64, 144),
        sign("survey markers", 690, 453, "Three towers of the same height · 760 back · 230 back · 125 forward", 545),
        # The survey itself: one published tower art, three authored depths.
        # `scenery_depth` is room units from the play plane, positive toward
        # the camera; XY is where the author wants the card on the play plane,
        # and the perspective view projects each depth from there.
        piece("hill_village_watch_tower", 152, 234, px=4.0, name="tower_760_back",
              scenery_depth=-760.0),
        piece("hill_village_watch_tower", 614, 234, px=4.0, name="tower_230_back",
              scenery_depth=-230.0),
        piece("hill_village_watch_tower", 1077, 234, px=4.0, name="tower_125_forward",
              scenery_depth=125.0),
    ]
    spec = room(
        ID, entities, at=(104448, 0), size=(WIDTH, HEIGHT), biome="math_town", music="math_town_day",
        bg="#769399", title="The survey terrace", generator=GENERATOR,
        extra='\n    backdrop: "perspective_layering_exhibit",',
    )
    with TemporaryDirectory() as directory:
        path = Path(directory) / f"{ID}_area.ron"
        path.write_text(spec)
        if "--apply" in sys.argv:
            return make_rooms(SANDBOX_LDTK, [path])
        print(spec)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
