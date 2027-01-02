"""The houses of Hobford, the hill road, and Brackenford."""
from district_kit import WALL, breakable_prop, entity, ledge, room, sign, solid, start


HOUSES = {
    "hobford_cottage": ("intro_hobford", "Gnome's Cottage", "hobford", 832),
    "hobford_gate_goods": ("intro_hobford", "Gate Goods", "hobford_iron", 960),
    "hobford_plough": ("intro_hobford", "The Drover's Rest", "hobford_red", 1120),
    "hobford_weather_house": ("intro_hobford", "The Weather House", "hobford_blue", 896),
    "hobford_guild_reception": ("intro_hobford", "The Guild Office", "hobford_iron", 960),
    "hobford_watch_house": ("intro_hobford", "Hobford Watch House", "hobford_iron", 960),
    "millstream_mill": ("intro_millstream", "The Mill", "hobford_iron", 1120),
    "meadow_bothy": ("intro_high_meadow", "The Shepherd's Bothy", "hobford", 800),
    "clearing_gate_office": ("intro_gate_clearing", "Hobford Gate Office", "military_tower", 960),
    "brackenford_cottage": ("fantasy_brackenford", "Nell's Outfitter", "hobford_blue", 896),
    "brackenford_inn": ("fantasy_brackenford", "The Alder Arms", "hobford_red", 1152),
    "brackenford_cooperage": ("fantasy_brackenford", "The Cooperage", "hobford_iron", 1024),
    "hobford_rented_home": ("intro_hobford", "Agnes and Kit's Home", "hobford", 768),
    "hobford_mayor_home": ("intro_hobford", "The Mayor's House", "hobford_blue", 704),
    "hobford_town_office": ("intro_hobford", "Hobford Town Office", "hobford_iron", 832),
    "hobford_forge_home": ("hobford_gate_goods", "The Forge Household", "hobford", 768),
    "hobford_schoolhouse": ("hobford_downtown", "Thimble's Schoolhouse", "hobford_blue", 864),
    "hobford_tailor_home": ("hobford_downtown", "Purl and Bobbin's Home", "hobford_red", 736),
    "hobford_practice_yard": ("hobford_downtown", "Jean-Claude's Practice Yard", "hobford_iron", 880),
    "millstream_goose_cottage": ("intro_millstream", "Goose's Cottage", "hobford_blue", 720),
    "clearing_barracks": ("intro_gate_clearing", "The Barracks", "military_tower", 1152),
    "slatewater_bunkhouse": ("fantasy_slatewater", "The Quarry Bunkhouse", "hobford_iron", 832),
    "sedgemoot_longhouse": ("fantasy_sedgemoot", "The Longhouse", "hobford_blue", 1024),
}

FLOOR, CEILING, HEIGHT = 352, 48, 432
INN_LOFT = 224
LOW_CEILINGS = {
    "hobford_cottage": 96,
    "hobford_gate_goods": 80,
    "hobford_plough": 80,
    "hobford_weather_house": 96,
    "hobford_guild_reception": 80,
    "meadow_bothy": 96,
    "clearing_gate_office": 96,
    "brackenford_cottage": 96,
    "brackenford_cooperage": 80,
}
#: The Gate Administration's own rooms.
GA_WALLS = {"clearing_barracks", "clearing_gate_office"}
SAGE_WALLS = {"hobford_weather_house", "hobford_watch_house", "brackenford_cottage", "brackenford_inn"}


#: The width of a bay of the wall with a window in it.
WINDOW_BAY = 160
#: The middle of each window along the wall. It is an opening: the land outside
#: (`OUTSIDE`) stands behind it.
WINDOWS = {
    "hobford_cottage": (318,), "hobford_gate_goods": (422,), "hobford_plough": (273, 524),
    "hobford_weather_house": (386,), "hobford_guild_reception": (396,), "hobford_watch_house": (632,),
    "millstream_mill": (315,), "meadow_bothy": (220,), "clearing_gate_office": (362,),
    "brackenford_cottage": (283,), "brackenford_inn": (273, 601), "brackenford_cooperage": (333,),
    "hobford_rented_home": (288,), "hobford_mayor_home": (322,), "hobford_town_office": (630,),
    "hobford_forge_home": (291,), "millstream_goose_cottage": (294,), "clearing_barracks": (278, 438), "slatewater_bunkhouse": (330,), "sedgemoot_longhouse": (300,),
}
#: Windows over a loft: the sill is higher on the wall.
HIGH_WINDOWS = {("hobford_plough", 524), ("hobford_forge_home", 291), ("hobford_watch_house", 632), ("meadow_bothy", 220)}
#: What stands behind the windows, by the street of the house.
OUTSIDE = {
    "intro_hobford": "window_hobford", "hobford_gate_goods": "window_hobford",
    "intro_millstream": "window_hobford_pasture", "intro_high_meadow": "window_hobford_pasture",
    "intro_gate_clearing": "window_gate_clearing", "fantasy_brackenford": "window_brackenford",
    "fantasy_slatewater": "window_brackenford", "fantasy_sedgemoot": "window_brackenford",
}


#: A door with its stone arch: 198 cm high.
DOOR = (50, 96)


def threshold(zone, name, center, floor, target, arrival, skin):
    """Place the passage and its hinged leaf in the same opening."""
    width, height = DOOR
    return entity("LoadingZone", center - width // 2, floor - height, width, height,
                  id=zone, name=name, activation="Door", target_room=target,
                  target_zone=arrival, bidirectional=True, presentation="SceneLabel", door_skin=skin)


def front(key, center, floor):
    _, title, skin, _ = HOUSES[key]
    return threshold(f"{key}_entry", f"Into {title}", center, floor, key,
                     f"{key}_return", skin)


def prop(look, x, bottom, w, h, *, name=None, structure=False, **fields):
    if structure:
        fields["draw"] = "Structure"
    return entity("Prop", x, bottom - h, w, h, name=name or look, kind=look, **fields)


def resident(character, dialogue, name, x, floor=FLOOR, *, w=32, h=52, roam=False,
             present_when=None, brain=None):
    """Place a resident. `present_when` is a world-flag condition: the
    resident is in the room only while it is true."""
    fields = {"present_when": present_when} if present_when else {}
    return entity("NpcSpawn", x - w // 2, floor - h, w, h, character_id=character,
                  dialogue_id=dialogue, prompt=name,
                  brain_override=brain or ("townsfolk_roam" if roam else "turn_to_visitors"),
                  **fields)


def furnishing(key, look, x, w, h, floor=FLOOR, *, hp=1):
    return breakable_prop(key, look, x, floor, w, h, max_hp=float(hp), respawn="OnRoomReload")


def lamp(key, x, y):
    return entity("LightSource", x - 16, y - 16, 32, 32, name=key,
                  radius=230, color="#ffc981", intensity=0.74)


def framed_walk(key, x, floor, w):
    """Use grid cells for the deck. Set the posts on the floor."""
    span = max(1, round(w / 144))
    posts = [x + 8 + round(i * (w - 30) / span) for i in range(span + 1)]
    parts = [ledge(key, x, floor, w)]
    for i, post in enumerate(posts):
        parts.append(prop("fantasy_joinery_post", post, FLOOR, 14, FLOOR - floor - 4,
                          name=f"{key}_post_{i}", structure=True))
        if i < span and FLOOR - floor >= 80:
            parts.append(prop("fantasy_joinery_knee", post + 12, floor + 38, 28, 32,
                              name=f"{key}_brace_{i}", structure=True))
    return parts


def furniture(key, x, w, top, *, floor=FLOOR, counter=False):
    """Put the top of the furniture at the height that supports a prop."""
    look = "fantasy_service_counter" if counter else "fantasy_trestle"
    return prop(look, x, floor, w, floor - top, name=key, structure=True)


def inn_seat(slot, x):
    """Place a stool with the slot name."""
    name = f"inn_party_seat_{slot}"
    return [prop("port_tavern_stool", x - 15, FLOOR, 30, 15, name=name, structure=True)]


def inn_adventurer(slot, character, dialogue, name, x, **size):
    return [
        resident(character, dialogue, name, x, brain="keeps_to_its_tasks", **size),
        entity("DebugLabel", x, FLOOR - 1, 1, 1, name=f"inn_party_standing_{slot}", text=""),
    ]


def hearth(key, x, w=156, h=172):
    """Join the hearth's flue to the roof."""
    ceiling = LOW_CEILINGS.get(key, CEILING)
    flue_floor = FLOOR - h + round(78 * h / 172)
    flue_width = round(46 * w / 156)
    # The tall flue keeps its stones square up to a high ceiling.
    flue = "fantasy_hearth_flue_tall" if flue_floor - ceiling > 140 else "fantasy_hearth_flue"
    return [
        prop(flue, x + (w - flue_width) // 2, flue_floor, flue_width,
             flue_floor - ceiling, structure=True),
        prop("fantasy_cottage_hearth", x, FLOOR, w, h, structure=True),
    ]


def wall_slate(key, x, y, text, width=300):
    return [
        prop(f"workshop_slate_{width}", x - width // 2, y + 30, width, 30, structure=True),
        sign(key, x, y + 4, text, width - 16),
    ]


def music_loft():
    """Put the stage and its approach above the common room."""
    y = 208
    slots = [
        ("mara", "Mara", 430, 52),
        ("roan", "Roan", 473, 55),
        ("sable", "Sable", 520, 51),
    ]
    return [
        *framed_walk("inn_music_step", 192, 304, 96),
        *framed_walk("inn_music_landing", 272, 256, 128),
        *framed_walk("inn_music_deck", 384, y, 704),
        # Clear of the window to its left.
        *wall_slate("inn_set_notice", 740, 100, "THE GATE ROAD TRIO  +  MIKE GOOSE", width=300),
        lamp("inn_music_piano_lamp", 606, 134),
        lamp("inn_music_drum_lamp", 916, 132),
        prop("tavern_upright_piano", 580, y, 50, 61, name="inn_stage_piano", structure=True),
        entity("Prop", 690, y - 64, 76, 64, name="inn_stage_drums", kind="tavern_drum_kit", draw="Structure"),
        entity("DebugLabel", 872, y - 1, 1, 1, name="inn_stage_guitar", text=""),
        entity("DebugLabel", 918, y - 1, 1, 1, name="inn_stage_triangle", text=""),
        entity("DebugLabel", 1002, y - 1, 1, 1, name="inn_stage_bass", text=""),
        entity("GroundItem", 977, y - 14, 48, 14, name="Bass guitar",
               id="inn_loose_bass", held_item="band_bass"),
        entity("GroundItem", 857, y - 12, 30, 12, name="Electric guitar",
               id="inn_loose_guitar", held_item="band_guitar"),
        entity("GroundItem", 911, y - 14, 14, 14, name="Triangle",
               id="inn_loose_triangle", held_item="band_triangle"),
        entity("DebugLabel", 411, y - 1, 1, 1, name="inn_music_arrival", text=""),
        entity("DebugLabel", 565, y - 1, 1, 1, name="inn_wren_listens", text=""),
        *[
            row for role, name, x, h in slots for row in (
                entity("DebugLabel", x, y - 1, 1, 1, name=f"inn_bard_{role}_rest", text=""),
                resident(f"npc_hobford_bard_{role}", f"hobford_bard_{role}", f"Talk to {name}",
                         x, y, h=h, brain="keeps_to_its_tasks"),
            )
        ],
    ]


QUILTS = ("red", "blue", "green")


def bed(name, x, floor, w=104, *, quilt=0):
    """A bed that a body can lie in: the art carries its pillow and approach.
    The box keeps the shape of the art, so the feet stand on the floor."""
    return prop(f"fantasy_home_bed_{QUILTS[quilt % len(QUILTS)]}", x, floor, w, round(w * 50 / 104), name=name, structure=True)


def sleeping_loft(key, beds):
    """The last post and the step leave room for the flue."""
    span = 32 + 112 * len(beds)
    y = FLOOR - 128
    return [
        *framed_walk(f"{key}_loft", 32, y, span),
        *framed_walk(f"{key}_step", 32 + span, y + 64, 80),
        *[bed(f"{resident}_bed", 52 + 112 * i, y, quilt=i + len(key)) for i, resident in enumerate(beds)],
    ]


def stock(key):
    g = FLOOR
    if key == "slatewater_bunkhouse":
        # Kobolds do not use beds: each one curls up near the stove.
        return [
            *hearth(key, 590, w=150),
            furniture("bunkhouse_table", 300, 150, g - 30),
            *[prop("port_tavern_stool", x, g, 28, 18, name=f"bunkhouse_seat_{i}") for i, x in enumerate((268, 454))],
            prop("fantasy_trade_tool_rack", 420, 196, 142, 67, name="the picks of the day shift"),
            prop("hill_guild_register", 350, g - 30, 46, 17, name="the tally of slate"),
            furnishing("bunkhouse_crock", "ceramic_lidded_crock", 205, 36, 37),
            *wall_slate("bunkhouse_rules", 660, 78, "BOOTS OFF. TAILS IN.", width=260),
            *[entity("DebugLabel", x, g - 1, 1, 1, name=f"slatewater_{who}_{what}", text="")
              for what, places in (("table", (282, 380, 470)), ("nest", (540, 612, 724))) for who, x in zip(("chert", "mica", "gneiss"), places)],
            lamp("bunkhouse_stove_light", 665, 302),
        ]
    if key == "sedgemoot_longhouse":
        # One table and one fire for the village. The kobolds sleep by it.
        marks = [entity("DebugLabel", 330 + 66 * n, g - 1, 1, 1, name=f"sedgemoot_{who}_table", text="") for n, who in enumerate(("marsha_fenn", "pete_bogge", "sedge", "skerry"))]
        return [
            furniture("longhouse_table", 300, 300, g - 30), *[prop("port_tavern_stool", x, g, 28, 18, name=f"longhouse_seat_{i}") for i, x in enumerate((268, 620))],
            prop("port_tavern_meal", 400, g - 30, 59, 17), prop("ceramic_water_pitcher", 500, g - 30, 24, 29), *hearth(key, 660, w=130),
            *marks, *[entity("DebugLabel", x, g - 1, 1, 1, name=f"sedgemoot_{who}_nest", text="") for who, x in (("sedge", 640), ("skerry", 812))],
            bed("marsha_fenn_bed", 846, g), bed("pete_bogge_bed", 186, g, quilt=1), prop("fantasy_textile_rack", 470, 190, 130, 84, name="reeds, drying"),
            *wall_slate("longhouse_rules", 880, 120, "WIPE WHAT YOU WALK ON", width=230), lamp("longhouse_light", 560, 250),
        ]
    if key == "hobford_schoolhouse":
        return [
            *sleeping_loft("school", ("thimble", "cricket")),
            prop("fantasy_wall_textile", 96, 178, 58, 68),
            prop("eureka_observatory_bookcase", 176, g, 90, 110),
            *wall_slate("school_lesson", 598, 142, "TIDES AND THE MOON", width=260),
            prop("fantasy_wall_chart", 528, 266, 140, 86),
            prop("hill_guild_cloud_jar", 717, g - 56, 44, 64),
            furniture("thimble_desk", 703, 112, g - 56),
            prop("hill_guild_register", 764, g - 56, 46, 20),
            *[part for i, x in enumerate((388, 542)) for part in (
                furniture(f"school_table_{i}", x, 97, g - 34),
                prop("port_tavern_stool", x - 32, g, 29, 20, name=f"school_seat_{i}"),
                prop("hill_guild_register", x + 29, g - 34, 37, 16, name=f"school_book_{i}"),
            )],
            lamp("school_lesson_light", 620, 210),
        ]
    if key == "hobford_tailor_home":
        return [
            *sleeping_loft("tailor", ("purl", "bobbin")), *hearth(key, 546, 144),
            prop("fantasy_wall_chart", 116, 173, 116, 72),
            prop("fantasy_textile_rack", 155, g, 108, 76),
            prop("fantasy_wall_textile", 407, 220, 87, 103),
            furniture("tailor_table", 378, 118, g - 42),
            prop("ceramic_water_pitcher", 398, g - 42, 23, 26),
            prop("port_tavern_stool", 500, g, 32, 26),
            entity("DebugLabel", 450, g - 1, 1, 1, name="tailor_hearth", text=""),
            lamp("tailor_fire", 608, 296),
        ]
    if key == "hobford_practice_yard":
        return [
            *sleeping_loft("fencer", ("jean_claude",)),
            prop("hill_guild_coat_stand", 160, g, 52, 86),
            furniture("fencer_table", 301, 127, g - 44),
            prop("hill_guild_helmet_display", 346, g - 44, 53, 52),
            prop("fantasy_trade_tool_rack", 292, 208, 142, 67),
            *wall_slate("practice_code", 646, 168, "GUARD. STEP. STRIKE.", width=260),
            prop("hill_guild_banner_red", 796, 286, 37, 106, flip_y=True),
            entity("EnemySpawn", 688, g - 56, 34, 56, name="practice_yard_bag",
                   brain="sandbag_infinite", character_id="practice_sandbag", respawn="OnRoomReenter"),
            lamp("practice_lamp", 640, 250),
        ]
    if key == "millstream_goose_cottage":
        return [
            *hearth(key, 532, 145),
            bed("goose_bed", 164, g, 108, quilt=1),
            furniture("goose_games_table", 337, 114, g - 40),
            prop("hill_guild_tankard", 352, g - 40, 24, 25),
            prop("hill_draughts_board", 375, g - 40, 71, 21),
            *[prop("port_tavern_stool", x, g, 31, 24) for x in (300, 464)],
            prop("hill_pond_rod", 339, 230, 156, 60),
            entity("DebugLabel", 390, g - 1, 1, 1, name="goose_kitchen", text=""),
            lamp("goose_fire", 606, 300),
        ]
    if key == "hobford_rented_home":
        return [
            *sleeping_loft("rented", ("agnes",)), *hearth(key, 573, w=144),
            furniture("rented_home_table", 314, 108, g - 38),
            prop("port_tavern_stool", 286, g, 28, 20),
            prop("ceramic_wide_bowl", 335, g - 38, 28, 12),
            prop("ceramic_lidded_crock", 369, g - 38, 25, 29),
            bed("kit_bed", 437, g, quilt=1),
            prop("fantasy_wall_textile", 455, 218, 57, 67),
            furnishing("rented_home_urn", "ceramic_storage_urn", 222, 35, 42),
            entity("DebugLabel", 390, g - 1, 1, 1, name="kit_home_arrival", text=""),
            entity("DebugLabel", 358, g - 1, 1, 1, name="rented_home_table_place", text=""),
            lamp("rented_home_hearth_light", 649, 300),
        ]
    if key == "hobford_mayor_home":
        return [
            *sleeping_loft("mayor", ("widdershins",)), *hearth(key, 486, w=138),
            furniture("mayor_kitchen_table", 293, 105, g - 28),
            prop("ceramic_water_pitcher", 317, g - 28, 26, 29),
            prop("hill_guild_coat_stand", 417, g, 41, 69),
            prop("fantasy_wall_textile", 372, 214, 57, 67),
            furnishing("mayor_home_crock", "ceramic_lidded_crock", 650, 36, 37),
            entity("DebugLabel", 270, g - 1, 1, 1, name="mayor_home_arrival", text=""),
            entity("DebugLabel", 352, g - 1, 1, 1, name="mayor_kitchen", text=""),
            lamp("mayor_hearth_light", 555, 303),
        ]
    if key == "hobford_town_office":
        return [
            furniture("town_office_desk", 505, 155, g - 20),
            prop("hill_guild_register", 537, g - 20, 46, 17, name="the town register"),
            prop("fantasy_wall_chart", 323, 206, 104, 64),
            prop("hill_guild_coat_stand", 244, g, 55, 92, name="the mayor's coat stand"),
            furnishing("town_office_jar", "ceramic_green_stoneware_jar", 690, 36, 39),
            *wall_slate("town_office_hours", 530, 62, "OFFICE HOURS: 9 TO NOON."),
            entity("DebugLabel", 440, g - 1, 1, 1, name="town_office_arrival", text=""),
            entity("DebugLabel", 570, g - 1, 1, 1, name="mayor_office_desk", text=""),
            lamp("town_office_desk_light", 610, 282),
        ]
    if key == "hobford_forge_home":
        return [
            *sleeping_loft("household", ("flint", "ruby", "temper")),
            # Anvil is old. His bed is by the fire, not up in the loft.
            bed("anvil_bed", 160, g, 88, quilt=2),
            bed("prudence_bed", 252, g, 88, quilt=0),
            *hearth(key, 578, w=142),
            furniture("forge_family_table", 373, 125, g - 43),
            prop("fantasy_trade_tool_rack", 411, 180, 144, 68, name="Temper's spare tools"),
            prop("ceramic_water_pitcher", 397, g - 43, 24, 29),
            prop("port_tavern_stool", 348, g, 31, 24),
            prop("port_tavern_stool", 505, g, 31, 24),
            entity("DebugLabel", 272, g - 1, 1, 1, name="forge_home_arrival", text=""),
            entity("DebugLabel", 428, g - 1, 1, 1, name="forge_family_table_place", text=""),
            lamp("forge_home_hearth_light", 656, 302),
        ]
    if key == "hobford_cottage":
        table = g - 48
        return [
            *hearth(key, 615),
            prop("fantasy_wall_textile", 485, 218, 69, 81),
            furniture("cottage_table", 294, 126, table),
            prop("port_tavern_stool", 260, g, 32, 38),
            furnishing("cottage_blue_bowl", "ceramic_wide_bowl", 347, 34, 19, table),
            prop("hill_guild_coat_stand", 192, g, 55, 92),
            furnishing("cottage_flour_crock", "ceramic_lidded_crock", 516, 36, 37),
            resident("gnome", "fantasy_hobford_gnome", "Talk to the gnome", 473, h=40, w=28),
            lamp("cottage_fire", 694, 304),
        ]
    if key == "hobford_gate_goods":
        shelf = g - 48
        return [
            *hearth(key, 746, w=110),
            *wall_slate("jeweler_trade", 268, 177, "PRUDENCE  ·  JEWELRY", width=180),
            furniture("prudence_bench", 175, 184, g - 44),
            prop("eureka_patent_lamp", 183, g - 44, 34, 63),
            prop("hill_goldsmith_display", 225, g - 44, 78, 48),
            prop("ceramic_wide_bowl", 312, g - 44, 36, 15),
            lamp("jeweler_light", 220, g - 82),
            prop("fantasy_trade_tool_rack", 594, 226, 144, 68),
            *framed_walk("battery_shelf", 400, shelf, 176),
            prop("hill_battery_crate", 430, shelf, 32, 32),
            prop("hill_oil_crate", 515, shelf, 32, 32),
            prop("hill_battery_crate", 592, g, 44, 44),
            prop("hill_oil_crate", 634, g, 37, 37),
            furnishing("gate_goods_oil_jug", "ceramic_water_pitcher", 361, 33, 43),
            entity("DebugLabel", 654, g - 1, 1, 1, name="temper_trade_counter", text=""),
            entity("DebugLabel", 780, g - 1, 1, 1, name="temper_hearth", text=""),
            entity("DebugLabel", 575, g - 1, 1, 1, name="temper_shelf", text=""),
            resident("dwarf_smith", "fantasy_goods_smith", "Talk to Temper", 716, w=39, h=53,
                     brain="walks_to_town"),
            front("hobford_forge_home", 883, g),
            *wall_slate("forge_home_notice", 881, 215, "PRIVATE", width=96),
            lamp("smith_fire", 826, 301),
        ]
    if key in ("hobford_plough", "brackenford_inn"):
        is_plough = key == "hobford_plough"
        table = g - 46
        bar = g - 36
        hearth_x = 889 if is_plough else 985
        table_x = 283 if is_plough else 327
        stool_height = 24 if is_plough else 38
        rooms = [
            *hearth(key, hearth_x, 156 if is_plough else 115, 172 if is_plough else 126),
            # The Plough's bar begins where the party's stools end.
            furniture(f"{key}_bar", *((728, 104) if is_plough else (667, 163)), bar, counter=True),
            furniture(f"{key}_table", table_x, 118, table),
            prop("port_tavern_stool", table_x - 30, g, 31, stool_height,
                 name="inn_common_stool_left" if is_plough else None, structure=is_plough),
            prop("port_tavern_stool", table_x + 120, g, 31, stool_height,
                 name="inn_common_stool_right" if is_plough else None, structure=is_plough),
            prop("port_tavern_meal", table_x + 24, table, 65, 19),
            furnishing(f"{key}_cask", "moor_inn_cask", 839, 43, 43),
            furnishing(f"{key}_beer_mug", "port_tavern_mug", 734 if is_plough else 690, 19, 20, bar),
            lamp(f"{key}_fire", hearth_x + (78 if is_plough else 57), 303),
        ]
        if is_plough:
            return rooms + [
                *music_loft(),
                prop("hill_guild_banner_red", 1051, 229, 38, 104, flip_y=True),
                entity("DebugLabel", table_x - 65, g - 1, 1, 1, name="inn_common_arrival", text=""),
                # Tallow tidies from the table's west end: the east end is where
                # Alice lodges (`alice_lodging`), and two speakers on one spot
                # give the press to whichever is nearer its reach.
                entity("DebugLabel", table_x + 12, g - 1, 1, 1, name="inn_common_table_work", text=""),
                entity("DebugLabel", 800, g - 1, 1, 1, name="inn_counter_service", text=""),
                entity("DebugLabel", 640, g - 1, 1, 1, name="inn_bar_end", text=""),
                resident("npc_valley_innkeeper", "valley_innkeeper", "Talk to Mrs. Tallow", 800,
                         brain="keeps_to_its_tasks"),
                furniture("inn_party_table", 486, 170, g - 29),
                prop("ceramic_wide_bowl", 580, g - 29, 24, 11),
                prop("port_tavern_mug", 541, g - 29, 12, 12),
                prop("port_tavern_meal", 554, g - 29, 25, 12, name="inn_party_serving_board"),
                *[prop("ceramic_wide_bowl", x, g - 29, 20, 9, name=f"inn_party_bowl_{i}")
                  for i, x in enumerate((493, 518, 611), start=1)],
                *inn_seat("one", 467),
                *inn_seat("two", 516),
                *inn_seat("three", 565),
                *inn_seat("four", 616),
                *inn_seat("five", 665),
                *inn_seat("guest", 710),
                # The adventurers meet at the table during the day and in the evening.
                *inn_adventurer("one", "npc_fantasy_knight", "fantasy_knight", "Talk to Sir Cumference", 930),
                *inn_adventurer("two", "npc_hobford_caper", "hobford_caper", "Talk to Caper", 232, h=48),
                *inn_adventurer("three", "npc_hobford_duckworth", "hobford_duckworth", "Talk to Duckworth", 700, w=36, h=58),
                *inn_adventurer("four", "npc_hobford_cricket", "hobford_cricket", "Talk to Cricket", 874),
                *inn_adventurer("five", "npc_hobford_jean_claude", "hobford_jean_claude", "Talk to Jean-Claude", 1004),
                resident("dwarf_wayfarer", "fantasy_plough_visitor", "Talk to the wayfarer", 337, h=51),
                # The cartographers lodge here. Their journeys end at these places.
                entity("DebugLabel", 386, FLOOR - 24, 1, 1, name="alice_lodging", text=""),
                # Where Bob comes back to, beside her, after the Barrows.
                entity("DebugLabel", 440, FLOOR - 24, 1, 1, name="bob_lodging", text=""),
                furniture("cartographers_writing_table", 130, 80, g - 42),
                prop("hill_guild_register", 158, g - 42, 35, 16, name="survey notebook"),
                prop("hill_battery_crate", 919, g, 34, 34, name="survey instrument case"),
                entity("DebugLabel", 182, g - 24, 1, 1, name="alice_report_place", text=""),
                entity("DebugLabel", 941, g - 24, 1, 1, name="bob_packing_place", text=""),
            ]
        return rooms + [
            threshold("alder_cellar_entry", "Down to the watch cellar", 216, g,
                      "brackenford_inn_cellar", "alder_cellar_return", "hobford_iron"),
            resident("dwarf_guard", "alder_watch_warden", "Talk to the watch warden",
                     640, g, h=51, brain="stand_still"),
            prop("fantasy_wall_textile", 883, 169, 57, 67),
            resident("dwarf_innkeeper", "fantasy_alder_innkeeper", "Talk to the innkeeper",
                     910, h=51, brain="walks_to_town"),
            *[entity("DebugLabel", x, g - 1, 1, 1, name=mark, text="", category="Custom")
              for x, mark in ((400, "fantasy_cooper_evening"), (470, "gnome_tinker_evening"),
                              (540, "fantasy_broker_evening"), (610, "gnome_forager_evening"),
                              (910, "dwarf_innkeeper_post"), (1000, "dwarf_innkeeper_round"))],
            *framed_walk("alder_stair_foot", 480, g - 48, 112),
            *framed_walk("alder_stair_head", 576, g - 96, 112),
            *framed_walk("alder_loft_floor", 656, INN_LOFT, 416),
            furniture("alder_washstand", 895, 107, INN_LOFT - 46, floor=INN_LOFT),
            furnishing("alder_upstairs_pitcher", "ceramic_water_pitcher", 920, 28, 38, INN_LOFT - 46),
            threshold("brackenford_inn_balcony_out", "Out onto the inn balcony", 795, INN_LOFT,
                      "fantasy_brackenford", "brackenford_inn_balcony", "hobford_red"),
        ]
    if key == "hobford_weather_house":
        desk = g - 44
        return [
            furniture("weather_observation_desk", 456, 242, desk),
            prop("eureka_patent_lamp", 471, desk, 34, 63),
            prop("fantasy_weather_dial", 533, desk, 86, 72),
            prop("hill_guild_register", 634, desk, 52, 24),
            furnishing("weather_house_jar", "hill_guild_cloud_jar", 306, 34, 46),
            resident("npc_valley_wizard", "valley_wizard", "Talk to the wizard", 731),
            *wall_slate("weather_house_record", 609, 124, "RAIN ON THE DIAL COUNTS AS DATA."),
            lamp("weather_desk_lamp", 485, 247),
        ]
    if key == "hobford_guild_reception":
        desk = g - 36
        return [
            prop("hill_guild_banner_blue", 278, 243, 41, 112, flip_y=True),
            prop("hill_guild_banner_red", 795, 243, 41, 112, flip_y=True),
            furniture("guild_intake_counter", 435, 237, desk, counter=True),
            prop("hill_guild_register", 516, desk, 59, 27), prop("hill_guild_coat_stand", 711, g, 61, 102),
            furnishing("guild_entry_jug", "ceramic_water_pitcher", 380, 35, 43),
            resident("dwarf_guard", "fantasy_guild_clerk", "Talk to the guild clerk", 648, w=40, h=54),
            *wall_slate("guild_office_notice", 571, 157, "TROPHIES ABOVE. SIGN THE BOOK."),
        ]
    if key == "hobford_watch_house":
        loft = g - 160
        return [
            prop("fantasy_wall_chart", 714, 154, 128, 79),
            *framed_walk("watch_step", 288, g - 48, 128),
            *framed_walk("watch_quarter_landing", 416, g - 96, 128),
            *framed_walk("watch_map_floor", 528, loft, 352),
            furniture("watch_log_table", 714, 101, loft - 36, floor=loft),
            prop("hill_guild_register", 743, loft - 36, 43, 19),
            prop("castle_kitchen_sacks", 662, g, 53, 39),
            furnishing("watch_emergency_urn", "ceramic_storage_urn", 219, 35, 42),
            entity("PickupSpawn", 830, loft - 24, 24, 24, name="the watch's spare oil", kind="health:2"),
            resident("dwarf_miner", "fantasy_watch_warden", "Talk to the watch warden", 687, loft, h=46),
            lamp("watch_house_lamp", 734, 144),
        ]
    if key == "millstream_mill":
        loft = g - 112
        return [
            prop("fantasy_millstones", 786, g, 285, 195),
            *framed_walk("flour_step", 384, g - 48, 128),
            *framed_walk("flour_loft", 480, loft, 320),
            *framed_walk("mill_sleeping_gallery", 64, loft, 320),
            bed("rusk_bed", 92, loft, 108, quilt=1),
            bed("pip_bed", 218, loft, 88, quilt=0),
            furniture("mill_puzzle_table", 178, 114, g - 36),
            prop("history_star_compass", 196, g - 36, 42, 30),
            prop("hill_guild_register", 244, g - 36, 34, 16),
            entity("DebugLabel", 236, g - 1, 1, 1, name="mill_kitchen", text=""),
            prop("hill_mill_flour_sack", 527, loft, 36, 41),
            prop("hill_mill_flour_sack", 575, loft, 36, 41),
            prop("castle_kitchen_sacks", 903, g, 61, 44),
            furnishing("mill_empty_flour_jar", "ceramic_storage_urn", 301, 35, 42),
            resident("dwarf_miner", "fantasy_mill_helper", "Talk to the millhand", 570),
            lamp("mill_work_lamp", 677, 167),
        ]
    if key == "meadow_bothy":
        loft = g - 128
        table = g - 38
        return [
            *hearth(key, 578, 154, 170),
            *framed_walk("bothy_loft", 32, loft, 384),
            *framed_walk("bothy_step", 416, g - 64, 80),
            *[bed(f"bothy_bed_{i}", x, loft, quilt=i)
              for i, x in enumerate((58, 174, 290))],
            prop("fantasy_textile_rack", 159, g, 103, 75),
            furniture("bothy_table", 296, 100, table),
            prop("port_tavern_meal", 315, table, 59, 17),
            prop("port_tavern_stool", 264, g, 30, 22),
            furnishing("bothy_lidded_crock", "ceramic_lidded_crock", 438, 38, 37),
            # Mutton comes home here in the evening (shepherd_day); he is
            # placed once, on the meadow, so there is one of him.
            entity("DebugLabel", 539, g - 1, 1, 1, name="bothy_hearth", text=""),
            lamp("bothy_fire", 655, 300),
        ]
    if key == "clearing_barracks":
        table = g - 42
        return [
            # Three double bunks: a bed for each of the six names on the roster.
            *[prop("ga_bunk", x, g, 120, 104, name=f"barracks_bunk_{n}", structure=True) for n, x in enumerate((172, 304, 436))],
            prop("ga_lockers", 574, g, 96, 96, structure=True),
            prop("ga_roster", 570, g - 128, 104, 72, name="the duty roster"),
            furniture("barracks_table", 704, 132, table),
            prop("port_tavern_stool", 676, g, 30, 22), prop("port_tavern_stool", 836, g, 30, 22),
            prop("port_tavern_meal", 738, table, 59, 17),
            prop("ceramic_water_pitcher", 804, table, 24, 29),
            *hearth(key, 872, w=112),
            prop("ga_radio_desk", 1000, g, 128, 84, name="the field radio", structure=True),
            resident("npc_authority_soldier", "outpost_off_duty", "Talk to the trooper", 690, w=34, h=52),
            lamp("barracks_stove_light", 928, 300), lamp("barracks_bunk_light", 360, 180), lamp("barracks_radio_light", 1050, 250),
        ]
    if key == "clearing_gate_office":
        desk = g - 36
        return [
            furniture("gate_office_counter", 420, 222, desk, counter=True),
            prop("hill_guild_register", 483, desk, 61, 28),
            prop("fantasy_wall_chart", 669, 221, 154, 95),
            prop("hill_oil_crate", 778, g, 45, 45),
            prop("hill_battery_crate", 825, g, 42, 42),
            furnishing("office_green_jar", "ceramic_green_stoneware_jar", 221, 36, 39),
            resident("dwarf_guard", "fantasy_customs_clerk", "Talk to the freight clerk", 596, w=38, h=55),
        ]
    if key == "brackenford_cottage":
        counter = g - 36
        return [
            prop("fantasy_textile_rack", 351, g, 177, 116),
            furniture("nell_sales_counter", 608, 203, counter, counter=True),
            furnishing("outfitter_herb_flask", "fracture_glass_flask", 661, 28, 44, counter),
            resident("npc_fantasy_broker", "fantasy_broker", "Talk to Nell", 760),
            resident("gnome_forager", "fantasy_forager_gnome", "Talk to the forager", 542, w=28, h=38),
        ]
    if key == "brackenford_cooperage":
        bench = g - 48
        return [
            prop("fantasy_cooper_tool_rack", 671, 225, 144, 68),
            ledge("cooperage_hoop_shelf", 480, bench, 160),
            furniture("cooperage_bench", 480, 160, bench),
            furnishing("cooperage_oak_barrel", "fracture_stave_barrel", 520, 42, 49, bench),
            prop("fantasy_cooper_hoops", 580, bench, 48, 36),
            furniture("cooperage_cask_stand", 748, 121, bench),
            prop("moor_inn_cask", 783, bench, 41, 41),
            furnishing("cooperage_ash_barrel", "moor_inn_cask", 896, 52, 49),
            resident("npc_fantasy_cooper", "fantasy_cooper", "Talk to Tom", 653),
            resident("gnome_tinker", "fantasy_tinker_gnome", "Talk to the tinker", 386, w=28, h=42),
            lamp("cooperage_bench_light", 775, 244),
        ]
    raise ValueError(key)


def back_wall(key, width, floor, ceiling):
    """The bays of the back wall: an open bay at each window, and plain bays
    of about 192 between them."""
    look = "ga_interior" if key in GA_WALLS else "fantasy_interior"
    sage = "_sage" if key in SAGE_WALLS else ""
    bays, left = [], WALL
    for middle in (*WINDOWS.get(key, ()), None):
        right = width - WALL if middle is None else middle - WINDOW_BAY // 2
        if right > left:
            n = max(1, round((right - left) / 192))
            edges = [left + round(i * (right - left) / n) for i in range(n + 1)]
            bays += [(f"{look}_bay{sage}", a, b) for a, b in zip(edges, edges[1:])]
        if middle is not None:
            high = "_high" if (key, middle) in HIGH_WINDOWS else ""
            bays.append((f"{look}_window_bay{sage}{high}", right, right + WINDOW_BAY))
            left = right + WINDOW_BAY
    # The wall is behind the play, so the view shows a little past its edges:
    # it goes on behind the ceiling and the side walls.
    first, last = 0, len(bays) - 1
    return [prop(kind, a - (WALL if i == first else 0), floor + 4,
                 b - a + WALL * ((i == first) + (i == last)), floor - ceiling + 16, structure=True, name=f"wall_bay_{i}")
            for i, (kind, a, b) in enumerate(bays)]


def build_house(key, generator):
    street, title, skin, width = HOUSES[key]
    n = list(HOUSES).index(key)
    # Put interiors in rows north of the outdoor map.
    new_houses = ("hobford_rented_home", "hobford_mayor_home", "hobford_town_office", "hobford_forge_home",
                  "hobford_schoolhouse", "hobford_tailor_home", "hobford_practice_yard", "millstream_goose_cottage",
                  "clearing_barracks")
    if key == "slatewater_bunkhouse":
        at = (31104, 64)
    elif key == "sedgemoot_longhouse":
        at = (32000, 64)
    elif key in new_houses:
        at = (31104 + new_houses.index(key) * 896, 512)
    else:
        at = (12400 + (n % 4) * 1280, 512 + (n // 4) * 480)
    g, ceiling = FLOOR, LOW_CEILINGS.get(key, CEILING)
    e = [
        solid("ceiling", 0, 0, width, ceiling),
        solid("floor", 0, g, width, HEIGHT - g),
        solid("west_wall", 0, ceiling, WALL, g - ceiling),
        solid("east_wall", width - WALL, ceiling, WALL, g - ceiling),
        *back_wall(key, width, g, ceiling),
        threshold(f"{key}_return", "Back to Gate Goods" if key == "hobford_forge_home" else "Out to the street",
                  112, g, street, f"{key}_entry", skin),
        *stock(key),
        start(key, 157, g),
    ]
    map_path = "Brackenford" if street.startswith("fantasy_") else "Hobford"
    identities = ('\n    entity_identity_fields: {"NpcSpawn": "character_id", "DebugLabel": "name", "Prop": "name"},'
                  if key == "hobford_plough" else "")
    return key, room(key, e, at=at, size=(width, HEIGHT), biome="barrow_vault",
                     music="doves_of_the_commons", bg="#342721", title=title, parallax_theme="fantasy_timber_interior",
                     generator=generator, backdrop=OUTSIDE[street] if key in WINDOWS else None, extra=f'\n    darkness: 20,\n    ambient: "#51433d",\n    map_path: "{map_path}",{identities}')


def watch_cellar(generator):
    """The Alder Arms keeps the watch below the common room."""
    key, width, g = "brackenford_inn_cellar", 896, FLOOR
    parts = [
        solid("ceiling", 0, 0, width, CEILING),
        solid("floor", 0, g, width, HEIGHT - g),
        solid("west_wall", 0, CEILING, WALL, g - CEILING),
        solid("east_wall", width - WALL, CEILING, WALL, g - CEILING),
        *back_wall(key, width, g, CEILING),
        threshold("alder_cellar_return", "Up to the common room", 112, g,
                  "brackenford_inn", "alder_cellar_entry", "hobford_iron"),
        prop("moor_inn_cask", 48, g, 43, 43),
        prop("moor_inn_cask", 190, g, 43, 43),
        prop("port_tavern_stool", 325, g, 31, 38),
        resident("dwarf_guard", "alder_old_watch", "Talk to Old Watch",
                 305, g, h=51, brain="stand_still"),
        solid("cell_header", 448, CEILING, 32, g - 144 - CEILING),
        prop("temple_gate_iron", 448, g - 144, 32, g - 144 - CEILING, name="raised bars"),
        prop("ranger_station_cot", 694, g, 142, 48, name="watch cot"),
        entity("Switch", 694, g - 48, 142, 48, id="alder_cot", name="watch cot",
               prop="watch cot", prompt="Rest on the cot", dialogue_id="law_alder_cot"),
        lamp("cellar_lantern", 545, 183),
        sign("cellar_notice", 230, 186, "PLEASE SHUT THE GATE", 270),
        start(key, 622, g),
    ]
    return key, room(key, parts, at=(39680, 512), size=(width, HEIGHT), biome="barrow_vault",
                     music="doves_of_the_commons", bg="#342721", title="Alder Arms Cellar",
                     parallax_theme="fantasy_timber_interior", generator=generator,
                     extra='\n    darkness: 36,\n    ambient: "#51433d",\n    map_path: "Brackenford",')
