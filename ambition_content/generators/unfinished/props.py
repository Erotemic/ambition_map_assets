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
}


#: Room -> the boxes of its built structures: the walks in each box get
#: posts, braces and railings on the room's Structure layer at `area create`
#: (`district_kit.supports`). A built structure is cells, not a prop.
SUPPORTS = {
    "unfinished_staging": [
        (1648, 340, 672, 300),  # unfinished_scaffold
    ],
}


def scenery(rid: str) -> list[str]:
    """The `Prop` entities of room `rid`'s scenery, furthest back first."""
    rigging = cables() if rid == "unfinished_draft" else []
    return rigging + [piece(kind, x, y, *rest) for kind, x, y, *rest in SCENERY.get(rid, ())] + [supports(*box) for box in SUPPORTS.get(rid, ())]
