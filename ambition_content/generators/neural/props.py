"""The scenery of the Mind in Automaton: `Prop` entities (art, no
collision) that `make_specs.py` lists before each room's other entities, so
they draw behind.

The art is the sprite tools' `targets/props/neural_props.py`, drawn in each
room's own coordinates over the walk lines `make_specs.py` places (the
synapse caps and the arch, the gallery, the dendrite tree's branches, the
logic gates, the racks). Each piece names the top left of its frame in its
room: the numbers are the art's (its `PIECES` frames); change them with it.
"""
from __future__ import annotations

from district_scenery import piece
from math import pi, sin

from district_kit import prop, supports

#: Room -> [(kind, frame x, frame y)], furthest back first.
SCENERY = {
    "neural_callosum": [
        ("neural_callosum_caps", 1076, 312),
        ("neural_signpost", 640, 440, 4),
    ],
    "neural_cathedral": [
        ("neural_cathedral_lift_fibres", 460, 510),
        ("neural_memory_frames", 620, 290),
        ("neural_dendrite_tree", 1260, 590),
    ],
    "neural_weights": [
        ("neural_training_bypass", 866, 934),
        ("neural_red_herring_board", 1540, 580, 4),
        ("neural_weights_racks", 1950, 600, 3),
        ("neural_and_gate", 1040, 920),
        ("neural_or_gate", 1200, 840),
        ("neural_weights_circuit_walk", 1392, 675),
    ],
    "neural_echo_chamber": [
        ("neural_echo_screens", 16, 32),
    ],
    "neural_register": [
        ("neural_register_cells", 216, 44),
    ],
}


#: Room -> the boxes of its built structures: the walks in each box get
#: posts, braces and railings on the room's Structure layer at `area create`
#: (`district_kit.supports`). A built structure is cells, not a prop.
SUPPORTS = {
    "neural_echo_chamber": [
        (256, 299, 864, 213),  # neural_echo_viewing_balcony
    ],
}


def echo_monitors() -> list[str]:
    """Place each monitor on its rail."""
    out = []
    for y, count in ((140, 9), (240, 11), (340, 11)):
        for i in range(count):
            t = (i + 0.5) / count
            x = 60 + t * 1160
            width = round(10 + 76 * (0.55 + 0.45 * sin(pi * t)))
            direction = "right" if x < 640 else "left"
            out.append(prop(f"echo_monitor_{y}_{i + 1}", f"neural_echo_monitor_{direction}",
                            round(x - width / 2), y - 5, width, 80))
    return out


def scenery(rid: str) -> list[str]:
    """The `Prop` entities of room `rid`'s scenery, furthest back first."""
    parts = [piece(kind, x, y, *rest) for kind, x, y, *rest in SCENERY.get(rid, ())]
    if rid == "neural_echo_chamber":
        parts.extend(echo_monitors())
    return parts + [supports(*box) for box in SUPPORTS.get(rid, ())]
