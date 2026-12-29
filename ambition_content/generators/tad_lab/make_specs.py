#!/usr/bin/env python3
"""Write the rooms of Dr. Tad Small's laboratory (`README.md` here).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/tad_lab/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/tad_lab/make_specs.py --apply  # and makes the rooms

Run it from the repository root. `--rooms=a,b` makes only those rooms.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
#: The shared generator code and the authoring tool stay in the main repo.
TOOL_SPECS = HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_tad_lab_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))

from district_kit import WALL, WORLDS, breakable_prop, door, edge, entity, ledge, make_rooms, resident, room, run, sign, solid, start  # noqa: E402
from district_scenery import foot, piece  # noqa: E402

WORLD = WORLDS / "pirates_and_ninjas.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/tad_lab/make_specs.py"

CRAG, LAB, HANGAR, PASS = "tad_crag", "tad_laboratory", "tad_hangar", "ninja_bamboo_pass"

#: The pass is at (7232, 9872), 2400 wide, with its floor at 832. The crag goes on
#: from its east side. The buildings are under the village's, out of the way; the
#: laboratory's two exits and the hangar's are level in the world.
LAB_AT = (5120, 11792)
ROOMS_AT = {
    CRAG: ((9632, 9872), (1760, 960)),
    LAB: (LAB_AT, (2560, 832)),
    HANGAR: ((LAB_AT[0] + 2560, LAB_AT[1] - 256), (1792, 1088)),
}

#: The mountain's music, and the music of a place where a plan is made.
OUTDOOR_MUSIC, LAB_MUSIC = "the_last_lantern", "nine_rooftops"

# The floor and the high road of each room.
CRAG_FLOOR = 832
LAB_FLOOR, LAB_HIGH = 768, 448
HANGAR_FLOOR, HANGAR_HIGH = LAB_FLOOR + 256, LAB_HIGH + 256
#: The front's walk lines (`tad_lab_props.py`): the moustache and the strap.
AWNING, STRAP, DOME = (930, 1270, 612), (916, 1284, 500), (1000, 1200, 372)
DOOR_X = 1076
#: Tad Large stands with its feet over this x.
ROBOT_X = 880


def art(kind, x, y, **fields):
    fields.setdefault("name", f"{kind}_{x}_{y}")
    return piece(f"tad_{kind}", x, y, **fields)


def on(kind, x, floor, **fields):
    """The thing `kind`, its left at `x`, on `floor`."""
    return art(kind, x, round(floor - foot(f"tad_{kind}")), **fields)


def bays(kind, x0, y, width, count):
    """A wall. A bay is drawn one unit past its box, so no light shows between two."""
    return [art(kind, x0 + width * n - 1, y - 1, name=f"{kind}_{n}_{y}") for n in range(count)]


def walk(name, x, y, w):
    """A walk with a yellow edge, in lengths of 64."""
    xs = list(range(x, x + w - 63, 64))
    if xs[-1] + 64 < x + w:
        xs.append(x + w - 64)
    return [ledge(name, x, y, w, drawn=False), *[art("walk", at, y, name=f"walk_{name}_{at}") for at in xs]]


def painted(line):
    """The art of the room shows this door, so the zone draws none."""
    return line.replace('activation: "Door"', 'activation: "Door", presentation: "SceneArt"')


def ladder(*boxes):
    cells = "\n".join(f'        (kind: "Ladder", px: [{x}, {y}], size: [{w}, {h}]),' for x, y, w, h in boxes)
    return f"\n    intgrid: (climbable: [\n{cells}\n    ]),"


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x, floor - 28, 36, 28, name=name, reward=reward)


def lift(name, way, w=136, speed=70.0):
    """A plate on a chain that goes along `way` (the middle of its top) and back."""
    points = [(x, y + 8) for x, y in way]
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    x, y = points[0]
    return [
        entity("KinematicPath", min(xs), min(ys), max(16, max(xs) - min(xs)), max(16, max(ys) - min(ys)), name=f"the way of the {name}", id=f"tad_{name}_path",
               points=";".join(f"{px},{py}" for px, py in points), speed=speed, mode="PingPong"),
        entity("MovingPlatform", x - w // 2, y - 8, w, 16, id=f"tad_{name}", name=f"the {name}", path_id=f"tad_{name}_path", one_way=True, visual="business_supply_lift"),
    ]


def crag():
    """The end of the pass. The road goes to the door; a climber goes up the face."""
    rid = CRAG
    _, (w, h) = ROOMS_AT[rid]
    g = CRAG_FLOOR
    a0, a1, awning = AWNING
    s0, s1, strap = STRAP
    d0, d1, dome = DOME
    e = [
        art("front", 728, 196), art("front_door", 1056, 708), art("front_rocks", 632, 372),
        art("horn_spark", 776, 196), on("sign_no", 214, g), on("sign_other", 430, g), art("chute", 1590, g - 112),
        solid("ground", 0, g, w, h - g),
        solid("west_wall", 0, 0, WALL, g - 112),
        solid("east_wall", w - WALL, 0, WALL, g),
        edge("crag_west", "back to the bamboo pass", 0, g, PASS, "pass_east"),
        start(rid, 120, g),
        resident("npc_ninja_shadow_oni_leader", "tad_briefing", 534, g, w=36, h=76, facing="Left",
                 present_when="not world.flag_set tad_inside and not world.flag_set zorlack_clan_story_done"),
        resident("npc_ninja_shadow_duelist_blue_scarf", "tad_scout", 780, 764, w=32, h=64, facing="Left",
                 present_when="not world.flag_set tad_inside and not world.flag_set zorlack_clan_story_done"),
        painted(door("crag_front_door", "into the laboratory", DOOR_X, g, LAB, "lab_door")),
        # Up a rock and two steps to the moustache, by the nose to the strap, and by
        # a rim to the top of the head. No step is more than 70 high.
        ledge("rock", 716, 764, 88, drawn=False), *walk("step_low", 800, 700, 64), *walk("step_high", 852, 640, 64), *walk("nose", 1068, 556, 64),
        ledge("moustache", a0, awning, a1 - a0, drawn=False),
        ledge("goggle_strap", s0, strap, s1 - s0, drawn=False),
        ledge("goggle_west", 956, 434, 88, drawn=False), ledge("goggle_east", 1156, 434, 88, drawn=False),
        ledge("dome", d0, dome, d1 - d0, drawn=False),
        door("crag_vent", "down the air shaft", 1076, dome, LAB, "lab_vent"),
        sign("vent_sign", 1100, dome - 108, "AIR INTAKE", 146),
        chest("a hat, returned unopened", "currency:70", 1150, dome),
        painted(door("crag_chute", "up the scrap chute", 1610, g, HANGAR, "hangar_chute")),
        sign("crag_sign_chute", 1634, g - 142, "SCRAP ONLY", 140),
        sign("crag_sign_slot", 992, g - 82, "DOOMS AND PARCELS", 170),
    ]
    return rid, room(rid, e, at=ROOMS_AT[rid][0], size=(w, h), biome="ninja_village", music=OUTDOOR_MUSIC, bg="#6F8FA8", title="THE CRAG OF DR. TAD SMALL",
                     generator=GENERATOR, zoom=2.1, view_lift=180)


def laboratory():
    """Everything he uses has a step in front of it, and everything he makes is too
    large. The low road is the floor. The high road starts on the bench, goes
    over the coils, and comes out on the gantry of the hangar."""
    rid = LAB
    _, (w, h) = ROOMS_AT[rid]
    g, high = LAB_FLOOR, LAB_HIGH
    e = [
        *bays("lab_wall", 0, 32, 256, 10), *bays("lab_wall", 0, 400, 256, 10),
        *[art("lab_wall_goggles", x - 1, 399, name=f"goggles_{x}") for x in (2048,)], *[art("lab_wall_goggles", x - 1, 31, name=f"goggles_high_{x}") for x in (256, 1024, 2048)],
        on("boot_rack", 150, g), art("height_chart", 392, g - 236),
        art("blueprint", 500, 408), on("bench", 520, g), on("spare_horns", 806, g),
        on("coil", 1110, g), on("coil", 1480, g), on("heart_tank", 1282, g),
        on("spare_fist", 1720, g), on("console", 2060, g), on("drums", 1850, high),
        art("hoses", 1640, 32), art("hoses", 600, 32),
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall_high", w - WALL, 32, WALL, high - 96 - 32), solid("east_wall_mid", w - WALL, high + 16, WALL, g - 96 - high - 16),
        door("lab_door", "out to the crag", 56, g, CRAG, "crag_front_door"),
        edge("lab_low", "to the hangar", w - WALL, g, HANGAR, "hangar_low"),
        edge("lab_high", "to the gantry", w - WALL, high, HANGAR, "hangar_high"),
        start(rid, 132, g),
        entity("EncounterTrigger", w - 64, 32, 32, 32, id="tad.watch", name="the night watch", camera_zoom=1.15),
        # A body on the upper walk clears the watch by more than 240 px.
        resident("npc_robot_guardian", "tad_watch", 1300, g, w=34, h=68, facing="Left",
                 present_when="world.flag_set tad_joined and not world.flag_set tad_grid_off and not world.flag_set tad_alarm"),
        resident("npc_ninja_shadow_duelist_blue_scarf", "tad_scout", 461, g, w=32, h=64, facing="Left",
                 present_when="world.flag_set tad_joined and not world.flag_set tad_fight_started"),
        resident("npc_ninja_shadow_oni_leader", "tad_upper_relay", 1990, high, w=36, h=76, facing="Left",
                 present_when="world.flag_set tad_joined and not world.flag_set tad_entered_hangar"),
        resident("npc_pirate_admiral", "tad_lower_relay", 2060, g, w=38, h=88, facing="Left",
                 present_when="world.flag_set tad_joined and world.flag_set tad_grid_off and not world.flag_set tad_watch_busy and not world.flag_set tad_entered_hangar"),
        door("lab_vent", "up the air shaft", 1112, 320, CRAG, "crag_vent"),
        entity("Switch", 1616, high - 36, 32, 36, id="tad_watch_cutout", name="the watch cutout",
               prompt="Cut the alarm circuit", action="Activate", requires="world.flag_set tad_joined and not world.flag_set tad_grid_off and not world.flag_set tad_watch_busy",
               on_activate="world.set_flag tad_grid_off true"),
        sign("watch_label", 1632, high - 92, "NIGHT WATCH", 160),
        # Up to the high road: the bench, the rack of horns, a shelf.
        ledge("bench_top", 526, g - 70, 246, drawn=False), ledge("rack_top", 812, g - 140, 196, drawn=False), *walk("shelf_low", 880, 564, 128), *walk("shelf_high", 1020, 506, 64),
        *walk("high_west", 832, high, 640), *walk("coil_bridge", 1536, high, 192), *walk("high_east", 1792, high, w - 1792),
        *walk("loft", 1088, 320, 256), *walk("loft_step", 960, 384, 96),
        chest("one of forty lamps that nobody needs", "currency:60", 2300, high),
        sign("lab_sign_boots", 252, g - 128, "WORK / FORMAL / VISITORS / HISTORY", 320),
        sign("lab_sign_tank", 1372, g - 268, "FIRST HEART. STILL ANGRY.", 240),
        sign("lab_sign_fist", 1806, g - 206, "FIST (SPARE)", 150),
        sign("lab_sign_console", 2168, g - 156, "FORTY LAMPS. ONE BUTTON.", 250),
    ]
    return rid, room(rid, e, at=ROOMS_AT[rid][0], size=(w, h), biome="military_tower", music=LAB_MUSIC, bg="#2B323C", title="THE LABORATORY",
                     generator=GENERATOR, backdrop="ninja_village", zoom=1.7, view_lift=110)


def hangar():
    """Tad Large stands in its cradle. The gantry goes round it at the height of its
    head: Tad talks to it there. The floor is clear."""
    rid = HANGAR
    _, (w, h) = ROOMS_AT[rid]
    g, high = HANGAR_FLOOR, HANGAR_HIGH
    x = ROBOT_X
    e = [
        *bays("hangar_wall_high", 0, 32, 256, 7), *bays("hangar_wall", 0, 528, 256, 7),
        art("hatch", x - 211, 32), art("hangar_sign", x - 181, 250), on("cradle", x - 230, g),
        art("crane", 1430, 32), art("hoses", x - 350, 32), art("hoses", x + 250, 32), art("chute", 1666, g - 112),
        on("drums", 1290, g), on("spare_fist", 230, g), on("console", 1390, high), on("beacon", 300, high), on("beacon", 1690, high),
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 32),
        solid("west_wall_high", 0, 32, WALL, high - 96 - 32), solid("west_wall_mid", 0, high + 16, WALL, g - 96 - high - 16),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        edge("hangar_low", "to the laboratory", 0, g, LAB, "lab_low"),
        edge("hangar_high", "to the laboratory", 0, high, LAB, "lab_high"),
        start(rid, 96, g),
        *walk("gantry_west", WALL, high, 560), *walk("gantry_east", 1152, high, w - 1152 - WALL),
        # The step of the cradle, which the robot stands on.
        ledge("cradle_step", x - 226, g - 26, 452, drawn=False),
        # Over its head, behind its sign: the crane's beam.
        *walk("beam_west_low", 448, 640, 96), *walk("beam_west", 576, 576, 64), *walk("beam", 672, 512, 416), *walk("beam_east", 1120, 576, 64), *walk("beam_east_low", 1200, 640, 96),
        # Scout can reach the remote while the lift is at the top.
        *walk("console_step_1", 1104, g - 64, 96), *walk("console_step_2", 1200, g - 128, 96),
        *walk("console_step_3", 1296, g - 192, 96), *walk("console_step_4", 1392, g - 256, 96),
        *lift("east_plate", ((1580, g - 8), (1580, high + 8))),
        entity("NpcSpawn", x - 60, g - 26 - 368, 120, 368, character_id="npc_tad_large",
               dialogue_id="tad_large_asleep", prompt="Look", brain_override="stand_still", pose="dormant",
               present_when="not world.flag_set tad_fight_started"),
        entity("BossSpawn", x - 60, g - 26 - 368, 120, 368, name="Tad Large",
               brain="PhaseScript:tad_large", encounter_id="tad.large",
               present_when="world.flag_set tad_fight_started"),
        # The remote docks on the near side of the console, in reach of a ground attack.
        breakable_prop("tad_remote", "robot_remote", 1400, high - 18, 68, 22, max_hp=3.0,
                       respawn="OnRoomReload", present_when="world.flag_set tad_remote_docked and not world.flag_set tad_fight_over"),
        resident("npc_ninja_shadow_oni_leader", "tad_cover", 408, high, w=36, h=76,
                 present_when="world.flag_set tad_entered_hangar"),
        resident("npc_pirate_admiral", "tad_escape", 264, high, w=38, h=88,
                 present_when="world.flag_set tad_entered_hangar"),
        resident("npc_pirate_tad_small", "tad_hangar", 1340, high, w=26, h=48, facing="Left"),
        painted(door("hangar_chute", "down the scrap chute", 1686, g, CRAG, "crag_chute")),
        sign("hangar_sign_chute", 1710, g - 142, "SCRAP", 90),
        sign("hangar_sign_step", x, 356, "DO NOT WAKE HIM. I WILL WAKE HIM.", 330),
        chest("the crane driver's lunch money", "currency:50", 862, 512),
    ]
    return rid, room(rid, e, at=ROOMS_AT[rid][0], size=(w, h), biome="military_tower", music=LAB_MUSIC, bg="#4A525C", title="THE HANGAR",
                     generator=GENERATOR, zoom=2.1, view_lift=180, extra=ladder((528, high - 16, 32, g - high + 16)))


ROOMS = (hangar, laboratory, crag)


def main(argv):
    requested = {rid for arg in argv if arg.startswith("--rooms=") for rid in arg.split("=", 1)[1].split(",")}
    paths = []
    for make in ROOMS:
        rid, text = make()
        if requested and rid not in requested:
            continue
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        print(path)
        paths.append(path)
    if "--apply" not in argv:
        return 0
    for kind, field in [("NpcSpawn", "facing"), ("NpcSpawn", "pose"), ("Switch", "requires")]:
        code, out = run("def", "update-entity", kind, str(WORLD), "--add-field", f"{field}:String:", "--in-place")
        if code and "already" not in out and "duplicate" not in out.lower():
            return code
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv):
        return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
