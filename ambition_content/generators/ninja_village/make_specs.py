#!/usr/bin/env python3
"""Write the rooms of the Ninja Village, and the door to it from the Shadow Dojo.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/ninja_village/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/ninja_village/make_specs.py --apply  # and makes the rooms

Run it from the repository root.

The Ninja Village is a mountain village of the ninja dimension, its own world
file (`pirates_and_ninjas.ldtk`, the PvN dimension of pirates and ninjas). Gate address SILENT arrives at its gate shrine.
The design is in `README.md` here. In short:

- `ninja_village_gate_shrine`: the shrine where the ring stands (Agent GATE
  places the ring and its terminal on the clear floor at the west end). Its
  keeper sweeps; Nagisa the Gatekeeper keeps the ring; a courier is sick
  from the crossing. A stone stair goes up to the torii terrace.
- `ninja_village_street`: the main street, the tea house, and the houses
  whose roofs are a road of their own. The dojo's door.
- `ninja_village_dojo`: the village dojo and its rank exam (an encounter).
- `ninja_village_morinu_house`: Morinu's house. Scout may enter. Morinu and
  her dogs (Honey, Roadie, Bezoar, and the robots Bolt, Fetch and Trek)
  live here.
- `ninja_village_forest`: the cedar forest. Its branches step down from the
  west to the floor; at its east end, the door to the Shadow Dojo (the
  `ninja_dojo`, the clan of the Shadow Oni).

THE LOOP: the low road (shrine floor, street, forest floor) and the high
road (the forest's branches, the roofs of the street, the torii terrace and
the shrine's stair).

The problem: the dojo's rank exam (`ninja_village_rank_exam` in
`quests.ron`, the encounter `ninja_village.rank_exam`, the talk
`ninja_village.yarn`).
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
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_ninja_village_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))
sys.path.insert(0, str(HERE))

from district_kit import (  # noqa: E402
    HUB_ROOM, SANDBOX_LDTK, WALL, WORLDS, add_entities, door, edge, ensure_world, entity, ledge, make_rooms, paint, prop, resident, room, run, sign, solid, start, supports, water,
)

import props  # noqa: E402  (this directory's scenery)

#: The PvN dimension's world file (Jon, 2026-10-29: the pirate and ninja
#: dimensions are one): the port and the village are both in it.
WORLD_LDTK = WORLDS / "pirates_and_ninjas.ldtk"
UID_OFFSET = 700000
GENERATOR = "game/ambition_map_assets/ambition_content/generators/ninja_village/make_specs.py"

SHRINE = "ninja_village_gate_shrine"
STREET = "ninja_village_street"
DOJO = "ninja_village_dojo"
#: Ume's tea house inside, by its door in the street (under the noren).
TEA = "ninja_village_tea_room"
TEA_DOOR_X = 1256
#: Morinu's house inside, by its door in the street (Jon, 2026-12-17: Scout
#: may enter; Honey, Roadie and Bezoar live with her).
HOUSE = "ninja_village_morinu_house"
HOUSE_DOOR_X = 2620
FOREST = "ninja_village_forest"
#: Out of the village (Jon, 2026-10-30: "out of town zones with enemies"):
#: the Bamboo Pass, east of the forest by a side exit.
PASS = "ninja_bamboo_pass"
#: Behind the pass's falls (Jon, 2026-12-26: "keep working on pvn"): a grotto,
#: which comes out in the cedar forest through the stump of an old cedar.
GROTTO = "ninja_falls_grotto"

#: The contract with Agent GATE: the arrival point a dialled SILENT names.
ARRIVAL = "ninja_village_gate_arrival"
#: Until GATE's ring and return terminal stand, the arrival zone is a
#: one-way door home for testing: GATE makes it the ring's arrival pad.

#: The Shadow Dojo (in this dimension's world file since 2026-10-29), and its door to the forest.
CLAN = "ninja_dojo"
CLAN_DOOR = "ninja_dojo_village_door"

#: The rank exam: its encounter, and the room's lever that sets it again.
EXAM = "ninja_village.rank_exam"

BIOME = "ninja_village"
BG = "#6F8FA8"
VILLAGE_MUSIC = "morning_on_the_eaves"
FOREST_MUSIC = "the_last_lantern"
DOJO_MUSIC = "nine_rooftops"
#: Enclosed buildings use the shared timber dressing skin (the workshop tiles
#: Fantasy's interiors alias) and a dark interior fill, so their floor and
#: walls are interior, not the village's outdoor ground. (Fantasy also dims
#: with `darkness`/`ambient`; the PvN project does not define those fields
#: yet, so interiors stay at the room's normal light for now.)
INTERIOR_THEME = "ninja_timber_interior"
INTERIOR_BG = "#342721"
#: Furniture sits a little behind the play plane, away from the floor's
#: front edge. Room units, negative behind the plane (the survey exhibit
#: uses -230 and -760 for larger setbacks).
FURNITURE_BACK_Z = -40.0
#: What hangs on the wall, and the wall.
HUNG_BACK_Z = -46.0
WALL_BACK_Z = -48.0

#: The village is 10000 px under the port in the PvN world file (`pirates_and_ninjas.ldtk`):
#: the two were laid out each in its own file, from the same corner.
VILLAGE_Y = 10000
#: Under the street and the shrine: the hidden way. Down a loose board in
#: the street (a one-way floor, dropped through; a secret: the map shows the
#: way only once it is found), west under the street, up through a stone
#: slab in the shrine's floor, shut until the lever under it is pulled (a
#: shortcut opened from below). The holes in room x (x0, x1); the way is
#: right under them.
WAY = "ninja_village_hidden_way"
SLAB = (1320, 1384)
BOARD = (1000, 1064)
SLAB_LEVER = "ninja_village_slab_lever"
WAY_FLOOR, WAY_CEIL = 512, 48
WAY_GALLERY_TOP = 320
WAY_WEST_GALLERY = ((416, 528, 448), (480, 608, 384), (544, 896, WAY_GALLERY_TOP))
WAY_EAST_GALLERY = ((1008, 1456, WAY_GALLERY_TOP), (1408, 1504, 384), (1472, 1568, 448))
#: The shrine, the street and the forest touch where their side exits join,
#: with the low road and the high road level (`specs/check_flat_map.py`). The
#: dojo is a building.
ROOMS_AT = {
    SHRINE: ((0, VILLAGE_Y), (1600, 832)),
    STREET: ((1600, VILLAGE_Y - 64), (2816, 896)),
    FOREST: ((4416, VILLAGE_Y - 128), (2816, 960)),
    # Buildings: under the hidden way, out of its way.
    DOJO: ((1856, VILLAGE_Y + 1600), (1600, 576)),
    TEA: ((768, VILLAGE_Y + 1600), (1024, 512)),
    HOUSE: ((3584, VILLAGE_Y + 1600), (1280, 512)),
    WAY: ((1024, VILLAGE_Y + 832), (1920, 576)),
    PASS: ((4416 + 2816, VILLAGE_Y - 128), (2400, 960)),
    # Under the pass, with its falls over the pass's falls.
    GROTTO: ((4416 + 2816 + 1056, VILLAGE_Y + 832), (1280, 576)),
}


def at(kind, x, y, w, h, back=FURNITURE_BACK_Z, name=None):
    """A thing of a room inside: drawn behind the bodies, and `back` px behind
    the play plane."""
    return prop(name or kind, kind, x, y, w, h, draw="Structure", scenery_depth=back)


def walls(kind, bay, w, top, floor, other=()):
    """The wall of a room inside, one bay after another. `other` names the bay
    at an x that is not of `kind`: one with a window. The wall goes on behind
    the edge of the floor: it is behind the play, and a line shows without it."""
    return [at(dict(other).get(x, kind), x, top, bay, floor - top + 10, WALL_BACK_Z, f"{kind}_{x // bay}") for x in range(0, w, bay)]


#: The view of a street and of open country: wide enough for the people (a tall
#: one is 90 high) and the roofs over them.
OUTDOORS = {"zoom": 1.7, "view_lift": 130}


#: A chest that a person carries between two hands: 75 by 58 cm.
CHEST = (36, 28)


def chest(cx, floor, name, reward):
    """A chest with its middle over `cx`, on `floor`."""
    w, h = CHEST
    return entity("ChestSpawn", cx - w // 2, floor - h, w, h, name=name, reward=reward)


def build(rid, entities, title, music=VILLAGE_MUSIC, bg=BG, **kw):
    at, size = ROOMS_AT[rid]
    # The room's scenery (`props.py`) is listed first: it draws behind.
    entities = [*props.scenery(rid), *entities]
    return rid, room(rid, entities, at=at, size=size, biome=BIOME, music=music, bg=bg, title=title, generator=GENERATOR, **kw)


def shrine():
    """The gate shrine. Floor 704. The ring stands on the clear floor of the
    west end (x 160..512 is kept clear to 224 over the floor). A stone stair
    of three steps goes up to the torii terrace (y 448); the floor and the
    terrace both go on east to the street."""
    rid = SHRINE
    _, (w, h) = ROOMS_AT[rid]
    floor, terrace = 704, 448
    s0, s1 = SLAB
    e = [
        solid("ground_west", 0, floor, s0, h - floor),
        solid("ground_east", s1, floor, w - s1, h - floor),
        # The slab over the hidden way: shut until the lever under it is
        # pulled; a ladder (`LADDERS`) down the hole.
        entity("LockWall", s0, floor, s1 - s0, h - floor, id="ninja_village_shrine_slab", name="the stone slab",
               gated_by=f"world.switch_on {SLAB_LEVER}", look="ninja_shrine_slab"),
        entity("LoadingZone", s0, h - 16, s1 - s0, 16, id="shrine_slab", name="down under the slab",
               activation="EdgeExit", target_room=WAY, target_zone="way_shrine", bidirectional=True),
        solid("west_wall", 0, 0, WALL, floor),
        solid("east_wall_high", w - WALL, 0, WALL, terrace - 96),
        solid("east_wall_mid", w - WALL, terrace + 16, WALL, floor - 96 - terrace - 16),
        # The arrival is the zone of the gate ring (`gate_interface.yaml`, written
        # by specs/gate_network/make_gates.py), added after the rooms are made.
        start(rid, 336, floor),
        # Nagisa the Gatekeeper keeps the gate itself (Jon, 2026-10-25); Sato
        # keeps the shrine. She stands east of the ring's clear floor.
        resident("npc_village_nagisa", "ninja_village_nagisa", 548, floor),
        resident("npc_village_sato", "ninja_village_sato", 640, floor),
        resident("npc_village_kenji", "ninja_village_kenji", 800, floor),
        sign("shrine_sign_gate", 336, floor - 300, "SILENT: the gate shrine. Bow if you like.", 380),
        sign("shrine_sign_bench", 800, floor - 140, "Bench for the gate-sick", 240),
        ledge("stone_stair_1", 960, floor - 64, 96),
        ledge("stone_stair_2", 1040, floor - 128, 96),
        ledge("stone_stair_3", 1120, floor - 192, 96),
        ledge("torii_terrace", 1192, terrace, w - 1192),
        edge("shrine_east_low", "down to the village", w - WALL, floor, STREET, "street_west_low"),
        edge("shrine_east_high", "over the roofs", w - WALL, terrace, STREET, "street_west_high"),
    ]
    return build(rid, e, "THE NINJA VILLAGE: THE GATE SHRINE")


#: The roofs of the street, west to east: (name, x0, x1, ridge y).
ROOFS = [
    ("roof_baker", 16, 480, 512),
    ("roof_weaver", 560, 1000, 480),
    ("roof_tea_house", 1080, 1480, 544),
    ("roof_dojo", 1560, 1960, 448),
    ("roof_granary", 2040, 2400, 416),
    ("roof_watch_house", 2480, 2800, 384),
]
PRACTICE_PLATFORMS = [(1456, 1520, 704), (1536, 1600, 640), (1472, 1536, 576), (1568, 1664, 512)]


def street():
    """The main street (y 768), the length of the room. Over it the roofs of
    the houses are a road of their own, from the shrine's terrace in the west
    to the forest's branches in the east. A ladder goes up the baker's wall
    from the street to the first roof. Practice platforms near the dojo
    lead from the street to the tea house and dojo roofs."""
    rid = STREET
    _, (w, h) = ROOMS_AT[rid]
    ground = 768
    west_roof, east_roof = ROOFS[0][3], ROOFS[-1][3]
    b0, b1 = BOARD
    e = [
        solid("street_west", 0, ground, b0, h - ground),
        solid("street_east", b1, ground, w - b1, h - ground),
        # The loose board over the hidden way: walked on, dropped through.
        ledge("loose_board", b0, ground, b1 - b0),
        entity("LoadingZone", b0, h - 16, b1 - b0, 16, id="secret_street_board", name="under the loose board",
               activation="EdgeExit", target_room=WAY, target_zone="secret_way_street", bidirectional=True),
        solid("west_wall_high", 0, 0, WALL, west_roof - 96),
        solid("west_wall_mid", 0, west_roof + 16, WALL, ground - 96 - west_roof - 16),
        solid("east_wall_high", w - WALL, 0, WALL, east_roof - 96),
        solid("east_wall_mid", w - WALL, east_roof + 16, WALL, ground - 96 - east_roof - 16),
        edge("street_west_low", "to the gate shrine", 0, ground, SHRINE, "shrine_east_low"),
        edge("street_west_high", "to the torii terrace", 0, west_roof, SHRINE, "shrine_east_high"),
        start(rid, 120, ground),
        *[ledge(name, x0, y, x1 - x0) for name, x0, x1, y in ROOFS],
        *[ledge(f"practice_platform_{i}", left, top, right - left)
          for i, (left, right, top) in enumerate(PRACTICE_PLATFORMS)],
        resident("npc_village_daichi", "ninja_village_daichi", 760, ground),
        # Ume by her bench, clear of her door.
        resident("npc_village_ume", "ninja_village_ume", 1390, ground),
        door("street_tea_door", "into the tea house", TEA_DOOR_X, ground, TEA, "tea_door"),
        sign("tea_house_sign", 1280, ground - 200, "UME'S TEA HOUSE: gate-sick half price", 360),
        door("street_dojo_door", "into the dojo", 1736, ground, DOJO, "dojo_door"),
        sign("dojo_sign", 1760, 626, "VILLAGE DOJO: rank exams on the hour", 290),
        door("street_morinu_house_door", "into Morinu's house", HOUSE_DOOR_X, ground, HOUSE, "morinu_house_door"),
        sign("morinu_house_sign", HOUSE_DOOR_X + 24, ground - 150, "The dogs are friendly. She is not.", 260),
        sign("notice_board", 2240, ground - 140, "NOTICE: rooftop running permitted after the rice is in", 440),
        edge("street_east_low", "to the forest", w - WALL, ground, FOREST, "forest_west_low"),
        edge("street_east_high", "into the branches", w - WALL, east_roof, FOREST, "forest_west_high"),
    ]
    return build(rid, e, "THE VILLAGE STREET", **OUTDOORS)


#: The forest's branches, west to east: each 64 lower than the one before,
#: the last one 64 over the floor.
BRANCH_W, BRANCH_STEP = 320, 384
FOREST_FLOOR = 832
#: Six branches stepping down east from y 448, level in the world with the
#: street's last roof (y 384 there): the high road's side exit meets the
#: first branch (`specs/check_flat_map.py`).
BRANCHES = [(f"branch_{i}", i * BRANCH_STEP + (WALL if i == 0 else 0), 448 + 64 * i) for i in range(6)]
FOREST_GATE_BOUGH = ((2216, 768), (2240, 768), (2344, 788), (2496, 832), (2560, 832))


def forest():
    """The cedar forest. Floor 832. The branches step down east from the
    west edge (y 448) to 64 over the floor: from the floor, a robot climbs
    them west, back to the roofs of the street. A fallen bough leads from
    the last branch to the fork by the Shadow Dojo's door."""
    rid = FOREST
    _, (w, h) = ROOMS_AT[rid]
    top = BRANCHES[0][2]
    e = [
        solid("forest_floor", 0, FOREST_FLOOR, w, h - FOREST_FLOOR),
        solid("west_wall_high", 0, 0, WALL, top - 96),
        solid("west_wall_mid", 0, top + 16, WALL, FOREST_FLOOR - 96 - top - 16),
        solid("east_wall", w - WALL, 0, WALL, FOREST_FLOOR - 112),
        edge("forest_east", "on to the bamboo pass", w - WALL, FOREST_FLOOR, PASS, "pass_west"),
        edge("forest_west_low", "to the village", 0, FOREST_FLOOR, STREET, "street_east_low"),
        edge("forest_west_high", "onto the roofs", 0, top, STREET, "street_east_high"),
        start(rid, 120, FOREST_FLOOR),
        *[ledge(name, x, y, BRANCH_W) for name, x, y in BRANCHES],
        entity("SurfaceChain", 880, 624, 16, 16, name="fallen_cedar",
               points="880,784; 936,784; 1408,640", visual="none"),
        entity("SurfaceChain", *FOREST_GATE_BOUGH[0], 16, 16, name="gate_bough",
               points="; ".join(f"{x},{y}" for x, y in FOREST_GATE_BOUGH), visual="none"),
        door("forest_clan_door", "to the hall of the Shadow Clan", 2700, FOREST_FLOOR, CLAN, CLAN_DOOR),
        sign("clan_sign", 2480, FOREST_FLOOR - 200, "HALL OF THE SHADOW CLAN. Visitors by appointment. Appointments by stealth.", 520),
        sign("forest_sign", 900, FOREST_FLOOR - 120, "Cedar path. Mind the roots.", 260),
        # The charcoal burner at his kiln (`ninja_forest_props.py`), and the
        # crows' hoard on the fourth branch that he tells of.
        resident("npc_village_moriyama", "ninja_village_moriyama", 540, FOREST_FLOOR),
        sign("kiln_sign", 424, FOREST_FLOOR - 190, "KILN LIT. Do not open for three days.", 340),
        unmarked("secret_forest_stump", "down into the hollow stump", STUMP_X, FOREST_FLOOR, GROTTO, "grotto_stump"),
        chest(BRANCHES[3][1] + 198, BRANCHES[3][2], "the crows' hoard", "currency:30"),
    ]
    return build(rid, e, "THE CEDAR FOREST", music=FOREST_MUSIC, **OUTDOORS)


#: The tea room's step chest (x0, x1, tread) and the loft's floor (x0, x1,
#: y), walked on (`ninja_interior_props.py`, `TEA_TREADS`).
TEA_STEPS = ((432, 464, 416), (464, 496, 384), (496, 528, 352), (528, 560, 320), (560, 592, 288))
TEA_LOFT = (592, 1008, 256)


def tea_room():
    """Ume's tea house inside. Floor 448. The tea room, its hearth and
    tables; the step chest up to the loft and its two guest rooms, where a
    family who left before daylight forgot a child's sandals (Ume's talk)
    and left a thank-you on the pillow. Tsuru the medicine seller stays
    in the east guest room."""
    rid = TEA
    _, (w, h) = ROOMS_AT[rid]
    g = 448
    lx0, lx1, loft = TEA_LOFT
    e = [
        *walls("tea_wall_bay", 128, w, 32, g),
        at("tea_alcove", 136, g - 250, 112, 250, HUNG_BACK_Z),
        at("tea_menu", 356, 142, 184, 70, HUNG_BACK_Z),
        at("tea_kitchen_door", 744, g - 156, 104, 156, HUNG_BACK_Z),
        at("tea_shelf", 604, 280, 132, 76, HUNG_BACK_Z),
        # The hearth and its kettle are of the kind Morinu has.
        at("morinu_hearth", 272, g - 24, 96, 24),
        at("morinu_smoke_window", 264, 84, 112, 44, HUNG_BACK_Z),
        at("morinu_pot_hook", 296, 78, 48, 292, -50.0),
        at("tea_table_set", 612, g - 46, 132, 46, name="tea_table_west"),
        at("tea_table_set", 872, g - 46, 132, 46, name="tea_table_east"),
        *[at("dojo_paper_lantern", x, y, 30, 86, HUNG_BACK_Z, f"tea_lantern_{x}") for x, y in ((113, 78), (561, 78), (915, 272))],
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("tea_door", "out to the street", 40, g, STREET, "street_tea_door"),
        start(rid, 140, g),
        *[ledge(f"step_{i}", x0, top, x1 - x0) for i, (x0, x1, top) in enumerate(TEA_STEPS)],
        at("tea_step_chest", TEA_STEPS[0][0], TEA_STEPS[-1][2], 160, 160),
        ledge("loft", lx0, loft, lx1 - lx0),
        supports(lx0, loft, lx1 - lx0, g - loft, rails=False),
        at("tea_guest_screen", 800, loft - 128, 104, 128, -60.0),
        at("tea_guest_futon", 682, loft - 34, 132, 34),
        at("tea_medicine_chest", 926, loft - 78, 72, 78),
        resident("npc_village_tsuru", "ninja_village_tsuru", 868, TEA_LOFT[2]),
        chest(648, TEA_LOFT[2], "a thank-you, left on the pillow", "currency:20"),
    ]
    return build(rid, e, "UME'S TEA HOUSE", bg=INTERIOR_BG, parallax_theme=INTERIOR_THEME)


#: Morinu's house (`morinu_house_props.py`): under its roof beams, the treads
#: of the step chest (x0, x1, top) and the loft she sleeps on (x0, x1, y).
HOUSE_CEILING = 96
HOUSE_STEPS = ((800, 864, 400), (864, 928, 352))
HOUSE_LOFT = (928, 1264, 304)
#: Her dogs (Jon, 2026-12-17 and 2026-12-25: "there should be a bunch of
#: dogs", the robot dogs with them): (character, x, prompt). Each roams the
#: floor with the companion's brain. Their own talk (`ninja_village.yarn`)
#: offers no booties: those are Castle Godwin's (Jon, 2026-12-25).
HOUSE_DOGS = (("dog_honey", 300, "Greet the dog"), ("robot_fetch", 630, "Greet the robot dog"), ("dog_roadie", 740, "Greet the dog"),
              ("robot_bolt", 960, "Greet the robot dog"), ("dog_bezoar", 1060, "Greet the dog"), ("robot_trek", 1150, "Greet the robot dog"))


def house():
    """Morinu's house inside (Jon, 2026-12-17: Scout may enter). Floor 448,
    under a low roof. By the door, the shelf of sandals and toys; the
    hearth and her tea; the desk where she writes her talismans, and the
    talismans drying over it; her arms on the wall. The step chest goes up to
    the loft she sleeps on, and under the loft the robot dogs charge. The
    rest of the floor is the dogs'."""
    rid = HOUSE
    _, (w, h) = ROOMS_AT[rid]
    g, top = 448, HOUSE_CEILING
    lx0, lx1, loft = HOUSE_LOFT

    e = [
        *walls("morinu_wall_bay", 160, w, top, g, {640: "morinu_moon_bay", 1120: "morinu_moon_bay_high"}),
        at("morinu_shoji", 336, g - 242, 128, 236, -47.0),
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, top),
        solid("west_wall", 0, top, WALL, g - top),
        solid("east_wall", w - WALL, top, WALL, g - top),
        door("morinu_house_door", "out to the street", 40, g, STREET, "street_morinu_house_door"),
        start(rid, 128, g),
        at("morinu_door_shelf", 190, g - 52, 96, 52),
        at("morinu_arms_rack", 174, 196, 132, 84, HUNG_BACK_Z),
        at("morinu_tea_table", 334, g - 48, 132, 48),
        at("morinu_hearth", 512, g - 24, 96, 24),
        at("morinu_smoke_window", 504, top + 54, 112, 44, HUNG_BACK_Z),
        at("morinu_pot_hook", 536, top + 42, 48, 240, -50.0),
        at("morinu_ofuda_line", 636, 300, 168, 52, HUNG_BACK_Z),
        at("morinu_talisman_desk", 658, g - 52, 116, 52),
        at("morinu_herbs", 812, top + 42, 136, 74, HUNG_BACK_Z),
        *[ledge(f"step_{i}", x0, y, x1 - x0) for i, (x0, x1, y) in enumerate(HOUSE_STEPS)],
        at("morinu_step_chest", 800, 352, 128, 96),
        ledge("loft", lx0, loft, lx1 - lx0),
        supports(lx0, loft, lx1 - lx0, g - loft, rails=False),
        at("morinu_futon", 1108, loft - 28, 148, 28),
        at("morinu_oak_pot", 984, loft - 104, 72, 104),
        at("morinu_robot_dock", 1084, g - 58, 168, 58),
        at("morinu_dog_bed", 950, g - 26, 92, 26, name="morinu_dog_bed_east"),
        at("morinu_dog_bed", 616, g - 26, 92, 26, name="morinu_dog_bed_hearth"),
        at("morinu_dog_bowls", 1010, g - 20, 104, 20, -30.0),
        resident("npc_ninja_morinu", "ninja_village_morinu", 482, g),
        *[entity("NpcSpawn", x - 32, g - 64, 64, 64, character_id=f"npc_{dog}", prompt=prompt, dialogue_id=f"ninja_village_{dog}",
                 patrol_radius=250.0, brain_override="companion_dog_roam") for dog, x, prompt in HOUSE_DOGS],
    ]
    return build(rid, e, "MORINU'S HOUSE", bg=INTERIOR_BG, parallax_theme=INTERIOR_THEME, backdrop="window_bamboo")


def dojo():
    """The village dojo. Floor 512. The teacher and his top student stand by
    the door; past them, the exam floor: the wall that shuts it while the
    exam is on, the strip that starts it, the lever that sets it again, and
    the training dummies."""
    rid = DOJO
    _, (w, h) = ROOMS_AT[rid]
    floor, ceiling = h - 64, 32
    e = [
        *walls("vdojo_wall_bay", 160, w, ceiling, floor),
        at("vdojo_alcove", 156, floor - 270, 144, 270, HUNG_BACK_Z),
        at("dojo_sword_rack", 304, floor - 125, 115, 125),
        at("vdojo_bell", 416, floor - 104, 72, 104),
        at("vdojo_notice", 498, 325, 216, 84, HUNG_BACK_Z),
        at("vdojo_threshold", 628, floor - 60, 88, 60),
        at("vdojo_rank_board", 812, 212, 296, 124, HUNG_BACK_Z),
        at("vdojo_drum", 1444, floor - 136, 132, 136),
        *[at("dojo_paper_lantern", x - 15, ceiling + 120, 30, 86, HUNG_BACK_Z, f"dojo_lantern_{x}") for x in (80, 720, 1200, 1360)],
        solid("floor", 0, floor, w, 64),
        solid("ceiling", 0, 0, w, ceiling),
        solid("west_wall", 0, ceiling, WALL, floor - ceiling),
        solid("east_wall", w - WALL, ceiling, WALL, floor - ceiling),
        door("dojo_door", "out to the street", 40, floor, STREET, "street_dojo_door"),
        start(rid, 140, floor),
        resident("npc_village_hayashi", "ninja_village_hayashi", 240, floor),
        resident("npc_village_ren", "ninja_village_ren", 360, floor),
        entity("Switch", 440, floor - 32, 24, 32, id="dojo_exam_bell", name="the exam bell", prompt="Ring for the exam again",
               action="ResetEncounter", target_encounter=EXAM),
        entity("LockWall", 496, ceiling, 32, floor - ceiling, id="dojo_exam_wall", name="the exam floor's screen"),
        entity("EncounterTrigger", 640, ceiling, 64, floor - ceiling, id=EXAM, name="the rank exam", camera_zoom=1.2),
        sign("exam_sign_dummies", 606, 349, "1. BREAK THE DUMMIES", 196),
        sign("exam_sign_examiner", 606, 376, "2. FACE THE EXAMINER", 196),
        ledge("exam_beam_west_step", 912, floor - 64, 96),
        ledge("exam_beam", 1040, floor - 112, 240),
        ledge("exam_beam_east_step", 1312, floor - 64, 80),
        supports(912, floor - 112, 480, 112, rails=False),
    ]
    return build(rid, e, "THE VILLAGE DOJO", music=DOJO_MUSIC, bg=INTERIOR_BG, parallax_theme=INTERIOR_THEME)


#: The Bamboo Pass: its gorge (x), the stream in it and its bed (y), the
#: stepping stone out (x0, x1, y), the lookout's platforms (x0, x1, (y...)).
#: The art (`targets/props/ninja_pass_props.py`) uses these positions.
PASS_GORGE = (900, 1400)
PASS_WATER_START = 960
PASS_STREAM, PASS_BED = 912, 944
PASS_STEP = (1340, 1390, 880)
PASS_FORD = ((960, 1056, 896), (1104, 1200, 912), (1248, 1328, 896))
PASS_FORD_LADDER = (PASS, 912, 816, PASS_BED)
PASS_LOOKOUT = (1540, 1700, (704, 576))


def walk(name, x, y, w):
    """A one-way walk the room's art draws (a bridge, a platform): a still
    platform with no picture of its own."""
    return entity("MovingPlatform", x, y, w, 16, id=name, name=name, speed=0.0, visual="none", one_way=True)


#: The falls that a body goes through (x), and the hollow stump in the forest
#: (its door, x): `targets/props/ninja_grotto_props.py` draws them.
PASS_FALLS_X, STUMP_X = 2260, 1632
#: The grotto (the same file draws on these): its floor and roof, the pool and
#: its bed, the stones in it (x0, x1), the ledges (x0, x1, y).
GROTTO_FLOOR, GROTTO_ROOF = 512, 48
GROTTO_POOL, GROTTO_BED = (464, 816), 560
GROTTO_STONES = ((528, 576), (624, 672), (720, 768))
GROTTO_LEDGES = ((336, 432, 448), (432, 528, 384), (528, 608, 320), (640, 832, 288))


def unmarked(zone, name, x, floor, to_room, to_zone, w=48):
    """A door that the room's art shows: nothing is drawn over it."""
    return entity("LoadingZone", x - w // 2, floor - 96, w, 96, id=zone, name=name, activation="Door",
                  target_room=to_room, target_zone=to_zone, bidirectional=True, presentation="SceneArt")


def pass_enemy(n, character, x, feet, w, h, rid=PASS):
    return entity("EnemySpawn", x, feet - h, w, h, name=f"{rid}_{character}_{n}", brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def bamboo_pass():
    """Out of the village: the Bamboo Pass, the Shadow Clan's sparring
    ground, where everyone who passes is an opponent. Floor 832, level with
    the forest's. A ford runs under the rope bridge. A ladder leads to
    the west bank. A higher stone leads to the east bank. A bamboo
    lookout, waterfall, and jizo stand to the east."""
    rid = PASS
    _, (w, h) = ROOMS_AT[rid]
    g, (g0, g1) = FOREST_FLOOR, PASS_GORGE
    s0, s1, sy = PASS_STEP
    l0, l1, (low, high) = PASS_LOOKOUT
    e = [
        solid("ground_west", 0, g, g0, h - g),
        solid("gorge_bed", g0, PASS_BED, g1 - g0, h - PASS_BED),
        solid("ground_east", g1, g, w - g1, h - g),
        solid("west_wall", 0, 0, WALL, g - 112),
        solid("east_wall", w - WALL, 0, WALL, g - 96),
        # The road goes on to the crag of Dr. Tad Small (the `tad_lab` generator).
        edge("pass_east", "to a crag with a face", w - WALL, g, "tad_crag", "crag_west"),
        edge("pass_west", "back to the cedar forest", 0, g, FOREST, "forest_east"),
        start(rid, 120, g),
        walk("rope_bridge", g0, g, g1 - g0),
        walk("stepping_stone", s0, sy, s1 - s0),
        *[ledge(f"ford_stone_{i}", left, y, right - left) for i, (left, right, y) in enumerate(PASS_FORD)],
        walk("lookout_low", l0, low, l1 - l0),
        walk("lookout_high", l0, high, l1 - l0),
        chest(l0 + 42, high, "the clan's prize", "health:2"),
        sign("pass_sign", 420, g - 200, "SHADOW CLAN SPARRING GROUND: all who pass are opponents. Nothing personal.", 560),
        # Matsuda, the pass's referee, by his tally board before the first
        # bout (`ninja_pass_props.py` `pass_scoreboard`).
        resident("npc_village_matsuda", "ninja_village_matsuda", 330, g),
        sign("bridge_sign", 1150, g - 110, "ROPE BRIDGE: one at a time. Opponents count.", 380),
        sign("ford_sign", 967, 775, "FORD", 58),
        sign("falls_sign", 2120, g - 140, "Please do not fight the jizo.", 300),
        sign("falls_sign_nothing", 2238, g - 470, "THERE IS NOTHING BEHIND THE FALLS", 260),
        # A secret: the map shows the way when it is found.
        unmarked("secret_pass_falls", "through the falls", PASS_FALLS_X, g, GROTTO, "grotto_falls"),
        # The ninjas who can fight where they are placed (locomotion
        # authored): the swordsmen of the rank exam and their oni leader.
        pass_enemy(1, "npc_ninja_shadow_duelist_eye_band", 640, g, 32, 66),
        # A stake trap in the west bank before the bridge. The cassette is
        # level with the floor and the head retracts fully below it, so the
        # retracted head does not touch the 48-pixel walking line. Extended,
        # the tip rises 56 pixels and 8 pixels stay hidden (the art contract);
        # cross when the head is down or jump the tip. The head is
        # listed before the cassette so the housing covers the retracted head.
        entity("DamageVolume", 789, g, 22, 64, name="pass_stake_trap", damage=1.0,
               path_points="800,864;800,808", path_speed=100.0, path_mode="PingPong",
               look="puncture_bamboo_head"),
        prop("pass_stake_trap_cassette", "puncture_bamboo_housing", 781, g, 38, 72),
        pass_enemy(2, "npc_ninja_shadow_duelist_blue_scarf", 1520, g, 32, 66),
        pass_enemy(3, "npc_ninja_shadow_duelist_eye_band", l1 - 60, high, 32, 66),
        # The leader is last, on open ground: his star needs 230 px each way.
        pass_enemy(4, "npc_ninja_shadow_oni_leader", 2060, g, 34, 71),
    ]
    return build(rid, e, "THE BAMBOO PASS", music=FOREST_MUSIC, **OUTDOORS)


def grotto():
    """Behind the falls of the Bamboo Pass. Floor 512. The pool can be waded,
    or crossed on its stones. Ledges go up on the west side to the shelf over
    the pool, and to what the river kept there. The way out at the west end is
    up through a hollow stump in the cedar forest, so the pass is a loop. No
    opponent is here: the last bout is in front of the falls."""
    rid = GROTTO
    _, (w, h) = ROOMS_AT[rid]
    g, top, bed = GROTTO_FLOOR, GROTTO_ROOF, GROTTO_BED
    p0, p1 = GROTTO_POOL
    shelf = GROTTO_LEDGES[-1]
    e = [
        water("grotto_pool", p0, g + 8, p1 - p0, bed - g - 8),
        solid("floor_west", 0, g, p0, h - g),
        solid("pool_bed", p0, bed, p1 - p0, h - bed),
        solid("floor_east", p1, g, w - p1, h - g),
        # The cave's art draws the stones.
        *[entity("Solid", x0, g, x1 - x0, bed - g, name=f"pool_stone_{i}", color="#00000000") for i, (x0, x1) in enumerate(GROTTO_STONES)],
        solid("roof", 0, 0, w, top),
        solid("west_wall", 0, top, WALL, g - top),
        solid("east_wall", w - WALL, top, WALL, g - top),
        *[walk(f"grotto_ledge_{i}", x0, y, x1 - x0) for i, (x0, x1, y) in enumerate(GROTTO_LEDGES)],
        unmarked("grotto_falls", "out through the falls", PASS_FALLS_X - 1060, g, PASS, "secret_pass_falls"),
        unmarked("grotto_stump", "up into the stump", 76, g, FOREST, "secret_forest_stump"),
        start(rid, 1060, g),
        chest(shelf[1] - 48, shelf[2], "what the river kept", "currency:90"),
        sign("grotto_sign_lost", 980, 360, "LOST PROPERTY (left sandals only)", 240),
        sign("grotto_sign_stump", 200, 330, "UP: the forest. Knock first.", 220),
    ]
    return build(rid, e, "BEHIND THE FALLS", music=FOREST_MUSIC)


def hidden_way():
    """Connect the street and shrine by the floor and the training gallery."""
    rid = WAY
    _, (w, h) = ROOMS_AT[rid]
    g, top = WAY_FLOOR, WAY_CEIL
    world_x = ROOMS_AT[WAY][0][0]
    s0, s1 = SLAB[0] - world_x, SLAB[1] - world_x
    b0, b1 = BOARD[0] + ROOMS_AT[STREET][0][0] - world_x, BOARD[1] + ROOMS_AT[STREET][0][0] - world_x
    e = [
        solid("floor", 0, g, w, h - g),
        solid("ceiling_west", 0, 0, s0, top),
        solid("ceiling_middle", s1, 0, b0 - s1, top),
        solid("ceiling_east", b1, 0, w - b1, top),
        solid("west_wall", 0, top, WALL, g - top),
        solid("east_wall", w - WALL, top, WALL, g - top),
        entity("LoadingZone", s0, 0, s1 - s0, 16, id="way_shrine", name="up under the shrine's slab",
               activation="EdgeExit", target_room=SHRINE, target_zone="shrine_slab", bidirectional=True),
        entity("LoadingZone", b0, 0, b1 - b0, 16, id="secret_way_street", name="up through the loose board",
               activation="EdgeExit", target_room=STREET, target_zone="secret_street_board", bidirectional=True),
        entity("Switch", s1 + 40, g - 32, 24, 32, id=SLAB_LEVER, name="the slab's lever", prompt="Pull the lever",
               action="ToggleFlag", target_encounter=""),
        *[ledge(f"way_gallery_west_{n}", x0, y, x1 - x0)
          for n, (x0, x1, y) in enumerate(WAY_WEST_GALLERY)],
        *[ledge(f"way_gallery_east_{n}", x0, y, x1 - x0)
          for n, (x0, x1, y) in enumerate(WAY_EAST_GALLERY)],
        start(rid, b0 - 120, g),
        sign("way_sign", 960, 90, "THIS PASSAGE DOES NOT EXIST", 300),
        sign("way_sign_floor", 820, 380, "NIGHTINGALE FLOOR: it is rude to sneak", 340),
        sign("way_sign_slab", s0 + 40, 110, "UP: the shrine (lever). Bow on the way.", 320),
        chest(1338, WAY_GALLERY_TOP, "a ninja's savings", "currency:60"),
        # The passage's own stake trap, under the west gallery's lip: the
        # retracted head hides entirely inside the 64-pixel floor slab, so
        # the hidden box stays behind solid. The open slot beside it is the
        # alcove to wait in while the tip is out. Head first, cassette
        # second, so the housing covers the retracted head (as at the pass).
        # 64 tall, not the pass's 72: this slab is the room's bottom edge, so
        # the housing's 8-pixel buried foot would leave the level.
        entity("DamageVolume", 849, g, 22, 64, name="way_stake_trap", damage=1.0,
               path_points="860,544;860,488", path_speed=100.0, path_mode="PingPong",
               look="puncture_bamboo_head"),
        prop("way_stake_trap_cassette", "puncture_bamboo_housing", 841, g, 38, 64),
        pass_enemy(10, "npc_ninja_shadow_duelist_eye_band", 620, g, 32, 66, rid=WAY),
        pass_enemy(11, "npc_ninja_shadow_duelist_blue_scarf", 1180, g, 32, 66, rid=WAY),
    ]
    return build(rid, e, "THE HIDDEN WAY", music=DOJO_MUSIC)


# The buildings first (they move out of the hidden way's way).
ROOMS = (dojo, tea_room, house, hidden_way, grotto, shrine, street, forest, bamboo_pass)

#: The ladder up the baker's wall: (room, x, top, bottom).
LADDERS = [(STREET, 400, ROOFS[0][3] - 16, 768), (PASS, PASS_LOOKOUT[1] + 4, PASS_LOOKOUT[2][1] - 16, FOREST_FLOOR),
           PASS_FORD_LADDER,
           # Down the slab's hole and the loose board's (their tops over the
           # floor, as the port's well), and up the hidden way's shafts.
           (SHRINE, SLAB[0] + 16, 704 - 64, 832),
           (STREET, BOARD[0] + 16, 768 - 80, 896),
           (WAY, SLAB[0] - 1024 + 16, 0, WAY_FLOOR),
           (WAY, BOARD[0] + 1600 - 1024 + 16, 0, WAY_FLOOR)]

CLAN_DOOR_YAML = f"""# The Shadow Dojo's door to the Ninja Village's forest. Written by {GENERATOR}.
level_id: {CLAN}
entities:
  - type: LoadingZone
    px: [720, 512]
    size: [48, 96]
    fields:
      id: {CLAN_DOOR}
      name: to the village forest
      activation: Door
      target_room: {FOREST}
      target_zone: forest_clan_door
      bidirectional: true
"""

GATE_INTERFACE = HERE / "gate_interface.yaml"


def main(argv):
    # --rooms=rid[,rid...] regenerates only those rooms, so a one-room change
    # does not rewrite the whole district's specs.
    requested = {rid for arg in argv if arg.startswith("--rooms=") for rid in arg.split("=", 1)[1].split(",")}
    made = []
    made_ids = set()
    for make in ROOMS:
        rid, text = make()
        made_ids.add(rid)
        if requested and rid not in requested:
            continue
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        made.append(path)
        print(path)
    if unknown := requested - made_ids:
        raise SystemExit(f"Unknown room: {sorted(unknown)}")
    if "--apply" not in argv:
        return 0
    if code := ensure_world(WORLD_LDTK, UID_OFFSET):
        return code
    # The stake trap skins its head with puncture_bamboo_head; the
    # DamageVolume def carries no look field, so add the same optional
    # nullable String the business and frontier worlds have.
    code, out = run("def", "update-entity", "DamageVolume", str(WORLD_LDTK), "--add-field", "look:String:", "--in-place")
    if code and "already" not in out and "duplicate" not in out.lower():
        return code
    # House furniture needs the z-order fields the fantasy Prop def has:
    # draw (PropDraw::Structure fills the placement box and draws behind the
    # bodies) and scenery_depth. Unset values keep the engine defaults.
    code, out = run("def", "update-entity", "Prop", str(WORLD_LDTK), "--add-enum-field", "draw:PropDraw:Decoration|Structure|Enclosure", "--in-place")
    if code and "already" not in out and "duplicate" not in out.lower():
        return code
    code, out = run("def", "update-entity", "Prop", str(WORLD_LDTK), "--add-field", "scenery_depth:Float:", "--in-place")
    if code and "already" not in out and "duplicate" not in out.lower():
        return code
    if code := make_rooms(WORLD_LDTK, made, keep_position="--relayout" not in argv):
        return code
    if code := add_entities(CLAN_DOOR_YAML, WORLD_LDTK, HERE / "clan_door.yaml", unless=f'"{CLAN_DOOR}"'):
        return code
    if GATE_INTERFACE.exists():
        # The ring, arrival zone and terminal are added once: the arrival id is
        # the guard, so a re-run (or a --rooms run that leaves the shrine alone)
        # does not duplicate the zone.
        if code := add_entities(GATE_INTERFACE.read_text(), WORLD_LDTK, HERE / "gate_interface_add.yaml", unless=f'"{ARRIVAL}"'):
            return code
    for rid, x, top, bottom in LADDERS:
        if code := paint(WORLD_LDTK, rid, "Climbable", 1, x, top, 32, bottom - top):
            return code
    # The pass's stream: murky water (the art draws it).
    if code := paint(WORLD_LDTK, PASS, "Water", 2, PASS_WATER_START, PASS_STREAM,
                     PASS_GORGE[1] - PASS_WATER_START, PASS_BED - PASS_STREAM):
        return code
    for checked in (WORLD_LDTK, SANDBOX_LDTK):
        code, _ = run("validate", str(checked))
        if code:
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
