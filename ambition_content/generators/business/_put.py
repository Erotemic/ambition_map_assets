"""Words that the districts of Capital share: a piece of art in its room, a
thing on a floor, a wall of bays, a lift, an enemy, and the way out."""
from __future__ import annotations

from district_kit import CORBEL_H, CORBEL_UP, CORBEL_W, door, entity, ledge, prop, resident
from district_scenery import body_box, foot, piece, pixels_per_unit

#: A thing that stands in front of everyone, the player also: a rope, a ring.
#: A counter or a desk hides its clerk and not the player: its row in
#: `prop_sheets/business.ron` has `over: Actors`, and it needs no `FRONT`.
FRONT = {"draw": "Enclosure"}


def art(kind, x, y, **fields):
    fields.setdefault("name", f"{kind}_{x}_{y}")
    return piece(f"business_{kind}", x, y, **fields)


def on(kind, x, floor, **fields):
    """The thing `kind`, its left at `x`, on `floor`."""
    return art(kind, x, round(floor - foot(f"business_{kind}")), **fields)


def bays(kind, x0, y, width, count):
    """`count` bays of a wall, one after another. A bay is drawn a little past
    its box, so no light shows between two: the box is at `x0`, `y`."""
    bx, by, bw, _ = body_box(f"business_{kind}")
    px = pixels_per_unit(f"business_{kind}")
    over = (bx / px, by / px) if bw == width * px else (0, 0)
    return [art(kind, x0 + width * n - over[0], y - over[1], name=f"{kind}_{x0 + width * n}_{y}") for n in range(count)]


def lift(name, look, way, w, speed=64.0, start=0):
    """A platform that goes along `way` and back. Its points are the middle of
    its top."""
    path = f"business_{name}_path"
    points = [(x, y + 8) for x, y in way]
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    x, y = points[start]
    return [
        entity("KinematicPath", min(xs), min(ys), max(16, max(xs) - min(xs)), max(16, max(ys) - min(ys)), name=f"the way of the {name.replace('_', ' ')}", id=path,
               points=";".join(f"{px},{py}" for px, py in points), speed=speed, mode="PingPong"),
        entity("MovingPlatform", x - w // 2, y - 8, w, 16, id=f"business_{name}", name=f"the {name.replace('_', ' ')}", path_id=path, one_way=True, visual=look),
    ]


def foe(room, n, who, x, floor, w, h):
    return entity("EnemySpawn", x - w // 2, floor - h, w, h, name=f"{room}_{who}_{n}", brain="combatant", character_id=who, respawn="OnRoomReenter")


def behind(character, dialogue, x, floor, face="Right", **fields):
    """Someone who works behind a counter, on the floor. The counter hides their
    legs (its `over: Actors`); a counter must leave the head and the chest to see."""
    who = resident(character, dialogue, x, floor, **fields)
    return who if face == "Right" else left(who)


def walk(style, name, x, y, w, held=None):
    """A walk in front of a painted wall. A room does not draw its own walks
    there, so the walk has art: 64 long, laid end to end. A short one is a
    shelf, and two corbels on the wall hold it (`held`: say so, or not)."""
    xs = list(range(x, x + w - 63, 64))
    if xs[-1] + 64 < x + w:
        xs.append(x + w - 64)
    look, inset = "oak" if style == "wood" else "steel", 6 if w < 100 else 14
    corbels = [prop(f"corbel_{name}_{side}", f"shelf_corbel_{look}", at, y + CORBEL_UP, CORBEL_W, CORBEL_H)
               for side, at in (("west", x + inset), ("east", x + w - inset - CORBEL_W))] if (w <= 220 if held is None else held) else []
    return [ledge(name, x, y, w), *corbels, *[art(f"walk_{style}", at, y) for at in xs]]


def painted(line):
    """The door is a prop of the room (a piece cut from its front), which opens:
    the zone draws none."""
    return line.replace('activation: "Door"', 'activation: "Door", presentation: "SceneArt"')


def way_out(*args):
    """The door to the street, seen from inside."""
    return door(*args).replace('activation: "Door"', 'activation: "Door", presentation: "SceneLabel", door_skin: "business"')


def left(resident):
    """The resident looks to the left."""
    return resident.replace("brain_override:", 'facing: "Left", brain_override:')


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x, floor - 58, 76, 58, name=name, reward=reward)


def floor_way(zone, name, x, y, w, room, to):
    """A way through a floor or a ceiling."""
    return entity("LoadingZone", x, y, w, 16, id=zone, name=name, activation="EdgeExit", target_room=room, target_zone=to, bidirectional=True)


def ladder(*boxes):
    cells = "\n".join(f'        (kind: "Ladder", px: [{x}, {y}], size: [{w}, {h}]),' for x, y, w, h in boxes)
    return f"\n    intgrid: (climbable: [\n{cells}\n    ]),"
