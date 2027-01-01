"""The night mail: a train that outlaws hold, on its way to the capital.

The train runs through one long room. The gaps between its cars are open, and a
body that falls lands by the line: the way down goes to the platform of Copper
Flats, and the train goes on without it. Nell Valera at the terminus sends Scout
here, alone or with Galwah; the scenes are `west_mail_*` in `cutscenes/west.ron`.

The cars, the outlaws and the distances are those of the practice room
(`generators/train_fight_practice/make_specs.py`).
"""

import rail_belt
import rail_line

from district_kit import entity, prop, solid, start

RID = "frontier_night_mail"
#: Under the belt: a room over the ground would take a part of the sky.
AT = (0, 6144)
WIDTH, HEIGHT = 11008, 1424
#: The train starts and stops this far in, so that no view goes past a wall.
IN = 800
ROOF, DECK = 480, 608
RAIL = rail_line.RAIL
#: A body in the air does not keep the speed of its car: slow enough for a jump
#: toward the engine.
SPEED, RUN = 140.0, 6720
#: Each surface: its name, its x, its top, its width and its art.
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
OUTLAWS = (("one_armed_bandit", 1420, ROOF, 48, 70), ("one_armed_bandit", 1840, DECK, 48, 70), ("multi_armed_bandit", 2560, ROOF, 74, 96))


def entities():
    car = lambda name, x, top, w, look: entity(
        "MovingPlatform", IN + x, top, w, 16, id=f"{RID}_{name}", name=f"night mail {name}", sweep_dx=float(RUN), speed=SPEED,
        visual=look, one_way=True)
    outlaw = lambda n, who, x, feet, w, h: entity(
        "EnemySpawn", IN + x - w // 2, feet - h, w, h, name=f"{RID}_{who}_{n}", brain="combatant", character_id=who, respawn="OnRoomReenter")
    return [
        solid("ceiling", 0, 0, WIDTH, 16),
        solid("west_wall", 0, 16, 16, HEIGHT - 16),
        solid("east_wall", WIDTH - 16, 16, 16, HEIGHT - 16),
        *rail_belt.viaduct(WIDTH),
        # The signals go by behind the cars: a player sees the speed.
        *(prop(f"wayside_{x}", "frontier_line_signal_clear", x, RAIL - 240, 92, 240) for x in range(700, WIDTH - 200, 1120)),
        *(car(*surface) for surface in CARS),
        entity("Cabin", IN + 952, DECK - 112, 560, 112, id=f"{RID}_coach_inside", doors="Right",
               rides=f"{RID}_coach", floor=f"{RID}_coach", roof=f"{RID}_coach_roof"),
        *(outlaw(n, *one) for n, one in enumerate(OUTLAWS, 1)),
        start(RID, IN + 520, ROOF),
        entity("DebugLabel", IN + 450, ROOF - 24, 1, 1, name="mail_galwah", text=""),
        # Off the train.
        entity("LoadingZone", 16, HEIGHT - 64, WIDTH - 32, 64, id="night_mail_fall", name="off the train", activation="EdgeExit",
               presentation="SceneArt", target_room=rail_belt.STAGE, target_zone="frontier_copper_platform_stairs", bidirectional=False),
    ]
