#!/usr/bin/env python3
"""Lay the course of Wolfenstein's fight: the arena, the chase and the final
hall, in both rooms that have it (the castle's, and its copy in the Hall of
Bosses).

    uv run --project tools/ambition_ldtk_tools python \\
        game/ambition_map_assets/ambition_content/generators/castle_godwin/throne_course.py

The rooms belong to LDtk (`make_specs.py` skips them). This writes only the
collision, the platforms, the props, the cameras, the head's route and the
hall's scenery cards, so an
edit of anything else in LDtk stays. Run it again after a change here.

Measures (px): a jump from a run rises 88 and carries 150. No jump that the
chase needs is over `GAP` or goes up more than `RISE`. A pit has a live rail in
it: a fall costs a hit and the time to jump out, and not the chase.
"""

from __future__ import annotations

import sys
from pathlib import Path

GAP, RISE = 112, 80
ROOMS = ("castle_godwin_throne", "hall_wolfenstein_arena")
W, H = 10480, 2688
PIT = 80
RAIL = "surface_rail_active"
RAIL_W, RAIL_H = 160, 26

#: The arena, one picture wide, and the gate at its east end.
ARENA = (6032, 48, 7248, 832)
GATE_X = 7248
#: Of the default view, 568 x 320: 1221 x 688, the arena from wall to wall.
ARENA_ZOOM = 2.15
#: How far ahead of a runner the picture's middle is asked to be. It lags some
#: 30 px at a run, so 740 px show ahead and 480 behind.
RUN_LEAD = 160.0

#: Air, as (x0, y0, x1, y1). Everything else is stone.
AIR = [
    ARENA,
    (GATE_X, 48, GATE_X + 32, 784),
    # The gallery east, and the shaft at its end.
    (GATE_X + 32, 48, 9840, 832),
    (9840, 48, 10464, 1664),
    # The passage west: down and down, (x0, x1) by its floor.
    *((x0, floor - 640, x1, floor) for x0, x1, floor in (
        (9088, 9840, 1664), (7952, 9088, 1760), (5984, 7952, 1856), (5104, 5984, 1952),
        (4400, 5104, 2048), (2608, 4400, 2144), (2368, 2608, 2240), (2128, 2368, 2336),
        (1888, 2128, 2432), (1600, 1888, 2528))),
    # The final hall, and the old drain in its west wall.
    (208, 1840, 1600, 2624),
    (16, 2464, 208, 2624),
]

#: Pits with a live rail in them: (x0, x1, the floor they are in).
PITS = [
    (7808, 7904, 832),
    (8208, 8512, 832),
    (9328, 9600, 832),
    (9216, 9312, 1664),
    (8416, 8720, 1760),
    (6240, 7664, 1856),
    (5312, 5696, 1952),
    (3888, 3984, 2144),
    (3216, 3536, 2144),
]

#: Stone on the floor to jump over or on: (x0, x1, floor, height).
STONES = [
    (8640, 8720, 832, 48),
    (9008, 9088, 832, 144),
    (9520, 9600, 1664, 48),
    (8128, 8208, 1760, 64),
    (4640, 4736, 2048, 144),
    (2800, 2880, 2144, 64),
]

#: Platforms in the air: (x0, x1, top). You go up through them.
FLOATING = [
    # The arena: two low, one high between the coils.
    (6208, 6400, 752), (6880, 7072, 752), (6528, 6752, 672),
    # The gallery: a stone over the wide pit, the step up to the wall, and
    # two over the last pit.
    (8312, 8408, 832), (8864, 8960, 768), (9424, 9504, 800),
    # The passage: the beat with one stone; then the broken bridge, up and
    # down again; the step to the wall; one more over the last pit.
    (8528, 8624, 1760),
    (7456, 7568, 1856), (7248, 7360, 1808), (7040, 7152, 1760), (6576, 6688, 1856), (6352, 6480, 1856),
    (4848, 4944, 1984),
    (3328, 3424, 2112),
    # The final hall, as the arena.
    (432, 624, 2544), (1168, 1360, 2544), (784, 1008, 2464),
]

#: Boards the head smashes, and which fall under a runner who stops:
#: (name, x0, x1, top, trigger).
BOARDS = [
    # In the shaft: off the first to the right, and off the second to the
    # left, the way the passage goes.
    ("shaft_boards_mid", 9936, 10304, 1088, "OnHit"),
    ("shaft_boards_east", 10096, 10464, 1376, "OnHit"),
    ("bridge_boards", 6784, 6944, 1808, "Either"),
    ("storm_boards_0", 5312, 5440, 1952, "Either"),
    ("storm_boards_1", 5440, 5568, 1952, "Either"),
    ("storm_boards_2", 5568, 5696, 1952, "Either"),
]
#: What was in the course and is not now: old boards, and the lever, its cage
#: and the cracked wall of the old drain, whose door has bars instead.
GONE = ["trench_boards_0", "trench_boards_1", "trench_boards_2", "the lever of the old drain", "the cage of the lever",
        "the cracked wall of the old drain", "drain_breach"]

#: The head's middle goes along this: it floats a head's half over the floor.
ROUTE = [(6900, 420), (7440, 532), (10160, 532), (10160, 1364), (9088, 1364), (7952, 1460),
         (5984, 1556), (5760, 1652), (5104, 1652), (4400, 1748), (2608, 1844), (1600, 2324), (1100, 2324)]

#: What stands on the floor: name -> (middle x, floor). Clear of the pits and
#: of the places a runner lands.
STANDING = {
    "coil_throne_west": (6490, 832), "coil_throne_east": (6790, 832),
    "east_vat": (7600, 832), "east_coil": (8080, 832), "east_table": (9230, 832),
    "run_coil_0": (9720, 1664), "run_vat": (8980, 1760), "run_coil_1": (7800, 1856),
    "run_coil_2": (6100, 1856), "run_table": (5010, 2048), "run_coil_3": (4300, 2144),
    "run_coil_4": (3060, 2144), "run_searchlight": (3740, 2144),
    "final_coil_west": (330, 2624), "final_coil_east": (1500, 2624),
}
#: Posters: name -> (left, top), each on the face of a stone.
POSTERS = {
    "east_poster": (9025, 712), "run_poster_1": (4665, 1928),
}
#: Posters that hung on barricades that are gone.
NO_POSTERS = ["run_poster_0", "run_poster_2", "run_poster_3"]

#: The hall behind the course, far to near (the sprite renderer's
#: `castle_throne_backdrop`): (id, kind, tile width, depth, tiles across,
#: tiles up, left, top). A tile is 600 high. The phases put a banner behind
#: the slab in the arena, and the gallery's floor just under the walk of the
#: arena, the gallery and the final hall.
HALL = [
    ("hall_wall", "castle_throne_wall", 1200, -760.0, 10, 6, -960, -310),
    ("hall_arcade", "castle_throne_arcade", 1600, -380.0, 8, 5, -1560, -264),
    ("hall_chains", "castle_throne_chains", 1340, -170.0, 9, 5, -600, -264),
]


def grid() -> dict[int, list[tuple[int, int, int, int]]]:
    """The rects of each Collision value: stone, then what is over it."""
    return {
        0: AIR + [(x0, floor, x1, floor + PIT) for x0, x1, floor in PITS],
        1: [(x0, floor - high, x1, floor) for x0, x1, floor, high in STONES],
        2: [(x0, top, x1, top + 16) for x0, x1, top in FLOATING],
    }


def check() -> None:
    """The course can be run: every rect is on the grid, and no edge is
    farther from the next footing than a jump."""
    for rects in grid().values():
        for rect in rects:
            assert all(v % 16 == 0 for v in (rect[1], rect[3])) and rect[0] < rect[2], rect
    for x0, x1, floor in PITS:
        footing = sorted([(x0 - 1, x0, floor), (x1, x1 + 1, floor)]
                         + [f for f in FLOATING if x0 <= f[0] and f[1] <= x1 and abs(f[2] - floor) < 200]
                         + [(b[1], b[2], b[3]) for b in BOARDS if x0 <= b[1] and b[2] <= x1 and abs(b[3] - floor) < 200])
        for a, b in zip(footing, footing[1:]):
            assert b[0] - a[1] <= GAP and abs(b[2] - a[2]) <= RISE, f"no jump from {a} to {b}"


def edits(room: str, live: dict) -> list[dict]:
    """The edits that lay the course in ``room`` (`room_overrides.apply_level`),
    whose entities are ``live`` by name."""
    def cells(layer: str, value: int, x0: int, y0: int, x1: int, y1: int) -> dict:
        return {"op": "cells", "layer": layer, "value": value, "rect": [x0, y0, x1 - x0, y1 - y0]}

    out = [cells("Collision", 1, 0, 0, W, H), cells("Structure", 0, 0, 0, W, H)]
    for value, rects in grid().items():
        out += [cells("Collision", value, *rect) for rect in rects]

    def add(kind: str, px, size, **fields) -> None:
        out.append({"op": "add", "iid": None, "entity": {"type": kind, "px": list(px), "size": list(size), "fields": fields}})

    mine = {name for name in live if name.startswith("live_rail_")} | {b[0] for b in BOARDS} | set(GONE) | set(NO_POSTERS)
    for name in sorted(mine & set(live)):
        e = live[name]
        out.append({"op": "remove", "iid": e["iid"], "kind": e["__identifier"], "at": list(e["px"])})
    for name, x0, x1, top, trigger in BOARDS:
        add("BreakablePlatform", (x0, top), (x1 - x0, 16), name=name, id=f"{room}_{name}", collision="Solid", trigger=trigger,
            max_hp=1.0, respawn="OnRoomReload", look="unstable_ledge_timber", break_banner=False)
    for n, (x0, x1, floor) in enumerate(PITS):
        # Lengths of about the art's own, end to end.
        lengths = max(1, round((x1 - x0) / RAIL_W))
        cuts = [x0 + round((x1 - x0) * k / lengths) for k in range(lengths + 1)]
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            add("DamageVolume", (a, floor + PIT - RAIL_H), (b - a, RAIL_H), name=f"live_rail_{n}_{k}", damage=1.0, look=RAIL)
    # A zone has its full weight half a blend in from its nearest edge, the
    # bottom one too; the default camera has what is left. So the arena's zone
    # goes that far past the arena on each side, and holds the camera at its
    # middle: the arena is one picture, with its floor low in it. The zone of
    # the final hall ends at the room's floor, so its blend is short. On the
    # run the picture shows more of the way ahead, and enough of the way behind
    # for the face that hunts you (`FAR` in `inugami/chase.rs`).
    for zone, blend, more in (("", 512.0, {"zoom": ARENA_ZOOM, "cinematic_lock": True, "clamp_mode": "room_bounds"}),
                              ("_east", 512.0, {"zoom": ARENA_ZOOM, "target_offset_x": RUN_LEAD}),
                              ("_drop", 512.0, {"zoom": ARENA_ZOOM, "target_offset_y": 0.0}),
                              ("_run", 512.0, {"zoom": ARENA_ZOOM, "target_offset_x": -RUN_LEAD}),
                              ("_final", 160.0, {"zoom": ARENA_ZOOM})):
        e = live[f"{room}{zone}_camera"]
        out.append({"op": "set", "iid": e["iid"], "kind": "CameraZone", "at": list(e["px"]),
                    "fields": {"selection": "blend_edge", "blend_width": blend} | more})
    hunt = live["the hunt of the Inugami"]
    out.append({"op": "set", "iid": hunt["iid"], "kind": hunt["__identifier"], "at": list(hunt["px"]),
                "fields": {"points": ";".join(f"{x},{y}" for x, y in ROUTE)}})
    return out


def places(room: str, live: dict) -> dict[str, tuple]:
    """Where what stays stands: name -> (its top left, its size)."""
    out = {name: ((round(middle - live[name]["width"] / 2), floor - live[name]["height"]), None)
           for name, (middle, floor) in STANDING.items()}
    out |= {name: (at, None) for name, at in POSTERS.items()}
    return out | {
        "the east gate of the throne room": ((GATE_X, 48), (32, 736)),
        f"{room}_camera": ((5760, 0), (1760, 1104)),
        # Half a blend past the gate: the arena's picture holds still until
        # you run out of it.
        f"{room}_east_camera": ((7520, 0), (2320, 1024)),
        f"{room}_run_camera": ((1424, 1024), (8416, 1664)),
        "the hunt of the Inugami": (ROUTE[0], None),
    }


def entities(level: dict) -> dict:
    out = {}
    for layer in level["layerInstances"]:
        for e in layer["entityInstances"]:
            name = next((f["__value"] for f in e["fieldInstances"] if f["__identifier"] == "name"), None)
            if name:
                out[name] = e
    return out


def lay_hall(path: Path, room: str) -> None:
    """Write the hall's cards in the card file beside the world `path`."""
    from ambition_ldtk_tools.ldtk import scenery_file

    rooms = scenery_file.read(path)
    kept = [card for card in rooms.get(room, []) if card["fields"].get("id") not in {row[0] for row in HALL}]
    rooms[room] = kept + [
        {"iid": f"SceneryCard-{room}-{name}", "px": [left, top], "size": [wide * across, 600 * up],
         "fields": {"id": name, "kind": kind, "depth": depth, "repeat_x": across, "repeat_y": up}}
        for name, kind, wide, depth, across, up, left, top in HALL]
    scenery_file.write(path, rooms)


def main() -> int:
    from ambition_ldtk_tools import room_overrides
    from ambition_ldtk_tools.edit.entity_edit import move_entity
    from ambition_ldtk_tools.ldtk.io import load_project, write_levels

    check()
    worlds = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "worlds"
    for room in ROOMS:
        for path in sorted(worlds.glob("*.ldtk")):
            if f'"{room}"' in path.read_text():
                project = load_project(path)
                level = next((l for l in project["levels"] if l["identifier"] == room), None)
                if level:
                    break
        else:
            raise SystemExit(f"no world has the room {room}")
        live = entities(level)
        for name, (px, size) in places(room, live).items():
            e = live[name]
            move_entity(project, level, {"target": {"iid": e["iid"]}, "px": list(px)})
            if size:
                e["width"], e["height"] = size
        changed, orphans = room_overrides.apply_level(project, level, edits(room, live))
        if orphans:
            raise SystemExit(f"{room}: nothing to change for {orphans}")
        write_levels(path, project, [room])
        lay_hall(path, room)
        print(f"{room} ({path.name}): {len(changed)} edits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
