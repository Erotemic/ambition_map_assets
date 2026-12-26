"""The scenery of the Business dimension's rooms: `Prop` entities (art, no
collision) that `make_specs.py` lists before each room's other entities, so
they draw behind.

The art is the sprite tools' `targets/props/business_props.py`, drawn in
each room's own coordinates over the walk lines `make_specs.py` places (the
café's awning and balcony, the fountain's rim and pedestal, the catwalks, the
lecture hall's tiers). Each piece names the top left of its frame in its
room: the numbers are the art's (its `PIECES` frames); change them with it.
"""
from __future__ import annotations

from district_scenery import piece
from district_kit import supports

#: Room -> [(kind, frame x, frame y)], furthest back first.
SCENERY = {
    "business_founders_plaza": [
        ("business_cafe_front", 528, 290),
        ("business_college_front", 2060, 140),
        ("business_founder_statue", 1260, 300, 4.0),  # its sheet does not state its 4 pixels a unit
        ("business_picket_line", 1690, 480),
    ],
    "business_records_processing": [
        ("business_records_desk", 540, 320),
        ("business_records_in_tray", 568, 372),
        ("business_records_out_tray", 712, 398),
        ("business_records_lamp", 627, 372),
        ("business_records_pneumatic", 803, 329),
        ("business_stamp_press", 580, 600),
        ("business_records_conveyor", 160, 900),
        ("business_records_forms", 170, 904),
        ("business_stamp_ram", 654, 740),
        ("business_shredder", 1250, 800, 4.0),  # nor does this one
        ("business_carrier_track", 1512, 524),
    ],
    "business_college_lecture_hall": [("business_lecture_room", 16, 32)],
}


#: Room -> the boxes of its built structures: the walks in each box get
#: posts, braces and railings on the room's Structure layer at `area create`
#: (`district_kit.supports`). A built structure is cells, not a prop.
SUPPORTS = {
    "business_records_processing": [
        (1488, 530, 1056, 400),  # business_records_service_stairs
        (16, 301, 1488, 308),  # business_records_archive_stairs
    ],
}


def scenery(rid: str) -> list[str]:
    """The `Prop` entities of room `rid`'s scenery, furthest back first."""
    return [piece(kind, x, y, *rest) for kind, x, y, *rest in SCENERY.get(rid, ())] + [supports(*box) for box in SUPPORTS.get(rid, ())]
