#!/usr/bin/env python3
"""Write the Searchlight Moor, out of town in the Evil dimension, west of the
gate forest.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/evil_moor/make_specs.py          # writes the spec
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/evil_moor/make_specs.py --apply  # and makes the room

Run it from the repository root.

Jon (2026-10-30): "out of town zones with enemies", joined by side exits on a
flat map. The moor touches the gate forest's west edge with the same floor
(y 656). The forest is Castle Godwin's generator's room, edited in place
since: its west exit is ADDED to it (and its wall opened), not regenerated.

- A murky bog (x 600..1100) to wade, a drowned cart in it.
- Castle Godwin's watchtower, ruined, its landings to climb (y 560..272), a
  searchlight on top.
- The founder's statue, toppled on its face: its back is walked on (y 600).
- Barbed wire. Attack hounds, failed prototypes and zombies.
- At its far west end, the Crooked Lantern: an inn (a door), Gudrun and
  Tobias inside.
- Beside the founder's plinth, a gate down to his crypt: a stair down a
  hole under the gate's porch (no door: the crypt is right under the moor).
- Up the moor's watchtower and out of the top of the room, the Searchlight
  Ridge over the moor and the allotments: its searchlights, a sentry hut,
  and a gap at its west end to drop onto the allotments' greenhouse roof.
  The allotments, the moor, the tower and the ridge are a loop.
- Under the moor and the allotments, the catacombs: from the crypt's west
  end to a shaft up under Crabbe's plot (13) in the allotments. The moor,
  the crypt, the catacombs and the allotments are a loop (Jon, 2026-10-30:
  "large interconnected regions ... not a series of disconnected doors").
- West of the moor by a side exit (floor y 656), the Castle Allotments:
  where the castle grows its vegetables (pumpkins that scowl, cabbages that
  bite, mandrakes not to be pulled), the greenhouse's roof to climb to a
  chest, Hester Crabbe the head gardener behind her fence, and what has got
  into the beds.
- West of the allotments by a side exit, Lower Godwin: the hamlet under the
  castle, its cottages, bakery, well, stocks and decree board; Barnaby
  Bellows the town crier on his platform, Prudence Crumb the baker; her
  bakery inside (a door), and behind its flour, the Gazette's press.

The art is the sprite tools' `targets/props/evil_moor_props.py`, drawn on
these numbers.

Where a room is in the world is its LDtk editor's once it exists: `--apply`
keeps each room where it stands; `--apply --relayout` puts each back where
this script says (`specs/check_flat_map.py evil.ldtk` checks the joins).
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
#: The shared generator code and the authoring tool stay in the main repo.
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
TOOL_SPECS = TOOL_ROOT / "specs"
#: The area specs are made again on each run and not kept: the rooms are the truth.
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_evil_moor_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))

from district_kit import WALL, WORLDS, add_entities, breakable_wall, door, edge, entity, ledge, make_rooms, paint, prop, resident, room, run, sign, solid, start  # noqa: E402
from district_scenery import HEIGHT_CM, body_box, furniture_size, piece  # noqa: E402

WORLD = WORLDS / "evil.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/evil_moor/make_specs.py"
MOOR = "evil_searchlight_moor"
#: The inn at the moor's far west end, and where its room is in the world.
INN = "evil_crooked_lantern"
#: A building: anywhere in the world, out of the way of the catacombs.
INN_AT, INN_W, INN_H, INN_FLOOR = (-2400, 2304), 1024, 512, 448
#: The founder's crypt, down a gate beside his plinth, and where it is.
CRYPT = "evil_founders_crypt"
#: Right under the moor's east half: its shaft under the gate's porch.
CRYPT_AT, CRYPT_W, CRYPT_H, CRYPT_FLOOR = (-1600, 784), 1600, 576, 512
#: The stair down at the crypt gate, in the moor (x0, x1), and its shaft in
#: the crypt.
CRYPT_STAIR = (2282, 2346)
CRYPT_SHAFT = (CRYPT_STAIR[0] - 800, CRYPT_STAIR[1] - 800)
#: Under the allotments and the moor's west half, from the crypt west to the
#: shaft up under Crabbe's plot (13): the allotments' x 280..344.
CATACOMBS = "evil_catacombs"
#: Under the moor no daylight reaches: the catacombs and the ossuary behind
#: them are dark (level fields `darkness`, percent, and `ambient`; DR1 in
#: `docs/planning/engine/dark-rooms-and-tunnels.md`).
UNDERGROUND_DARK = '\n    darkness: 70,\n    ambient: "#0c0a10",'
CATACOMBS_AT, CATACOMBS_W = (-4160, 784), 2560
PLOT_13 = (280, 344)
#: West of the catacombs, behind the cracked wall the castle bricked over
#: their way west (a breakable wall: hit it; broken for good in the save):
#: the ossuary of the founders before the founder.
OSSUARY = "evil_other_founders"
OSSUARY_AT, OSSUARY_W = (CATACOMBS_AT[0] - 640, 784), 640
#: Over the moor and the allotments, up the watchtower: the Searchlight
#: Ridge. Its ground (G 480 to its foot, 560); the hole the watchtower comes
#: up through (over the moor's x 1500..1620); the gap at its west end over
#: the allotments' greenhouse (their x 470..850), a drop down onto its roof.
RIDGE = "evil_searchlight_ridge"
#: 64 of ground under its walk: a body that comes up from the moor arrives
#: (92 over the room's foot) standing over the floor, on the hatch.
RIDGE_AT, RIDGE_W, RIDGE_H, RIDGE_G = (-4000, -544), 3600, 544, 480
RIDGE_TOWER = (3100, 3220)
RIDGE_GAP = (70, 450)
MOOR_TOWER_TOP = (1500, 1620)
#: Over Lower Godwin, up its bell tower, west of the ridge and joined to it
#: across the plank bridge over the gap: Gallows Hill. Its ground (G 480 to
#: its foot, 544) is the ridge's; the bell tower comes up through it at the
#: hamlet's x 1040..1160 (the rooms share x: the hill is right over it).
HILL = "evil_gallows_hill"
HILL_AT, HILL_W = (-6800, -544), 2800
BELL_TOWER = (1040, 1160)
HILL_TERRACE = ((1328, RIDGE_G), (1584, 384), (1856, 384), (2112, 352), (2368, 352), (2688, RIDGE_G))
#: The sarcophagus (x0, x1, its lid, walked on).
SARCOPHAGUS = (1088, 1312, 432)
FOREST = "evil_gate_forest"
#: The allotments, west of the moor: the same floor, the rooms touching.
ALLOT = "evil_castle_allotments"
ALLOT_W = 2000
#: The raised beds (x0, x1, top), the water butt and the greenhouse's roof,
#: all walked on (`evil_allotment_props.py` draws on these).
ALLOT_BEDS = ((960, 1160, 624), (1240, 1440, 624), (1520, 1720, 624))
ALLOT_BUTT = (860, 900, 592)
ALLOT_ROOF = (470, 850, 512)
#: The hamlet, west of the allotments: the same floor, the rooms touching.
HAMLET = "evil_lower_godwin"
HAMLET_W = 2400
#: The crier's platform (x0, x1, y), walked on (`evil_hamlet_props.py`).
HAMLET_PLATFORM = (1264, 1424, 592)
W, H, FLOOR = 2400, 784, 656
BOG = (600, 1100, 640)
BOG_WALKS = ((496, 592, 608), (592, 720, 560), (752, 896, 560),
             (928, 1088, 560), (1104, 1264, 608))
TOWER_LANDINGS = ((1488, 1632, 560), (1536, 1664, 464), (1488, 1632, 368),
                  (1520, 1680, 272))
TOWER_STEPS = ((1248, 1408, 544), (1408, 1504, 512), (1456, 1552, 416),
               (1600, 1728, 320), (1600, 1712, 416), (1648, 1760, 464),
               (1728, 1824, 512), (1776, 1872, 560))


def enemy(n, character, x, feet, w, h):
    return entity("EnemySpawn", x, feet - h, w, h, name=f"{MOOR}_{character}_{n}", brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def moor():
    bx0, bx1, water = BOG
    e = [
        piece("moor_inn_front", 0, 400, name="moor_inn_front"),
        piece("moor_wire", 200, 460, name="moor_wire"),
        door("moor_inn_door", "into the Crooked Lantern", 120, FLOOR, INN, "inn_door"),
        sign("inn_sign", 391, 481, "THE CROOKED LANTERN", 230),
        sign("inn_sign_curfew", 391, 505, "Open after curfew, which is always.", 230),
        piece("moor_bog", 480, 460, name="moor_bog"),
        piece("moor_watchtower", 1180, 0, name="moor_watchtower"),
        piece("moor_statue", 1740, 390, name="moor_statue"),
        piece("moor_crypt_gate", 2250, 500, name="moor_crypt_gate"),
        # The stair down under the gate's porch to the crypt: a hole in the
        # ground, a ladder down it (`main`), the way down at its bottom.
        entity("LoadingZone", CRYPT_STAIR[0], H - 16, CRYPT_STAIR[1] - CRYPT_STAIR[0], 16, id="moor_crypt_stair",
               name="down the steps to the founder's crypt", activation="EdgeExit", target_room=CRYPT,
               target_zone="crypt_up", bidirectional=True),
        solid("ground_west", 0, FLOOR, bx0, H - FLOOR),
        solid("bog_bed", bx0, 720, bx1 - bx0, H - 720),
        solid("ground_east", bx1, FLOOR, CRYPT_STAIR[0] - bx1, H - FLOOR),
        solid("ground_gate", CRYPT_STAIR[1], FLOOR, W - CRYPT_STAIR[1], H - FLOOR),
        solid("west_wall", 0, 0, WALL, FLOOR - 112),
        edge("moor_west", "to the allotments", 0, FLOOR, ALLOT, "allot_east"),
        solid("east_wall", W - WALL, 0, WALL, FLOOR - 112),
        edge("moor_east", "back to the forest", W - WALL, FLOOR, FOREST, "forest_west"),
        start(MOOR, W - 200, FLOOR),
        *[ledge(f"bog_walk_{i}", x0, y, x1 - x0) for i, (x0, x1, y) in enumerate(BOG_WALKS)],
        *[ledge(f"tower_step_{i}", x0, y, x1 - x0) for i, (x0, x1, y) in enumerate(TOWER_STEPS)],
        *[ledge(f"tower_{i}", x0, y, x1 - x0) for i, (x0, x1, y) in enumerate(TOWER_LANDINGS)],
        # Over the top of the watchtower, out of the room: the ridge.
        entity("LoadingZone", MOOR_TOWER_TOP[0], 0, MOOR_TOWER_TOP[1] - MOOR_TOWER_TOP[0], 16, id="moor_ridge",
               name="up onto the Searchlight Ridge", activation="EdgeExit", target_room=RIDGE, target_zone="ridge_tower",
               bidirectional=True),
        # His back, walked on: a still one-way platform with no picture (the
        # statue's art draws it), as the math town's cradle plinth.
        entity("MovingPlatform", 1890, 600, 300, 16, id="statue_back", name="statue_back", speed=0.0, visual="none", one_way=True),
        ledge("statue_plinth", 2208, 560, 64),
        # A chest for whoever climbs to the top (Jon, 2026-10-30: "interactive elements").
        entity("ChestSpawn", 1600, 272 - 58, 76, 58, name="the watchman's strongbox", reward="currency:50"),
        sign("moor_sign", 2248, 403, "THE MOOR: curfew is always", 214),
        sign("tower_sign", 1350, 467, "WATCHTOWER 7", 196),
        sign("tower_sign_note", 1350, 491, "The other six are worse.", 196),
        sign("bog_sign", 824, 481, "THE BOG", 204),
        sign("bog_sign_warning", 824, 505, "Do not drink, swim or look.", 204),
        sign("statue_sign", 2048, 491, "OUR FOUNDER", 204),
        sign("statue_sign_note", 2048, 515, "Temporarily horizontal.", 204),
        enemy(1, "npc_evil_attack_hound", 420, FLOOR, 52, 50),
        enemy(2, "npc_evil_attack_hound", 1760, FLOOR, 52, 50),
        enemy(3, "npc_searchlight_crawler", 980, 560, 48, 34),
        enemy(4, "npc_evil_failed_prototype", 1420, FLOOR, 32, 40),
        enemy(5, "npc_evil_zombie", 520, FLOOR, 30, 67),
        enemy(6, "npc_evil_zombie", 1960, 580, 30, 67),
    ]
    return MOOR, room(MOOR, e, at=(-W, 0), size=(W, H), biome="evil_forest", music="oppressive_crush",
                      bg="#3A0E0E", title="THE SEARCHLIGHT MOOR", generator=GENERATOR, dangerous=True)


def allotments():
    w = ALLOT_W
    e = [
        piece("allotment_west", 40, 400, name="allotment_west"),
        piece("allotment_beds", 940, 420, name="allotment_beds"),
        # Plot 13's hole down to the catacombs: a ladder (`main`), the way
        # down at its bottom.
        solid("ground_west", 0, FLOOR, PLOT_13[0], H - FLOOR),
        solid("ground_east", PLOT_13[1], FLOOR, w - PLOT_13[1], H - FLOOR),
        # Over the greenhouse, the gap in the ridge: a drop down from it.
        entity("LoadingZone", ALLOT_ROOF[0], 0, ALLOT_ROOF[1] - ALLOT_ROOF[0], 16, id="allot_ridge_drop",
               name="under the ridge's gap", activation="EdgeExit", target_room=RIDGE, target_zone="ridge_gap",
               bidirectional=True),
        entity("LoadingZone", PLOT_13[0], H - 16, PLOT_13[1] - PLOT_13[0], 16, id="allot_plot_13",
               name="down the hole in plot 13", activation="EdgeExit", target_room=CATACOMBS, target_zone="catacombs_up",
               bidirectional=True),
        solid("west_wall", 0, 0, WALL, FLOOR - 112),
        edge("allot_west", "to Lower Godwin", 0, FLOOR, HAMLET, "hamlet_east"),
        solid("east_wall", w - WALL, 0, WALL, FLOOR - 112),
        edge("allot_east", "back to the moor", w - WALL, FLOOR, MOOR, "moor_west"),
        start(ALLOT, w - 200, FLOOR),
        *[ledge(f"bed_{i}", x0, top, x1 - x0) for i, (x0, x1, top) in enumerate(ALLOT_BEDS)],
        ledge("allot_seed_chest", 144, 608, 80),
        ledge("allot_shed_walk", 192, 544, 80),
        ledge("allot_gate_landing", 352, 544, 96),
        ledge("allot_watering_shelf", 912, 560, 80),
        ledge("allot_trellis_walk", 1008, 560, 736),
        ledge("allot_east_step", 1760, 608, 96),
        ledge("water_butt", ALLOT_BUTT[0], ALLOT_BUTT[2], ALLOT_BUTT[1] - ALLOT_BUTT[0]),
        ledge("greenhouse_roof", ALLOT_ROOF[0], ALLOT_ROOF[2], ALLOT_ROOF[1] - ALLOT_ROOF[0]),
        entity("ChestSpawn", 620, ALLOT_ROOF[2] - 58, 76, 58, name="the prize-money tin", reward="currency:60"),
        resident("npc_evil_crabbe", "evil_crabbe", 230, FLOOR),
        sign("allot_sign_plot", 338, 416, "PLOT 13: H. CRABBE", 242),
        sign("allot_sign_plot_warning", 338, 442, "KEEP OUT. YES, YOU.", 242),
        sign("allot_sign_mandrake", 1672, 456, "DO NOT PULL THE MANDRAKES", 216),
        sign("allot_sign_show", 1464, 430, "BEST IN SHOW", 156),
        sign("allot_sign_marrow", 1464, 454, "The Malevolent Marrow", 156),
        sign("allot_sign_cabbage", 1268, 472, "CABBAGES: feed from the side", 200),
        enemy(20, "npc_evil_zombie_crawler", 1200, FLOOR, 52, 28),
        enemy(21, "npc_evil_attack_hound", 1880, FLOOR, 52, 50),
        enemy(22, "npc_evil_failed_prototype", 1340, 560, 32, 40),
        enemy(23, "npc_evil_zombie", 1060, ALLOT_BEDS[0][2], 30, 67),
    ]
    return ALLOT, room(ALLOT, e, at=(-W - w, 0), size=(w, H), biome="evil_forest", music="oppressive_crush",
                       bg="#3A0E0E", title="THE CASTLE ALLOTMENTS", generator=GENERATOR)


# Default arrangement only: each named scenery object is a separate LDtk Prop.
# The room's one-way platforms, door zones and text remain independent entities.
HAMLET_PIECES = (
    ("hamlet_cottage_a", 100, 482),
    ("hamlet_cottage_b", 352, 496),
    ("hamlet_bakery", 678, 450),
    ("hamlet_bakery_door", 829, 594),
    ("hamlet_bakery_hanging_sign", 911, 520),
    ("hamlet_washing_line", 297, 549),
    ("hamlet_town_notice", 238, 389),
    ("hamlet_flour_bin", 543, 608),
    ("hamlet_flour_rack", 606, 544),
    ("hamlet_bakery_loft", 686, 496),
    ("hamlet_west_landing", 926, 496),
    ("hamlet_bakery_notice", 655, 368),
    ("hamlet_well", 1456, 541),
    ("hamlet_well_bucket", 1488, 580),
    ("hamlet_stocks", 1592, 604),
    ("hamlet_stocks_notice", 1542, 546),
    ("hamlet_crier_platform", 1262, 592),
    ("hamlet_east_landing", 1150, 528),
    ("hamlet_curfew_notice", 1122, 403),
    ("hamlet_bell_support", 1385, 519),
    ("hamlet_curfew_bell", 1386, 523),
    ("hamlet_decree_board", 1732, 514),
    ("hamlet_decree_notice", 1658, 464),
    ("hamlet_closed_cottage", 1938, 484),
    ("hamlet_closed_door", 2063, 594),
    ("hamlet_turnip_cart", 2227, 588),
)


# The doors line up with the two lit cottage doors west of the bakery.
BELLOWS = "evil_bellows_cottage"
CRUMB = "evil_crumb_cottage"


def cottage(rid):
    w, h, g = 960, 416, 352
    crier = rid == BELLOWS
    paper = "claret" if crier else "green"
    dogs = ("ink", "frank") if crier else ("biscuit", "pepper")
    e = [
        entity("SceneryCard", 0, 0, w, g, id="wallpaper", kind=f"math_hotel_wall_{paper}",
               depth=-64.0, repeat_x=3, foot=0.99),
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("front_door", "out to Lower Godwin", 48, g, HAMLET, f"hamlet_{rid}"),
        start(rid, 144, g),
    ]

    def furnish(item, x, bottom=g):
        kind = "math_hotel_" + item
        if kind in HEIGHT_CM:
            width, height = furniture_size(kind)
        else:
            # The hotel's pieces are published at four pixels to the unit.
            width, height = (round(side / 4) for side in body_box(kind)[2:])
        e.append(prop(item, kind, x, bottom - height, width, height))

    # Curtains on an arch of the wall (one each 320, its middle at 160).
    furnish("window", 92 if crier else 412, 190)
    furnish("floor_lamp", 704)
    furnish("bed_single_blue" if crier else "bed_single_cream", 758)
    if crier:
        furnish("writing_desk", 146)
        furnish("chair", 250)
        furnish("trunk", 550)
        furnish("painting_harbour", 604, g - 120)
    else:
        furnish("stove", 145)
        furnish("kitchen_table", 394)
        furnish("armchair", 616)
    for dog, x in zip(dogs, (350, 628) if crier else (286, 556)):
        e.append(entity("NpcSpawn", x - 32, g - 64, 64, 64, character_id=f"npc_dog_{dog}_booties",
                        dialogue_id=f"godwin_{dog}", prompt=f"Greet {dog.title()}", patrol_radius=108.0))
    return rid, room(rid, e, at=(-6800 if crier else -5760, 1600), size=(w, h), biome="castle_godwin",
                     music="crooked_lantern", bg="#382325", generator=GENERATOR,
                     title="BARNABY BELLOWS' COTTAGE" if crier else "PRUDENCE CRUMB'S COTTAGE")


def hamlet():
    w = HAMLET_W
    p0, p1, py = HAMLET_PLATFORM
    e = [
        *[piece(kind, x, y, name=kind) for kind, x, y in HAMLET_PIECES],
        solid("ground", 0, FLOOR, w, H - FLOOR),
        solid("west_wall", 0, 0, WALL, FLOOR - 112),
        # The capital (`springtime/make_specs.py`).
        edge("hamlet_west", "west, to the capital", 0, FLOOR, "evil_springtime_avenue", "avenue_east"),
        sign("hamlet_sign_capital", 104, 470, "SPRINGTIME, 1", 150),
        sign("hamlet_sign_capital_low", 104, 494, "Wipe first.", 150),
        solid("east_wall", w - WALL, 0, WALL, FLOOR - 112),
        edge("hamlet_east", "to the allotments", w - WALL, FLOOR, ALLOT, "allot_west"),
        start(HAMLET, w - 200, FLOOR),
        ledge("hamlet_flour_bin", 544, 608, 80),
        ledge("hamlet_flour_rack", 608, 544, 96),
        ledge("hamlet_bakery_loft", 688, 496, 240),
        ledge("hamlet_tower_west_landing", 928, 496, 128),
        ledge("hamlet_tower_east_landing", 1152, 528, 112),
        ledge("crier_platform", p0, py, p1 - p0),
        # The bell tower: its ladder (`main`) up out of the room's top to the
        # hill.
        prop("hamlet_belltower", "hamlet_belltower", 1024, 4, 152, FLOOR - 4),
        entity("LoadingZone", BELL_TOWER[0], 0, BELL_TOWER[1] - BELL_TOWER[0], 16, id="hamlet_belltower_top",
               name="up the bell tower to Gallows Hill", activation="EdgeExit", target_room=HILL,
               target_zone="hill_belltower", bidirectional=True),
        sign("hamlet_sign_bell", 1262, 415, "THE CURFEW BELL", 256),
        sign("hamlet_sign_bell_hours", 1262, 441, "Rung at dusk, at dawn, and whenever.", 256),
        resident("npc_evil_bellows", "evil_bellows", 1320, py),
        resident("npc_evil_crumb", "evil_crumb", 780, FLOOR),
        door(f"hamlet_{BELLOWS}", "into Barnaby Bellows' cottage", 208, FLOOR, BELLOWS, "front_door"),
        door(f"hamlet_{CRUMB}", "into Prudence Crumb's cottage", 455, FLOOR, CRUMB, "front_door"),
        door("hamlet_bakery_door", "into Crumb's bakery", BAKERY_DOOR_X, FLOOR, BAKERY, "bakery_door"),
        sign("hamlet_sign", 400, 400, "LOWER GODWIN", 296),
        sign("hamlet_sign_twin", 400, 426, "Twinned with nowhere, by order.", 296),
        sign("hamlet_sign_stocks", 1640, 555, "STOCKS: for complaining", 176),
        sign("hamlet_sign_decree", 1800, 475, "DECREE 47", 240),
        sign("hamlet_sign_decree_smile", 1800, 501, "Smiling is compulsory on Tuesdays.", 240),
        sign("hamlet_sign_bakery", 810, 380, "CRUMB'S", 280),
        sign("hamlet_sign_bread", 810, 406, "Bread for the castle, bread for us.", 280),
    ]
    return HAMLET, room(HAMLET, e, at=(-W - ALLOT_W - w, 0), size=(w, H), biome="evil_forest", music="crooked_lantern",
                        bg="#3A0E0E", title="LOWER GODWIN", generator=GENERATOR)


#: Crumb's bakery inside, by its door in the hamlet (the art's doorway,
#: x 836..862); a building, so anywhere in the world (west of the inn).
BAKERY = "evil_crumbs_bakery"
BAKERY_AT, BAKERY_W, BAKERY_H, BAKERY_FLOOR = (-6800, 1024), 1024, 448, 384
BAKERY_DOOR_X = 826


def bakery():
    """Crumb's bakery inside: the castle's oven and the hamlet's, shelves of
    both breads, the counter; behind the flour sacks, the press of the Lower
    Godwin Gazette and Silas Prentice, who prints it."""
    w, h, g = BAKERY_W, BAKERY_H, BAKERY_FLOOR
    e = [
        piece("bakery_room", 16, 32, name="bakery_room"),
        piece("bakery_iron_oven", 127, 44),
        piece("bakery_brick_oven", 256, 44),
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("bakery_door", "out to Lower Godwin", 40, g, HAMLET, "hamlet_bakery_door"),
        start(BAKERY, 140, g),
        ledge("bakery_prep_bench", 96, 320, 80),
        ledge("bakery_oven_walk", 192, 256, 208),
        ledge("bakery_loading_shelf", 416, 240, 272),
        ledge("bakery_counter", 432, 336, 240),
        ledge("bakery_flour_rack", 704, 304, 96),
        ledge("bakery_paper_bench", 832, 352, 80),
        resident("npc_evil_prentice", "evil_prentice", 936, g),
        sign("bakery_sign_castle_loaves", 548, 76, "CASTLE ORDER", 200),
        sign("bakery_sign_hamlet_loaves", 548, 124, "HAMLET LOAVES", 200),
        sign("bakery_sign_gazette", 864, 147, "THE LOWER GODWIN GAZETTE", 228),
    ]
    return BAKERY, room(BAKERY, e, at=BAKERY_AT, size=(w, h), biome="castle_godwin", music="crooked_lantern", bg="#2A1A14",
                        title="CRUMB'S BAKERY", generator=GENERATOR)


def inn():
    """The Crooked Lantern inside: the fire, the bar, the castle's WANTED
    posters and the locals' map behind the picture. Gudrun behind the bar,
    Tobias by the fire (`dialogue/sandbox/castle_godwin.yarn`)."""
    w, h, g = INN_W, INN_H, INN_FLOOR
    e = [
        piece("inn_room", 16, 32, name="inn_room"),
        piece("inn_fire", 288, 378),
        piece("candle_flame", 910 - 12, 405 - 26, name="inn_candle"),
        piece("moor_inn_wood_box", 142, 382),
        piece("moor_inn_cask", 568, 288, id="moor_inn_front_cask",
              breakable=True, respawn="OnRoomReload"),
        piece("moor_inn_cask", 626, 288),
        piece("moor_inn_cask", 764, 288),
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("inn_door", "out onto the moor", 40, g, MOOR, "moor_inn_door"),
        start(INN, 140, g),
        ledge("inn_firewood_box", 144, 400, 80),
        ledge("inn_map_gallery", 128, 320, 144),
        ledge("inn_mantel", 272, 320, 128),
        ledge("inn_tasting_table", 448, 400, 80),
        ledge("inn_counter", 560, 400, 288),
        resident("npc_evil_tobias", "evil_tobias", 430, g),
        resident("npc_evil_gudrun", "evil_gudrun", 700, g),
        sign("inn_sign_rules", 470, 140, "NO SINGING THE OLD ANTHEM. HUM IT.", 304),
        sign("inn_map_ridge", 219, 190, "RIDGE", 60),
        sign("inn_map_road", 219, 214, "ROAD", 60),
        sign("inn_map_crypt", 219, 238, "CRYPT", 60),
    ]
    return INN, room(INN, e, at=INN_AT, size=(w, h), biome="castle_godwin", music="crooked_lantern", bg="#2A1A14",
                     title="THE CROOKED LANTERN", generator=GENERATOR)


def crypt():
    """The founder's crypt: niches of bones, his busts (still pointing),
    candles, the sarcophagus (its lid walked on, his medals on it), and
    what guards him."""
    w, h, g = CRYPT_W, CRYPT_H, CRYPT_FLOOR
    s0, s1, lid = SARCOPHAGUS
    e = [
        piece("crypt_room", 16, 32, name="crypt_room"),
        # The flames of the candles: the root of one is at (12, 26) in its frame.
        *(piece("candle_flame", x - 12, 487 - 26, name=f"crypt_candle_{n}") for n, x in enumerate((240, 560, 980, 1400), 1)),
        solid("floor", 0, g, w, h - g),
        solid("ceiling_west", 0, 0, CRYPT_SHAFT[0], 32),
        solid("ceiling_east", CRYPT_SHAFT[1], 0, w - CRYPT_SHAFT[1], 32),
        solid("west_wall", 0, 32, WALL, g - 112 - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        entity("LoadingZone", CRYPT_SHAFT[0], 0, CRYPT_SHAFT[1] - CRYPT_SHAFT[0], 16, id="crypt_up",
               name="up the steps to the moor", activation="EdgeExit", target_room=MOOR, target_zone="moor_crypt_stair",
               bidirectional=True),
        edge("crypt_west", "into the catacombs", 0, g, CATACOMBS, "catacombs_east"),
        start(CRYPT, CRYPT_SHAFT[0] - 120, g),
        ledge("crypt_west_plinth", 256, 448, 80),
        ledge("crypt_funeral_walk", 352, 384, 464),
        ledge("crypt_memorial_ledge", 848, 416, 208),
        ledge("sarcophagus_lid", s0, lid, s1 - s0),
        ledge("crypt_east_plinth", 1392, 464, 64),
        entity("ChestSpawn", (s0 + s1 - 76) // 2, lid - 58, 76, 58, name="the founder's medals", reward="currency:100"),
        sign("crypt_sign", 1200, 292, "HERE LIES OUR FOUNDER (mostly)", 320),
        sign("crypt_sign_busts", 597, 298, "He pointed the way. West. At nothing.", 320),
        enemy(10, "npc_evil_spectral_wolf", 620, g, 56, 56),
        enemy(11, "npc_shock_warden", 900, g, 40, 64),
        # West, toward the catacombs: not by the steps down.
        enemy(12, "npc_evil_zombie", 260, g, 30, 67),
    ]
    return CRYPT, room(CRYPT, e, at=CRYPT_AT, size=(w, h), biome="castle_godwin", music="vault_in_the_dark", bg="#141012",
                       title="THE FOUNDER'S CRYPT", generator=GENERATOR)


def ridge():
    """High over the moor and the allotments: the Searchlight Ridge, up the
    moor's watchtower. Its searchlights sweep the red sky; a sentry hut and
    its sentries; a chest before the gap at the west end, where the ridge
    has fallen away over the allotments' greenhouse: a plank bridge over it
    on west to Gallows Hill, or drop through it onto the greenhouse's roof
    (no way back up: a shortcut down)."""
    w, h, g = RIDGE_W, RIDGE_H, RIDGE_G
    t0, t1 = RIDGE_TOWER
    g0, g1 = RIDGE_GAP
    e = [
        piece("ridge_west", 16, 0, name="ridge_west"),
        piece("ridge_east", 1784, 0, name="ridge_east"),
        solid("ground_west_end", 0, g, g0, h - g),
        solid("ground", g1, g, t0 - g1, h - g),
        solid("ground_east", t1, g, w - t1, h - g),
        solid("west_wall", 0, 0, WALL, g - 112),
        edge("ridge_west", "on to Gallows Hill", 0, g, HILL, "hill_east"),
        # The plank bridge over the gap, dropped through to go down.
        ledge("gap_bridge", g0, g, g1 - g0),
        solid("east_wall", w - WALL, 0, WALL, g),
        entity("LoadingZone", t0, h - 16, t1 - t0, 16, id="ridge_tower", name="down the watchtower to the moor",
               activation="EdgeExit", target_room=MOOR, target_zone="moor_ridge", bidirectional=True),
        entity("LoadingZone", g0, h - 16, g1 - g0, 16, id="ridge_gap", name="down through the gap to the allotments",
               activation="EdgeExit", target_room=ALLOT, target_zone="allot_ridge_drop", bidirectional=True),
        # The hatch at the watchtower's top: come up through it and stand on
        # it; drop through it to go down.
        ledge("tower_hatch", t0, g, t1 - t0),
        ledge("ridge_loading_step", 1824, 416, 96),
        ledge("ridge_west_gantry", 1920, 352, 320),
        ledge("ridge_sentry_hut_roof", 2288, 336, 192),
        ledge("ridge_east_gantry", 2512, 368, 144),
        ledge("ridge_turntable_deck", 2688, 400, 144),
        ledge("ridge_east_step", 2880, 432, 80),
        start(RIDGE, t0 - 120, g),
        entity("ChestSpawn", g1 + 160, g - 58, 76, 58, name="the sentry's thermos money", reward="currency:60"),
        sign("ridge_sign", 2384, 230, "THE SEARCHLIGHT RIDGE", 204),
        sign("ridge_sign_lights", 2384, 256, "Smile. You are always lit.", 204),
        sign("ridge_sign_gap", 532, 348, "MIND THE GAP (the gap minds you)", 212),
        enemy(40, "npc_searchlight_crawler", 2580, 368, 48, 34),
        enemy(41, "npc_evil_attack_hound", 1900, g, 52, 50),
        enemy(42, "npc_fascist_enforcer", 1300, g, 32, 72),
        # A clubman by the sentry hut, waiting for someone to persuade.
        enemy(43, "npc_fascist_clubman", 2900, g, 32, 72),
    ]
    return RIDGE, room(RIDGE, e, at=RIDGE_AT, size=(w, h), biome="evil_forest", music="oppressive_crush", bg="#3A0E0E",
                       title="THE SEARCHLIGHT RIDGE", generator=GENERATOR, dangerous=True)


def hill():
    """Over Lower Godwin, up its bell tower: Gallows Hill, where the castle
    hangs its notices (the gibbet is empty; the notice says so), the
    paupers' graves, the founder's billboard; east across the plank bridge
    to the Searchlight Ridge: the high road over the hamlet, the allotments
    and the moor."""
    w, h, g = HILL_W, RIDGE_H, RIDGE_G
    t0, t1 = BELL_TOWER
    terrace_points = "; ".join(f"{x},{y}" for x, y in HILL_TERRACE)
    e = [
        piece("hill_west", 16, 200, name="hill_west"),
        piece("hill_east", 1584, 140, name="hill_east"),
        solid("ground_west", 0, g, t0, h - g),
        solid("ground_east", t1, g, w - t1, h - g),
        solid("west_wall", 0, 0, WALL, g),
        solid("east_wall", w - WALL, 0, WALL, g - 112),
        edge("hill_east", "on to the Searchlight Ridge", w - WALL, g, RIDGE, "ridge_west"),
        entity("LoadingZone", t0, h - 16, t1 - t0, 16, id="hill_belltower", name="down the bell tower to Lower Godwin",
               activation="EdgeExit", target_room=HAMLET, target_zone="hamlet_belltower_top", bidirectional=True),
        # The hatch at the bell tower's top, as the ridge's watchtower.
        ledge("belltower_hatch", t0, g, t1 - t0),
        entity("SurfaceChain", 1328, 336, 16, 16, name="hill_terrace", points=terrace_points, visual="none", boarding="up"),
        ledge("hill_wall_step", 1968, 416, 112),
        start(HILL, t1 + 120, g),
        entity("ChestSpawn", 200, g - 58, 76, 58, name="the hangman's tips", reward="currency:60"),
        sign("hill_sign", 1400, 291, "GALLOWS HILL", 276),
        sign("hill_sign_view", 1400, 317, "Views of the whole hamlet, and it of you.", 276),
        sign("hill_sign_gibbet", 1772, 300, "TEMPORARILY UNOCCUPIED. APPLY WITHIN.", 290),
        sign("hill_sign_graves", 560, 375, "THE PAUPERS (they could not afford names)", 292),
        enemy(50, "npc_evil_zombie", 620, g, 30, 67),
        enemy(51, "npc_evil_spectral_wolf", 1624, 384, 56, 56),
        enemy(52, "npc_fascist_enforcer", 2300, g, 32, 72),
    ]
    return HILL, room(HILL, e, at=HILL_AT, size=(w, h), biome="evil_forest", music="oppressive_crush", bg="#3A0E0E",
                      title="GALLOWS HILL", generator=GENERATOR, dangerous=True)


def catacombs():
    """Under the allotments and the moor: the old burial tunnels from the
    crypt's west end to a shaft up under Crabbe's plot, 13, in the
    allotments (the roots of her prize marrows hang through the vault).
    Skulls in rows, a fall of rubble, a forgotten shrine; what walks here."""
    w, h, g = CATACOMBS_W, CRYPT_H, CRYPT_FLOOR
    s0, s1 = 40, 104
    shrine_walk = g - 128
    ladder = f"""
    intgrid: (climbable: [
        (kind: "Ladder", px: [56, 0], size: [32, {g}]),
    ]),"""
    e = [
        piece("catacombs_west", 16, 0, name="catacombs_west"),
        piece("catacombs_east", 1280, 32, name="catacombs_east"),
        piece("candle_flame", 1837 - 12, 355 - 26, name="catacombs_candle"),
        solid("floor", 0, g, w, h - g),
        solid("ceiling_west", 0, 0, s0, 32),
        solid("ceiling_east", s1, 0, w - s1, 32),
        solid("west_wall", 0, 32, WALL, g - 112 - 32),
        # The way west, bricked over and cracked: hit it through (`secret_`:
        # the map shows the ossuary only once it is found).
        breakable_wall("evil_catacombs_cracked_wall", WALL, g - 112, 32, 112, look="catacombs_cracked_wall", hp=3,
                       name="a cracked wall, a draught through it",
                       reward="Currency", reward_amount=2, break_banner=True),
        edge("secret_catacombs_west", "through the broken wall", 0, g, OSSUARY, "secret_ossuary_east"),
        solid("east_wall", w - WALL, 32, WALL, g - 112 - 32),
        entity("LoadingZone", s0, 0, s1 - s0, 16, id="catacombs_up", name="up the shaft to the allotments",
               activation="EdgeExit", target_room=ALLOT, target_zone="allot_plot_13", bidirectional=True),
        edge("catacombs_east", "on to the founder's crypt", w - WALL, g, CRYPT, "crypt_west"),
        start(CATACOMBS, 200, g),
        ledge("vault_rubble_step", 1328, g - 64, 160),
        ledge("vault_shrine_walk", 1488, shrine_walk, 432),
        ledge("vault_east_step", 1920, g - 64, 192),
        sign("catacombs_sign", 420, 120, "PLOT 13 (from underneath)", 300),
        sign("catacombs_sign_shrine", 1840, 220, "TO WHOEVER THIS WAS", 260),
        enemy(30, "npc_evil_zombie", 760, g, 30, 67),
        enemy(31, "npc_evil_failed_prototype", 1180, g, 32, 40),
        enemy(32, "npc_evil_zombie", 1792, shrine_walk, 30, 67),
        # The crawler stays below the walk.
        enemy(34, "npc_evil_zombie_crawler", 1460, g, 52, 28),
        enemy(33, "npc_evil_spectral_wolf", 2100, g, 56, 56),
    ]
    return CATACOMBS, room(CATACOMBS, e, at=CATACOMBS_AT, size=(w, h), biome="castle_godwin", music="vault_in_the_dark",
                           bg="#141012", title="THE CATACOMBS", generator=GENERATOR, extra=UNDERGROUND_DARK + ladder)


def ossuary():
    """Behind the catacombs' cracked wall: the founders before the founder,
    six busts with their faces chiselled off, each in his own hat; their
    plaque scratched out; a sunburst of thigh bones. What they left."""
    w, h, g = OSSUARY_W, CRYPT_H, CRYPT_FLOOR
    e = [
        piece("ossuary_room", 16, 0, name="ossuary_room"),
        *(piece("candle_flame", x - 12, y - 26, name=f"ossuary_candle_{n}")
          for n, (x, y) in enumerate(((131, 417), (249, 352), (391, 352), (509, 417)), 1)),
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 112 - 32),
        edge("secret_ossuary_east", "back through the broken wall", w - WALL, g, CATACOMBS, "secret_catacombs_west"),
        start(OSSUARY, w - 120, g),
        ledge("ossuary_west_plinth", 144, 448, 80),
        ledge("ossuary_signet_altar", 256, 384, 128),
        ledge("ossuary_east_plinth", 416, 448, 80),
        entity("ChestSpawn", 282, 384 - 58, 76, 58, name="the first founder's signet", reward="currency:120"),
        sign("ossuary_sign", 320, 211, "FOUNDERS 1 TO 6", 198),
        sign("ossuary_sign_silence", 320, 237, "(we do not speak of them)", 198),
    ]
    return OSSUARY, room(OSSUARY, e, at=OSSUARY_AT, size=(w, h), biome="castle_godwin", music="vault_in_the_dark",
                         bg="#141012", title="THE OTHER FOUNDERS", generator=GENERATOR, extra=UNDERGROUND_DARK)


FOREST_EDGE_YAML = f"""# The gate forest's way west to the moor. Written by {GENERATOR}.
level_id: {FOREST}
entities:
  - type: LoadingZone
    px: [0, {FLOOR - 96}]
    size: [{WALL}, 96]
    fields:
      id: forest_west
      name: out to the moor
      activation: EdgeExit
      target_room: {MOOR}
      target_zone: moor_east
      bidirectional: true
"""


def main(argv):
    paths = []
    # The inn first (it moves out of the catacombs' way), then the crypt.
    for rid, text in (inn(), crypt(), ossuary(), catacombs(), ridge(), hill(), bakery(), cottage(BELLOWS), cottage(CRUMB), hamlet(), allotments(), moor()):
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        print(path)
        paths.append(path)
    if "--apply" not in argv:
        return 0
    # The moor's east edge and the forest's west edge name each other, so the
    # check after the first of the two writes refuses the half-joined world;
    # only the end state is checked (the last `validate`).
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv):
        return code
    # The ladders at the crypt gate and in the crypt and allotments.
    for args in ((MOOR, "Climbable", 1, CRYPT_STAIR[0] + 16, FLOOR - 64, 32, H - FLOOR + 64),
                 (CRYPT, "Climbable", 1, CRYPT_SHAFT[0] + 16, 0, 32, CRYPT_FLOOR),
                 (ALLOT, "Climbable", 1, PLOT_13[0] + 16, FLOOR - 64, 32, H - FLOOR + 64),
                 # The watchtower's top ladder, from its last landing (272) up
                 # out of the moor: a climb, so the body comes up into the
                 # ridge on its ladder, not falling back through the hole.
                 (MOOR, "Climbable", 1, MOOR_TOWER_TOP[0] + 44, 0, 32, 272),
                 # Up out of the hole the watchtower comes up through.
                 (RIDGE, "Climbable", 1, RIDGE_TOWER[0] + 44, RIDGE_G - 80, 32, RIDGE_H - RIDGE_G + 80),
                 # The bell tower: from the hamlet's ground up out of its top,
                 # and up out of the hole in the hill.
                 (HAMLET, "Climbable", 1, BELL_TOWER[0] + 44, 0, 32, FLOOR),
                 (HILL, "Climbable", 1, BELL_TOWER[0] + 44, RIDGE_G - 80, 32, RIDGE_H - RIDGE_G + 80)):
        if code := paint(WORLD, *args):
            return code
    if code := add_entities(FOREST_EDGE_YAML, WORLD, HERE / "forest_edge.yaml", unless='"out to the moor"'):
        return code
    code, _ = run("intgrid", "paint", "--ldtk", str(WORLD), "--level", FOREST, "--layer", "Collision", "--value", "0",
                  "--px", f"0,{FLOOR - 112}", "--size", f"{WALL},112")
    if code:
        return code
    # The bog: murky water (the IntGrid Water layer's kind 2; a WaterVolume
    # entity is only ever clear).
    bx0, bx1, water = BOG
    code, _ = run("intgrid", "paint", "--ldtk", str(WORLD), "--level", MOOR, "--layer", "Water", "--value", "2",
                  "--px", f"{bx0},{water}", "--size", f"{bx1 - bx0},{720 - water}")
    if code:
        return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
