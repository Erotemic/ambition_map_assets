"""The scenery of the Voyage of the Beagle: `Prop` entities (art, no
collision) that `make_specs.py` lists before each room's other entities, so
they draw behind.

The art is the sprite tools' `targets/props/voyage_{ship,isle,rival}_props.py`,
drawn on the walk lines of `make_specs.py`. Each row is (kind, frame x, frame y)
in its room, the furthest back first. A row can end with a dict of `Prop`
fields.
"""
from __future__ import annotations

from district_kit import prop
from district_scenery import piece

#: Windows on one drawing: the size of each frame. Such a prop fills its box,
#: so that the parts of a hull or of the land meet with no step.
WINDOWS = {
    "voyage_ship_hull_aft": (760, 341), "voyage_ship_hull_mid": (760, 254), "voyage_ship_hull_bow": (904, 420),
    "voyage_isle_ground_0": (960, 480), "voyage_isle_ground_1": (576, 480), "voyage_isle_ground_2": (592, 540),
    "voyage_isle_ground_3": (592, 760),
    "voyage_rival_hull_aft": (640, 448), "voyage_rival_hull_mid": (720, 350), "voyage_rival_hull_bow": (850, 730),
}

SCENERY = {
    "pvn_voyage_ship": [
        ("voyage_ship_wing_far", 540, 130),
        ("voyage_ship_stays_back", 40, 170),
        ("voyage_ship_flag", 1050, 66),
        ("voyage_ship_jibs", 1770, 330),
        ("voyage_ship_rig_mizzen", 50, 230),
        ("voyage_ship_rig_main", 1020, 150),
        ("voyage_ship_rig_fore", 1616, 310),
        ("voyage_ship_stays", 520, 430),
        ("voyage_ship_cabin", 0, 684),
        ("voyage_ship_quarterdeck", 14, 552),
        ("voyage_ship_hull_aft", 0, 730),
        ("voyage_ship_hull_mid", 760, 826),
        ("voyage_ship_hull_bow", 1520, 660),
        ("voyage_ship_deck", 680, 684),
        ("voyage_ship_shot_rack", 1118, 788),
        ("voyage_ship_cannon", 1240, 780),
        ("voyage_ship_oil_buckets", 1466, 758),
        ("voyage_ship_cannon", 1690, 780),
        ("voyage_ship_shot_rack", 1800, 788),
        ("voyage_ship_capstan", 1970, 674),
        ("voyage_ship_wing_near", 536, 940),
    ],
    "pvn_voyage_isle": [
        ("voyage_isle_grove_a", 1330, 634),
        ("voyage_isle_grove_b", 1800, 634),
        ("voyage_isle_mirror_arch", 1472, 576),
        ("voyage_isle_tree_crown", 790, 0),
        ("voyage_isle_tree", 820, 268),
        ("voyage_isle_palm", 1934, 612),
        ("voyage_isle_palm", 1742, 580),
        ("voyage_isle_palm", 1350, 532),
        ("voyage_isle_wreck", 80, 580),
        ("voyage_isle_wreck_vine", 590, 630),
        ("voyage_isle_ground_0", 0, 800),
        ("voyage_isle_ground_1", 960, 800),
        ("voyage_isle_ground_2", 1536, 740),
        ("voyage_isle_ground_3", 2128, 520),
        ("voyage_isle_lilies", 1523, 936),
        ("voyage_isle_fern", 2384, 624),
        ("voyage_isle_blooms", 2180, 630),
        ("voyage_isle_fern", 1346, 880),
        ("voyage_isle_blooms", 1880, 886),
        ("voyage_isle_fern", 976, 752),
        ("voyage_isle_blooms", 1286, 758),
        ("voyage_isle_fern", 2580, 464),
        ("voyage_isle_fern", 60, 1040),
    ],
    "pvn_voyage_raid": [
        ("voyage_rival_tail", 0, 60),
        ("voyage_rival_pot", 1488, 394),
        ("voyage_rival_rig", 680, 30),
        ("voyage_rival_legs", 300, 896),
        ("voyage_rival_rail", 428, 578),
        ("voyage_rival_rail", 640, 578),
        ("voyage_rival_rail", 900, 578),
        ("voyage_rival_rail", 1146, 578),
        ("voyage_rival_hull_aft", 0, 512),
        ("voyage_rival_hull_mid", 640, 610),
        ("voyage_rival_hull_bow", 1360, 230),
        ("voyage_rival_claws", 1920, 540),
        ("voyage_rival_creels", 440, 524),
        ("voyage_rival_ladle", 790, 474),
        ("voyage_rival_lemons", 1000, 564),
        ("voyage_rival_butter", 1250, 564),
    ],
}


def row(kind, name, x, y, **fields):
    if size := WINDOWS.get(kind):
        return prop(name, kind, x, y, *size, draw="Structure", **fields)
    return piece(kind, x, y, name=name, **fields)


def scenery(room_id: str, dx=0, dy=0) -> list[str]:
    """The prop entity lines of `room_id`."""
    return [row(kind, f"{kind}_{i}", x + dx, y + dy, **(fields[0] if fields else {}))
            for i, (kind, x, y, *fields) in enumerate(SCENERY[room_id])]


def approach():
    """The arrival scene moves each group as one."""
    yield prop("cast_off", "port_dock_gantry", 320, 356, 872, 572, draw="Structure", present_when="world.flag_set voyage_moored")
    # Use the same hull windows at both distances. Scale each shared edge once.
    for name, scale in (("rival_far", 8), ("rival_near", 4)):
        for kind, x, y, w, h in (
            ("tail", 0, 60, 420, 580),
            ("rig", 680, 30, 900, 600),
            ("legs", 300, 896, 1470, 168),
            ("hull_aft", 0, 512, *WINDOWS["voyage_rival_hull_aft"]),
            ("hull_mid", 640, 610, *WINDOWS["voyage_rival_hull_mid"]),
            ("hull_bow", 1360, 230, *WINDOWS["voyage_rival_hull_bow"]),
        ):
            yield prop(name, "voyage_rival_" + kind, x // scale, 324 + y // scale,
                       (x + w) // scale - x // scale, (y + h) // scale - y // scale,
                       draw="Structure", present_when=f"world.flag_set {name}")
