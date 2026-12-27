"""A chain of buckets over two wheels, which never stops: up the west side and
down the east side. Each bucket is a platform."""

import math

from district_kit import entity

#: The rim of a bucket, which a traveler stands on.
BUCKET = 64


def loop(sides, top, foot):
    """The path of a bucket's middle, from the west side of the top wheel."""
    west, east = sides
    r, mid = (east - west) / 2, (west + east) / 2
    turn = lambda a, y: (round(mid + r * math.cos(a), 1), round(y - r * math.sin(a), 1))
    return [*(turn(math.pi * (1 - n / 8), top + r) for n in range(9)), *(turn(-math.pi * n / 8, foot - r) for n in range(9))]


def loop_from(points, along):
    """The same loop, begun `along` px after its first point. A path has no
    phase of its own in the map, so each bucket's path begins where it does."""
    points = [*points, points[0]]
    for n, (a, b) in enumerate(zip(points, points[1:])):
        step = math.dist(a, b)
        if along < step:
            k = along / step
            start = (round(a[0] + (b[0] - a[0]) * k, 1), round(a[1] + (b[1] - a[1]) * k, 1))
            return [start, *points[n + 1:-1], *points[:n + (k > 0)]]
        along -= step
    raise SystemExit("the place is past the end of the loop")


def buckets(key, name, visual, sides, top, foot, count, speed):
    points = loop(sides, top, foot)
    length = sum(math.dist(a, b) for a, b in zip(points, [*points[1:], points[0]]))
    made = []
    for n in range(count):
        one = f"{key}_{n + 1}"
        path = loop_from(points, length * n / count)
        x, y = path[0]
        made += [
            entity("KinematicPath", round(x), round(y), 16, 16, name=f"{one} path", id=f"{one}_path", speed=speed,
                   mode="Loop", points=";".join(f"{px:g},{py:g}" for px, py in path)),
            entity("MovingPlatform", round(x) - BUCKET // 2, round(y) - 8, BUCKET, 16, id=one, name=name,
                   path_id=f"{one}_path", one_way=True, visual=visual),
        ]
    return made
