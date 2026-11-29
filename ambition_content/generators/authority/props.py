"""The scenery of the Central Hub's rooms. `scenery()` lists the large
background structures before the room's other entities. Independent street
furniture is placed using `bench()` and `lamp()`, along with its associated
collision or emitter. Freight is also independent scenery, placed by its
box base rather than baked into the catwalk.

The art is the sprite tools' `targets/props/authority_props.py`, drawn in
each room's own coordinates over the walk lines `make_specs.py` places (the
catwalk, the stairwell's steps, the conveyor, the balcony and its steps, the
planter, the benches and the bough, the chairs, the cabinets). Each piece
names the top left of its frame in its room: the numbers are the art's (its
`PIECES` frames); change them with it.
"""
from __future__ import annotations

from district_scenery import piece
from district_kit import entity, ledge

#: Room -> [(kind, frame x, frame y)], furthest back first.
SCENERY = {
    "authority_concourse": [
        ("authority_baggage_wall_west", 8, 696),
        ("authority_baggage_wall_east", 1176, 696),
        ("authority_baggage_hall", 16, 704),
        ("authority_baggage_lift_shaft", 1100, 598),
        ("authority_stairwell", 1720, 620),
        ("authority_catwalk", 940, 470),
        ("authority_info_booth", 620, 400),
    ],
    "authority_plaza": [
        ("authority_clock_walk", 508, 394),
        ("authority_clock_arcade", 0, 140),
        ("authority_blossom_tree", 780, 160),
        ("authority_notice_board", 1610, 420),
        ("authority_manifest_portico", 2100, 350),
    ],
    "authority_manifest_office": [
        ("authority_filing_cabinets", 1210, 32),
        ("authority_office_counter", 200, 150),
    ],
}


def scenery(rid: str) -> list[str]:
    """The `Prop` entities of room `rid`'s scenery, furthest back first."""
    entities = [piece(kind, x, y, *rest) for kind, x, y, *rest in SCENERY.get(rid, ())]
    if rid == "authority_concourse":
        # Same freight cluster, now four named cargo instances. The upper
        # small box sits wholly on the large crate and is no longer clipped
        # by the catwalk's frame. Cargo is decorative until gameplay opts in.
        entities += [
            freight("catwalk_crate_a", 1380, 512),
            freight("catwalk_crate_b", 1446, 512, size="small"),
            freight("catwalk_crate_stack", 1386, 456, size="small"),
            freight("catwalk_case", 1520, 512, size="case"),
        ]
    return entities


# Frame-local left and bottom anchors match the art's local dimensions.
FREIGHT_FRAMES = {
    "large": ("authority_freight_crate", 4, 60),
    "small": ("authority_freight_crate_small", 4, 44),
    "case": ("authority_freight_case", 4, 48),
}


def freight(name, x, bottom, *, size="large"):
    kind, left, foot = FREIGHT_FRAMES[size]
    return piece(kind, x - left, bottom - foot, name=name)


# Frame-local placement anchors of the reusable sprite targets, not their
# cropped alpha bounding boxes. Match authority_props.py. Each placed object
# owns its companion gameplay/presentation entity through one authoring call.
BENCH_LEFT = 4
BENCH_WIDTH = 100
BENCH_SEAT_Y = 40
BENCH_FOOT_Y = 76
LAMP_X = 20
LAMP_FOOT_Y = 256
LAMP_GLASS_Y = 38


def bench(name, x, floor):
    """Place one bench by the left end of its seat and the floor beneath it."""
    frame_x, frame_y = x - BENCH_LEFT, floor - BENCH_FOOT_Y
    return [
        piece("authority_bench", frame_x, frame_y, name=f"{name}_art"),
        # Keep the existing one-way step up to the garden. A future seating
        # affordance should use this same seat line, not the image AABB.
        ledge(name, x, frame_y + BENCH_SEAT_Y, BENCH_WIDTH),
    ]


def lamp(name, x, floor, *, bannered=False):
    """Place a lamp by its pole foot; the emitter follows its glass panes."""
    frame_x, frame_y = x - LAMP_X, floor - LAMP_FOOT_Y
    kind = "authority_banner_lamp_post" if bannered else "authority_lamp_post"
    return [
        piece(kind, frame_x, frame_y, name=name),
        entity("LightSource", x - 16, frame_y + LAMP_GLASS_Y - 16, 32, 32,
               name=f"{name}_light", radius=220.0, color="#ffdeb0", intensity=0.8),
    ]
