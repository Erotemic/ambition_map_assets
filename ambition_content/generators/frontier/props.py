"""The scenery of the Frontier's rooms: `Prop` entities (art, no collision)
that `make_specs.py` lists before each room's other entities, so they draw
behind.

The art is the sprite tools' `targets/props/frontier_props.py`, drawn in each
room's own coordinates over the walk lines `make_specs.py` places (the porch
roofs, the water tower's walk, the freighter's hold, the catwalks). Each
piece names the top left of its frame in its room: the numbers are the art's
(its `PIECES` frames); change them with it.
"""
from __future__ import annotations

from district_scenery import body_box, piece, pixels_per_unit
from district_kit import supports

#: Room -> [(kind, frame x, frame y[, the sheet's pixels to a world unit])],
#: furthest back first. The big pieces are drawn at 1 px a unit, the rest at 2.
#: An entry may end with a dict of the prop's own fields.
def turned(kind: str, name: str, frame: tuple[float, float], about: float) -> tuple:
    """The piece whose frame is (left, top) here, turned round the line
    x = `about`: the east half of what is the same on both sides."""
    left, top = frame
    bx, _, bw, _ = body_box(kind)
    px = pixels_per_unit(kind)
    return kind, 2 * about - left - (2 * bx + bw) / px, top, px, name, {"flip_x": True}


def trestle_bridge() -> list[tuple]:
    """The road bridge over the gulch, from its repeating pieces."""
    out = [("frontier_gulch_track", x, 1486, 1.0, f"gulch_track_{n}") for n, x in enumerate((0, 800, 1600))]
    # Behind the bents: each second bay's braces fall the other way.
    for n in range(11):
        x = 126 + 200 * n
        name = f"trestle_sway_brace_{n}"
        out.append(("frontier_trestle_sway_brace", x, 852, 1.0, name) if n % 2 == 0
                   else turned("frontier_trestle_sway_brace", name, (x, 852), x + 74))
    out += [("frontier_trestle_bent", 16 + 200 * n, 664, 1.0, f"trestle_bent_{n}") for n in range(12)]
    middle = 1200
    out += [
        ("frontier_trestle_deck_end", 0, 592, 1.0, "trestle_deck_west"),
        ("frontier_trestle_deck_end", 1856, 592, 1.0, "trestle_deck_east"),
    ]
    for kind, name, frame in (("frontier_trestle_deck_broken", "trestle_deck_broken", (604, 592)),
                              ("frontier_trestle_hatch", "trestle_hatch", (536, 610)),
                              ("frontier_trestle_inspection_walk", "trestle_inspection_walk", (524, 680))):
        out += [(kind, *frame, 1.0, f"{name}_west"), turned(kind, f"{name}_east", frame, middle)]
    return out + [("frontier_trestle_stop_signal", 1980, 392)]


def corral_yard() -> list[tuple]:
    """The Marshal's yard: the fence, the lamps, and a loading bay each side."""
    out = [("frontier_corral_fence_span", x, 468, 1.0, f"corral_fence_{side}") for side, x in (("west", 288), ("east", 788))]
    out += [("frontier_corral_notice", 868, 476)]
    out += [("frontier_corral_floodlight", x, 292, 1.0, f"corral_floodlight_{side}") for side, x in (("west", 376), ("east", 1136))]
    for part, frame in (("ore_hopper", (78, 296)), ("loading_stage", (80, 340)), ("cart_track", (16, 504)), ("ore_cart", (126, 444))):
        kind = f"frontier_corral_{part}"
        out += [(kind, *frame, 1.0, f"corral_{part}_west"), turned(kind, f"corral_{part}_east", frame, 800)]
    return out


REFINERY_STEPS = ((936, 640), (1760, 512), (1872, 384))

SCENERY = {
    "frontier_landing_pad": [
        ("frontier_pad_freighter", 1280, 280),
        ("frontier_pad_booth", 624, 480),
        ("frontier_pad_cargo", 976, 500),
        ("frontier_pad_weighing_scale", 548, 580),
    ],
    "frontier_main_street": [
        ("frontier_saloon_front", 150, 150),
        ("frontier_store_front", 640, 210),
        ("frontier_water_tower", 1040, 200),
        ("frontier_livery_front", 1600, 160),
        ("frontier_assay_front", 2140, 200),
        ("frontier_store_door", 858, 516),
        ("frontier_assay_door", 2294, 516),
        ("frontier_store_crate", 1078, 580),
        ("frontier_store_parcel", 1082, 558),
        ("frontier_assay_antenna", 2556, 222),
        ("frontier_water_tower_pump_pipe", 1432, 412),
        ("frontier_boardwalk_crate", 1612, 538),
    ],
    "frontier_refinery": [
        ("frontier_refinery_tanks", 780, 420),
        ("frontier_cracking_tower", 1660, 0),
        ("frontier_cracking_flare", 1922, 0),
        *(("frontier_refinery_step", x, y - 24) for x, y in REFINERY_STEPS),
    ],
    "frontier_ore_corral": corral_yard(),
    "hall_marshal_gallus_corral": corral_yard(),
    "frontier_saddle_lookout": [("frontier_lookout_summit", 950, 194), ("frontier_lookout_flag", 1472, 194)],
    # The first slice (`targets/props/frontier_slice_props.py`).
    "frontier_siding_station": [("frontier_siding_station_house", 536, 370)],
    "frontier_siding_street": [
        ("frontier_siding_windmill", 1100, 200),
        ("frontier_lie_down_inn_front", 72, 160),
        ("frontier_mercantile_front", 670, 220),
        ("frontier_telegraph_landing", 1384, 460),
        ("frontier_telegraph_office", 1432, 260),
        ("frontier_telegraph_pole", 1768, 170),
        ("frontier_street_direction_signs", 1836, 396),
        ("frontier_telegraph_wire_reel", 1400, 548),
        ("frontier_telegraph_boardwalk", 1352, 600),
    ],
    "frontier_siding_trestle": trestle_bridge(),
    "frontier_sprocket_row": [
        ("frontier_sprocket_arch", 40, 360),
        ("frontier_hettie_garage", 470, 200),
        ("frontier_parts_yard", 1150, 470),
    ],
    "frontier_freight_tail": [
        ("frontier_freight_track_tail", 0, 700, 1.0),
        ("frontier_caboose", 10, 400),
        ("frontier_box_car_1", 530, 470),
        ("frontier_box_car_2", 1074, 470),
        ("frontier_flat_car_1", 1636, 470),
    ],
    "frontier_freight_cars": [
        ("frontier_freight_track_cars", 0, 700, 1.0),
        ("frontier_flat_car_1_end", 0, 590),
        ("frontier_tank_car", 410, 500),
        ("frontier_ore_car", 954, 540),
        ("frontier_box_car_3", 1490, 486),
        ("frontier_flat_car_2", 2068, 530),
    ],
    "frontier_rustler_head": [
        ("frontier_freight_track_head", 0, 700, 1.0),
        ("frontier_flat_car_2_end", 0, 530),
        ("frontier_box_car_4", 350, 470),
        ("frontier_rustler", 720, 168, 1.0),
        ("frontier_rustler_smoke", 1690, 206),
    ],
    "frontier_clinker_yard": [
        ("frontier_yard_tracks", 0, 1240, 1.0),
        # 2117 keeps the re-published shed's 275-wide body inside the room:
        # its right edge lands on the boundary, as the old art's did.
        ("frontier_tipple_shed", 2117, 334, 1.0),
        # Campaign phase C: off-state steel conveyor on the loading dock,
        # decorative freight-handling scenery with no implied traction.
        ("infra_belt_steel_off", 60, 1312, 1.0),
    ],
    "frontier_clinker_works": [
        ("frontier_furnace_house", 90, 0),
        ("frontier_furnace_smoke", 530, 4),
        ("frontier_furnace_fire", 308, 566),
        ("frontier_works_crane", 598, 280),
        ("frontier_slag_pots", 670, 530),
    ],
    "frontier_clinker_row": [
        ("frontier_wash_stand", 136, 554, 2.0, "row_wash_stand_west"),
        ("frontier_shack_brown", 228, 482),
        ("frontier_shack_board", 316, 470),
        ("frontier_row_barrel", 294, 612, 2.0, "row_barrel_west"),
        ("frontier_shack_teal", 588, 498),
        ("frontier_row_crate", 764, 604, 2.0, "row_crate_west"),
        ("frontier_row_pump", 850, 408),
        ("frontier_row_washing", 1056, 430),
        ("frontier_shack_drab", 1588, 482),
        ("frontier_shack_board_long", 1596, 450),
        ("frontier_row_barrel", 1654, 612, 2.0, "row_barrel_east"),
        ("frontier_shack_red", 1948, 498),
        ("frontier_row_crate", 2164, 604, 2.0, "row_crate_east"),
        ("frontier_wash_stand", 2256, 554, 2.0, "row_wash_stand_east"),
    ],
    "frontier_clinker_railhead": [
        ("frontier_railhead_notice", 280, 612),
        ("frontier_railhead_signal", 1402, 994),
        ("frontier_railhead_water_tower", 2050, 1036, 1.0),
        ("frontier_railhead_street_rails", 1196, 1184, 1.0),
    ],
}


#: Room -> the boxes of its built structures: the walks in each box get
#: posts, braces and railings on the room's Structure layer at `area create`
#: (`district_kit.supports`). A built structure is cells, not a prop.
SUPPORTS = {
    "frontier_landing_pad": [
        (1752, 484, 200, 158),  # frontier_pad_service_steps
        # The loading walks: the first runs on into the booth's roof, the
        # second rests on the red cargo case.
        (848, 512, 128, 128, True, True),
        (1200, 496, 96, 80, True, True),
    ],
    "frontier_main_street": [
        (1440, 400, 224, 208),  # the water tower's service walks
    ],
    "frontier_saddle_lookout": [
        (272, 300, 560, 212),  # the survey decks
        (880, 256, 240, 128, False),  # the shelter's roof
    ],
    "frontier_clinker_yard": [
        (480, 330, 1920, 1080),  # the tipple road and its landing
    ],
    "frontier_clinker_railhead": [
        (0, 618, 2400, 802),  # the tramway grade, its landing and steps
    ],
}


def scenery(rid: str) -> list[str]:
    """The `Prop` entities of room `rid`'s scenery, furthest back first."""
    props = []
    for kind, x, y, *rest in SCENERY.get(rid, ()):
        fields = rest.pop() if rest and isinstance(rest[-1], dict) else {}
        props.append(piece(kind, x, y, *rest, **fields))
    if rid == "frontier_main_street":
        props.append(piece("frontier_saloon_barrel", 166, 582, id="frontier_saloon_barrel",
                           breakable=True, respawn="OnRoomReload"))
    return props + [supports(*box) for box in SUPPORTS.get(rid, ())]
