"""The scenery of the Unfinished dimension's rooms: `Prop` entities (art, no
collision) that `make_specs.py` lists before each room's other entities, so
they draw behind.

The art is the sprite tools' `targets/props/unfinished_props.py`, drawn in
each room's own coordinates over the walk lines `make_specs.py` places (the
scaffold's decks; the slabs and the painter's platform under the cranes'
cables). Each piece names the top left of its frame in its room: the
numbers are the art's (its `PIECES` frames); change them with it.
"""
from __future__ import annotations

from district_scenery import piece
from district_kit import prop, supports

#: What hangs in the Draft: the slabs (x0, x1, top) and the painter's platform.
SLABS = ((700, 860, 640), (960, 1120, 576), (1220, 1380, 640), (1740, 1900, 640), (2000, 2160, 576))
PAINTER = (1460, 1640, 560)
#: Each cable: its x, and the y of the hook or the winch at its foot.
CABLES = [((x0 + x1) // 2, top - 88) for x0, x1, top in SLABS] + [(x, PAINTER[2] - 42) for x in (PAINTER[0] + 10, PAINTER[1] - 10)]
CEILING, TROLLEY_H = 32, 17


def crane_rigs() -> list[tuple]:
    return [("unfinished_crane_trolley", x - 22, CEILING, 2.0, f"crane_trolley_{n}") for n, (x, _) in enumerate(CABLES)] + [
        ("unfinished_slab_rigging", (x0 + x1) // 2 - 68, top - 90, 2.0, f"slab_rigging_{n}") for n, (x0, x1, top) in enumerate(SLABS)]


def cables() -> list[str]:
    """One length of cable, stretched from each trolley to what it holds."""
    top = CEILING + TROLLEY_H
    return [prop(f"crane_cable_{n}", "unfinished_crane_cable", x - 1.5, top, 3, foot - top, draw="Structure") for n, (x, foot) in enumerate(CABLES)]


#: Mara Town: the ground, the middle of each house and of the clock tower, and
#: the sides of the Works.
TOWN_FLOOR = 1024
HOUSES = (560, 1000, 1840, 2280, 2720)
CLOCK_X = 1420
WORKS = (3070, 3480)
#: The Light.
LIGHT_FLOOR, LIGHT_X = 1408, 860

#: The top left of a frame that `targets/props/mara_town_props.py` draws from
#: its middle and its ground.
MARA_FRAMES = {
    "mara_house": (-204, -444), "mara_clock_tower": (-120, -720), "mara_clock_hands": (-48, -48),
    "mara_gatehouse": (-136, -312), "mara_gear_large": (-82, -82), "mara_gear_small": (-42, -42),
    "mara_gear_post": (-36, -236), "mara_gear_post_low": (-36, -140),
    "mara_lighthouse": (-128, -1032), "mara_light_beam": (-700, -92), "mara_rowboat": (-116, -106),
    "mara_tavern_table": (-76, -88), "mara_works_board": (-208, -80),
}
#: How far apart the middles of a large and a small gear in mesh are.
MESH = 111


def mara(kind, x, y):
    left, top = MARA_FRAMES[f"mara_{kind}"]
    return f"mara_{kind}", x + left, y + top


def gears(x, y, *steps):
    """A large gear at (x, y), then a gear in mesh with the last one for each
    step: a direction, `(1, 0)` or `(0, -1)`. The sizes alternate."""
    out = [mara("gear_large", x, y)]
    for n, (dx, dy) in enumerate(steps):
        x, y = x + dx * MESH, y + dy * MESH
        out.append(mara("gear_large" if n % 2 else "gear_small", x, y))
    return out


#: Room -> [(kind, frame x, frame y)], furthest back first.
SCENERY = {
    "unfinished_staging": [
        ("unfinished_half_trees", 1170, 330),
        ("unfinished_site_cabin", 580, 440),
        ("unfinished_shipping_crate", 620, 604),
        ("unfinished_small_crate", 630, 580),
        ("unfinished_survey_post", 920, 520),
        ("unfinished_scaffold_dressing", 1800, 364),
    ],
    "unfinished_draft": [
        *[("unfinished_platform_outline", x - 2, y - 2, 2.0, f"platform_outline_{n}") for n, (x, y) in enumerate(((870, 720), (1500, 738), (1910, 700)))],
        *crane_rigs(),
        ("unfinished_painter_cradle", PAINTER[0] - 2, PAINTER[2] - 44),
        ("unfinished_paint_can_blue", PAINTER[0] + 30, PAINTER[2] - 24),
        ("unfinished_paint_can_white", PAINTER[0] + 54, PAINTER[2] - 24),
        ("unfinished_spill", 540, 590),
    ],
    "unfinished_site_office": [
        ("unfinished_office_wall", 0, 0),
        ("unfinished_gauges", 180, 32),
        ("unfinished_backlog", 920, 160),
    ],
    "mara_town": [
        mara("gatehouse", 200, TOWN_FLOOR),
        *gears(1248, TOWN_FLOOR - 86, (0, -1)),
        mara("gear_post", 1248, TOWN_FLOOR),
        *gears(1592, TOWN_FLOOR - 86, (0, -1)),
        mara("gear_post", 1592, TOWN_FLOOR),
        mara("clock_tower", CLOCK_X, TOWN_FLOOR),
        mara("clock_hands", CLOCK_X, TOWN_FLOOR - 468),
        *[mara("house", x, TOWN_FLOOR) for x in HOUSES],
        *gears(WORKS[0] + 90, TOWN_FLOOR - 112, (1, 0), (1, 0)),
        *[mara("gear_post_low", WORKS[0] + 90 + n * MESH, TOWN_FLOOR) for n in range(3)],
        mara("works_board", sum(WORKS) // 2, TOWN_FLOOR - 224),
    ],
    "mara_tavern": [
        ("mara_tavern_wall", 0, 0),
        mara("tavern_table", 300, 512),
        mara("tavern_table", 560, 512),
        ("mara_tavern_bar", 744, 276),
    ],
    "mara_under_street": [("mara_cellar", 1200 * n, 0, 2.0, f"cellar_{n}") for n in range(2)],
    "mara_light": [
        mara("light_beam", LIGHT_X, LIGHT_FLOOR - 886),
        mara("lighthouse", LIGHT_X, LIGHT_FLOOR),
        mara("rowboat", 260, LIGHT_FLOOR),
    ],
}


#: Room -> the boxes of its built structures: the walks in each box get
#: posts, braces and railings on the room's Structure layer at `area create`
#: (`district_kit.supports`). A built structure is cells, not a prop.
SUPPORTS = {
    "unfinished_staging": [
        (1648, 340, 672, 300),  # unfinished_scaffold
    ],
    "mara_town": [
        (WORKS[0] - 96, TOWN_FLOOR - 224, WORKS[1] - WORKS[0] + 96, 224),
    ],
    "mara_light": [
        (520, 640, 220, LIGHT_FLOOR - 640),
    ],
}


def scenery(rid: str) -> list[str]:
    """The `Prop` entities of room `rid`'s scenery, furthest back first."""
    rigging = cables() if rid == "unfinished_draft" else []
    return rigging + [piece(kind, x, y, *rest) for kind, x, y, *rest in SCENERY.get(rid, ())] + [supports(*box) for box in SUPPORTS.get(rid, ())]
