"""The scenery of the rooms of Administration. `scenery()` lists the large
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
from district_kit import breakable_prop, entity, ledge, prop, solid, supports

#: Room -> [(kind, frame x, frame y)], furthest back first.
SCENERY = {
    "authority_concourse": [
        ("authority_baggage_wall_west", 8, 696),
        ("authority_baggage_wall_east", 1176, 696),
        ("authority_baggage_hall", 360, 696),
        ("authority_baggage_lift_shaft", 1100, 598),
        ("authority_info_booth", 620, 400),
    ],
    "authority_plaza": [
        ("authority_clock_arcade", 0, 140),
        ("authority_blossom_tree", 780, 160),
        ("authority_notice_board", 1610, 420),
        ("authority_manifest_portico", 2100, 350),
        ("authority_iron_bastion", 2476, 0),
        ("authority_bastion_door", 2670, 500),
    ],
    "authority_manifest_office": [
        ("authority_filing_cabinets", 1210, 32),
        ("authority_office_pigeonholes", 916, 266),
        ("authority_serving_board", 516, 156),
        ("authority_ticket_dispenser", 224, 482),
    ],
}


#: Room -> the boxes of its built structures: the walks in each box get
#: posts, braces and railings on the room's Structure layer at `area create`
#: (`district_kit.supports`). A built structure is cells, not a prop.
SUPPORTS = {
    "authority_concourse": [
        (1740, 640, 400, 384),  # authority_stairwell
        (960, 474, 760, 166),  # authority_catwalk
    ],
    "authority_plaza": [
        (512, 400, 544, 240),  # authority_clock_walk
    ],
}


def scenery(rid: str) -> list[str]:
    """The `Prop` entities of room `rid`'s scenery, furthest back first."""
    entities = []
    for kind, x, y, *rest in SCENERY.get(rid, ()):
        entities.append(piece(kind, x, y, *rest))
        if kind == "authority_baggage_hall":
            # Place the machinery before the lift and staircase foreground.
            entities.extend(baggage_equipment())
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
    entities += [supports(*box) for box in SUPPORTS.get(rid, ())]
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


# Office furniture anchors are frame-local, matching authority_props.py.
# Individual chair visuals share the existing continuous row collider until
# the game supports sitting/occupancy. Other rooms can place one chair alone.
OFFICE_CHAIR_WIDTH = 50
#: A chair is 113 cm high, and its seat is at 52.
OFFICE_CHAIR_SIZE = (34, 55)
OFFICE_CHAIR_SEAT = 25
OFFICE_COUNTER_LEFT = 4
OFFICE_COUNTER_TOP = 124
OFFICE_COUNTER_WIDTH = 336
OFFICE_COUNTER_HEIGHT = 56
OFFICE_CABINET_LEFT = 4
OFFICE_CABINET_TOP = 4
OFFICE_TRAY_LEFT = 4
OFFICE_TRAY_TOP = 4


def office_chair(name, x, floor):
    """One chair, in the middle of its place in a row that begins at `x`."""
    width, height = OFFICE_CHAIR_SIZE
    return prop(name, "authority_office_chair", x + (OFFICE_CHAIR_WIDTH - width) // 2, floor - height, width, height)


def office_chair_row(name, x, end, seat, floor):
    """Separate chair instances; a continuous seat line avoids seams."""
    count, remainder = divmod(end - x, OFFICE_CHAIR_WIDTH)
    if remainder or floor - OFFICE_CHAIR_SEAT != seat:
        raise ValueError("chair row must match the authored seat line")
    return [office_chair(f"{name}_{i + 1}", x + i * OFFICE_CHAIR_WIDTH, floor)
            for i in range(count)] + [ledge(name, x, seat, end - x)]


def office_service_counter(name, x, end, top, floor):
    """Place the desk and its original walkable counter surface."""
    if (end - x, floor - top) != (OFFICE_COUNTER_WIDTH, OFFICE_COUNTER_HEIGHT):
        raise ValueError("counter geometry does not match its walk line")
    return [piece("authority_office_counter", x - OFFICE_COUNTER_LEFT,
                  top - OFFICE_COUNTER_TOP),
            ledge(name, x, top, OFFICE_COUNTER_WIDTH)]


def office_stamp(name, x, top):
    """The stamp's base rests on its counter, not the room floor."""
    return piece("authority_office_stamp", x - 38, top - 80, name=name)


OFFICE_CABINET_SIZES = {
    "low": ("authority_filing_cabinet_low", 160, 128),
    "tall": ("authority_filing_cabinet_tall", 184, 256),
}


def office_cabinet(name, x, end, top, floor, *, size):
    kind, width, height = OFFICE_CABINET_SIZES[size]
    if (end - x, floor - top) != (width, height):
        raise ValueError("cabinet geometry does not match its collider")
    return [piece(kind, x - OFFICE_CABINET_LEFT, top - OFFICE_CABINET_TOP,
                  name=f"{name}_art"), solid(name, x, top, width, height)]


def office_file_tray(name, x, end, top):
    if end - x != 80:
        raise ValueError("file tray geometry does not match its walk line")
    return [piece("authority_file_tray", x - OFFICE_TRAY_LEFT, top - OFFICE_TRAY_TOP,
                  name=f"{name}_art"), ledge(name, x, top, 80)]

# Baggage equipment uses the same frame-local contact anchors as the art.
BAGGAGE_CASES = {"valise": (50, 32), "roller": (40, 40), "trunk": (56, 30),
                 "canvas_case": (44, 36), "tech_case": (60, 28)}
BAGGAGE_CART_LEFT = 4
BAGGAGE_CART_FOOT = 78
BAGGAGE_CART_LOAD = 30
BAGGAGE_CONVEYOR_LEFT = 4
BAGGAGE_CONVEYOR_TOP = 4
BAGGAGE_LAMP_X = 24
BAGGAGE_LAMP_MOUNT = 4
BAGGAGE_LAMP_GLASS = 16


def luggage(name, x, bottom, *, style):
    """Place a reusable case by its left edge and the surface it rests on."""
    _, height = BAGGAGE_CASES[style]
    return piece(f"authority_luggage_{style}", x - 4, bottom - 10 - height, name=name)


def math_packing_case(name, hinge_x, bottom, *, packing="bidwell17", opened=True):
    """Math Town specimen case, placed by invariant hinge and foot anchors.

    The open cover projects left of the hinge; the box stays in place in
    both appearances. These offsets match math_packing_luggage.py's frame.
    """
    state = "open" if opened else "closed"
    return breakable_prop(name, f"math_luggage_{packing}_{state}", hinge_x - 50,
                          bottom + 4, 128, 104, max_hp=1.0, respawn="OnRoomReload")


def baggage_cart(name, x, floor, *, loads=()):
    """Empty cart plus independently placed luggage, ordered behind its rim."""
    y = floor - BAGGAGE_CART_FOOT
    result = [luggage(f"{name}_load_{i+1}", x + dx, y + BAGGAGE_CART_LOAD, style=style)
              for i, (dx, style) in enumerate(loads)]
    return result + [piece("authority_baggage_cart", x - BAGGAGE_CART_LEFT, y, name=name)]


def baggage_ceiling_lamp(name, x, ceiling):
    """The lamp and its actual warm light follow the mounting point."""
    y = ceiling - BAGGAGE_LAMP_MOUNT
    return [piece("authority_baggage_ceiling_lamp", x - BAGGAGE_LAMP_X, y, name=name),
            entity("LightSource", x - 12, y + BAGGAGE_LAMP_GLASS - 12, 24, 24,
                   name=f"{name}_light", radius=155.0, color="#ffdeb0", intensity=0.65)]


def baggage_equipment():
    """Lost Baggage equipment, from the back wall to the foreground.

    Preserve the previous hall layout and conveyor's y=984 walk line.
    No luggage collision, moving belt, or claw AI is introduced here.
    """
    ceiling, floor, belt = 704, 1024, 984
    out = []
    for i, x in enumerate((200,560,1045,1330,1600)):
        out += baggage_ceiling_lamp(f"baggage_lamp_{i+1}", x, ceiling)
    out += [piece("authority_baggage_conveyor", 300 - BAGGAGE_CONVEYOR_LEFT,
                  belt - BAGGAGE_CONVEYOR_TOP, name="baggage_conveyor_art"),
            piece("authority_baggage_claw", 596, 700, name="baggage_loading_claw")]
    out += [math_packing_case("baggage_gobel5", 352, belt, packing="gobel5"),
            luggage("baggage_belt_case_1", 420, belt, style="valise"),
            math_packing_case("baggage_belt_case_2", 570, belt, packing="gobel10"),
            math_packing_case("baggage_belt_case_3", 712, belt),
            math_packing_case("baggage_belt_case_4", 974, belt, packing="trump11"),
            # Last case clears the moving lift's path.
            luggage("baggage_belt_case_5", 1060, belt, style="tech_case")]
    out.append(piece("authority_baggage_nest", 840 - 40, belt - 48, name="baggage_primeval_nest"))
    out += baggage_cart("baggage_cart_west", 40, floor, loads=((9,"roller"),(55,"canvas_case")))
    out += baggage_cart("baggage_cart_east", 160, floor, loads=((6,"valise"),(60,"roller")))
    out += [piece("authority_baggage_shelf", 1296, 760, name="lost_baggage_shelves"),
            piece("authority_baggage_hat", 1311, 772),
            piece("authority_baggage_noodle_jar", 1393, 768),
            piece("authority_baggage_umbrella", 1445, 760),
            piece("authority_baggage_lantern", 1325, 819),
            piece("authority_baggage_scabbard", 1373, 812),
            piece("authority_baggage_cloud", 1493, 818),
            luggage("lost_baggage_case_a", 1330, 904, style="valise"),
            luggage("lost_baggage_case_b", 1390, 904, style="roller"),
            freight("lost_baggage_crate", 1450, 904, size="small"),
            # The counter is 103 cm high, and the bell stands on it.
            prop("lost_baggage_counter", "authority_baggage_counter", 1286, 974, 308, 50),
            piece("authority_baggage_bell", 1340 - 17, 974 - 20, name="lost_baggage_bell")]
    return out
