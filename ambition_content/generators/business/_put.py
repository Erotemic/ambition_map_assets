"""Words that the districts of Capital share: a piece of art in its room, a
thing on a floor, a wall of bays, a lift, an enemy, and the way out."""
from __future__ import annotations

from district_kit import door, entity, ledge, resident
from district_scenery import piece

#: A thing that stands in front of everyone, the player also: a rope, a ring.
#: A counter or a desk hides its clerk and not the player: its row in
#: `prop_sheets/business.ron` has `over: Actors`, and it needs no `FRONT`.
FRONT = {"draw": "Enclosure"}


def art(kind, x, y, **fields):
    fields.setdefault("name", f"{kind}_{x}_{y}")
    return piece(f"business_{kind}", x, y, **fields)


def on(kind, x, floor, h, **fields):
    """The thing `kind`, `h` high, its left at `x`, on `floor`."""
    return art(kind, x, floor - h, **fields)


def bays(kind, x0, y, width, count):
    return [art(kind, x0 + width * n, y) for n in range(count)]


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


def behind(character, dialogue, x, floor, up=32, face="Right", **fields):
    """Someone who works behind a counter. A board that the counter hides
    holds them up, so that a visitor sees more than a hat. `up` is a multiple
    of the 16 of the cells."""
    who = resident(character, dialogue, x, floor - up, **fields)
    return [ledge(f"{character}_board", x - 32, floor - up, 64), who if face == "Right" else left(who)]


def walk(style, name, x, y, w):
    """A walk in front of a painted wall. A room does not draw its own walks
    there, so the walk has art: 64 long, laid end to end."""
    xs = list(range(x, x + w - 63, 64))
    if xs[-1] + 64 < x + w:
        xs.append(x + w - 64)
    return [ledge(name, x, y, w), *[art(f"walk_{style}", at, y) for at in xs]]


def painted(line):
    """The art of the building has this door in it, so the room draws none."""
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
