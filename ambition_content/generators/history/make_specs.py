#!/usr/bin/env python3
"""Write the rooms of the History dimension (`docs/planning/game/history-dimension.md`).

    G=game/ambition_map_assets/ambition_content/generators/history/make_specs.py
    uv run --project tools/ambition_ldtk_tools python $G          # writes the specs
    uv run --project tools/ambition_ldtk_tools python $G --apply  # and makes the rooms

Run it from the repository root. `--relayout` puts every room back where the
grid says (the LDtk editor owns placement otherwise). A room edited in LDtk
since this script wrote it is not replaced: `level ownership adopt <room>`
keeps the edit for good, and `--overwrite-hand-edits` discards it
(`docs/planning/game/world-composition.md`, "Contents: one owner per room").

This script and `blurbs.py` are the authored truth of the History rooms
that no one has adopted in LDtk. They live in the map submodule beside
`worlds/history.ldtk`. The area specs they write are a by-product, in the
temp folder; they are not kept.

A grid. East is later: each column is an age. Each floor is a region of the
world, so the rooms of one column are contemporaneous. A way up and down (a
hole in the upper room's floor, over a tower of ledges in the lower room)
joins two floors of one column only where the two regions were in contact
then. There are no ladders: Jon (2026-11-04) asked for platforms and rooms
in levels, and a ladder is slow. The gate (DYNASTIC, `data/gate_network.ron`) is in the Cradle, at the bottom left:
everyone starts in Africa (`tools/ambition_ldtk_tools/specs/check_flat_map.py history.ldtk`).

             C0       C1            C2              C3           C4          C5          C6     C7          C8
    R0 Americas       beringia ┐    maize           olmecs       maya        taino       haiti
    R½ S. America     beringia ┘    andes           caral        amazonia    palmares    rio 1888
    R1 East Asia      mammoth st.┐  yellow river    shang        silk road   song        steppe kamakura
    R1½ E. coasts     mammoth st.│  jōmon           taiwan       silla       joseon      heian  edo         meiji
    R1¾ Micronesia    mammoth st.┘                                  marianas     nan madol   marshalls   yap    nauru       bikini
    R2 Oceania        sahul         highlands       lapita       wayfinders  rapa nui    tonga  aotearoa    waitangi
    R2¼ Australia     lake mungo    budj bim                                                                sydney cove
    R2½ SE Asia       sulawesi      austronesians   dong son     srivijaya   angkor
    R3 South Asia     south. route  mehrgarh        indus                                muslin company     ekushey
    R4 Europe         ice age       first farmers   megaliths    celts       vikings     sail   industrial
    R5 Med./SW Asia   levant        crescent        uruk         classical
    R6 Africa cradle  south. coast  green sahara    nile         aksum       timbuktu    benin  the fort
    R6½ C. Africa     ishango                                                            kongo  ndongo      free state

The ways through, room by room, are in each room's function. Buildings are
under the grid, reached by doors. The art is the sprite tools'
`targets/props/history_*_props.py` and `targets/characters/` (the cast). A
prop sheet that is 2 frame px to a world unit is placed at half its frame.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
#: The shared generator code stays with the LDtk tools in the main repository.
TOOL_SPECS = HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"
#: The area specs this script writes for `area create`: a by-product.
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_history_specs"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(TOOL_SPECS))
sys.path.insert(0, str(TOOL_SPECS / "gate_network"))

from district_kit import WALL, WORLDS, edge, ensure_world, entity, door, ledge, make_rooms, pad, prop, resident, room, run, sign, solid, start, supports, water  # noqa: E402
from district_scenery import piece  # noqa: E402

import gates  # noqa: E402
from blurbs import BLURB  # noqa: E402

WORLD = WORLDS / "history.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/history/make_specs.py"
UID_OFFSET = 1200000
#: The size of one cell of the grid. A cell is one screen and a bit high, so
#: that a room is a level to cross, not a shaft to climb.
W, H = 2800, 640

# ---- The grid ----------------------------------------------------------------

#: The rooms of the grid, by (column, row). Column 0 is the oldest; row 0 is
#: the top floor.
GRID = {
    (0, 6): "history_cradle",
    (1, 0): "history_beringia",
    # Beringia takes two floors: the land bridge from Asia at the foot, the
    # way south into the Americas at the top. So it touches the mammoth
    # steppe under South America's row.
    (1, 0.5): "history_beringia",
    (1, 1): "history_mammoth_steppe",
    # The middle floor is the peninsula beside the Jōmon. The coast passage
    # below the peninsula connects the steppe to Sahul.
    (1, 1.5): "history_mammoth_steppe",
    (1, 1.75): "history_mammoth_steppe",
    (1, 2): "history_sahul",
    # East Asia's coasts, a floor between East Asia and Oceania: Japan,
    # Taiwan and Korea. Taiwan is over the Lapita: the Austronesians sailed
    # from there.
    (2, 1.5): "history_jomon",
    (3, 1.5): "history_taiwan",
    (4, 1.5): "history_silla",
    # Korea goes on east of Silla: Joseon, under Song China, whose printing
    # Korea took further; then Heian Japan, the other court that wrote its
    # own language in its own letters.
    (5, 1.5): "history_joseon",
    (6, 1.5): "history_heian",
    (7, 1): "history_kamakura",
    (7, 1.5): "history_edo",
    (8, 1.5): "history_meiji",
    # Southeast Asia, a floor between Oceania and South Asia: the dispersal
    # crossed Wallacea by sea, and the Austronesians sailed through it.
    (1, 2.5): "history_sulawesi",
    (2, 2.5): "history_austronesian_islands",
    (3, 2.5): "history_dong_son",
    (4, 2.5): "history_srivijaya",
    (5, 2.5): "history_angkor",
    (1, 3): "history_southern_route",
    (1, 4): "history_ice_age_europe",
    (1, 5): "history_levant",
    (1, 6): "history_southern_coast",
    (2, 0): "history_first_maize",
    (2, 0.5): "history_andean_highlands",
    (2, 1): "history_yellow_river",
    (2, 2): "history_new_guinea_highlands",
    (2, 3): "history_mehrgarh",
    (2, 4): "history_first_farmers_of_europe",
    (2, 5): "history_fertile_crescent",
    (2, 6): "history_green_sahara",
    (3, 0): "history_olmec_heartland",
    (3, 0.5): "history_caral",
    (3, 1): "history_shang_court",
    (3, 2): "history_lapita_voyagers",
    (3, 3): "history_indus_cities",
    (3, 4): "history_megalith_builders",
    (3, 5): "history_uruk",
    (3, 6): "history_nile_valley",
    (4, 0): "history_maya_city",
    (4, 1): "history_silk_road",
    (4, 2): "history_wayfinders",
    (4, 4): "history_celtic_frontier",
    (4, 5): "history_classical_shore",
    (4, 6): "history_aksum_and_kush",
    (5, 0): "history_taino_islands",
    (6, 0): "history_haitian_revolution",
    # Brazil and Amazonia, east of Caral on South America's floor: the garden
    # cities of the forest, Palmares, and Rio in 1888 (under Haiti: Brazil's
    # slaveholders feared another Haiti).
    (4, 0.5): "history_amazonia",
    (5, 0.5): "history_palmares",
    (6, 0.5): "history_rio_1888",
    # Song China, between the Silk Road and the Great Wall.
    (5, 1): "history_song",
    (6, 1): "history_mongol_steppe",
    (5, 2): "history_rapa_nui",
    # Polynesia goes on east: Tonga and Samoa, Aotearoa, Waitangi.
    (6, 2): "history_tonga_samoa",
    (7, 2): "history_aotearoa",
    (8, 2): "history_waitangi",
    # Australia, a row under Oceania, only where it cuts no way down to
    # Southeast Asia: Lake Mungo between Sahul and Sulawesi, Sydney Cove
    # under Waitangi.
    (3, 1.75): "history_marianas",
    (4, 1.75): "history_nan_madol",
    (5, 1.75): "history_marshalls",
    (6, 1.75): "history_yap",
    (7, 1.75): "history_nauru",
    (8, 1.75): "history_bikini",
    (1, 2.25): "history_lake_mungo",
    (2, 2.25): "history_budj_bim",
    (8, 2.25): "history_sydney_cove",
    (5, 4): "history_viking_north",
    (5, 6): "history_timbuktu_coast",
    (6, 6): "history_benin_city",
    # Central Africa, the floor under Africa.
    (1, 6.5): "history_ishango",
    (6, 6.5): "history_kongo",
    (7, 6.5): "history_ndongo",
    (8, 6.5): "history_congo_free_state",
    (7, 6): "history_door_of_no_return",
    (6, 4): "history_age_of_sail",
    # Bengal, on South Asia's floor over the Age of Sail and the Industrial
    # Age: the muslin the Company's ships carried; the Company and 1857, over
    # the mills that undercut Bengal's looms; Dhaka in 1952 and 1971.
    (6, 3): "history_dhaka_muslin",
    (7, 3): "history_company_raj",
    (8, 3): "history_ekushey",
    (7, 4): "history_industrial_age",
}

#: The grid is where the dimension starts, not a rule. A room may take
#: several cells of one row (a wide room: an age that lasted), a row may be
#: put in between two others (its key is any number that sorts there), and
#: `EXTRA_WAYS` joins two rooms that are not one above the other in the
#: grid. The rows are drawn in the order of their keys, one under the next.
ROW_ORDER = sorted({r for _, r in GRID})


def row_below(c, r):
    """The next row down that has another room in column `c`, or None. A
    row put in between (South America under the Americas) does not cut a
    way down of a column where it has no room."""
    for lower in ROW_ORDER[ROW_ORDER.index(r) + 1:]:
        if (c, lower) in GRID and GRID[(c, lower)] != GRID[(c, r)]:
            return lower
    return None


#: Each room's cells: its columns (one row).
CELLS = {}
for _cell, _rid in GRID.items():
    CELLS.setdefault(_rid, []).append(_cell)


def span(rid):
    """The first and last column of a room, and its rows, top first."""
    cols = sorted({c for c, _ in CELLS[rid]})
    rows = sorted({r for _, r in CELLS[rid]})
    i = ROW_ORDER.index(rows[0])
    assert cols == list(range(cols[0], cols[-1] + 1)) and rows == ROW_ORDER[i:i + len(rows)] \
        and len(CELLS[rid]) == len(cols) * len(rows), f"{rid} takes a rectangle of cells"
    return cols[0], cols[-1], rows

#: The ways between floors: (column, upper row) -> the left of the hole, in
#: room px. The hole is in the upper room's floor and the lower room's
#: ceiling, at the same x; a tower of ledges climbs to it in the lower room.
#: A way is only where the two regions met then.
LINKS = {
    # The great dispersal: out of Africa through the Levant, then to every
    # land mass.
    (1, 0): 600,   # Beringia and the mammoth steppe: across the land bridge
    (1, 1): 2100,  # the mammoth steppe and Sahul: down the east of Asia
    (1, 2): 600,   # Sahul and Lake Mungo: the first Australians
    (1, 2.25): 2620,  # Lake Mungo and Sulawesi: by sea, island to island
    # Budj Bim and the Austronesian islands never met: the atlas joins them
    # (Budj Bim's sign says so) so that New Guinea still has a way down.
    (2, 2.25): 2400,
    # New Zealand was ruled from New South Wales until 1841.
    (8, 2): 2400,
    (1, 2.5): 2400,  # Sulawesi and the southern route: along the coasts
    (1, 3): 2100,  # the southern route and Ice Age Europe: north and west
    (1, 4): 600,   # Ice Age Europe and the Levant
    (1, 5): 2100,  # the Levant and the southern coast: out of Africa
    # The first farmers: farming goes from the Crescent to Europe and Africa.
    # The Austronesians reach New Guinea's coasts; with the people there they
    # become the Lapita.
    (2, 2): 2000,
    (2, 4): 400,
    (2, 5): 200,
    # Maize goes south from Mexico to the Andes, where the potato was first
    # farmed. (The way goes to the next floor down with a room in the
    # column: here, South America.)
    (2, 0): 2200,
    # The Austronesians: the Chamorro sailed from island Southeast Asia to the
    # Marianas about 1500 BCE; the Lapita's ancestors sailed from Taiwan too.
    (3, 1.5): 1800,
    (3, 1.75): 2400,
    # Silla's tombs hold glass from the far end of the Silk Road.
    (4, 1): 2460,
    # Printing: Song China's movable type; Korea's metal type after it.
    (5, 1): 2080,
    # Haiti's revolution haunted Brazil's slaveholders until 1888.
    (6, 0): 2660,
    # Japan: from the Mongol wars down to Edo, five centuries on.
    (7, 1): 2600,
    # Two early marks of the mind: Blombos's ochre, Ishango's bone.
    (1, 6): 2200,
    # Benin and Kongo both met the Portuguese in the 1480s.
    (6, 6): 1260,
    # Bengal's muslin went to Europe by sea; Lancashire's cloth came back.
    (6, 3): 2400,
    (7, 3): 600,
    # The first cities: tin from the north to Uruk; Uruk and Egypt trade.
    (3, 4): 2100,
    (3, 5): 176,
    # Classical: Rome and the Celts; Rome and Aksum by the Red Sea.
    (4, 4): 2680,
    (4, 5): 1180,
}
HOLE = 96


def _local_x(rid, c, x):
    """`x` of cell column `c` in the coordinates of `rid` (a wide room's left)."""
    return x + (c - span(rid)[0]) * W


#: Every way up and down: (upper room, lower room, x of the hole in the
#: upper room, x of the hole in the lower room's ceiling). The grid's come
#: from `LINKS`; `EXTRA_WAYS` adds more in the same shape.
EXTRA_WAYS = []
WAYS = [(GRID[(c, r)], GRID[(c, row_below(c, r))], _local_x(GRID[(c, r)], c, x), _local_x(GRID[(c, row_below(c, r))], c, x))
           for (c, r), x in LINKS.items()] + EXTRA_WAYS


def _ups(rid):
    return [(upper, xl) for upper, lower, _xu, xl in WAYS if lower == rid]


def _downs(rid):
    return [(lower, xu) for upper, lower, xu, _xl in WAYS if upper == rid]


def up_zone(lower, upper):
    """The zone in `lower`'s ceiling, up to `upper`."""
    return f"{lower}_up" if len(_ups(lower)) == 1 else f"{lower}_up_to_{upper}"


def down_zone(upper, lower):
    """The zone at the foot of `upper`'s hole down to `lower`."""
    return f"{upper}_down" if len(_downs(upper)) == 1 else f"{upper}_down_to_{lower}"

#: The buildings, under the grid, each by a door in its room.
GRANARY = "history_temple_granary"
TOMB = "history_pyramid_tomb"
COLOSSEUM = "history_colosseum"
GER = "history_great_ger"
LIBRARY = "history_timbuktu_library"
MILL = "history_cotton_mill"
CAVE = "history_painted_cave"
BOROBUDUR = "history_borobudur"
#: Wave G's props, each placed at half its frame (the art's frame pixels).
G_PROP = {
    "history_bone_harpoons": (80, 80), "history_ishango_bone": (88, 40), "history_kongo_house": (128, 112),
    "history_raffia_loom": (72, 88), "history_nzimbu_basket": (56, 36), "history_afonso_letter": (64, 56),
    "history_baobab": (288, 288), "history_luanda_chair": (112, 88), "history_kilombo_gate": (128, 160),
    "history_rubber_vine": (80, 144), "history_magic_lantern": (80, 72),
}
#: Wave L2a's props (Micronesia), each placed at half its frame, its residents'
#: heights, and the walk lines of the props you stand on (the art's frame px).
L2_PROP = {
    "history_latte_house": (208, 224), "history_lusong": (64, 40), "history_sakman": (224, 176), "history_stick_chart": (64, 80),
    "history_basalt_wall": (224, 176), "history_sakau_stone": (72, 36), "history_rai_big": (144, 144), "history_rai_small": (80, 48),
    "history_faluw": (224, 192), "history_phosphate_cantilever": (288, 176), "history_pinnacles": (144, 136),
    "history_target_ship": (256, 96), "history_empty_house": (128, 104),
}
L2_H = {
    "history_latte_builder": 61, "history_hurao": 65, "history_basalt_hauler": 66, "history_isokelekel": 67, "history_ri_meto": 64,
    "history_pandanus_weaver": 60, "history_rai_owner": 65, "history_palau_quarrier": 65, "history_phosphate_digger": 64,
    "history_hammer_deroburt": 66, "history_juda": 64, "history_bikini_elder": 60,
}
L2_WALK = {
    "history_latte_house": (24, 392, 258), "history_sakman": (52, 396, 276), "history_basalt_wall": (24, 376, 40),
    "history_phosphate_cantilever": (136, 548, 122),
}
#: Budj Bim's props, each placed at half its frame, and its residents' heights.
B_PROP = {"history_eel_weir": (96, 48), "history_stone_house": (128, 80), "history_smoking_tree": (96, 160)}
B_H = {"history_kooyang_farmer": 67, "history_basket_weaver": 63}
#: Wave L1's props, each placed at half its frame (the art's frame pixels).
L1_PROP = {
    "history_mungo_footprints": (144, 32), "history_shell_midden": (80, 32), "history_rua_pit": (96, 64),
    "history_pounamu_adze": (64, 32), "history_haamonga": (288, 224), "history_ngatu_board": (144, 32),
    "history_samoan_fale": (160, 128), "history_kava_bowl": (64, 36), "history_treaty_house": (160, 112),
    "history_treaty_table": (80, 56), "history_flagstaff": (80, 224), "history_first_fleet_ship": (256, 256),
}
BUILDINGS = (GRANARY, TOMB, COLOSSEUM, GER, LIBRARY, MILL, CAVE, BOROBUDUR)

BG = "#3A2A1C"
#: A room of the grid (`W`, `H`, at the top of the file); the floor has 64 of
#: ground under it. In a room of two floors, `FLOOR` is the walk line of the
#: top one and `FLOOR + H` the ground.
FLOOR = H - 64
CEILING = 32
ROW_Y = {r: i * H for i, r in enumerate(ROW_ORDER)}

ROOMS_AT = {}
for _rid in CELLS:
    _c0, _c1, _rows = span(_rid)
    ROOMS_AT[_rid] = ((_c0 * W, ROW_Y[_rows[0]]), ((_c1 - _c0 + 1) * W, len(_rows) * H))
ROOMS_AT.update({rid: ((n * 1792, len(ROW_ORDER) * H + 400), (1600, 640)) for n, rid in enumerate(BUILDINGS)})
#: Borobudur is climbed: nine terraces, two rows high.
ROOMS_AT[BOROBUDUR] = (ROOMS_AT[BOROBUDUR][0], (1600, 2 * H))

#: One cue for each floor (region), so the music stays with the player who
#: walks east through the ages. A building takes the cue of its region,
#: except where its own place has its own mood (the tomb, the arena, the
#: mill, the cave). The Age of Sail and the Industrial Age are not one
#: region's music; each has its own cue. Every cue here is a History cue
#: (`history_*`): a cue of another dimension belongs to its own place (see
#: "Rules for new cues" in docs/planning/game/history-dimension.md).
AFRICA = "history_africa_first_footsteps"
CRESCENT = "history_crescent_between_the_rivers"
EUROPE = "history_europe_solstice_stones"
SOUTH_ASIA = "history_south_asia_monsoon_road"
EAST_ASIA = "history_east_asia_yellow_earth"
AMERICAS = "history_americas_land_bridge"
OCEANIA = "history_oceania_sahul"
#: The fort of the Door of No Return has its own quiet cue: no region's
#: music is right there.
NO_RETURN = "history_atlantic_no_return"
SE_ASIA = "history_southeast_asia_bronze_and_rain"
COURTS = "history_east_asia_ink_and_silk"
#: The cues of the Age of Sail, the Industrial Age and four buildings. Ska
#: for the empires at sea, electro-swing for the factory age, arena rock
#: for the arena, machine funk for the mill, trip-hop for the robbed tomb,
#: lo-fi for the painted cave.
SAIL = "history_age_of_sail_trade_winds"
INDUSTRY = "history_industrial_coal_and_swagger"
ARENA = "history_colosseum_bread_and_circuses"
LOOMS = "history_cotton_mill_spinning_jenny"
ROBBERS = "history_tomb_robbery_papyri"
OCHRE = "history_painted_cave_hands_on_the_wall"
#: Edo and Meiji: city pop, the floating world's own.
FLOATING = "history_japan_floating_world"
#: Polynesia after Rapa Nui: island reggae, the Pacific's own pop.
PACIFIC = "history_pacific_island_reggae"
#: The end of slavery in the Americas: the Haitian Revolution, Palmares, Rio 1888.
LIBERTY = "history_liberty_batucada"
#: Kongo and Ndongo: Congolese rumba, its guitars' 'sebene'.
SEBENE = "history_central_africa_sebene"
MUSIC = {
    "history_cradle": AFRICA,
    "history_southern_coast": AFRICA,
    "history_green_sahara": AFRICA,
    "history_nile_valley": AFRICA,
    "history_aksum_and_kush": AFRICA,
    "history_timbuktu_coast": AFRICA,
    "history_benin_city": AFRICA,
    "history_door_of_no_return": NO_RETURN,
    "history_ishango": AFRICA,
    "history_kongo": SEBENE,
    "history_ndongo": SEBENE,
    "history_congo_free_state": NO_RETURN,
    "history_levant": CRESCENT,
    "history_fertile_crescent": CRESCENT,
    "history_uruk": CRESCENT,
    "history_classical_shore": CRESCENT,
    "history_ice_age_europe": EUROPE,
    "history_first_farmers_of_europe": EUROPE,
    "history_megalith_builders": EUROPE,
    "history_celtic_frontier": EUROPE,
    "history_viking_north": EUROPE,
    "history_age_of_sail": SAIL,
    "history_industrial_age": INDUSTRY,
    "history_southern_route": SOUTH_ASIA,
    "history_mehrgarh": SOUTH_ASIA,
    "history_indus_cities": SOUTH_ASIA,
    "history_sahul": OCEANIA,
    "history_sulawesi": SE_ASIA,
    "history_austronesian_islands": SE_ASIA,
    "history_dong_son": SE_ASIA,
    "history_srivijaya": SE_ASIA,
    "history_jomon": EAST_ASIA,
    "history_taiwan": EAST_ASIA,
    "history_silla": EAST_ASIA,
    "history_song": COURTS,
    "history_joseon": COURTS,
    "history_heian": COURTS,
    "history_kamakura": COURTS,
    "history_edo": FLOATING,
    "history_meiji": FLOATING,
    "history_dhaka_muslin": SOUTH_ASIA,
    "history_company_raj": SOUTH_ASIA,
    "history_ekushey": SOUTH_ASIA,
    "history_amazonia": AMERICAS,
    "history_palmares": LIBERTY,
    "history_rio_1888": LIBERTY,
    "history_angkor": SE_ASIA,
    BOROBUDUR: SE_ASIA,
    "history_new_guinea_highlands": OCEANIA,
    "history_mammoth_steppe": EAST_ASIA,
    "history_yellow_river": EAST_ASIA,
    "history_shang_court": EAST_ASIA,
    "history_silk_road": EAST_ASIA,
    "history_mongol_steppe": EAST_ASIA,
    "history_beringia": AMERICAS,
    "history_first_maize": AMERICAS,
    "history_andean_highlands": AMERICAS,
    "history_caral": AMERICAS,
    "history_olmec_heartland": AMERICAS,
    "history_maya_city": AMERICAS,
    "history_taino_islands": AMERICAS,
    "history_haitian_revolution": LIBERTY,
    "history_lapita_voyagers": OCEANIA,
    "history_wayfinders": OCEANIA,
    "history_rapa_nui": OCEANIA,
    "history_tonga_samoa": PACIFIC,
    "history_aotearoa": PACIFIC,
    "history_waitangi": PACIFIC,
    "history_lake_mungo": OCEANIA,
    "history_budj_bim": OCEANIA,
    "history_marianas": PACIFIC,
    "history_nan_madol": OCEANIA,
    "history_marshalls": PACIFIC,
    "history_yap": OCEANIA,
    "history_nauru": OCEANIA,
    "history_bikini": NO_RETURN,
    "history_sydney_cove": OCEANIA,
    GRANARY: CRESCENT,
    TOMB: ROBBERS,
    COLOSSEUM: ARENA,
    GER: EAST_ASIA,
    LIBRARY: AFRICA,
    MILL: LOOMS,
    CAVE: OCHRE,
}
_foreign = sorted(cue for cue in set(MUSIC.values()) if not cue.startswith("history_"))
assert not _foreign, f"History rooms play only History cues: {_foreign}"
BIOME = {
    "history_cradle": "history_savanna", "history_southern_coast": "history_savanna",
    "history_green_sahara": "history_green_sahara",
    "history_nile_valley": "history_nile", TOMB: "history_nile", "history_aksum_and_kush": "history_nile",
    "history_timbuktu_coast": "history_monsoon", LIBRARY: "history_monsoon",
    "history_benin_city": "history_benin",
    "history_door_of_no_return": "history_gold_coast",
    "history_ishango": "history_ishango", "history_kongo": "history_mbanza_kongo", "history_ndongo": "history_matamba",
    "history_congo_free_state": "history_congo_river_1900",
    "history_levant": "history_crescent", "history_fertile_crescent": "history_crescent", GRANARY: "history_crescent",
    "history_uruk": "history_crescent",
    "history_classical_shore": "history_classical", COLOSSEUM: "history_classical",
    "history_ice_age_europe": "history_ice_age", "history_mammoth_steppe": "history_ice_age",
    "history_beringia": "history_ice_age",
    "history_first_farmers_of_europe": "history_megalith", "history_megalith_builders": "history_megalith",
    "history_celtic_frontier": "history_northwoods", "history_viking_north": "history_northwoods",
    "history_age_of_sail": "history_sail",
    "history_industrial_age": "history_industrial", MILL: "history_industrial",
    "history_southern_route": "history_indus", "history_mehrgarh": "history_indus", "history_indus_cities": "history_indus",
    "history_sahul": "history_sahul",
    "history_sulawesi": "history_wallacea", "history_austronesian_islands": "history_austronesia",
    "history_dong_son": "history_red_river",
    "history_srivijaya": "history_strait", BOROBUDUR: "history_borobudur", "history_angkor": "history_angkor",
    "history_jomon": "history_jomon", "history_taiwan": "history_taiwan", "history_silla": "history_gyeongju",
    "history_song": "history_hangzhou", "history_joseon": "history_hanyang", "history_heian": "history_heian",
    "history_dhaka_muslin": "history_dhaka_river", "history_company_raj": "history_calcutta",
    "history_ekushey": "history_dhaka_spring",
    "history_kamakura": "history_kamakura", "history_edo": "ninja_village", "history_meiji": "history_meiji",
    "history_amazonia": "history_marajo", "history_palmares": "history_palmares", "history_rio_1888": "history_rio_1888",
    "history_new_guinea_highlands": "history_highlands",
    "history_yellow_river": "history_yellow_river", "history_shang_court": "history_yellow_river",
    "history_silk_road": "history_silk",
    "history_mongol_steppe": "history_steppe", GER: "history_steppe",
    "history_first_maize": "history_maize",
    "history_andean_highlands": "history_andes", "history_caral": "history_supe",
    "history_olmec_heartland": "history_olmec", "history_maya_city": "history_maya",
    "history_taino_islands": "history_caribbean",
    "history_haitian_revolution": "history_saint_domingue",
    "history_lapita_voyagers": "history_lapita", "history_wayfinders": "history_open_ocean",
    "history_rapa_nui": "history_rapa_nui",
    "history_tonga_samoa": "history_tonga", "history_aotearoa": "history_aotearoa", "history_waitangi": "history_waitangi",
    "history_lake_mungo": "history_willandra", "history_budj_bim": "history_budj_bim", "history_marianas": "history_marianas", "history_nan_madol": "history_nan_madol",
    "history_marshalls": "history_marshalls", "history_yap": "history_yap", "history_nauru": "history_nauru", "history_bikini": "history_bikini",
    "history_sydney_cove": "history_sydney_cove",
    CAVE: "history_painted_cave",
}

#: The box of each kind of creature (its whole size).
BOX = {
    "locust_swarm": (44, 36), "aurochs": (96, 70), "scorpion_man": (52, 72),
    "mummy": (34, 62), "scarab_beetle": (40, 28), "asp": (30, 40),
    "hoplite": (36, 64), "immortal": (34, 64), "vandal": (34, 60),
    "terracotta_warrior": (40, 72), "desert_bandit": (30, 58), "silk_moth": (44, 34),
    "horse_archer": (64, 64), "golden_eagle": (48, 34), "steppe_wolf": (60, 36),
    "inflated_coin": (40, 40), "coral_crab": (48, 30), "monsoon_squall": (48, 36),
    "scurvy_ghost": (36, 50), "kraken_arm": (60, 96), "privateer": (32, 60),
    "steam_automaton": (60, 80), "soot_sprite": (30, 30), "robber_baron": (34, 62),
    # The second pass.
    "hyena": (56, 40), "cave_lion": (80, 50), "hippo": (100, 64), "sea_raider": (32, 60),
    "woolly_mammoth": (130, 110), "cave_bear": (80, 64), "viking_raider": (34, 62),
    "tiger": (84, 48), "indus_unicorn": (64, 52), "taotie_spirit": (48, 48),
    "smilodon": (80, 50), "jaguar": (72, 42), "llama": (52, 64),
    "diprotodon": (110, 70), "megalania": (120, 40), "cassowary_history": (44, 70), "kiwi": (30, 26), "emu": (48, 84), "kooyang": (72, 20), "black_swan": (40, 50), "fanihi": (44, 28),
    # The third pass.
    "howler_monkey": (40, 44), "green_iguana": (72, 32), "coconut_crab": (64, 40),
    "frigatebird": (64, 40), "pacific_rat": (32, 20),
    # Wave A: the Atlantic world.
    "driver_ants": (72, 24), "napoleonic_grenadier": (34, 64),
    # Wave B: South America.
    "andean_condor": (80, 40),
    # Wave C: Southeast Asia.
    "sulawesi_warty_pig": (64, 40), "saltwater_crocodile": (120, 32),
    "water_monitor": (96, 24), "king_cobra": (48, 48),
    # Wave D: East Asia's coasts.
    "asian_black_bear": (72, 56), "japanese_macaque": (40, 40), "npc_ninja_shadow_duelist_eye_band": (32, 66), "giant_sable": (100, 70), "african_grey_parrot": (44, 36), "portuguese_arquebusier": (34, 64), "moa": (80, 136), "haast_eagle": (72, 48), "clouded_leopard": (80, 40),
    "tanuki": (48, 32),
    # Wave E: Bengal.
    "gharial": (120, 28), "rhesus_macaque": (36, 36),
    # Wave F: Brazil and Amazonia.
    "black_caiman": (112, 28), "capybara": (56, 36),
}

DOOR_W, DOOR_H = 48, 192
INSIDE_FLOOR = 576
BRIDGE_W = 224
#: The flags and levers of the ways through.
SLUICE = "history_sluice"
KNOWS_NOTHING = "history_knows_nothing"
CAN_ROAD, CANT_ROAD = "history_can_says_yes", "history_cant_says_maybe"
BOILER = "history_boiler"
FIRST_FIRE = "history_first_fire"
SOLSTICE = "history_solstice"
ORACLE = "history_oracle_bone"
UNICORN_SEAL = "history_unicorn_seal"
BALLCOURT_RING = "history_ballcourt_ring"
#: The Great Wall in the steppe (x0, x1), its top, and the gate in it.
WALL_X = (928, 1024)
WALL_TOP = FLOOR - 320
WALL_GATE = (952, 1000)
#: The two vigils.
TOMB_VIGIL = "history_tomb_vigil"
GAMES = "history_the_games"


# ---- Helpers -----------------------------------------------------------------


def enemy(rid, n, character, x, feet):
    """A creature whose feet (a flyer: the foot of its box) are at `feet`."""
    w, h = BOX[character]
    return entity("EnemySpawn", x, feet - h, w, h, name=f"{rid}_{character}_{n}", brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def lock_wall(wall_id, name, x, y, w, h, gated_by, look):
    """A wall drawn as `look` that stands until `gated_by` is true."""
    return entity("LockWall", x, y, w, h, id=wall_id, name=name, gated_by=gated_by, look=look)


def gate(wall_id, name, x, gated_by, look, floor=FLOOR):
    """A door-sized LockWall on `floor` at `x`, with a lintel over it to the
    ceiling, so that the only way past is through it."""
    return [
        solid(f"{wall_id}_lintel", x - 16, CEILING, DOOR_W + 32, floor - DOOR_H - CEILING),
        lock_wall(wall_id, name, x, floor - DOOR_H, DOOR_W, DOOR_H, gated_by, look),
    ]


def lever(switch_id, name, prompt, x, floor, action="ToggleFlag", target=""):
    """A lever on `floor`; its state is `world.switch_on <switch_id>`."""
    fields = dict(id=switch_id, name=name, prompt=prompt, action=action)
    if target:
        fields["target_encounter"] = target
    return entity("Switch", x, floor - 32, 24, 32, **fields)


def prop_at(name, kind, x, floor, w, h):
    """A prop of `w` x `h` with its foot in the middle of its bottom, at `x` on `floor`."""
    return prop(name, kind, x - w // 2, floor - h, w, h)


def home_at(name, kind, x, floor):
    """A home that a player can go into, with its middle at `x`. Its picture has
    a floor 6 units above its foot (`history_homes_props`)."""
    w, h = {"history_mammoth_bone_hut": (320, 256), "history_longhouse": (384, 256), "history_mud_hut": (256, 192)}[kind]
    return prop_at(name, kind, x, floor + (4 if kind == "history_mud_hut" else 6), w, h)


def chest(name, x, floor, reward):
    return entity("ChestSpawn", x - 38, floor - 58, 76, 58, name=name, reward=reward)


def npc(spec, x, floor, h, catalog=None):
    """A resident of the dimension: catalog id `npc_<spec>`, Yarn node `<spec>`."""
    return resident(catalog or f"npc_{spec}", spec, x, floor, h=h)


def crossing(rid, name, span, look, *, w=160, speed=90.0, top=FLOOR - 8, hazard=True):
    """Place a platform that moves across a gap. Add a hazard if requested."""
    x0, x1 = span
    entities = []
    if hazard:
        entities.append(entity("HazardBlock", x0, H - 16, x1 - x0, 16, name=name))
    entities.append(
        entity("MovingPlatform", x0 + 8, top, w, 16, id=f"{rid}_{look}", name=look.replace("history_", "the ").replace("_", " "),
               speed=speed, sweep_dx=float(x1 - x0 - w - 16), one_way=True, visual=look)
    )
    return entities, span


def solids_beside(name, gaps, y, h, w=W):
    """Solids from 0 to `w` at `y`, `h` high, with `gaps` (x0, x1) left open."""
    out, x = [], 0
    for n, (g0, g1) in enumerate(sorted(gaps)):
        if g0 > x:
            out.append(solid(f"{name}_{n}", x, y, g0 - x, h))
        x = max(x, g1)
    if x < w:
        out.append(solid(f"{name}_end", x, y, w - x, h))
    return out


def vertical_edge(zone, name, x0, x1, y, to_room, to_zone):
    """An edge exit across the top (`y` 0) or the bottom of a room."""
    return entity("LoadingZone", x0, y, x1 - x0, 16, id=zone, name=name, activation="EdgeExit", target_room=to_room,
                  target_zone=to_zone, bidirectional=True)


#: The tower of ledges under a hole in a ceiling. A jump rises about 88, so
#: the ledges are `TOWER_RISE` apart. A jump from the top ledge puts the head
#: (48 over the feet) into the edge in the ceiling (0 to 16): 144 - 48 - 88 is
#: under 16. A player who comes down arrives with the feet at 115 (the edge
#: arrival is 92 under the top) and falls onto it.
TOWER_RISE = 72
TOWER_TOP = 144
TOWER_LEDGE = 128
TOWER_STEP = 56


def tower(name, hole_x, ground, w):
    """The ledges up from `ground` to a hole in the ceiling at `hole_x`: the
    top one under the hole, the ones under it to the right and the left in
    turn, so the way up is a zig-zag of jumps and not a ladder."""
    mid = hole_x + HOLE // 2
    lo, hi = WALL + TOWER_LEDGE // 2 + 8, w - WALL - TOWER_LEDGE // 2 - 8
    out = []
    for n, y in enumerate(range(TOWER_TOP, ground - TOWER_RISE + 1, TOWER_RISE)):
        x = mid if n == 0 else mid + (TOWER_STEP if n % 2 else -TOWER_STEP)
        x = min(max(x, lo), hi)
        out.append(ledge(f"{name}_{n}", x - TOWER_LEDGE // 2, y, TOWER_LEDGE))
    return out


def blurb(rid, x):
    """The development blurb (`blurbs.py`): two lines at the top of the room,
    over `x`, under the room's title (`district_kit.room`, at 40): where and
    when, and a fact."""
    out = []
    for n, text in enumerate(BLURB[rid]):
        w = len(text) * 9 + 24
        out.append(entity("DebugLabel", x - w // 2, 64 + n * 24, w, 24, name=f"{rid}_blurb_{n}", text=text,
                          category="Room"))
    return out


def grid_room(rid, title, entities, gaps=(), blurb_x=None, *, extra=""):
    """A room of the grid: its ground (open at `gaps`, and at each way down
    under a one-way hatch), its ceiling (open at each way up, over a tower
    of ledges), its walls, the side exits to the ages before and after it on
    each of its rows, the ways to the rows above and below, its blurb, and
    `entities`. A room of two rows has a side exit at the walk line of each
    row that has a neighbour; the room's own terrain must reach it."""
    c0, c1, rows = span(rid)
    w, h = ROOMS_AT[rid][1]
    ground = h - 64
    floor_gaps = list(gaps)
    ceiling_gaps = []
    e = []
    for upper, x in _ups(rid):
        ceiling_gaps.append((x, x + HOLE))
        e.append(vertical_edge(up_zone(rid, upper), "up", x, x + HOLE, 0, upper, down_zone(upper, rid)))
        # A way up is in the top row: its tower rises from that row's floor.
        e += tower(f"tower_to_{upper}", x, H - 64, w)
    for lower, x in _downs(rid):
        floor_gaps.append((x, x + HOLE))
        # A hatch over the hole: walk over it, or drop through it.
        e.append(ledge("hatch", x, ground, HOLE))
        e.append(vertical_edge(down_zone(rid, lower), "down through the hatch", x, x + HOLE, h - 16, lower,
                               up_zone(lower, rid)))
    e += solids_beside("ground", floor_gaps, ground, h - ground, w)
    e += solids_beside("ceiling", ceiling_gaps, 0, CEILING, w)
    for side, col, x, after in (("west", c0 - 1, 0, "east"), ("east", c1 + 1, w - WALL, "west")):
        openings = []
        for i, r in enumerate(rows):
            other = GRID.get((col, r))
            if other is None or other == rid:
                continue
            walk = i * H + FLOOR
            # Keep the ceiling of each row and the rock between two exits.
            top = i * H + CEILING
            openings.append((top, walk))
            word = "back in time" if side == "west" else "forward in time"
            e.append(edge(side_zone(rid, side, r), word, x, walk, other, side_zone(other, after, r), open_from=top))
        e += [solid(f"{side}_wall_{n}", x, y0, WALL, y1 - y0)
              for n, (y0, y1) in enumerate(_beside(CEILING, ground, openings)) if y1 > y0]
    e += blurb(rid, w // 2 if blurb_x is None else blurb_x)
    at, size = ROOMS_AT[rid]
    return rid, room(rid, e + entities, at=at, size=size, biome=BIOME[rid], music=MUSIC[rid], bg=BG, title=title,
                     generator=GENERATOR, dangerous=True, extra=extra)


def side_zone(rid, side, r):
    """The id of `rid`'s side exit on `side` at row `r`: `<rid>_<side>`, or,
    when that side has an exit on more than one row, `<rid>_<side>_<row>`."""
    c0, c1, rows = span(rid)
    col = c0 - 1 if side == "west" else c1 + 1
    exits = [row for row in rows if GRID.get((col, row)) not in (None, rid)]
    return f"{rid}_{side}" if len(exits) <= 1 else f"{rid}_{side}_{rows.index(r)}"


def _beside(y0, y1, holes):
    """The spans from `y0` to `y1` that `holes` (top, bottom) leave."""
    out, y = [], y0
    for top, bottom in sorted(holes):
        out.append((y, top))
        y = max(y, bottom)
    out.append((y, y1))
    return out


def building(rid, back_to, back_zone, title, extra):
    """A building by a door: its floor, ceiling and walls, the door back out
    at its west end, its blurb, and `extra`."""
    w, h = ROOMS_AT[rid][1]
    g = INSIDE_FLOOR
    e = [
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, CEILING),
        solid("west_wall", 0, CEILING, WALL, g - CEILING),
        solid("east_wall", w - WALL, CEILING, WALL, g - CEILING),
        door(f"{rid}_door", "back out", 40, g, back_to, back_zone),
        start(rid, 140, g),
        *blurb(rid, w // 2),
        *extra,
    ]
    at, size = ROOMS_AT[rid]
    return rid, room(rid, e, at=at, size=size, biome=BIOME[rid], music=MUSIC[rid], bg=BG, title=title,
                     generator=GENERATOR)


def vigil(rid, back_to, back_zone, title, encounter, *, bell, store_name, chest_name, signs):
    """A building that a vigil shuts: the shutter, the strip that starts it,
    the bell that makes it ready again, and a store room whose grille opens
    when it is over."""
    g = INSIDE_FLOOR
    store = 1312
    extra = [
        entity("LockWall", 176, CEILING, 32, g - CEILING, id=f"{rid}_lock", name="the shutter", look="temple_gate_iron"),
        entity("EncounterTrigger", 320, CEILING, 64, g - CEILING, id=encounter, name=f"{encounter}_trigger",
               camera_zoom=1.2),
        lever(f"{rid}_again", bell, "Ring for it again", 140, g, action="ResetEncounter", target=encounter),
        solid("store_wall", store, CEILING, 32, g - 128 - CEILING),
        lock_wall(f"{rid}_store_grille", store_name, store, g - 128, 32, 128, f"encounter.cleared {encounter}",
                  "temple_gate_iron"),
        chest(chest_name, 1478, g, "currency:150"),
        *signs,
    ]
    return building(rid, back_to, back_zone, title, extra)


# ---- R6: Africa --------------------------------------------------------------


def cradle():
    """The Great Rift Valley, 300,000 years ago: the start of everyone. The
    ring and Clio; the footprints at Laetoli; the first fire. A thorn boma
    keeps the hyenas out until the fire is lit (`history_first_fire`)."""
    rid = "history_cradle"
    e = [
        start(rid, 520, FLOOR),
        *gates.as_ron(gates.ring("Cradle Gate", "history_cradle_gate", 112, FLOOR, "the gate")),
        *gates.as_ron(gates.terminal("Cradle Gate", "history_gate_terminal", 416, FLOOR)),
        sign("cradle_sign_gate", 256, FLOOR - 340, "DYNASTIC: the gate at the start of everyone", 380),
        npc("history_clio", 620, FLOOR, 66),
        prop_at("acacia_1", "history_acacia", 780, FLOOR, 192, 192),
        npc("history_lucy", 900, FLOOR, 43),
        prop_at("footprints", "history_laetoli_footprints", 1080, FLOOR, 128, 24),
        npc("history_mary_leaky", 1240, FLOOR, 62),
        sign("cradle_sign_footprints", 1080, FLOOR - 120, "LAETOLI: two people walked here, 3.6 million years ago", 480),
        prop_at("campfire", "history_campfire", 1400, FLOOR, 64, 64),
        lever(FIRST_FIRE, "the fire drill", "Make fire", 1460, FLOOR),
        sign("cradle_sign_fire", 1420, FLOOR - 160, "FIRE: people tended it long before this. Warm food, fewer hyenas.", 609),
        *gate("history_thorn_boma", "the thorn boma", 1640, f"world.switch_on {FIRST_FIRE}", "history_thorn_boma"),
        sign("cradle_sign", 1400, 140, "THE CRADLE: the Great Rift Valley, 300,000 years ago", 500),
        enemy(rid, 1, "hyena", 1900, FLOOR),
        ledge("escarpment_a", 2000, FLOOR - 80, 192),
        ledge("escarpment_b", 2220, FLOOR - 160, 192),
        enemy(rid, 2, "hyena", 2300, FLOOR),
        prop_at("acacia_2", "history_acacia", 2480, FLOOR, 192, 192),
        sign("cradle_sign_east", 2560, FLOOR - 220, "EAST: the rest of history", 300),
    ]
    return grid_room(rid, "THE CRADLE", e)


def southern_coast():
    """The southern coast, 75,000 years ago: shellfish, ochre and the first
    art. The way up is the way out of Africa, into the Levant."""
    rid = "history_southern_coast"
    up = LINKS[(1, 5)]
    e = [
        start(rid, 160, FLOOR),
        prop_at("acacia", "history_acacia", 320, FLOOR, 192, 192),
        npc("history_ochre_artist", 520, FLOOR, 63),
        prop_at("rock_art", "history_rock_art", 700, FLOOR, 128, 96),
        sign("coast_sign_ochre", 600, FLOOR - 200, "BLOMBOS CAVE: a pattern scratched in ochre, 75,000 years ago", 540),
        enemy(rid, 1, "hyena", 980, FLOOR),
        ledge("dune_a", 1120, FLOOR - 80, 192),
        ledge("dune_b", 1340, FLOOR - 160, 192),
        enemy(rid, 1, "cave_lion", 1500, FLOOR),
        prop_at("campfire", "history_campfire", 1800, FLOOR, 64, 64),
        sign("coast_sign", 1400, 140, "THE SOUTHERN COAST: shellfish, ochre and the first art", 480),
        sign("coast_sign_out", up + HOLE // 2, FLOOR - 260, "UP: OUT OF AFRICA. Everyone you know came this way.", 480),
        enemy(rid, 2, "hyena", 2400, FLOOR),
        prop_at("acacia_2", "history_acacia", 2600, FLOOR, 192, 192),
    ]
    return grid_room(rid, "THE SOUTHERN COAST", e)


def green_sahara():
    """The Sahara when it was green, 7,000 BCE: a lake where the desert is
    now, cattle and rock paintings. A reed boat carries you over the lake."""
    rid = "history_green_sahara"
    stuff, gap = crossing(rid, "the lake (hippos)", (1100, 1800), "history_reed_boat")
    e = [
        *stuff,
        start(rid, 480, FLOOR),
        sign("sahara_sign_up", 248, FLOOR - 260, "UP: the Fertile Crescent (cattle went both ways)", 420),
        npc("history_cattle_herder", 620, FLOOR, 68),
        prop_at("rock_art", "history_rock_art", 820, FLOOR, 128, 96),
        enemy(rid, 1, "hippo", 960, FLOOR),
        sign("sahara_sign_lake", 1450, FLOOR - 240, "LAKE MEGACHAD: bigger than the Caspian Sea, 7,000 BCE", 520),
        sign("sahara_sign_herding", 640, FLOOR - 220, "CATTLE FIRST: Africa's own grains, sorghum and millet, were farmed later, to the south.", 807),
        sign("sahara_sign", 1400, 140, "THE GREEN SAHARA: before the desert, there were lakes", 480),
        enemy(rid, 2, "hippo", 1960, FLOOR),
        ledge("rock_a", 2120, FLOOR - 80, 160),
        ledge("rock_b", 2300, FLOOR - 160, 160),
        enemy(rid, 1, "locust_swarm", 2400, FLOOR - 320),
        prop_at("rock_art_2", "history_rock_art", 2560, FLOOR, 128, 96),
    ]
    return grid_room(rid, "THE GREEN SAHARA", e, gaps=[gap])


def nile():
    rid = "history_nile_valley"
    stuff, gap = crossing(rid, "the crocodiles", (1000, 1800), "history_felucca")
    e = [
        *stuff,
        start(rid, 560, FLOOR),
        npc("history_hatshepsut_hats", 340, FLOOR, 64),
        prop_at("obelisk", "history_obelisk", 460, FLOOR, 48, 224),
        enemy(rid, 1, "scarab_beetle", 600, FLOOR),
        prop_at("papyrus_1", "history_papyrus", 720, FLOOR, 64, 96),
        enemy(rid, 1, "asp", 840, FLOOR),
        prop_at("papyrus_2", "history_papyrus", 940, FLOOR, 64, 96),
        sign("nile_sign_up", 224, FLOOR - 300, "UP: Uruk (they trade with us)", 300),
        sign("nile_sign_river", 1400, FLOOR - 240, "THE NILE: floods every year, on schedule, unlike the rest of history", 560),
        sign("nile_sign", 1400, 140, "THE NILE: 3,000 years of the same hats", 420),
        prop_at("papyrus_3", "history_papyrus", 1860, FLOOR, 64, 96),
        enemy(rid, 2, "scarab_beetle", 1960, FLOOR),
        prop_at("statue", "history_pharaoh_statue", 2080, FLOOR, 128, 224),
        npc("history_ramesses_pretty_good", 2220, FLOOR, 68),
        prop_at("jars", "history_canopic_jars", 2330, FLOOR, 80, 48),
        ledge("pyramid_step_a", 2300, FLOOR - 64, 240),
        ledge("pyramid_step_b", 2360, FLOOR - 128, 120),
        enemy(rid, 1, "mummy", 2500, FLOOR),
        enemy(rid, 2, "asp", 2400, FLOOR - 128),
        door("nile_tomb_door", "into the pyramid", 2640, FLOOR, TOMB, f"{TOMB}_door"),
        sign("nile_sign_tomb", 2560, FLOOR - 260, "PYRAMID: do not disturb (this means you)", 380),
    ]
    return grid_room(rid, "THE NILE", e, gaps=[gap])


def tomb():
    g = INSIDE_FLOOR
    return vigil(TOMB, "history_nile_valley", "nile_tomb_door", "THE PYRAMID TOMB", TOMB_VIGIL, bell="the priest's bell",
                 store_name="the grille of the treasure room", chest_name="the pharaoh's luggage for the afterlife",
                 signs=[
                     prop_at("jars", "history_canopic_jars", 640, g, 80, 48),
                     ledge("sarcophagus_ledge", 820, g - 96, 200),
                     prop_at("statue", "history_pharaoh_statue", 1120, g, 128, 224),
                     sign("tomb_sign", 800, 124, "THE PYRAMID TOMB: everything you need for the afterlife, packed", 560),
                     sign("tomb_sign_curse", 1440, g - 200, "THE CURSE: mostly a rumour", 300),
                 ])


def aksum():
    """Aksum and Kush, 300 BCE to 600 CE: the pyramids of Meroë, the
    kandakes who fought Rome to a draw, the stelae of Aksum. The way up is
    the Red Sea road to Rome."""
    rid = "history_aksum_and_kush"
    up = LINKS[(4, 5)]
    e = [
        start(rid, 160, FLOOR),
        prop_at("stele_1", "history_aksum_stele", 340, FLOOR, 48, 224),
        npc("history_kandake_can_do", 520, FLOOR, 67),
        enemy(rid, 1, "asp", 760, FLOOR),
        prop_at("obelisk", "history_obelisk", 900, FLOOR, 48, 224),
        sign("aksum_sign_up", up + HOLE // 2, FLOOR - 260, "UP: Rome, by the Red Sea", 300),
        enemy(rid, 1, "mummy", 1500, FLOOR),
        ledge("pyramid_step_a", 1600, FLOOR - 80, 240),
        ledge("pyramid_step_b", 1680, FLOOR - 160, 120),
        sign("aksum_sign_meroe", 1720, FLOOR - 280, "MEROË: more pyramids than Egypt, and smaller, and steeper", 520),
        sign("aksum_sign", 1400, 140, "AKSUM AND KUSH: the kingdoms up the Nile", 440),
        enemy(rid, 2, "scarab_beetle", 2100, FLOOR),
        prop_at("stele_2", "history_aksum_stele", 2300, FLOOR, 48, 224),
        enemy(rid, 2, "asp", 2480, FLOOR),
        prop_at("stele_3", "history_aksum_stele", 2620, FLOOR, 48, 224),
        sign("aksum_sign_east", 2480, FLOOR - 340, "FORWARD: Mali, by the atlas's road; Aksum and Mali never met.", 573),
    ]
    return grid_room(rid, "AKSUM AND KUSH", e)


def timbuktu():
    rid = "history_timbuktu_coast"
    stuff, gap = crossing(rid, "the sea", (1500, 2300), "history_dhow", speed=110.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("tower_1", "history_mud_tower", 260, FLOOR, 96, 224),
        npc("history_mansa_moolah", 420, FLOOR, 68),
        prop_at("gold", "history_gold_pile", 520, FLOOR, 64, 32),
        door("timbuktu_library_door", "into the library", 620, FLOOR, LIBRARY, f"{LIBRARY}_door"),
        sign("timbuktu_sign_library", 644, FLOOR - 150, "THE LIBRARIES OF TIMBUKTU", 300),
        prop_at("salt", "history_salt_slabs", 780, FLOOR, 64, 48),
        enemy(rid, 1, "inflated_coin", 900, FLOOR - 200),
        enemy(rid, 2, "inflated_coin", 1060, FLOOR - 300),
        prop_at("tower_2", "history_mud_tower", 1180, FLOOR, 96, 224),
        ledge("tower_beam", 1240, FLOOR - 96, 160),
        sign("timbuktu_sign_gold", 900, FLOOR - 400, "PRICE OF GOLD: falling (he is in town)", 380),
        sign("timbuktu_sign", 1400, 140, "TIMBUKTU TO THE MONSOON COAST: salt north, gold south, books everywhere", 640),
        enemy(rid, 1, "coral_crab", 1400, FLOOR),
        sign("timbuktu_sign_sea", 1900, FLOOR - 240, "THE MONSOON: east in summer, west in winter. Plan ahead.", 520),
        sign("timbuktu_sign_fold", 1900, FLOOR - 360, "THE SWAHILI COAST: 5,000 km east of Timbuktu. The atlas folds the map.", 654),
        enemy(rid, 1, "monsoon_squall", 1900, FLOOR - 112),
        enemy(rid, 2, "monsoon_squall", 2200, FLOOR - 144),
        enemy(rid, 2, "coral_crab", 2420, FLOOR),
        npc("history_zheng_hey", 2560, FLOOR, 68),
        prop_at("manuscripts", "history_manuscripts", 2660, FLOOR, 64, 48),
    ]
    return grid_room(rid, "TIMBUKTU AND THE MONSOON COAST", e, gaps=[gap])


def library():
    g = INSIDE_FLOOR
    extra = [
        prop_at("manuscripts_1", "history_manuscripts", 340, g, 64, 48),
        npc("history_ibn_batootah", 480, g, 68),
        ledge("shelf_a", 640, g - 96, 200),
        prop_at("manuscripts_2", "history_manuscripts", 740, g - 96, 64, 48),
        ledge("shelf_b", 900, g - 176, 200),
        prop_at("gold", "history_gold_pile", 1160, g, 64, 32),
        chest("a manuscript worth more than gold", 1420, g, "currency:150"),
        sign("library_sign", 800, 124, "THE LIBRARY OF TIMBUKTU: astronomy, law, medicine, poems", 520),
        sign("library_sign_gold", 1160, g - 120, "GOLD (worth less than the books)", 340),
    ]
    return building(LIBRARY, "history_timbuktu_coast", "timbuktu_library_door", "THE LIBRARY OF TIMBUKTU", extra)


def benin_city():
    """Benin City, the capital of the kingdom of Benin (the Edo people),
    about 1200-1897 CE: its walls of earth (the iya), the guild of brass
    casters, the Oba's palace with its brass plaques, and Iyoba Idia, the
    first queen mother. At the east end, a plain sign says what came in
    1897."""
    rid = "history_benin_city"
    e = [
        start(rid, 160, FLOOR),
        # The iya: a bank of earth. Up the step and over it.
        ledge("iya_step", 300, FLOOR - 80, 112),
        solid("iya_bank", 420, FLOOR - 144, 176, 144),
        sign("benin_sign_walls_a", 508, FLOOR - 340, "THE WALLS OF BENIN: banks and ditches dug by hand over centuries,", 600),
        sign("benin_sign_walls_b", 508, FLOOR - 312, "thousands of kilometres of them round the city and its villages", 580),
        npc("history_brass_caster", 720, FLOOR, 64),
        prop_at("furnace", "history_brass_furnace", 840, FLOOR, 80, 96),
        sign("benin_sign_wax", 860, FLOOR - 220, "LOST WAX: shape it in wax, coat it in clay, melt the wax out, pour in brass", 680),
        prop_at("manillas", "history_manillas", 1060, FLOOR, 64, 32),
        sign("benin_sign_manillas", 1040, FLOOR - 120, "MANILLAS: Portuguese brass, melted down for art", 440),
        enemy(rid, 1, "driver_ants", 1160, FLOOR),
        sign("benin_sign", 1400, 140, "BENIN CITY: the walls, the brass casters and the court of the Oba, 1200-1897 CE", 700),
        sign("benin_sign_palace", 1600, FLOOR - 340, "THE OBA'S PALACE: walls of red earth, a brass bird on every turret", 600),
        prop_at("palace", "history_benin_palace", 1560, FLOOR, 256, 192),
        ledge("palace_roof_a", 1460, FLOOR - 112, 192),
        ledge("palace_roof_b", 1560, FLOOR - 224, 128),
        chest("cowries (the money of Benin)", 1624, FLOOR - 224, "currency:100"),
        prop_at("plaque_1", "history_benin_plaque", 1760, FLOOR - 48, 48, 64),
        prop_at("plaque_2", "history_benin_plaque", 1830, FLOOR - 48, 48, 64),
        prop_at("plaque_3", "history_benin_plaque", 1900, FLOOR - 48, 48, 64),
        sign("benin_sign_plaques", 1830, FLOOR - 160, "THE PLAQUES: the court's history, in brass", 400),
        npc("history_iyoba_idia", 2010, FLOOR, 63),
        sign("benin_sign_idia", 2010, FLOOR - 260, "IYOBA IDIA: she raised an army and won her son's war. The first queen mother.", 700),
        enemy(rid, 2, "driver_ants", 2160, FLOOR),
        enemy(rid, 1, "asp", 2280, FLOOR),
        npc("history_lord_finders_keepers", 2480, FLOOR, 70),
        prop_at("case", "history_museum_case", 2600, FLOOR, 80, 112),
        sign("benin_sign_1897_a", 2380, FLOOR - 360, "1897: a British force burned Benin City and carried off its brass and ivory,", 680),
        sign("benin_sign_1897_b", 2380, FLOOR - 332,
             "thousands of works. They fill museums in Europe and America. A few have come home.", 750),
    ]
    return grid_room(rid, "BENIN CITY", e)


# ---- R6½: Central Africa -------------------------------------------------------


def ishango():
    """Ishango, where the Semliki river leaves Lake Edward, about 20,000
    years ago: fishers and hunters, and the Ishango bone, with columns of
    notches that may be counting. Down the river, at Katanda, barbed bone
    harpoons perhaps 90,000 years old. Up: Blombos and the southern coast."""
    rid = "history_ishango"
    up = LINKS[(1, 6)]
    river = (1100, 1500)
    e = [
        start(rid, 160, FLOOR),
        npc("history_katanda_fisher", 400, FLOOR, 66),
        prop_at("harpoons", "history_bone_harpoons", 560, FLOOR, *G_PROP["history_bone_harpoons"]),
        sign("ishango_sign_harpoons", 480, FLOOR - 220, "KATANDA, down this river: barbed bone harpoons, perhaps 90,000 years old", 700),
        enemy(rid, 1, "hippo", 900, FLOOR),
        # The Semliki's shallows: stepping stones, and hippos in the water.
        entity("HazardBlock", river[0], H - 16, river[1] - river[0], 16, name="the Semliki river (hippos)"),
        ledge("stone_a", 1080, FLOOR - 40, 96),
        ledge("stone_b", 1230, FLOOR - 56, 96),
        ledge("stone_c", 1400, FLOOR - 40, 120),
        sign("ishango_sign_river", 1300, FLOOR - 200, "THE SEMLIKI: step on the stones, not on the hippos", 500),
        npc("history_ishango_carver", 1720, FLOOR, 63),
        prop_at("bone", "history_ishango_bone", 1860, FLOOR, *G_PROP["history_ishango_bone"]),
        sign("ishango_sign_bone", 1800, FLOOR - 400, "THE ISHANGO BONE, about 20,000 years old: three columns of notches", 640),
        sign("ishango_sign_primes", 1800, FLOOR - 300, "ONE COLUMN: 11, 13, 17, 19, the primes between 10 and 20. Maybe.", 640),
        sign("ishango_sign_moon", 1800, FLOOR - 272, "Or the days of the moon. Or a good grip on a tool.", 520),
        sign("ishango_sign_brussels", 1800, FLOOR - 180, "IT LIVES IN BRUSSELS NOW", 280),
        prop_at("campfire", "history_campfire", 2000, FLOOR, 64, 64),
        sign("ishango_sign_up", up + HOLE // 2, FLOOR - 470, "UP: Blombos, and the first patterns in ochre", 440),
        enemy(rid, 1, "hyena", 2450, FLOOR),
        sign("ishango_sign", 1400, 140, "ISHANGO: the counting bone, 20,000 years ago", 460),
    ]
    return grid_room(rid, "ISHANGO", e, gaps=[river])


def kongo():
    """Mbanza Kongo, capital of the kingdom of Kongo, about 1520: raffia
    cloth so fine that Europeans called it velvet, and nzimbu shells for
    money. King Afonso I took the Portuguese faith and its learning, and
    in 1526 wrote to Lisbon against the slave trade. In 1608 Kongo's
    ambassador reached Rome. Up: Benin, which met the Portuguese in the
    same decade (the 1480s)."""
    rid = "history_kongo"
    up = LINKS[(6, 6)]
    e = [
        start(rid, 160, FLOOR),
        prop_at("house", "history_kongo_house", 380, FLOOR, *G_PROP["history_kongo_house"]),
        npc("history_raffia_weaver", 600, FLOOR, 62),
        prop_at("loom", "history_raffia_loom", 730, FLOOR, *G_PROP["history_raffia_loom"]),
        sign("kongo_sign_raffia", 640, FLOOR - 230, "KONGO CLOTH: raffia so fine that Europeans called it velvet", 600),
        prop_at("nzimbu", "history_nzimbu_basket", 900, FLOOR, *G_PROP["history_nzimbu_basket"]),
        sign("kongo_sign_nzimbu", 900, FLOOR - 140, "NZIMBU: shell money, gathered only for the king", 480),
        enemy(rid, 1, "driver_ants", 1080, FLOOR),
        sign("kongo_sign_up", up + HOLE // 2, FLOOR - 400, "UP: Benin, which met the Portuguese in the same decade", 560),
        enemy(rid, 1, "african_grey_parrot", 1480, FLOOR - 220),
        # The king's enclosure: up the walls of woven palm.
        ledge("enclosure_a", 1520, FLOOR - 80, 160),
        ledge("enclosure_b", 1620, FLOOR - 160, 160),
        chest("a square of Kongo velvet", 1700, FLOOR - 160, "currency:120"),
        npc("history_afonso_i", 1860, FLOOR, 66),
        prop_at("letter", "history_afonso_letter", 1990, FLOOR, *G_PROP["history_afonso_letter"]),
        sign("kongo_sign_letter", 1900, FLOOR - 300, "1526: AFONSO I wrote to Portugal: 'each day the traders take our people'", 720),
        sign("kongo_sign_letter_b", 1900, FLOOR - 272, "Portugal did not stop it.", 300),
        npc("history_ne_vunda", 2250, FLOOR, 66),
        sign("kongo_sign_vunda", 2250, FLOOR - 180, "1608: KONGO'S AMBASSADOR reached Rome, and died there days after", 640),
        enemy(rid, 2, "driver_ants", 2480, FLOOR),
        sign("kongo_sign", 1400, 140, "MBANZA KONGO: the kingdom of Kongo, about 1390-1665 CE", 560),
    ]
    return grid_room(rid, "KONGO", e)


def ndongo():
    """Ndongo and Matamba (Angola), 1622-1663: Queen Nzinga Mbande, who
    made the governor of Luanda treat with her as an equal in 1622, then
    fought Portugal for thirty years, with the Dutch for a time, from the
    war camps (kilombo) of Matamba. Her sister Kifunji spied for her from
    inside Luanda. The Kwanza by dugout; arquebusiers; a plain sign for
    the trade that took Ndongo's people to Brazil and to Virginia."""
    rid = "history_ndongo"
    stuff, gap = crossing(rid, "the Kwanza (crocodiles)", (1400, 2000), "history_dugout_canoe", w=176)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        enemy(rid, 1, "giant_sable", 480, FLOOR),
        prop_at("baobab", "history_baobab", 760, FLOOR, *G_PROP["history_baobab"]),
        ledge("baobab_low", 660, FLOOR - 112, 120),
        ledge("baobab_high", 792, FLOOR - 216, 90),
        chest("water kept in a hollow baobab", 840, FLOOR - 216, "currency:120"),
        prop_at("chair", "history_luanda_chair", 1060, FLOOR, *G_PROP["history_luanda_chair"]),
        npc("history_nzinga", 1200, FLOOR, 64),
        sign("ndongo_sign_chair_a", 1120, FLOOR - 330, "LUANDA, 1622: the governor sat in a chair and gave her a mat on the floor.", 700),
        sign("ndongo_sign_chair_b", 1120, FLOOR - 302, "Nzinga's servant knelt, and Nzinga sat on her, eye to eye with him.", 660),
        sign("ndongo_sign_kwanza", 1700, FLOOR - 260, "THE KWANZA: the river the slave traders followed inland", 520),
        sign("ndongo_sign_1619", 1700, FLOOR - 400, "1619: the first Africans in English Virginia were taken from Ndongo", 660),
        npc("history_funji", 2140, FLOOR, 62),
        sign("ndongo_sign_funji", 2140, FLOOR - 200, "KIFUNJI, her sister, spied on the Portuguese from inside Luanda", 620),
        enemy(rid, 1, "portuguese_arquebusier", 2320, FLOOR),
        enemy(rid, 2, "portuguese_arquebusier", 2520, FLOOR),
        prop_at("kilombo", "history_kilombo_gate", 2640, FLOOR, *G_PROP["history_kilombo_gate"]),
        sign("ndongo_sign_kilombo", 2420, FLOOR - 330, "KILOMBO: a war camp. In Brazil a free town is a quilombo.", 580),
        sign("ndongo_sign", 1400, 140, "NDONGO AND MATAMBA: Queen Nzinga's thirty years' war, 1624-1663 CE", 660),
    ]
    return grid_room(rid, "NDONGO AND MATAMBA", e, gaps=[gap])


def congo_free_state():
    """The Congo Free State, 1885-1908: the private property of King
    Leopold II of Belgium, who never went there. Wild rubber for the
    world's new tyres, taken by quota and terror. A sober room: no
    creatures, and the people in it are witnesses. George Washington
    Williams (1890), William Sheppard (1899), Alice Seeley Harris (1904)
    and a rubber gatherer. A steamer like the one Conrad captained."""
    rid = "history_congo_free_state"
    stuff, gap = crossing(rid, "the Congo river", (1100, 1800), "history_congo_steamer", w=179, speed=60.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        sign("free_state_sign_leopold", 400, FLOOR - 420, "LEOPOLD II owned the Congo himself, 1885-1908. He never went there.", 660),
        npc("history_george_washington_williams", 420, FLOOR, 68),
        sign("free_state_sign_williams", 420, FLOOR - 240, "1890: GEORGE WASHINGTON WILLIAMS came to see, and wrote to the king.", 660),
        sign("free_state_sign_williams_b", 420, FLOOR - 212, "To Washington he wrote: 'crimes against humanity'.", 520),
        prop_at("vine", "history_rubber_vine", 720, FLOOR, *G_PROP["history_rubber_vine"]),
        npc("history_rubber_gatherer", 860, FLOOR, 65),
        sign("free_state_sign_rubber", 780, FLOOR - 340, "WILD RUBBER, for the world's new tyres. Each village had a quota,", 640),
        sign("free_state_sign_rubber_b", 780, FLOOR - 312, "and soldiers to make it pay. They took hostages, and they killed.", 640),
        sign("free_state_sign_conrad", 1450, FLOOR - 260, "1890: JOSEPH CONRAD took a steamer up this river. He wrote Heart of Darkness.", 740),
        npc("history_william_sheppard", 1960, FLOOR, 68),
        sign("free_state_sign_sheppard", 1960, FLOOR - 200, "1899: WILLIAM SHEPPARD found the dead of a raid, counted them, and told the world", 760),
        npc("history_alice_seeley_harris", 2280, FLOOR, 62),
        prop_at("lantern", "history_magic_lantern", 2420, FLOOR, *G_PROP["history_magic_lantern"]),
        sign("free_state_sign_harris", 2300, FLOOR - 300, "1904: ALICE SEELEY HARRIS photographed it. Her lantern shows", 600),
        sign("free_state_sign_harris_b", 2300, FLOOR - 272, "in Britain and America turned the world against the king.", 600),
        sign("free_state_sign_dead", 1400, FLOOR - 380, "MILLIONS DIED, by killing, hunger and disease. No one counted.", 620),
        sign("free_state_sign_1908", 2300, FLOOR - 420, "1908: Belgium took the colony from its king. 1960: independence.", 640),
        sign("free_state_sign", 1400, 140, "THE CONGO FREE STATE: one king's property, 1885-1908 CE", 560),
    ]
    return grid_room(rid, "THE CONGO FREE STATE", e, gaps=[gap])


# ---- R5: the Mediterranean and Southwest Asia ------------------------------


def levant():
    """The Levant, 70,000 years ago: the door out of Africa, where people met
    the Neanderthals (and stayed a while). Ways down to Africa and up to
    Europe."""
    rid = "history_levant"
    up, down = LINKS[(1, 4)], LINKS[(1, 5)]
    e = [
        start(rid, 160, FLOOR),
        sign("levant_sign_up", up + HOLE // 2, FLOOR - 260, "UP: Europe (it is cold)", 300),
        npc("history_neville_neanderthal", 900, FLOOR, 64),
        prop_at("campfire", "history_campfire", 1020, FLOOR, 64, 64),
        enemy(rid, 1, "aurochs", 1300, FLOOR),
        ledge("cave_ledge_a", 1440, FLOOR - 80, 192),
        ledge("cave_ledge_b", 1640, FLOOR - 160, 192),
        enemy(rid, 1, "cave_lion", 1760, FLOOR),
        sign("levant_sign", 1400, 140, "THE LEVANT: the door out of Africa, 70,000 years ago", 500),
        sign("levant_sign_down", down + HOLE // 2, FLOOR - 260, "DOWN: Africa, where we all came from", 400),
        enemy(rid, 2, "aurochs", 2400, FLOOR),
    ]
    return grid_room(rid, "THE LEVANT", e)


def clay_tablets(name, x, floor):
    """Place a tablet stack and a basket on the same surface."""
    return [
        prop_at(f"{name}_stack", "history_tablet_stack", x - 15, floor, 35, 40),
        prop_at(f"{name}_basket", "history_tablet_basket", x + 17, floor, 33, 47),
    ]


def crescent():
    """The dawn of farming: Hammurabbi, Gilgamash, the fields and the canal.
    The sluice raises the reed bridge over it."""
    rid = "history_fertile_crescent"
    c0, c1 = 1296, 1744
    e = [
        entity("HazardBlock", c0, H - 16, c1 - c0, 16, name="the deep canal"),
        # The reed bridge stands while the sluice's lever is on.
        *[lock_wall(f"history_reed_bridge_{n}", "the reed bridge", x, FLOOR, BRIDGE_W, 24, f"not world.switch_on {SLUICE}",
                    "history_reed_bridge") for n, x in enumerate(range(c0, c1, BRIDGE_W))],
        start(rid, 620, FLOOR),
        sign("crescent_sign_up", 448, FLOOR - 300, "UP: Europe (farming is going there next)", 400),
        sign("crescent_sign_down", 248, FLOOR - 200, "DOWN: the Green Sahara", 260),
        prop_at("wheat_1", "history_wheat_sheaf", 720, FLOOR, 48, 64),
        prop_at("palm_1", "history_date_palm", 820, FLOOR, 96, 192),
        npc("history_hammurabbi", 960, FLOOR, 68),
        prop_at("stele", "history_code_stele", 1060, FLOOR, 64, 160),
        sign("crescent_sign_code", 1060, FLOOR - 220, "THE CODE: 282 laws. Read all of them.", 380),
        prop_at("wheat_2", "history_wheat_sheaf", 1160, FLOOR, 48, 64),
        lever(SLUICE, "the sluice", "Open the sluice", 1220, FLOOR),
        sign("crescent_sign_canal", (c0 + c1) // 2, FLOOR - 200, "IRRIGATION: the first public works project (over budget)", 520),
        sign("crescent_sign", 1400, 140, "THE FERTILE CRESCENT: c. 10,000 BCE, give or take", 460),
        prop_at("ziggurat", "history_ziggurat", 2100, FLOOR, 256, 192),
        enemy(rid, 1, "locust_swarm", 1900, FLOOR - 220),
        enemy(rid, 1, "aurochs", 1880, FLOOR),
        prop_at("wheat_3", "history_wheat_sheaf", 1820, FLOOR, 48, 64),
        ledge("mudbrick_step_a", 2240, FLOOR - 80, 160),
        ledge("mudbrick_step_b", 2060, FLOOR - 160, 160),
        enemy(rid, 2, "locust_swarm", 2300, FLOOR - 300),
        npc("history_gilgamash", 2130, FLOOR - 160, 70),
        enemy(rid, 1, "scorpion_man", 2420, FLOOR),
        *clay_tablets("tablets", 2560, FLOOR),
        door("crescent_granary_door", "into the temple granary", 2620, FLOOR, GRANARY, f"{GRANARY}_door"),
        prop_at("palm_2", "history_date_palm", 2480, FLOOR, 96, 192),
    ]
    return grid_room(rid, "THE FERTILE CRESCENT", e, gaps=[(c0, c1)])


def granary():
    g = INSIDE_FLOOR
    extra = [
        npc("history_scribe_of_debts", 420, g, 64),
        *clay_tablets("tablets_1", 540, g),
        prop_at("wheat_1", "history_wheat_sheaf", 700, g, 48, 64),
        prop_at("wheat_2", "history_wheat_sheaf", 760, g, 48, 64),
        ledge("granary_loft", 880, g - 112, 240),
        *clay_tablets("tablets_2", 1000, g - 112),
        chest("the first receipt", 1400, g, "currency:120"),
        sign("granary_sign", 800, 124, "THE TEMPLE GRANARY: writing was made here, to count barley", 520),
        sign("granary_sign_debt", 1400, g - 150, "YOU OWE: 3 sheep (with interest)", 340),
    ]
    return building(GRANARY, "history_fertile_crescent", "crescent_granary_door", "THE TEMPLE GRANARY", extra)


def uruk():
    """Uruk and the Bronze Age, 3,000 to 1,100 BCE: the first city, the
    first author with a name, and the Sea Peoples who ended it all at once.
    Ways up to the tin road and down to Egypt."""
    rid = "history_uruk"
    up, down = LINKS[(3, 4)], LINKS[(3, 5)]
    e = [
        start(rid, 480, FLOOR),
        sign("uruk_sign_down", down + HOLE // 2, FLOOR - 260, "DOWN: Egypt (trade only, please)", 340),
        npc("history_enheduanna", 620, FLOOR, 62),
        *clay_tablets("tablets", 740, FLOOR),
        prop_at("ziggurat", "history_ziggurat", 1000, FLOOR, 256, 192),
        ledge("ziggurat_step_a", 880, FLOOR - 96, 240),
        ledge("ziggurat_step_b", 940, FLOOR - 176, 120),
        enemy(rid, 1, "scorpion_man", 1300, FLOOR),
        sign("uruk_sign", 1400, 140, "URUK: the first city (population: too many)", 440),
        sign("uruk_sign_collapse", 1700, FLOOR - 300, "A LATER LAYER, 1177 BCE: the Bronze Age collapsed. Nobody agrees why.", 645),
        enemy(rid, 1, "sea_raider", 1600, FLOOR),
        enemy(rid, 2, "sea_raider", 1760, FLOOR),
        sign("uruk_sign_up", up + HOLE // 2, FLOOR - 260, "UP: the tin road north", 280),
        enemy(rid, 3, "sea_raider", 2400, FLOOR),
        prop_at("palm", "history_date_palm", 2600, FLOOR, 96, 192),
        sign("uruk_sign_east", 2440, FLOOR - 360, "FORWARD: the classical shore, 2,500 years on, by the atlas's road", 609),
    ]
    return grid_room(rid, "URUK AND THE BRONZE AGE", e)


def classical():
    rid = "history_classical_shore"
    gate_x = 1100
    e = [
        start(rid, 160, FLOOR),
        prop_at("column_1", "history_marble_column", 260, FLOOR, 48, 192),
        npc("history_herodotoss", 380, FLOOR, 66),
        prop_at("amphorae", "history_amphorae", 500, FLOOR, 64, 64),
        prop_at("column_2", "history_marble_column", 620, FLOOR, 48, 192),
        prop_at("bust_1", "history_bust", 760, FLOOR, 48, 96),
        npc("history_socratease", 960, FLOOR, 64),
        # The stoa gate: the answer to his question opens it.
        *gate("history_stoa_gate", "the stoa gate", gate_x, f"world.flag_set {KNOWS_NOTHING}", "history_stoa_gate"),
        sign("classical_sign_gate", gate_x + DOOR_W // 2, FLOOR - DOOR_H - 120, "THE STOA: what do you know?", 320),
        sign("classical_sign_down", 1228, FLOOR - 60, "DOWN: Aksum", 160),
        enemy(rid, 1, "hoplite", 1320, FLOOR),
        enemy(rid, 1, "immortal", 1460, FLOOR),
        # The aqueduct: its arches are a high road over the fight.
        prop_at("aqueduct", "history_aqueduct", 1680, FLOOR, 256, 192),
        ledge("aqueduct_step", 1440, FLOOR - 80, 112),
        ledge("aqueduct_top", 1552, FLOOR - 160, 256),
        sign("classical_sign_aqueduct", 1680, FLOOR - 260, "THE AQUEDUCT: water, uphill, for 500 years", 400),
        enemy(rid, 2, "immortal", 1620, FLOOR),
        sign("classical_sign", 1400, 140, "THE CLASSICAL SHORE: democracy, philosophy, plumbing", 500),
        prop_at("broken_column", "history_broken_column", 1960, FLOOR, 96, 96),
        enemy(rid, 1, "vandal", 2040, FLOOR),
        npc("history_julius_sneezer", 2200, FLOOR, 68),
        prop_at("bust_2", "history_bust", 2320, FLOOR, 48, 96),
        enemy(rid, 2, "hoplite", 2420, FLOOR),
        # The colosseum is a building: its outside stands round its door.
        prop_at("colosseum_facade", "history_colosseum_facade", 2564, FLOOR, 192, 224),
        door("classical_colosseum_door", "into the colosseum", 2540, FLOOR, COLOSSEUM, f"{COLOSSEUM}_door"),
        sign("classical_sign_fall", 2320, FLOOR - 260, "ROME: did not fall in a day either", 340),
        sign("classical_sign_guests", 900, FLOOR - 380, "CLIO'S GUESTS: the famous here lived centuries apart. They meet only in the atlas.", 762),
        sign("classical_sign_up", 2680, FLOOR - 340, "UP: the frontier", 200),
    ]
    return grid_room(rid, "THE CLASSICAL SHORE", e)


def colosseum():
    g = INSIDE_FLOOR
    return vigil(COLOSSEUM, "history_classical_shore", "classical_colosseum_door", "THE COLOSSEUM", GAMES,
                 bell="the emperor's gong", store_name="the gate of the emperor's box", chest_name="a thumb (up)",
                 signs=[
                     prop_at("column_1", "history_marble_column", 560, g, 48, 192),
                     ledge("tier_a", 700, g - 96, 200),
                     ledge("tier_b", 960, g - 160, 200),
                     prop_at("column_2", "history_marble_column", 1200, g, 48, 192),
                     sign("colosseum_sign", 800, 124, "THE COLOSSEUM: bread and circuses, mostly circuses", 520),
                     sign("colosseum_sign_box", 1440, g - 200, "THE EMPEROR'S BOX", 260),
                 ])


# ---- R3: Bengal ---------------------------------------------------------------


def dhaka_muslin():
    """Dhaka, about 1700: Mughal Bengal, the richest province of the empire,
    and its muslin, "woven air": thread spun by women from the phuti karpas
    cotton of the Meghna, so fine that a length could pass through a ring.
    A country boat over the Buriganga; the weaver's loom; the unfinished
    walls of Lalbagh fort to climb. The way down is the sea: the Company's
    ships carried the cloth to Europe."""
    rid = "history_dhaka_muslin"
    down = LINKS[(6, 3)]
    stuff, gap = crossing(rid, "the Buriganga", (640, 1200), "history_country_boat", w=162, speed=70.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        npc("history_cotton_spinner", 300, FLOOR, 59),
        sign("dhaka_sign_thread", 420, FLOOR - 200, "THE THREAD: spun by women at dawn, from the cotton of the Meghna", 640),
        prop_at("muslin", "history_muslin_bolts", 480, FLOOR, 48, 32),
        sign("dhaka_sign_river", 920, FLOOR - 300, "THE BURIGANGA: boats for Delhi, for Persia, for Europe", 520),
        enemy(rid, 1, "gharial", 1340, FLOOR),
        prop_at("loom", "history_pit_loom", 1500, FLOOR, 96, 64),
        npc("history_muslin_weaver", 1640, FLOOR, 63),
        sign("dhaka_sign_air", 1580, FLOOR - 200, "WOVEN AIR: a length of Dhaka muslin could pass through a ring", 600),
        # Lalbagh fort: its walls, one over the next.
        ledge("fort_wall_a", 1800, FLOOR - 80, 200),
        ledge("fort_wall_b", 1880, FLOOR - 160, 200),
        ledge("fort_top", 1960, FLOOR - 240, 240),
        chest("a length of muslin (it fits through a ring)", 2080, FLOOR - 240, "currency:120"),
        sign("dhaka_sign_fort", 2080, FLOOR - 380, "LALBAGH FORT (1678): left unfinished when the governor's daughter died", 660),
        enemy(rid, 1, "rhesus_macaque", 2000, FLOOR - 240),
        sign("dhaka_sign_down", down + HOLE // 2, FLOOR - 160, "DOWN: the sea. The Company's ships carried the muslin to Europe.", 620),
        enemy(rid, 2, "rhesus_macaque", 2660, FLOOR),
        sign("dhaka_sign", 1400, 140, "DHAKA: the richest province of the Mughal empire, about 1700", 600),
    ]
    return grid_room(rid, "DHAKA MUSLIN", e, gaps=[gap])


def company_raj():
    """Calcutta, 1757-1858: after Plassey the East India Company rules
    Bengal; the famine of 1770; Ram Mohan Roy's newspapers and the end of
    sati (1829); Lancashire's machine cloth undercuts Bengal's weavers (the
    way down); the rising of 1857, Rani Lakshmibai, and the end of the
    Company. A sober room with plain signs; the jokes are the creatures'."""
    rid = "history_company_raj"
    down = LINKS[(7, 3)]
    e = [
        start(rid, 160, FLOOR),
        npc("history_ram_mohan_roy", 340, FLOOR, 68),
        prop_at("press", "history_serampore_press", 460, FLOOR, 64, 80),
        sign("raj_sign_roy", 400, FLOOR - 200, "RAM MOHAN ROY: newspapers in Bengali and Persian, and the campaign that ended sati (1829)", 800),
        sign("raj_sign_down", down + HOLE // 2, FLOOR - 420, "DOWN: Lancashire. Its machine cloth undercut Bengal's weavers.", 600),
        prop_at("bales", "history_company_bales", 860, FLOOR, 64, 48),
        sign("raj_sign_plassey", 860, FLOOR - 140, "PLASSEY, 1757: the Company won Bengal with a battle and a bribe", 600),
        # The ghat: steps down to the river, climbed here.
        ledge("ghat_a", 1080, FLOOR - 64, 240),
        ledge("ghat_b", 1160, FLOOR - 128, 240),
        sign("raj_sign_famine", 1280, FLOOR - 300, "1770: FAMINE. Perhaps a third of Bengal died. The Company kept collecting the tax.", 760),
        enemy(rid, 1, "gharial", 1560, FLOOR),
        npc("history_rani_lakshmibai", 1880, FLOOR, 62),
        sign("raj_sign_1857", 1880, FLOOR - 200, "1857: soldiers, princes and peasants rose against the Company", 600),
        sign("raj_sign_names", 1880, FLOOR - 400, "The British called it a mutiny; many in India call it the First War of Independence.", 780),
        # Fort William: its rampart, climbed from the glacis.
        ledge("rampart_a", 2200, FLOOR - 80, 200),
        ledge("rampart_b", 2300, FLOOR - 160, 240),
        chest("a Company rupee", 2420, FLOOR - 160, "currency:120"),
        sign("raj_sign_crown", 2420, FLOOR - 300, "1858: the Crown takes India from the Company", 460),
        enemy(rid, 1, "rhesus_macaque", 2620, FLOOR),
        sign("raj_sign", 1400, 140, "CALCUTTA: the Company's capital, 1757-1858", 460),
    ]
    return grid_room(rid, "THE COMPANY", e)


def ekushey():
    """Dhaka, 1905-1971: Rabindranath Tagore and Begum Rokeya; the air-car of
    "Sultana's Dream" (1905) over a dream's long drop; 21 February 1952,
    when students died for the Bengali language (Ekushey, "twenty-one");
    and 1971. The second half is sober: no creatures near the memorial."""
    rid = "history_ekushey"
    stuff, gap = crossing(rid, "a dream's long drop", (1100, 1600), "history_air_car", w=136, speed=80.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        npc("history_rabindranath_tagore", 320, FLOOR, 70),
        sign("ekushey_sign_tagore", 340, FLOOR - 200, "1913: TAGORE, the first Nobel laureate from outside Europe", 600),
        sign("ekushey_sign_anthems", 340, FLOOR - 300, "He wrote the national anthems of Bangladesh and of India", 560),
        npc("history_begum_rokeya", 620, FLOOR, 60),
        sign("ekushey_sign_sultana", 640, FLOOR - 400, "SULTANA'S DREAM (1905): a land run by women. They fly air-cars.", 640),
        # Curzon Hall: its arches and its roof.
        ledge("arch_a", 800, FLOOR - 72, 200),
        ledge("arch_b", 860, FLOOR - 144, 160),
        chest("Gitanjali (1910)", 940, FLOOR - 144, "currency:120"),
        enemy(rid, 1, "rhesus_macaque", 960, FLOOR),
        npc("history_language_student", 1760, FLOOR, 65),
        sign("ekushey_sign_1952", 1900, FLOOR - 260, "21 FEBRUARY 1952: police fired on students marching for Bengali. Students died.", 760),
        prop_at("minar", "history_shaheed_minar", 2060, FLOOR, 128, 96),
        sign("ekushey_sign_unesco", 2060, FLOOR - 160, "21 FEBRUARY: International Mother Language Day", 480),
        npc("history_freedom_fighter_poet", 2360, FLOOR, 66),
        prop_at("radio", "history_radio_1971", 2460, FLOOR, 32, 24),
        sign("ekushey_sign_1971", 2400, FLOOR - 220, "1971: nine months of war. Hundreds of thousands were killed, perhaps far more.", 760),
        sign("ekushey_sign_free", 2400, FLOOR - 300, "16 DECEMBER 1971: Bangladesh is free", 420),
        sign("ekushey_sign", 1400, 140, "DHAKA: a language, and a country, 1905-1971", 460),
    ]
    return grid_room(rid, "EKUSHEY", e, gaps=[gap])


# ---- R4: Europe --------------------------------------------------------------


def ice_age_europe():
    """Ice Age Europe, 40,000 years ago: mammoths, cave bears, and the
    painted cave by a door. Ways down to the Levant and up the long road
    to the southern route."""
    rid = "history_ice_age_europe"
    up, down = LINKS[(1, 3)], LINKS[(1, 4)]
    e = [
        start(rid, 200, FLOOR),
        sign("ice_sign_down", down + HOLE // 2, FLOOR - 260, "DOWN: the Levant (warmer)", 300),
        home_at("hut", "history_mammoth_bone_hut", 820, FLOOR),
        door("ice_cave_door", "into the painted cave", 1040, FLOOR, CAVE, f"{CAVE}_door"),
        sign("ice_sign_cave", 1064, FLOOR - 150, "THE PAINTED CAVE (bring a lamp)", 320),
        enemy(rid, 1, "cave_bear", 1300, FLOOR),
        ledge("ice_a", 1420, FLOOR - 80, 192),
        ledge("ice_b", 1640, FLOOR - 160, 192),
        enemy(rid, 1, "woolly_mammoth", 1700, FLOOR),
        sign("ice_sign", 1400, 140, "THE ICE AGE: mammoths, caves and the first paintings, 40,000 years ago", 640),
        sign("ice_sign_up", up + HOLE // 2, FLOOR - 260, "UP: India, by the atlas's road (the real one went by the Levant)", 600),
        enemy(rid, 1, "cave_lion", 2400, FLOOR),
        home_at("hut_2", "history_mammoth_bone_hut", 2600, FLOOR),
    ]
    return grid_room(rid, "THE ICE AGE", e)


def painted_cave():
    g = INSIDE_FLOOR
    extra = [
        prop_at("stencils_1", "history_hand_stencils", 420, g, 128, 128),
        npc("history_cave_painter", 600, g, 62),
        ledge("cave_shelf_a", 760, g - 96, 200),
        prop_at("stencils_2", "history_hand_stencils", 900, g - 96, 128, 128),
        ledge("cave_shelf_b", 1000, g - 176, 200),
        prop_at("stencils_3", "history_hand_stencils", 1220, g, 128, 128),
        chest("the first signature (a handprint)", 1420, g, "currency:150"),
        sign("cave_sign", 800, 124, "THE PAINTED CAVE: lions, horses, and somebody's hand", 520),
    ]
    return building(CAVE, "history_ice_age_europe", "ice_cave_door", "THE PAINTED CAVE", extra)


def first_farmers_of_europe():
    """The first farmers of Europe, 6,000 to 3,000 BCE: wheat came up from
    the Crescent (the way down), and Ötzi walked into a glacier."""
    rid = "history_first_farmers_of_europe"
    down = LINKS[(2, 4)]
    e = [
        start(rid, 160, FLOOR),
        sign("farmers_sign_down", down + HOLE // 2, FLOOR - 260, "DOWN: where the wheat came from", 340),
        home_at("longhouse", "history_longhouse", 760, FLOOR),
        npc("history_otzi_nice_man", 832, FLOOR, 62),
        enemy(rid, 1, "aurochs", 1300, FLOOR),
        ledge("hill_a", 1480, FLOOR - 80, 192),
        ledge("hill_b", 1700, FLOOR - 160, 192),
        enemy(rid, 1, "steppe_wolf", 1600, FLOOR),
        sign("farmers_sign", 1400, 140, "THE FIRST FARMERS OF EUROPE: the wheat walked here from the east", 600),
        prop_at("stone", "history_standing_stone", 2100, FLOOR, 48, 128),
        enemy(rid, 2, "steppe_wolf", 2300, FLOOR),
        home_at("longhouse_2", "history_longhouse", 2560, FLOOR),
    ]
    return grid_room(rid, "THE FIRST FARMERS OF EUROPE", e)


def megalith_builders():
    """The megalith builders, 2,500 BCE: the stones line up with the sun.
    Pull the solstice lever and the trilithon lets you through
    (`history_solstice`). The way down is the tin road to Uruk."""
    rid = "history_megalith_builders"
    down = LINKS[(3, 4)]
    gate_x = 1500
    e = [
        start(rid, 160, FLOOR),
        prop_at("stone_1", "history_standing_stone", 360, FLOOR, 48, 128),
        npc("history_not_a_druid", 560, FLOOR, 68),
        prop_at("stone_2", "history_standing_stone", 760, FLOOR, 48, 128),
        enemy(rid, 1, "aurochs", 1000, FLOOR),
        prop_at("stone_3", "history_standing_stone", 1200, FLOOR, 48, 128),
        lever(SOLSTICE, "the sun stone", "Wait for midsummer", 1360, FLOOR),
        sign("megalith_sign_sun", 1400, FLOOR - 260, "MIDSUMMER: the sun rises over the heel stone", 420),
        *gate("history_trilithon_gate", "the trilithon", gate_x, f"world.switch_on {SOLSTICE}", "history_trilithon_gate"),
        sign("megalith_sign", 1400, 140, "THE MEGALITH BUILDERS: big stones, careful sums, a lot of beer", 600),
        enemy(rid, 1, "steppe_wolf", 1800, FLOOR),
        sign("megalith_sign_down", down + HOLE // 2, FLOOR - 260, "DOWN: the tin road to Uruk", 320),
        enemy(rid, 2, "aurochs", 2400, FLOOR),
        prop_at("stone_4", "history_standing_stone", 2600, FLOOR, 48, 128),
    ]
    return grid_room(rid, "THE MEGALITH BUILDERS", e)


def celtic_frontier():
    """The Celtic frontier, 100 CE: hillforts and the edge of Rome. The
    way down at the east end goes to Rome."""
    rid = "history_celtic_frontier"
    crest = FLOOR - 240
    landing = FLOOR - 64
    e = [
        supports(1072, 302, 1252, FLOOR - 302),  # the rampart's decks and its east ramp
        start(rid, 160, FLOOR),
        prop_at("palisade_1", "history_palisade", 380, FLOOR, 128, 96),
        npc("history_boudic_car", 600, FLOOR, 70),
        enemy(rid, 1, "vandal", 900, FLOOR),
        ledge("hillfort_a", 1080, FLOOR - 80, 192),
        ledge("hillfort_b", 1300, FLOOR - 160, 192),
        ledge("hillfort_c", 1520, crest, 192),
        entity("SurfaceChain", 1664, crest - 16, 16, 16, name="hillfort_east_ramp",
               points=f"1664,{crest}; 1696,{crest}; 2240,{landing}; 2320,{landing}"),
        enemy(rid, 1, "steppe_wolf", 1700, FLOOR),
        sign("celtic_sign", 1400, 140, "THE CELTIC FRONTIER: hillforts, torcs and a very long wall", 560),
        enemy(rid, 2, "vandal", 1584, crest),
        sign("celtic_sign_ramp", 2290, FLOOR - 142, "THE HILLFORT WALK", 230),
        prop_at("palisade_3", "history_palisade", 2400, FLOOR, 128, 96),
        sign("celtic_sign_down", 2680, FLOOR - 260, "DOWN: Rome", 160),
    ]
    return grid_room(rid, "THE CELTIC FRONTIER", e)


def viking_north():
    """Place the longship and two landings on the fjord."""
    rid = "history_viking_north"
    west, east = 1104, 1888
    bed = FLOOR + 48
    stuff, gap = crossing(rid, "the fjord", (west, east), "history_longship", w=192, speed=100.0, hazard=False)
    e = [
        *stuff,
        water("viking_fjord", west, FLOOR, east - west, bed - FLOOR),
        entity("SurfaceChain", west, bed, east - west, H - bed, name="fjord_bed",
               points=f"{west},{bed}; {east},{bed}; {east},{H}; {west},{H}", closed=True, visual="none"),
        solid("west_shore_step", west, FLOOR + 32, 48, 16),
        solid("east_shore_step", east - 48, FLOOR + 32, 48, 16),
        solid("west_landing_step", west, FLOOR + 16, 16, 16),
        solid("east_landing_step", east - 16, FLOOR + 16, 16, 16),
        piece("history_fjord_landings", 976, 482),
        start(rid, 160, FLOOR),
        prop_at("rune_1", "history_rune_stone", 340, FLOOR, 48, 96),
        npc("history_leif_errandson", 520, FLOOR, 72),
        home_at("longhouse", "history_longhouse", 760, FLOOR),
        enemy(rid, 1, "viking_raider", 980, FLOOR),
        sign("viking_sign", 1400, 140, "THE VIKING NORTH: raiders, traders, settlers, poets", 500),
        enemy(rid, 2, "viking_raider", 2040, FLOOR),
        sign("viking_sign_helmet", 2200, FLOOR - 200, "NOTE: no horns on the helmets. Ever.", 360),
        prop_at("rune_2", "history_rune_stone", 2400, FLOOR, 48, 96),
        enemy(rid, 3, "viking_raider", 2560, FLOOR),
    ]
    return grid_room(rid, "THE VIKING NORTH", e, gaps=[gap])


def sail():
    rid = "history_age_of_sail"
    h0, h1 = 960, 1440
    e = [
        entity("HazardBlock", h0, H - 16, h1 - h0, 16, name="the harbour"),
        # The ships' booms: spars that rock on their middle over the water.
        *[entity("MovingPlatform", x, FLOOR - 64, 192, 16, id=f"history_sail_boom_{n}", name="a ship's boom", speed=0.0,
                 line=True, swing=16.0, swing_period=3.4, visual="history_ship_boom") for n, x in enumerate((1000, 1240))],
        start(rid, 160, FLOOR),
        npc("history_vasco_da_gamer", 300, FLOOR, 66),
        prop_at("astrolabe", "history_astrolabe", 420, FLOOR, 64, 96),
        npc("history_christopher_columbust", 560, FLOOR, 68),
        prop_at("mast_1", "history_mast", 700, FLOOR, 96, 256),
        prop_at("crates_1", "history_cargo_crates", 840, FLOOR, 96, 64),
        sign("sail_sign_exchange", 840, FLOOR - 140, "THE COLUMBIAN EXCHANGE: potatoes east, horses west", 460),
        sign("sail_sign_harbour", (h0 + h1) // 2, FLOOR - 220, "MIND THE BOOM", 240),
        sign("sail_sign", 1400, 140, "THE AGE OF SAIL: the world, joined up (not gently)", 480),
        enemy(rid, 1, "privateer", 1560, FLOOR),
        # A plain sign; this part of the story is not a joke.
        sign("sail_sign_middle_passage", 1720, FLOOR - 300,
             "THE MIDDLE PASSAGE: more than twelve million people were taken across this sea in chains. Remember them.", 640),
        enemy(rid, 1, "scurvy_ghost", 1800, FLOOR - 220),
        enemy(rid, 1, "kraken_arm", 1960, FLOOR),
        ledge("yard_a", 2040, FLOOR - 80, 160),
        ledge("yard_b", 2200, FLOOR - 160, 160),
        enemy(rid, 2, "scurvy_ghost", 2240, FLOOR - 340),
        npc("history_captain_cookbook", 2300, FLOOR, 68),
        enemy(rid, 2, "privateer", 2440, FLOOR),
        prop_at("lighthouse", "history_lighthouse", 2600, FLOOR, 96, 256),
        sign("sail_sign_up", LINKS[(6, 3)] + HOLE // 2, FLOOR - 470, "UP: Bengal. The Company's ships came for its muslin.", 520),
    ]
    return grid_room(rid, "THE AGE OF SAIL", e, gaps=[(h0, h1)])


def industrial():
    rid = "history_industrial_age"
    stuff, gap = crossing(rid, "the railway cutting", (1700, 2300), "history_rail_wagon", speed=120.0)
    gate_x = 1300
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("lamp_1", "history_gas_lamp", 240, FLOOR, 32, 160),
        npc("history_adam_smithy", 360, FLOOR, 68),
        prop_at("chimney", "history_chimney", 480, FLOOR, 64, 256),
        npc("history_karl_marks", 620, FLOOR, 68),
        npc("history_general_ludd", 800, FLOOR, 66),
        prop_at("lamp_2", "history_gas_lamp", 900, FLOOR, 32, 160),
        door("industrial_mill_door", "into the cotton mill", 1000, FLOOR, MILL, f"{MILL}_door"),
        sign("industrial_sign_mill", 1024, FLOOR - 150, "THE COTTON MILL", 260),
        # The factory gate: the engine in the mill opens it.
        *gate("history_factory_gate", "the factory gate", gate_x, f"world.switch_on {BOILER}", "history_factory_gate"),
        sign("industrial_sign_gate", gate_x + DOOR_W // 2, FLOOR - DOOR_H - 120, "GATE OPENS WHEN THE ENGINE RUNS", 380),
        enemy(rid, 1, "steam_automaton", 1480, FLOOR),
        enemy(rid, 1, "soot_sprite", 1560, FLOOR - 240),
        enemy(rid, 1, "robber_baron", 1620, FLOOR),
        sign("industrial_sign_rail", 2000, FLOOR - 240, "THE RAILWAY: time itself was set by it", 400),
        sign("industrial_sign", 1400, 140, "THE INDUSTRIAL AGE: more of everything, especially smoke", 520),
        enemy(rid, 2, "soot_sprite", 2000, FLOOR - 320),
        enemy(rid, 2, "robber_baron", 2400, FLOOR),
        prop_at("engine", "history_steam_engine", 2480, FLOOR, 160, 160),
        chest("the twentieth century (some assembly required)", 2660, FLOOR, "currency:200"),
        sign("industrial_sign_end", 2480, FLOOR - 260, "TO BE CONTINUED: the twentieth century is under construction", 560),
        sign("industrial_sign_up", LINKS[(7, 3)] + HOLE // 2, FLOOR - 470, "UP: Bengal, whose weavers these mills undercut", 480),
    ]
    return grid_room(rid, "THE INDUSTRIAL AGE", e, gaps=[gap])


def mill():
    g = INSIDE_FLOOR
    extra = [
        prop_at("engine", "history_steam_engine", 520, g, 160, 160),
        lever(BOILER, "the boiler", "Stoke the boiler", 660, g),
        sign("mill_sign_boiler", 660, g - 200, "THE ENGINE: it runs the mill, and the gate", 400),
        ledge("catwalk_a", 800, g - 96, 200),
        ledge("catwalk_b", 1040, g - 176, 200),
        prop_at("chimney", "history_chimney", 1220, g, 64, 256),
        chest("a share in the mill", 1440, g, "currency:150"),
        sign("mill_sign", 800, 124, "THE COTTON MILL: 14 hours a day, 6 days a week", 480),
    ]
    return building(MILL, "history_industrial_age", "industrial_mill_door", "THE COTTON MILL", extra)


# ---- R2½: Southeast Asia --------------------------------------------------------


def sulawesi():
    """Sulawesi, about 51,000 years ago: the limestone karst of Maros-Pangkep,
    where the oldest known painted story is (a pig and three hunters, at
    least 51,200 years old). Wallacea was never joined to Asia or to Sahul,
    so everyone here came by sea. The way down to the southern route is at
    the east, and the way on to Sahul (Lake Mungo) is up a tower beside it."""
    rid = "history_sulawesi"
    up, down = LINKS[(1, 2.25)], LINKS[(1, 2.5)]
    e = [
        start(rid, 2250, FLOOR),
        sign("sulawesi_sign_down", down + HOLE // 2, FLOOR - 260, "DOWN: the southern route", 240),
        sign("sulawesi_sign_up", up + HOLE // 2 - 100, FLOOR - 470, "UP: Sahul (Australia), across more sea", 400),
        enemy(rid, 1, "sulawesi_warty_pig", 2000, FLOOR),
        # The karst: a tower of limestone, climbed by its shelves.
        ledge("karst_shelf_a", 1400, FLOOR - 72, 140),
        ledge("karst_shelf_b", 1470, FLOOR - 144, 120),
        solid("karst", 1580, FLOOR - 216, 260, 216),
        chest("a lump of red ochre", 1710, FLOOR - 216, "currency:60"),
        sign("sulawesi_sign_wallacea", 1710, FLOOR - 400, "WALLACEA: never joined to Asia or to Sahul. Everyone came by sea.", 609),
        # The cave: its roof hangs over the painted wall.
        solid("cave_roof", 820, CEILING, 520, FLOOR - 200 - CEILING),
        prop_at("pig_painting", "history_pig_painting", 1080, FLOOR - 40, 128, 64),
        prop_at("hand_stencils", "history_sulawesi_hand_stencils", 1260, FLOOR - 48, 64, 48),
        npc("history_pig_painter", 940, FLOOR, 61),
        sign("sulawesi_sign_painting", 1080, FLOOR - 160, "A PIG AND THREE HUNTERS: the oldest story in paint, 51,200 years old. No ending yet.", 780),
        enemy(rid, 2, "sulawesi_warty_pig", 420, FLOOR),
        sign("sulawesi_sign", 1400, 140, "SULAWESI: the oldest painted story, 51,200 years ago", 500),
    ]
    return grid_room(rid, "SULAWESI", e)


def austronesian_islands():
    """The Austronesian islands, about 2000 BCE: the people who sailed out of
    Taiwan by outrigger canoe reach the Philippines and Indonesia. Their
    languages now run from Madagascar to Rapa Nui. An outrigger canoe
    crosses the lagoon; the way up is New Guinea's coast, where their
    grandchildren will be the Lapita."""
    rid = "history_austronesian_islands"
    stuff, gap = crossing(rid, "the lagoon (crocodiles)", (900, 1500), "history_outrigger_canoe", w=176)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("stilt_house_1", "history_bamboo_stilt_house", 300, FLOOR, 96, 112),
        npc("history_word_keeper", 520, FLOOR, 63),
        prop_at("pots", "history_red_slip_pots", 640, FLOOR, 48, 32),
        sign("austronesia_sign_mata", 500, FLOOR - 220, "MATA: 'eye' in Malay, Tagalog, Fijian and Maori; maso in Malagasy, maka in Hawaiian. One word.", 864),
        sign("austronesia_sign_lagoon", 1200, FLOOR - 240, "OUT OF TAIWAN: island to island, by outrigger canoe", 483),
        enemy(rid, 1, "saltwater_crocodile", 1620, FLOOR),
        prop_at("stilt_house_2", "history_bamboo_stilt_house", 1820, FLOOR, 96, 112),
        ledge("house_floor", 1772, FLOOR - 64, 96),
        sign("austronesia_sign_up", LINKS[(2, 2.25)] + HOLE // 2, FLOOR - 300, "UP: Budj Bim, and New Guinea above it", 400),
        enemy(rid, 1, "coral_crab", 2300, FLOOR),
        prop_at("pots_2", "history_red_slip_pots", 2560, FLOOR, 48, 32),
        sign("austronesia_sign", 1400, 140, "THE AUSTRONESIANS: out of Taiwan, to half the world, 2000 BCE", 600),
    ]
    return grid_room(rid, "THE AUSTRONESIAN ISLANDS", e, gaps=[gap])


def paddy(rid, n, x0, x1):
    """A flooded rice paddy: a cut in the ground with a bed of mud under
    shallow water, to wade. Returns the entities and the gap."""
    return [
        solid(f"paddy_bed_{n}", x0, FLOOR + 40, x1 - x0, H - FLOOR - 40),
        water(f"{rid}_paddy_{n}", x0, FLOOR - 8, x1 - x0, 48),
    ], (x0, x1)


def dong_son():
    """Dong Son, about 600 BCE to 43 CE: the Red River delta of northern
    Vietnam: flooded paddies and dikes, stilt houses and the great bronze
    drums, found from China to Indonesia. In 40 CE the Trung sisters led a
    rising against Han rule and held the land for three years."""
    rid = "history_dong_son"
    p1, g1 = paddy(rid, 1, 700, 1100)
    p2, g2 = paddy(rid, 2, 1300, 1720)
    e = [
        *p1, *p2,
        start(rid, 160, FLOOR),
        npc("history_drum_caster", 400, FLOOR, 66),
        prop_at("drum", "history_bronze_drum", 520, FLOOR, 48, 40),
        sign("dongson_sign_drum", 460, FLOOR - 200, "THE DRUMS: cast in bronze, found from China to Indonesia. Loud diplomacy.", 681),
        prop_at("stilt_house", "history_bamboo_stilt_house", 1200, FLOOR, 96, 112),
        ledge("stilt_floor", 1152, FLOOR - 64, 96),
        enemy(rid, 1, "saltwater_crocodile", 1460, FLOOR + 40),
        sign("dongson_sign_rice", 1200, FLOOR - 260, "THE PADDIES: two harvests a year, if the river agrees", 501),
        prop_at("sheaves", "history_rice_sheaves", 1880, FLOOR, 64, 32),
        enemy(rid, 1, "tiger", 1960, FLOOR),
        npc("history_trung_trac", 2200, FLOOR, 64),
        npc("history_trung_nhi", 2320, FLOOR, 62),
        sign("dongson_sign_trung_a", 2260, FLOOR - 300, "40 CE: the Trưng sisters raised an army against Han rule and held the land three years.", 807),
        sign("dongson_sign_trung_b", 2260, FLOOR - 272, "The legend says they rode elephants. The temples to them still stand.", 645),
        ledge("hill_a", 2440, FLOOR - 80, 160),
        ledge("hill_b", 2600, FLOOR - 160, 140),
        chest("a drum's bronze star", 2670, FLOOR - 160, "currency:100"),
        enemy(rid, 2, "tiger", 2560, FLOOR),
        sign("dongson_sign", 1400, 140, "DONG SON: rice, rivers and bronze drums, 600 BCE to 43 CE", 560),
    ]
    return grid_room(rid, "DONG SON", e, gaps=[g1, g2])


def srivijaya():
    """Srivijaya, about 670-1025 CE: Palembang on the Musi river in
    Sumatra. Whoever held the Strait of Malacca held the sea road between
    India and China, and Srivijaya held it for centuries. A jong carries you
    over the river; then the low covered wharf of the warehouses, with a
    way over their roofs. A door goes to Java, to Borobudur: the Sailendra
    kings who raised it later ruled Srivijaya too."""
    rid = "history_srivijaya"
    stuff, gap = crossing(rid, "the Musi river (monitor lizards)", (900, 1560), "history_jong", w=224)
    roof_y = FLOOR - 200
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        npc("history_yijing", 360, FLOOR, 65),
        sign("srivijaya_sign_yijing", 420, FLOOR - 300, "671 CE: Yijing stopped here to learn Sanskrit, with a thousand monks. He stayed years.", 790),
        door("srivijaya_borobudur_door", "to Java: Borobudur", 620, FLOOR, BOROBUDUR, f"{BOROBUDUR}_door"),
        sign("srivijaya_sign_java", 644, FLOOR - DOOR_H - 40, "TO JAVA: the Sailendra kings raised Borobudur, then ruled here too", 600),
        sign("srivijaya_sign_strait", 1230, FLOOR - 290, "THE STRAIT: every ship from India to China passes here. Pay the toll.", 636),
        enemy(rid, 1, "water_monitor", 1700, FLOOR),
        # The warehouses: a low covered wharf, and a way over the roofs.
        ledge("roof_step_a", 1680, FLOOR - 80, 120),
        ledge("roof_step_b", 1790, FLOOR - 150, 100),
        solid("warehouse_roof", 1900, roof_y, 760, 24),
        prop_at("goods_1", "history_trade_goods", 2000, FLOOR, 80, 48),
        npc("history_harbour_master", 2160, FLOOR, 64),
        enemy(rid, 2, "water_monitor", 2420, FLOOR),
        prop_at("goods_2", "history_trade_goods", 2560, FLOOR, 80, 48),
        sign("srivijaya_sign_wharf", 2280, FLOOR - 130, "CLOVES, CAMPHOR, GOLD, CHINESE JARS: weighed here", 450),
        chest("the Kedukan Bukit stone (a rubbing)", 2300, roof_y, "currency:120"),
        sign("srivijaya_sign_stone", 2280, roof_y - 80, "682 CE: the Kedukan Bukit stone, the oldest writing in Malay, was carved here", 711),
        sign("srivijaya_sign", 1400, 140, "SRIVIJAYA: who holds the strait holds the sea road, 650-1290 CE", 580),
    ]
    return grid_room(rid, "SRIVIJAYA", e, gaps=[gap])


#: Borobudur's galleries: six square terraces, one over the next, each a
#: walk past its relief panels, joined by stairs at alternate ends (the
#: pilgrim walks every gallery before going up); then three round terraces
#: of stupas. A gallery is `GALLERY_RISE` over the one under it: two steps.
GALLERY_RISE = 136
STAIR_W = 128


def borobudur():
    """Borobudur, about 825 CE: the largest Buddhist monument in the world,
    on a hill in the Kedu plain of central Java. You climb it gallery by
    gallery, past the relief panels (2,672 of them; one shows a ship that
    was built again in 2003 and sailed to Ghana) to the round terraces of
    the latticed bell stupas. No images of the Buddha are shown: the stupas
    are closed and the reliefs are of daily life."""
    rid = BOROBUDUR
    w, h = ROOMS_AT[rid][1]
    g = h - 64
    e = [
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, CEILING),
        solid("west_wall", 0, CEILING, WALL, g - CEILING),
        solid("east_wall", w - WALL, CEILING, WALL, g - CEILING),
        door(f"{rid}_door", "back to Srivijaya", 40, g, "history_srivijaya", "srivijaya_borobudur_door"),
        start(rid, 140, g),
        *blurb(rid, w // 2),
        sign("borobudur_sign", 800, 124, "BOROBUDUR: two million blocks of stone, no mortar, no roof. You walk it.", 670),
        prop_at("hidden_foot", "history_ship_relief", 360, g, 128, 64),
        sign("borobudur_sign_foot", 360, g - 100, "THE HIDDEN FOOT: 160 panels of daily life, walled over, found in 1885", 621),
    ]
    below = g
    for k in range(6):
        y = below - GALLERY_RISE
        # The stair up to this gallery: east for the first, then west, then east...
        if k % 2 == 0:
            hole = (w - WALL - STAIR_W, w - WALL)
        else:
            hole = (WALL, WALL + STAIR_W)
        if k % 2 == 0:
            e.append(solid(f"gallery_{k}", WALL, y, hole[0] - WALL, 24))
        else:
            e.append(solid(f"gallery_{k}", hole[1], y, w - WALL - hole[1], 24))
        e.append(ledge(f"stair_{k}", hole[0] + 16, below - GALLERY_RISE // 2, STAIR_W - 32))
        if k < 5:
            e.append(prop_at(f"relief_{k}_a", "history_ship_relief", 520, y, 128, 64))
            e.append(prop_at(f"relief_{k}_b", "history_ship_relief", 1080, y, 128, 64))
        below = y
    top = below
    # The round terraces, each a step up and in from the last.
    for r, (a, b) in enumerate(((480, 1120), (560, 1040), (640, 960))):
        e.append(solid(f"round_terrace_{r}", a, top - (r + 1) * 68, b - a, 68))
    e += [
        prop_at("stupa_0_w", "history_bell_stupa", 520, top - 68, 64, 80),
        prop_at("stupa_0_e", "history_bell_stupa", 1080, top - 68, 64, 80),
        prop_at("stupa_1_w", "history_bell_stupa", 600, top - 136, 64, 80),
        prop_at("stupa_1_e", "history_bell_stupa", 1000, top - 136, 64, 80),
        prop_at("stupa_2_w", "history_bell_stupa", 690, top - 204, 64, 80),
        prop_at("great_stupa", "history_bell_stupa", 800, top - 204, 64, 80),
        prop_at("stupa_2_e", "history_bell_stupa", 910, top - 204, 64, 80),
        npc("history_relief_carver", 760, g - 2 * GALLERY_RISE, 63),
        sign("borobudur_sign_ship", 900, g - 3 * GALLERY_RISE - 100, "THE SHIP: carved about 800 CE. In 2003 a copy was built from it and sailed to Ghana.", 765),
        sign("borobudur_sign_1814", 800, g - 4 * GALLERY_RISE - 100, "1814: under volcanic ash and forest. The people nearby had never forgotten it.", 711),
        sign("borobudur_sign_round", 300, top - 60, "THE ROUND TERRACES: 72 latticed stupas around the great one", 540),
        chest("a rubbing of the ship", 300, g - 5 * GALLERY_RISE, "currency:150"),
    ]
    at, size = ROOMS_AT[rid]
    return rid, room(rid, e, at=at, size=size, biome=BIOME[rid], music=MUSIC[rid], bg=BG, title="BOROBUDUR",
                     generator=GENERATOR)


def angkor():
    """Angkor, about 1150-1200 CE: the Khmer capital, a city of water. By
    area the largest city before industry: reservoirs (barays) dug by hand,
    canals that floated the sandstone down from the Kulen hills, and the
    moat of Angkor Wat, crossed by its causeway. Zhou Daguan came from China
    in 1296 and wrote the only eyewitness account of daily life here."""
    rid = "history_angkor"
    moat = (1060, 1640)
    e = [
        start(rid, 160, FLOOR),
        # The West Baray's dike: a raised bank of earth.
        ledge("dike_a", 300, FLOOR - 72, 220),
        ledge("dike_b", 440, FLOOR - 144, 260),
        npc("history_baray_engineer", 560, FLOOR - 144, 61),
        sign("angkor_sign_baray", 560, FLOOR - 380, "THE WEST BARAY: 8 km by 2 km of water, dug by hand about 1050 CE", 600),
        prop_at("blocks", "history_sandstone_blocks", 820, FLOOR, 80, 40),
        sign("angkor_sign_stone", 820, FLOOR - 130, "SANDSTONE: floated down canals from the Kulen hills. See the peg holes?", 654),
        prop_at("cart", "history_ox_cart", 960, FLOOR, 96, 64),
        # The moat, and the causeway over it.
        solid("moat_bed", moat[0], FLOOR + 48, moat[1] - moat[0], H - FLOOR - 48),
        water(f"{rid}_moat", moat[0], FLOOR + 8, moat[1] - moat[0], 40),
        solid("causeway", moat[0], FLOOR - 16, moat[1] - moat[0], 24),
        enemy(rid, 1, "saltwater_crocodile", 1300, FLOOR + 48),
        enemy(rid, 1, "king_cobra", 1240, FLOOR - 16),
        enemy(rid, 2, "king_cobra", 1520, FLOOR - 16),
        sign("angkor_sign_moat", 1350, FLOOR - 240, "THE MOAT: 190 metres wide. Zhou Daguan saw crocodiles in the great lake.", 700),
        # Angkor Wat: three tiers, each higher than the last.
        solid("wat_tier_1", 1760, FLOOR - 72, 880, 72),
        solid("wat_tier_2", 1880, FLOOR - 144, 640, 72),
        solid("wat_tier_3", 2020, FLOOR - 216, 360, 72),
        npc("history_zhou_da_guide", 2200, FLOOR - 216, 66),
        sign("angkor_sign_guide", 2200, FLOOR - 420, "ZHOU DA-GUIDE'S TOURS: the only eyewitness, since 1296", 520),
        sign("angkor_sign_wat", 2200, FLOOR - 380, "ANGKOR WAT, about 1113-1150 CE. It is on the flag of Cambodia.", 590),
        chest("a lotus of gilt bronze", 2470, FLOOR - 144, "currency:150"),
        enemy(rid, 3, "king_cobra", 2700, FLOOR),
        sign("angkor_sign_area", 1400, 180, "BY AREA THE LARGEST CITY BEFORE INDUSTRY: about 1,000 square km", 610),
        sign("angkor_sign", 1400, 140, "ANGKOR: a city of water, 802-1431 CE", 360),
    ]
    return grid_room(rid, "ANGKOR", e, gaps=[moat])


# ---- R1.5: East Asia's coasts ------------------------------------------------


def jomon():
    """Jōmon, about 3000 BCE: Sannai-Maruyama in north Japan, a town of
    foragers who did not farm, yet lived in one place for some 1,500 years:
    pit houses, tended chestnut groves, the bay's fish and shellfish, and
    pottery among the oldest in the world. Up the great six-post structure
    (a tower? a stage?) and over the shell mound."""
    rid = "history_jomon"
    e = [
        start(rid, 160, FLOOR),
        prop_at("pit_house_1", "history_pit_dwelling", 320, FLOOR, 96, 80),
        npc("history_flame_potter", 500, FLOOR, 59),
        prop_at("flame_pot_1", "history_flame_pot", 580, FLOOR, 32, 48),
        prop_at("flame_pot_2", "history_flame_pot", 620, FLOOR, 32, 48),
        sign("jomon_sign_pots", 560, FLOOR - 200, "AMONG THE FIRST POTS ON EARTH: Jōmon pottery began about 14,500 BCE", 630),
        prop_at("pit_house_2", "history_pit_dwelling", 760, FLOOR, 96, 80),
        enemy(rid, 1, "japanese_macaque", 940, FLOOR),
        # The six posts: three floors between them, one over the next.
        prop_at("six_pillars", "history_six_pillars", 1300, FLOOR, 128, 256),
        ledge("pillars_floor_1", 1240, FLOOR - 70, 120),
        ledge("pillars_floor_2", 1240, FLOOR - 128, 120),
        ledge("pillars_floor_3", 1240, FLOOR - 186, 120),
        chest("a comb of red lacquer", 1300, FLOOR - 186, "currency:120"),
        sign("jomon_sign_pillars", 1300, FLOOR - 330, "SIX CHESTNUT POSTS, each a metre thick. A tower? A stage? Nobody knows.", 650),
        npc("history_chestnut_keeper", 1620, FLOOR, 62),
        sign("jomon_sign_chestnut", 1620, FLOOR - 200, "THE CHESTNUT GROVES: tended for centuries. No farms, no hunger.", 580),
        enemy(rid, 1, "asian_black_bear", 1880, FLOOR),
        # The shell mound: centuries of dinners, piled up.
        ledge("shell_mound_a", 2080, FLOOR - 64, 320),
        ledge("shell_mound_b", 2160, FLOOR - 128, 160),
        sign("jomon_sign_mound", 2240, FLOOR - 260, "THE SHELL MOUND: 1,500 years of dinners", 380),
        enemy(rid, 2, "japanese_macaque", 2240, FLOOR - 128),
        sign("jomon_sign", 1400, 140, "JŌMON: a town of foragers, 3000 BCE", 380),
    ]
    return grid_room(rid, "JŌMON", e)


def taiwan():
    """Taiwan, about 2500 BCE: the homeland of the Austronesian languages:
    nine of their ten first branches are spoken only here. Millet and rice
    on the terraces (Nankuanli, with its dogs), Fengtian jade at the
    workshop, and the way down: south over the sea, island to island, to
    the Lapita."""
    rid = "history_taiwan"
    down = LINKS[(3, 1.5)]
    e = [
        start(rid, 160, FLOOR),
        # The terraces of millet, one over the next.
        ledge("terrace_a", 380, FLOOR - 72, 240),
        ledge("terrace_b", 540, FLOOR - 144, 240),
        ledge("terrace_c", 700, FLOOR - 216, 240),
        npc("history_nankuanli_farmer", 820, FLOOR - 216, 64),
        sign("taiwan_sign_farm", 660, FLOOR - 340, "NANKUANLI, about 2800 BCE: rice and millet, and dogs buried with care", 650),
        npc("history_jade_carver", 1100, FLOOR, 60),
        prop_at("jade", "history_jade_workshop", 1220, FLOOR, 80, 40),
        sign("taiwan_sign_jade", 1160, FLOOR - 200, "FENGTIAN JADE: worked here, found from the Philippines to Vietnam", 600),
        enemy(rid, 1, "clouded_leopard", 1500, FLOOR),
        sign("taiwan_sign_down", down + HOLE // 2, FLOOR - 260, "DOWN: the Marianas, and on to the Lapita, island to island", 560),
        sign("taiwan_sign_branches", 2140, FLOOR - 340, "9 OF THE 10 FIRST BRANCHES of the Austronesian languages are spoken only here", 730),
        enemy(rid, 1, "coral_crab", 2200, FLOOR),
        sign("taiwan_sign_now", 2400, FLOOR - 200, "TODAY: Taiwan recognizes 16 Indigenous peoples: Amis, Atayal, Paiwan, Bunun...", 730),
        enemy(rid, 2, "clouded_leopard", 2600, FLOOR),
        sign("taiwan_sign", 1400, 140, "TAIWAN: the homeland of the Austronesian languages, 3000 BCE", 560),
    ]
    return grid_room(rid, "TAIWAN", e)


def silla():
    """Silla, about 640 CE: Gyeongju, the golden capital: the grass mounds of
    the royal tombs, which held gold crowns like trees and antlers and glass
    from as far as Rome; Cheomseongdae, the observatory of Queen Seondeok's
    reign, to climb. The way up is the Silk Road, which brought the glass."""
    rid = "history_silla"
    up = LINKS[(4, 1)]
    e = [
        start(rid, 160, FLOOR),
        prop_at("tumulus_1", "history_royal_tumulus", 520, FLOOR, 192, 80),
        ledge("tumulus_1_low", 440, FLOOR - 40, 160),
        ledge("tumulus_1_top", 470, FLOOR - 76, 100),
        # Cheomseongdae: the wall beside it, its window, a ladder inside, and
        # the frame of beams at its top.
        ledge("observatory_wall", 960, FLOOR - 60, 96),
        ledge("observatory_window", 1068, FLOOR - 104, 64),
        ledge("observatory_ladder", 1076, FLOOR - 160, 48),
        ledge("observatory_top", 1052, FLOOR - 216, 96),
        prop_at("observatory", "history_cheomseongdae", 1100, FLOOR, 96, 224),
        npc("history_star_watcher", 1100, FLOOR - 216, 65),
        sign("silla_sign_observatory", 1100, FLOOR - 330, "CHEOMSEONGDAE, about 640 CE: the oldest standing observatory in East Asia", 690),
        npc("history_queen_seondeok", 1460, FLOOR, 61),
        sign("silla_sign_queen", 1460, FLOOR - 200, "QUEEN SEONDEOK, 632-647: the first of Silla's three queens", 560),
        prop_at("crown", "history_gold_crown", 1680, FLOOR, 48, 56),
        sign("silla_sign_crown", 1680, FLOOR - 140, "GOLD CROWNS like trees and antlers, and glass from as far as Rome", 600),
        enemy(rid, 1, "tiger", 1900, FLOOR),
        prop_at("tumulus_2", "history_royal_tumulus", 2140, FLOOR, 192, 80),
        ledge("tumulus_2_low", 2060, FLOOR - 40, 160),
        ledge("tumulus_2_top", 2090, FLOOR - 76, 100),
        enemy(rid, 1, "asian_black_bear", 2300, FLOOR),
        sign("silla_sign_up", up + HOLE // 2, FLOOR - 300, "UP: the Silk Road. Silla's glass came this way.", 450),
        sign("silla_sign", 1400, 140, "SILLA: the golden kingdom, 57 BCE-935 CE", 400),
    ]
    return grid_room(rid, "SILLA", e)


def song():
    """Hangzhou, about 1200 CE: Lin'an, the Southern Song capital after the
    Jurchen took Kaifeng in 1127; by some estimates the largest city in the
    world. The state prints paper money; movable type (Bi Sheng, about 1040)
    and the compass at sea are a century old. A pleasure boat carries you
    over West Lake; the Leifeng pagoda to climb; the way down to Korea,
    where printing went on. West: the Silk Road; east: the Great Wall."""
    rid = "history_song"
    down = LINKS[(5, 1)]
    stuff, gap = crossing(rid, "West Lake", (760, 1440), "history_lake_boat", w=168, speed=70.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        npc("history_li_qingzhao", 360, FLOOR, 62),
        sign("song_sign_li", 380, FLOOR - 220, "LI QINGZHAO, the great poet of the Song, fled south when Kaifeng fell (1127)", 760),
        prop_at("compass", "history_compass_bowl", 600, FLOOR, 32, 24),
        sign("song_sign_compass", 600, FLOOR - 110, "THE SOUTH-POINTING FISH (1044): a magnetized iron leaf, afloat", 600),
        sign("song_sign_lake", 1100, FLOOR - 300, "WEST LAKE: Su Shi, poet and governor, piled its mud into a causeway (1090)", 720),
        enemy(rid, 1, "silk_moth", 1100, FLOOR - 420),
        npc("history_money_printer", 1620, FLOOR, 64),
        prop_at("money_press", "history_money_press", 1780, FLOOR, 80, 64),
        sign("song_sign_money", 1700, FLOOR - 200, "HUIZI: paper money, printed by the state from 1160", 520),
        enemy(rid, 1, "tiger", 1940, FLOOR),
        sign("song_sign_down", down + HOLE // 2, FLOOR - 300, "DOWN: Korea, where printing went on: wood, then metal type", 580),
        # The Leifeng pagoda (975 CE): up its eaves.
        prop_at("pagoda", "history_pagoda", 2420, FLOOR, 128, 256),
        ledge("pagoda_eave_a", 2320, FLOOR - 80, 200),
        ledge("pagoda_eave_b", 2360, FLOOR - 160, 120),
        chest("a string of 1,000 copper cash", 2420, FLOOR - 160, "currency:120"),
        sign("song_sign_type", 2420, FLOOR - 330, "MOVABLE TYPE: Bi Sheng made it of baked clay, about 1040", 560),
        enemy(rid, 2, "silk_moth", 2620, FLOOR - 300),
        sign("song_sign_restaurants", 2000, FLOOR - 380, "A GUIDE OF 1274 lists the city's restaurants, and hundreds of dishes", 680),
        sign("song_sign", 1400, 140, "HANGZHOU: perhaps the largest city on Earth, 1127-1279 CE", 580),
    ]
    return grid_room(rid, "SONG CHINA", e, gaps=[gap])


def joseon():
    """Hanyang (Seoul), 1446 CE: King Sejong publishes the Hunminjeongeum,
    "the correct sounds to teach the people": 28 letters, now called
    Hangul, made so that everyone could read. His engineer Jang Yeong-sil,
    born a government slave, made the self-striking water clock (1434); the
    record gives the rain gauge (1441) to the crown prince, and the court
    sent one to every province. The water clock and the Hall of Worthies to
    climb. Up: Song China, whose printing Korea took further."""
    rid = "history_joseon"
    up = LINKS[(5, 1)]
    e = [
        start(rid, 160, FLOOR),
        npc("history_king_sejong", 440, FLOOR, 67),
        sign("joseon_sign_letters", 440, FLOOR - 220, "1446: 28 LETTERS, made so that everyone could read", 520),
        sign("joseon_sign_morning", 480, FLOOR - 330, "'A wise man learns them before the morning is over; a fool, in ten days.'", 720),
        enemy(rid, 1, "tiger", 780, FLOOR),
        # The water clock: up its stepped stone stands (the lowest on the
        # right), then over to the roof of the cabinet of figures.
        prop_at("water_clock", "history_water_clock", 1200, FLOOR, 128, 128),
        ledge("clock_stand_low", 1166, FLOOR - 41, 28),
        ledge("clock_stand_high", 1140, FLOOR - 78, 26),
        ledge("clock_cabinet", 1212, FLOOR - 110, 52),
        chest("a page of Gabin type (1434)", 1238, FLOOR - 110, "currency:120"),
        sign("joseon_sign_clock", 1200, FLOOR - 240, "THE SELF-STRIKING WATER CLOCK (1434): bell, drum and gong, by themselves", 700),
        npc("history_jang_yeongsil", 1460, FLOOR, 65),
        prop_at("rain_gauge", "history_rain_gauge", 1560, FLOOR, 32, 56),
        sign("joseon_sign_gauge", 1500, FLOOR - 200, "THE RAIN GAUGE (1441): one standard cylinder, in every province", 560),
        sign("joseon_sign_jang", 1500, FLOOR - 310, "JANG YEONG-SIL: born a government slave; the king made him an official", 690),
        # The Hall of Worthies: its terrace and its eaves.
        ledge("worthies_terrace", 1700, FLOOR - 72, 220),
        ledge("worthies_eave", 1740, FLOOR - 144, 140),
        sign("joseon_sign_worthies", 1810, FLOOR - 400, "THE HALL OF WORTHIES: its scholars wrote the letters' explanation", 640),
        sign("joseon_sign_up", up + HOLE // 2, FLOOR - 470, "UP: Song China. Its printing came this way.", 440),
        enemy(rid, 1, "asian_black_bear", 2400, FLOOR),
        enemy(rid, 2, "tiger", 2640, FLOOR),
        sign("joseon_sign", 1400, 140, "JOSEON: King Sejong's letters, 1446 CE", 420),
    ]
    return grid_room(rid, "JOSEON", e)


def heian():
    """Heian-kyō (Kyoto), about 1000 CE: the court of the Fujiwara regents,
    where women wrote some of the first great works of prose, in kana:
    Murasaki Shikibu's The Tale of Genji and Sei Shōnagon's The Pillow
    Book. They served rival empresses. The street and its ox carriage; the
    garden pond and its red bridge; a mansion's veranda and roof."""
    rid = "history_heian"
    pond = (960, 1140)
    roof_y = FLOOR - 216
    e = [
        start(rid, 160, FLOOR),
        prop_at("ox_carriage", "history_ox_carriage", 440, FLOOR, 112, 80),
        sign("heian_sign_carriage", 440, FLOOR - 160, "IN GENJI, two ladies' servants brawl over a place to watch a parade", 660),
        enemy(rid, 1, "tanuki", 700, FLOOR),
        # The garden pond, and the red bridge over it.
        entity("HazardBlock", pond[0], H - 16, pond[1] - pond[0], 16, name="the garden pond"),
        ledge("bridge_west", 900, FLOOR - 40, 110),
        ledge("bridge_top", 995, FLOOR - 76, 110),
        ledge("bridge_east", 1090, FLOOR - 40, 110),
        npc("history_murasaki_shikibu", 1340, FLOOR, 60),
        prop_at("screen", "history_byobu_screen", 1480, FLOOR, 96, 64),
        sign("heian_sign_genji", 1380, FLOOR - 220, "THE TALE OF GENJI, about 1008: 54 chapters, some 400 people", 620),
        sign("heian_sign_kana", 1380, FLOOR - 330, "KANA: Japan's own letters for its own sounds", 460),
        enemy(rid, 1, "japanese_macaque", 1640, FLOOR),
        # The mansion: up the veranda, a step, and over the roof.
        ledge("veranda", 1800, FLOOR - 56, 600),
        ledge("roof_step", 1740, FLOOR - 136, 96),
        ledge("roof", 1840, roof_y, 520),
        npc("history_sei_shonagon", 2100, FLOOR - 56, 59),
        sign("heian_sign_pillow", 2100, roof_y - 90, "THE PILLOW BOOK: lists of hateful things, and of splendid ones", 620),
        sign("heian_sign_rivals", 2100, roof_y - 180, "MURASAKI ON SEI SHŌNAGON: 'dreadfully conceited'", 520),
        chest("a letter tied to a branch of plum", 2300, roof_y, "currency:120"),
        enemy(rid, 2, "tanuki", 2560, FLOOR),
        sign("heian_sign", 1400, 140, "HEIAN-KYŌ: the court that wrote in kana, 794-1185 CE", 540),
    ]
    return grid_room(rid, "HEIAN-KYŌ", e, gaps=[pond])


def kamakura():
    """Hakata Bay, 1281: the second Mongol invasion of Japan. After the
    first (1274) the Kamakura shogunate built a stone wall along the bay,
    and in 1281 the fleet could not land; a typhoon wrecked it. Takezaki
    Suenaga fought in both, and paid for a scroll of his own deeds. The
    regent Hōjō Tokimune, eighteen in 1268, did not answer Kublai Khan's
    letters. The hatch at the east end goes down to Edo."""
    rid = "history_kamakura"
    down = LINKS[(7, 1)]
    wall = (980, 1380)
    wall_h = 80
    e = [
        start(rid, 160, FLOOR),
        npc("history_hojo_tokimune", 380, FLOOR, 62),
        sign("kamakura_sign_letters", 420, FLOOR - 200, "1268: KUBLAI KHAN wrote to 'the king of Japan'", 500),
        sign("kamakura_sign_unread", 420, FLOOR - 172, "The regent Hōjō Tokimune, 18, did not answer.", 480),
        npc("history_takezaki_suenaga", 680, FLOOR, 62),
        prop_at("scroll", "history_suenaga_scroll", 800, FLOOR, 96, 48),
        sign("kamakura_sign_suenaga", 720, FLOOR - 300, "TAKEZAKI SUENAGA fought in 1274, rode to Kamakura for his reward,", 680),
        sign("kamakura_sign_scroll", 720, FLOOR - 272, "and then paid for a scroll to prove he had earned it.", 560),
        # The stone wall of 1276: on top of it, the bay is below you.
        solid("genko_wall", wall[0], FLOOR - wall_h, wall[1] - wall[0], wall_h),
        ledge("wall_step", wall[0] - 120, FLOOR - 44, 96),
        sign("kamakura_sign_wall", (wall[0] + wall[1]) // 2, FLOOR - 200, "THE STONE WALL, 1276: 20 km along Hakata Bay. In 1281 the fleet could not land.", 760),
        chest("an arrow of 1281, still in the wall", wall[1] - 60, FLOOR - wall_h, "currency:120"),
        enemy(rid, 1, "horse_archer", 1560, FLOOR),
        prop_at("wreck", "history_mongol_wreck", 1820, FLOOR, 160, 80),
        prop_at("tetsuhau", "history_tetsuhau", 2010, FLOOR, 56, 32),
        sign("kamakura_sign_takashima", 1900, FLOOR - 260, "OFF TAKASHIMA the divers found the fleet's ships, and its bombs: the tetsuhau.", 740),
        enemy(rid, 1, "japanese_macaque", 2150, FLOOR),
        enemy(rid, 2, "horse_archer", 2300, FLOOR),
        sign("kamakura_sign_typhoon", 2200, FLOOR - 340, "AUGUST 1281: a typhoon sank the fleet. Later it was called kamikaze, the divine wind.", 780),
        sign("kamakura_sign_down", down + HOLE // 2 - 80, FLOOR - 120, "DOWN: Edo, five hundred years on", 340),
        sign("kamakura_sign", 1400, 140, "HAKATA BAY: the Mongol fleets of 1274 and 1281 CE", 520),
    ]
    return grid_room(rid, "KAMAKURA JAPAN", e)


def edo():
    """Edo (Tokyo), about 1830: a city of a million, and Nihonbashi, the
    bridge that every road of Japan was measured from. Dressed with the
    ninja village's houses, tea house, bridge and storehouse, as a post
    town of the Tōkaidō at the city's edge. Bashō (who walked north in
    1689), Hokusai and his daughter Ōi; one ninja, who admits that his
    black suit came from the theatre. Up: Kamakura."""
    rid = "history_edo"
    river = (1060, 1380)
    e = [
        start(rid, 160, FLOOR),
        prop_at("tea_house", "village_tea_house", 470, FLOOR, 360, 172),
        npc("history_matsuo_basho", 700, FLOOR, 61),
        sign("edo_sign_basho", 600, FLOOR - 240, "MATSUO BASHŌ, 1689: 2,400 km on foot for The Narrow Road to the Deep North", 740),
        sign("edo_sign_frog", 600, FLOOR - 340, "'An old pond. A frog jumps in. The sound of water.' That is the whole poem.", 720),
        npc("history_edo_tea_keeper", 330, FLOOR, 61),
        enemy(rid, 1, "tanuki", 880, FLOOR),
        # Nihonbashi: the bridge over the river, and the drawn bridge behind it.
        prop_at("nihonbashi", "pass_bridge", 1220, FLOOR + 8, 412, 135),
        entity("HazardBlock", river[0], H - 16, river[1] - river[0], 16, name="the Nihonbashi river"),
        ledge("bridge_west", 1020, FLOOR - 40, 120),
        ledge("bridge_top", 1160, FLOOR - 76, 120),
        ledge("bridge_east", 1300, FLOOR - 40, 120),
        sign("edo_sign_bridge", 1220, FLOOR - 290, "NIHONBASHI, 1603: every road in Japan was measured from this bridge", 680),
        npc("history_edo_fishmonger", 1480, FLOOR, 64),
        sign("edo_sign_fish", 1500, FLOOR - 160, "THE FISH MARKET fed a city of a million, 1720", 460),
        prop_at("prints", "history_ukiyoe_stall", 1700, FLOOR, 112, 96),
        npc("history_hokusai", 1820, FLOOR, 60),
        npc("history_katsushika_oi", 1940, FLOOR, 58),
        sign("edo_sign_wave", 1760, FLOOR - 230, "THE GREAT WAVE, about 1831: sold for the price of a double bowl of noodles", 720),
        sign("edo_sign_hokusai", 1820, FLOOR - 330, "HOKUSAI moved house 93 times and changed his name more than 30 times", 680),
        sign("edo_sign_oi", 1940, FLOOR - 130, "ŌI, his daughter: he said she painted women better than he did", 620),
        enemy(rid, 1, "japanese_macaque", 2100, FLOOR),
        prop_at("storehouse", "village_storehouse", 2290, FLOOR, 264, 214),
        prop_at("rice", "history_rice_sheaf", 2110, FLOOR, 48, 64),
        sign("edo_sign_rice", 2240, FLOOR - 270, "1730, OSAKA: the Dōjima rice exchange traded rice not yet grown", 620),
        enemy(rid, 1, "npc_ninja_shadow_duelist_eye_band", 2480, FLOOR),
        sign("edo_sign_ninja", 2200, FLOOR - 400, "THE BLACK SUIT is from the theatre: kabuki stagehands wore black", 640),
        sign("edo_sign_ninja_b", 2200, FLOOR - 372, "so the audience would agree not to see them. So would you.", 580),
        sign("edo_sign_up", LINKS[(7, 1)] + HOLE // 2 - 60, FLOOR - 470, "UP: Kamakura and the Mongol fleets", 360),
        sign("edo_sign", 1400, 140, "EDO: the city of a million, 1603-1868 CE", 440),
    ]
    return grid_room(rid, "EDO", e, gaps=[river])


def meiji():
    """Tokyo, 1872: the Meiji state copies the West at speed. The first
    railway (Shimbashi to Yokohama) ran on an embankment over the sea at
    Takanawa, because the army would not give up its land. Fukuzawa
    Yukichi; Tsuda Umeko, sent to America at six; Kusumoto Ine, the first
    Japanese woman doctor of Western medicine. And the new empire."""
    rid = "history_meiji"
    stuff, gap = crossing(rid, "the sea at Takanawa", (1500, 2160), "history_meiji_train", w=234, speed=80.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        npc("history_fukuzawa_yukichi", 360, FLOOR, 67),
        sign("meiji_sign_fukuzawa", 400, FLOOR - 200, "FUKUZAWA YUKICHI, 1872: 'Heaven does not make one person above another'", 700),
        sign("meiji_sign_note", 400, FLOOR - 300, "He was on the 10,000 yen note from 1984 to 2024.", 500),
        npc("history_tsuda_umeko", 700, FLOOR, 56),
        sign("meiji_sign_umeko", 760, FLOOR - 400, "TSUDA UMEKO went to America in 1871, aged six, and came home at seventeen", 720),
        sign("meiji_sign_umeko_b", 760, FLOOR - 372, "having forgotten her Japanese. In 1900 she founded a college for women.", 700),
        prop_at("rickshaw", "history_jinrikisha", 940, FLOOR, 72, 56),
        npc("history_kusumoto_ine", 1160, FLOOR, 60),
        sign("meiji_sign_ine", 1120, FLOOR - 200, "KUSUMOTO INE: Japan's first woman doctor of Western medicine", 620),
        prop_at("lamp_a", "history_gas_lamp", 1340, FLOOR, 32, 160),
        sign("meiji_sign_rail", 1830, FLOOR - 300, "1872: JAPAN'S FIRST RAILWAY. The army kept its land, so the line went over the sea.", 780),
        enemy(rid, 1, "tanuki", 2250, FLOOR),
        prop_at("ginza", "history_ginza_brick", 2470, FLOOR, 128, 128),
        prop_at("lamp_b", "history_gas_lamp", 2640, FLOOR, 32, 160),
        sign("meiji_sign_ginza", 2440, FLOOR - 250, "GINZA, 1872: rebuilt in brick after a fire. People found it damp.", 620),
        sign("meiji_sign_empire", 1500, FLOOR - 360, "AND AN EMPIRE: Ainu Mosir (1869), Ryukyu (1879), Taiwan (1895), Korea (1910)", 760),
        sign("meiji_sign", 1400, 140, "MEIJI TOKYO: Japan rebuilt in a generation, 1868-1912 CE", 540),
    ]
    return grid_room(rid, "MEIJI TOKYO", e, gaps=[gap])


# ---- R3: South Asia ----------------------------------------------------------


def southern_route():
    """The southern route, 65,000 years ago: along the coast of India, the
    fastest migration in prehistory. Ways up to Sulawesi (by the coasts and
    the sea) and down to Europe (the atlas's road)."""
    rid = "history_southern_route"
    up, down = LINKS[(1, 2.5)], LINKS[(1, 3)]
    e = [
        start(rid, 200, FLOOR),
        sign("route_sign_up", up + 160, FLOOR - 260, "UP: Sulawesi and the islands of Wallacea", 384),
        npc("history_coast_walker", 900, FLOOR, 64),
        enemy(rid, 1, "coral_crab", 1100, FLOOR),
        ledge("rocks_a", 1240, FLOOR - 80, 192),
        ledge("rocks_b", 1460, FLOOR - 160, 192),
        enemy(rid, 1, "tiger", 1600, FLOOR),
        sign("route_sign", 1400, 140, "THE SOUTHERN ROUTE: along the coast, one beach at a time", 520),
        sign("route_sign_down", down + HOLE // 2, FLOOR - 260, "DOWN: Europe, by the atlas's road", 321),
        enemy(rid, 2, "coral_crab", 2160, FLOOR),
        home_at("hut", "history_mud_hut", 2640, FLOOR),
    ]
    return grid_room(rid, "THE SOUTHERN ROUTE", e)


def mehrgarh():
    """Mehrgarh, 7,000 BCE: barley, cotton, and the first dentist."""
    rid = "history_mehrgarh"
    e = [
        start(rid, 160, FLOOR),
        home_at("hut_1", "history_mud_hut", 600, FLOOR),
        npc("history_dentist_of_mehrgarh", 552, FLOOR, 65),
        prop_at("rice", "history_rice_sheaf", 790, FLOOR, 48, 64),
        enemy(rid, 1, "locust_swarm", 1000, FLOOR - 154),
        ledge("terrace_a", 1100, FLOOR - 80, 224),
        ledge("terrace_b", 1360, FLOOR - 160, 224),
        enemy(rid, 1, "tiger", 1500, FLOOR),
        sign("mehrgarh_sign", 1400, 140, "MEHRGARH: barley, cotton and the first dentist, 7,000 BCE", 560),
        sign("mehrgarh_sign_teeth", 600, FLOOR - 250, "DRILLED TEETH: 9,000 years old. Open wide.", 420),
        home_at("hut_2", "history_mud_hut", 2000, FLOOR),
        enemy(rid, 2, "tiger", 2300, FLOOR),
        prop_at("rice_2", "history_rice_sheaf", 2560, FLOOR, 48, 64),
    ]
    return grid_room(rid, "MEHRGARH", e,
                     extra='\n    entity_identity_fields: {"EnemySpawn": "name"},')


def indus_cities():
    """The Indus cities, 2,500 BCE: drains, bricks, and a script that nobody
    can read. The citadel's gate opens for the unicorn seal
    (`history_unicorn_seal`), which is up on the granary's roof."""
    rid = "history_indus_cities"
    gate_x = 1500
    e = [
        start(rid, 160, FLOOR),
        npc("history_priest_king_probably", 420, FLOOR, 66),
        prop_at("bath", "history_great_bath", 700, FLOOR, 192, 96),
        sign("indus_sign_bath", 700, FLOOR - 160, "THE GREAT BATH: waterproof bricks, 4,500 years old", 460),
        enemy(rid, 1, "indus_unicorn", 1000, FLOOR),
        ledge("granary_a", 1080, FLOOR - 80, 160),
        ledge("granary_b", 1240, FLOOR - 160, 160),
        ledge("granary_roof", 1080, FLOOR - 240, 192),
        entity("PickupSpawn", 1176 - 17, FLOOR - 240 - 40 - 17, 34, 34, name="the unicorn seal",
               kind=f"flag:{UNICORN_SEAL}", respawn="Never", sprite="history_unicorn_seal"),
        *gate("history_seal_gate", "the citadel gate", gate_x, f"world.flag_set {UNICORN_SEAL}", "history_seal_gate"),
        sign("indus_sign_gate", gate_x + DOOR_W // 2, FLOOR - DOOR_H - 120, "THE CITADEL: show your seal", 320),
        sign("indus_sign", 1400, 140, "THE INDUS CITIES: the best drains of the ancient world", 520),
        enemy(rid, 2, "indus_unicorn", 1900, FLOOR),
        enemy(rid, 1, "tiger", 2200, FLOOR),
        home_at("hut", "history_mud_hut", 2560, FLOOR),
    ]
    return grid_room(rid, "THE INDUS CITIES", e)


# ---- R2: Oceania and the islands ---------------------------------------------


def sahul():
    """Sahul, 65,000 years ago: the first great sea crossing, to the land
    that is now Australia and New Guinea. A bamboo raft carries you over the
    strait."""
    rid = "history_sahul"
    up, down = LINKS[(1, 1)], LINKS[(1, 2)]
    stuff, gap = crossing(rid, "the strait", (1000, 1700), "history_bamboo_raft")
    e = [
        *stuff,
        start(rid, 200, FLOOR),
        sign("sahul_sign_down", down + HOLE // 2, FLOOR - 260, "DOWN: Lake Mungo, and Sulawesi beyond it", 402),
        npc("history_raft_builder", 860, FLOOR, 66),
        sign("sahul_sign_strait", 1350, FLOOR - 240, "THE STRAIT: out of sight of land, 65,000 years ago", 500),
        sign("sahul_sign", 1400, 140, "SAHUL: the first great sea crossing", 400),
        prop_at("boab", "history_boab_tree", 1860, FLOOR, 160, 192),
        enemy(rid, 1, "diprotodon", 1960, FLOOR),
        sign("sahul_sign_up", up + HOLE // 2, FLOOR - 260, "UP: the mammoth steppe, by the atlas's road", 411),
        prop_at("shelter", "history_rock_shelter", 2400, FLOOR, 160, 128),
        enemy(rid, 1, "megalania", 2300, FLOOR),
        prop_at("boab_2", "history_boab_tree", 2640, FLOOR, 160, 192),
    ]
    return grid_room(rid, "SAHUL", e, gaps=[gap])


def new_guinea_highlands():
    """The New Guinea highlands, 7,000 BCE: one of the places farming was
    invented on its own: taro, bananas and sugar cane in the Kuk swamp."""
    rid = "history_new_guinea_highlands"
    e = [
        start(rid, 160, FLOOR),
        prop_at("fern_1", "history_tree_fern", 360, FLOOR, 96, 192),
        npc("history_kuk_gardener", 560, FLOOR, 62),
        enemy(rid, 1, "cassowary_history", 900, FLOOR),
        ledge("garden_a", 1080, FLOOR - 80, 192),
        ledge("garden_b", 1300, FLOOR - 160, 192),
        ledge("garden_c", 1520, FLOOR - 240, 192),
        prop_at("fern_2", "history_tree_fern", 1400, FLOOR, 96, 192),
        enemy(rid, 2, "cassowary_history", 1800, FLOOR),
        sign("guinea_sign", 1400, 140, "THE NEW GUINEA HIGHLANDS: farming, invented again, by 8000 BCE", 620),
        sign("guinea_sign_kuk", 560, FLOOR - 200, "KUK SWAMP: drained by hand, gardened ever since", 440),
        prop_at("fern_3", "history_tree_fern", 2300, FLOOR, 96, 192),
        enemy(rid, 3, "cassowary_history", 2500, FLOOR),
        sign("guinea_sign_down", LINKS[(2, 2)] + HOLE // 2, FLOOR - 260, "DOWN: Budj Bim, where people farmed eels", 440),
    ]
    return grid_room(rid, "THE NEW GUINEA HIGHLANDS", e)


def lapita_voyagers():
    """The Lapita voyagers, 1,500 BCE: stamped pots, stilt houses over the
    lagoon, and the first people to sail out of sight of land into the
    remote Pacific. Their ancestors came from Taiwan: the way up is the
    way back to East Asia. An outrigger canoe crosses the lagoon."""
    rid = "history_lapita_voyagers"
    up = LINKS[(3, 1.75)]
    stuff, gap = crossing(rid, "the lagoon", (1000, 1600), "history_outrigger_canoe", w=176)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("house", "history_stilt_house", 400, FLOOR, 128, 160),
        npc("history_lapita_potter", 620, FLOOR, 63),
        prop_at("pot", "history_lapita_pot", 740, FLOOR, 48, 48),
        sign("lapita_sign_pot", 700, FLOOR - 200, "LAPITA POTS: stamped with a toothed comb. Find one, and you know who came by.", 700),
        prop_at("palm_1", "history_coconut_palm", 880, FLOOR, 96, 192),
        sign("lapita_sign_lagoon", 1300, FLOOR - 260, "THE LAGOON: houses on stilts, canoes to the reef", 440),
        sign("lapita_sign_up", up + HOLE // 2, FLOOR - 300, "UP: the Marianas, and Taiwan, the homeland, beyond them", 560),
        sign("lapita_sign", 1400, 140, "THE LAPITA VOYAGERS: out of sight of land, into the open Pacific, 1,500 BCE", 720),
        enemy(rid, 1, "coconut_crab", 2050, FLOOR),
        prop_at("palm_2", "history_coconut_palm", 2200, FLOOR, 96, 192),
        enemy(rid, 1, "coral_crab", 1800, FLOOR),
        enemy(rid, 2, "coconut_crab", 2660, FLOOR),
    ]
    return grid_room(rid, "THE LAPITA VOYAGERS", e, gaps=[gap])


def wayfinders():
    """The wayfinders: the Polynesian voyagers who found every island of the
    Pacific by stars, swells and birds. A double-hulled voyaging canoe
    crosses the open sea; frigatebirds attack on the way."""
    rid = "history_wayfinders"
    stuff, gap = crossing(rid, "the open sea", (1000, 2300), "history_voyaging_canoe", w=208, speed=110.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("compass", "history_star_compass", 460, FLOOR, 128, 32),
        sign("wayfinders_sign_compass", 460, FLOOR - 160, "THE STAR COMPASS: where each star rises and sets (in the navigator's head)", 680),
        npc("history_wayfinder", 680, FLOOR, 67),
        prop_at("breadfruit", "history_breadfruit_tree", 860, FLOOR, 128, 160),
        sign("wayfinders_sign_birds", 1500, FLOOR - 340, "AT DUSK THE TERNS FLY HOME TO LAND: follow them", 480),
        enemy(rid, 1, "frigatebird", 1350, FLOOR - 300),
        enemy(rid, 2, "frigatebird", 1800, FLOOR - 360),
        enemy(rid, 3, "frigatebird", 2150, FLOOR - 280),
        sign("wayfinders_sign", 1400, 140, "THE WAYFINDERS: across the Pacific with no instruments but the sky, the swells and the birds", 820),
        prop_at("palm", "history_coconut_palm", 2480, FLOOR, 96, 192),
        enemy(rid, 1, "coconut_crab", 2640, FLOOR),
    ]
    return grid_room(rid, "THE WAYFINDERS", e, gaps=[gap])


def rapa_nui():
    """Rapa Nui, 1200 CE on: the moai, carved in the crater and walked
    upright with ropes; rongorongo, which nobody can read; and the sweet
    potato from South America. Ride a walking moai over the quarry ditch.
    At the east end, a plain sign says what happened in 1862."""
    rid = "history_rapa_nui"
    top = FLOOR - 176
    stuff, gap = crossing(rid, "the quarry ditch", (1400, 1900), "history_walking_moai", w=40, speed=40.0, top=top)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("moai_1", "history_moai", 400, FLOOR, 96, 192),
        prop_at("moai_2", "history_moai", 540, FLOOR, 96, 192),
        npc("history_moai_carver", 740, FLOOR, 66),
        prop_at("tablet", "history_rongorongo_tablet", 880, FLOOR, 48, 32),
        sign("rapa_nui_sign_tablet", 880, FLOOR - 160, "RONGORONGO: a script nobody can read (yet)", 400),
        prop_at("kumara", "history_kumara", 1020, FLOOR, 64, 48),
        sign("rapa_nui_sign_kumara", 1020, FLOOR - 260, "KUMARA: the sweet potato, from South America. Somebody went there and came back.", 720),
        npc("history_thor_hey_im_right_dahl", 1160, FLOOR, 73),
        # Up to the moai's head, over the ditch on it, and down.
        ledge("ditch_step_a", 1240, FLOOR - 88, 96),
        ledge("ditch_step_b", 1304, top, 96),
        sign("rapa_nui_sign_walk", 1650, top - 160, "THE MOAI WALKED: rocked upright with ropes, as the island's stories say", 600),
        ledge("ditch_far", 1900, top, 96),
        ledge("ditch_far_step", 1996, FLOOR - 88, 96),
        sign("rapa_nui_sign", 1400, 140, "RAPA NUI: the most remote inhabited island, settled about 1200 CE", 620),
        enemy(rid, 1, "pacific_rat", 2160, FLOOR),
        enemy(rid, 2, "pacific_rat", 2260, FLOOR),
        enemy(rid, 3, "pacific_rat", 2360, FLOOR),
        prop_at("moai_3", "history_moai", 2560, FLOOR, 96, 192),
        sign("rapa_nui_sign_1862_a", 2400, FLOOR - 340, "1862: slave ships took about 1,500 people; disease took most of the rest.", 680),
        sign("rapa_nui_sign_1862_b", 2400, FLOOR - 312, "The story that the islanders ruined their own island is mostly wrong.", 640),
    ]
    return grid_room(rid, "RAPA NUI", e, gaps=[gap])


# ---- R1: East Asia and the steppe ---------------------------------------------

def tonga_samoa():
    """Tonga and Samoa, about 1200: the Tuʻi Tonga, whose power reached by
    sea across West Polynesia; the trilithon Haʻamonga ʻa Maui, built for
    Tuʻitātui; ngatu (bark cloth); a voyaging canoe over the lagoon to
    Samoa, its fale and its tatau, which gave English the word 'tattoo'."""
    rid = "history_tonga_samoa"
    stuff, gap = crossing(rid, "the lagoon (sharks)", (1500, 2100), "history_voyaging_canoe", w=208, speed=100.0)
    # The top of the lintel (the art's HAAMONGA_SPAN and HAAMONGA_TOP, at half size).
    lintel = (1100 - 144 + 20, FLOOR - 224 + 29, 248)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        npc("history_ngatu_maker", 360, FLOOR, 63),
        prop_at("ngatu", "history_ngatu_board", 520, FLOOR, *L1_PROP["history_ngatu_board"]),
        sign("tonga_sign_ngatu", 440, FLOOR - 200, "NGATU: bark cloth, beaten thin and printed; some are tens of metres long", 700),
        enemy(rid, 1, "coconut_crab", 760, FLOOR),
        prop_at("haamonga", "history_haamonga", 1100, FLOOR, *L1_PROP["history_haamonga"]),
        ledge("haamonga_step", 780, FLOOR - 68, 90),
        ledge("haamonga_step_b", 860, FLOOR - 132, 90),
        ledge("haamonga_lintel", *lintel),
        npc("history_tuitatui", 1300, FLOOR, 69),
        sign("tonga_sign_trilithon", 1100, FLOOR - 400, "HAʻAMONGA ʻA MAUI, about 1200: three slabs of coral stone, 30 to 40 tonnes each", 760),
        sign("tonga_sign_solstice", 1100, FLOOR - 372, "Marks on the lintel may point to the sunrise of the solstice.", 600),
        sign("tonga_sign_reach", 1800, FLOOR - 300, "THE TUʻI TONGA: a power that reached by sea to Samoa, Fiji and beyond", 700),
        enemy(rid, 1, "frigatebird", 1800, FLOOR - 380),
        prop_at("fale", "history_samoan_fale", 2300, FLOOR, *L1_PROP["history_samoan_fale"]),
        prop_at("kava", "history_kava_bowl", 2420, FLOOR, *L1_PROP["history_kava_bowl"]),
        npc("history_tufuga_tatau", 2540, FLOOR, 66),
        sign("tonga_sign_tatau", 2460, FLOOR - 260, "TATAU: the Polynesian word gave English 'tattoo'", 500),
        sign("tonga_sign_pea", 2460, FLOOR - 160, "THE PEʻA: waist to knee, by hand, over days", 440),
        enemy(rid, 2, "coconut_crab", 2700, FLOOR),
        sign("tonga_sign", 1400, 140, "TONGA AND SAMOA: the Tuʻi Tonga and the open sea, about 950-1500 CE", 660),
    ]
    return grid_room(rid, "TONGA AND SAMOA", e, gaps=[gap])


def aotearoa():
    """Aotearoa, about 1280-1500: the last great land that people reached,
    by voyaging canoe. Moa, and Haast's eagle that hunted them, gone within
    a few lifetimes; kūmara from South America; a pā of terraces and
    palisades; pounamu. Rapa Nui, Hawaiʻi and Aotearoa are the corners of
    the Polynesian Triangle."""
    rid = "history_aotearoa"
    e = [
        start(rid, 160, FLOOR),
        prop_at("waka", "history_voyaging_canoe", 330, FLOOR, 208, 104),
        sign("aotearoa_sign_arrival", 360, FLOOR - 300, "ABOUT 1280: the last great land that people found", 500),
        sign("aotearoa_sign_triangle", 360, FLOOR - 400, "THE POLYNESIAN TRIANGLE: Hawaiʻi, Rapa Nui and Aotearoa, all by canoe", 700),
        npc("history_moa_hunter", 560, FLOOR, 67),
        enemy(rid, 1, "moa", 800, FLOOR),
        sign("aotearoa_sign_moa", 800, FLOOR - 260, "MOA: nine kinds, the tallest 3.6 metres. In about 150 years all were gone.", 720),
        enemy(rid, 1, "haast_eagle", 1100, FLOOR - 240),
        sign("aotearoa_sign_eagle", 1150, FLOOR - 160, "HAAST'S EAGLE hunted moa. When the moa went, it went.", 540),
        prop_at("rua", "history_rua_pit", 1300, FLOOR, *L1_PROP["history_rua_pit"]),
        sign("aotearoa_sign_kumara", 1300, FLOOR - 220, "KŪMARA: a sweet potato from South America. Polynesians got there first.", 700),
        # The pā: up its terraces to the palisade.
        ledge("pa_terrace_a", 1480, FLOOR - 80, 200),
        ledge("pa_terrace_b", 1600, FLOOR - 160, 200),
        ledge("pa_terrace_c", 1720, FLOOR - 240, 220),
        prop_at("palisade", "history_palisade", 1830, FLOOR - 240, 96, 64),
        chest("a kūmara from the rua", 1760, FLOOR - 240, "currency:120"),
        sign("aotearoa_sign_pa", 1700, FLOOR - 400, "THE PĀ: hill forts of terraces and palisades. There are thousands.", 640),
        npc("history_pounamu_carver", 2100, FLOOR, 63),
        prop_at("adze", "history_pounamu_adze", 2230, FLOOR, *L1_PROP["history_pounamu_adze"]),
        sign("aotearoa_sign_pounamu", 2160, FLOOR - 220, "POUNAMU: greenstone, so tough that one adze takes weeks", 560),
        enemy(rid, 1, "kiwi", 2450, FLOOR),
        sign("aotearoa_sign", 1400, 140, "AOTEAROA: the last land that people found, about 1280-1769 CE", 600),
    ]
    return grid_room(rid, "AOTEAROA", e,
                     extra='\n    entity_identity_fields: {"EnemySpawn": "name"},')


def waitangi():
    """Waitangi, 6 February 1840: the Treaty, in two texts that do not say
    the same thing. Henry Williams translated it overnight; Ana Hamu was one
    of the few women who signed; Hōne Heke signed, and in 1844-45 cut down
    the British flagstaff at Kororāreka four times. Down: Sydney, which
    ruled New Zealand until 1841."""
    rid = "history_waitangi"
    down = LINKS[(8, 2)]
    e = [
        start(rid, 160, FLOOR),
        npc("history_henry_williams", 380, FLOOR, 67),
        prop_at("table", "history_treaty_table", 520, FLOOR, *L1_PROP["history_treaty_table"]),
        sign("waitangi_sign_night", 450, FLOOR - 200, "4 FEBRUARY 1840: Henry Williams and his son translated it overnight", 680),
        sign("waitangi_sign_english", 760, FLOOR - 400, "THE ENGLISH TEXT: the chiefs cede 'sovereignty'.", 500),
        sign("waitangi_sign_maori", 760, FLOOR - 372, "THE MĀORI TEXT: they give 'kāwanatanga', governance,", 540),
        sign("waitangi_sign_maori_b", 760, FLOOR - 344, "and keep 'tino rangatiratanga', their full chieftainship.", 560),
        sign("waitangi_sign_which", 760, FLOOR - 316, "Which one did they sign? New Zealand still asks.", 500),
        prop_at("house", "history_treaty_house", 900, FLOOR, *L1_PROP["history_treaty_house"]),
        npc("history_ana_hamu", 1180, FLOOR, 63),
        sign("waitangi_sign_women", 1180, FLOOR - 200, "ANA HAMU: one of the few women who signed. Others were turned away.", 660),
        enemy(rid, 1, "kiwi", 1400, FLOOR),
        npc("history_hone_heke", 1700, FLOOR, 68),
        prop_at("flagstaff", "history_flagstaff", 1860, FLOOR, *L1_PROP["history_flagstaff"]),
        sign("waitangi_sign_heke", 1700, FLOOR - 300, "HŌNE HEKE signed first. In 1844-45 he cut down the British flagstaff", 680),
        sign("waitangi_sign_heke_b", 1700, FLOOR - 272, "at Kororāreka four times. The fourth was sheathed in iron.", 600),
        enemy(rid, 2, "kiwi", 2100, FLOOR),
        sign("waitangi_sign_day", 2100, FLOOR - 200, "6 FEBRUARY: Waitangi Day, New Zealand's national day", 520),
        sign("waitangi_sign_down", down + HOLE // 2, FLOOR - 120, "DOWN: Sydney, which ruled New Zealand until 1841", 500),
        sign("waitangi_sign", 1400, 140, "WAITANGI, 1840: one treaty, two texts", 400),
    ]
    return grid_room(rid, "WAITANGI", e)


# ---- R1¾: Micronesia -----------------------------------------------------------


def walk_top(name, kind, x, floor=FLOOR):
    """The ledge on the level top of the prop `kind` placed by `prop_at` at
    `x` on `floor`: its walk line from the art (`L2_WALK`, frame px), at half
    size. Returns the ledge and the y of its top."""
    w, h = L2_PROP[kind]
    x0, x1, top = L2_WALK[kind]
    y = floor - h + top // 2
    return ledge(name, x - w // 2 + x0 // 2, y, (x1 - x0) // 2), y


def steps_to(name, x_right, top, rise=64, w=90, floor=FLOOR):
    """Ledges that climb from `floor` to the height `top`, each `rise` above
    the last, the highest one ending at `x_right`, each lower one further to
    the left. The last jump is from the highest ledge onto `top`."""
    ys = list(range(floor - rise, top + rise // 2, -rise))
    return [ledge(f"{name}_{n}", x_right - w - (len(ys) - 1 - n) * (w - 24), y, w) for n, y in enumerate(ys)]


def marianas():
    """Guåhan (Guam) and the Marianas: the Chamorro (CHamoru) sailed here
    from island Southeast Asia about 1500 BCE, one of the longest sea
    crossings of its time. Houses on latte stones; the sakman, the flying
    proa. Magellan came in 1521; the Spanish took the islands in the wars of
    1668-1695, and most of the people died. Up: Taiwan; down: the Lapita."""
    rid = "history_marianas"
    up, down = LINKS[(3, 1.5)], LINKS[(3, 1.75)]
    stuff, gap = crossing(rid, "the reef", (560, 1060), "history_sakman", w=(L2_WALK["history_sakman"][1] - L2_WALK["history_sakman"][0]) // 2, speed=120.0)
    latte, latte_y = walk_top("latte_floor", "history_latte_house", 1360)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        npc("history_latte_builder", 300, FLOOR, L2_H["history_latte_builder"]),
        prop_at("lusong", "history_lusong", 420, FLOOR, *L2_PROP["history_lusong"]),
        sign("marianas_sign_crossing", 800, FLOOR - 300, "1500 BCE: about 2,000 km of open sea from the Philippines. One of the longest crossings of its time.", 820),
        enemy(rid, 1, "fanihi", 900, FLOOR - 320),
        prop_at("latte", "history_latte_house", 1360, FLOOR, *L2_PROP["history_latte_house"]),
        *steps_to("latte_step", 1360 - L2_PROP["history_latte_house"][0] // 2 + L2_WALK["history_latte_house"][0] // 2, latte_y),
        latte,
        chest("a shell adze", 1360, latte_y, "currency:120"),
        sign("marianas_sign_latte", 1360, FLOOR - 400, "LATTE: stone pillars and capstones that held houses up. Some stand 5 m tall.", 720),
        sign("marianas_sign_magellan", 2120, FLOOR - 400, "1521: Magellan's crew came for water and food, and called the islands 'of thieves'.", 760),
        sign("marianas_sign_wars", 2120, FLOOR - 372, "1668-1695: the Spanish-Chamorro wars. Disease and war killed most of the people.", 760),
        npc("history_hurao", 2160, FLOOR, L2_H["history_hurao"]),
        sign("marianas_sign_hurao", 2160, FLOOR - 220, "HURAO, 1671: he called on the CHamoru to drive the Spanish out", 600),
        enemy(rid, 1, "coconut_crab", 2660, FLOOR),
        sign("marianas_sign_up", up + HOLE // 2, FLOOR - 300, "UP: Taiwan, where the Austronesian languages began", 520),
        sign("marianas_sign_down", down + HOLE // 2, FLOOR - 120, "DOWN: the Lapita, the other voyagers", 380),
        sign("marianas_sign", 1400, 140, "THE MARIANAS: the CHamoru and their latte, 1500 BCE-1700 CE", 560),
    ]
    return grid_room(rid, "THE MARIANAS", e, gaps=[gap])


def nan_madol():
    """Nan Madol, off Pohnpei, about 1180-1628: the seat of the Saudeleur
    dynasty, nearly a hundred islets built on the reef of basalt columns
    laid like a log cabin, with canals between. Isokelekel ended the
    Saudeleur rule; the Nahnmwarki chiefs he founded still have their
    titles. Wade the canals; walk the tops of the walls."""
    rid = "history_nan_madol"
    c1, g1 = paddy(rid, 1, 860, 1060)
    c2, g2 = paddy(rid, 2, 1560, 1760)
    wall_1, wall_1_y = walk_top("wall_1_top", "history_basalt_wall", 700)
    wall_2, wall_2_y = walk_top("wall_2_top", "history_basalt_wall", 1300)
    wall_3, wall_3_y = walk_top("wall_3_top", "history_basalt_wall", 1960)
    half = L2_PROP["history_basalt_wall"][0] // 2
    e = [
        *c1, *c2,
        start(rid, 160, FLOOR),
        npc("history_basalt_hauler", 360, FLOOR, L2_H["history_basalt_hauler"]),
        sign("nan_madol_sign_basalt", 380, FLOOR - 220, "BASALT: about 750,000 tonnes, in columns. How they moved them, nobody knows.", 720),
        prop_at("wall_1", "history_basalt_wall", 700, FLOOR, *L2_PROP["history_basalt_wall"]),
        *steps_to("wall_1_step", 700 - half + L2_WALK["history_basalt_wall"][0] // 2, wall_1_y),
        wall_1,
        enemy(rid, 1, "coral_crab", 960, FLOOR + 30),
        prop_at("wall_2", "history_basalt_wall", 1300, FLOOR, *L2_PROP["history_basalt_wall"]),
        *steps_to("wall_2_step", 1300 - half + L2_WALK["history_basalt_wall"][0] // 2, wall_2_y),
        wall_2,
        chest("a shell-money belt", 1300, wall_2_y, "currency:120"),
        sign("nan_madol_sign_islets", 1300, FLOOR - 400, "ABOUT 1180-1628: nearly 100 islets on the reef, with canals between", 640),
        prop_at("sakau", "history_sakau_stone", 1440, FLOOR, *L2_PROP["history_sakau_stone"]),
        prop_at("wall_3", "history_basalt_wall", 1960, FLOOR, *L2_PROP["history_basalt_wall"]),
        *steps_to("wall_3_step", 1960 - half + L2_WALK["history_basalt_wall"][0] // 2, wall_3_y),
        wall_3,
        enemy(rid, 2, "coral_crab", 1660, FLOOR + 30),
        npc("history_isokelekel", 2340, FLOOR, L2_H["history_isokelekel"]),
        sign("nan_madol_sign_saudeleur", 2340, FLOOR - 260, "THE SAUDELEUR ruled Pohnpei from here, until Isokelekel ended it", 640),
        sign("nan_madol_sign_today", 2340, FLOOR - 232, "His Nahnmwarki titles go on today. A World Heritage site since 2016.", 680),
        sign("nan_madol_sign", 1400, 140, "NAN MADOL: a city of basalt on the reef, 1180-1628", 520),
    ]
    return grid_room(rid, "NAN MADOL", e, gaps=[g1, g2])


def marshalls():
    """The Marshall Islands, about 1500-1900: low coral atolls and the long
    swells of the open ocean. Navigators learned the swells, and how islands
    bend them, from charts of sticks and shells; at sea they read the swells
    with their bodies. A canoe crosses the pass in the reef."""
    rid = "history_marshalls"
    stuff, gap = crossing(rid, "the pass in the reef", (900, 1500), "history_outrigger_canoe", w=176, speed=110.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        npc("history_ri_meto", 420, FLOOR, L2_H["history_ri_meto"]),
        prop_at("chart", "history_stick_chart", 580, FLOOR, *L2_PROP["history_stick_chart"]),
        sign("marshalls_sign_chart", 520, FLOOR - 220, "STICK CHARTS: curved sticks for the swells, shells for the islands", 620),
        sign("marshalls_sign_body", 520, FLOOR - 192, "They stayed on land. At sea the navigator felt the swells.", 560),
        prop_at("palm_1", "history_coconut_palm", 780, FLOOR, 96, 192),
        enemy(rid, 1, "frigatebird", 1200, FLOOR - 380),
        sign("marshalls_sign_pass", 1200, FLOOR - 260, "THE PASS: where the lagoon meets the open ocean", 460),
        prop_at("palm_2", "history_coconut_palm", 1640, FLOOR, 96, 192),
        npc("history_pandanus_weaver", 1900, FLOOR, L2_H["history_pandanus_weaver"]),
        sign("marshalls_sign_atolls", 1900, FLOOR - 220, "29 ATOLLS AND 5 ISLANDS, most no more than 2 m above the sea", 600),
        enemy(rid, 1, "coconut_crab", 2300, FLOOR),
        prop_at("palm_3", "history_coconut_palm", 2520, FLOOR, 96, 192),
        sign("marshalls_sign", 1400, 140, "THE MARSHALL ISLANDS: the navigators of the swells, 1500-1900", 600),
    ]
    return grid_room(rid, "THE MARSHALL ISLANDS", e, gaps=[gap])


def yap():
    """Yap, about 1500-1900: rai, the stone money, quarried in Palau and
    carried 400 km home by canoe and raft. A stone's worth is its story:
    who made it, how hard the voyage was. Big stones never move; their
    owners change. One stone sank on the way home and is still owned. After
    1871 David O'Keefe brought rai on his ship with iron tools; they were
    worth less."""
    rid = "history_yap"
    stuff, gap = crossing(rid, "the reef channel", (1180, 1580), "history_outrigger_canoe", w=176, speed=100.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("rai_1", "history_rai_big", 480, FLOOR, *L2_PROP["history_rai_big"]),
        npc("history_rai_owner", 700, FLOOR, L2_H["history_rai_owner"]),
        prop_at("rai_small", "history_rai_small", 820, FLOOR, *L2_PROP["history_rai_small"]),
        sign("yap_sign_rai", 600, FLOOR - 300, "RAI: stone money, up to 3.6 m across. The big ones never move. Their owners change.", 800),
        sign("yap_sign_story", 600, FLOOR - 272, "A stone is worth its story: who carved it, and how hard the voyage was.", 680),
        sign("yap_sign_palau", 1380, FLOOR - 300, "QUARRIED IN PALAU, 400 km away, and brought home by canoe and raft", 640),
        npc("history_palau_quarrier", 1760, FLOOR, L2_H["history_palau_quarrier"]),
        sign("yap_sign_sunk", 1760, FLOOR - 220, "One stone sank on the way home. Everyone agreed it still counted.", 620),
        prop_at("rai_2", "history_rai_big", 2000, FLOOR, *L2_PROP["history_rai_big"]),
        prop_at("faluw", "history_faluw", 2400, FLOOR, *L2_PROP["history_faluw"]),
        sign("yap_sign_okeefe", 2200, FLOOR - 400, "1871: David O'Keefe brought rai cut with iron tools on his ship. Easy stones were worth less.", 820),
        sign("yap_sign_friedman", 2200, FLOOR - 372, "Economists still argue about Yap: is money a thing, or a record of who owes whom?", 780),
        enemy(rid, 1, "coconut_crab", 2660, FLOOR),
        sign("yap_sign", 1400, 140, "YAP: the stone money, 1500-1900", 360),
    ]
    return grid_room(rid, "YAP", e, gaps=[gap])


def nauru():
    """Nauru, about 1920-1968: an island mined for phosphate since 1906;
    'topside' is a field of coral pinnacles where the phosphate was dug out
    between them. Japan occupied it in 1942 and in 1943 sent 1,200 Nauruans
    to Chuuk; many did not come back. Independent in 1968 under Hammer
    DeRoburt; in 1989 it took Australia to the International Court for the
    land that was mined, and settled in 1993. Half sober."""
    rid = "history_nauru"
    cant, cant_y = walk_top("cantilever_arm", "history_phosphate_cantilever", 2340)
    pw, ph = L2_PROP["history_pinnacles"]
    e = [
        start(rid, 160, FLOOR),
        npc("history_phosphate_digger", 380, FLOOR, L2_H["history_phosphate_digger"]),
        sign("nauru_sign_dug", 400, FLOOR - 220, "PHOSPHATE: bird droppings, turned to rock over ages, dug for farm fertiliser", 720),
        # Topside: over the pinnacles, from top to top.
        prop_at("pinnacles_1", "history_pinnacles", 700, FLOOR, pw, ph),
        ledge("pinnacles_1_top", 700 - pw // 4, FLOOR - ph + 8, pw // 2),
        prop_at("pinnacles_2", "history_pinnacles", 900, FLOOR, pw, ph),
        ledge("pinnacles_2_top", 900 - pw // 4, FLOOR - ph + 8, pw // 2),
        prop_at("pinnacles_3", "history_pinnacles", 1100, FLOOR, pw, ph),
        ledge("pinnacles_3_top", 1100 - pw // 4, FLOOR - ph + 8, pw // 2),
        sign("nauru_sign_topside", 900, FLOOR - 400, "TOPSIDE: four fifths of the island were dug away, down to the coral", 660),
        enemy(rid, 1, "frigatebird", 1300, FLOOR - 160),
        sign("nauru_sign_birds", 1300, FLOOR - 300, "Nauruans tamed frigatebirds and flew them in contests", 520),
        sign("nauru_sign_1942", 1560, FLOOR - 200, "1942: Japan occupied Nauru. In 1943 it sent 1,200 Nauruans to Chuuk; many did not come back.", 820),
        npc("history_hammer_deroburt", 1880, FLOOR, L2_H["history_hammer_deroburt"]),
        sign("nauru_sign_1968", 1880, FLOOR - 300, "31 JANUARY 1968: independence, with Hammer DeRoburt at its head", 600),
        sign("nauru_sign_court", 1880, FLOOR - 272, "1989: Nauru took Australia to the International Court for its land. Settled 1993.", 760),
        prop_at("cantilever", "history_phosphate_cantilever", 2340, FLOOR, *L2_PROP["history_phosphate_cantilever"]),
        *steps_to("cantilever_step", 2340 - L2_PROP["history_phosphate_cantilever"][0] // 2 + L2_WALK["history_phosphate_cantilever"][0] // 2, cant_y),
        cant,
        chest("a frigatebird feather", 2500, cant_y, "currency:120"),
        sign("nauru_sign", 1400, 140, "NAURU: an island shipped away, 1906-1968", 440),
    ]
    return grid_room(rid, "NAURU", e,
                     extra='\n    entity_identity_fields: {"EnemySpawn": "name"},')


def bikini():
    """Bikini Atoll, 1946, sober: the 167 people of Bikini were moved away in
    March 1946 so that the United States could test atomic bombs there,
    'for the good of mankind'. 23 tests at Bikini, 67 in the Marshall
    Islands; Bravo, 1954, poisoned Rongelap. Bikini is still not safe to
    live on. No creatures; no cloud is shown."""
    rid = "history_bikini"
    c1, g1 = paddy(rid, 1, 1680, 2420)
    e = [
        *c1,
        start(rid, 160, FLOOR),
        prop_at("house_1", "history_empty_house", 480, FLOOR, *L2_PROP["history_empty_house"]),
        npc("history_juda", 760, FLOOR, L2_H["history_juda"]),
        sign("bikini_sign_ask", 760, FLOOR - 260, "MARCH 1946: a US commodore asked the people to leave 'for the good of mankind'", 760),
        sign("bikini_sign_juda", 760, FLOOR - 232, "Their leader, Juda Kessibuki, said they would go.", 500),
        prop_at("house_2", "history_empty_house", 1100, FLOOR, *L2_PROP["history_empty_house"]),
        npc("history_bikini_elder", 1340, FLOOR, L2_H["history_bikini_elder"]),
        sign("bikini_sign_rongerik", 1400, FLOOR - 220, "Rongerik, where they were sent, could not feed them. They nearly starved.", 700),
        prop_at("ship", "history_target_ship", 2050, FLOOR + 24, *L2_PROP["history_target_ship"]),
        sign("bikini_sign_tests", 2050, FLOOR - 400, "1946-1958: 23 tests at Bikini, 67 in the Marshall Islands", 560),
        sign("bikini_sign_bravo", 2050, FLOOR - 372, "1954, BRAVO: its fallout fell on the people of Rongelap", 540),
        sign("bikini_sign_moruroa", 2050, FLOOR - 344, "France tested 193 bombs in French Polynesia, at Moruroa and Fangataufa, until 1996", 780),
        sign("bikini_sign_now", 2560, FLOOR - 220, "TODAY: Bikini is still not safe to live on", 420),
        sign("bikini_sign", 1400, 140, "BIKINI, 1946: the people who were moved", 440),
    ]
    return grid_room(rid, "BIKINI, 1946", e, gaps=[g1])


# ---- R2¼: Australia ------------------------------------------------------------


def lake_mungo():
    """Lake Mungo, in the Willandra Lakes: about 42,000 years ago people
    fished and lived on its shores, and buried Mungo Lady and Mungo Man,
    among the oldest known ritual burials. 20,000 years ago people
    left their footprints in the clay. The Paakantyi, Mutthi Mutthi and
    Ngiyampaa are its owners today; Mungo Man came home in 2017. The room
    shows the burials only in words. Up: Sahul; down: Sulawesi."""
    rid = "history_lake_mungo"
    up, down = LINKS[(1, 2)], LINKS[(1, 2.25)]
    e = [
        start(rid, 1100, FLOOR),
        sign("mungo_sign_up", up + HOLE // 2 + 160, FLOOR - 400, "UP: Sahul, the first crossing", 360),
        enemy(rid, 1, "diprotodon", 300, FLOOR),
        npc("history_mungo_fisher", 920, FLOOR, 61),
        prop_at("midden", "history_shell_midden", 1040, FLOOR, *L1_PROP["history_shell_midden"]),
        sign("mungo_sign_lake", 980, FLOOR - 220, "42,000 YEARS AGO this was a full lake: fish, mussels, yabbies", 620),
        # The Walls of China: up the dune's shelves.
        ledge("lunette_a", 1300, FLOOR - 80, 180),
        ledge("lunette_b", 1420, FLOOR - 160, 180),
        ledge("lunette_c", 1560, FLOOR - 240, 160),
        chest("a freshwater mussel shell", 1620, FLOOR - 240, "currency:100"),
        sign("mungo_sign_walls", 1500, FLOOR - 400, "THE WALLS OF CHINA: a dune that the wind keeps carving", 540),
        sign("mungo_sign_burials", 1500, FLOOR - 372, "Here lay Mungo Lady and Mungo Man, among the oldest ritual burials known.", 720),
        prop_at("footprints", "history_mungo_footprints", 1900, FLOOR, *L1_PROP["history_mungo_footprints"]),
        sign("mungo_sign_footprints", 1900, FLOOR - 160, "FOOTPRINTS, 20,000 years old: a child, a runner, someone on one leg", 660),
        npc("history_mungo_ranger", 2150, FLOOR, 64),
        sign("mungo_sign_home", 2150, FLOOR - 260, "2017: Mungo Man came home to country, 43 years after he was dug up", 660),
        enemy(rid, 1, "emu", 2380, FLOOR),
        sign("mungo_sign_down", down + HOLE // 2 - 60, FLOOR - 120, "DOWN: Sulawesi, by sea", 260),
        sign("mungo_sign", 1400, 140, "LAKE MUNGO: 42,000 years on one shore", 400),
    ]
    return grid_room(rid, "LAKE MUNGO", e)


def budj_bim():
    """Budj Bim, in Gunditjmara country (south-west Victoria): for at least
    6,600 years people cut channels, weirs and ponds in the lava of the
    volcano Budj Bim to trap and keep kooyang (short-finned eels), and built
    houses of stone beside them. One of the oldest aquaculture systems in the
    world; on UNESCO's World Heritage list since 2019. Then the Eumeralla
    wars (1830s-40s), and the lake drained in the 1950s and filled again in
    2010. Up: New Guinea, the other early farmers of Sahul. Down: the
    Austronesians, a way of the atlas, not of history."""
    rid = "history_budj_bim"
    up, down = LINKS[(2, 2)], LINKS[(2, 2.25)]
    c1, g1 = paddy(rid, 1, 640, 880)
    c2, g2 = paddy(rid, 2, 1180, 1420)
    e = [
        *c1, *c2,
        start(rid, 160, FLOOR),
        npc("history_kooyang_farmer", 420, FLOOR, B_H["history_kooyang_farmer"]),
        prop_at("weir_1", "history_eel_weir", 760, FLOOR, *B_PROP["history_eel_weir"]),
        sign("budj_sign_channels", 760, FLOOR - 260, "6,600 YEARS AGO: channels cut in the lava to farm kooyang, the eel", 640),
        sign("budj_sign_farm", 760, FLOOR - 232, "Among the oldest fish farms in the world", 420),
        enemy(rid, 1, "kooyang", 1300, FLOOR + 30),
        prop_at("weir_2", "history_eel_weir", 1300, FLOOR, *B_PROP["history_eel_weir"]),
        # The stony rises: shelves of old lava up to the house.
        ledge("rise_a", 1500, FLOOR - 72, 160),
        ledge("rise_b", 1620, FLOOR - 144, 160),
        prop_at("house", "history_stone_house", 1760, FLOOR - 144, *B_PROP["history_stone_house"]),
        ledge("rise_c", 1660, FLOOR - 144, 260),
        chest("smoked kooyang", 1880, FLOOR - 144, "currency:120"),
        sign("budj_sign_houses", 1700, FLOOR - 320, "HOUSES OF STONE: rings of basalt walls, once roofed with branches and turf", 720),
        npc("history_basket_weaver", 2150, FLOOR, B_H["history_basket_weaver"]),
        prop_at("smoking_tree", "history_smoking_tree", 2260, FLOOR, *B_PROP["history_smoking_tree"]),
        sign("budj_sign_smoke", 2180, FLOOR - 260, "Eels were smoked in hollow trees and traded far inland", 560),
        enemy(rid, 1, "black_swan", 1000, FLOOR),
        enemy(rid, 1, "emu", 2500, FLOOR),
        sign("budj_sign_wars", 1300, FLOOR - 400, "THE EUMERALLA WARS, 1830s-40s: the Gunditjmara fought for this country", 700),
        sign("budj_sign_heritage", 1300, FLOOR - 372, "2019: World Heritage. The Gunditjmara manage it today.", 560),
        sign("budj_sign_up", up + HOLE // 2, FLOOR - 470 + 64, "UP: New Guinea, the other early farmers of old Sahul", 540),
        sign("budj_sign_down", down + HOLE // 2, FLOOR - 120, "DOWN: the Austronesian islands. This way is the atlas's, not history's.", 640),
        sign("budj_sign", 1400, 140, "BUDJ BIM: eel farms in the lava, 6,600 years old", 520),
    ]
    return grid_room(rid, "BUDJ BIM", e, gaps=[g1, g2])


def sydney_cove():
    """Warrane (Sydney Cove), 1788-1802, sober: the First Fleet lands on
    26 January 1788 on the land of the Eora, and claims it as no one's.
    Smallpox in 1789. Barangaroo, Bennelong and Pemulwuy; the Eora women
    fishing from bark canoes with fires in them. No creatures. Up:
    Waitangi, ruled from Sydney until 1841."""
    rid = "history_sydney_cove"
    up = LINKS[(8, 2)]
    stuff, gap = crossing(rid, "the cove", (600, 1200), "history_nawi", w=132, speed=60.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        sign("cove_sign_nawi", 900, FLOOR - 300, "THE EORA WOMEN fished from bark canoes, a small fire burning in each", 680),
        npc("history_barangaroo", 1350, FLOOR, 62),
        sign("cove_sign_barangaroo", 1300, FLOOR - 200, "BARANGAROO, Cammeraygal fisher: she wanted none of the newcomers' ways", 700),
        npc("history_bennelong", 1640, FLOOR, 67),
        sign("cove_sign_bennelong", 1640, FLOOR - 300, "BENNELONG: seized in 1789 to teach the colony his language; he sailed to England and back", 780),
        # At anchor in the cove, behind the nawi; its own water meets the floor line.
        prop_at("ship", "history_first_fleet_ship", 980, FLOOR + 20, *L1_PROP["history_first_fleet_ship"]),
        sign("cove_sign_landing", 1400, FLOOR - 372, "26 JANUARY 1788: the First Fleet landed at Warrane. Australia Day; to many, Invasion Day.", 800),
        sign("cove_sign_smallpox", 2000, FLOOR - 160, "1789: smallpox killed perhaps half the Eora of the harbour", 560),
        npc("history_pemulwuy", 2280, FLOOR, 69),
        sign("cove_sign_pemulwuy", 2300, FLOOR - 260, "PEMULWUY led the Bidjigal resistance, 1790-1802", 480),
        sign("cove_sign_terra", 1400, FLOOR - 400, "TERRA NULLIUS: Britain called the land no one's. In 1992 Australia's High Court said it never was.", 800),
        sign("cove_sign_frontier", 2330, FLOOR - 340, "THE FRONTIER WARS went on across the continent into the 1920s", 600),
        sign("cove_sign_up", up + HOLE // 2, FLOOR - 120, "UP: Waitangi", 160),
        sign("cove_sign", 1400, 140, "WARRANE (SYDNEY COVE), 1788: the First Fleet and the Eora", 560),
    ]
    return grid_room(rid, "WARRANE, 1788", e, gaps=[gap])



def mammoth_steppe():
    """The mammoth steppe, 40,000 to 20,000 years ago, above a coast passage. On top:
    Denisovans, mammoths and the road north-east, up to Beringia, and east
    to the Yellow River. Down the bluff: the peninsula that joined Hokkaido
    to Siberia when the sea was low, where the mammoths walked, and east of
    it the Jōmon. The way down to Sahul is at its foot."""
    rid = "history_mammoth_steppe"
    up, down = LINKS[(1, 0)], LINKS[(1, 1)]
    g = FLOOR + H
    # The top floor is a shelf with a gap; a one-way bridge over the gap, and
    # a zig-zag of ledges up to it from the foot.
    gap0, gap1 = 1560, 2000
    e = [
        start(rid, 200, FLOOR),
        solid("steppe_shelf_west", 0, FLOOR, gap0, 48),
        solid("steppe_shelf_east", gap1, FLOOR, W - gap1, 48),
        ledge("bluff_bridge", gap0, FLOOR, gap1 - gap0),
        *[ledge(f"bluff_{n}", 1600 if n % 2 else 1780, g - 72 * (n + 1), 176) for n in range(8)],
        sign("mammoth_sign_up", up + HOLE // 2, FLOOR - 260, "UP: Beringia, the land bridge", 340),
        npc("history_denny_denisovan", 1036, FLOOR, 65),
        home_at("hut", "history_mammoth_bone_hut", 1080, FLOOR),
        enemy(rid, 1, "woolly_mammoth", 1400, FLOOR),
        sign("mammoth_sign", 1400, 140, "THE MAMMOTH STEPPE: grass and ice from Spain to Alaska", 540),
        sign("mammoth_sign_bluff", 1780, FLOOR - 200, "DOWN THE BLUFF: Hokkaido, when it was Siberia", 460),
        enemy(rid, 1, "steppe_wolf", 2400, FLOOR),
        # The foot: the peninsula.
        sign("mammoth_sign_peninsula", 700, g - 300, "30,000 YEARS AGO the sea was low: Hokkaido was joined to Siberia.", 640),
        sign("mammoth_sign_walked", 700, g - 272, "The mammoths walked there. So did people.", 420),
        enemy(rid, 2, "woolly_mammoth", 900, g),
        enemy(rid, 1, "cave_bear", 1300, g),
        sign("mammoth_sign_obsidian", 2440, g - 300, "38,000 YEARS AGO: obsidian from Kozushima island is found on Honshu.", 680),
        sign("mammoth_sign_boats", 2440, g - 272, "Someone went to an island by boat, and came back.", 500),
        sign("mammoth_sign_down", down + HOLE // 2, g - 200, "DOWN: Sahul, by the atlas's road", 312),
        enemy(rid, 2, "steppe_wolf", 2500, g),
        ledge("peninsula_hatch", down, g, HOLE),
        *solids_beside("peninsula_floor", [(down, down + HOLE)], g, 64),
        solid("coast_west", 0, 2 * H, 1840, H),
        solid("coast_east", 2464, 2 * H, W - 2464, H),
        *[ledge(f"coast_step_{n}", x, 2 * H + 16 + 64 * n, 208)
          for n, x in enumerate((2080, 1952, 2112, 1952, 2112, 1952, 2112, 1952, 2112))],
    ]
    return grid_room(rid, "THE MAMMOTH STEPPE", e)


def yellow_river():
    """The Yellow River, 6,000 BCE: millet in the north, rice in the south,
    silk from a teacup. A reed boat crosses the river."""
    rid = "history_yellow_river"
    stuff, gap = crossing(rid, "the Yellow River", (1100, 1800), "history_reed_boat")
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("rice_1", "history_rice_sheaf", 340, FLOOR, 48, 64),
        npc("history_leizu", 560, FLOOR, 62),
        enemy(rid, 1, "silk_moth", 800, FLOOR - 145),
        home_at("hut", "history_mud_hut", 940, FLOOR),
        sign("river_sign_river", 1450, FLOOR - 240, "THE YELLOW RIVER: China's sorrow, and its cradle", 480),
        sign("river_sign", 1400, 140, "THE YELLOW RIVER: millet, rice and silk", 420),
        enemy(rid, 1, "coral_crab", 1960, FLOOR),
        enemy(rid, 2, "silk_moth", 2200, FLOOR - 320),
        prop_at("rice_2", "history_rice_sheaf", 2400, FLOOR, 48, 64),
        enemy(rid, 2, "coral_crab", 2560, FLOOR),
    ]
    return grid_room(rid, "THE YELLOW RIVER", e, gaps=[gap],
                     extra='\n    entity_identity_fields: {"EnemySpawn": "name"},')


def shang_court():
    """The Shang court, 1,200 BCE: bronze, and the first Chinese writing on
    oracle bones. Crack a bone over the fire and the bronze gate opens
    (`history_oracle_bone`)."""
    rid = "history_shang_court"
    gate_x = 1500
    e = [
        start(rid, 160, FLOOR),
        prop_at("ding_1", "history_bronze_ding", 380, FLOOR, 96, 96),
        npc("history_fu_hao", 600, FLOOR, 64),
        prop_at("bones", "history_oracle_bones", 760, FLOOR, 64, 48),
        # Keep the first tell in view from the floor at the oracle bench.
        enemy(rid, 1, "taotie_spirit", 1000, FLOOR - 90),
        lever(ORACLE, "the oracle bone", "Crack the oracle bone", 1300, FLOOR),
        sign("shang_sign_oracle", 1300, FLOOR - 200, "ASK THE ANCESTORS: will the gate open? (crack and see)", 520),
        *gate("history_bronze_gate", "the bronze gate", gate_x, f"world.switch_on {ORACLE}", "history_bronze_gate"),
        sign("shang_sign", 1400, 140, "THE SHANG COURT: bronze, bones and the first Chinese writing", 560),
        enemy(rid, 2, "taotie_spirit", 1900, FLOOR - 125),
        ledge("hall_a", 2000, FLOOR - 80, 192),
        ledge("hall_b", 2220, FLOOR - 160, 192),
        enemy(rid, 1, "steppe_wolf", 2300, FLOOR),
        prop_at("ding_2", "history_bronze_ding", 2560, FLOOR, 96, 96),
    ]
    return grid_room(rid, "THE SHANG COURT", e,
                     extra='\n    entity_identity_fields: {"EnemySpawn": "name"},')


def silk():
    rid = "history_silk_road"
    stuff, gap = crossing(rid, "the quicksand", (1100, 1900), "history_camel_caravan", speed=70.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("lantern_1", "history_paper_lantern", 260, FLOOR, 32, 128),
        npc("history_marco_polo_neck", 380, FLOOR, 66),
        prop_at("silk", "history_silk_bolts", 500, FLOOR, 80, 64),
        enemy(rid, 1, "desert_bandit", 640, FLOOR),
        npc("history_confusius", 760, FLOOR, 64),
        prop_at("spice", "history_spice_sacks", 880, FLOOR, 80, 48),
        enemy(rid, 1, "silk_moth", 980, FLOOR - 260),
        sign("silk_sign_sand", 1500, FLOOR - 260, "QUICKSAND: ride the camels (they know the way)", 460),
        sign("silk_sign", 1400, 140, "THE SILK ROAD: 4,000 miles of middlemen", 420),
        sign("silk_sign_guests", 700, FLOOR - 380, "CLIO'S GUESTS: Confucius and Marco Polo lived 1,700 years apart.", 600),
        enemy(rid, 2, "silk_moth", 1500, FLOOR - 380),
        enemy(rid, 1, "terracotta_warrior", 2040, FLOOR),
        prop_at("pagoda", "history_pagoda", 2240, FLOOR, 128, 256),
        ledge("pagoda_eave_a", 2140, FLOOR - 80, 200),
        ledge("pagoda_eave_b", 2180, FLOOR - 160, 120),
        enemy(rid, 2, "desert_bandit", 2400, FLOOR),
        enemy(rid, 2, "terracotta_warrior", 2540, FLOOR),
        prop_at("lantern_2", "history_paper_lantern", 2660, FLOOR, 32, 128),
    ]
    return grid_room(rid, "THE SILK ROAD", e, gaps=[gap])


def steppe():
    """The Great Wall at the west end, and two roads through it: Genghis
    Can's gate (short, through the garrison) and Genghis Can't's scaffold
    (long, over it)."""
    rid = "history_mongol_steppe"
    w0, w1 = WALL_X
    g0, g1 = WALL_GATE
    gate_top = FLOOR - DOOR_H
    e = [
        start(rid, 160, FLOOR),
        prop_at("ger_1", "history_ger", 300, FLOOR, 160, 128),
        npc("history_genghis_can", 440, FLOOR, 67, catalog="npc_genghis_can"),
        npc("history_genghis_cant", 560, FLOOR, 66, catalog="npc_genghis_cant"),
        prop_at("standard", "history_horse_standard", 640, FLOOR, 32, 160),
        # The Great Wall: its top, and the gate in its foot.
        prop_at("great_wall", "history_great_wall", (w0 + w1) // 2, FLOOR, 256, 192),
        solid("wall_top", w0, WALL_TOP, w1 - w0, gate_top - WALL_TOP),
        solid("wall_west", w0, gate_top, g0 - w0, DOOR_H),
        lock_wall("history_wall_gate", "the gate in the Great Wall", g0, gate_top, g1 - g0, DOOR_H,
                  f"world.flag_set {CAN_ROAD}", "history_great_wall_gate"),
        solid("wall_east", g1, gate_top, w1 - g1, DOOR_H),
        # Genghis Can't's scaffold up the west face: it stands while his flag
        # is set.
        *[lock_wall(f"history_wall_scaffold_{n}", "the scaffold", x, y, 160, 24, f"not world.flag_set {CANT_ROAD}",
                    "history_scaffold_plank") for n, (x, y) in enumerate(((744, FLOOR - 80), (568, FLOOR - 160), (744, FLOOR - 240)))],
        sign("steppe_sign_wall", (w0 + w1) // 2, WALL_TOP - 120, "THE GREAT WALL: through it, or over it?", 400),
        # Over it: the rampart walk east, and the steps down.
        ledge("rampart", w1, WALL_TOP, 480),
        ledge("rampart_step_a", 1520, FLOOR - 240, 160),
        ledge("rampart_step_b", 1720, FLOOR - 160, 160),
        ledge("rampart_step_c", 1920, FLOOR - 80, 160),
        # Through it: the garrison waits at the foot.
        enemy(rid, 1, "horse_archer", 1160, FLOOR),
        enemy(rid, 1, "steppe_wolf", 1300, FLOOR),
        enemy(rid, 2, "steppe_wolf", 1380, FLOOR),
        enemy(rid, 2, "horse_archer", 1600, FLOOR),
        enemy(rid, 1, "golden_eagle", 1800, FLOOR - 400),
        sign("steppe_sign", 1560, 140, "THE MONGOL STEPPE: the largest land empire, on horseback", 500),
        prop_at("ovoo", "history_ovoo", 2160, FLOOR, 64, 96),
        enemy(rid, 2, "golden_eagle", 2300, FLOOR - 300),
        prop_at("ger_2", "history_ger", 2420, FLOOR, 160, 128),
        door("steppe_ger_door", "into the great ger", 2620, FLOOR, GER, f"{GER}_door"),
        sign("steppe_sign_ger", 2560, FLOOR - 200, "THE GREAT GER: the capital (it moves)", 380),
    ]
    return grid_room(rid, "THE MONGOL STEPPE", e)


def great_ger():
    g = INSIDE_FLOOR
    extra = [
        prop_at("standard", "history_horse_standard", 360, g, 32, 160),
        npc("history_kublai_khant_wait", 520, g, 66),
        sign("ger_sign_yam", 800, 150, "THE YAM: a fresh horse every 25 miles, a letter across Asia in a month", 600),
        ledge("ger_bench", 900, g - 96, 200),
        prop_at("ovoo", "history_ovoo", 1180, g, 64, 96),
        chest("a paiza (a passport of gold)", 1420, g, "currency:150"),
        sign("ger_sign", 800, 124, "THE GREAT GER: the empire's office, portable", 460),
    ]
    return building(GER, "history_mongol_steppe", "steppe_ger_door", "THE GREAT GER", extra)


# ---- R½: Brazil and Amazonia --------------------------------------------------


def amazonia():
    """Marajó and the Amazon floodplain, about 1000 CE: the forest was a
    garden. The Marajoara raised their houses on earth mounds (tesos) over
    the flood and painted their pottery; across the Amazon, people made terra
    preta, dark earth, that is still fertile; under the forest, lidar finds
    towns and causeways. A Victoria lily leaf over the flooded forest; up a
    samaúma tree."""
    rid = "history_amazonia"
    stuff, gap = crossing(rid, "the flooded forest", (800, 1300), "history_victoria_lily", w=80, speed=55.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("teso_house", "history_teso_house", 380, FLOOR, 96, 80),
        npc("history_marajoara_potter", 560, FLOOR, 60),
        prop_at("pots", "history_marajoara_pots", 660, FLOOR, 64, 48),
        sign("amazonia_sign_pots", 600, FLOOR - 200, "MARAJOARA POTTERY, 400-1400 CE: painted in red, black and white", 620),
        sign("amazonia_sign_flood", 1050, FLOOR - 300, "THE FLOOD comes every year. The houses stand on mounds above it.", 640),
        enemy(rid, 1, "black_caiman", 1420, FLOOR),
        npc("history_dark_earth_gardener", 1640, FLOOR, 64),
        sign("amazonia_sign_dark_earth", 1640, FLOOR - 200, "TERRA PRETA: charcoal, pottery and waste made dark earth. It is still fertile.", 720),
        enemy(rid, 1, "capybara", 1880, FLOOR),
        # The samaúma: up its buttress roots and branches.
        ledge("samauma_a", 2080, FLOOR - 80, 160),
        ledge("samauma_b", 2200, FLOOR - 160, 160),
        ledge("samauma_c", 2100, FLOOR - 240, 180),
        chest("a painted bowl of Marajó", 2190, FLOOR - 240, "currency:120"),
        enemy(rid, 1, "howler_monkey", 2260, FLOOR - 160),
        sign("amazonia_sign_lidar", 2190, FLOOR - 380, "UNDER THE FOREST: towns, causeways and reservoirs, found by lidar", 640),
        enemy(rid, 1, "jaguar", 2580, FLOOR),
        sign("amazonia_sign", 1400, 140, "THE AMAZON: the forest was a garden, 500 BCE-1500 CE", 560),
    ]
    return grid_room(rid, "THE GARDEN CITIES OF THE AMAZON", e, gaps=[gap])


def palmares():
    """Palmares, about 1680: on the Serra da Barriga in Alagoas, a free state
    of people who had escaped slavery, for nearly a century (1605-1694):
    villages (mocambos), fields, forges, and a palisade that beat off
    expedition after expedition. Dandara, the smith, and Zumbi, its last
    leader, who died on 20 November 1695: Brazil's Black Consciousness Day.
    Up the palisade and the tiers of the hill."""
    rid = "history_palmares"
    e = [
        start(rid, 160, FLOOR),
        prop_at("mocambo", "history_mocambo_hut", 340, FLOOR, 80, 64),
        npc("history_dandara", 520, FLOOR, 64),
        sign("palmares_sign_dandara", 520, FLOOR - 200, "DANDARA: farmer and fighter, as Palmares remembers her", 520),
        npc("history_palmares_smith", 760, FLOOR, 67),
        prop_at("forge", "history_village_forge", 880, FLOOR, 64, 48),
        sign("palmares_sign_forge", 820, FLOOR - 300, "THE FORGES: smiths who knew Central Africa's ironwork made Palmares' tools", 720),
        enemy(rid, 1, "capybara", 1060, FLOOR),
        # The palisade: up its posts and along its walk.
        ledge("palisade_post", 1200, FLOOR - 80, 120),
        ledge("palisade_walk", 1280, FLOOR - 160, 320),
        sign("palmares_sign_palisade", 1440, FLOOR - 360, "THE PALISADE: for nearly a century, expedition after expedition was beaten off", 760),
        enemy(rid, 1, "jaguar", 1720, FLOOR),
        npc("history_zumbi", 1920, FLOOR, 69),
        sign("palmares_sign_zumbi", 1920, FLOOR - 200, "ZUMBI died on 20 November 1695: Black Consciousness Day", 560),
        # The serra: its tiers, one over the next.
        ledge("serra_a", 2150, FLOOR - 72, 420),
        ledge("serra_b", 2250, FLOOR - 144, 320),
        ledge("serra_c", 2350, FLOOR - 216, 200),
        chest("a hoe from the forge", 2450, FLOOR - 216, "currency:120"),
        enemy(rid, 1, "howler_monkey", 2300, FLOOR - 144),
        sign("palmares_sign_view", 2450, FLOOR - 360, "FROM THE SERRA: the sugar plantations, far below", 500),
        sign("palmares_sign", 1400, 140, "PALMARES: a free state in the hills, 1605-1694", 480),
    ]
    return grid_room(rid, "PALMARES", e)


def rio_1888():
    """Rio de Janeiro, 1888: on 13 May the Golden Law ended slavery in
    Brazil, the last country in the Americas to do so. The abolitionists:
    Luís Gama, sold into slavery as a boy, who freed hundreds as a lawyer;
    André Rebouças, engineer; the jangadeiros of Ceará, who in 1881 would not
    carry enslaved people, led by the Dragon of the Sea, whose jangada was
    cheered through Rio in 1884. Up: Haiti, which Brazil's slaveholders
    feared."""
    rid = "history_rio_1888"
    up = LINKS[(6, 0)]
    stuff, gap = crossing(rid, "Guanabara Bay", (1560, 2160), "history_jangada", w=170, speed=70.0)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        npc("history_luis_gama", 340, FLOOR, 66),
        sign("rio_sign_gama", 380, FLOOR - 200, "LUÍS GAMA: sold into slavery at ten; as a lawyer he freed hundreds", 640),
        npc("history_andre_reboucas", 640, FLOOR, 70),
        sign("rio_sign_reboucas", 660, FLOOR - 300, "ANDRÉ REBOUÇAS: engineer of docks and railways, and abolitionist", 640),
        prop_at("bonde", "history_bonde", 900, FLOOR, 128, 80),
        # The balconies over the street.
        ledge("balcony_a", 1060, FLOOR - 96, 140),
        ledge("balcony_b", 1200, FLOOR - 176, 140),
        chest("a flower thrown on 13 May", 1270, FLOOR - 176, "currency:120"),
        prop_at("lei_aurea", "history_lei_aurea", 1420, FLOOR, 48, 64),
        sign("rio_sign_law", 1300, FLOOR - 330, "13 MAY 1888: the Golden Law. Brazil was the last in the Americas to end slavery.", 760),
        enemy(rid, 1, "capybara", 1400, FLOOR - 176),
        sign("rio_sign_jangada", 1860, FLOOR - 300, "1884: the Dragon of the Sea's jangada was cheered through Rio", 600),
        npc("history_dragao_do_mar", 2300, FLOOR, 67),
        sign("rio_sign_ceara", 2300, FLOOR - 200, "1881: CEARÁ'S RAFTSMEN would not carry the enslaved. Ceará was free in 1884.", 740),
        enemy(rid, 2, "capybara", 2480, FLOOR),
        sign("rio_sign_up", 2500, FLOOR - 470, "UP: Haiti. Brazil's slaveholders feared another Haiti.", 520),
        sign("rio_sign", 1400, 140, "RIO DE JANEIRO: the last abolition in the Americas, 1888", 560),
    ]
    return grid_room(rid, "RIO, 1888", e, gaps=[gap])


# ---- R0: the Americas ----------------------------------------------------------


def beringia():
    """Beringia, 25,000 to 15,000 years ago, in two floors. The way down at
    the west is the land bridge back to Asia, where people may have lived for
    thousands of years, cut off by the ice. Then two ways south, both real,
    and which came first is still argued: along the floor, the Pacific coast
    under the ice, east to South America (Monte Verde, older than Clovis);
    up the ice, the inland way, east at the top to the first maize."""
    rid = "history_beringia"
    down = LINKS[(1, 0)]
    g = FLOOR + H
    shelf = 2140
    e = [
        start(rid, 200, g),
        sign("beringia_sign_down", down + HOLE // 2, g - 260, "DOWN: Asia, across the land bridge", 360),
        enemy(rid, 1, "woolly_mammoth", 1000, g),
        sign("beringia_sign_standstill_a", 1160, g - 300, "THE BERINGIAN STANDSTILL: their DNA suggests people lived here", 600),
        sign("beringia_sign_standstill_b", 1160, g - 272, "for thousands of years, cut off from Asia and the south by ice.", 600),
        enemy(rid, 1, "smilodon", 1400, g),
        # Up the face of the ice: shelves, back and forth, a jump apart; the
        # top one beside the top of the ice.
        *[ledge(f"ice_{n}", 1960 if n % 2 else 1760, g - 72 * (n + 1), 176) for n in range(8)],
        # The top of the ice: the inland way south. Under it, the coast.
        solid("ice_top", shelf, FLOOR, W - shelf, 48),
        sign("beringia_sign_inland", 2440, FLOOR - 280, "INLAND: south between two sheets of ice, to Mexico", 480),
        npc("history_dr_clovis_first", 2300, FLOOR, 69),
        prop_at("points", "history_clovis_points", 2440, FLOOR, 64, 32),
        sign("beringia_sign_points", 2440, FLOOR - 160, "CLOVIS POINTS: 13,000 years old. Not the first. Sorry.", 520),
        sign("beringia_sign_coast_a", 2440, g - 300, "THE COAST: south along the shore, under the ice, to South America.", 620),
        sign("beringia_sign_coast_b", 2440, g - 272, "At Monte Verde, Chile, people were living 14,500 years ago: before Clovis.", 660),
        enemy(rid, 2, "smilodon", 2500, g),
        sign("beringia_sign", 1000, 300, "BERINGIA: a land bridge where the sea is now, 20,000 years ago", 600),
    ]
    return grid_room(rid, "BERINGIA", e)


def first_maize():
    """The first maize, 7,000 BCE, in the Balsas valley of Mexico: a grass
    called teosinte, bred over thousands of years into corn. The way down
    is maize going south to the Andes."""
    rid = "history_first_maize"
    e = [
        start(rid, 160, FLOOR),
        prop_at("maize_1", "history_maize_plants", 380, FLOOR, 96, 128),
        npc("history_teosinte_breeder", 560, FLOOR, 61),
        sign("maize_sign_cob", 560, FLOOR - 200, "TEOSINTE TO MAIZE: an ear the size of your thumb, then this", 520),
        enemy(rid, 1, "green_iguana", 900, FLOOR),
        enemy(rid, 1, "howler_monkey", 1300, FLOOR),
        enemy(rid, 1, "jaguar", 1700, FLOOR),
        sign("maize_sign", 1400, 140, "THE FIRST MAIZE: farming, invented again, in the Americas", 560),
        prop_at("maize_2", "history_maize_plants", 2000, FLOOR, 96, 128),
        sign("maize_sign_down", 2248, FLOOR - 220, "DOWN: maize goes south, to the Andes", 340),
        enemy(rid, 2, "jaguar", 2500, FLOOR),
    ]
    return grid_room(rid, "THE FIRST MAIZE", e)


# ---- R½: South America -------------------------------------------------------


def andean_highlands():
    """The Andean highlands near Lake Titicaca, 8,000-2,000 BCE: where people
    first farmed the potato and quinoa, and later tamed the llama and the
    alpaca. Up the rock steps to the cold high plain, where potatoes are
    freeze-dried into chuno. The way up is maize, which came south. Antoine
    Parmen-tater is a guest from France, 1785, who takes the credit."""
    rid = "history_andean_highlands"
    e = [
        start(rid, 160, FLOOR),
        npc("history_potato_farmer", 300, FLOOR, 60),
        prop_at("potatoes_1", "history_potatoes", 420, FLOOR, 64, 32),
        sign("andes_sign_kinds", 380, FLOOR - 200, "THE POTATO: first farmed here. Peru grows about 4,000 kinds of it", 600),
        # Up to the high plain.
        solid("slope_1", 560, FLOOR - 80, 1140, 80),
        solid("slope_2", 680, FLOOR - 160, 900, 80),
        solid("slope_3", 800, FLOOR - 240, 660, 80),
        solid("puna", 920, FLOOR - 320, 420, 80),
        prop_at("chuno", "history_chuno", 1080, FLOOR - 320, 96, 32),
        sign("andes_sign_chuno", 1130, FLOOR - 360, "CHUNO: freeze them at night, dry them in the sun, stamp out the water. They keep for years.", 800),
        enemy(rid, 1, "andean_condor", 1500, FLOOR - 400),
        sign("andes_sign", 1400, 140, "THE ANDES: the potato, quinoa and the llama, 8,000-2,000 BCE", 560),
        enemy(rid, 1, "llama", 1800, FLOOR),
        enemy(rid, 2, "llama", 1980, FLOOR),
        sign("andes_sign_up", 2248, FLOOR - 220, "UP: the first maize", 220),
        npc("history_antoine_parmen_tater", 2440, FLOOR, 66),
        prop_at("potatoes_2", "history_potatoes", 2560, FLOOR, 64, 32),
        sign("andes_sign_world", 1860, FLOOR - 160, "THE POTATO went round the world and fed Europe's growing towns.", 580),
        sign("andes_sign_ireland_a", 2470, FLOOR - 440, "1845-1852, IRELAND: blight killed the potato crop.", 480),
        sign("andes_sign_ireland_b", 2470, FLOOR - 412, "About a million people died and a million more left,", 500),
        sign("andes_sign_ireland_c", 2470, FLOOR - 384, "while grain and cattle were still shipped out to Britain.", 540),
    ]
    return grid_room(rid, "THE ANDES", e)


def caral():
    """Caral in the Supe valley of Peru, about 2600 BCE: the oldest city of
    the Americas, as old as the pyramids of Egypt. Cotton from the valley
    went to the coast as fishing nets, and anchovies came back. Up the
    stepped platform pyramid; no enemies, as no signs of war have been found
    here."""
    rid = "history_caral"
    e = [
        start(rid, 160, FLOOR),
        npc("history_net_maker", 320, FLOOR, 60),
        prop_at("nets", "history_cotton_nets", 460, FLOOR, 96, 80),
        sign("caral_sign_nets", 420, FLOOR - 220, "ASPERO, ON THE COAST: cotton nets for anchovies, anchovies for cotton", 640),
        # The pyramid: up its steps to the top.
        solid("pyramid_1", 800, FLOOR - 80, 1040, 80),
        solid("pyramid_2", 900, FLOOR - 160, 840, 80),
        solid("pyramid_3", 1000, FLOOR - 240, 640, 80),
        solid("pyramid_4", 1100, FLOOR - 320, 440, 80),
        solid("pyramid_top", 1200, FLOOR - 400, 240, 80),
        prop_at("quipu", "history_quipu", 1250, FLOOR - 400, 48, 64),
        npc("history_caral_flautist", 1380, FLOOR - 400, 64),
        sign("caral_sign_quipu", 1320, FLOOR - 360, "A KNOTTED CORD found here may be the oldest quipu. Archaeologists are still untying that one.", 820),
        sign("caral_sign", 1400, 140, "CARAL, 2600 BCE: a city of the Americas as old as the pyramids of Egypt", 640),
        prop_at("shicra", "history_shicra_bags", 2000, FLOOR, 64, 48),
        sign("caral_sign_shicra", 2140, FLOOR - 150, "SHICRA: bags of stones in the walls, so the pyramids shake in an earthquake and stand", 760),
        sign("caral_sign_war", 2400, FLOOR - 300, "NO WALLS, NO WEAPONS: no signs of war have been found at Caral.", 580),
    ]
    return grid_room(rid, "CARAL", e)


def olmec_heartland():
    """The Olmec heartland, 1,200 BCE, on the Gulf coast of Mexico: colossal
    basalt heads, the first rubber and the first ballgame balls, and cacao. A
    pad of rubber throws you up to the terrace in the trees."""
    rid = "history_olmec_heartland"
    e = [
        start(rid, 160, FLOOR),
        prop_at("head_1", "history_colossal_head", 520, FLOOR, 128, 160),
        sign("olmec_sign_head", 520, FLOOR - 260, "A COLOSSAL HEAD: tonnes of basalt, moved without wheels or oxen", 580),
        npc("history_head_sculptor", 760, FLOOR, 63),
        prop_at("balls", "history_rubber_balls", 900, FLOOR, 64, 32),
        entity("ReboundPad", 1036, FLOOR - 16, 128, 16, name="the rubber", impulseX=0, impulseY=-900),
        sign("olmec_sign_rubber", 1100, FLOOR - 160, "RUBBER: latex and morning-glory juice, by 1600 BCE. Bounce.", 580),
        ledge("rubber_terrace", 1240, FLOOR - 240, 192),
        chest("a jade earspool", 1336, FLOOR - 240, "currency:100"),
        prop_at("cacao_1", "history_cacao_tree", 1560, FLOOR, 96, 128),
        enemy(rid, 1, "jaguar", 1800, FLOOR),
        enemy(rid, 1, "howler_monkey", 2000, FLOOR),
        sign("olmec_sign", 1400, 140, "THE OLMEC HEARTLAND: rubber, chocolate and heads the size of a car, 1,200 BCE", 700),
        prop_at("head_2", "history_colossal_head", 2240, FLOOR, 128, 160),
        enemy(rid, 2, "jaguar", 2450, FLOOR),
        prop_at("cacao_2", "history_cacao_tree", 2640, FLOOR, 96, 128),
    ]
    return grid_room(rid, "THE OLMEC HEARTLAND", e)


def maya_city():
    """A Maya city, 250-900 CE: temple pyramids over the forest, zero, the
    calendar and the ballcourt. The ballcourt gate opens when the ball goes
    through the stone ring (`history_ballcourt_ring`), up on the court's wall."""
    rid = "history_maya_city"
    gate_x = 1500
    e = [
        start(rid, 160, FLOOR),
        npc("history_zero_hero", 360, FLOOR, 62),
        prop_at("pyramid", "history_maya_pyramid", 620, FLOOR, 192, 192),
        ledge("pyramid_step_a", 524, FLOOR - 64, 192),
        ledge("pyramid_step_b", 556, FLOOR - 128, 128),
        ledge("pyramid_temple", 588, FLOOR - 192, 64),
        npc("history_lady_six_sky_high", 860, FLOOR, 64),
        prop_at("stela", "history_maya_stela", 1000, FLOOR, 48, 144),
        sign("maya_sign_stela", 1000, FLOOR - 220, "BAR AND DOT: a dot is one, a bar is five, a shell is ZERO", 520),
        # The ballcourt: up the court's sloped wall to the ring.
        ledge("court_a", 1080, FLOOR - 80, 160),
        ledge("court_b", 1180, FLOOR - 160, 160),
        ledge("court_ring", 1280, FLOOR - 240, 128),
        prop_at("ring", "history_ballcourt_ring", 1380, FLOOR - 240, 64, 96),
        lever(BALLCOURT_RING, "the stone ring", "Put the ball through the ring", 1310, FLOOR - 240),
        sign("maya_sign_ring", 1300, FLOOR - 360, "THE BALLCOURT: through the ring, hips only", 400),
        *gate("history_ballcourt_gate", "the ballcourt gate", gate_x, f"world.switch_on {BALLCOURT_RING}",
              "history_ballcourt_gate"),
        sign("maya_sign", 1400, 140, "THE MAYA CITY: zero, the calendar and the tallest buildings in the Americas, 250-900 CE", 760),
        enemy(rid, 1, "howler_monkey", 1800, FLOOR),
        enemy(rid, 1, "jaguar", 2050, FLOOR),
        prop_at("cacao", "history_cacao_tree", 2300, FLOOR, 96, 128),
        # Green iguanas live in the Maya lowlands; on Boriken they came only
        # in the 20th century, so the Taino islands have none.
        enemy(rid, 1, "green_iguana", 2500, FLOOR),
        prop_at("stela_2", "history_maya_stela", 2660, FLOOR, 48, 144),
    ]
    return grid_room(rid, "THE MAYA CITY", e)


def taino_islands():
    """The Taino islands, 1000-1492 CE: Boriken, Ayiti and Cuba. A hammock
    throws you up into the ceiba; a dugout canoe carries you over the sea
    between the islands. At the east end, a plain sign says what came in
    1492, and that the Taino are still here."""
    rid = "history_taino_islands"
    stuff, gap = crossing(rid, "the sea between the islands", (1500, 2200), "history_dugout_canoe", w=176)
    e = [
        *stuff,
        start(rid, 160, FLOOR),
        prop_at("bohio_1", "history_bohio", 360, FLOOR, 128, 128),
        npc("history_cacica_of_boriken", 560, FLOOR, 62),
        prop_at("buren", "history_buren", 700, FLOOR, 64, 32),
        prop_at("barbacoa", "history_barbacoa", 820, FLOOR, 80, 64),
        sign("taino_sign_food", 760, FLOOR - 160, "CASABE: cassava bread, baked on the buren. It keeps for months.", 580),
        prop_at("hammock", "history_hammock", 1000, FLOOR, 96, 64),
        entity("ReboundPad", 956, FLOOR - 28, 88, 16, name="the hammock", impulseX=0, impulseY=-900),
        sign("taino_sign_words", 1000, FLOOR - 300, "WORDS FROM TAINO: canoe, hammock, hurricane, barbecue, savanna, maize, tobacco", 700),
        prop_at("ceiba", "history_ceiba_tree", 1180, FLOOR, 160, 192),
        ledge("ceiba_branch", 1100, FLOOR - 220, 192),
        chest("a guanin (gold and copper)", 1196, FLOOR - 220, "currency:100"),
        npc("history_canoe_maker", 1380, FLOOR, 65),
        sign("taino_sign_sea", 1850, FLOOR - 260, "CANOES: one tree each, up to a hundred paddlers", 460),
        sign("taino_sign", 1400, 140, "THE TAINO ISLANDS: Boriken, Ayiti and Cuba, 1000-1492 CE", 580),
        # The Taino names beside the names a player knows, so that the
        # names in the rest of the room (and in Haiti) are easy to place.
        sign("taino_sign_names_a", 420, FLOOR - 260, "BORIKEN is Puerto Rico (Puerto Ricans still call themselves boricua).", 660),
        sign("taino_sign_names_b", 420, FLOOR - 232, "AYITI is the island of Haiti and the Dominican Republic. CUBA kept its name.", 700),
        enemy(rid, 1, "coral_crab", 2320, FLOOR),
        enemy(rid, 2, "coral_crab", 2450, FLOOR),
        prop_at("bohio_2", "history_bohio", 2560, FLOOR, 128, 128),
        enemy(rid, 3, "coral_crab", 2680, FLOOR),
        sign("taino_sign_1492_a", 2340, FLOOR - 340, "1492: strangers landed here. Within a generation most Taino had died", 640),
        sign("taino_sign_1492_b", 2340, FLOOR - 312,
             "of disease, war and forced labour. Not all: their descendants and words are still here.", 800),
    ]
    return grid_room(rid, "THE TAINO ISLANDS", e, gaps=[gap])


def haitian_revolution():
    """Saint-Domingue becomes Haiti, 1791-1804, on Ayiti, the island of the
    Taino room to the west. The plain of the north, its cane and its sugar
    works, where the enslaved rose in 1791; the mornes, where Leclerc's army
    was beaten in 1802-1803 (up and over them); the first flag (1803) and
    independence (1 January 1804). Toussaint Louverture and Catherine Flon
    are real people; the cook is original. The Door of No Return, in the
    fort on the Gold Coast, comes out on the plain (`haiti_landing`) and
    does not go back; the ring at the east end (ANTILLES) does."""
    rid = "history_haitian_revolution"
    e = [
        start(rid, 160, FLOOR),
        # A one-way arrival from the fort: it draws as scene art, not as a door (681b0ef, made in LDtk first).
        entity("LoadingZone", 420, FLOOR - 96, 48, 96, id="haiti_landing", name="off the ship", activation="Door",
               target_room="", target_zone="", bidirectional=False, presentation="SceneArt"),
        prop_at("cane_1", "history_sugarcane", 340, FLOOR, 96, 128),
        prop_at("sugar_works", "history_sugar_works", 620, FLOOR, 256, 192),
        prop_at("cane_2", "history_sugarcane", 860, FLOOR, 96, 128),
        sign("haiti_sign_1789_a", 560, FLOOR - 340, "SAINT-DOMINGUE, 1789: France's richest colony. Its sugar and coffee", 620),
        sign("haiti_sign_1789_b", 560, FLOOR - 312, "were grown by about half a million enslaved people.", 480),
        sign("haiti_sign_1791", 620, FLOOR - 240, "AUGUST 1791: the enslaved of the northern plain rose up", 500),
        npc("history_toussaint_louverture", 980, FLOOR, 64),
        sign("haiti_sign_1794", 940, FLOOR - 160, "1793-1794: slavery ended here, then in every French colony", 540),
        # The mornes: up and over.
        solid("morne_1", 1100, FLOOR - 80, 800, 80),
        solid("morne_2", 1240, FLOOR - 160, 520, 80),
        solid("morne_3", 1380, FLOOR - 240, 240, 80),
        enemy(rid, 1, "napoleonic_grenadier", 1160, FLOOR - 80),
        enemy(rid, 2, "napoleonic_grenadier", 1500, FLOOR - 240),
        sign("haiti_sign_mornes", 1500, FLOOR - 340, "DEYE MON, GEN MON: beyond the mountains, more mountains", 520),
        sign("haiti_sign_1802_a", 1500, FLOOR - 400, "1802: Napoleon sent an army to take the colony back. In Guadeloupe, slavery came back.", 780),
        sign("haiti_sign_1802_b", 1500, FLOOR - 372, "Here the army lost, to the war in the mountains and to yellow fever.", 620),
        sign("haiti_sign", 1400, 140, "HAITI: the revolution of the enslaved, 1791-1804 CE", 460),
        enemy(rid, 3, "napoleonic_grenadier", 1940, FLOOR),
        npc("history_catherine_flon", 2030, FLOOR, 62),
        prop_at("flag", "history_first_flag", 2120, FLOOR, 64, 160),
        sign("haiti_sign_flag", 2080, FLOOR - 250, "18 MAY 1803: the white torn out of the French flag, the blue and the red sewn together", 780),
        npc("history_soup_joumou_cook", 2230, FLOOR, 68),
        prop_at("soup_pot", "history_soup_pot", 2330, FLOOR, 80, 64),
        sign("haiti_sign_1804_a", 2400, FLOOR - 460, "1 JANUARY 1804: HAITI. The first nation founded by people who freed themselves,", 720),
        sign("haiti_sign_1804_b", 2400, FLOOR - 432, "named with the Taino name of its island, Ayiti.", 440),
        sign("haiti_sign_1825_a", 2240, FLOOR - 370, "1825: France made Haiti pay 150 million francs for its lost 'property':", 640),
        sign("haiti_sign_1825_b", 2240, FLOOR - 342, "the people who had freed themselves. With the loans, Haiti paid until 1947.", 680),
        # The ring (ANTILLES, `data/gate_network.ron`): the way back from the
        # far side of the Atlantic.
        *gates.as_ron(gates.terminal("Ayiti Gate", "history_ayiti_terminal", 2396, FLOOR)),
        *gates.as_ron(gates.ring("Ayiti Gate", "history_ayiti_gate", 2470, FLOOR, "the gate")),
        sign("haiti_sign_down", 2560, FLOOR - 300, "DOWN: Brazil, where slaveholders feared another Haiti", 400),
    ]
    return grid_room(rid, "HAITI", e)


def door_of_no_return():
    """A castle of the European trading companies on the Gold Coast, 1700s
    (a composite, not one real fort). The beach and the fishing town; the
    courtyard, its cannon facing the sea; the low dungeon; and the narrow
    door to the sea, which goes one way, to Saint-Domingue. A sober room:
    no enemies and no joke. Ottobah Cugoano, who was taken from this coast,
    is real; the guide is original."""
    rid = "history_door_of_no_return"
    dungeon = (1500, 2300)
    e = [
        start(rid, 160, FLOOR),
        prop_at("canoe_1", "history_fante_canoe", 320, FLOOR, 192, 64),
        prop_at("canoe_2", "history_fante_canoe", 560, FLOOR, 192, 64),
        sign("fort_sign_coast", 400, FLOOR - 200, "THE GOLD COAST: forts built to trade for gold. Then for people.", 580),
        # The castle gate: under its wall into the courtyard.
        solid("castle_gate", 760, CEILING, 80, FLOOR - 160 - CEILING),
        ledge("battlement_stair", 900, FLOOR - 100, 120),
        ledge("battlement", 1000, FLOOR - 200, 400),
        prop_at("cannon_1", "history_fort_cannon", 1120, FLOOR - 200, 80, 48),
        prop_at("cannon_2", "history_fort_cannon", 1300, FLOOR - 200, 80, 48),
        npc("history_ottobah_cugoano", 1360, FLOOR, 66),
        sign("fort_sign", 1400, 140, "A FORT ON THE GOLD COAST: the Atlantic slave trade, 1501-1866 CE", 580),
        # The dungeon: a low, dark passage.
        solid("dungeon_roof", dungeon[0], CEILING, dungeon[1] - dungeon[0], FLOOR - 120 - CEILING),
        sign("fort_sign_dungeon_a", 1700, FLOOR - 104, "THE DUNGEON: hundreds of people at a time,", 380),
        sign("fort_sign_dungeon_b", 2100, FLOOR - 104, "for weeks or months, waiting for a ship.", 360),
        npc("history_castle_guide", 2400, FLOOR, 64),
        sign("fort_sign_numbers_a", 2440, FLOOR - 360, "1501-1866: about 12.5 million people were forced onto ships to the Americas.", 680),
        sign("fort_sign_numbers_b", 2440, FLOOR - 332, "About 10.7 million lived to land. About one voyage in ten saw a revolt.", 640),
        # The door: one way only. Nothing brings you back through it; the
        # ring in Haiti (ANTILLES) dials home.
        door("fort_door_of_no_return", "the Door of No Return", 2650, FLOOR, "history_haitian_revolution", "haiti_landing",
             bidirectional=False),
        sign("fort_sign_door", 2674, FLOOR - 150, "THE DOOR OF NO RETURN", 220),
    ]
    return grid_room(rid, "THE DOOR OF NO RETURN", e)


#: The rooms, by floor from the bottom (Africa) to the top.
ROOMS = (jomon, taiwan, silla, song, joseon, heian, kamakura, edo, meiji, ishango, kongo, ndongo, congo_free_state, dhaka_muslin, company_raj, ekushey, amazonia, palmares, rio_1888, sulawesi, austronesian_islands, dong_son, srivijaya, borobudur, angkor, cradle, southern_coast, green_sahara, nile, tomb, aksum, timbuktu, library, benin_city, door_of_no_return,
         levant, crescent, granary, uruk, classical, colosseum,
         ice_age_europe, painted_cave, first_farmers_of_europe, megalith_builders, celtic_frontier, viking_north, sail,
         industrial, mill,
         southern_route, mehrgarh, indus_cities,
         sahul, new_guinea_highlands, lapita_voyagers, wayfinders, rapa_nui, tonga_samoa, aotearoa, waitangi, lake_mungo,
         budj_bim, sydney_cove, marianas, nan_madol, marshalls, yap, nauru, bikini,
         mammoth_steppe, yellow_river, shang_court, silk, steppe, great_ger,
         beringia, first_maize, olmec_heartland, maya_city, taino_islands, haitian_revolution,
         andean_highlands, caral)


def main(argv):
    made = [make() for make in ROOMS]
    assert sorted(rid for rid, _ in made) == sorted(list(CELLS) + list(BUILDINGS)), "every room is made once"
    paths = []
    for rid, text in made:
        SPEC_OUT.mkdir(exist_ok=True)
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        print(path)
        paths.append(path)
    if "--apply" not in argv:
        return 0
    if code := ensure_world(WORLD, UID_OFFSET):
        return code
    # A world made from the sandbox's defs has no `dangerous` level field.
    code, _ = run("level", "add-field-def", "dangerous", "--type", "Bool", "--default", "false", "--doc",
                  "Out of town: an NPC on the player's side joins the player's fights here (RoomMetadata::dangerous).",
                  str(WORLD), "--in-place")
    if code:
        return code
    if "--relayout" in argv:
        # A room may not land on one that has not moved yet. The rooms that
        # go up move first, the top one first; then the rooms that go down,
        # the bottom one first; then the new rooms, into the space the others
        # left.
        was = {level["identifier"]: level["worldY"] for level in json.loads(WORLD.read_text())["levels"]}

        def order(path):
            y = ROOMS_AT[path.stem][0][1]
            if path.stem not in was:
                return (2, y)
            return (0, y) if y <= was[path.stem] else (1, -y)
        paths.sort(key=order)
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv,
                           overwrite_hand_edits="--overwrite-hand-edits" in argv):
        return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
