#!/usr/bin/env python3
"""Build the practice rooms for the fight on the moving train.

The train runs through a long room. Three outlaws hold its cars. The gaps between the cars are open: a body that falls lands by
the road, in the second room, and the train goes on without it. The scenes are
`train_fight_*` in `cutscenes/sandbox.ron`.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/train_fight_practice/make_specs.py
"""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from ambition_ldtk_tools import generated_record, ron_parse
from ambition_ldtk_tools.area_authoring import compile_area_create_plan
from ambition_ldtk_tools.edit.postprocess import finish_prepared_edit
from ambition_ldtk_tools.ldtk.transaction import LdtkTransaction
from district_kit import WORLDS, entity, pad, prop, room, selected_rooms, sign, solid, start

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/train_fight_practice/make_specs.py"
TRAIN, ROADSIDE = "train_fight_practice", "train_fight_roadside"
WIDTH, HEIGHT = 9728, 816
ROOF, DECK = 480, 608
#: A body in the air does not keep the speed of its car, and Scout has 270 px/s
#: there: the train is slow enough for a jump toward its front.
SPEED = 140.0
RUN = 6720
#: Each surface: its name, its x, its top, its width and its art. The gaps
#: between the cars are 72 px, a short jump.
CARS = (
    ("box_1", 400, ROOF, 480, "frontier_line_box"),
    ("coach", 952, DECK, 560, "frontier_line_coach_1"),
    ("coach_gangway", 1512, DECK, 48, "none"),
    ("coach_brake", 1524, 544, 24, "none"),
    ("coach_roof", 958, ROOF, 548, "none"),
    ("flat", 1632, DECK, 528, "frontier_line_flat"),
    ("flat_trunk", 1648, 544, 96, "none"),
    ("flat_step", 1888, 544, 96, "none"),
    ("flat_crates", 1984, ROOF, 176, "none"),
    ("box_2", 2232, ROOF, 480, "frontier_line_box"),
)


def car(name, x, top, w, visual):
    return entity("MovingPlatform", x, top, w, 16, id=f"{TRAIN}_{name}", name=f"train {name}", sweep_dx=float(RUN),
                  speed=SPEED, visual=visual, one_way=True)


def outlaw(n, character, x, feet, w, h):
    return entity("EnemySpawn", x - w // 2, feet - h, w, h, name=f"{TRAIN}_{character}_{n}", brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def strip(zone, name, x0, x1, y, to_room, to_zone, height=16):
    return entity("LoadingZone", x0, y, x1 - x0, height, id=zone, name=name, activation="EdgeExit", target_room=to_room,
                  target_zone=to_zone, bidirectional=True)


def the_train():
    return room(TRAIN, [
        solid("ceiling", 0, 0, WIDTH, 16),
        solid("west wall", 0, 16, 16, HEIGHT - 96),
        solid("east wall", WIDTH - 16, 16, 16, HEIGHT - 96),
        # The signals of the line go by behind the cars: a player sees the speed.
        *(prop(f"wayside_{x}", "frontier_line_signal_clear", x, 300, 92, 240) for x in range(700, WIDTH - 200, 560)),
        *(car(*surface) for surface in CARS),
        entity("Cabin", 952, DECK - 112, 560, 112, id=f"{TRAIN}_coach_inside", doors="Right",
               rides=f"{TRAIN}_coach", floor=f"{TRAIN}_coach", roof=f"{TRAIN}_coach_roof"),
        outlaw(1, "one_armed_bandit", 1420, ROOF, 48, 70),
        outlaw(2, "one_armed_bandit", 1840, DECK, 48, 70),
        outlaw(3, "multi_armed_bandit", 2560, ROOF, 74, 96),
        start(TRAIN, 520, ROOF),
        pad("train_fight_board", "aboard the train", 500, ROOF),
        strip("train_fight_fall", "off the train", 16, WIDTH - 16, HEIGHT - 64, ROADSIDE, "train_fight_landing", 64),
    ], at=(97536, 2048), size=(WIDTH, HEIGHT), title=None, biome="frontier_siding", music="tech_bros_disruption",
        bg="#6b5a48", generator=GENERATOR, extra="\n    practice: true,")


def the_roadside():
    w, h, road = 1280, 512, 432
    return room(ROADSIDE, [
        solid("road", 0, road, w, h - road),
        solid("west wall", 0, 0, 16, road),
        solid("east wall", w - 16, 0, 16, road - 96),
        strip("train_fight_landing", "from the train", 16, w - 16, 0, TRAIN, "train_fight_fall"),
        entity("LoadingZone", w - 16, road - 96, 16, 96, id="train_fight_again", name="to the train again",
               activation="EdgeExit", target_room=TRAIN, target_zone="train_fight_board", bidirectional=False),
        start(ROADSIDE, 640, road),
        sign("roadside_sign", 640, road - 200, "THE ROADSIDE. THE NEXT TRAIN IS EAST.", 520),
    ], at=(97536, 3072), size=(w, h), title="Practice / Roadside", biome="frontier_siding",
        music="tech_bros_disruption", bg="#6b5a48", generator=GENERATOR, extra="\n    practice: true,")


def main():
    requested = selected_rooms()
    made = {}
    tx = LdtkTransaction(WORLD, in_place=True)
    existing = {level["identifier"]: level for level in tx.project["levels"]}
    owned = set(generated_record.load(WORLD)["ldtk_owned"])
    for rid, text in ((TRAIN, the_train()), (ROADSIDE, the_roadside())):
        if rid in owned or requested is not None and rid not in requested:
            continue
        if rid in existing and "--overwrite-hand-edits" not in sys.argv[1:]:
            if reason := generated_record.check(WORLD, existing[rid]):
                raise SystemExit(reason)
        plan, _, _ = compile_area_create_plan(tx.project, ron_parse.load(text), replace_existing=True)
        tx.note_changed(plan.apply(tx.project))
        made[rid] = GENERATOR
    if not made:
        return 0
    if result := finish_prepared_edit(tx, validate=True, schema=None):
        return result
    generated_record.record(WORLD, list(made), made)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
