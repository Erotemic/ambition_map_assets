"""The houses of Hobford, the hill road, and Brackenford."""
from district_kit import WALL, breakable_prop, entity, ledge, room, sign, solid, start, supports


HOUSES = {
    "hobford_cottage": ("intro_hobford", "Gnome's Cottage", "hobford", 832),
    "hobford_gate_goods": ("intro_hobford", "Gate Goods", "hobford_iron", 960),
    "hobford_plough": ("intro_hobford", "The Plough", "hobford_red", 1120),
    "hobford_weather_house": ("intro_hobford", "The Weather House", "hobford_blue", 896),
    "hobford_guild_reception": ("intro_hobford", "The Guild Office", "hobford_iron", 960),
    "hobford_watch_house": ("intro_hobford", "Hobford Watch House", "hobford_iron", 960),
    "millstream_mill": ("intro_millstream", "The Mill", "hobford_iron", 1120),
    "meadow_bothy": ("intro_high_meadow", "The Shepherd's Bothy", "hobford", 800),
    "clearing_gate_office": ("intro_gate_clearing", "Hobford Gate Office", "hobford_iron", 960),
    "brackenford_cottage": ("fantasy_brackenford", "Nell's Outfitter", "hobford_blue", 896),
    "brackenford_inn": ("fantasy_brackenford", "The Alder Arms", "hobford_red", 1152),
    "brackenford_cooperage": ("fantasy_brackenford", "The Cooperage", "hobford_iron", 1024),
}

FLOOR, CEILING, HEIGHT = 352, 48, 432
INN_LOFT = 224


def threshold(zone, name, center, floor, target, arrival, skin, height=80):
    """Place the passage and its hinged leaf in the same opening."""
    return entity("LoadingZone", center - 22, floor - height, 44, height,
                  id=zone, name=name, activation="Door", target_room=target,
                  target_zone=arrival, bidirectional=True, presentation="SceneLabel", door_skin=skin)


def front(key, center, floor, *, height=80):
    _, title, skin, _ = HOUSES[key]
    return threshold(f"{key}_entry", f"Into {title}", center, floor, key,
                     f"{key}_return", skin, height)


def prop(look, x, bottom, w, h, *, name=None):
    return entity("Prop", x, bottom - h, w, h, name=name or look, kind=look)


def resident(character, dialogue, name, x, floor=FLOOR, *, w=32, h=52, roam=False):
    return entity("NpcSpawn", x - w // 2, floor - h, w, h, character_id=character,
                  dialogue_id=dialogue, prompt=name, brain_override="townsfolk_roam" if roam else "stand_still")


def furnishing(key, look, x, w, h, floor=FLOOR, *, hp=1):
    return breakable_prop(key, look, x, floor, w, h, max_hp=float(hp), respawn="OnRoomReload")


def lamp(key, x, y):
    return entity("LightSource", x - 16, y - 16, 32, 32, name=key,
                  radius=230, color="#ffc981", intensity=0.74)


def paned_window(x, sill=228):
    return prop("fantasy_interior_window", x, sill, 92, 116)


def dry_shelf(key, x, floor, w):
    return [ledge(key, x, floor, w), supports(x, floor, w, FLOOR - floor, rails=False),
            prop("fantasy_joinery_walk", x, floor + 18, w, 18, name=f"{key}_deck")]


def stock(key):
    g = FLOOR
    if key == "hobford_cottage":
        return [
            paned_window(276), prop("fantasy_cottage_hearth", 615, g, 156, 171),
            prop("castle_kitchen_table", 289, g, 142, 58),
            prop("port_tavern_stool", 260, g, 32, 38),
            furnishing("cottage_blue_bowl", "ceramic_wide_bowl", 348, 34, 19, g - 58),
            furnishing("cottage_flour_crock", "ceramic_lidded_crock", 516, 36, 37),
            resident("gnome", "fantasy_hobford_gnome", "Talk to the gnome", 473, h=40, w=28),
            lamp("cottage_fire", 694, 304),
        ]
    if key == "hobford_gate_goods":
        return [
            prop("fantasy_cottage_hearth", 746, g, 160, 175),
            prop("fantasy_shop_parts", 335, g, 328, 173),
            *dry_shelf("battery_shelf", 427, g - 48, 160),
            prop("hill_battery_crate", 438, g - 48, 32, 32),
            prop("hill_oil_crate", 517, g - 48, 32, 32),
            prop("hill_mill_flour_sack", 688, g, 27, 35),
            furnishing("gate_goods_oil_jug", "ceramic_water_pitcher", 274, 33, 43),
            resident("dwarf_smith", "fantasy_goods_smith", "Talk to the smith", 716, w=39, h=53),
            lamp("smith_fire", 826, 301),
        ]
    if key in ("hobford_plough", "brackenford_inn"):
        rooms = [
            paned_window(231), paned_window(582, 192),
            prop("fantasy_cottage_hearth", 889, g, 166, 186),
            prop("port_tavern_counter", 666, g, 176, 68),
            prop("port_tavern_table", 326, g, 126, 57),
            prop("port_tavern_stool", 297, g, 31, 38),
            prop("port_tavern_stool", 447, g, 31, 38),
            prop("port_tavern_meal", 351, g - 56, 65, 22),
            furnishing(f"{key}_cask", "moor_inn_cask", 820, 43, 43),
            furnishing(f"{key}_beer_mug", "port_tavern_mug", 676, 19, 20, g - 68),
            lamp(f"{key}_fire", 972, 303),
        ]
        if key == "hobford_plough":
            return rooms + [
                resident("npc_valley_innkeeper", "valley_innkeeper", "Talk to the innkeeper", 806),
                resident("dwarf_wayfarer", "fantasy_plough_visitor", "Talk to the wayfarer", 531, h=51),
            ]
        return rooms + [
            resident("dwarf_innkeeper", "fantasy_alder_innkeeper", "Talk to the innkeeper", 866, h=51),
            *dry_shelf("alder_stair_foot", 478, g - 48, 112),
            *dry_shelf("alder_stair_head", 568, g - 96, 106),
            *dry_shelf("alder_loft_floor", 654, INN_LOFT, 407),
            prop("fantasy_shop_parts", 851, INN_LOFT, 205, 105),
            furnishing("alder_upstairs_pitcher", "ceramic_water_pitcher", 920, 28, 38, INN_LOFT),
            threshold("brackenford_inn_balcony_out", "Out onto the inn balcony", 795, INN_LOFT,
                      "fantasy_brackenford", "brackenford_inn_balcony", "hobford_red", 72),
        ]
    if key == "hobford_weather_house":
        return [
            paned_window(361, 209), prop("fantasy_shop_parts", 438, g, 293, 162),
            prop("eureka_patent_lamp", 484, g - 61, 34, 63),
            prop("hill_guild_register", 638, g - 60, 52, 30),
            furnishing("weather_house_jar", "hill_guild_cloud_jar", 306, 34, 46),
            resident("npc_valley_wizard", "valley_wizard", "Talk to the wizard", 731),
            sign("weather_house_record", 466, 152, "RAIN ON THE DIAL COUNTS AS DATA.", 336),
        ]
    if key == "hobford_guild_reception":
        return [
            paned_window(402), prop("hill_guild_counter", 435, g, 237, 62),
            prop("hill_guild_register", 516, g - 61, 59, 30), prop("hill_guild_coat_stand", 734, g, 60, 112),
            furnishing("guild_entry_jug", "ceramic_water_pitcher", 380, 35, 43),
            resident("dwarf_guard", "fantasy_guild_clerk", "Talk to the guild clerk", 648, w=40, h=54),
            sign("guild_office_notice", 290, 111, "TROPHIES UPSTAIRS. SIGN THE BOOK HERE.", 415),
        ]
    if key == "hobford_watch_house":
        return [
            paned_window(619, 158), *dry_shelf("watch_step", 295, g - 48, 112),
            *dry_shelf("watch_quarter_landing", 416, g - 96, 132), *dry_shelf("watch_map_floor", 526, g - 148, 351),
            prop("fantasy_shop_parts", 609, g - 148, 232, 100),
            furnishing("watch_emergency_urn", "ceramic_storage_urn", 219, 35, 42),
            entity("PickupSpawn", 807, g - 174, 24, 24, name="the watch's spare oil", kind="health:2"),
            resident("dwarf_miner", "fantasy_watch_warden", "Talk to the watch warden", 754, g - 148, h=46),
            lamp("watch_house_lamp", 789, 140),
        ]
    if key == "millstream_mill":
        return [
            paned_window(270, 190), prop("fantasy_millstones", 624, g, 360, 246),
            *dry_shelf("flour_step", 379, g - 48, 126), *dry_shelf("flour_loft", 480, g - 104, 326),
            prop("hill_mill_flour_sack", 527, g - 104, 36, 41),
            prop("hill_mill_flour_sack", 575, g - 104, 36, 41),
            furnishing("mill_empty_flour_jar", "ceramic_storage_urn", 301, 35, 42),
            resident("dwarf_miner", "fantasy_mill_helper", "Talk to the millhand", 570),
            lamp("mill_work_lamp", 677, 167),
        ]
    if key == "meadow_bothy":
        return [
            paned_window(320, 225), prop("fantasy_cottage_hearth", 578, g, 154, 167),
            prop("port_tavern_stool", 496, g, 31, 38),
            furnishing("bothy_lidded_crock", "ceramic_lidded_crock", 223, 38, 37),
            prop("fantasy_shop_parts", 376, g, 121, 84),
            resident("npc_valley_shepherd", "fantasy_bothy_shepherd", "Talk to the shepherd", 539),
            lamp("bothy_fire", 655, 300),
        ]
    if key == "clearing_gate_office":
        return [
            paned_window(367), prop("hill_guild_counter", 420, g, 222, 68),
            prop("hill_guild_register", 483, g - 68, 61, 33),
            prop("fantasy_shop_parts", 703, g, 193, 145),
            furnishing("office_green_jar", "ceramic_green_stoneware_jar", 221, 36, 39),
            resident("dwarf_guard", "fantasy_customs_clerk", "Talk to the freight clerk", 674, w=38, h=55),
        ]
    if key == "brackenford_cottage":
        return [
            paned_window(286), prop("fantasy_shop_parts", 285, g, 286, 154),
            prop("hill_guild_counter", 620, g, 203, 65),
            furnishing("outfitter_herb_flask", "fracture_glass_flask", 661, 28, 44, g - 64),
            resident("npc_fantasy_broker", "fantasy_broker", "Talk to Nell", 760),
            resident("gnome_forager", "fantasy_forager_gnome", "Talk to the forager", 542, w=28, h=38),
        ]
    if key == "brackenford_cooperage":
        return [
            paned_window(356), prop("fantasy_shop_parts", 630, g, 292, 151),
            *dry_shelf("cooperage_hoop_shelf", 489, g - 56, 160),
            furnishing("cooperage_oak_barrel", "fracture_stave_barrel", 520, 42, 49, g - 56),
            furnishing("cooperage_ash_barrel", "moor_inn_cask", 896, 52, 49),
            resident("npc_fantasy_cooper", "fantasy_cooper", "Talk to Tom", 653),
            resident("gnome_tinker", "fantasy_tinker_gnome", "Talk to the tinker", 386, w=28, h=42),
            lamp("cooperage_bench_light", 775, 244),
        ]
    raise ValueError(key)


def build_house(key, generator):
    street, title, skin, width = HOUSES[key]
    n = list(HOUSES).index(key)
    # Put interiors in rows north of the outdoor map.
    at = (12400 + (n % 4) * 1280, 512 + (n // 4) * 480)
    g = FLOOR
    e = [
        solid("ceiling", 0, 0, width, CEILING),
        solid("floor", 0, g, width, HEIGHT - g),
        solid("west_wall", 0, CEILING, WALL, g - CEILING),
        solid("east_wall", width - WALL, CEILING, WALL, g - CEILING),
        *[prop("fantasy_interior_bay", x, g, min(192, width - WALL - x), g - CEILING,
               name=f"wall_bay_{x}") for x in range(WALL, width - WALL, 192)],
        threshold(f"{key}_return", "Out to the street", 112, g, street, f"{key}_entry", skin),
        *stock(key),
        start(key, 157, g),
    ]
    map_path = "Brackenford" if street.startswith("fantasy_") else "Hobford"
    return key, room(key, e, at=at, size=(width, HEIGHT), biome="barrow_vault",
                     music="doves_of_the_commons", bg="#342721", title=title,
                     generator=generator, extra=f'\n    darkness: 20,\n    ambient: "#51433d",\n    map_path: "{map_path}",')
