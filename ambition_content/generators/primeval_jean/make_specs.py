"""Build the house of Jean, Garrett's mother, west of the primeval trailhead.

Four rooms: her garden, which meets the trailhead at its east edge and the town
(`generators/monroeville/`) at its west one, and behind
the front door her kitchen, her parlour and her bedroom. She is a sauropod and
she walks through all of the house, so each arch is 400 high, and a finch-sized
door in the great door is the way in for a small visitor. Her day is
`jean_day` of `npc_lives.ron`: it names the marks and the bed.

The art is `targets/props/jean_house_props.py` of the sprite renderer, which is
drawn in the coordinates of these rooms: change the two together.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from district_kit import WORLDS, add_entities, door, edge, entity, ledge, make_rooms, resident, room, run, solid, start
from district_scenery import piece

WORLD = WORLDS / "dinosaur.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/primeval_jean/make_specs.py"
GARDEN, KITCHEN, TRAILHEAD = "primeval_jeans_garden", "primeval_jeans_house", "primeval_trailhead"
PARLOUR, BEDROOM = "primeval_jeans_parlour", "primeval_jeans_bedroom"
#: The quiet track of the ranger station: no layer of the trail's song. The
#: camera stands back, so that it shows all of her.
ZOOM = 1.65
COMMON = dict(biome="primeval", music="liberated_dinosaur_stomp", generator=GENERATOR, zoom=ZOOM)
INSIDE = dict(COMMON, parallax_theme="fantasy_timber_interior", bg="#342721",
              # The jungle stands behind her windows.
              backdrop="window_jungle")

#: The garden. The trailhead's west side is at world x 20000. The art of the
#: cottage is drawn from its front wall, which is `HOUSE` to the east here.
W, H, GROUND, HOUSE = 2240, 512, 480, 640
SMALL_DOOR = 812 + HOUSE
#: The tops that a visitor can stand on: the cabbages, and the sill of the window.
CABBAGES = ((224, 416, 80), (336, 416, 80), (448, 368, 64))
SILL = (544, 368, 176)
#: The art: the kind, and where its frame starts. `piece` reads the rest from
#: the published sheet, so publish the art before you make the rooms.
GARDEN_ART = (
    ("jean_house_wing", -148, 104), ("jean_house_front", 444, 4), ("jean_house_door", 748, 180),
    ("jean_garden_cabbage_0", 198, 412), ("jean_garden_cabbage_1", 298, 412), ("jean_garden_cabbage_2", 414, 364),
    ("jean_garden_letter_box", 1208, 246),
)

#: Inside: one floor, and an arch from its top (`ARCH`) to the floor.
KW, RW, RH, FLOOR, ARCH = 2112, 1600, 576, 512, 112
#: The kitchen's west side in the world. The rooms stand side by side.
WEST, TOP = 44000, 1392
STEPS = (("stool", 256, 448, 80), ("chest of drawers", 336, 384, 80), ("Garrett's shelf", 400, 320, 240), ("table", 1072, 416, 304))
KITCHEN_ART = (
    ("jean_kitchen_room", 0, 32), ("jean_finch_door", 24, 392), ("jean_kitchen_stool", 256, 442), ("jean_kitchen_drawers", 320, 374),
    ("jean_kitchen_shelf", 384, 248), ("jean_kitchen_pictures", 1058, 60), ("jean_kitchen_range", 1382, 58),
    ("jean_kitchen_table", 1056, 334), ("jean_kitchen_dresser", 1724, 148),
)
#: The machines are steps to the top of the cabinet.
MACHINES = (("regulator", 208, 448, 96), ("engine", 320, 384, 96), ("cabinet", 432, 320, 144), ("sofa", 1024, 416, 400))
PARLOUR_ART = (
    ("jean_parlour_room", 0, 32), ("jean_parlour_robots", 184, 74), ("jean_parlour_fern", 182, 340), ("jean_parlour_regulator", 198, 440),
    ("jean_parlour_engine", 308, 374), ("jean_parlour_cabinet", 422, 314), ("jean_parlour_sofa", 992, 384),
)
BEDROOM_ART = (
    ("jean_bedroom_room", 0, 32), ("jean_bedroom_pegs", 112, 144), ("jean_bedroom_wardrobe", 1354, 60),
    ("jean_bedroom_bedside", 612, 314), ("jean_bedroom_slippers", 408, 482),
)


def garden():
    return room(GARDEN, [
        solid("ground", 0, GROUND, W, H - GROUND), solid("sky", 0, 0, W, 16),
        edge("jeans_garden_west", "to Monroeville", 0, GROUND, "monroeville_street", "street_to_garden", open_from=16),
        *(piece(kind, x + HOUSE, y) for kind, x, y in GARDEN_ART), piece("jean_garden_fence", 150, 326),
        *(ledge(f"cabbage {i}", x + HOUSE, y, w) for i, (x, y, w) in enumerate(CABBAGES)), ledge("window sill", SILL[0] + HOUSE, *SILL[1:]),
        start(GARDEN, W - 120, GROUND),
        scene_art(door("jeans_garden_door", "the small door in the great one", SMALL_DOOR, GROUND, KITCHEN, "jeans_house_door")),
        edge("jeans_garden_east", "to the trailhead", W - 16, GROUND, TRAILHEAD, "primeval_trailhead_west", open_from=16),
    ], at=(20000 - W, 0), size=(W, H), title="JEAN'S HOUSE", bg="#16200F", **COMMON)


def scene_art(line):
    """The room's art draws this door."""
    return line.replace('activation: "Door"', 'activation: "Door", presentation: "SceneArt"')


def arch(zone, name, x, to_room, to_zone):
    """An arch in the side of a room. The house goes on through it."""
    return edge(zone, name, x, FLOOR, to_room, to_zone, h=FLOOR - ARCH).replace('activation: "EdgeExit"', 'activation: "EdgeExit", presentation: "Continuous"')


def mark(name, x):
    return entity("DebugLabel", x, FLOOR - 1, 1, 1, name=name, text="")


def inside(rid, width, art, ledges, at, more, west=None, east=None):
    """A room of the house. A side with no arch is a wall."""
    sides = []
    for name, x, there in (("west", 0, west), ("east", width - 16, east)):
        sides.append(solid(name, x, 32, 16, (ARCH if there else FLOOR) - 32))
        if there:
            sides.append(arch(there[0], there[1], x, *there[2:]))
    return room(rid, [solid("floor", 0, FLOOR, width, RH - FLOOR), solid("ceiling", 0, 0, width, 32), *sides,
                      *(piece(kind, x, y) for kind, x, y in art), *(ledge(*row) for row in ledges), *more],
                at=(at, TOP), size=(width, RH), **INSIDE)


def kitchen():
    return inside(KITCHEN, KW, KITCHEN_ART, STEPS, WEST, [
        start(KITCHEN, 170, FLOOR),
        scene_art(door("jeans_house_door", "out to the garden", 42, FLOOR, GARDEN, "jeans_garden_door")),
        mark("jean_kitchen_spot", 850), mark("jean_table_spot", 1010), mark("jean_range_spot", 1330),
        resident("npc_jean", "primeval_jean", 850, FLOOR, brain="keeps_to_its_tasks", w=238, h=370),
    ], east=("jeans_kitchen_east", "to the parlour", PARLOUR, "jeans_parlour_west"))


def parlour():
    return inside(PARLOUR, RW, PARLOUR_ART, MACHINES, WEST + KW, [start(PARLOUR, 120, FLOOR), mark("jean_window_spot", 800), mark("jean_sofa_spot", 1100)],
                  west=("jeans_parlour_west", "to the kitchen", KITCHEN, "jeans_kitchen_east"),
                  east=("jeans_parlour_east", "to the bedroom", BEDROOM, "jeans_bedroom_west"))


def bedroom():
    return inside(BEDROOM, RW, BEDROOM_ART, (), WEST + KW + RW, [
        start(BEDROOM, 120, FLOOR), # At the bed's own approach: a body must stand within 12 of it.
        mark("jean_bedroom_spot", 1016),
        piece("jean_bedroom_bed", 790, 240, name="jean_bed"),
    ], west=("jeans_bedroom_west", "to the parlour", PARLOUR, "jeans_parlour_east"))


def main():
    if "--apply" not in sys.argv[1:]:
        print(garden(), kitchen(), parlour(), bedroom(), sep="\n")
        return 0
    with TemporaryDirectory(prefix="ambition-jean-") as directory:
        out = Path(directory)
        paths = []
        for name, text in ((GARDEN, garden()), (KITCHEN, kitchen()), (PARLOUR, parlour()), (BEDROOM, bedroom())):
            paths.append(out / f"{name}.ron")
            paths[-1].write_text(text)
        if "\"to Jean's house\"" not in WORLD.read_text():
            # The two exits name each other, so the first check refuses the
            # garden that is alone. The last run is the one that counts.
            make_rooms(WORLD, paths, overwrite_hand_edits=True)
        if code := add_entities(json.dumps({"level_id": TRAILHEAD, "entities": [{"type": "LoadingZone", "px": [0, 16], "size": [16, GROUND - 16], "fields": {
            "id": "primeval_trailhead_west", "name": "to Jean's house", "activation": "EdgeExit", "presentation": "Continuous",
            "target_room": GARDEN, "target_zone": "jeans_garden_east", "bidirectional": True}}]}), WORLD, out / "west.json",
                                  unless="\"to Jean's house\""):
            return code
        if code := make_rooms(WORLD, paths):
            return code
        code, _ = run("intgrid", "paint", "--ldtk", str(WORLD), "--level", TRAILHEAD, "--layer", "Collision", "--value", "0",
                      "--px", "0,16", "--size", f"16,{GROUND - 16}")
        return code or run("validate", str(WORLD))[0]


if __name__ == "__main__":
    raise SystemExit(main())
