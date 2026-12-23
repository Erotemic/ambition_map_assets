"""Rock for the belt's stretches, and what lives and lies on it: a skyline
with hollows cut in it.

A stretch gives the height of its ground from west to east and the boxes that
are empty inside it. `rock` returns the `Solid` blocks of what is left.
"""

from district_kit import entity, ledge, prop, solid

GRID = 16


def rock(name, width, height, skyline, hollows=(), outcrops=()):
    """The blocks of the ground. `skyline` is `(x, top)` pairs from west to
    east: each top holds as far as the next x. `hollows` and `outcrops` are
    `(x0, y0, x1, y1)` boxes: a hollow is cut out of the ground, and an
    outcrop is rock that stands in a hollow."""
    for value in (width, height, *(v for pair in skyline for v in pair), *(v for box in (*hollows, *outcrops) for v in box)):
        if value % GRID:
            raise SystemExit(f"{name}: {value} is off the {GRID} px grid")
    columns, rows = width // GRID, height // GRID
    cells = [[False] * columns for _ in range(rows)]

    def fill(x0, y0, x1, y1, value):
        for y in range(max(0, y0 // GRID), min(rows, y1 // GRID)):
            for x in range(max(0, x0 // GRID), min(columns, x1 // GRID)):
                cells[y][x] = value

    for (x, top), after in zip(skyline, [x for x, _ in skyline[1:]] + [width]):
        fill(x, top, after, height, True)
    for box in hollows:
        fill(*box, False)
    for box in outcrops:
        fill(*box, True)

    # Take the widest run of the topmost free row, and as many rows below as
    # hold all of it.
    blocks = []
    for y in range(rows):
        x = 0
        while x < columns:
            if not cells[y][x]:
                x += 1
                continue
            end = x
            while end < columns and cells[y][end]:
                end += 1
            bottom = y + 1
            while bottom < rows and all(cells[bottom][x:end]):
                bottom += 1
            for row in range(y, bottom):
                cells[row][x:end] = [False] * (end - x)
            blocks.append(solid(f"{name}_{len(blocks)}", x * GRID, y * GRID, (end - x) * GRID, (bottom - y) * GRID))
            x = end
    return blocks


def walks(places, art):
    """Timber walks at `(x, y, width)`, each drawn by the prop `{art}_{width}`."""
    return [part for x, y, w in places for part in (
        prop(f"walk_{x}_{y}", f"{art}_{w}", x, y - 4, w, 52),
        ledge(f"walk_{x}_{y}", x, y, w),
    )]


def enemy(name, character, x, floor, w, h):
    return entity("EnemySpawn", x - w // 2, floor - h, w, h, name=name, brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def find(name, kind, x, y):
    """A pickup over the ground at `y` that is taken once."""
    return entity("PickupSpawn", x - 12, y - 28, 24, 24, name=name, kind=kind, respawn="Never")


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x, floor - 58, 76, 58, name=name, reward=reward)
