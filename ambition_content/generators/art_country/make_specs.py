#!/usr/bin/env python3
"""Write the country of the Art dimension: its towns and the roads between
them (`docs/planning/game/art-country.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/art_country/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/art_country/make_specs.py --apply  # and makes the rooms

Run it from the repository root. The older rooms of `art.ldtk` (the plaza, the
quarters and their buildings) are LDtk-owned. This script does not write them.

The map is a grid of rows, 1024 high. In each row the floor is 960 below the
top, so the floors of two neighbours meet. A tall room is 2 or 3 rows high and
has one floor for each row: it is how a road changes height. The exits at the
side are open from the top of the row, so a body can also fly from room to
room.

A building comes from `house`: the picture, and a clear one-way platform on
each of its awnings, balconies and cornices (`pieces.json`, which
`export_pieces.py` writes from the art).
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_art_country_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_ROOT / "specs"))

from district_kit import WALL, WORLDS, door, edge, entity, ledge, make_rooms, prop, room, run, sign, solid, start, supports  # noqa: E402
from town_kit import Town, chest, scaled, spot, unseen, words  # noqa: E402

WORLD = WORLDS / "art.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/art_country/make_specs.py"
TOWNS = Town(HERE / "pieces.json", "art_town", "art")
art, house, lives, beds, evenings = TOWNS.art, TOWNS.house, TOWNS.lives, TOWNS.beds, TOWNS.evenings

#: The world y of row 0, the height of a row, and the floor in a row.
TOP, ROW, G = 176, 1024, 960
#: A building stands high, so the view is wide and looks up from the street.
TOWN = dict(zoom=1.55, view_lift=150)
ROAD = dict(zoom=1.35, view_lift=60)
#: One jump of the robot with room to spare.
RISE = 64

#: Each room: its left side, its first row, its width and how many rows.
AT = {
    "art_ultramarine_roofs": (-1600, 0, 2800, 1),
    "art_chartreuse": (6800, 0, 2800, 1),
    "art_phthalo_shore": (-5200, 1, 2400, 3),
    "art_ultramarine_street": (-2800, 1, 2800, 1),
    "art_alabaster": (4800, 1, 2800, 1),
    "art_marble_canyon": (7600, 1, 1600, 2),
    "art_phthalo_lake": (-2800, 2, 2800, 1),
    "art_silver_mountains": (9200, 2, 2400, 2),
    "art_lawn_green": (-2800, 3, 2800, 1),
    "art_great_lawn": (0, 3, 2400, 2),
    "art_sad_purple": (6400, 3, 2800, 1),
    "art_yellow_orchard": (-2800, 4, 2800, 2),
    "art_press_row": (5200, 4, 2800, 1),
    "art_umber_road": (8000, 4, 2000, 2),
    "art_crimson_hills": (0, 5, 2800, 1),
    "art_crimson": (2800, 5, 2800, 1),
    "art_midnight_black": (5600, 5, 2400, 1),
    "art_umber": (10000, 5, 2400, 1),
    "art_sap_green_forest": (12400, 5, 2000, 2),
    "art_sap_green_deep": (9600, 6, 2800, 1),
}
#: The rooms inside the buildings. They are in the empty places of the map: a
#: row under it makes each town smaller on the map page.
INSIDE = {
    "art_ultramarine_cafe": (-5000, 400), "art_press_hall": (-1500, 6450), "art_sad_purple_clinic": (6300, 6450),
    "art_ultramarine_salon": (-6650, 400), "art_lawn_green_house": (-4450, 5396), "art_orchard_farmhouse": (-6100, 5396),
    "art_press_books": (5800, 7092), "art_crimson_stage": (3400, 7092), "art_chartreuse_factory": (9650, 366),
    "art_alabaster_cathedral": (9650, 1200), "art_umber_shop": (10050, 4560),
}
IN_W, IN_H, IN_G = 1600, 640, 576

CITY, LAWN, STONE, VIOLET, BRICK, LEAF = "art_city", "art_lawn", "art_marble", "art_violet", "art_crimson", "art_umber"
#: Each room's ground, what is behind it, its music, and the colour under all.
LOOK = {
    "art_ultramarine_roofs": (CITY, "art_country_capital", "artists_guild_chiaroscuro", "#8FA8E0"),
    "art_ultramarine_street": (CITY, "art_country_capital", "artists_guild_chiaroscuro", "#8FA8E0"),
    "art_phthalo_shore": (LAWN, "art_country_meadow", "a_possible_morning", "#9CC4E8"),
    "art_phthalo_lake": (LAWN, "art_country_lake", "between_objectives", "#6FA8D8"),
    "art_lawn_green": (LAWN, "art_country_meadow", "a_possible_morning", "#9CC4E8"),
    "art_great_lawn": (LAWN, "art_country_meadow", "a_possible_morning", "#9CC4E8"),
    "art_yellow_orchard": (LAWN, "art_country_orchard", "a_possible_morning", "#E0B070"),
    "art_chartreuse": ("art_resonance", "art_country_music", "everything_is_fine_please_dance", "#2A2C58"),
    "art_alabaster": (STONE, "art_country_quarry", "something_worth_building", "#B8C8EC"),
    "art_marble_canyon": (STONE, "art_country_quarry", "something_worth_building", "#B8C8EC"),
    "art_silver_mountains": (STONE, "art_country_silver", "between_objectives", "#A8B8C8"),
    "art_sad_purple": (VIOLET, "art_country_mourning", "morning_on_the_eaves", "#4A3C70"),
    "art_press_row": ("art_stacks", "art_country_print", "graphite_and_rain", "#E8E0CC"),
    "art_umber_road": (LEAF, "art_country_umber", "graphite_and_rain", "#B07868"),
    "art_umber": (LEAF, "art_country_umber", "morning_on_the_eaves", "#B07868"),
    "art_crimson_hills": (BRICK, "art_country_film", "eternal_cosmic", "#D08868"),
    "art_crimson": (BRICK, "art_country_film", "eternal_cosmic", "#D08868"),
    "art_midnight_black": ("art_inkfall", "art_inkstone_chamber", "mages_guild_arcane_lanterns", "#120C24"),
    "art_sap_green_forest": ("forest", "forest_broadleaf", "between_objectives", "#3C5C50"),
    "art_sap_green_deep": ("forest", "forest_misty_clearing", "between_objectives", "#4C6C60"),
}


# ---------------------------------------------------------------- the parts


def post(x, floor, west, east):
    """A road sign: the way west on the upper board, the way east below."""
    return [art("fingerpost", x, floor), sign(f"post_{round(x)}_west", round(x - 46), floor - 140, west, 104), sign(f"post_{round(x)}_east", round(x + 46), floor - 106, east, 104)]


BOX = {"doodle_imp": (32, 42), "ink_wisp": (36, 44), "origami_bird": (36, 30), "brush_knight": (56, 84), "living_statue": (110, 150),
       "clay_golem": (70, 90), "paper_tiger": (96, 64), "stagehand": (30, 56), "critic": (34, 60)}


def enemy(character, x, feet):
    w, h = BOX[character]
    return entity("EnemySpawn", x - w // 2, feet - h, w, h, name=f"{character}_{round(x)}", brain="combatant", character_id=character, respawn="OnRoomReenter")


#: The land under the floor of an upper row, and the height of the road below it.
LAND, UNDER = 560, ROW - 560


def chimney(name, x0, x1, foot, top, w=128, first=0):
    """The way up between two floors: a shaft in the rock. Shelves come out of
    its two walls in turn, and a mound under it meets the lowest shelf. The
    lower road goes over the mound."""
    out = [
        solid(f"{name}_tooth_w", x0 - 96, top + LAND, 96, UNDER - 256), solid(f"{name}_tooth_e", x1, top + LAND, 96, UNDER - 256),
        solid(f"{name}_mound_a", x0 - 128, foot - 64, x1 - x0 + 256, 64), solid(f"{name}_mound_b", x0 - 64, foot - 128, x1 - x0 + 128, 64), solid(f"{name}_mound_c", x0, foot - 192, x1 - x0, 64),
    ]
    y, i = foot - 256, first
    while y > top + 15:
        out.append(ledge(f"{name}_{i}", x0 if i % 2 == 0 else x1 - w, y, w))
        y, i = y - RISE, i + 1
    return out


def way(side, row, zone, name, to_room, to_zone, w, *, old=False, h=ROW):
    """A side exit on the floor of `row`. Between two rooms of this script it
    is open from the top of the row. To an older room it is a doorway."""
    x, floor = 0 if side == "W" else w - WALL, row * ROW + G
    return edge(zone, name, x, floor, to_room, to_zone) if old else edge(zone, name, x, floor, to_room, to_zone, open_from=row * ROW + 32)


def hole(zone, name, x0, x1, y, to_room, to_zone):
    """A way through the top (`y` 0) or the bottom of a room."""
    return entity("LoadingZone", x0, y, x1 - x0, 16, id=zone, name=name, activation="EdgeExit", target_room=to_room, target_zone=to_zone, bidirectional=True)


def shell(rid, ways=(), *, gaps=(), tops=()):
    """The ground, the sides and the lid. `ways`: (side, row, old). The sides
    and the lid are clear: outside there is sky."""
    _x, _r, w, rows = AT[rid]
    h, e = rows * ROW, []
    x = 0
    for g0, g1 in [*gaps, (w, w)]:
        e.append(solid(f"ground_{x}", x, h - ROW + G, g0 - x, ROW - G))
        x = g1
    x = 0
    for g0, g1 in [*tops, (w, w)]:
        e.append(unseen(solid(f"lid_{x}", x, 0, g0 - x, 32)))
        x = g1
    for side, sx in (("W", 0), ("E", w - WALL)):
        for row in range(rows):
            y0, y1 = row * ROW + 32, row * ROW + G
            how = {(s, r): old for s, r, old in ways}.get((side, row))
            if how is None:
                e.append(unseen(solid(f"side_{side}_{row}", sx, y0, WALL, y1 - y0)))
            elif how:
                e.append(unseen(solid(f"side_{side}_{row}", sx, y0, WALL, y1 - y0 - 96)))
            if row < rows - 1:
                e.append(unseen(solid(f"side_{side}_{row}_sill", sx, y1, WALL, ROW - G + 32)))
    return e


def shelf(name, x0, x1, row, thick=LAND):
    """The floor of an upper row."""
    return solid(name, x0, row * ROW + G, x1 - x0, thick)


def build(rid, e, title, *, view=ROAD, dangerous=False, paint=()):
    x, row, w, rows = AT[rid]
    biome, backdrop, music, bg = LOOK[rid]
    return rid, room(rid, e, at=(x, TOP + row * ROW), size=(w, rows * ROW), biome=biome, backdrop=backdrop, music=music, bg=bg, title=title,
                     generator=GENERATOR, dangerous=dangerous, paint=paint, **view)


# ---------------------------------------------------------------- the capital


def ultramarine_street():
    rid, w = "art_ultramarine_street", 2800
    e = [
        *shell(rid, (("W", 0, False), ("E", 0, True)), tops=((2000, 2128),)),
        way("W", 0, "street_west", "out of the city, to the shore road", "art_phthalo_shore", "shore_street", w),
        way("E", 0, "street_east", "to the gate square", "art_painters_plaza", "plaza_west", w, old=True),
        hole("street_sky", "from the roofs", 2000, 2128, 0, "art_ultramarine_roofs", "roofs_gap"),
        *house("ultramarine_a", 330, G), *house("ultramarine_cafe", 740, G, "THE ARTISTS' CAFE"),
        *house("ultramarine_b", 1120, G), *house("ultramarine_gallery", 1610, G, "SALON OF THE REJECTED"), *house("museum_front", 2270, G),
        sign("museum_name", 2270, G - 290, "THE MUSEUM OF SUPERSEDED THINGS", 440), words("museum_rule", 2270, G, "ADMISSION: FREE, IN THIS VERSION", 170),
        door("street_museum_door", "into the museum", 2270 - 24, G, "museum_first_gallery", "museum_front_door"),
        door("street_cafe_door", "into the artists' cafe", 740 - 24, G, "art_ultramarine_cafe", "cafe_door"),
        *[art("lamp", x, G) for x in (540, 960, 1310, 2640)], art("bench", 1905, G), art("tree_blossom", 110, G),
        # Over the street, from roof to roof.
        ledge("line_a", 1296, G - 400, 112), ledge("line_b", 1904, G - 384, 96),
        door("street_salon_door", "into the salon", 1610 - 24, G, "art_ultramarine_salon", "salon_door"),
        *lives("basketch", 2380, G, 2460), *lives("gertrude_stain", 1500, G, 1740), *lives("salvador_dolly", 1180, G, 1030),
        start(rid, 2640, G),
        words("street_salon", 1610, G, "TODAY: EVERYTHING THE GALLERIES SENT BACK", 464),
        words("street_east_sign", 2590, G, "TO THE GATE SQUARE", 200),
        chest("the rent", "currency:60", 1120, G - 480),
    ]
    return build(rid, e, "ULTRAMARINE", view=TOWN)


def ultramarine_roofs():
    rid, w, gap = "art_ultramarine_roofs", 2800, (800, 928)
    e = [
        *shell(rid, (("E", 0, True),), gaps=(gap,)),
        way("E", 0, "roofs_east", "to the sketchbook cliffs", "art_sketchbook_cliffs", "cliffs_west", w, old=True),
        hole("roofs_gap", "down to the street", *gap, ROW - 16, "art_ultramarine_street", "street_sky"),
        *house("ultramarine_b", 260, G), *house("ultramarine_a", 620, G), *house("ultramarine_salon", 1290, G, "THE HIGH GALLERY"),
        *house("ultramarine_b", 1760, G), *house("lawngreen_a", 2180, G),
        ledge("plank_a", 400, G - 400, 80), ledge("plank_b", 1552, G - 400, 80), ledge("plank_c", 1904, G - 320, 112), ledge("plank_d", 1984, G - 240, 64),
        *[art("lamp", x, G) for x in (996, 1960, 2420)], art("sunflowers", 2560, G), art("bench", 1080, G),
        start(rid, 2660, G),
        enemy("origami_bird", 1040, G - 420), enemy("origami_bird", 2420, G - 380),
        words("roofs_gap_sign", 864, G, "MIND THE SKYLIGHT", 130),
        chest("a view of the whole city", "currency:90", 260, G - 480),
    ]
    return build(rid, e, "THE ROOFS OF ULTRAMARINE", view=TOWN)


def phthalo_shore():
    """The road out of the capital: three floors, and a stair of ledges
    between them. Each floor goes east to a different place."""
    rid, w = "art_phthalo_shore", 2400
    f0, f1, f2 = G, G + ROW, G + 2 * ROW
    e = [
        *shell(rid, tuple(("E", r, False) for r in range(3))),
        way("E", 0, "shore_street", "to Ultramarine", "art_ultramarine_street", "street_west", w),
        way("E", 1, "shore_lake", "to Phthalo Lake", "art_phthalo_lake", "lake_west", w),
        way("E", 2, "shore_lawn", "to Lawn Green", "art_lawn_green", "lawn_west", w),
        shelf("cliff_0", 0, 320, 0), shelf("cliff_1", 704, w, 0),
        shelf("cliff_2", 0, 1280, 1), shelf("cliff_3", 1664, w, 1),
        *chimney("down_a", 320, 704, f1, f0), *chimney("down_b", 1280, 1664, f2, f1),
        # A town's edge, a wood, then the gardens' first hedges.
        *house("ultramarine_a", 2120, f0), art("tree_blossom", 1820, f0), art("tree_blossom", 860, f0), art("cypress", 1000, f0), art("cypress", 1100, f0), art("bench", 1240, f0), art("cypress", 160, f0),
        *post(1500, f0, "THE SHORE", "ULTRAMARINE"),
        *[art("tree_sap", x, f1) for x in (980, 1130)], art("tree_gold", 2000, f1), art("sunflowers", 1840, f1), *post(2240, f1, "STAIRS", "THE LAKE"),
        *[art("tree_apple", x, f2) for x in (300, 620, 960)], art("tree_blossom", 1880, f2), *house("lawngreen_a", 2120, f2),
        start(rid, 2280, f0),
        enemy("doodle_imp", 940, f1), enemy("doodle_imp", 1060, f1), enemy("origami_bird", 1420, f1 - 380), enemy("doodle_imp", 760, f2),
        chest("a picnic that somebody forgot", "currency:50", 90, f1), chest("the end of the shore", "currency:40", 120, f2),
    ]
    return build(rid, e, "THE SHORE ROAD", dangerous=True)


def phthalo_lake():
    """The lake under the city. Jump the posts, or swim."""
    rid, w, deep = "art_phthalo_lake", 2800, (704, 2048)
    e = [
        *shell(rid, (("W", 0, False), ("E", 0, True))),
    ]
    # The lake is a hole in the ground: the shell's ground goes lower there.
    e = [line for line in e if 'name: "ground_0"' not in line]
    e += [
        solid("shore_west", 0, G, deep[0], ROW - G), solid("shore_east", deep[1], G, w - deep[1], ROW - G), solid("bed", deep[0], ROW - 16, deep[1] - deep[0], 16),
        entity("WaterVolume", deep[0], G + 8, deep[1] - deep[0], ROW - 16 - G - 8, id="art_phthalo_water", name="phthalo water"),
        way("W", 0, "lake_west", "to the shore road", "art_phthalo_shore", "shore_lake", w),
        way("E", 0, "lake_east", "to the inkfall caverns", "art_inkfall_caverns", "caverns_west", w, old=True),
        *[ledge(f"pier_{n}", x, y, 144) for n, (x, y) in enumerate(((752, G - 16), (976, G - 64), (1200, G - 112), (1424, G - 64), (1648, G - 112), (1856, G - 48)))],
        supports(736, G - 128, 1296, ROW - 16 - G + 128, rails=False),
        ledge("raft_a", 1216, G - 176, 112), ledge("raft_b", 1344, G - 240, 112), ledge("raft_c", 1184, G - 304, 128),
        art("tree_gold", 200, G), art("tree_blossom", 420, G), art("bench", 560, G), art("cypress", 2160, G), art("tree_blossom", 2320, G), art("sunflowers", 2520, G),
        start(rid, 120, G),
        enemy("origami_bird", 1060, G - 300), enemy("origami_bird", 1760, G - 340),
        words("lake_sign", 560, G, "PHTHALO LAKE: the colour is not our fault", 150),
        words("lake_east_sign", 2560, G, "DOWN TO THE INK", 170),
        chest("a tube of blue", "currency:70", 1248, G - 304),
    ]
    return build(rid, e, "PHTHALO LAKE", dangerous=True)


# ---------------------------------------------------------------- the gardens and the farms


def lawn_green():
    rid, w, gap = "art_lawn_green", 2800, (1776, 1904)
    e = [
        *shell(rid, (("W", 0, False), ("E", 0, False)), gaps=(gap,)),
        way("W", 0, "lawn_west", "to the shore road", "art_phthalo_shore", "shore_lawn", w),
        way("E", 0, "lawn_east", "to the Great Lawn", "art_great_lawn", "great_lawn_west", w),
        hole("lawn_gap", "down to the orchard", *gap, ROW - 16, "art_yellow_orchard", "orchard_sky"),
        *house("lawngreen_a", 360, G), *house("lawngreen_home", 820, G), *house("lawngreen_a", 1270, G), *house("lawngreen_b", 2180, G),
        *[art("tree_apple", x, G) for x in (140, 1040, 2460)], art("tree_blossom", 590, G), art("tree_blossom", 1560, G), art("sunflowers", 1090, G), art("sunflowers", 1690, G), art("sunflowers", 2600, G),
        art("bench", 600, G), art("lamp", 1480, G), art("lamp", 1960, G),
        ledge("hedge_a", 528, G - 224, 96), ledge("hedge_b", 1056, G - 240, 64), ledge("hedge_c", 1456, G - 224, 96), ledge("hedge_d", 1616, G - 272, 96), ledge("hedge_e", 1808, G - 304, 112),
        door("lawn_house_door", "into Frida's house", 820 - 24, G, "art_lawn_green_house", "lawn_house_inside"),
        art("bench", 1400, G), prop("easel_rob", "art_easel", 2340, G - 88, 64, 88), prop("easel_t71", "art_easel", 2540, G - 88, 64, 88), prop("fanny_pots", "art_paint_pots", 1220, G - 48, 72, 48),
        *lives("frida_collage", 700, G, 930), *lives("fanny_rabble", 1180, G, 1330), *lives("rob_boss", 2300, G, 2420, h=74), *lives("t71", 2500, G, 2640, h=74), *lives("ndr115", 2080, G, 1980, h=69),
        start(rid, 120, G),
        words("lawn_sign", 820, G, "LAWN GREEN: please walk on everything", 400),
        words("lawn_judged", 1620, G, "THIS LAWN WAS PAINTED. IT STILL CAME SECOND.", 350),
        chest("the second prize", "currency:60", 2180, G - 320),
    ]
    return build(rid, e, "LAWN GREEN", view=TOWN)


def great_lawn():
    """The hill between the gardens and the city of print. Two floors: the
    road comes over the hill, and the farm road goes under it."""
    rid, w, gap = "art_great_lawn", 2400, (1136, 1264)
    f0, f1 = G, G + ROW
    e = [
        *shell(rid, (("W", 0, False), ("W", 1, False), ("E", 1, True)), gaps=(gap,)),
        way("W", 0, "great_lawn_west", "to Lawn Green", "art_lawn_green", "lawn_east", w),
        way("W", 1, "great_lawn_low", "to Yellow Orchard", "art_yellow_orchard", "orchard_east", w),
        way("E", 1, "great_lawn_east", "to the story stacks", "art_story_stacks", "stacks_west", w, old=True),
        hole("great_lawn_gap", "down to the Crimson Hills", *gap, 2 * ROW - 16, "art_crimson_hills", "hills_sky"),
        # One hillside, cut open: the land goes down to the roof of the farm
        # road, and its last steps are stiles that the road goes under.
        shelf("hill_0", 0, 1040, 0),
        *[solid(f"hill_{n}", x, f0 + down, wide, (f1 - 464 if down < 400 else f1 - 224) - f0 - down) for n, (x, wide, down) in enumerate((
            (1040, 80, 64), (1120, 80, 128), (1200, 192, 192), (1392, 80, 256), (1472, 80, 320), (1552, 80, 384), (1632, 192, 448),
            (1824, 64, 512), (1888, 64, 576), (1952, 64, 640), (2016, 64, 704), (2080, 64, 768)), 1)],
        ledge("stile_a", 2144, f1 - 192, 80), ledge("stile_b", 2208, f1 - 128, 80), ledge("stile_c", 2272, f1 - 64, 80),
        art("tree_gold", 180, f0), art("tree_apple", 440, f0), art("tree_blossom", 820, f0), art("bench", 620, f0), *post(960, f0, "LAWN GREEN", "OFF-WHITE"),
        art("sunflowers", 1290, f0 + 192), art("tree_gold", 1730, f0 + 448),
        *[art("wheat", x, f1) for x in (140, 396, 652, 908)], art("cypress", 1440, f1), art("cypress", 1540, f1), *post(1340, f1, "THE FARMS", "OFF-WHITE"),
        start(rid, 120, f0),
        enemy("origami_bird", 1480, f0 - 60), enemy("doodle_imp", 1660, f0 + 448), enemy("doodle_imp", 700, f1), enemy("paper_tiger", 1560, f1),
        words("great_lawn_sign", 500, f0, "THE GREAT LAWN: do not finish it", 210),
        words("great_lawn_gap_sign", 1200, f1, "SHORT WAY TO CRIMSON (it is down)", 150),
        chest("something the mower found", "currency:60", 1000, f1),
    ]
    return build(rid, e, "THE GREAT LAWN", dangerous=True)


def yellow_orchard():
    """Two floors: the farm and its trees, and the low fields under them."""
    rid, w = "art_yellow_orchard", 2800
    f0, f1 = G, G + ROW
    e = [
        *shell(rid, (("E", 0, False), ("E", 1, False)), tops=((1776, 1904),)),
        way("E", 0, "orchard_east", "to the Great Lawn", "art_great_lawn", "great_lawn_low", w),
        way("E", 1, "orchard_low", "to the Crimson Hills", "art_crimson_hills", "hills_west", w),
        hole("orchard_sky", "from Lawn Green", 1776, 1904, 0, "art_lawn_green", "lawn_gap"),
        shelf("field_0", 0, 384, 0), shelf("field_1", 768, w, 0),
        *chimney("cellar", 384, 768, f1, f0),
        *house("orchard_farm", 1060, f0), *house("orchard_barn", 2220, f0),
        *[art("tree_apple", x, f0) for x in (160, 300, 1400, 1600, 2560)], *[art("wheat", x, f0) for x in (1500, 1756, 2000)], art("sunflowers", 1290, f0),
        *[art("wheat", x, f1) for x in (1000, 1256, 1512, 1768, 2024)], *[art("sunflowers", x, f1) for x in (140, 2240)], art("tree_gold", 2440, f1),
        supports(1024, f1 - 256, 1104, 256, rails=False),
        *[ledge(f"rack_{n}", x, y, 128) for n, (x, y) in enumerate(((1040, f1 - 64), (1216, f1 - 128), (1408, f1 - 192), (1600, f1 - 256), (1792, f1 - 192), (1984, f1 - 128)))],
        door("orchard_farm_door", "into the farmhouse", 1060 - 24, f0, "art_orchard_farmhouse", "farmhouse_door"),
        *lives("vincent_van_goat", 1580, f0, 1700), *lives("fran_millet", 2000, f0, 2090), *lives("clementine", 1380, f0, 1290), prop("easel_vincent", "art_easel", 1620, f0 - 88, 64, 88),
        start(rid, 2680, f0),
        enemy("doodle_imp", 1200, f1), enemy("doodle_imp", 1900, f1), enemy("origami_bird", 1660, f1 - 420),
        words("orchard_sign", 2220, f0, "YELLOW ORCHARD: grown, then painted, then grown", 480),
        words("orchard_ears", 1756, f0, "THE EARS ARE CORN. PLEASE STOP ASKING.", 150),
        chest("a good harvest", "currency:60", 2220, f0 - 320), chest("seed money", "currency:40", 1664, f1 - 256),
    ]
    return build(rid, e, "YELLOW ORCHARD", dangerous=True)


# ---------------------------------------------------------------- the north and the east


def chartreuse():
    rid, w, gap = "art_chartreuse", 2800, (1600, 1728)
    e = [
        *shell(rid, (("W", 0, True),), gaps=(gap,)),
        way("W", 0, "chartreuse_west", "to the resonant reach", "art_resonant_reach", "reach_east", w, old=True),
        hole("chartreuse_gap", "down into the marble canyon", *gap, ROW - 16, "art_marble_canyon", "canyon_sky"),
        *house("chartreuse_club", 360, G), *house("chartreuse_works", 850, G, "THE FACTORY"), *house("chartreuse_club", 1350, G), *house("chartreuse_factory", 2200, G, "THE WAR HALL"),
        *[art("lamp", x, G) for x in (190, 560, 1160, 1540, 1830, 2540)],
        ledge("cable_a", 544, G - 384, 64), ledge("cable_b", 1136, G - 400, 80), ledge("cable_c", 1552, G - 352, 128), ledge("cable_d", 1744, G - 384, 128),
        prop("grand_piano", "art_grand_piano", 2580, G - 96, 128, 96),
        door("chartreuse_factory_door", "into the Factory", 850 - 24, G, "art_chartreuse_factory", "factory_door"),
        *lives("andy_warhorse", 720, G, 960), *lives("who_reed", 1330, G, 1230), *lives("john_kale", 2440, G, 2540), *lives("josephine_barker", 380, G, 480),
        start(rid, 120, G),
        words("chartreuse_sign", 360, G, "CHARTREUSE: quiet hours are from noon to one", 440),
        words("chartreuse_factory", 850, G, "FIFTEEN MINUTES. NO REFUNDS.", 440),
        words("chartreuse_gap_sign", 1664, G, "STAGE EXIT (MIND THE CANYON)", 140),
        chest("the takings", "currency:90", 2200, G - 320),
    ]
    return build(rid, e, "CHARTREUSE", view=TOWN)


def alabaster():
    rid, w = "art_alabaster", 2800
    e = [
        *shell(rid, (("E", 0, False),), tops=((1440, 1568),)),
        way("E", 0, "alabaster_east", "to the marble canyon", "art_marble_canyon", "canyon_west", w),
        hole("alabaster_sky", "from the resonant reach", 1440, 1568, 0, "art_resonant_reach", "reach_gap"),
        *house("cathedral", 620, G), *house("alabaster_a", 1210, G), *house("alabaster_b", 1900, G), *house("marble_arch", 2370, G),
        *house("marble_blocks", 1560, G), art("begun_statue", 1380, G), art("begun_statue", 2680, G), art("lamp", 1050, G), art("lamp", 2120, G),
        ledge("gantry_a", 1376, G - 384, 112), ledge("gantry_b", 1536, G - 432, 128), ledge("gantry_c", 2096, G - 400, 96),
        door("cathedral_door", "into the cathedral", 620 - 24, G, "art_alabaster_cathedral", "cathedral_inside"),
        *lives("antoni_gaudy", 740, G, 480, h=66), *lives("chip_ashlar", 1300, G, 1180), *lives("marge_inal", 2240, G, 2140),
        start(rid, 2600, G),
        words("alabaster_cathedral", 620, G, "TO THE GOD OF SMALL THINGS. Nearly done.", 190),
        words("alabaster_sign", 1900, G, "ALABASTER: every mistake is load-bearing", 560),
        chest("a very small thing", "currency:120", 232 + 620, G - 560),
    ]
    return build(rid, e, "ALABASTER", view=TOWN)


def marble_canyon():
    rid, w = "art_marble_canyon", 1600
    f0, f1 = G, G + ROW
    e = [
        *shell(rid, (("W", 0, False), ("W", 1, True), ("E", 1, False)), tops=((800, 928),)),
        way("W", 0, "canyon_west", "to Alabaster", "art_alabaster", "alabaster_east", w),
        way("W", 1, "canyon_low", "to the workshop deeps", "art_workshop_deeps", "deeps_east", w, old=True),
        way("E", 1, "canyon_east", "to the Silver Mountains", "art_silver_mountains", "silver_west", w),
        hole("canyon_sky", "from Chartreuse", 800, 928, 0, "art_chartreuse", "chartreuse_gap"),
        shelf("rim_west", 0, 560, 0), shelf("rim_east", 1184, w, 0),
        # The pillar stands on two feet: the low road goes through it.
        solid("pillar", 784, f0, 176, ROW - 160), solid("foot_w", 784, f1 - 160, 32, 160), solid("foot_e", 928, f1 - 160, 32, 160),
        ledge("bridge_a", 560, f0, 80), ledge("bridge_b", 1104, f0, 80),
        solid("tooth_w", 496, f0 + LAND, 64, UNDER - 256), solid("tooth_e", 1184, f0 + LAND, 64, UNDER - 256),
        solid("mound_w", 480, f1 - 64, 240, 64), solid("mound_w2", 544, f1 - 128, 128, 64), solid("mound_e", 1024, f1 - 64, 240, 64), solid("mound_e2", 1072, f1 - 128, 128, 64),
        *[ledge(f"west_{n}", 704 if n % 2 == 0 else 560, f1 - 192 - 64 * n, 80) for n in range(13)],
        *[ledge(f"east_{n}", 960 if n % 2 == 0 else 1104, f1 - 192 - 64 * n, 80) for n in range(13)],
        *house("marble_blocks", 260, f0), art("begun_statue", 440, f0), art("begun_statue", 1380, f0), *house("marble_blocks", 1420, f1),
        # The baker's cave is the low road's west end, under the rim.
        prop("playdough_oven", "bakery_brick_oven", 336, f1 - 112, 112, 112), prop("playdough_table", "art_potters_wheel", 110, f1 - 64, 80, 64),
        *lives("playdough", 260, f1, 190, brain="keeps_to_its_tasks"),
        words("canyon_bakery", 250, f1, "BREAD (NEARLY)", 190),
        start(rid, 120, f0),
        enemy("living_statue", 1420, f0), enemy("clay_golem", 1000, f1 - 64), enemy("origami_bird", 860, f0 - 300), enemy("brush_knight", 1310, f1),
        words("canyon_sign", 260, f0, "MARBLE CANYON: nobody carved this", 200),
        chest("a flawless block (sold)", "currency:90", 1500, f0),
    ]
    return build(rid, e, "THE MARBLE CANYONS", dangerous=True)


def silver_mountains():
    rid, w = "art_silver_mountains", 2400
    f0, f1 = G, G + ROW
    e = [
        *shell(rid, (("W", 0, False), ("W", 1, False))),
        way("W", 0, "silver_west", "to the marble canyon", "art_marble_canyon", "canyon_east", w),
        way("W", 1, "silver_low", "to Sad Purple", "art_sad_purple", "purple_east", w),
        shelf("pass_0", 0, 1120, 0),
        *[solid(f"pass_stair_{n}", 832 + 96 * n, f0 - 64 - 64 * n, 288 - 96 * n, 64) for n in range(3)], ledge("pass_bridge", 1200, f0 - 224, 112),
        solid("crag_a", 1376, f0 - 256, 288, 256 + LAND), *[solid(f"crag_stair_{n}", 1472 + 64 * n, f0 - 320 - 64 * n, 192 - 64 * n, 64) for n in range(3)],
        # The summit, and the shelter under it.
        solid("crag_b", 1728, f0 - 512, w - 1728, 696), solid("crag_c", 1920, f0 + 384, w - 1920, LAND - 384),
        # Down from the pass to the low road, and from the road to the shelter.
        *chimney("fall", 1120, 1376, f1, f0, w=112), *[ledge(f"cave_{n}", 1664 if n % 2 == 0 else 1808, f1 - 256 - 64 * n, 112) for n in range(7)],
        solid("cave_mound", 1632, f1 - 64, 320, 64), solid("cave_mound_b", 1680, f1 - 128, 224, 64), solid("cave_mound_c", 1728, f1 - 192, 128, 64),
        *[art("cypress", x, f0) for x in (180, 300, 700)], art("cypress", 1420, f0 - 256), art("cypress", 2320, f0 - 512), *house("marble_blocks", 520, f0), *house("marble_arch", 620, f1), art("cypress", 920, f1),
        start(rid, 120, f0),
        enemy("brush_knight", 640, f0), enemy("origami_bird", 1300, f0 - 480), enemy("living_statue", 2120, f1), enemy("origami_bird", 1300, f0 + 300), enemy("doodle_imp", 2120, f0 + 384),
        words("silver_sign", 400, f0, "THE SILVER MOUNTAINS: bring your own grey", 250),
        chest("the summit book", "currency:150", 2180, f0 - 512), chest("a shelter's stores", "currency:60", 2120, f0 + 384),
    ]
    return build(rid, e, "THE SILVER MOUNTAINS", dangerous=True)


def sad_purple():
    rid, w = "art_sad_purple", 2800
    e = [
        *shell(rid, (("W", 0, True), ("E", 0, False))),
        way("W", 0, "purple_west", "to the amphitheatre", "art_amphitheatre", "amphi_east", w, old=True),
        way("E", 0, "purple_east", "to the Silver Mountains", "art_silver_mountains", "silver_low", w),
        *house("sadpurple_a", 300, G), *house("sadpurple_b", 660, G), *house("sadpurple_clinic", 1120, G, "CLINIC"), *house("sadpurple_a", 1500, G), *house("sadpurple_b", 2440, G),
        door("purple_clinic_door", "into the clinic", 1120 - 24, G, "art_sad_purple_clinic", "clinic_door"),
        *[art("gravestones", x, G) for x in (1760, 2040)], art("tree_purple", 1900, G), art("tree_purple", 2210, G), art("tree_purple", 480, G), art("bench", 1900, G),
        *[art("lamp", x, G) for x in (150, 870, 1340, 2660)],
        ledge("wake_a", 448, G - 384, 64), ledge("wake_b", 832, G - 400, 96), ledge("wake_c", 1312, G - 352, 64),
        *lives("friedrich_niche", 1400, G, 1300), spot("art_immanuel_cant_walk", 2300, G), *lives("mort_tise", 760, G, 560), *lives("ella_gee", 1980, G, 2120),
        start(rid, 120, G),
        words("purple_sign", 660, G, "SAD PURPLE: it is allowed to be", 560),
        words("purple_clinic", 1120, G, "DOCTORS OF PHILOSOPHY. No rashes.", 460),
        words("purple_stones", 1900, G, "ALL BELIEFS WELCOME, IN ALPHABETICAL ORDER", 150),
        chest("an epitaph, unused", "currency:70", 2440, G - 480),
    ]
    return build(rid, e, "SAD PURPLE", view=TOWN)


# ---------------------------------------------------------------- the main road


#: Where the ladder of the amphitheatre comes down through the lid.
TRAP = (832, 928)


def press_row():
    """Off-White. The one wide road across the dimension goes through here."""
    rid, w = "art_press_row", 2800
    e = [
        *shell(rid, (("W", 0, True), ("E", 0, False)), tops=(TRAP,)),
        way("W", 0, "press_west", "to the story stacks", "art_story_stacks", "stacks_east", w, old=True),
        way("E", 0, "press_east", "to the Umber road", "art_umber_road", "umber_road_west", w),
        hole("press_ladder", "up to the amphitheatre", *TRAP, 0, "art_amphitheatre", "amphi_ladder"),
        *house("offwhite_bookshop", 300, G), *house("offwhite_press", 1240, G, "ASSOCIATIVE"), *house("offwhite_rival", 1760, G, "COMMUTATIVE"), *house("offwhite_books", 2200, G),
        door("press_hall_door", "into the press hall", 1240 - 24, G, "art_press_hall", "hall_door"),
        *[art("lamp", x, G) for x in (110, 620, 1540, 2400)], art("news_stand", 520, G), art("news_stand", 2560, G), art("bench", 720, G),
        ledge("wire_a", 1488, G - 384, 96), ledge("wire_b", 1936, G - 400, 112), ledge("wire_c", 448, G - 272, 128),
        door("press_books_door", "into the bookshop", 300 - 24, G, "art_press_books", "books_door"),
        *lives("ada_paren", 1100, G, 1360), *lives("ann_abel", 1680, G, 1860), *lives("scoop", 620, G, 800),
        start(rid, 120, G),
        words("press_motto", 1240, G, "The facts remain the same, regardless of how we group them.", 450),
        words("press_rival_motto", 1760, G, "News for your community. In some order.", 600),
        words("press_ladder_sign", 880, G, "BOX OFFICE (UP)", 150),
        chest("tomorrow's edition", "currency:70", 1760, G - 480),
    ]
    return build(rid, e, "OFF-WHITE", view=TOWN, paint=(("Climbable", 1, (TRAP[0] + 32, 0), (32, G)),))


def umber_road():
    """The great stair: wide, and open to the sky. The cave road joins it
    at its foot."""
    rid, w = "art_umber_road", 2000
    f0, f1 = G, G + ROW
    e = [
        *shell(rid, (("W", 0, False), ("W", 1, False), ("E", 1, False))),
        way("W", 0, "umber_road_west", "to Off-White", "art_press_row", "press_east", w),
        way("W", 1, "umber_road_low", "to the black caves", "art_midnight_black", "black_east", w),
        way("E", 1, "umber_road_east", "to Umber", "art_umber", "umber_west", w),
        shelf("road_0", 0, 480, 0),
        # The hill under the stair. The cave road goes through it, and the last
        # three steps are open so that it comes out on the same road.
        *[solid(f"stair_{n}", 480 + 80 * n, f0 + RISE * (n + 1), 80, max(f1 - 464, f0 + RISE * (n + 1) + 96) - f0 - RISE * (n + 1)) for n in range(11)],
        solid("stair_11", 1360, f1 - 256, 96, 64), ledge("stair_12", 1456, f1 - 192, 96), ledge("stair_13", 1552, f1 - 128, 96), ledge("stair_14", 1648, f1 - 64, 96),
        art("tree_umber", 120, f0), *post(330, f0, "OFF-WHITE", "UMBER"), art("lamp", 430, f0),
        *[art("tree_umber", x, f1) for x in (140, 640, 840)],
        supports(208, f1 - 192, 288, 192, rails=False),
        ledge("bough_a", 224, f1 - 64, 112), ledge("bough_b", 352, f1 - 128, 112), ledge("bough_c", 224, f1 - 192, 112),
        start(rid, 120, f0),
        enemy("doodle_imp", 330, f1), enemy("doodle_imp", 560, f1), enemy("origami_bird", 1400, f0 + 120), enemy("brush_knight", 860, f1),
        words("umber_road_sign", 240, f0, "THE WIDE ROAD: it goes everywhere", 230),
        chest("lost luggage", "currency:50", 280, f1 - 192),
    ]
    return build(rid, e, "THE UMBER ROAD", dangerous=True)


def umber():
    rid, w = "art_umber", 2400
    e = [
        *shell(rid, (("W", 0, False), ("E", 0, False))),
        way("W", 0, "umber_west", "to the wide road", "art_umber_road", "umber_road_east", w),
        way("E", 0, "umber_east", "into the Sap Green Forest", "art_sap_green_forest", "forest_west", w),
        *house("umber_a", 320, G), *house("umber_shop", 760, G, "PIGMENTS & FRAMES"), *house("umber_b", 1230, G), *house("umber_a", 1640, G), *house("umber_b", 2060, G),
        art("tree_umber", 130, G), art("tree_umber", 990, G), art("tree_umber", 1440, G), art("tree_umber", 1850, G), art("tree_umber", 2290, G),
        *[art("lamp", x, G) for x in (520, 1010, 1420)], art("bench", 540, G),
        ledge("loft_a", 480, G - 240, 64), ledge("loft_b", 960, G - 352, 112), ledge("loft_c", 1792, G - 240, 96),
        door("umber_shop_door", "into the shop", 760 - 24, G, "art_umber_shop", "shop_door"),
        *lives("matt_bevel", 660, G, 860), *lives("sienna_rawlings", 1120, G, 1320), *lives("char_cole", 2200, G, 2120),
        *[scaled("incidental_camp_firewood_pile", x, G, 44) for x in (2270,)],
        start(rid, 120, G),
        words("umber_sign", 1230, G, "UMBER: last town before the trees", 520),
        chest("a tin of good brown", "currency:60", 1230, G - 320),
    ]
    return build(rid, e, "UMBER", view=TOWN)


def sap_green_forest():
    """The old trees: down by the boughs, from the town to the deep wood."""
    rid, w = "art_sap_green_forest", 2000
    f0, f1 = G, G + ROW
    e = [
        *shell(rid, (("W", 0, False), ("W", 1, False))),
        way("W", 0, "forest_west", "to Umber", "art_umber", "umber_east", w),
        way("W", 1, "forest_low", "to the deep wood", "art_sap_green_deep", "deep_east", w),
        shelf("bank", 0, 688, 0),
        art("tree_sap", 170, f0), art("tree_sap", 420, f0),
        # Two trees that one can climb by their boughs, from the floor to the top.
        *house("old_trunk", 880, f1), *house("old_trunk", 1500, f1), art("tree_sap", 260, f1), art("tree_sap", 1190, f1), art("tree_sap", 1830, f1),
        ledge("vine", 1104, f1 - 720, 176),
        start(rid, 120, f0),
        enemy("doodle_imp", 480, f0), enemy("ink_wisp", 1180, f1 - 520), enemy("paper_tiger", 1400, f1), enemy("ink_wisp", 1560, f1 - 700), enemy("doodle_imp", 420, f1),
        words("forest_sign", 300, f0, "SAP GREEN FOREST: wet paint", 190),
        chest("a nest of ribbons", "currency:90", 1420, f1 - 960),
    ]
    return build(rid, e, "THE SAP GREEN FOREST", dangerous=True)


def sap_green_deep():
    """The deep wood, and the clearing at its end, where the path stops."""
    rid, w = "art_sap_green_deep", 2800
    e = [
        *shell(rid, (("E", 0, False),)),
        way("E", 0, "deep_east", "to the old trees", "art_sap_green_forest", "forest_low", w),
        *house("young_trunk", 2380, G), *house("young_trunk", 1560, G),
        *[art("tree_sap", x, G) for x in (170, 1100, 1340, 1960, 2180, 2620)],
        solid("log", 1760, G - 48, 128, 48), solid("bank_a", 1120, G - 64, 160, 64),
        ledge("vine", 1728, G - 400, 512),
        start(rid, 2660, G),
        enemy("doodle_imp", 2060, G), enemy("ink_wisp", 1840, G - 180), enemy("paper_tiger", 1420, G), enemy("ink_wisp", 1240, G - 220), enemy("brush_knight", 1020, G),
        chest("what the path was for", "currency:80", 1500, G - 560),
    ]
    return build(rid, e, "THE DEEP WOOD", dangerous=True)


# ---------------------------------------------------------------- the south


def crimson_hills():
    rid, w = "art_crimson_hills", 2800
    e = [
        *shell(rid, (("W", 0, False), ("E", 0, False)), tops=((1136, 1264),)),
        way("W", 0, "hills_west", "to Yellow Orchard", "art_yellow_orchard", "orchard_low", w),
        way("E", 0, "hills_east", "to Crimson", "art_crimson", "crimson_west", w),
        hole("hills_sky", "from the Great Lawn", 1136, 1264, 0, "art_great_lawn", "great_lawn_gap"),
        # The hill under the letters.
        solid("hill_a", 640, G - 64, 1280, 64), solid("hill_b", 768, G - 128, 1040, 64), solid("hill_c", 864, G - 192, 848, 64),
        *house("letters", 1288, G - 192),
        ledge("stand_a", 752, G - 256, 96), ledge("stand_b", 1712, G - 256, 96), ledge("stand_c", 800, G - 304, 96),
        art("cypress", 120, G), art("cypress", 240, G), art("cypress", 480, G), art("cypress", 2060, G), art("cypress", 2160, G), *post(360, G, "THE FARMS", "CRIMSON"),
        *house("soundstage", 2460, G),
        start(rid, 120, G),
        enemy("stagehand", 600, G), enemy("critic", 1000, G - 192), enemy("critic", 1560, G - 192), enemy("stagehand", 2000, G),
        words("hills_lot", 2460, G, "STAGE 9: QUIET, WE ARE ROLLING (downhill)", 400),
        chest("the dot of the I", "currency:80", 1288, G - 352),
    ]
    return build(rid, e, "THE CRIMSON HILLS", view=dict(zoom=1.5, view_lift=130), dangerous=True)


def crimson():
    rid, w = "art_crimson", 2800
    e = [
        *shell(rid, (("W", 0, False), ("E", 0, False))),
        way("W", 0, "crimson_west", "to the hills", "art_crimson_hills", "hills_east", w),
        way("E", 0, "crimson_east", "to the black caves", "art_midnight_black", "black_west", w),
        *house("crimson_a", 260, G), *house("crimson_b", 620, G), *house("picture_house", 1160, G), *house("crimson_a", 1600, G), *house("soundstage", 2140, G),
        door("crimson_palace_door", "into the picture palace", 1160 - 24, G, "art_picture_palace", "art_picture_palace_door"),
        sign("crimson_marquee", 1160, G - 216, "THE PICTURE PALACE: now showing", 320),
        *[art("lamp", x, G) for x in (430, 880, 1420, 1800, 2460)], art("cypress", 1790, G), art("cypress", 2560, G), art("bench", 860, G),
        ledge("rig_a", 432, G - 384, 64), ledge("rig_b", 800, G - 432, 96), ledge("rig_c", 1408, G - 368, 80), ledge("rig_d", 1776, G - 288, 96),
        door("crimson_stage_door", "onto Stage 4", 2140 - 24, G, "art_crimson_stage", "stage_door"),
        *lives("tommy_wiseowl", 2020, G, 2280), *lives("wanda_drobe", 760, G, 900), *lives("rhubarb", 1360, G, 1500),
        start(rid, 120, G),
        words("crimson_sign", 620, G, "CRIMSON: everybody here is somebody's extra", 590),
        words("crimson_stage", 2140, G, "STAGE 4: THE ROOM (it is about a room)", 390),
        chest("a prop chest (real)", "currency:70", 620, G - 480),
    ]
    return build(rid, e, "ALIZARIN CRIMSON", view=TOWN)


def midnight_black():
    """The caves between the film town and the wood: a small, dark road."""
    rid, w = "art_midnight_black", 2400
    e = [
        *shell(rid, (("W", 0, False), ("E", 0, False))),
        way("W", 0, "black_west", "to Crimson", "art_crimson", "crimson_east", w),
        way("E", 0, "black_east", "to the wide road", "art_umber_road", "umber_road_low", w),
        # The roof hangs low here: an army would have to go in single file.
        solid("roof_a", 320, 32, 480, 688), solid("roof_b", 800, 32, 400, 480), solid("roof_c", 1200, 32, 400, 736), solid("roof_d", 1600, 32, 480, 560),
        solid("rise_a", 480, G - 64, 176, 64), solid("rise_b", 1360, G - 64, 112, 64), solid("rise_c", 1712, G - 128, 240, 128), ledge("rise_step", 1616, G - 64, 96), ledge("rise_step_b", 1952, G - 64, 96),
        entity("HazardBlock", 880, G - 16, 192, 16, name="a pool of ink"), ledge("stone_a", 912, G - 80, 128),
        ledge("crack_a", 1040, G - 144, 96), ledge("crack_b", 912, G - 208, 96), ledge("crack_c", 1056, G - 272, 128),
        start(rid, 120, G),
        enemy("ink_wisp", 700, G - 140), enemy("ink_wisp", 1120, G - 340), enemy("ink_wisp", 1840, G - 300), enemy("doodle_imp", 1540, G),
        words("black_sign", 180, G, "MIDNIGHT BLACK: it is darker than that", 200),
        chest("a piece of black, folded", "currency:90", 1120, G - 272),
    ]
    return build(rid, e, "MIDNIGHT BLACK", view=dict(zoom=1.15), dangerous=True)


# ---------------------------------------------------------------- inside


def _inside(rid, e, title, out_zone, out_name, to_room, to_zone, *, biome, backdrop, music, bg):
    e = [
        solid("floor", 0, IN_G, IN_W, IN_H - IN_G), solid("ceiling", 0, 0, IN_W, 32), solid("west_wall", 0, 32, WALL, IN_G - 32), solid("east_wall", IN_W - WALL, 32, WALL, IN_G - 32),
        door(out_zone, out_name, 96, IN_G, to_room, to_zone), start(rid, 200, IN_G), *e,
    ]
    return rid, room(rid, e, at=INSIDE[rid], size=(IN_W, IN_H), biome=biome, backdrop=backdrop, music=music, bg=bg, title=title, generator=GENERATOR, zoom=1.15, view_lift=60)


def cafe():
    g = IN_G
    e = [
        *[scaled("math_cafe_table", x, g, 40) for x in (440, 700)], *[scaled("math_cafe_chair", x, g, 48) for x in (380, 500, 640, 760)],
        scaled("math_cafe_shelf", 1120, g - 96, 80), scaled("math_cafe_counter", 1120, g, 60),
        scaled("art_easel", 300, g, 88), scaled("tavern_upright_piano", 1440, g, 76), *[scaled("household_floor_lamp", x, g, 90) for x in (570, 860)],
        ledge("balcony", 320, g - 128, 448), ledge("balcony_step", 800, g - 64, 96), scaled("art_easel_fruit", 420, g - 128, 88), scaled("art_easel_block", 560, g - 128, 88),
        *lives("remy", 1020, g, 880, brain="keeps_to_its_tasks"),
        sign("cafe_sign", 1120, g - 290, "WE TAKE PAINTINGS. WE PREFER MONEY.", 400),
        sign("cafe_wall", 560, g - 270, "TONIGHT: ANONYMOUS CARTOONS, SIGNED", 400),
        chest("an unpaid bill", "currency:30", 700, g - 128),
    ]
    return _inside("art_ultramarine_cafe", e, "THE ARTISTS' CAFE", "cafe_door", "out to the street", "art_ultramarine_street", "street_cafe_door",
                   biome="art", backdrop="interior_timber_lodging", music="crooked_lantern", bg="#3A2A4C")


def press_hall():
    g = IN_G
    e = [
        *[scaled("history_serampore_press", x, g, 120) for x in (520, 820, 1120)], scaled("business_records_desk", 320, g, 52), *[scaled("business_records_out_tray", x, g, 34) for x in (668, 970, 1270)],
        ledge("loft_step", 1264, g - 64, 96), ledge("loft_step_b", 1376, g - 128, 96), ledge("loft", 560, g - 192, 800), ledge("loft_low", 432, g - 128, 96), ledge("loft_lowest", 336, g - 64, 80),
        *[scaled("art_library_book_shelves", x, g - 192, 96) for x in (700, 1000)],
        sign("hall_sign", 820, g - 340, "THE ASSOCIATIVE PRESS: (a + b) + c, on your doorstep by six", 560),
        sign("hall_rule", 1440, g - 230, "CHECK IT. THEN PRINT IT.", 240),
        chest("the petty cash", "currency:40", 1200, g - 192),
    ]
    return _inside("art_press_hall", e, "THE PRESS HALL", "hall_door", "out to Press Row", "art_press_row", "press_hall_door",
                   biome="art_stacks", backdrop="records_dispatch_hall", music="graphite_and_rain", bg="#4A4038")


def clinic():
    g = IN_G
    e = [
        scaled("eureka_patent_counter", 420, g, 64), scaled("eureka_patent_coat_stand", 260, g, 92), *[scaled("court_bench", x, g, 46) for x in (640, 820)],
        scaled("eureka_patent_cabinets", 1040, g, 110), *lives("immanuel_cant", 340, g, 480), spot("art_immanuel_cant_evening", 560, g),
        *beds(("friedrich_niche", "immanuel_cant", "mort_tise", "ella_gee"), 1130, g, 112), *evenings(("friedrich_niche", "mort_tise", "ella_gee"), 640, g, 120),
        scaled("art_library_book_shelves", 1180, g - 192, 96), ledge("gallery_step", 912, g - 64, 80), ledge("gallery_step_b", 976, g - 128, 80), ledge("gallery", 1072, g - 192, 400),
        sign("clinic_hours", 420, g - 250, "RECEPTION: how do you know you are next?", 420),
        sign("clinic_doors", 880, g - 290, "1 DOUBT   2 DUTY   3 BEING   4 CONTRADICTIONS (and not)", 560),
        sign("clinic_rule", 1300, g - 330, "WE ARE NOT THAT KIND OF DOCTOR", 360),
        chest("a second opinion", "currency:40", 1400, g - 192),
    ]
    return _inside("art_sad_purple_clinic", e, "THE PHILOSOPHICAL CLINIC", "clinic_door", "out to Sad Purple", "art_sad_purple", "purple_clinic_door",
                   biome="art_violet", backdrop="interior_waiting_room", music="between_objectives", bg="#3C3058")


def salon():
    """The Salon of the Rejected: two floors of pictures, and the painters who
    sleep behind them."""
    g, people = IN_G, ("basketch", "salvador_dolly", "gertrude_stain", "piet_mondriangle")
    e = [
        *[scaled(kind, x, g, 88) for kind, x in (("art_easel", 300), ("art_easel_fruit", 420), ("art_easel_block", 540), ("art_easel_fruit_begun", 660))],
        ledge("hang_step", 224, g - 64, 80), ledge("hang_step_b", 304, g - 128, 80), ledge("hang", 400, g - 192, 560), ledge("hang_step_c", 976, g - 128, 80), ledge("hang_step_d", 1040, g - 64, 80),
        *[scaled(kind, x, g - 192, 88) for kind, x in (("art_easel_fruit_begun", 470), ("art_easel", 600), ("art_easel_block", 740), ("art_easel_fruit", 880))],
        scaled("art_garden_bust", 1080, g, 54), scaled("court_bench", 860, g, 46), scaled("household_floor_lamp", 980, g, 90),
        *beds(people, 1120, g, 112), *evenings(people, 560, g, 90),
        sign("salon_sign", 680, g - 350, "THE SALON OF THE REJECTED: every letter on display", 520),
        sign("salon_letter_a", 1260, g - 250, "'We regret that the cow is upside down.'", 420),
        sign("salon_letter_b", 1260, g - 210, "'It is the right way up.' (the painter)", 420),
        chest("a returned deposit", "currency:50", 900, g - 192),
    ]
    return _inside("art_ultramarine_salon", e, "THE SALON OF THE REJECTED", "salon_door", "out to the street", "art_ultramarine_street", "street_salon_door",
                   biome="art", backdrop="interior_sash_windows", music="artists_guild_chiaroscuro", bg="#3A3A5C")


def lawn_green_house():
    """Frida's house: a kitchen table that is a school, and a room at the back."""
    g, people = IN_G, ("frida_collage", "fanny_rabble", "rob_boss")
    e = [
        *[scaled("math_cafe_table", x, g, 40) for x in (420, 540)], *[scaled("math_cafe_chair", x, g, 48) for x in (360, 480, 600)], scaled("math_cafe_shelf", 260, g - 96, 80),
        scaled("art_easel_fruit_begun", 720, g, 88), scaled("art_easel", 820, g, 88), scaled("household_floor_lamp", 650, g, 90), scaled("art_paint_pots", 900, g, 44),
        ledge("loft_step", 944, g - 64, 80), ledge("loft_step_b", 864, g - 128, 80), ledge("loft", 352, g - 192, 512), scaled("art_library_book_shelves", 460, g - 192, 96), scaled("art_costume_trunk", 640, g - 192, 56),
        *beds(people, 1050, g, 116),
        *evenings((*people, "t71", "ndr115"), 400, g, 110), spot("art_t71_night", 1450, g), spot("art_ndr115_night", 1400, g),
        sign("house_sign", 480, g - 260, "THURSDAY: DRAW YOURSELF. THEN SUPPER.", 420),
        sign("house_rule", 1200, g - 220, "WHOEVER IS LAST IN FEEDS THE PARROT", 400),
        chest("the supper fund", "currency:40", 780, g - 192),
    ]
    return _inside("art_lawn_green_house", e, "FRIDA'S HOUSE", "lawn_house_inside", "out to the lawn", "art_lawn_green", "lawn_house_door",
                   biome="art", backdrop="interior_domestic_room", music="a_possible_morning", bg="#4A5A3C")


def farmhouse():
    g, people = IN_G, ("vincent_van_goat", "fran_millet", "clementine")
    e = [
        scaled("math_cafe_table", 460, g, 40), *[scaled("math_cafe_chair", x, g, 48) for x in (390, 530)], *[scaled("fracture_stave_barrel", x, g, 60) for x in (260, 760)], scaled("art_fruit_stand", 640, g, 72),
        scaled("art_easel_fruit", 900, g, 88), scaled("household_floor_lamp", 980, g, 90),
        ledge("store_step", 704, g - 64, 80), ledge("store_step_b", 784, g - 128, 80), ledge("store", 400, g - 192, 368), *[scaled("breakable_wood_crate", x, g - 192, 48) for x in (440, 500)], scaled("fracture_stave_barrel", 580, g - 192, 60),
        *beds(people, 1080, g, 136), *evenings(people, 420, g, 110),
        sign("farm_sign", 480, g - 330, "BOOTS OFF. PAINT OFF. THEN SOUP.", 360),
        sign("farm_sale", 1240, g - 220, "PICTURES SOLD: 1", 240),
        chest("egg money", "currency:40", 700, g - 192),
    ]
    return _inside("art_orchard_farmhouse", e, "THE FARMHOUSE", "farmhouse_door", "out to the orchard", "art_yellow_orchard", "orchard_farm_door",
                   biome="art", backdrop="interior_timber_lodging", music="a_possible_morning", bg="#5A4428")


def books():
    """The bookshop of Press Row. Both of the editors lodge over it."""
    g, people = IN_G, ("quentin_leaf", "ada_paren", "ann_abel", "scoop")
    e = [
        scaled("business_records_desk", 440, g, 52), *[scaled("art_book_tower", x, g, 150) for x in (230, 700)], *[scaled("art_library_book_shelves", x, g, 120) for x in (880,)],
        ledge("stack_step", 560, g - 64, 80), ledge("stack_step_b", 640, g - 128, 80), ledge("stack", 736, g - 192, 448), *[scaled("art_library_book_shelves", x, g - 192, 96) for x in (820, 1010)],
        ledge("stack_top", 480, g - 256, 224), scaled("art_lectern", 540, g - 256, 72),
        *lives("quentin_leaf", 360, g, 620, brain="keeps_to_its_tasks"),
        *beds(people, 1090, g, 116), *evenings(people, 460, g, 120),
        sign("books_sign", 440, g - 160, "NEW, OLD, AND RETURNED", 300),
        sign("books_larder", 1310, g - 130, "ADA'S SHELF / S'NNA SHELF", 300),
        chest("a late fee", "currency:50", 660, g - 256),
    ]
    return _inside("art_press_books", e, "THE LAST PAGE BOOKSHOP", "books_door", "out to Press Row", "art_press_row", "press_books_door",
                   biome="art_stacks", backdrop="interior_bookcases", music="graphite_and_rain", bg="#4A4038")


def stage():
    """Stage 4. The set is a room, and the people of the film live in it."""
    g, people = IN_G, ("tommy_wiseowl", "wanda_drobe", "rhubarb")
    e = [
        scaled("art_film_camera", 300, g, 128), scaled("art_directors_chair", 400, g, 60), scaled("art_clapperboard", 220, g, 70), *[scaled("art_studio_light", x, g, 128) for x in (480, 1010)],
        scaled("court_bench", 640, g, 46), scaled("household_table_lamp", 760, g, 44), scaled("household_floor_lamp", 560, g, 90), scaled("household_crt_tv_front", 860, g, 56), scaled("art_costume_trunk", 940, g, 56),
        ledge("rig_step", 384, g - 64, 80), ledge("rig_step_b", 304, g - 128, 80), ledge("rig", 400, g - 192, 720),
        *beds(people, 1070, g, 130), *evenings(people, 620, g, 110),
        sign("stage_sign", 720, g - 290, "THE ROOM, scene 41: the sofa, again", 400),
        sign("stage_marks", 640, g - 110, "SOFA: LEFT", 160), sign("stage_rule", 1230, g - 200, "CAST ASLEEP. PLEASE ACT QUIETLY.", 360),
        chest("the lighting budget", "currency:70", 1070, g - 192),
    ]
    return _inside("art_crimson_stage", e, "STAGE 4", "stage_door", "out to Crimson", "art_crimson", "crimson_stage_door",
                   biome="art", backdrop="interior_plaster_wall", music="eternal_cosmic", bg="#5A3438")


def factory():
    g, people = IN_G, ("andy_warhorse", "who_reed", "john_kale", "josephine_barker")
    e = [
        *[scaled("art_easel_fruit", x, g, 88) for x in (280, 370, 460, 550)],
        ledge("line_step", 624, g - 64, 80), ledge("line_step_b", 704, g - 128, 80), ledge("line", 256, g - 192, 432), *[scaled("art_easel_fruit", x, g - 192, 88) for x in (300, 390, 480, 570)],
        scaled("tavern_drum_kit", 840, g, 80), scaled("art_spotlight", 960, g, 110), scaled("art_metronome", 740, g, 50),
        *beds(people, 1080, g, 118), *evenings(people, 460, g, 120),
        sign("factory_sign", 420, g - 330, "FRUIT. FRUIT. FRUIT. FRUIT.", 300),
        sign("factory_band", 840, g - 210, "REHEARSAL: ONE CHORD, ALL DAY", 300),
        chest("fifteen minutes' pay", "currency:60", 640, g - 192),
    ]
    return _inside("art_chartreuse_factory", e, "THE FACTORY", "factory_door", "out to Chartreuse", "art_chartreuse", "chartreuse_factory_door",
                   biome="art_resonance", backdrop="interior_enamel_wall", music="everything_is_fine_please_dance", bg="#3C4048")


def cathedral():
    """The nave of the cathedral to the God of Small Things. It is in use, and
    its masons sleep in the aisle."""
    g, people = IN_G, ("antoni_gaudy", "chip_ashlar", "marge_inal")
    shelf_things = ("art_pigment_cyan", "art_pigment_magenta", "art_pigment_yellow", "art_forge_firing_pot", "fracture_glass_flask", "art_metronome")
    e = [
        *[ledge(f"niche_{i}", x, g - up, 96) for i, (x, up) in enumerate(((288, 64), (400, 128), (512, 192), (640, 256), (784, 256), (912, 192), (1024, 128)))],
        *[scaled(kind, x, g - up, 24) for kind, (x, up) in zip(shelf_things, ((336, 64), (448, 128), (560, 192), (832, 256), (960, 192), (1072, 128)))],
        *[scaled("court_bench", x, g, 46) for x in (480, 660, 840)], scaled("art_garden_bust", 300, g, 54), scaled("art_crane", 980, g, 150),
        *beds(people, 1090, g, 132), *evenings(people, 420, g, 150),
        sign("nave_sign", 740, g - 370, "FOR THE GOD OF SMALL THINGS: leave something", 460),
        sign("nave_snail", 560, g - 226, "(the snail)", 120), sign("nave_rule", 1290, g - 180, "MASONS ASLEEP. NOT FOR CARVING.", 340),
        chest("a thimble of silver", "currency:60", 690, g - 256),
    ]
    return _inside("art_alabaster_cathedral", e, "THE CATHEDRAL OF SMALL THINGS", "cathedral_inside", "out to Alabaster", "art_alabaster", "cathedral_door",
                   biome="art_marble", backdrop="interior_vaulted_bays", music="something_worth_building", bg="#4C5470")


def umber_shop():
    g, people = IN_G, ("matt_bevel", "sienna_rawlings", "char_cole")
    e = [
        scaled("business_records_desk", 420, g, 52), *[scaled("art_paint_pots", x, g, 48) for x in (260, 560, 640)], *[scaled("art_easel", x, g, 88) for x in (740,)], scaled("art_potters_wheel", 860, g, 64), scaled("household_floor_lamp", 960, g, 90),
        ledge("store_step", 704, g - 64, 80), ledge("store_step_b", 624, g - 128, 80), ledge("store", 240, g - 192, 368), *[scaled("fracture_olive_jar", x, g - 192, 48) for x in (280, 340, 400)], *[scaled("fracture_stave_barrel", x, g - 192, 56) for x in (470,)],
        *beds(people, 1080, g, 136), *evenings(people, 440, g, 120),
        sign("shop_sign", 420, g - 290, "BROWN, NUMBERS 1 TO 31", 300),
        sign("shop_frame", 740, g - 130, "THE FRAME", 140), sign("shop_green", 1260, g - 200, "DO NOT EAT THE GREEN", 260),
        chest("the blue drawer", "currency:80", 560, g - 192),
    ]
    return _inside("art_umber_shop", e, "PIGMENTS AND FRAMES", "shop_door", "out to Umber", "art_umber", "umber_shop_door",
                   biome="art_umber", backdrop="interior_timber_workshop", music="morning_on_the_eaves", bg="#4A3424")


ROOMS = (ultramarine_street, ultramarine_roofs, phthalo_shore, phthalo_lake, lawn_green, great_lawn, yellow_orchard, chartreuse, alabaster, marble_canyon,
         silver_mountains, sad_purple, press_row, umber_road, umber, sap_green_forest, sap_green_deep, crimson_hills, crimson, midnight_black, cafe, press_hall, clinic,
         salon, lawn_green_house, farmhouse, books, stage, factory, cathedral, umber_shop)


def main(argv):
    paths = []
    for make in ROOMS:
        rid, text = make()
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        paths.append(path)
    print(f"{len(paths)} specs in {SPEC_OUT}")
    if "--apply" not in argv:
        return 0
    code, _ = run("level", "add-field-def", "backdrop", "--type", "String", "--doc",
                  "The recipe of room_themes.json that stands behind the room, when it is not that of its theme.", str(WORLD), "--in-place")
    if code:
        return code
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv):
        return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
