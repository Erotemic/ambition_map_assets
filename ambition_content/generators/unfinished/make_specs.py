#!/usr/bin/env python3
"""Write the rooms of the Unfinished dimension, the one the Boss's agents are
still building (`docs/planning/game/unfinished-dimension.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/unfinished/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/unfinished/make_specs.py --apply  # and makes the rooms

Run it from the repository root. Change the script, not the rooms.

The world file is `unfinished.ldtk`. The gate (address INSTALLING) stands
in the Staging Area. The Staging Area and the Draft join by an edge; the
Site Office is the cabin's inside, so its way in is a door:

      door                                       door
 [the Site Office]                            [the Copper Cog]
        |                                          |
 [ the Staging Area ] ==== [ the Draft ] ==== [ Mara Town ] ==== [ the Light ]
                             (the void under it)

- `unfinished_staging`: the gate and terminal; the site cabin and its door;
  Subclause 4(b) at the survey post; Wren (Fixer) by the half-painted trees;
  the scaffold (access steps, two main decks, and a chest on top).
- `unfinished_draft`: the built ground ends; slabs on cranes' cables over
  the void, a jump apart, the painter's platform among them with Subclause
  4(c); the outlines between are drawings and hold nothing; a built corner
  at the east end with a chest. Bugs on the ground. The void is a hazard.
- `unfinished_site_office`: the gauges, the backlog, the Placeholder.
- `mara_town`: the town at the finished corner. One house, built five times,
  with a walk over the balconies and the roofs; the clock tower; the Works,
  a train of gears that drives nothing. Each resident is Mara.
- `mara_tavern`: the inside of the third house.
- `mara_light`: the lighthouse over the void, with a scaffold up to its lamp.

The robot's numbers (`district_kit`): a jump rises 83, a jump and a double
jump 139; a step of 64 is one jump, 128 a double jump.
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
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_unfinished_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))
sys.path.insert(0, str(TOOL_SPECS / "gate_network"))
sys.path.insert(0, str(HERE))

from district_kit import WALL, WORLDS, door, edge, ensure_world, entity, ledge, make_rooms, prop, resident, room, run, sign, solid, start  # noqa: E402

import gates  # noqa: E402
from blurbs import BLURB  # noqa: E402
from props import CLOCK_X, HOUSES, LIGHT_FLOOR, LIGHT_X, TOWN_FLOOR, WORKS, scenery  # noqa: E402

WORLD = WORLDS / "unfinished.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/unfinished/make_specs.py"
UID_OFFSET = 1900000

STAGING = "unfinished_staging"
DRAFT = "unfinished_draft"
OFFICE = "unfinished_site_office"
TOWN = "mara_town"
TAVERN = "mara_tavern"
LIGHT = "mara_light"
UNDER = "mara_under_street"

BG = "#C8CED8"
MUSIC = "something_worth_building"

#: Each room: where it is on the flat map, and its size. The Staging Area
#: and the Draft are side by side, their floors at one height where they
#: join; the Site Office is above the Staging Area.
ROOMS_AT = {
    STAGING: ((0, 0), (2400, 768)),
    DRAFT: ((2400, 0), (2400, 1152)),
    OFFICE: ((608, -640), (1280, 576)),
    TOWN: ((4800, -384), (3600, 1152)),
    TAVERN: ((6000, -1104), (1280, 576)),
    LIGHT: ((8400, -768), (1600, 1536)),
    UNDER: ((5400, 832), (2400, 512)),
}

#: The Staging Area (`targets/props/unfinished_props.py` draws to these).
FLOOR = 640
CABIN_DOOR_X = 716
SCAFFOLD = (1800, 2040)
DECKS = (512, 384)
SCAFFOLD_STEPS = (
    ("survey_step", 1648, 1760, 576),
    ("east_upper", 2032, 2144, 448),
    ("east_middle", 2128, 2240, 512),
    ("east_step", 2208, 2320, 576),
)
#: The Draft.
GROUND_END = 600
SLABS = ((700, 860, 640), (960, 1120, 576), (1220, 1380, 640), (1740, 1900, 640), (2000, 2160, 576))
PAINTER = (1460, 1640, 560)
INSPECTION_DECKS = (
    ("spill_landing", 608, 640, 640),
    ("west_inspection_deck", 640, 1008, 800),
    ("east_inspection_deck", 1056, 1456, 768),
)
INSPECTION_LADDERS = ((656, 592, 800), (1408, 496, 768))
CORNER = 2240
VOID_TOP = 1120
#: The Site Office.
OFFICE_FLOOR = 512
OFFICE_WORKTOP = 432
#: Mara Town (`targets/props/mara_town_props.py` draws to these). A walk is
#: so far over the ground.
BALCONY, BRACKET, ROOF = 128, 224, 288
CLOCK_WALKS = (128, 256, 384)
CLOCK_EAVE = 560
TAVERN_HOUSE = 2
#: Voss of the clocks, at the gate with the Warden.
GATE_VOSS = 400
#: The Light.
LIGHT_CLIFF = 1200
LIGHT_GALLERY = 832
LIGHT_CLIMB = ((640, 1296), (520, 1184), (640, 1072), (520, 960), (640, 848), (520, 736), (640, 656))


#: The days that Wren (Fixer) is in Mara Town and not at the building site.
WREN_VISITS = (4, 6)


def blurb(rid, x):
    """The room's blurb (`blurbs.py`): two lines under its title."""
    out = []
    for n, text in enumerate(BLURB[rid]):
        w = len(text) * 9 + 24
        out.append(entity("DebugLabel", x - w // 2, 64 + n * 24, w, 24, name=f"{rid}_blurb_{n}", text=text, category="Room"))
    return out


def covered(name, x0, x1, y):
    """A walk that the art at `x0` to `x1` covers. The game draws a deck on the
    cells of a walk, so the walk is on the cells that are all behind the art."""
    left, right = -(-x0 // 16) * 16, x1 // 16 * 16
    return ledge(name, left, y, right - left)


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x, floor - 58, 76, 58, name=name, reward=reward)


def bug(rid, n, x, floor):
    """A Bug on the ground at `x`."""
    return entity("EnemySpawn", x - 20, floor - 40, 40, 40, name=f"{rid}_glitch_bug_{n}", brain="combatant",
                  character_id="glitch_bug", respawn="OnRoomReenter")


def build(rid, e, title, biome, dangerous=False, *, parallax_theme=None, extra=""):
    at, size = ROOMS_AT[rid]
    text = room(rid, scenery(rid) + e + blurb(rid, size[0] // 2), at=at, size=size, biome=biome, music=MUSIC, bg=BG, title=title,
                generator=GENERATOR, dangerous=dangerous, parallax_theme=parallax_theme, extra=extra)
    return rid, text


def staging():
    rid = STAGING
    w, h = ROOMS_AT[rid][1]
    s0, s1 = SCAFFOLD
    e = [
        solid("ground", 0, FLOOR, w, h - FLOOR),
        solid("west_wall", 0, 0, WALL, FLOOR),
        solid("east_wall", w - WALL, 0, WALL, FLOOR - 96),
        edge("staging_to_draft", "east, to the Draft", w - WALL, FLOOR, DRAFT, "draft_to_staging"),
        # The gate (INSTALLING) and its terminal.
        *gates.as_ron(gates.ring("Staging Gate", "unfinished_staging_gate", 96, FLOOR, "the gate")),
        *gates.as_ron(gates.terminal("Staging Gate", "unfinished_gate_terminal", 400, FLOOR)),
        start(rid, 540, FLOOR),
        sign("staging_sign_gate", 300, FLOOR - 360, "INSTALLING: THE STAGING AREA", 320),
        # The site cabin; its door is the Site Office's.
        ledge("site_cabin_shipping_crate", 620, FLOOR - 36, 44),
        ledge("site_cabin_small_crate", 630, FLOOR - 60, 30),
        door("staging_office_door", "into the Site Office", CABIN_DOOR_X, FLOOR, OFFICE, "office_door"),
        sign("staging_sign_office", 740, 420, "SITE OFFICE", 200),
        # The survey post.
        resident("npc_unfinished_subclause_surveyor", "unfinished_surveyor", 1050, FLOOR, w=28, h=40),
        resident("npc_unfinished_wren", "unfinished_wren", 1250, FLOOR, present_when=not_on_days(*WREN_VISITS)),
        sign("staging_sign_dust", 1440, 260, "PARDON OUR DUST: A WORLD IS UNDER CONSTRUCTION", 460),
        # The scaffold.
        resident("npc_unfinished_geppetto_builder", "unfinished_geppetto_builder", 1900, DECKS[0], w=28, h=40),
        *[ledge(f"scaffold_deck_{n}", s0 - 6, top, s1 - s0 + 12) for n, top in enumerate(DECKS)],
        *[ledge(f"scaffold_{name}", left, top, right - left) for name, left, right, top in SCAFFOLD_STEPS],
        sign("staging_sign_soon", (s0 + s1) // 2, DECKS[1] + 44, "EXPECTED COMPLETION: SOON", 260),
        chest("a TODO", "currency:30", 1880, DECKS[1]),
    ]
    return build(rid, e, "THE STAGING AREA", "unfinished")


#: The top left of each drawing over the painter, and the flag that the painter sets.
DRAWN = ((1664, 484), (1536, 404), (1376, 340))
PAINTED = "world.flag_set unfinished_drawing_painted"


def draft():
    rid = DRAFT
    w, h = ROOMS_AT[rid][1]
    p0, p1, ptop = PAINTER
    e = [
        solid("built_ground", 0, FLOOR, GROUND_END, h - FLOOR),
        solid("west_wall", 0, 0, WALL, FLOOR - 96),
        edge("draft_to_staging", "west, to the Staging Area", 0, FLOOR, STAGING, "staging_to_draft"),
        start(rid, 120, FLOOR),
        # The slabs on the cranes' cables, and the painter's platform.
        *[solid(f"slab_{n}", x0, top, x1 - x0, 32) for n, (x0, x1, top) in enumerate(SLABS)],
        solid("painter_platform", p0, ptop, p1 - p0, 24),
        resident("npc_unfinished_subclause_painter", "unfinished_painter", 1590, ptop, w=28, h=40),
        *[ledge(name, x0, top, x1 - x0) for name, x0, x1, top in INSPECTION_DECKS],
        resident("npc_unfinished_geppetto_tester", "unfinished_geppetto_tester", 830, 800, w=28, h=40),
        sign("draft_sign_idea", 1800, 820, "NOT YET BUILT. PLEASE DO NOT STAND ON THE IDEA.", 460),
        # Three platforms that are a drawing until the painter paints them
        # (`unfinished_painter`), and the first draft that they go up to.
        *[part for n, (x, y) in enumerate(DRAWN) for part in (
            prop(f"drawn_platform_{n}", "unfinished_platform_outline", x, y, 80, 24, present_when=f"not {PAINTED}"),
            entity("BreakablePlatform", x, y, 80, 24, id=f"painted_platform_{n}", name=f"painted platform {n}", max_hp=9999.0, respawn="OnRoomReload",
                   collision="OneWayUp", trigger="OnHit", look="unfinished_painted_platform", present_when=PAINTED))],
        solid("first_draft", 1150, 300, 160, 32), chest("the first draft", "currency:80", 1210, 300),
        sign("draft_sign_first", 1230, 210, "DRAFT 1. DO NOT READ.", 230),
        # The built corner at the east end.
        solid("built_corner", CORNER, FLOOR, w - CORNER, h - FLOOR),
        solid("east_wall", w - WALL, 0, WALL, FLOOR - 96),
        edge("draft_to_mara_town", "east, to Mara Town", w - WALL, FLOOR, TOWN, "mara_town_to_draft"),
        chest("a finished corner", "currency:40", 2280, FLOOR),
        sign("draft_sign_edge", 2300, 450, "MARA TOWN, 1", 160),
        # The void.
        entity("HazardBlock", GROUND_END, VOID_TOP, CORNER - GROUND_END, h - VOID_TOP, name="the void"),
        sign("draft_sign_void", 1400, 1060, "THE VOID (RESERVED)", 300),
        # One bug and one over-engineered prototype share the built ground.
        bug(rid, 0, 260, FLOOR),
        entity("EnemySpawn", 434, FLOOR - 88, 58, 88,
               name="unfinished_draft_feature_creep_0", brain="combatant",
               character_id="feature_creep", respawn="OnRoomReenter"),
    ]
    ladders = " ".join(
        f'( kind: "Ladder", px: [{x}, {top}], size: [32, {bottom - top}] ),'
        for x, top, bottom in INSPECTION_LADDERS
    )
    # The inspection decks hang from the slabs over them: a hanger from each
    # slab's underside down through its deck (Structure posts).
    hangers = " ".join(
        f'( kind: "Post", px: [{x}, {top}], size: [16, {bottom - top}] ),'
        for x, top, bottom in ((720, 672, 816), (816, 672, 816), (1072, 608, 784), (1248, 672, 784), (1344, 672, 784))
    )
    return build(rid, e, "THE DRAFT", "unfinished_void", dangerous=True,
                 extra=f"\n    intgrid: (structure: [{hangers}], climbable: [{ladders}]),")


def site_office():
    rid = OFFICE
    w, h = ROOMS_AT[rid][1]
    g = OFFICE_FLOOR
    e = [
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("office_door", "out to the Staging Area", 64, g, STAGING, "staging_office_door"),
        start(rid, 150, g),
        ledge("office_gauge_bench", 192, OFFICE_WORKTOP, 704),
        ledge("office_records_table", 944, OFFICE_WORKTOP, 288),
        sign("office_sign_gravity", 300, 372, "GRAVITY", 160),
        sign("office_sign_weather", 540, 372, "WEATHER", 160),
        sign("office_sign_layers", 780, 372, "LAYERS", 160),
        sign("office_sign_backlog", 1080, 140, "BACKLOG", 200),
        sign("office_sign_todo_sky", 1080, 190, "TODO: SKY (EAST)", 260),
        sign("office_sign_todo_rest", 1080, 222, "TODO: THE REST", 260),
        sign("office_sign_done", 1080, 254, "DONE: THIS SIGN", 260),
        resident("npc_unfinished_geppetto_planner", "unfinished_geppetto_planner", 1080, OFFICE_WORKTOP, w=28, h=40),
        resident("npc_unfinished_placeholder", "unfinished_placeholder", 900, g),
    ]
    return build(rid, e, "THE SITE OFFICE", "unfinished", parallax_theme="unfinished_office",
                 extra='\n    backdrop: "unfinished",')


def not_on_days(*weekdays):
    return " and ".join(f"not world.flag_set calendar.weekday.{day}" for day in weekdays)


def on_days(*weekdays):
    """Present on these days of the week (0 to 6; day 1 is weekday 1)."""
    return " or ".join(f"world.flag_set calendar.weekday.{day}" for day in weekdays)


def mara_town():
    rid = TOWN
    w, h = ROOMS_AT[rid][1]
    g = TOWN_FLOOR
    clock = CLOCK_X
    x0, x1 = WORKS
    e = [
        solid("ground", 0, g, w, h - g),
        solid("west_wall", 0, 0, WALL, g - 96),
        solid("east_wall", w - WALL, 0, WALL, g - 96),
        entity("DebugLabel", 464, g - 1, 1, 1, name="mara_arrivals", text=""),
        edge("mara_town_to_draft", "west, to the Draft", 0, g, DRAFT, "draft_to_mara_town"),
        edge("mara_town_to_light", "east, to the Light", w - WALL, g, LIGHT, "mara_light_to_town"),
        start(rid, 90, g),
        # The upper way: a balcony and a roof edge on each house, and a
        # bracket between two houses to get from one to the other.
        *[covered(f"balcony_{n}", x - 184, x + 184, g - BALCONY) for n, x in enumerate(HOUSES)],
        *[covered(f"roof_edge_{n}", x - 190, x + 190, g - ROOF) for n, x in enumerate(HOUSES)],
        *[ledge(f"bracket_{n}", (a + b) // 2 - 36, g - BRACKET, 72)
          for n, (a, b) in enumerate(zip(HOUSES, HOUSES[1:])) if b - a < 500],
        # The clock tower's bands, its service steps and its eave.
        *[covered(f"clock_band_{n}", clock - 98, clock + 98, g - up) for n, up in enumerate(CLOCK_WALKS)],
        ledge("clock_step_west", clock - 168, g - 464, 64),
        ledge("clock_step_east", clock + 104, g - 464, 64),
        covered("clock_eave", clock - 104, clock + 104, g - CLOCK_EAVE),
        chest("a spare gear", "currency:40", clock - 38, g - CLOCK_EAVE),
        # The Works.
        ledge("works_step", x0 - 96, g - 112, 80),
        ledge("works_deck", x0, g - 224, x1 - x0),
        # The way under the street, and the plinth on its plinth.
        door("mara_town_cellar_west", "under the street", 716, g, UNDER, "under_west"),
        door("mara_town_cellar_east", "under the street", 2480, g, UNDER, "under_east"),
        prop("plinth_on_a_plinth", "mara_plinths", 1164 - 46, g - 136, 92, 136),
        sign("mara_sign_plinth", 1164, g - 166, "PLINTH, ON PLINTH", 190),
        door("mara_town_tavern_door", "into the Copper Cog", HOUSES[TAVERN_HOUSE] - 116, g, TAVERN, "mara_tavern_door"),
        # Everyone who lives here. Two who talk stand 56 to 110 apart and look
        # at each other (`overheard.ron`).
        resident("npc_mara_warden", "mara_warden", 320, g),
        resident("npc_mara_voss", "mara_voss", GATE_VOSS, g, facing="Left"),
        resident("npc_mara_vance", "mara_vance", HOUSES[1] + 60, g, facing="Left"),
        resident("npc_mara_subclause", "mara_subclause", HOUSES[1] - 24, g, w=28, h=40),
        resident("npc_mara_voss", "mara_voss_other", HOUSES[3] + 60, g),
        resident("npc_mara_voss", "mara_voss_pencils", 2882, g, id="mara_voss_pencils"),
        resident("npc_smart_house", "mara_house_that_moves", 2990, g, w=96, h=84,
                 brain="patrol_peaceful", patrol_radius=60),
        *mayor("gate", 320, g, 268),
        *mayor("clocks", GATE_VOSS, g, GATE_VOSS - 52),
        *mayor("library", HOUSES[1] + 60, g, HOUSES[1] + 108),
        *mayor("gears", HOUSES[3] + 60, g, HOUSES[3] + 8),
        # The three agents visit, each on a day of their own and all on the sixth.
        resident("npc_clause", "mara_visit_clause", HOUSES[1] - 112, g, present_when=on_days(1, 6)),
        resident("npc_geppetto", "mara_visit_geppetto", HOUSES[1] + 150, g, facing="Left", present_when=on_days(3, 6)),
        resident("npc_unfinished_wren", "mara_visit_wren", HOUSES[3] + 150, g, facing="Left", present_when=on_days(*WREN_VISITS)),
        sign("mara_sign_gate", 200, g - 264, "MARA TOWN", 160),
        sign("mara_sign_population", 200, g - 211, "POP.: MARA", 150),
        sign("mara_sign_0", HOUSES[0], g - 154, "VOSS & VANCE. CLOCKS AND GEARS.", 340),
        sign("mara_sign_1", HOUSES[1], g - 154, "VANCE & VOSS. LIBRARY AND GEARS.", 340),
        sign("mara_sign_2", HOUSES[2], g - 154, "THE COPPER COG. ALE AND GEARS.", 340),
        sign("mara_sign_3", HOUSES[3], g - 154, "VOSS & VOSS. GEARS AND GEARS.", 340),
        sign("mara_sign_4", HOUSES[4], g - 154, "MARA & MARA PENCILS. 1 MADE SO FAR.", 340),
        sign("mara_sign_movers", 2990, g - 154, "MARA & MARA, MOVERS", 176),
        sign("mara_sign_works", (x0 + x1) // 2, g - 298, "THE WORKS. DO NOT STOP IT.", 400),
        sign("mara_sign_works_why", (x0 + x1) // 2, g - 272, "WE DO NOT KNOW WHAT IT DOES.", 400),
    ]
    return build(rid, e, "MARA TOWN", "unfinished")


def under_street():
    """Under the street: where each gear's axle ends."""
    rid = UNDER
    w, h = ROOMS_AT[rid][1]
    g = 448
    e = [
        solid("ground", 0, g, w, h - g), solid("roof", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, g - 32), solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("under_west", "up to the street", 96, g, TOWN, "mara_town_cellar_west"), door("under_east", "up to the street", w - 150, g, TOWN, "mara_town_cellar_east"),
        start(rid, 200, g),
        *[ledge(f"axle_{n}", x - 64, g - up, 128) for n, (x, up) in enumerate(((420, 80), (620, 160), (980, 160), (1260, 80), (1560, 160), (1800, 224), (2050, 144)))],
        resident("npc_mara_voss", "mara_voss_under", 1300, g, id="mara_voss_under"),
        sign("under_sign_gears", 1300, g - 200, "GEARS, OTHER ENDS OF", 260), sign("under_sign_way", 300, g - 150, "THIS WAY UP", 160),
        chest("the gear that was left over", "currency:60", 1800, g - 224),
    ]
    return build(rid, e, "UNDER THE STREET", "unfinished")


def mayor(seat, x, floor, guest):
    """The places of the mayor's office (``offices`` in ``npc_lives.ron``): where
    its resident stands, and where the one who brings the hat stands."""
    return [entity("DebugLabel", at, floor - 1, 1, 1, name=f"mayor_{which}_{seat}", text="")
            for which, at in (("seat", x), ("guest", guest))]


def mara_tavern():
    rid = TAVERN
    w, h = ROOMS_AT[rid][1]
    g = OFFICE_FLOOR
    e = [
        solid("floor", 0, g, w, h - g),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("mara_tavern_door", "out to Mara Town", 64, g, TOWN, "mara_town_tavern_door"),
        start(rid, 150, g),
        *[covered(f"tavern_table_{n}", x - 70, x + 70, g - 48) for n, x in enumerate((300, 560))],
        covered("tavern_bar", 748, 1212, g - 48),
        resident("npc_mara_elara", "mara_elara", 610, g, facing="Left"),
        *mayor("tavern", 610, g, 662),
        # The regulars: two more of Mara Voss, and one more of Mara Vance.
        resident("npc_mara_voss", "mara_voss", 250, g, id="mara_voss_with_the_wrench"),
        resident("npc_mara_voss", "mara_voss_other", 400, g, facing="Left", id="mara_voss_with_the_other_wrench"),
        resident("npc_mara_vance", "mara_vance", 520, g),
        sign("tavern_sign_menu", 900, 226, "TODAY: STEW. TOMORROW: STEW (RESILIENT).", 400),
    ]
    return build(rid, e, "THE COPPER COG", "unfinished", parallax_theme="unfinished_office",
                 extra='\n    backdrop: "unfinished",')


def mara_light():
    rid = LIGHT
    w, h = ROOMS_AT[rid][1]
    g, x = LIGHT_FLOOR, LIGHT_X
    e = [
        solid("cliff", 0, g, LIGHT_CLIFF, h - g),
        solid("west_wall", 0, 0, WALL, g - 96),
        solid("east_wall", w - WALL, 0, WALL, h),
        edge("mara_light_to_town", "west, to Mara Town", 0, g, TOWN, "mara_town_to_light"),
        start(rid, 90, g),
        *[ledge(f"light_climb_{n}", left, top, 100) for n, (left, top) in enumerate(LIGHT_CLIMB)],
        covered("light_gallery", x - 104, x + 104, g - LIGHT_GALLERY),
        chest("the oil money", "currency:60", x + 22, g - LIGHT_GALLERY),
        resident("npc_mara_elias", "mara_elias", 470, g, facing="Left"),
        *mayor("light", 470, g, 522),
        resident("npc_mara_warden", "mara_warden_of_the_light", 390, g),
        sign("light_sign_keeper", 860, g - 124, "THE KEEPER IS IN", 200),
        sign("light_sign_boat", 260, g - 130, "BOATS FOR HIRE. ASK ABOUT THE SEA.", 340),
        entity("HazardBlock", LIGHT_CLIFF, h - 32, w - LIGHT_CLIFF - WALL, 32, name="the void"),
        sign("light_sign_void", 1400, h - 80, "THE VOID (RESERVED)", 300),
    ]
    return build(rid, e, "THE LIGHT", "unfinished_void")


ROOMS = (staging, draft, site_office, mara_town, mara_tavern, mara_light, under_street)


def main(argv):
    paths = []
    for make in ROOMS:
        rid, text = make()
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        print(path)
        paths.append(path)
    if "--apply" not in argv:
        return 0
    if code := ensure_world(WORLD, UID_OFFSET):
        return code
    # A world made from the sandbox's defs has no `facing` or `id` on its people and
    # no `dangerous` level field.
    for field in ("facing", "id"):
        code, out = run("def", "update-entity", "NpcSpawn", str(WORLD), "--add-field", f"{field}:String:", "--in-place")
        if code and "already" not in out:
            return code
    code, out = run("level", "add-field-def", "dangerous", "--type", "Bool", "--default", "false", "--doc",
                    "Out of town: an NPC on the player's side joins the player's fights here (RoomMetadata::dangerous).",
                    str(WORLD), "--in-place")
    if code and "already" not in out:
        return code
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv):
        return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
