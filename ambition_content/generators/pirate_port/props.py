"""The scenery of the Pirate Port's rooms: `Prop` entities (art, no
collision) that `make_specs.py` lists before each room's other entities, so
they draw behind.

The art is the sprite tools' `targets/props/pirate_port_props.py`, drawn in
each room's own coordinates over the walk lines `make_specs.py` places (the
gallery, the roofs, the brig's yards, the gantry). Each piece names the top
left of its frame in its room: the numbers are the art's (its `PIECES`
frames); change them with it. A piece placed twice (a lamp post, the dock
clutter) names each place.
"""
from __future__ import annotations

from district_scenery import piece
from district_kit import supports

#: Sheet pixels per world unit of the pieces published finer than the 2 that
#: `piece` takes: `prop_density` of each one's frame.
PX = {"cove_cave_moon_path": 3, "port_tavern_meal": 4, "pirate_hoard_candle": 4, "reef_sandbank": 3, "reef_rock": 4, "reef_false_light": 4,
      **{f"cove_{name}": 4 for name in ("stair_passage", "docks_tunnel", "arena_mouth", "longboat", "treasure", "perch")},
      **{f"cargo_{name}": 4 for name in ("barrel", "crate", "crate_skull", "rope_coil", "net_heap", "lantern")}}

#: Room -> [(kind, frame x, frame y)] and, for a mirrored piece, True after
#: them; furthest back first.
TAVERN_STEPS = ((152, 320), (212, 272))

SCENERY = {
    "pirate_port_gate_plaza": [
        ("port_harbour_house", 990, 120),
        ("port_plaza_gantry", 796, 420),
        ("port_freight_booth", 520, 560),
        # Moved east of the freight booth for the well in the west corner.
        ("port_lamp_post", 940, 600),
        # The old well (`targets/props/pirate_cellars_props.py`).
        ("plaza_well", 16, 596),
        ("port_harbour_bunting", 1238, 406),
    ],
    # The cellars under customs, down the well.
    "pirate_customs_cellars": [("cellars_vault", 16, 16), ("cellars_still_fire", 1216, 520)],
    # The smugglers' tunnel east of them, and the hoard behind its planks
    # (`targets/props/pirate_tunnel_props.py`).
    "pirate_smugglers_tunnel": [
        ("tunnel_west", 16, 16), ("tunnel_east", 1024, 16), ("tunnel_freight_cut", 624, 380),
    ],
    "pirate_smugglers_hoard": [
        ("hoard_room", 16, 16),
        ("pirate_hoard_figurehead", 88, 422),
        ("pirate_hoard_portrait", 297, 124),
        ("pirate_hoard_coin_pile", 110, 492),
        ("pirate_hoard_crown", 244, 468),
        ("pirate_hoard_smuggler", 374, 439),
        ("pirate_hoard_candle", 200, 470),
        ("pirate_hoard_candle", 423, 479),
    ],
    "pirate_port_waterfront": [
        ("port_waterfront_west", 0, 160),
        ("port_waterfront_middle", 540, 140),
        ("port_tavern_front", 1080, 160),
        ("port_chandler_stall", 750, 630),
        ("port_chandlery", 1660, 420),
        ("port_net_loft", 2076, 356),
        ("port_lamp_post", 1612, 664),
        # The drain's hole in the street (seen when its grate is open).
        ("port_drain_shaft", 1682, 762),
        ("port_net_alley_nets", 1956, 466),
        ("port_waterfront_laundry", 44, 442),
    ],
    "pirate_port_tavern": [
        ("port_tavern_room", 16, 32),
        ("port_tavern_chart", 190, 60),
        ("port_tavern_bottle_case", 698, 88),
        ("port_tavern_counter", 712, 342),
        ("port_tavern_table", 230, 350),
        ("port_tavern_table", 474, 350),
        ("port_tavern_meal", 486, 334),
        *(("port_tavern_stool", x, 362) for x in (206, 314, 450, 558)),
        ("port_tavern_mug", 759, 329),
        ("port_tavern_mug", 879, 329),
        *(("port_tavern_step", x, y) for x, y in TAVERN_STEPS),
    ],
    # The sail loft (`targets/props/pirate_loft_props.py`).
    "pirate_sail_loft": [("sail_loft_room", 16, 32)],
    # The Wreckers' Reef (`targets/props/pirate_reef_props.py`): each piece
    # at its frame.
    "pirate_wreckers_reef": [
        ("reef_rock", 498, 718),
        ("reef_rock", 698, 718, True),
        ("reef_sandbank", 0, 760),
        ("reef_false_light", 256, 512),
        ("cargo_crate", 78, 733),
        ("cargo_crate_skull", 118, 729),
        ("cargo_crate", 96, 698, True),
        ("cargo_barrel", 168, 734),
        ("cargo_barrel", 196, 734, True),
        ("cargo_net_heap", 352, 738),
        ("reef_wreck", 860, 280),
    ],
    # The Lighthouse Point (`targets/props/pirate_lighthouse_props.py`).
    "pirate_lighthouse_point": [("point_cottage", 290, 760), ("point_lighthouse", 420, 200), ("point_cottage_smoke", 680, 686)],
    "pirate_port_docks": [
        ("port_warehouse", 828, 440),
        ("port_brig", 1496, 196),
        ("port_sky_ship", 872, 40),
        ("port_sky_ship_near", 890, 304),
        ("port_dock_clutter", 250, 728),
        ("port_lamp_post", 2636, 664),
        ("port_cove_entrance", 2664, 568),
        ("port_swim_landing", 832, 732),
        ("port_swim_landing", 1616, 732),
        ("port_swim_landing", 2624, 732),
        ("port_gantry_crane", 784, 224),
        ("port_brig_pennants", 1518, 416),
        ("port_brig_flag", 2257, 198),
    ],
}


#: The pirate cove is not one of this generator's rooms (it predates it and is
#: edited in place), so its scenery is ADDED to it (`make_specs.py`,
#: `cove_scenery_yaml`), not listed in a room it writes.
COVE = "pirate_cove"
COVE_SCENERY = [
    ("cove_cave", 0, 0),
    ("cove_stair_passage", 30, 464),
    ("cove_docks_tunnel", 780, 448),
    ("cove_arena_mouth", 1148, 440),
    ("cove_skyship_pennant", 760, 180),
    ("cove_longboat", 500, 538),
    ("cove_treasure", 840, 518),
    ("cove_perch", 1040, 502),
    ("cargo_barrel", 137, 574),
    ("cargo_barrel", 161, 574),
    ("cargo_rope_coil", 188, 592),
    ("cargo_crate_skull", 246, 569),
    ("cargo_crate", 287, 573),
    ("cove_cave_moon_path", 556, 364),
]


def cove_scenery_yaml(generator: str) -> str:
    """The `entity add` YAML of the cove's scenery: one Prop per piece, over
    its art's body box."""
    from district_scenery import body_box

    rows = []
    for i, (kind, fx, fy) in enumerate(COVE_SCENERY):
        bx, by, bw, bh = body_box(kind)
        px = PX.get(kind, 2)
        rows.append(f"""  - type: Prop
    px: [{round(fx + bx / px)}, {round(fy + by / px)}]
    size: [{max(1, round(bw / px))}, {max(1, round(bh / px))}]
    fields:
      name: {kind}_{i}
      kind: {kind}""")
    return f"# The pirate cove's scenery. Written by {generator}.\nlevel_id: {COVE}\nentities:\n" + "\n".join(rows) + "\n"


#: Room -> the boxes of its built structures: the walks in each box get
#: posts, braces and railings on the room's Structure layer at `area create`
#: (`district_kit.supports`). A built structure is cells, not a prop.
SUPPORTS = {
    "pirate_port_waterfront": [
        (400, 560, 256, 208),  # port_waterfront_stair
        (1952, 454, 192, 314),  # the net-sorting decks
    ],
    "pirate_port_docks": [
        (4, 232, 879, 696),  # port_gantry
        (1616, 768, 1200, 160),  # port_east_pier_supports
    ],
}


def scenery(room_id: str) -> list[str]:
    """The prop entity lines of `room_id`."""
    parts = [piece(kind, x, y, px=PX.get(kind, 2), name=f"{kind}_{i}", **({"flip_x": True} if mirrored else {}))
             for i, (kind, x, y, *mirrored) in enumerate(SCENERY.get(room_id, ()))]
    if room_id == "pirate_port_tavern":
        parts.append(piece("port_tavern_mug", 819, 329, id="tavern_bar_mug",
                           breakable=True, respawn="OnRoomReload"))
    return parts + [supports(*box) for box in SUPPORTS.get(room_id, ())]
