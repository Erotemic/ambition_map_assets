"""The scenery of Eureka's rooms: `Prop` entities (art, no collision) that
`make_specs.py` lists before each room's other entities, so they draw behind.

The art is the sprite tools' `targets/props/eureka_props.py`, drawn in each
room's own coordinates over the walk lines `make_specs.py` places (the
counter, the card cabinet, the archive gallery, the observatory's stair and
platform). Each piece names the top left of its frame in its room: the
numbers are the art's (its `PIECES` frames); change them with it.
"""
from __future__ import annotations

from district_scenery import piece
from district_kit import supports

#: Room -> [(kind, frame x, frame y)], furthest back first.
SCENERY = {
    "eureka_gate_court": [
        ("court_arcade", 1232, 512),
        ("court_balustrade", 1232, 480),
        ("court_step_low", 1080, 640),
        ("court_step_high", 1160, 576),
        ("court_founders_bulb", 628, 534),
        ("court_bench", 856, 636),
        ("court_lamp", 548, 542),
        ("court_lamp", 1028, 542),
        ("court_busker", 1380, 600),
    ],
    "eureka_quad": [
        # The quad between them (`targets/props/eureka_quad_props.py`).
        ("quad_raised_walk", 16, 536),
        ("quad_lecture_hall", 1430, 536),
        ("quad_collider_doors", 1820, 664),
        ("quad_lab_front", 2330, 300),
        ("quad_lab_doors", 2432, 656),
        ("eureka_patent_front", 662, 272),
        ("eureka_observatory_front", 2052, 208),
        # QED-TV on the terrace (`targets/props/eureka_qed_props.py`).
        ("quad_qed_front", 1600, 10),
        ("quad_qed_glass_doors", 1642, 464),
        ("quad_cafe", 990, 480),
        ("quad_fountain", 1250, 600),
        # The manhole down to the steam plant (`eureka_plant_props.py`).
        ("quad_manhole", 870, 728),
        ("quad_lab_arcs", 2558, 272),
    ],
    "eureka_steam_plant": [("plant_west", 16, 16), ("plant_east", 1200, 16),
                           # The fires of the two boilers.
                           ("eureka_boiler_fire", 1142, 854), ("eureka_boiler_fire", 1822, 854)],
    "eureka_first_lab": [
        ("first_lab_room", 16, 16),
        ("first_lab_bulb", 308, 48),
        ("first_lab_chalkboard", 76, 146),
        ("first_lab_notice", 396, 196),
        ("first_lab_sheet", 354, 270),
        ("first_lab_sheet", 422, 275),
        ("first_lab_sheet", 497, 270),
        ("first_lab_camp_bed", 60, 470),
        ("first_lab_cabinet", 236, 412),
        ("first_lab_workbench", 348, 444),
        ("first_lab_kettle", 354, 398),
        ("first_lab_notebook", 408, 434),
        ("first_lab_coil_jar", 432, 392),
    ],
    "eureka_patent_office": [
        ("eureka_patent_room", 16, 32),
        ("eureka_patent_clock", 295, 97),
        ("eureka_patent_chalkboard", 334, 204),
        ("eureka_patent_diagram_prints", 38, 152),
        ("eureka_patent_archive_case", 807, 79),
        ("eureka_patent_pigeonholes", 468, 85),
        ("eureka_patent_showcase", 777, 283),
        ("eureka_patent_model_wheel", 793, 301),
        ("eureka_patent_model_plane", 854, 307),
        ("eureka_patent_model_bulb", 943, 306),
        ("eureka_patent_counter", 479, 527),
        ("eureka_patent_lamp", 501, 490),
        ("eureka_patent_desktop", 554, 509),
        ("eureka_patent_cabinets", 815, 479),
        ("eureka_patent_coat_stand", 91, 441),
        ("eureka_patent_step", 735, 527),
    ],
    "eureka_observatory": [
        ("eureka_observatory_room", 0, 0),
        ("eureka_observatory_record", 1150, 523),
        ("eureka_observatory_dot", 1112, 366),
        ("eureka_observatory_planisphere", 62, 562),
        ("eureka_observatory_bookcase", 105, 758),
        ("eureka_observatory_orrery", 1038, 844),
    ],
    "eureka_qed_studios": [
        ("qed_reception", 16, 32),
        ("qed_studio_wall", 600, 32),
        ("qed_control_booth", 1032, 154),
        ("qed_studio_sign", 664, 182),
        ("qed_lighting_grid", 600, 32),
        ("qed_on_air_sign", 824, 32),
        ("qed_news_backdrop", 672, 364),
        ("qed_anchor_desk", 716, 552),
        ("qed_studio_light", 696, 348),
        ("qed_studio_light", 796, 348),
        ("qed_studio_light", 976, 348),
        ("qed_studio_light", 1156, 348),
        ("qed_studio_camera_east", 624, 480),
        ("qed_studio_camera_west", 1114, 480),
        ("qed_quine_board", 1222, 364),
        ("qed_formula_board", 1474, 368),
        ("qed_band_rug", 1204, 634),
        ("qed_floor_tape", 1506, 636),
        ("qed_van_de_graaff", 1512, 444),
        ("qed_production", 1600, 32),
        ("qed_monitor_rack", 1652, 212),
        ("qed_booth_screens", 1060, 220),
        ("qed_van_de_graaff_arc", 1567, 448),
    ],
    "eureka_coil_lab": [
        ("eureka_lab_room", 16, 32),
        ("eureka_lab_pigeon_coop", 28, 148),
        ("eureka_lab_coil_west", 388, 132),
        ("eureka_lab_coil_east", 796, 144),
        ("eureka_lab_discharge", 318, 60),
        ("eureka_lab_van_de_graaff", 90, 356),
        ("eureka_lab_crate", 192, 432),
        ("eureka_lab_workbench", 992, 464),
        ("eureka_lab_jacobs_ladder", 1006, 388),
        ("eureka_lab_wireless_bulb", 1062, 416),
        ("eureka_lab_tube_rack", 1120, 426),
        ("eureka_lab_chalkboard", 986, 104),
        ("eureka_lab_cable_reel", 632, 458),
        ("eureka_lab_cable_reel_small", 680, 474),
    ],
    "eureka_test_range": [
        ("eureka_range_field", 200, 560),
        ("eureka_range_tower", 1960, 270),
        ("eureka_range_rocket", 660, 140),
        ("eureka_range_bunker", 1552, 560),
        ("eureka_range_windsock", 2416, 276),
    ],
    "eureka_elevator_station": [
        ("eureka_tether_hall", 0, 0),
        ("eureka_tether_trace", 608, 1192),
    ],
    # On the climb, each at its sign's altitude (`orbital_climb_props.py`).
    "eureka_elevator_climb": [
        ("climb_balloon", 390, 2630),
        ("climb_karman", 36, 2220),
        ("climb_satellite", 320, 1320),
        ("climb_navsat", 760, 576),
        ("climb_route_lower", 16, 2200),
        ("climb_route_upper", 288, 600),
    ],
    # Under the lecture hall (`eureka_collider_props.py`, room coordinates).
    "eureka_collider": [("collider_tunnel", 16, 48), ("collider_console_screens", 1816, 490)],
    # The station end (`orbital_terminus_props.py`, room coordinates).
    "orbital_station_tether_terminus": [
        ("terminus_hall", 16, 48),
    ],
}


#: Room -> the boxes of its built structures: the walks in each box get
#: posts, braces and railings on the room's Structure layer at `area create`
#: (`district_kit.supports`). A built structure is cells, not a prop.
SUPPORTS = {
    "eureka_quad": [
        (576, 546, 1024, 222),  # quad_campus_walks
    ],
}


def scenery(room_id: str) -> list[str]:
    """The prop entity lines of `room_id`."""
    return [piece(kind, x, y, name=f"{kind}_{i}") for i, (kind, x, y) in enumerate(SCENERY.get(room_id, []))] + [supports(*box) for box in SUPPORTS.get(room_id, ())]
