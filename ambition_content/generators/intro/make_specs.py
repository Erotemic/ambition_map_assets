#!/usr/bin/env python3
r"""Write the rooms of level 1, Hobford: the Creator's workshop and the hill
country round the village, and the two town rooms under the gate stack that
this script also owns.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/intro/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/intro/make_specs.py --apply  # and makes the rooms

Run it from the repository root. Design: `docs/planning/game/level-1.md`.

    Workshop, lane                                GA gate -- freight store
    and mine mouth                                    /
         \\-- woodland ------ meadow ------ lower meadow -- Hobford -- farm -- gorge -- burial hills -- camp
                               |                              |
                         under the wood                mill -- downtown

THE KIT. Every required way is made for run, ONE jump, drop through a
one-way floor and the strike, and each level-1 room withholds the rest of a
player's kit (`SMALL_KIT_WITHHELD`, the level field `withheld_verbs`). A jump
rises about 88 px (jump 630 px/s, gravity 2250); a level gap of 112 px or
less is safe at a run (270 px/s). `check_reach` refuses a required step up of
more than 64 px; it compares heights only, so each required way is also
walked by `walked_route_census` under the level's kit.

NO ROUTE WAITS ON A STORY FACT. A wall here is a barrier on a lever beside
it, a door the raid breaks, or a survey line pegged across the lane, low
enough to step over, that comes up when the survey is over.

Where a room is in the world is its LDtk editor's: `--apply` regenerates each
room where it stands (`area create --keep-position`), and `ROOMS_AT` places
only a room that is new. `--apply --relayout` puts every room back where
`ROOMS_AT` says; `--apply --relayout=<room>[,<room>]` only those rooms.
Use `--rooms=<room>[,<room>]` to apply only the selected rooms.
"""
from __future__ import annotations

import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
#: The shared generator code and the authoring tool stay in the main repo.
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
TOOL_SPECS = TOOL_ROOT / "specs"
#: The area specs are made again on each run and not kept: the rooms are the truth.
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_intro_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))

from district_kit import (  # noqa: E402
    HALL_OF_BOSSES_LDTK, WALL, WORLDS, add_entities, breakable_prop, door, entity, held, ledge, make_rooms, paint, posted, room as kit_room, run, sign, solid, start, supports, water,
)
from ambition_ldtk_tools.ldtk.locate import worlds_for_levels  # noqa: E402
from district_scenery import piece  # noqa: E402
from ambition_ldtk_tools.area.structure import intgrid_ron, post  # noqa: E402

import far_west  # noqa: E402
from town_kit import unseen  # noqa: E402
from country_houses import (  # noqa: E402
    HOUSES as COUNTRY_HOUSES,
    build_house, watch_cellar, framed_walk, front, prop as house_prop, threshold,
)

WORLD_LDTK = WORLDS / "fantasy.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/intro/make_specs.py"

WORKSHOP = "intro_wake_room"
MEADOW = "intro_high_meadow"
LOW_MEADOW = "hobford_lower_meadow"
CLEARING = "intro_gate_clearing"
FREIGHT_STORE = "hobford_gate_freight_store"
SIDING = "intro_freight_yard"
EAST_PASS = "hobford_eastern_pass"
FELL = "intro_fell"
MILLSTREAM = "intro_millstream"
VILLAGE = "intro_hobford"
DOWNTOWN = "hobford_downtown"
FARM = "hobford_east_farm"
VIADUCT = "hobford_ga_viaduct"
WOODS = "intro_woods"
SALT_ADIT = "intro_salt_adit"
FALLS = "hobford_western_falls"
UPPER_RIVER = "hobford_narrows"
MILL_RACE = "hobford_mill_race"
LOWER_RIVER = "hobford_clam_banks"
SALT_RUN = "intro_salt_run"
SALT_CAVERN = "intro_salt_cavern"
SALT_ROOTS = "intro_salt_roots"
IRON_MINE = "hobford_iron_mine"
MOOR = "intro_moor"
BARROW = "intro_barrow"
CAIRNFIELD = "intro_barrow_cairnfield"
VOTIVE = "intro_barrow_votive"
WATCH_CRYPT = "intro_barrow_watch_crypt"
TALLY_VAULT = "intro_barrow_tally_vault"
WHEELWORKS = "intro_barrow_wheelworks"
RELIQUARY = "intro_barrow_reliquary"
ROYAL_TOMB = "intro_barrow_royal_tomb"
GAOL = "intro_barrow_gaol"
CHOIR = "intro_barrow_bone_choir"
CISTERN = "intro_barrow_cistern"
HALL = "hall_of_bosses"
HALL_TOMB = "hall_barrow_king_tomb"
HALL_DOOR = "hall_to_barrow_king"
HALL_TOMB_ENTRY = "hall_barrow_king_return"
HALL_KING = "hall.barrow_king"
#: The salt mine's boss, and its practice copy.
SLUG_ENCOUNTER = "intro_salt_run_great_slug"
HALL_SLUG = "hall_great_puppy_slug_cavern"
HALL_SLUG_DOOR = "hall_to_great_puppy_slug"
HALL_SLUG_ENTRY = "hall_great_puppy_slug_return"
HALL_SLUG_BOSS = "hall.great_puppy_slug"
#: Its body: 244 long, 64 tall (`great_puppy_slug.py`).
SLUG_W, SLUG_H = 244, 64
MOUNTAIN_ASCENT = "fantasy_mountain_ascent"
MOUNTAIN_PASS = "fantasy_mountain_pass"
MOUNTAIN_SHELTER = "fantasy_mountain_shelter"
RIDGE_LANDING = 208
MOUNTAIN_DESCENT = "fantasy_mountain_descent"
BRACKENFORD = "fantasy_brackenford"
OLD_WATCH = "fantasy_old_watch"
DRAGON_CAVE = "fantasy_dragon_cave"
SLATEPINE = "fantasy_slatepine"
SLATEWATER = "fantasy_slatewater"
SPILLWAY = "fantasy_slatewater_spillway"
ADIT = "fantasy_slatewater_adit"
RESERVOIR = "fantasy_slatewater_reservoir"
REEDWATER = "fantasy_reedwater"
REED_FERRY = "fantasy_reed_ferry"
REED_CHAPEL = "fantasy_reed_chapel"
REED_UNDERCROFT = "fantasy_reed_undercroft"
GUILD = "intro_guild_trophy_room"
MARKET = "drain_alley"
UNDER_TOWN = "under_town_pipes"
GATE_STACK = "gate_stack_lower"

BG = "#14161C"
COUNTRY_BG = "#9CC3E4"
#: The level's looks (`tools/ambition_sprite2d_renderer`: the scenes in
#: `backgrounds/hobford.py`, a skin, motes, a door and decor for each).
WORKSHOP_LOOK = "creator_workshop"
COUNTRY_LOOK = "hobford"
WOODS_LOOK = "hobford_woods"
#: The rock under the valley: grey-green stone, in the hue of the scenery
#: there. (The salt mine keeps the `cave` look: it is seen by lamplight.)
RIVER_ROCK = "mine_lode"
#: The country without the gate, behind the rooms where the gate itself
#: stands in the play (level field `backdrop`; the skin stays the country's).
GATESIDE = '\n    backdrop: "hobford_gateside",'


def spatial_backdrop(rid):
    """The backdrop of a room dressed by a Scene Composer composition: its sky
    behind the cards (`scripts/regen/scenery.sh`, `scenery_backdrops.json`)."""
    return f'\n    backdrop: "scenery_{rid}",'


WORKSHOP_MUSIC = "something_worth_building"
COUNTRY_MUSIC = "a_possible_morning"
VILLAGE_MUSIC = "doves_of_the_commons"
GOBLIN_MUSIC = "first_goblin_tune_v2_radio"
LAB_MUSIC = "tech_bros_disruption"

#: The gate stack is LDtk-owned: its floor is at y 736 in the world, and its
#: west side at x 4928. The market's street is level with it.
GATE_STACK_WEST = 4928
STREET_WORLD_Y = 736
MARKET_W = 1408

#: THE NAMES TABLE. Level 1's place names are placeholders (Jon,
#: 2026-11-14), so every sign, room title and zone name says them from here;
#: the dialogue's are in `dialogue/sandbox/names.yarn`. Ids never carry them.
VILLAGE_NAME = "Hobford"

#: The level is in a band of its own below the town: the hilltops' ground
#: (the workshop's floor, the top of the lane, the meadow and the clearing)
#: is at world y 2720, the valley's (the millstream, Hobford, the woods, the
#: siding) at 3328. A valley room is the lower band; a hill room spans both.
UPPER_Y, LOWER_Y = 2048, 2816
COUNTRY_W, COUNTRY_FLOOR = 2400, 672
LOW_H, LOW_FLOOR = 640, 512
#: The workshop's barn and yard (`BARN_H`, `BARN_FLOOR`), and the ridge over
#: them (`BARN_TOP` deep). The lane is east of the yard and level with it, and
#: goes down the cliff to the valley; the mine's gallery goes back west under
#: the barn. All of it is one room: `WORKSHOP_W` is the part under the ridge.
BARN_TOP, BARN_H, BARN_FLOOR = 768, 448, 352
WORKSHOP_W, YARD_BOTTOM, WORKSHOP_FLOOR = 1920, BARN_TOP + BARN_H, BARN_TOP + BARN_FLOOR
#: A hill room: from the top of the upper band to the bottom of the lower.
#: Its hilltop floor is `COUNTRY_FLOOR`, its valley floor `VALLEY_FLOOR`.
HILL_H = LOWER_Y + LOW_H - UPPER_Y
VALLEY_FLOOR = LOWER_Y + LOW_FLOOR - UPPER_Y
LANE_W, MEADOW_W, CLEARING_W, SIDING_W = 3328, 3104, 2496, 1920
FREIGHT_STORE_W, FARM_W = 768, 2304
LOW_MEADOW_W = CLEARING_W + FREIGHT_STORE_W
PRECINCT_H = LOWER_Y - UPPER_Y
#: How far the raised forest goes up over the high road's own band.
HIGH_WOOD = 512
DOWNTOWN_Y = LOWER_Y + LOW_H
RIVER_Y = DOWNTOWN_Y + LOW_H
MILL_STAIR = (1952, 2112)
GORGE_STAIR = (1536, 1696)
FELL_W, FELL_H, FELL_FLOOR = 2240, 1280, LOW_FLOOR

#: The lane's west edge in the world: the yard ends there.
COUNTRY_X = 1600
#: Where the lane's own origin is in the workshop's room.
LANE_AT = (WORKSHOP_W, WORKSHOP_FLOOR - COUNTRY_FLOOR)
GROUNDS_W, GROUNDS_H = WORKSHOP_W + LANE_W, LANE_AT[1] + HILL_H

#: The mine: its gallery ends under the barn (`GALLERY_WEST`), and a shaft
#: there (x in the workshop's room) goes down to the salt adit.
BANK_TOP = 1200
GALLERY_WEST = 1120
GALLERY_H = 160
ADIT_W = 960
ADIT_FLOOR = 192
MINE_SHAFT = (1248, 1408)
#: The old iron mine's way down, in the meadow's low road.
IRON_SHAFT = (2640, 2800)
SALT_RUN_X = COUNTRY_X
SALT_RUN_W = 4096
CAVERN_W = 1664
#: The bars at the east end of the slug's pit, and the slug's own place. The
#: pit is wide: the party of five and Scout fight in it at the same time.
PIT_BARS = 1488
SLUG_X = 848
#: The three deep roots hang this far from the slug's place. Its script
#: (`great_puppy_slug.rhai`, `ROOTS`) hangs their tips at the same offsets.
ROOT_OFFSETS = (-344, 0, 344)
ROOTS_W = 1184


def _line(x, *rooms):
    """Each room of the line: its top left in the world and its size, from
    `x`, each one's west side at the last one's east side."""
    out = {}
    for rid, y, size in rooms:
        out[rid] = ((x, y), size)
        x += size[0]
    return out


MEADOW_X = COUNTRY_X + LANE_W + COUNTRY_W
CLEARING_X = MEADOW_X + MEADOW_W
VILLAGE_X = CLEARING_X + LOW_MEADOW_W
FARM_X = VILLAGE_X + COUNTRY_W
FELL_X = FARM_X + FARM_W
MOOR_W, MOOR_H, MOOR_FLOOR = 2800, 768, 640
MOOR_X = FELL_X + FELL_W
MOOR_Y = LOWER_Y + FELL_FLOOR - MOOR_FLOOR
CAIRNFIELD_W = 2640
DOWNTOWN_SHAFT = (1856, 2144)
BARROW_W, BARROW_H, BARROW_FLOOR = 2240, 640, 448
VOTIVE_W, VOTIVE_H, VOTIVE_FLOOR = 1232, 576, 416
WATCH_W, WATCH_H, WATCH_FLOOR = 1440, 576, 432
TALLY_W, TALLY_H, TALLY_FLOOR = 1968, 592, 448
WHEEL_W, WHEEL_H, WHEEL_FLOOR = 1856, 640, 512
RELIQUARY_W, RELIQUARY_H, RELIQUARY_FLOOR = 1728, 608, 464
ROYAL_W, ROYAL_H, ROYAL_FLOOR = 1536, 576, 432
#: The king's gaol: an interior off the tally vault, its door before both seals.
GAOL_W, GAOL_H, GAOL_FLOOR = 1024, 480, 416
#: The bars of Bob's cell (west face) and the door in the tally vault.
GAOL_BARS_X, TALLY_GAOL_DOOR_X = 736, 80
#: Bob waits by his cot, and comes to the bars when Scout is past this x.
GAOL_BOB_COT_X = 900
CHOIR_W, CHOIR_H = 1856, VOTIVE_H
CISTERN_W, CISTERN_H = 1552, 624
CISTERN_SHAFT = (288, 400)
RELIQUARY_CISTERN_SHAFT = (1504, 1616)

BARROW_X, BARROW_Y = MOOR_X + 1200, MOOR_Y + MOOR_H
TALLY_X, TALLY_Y = MOOR_X + 2944, BARROW_Y + BARROW_H
WHEEL_X, WHEEL_Y = TALLY_X + 432, TALLY_Y + TALLY_H

BARROW_SHAFT = (1936, 2048)
TALLY_WHEEL_SHAFT = (592, 704)
TALLY_BARROW_SHAFT = tuple(x + BARROW_X - TALLY_X for x in BARROW_SHAFT)
WHEEL_SHAFT = tuple(x + TALLY_X - WHEEL_X for x in TALLY_WHEEL_SHAFT)

#: The guild's trophy room: an interior through the door on the guild hall's
#: top gallery. It is put over the village, where nothing else is.
GUILD_W, GUILD_H = 1280, 448

#: Each room: where it is in the world (its top left), and its size.
ROOMS_AT = {
    WORKSHOP: ((COUNTRY_X - WORKSHOP_W, UPPER_Y + COUNTRY_FLOOR - WORKSHOP_FLOOR), (GROUNDS_W, GROUNDS_H)),
    **_line(
        COUNTRY_X + LANE_W,
        (WOODS, LOWER_Y, (COUNTRY_W, LOW_H)),
        (MEADOW, UPPER_Y, (MEADOW_W, HILL_H)),
        (LOW_MEADOW, LOWER_Y, (LOW_MEADOW_W, LOW_H)),
        (VILLAGE, UPPER_Y, (COUNTRY_W, HILL_H)),
        (FARM, LOWER_Y, (FARM_W, 896)),
        (FELL, LOWER_Y, (FELL_W, FELL_H)),
    ),
    VIADUCT: ((COUNTRY_X + LANE_W, UPPER_Y - HIGH_WOOD), (COUNTRY_W, HIGH_WOOD + PRECINCT_H)),
    CLEARING: ((CLEARING_X, UPPER_Y), (CLEARING_W, PRECINCT_H)),
    FREIGHT_STORE: ((CLEARING_X + CLEARING_W, UPPER_Y), (FREIGHT_STORE_W, PRECINCT_H)),
    MILLSTREAM: ((VILLAGE_X - COUNTRY_W, DOWNTOWN_Y), (COUNTRY_W, LOW_H)),
    DOWNTOWN: ((VILLAGE_X, DOWNTOWN_Y), (COUNTRY_W, LOW_H)),
    # The moor: the outskirts, east of the fell's top and level with it.
    MOOR: ((MOOR_X, MOOR_Y), (MOOR_W, MOOR_H)),
    BARROW: ((BARROW_X, BARROW_Y), (BARROW_W, BARROW_H)),
    CAIRNFIELD: ((MOOR_X + MOOR_W, MOOR_Y), (CAIRNFIELD_W, MOOR_H)),
    SIDING: ((MOOR_X + MOOR_W + CAIRNFIELD_W, LOWER_Y), (SIDING_W, LOW_H)),
    EAST_PASS: ((MOOR_X + MOOR_W + CAIRNFIELD_W + SIDING_W, LOWER_Y), (1024, LOW_H)),
    VOTIVE: ((BARROW_X + BARROW_W, BARROW_Y + BARROW_FLOOR - VOTIVE_FLOOR), (VOTIVE_W, VOTIVE_H)),
    WATCH_CRYPT: ((TALLY_X - WATCH_W, TALLY_Y + TALLY_FLOOR - WATCH_FLOOR), (WATCH_W, WATCH_H)),
    TALLY_VAULT: ((TALLY_X, TALLY_Y), (TALLY_W, TALLY_H)),
    WHEELWORKS: ((WHEEL_X, WHEEL_Y), (WHEEL_W, WHEEL_H)),
    RELIQUARY: ((WHEEL_X + WHEEL_W, WHEEL_Y + WHEEL_FLOOR - RELIQUARY_FLOOR), (RELIQUARY_W, RELIQUARY_H)),
    ROYAL_TOMB: ((TALLY_X + TALLY_W, TALLY_Y + TALLY_FLOOR - ROYAL_FLOOR), (ROYAL_W, ROYAL_H)),
    # An interior: east of the country houses' rows, apart from the map.
    GAOL: ((17520, 512), (GAOL_W, GAOL_H)),
    CHOIR: ((BARROW_X + BARROW_W + VOTIVE_W, BARROW_Y + BARROW_FLOOR - VOTIVE_FLOOR),
            (CHOIR_W, CHOIR_H)),
    CISTERN: ((TALLY_X + TALLY_W + ROYAL_W, TALLY_Y + TALLY_FLOOR - ROYAL_FLOOR), (CISTERN_W, CISTERN_H)),
    HALL_TOMB: ((1792, 0), (ROYAL_W, ROYAL_H)),
    HALL_SLUG: ((17008, 0), (CAVERN_W, 576)),
    MOUNTAIN_ASCENT: ((-2400, 1344), (2080, 1024)),
    MOUNTAIN_PASS: ((-4448, 1024), (2048, 640)),
    MOUNTAIN_SHELTER: ((-3904, 1664), (1152, 480)),
    MOUNTAIN_DESCENT: ((-7136, 1072), (2688, 1008)),
    BRACKENFORD: ((-9824, 1536), (2688, 544)),
    OLD_WATCH: ((-11424, 1536), (1600, 544)),
    SLATEPINE: ((-13600, 1536), (2176, 544)),
    SLATEWATER: ((-15648, 1536), (2048, 544)),
    SPILLWAY: ((-17568, 1536), (1920, 544)),
    ADIT: ((-15744, 2176), (1632, 640)),
    RESERVOIR: ((-17280, 2176), (1536, 640)),
    REEDWATER: ((-19680, 1536), (2112, 640)),
    REED_FERRY: ((-21472, 1536), (1792, 640)),
    REED_CHAPEL: ((-20736, 2240), (1408, 576)),
    REED_UNDERCROFT: ((-22144, 2240), (1408, 576)),
    **far_west.ROOMS_AT,
    # The dragon's cave: under the west half of Brackenford. Its roof is 96 px
    # below the village's floor slab, and its floor is 224 px under the street.
    DRAGON_CAVE: ((-9872, 2176), (1792, 704)),
    # The guild's trophy room: over the village's east half.
    GUILD: ((8528, 1536), (GUILD_W, GUILD_H)),
    # The salt run connects the workshop cliff to the hollow oak.
    FALLS: ((-1024, LOWER_Y + LOW_H), (1664, 1152)),
    UPPER_RIVER: ((640, RIVER_Y), (7200, 512)),
    MILL_RACE: ((7840, RIVER_Y), (7360, 512)),
    LOWER_RIVER: ((15200, RIVER_Y), (5440, 512)),
    SALT_ADIT: ((COUNTRY_X - ADIT_W, LOWER_Y + LOW_H), (ADIT_W, LOW_H)),
    SALT_RUN: ((SALT_RUN_X, LOWER_Y + LOW_H), (SALT_RUN_W, LOW_H)),
    SALT_CAVERN: ((SALT_RUN_X + SALT_RUN_W, LOWER_Y + LOW_H), (CAVERN_W, LOW_H)),
    SALT_ROOTS: ((SALT_RUN_X + SALT_RUN_W + CAVERN_W, LOWER_Y + LOW_H), (ROOTS_W, LOW_H)),
    # Under the meadow's low road.
    IRON_MINE: ((MEADOW_X + 1952, LOWER_Y + LOW_H), (2016, LOW_H)),
    # The town under the gate stack (not level 1).
    MARKET: ((GATE_STACK_WEST - MARKET_W, STREET_WORLD_Y - 608), (MARKET_W, 768)),
    UNDER_TOWN: ((GATE_STACK_WEST - MARKET_W, 896), (1600, 640)),
}

#: The highest step up that a required way may ask (one jump rises ~88).
MAX_STEP = 64


def check_reach(rid, floors):
    """Refuse a required way whose step up is more than `MAX_STEP`.

    `floors` is the required way, in order: the top of each surface the
    player stands on to go on."""
    for (a_name, a), (b_name, b) in zip(floors, floors[1:]):
        if a - b > MAX_STEP:
            raise SystemExit(f"{rid}: from {a_name} ({a}) up to {b_name} ({b}) is {a - b} px, more than one jump")


def open_edge(zone, name, x, floor, to_room, to_zone):
    """Continue an outdoor path up to the sky."""
    return edge(zone, name, x, floor, to_room, to_zone, h=floor)


def edge(zone, name, x, floor, to_room, to_zone, h=96):
    return entity("LoadingZone", x, floor - h, 16, h, id=zone, name=name, activation="EdgeExit",
                  target_room=to_room, target_zone=to_zone, bidirectional=True)


#: The steepest a path may climb (about 23°): a walker stands on 50°, but a
#: path is walked, not scrambled, and steeper pitches (28°, 30°) snagged a
#: walker on the corner where the slope meets the block at its top.
MAX_SLOPE = 0.42
#: Each slope runs on flat this far over the block top at each end, so a
#: body crossing the join stands exactly at the block's height.
SLOPE_STUB = 32


def slope(name, x0, y0, x1, y1):
    """A path that climbs or falls: the top of the ground from (x0, y0) to
    (x1, y1), west to east, drawn as the hill it is (the earth under it is
    filled). Each end meets the flat top of a block, where a walker, and the
    navigation graph, steps on and off it; the line goes on `SLOPE_STUB` along
    each block top."""
    if x1 <= x0 or abs(y1 - y0) > MAX_SLOPE * (x1 - x0):
        raise SystemExit(f"{name}: ({x0},{y0}) to ({x1},{y1}) is steeper than {MAX_SLOPE} or not west to east")
    # The blocks a slope joins are IntGrid cells, so their ends are on the
    # 16 px grid. An end off it leaves a block corner standing out of the
    # slope (2992..3424 under a line from 3418): a step a climber walks into.
    if any(v % 16 for v in (x0, y0, x1, y1)):
        raise SystemExit(f"{name}: ({x0},{y0}) to ({x1},{y1}) has an end off the 16 px grid")
    points = f"{x0 - SLOPE_STUB},{y0}; {x0},{y0}; {x1},{y1}; {x1 + SLOPE_STUB},{y1}"
    return entity("SurfaceChain", x0, min(y0, y1) - 16, 16, 16, name=name, points=points, fill=True)


def hill_walls(w, west, east):
    """The side walls of a hill room over the floor each side's edge stands
    on (the ground under each floor is the room's)."""
    return [solid(f"{side}_wall", x, 0, WALL, floor - 96)
            for side, x, floor in (("west", 0, west), ("east", w - WALL, east))]


def mark(name, x, y):
    return entity("DebugLabel", x, y, 1, 1, name=name, text="")


def _residents_with_a_day():
    """The characters that `npc_lives.ron` gives a routine."""
    text = (HERE.parents[3] / "ambition_content/assets/data/npc_lives.ron").read_text()
    lives = text[text.index("\n    lives: {"):]
    return set(re.findall(r'\n        "([a-z_0-9]+)": \(\n            domain', lives))


RESIDENTS = _residents_with_a_day()


def npc(character, dialogue, prompt, x, floor, brain=None, w=32, h=48, present_when=None):
    if brain in ("stand_still", "turn_to_visitors") and character in RESIDENTS:
        raise SystemExit(f"{character} has a day in npc_lives.ron: a brain that stands still never gets there")
    fields = dict(character_id=character, prompt=prompt, dialogue_id=dialogue)
    if brain:
        fields["brain_override"] = brain
    if present_when:
        fields["present_when"] = present_when
    return entity("NpcSpawn", x - w // 2, floor - h, w, h, **fields)


def raider(rid, n, x, floor, character="npc_lab_raider"):
    return entity("EnemySpawn", x - 16, floor - 48, 32, 48, name=f"{rid}_raider_{n}", brain="medium_striker",
                  character_id=character, respawn="OnRoomReenter")


def slug(rid, n, x, floor):
    """Vermin of the drains. They do not fight."""
    return entity("EnemySpawn", x - 24, floor - 22, 48, 22, name=f"{rid}_slug_{n}", brain="puppy_slug",
                  character_id="npc_puppy_slug", disposition="Peaceful", respawn="OnRoomReenter")


def hen(rid, n, x, floor, dialogue="hobford_hen", present_when=None):
    """A hen of the farm. She walks about and pays the player no mind."""
    return npc("farm_hen", dialogue, "Look at the hen", x, floor, brain="townsfolk_roam", w=32, h=44, present_when=present_when)


def sheep(x, floor):
    """A sheep of the shepherd's flock. It grazes a long while and ambles
    slowly to another place it can walk to; it cannot jump a wall."""
    return npc("npc_fell_sheep", "hobford_sheep", "Look at the sheep", x, floor, w=56, h=34)


def walls(w, floor_h, *, west=(), east=(), top=0):
    """The side walls of an open-air room, each with a 96-high opening above
    each floor in `west` and `east` (the edges go in the openings)."""
    out = []
    for side, x, opens in (("west", 0, west), ("east", w - WALL, east)):
        y = top
        for n, floor in enumerate(sorted(opens)):
            if floor - 96 > y:
                out.append(solid(f"{side}_wall_{n}", x, y, WALL, floor - 96 - y))
            y = floor + 16
        if floor_h > y:
            out.append(solid(f"{side}_wall_end", x, y, WALL, floor_h - y))
    return out


#: What level 1 withholds from a player's kit (`RoomMetadata::withheld_verbs`):
#: everything past run, one jump, drop through and the strike. Pogo is held
#: back too; the level teaches the plain strike first. The shot (`ranged`) is
#: held back: level 1 is melee only.
SMALL_KIT_WITHHELD = (
    "double_jump wall_jump wall_cling wall_climb ledge_grab dash double_dash dodge "
    "fly fly_toggle glide blink precision_blink blink_through_soft_walls "
    "blink_through_hard_walls directional_special shield grab morph ranged"
)
KIT = f'\n    withheld_verbs: "{SMALL_KIT_WITHHELD}",'


#: Jon, 2026-12-22: "The goblins should only be in the far east camp, that's
#: it." (The workshop's raid and the camp's fight bring theirs by encounter.)
GOBLINS = ("npc_goblin_", "npc_lab_raider", "npc_raid_brute")


#: How far over Scout the camera looks in the rooms whose road is their floor.
#: Without it a third of the picture is the soil under the road. A room with
#: play under its road (the gorge, the river) keeps the plain camera.
STREET_LIFT = 56
STREETS = {VILLAGE, DOWNTOWN, FARM, WOODS, LOW_MEADOW, FREIGHT_STORE, MILLSTREAM, MOOR, CAIRNFIELD, SIDING, EAST_PASS}


#: Rooms where a bare ledge stands on posts of its own.
POSTED = {"fantasy_slatewater_spillway", "fantasy_slatewater_reservoir", "fantasy_reedwater", "fantasy_reed_undercroft",
          "fantasy_reed_chapel", "fantasy_mountain_pass",
          "intro_gate_clearing", "intro_salt_run", "hobford_iron_mine"}


def room(rid, entities, **kw):
    """The kit's `room`, with something under each ledge that hangs from
    nothing: stone corbels in the barrows, posts in `POSTED`."""
    if kw.get("biome") == "barrow_vault":
        entities = held(entities, "stone")
    elif rid in POSTED:
        entities = posted(entities)
    return kit_room(rid, entities, **kw)


def build(rid, entities, title, music, *, look=COUNTRY_LOOK, bg=COUNTRY_BG, dangerous=False, extra="", air_jump=False):
    """A room of level 1: it withholds the large kit."""
    goblins = [name for name in GOBLINS if any(name in str(e) for e in entities)]
    if goblins and rid != SIDING:
        raise SystemExit(f"{rid}: {goblins}: the valley's goblins are all at the eastern camp ({SIDING})")
    at, size = ROOMS_AT[rid]
    kit = KIT.replace("double_jump ", "") if air_jump else KIT
    return rid, room(rid, entities, at=at, size=size, biome=look, music=music, bg=bg, title=title,
                     generator=GENERATOR, dangerous=dangerous, extra=kit + extra,
                     view_lift=STREET_LIFT if rid in STREETS else 0)


def undertown(rid, entities, title, *, dangerous=False, extra=""):
    """A room of the town under the gate stack: the cave biome, drawn behind
    with the under-town backdrop. The town is past level 1, so it keeps the
    whole kit."""
    at, size = ROOMS_AT[rid]
    text = room(rid, entities, at=at, size=size, biome="cave", music=LAB_MUSIC, bg=BG, title=title,
                generator=GENERATOR, dangerous=dangerous, extra=extra)
    return rid, text.replace('parallax_theme: "cave"', 'parallax_theme: "undertown"')


# ------------------------------------------------------------ the workshop

#: The charging cart Scout wakes on (`the_cart_of_the_wake_room` measures
#: it): its bed, and the ramp let down from its back end. It stands beside
#: the Creator, so the first view holds Scout waking and him at his bench.
CART_BED = (720, 896, BARN_TOP + 294)
CART_RAMP_FOOT = 998
#: Up to the loft at the west end: a crate (48), then the loft boards (64
#: more). The gauge is at the far end of the boards.
LOFT_CRATE = (380, 460, WORKSHOP_FLOOR - 48)
LOFT = (112, 364, WORKSHOP_FLOOR - 112)
#: The Creator, and his bench between him and the barn door.
CREATOR_X = 748
BENCH = (1100, 1220, WORKSHOP_FLOOR - 48)
#: The barn door, and the yard outside it. The raiders come up the yard, out
#: of shot while Scout is in the barn (its camera zone ends at the door), and
#: walk in at the door when it breaks: the camera already holds the door.
BARN_DOOR_X = 1320
DOOR_H = 112
RAID = "intro_workshop_raid"
#: Where Alice stands in the morning, between the cart and the bench. She
#: walks up from the Plough to it (`intro_wake`) and home when her visit
#: ends (`actor.travel_to`).
ALICE_VISIT_X = 1072


#: The ridge over the barn, west to east (x0, x1, top): the mountain path
#: comes down it to the barn's roof, which ends at its eave (`ROOF_EAVE`). East
#: of it the yard is open to the sky, and stones (name, x0, x1, top) cross to
#: the lane's roadhead. One jump crosses each gap; each is wide enough to fall
#: through, past the waterfall into the yard.
ROOF_EAVE, BARN_ROOF = 1360, 624
RIDGE = [(0, 416, 384), (416, 576, 448), (576, 784, 496), (784, 976, 560), (976, ROOF_EAVE, BARN_ROOF)]
EAVE_STONES = [("eave_stone", 1472, 1600, 640), ("yard_stone", 1712, 1920, 656)]


def workshop_ridge(rid, w):
    """The ridge, the roof and the stones over the yard."""
    check_reach(rid, [(f"ridge {x}", top) for x, _, top in RIDGE] + [(name, top) for name, _, _, top in EAVE_STONES])
    check_reach(rid, [(name, top) for name, _, _, top in EAVE_STONES[::-1]] + [(f"ridge {x}", top) for x, _, top in RIDGE[::-1]])
    return [
        *[solid(f"ridge_{n}", x0, top, x1 - x0, BARN_TOP - top) for n, (x0, x1, top) in enumerate(RIDGE)],
        object_art("fantasy_workshop_roof", 952, BARN_TOP, 424, 240, name="the workshop roof"),
        *[part for name, a, b, top in EAVE_STONES
          for part in (ledge(name, a, top, b - a),
                       object_art("fantasy_flagstone_ledge", a, top + round((b - a) * 26 / 146), b - a,
                                  round((b - a) * 26 / 146), name=f"{name} rock"))],
        open_edge("ridge_to_ascent", "up the mountain path", 0, RIDGE[0][2], MOUNTAIN_ASCENT, "ascent_to_ridge"),
        *stake_board("ridge_waymark", 240, RIDGE[0][2], "HIGH PASS", "KEEP TO THE STONE ROAD"),
        *stake_board("ridge_workshop_overlook", 880, RIDGE[3][2], "GARRETT'S WORKSHOP BELOW", "BRACKENFORD UP THE RIDGE"),
        sheep(680, RIDGE[2][2]),
        *grass("ridge_road", ((90, RIDGE[0][2]), (620, RIDGE[2][2]))),
        # From the roof the view looks down toward the yard the drop leads to.
        entity("CameraZone", 976, 0, w + BANK_TOP - 976, BARN_TOP, id="workshop_roof_view", name="above the workshop",
               mode="Default", priority=1, selection="blend_x", blend_width=384.0, target_offset_y=90),
    ]


def barn_walk(key, x, floor, w):
    """A framed walk (`country_houses`) on the barn's floor, `BARN_TOP` under
    a house's."""
    return [re.sub(r"px: \[(-?\d+), (-?\d+)\]", lambda at: f"px: [{at[1]}, {int(at[2]) + BARN_TOP}]", part)
            for part in framed_walk(key, x, floor - BARN_TOP, w)]


def look_zone(name, x0, y0, x1, y1, terrain, **fields):
    """The ground from (x0, y0) to (x1, y1) takes the look of `terrain`."""
    return entity("LookZone", x0, y0, x1 - x0, y1 - y0, name=name, terrain=terrain, **fields)


def placed(parts, dx, dy):
    """`parts`, authored from an origin of their own, at (dx, dy) in the room."""
    return [re.sub(r"px: \[(-?\d+), (-?\d+)\]", lambda at: f"px: [{int(at[1]) + dx}, {int(at[2]) + dy}]", part)
            for part in parts]


def workshop():
    """THE WORKSHOP and its grounds: the barn and its yard, the ridge over
    them (`workshop_ridge`), the lane east of the yard and the cliff down to
    the valley (`lane`), and the mine's gallery under the hill
    (`mine_gallery`). Garrett's barn outside Hobford: the loft, the practice
    floor, the charging cart, his bench, the barred barn door, and the yard
    outside. In the morning Alice visits about the survey. In the evening
    Garrett writes at his desk. The raid comes at first light, after Scout
    rests (`intro_raid_ready`, set by the nightfall scene); the room's line
    starts it then. The goblins come up the yard and break the door's bar.
    The yard is open at all times: Scout can go out before the raid."""
    rid = WORKSHOP
    w, h, g, top = WORKSHOP_W, YARD_BOTTOM, WORKSHOP_FLOOR, BARN_TOP
    x0, x1, bed = CART_BED
    check_reach(rid, [("floor", g), ("crate", LOFT_CRATE[2]), ("loft", LOFT[2]),
                      ("floor", g), ("bench", BENCH[2]), ("floor", g)])
    front = BARN_DOOR_X + 24
    e = [
        # The barn: its roof ends at its front wall; the yard is open.
        solid("roof", 0, top, front, 32),
        solid("west_wall", 0, top + 32, WALL, g - top - 32),
        solid("barn_front", BARN_DOOR_X, top + 32, 24, g - DOOR_H - top - 32),
        # The barn is boards, and has its own music; the rest of the room is
        # the hill it stands on, over the mine's gallery.
        look_zone("the barn", 0, top, front, h, WORKSHOP_LOOK, bare=True, music_track=WORKSHOP_MUSIC),
        solid("floor", 0, g, w + BANK_TOP, GROUNDS_H - LOW_H + LOW_FLOOR - GALLERY_H - g),
        # The cart: its bed is a platform that stands still (`speed: 0`; a
        # moving platform with no speed moves), and its back end is let down
        # as a ramp to the floor.
        entity("MovingPlatform", x0, bed, x1 - x0, 12, id="intro_cart", name="the charging cart", speed=0.0,
               visual="intro_cart", one_way=True),
        entity("MovingPlatform", x1, bed + 4, 7, 54, id="intro_cart_ramp_step_01", name="Cart ramp step 1", speed=0.0,
               visual="intro_cart_ramp", one_way=True),
        entity("SurfaceChain", x1, bed - 16, 16, 16, name="Cart ramp", points=f"{x1},{bed}; {CART_RAMP_FOOT},{g}",
               visual="none"),
        entity("PlayerStart", x0 + 74, top + 248, 28, 46, name="wake_room_spawn"),
        # The hub's door comes out here (one way: nothing leads back).
        entity("LoadingZone", x0 + 64, top + 198, 48, 96, id="wake_room_arrival", name="wake room arrival", activation="Door",
               presentation="SceneArt"),
        house_prop("workshop_assembly_plan", x0 + 10, top + 182, 140, 88, name="Scout assembly drawing", structure=True),
        sign("intro_training_landing", (LOFT_CRATE[0] + LOFT_CRATE[1]) // 2, LOFT_CRATE[2] - 12, "▼", 24),
        solid("loft_crate", LOFT_CRATE[0], LOFT_CRATE[2], LOFT_CRATE[1] - LOFT_CRATE[0], g - LOFT_CRATE[2]),
        *barn_walk("parts_loft", LOFT[0], LOFT[2], LOFT[1] - LOFT[0]),
        # On the loft: the torque gauge he sends Scout for, at the far end of
        # the boards, and an oil can by the crate.
        entity("PickupSpawn", 148, LOFT[2] - 28, 24, 24, name="the torque gauge", kind="flag:intro_torque_gauge_found"),
        entity("PickupSpawn", 328, LOFT[2] - 28, 24, 24, name="a can of oil", kind="health:2"),
        breakable_prop("workshop_loft_pot", "ceramic_wide_bowl", 272, LOFT[2], 44, 26,
                       respawn="OnRoomReload"),
        entity("ShrineSpawn", 48, g - 76, 160, 76, id="workshop_recharge", name="Workshop charger",
               after_rest="intro_charger", prompt="Charge", alternate_prompt="Charge / turn in",
               prompt_when="world.flag_set intro_wake_seen and world.flag_set alice_met_scout and not world.flag_set intro_rest_requested"),
        house_prop("workshop_charge_station", 123, g, 180, 96, name="charger_dock", structure=True),
        mark("charger_cradle", 58, g - 24),
        house_prop("workshop_dye_press", 354, g, 72, 72, name="dye_press", structure=True),
        entity("Switch", 318, g - 72, 72, 72, id="workshop_dye", name="Dye press", prop="dye_press",
               prompt="Dye a bow", dialogue_id="workshop_dye"),
        *slate("workshop_sign_charger", 68, g - 95, "CHARGER", 96),
        npc("npc_creator", "creator_intro", "Talk to Garrett", CREATOR_X, bed),
        mark("alice_visit", ALICE_VISIT_X, g - 24),
        mark("intro_writing_station", 1012, g - 24),
        house_prop("workshop_manuscript_desk", 1008, g, 68, 74, name="Garrett's writing desk", structure=True),
        house_prop("port_tavern_stool", 991, g, 26, 19, id="garrett_seat", name="Garrett's seat", structure=True),
        house_prop("port_tavern_stool", ALICE_VISIT_X - 5, g, 26, 19, id="alice_seat", name="Alice's seat", structure=True),
        mark("intro_practice_station", CREATOR_X, bed - 24),
        entity("EnemySpawn", 563, g - 56, 34, 56, name="workshop_practice_bag",
               brain="sandbag_infinite", character_id="practice_sandbag", respawn="InPlace(1.5)"),
        breakable_prop("workshop_practice_jar", "ceramic_green_stoneware_jar", 210, LOFT[2], 35, 44,
                       respawn="OnRoomReload"),
        mark("intro_bench_station", 1060, g - 32),
        # Where the raiders form up when the door is down: on the floor
        # between Scout and the doorway, the first at the door and the rest
        # toward the bench (`actor.form_up` with negative spacing). A mark
        # in the air over the bench would stand them on its board.
        mark("intro_raider_station", BARN_DOOR_X - 30, g - 32),
        mark("intro_brute_throw", 1270, g - 32),
        # Where the raider who breaks the door stands to throw: in the yard,
        # with a clear arc over the floor to the barn door. The raiders carry
        # their charges (their character's `goods`); none lie on the floor.
        mark("intro_breach_throw", 1420, g - 32),
        mark("intro_dennis_impact", 1056, g - 35),
        mark("intro_barn_door_aim", BARN_DOOR_X + 12, g - 56),
        mark("intro_brute_departure", 1804, g - 35),
        # Where the raid's escort leaves the scene: a zone that leads nowhere,
        # down the lane and out of the yard's view.
        entity("LoadingZone", 2700, g - 96, 48, 96, id="way_out_raiders", name="the raiders' way out", activation="Door",
               presentation="SceneArt"),
        # The bench top is a board on trestles: bodies go under it, so it
        # stands between the Creator and the door without barring the way.
        *barn_walk("bench", 1088, BENCH[2], 144),
        # The case is the story's while it lies in the workshop: no hand
        # takes it here but the brute's errand, between scenes and across a
        # reload. Carried away, any hand takes it.
        entity("GroundItem", 1140, BENCH[2] - 20, 28, 20, id="intro_bench_case",
               name="Garrett's case", held_item="creator_case", errand_only_where_placed=True),
        # The raid: its trigger is in the roof, where no body goes, so only
        # the room's line starts it (`while_live`, when the story calls it).
        entity("EncounterTrigger", 64, top, 32, 32, id=RAID, name=f"{RAID}_trigger"),
        object_art("fantasy_workshop_barn_jamb", BARN_DOOR_X - 20, g, 64, 128),
        # Garrett fits the timber bar for the night. A blast breaks the door.
        entity("BreakablePlatform", BARN_DOOR_X, g - DOOR_H, 24, DOOR_H,
               id="intro_barn_door", name="the barn door", look="fantasy_workshop_barn_door",
               collision="Solid", trigger="OnHit", blast_only=True, max_hp=1.0, material="wood",
               respawn="Persistent", present_when="world.flag_set intro_door_barred"),
        # Inside the barn the camera stops at the barn's front wall, so the
        # yard is out of shot until Scout goes out into it: the raiders come
        # up the yard unseen and are first seen in the doorway.
        entity("CameraZone", 0, top, front, h - top, id="intro_barn_camera", name="the barn", mode="Default",
               clamp_mode="zone_bounds", priority=1),
        # At the doorway the barn's camera hands over to the yard's in a
        # blend, so stepping out does not jump the view. The yard's view shows
        # the hill to `h` and not the deep rock over the mine.
        entity("CameraZone", w // 2, top, w // 2 + BANK_TOP, h - top, id="intro_barn_doorway_camera", name="the barn doorway",
               mode="Default", priority=2, selection="blend_x", blend_width=384.0,
               **{f"{kind}{key}": value for kind in ("view_bounds", "transition_bounds")
                  for key, value in (("", True), ("_min_x", 0), ("_min_y", 0), ("_max_x", GROUNDS_W), ("_max_y", h))}),
        # His last words, the moment the fight is won, wherever in the barn
        # or the yard Scout is: a fight carries Scout out into the yard, and a
        # strip at the door was already behind him.
        entity("CutsceneTrigger", WALL, top + 32, w - 2 * WALL, g - top - 32, cutscene="creator_final_fragment", after_encounter=RAID),
        # The fence starts behind the outer doorpost.
        entity("Prop", front, g - 80, w - front, 80,
               name="yard fence", kind="hill_yard_rail", draw="Structure", scenery_depth=-6.0),
        *grass("workshop_yard", ((1382, g), (1601, g), (1676, g), (1772, g), (1864, g))),
        # The wall meets the jamb. The floor covers the lower edge.
        entity("Prop", 0, top, front, g - top + 4, name="workshop_rear_wall", kind="workshop_rear_wall",
               draw="Structure", scenery_depth=-1.5),
        *workshop_ridge(rid, w),
        *mine_gallery(),
        *placed(lane(), *LANE_AT),
    ]
    return build(rid, e, "THE WORKSHOP", COUNTRY_MUSIC, dangerous=True, air_jump=True,
                 extra=(spatial_backdrop(rid) +
                        '\n    entry_cutscene: "intro_wake",'
                        f'\n    while_live: "encounter.start encounter:{RAID}",'
                        # The raid runs from the call until the case leaves
                        # or Garrett's last words are seen.
                        '\n    while_live_when: "world.flag_set intro_raiders_coming and not world.flag_set intro_case_in_transit and not world.flag_set intro_creator_fragment_seen",'))


# ------------------------------------------------------------- the lane

# The road passes below the last ledge. The entrance is in the rock
# face under the workshop. The first two landings leave the arch clear.
CLIFF_STEPS = [(BANK_TOP + 96 * n, COUNTRY_FLOOR + 64 * (n + 1)) for n in range(9)]


#: How far up the camera looks on a hilltop (world px, negative is up): the
#: lane, the meadow's top and the clearing's road each have a lookout zone.
LOOKOUT_LIFT = -95


def slate(name, cx, top, text, width):
    """A slate `width` wide (a published `workshop_slate_<width>`) with its
    middle at `cx` and its top at `top`, and its line of chalk on it."""
    return [piece(f"workshop_slate_{width}", cx - width // 2, top, px=4.0, name=f"{name} slate"),
            sign(name, cx, top + 4, text, width - 16)]


def stake_board(name, cx, ground, first, second):
    """A board on stakes with its middle at `cx`, standing on `ground`, and
    its two lines of words on it."""
    return [piece("hill_stake_board", cx - 100, ground - 100, name=name),
            sign(f"{name}_1", cx, ground - 92, first, 180),
            sign(f"{name}_2", cx, ground - 68, second, 180)]


# Each step's top on the 16-unit grid: its one-way cells are painted there,
# and its flagstones are drawn on the cells (568 and 456 drew the stone 8
# under where the body stood).
RIDGE_STEPS = (
    (338, 164, 624), (228, 128, 560), (112, 146, 512),
    (214, 166, 448), (111, 156, 400), (184, 136, 352),
)


def ridge_steps():
    """Set the last ledge 144 units above the takeoff step."""
    e = [object_art("fantasy_ridge_buttress", 0, COUNTRY_FLOOR, 522, COUNTRY_FLOOR - RIDGE_LANDING)]
    for n, (x, width, top) in enumerate(RIDGE_STEPS):
        e += [ledge(f"ridge_step_{n}", x, top, width),
              object_art("fantasy_flagstone_ledge", x, top + 26, width, 26)]
    e += [ledge("ridge_roadhead", 0, RIDGE_LANDING, 146),
          object_art("fantasy_flagstone_ledge", 0, RIDGE_LANDING + 26, 146, 26),
          sign("ridge_air_jump_clue", 253, 303, "JUMP AGAIN AT THE TOP", 208),
          *grass("ridge", ((390, 624), (247, 448), (124, 400), (52, RIDGE_LANDING)))]
    return e


#: The oak on the lane's landing (the meadow's oak art): its x, Bob's survey
#: crates beside it (x, top: 64 over the landing), and its boughs (name, x0
#: and x1 from the oak's x, height over the landing), each a hop up.
LANE_OAK_X = 2148
LANE_CRATES = (2200, VALLEY_FLOOR - 64)
LANE_OAK_BOUGHS = [("lane_oak_low_bough", 84, 196, 128), ("lane_oak_high_bough", -12, 160, 192)]


def smoke(name, x, top):
    """Smoke from a chimney whose middle is `x` and whose top is `top`."""
    return piece("hill_chimney_smoke", x - 14, top - 108, name=f"smoke of {name}")


def shelf(name, x, top, width):
    """Set the grass at the contact line. Leave the underside clear."""
    # Props keep their aspect ratio and sit on the bottom of their box.
    left = x // 16 * 16
    span = (x + width + 15) // 16 * 16 - left
    height = round(span * 48 / 160)
    return [ledge(name, x, top, width),
            object_art("fantasy_turf_shelf", left, top + height - round(span * 5 / 160) - 3,
                       span, height, name=name + " turf")]


def oak_shelves(site, x, floor):
    """Keep the coin route beside the trunk on both roads."""
    return [part for name, left, right, rise in LANE_OAK_BOUGHS
            for part in shelf(name if site == "lane" else f"{site}_{name}", x + left, floor - rise, right - left)]


def hillside(x, floor, width, height):
    """Place rock behind the route. Only the ledges support a body."""
    return object_art("fantasy_fell_bank", x, floor, width, height, name=f"fell at {x}")


def ridge_road(name, x, top, length):
    """Use one continuous grass line across the ridge."""
    return [ledge(name, x, top, length),
            object_art("fantasy_slate_rim", x, top + 56, length, 64, name=name + " rim")]


def lane():
    """The parts of the workshop's grounds east of the yard, from the lane's
    own origin (`LANE_AT`): the cliff, the mine at its foot and the road to
    the woods."""
    rid = "intro_lane"
    w, h, hi, lo = LANE_W, HILL_H, COUNTRY_FLOOR, VALLEY_FLOOR
    ly = lo
    bridge = BANK_TOP + 80  # Walk down to the first step or jump across to the high road.
    check_reach(rid, [("road", lo), *[(f"cliff {x}", y) for x, y in reversed(CLIFF_STEPS)], ("workshop", hi)])
    check_reach(rid, [("landing", ly), ("survey crates", LANE_CRATES[1])] + [(name, ly - up) for name, _, _, up in LANE_OAK_BOUGHS])
    e = [
        *stake_board("lane_pass", 804, hi, "FOREST AHEAD", "HOBFORD BELOW"),
        hillside(340, lo, 1880, 640),
        hillside(1700, lo, w - 1700, 522),
        *ridge_road("viaduct_approach", bridge, hi, w - bridge),
        *stake_board("lane_descent", 1120, hi, "STEPS BELOW", "MINE AND WOODS"),
        open_edge("byway_lane_to_forest", "the forest road", w - WALL, hi, VIADUCT, "viaduct_to_lane"),
        solid("viaduct_west_abutment", w - WALL, hi, WALL, PRECINCT_H - hi),
        # She sets off as Scout wakes, from the top of the lane, and comes in
        # while Garrett and Scout are still talking.
        npc("npc_alice", "alice_plough", "Talk to Alice", 344, hi, brain="stand_still"),
        # They are out of the yard before the raid comes, and Garrett dies here.
        hen(rid, 1, 260, hi, present_when="not world.flag_set intro_raid_ready"),
        hen(rid, 2, 420, hi, present_when="not world.flag_set intro_raid_ready"),
        *ridge_steps(),
        *stake_board("lane_ridge_waymark", 536, hi, "BRACKENFORD", "THE HIGH ROAD"),
        piece("hill_survey_station", 960, 560),
        solid("valley_floor", BANK_TOP, lo, w - BANK_TOP, h - lo),
        *[house_prop("hill_salt_gallery", x, lo, 400, 160, name=f"adit stone {x}", structure=True) for x in (0, 400)],
        house_prop("hill_salt_mouth", BANK_TOP - 400, lo, 576, 256, structure=True),
        *[entity("LightSource", x - 16, lo - 118, 32, 32, name=f"mine approach {x}", radius=126.,
                 color="#ffb25b", intensity=.8) for x in (93, 293, 493, 693, 893, 1093)],
        sign("lane_mine_board", BANK_TOP + 98, lo - 60, "SALT MINE", 94),
        *[mark(f"salt_mine_rally_{n}", -440 + n * 76, lo - 1) for n in range(5)],
        *[part for n, (x, top) in enumerate(CLIFF_STEPS)
          for part in shelf(f"cliff_step_{n}", x, top, (144, 128, 176, 144, 160, 128, 144, 128, 176)[n])],
        *grass("cliff", [(1250, 736), (1524, 928), (1810, 1120), (1752, lo), (1930, lo)]),
        *stake_board("lane_to_woods", 2780, lo, "HOBFORD", "THROUGH THE WOODS"),
        # The oak at the landing's east end: from Bob's survey crates up its
        # boughs to a seat over the valley, a coin in the fork.
        piece("hill_meadow_oak", LANE_OAK_X, ly - 472, name="the lane oak"),
        object_art("hill_oil_crate", LANE_CRATES[0], ly, 32, 32, name="Bob's survey crate"),
        object_art("hill_battery_crate", LANE_CRATES[0], ly - 32, 32, 32, name="Bob's battery crate"),
        solid("survey_crates", LANE_CRATES[0], LANE_CRATES[1], 32, ly - LANE_CRATES[1]),
        *oak_shelves("lane", LANE_OAK_X, ly),
        entity("PickupSpawn", LANE_OAK_X + 40, ly - LANE_OAK_BOUGHS[-1][3] - 28, 24, 24,
               name="a coin in the fork of the oak", kind="currency:5"),
        edge("lane_to_woodland", "into the woodland", w - WALL, lo, WOODS, "woods_from_lane", h=LOW_FLOOR),
        # The first view outside: on the hilltop the camera looks out, not
        # down. Framed on Scout, the hill's earth filled the lower half and
        # hid the valley, the village and the gate in the background; lifted,
        # the ground is low in the frame and the world is above it.
        entity("CameraZone", 0, 0, BANK_TOP, hi + 16, id="intro_lane_lookout", name="the lookout", mode="Default",
               priority=3, selection="blend_x", blend_width=384.0, target_offset_y=LOOKOUT_LIFT),
    ]
    return e


def mine_gallery():
    """The mine's gallery west of the lane's part of it, under the barn: it
    ends in rock, and a grate over a shaft goes down to the adit."""
    lo, west = GROUNDS_H - LOW_H + LOW_FLOOR, GALLERY_WEST
    a, b = MINE_SHAFT
    return [
        # The mine's own rock, to its mouth.
        look_zone("the mine gallery", 0, lo - GALLERY_H, WORKSHOP_W + BANK_TOP - 16, GROUNDS_H, "cave", bare=True, darkness=56),
        solid("mine_end", 0, lo - GALLERY_H, west, GROUNDS_H - lo + GALLERY_H),
        solid("mine_floor_west", west, lo, a - west, GROUNDS_H - lo),
        solid("mine_floor", b, lo, WORKSHOP_W + BANK_TOP - b, GROUNDS_H - lo),
        *[house_prop("hill_salt_gallery", x, lo, 400, GALLERY_H, name=f"gallery stone {x}", structure=True) for x in (1120, 1520)],
        *[entity("LightSource", x - 16, lo - 118, 32, 32, name=f"mine gallery {x}", radius=126.,
                 color="#ffb25b", intensity=.8) for x in (1213, 1413, 1613, 1813)],
        ledge("gallery_to_adit_grate", a - 16, lo, b - a + 32),
        object_art("fantasy_cave_wet_wall", a - 24, GROUNDS_H, b - a + 48, GROUNDS_H - lo, name="gallery_to_adit_cut"),
        *drop_shaft_steps("gallery_to_adit", MINE_SHAFT, range(lo + 48, GROUNDS_H - 16, 48), GROUNDS_H),
        shaft_exit("gallery_to_adit", "Down to the salt workings", MINE_SHAFT, GROUNDS_H - WALL, SALT_ADIT, "adit_to_gallery"),
        # Between two of the gallery's lanterns.
        *slate("gallery_to_adit_sign", 1513, lo - 78, "DROP TO WORKINGS", 180),
    ]


# ----------------------------------------------------------- the meadow

#: The raised forest (`viaduct`), by the room's own y. The road is at its foot.
RIDGE_ROAD = HIGH_WOOD + COUNTRY_FLOOR
#: The way through the tree tops (name, x0, x1, top): up the old oak on the
#: knoll, then west from crown to crown to the lookout; or east from the oak's
#: high bough over the brook. Each is one jump up or across from the one before.
RIDGE_CROWNS = [
    ("old_oak_stub", 608, 736, 1072), ("old_oak_low", 784, 928, 1008), ("old_oak_fork", 640, 768, 944),
    ("old_oak_high", 800, 960, 880), ("oak_crown", 640, 768, 816), ("mast_low", 432, 576, 752),
    ("mast_fork", 624, 752, 688), ("mast_high", 432, 560, 624), ("mast_crown", 608, 736, 560), ("ridge_lookout", 416, 560, 496),
]
RIDGE_EAST = [("windfall", 1040, 1184, 880), ("spread_oak", 1264, 1408, 848)]
RIDGE_KNOLL, RIDGE_BROOK = (448, 1024, RIDGE_ROAD - 48), (1136, 1424, RIDGE_ROAD + 48)
#: The crag over the road (x0, x1, top, the tunnel's roof): the salt mine
#: comes out under the hollow oak on it. Its top is out of one jump's reach
#: from everything a body with one jump can stand on, and its steps down
#: (`CLIFF_DROP`, x0, x1, top) are each more than one jump apart: with one
#: jump the mine's way out is only a way out. A second jump climbs them.
RIDGE_CLIFF = (1600, 2144, 576, RIDGE_ROAD - 160)
CLIFF_DROP = [(2144, 2256, 696), (2224, 2336, 816), (2144, 2256, 936), (2224, 2336, 1056)]
#: The least height one jump does not reach (a jump rises about 88).
ONE_WAY_DROP = 112


def bough(name, x0, x1, top):
    """A windfall lodged in the branches: a mossy log to stand on."""
    span = x1 - x0 + 16
    height = round(span * 126 / 350)
    return [ledge(name, x0, top, x1 - x0),
            object_art("fantasy_forest_fallen_log", x0 - 8, top + round(height * .56), span, height, name=name + " log")]


def viaduct():
    """THE RAISED FOREST on the ridge between the workshop and the meadow.
    The high road goes through at its foot: over a knoll, across a brook on a
    plank deck and through a crag. Over the road the forest goes up: from crown to crown to a
    lookout in the west, and in the east a cliff with the hollow oak on it,
    where the old miners' way comes out."""
    rid = VIADUCT
    w, g = COUNTRY_W, RIDGE_ROAD
    h = HIGH_WOOD + PRECINCT_H
    k0, k1, knoll = RIDGE_KNOLL
    b0, b1, bed = RIDGE_BROOK
    c0, c1, cliff, arch = RIDGE_CLIFF
    crowns = {name: top for name, _, _, top in RIDGE_CROWNS}
    check_reach(rid, [("road", g), ("knoll", knoll), *crowns.items()])
    check_reach(rid, [("old_oak_high", crowns["old_oak_high"]), *[(name, top) for name, _, _, top in RIDGE_EAST]])
    check_reach(rid, [("brook", bed), ("road", g)])
    drops = [cliff, *[top for _, _, top in CLIFF_DROP], g]
    if min(b - a for a, b in zip(drops, drops[1:])) < ONE_WAY_DROP:
        raise SystemExit(f"{rid}: a body with one jump can climb the cliff: {drops}")
    e = [
        # Over the neighbours' own bands the ridge ends in rock.
        solid("ridge_side_west", 0, 0, WALL, HIGH_WOOD),
        solid("ridge_side_east", w - WALL, 0, WALL, HIGH_WOOD),
        solid("ridge_west", 0, g, b0, h - g),
        solid("ridge_knoll", k0, knoll, k1 - k0, g - knoll),
        solid("brook_bed", b0, bed, b1 - b0, h - bed),
        water(f"{rid}_brook", b0, bed - 24, b1 - b0, 24),
        solid("ridge_east", b1, g, w - b1, h - g),
        ledge("ridge_trunk_bridge", b0 - 16, g, b1 - b0 + 32),
        object_art("fantasy_cave_wet_wall", b0, bed, b1 - b0, bed - g, name="ridge_brook_cut"),
        edge("viaduct_to_lane", "west to the workshop", 0, g, WORKSHOP, "byway_lane_to_forest", h=COUNTRY_FLOOR),
        edge("viaduct_to_meadow", "east to the gate", w - WALL, g, MEADOW, "byway_meadow_to_forest", h=COUNTRY_FLOOR),
        # The trees the crowns' way goes through, behind the walk.
        object_art("fantasy_forest_beech", 130, g, 860, 790, name="the mast beech"),
        object_art("fantasy_forest_old_oak", 440, knoll, 690, 573, name="the old oak"),
        object_art("fantasy_forest_leaning_oak", 20, g, 640, 422, name="the leaning oak"),
        object_art("fantasy_forest_beech", 860, g, 470, 431, name="the brook beech"),
        object_art("fantasy_forest_spreading_oak", 980, g, 720, 466, name="the spreading oak"),
        # The crag: the road goes through it in a tunnel.
        solid("ridge_cliff", c0, cliff, c1 - c0, arch - cliff),
        object_art("fantasy_forest_crag", c0 - 16, g, c1 - c0 + 32, g - cliff, name="the crag"),
        piece("hill_woods_hollow_oak", c0 + 8, cliff - 492, name="the hollow oak"),
        entity("LoadingZone", c0 + 208, cliff - 96, 48, 96, id="ridge_to_salt_run", name="Down to the salt mine",
               activation="Door", target_room=SALT_ROOTS, target_zone="salt_run_to_ridge",
               bidirectional=True, presentation="SceneArt"),
        *[part for n, (x0, x1, top) in enumerate(CLIFF_DROP) for part in shelf(f"cliff_drop_{n}", x0, top, x1 - x0)],
        *[part for name, x0, x1, top in (*RIDGE_CROWNS, *RIDGE_EAST) for part in bough(name, x0, x1, top)],
        object_art("fantasy_forest_stump", 1460, g, 84, 77),
        *[object_art("fantasy_forest_ferns", x, y, 168, 66, name=f"ferns {x}")
          for x, y in ((250, g), (470, knoll), (1900, cliff), (2190, g))],
        object_art("fantasy_forest_fungi", 1690, g, 90, 37),
        object_art("fantasy_forest_mixed_understory", 860, knoll, 160, 62),
        enemy("ridge_crown_spider", "giant_spider", 1336, RIDGE_EAST[-1][3], 58, 45),
        entity("PickupSpawn", 1384, RIDGE_EAST[-1][3] - 28, 24, 24, name="a coin in the spreading oak", kind="currency:5"),
        entity("ChestSpawn", 98, crowns["ridge_lookout"] - 58, 76, 58, name="the lookout's cache", reward="currency:15"),
        *stake_board("ridge_distance", 250, g, "WORKSHOP WEST", "GATE EAST"),
        *grass("ridge_verge", [(396, g), (1080, g), (1560, g), (2060, cliff), (2330, g)]),
        start(rid, 120, g),
    ]
    return build(rid, e, "PINE RIDGE", COUNTRY_MUSIC, look=WOODS_LOOK, dangerous=True, extra=spatial_backdrop(rid))


def meadow():
    """The public road runs below the raised approach to the gate."""
    rid = MEADOW
    w, h, hi, lo = MEADOW_W, HILL_H, COUNTRY_FLOOR, VALLEY_FLOOR
    approaches = [(320 + 224 * n, lo - 64 * (n + 1)) for n in range(9)]
    check_reach(rid, [("road", lo), *[("gate approach", y) for _, y in approaches], ("gate road", hi)])
    terrace_x, terrace_y = approaches[4]
    e = [
        solid("gate_road_lip", w - WALL, hi, WALL, PRECINCT_H - hi),
        solid("meadow_road", 0, lo, IRON_SHAFT[0], h - lo),
        solid("meadow_road_east", IRON_SHAFT[1], lo, w - IRON_SHAFT[1], h - lo),
        ledge("iron_mine_grate", IRON_SHAFT[0] - 16, lo, IRON_SHAFT[1] - IRON_SHAFT[0] + 32),
        object_art("fantasy_cave_granite_wall", IRON_SHAFT[0] - 24, h, IRON_SHAFT[1] - IRON_SHAFT[0] + 48, h - lo, name="iron_mine_cut"),
        *drop_shaft_steps("meadow_to_iron_mine", IRON_SHAFT, range(lo + 48, h - 16, 48), h),
        shaft_exit("meadow_to_iron_mine", "Down to the old iron mine", IRON_SHAFT, h - WALL, IRON_MINE, "iron_mine_to_meadow"),
        *stake_board("iron_mine_sign", IRON_SHAFT[1] + 116, lo, "OLD IRON MINE", "DROP THROUGH"),
        edge("meadow_from_woods", "into the woodland", 0, lo, WOODS, "woods_to_meadow", h=LOW_FLOOR),
        solid("viaduct_east_abutment", 0, hi, WALL, PRECINCT_H - hi),
        open_edge("byway_meadow_to_forest", "the forest road", 0, hi, VIADUCT, "viaduct_to_meadow"),
        # Leave the last step open to the sky so a jump can land on it.
        hillside(760, lo, 944, 530),
        hillside(1650, lo, 1320, 640),
        # The rock that carries the bothy. The road goes past its foot.
        object_art("fantasy_forest_crag", terrace_x - 34, lo, 308, lo - terrace_y, name="the bothy's crag"),
        *ridge_road("western_meadow_road", 0, hi, 2064),
        *stake_board("meadow_high_road", 546, hi, "FOREST ROAD", "WORKSHOP WEST"),
        edge("meadow_to_lower_meadow", "follow the road to Hobford", w - WALL, lo,
             LOW_MEADOW, "lower_meadow_from_meadow", h=LOW_FLOOR),
        open_edge("meadow_to_clearing", "on to the GA gate", w - WALL, hi, CLEARING, "clearing_from_meadow"),
        *stake_board("meadow_sign_fork", 214, lo, "HOBFORD EAST", "GA GATE ABOVE"),
        *[part for n, (x, y) in enumerate(approaches)
          for part in shelf(f"meadow_approach_{n}", x, y, 240)],
        *ridge_road("upper_meadow_road", 2176, hi, w - 2176),
        *grass("cottage_garden", [(terrace_x+2, terrace_y), (terrace_x+190, terrace_y)]),
        piece("hill_meadow_hut", terrace_x, terrace_y - 196),
        smoke("the bothy", terrace_x + 183, terrace_y - 190),
        front("meadow_bothy", terrace_x + 60, terrace_y),
        npc("npc_companion_dog", "hobford_dog", "Greet the dog", terrace_x + 155, terrace_y,
            brain="companion_dog_roam", w=64, h=64),
        piece("hill_meadow_oak", 700, lo - 472),
        *shelf("meadow_oak_low", 742, lo - 112, 148),
        *shelf("meadow_oak_high", 688, lo - 176, 144),
        entity("ChestSpawn", 720, lo - 234, 76, 58, name="a crow's nest", reward="currency:15"),
        *[sheep(x, lo) for x in (630, 1584, 2040)],
        # Mutton keeps a day (npc_lives.ron shepherd_day): his flock here,
        # Purl's stall, the inn door, his bothy.
        npc("npc_valley_shepherd", "valley_shepherd", "Talk to Mutton", 1720, lo, brain="walks_to_town"),
        entity("DebugLabel", 1690, lo - 1, 1, 1, name="meadow_flock", text=""),
        *grass("meadow_ground", ((242, lo), (570, lo), (920, lo), (1510, lo), (2000, lo), (2720, lo))),
        start(rid, 120, lo),
    ]
    return build(rid, e, "THE MEADOW", COUNTRY_MUSIC, dangerous=True, extra=spatial_backdrop(rid))


#: The pasture oak on the lower meadow: the lane oak's art and its climb
#: (Mutton's feed crate, then the boughs of `LANE_OAK_BOUGHS`).
MEADOW_OAK_X = 1328


def freight_lift(floor, *, upper):
    """Align both landings on the same shaft in the valley."""
    x = 2404
    low, high = "meadow_lift_up", "precinct_lift_down"
    return [
        piece("ga_lift_head" if upper else "ga_lift_shaft", x - 74, floor - (208 if upper else 512), name="freight lift"),
        # The doors are a prop, which slides open.
        object_art("ga_lift_doors", x - 34, floor, 68, 104),
        threshold(high if upper else low, "Lift to the meadow" if upper else "Lift to the freight gate",
                  x, floor, LOW_MEADOW if upper else CLEARING, low if upper else high, "hobford_iron").replace(
            'presentation: "SceneLabel", door_skin: "hobford_iron"', 'presentation: "SceneArt"'),
        *slate("lift_destination", x, floor - 116, "MEADOW" if upper else "GA LIFT", 120),
    ]


#: THE TWO CLIMBS between the lower meadow and the gate's ground (the
#: maintainer's sketch of the valley has one at each end). Each is a hatch in
#: the upper ground: x0, x1 in its upper room.
WEST_HATCH = (304, 464)
YARD_HATCH = (512, 672)
#: The boards of a climb, and the x of each from the hatch's middle
#: (`shaft_steps`; the hoist's art draws them at these places).
CLIMB_TOPS = (448, 384, 320, 256, 192, 128)
CLIMB_OFFSETS = (-112, 16, -112, 16, -112, -48)
#: The hanging walks under the precinct (x of each, 240 wide).
CATWALKS, CATWALK_TOP = (1952, 2288, 2624), 160


def turf(name, x, top, width):
    """The grass and stone of a `shelf`, for a ledge that is already there."""
    return shelf(name, x, top, width)[1]


def hatch(name, title, shaft, floor, h, to_room, to_zone, cut):
    """A way down through the ground: a grate level with the road, a step
    under it and the exit at the bottom."""
    x0, x1 = shaft
    return [
        # The art keeps its shape, so two pieces cover the width of the shaft.
        *[object_art(cut, x, h, x1 - x0 + 32, h - floor, name=f"{name} cut {n}") for n, x in enumerate((x0 - 58, x0 + 26))],
        ledge(f"{name}_grate", x0 - 16, floor, x1 - x0 + 32),
        *drop_shaft_steps(name, shaft, range(floor + 48, h - 16, 48), h),
        shaft_exit(name, title, shaft, h - WALL, to_room, to_zone),
    ]


def lower_meadow():
    """The through road below the gate precinct."""
    w, h, g = LOW_MEADOW_W, LOW_H, LOW_FLOOR
    # The ford has a shallow bed. The stone ridge needs two approach jumps on each side.
    steps = [(432, 128, 48), (560, 144, 112), (704, 128, 64), (1904, 144, 176)]
    check_reach(LOW_MEADOW, [("field", g), ("foot", g-64), ("shelf", g-128), ("crest", g-176)])
    crate = MEADOW_OAK_X + (LANE_CRATES[0] - LANE_OAK_X)
    hoist = tuple(x + CLEARING_W for x in YARD_HATCH)
    middle = sum(WEST_HATCH) // 2
    hoist_x = sum(hoist) // 2
    check_reach(LOW_MEADOW, [("kite landing", g - 288), ("catwalk", CATWALK_TOP), ("hoist", CLIMB_TOPS[4])])
    check_reach(LOW_MEADOW, [("road", g), ("feed crate", g - 64)] + [(name, g - up) for name, _, _, up in LANE_OAK_BOUGHS])
    e = [
        hillside(0, g, 838, 270),
        hillside(1040, g, 1410, 356),
        hillside(2048, g, 848, 198),
        # The precinct is overhead: the underside of its ground, open at the
        # two climbs, and the piers that carry it.
        *[part for n, (x0, x1) in enumerate(((0, WEST_HATCH[0]), (WEST_HATCH[1], hoist[0]), (hoist[1], w)))
          for part in (solid(f"precinct_underside_{n}", x0, 0, x1 - x0, 16),
                       object_art("fantasy_slate_rim", x0, 64, x1 - x0, 64, name=f"precinct underside {n}"))],
        *[piece("ga_pier", x, g - 480, name=f"precinct pier {n}") for n, x in enumerate((1272, 1760, 2176))],
        # The west climb, up into the open meadow by the old stones.
        shaft_exit("lower_meadow_to_clearing", "Up to the gate meadow", WEST_HATCH, 0, CLEARING, "clearing_to_lower_meadow"),
        *[part for n, (step, top) in enumerate(zip(shaft_steps(LOW_MEADOW, "west_climb", WEST_HATCH, g, CLIMB_TOPS), CLIMB_TOPS))
          for part in (step, turf(f"west climb {n}", middle + CLIMB_OFFSETS[n], top, 96))],
        # The east climb: the freight hoist's own boards.
        piece("ga_hoist_load", hoist_x - 52, 0, name="the hoist's load"),
        piece("ga_hoist_frame", hoist_x - 148, 0, name="the freight hoist"),
        shaft_exit("lower_meadow_to_yard", "Up to the freight yard", hoist, 0, FREIGHT_STORE, "yard_to_lower_meadow"),
        *shaft_steps(LOW_MEADOW, "hoist_board", hoist, g, CLIMB_TOPS),
        *slate("hoist_sign", hoist_x, g - 40, "FREIGHT YARD ABOVE", 180),
        # The riggers' way: from the kites, under the precinct, to the hoist.
        *[part for n, x in enumerate(CATWALKS) for part in (
            piece("ga_catwalk", x, CATWALK_TOP - 120, name=f"riggers' walk {n}"),
            ledge(f"riggers_walk_{n}", x, CATWALK_TOP, 240))],
        entity("PickupSpawn", CATWALKS[0] + 108, CATWALK_TOP - 28, 24, 24, name="a rigger's washer", kind="currency:5"),
        entity("ChestSpawn", CATWALKS[1] + 82, CATWALK_TOP - 58, 76, 58, name="the riggers' tea money", reward="currency:15"),
        entity("PickupSpawn", CATWALKS[2] + 108, CATWALK_TOP - 28, 24, 24, name="a dropped shilling", kind="currency:5"),
        solid("west_pasture", 0, g, 864, h - g),
        solid("ford_bed", 864, g + 64, 400, h - g - 64),
        water("meadow_ford", 864, g + 36, 400, 28),
        solid("east_pasture", 1264, g, w - 1264, h - g),
        *shelf("ford_west", 896, g, 80),
        *shelf("ford_middle", 1024, g - 48, 96),
        *shelf("ford_east", 1168, g, 80),
        entity("PickupSpawn", 1060, g - 76, 24, 24, name="a coin on the ford stone", kind="currency:5"),
        entity("NpcSpawn", 1420, g - 18, 36, 18, patrol_radius=90, character_id="river_otter",
               dialogue_id="hobford_otter", prompt="Watch the otter", brain_override="patrol_peaceful"),
        open_edge("lower_meadow_from_meadow", "back to the meadow", 0, g, MEADOW, "meadow_to_lower_meadow"),
        open_edge("lower_meadow_to_hobford", "east into Hobford", w - WALL, g, VILLAGE, "hobford_from_meadow"),
        *freight_lift(g, upper=False),
        *stake_board("lower_meadow_checkpoint", 2600, g, "GA LIFT", "PASS ONLY"),
        piece("hill_survey_station", w - 585, g - 112),
        npc("npc_bob", "bob_survey_meeting", "Talk to Bob", w - 500, g, brain="stand_still"),
        npc("npc_hobford_widdershins", "hobford_widdershins", "Talk to the mayor", w - 370, g,
            brain="keeps_to_its_tasks"),
        *stake_board("lower_meadow_hobford", 180, g, "HOBFORD", "ACROSS THE FORD"),
        npc("npc_authority_soldier_female", "outpost_road_guard", "Talk to the trooper", 2520, g,
            brain="turn_to_visitors", present_when="world.flag_set intro_creator_dead"),
        *[sheep(x, g) for x in (318, 1552)],
        *[part for x, width, height in steps for part in (
            solid(f"field_wall_{x}", x, g - height, width, height),
            object_art("fantasy_flagstone_ledge", x, g - height + 26, width, 26, name=f"field stone {x}"))],
        *shelf("millstone", 1600, g - 64, 112),
        *shelf("upper_millstone", 1752, g - 128, 120),
        *shelf("east_millstone", 2080, g - 128, 112),
        *shelf("footstone", 2200, g - 64, 104),
        *shelf("kite_perch", 1552, g - 240, 116),
        *shelf("kite_landing", 1728, g - 288, 132),
        entity("PickupSpawn", 1784, g - 316, 24, 24, name="the surveyor's tip", kind="currency:12"),
        # The pasture oak, climbed from Mutton's feed crate to a magpie's
        # coin in its fork.
        piece("hill_meadow_oak", MEADOW_OAK_X, g - 472, name="the pasture oak"),
        object_art("hill_oil_crate", crate, g, 32, 32, name="Mutton's feed crate"),
        object_art("hill_battery_crate", crate, g - 32, 32, 32, name="Mutton's salt crate"),
        # A step on the crates' top, not a wall across the through road
        # (residents and travellers walk it between the meadow and Hobford).
        ledge("feed_crates", crate, g - 64, 32),
        *oak_shelves("pasture", MEADOW_OAK_X, g),
        entity("PickupSpawn", MEADOW_OAK_X + 40, g - LANE_OAK_BOUGHS[-1][3] - 28, 24, 24,
               name="a coin a magpie dropped", kind="currency:8"),
        *grass("lower_meadow", [(370,g), (510,g-48), (656,g-112), (735,g-64), (1320,g), (1970,g-176), (2300,g), (2890,g)]),
        start(LOW_MEADOW, 120, g),
    ]
    return build(LOW_MEADOW, e, "LOWER MEADOW", COUNTRY_MUSIC, dangerous=True, extra=spatial_backdrop(LOW_MEADOW))


# ------------------------------------------------------ the gate clearing

#: The boom across the road beside the guard post: too high to jump. The GA
#: opens it: Bob asks for that when he puts Scout on the survey pass.
BARRIER_X = 1240
BARRIER_H = 176
#: The readers by the west barrier: outside, and inside for a traveller who
#: came by the ring while the outpost was shut. Each is a prop
#: (`ga_access_panel`) that a Switch is worked through (field `prop`).
READER, INNER_READER = "hobford_gate_reader", "hobford_gate_reader_inside"
#: What the outer reader takes. Without it, the gatekeeper answers.
CREDENTIAL = "inventory.holds gateauthorization"
#: The outpost is open. Bob, a reader, or a guard who sees the device sets it.
#: It is never cleared, so nothing shuts a body out on either side.
BARRIER_LIFTED = "hobford_barrier_lifted"
#: The camera must frame the dial before the bear enters the room.
BEAR_FALLING = "world.flag_set intro_bear_drop and not world.flag_set intro_bear_runs_seen"
GATE_ZONE = "hobford_gate_zone"
GATE_TERMINAL = "hobford_gate_terminal"
GATE_ROAD_CAMERA_LIFT = -56


#: The old ring's stones on the hilltop (x): a trilithon pair and one apart.
RING_STONES = (64, 160, 240)
#: The beam across the trilithon (x0, x1, top): over the stones, a hop up.
TRILITHON = (48, 224, COUNTRY_FLOOR - 96)
#: The Gate Authority's precinct on the hilltop: from the barrier to the top
#: of the freight track, flat and open (the bear's fight is in it).
PRECINCT = (BARRIER_X + 24, CLEARING_W)
FREIGHT_BARRIER_X = 2256
#: The gate stands in the middle of the precinct, between the two towers.
RING_X, DIAL_X = 1616, 1570
#: The watchtowers' x, and each one's boards (x0 and x1 in the tower, height
#: over the ground; `gate_outpost_props.TOWER_LANDINGS`).
TOWERS = (("west", 1334), ("east", 2006))
TOWER_BOARDS_GA = ((10, 90, 64), (90, 170, 128), (10, 90, 192), (10, 170, 256))


def access_panel(switch, name, x, floor, prompt, opened, on_press, **verbs):
    """An authored control: the panel's two looks and the interaction on them.

    `opened` is the world flag that turns the panel green. `verbs` are the
    Switch fields `requires` and `otherwise`."""
    w, h = 44, 92
    return [
        piece("ga_access_panel", x, floor - h, name=name),
        piece("ga_access_panel_cleared", x, floor - h, name=f"{name}, cleared", present_when=f"world.flag_set {opened}"),
        entity("Switch", x, floor - h, w, h, id=switch, name=name, prompt=prompt, action="Activate",
               target_encounter="", on_activate=on_press, prop=name, **verbs),
    ]


def garrison(floor):
    """Where the outpost's people live: the barracks, the flag, and the drill
    ground in front of it."""
    x0, x1, up = 32, 336, 128
    house = 560
    check_reach(CLEARING, [("yard", floor), ("stores", floor - 64), ("gallery", floor - up)])
    return [
        piece("ga_flagpole", 468, floor - 236, name="the outpost's flagpole"),
        piece("ga_flag", 486, floor - 236 + 6, name="the outpost's flag"),
        piece("ga_barracks", house, floor - 262, name="the barracks"),
        piece("ga_washing", house + 260, floor - up - 43, name="the garrison's washing"),
        smoke("the barracks' stove", house + 312, floor - 259),
        front("clearing_barracks", house + 192, floor),
        sign("barracks_sign", house + 192, floor - 110, "BARRACKS", 84),
        ledge("barracks_gallery", house + x0, floor - up, x1 - x0),
        *[object_art("hill_oil_crate" if (n + row) % 2 else "hill_battery_crate", 512 + 32 * n, floor - 32 * row, 32, 32,
                     name=f"garrison stores {row}{n}") for row in range(2) for n in range(2)],
        ledge("garrison_stores", 512, floor - 64, 64),
        entity("PickupSpawn", house + 300, floor - up - 28, 24, 24, name="a coin from a wet pocket", kind="currency:5"),
        npc("npc_authority_sergeant", "outpost_sergeant", "Talk to the sergeant", 640, floor, brain="turn_to_visitors"),
        npc("npc_authority_cadet", "outpost_cadet", "Talk to the cadet", 696, floor, brain="turn_to_visitors"),
    ]


#: The bear's box over the dial (`npc_bear_mauler`): 80 wide.
BEAR_W = 80


def gate_precinct(floor):
    """The outpost's perimeter: its fence, its paved yard, the two towers and
    a checkpoint arch over each barrier. The fence is behind the play."""
    x0, x1 = PRECINCT[0], FREIGHT_BARRIER_X
    # The bear comes down on the dial, not on a tower.
    if TOWERS[0][1] + max(b for _, b, _ in TOWER_BOARDS_GA) + 16 > DIAL_X - BEAR_W // 2:
        raise SystemExit(f"{CLEARING}: the west tower's boards are under the falling bear")
    check_reach(CLEARING, [("yard", floor)] + [(f"tower {up}", floor - up) for _, _, up in TOWER_BOARDS_GA])
    return [
        *[piece("ga_fence", x, floor - 124, name=f"the perimeter fence {n}") for n, x in enumerate(range(x0 + 16, x1 - 16, 160))],
        *[piece("ga_paving", x, floor - 1, name=f"the gate yard {n}") for n, x in enumerate(range(x0, x1, 248))],
        *[part for side, x in TOWERS for part in (
            piece("ga_watchtower", x, floor - 392, name=f"the {side} tower"),
            piece("ga_pennant", x + 88, floor - 392 - 2, name=f"the {side} tower's pennant"),
            *[ledge(f"{side}_tower_{up}", x + a, floor - up, b - a) for a, b, up in TOWER_BOARDS_GA],
            entity("LightSource", x + 72, floor - 344, 32, 32, name=f"{side}_tower_light", radius=300,
                   color="#fff1c8", intensity=0.6),
        )],
        entity("PickupSpawn", TOWERS[0][1] + 30, floor - 256 - 28, 24, 24, name="the watch's tea fund", kind="currency:10"),
        entity("PickupSpawn", TOWERS[1][1] + 120, floor - 256 - 28, 24, 24, name="a coin on the sill", kind="currency:10"),
        *[part for name, x, first, second in (
            ("west_checkpoint", BARRIER_X, "GATE", "ADMINISTRATION"),
            ("east_checkpoint", FREIGHT_BARRIER_X, "FREIGHT YARD", "AND HOBFORD"),
        ) for part in (
            piece("ga_checkpoint_arch", x + 12 - 94, floor - 252, name=name),
            sign(f"{name}_1", x + 12, floor - 239, first, 176),
            sign(f"{name}_2", x + 12, floor - 215, second, 176))],
        entity("Prop", 1922, floor - 90, 62, 90, name="the ring's power cabinet", kind="gate_power_cabinet"),
    ]


def clearing():
    """The upper meadow gate and GA perimeter."""
    rid = CLEARING
    w, h, hi = CLEARING_W, PRECINCT_H, COUNTRY_FLOOR
    check_reach(rid, [("clearing", hi), ("stone", hi - 48), ("beam", TRILITHON[2]), ("stone", hi - 48), ("clearing", hi)])
    # The same clearance opens both walls. The lever remains available for direct access.
    clearance = "world.flag_set hobford_barrier_lifted or world.flag_set hobford_ga_survey_pass"
    ring_x, dial_x = RING_X, DIAL_X
    e = [
        solid("road", 0, hi, WEST_HATCH[0], h - hi),
        solid("road_east", WEST_HATCH[1], hi, w - WEST_HATCH[1], h - hi),
        *hatch("clearing_to_lower_meadow", "Down to the lower meadow", WEST_HATCH, hi, h, LOW_MEADOW,
               "lower_meadow_to_clearing", "fantasy_cave_granite_wall"),
        entity("CameraZone", 0, 0, w, h, id="intro_clearing_lookout", name="the hilltop",
               mode="Default", target_offset_y=GATE_ROAD_CAMERA_LIFT),
        open_edge("clearing_from_meadow", "back down the hill path", 0, hi, MEADOW, "meadow_to_clearing"),
        *garrison(hi),
        # The old ring's trilithon: two stones and a beam the gatekeepers
        # laid across them, a hop up from either side; and one stone apart.
        *[solid(f"standing_stone_{n}", x, hi - 48, 48, 48) for n, x in enumerate(RING_STONES, start=1)],
        *[piece("hill_standing_stone", x, hi - 48, name=f"standing stone {n}") for n, x in enumerate(RING_STONES, start=1)],
        ledge("trilithon_beam", TRILITHON[0], TRILITHON[2], TRILITHON[1] - TRILITHON[0]),
        entity("PickupSpawn", (TRILITHON[0] + TRILITHON[1]) // 2 - 12, TRILITHON[2] - 28, 24, 24,
               name="a coin left on the beam", kind="currency:10"),
        piece("hill_gate_office", 956, 460),
        front("clearing_gate_office", 1100, hi),
        # On the office's front, between the eaves and the window: a line
        # does not wrap, so two short ones over the office's middle.
        entity("DebugLabel", 996, hi - 181, 120, 16, name="clearing_sign_post", text="GATE OFFICE", category="Custom"),
        entity("DebugLabel", 996, hi - 159, 120, 16, name="clearing_sign_hours", text="BY APPOINTMENT", category="Custom"),
        # The gatekeeper, at the office door on the road's side of the barrier.
        npc("npc_valley_gatekeeper", "valley_gatekeeper", "Talk to the gatekeeper", 1010, hi),
        # Alice and Bob wait at the gate from when Bob is free until they
        # come out at Halfway Siding. They walk here (`intro_bob_freed`):
        # Alice and Bob walk from the Plough, by the meadow, to the office,
        # on the meadow side of the barrier: a lowered barrier does not stop
        # them. Bob waits west of the office, not at the gatekeeper's door:
        # a talk with one is not taken by the other.
        mark("alice_gate_wait", 1150, hi - 24),
        mark("bob_gate_wait", 960, hi - 24),
        # Wren waits here when they are not at the inn (`npc_lives.ron`).
        mark("wren_gate_wait", 850, hi - 24),
        npc("npc_wren", "hobford_wren", "Talk to Wren", 850, hi, brain="keeps_to_its_tasks"),
        mark("alice_gate_defense", 1440, hi - 24),
        mark("bob_gate_defense", 1330, hi - 24),
        *gate_precinct(hi),
        *freight_lift(hi, upper=True),
        npc("npc_authority_gatekeeper", "viaduct_watch", "Talk to the watch officer", 2312, hi),
        entity("LockWall", FREIGHT_BARRIER_X, hi - BARRIER_H, 24, BARRIER_H, id="hobford_freight_barrier",
               name="freight barrier", gated_by=clearance, look="hill_gate_barrier"),
        # The bear falls on the dial before the fight.
        mark("gate_dial_impact", dial_x, hi - 1),
        npc("npc_bear_mauler", "hall_npc_bear_mauler", "Talk to the bear", dial_x, hi - 520, brain="stand_still",
            w=80, h=73, present_when=BEAR_FALLING),
        entity("LockWall", BARRIER_X, hi - BARRIER_H, 24, BARRIER_H, id="hobford_barrier", name="the barrier",
               gated_by=clearance, look="hill_gate_barrier"),
        *access_panel(READER, "the gate reader", BARRIER_X - 80, hi, "Use the reader", BARRIER_LIFTED,
                      f"world.set_flag {BARRIER_LIFTED} true", requires=CREDENTIAL,
                      otherwise="actor.talk_to npc_valley_gatekeeper gate_reader"),
        *access_panel(INNER_READER, "the inner reader", BARRIER_X + 60, hi, "Open the gates", BARRIER_LIFTED,
                      f"world.set_flag {BARRIER_LIFTED} true"),
        # The watch in the east tower. After the raid she is on the public road.
        npc("npc_authority_soldier_female", "outpost_lookout", "Talk to the lookout", TOWERS[1][1] + 60, hi - 256,
            brain="stand_still", present_when="not world.flag_set intro_creator_dead"),
        # The ring: a dialed ring of the gate network (`gate_network.ron`,
        # `gate_portals.ron`), the props it is drawn with, and its terminal.
        entity("Prop", ring_x, hi - 288, 288, 288, name="Clearing Gate Ring", kind="triangle_gate_ring"),
        entity("Prop", ring_x, hi - 288, 288, 288, name="Clearing Gate Portal", kind="triangle_gate_portal"),
        entity("LoadingZone", ring_x + 72, hi - 288, 144, 288, id=GATE_ZONE, name="the gate", activation="Door",
               presentation="SceneArt"),
        entity("Prop", dial_x - 32, hi - 56, 64, 56, name="Clearing Gate Dialer", kind="gate_dialer_triangle"),
        entity("Switch", dial_x - 12, hi - 44, 24, 32, id=GATE_TERMINAL, name=f"{VILLAGE_NAME} gate terminal", prompt="Dial the gate",
               action="GateTerminal"),

        open_edge("byway_clearing_to_yard", "to the freight yard", w - WALL, hi,
             FREIGHT_STORE, "gate_freight_from_gate"),
        start(rid, 120, hi),
    ]
    return build(rid, e, "GA GATE PRECINCT", COUNTRY_MUSIC, dangerous=True, extra=spatial_backdrop(rid))


def freight_store():
    """The outpost's working yard, between the east barrier and the road down
    to Hobford: a rest for travellers the gate has made sick, the day's
    freight, and the hoist that lifts it from the lower meadow."""
    w, h, g = FREIGHT_STORE_W, PRECINCT_H, COUNTRY_FLOOR
    x0, x1 = YARD_HATCH
    middle = (x0 + x1) // 2
    e = [
        solid("freight_yard", 0, g, x0, h - g),
        solid("town_road", x1, g, w - x1, h - g),
        *hatch("yard_to_lower_meadow", "Down to the lower meadow", YARD_HATCH, g, h, LOW_MEADOW,
               "lower_meadow_to_yard", "fantasy_cave_granite_wall"),
        open_edge("gate_freight_from_gate", "back to the gate", 0, g, CLEARING, "byway_clearing_to_yard"),
        open_edge("yard_to_hobford", "down into Hobford", w - WALL, g, VILLAGE, "byway_hobford_to_yard"),
        *[piece("ga_fence", x, g - 124, name=f"the yard fence {n}") for n, x in enumerate((16, 176, 336))],
        *[piece("ga_paving", x, g - 1, name=f"the freight yard {n}") for n, x in enumerate((16, 264))],
        piece("ga_rest_shelter", 40, g - 142, name="the travellers' rest"),
        sign("travellers_rest", 146, g - 105, "REST HERE. INN IS EAST.", 170),
        object_art("ranger_station_cot", 62, g, 118, 30, name="rest_cot"),
        object_art("hill_freight_crates", 288, g, 106, 68, name="outbound freight"),
        ledge("outbound_freight_top", 288, g - 64, 96),
        object_art("hill_freight_crates", 300, g - 66, 72, 48, name="freight for Halfway"),
        object_art("hill_freight_crates", 402, g, 72, 48, name="inbound freight"),
        piece("ga_hoist_head", middle - 128, g - 196, name="the hoist's winch"),
        *slate("freight_yard_sign", middle, g - 152, "FREIGHT YARD", 120),
        *grass("town_road", [(676, g), (716, g)]),
        # Where the adventurers meet when the high road is open
        # (`npc_lives.ron`: `salt_mine_check`, `open_road`).
        *[mark(f"outpost_party_{n}", 270 + 38 * n, g - 1) for n in range(5)],
        start(FREIGHT_STORE, 120, g),
    ]
    return build(FREIGHT_STORE, e, "GA FREIGHT YARD", COUNTRY_MUSIC, extra=spatial_backdrop(FREIGHT_STORE))


# ------------------------------------------------------ the freight siding

YARD_FIGHT = "intro_freight_yard_fight"
#: The freight stacked on the platform: (name, x0, x1, top). Solid crates on
#: the floor and one-way pallets over them.
#: The freight crates are solid on whole 16 px cells, so the crates drawn
#: over them cover the blocks' tiles.
FREIGHT = [("crate_a", 688, 784, LOW_FLOOR - 48), ("crate_b", 1232, 1328, LOW_FLOOR - 48)]
PALLETS = [("pallets_a", 820, 980, LOW_FLOOR - 112), ("pallets_b", 1360, 1520, LOW_FLOOR - 112)]


#: The camp before the fight: (character, talk, x, height), at the places
#: the fight's goblins come in (`goblin_encounter.ron`, the yard fight).
CAMPERS = [("npc_siding_camper", "siding_camper", 900, 38), ("npc_siding_camper", "siding_camper", 1180, 38),
           ("npc_siding_foreman", "siding_foreman", 1420, 56)]
CAMP_WAITS = "not world.flag_set foreman_siding_seen"
#: How high over the platform the goblins look: the triggers of the foreman's
#: words and the fight rise this far. The gantry deck is above it.
YARD_REACH = 160
#: The loading gantry: the way over the yard. Its deck and the steps up to it
#: from the west (x0, x1, top).
GANTRY_STEPS = [(112, 176, LOW_FLOOR - 64), (160, 224, LOW_FLOOR - 112), (208, 272, LOW_FLOOR - 176)]
GANTRY_DECK = (256, 1648, LOW_FLOOR - 224)


def gantry(g):
    """The loading gantry over the platform: steps up from the west and a deck
    to the east end, where a body drops to the drove road. A body that keeps
    to it passes the goblins; a body that drops into the yard fights them."""
    x0, x1, top = GANTRY_DECK
    check_reach(SIDING, [("platform", g)] + [(f"gantry step {n}", t) for n, (_, _, t) in enumerate(GANTRY_STEPS)]
                + [("gantry deck", top)])
    assert top < g - YARD_REACH - 48, "the gantry deck is above the goblins' reach"
    return [
        *[ledge(f"gantry_step_{n}", a, t, b - a) for n, (a, b, t) in enumerate(GANTRY_STEPS)],
        ledge("gantry_deck", x0, top, x1 - x0),
        supports(GANTRY_STEPS[0][0], top, x1 - GANTRY_STEPS[0][0], g - top),
        sign("siding_sign_gantry", (x0 + x1) // 2, top - 40, "GANTRY. NO PERSONS.", 220),
    ]


#: The rock over the gantry, and the ways up it from the deck: (name, x, top,
#: width). The raiders keep watch there, and their stash.
CRAG = [("crag_step", 976, LOW_FLOOR - 288, 144), ("crag_ledge", 1072, LOW_FLOOR - 352, 160), ("crag_lookout", 1168, LOW_FLOOR - 416, 208)]


def goblin_camp(g):
    """What the raiders live in: hide tents, their fire, stakes toward the
    road and their banners. The tents are under the gantry, whose posts
    would go through a ledge on a tent (`supports`)."""
    war, small = 925, 830
    check_reach(SIDING, [("gantry deck", GANTRY_DECK[2])] + [(name, top) for name, _, top, _ in CRAG])
    return [
        hillside(430, g, 1480, 420),
        *[part for name, x, top, width in CRAG for part in shelf(name, x, top, width)],
        entity("ChestSpawn", 1280, CRAG[-1][2] - 44, 58, 44, name="the raiders' stash", reward="currency:20",
               look="hill_goblins_crate"),
        piece("goblin_war_banner", 1000, CRAG[0][2] - 152, name="the lookout's banner"),
        # The small tent is dry under the pallet deck.
        piece("goblin_tent", small, g - 80, name="the sleepers' tent"),
        piece("goblin_war_tent", war, g - 144, name="the foreman's tent"),
        object_art("history_campfire", 1140, g + 2, 52, 62, name="the camp fire"),
        torch("camp fire light", 1150, g - 52, radius=300),
        object_art("incidental_camp_firewood_pile", 1336, g, 34, 24),
        object_art("incidental_bedroll_canvas", 1384, g, 36, 17),
        object_art("incidental_bedroll_quilted", 1456, g, 36, 19),
        piece("goblin_stakes", 296, g - 44, name="stakes at the camp's edge"),
        piece("goblin_stakes", 712, g - 48 - 44, name="stakes on the crates"),
        piece("goblin_war_banner", 392, g - 152, name="the camp's banner"),
        piece("goblin_war_banner", 1512, g - 152, name="the payroll's banner"),
    ]


def siding():
    """The raiders' camp east of the burial hills."""
    rid = SIDING
    _, (w, h) = ROOMS_AT[rid]
    g = LOW_FLOOR
    check_reach(rid, [("platform", g), ("crate a", FREIGHT[0][3]), ("pallets a", PALLETS[0][3])])
    e = [
        solid("platform", 0, g, w, h - g),
        open_edge("camp_from_burial_hills", "back to the burial hills", 0, g, CAIRNFIELD, "cairnfield_to_camp"),
        open_edge("camp_to_east_pass", "on into the Eastern Pass", w - WALL, g, EAST_PASS, "east_pass_from_camp"),
        # The rockfall: a crag of fallen rock across the pass.
        entity("LockWall", w - 176, 0, 128, g, id="hobford_eastern_pass_rockfall", name="Rockfall on the Eastern Pass",
               gated_by="world.flag_set hobford_eastern_pass_open", look="fantasy_barrow_wet_rock_face"),
        # The foreman's words and the fight start on the platform only: a
        # body on the gantry overhead goes by unseen (YARD_REACH).
        entity("CutsceneTrigger", 300, g - YARD_REACH, 64, YARD_REACH, cutscene="foreman_siding"),
        entity("EncounterTrigger", 440, g - YARD_REACH, 64, YARD_REACH, id=YARD_FIGHT, name=f"{YARD_FIGHT}_trigger"),
        *goblin_camp(g),
        *gantry(g),
        # The freight crates are solid, and drawn as crates; the loading
        # stages are decks on trestle legs a walker goes under, not boards
        # in the air.
        *[solid(n, x0, top, x1 - x0, g - top) for n, x0, x1, top in FREIGHT],
        *[piece("hill_freight_crates", x0, top, name=f"freight {n}") for n, x0, x1, top in FREIGHT],
        *[ledge(n, x0, top, x1 - x0) for n, x0, x1, top in PALLETS],
        *[supports(x0, top, x1 - x0, g - top) for n, x0, x1, top in PALLETS],
        # The platform's notice, its words on its board.
        piece("hill_siding_notice", 450, g - 112, name="the platform notice"),
        sign("siding_sign_platform", 570, g - 108, "RAIDERS CAMP", 120),
        sign("siding_sign_persons", 570, g - 84, "KEEP WATCH", 220),
        # The camp before the fight: two raiders and the foreman wait for
        # the freight window where the fight's goblins come in. They leave
        # when the foreman sees Scout (the fight's goblins take their
        # places), and they stay while Scout keeps to the gantry.
        *[npc(character, dialogue, "Talk to the goblin", x, g, brain="stand_still", h=h, present_when=CAMP_WAITS)
          for character, dialogue, x, h in CAMPERS],
        # The goblins' crate: its consignment label is its name.
        entity("ChestSpawn", 1560, g - 58, 76, 58, name="PAYROLL", reward="currency:4",
               look="hill_goblins_crate"),
        # The feet stop ten pixels above the base of the 216-pixel frame.
        object_art("bell_with_stand", 1651, g + 4, 90, 94, name="camp signal bell"),
        entity("Switch", 1669, g - 68, 54, 52, id=f"{YARD_FIGHT}_again", name="the platform bell",
               prompt="Ring the platform bell", target_encounter=YARD_FIGHT, action="ResetEncounter",
               prop="camp signal bell"),
        start(rid, 200, g),
    ]
    return build(rid, e, "THE EASTERN CAMP", GOBLIN_MUSIC, dangerous=True, extra=GATESIDE)


#: The crags up to the lookout over the pass: (name, x, top, width).
PASS_CRAGS = [("the low crag", 400, LOW_FLOOR - 64, 120), ("the second crag", 548, LOW_FLOOR - 128, 112),
              ("the third crag", 420, LOW_FLOOR - 192, 112), ("the high crag", 556, LOW_FLOOR - 256, 104)]
PASS_LOOKOUT = LOW_FLOOR - 304


def eastern_pass():
    """The outer trail, as far as the rockfall that closes it.

    The road is flat to the slide: the expedition stands on it. A rock spur
    goes out over the road, and the crags beside it go up to a lookout."""
    _, (w, h) = ROOMS_AT[EAST_PASS]
    g, top = LOW_FLOOR, PASS_LOOKOUT
    check_reach(EAST_PASS, [("road", g), *[(name, y) for name, _, y, _ in PASS_CRAGS], ("lookout", top)])
    e = [
        # The far cliff: a spur over the road, and the face that fell.
        solid("pass_floor", 0, g, w, h - g),
        solid("pass_spur", 704, top, 224, 64),
        solid("pass_spur_root", 832, top + 64, 96, 48),
        solid("pass_cliff", 928, top, w - 928, g - top),
        solid("pass_peak", 976, 0, w - 976, top),
        look_zone("the rock of the pass", 700, top + 16, w, g, RIVER_ROCK),
        look_zone("the rock of the peak", 976, 0, w, top, RIVER_ROCK),
        hillside(300, g, 500, 500),
        *[part for name, x, y, width in PASS_CRAGS for part in shelf(name, x, y, width)],
        open_edge("east_pass_from_camp", "back toward Hobford", 0, g, SIDING, "camp_to_east_pass"),
        # The slide, and the freight that it caught.
        dress("hill_fell_rocks", 800, g, 11),
        object_art("fantasy_strata", 832, g, 108, 82, name="a slab of the slide"),
        object_art("fantasy_strata", 760, g, 72, 54, name="a small slab of the slide"),
        object_art("fantasy_cave_root_drape", 730, top + 60 + 57, 90, 57, name="roots under the spur"),
        object_art("fantasy_cave_calcite_curtain", 846, top + 108 + 40, 60, 40, name="stone under the spur"),
        # The lookout: a fire that somebody keeps, and what they left.
        object_art("history_campfire", 838, top + 2, 52, 62, name="the lookout's fire"),
        torch("lookout fire light", 848, top - 52, radius=260),
        object_art("incidental_bedroll_canvas", 896, top, 36, 17, name="the lookout's bedroll"),
        entity("ChestSpawn", 730, top - 44, 58, 44, name="the lookout's box", reward="currency:20",
               look="hill_goblins_crate"),
        object_art("fantasy_pines", 64, g, 146, 158, name="pines at the pass"),
        object_art("fantasy_pines", 232, g, 118, 128, name="young pines at the pass"),
        *grass("east_pass", ((40, g), (222, g), (360, g), (610, g), (712, top))),
        enemy("east_pass_imp", "imp", 610, PASS_CRAGS[-1][2] - 40, 32, 32),
        mark("hobford_outbound_shipment", 848, g - 12),
        start(EAST_PASS, 120, g),
    ]
    return build(EAST_PASS, e, "THE EASTERN PASS", COUNTRY_MUSIC)


# ------------------------------------------------------- the millstream

#: The stream: its banks are level with the ground, its bed is 96 down, and
#: stepping stones cross it flush with the banks. Rocks in the bed at each
#: bank are the way out of the water.
STREAM = (500, 1300, LOW_FLOOR + 96)
#: The stepping stones, on the 16 px grid as the blocks they are.
STONES = [(592, 672), (752, 832), (912, 992), (1072, 1152), (1216, 1280)]


def river_stair(name, shaft, bank, height, destination, zone, player_label):
    """Leave a continuous deck over the route down to the river."""
    a, b = shaft
    notice = (slate(f"{name}_sign", b + 106, bank - 42, "DROP TO RIVER", 180)
              if destination == LOWER_RIVER else
              stake_board(f"{name}_sign", b + 108, bank, "RIVER WALK", "DROP THROUGH"))
    return [
        ledge(f"{name}_grate", a - 16, bank, b - a + 32),
        object_art("fantasy_cave_wet_wall", a, height, b - a, height - bank, name=f"{name}_cut"),
        *drop_shaft_steps(name, shaft, range(bank + 48, height - 16, 48), height),
        shaft_exit(name, player_label, shaft, height - WALL, destination, zone),
        *notice,
    ]


#: The falls' gorge. The cliff carries a stair inside it, a hall behind the
#: water and a flooded grotto; (x0, y0, x1, y1) of each hollow.
FALLS_TOP, FALLS_HALL_FLOOR, FALLS_CLIFF = 256, 704, 640
FALLS_STAIR = (80, FALLS_TOP, 240, FALLS_HALL_FLOOR)
FALLS_HALL = (80, 544, FALLS_CLIFF, FALLS_HALL_FLOOR)
FALLS_WELL = (384, FALLS_HALL_FLOOR, 544, 928)
FALLS_GROTTO = (224, 928, FALLS_CLIFF, 1088)
#: The rock island east of the water: (x0, x1, top) of each step, and the
#: passage under it from the plunge pool to the bank.
FALLS_ISLAND = [(896, 960, 768), (960, 1024, 832), (1024, 1088, 896), (1088, 1152, 960)]
FALLS_PASSAGE = (896, 992, 1152, 1088)
#: The rock that parts the water.
FALLS_BOULDER = (736, 816, 752)


def headwaters():
    """Behind the workshop, the cascade cuts through the mountain.

    The road crosses the gorge on a natural bridge, goes down a stair in the
    cliff and comes out through the falls. A rock that parts the water leads to the
    island, and the island's steps to the river. Under the falls a grotto leads
    back up into the hall."""
    _, (w, h) = ROOMS_AT[FALLS]
    shelf, top, hall = ADIT_FLOOR, FALLS_TOP, FALLS_HALL_FLOOR
    foot, bed = h - 128, h - 64
    block = w - 320
    stair = [((160, 240) if n % 2 else (80, 160), hall - 64 * n) for n in range(1, 7)]
    well = [((464, 544) if n % 2 else (384, 464), foot - 32 - 64 * n) for n in range(5)]
    road = [("adit shelf", shelf), ("bridge", top), *[(f"stair {n}", y) for n, (_, y) in enumerate(stair[::-1])],
            ("hall", hall), ("boulder", FALLS_BOULDER[2]), *[(f"island {n}", y) for n, (*_, y) in enumerate(FALLS_ISLAND)],
            ("bank", foot)]
    check_reach(FALLS, road[1:])
    check_reach(FALLS, road[::-1])
    check_reach(FALLS, [("grotto pool", foot + 8), *[(f"well {n}", y) for n, (_, y) in enumerate(well)], ("hall", hall)])
    rock = lambda n, x, floor, w, h: object_art("fantasy_cave_deep_wall", x, floor, w, h, name=f"falls rock {n}")
    glow = lambda name, x, y, radius: entity("LightSource", x, y, 32, 32, name=name, radius=radius, color=HOLLOW_LIGHT, intensity=0.7)
    e = [
        solid("west_cliff", 0, 0, WALL, top),
        solid("east_cliff", block, 0, 320, shelf - 160),
        solid("upper_shelf", block, shelf, 320, foot - 384 - shelf),
        edge("falls_to_adit", "East through the salt workings", w - WALL, shelf, SALT_ADIT, "adit_to_falls", h=160),
        edge("falls_to_river", "Follow the gorge east", w - WALL, foot, UPPER_RIVER, "river_to_falls", h=384),
        # The rock behind each hollow, and the water before the hall's mouth.
        *[rock(n, x, floor, 470, 343) for n, (x, floor) in enumerate(
            ((0, 602), (0, 800), (100, 770), (176, 740), (176, 960), (60, 1110), (176, 1100)))],
        object_art("fantasy_cave_water_great_cascade", 562, foot + 26, 412, foot + 26, name="the western falls"),
        *carved([(0, FALLS_CLIFF, top)], h, (FALLS_STAIR, FALLS_HALL, FALLS_WELL, FALLS_GROTTO)),
        solid("plunge_pool", FALLS_CLIFF, bed, w - FALLS_CLIFF, 64),
        # The natural bridge, thicker where it meets each side.
        solid("falls_bridge", FALLS_CLIFF, top, block - FALLS_CLIFF, 64),
        solid("falls_bridge_west", FALLS_CLIFF, top + 64, 48, 64),
        solid("falls_bridge_east", block - 144, top + 64, 144, 48),
        solid("falls_bridge_root", block - 64, top + 112, 64, 80),
        # The way down.
        ledge("falls_stair_lip", FALLS_STAIR[0], top, FALLS_STAIR[2] - FALLS_STAIR[0]),
        *[ledge(f"falls_stair_{n}", x0, y, x1 - x0) for n, ((x0, x1), y) in enumerate(stair)],
        ledge("falls_well_lip", FALLS_WELL[0], hall, FALLS_WELL[2] - FALLS_WELL[0]),
        *[ledge(f"falls_well_{n}", x0, y, x1 - x0) for n, ((x0, x1), y) in enumerate(well)],
        solid("falls_boulder", FALLS_BOULDER[0], FALLS_BOULDER[2], FALLS_BOULDER[1] - FALLS_BOULDER[0], bed - FALLS_BOULDER[2]),
        *[solid(f"falls_island_{n}", x0, y, x1 - x0, FALLS_PASSAGE[1] - y) for n, (x0, x1, y) in enumerate(FALLS_ISLAND)],
        solid("falls_bank", FALLS_PASSAGE[2], foot, w - FALLS_PASSAGE[2], 64),
        water("falls_pool", FALLS_GROTTO[0], foot + 8, FALLS_PASSAGE[2] - FALLS_GROTTO[0], 56),
        # What the road passes.
        *stake_board("falls_level", w - 172, shelf, "WESTERN FALLS", "LOW WATER PATH"),
        object_art("fantasy_pines", 296, top, 146, 158, name="pines over the falls"),
        object_art("fantasy_strata", 480, top, 132, 88, name="a stone at the bridge"),
        *grass("falls", ((250, top), (452, top), (700, top), (1010, top), (1230, top), (1280, foot), (1500, foot))),
        object_art("fantasy_cave_root_drape", 960, top + 64 + 57 - 4, 90, 57, name="roots under the bridge"),
        *[object_art("fantasy_cave_calcite_curtain", x, top + 60 + d, cw, d, name=f"stone under the bridge {x}")
          for x, cw, d in ((990, 88, 58), (1060, 60, 40), (1140, 74, 49))],
        object_art("fantasy_cave_root_drape", 1090, top + 64 + 44 - 4, 70, 44, name="roots under the bridge's end"),
        object_art("fantasy_cave_water_ribbon", block - 30, foot + 14, 34, foot - 640 + 14, name="a thread of water"),
        object_art("fantasy_cave_quartz_seam", 250, 644, 150, 47, name="quartz behind the falls"),
        object_art("incidental_cave_crystals", 232, hall, 60, 54, name="crystals behind the falls"),
        object_art("incidental_cave_mushrooms", 566, hall, 40, 34, name="mushrooms in the spray"),
        object_art("fantasy_cave_limestone_stalagmite", 330, hall + 2, 34, 62, name="falls stalagmite"),
        glow("the light behind the falls", 270, hall - 70, 240), glow("the light of the spray", 600, hall - 80, 200),
        glow("the light of the grotto", 330, foot - 50, 240),
        *lamp("falls", 1160, shelf - 48, top),
        *lamp("pool", 1290, foot - 96, foot),
        entity("ChestSpawn", 240, bed - 58, 76, 58, name="a waterlogged box", reward="currency:25"),
        enemy("falls_spider", "giant_spider", 320, hall, 58, 45),
        entity("NpcSpawn", 1240, foot - 14, 20, 14, patrol_radius=24, character_id="wild_toad", brain_override="patrol_peaceful"),
        start(FALLS, w - 96, shelf),
    ]
    return build(FALLS, e, "THE WESTERN FALLS", COUNTRY_MUSIC, look=RIVER_ROCK, bg="#283d49")


#: What there is to find along each reach: the aground barges, the arches of
#: the old mill road (x of each), and the still pools where fish leap.
RIVER_SIGHTS = {
    UPPER_RIVER: dict(barges=(2400,), bridges=(4608,), pools=(1500, 3500, 5900)),
    MILL_RACE: dict(barges=(1504,), bridges=(3200, 6400), pools=(700, 2500, 4300, 5900)),
    LOWER_RIVER: dict(barges=(3008,), bridges=(1200,), pools=(600, 2400, 4000)),
}
#: The barge's deck and the bridge's, over the bank's line.
BARGE_UP, BRIDGE_UP = 16, 96


def river_sights(rid, g):
    """Landmarks on the long reaches, each with something on it."""
    check_reach(rid, [("bank", g), ("bridge step", g - 48), ("bridge", g - BRIDGE_UP)])
    sights = RIVER_SIGHTS[rid]
    e = []
    for n, x in enumerate(sights["barges"]):
        e += [piece("river_barge", x, g + 48 - 128, name=f"the flour barge {n}"),
              ledge(f"barge_deck_{n}", x + 32, g - BARGE_UP, 208),
              entity("ChestSpawn", x + 118, g - BARGE_UP - 58, 76, 58, name="the bargeman's box", reward="currency:15")]
    for n, x in enumerate(sights["bridges"]):
        e += [piece("river_broken_bridge", x, g + 64 - 208, name=f"the old mill road {n}"),
              ledge(f"old_bridge_{n}", x, g - BRIDGE_UP, 288),
              object_art("fantasy_cave_rimstone_terrace", x - 96, g + 64, 80, 112, name=f"old bridge step {n}"),
              ledge(f"old_bridge_step_{n}", x - 96, g - 48, 80),
              entity("PickupSpawn", x + 140, g - BRIDGE_UP - 28, 24, 24, name="a toll nobody took", kind="currency:8")]
    for n, x in enumerate(sights["pools"]):
        e += [piece("farm_fish_leap", x, g + 8 - 66, name=f"a trout {n}"),
              piece("river_fireflies", x + 180, g - 190, name=f"fireflies {n}")]
    return e


def river_reach(rid):
    """The flood ledges carry a dry path above a shallow channel."""
    (left, _), (w, h) = ROOMS_AT[rid]
    g = h - 128
    titles = {UPPER_RIVER: "THE NARROWS", MILL_RACE: "THE OLD MILL RACE", LOWER_RIVER: "THE CLAM BANKS"}
    upstream, downstream = {
        UPPER_RIVER: ((FALLS, "falls_to_river"), (MILL_RACE, "race_to_narrows")),
        MILL_RACE: ((UPPER_RIVER, "narrows_to_race"), (LOWER_RIVER, "banks_to_race")),
        LOWER_RIVER: ((MILL_RACE, "race_to_banks"), None),
    }[rid]
    west, east = {
        UPPER_RIVER: ("river_to_falls", "narrows_to_race"),
        MILL_RACE: ("race_to_narrows", "race_to_banks"),
        LOWER_RIVER: ("banks_to_race", None),
    }[rid]
    e = [
        solid("river_bed", 0, g + 64, w, 64),
        water(f"{rid}_current", 0, g + 8, w, 56),
        open_edge(west, "Upstream toward the falls", 0, g, *upstream),
        start(rid, 112, g),
    ]
    if downstream:
        e += [open_edge(east, "Downstream toward the gorge", w - WALL, g, *downstream)]
    else:
        e += [solid("east_cliff", w - WALL, 0, WALL, h)]
    # Old retaining walls carried the mill path. Away from the mill
    # the path follows the rock and passes under hanging roots.
    rock = {
        UPPER_RIVER: "fantasy_cave_granite_open_vault",
        MILL_RACE: "fantasy_cave_limestone_wall",
        LOWER_RIVER: "fantasy_cave_slate_open_vault",
    }[rid]
    for i, x in enumerate(range(0, w, 1024)):
        span = min(1024, w - x)
        e.append(object_art(rock, x, h, span, h, name=f"river bank {i}"))
        if span < 640:
            continue
        if rid == MILL_RACE:
            e += [object_art("fantasy_barrow_approach_ruined_retaining_wall", x + 112, g + 48, 432, 228,
                             name=f"old flood wall {i}")]
        elif i % 2 == 0:
            e += [object_art("fantasy_cave_root_drape", x + 172, 178, 424, 178, name=f"river roots {i}")]
        else:
            e += [object_art("fantasy_cave_water_ribbon", x + 400, g + 16, 128, g + 16, name=f"river seep {i}")]
    # Leave shallow pools between outcrops. A traveler can wade to
    # the next step even after a missed jump.
    bank = "fantasy_cave_rimstone_terrace"
    spans = ((0, 400), (32, 208), (64, 272), (0, 192), (0, 496), (48, 304))
    x, n = 0, 0
    while x < w:
        rise, span = spans[n % len(spans)]
        if w - x <= span + 400:
            span, rise = w - x, 0
        y = g - rise
        # Close each bank below the exit. A swimmer must surface
        # before the crossing.
        if x == 0 or x + span == w:
            e.append(solid(f"bank_{n}", x, y, span, rise + 64))
        else:
            e.append(ledge(f"bank_{n}", x, y, span))
        e.append(object_art(bank, x, g + 64, span, rise + 64, name=f"river shelf {n}"))
        if not rise and n % 3 == 0 and x > 0:
            e += grass(f"{rid}_bank_{n}", [(x + 60, y)])
        x += span + (80 if rise else 112)
        n += 1
    e += river_sights(rid, g)
    if rid == LOWER_RIVER:
        e += [
            mark("clam_diver_landing", w - 230, g - 1),
            object_art("hill_oil_crate", w - 166, g, 40, 40),
            object_art("hill_oil_crate", w - 124, g, 40, 40),
            *[entity("NpcSpawn", x, g - 18, 36, 18, patrol_radius=84, character_id="river_otter",
                     dialogue_id="hobford_otter", prompt="Watch the otter",
                     brain_override="patrol_peaceful") for x in (1824, w - 336)],
        ]
    if rid == UPPER_RIVER:
        e += [
            *stake_board("narrows_warning", 376, g, "ROCK FALL", "USE POWDER"),
            solid("narrows_overhang", 640, 0, 128, 240),
            entity("BreakablePlatform", 672, 240, 64, g + 64 - 240, id="narrows_seam", name="cracked stone",
                   look="mine_seam_wall", max_hp=1.0, respawn="Persistent", collision="Solid", trigger="OnHit",
                   blast_only=True, break_banner=True),
        ]
    else:
        up, slot, source, target, title = (
            (MILLSTREAM, MILL_STAIR, "race_to_mill", "mill_to_race", "THE MILL")
            if rid == MILL_RACE else (FELL, GORGE_STAIR, "banks_to_gorge", "gorge_to_banks", "THE BRIDGE")
        )
        shaft = tuple(x + ROOMS_AT[up][0][0] - left for x in slot)
        center = sum(shaft) // 2
        e += [
            shaft_exit(source, f"Up to {title.lower()}", shaft, 0, up, target),
            *shaft_steps(rid, source, shaft, g, (320, 256, 192, 128)),
            *[house_prop("fantasy_joinery_post", center + dx, base, 15, 160,
                         name=f"{source}_post_{dx}_{base}", structure=True)
              for dx in (-91, -36, 46) for base in (288, 448)],
            *[house_prop("fantasy_joinery_knee", center + dx + 12, top + 39, 28, 32,
                         name=f"{source}_knee_{top}", structure=True)
              for dx, top in ((-36, 128), (-91, 192), (46, 256), (-91, 320))],
            *stake_board(f"{source}_sign", center - 244, g, title, "JUMP UP"),
            *lamp(source, center + 124, 96, g + 64),
            object_art("fantasy_cave_water_cascade", center + 212, g + 20, 112, g + 20),
        ]
    return build(rid, e, titles[rid], COUNTRY_MUSIC, look=RIVER_ROCK, bg="#273f48")


def millstream():
    """THE MILLSTREAM. The bank path comes down from the lane; stepping
    stones cross the stream; past it the mill, whose porch and upper floor
    are a climb. Under the west bank a cracked wall faces the water."""
    rid = MILLSTREAM
    w, h, g = COUNTRY_W, LOW_H, LOW_FLOOR
    s0, s1, s_bed = STREAM
    check_reach(rid, [("bed", s_bed), ("rock", s_bed - 48), ("bank", g)])
    check_reach(rid, [("bank", g), ("porch", g - 48), ("upper floor", g - 112), ("loft window", g - 176)])
    e = [
        *walls(w, g, east=[g]),
        # The west bank, with a dry hollow under it behind a cracked wall.
        solid("west_bank", 0, g, 420, h - g),
        piece("hill_village_upper_cottage", 52, g - 220, name="Goose's cottage"),
        front("millstream_goose_cottage", 231, g),
        object_art("hill_pond_rod", 284, g + 8, 103, 40, name="Goose's spare rod"),
        npc("faerie_neutral", "fantasy_stream_faerie", "Talk to the stream faerie", 362, g - 22,
            brain="turn_to_visitors", w=24, h=32),
        solid("hollow_roof", 420, g, s0 - 420, 16),
        solid("hollow_floor", 420, s_bed, s0 - 420, h - s_bed),
        entity("BreakablePlatform", s0 - 16, g + 16, 16, s_bed - g - 16, id="millstream_cracked_wall",
               name="a cracked wall", max_hp=3.0, respawn="Persistent", collision="Solid", trigger="OnHit",
               reward="Currency", reward_amount=2, break_banner=True),
        entity("PickupSpawn", 440, s_bed - 28, 24, 24, name="a jar of coins", kind="currency:25"),
        solid("stream_bed", s0, s_bed, s1 - s0, h - s_bed),
        water(f"{rid}_stream", s0, g + 8, s1 - s0, s_bed - g - 8),
        # The west bank's rock stands off the hollow's mouth: a pit between
        # them goes down to the bed, so a body that broke the wall drops in and
        # walks under the bank (the hollow is 80 high; over a rock at the mouth
        # it was 32, and nobody got in).
        solid("rock_west", 560, s_bed - 48, 64, 48),
        object_art("fantasy_cave_rimstone_terrace", 552, s_bed, 80, 48),
        solid("rock_east", s1 - 48, s_bed - 48, 48, 48),
        *[solid(f"stone_{n}", x0, g, x1 - x0, s_bed - g) for n, (x0, x1) in enumerate(STONES)],
        *[piece("hill_stepping_stone" if x1 - x0 == 80 else "hill_stepping_stone_narrow", x0, g, name=f"stepping stone {n}")
          for n, (x0, x1) in enumerate(STONES)],
        solid("east_bank", s1, g, MILL_STAIR[0] - s1, h - g),
        solid("east_towpath", MILL_STAIR[1], g, w - MILL_STAIR[1], h - g),
        *river_stair("mill_to_race", MILL_STAIR, g, h, MILL_RACE, "race_to_mill", "Down to the mill race"),
        object_art("fantasy_cave_water_ribbon", 1142, g + 28, 144, 306, name="mill feeder"),
        piece("hill_village_mill", 1500, 220),
        # The wheel turns: it and its water are apart from the building.
        piece("hill_mill_wheel", 1880, 340, name="the mill wheel"),
        piece("hill_mill_wheel_water", 1954, 340, name="the mill wheel's water"),
        smoke("the mill's chimney", 1640, 256),
        # What leaves the wheel goes down the hatch to the mill race.
        object_art("fantasy_cave_water_ribbon", 1996, h, 60, h - g, name="the wheel's tail water"),
        front("millstream_mill", 1710, g),
        piece("hill_mill_flour_sack", 1758, g - 201, name="mill_loft_flour_sack_west"),
        piece("hill_mill_flour_sack", 1775, g - 201, name="mill_loft_flour_sack_east"),
        # The miller, on the bank by his door.
        mark("rusk_mill_door", 1440, g - 1),
        mark("rusk_mill_wall", 1600, g - 1),
        npc("npc_valley_miller", "valley_miller", "Talk to Rusk", 1440, g, brain="walks_to_town"),
        mark("goose_fishing_bank", 1340, g - 1),
        npc("npc_hobford_goose", "hobford_goose", "Talk to Goose", 1340, g, brain="goes_on_its_way", w=37, h=53),
        # Frogs on the stepping stones. They do not fight.
        *[entity("NpcSpawn", (STONES[n][0] + STONES[n][1]) // 2 - 10, g - 15, 20, 15, patrol_radius=48,
                 character_id="wild_frog", brain_override="patrol_peaceful") for n in (1, 3)],
        npc("centaur", "fantasy_millstream_centaur", "Talk to the woodland centaur", 2200, g, w=80, h=84),
        mark("millstream_trail_watch", 2180, g - 1),
        mark("millstream_trail_turn", 2240, g - 1),
        ledge("mill_porch", 1520, g - 48, 160),
        ledge("mill_upper_floor", 1600, g - 112, 220),
        ledge("mill_loft_window", 1720, g - 176, 120),
        entity("PickupSpawn", 1800, g - 176 - 28, 24, 24, name="a few coins", kind="currency:10"),
        # The mill's prices are a slate on its timber floor, under the loft.
        *slate("millstream_sign_mill", 1752, g - 172, "FLOUR AND FEED. NO CREDIT.", 260),
        edge("millstream_to_downtown", "up to downtown", w - WALL, g, DOWNTOWN, "downtown_from_millstream"),
        *grass("millstream", ((100, g), (302, g), (1341, g), (1862, g), (2130, g), (2309, g))),
        start(rid, 240, g),
    ]
    return build(rid, e, "THE MILLSTREAM", COUNTRY_MUSIC, dangerous=True, extra=spatial_backdrop(rid))


# --------------------------------------------------------------- Hobford

#: The houses of the lower street: (name, porch x, roof x0, roof x1). A
#: porch is 48 over the street and a roof 64 over its porch.
HOUSES = [("cottage", 260, 300, 540), ("smithy", 860, 900, 1160), ("inn", 1460, 1500, 1800)]
#: The village is a hill room (Jon, 2026-11-20: towns are vertical as well as
#: horizontal). Its lower street is the valley floor, where both edges are,
#: so the line of rooms is unchanged; the art of the lower street was drawn
#: for a valley room and goes down by the band the room grew upward.
VILLAGE_DY = VALLEY_FLOOR - LOW_FLOOR
#: The upper street, along the top of the terrace wall behind the lower one.
UPPER_STREET = VALLEY_FLOOR - 304
#: The decks of the gate road's viaduct, from the outpost's meadow down to the
#: upper street (x0, x1, top): `hill_village_props.VIADUCT_DECKS`.
GATE_ROAD_STEPS = ((432, 592, 736), (592, 752, 800), (752, 912, 864), (912, 1088, 928), (1088, 1168, UPPER_STREET))
#: The guild hall's boards (`hill_village_guild_hall`): the stair's west
#: landing, the first-floor gallery, the east landing, the top gallery. A
#: board's top is on the 16 px grid (one at 56 over the street stood at 64).
GUILD_BOARDS = [("guild_west_landing", 1480, 1560, 64), ("guild_first_gallery", 1520, 1840, 112),
                ("guild_east_landing", 1800, 1880, 176), ("guild_top_gallery", 1520, 1840, 224)]
#: The watch tower's boards (`hill_village_watch_tower`), from its first step
#: to the lookout, each 64 over the last.
TOWER_BOARDS = [("tower_step", 2040, 2120, 64), ("tower_base_top", 2060, 2220, 128),
                ("tower_landing_1", 2140, 2220, 192), ("tower_landing_2", 2060, 2140, 256),
                ("tower_landing_3", 2140, 2220, 320), ("tower_landing_4", 2060, 2140, 384),
                ("tower_lookout", 2040, 2240, 448)]


def village():
    """HOBFORD. A village built up the valley's side. The lower street:
    cottages, the old smithy that sells gate goods now, the well, the inn,
    the notice board; west is the mill, east the road goes into the woods.
    Behind it the terrace wall, and along its top the upper street, reached
    from the smithy's loft by a stone stair: a cottage with a dish on its
    thatch, the adventurers' guild three storeys high (its trophy room
    behind the door on the top gallery), and the old watch tower over all."""
    rid = VILLAGE
    w, h, g = COUNTRY_W, HILL_H, VALLEY_FLOOR
    u, dy = UPPER_STREET, VILLAGE_DY
    # The room's spatial scenery (the Scene Composer's `hobford_center_layered`)
    # is its `SceneryCard`s, written by `scripts/regen/scenery.sh apply`; a run
    # of this generator keeps them (`area create` carries them over).
    check_reach(rid, [("street", g), ("porch", g - 48), ("roof", g - 112), ("loft", g - 176),
                      ("stair", g - 240), ("upper street", u)])
    check_reach(rid, [("upper street", u), *[(n, u - rise) for n, _, _, rise in GUILD_BOARDS]])
    check_reach(rid, [("upper street", u), *[(n, u - rise) for n, _, _, rise in TOWER_BOARDS]])
    check_reach(rid, [("upper street", u), *[(f"gate road {top}", top) for _, _, top in reversed(GATE_ROAD_STEPS)],
                      ("gate road", COUNTRY_FLOOR)])
    e = [
        # The gate's road comes in high over the west houses on an open stone
        # viaduct, and goes down its decks to the upper street.
        piece("hobford_gate_viaduct", 0, COUNTRY_FLOOR - 8, name="the gate road's viaduct"),
        solid("gate_road_lip", 0, COUNTRY_FLOOR, WALL, PRECINCT_H - COUNTRY_FLOOR),
        ledge("gate_road", 0, COUNTRY_FLOOR, 432),
        *[ledge(f"gate_road_step_{n}", x0, top, x1 - x0) for n, (x0, x1, top) in enumerate(GATE_ROAD_STEPS)],
        open_edge("byway_hobford_to_yard", "up to the GA gate", 0, COUNTRY_FLOOR, FREIGHT_STORE, "yard_to_hobford"),
        *stake_board("gate_road_sign", 236, COUNTRY_FLOOR, "HOBFORD BELOW", "GA GATE WEST"),
        *grass("gate_road", ((80, COUNTRY_FLOOR), (380, COUNTRY_FLOOR), (520, 736), (830, 864))),
        solid("street", 0, g, DOWNTOWN_SHAFT[0], h - g),
        solid("street_east", DOWNTOWN_SHAFT[1], g, w - DOWNTOWN_SHAFT[1], h - g),
        ledge("downtown_street_grate", DOWNTOWN_SHAFT[0] - 16, g, DOWNTOWN_SHAFT[1] - DOWNTOWN_SHAFT[0] + 32),
        *drop_shaft_steps("town_stair", DOWNTOWN_SHAFT, (g + 48, g + 96), h),
        shaft_exit("hobford_to_downtown", "down to downtown", DOWNTOWN_SHAFT, h - WALL,
                   DOWNTOWN, "downtown_to_hobford"),
        # The stair well's slate, the same as downtown's under it, at the same
        # scale. The street's earth and the terrace wall cover its margins.
        object_art("fantasy_cave_slate_wall", DOWNTOWN_SHAFT[0] - 96, h, 480, 350, name="stair well slate"),
        # The terrace wall and the bank behind the upper street, first, so
        # every house draws in front of them.
        piece("hill_village_terrace_bank", 1100, u - 200),
        *[piece(f"hill_village_terrace_wall_{n}", x0, u - 8)
          for n, x0 in enumerate((1100, 1440, 1740, 2040))],
        # The houses, the well and the board, drawn on the room's boards
        # (`hill_village_props.py` in the sprite renderer).
        piece("hill_village_cottage", 240, 300 + dy),
        piece("hill_village_smithy", 840, 270 + dy),
        piece("hill_village_inn", 1440, 300 + dy),
        piece("hill_village_well", 1236, 370 + dy),
        piece("hill_village_notice_board", 1840, 280 + dy),
        piece("hill_village_upper_cottage", 1220, u - 220),
        piece("hill_village_guild_hall", 1440, u - 460),
        piece("hill_village_watch_tower", 2010, u - 620),
        piece("hill_tower_pennant", 2138, u - 384 - 160, name="the tower's pennant"),
        *[smoke(name, x, top + dy) for name, x, top in (
            ("the cottage", 500, 316), ("the smithy", 920, 330), ("the inn's kitchen", 1530, 310), ("the inn's common room", 1760, 310))],
        smoke("the upper cottage", 1300, u - 174),
        front("hobford_cottage", 470, g),
        house_prop("hill_village_upper_cottage", 6, g, 224, 205, name="the rented home"),
        front("hobford_rented_home", 174, g),
        piece("hill_village_upper_cottage", 568, g - 220, name="the mayor's house"),
        front("hobford_mayor_home", 747, g),
        front("hobford_gate_goods", 974, g),
        front("hobford_plough", 1570, g),
        front("hobford_weather_house", 1399, u),
        front("hobford_guild_reception", 1680, u),
        front("hobford_watch_house", 2140, u),
        house_prop("fantasy_interior_bay_sage", 2144, g, 154, 109, name="Hobford town office", structure=True),
        front("hobford_town_office", 2220, g),
        *slate("hobford_town_office_sign", 2220, g - 108, "TOWN OFFICE", 120),
        *slate("village_stairs", 1990, g - 106, "DOWNTOWN BELOW", 180),
        piece("hill_roof_satellite_dish", 1373, u - 198, id="hobford_roof_dish",
              breakable=True, respawn="OnRoomReload"),
        *[breakable_prop(f"hobford_grass_{x}", "hill_wild_grass_tuft", x, floor, 44, 38,
                         respawn="OnRoomReload")
          for x, floor in ((92, g), (158, g), (2195, g), (2300, g))],
        object_art("hill_oil_crate", 877, g, 32, 32),
        object_art("hill_oil_crate", 909, g, 32, 32),
        object_art("hill_battery_crate", 893, g - 32, 32, 32),
        ledge("smithy_oil_crates", 880, g - 32, 64),
        ledge("smithy_battery_crate", 896, g - 64, 32),
        breakable_prop("hobford_cottage_pot", "ceramic_terracotta_pot", 682, g, 33, 38,
                       respawn="OnRoomReload"),
        breakable_prop("hobford_well_jar", "ceramic_water_pitcher", 1176, g, 36, 40,
                       respawn="OnRoomReload"),
        breakable_prop("hobford_cider_sign", "fantasy_tasting_sign", 1668, g, 80, 84,
                       respawn="OnRoomReload"),
        breakable_prop("hobford_gate_rye", "fantasy_rye_grass", 2228, g, 46, 54,
                       respawn="OnRoomReload"),
        breakable_prop("hobford_inn_pot", "ceramic_lidded_crock", 1816, g, 37, 37,
                       respawn="OnRoomReload"),
        edge("hobford_from_meadow", "west to the meadow", 0, g, LOW_MEADOW, "lower_meadow_to_hobford", h=LOW_FLOOR),
        *[ledge(f"{n}_porch", px, g - 48, 80) for n, px, _, _ in HOUSES],
        *[ledge(f"{n}_roof", x0, g - 112, x1 - x0) for n, _, x0, x1 in HOUSES],
        ledge("smithy_loft", 1000, g - 176, 120),
        entity("PickupSpawn", 1060, g - 176 - 28, 24, 24, name="a dropped purse", kind="currency:20"),
        solid("well", 1248, g - 48, 64, 48),
        # The way up: the stone stair off the smithy's loft, and the upper
        # street along the terrace wall's coping. Each is a board, so the
        # lower street runs on under them and a drop comes down to it.
        ledge("smithy_stair", 1120, g - 240, 96),
        ledge("upper_street", 1168, u, w - WALL - 1168),
        ledge("upper_cottage_porch", 1240, u - 48, 80),
        ledge("upper_cottage_roof", 1280, u - 112, 160),
        entity("PickupSpawn", 1420, u - 112 - 28, 24, 24, name="a coin by the dish", kind="currency:10"),
        *[ledge(n, x0, u - rise, x1 - x0) for n, x0, x1, rise in GUILD_BOARDS],
        *[ledge(n, x0, u - rise, x1 - x0) for n, x0, x1, rise in TOWER_BOARDS],
        threshold("hobford_to_guild", "Into the trophy room", 1600, u - 224,
                  GUILD, "guild_to_hobford", "hobford_iron"),
        # From the tower's lookout the camera draws back over the valley.
        entity("CameraZone", 1980, 0, w - WALL - 1980, u - 384, id="hobford_tower_lookout", name="the watch tower",
               mode="Default", zoom=1.4),
        hen(rid, 1, 1940, u),
        *grass("upper_hobford", ((1180, u), (1450, u), (1894, u), (2260, u))),
        # The smith who sells gate goods, at his door; the innkeeper at the
        # Plough's, where the board sends people about lost things.
        mark("tuppence_counter", 1000, g - 1),
        mark("tuppence_crates", 900, g - 1),
        npc("npc_valley_trader", "valley_trader", "Talk to Tuppence", 1000, g, brain="walks_to_town"),
        mark("anvil_forge_home", 1120, g - 1),
        npc("npc_hobford_anvil", "hobford_anvil", "Talk to Anvil", 1120, g,
            brain="goes_on_its_way", w=34, h=51),
        # Hobford's people about the street (the residents of the story's
        # `hobford-residents.md`): the grocer at his stall, the mayor at the
        # well, a jam-maker; the tailor and the repairer on the upper street.
        # Gherkin keeps a day (`npc_lives.ron`, grocer_day): his stall, the
        # inn with vegetables, the commons with his biggest cabbage.
        mark("gherkin_stall", 420, g - 1),
        mark("gherkin_open_sky", 320, g - 1),
        npc("npc_hobford_gherkin", "hobford_gherkin", "Talk to Gherkin", 420, g, brain="walks_to_town"),
        npc("npc_hobford_agnes", "hobford_agnes", "Talk to Agnes", 600, g, brain="walks_to_town"),
        mark("hobford_mayor_commons", 1360, g - 24),
        mark("kit_repair_pickup", 1465, u - 1),
        *[house_prop("fantasy_joinery_post", x, u, 12, 109, name=f"repair post {x}", structure=True)
          for x in (1434, 1594)],
        house_prop("fantasy_joinery_walk", 1428, u - 104, 184, 9, name="shop awning", structure=True),
        *slate("kit_shop_sign", 1516, u - 103, "KIT'S REPAIRS", 120),
        house_prop("hill_receiver_repair_bench", 1505, u, 86, 48, name="kit_repair_bench", structure=True),
        npc("npc_hobford_kit", "hobford_kit", "Talk to Kit", 1465, u, brain="walks_to_town", w=28, h=42),
        npc("minotaur_ash", "fantasy_hobford_minotaur", "Talk to the ash minotaur", 1760, g, w=48, h=88),
        # The valley's adventurers, in fantasy kit with the gate's imports: the
        # knight with her laser sword reads the board for work; the hedge
        # wizard with his calculator stands at the cottage door.
        npc("npc_valley_knight", "valley_knight", "Talk to the knight", 1960, g),
        # On the smithy's front under the thatch, in two lines on its board.
        # The inn's name is on a board over the eave.
        piece("hill_smithy_sign", 995, g - 107, name="the smithy's board"),
        sign("hobford_sign_smithy", 1077, g - 98, "GATE GOODS", 100),
        sign("hobford_sign_goods", 1077, g - 80, "OIL, SALT, BATTERIES", 170),
        piece("hill_inn_sign", 1526, g - 147, name="the inn's board"),
        sign("hobford_sign_inn", 1610, g - 141, "THE DROVER'S REST", 240),
        sign("hobford_board_1", 2090, g - 200, "FREIGHT WINDOW: TOMORROW, NOON.", 360),
        sign("hobford_board_2", 2090, g - 170, "LOST: ONE SPECKLED HEN. ASK AT THE INN.", 420),
        sign("hobford_board_3", 2090, g - 140, "STRANGERS AT THE GATE: SEE THE GATE OFFICE.", 440),
        # On the guild's first floor, the plaster between its windows and
        # the gallery's rail.
        *slate("hobford_sign_guild", 1680, u - 157, "ADVENTURERS' GUILD", 260),
        open_edge("hobford_to_east_farm", "east to the farm", w - WALL, g, FARM, "east_farm_from_hobford"),
        start(rid, 120, g),
    ]
    return build(rid, e, VILLAGE_NAME.upper(), VILLAGE_MUSIC,
                 extra=spatial_backdrop(rid) + '\n    entity_identity_fields: {"NpcSpawn": "character_id"},')


def downtown():
    """The inhabited lanes under Hobford and the road to the mill."""
    w, h, g = COUNTRY_W, LOW_H, LOW_FLOOR
    left, right = DOWNTOWN_SHAFT
    e = [
        *walls(w, g, west=[g]),
        solid("downtown_paving", 0, g, w, h - g),
        solid("downtown_roof_west", 0, 0, left, 64),
        solid("downtown_roof_east", right, 0, w - right, 64),
        edge("downtown_from_millstream", "west to the mill", 0, g, MILLSTREAM, "millstream_to_downtown"),
        shaft_exit("downtown_to_hobford", "stairs to the street", DOWNTOWN_SHAFT, 0,
                   VILLAGE, "hobford_to_downtown"),
        *shaft_steps(DOWNTOWN, "downtown_stair", DOWNTOWN_SHAFT, g,
                     (464, 416, 368, 320, 272, 224, 176, 128)),
        # The banks have uneven sides. The first row closes the gaps between
        # the banks of the second row.
        *[object_art("fantasy_cave_slate_wall", x, g, 480, g - 64,
                     name=f"slate bank {x}") for x in (*range(240, w - 480, 480), *range(0, w, 480))],
        # Each facade includes its roof. Keep doors clear of porch posts and windows.
        *[part for home, label, look, left, width, height, door, sign in (
            ("hobford_schoolhouse", "SCHOOLHOUSE", "hill_village_guild_hall", 450, 264, 260, 588, 588),
            ("hobford_tailor_home", "PURL & BOBBIN", "hill_village_upper_cottage", 1298, 240, 220, 1467, 1438),
            ("hobford_practice_yard", "PRACTICE YARD", "hill_village_smithy", 2150, 244, 190, 2268, 2286),
        ) for part in (
            house_prop(look, left, g, width, height, name=f"{home} front", structure=True),
            front(home, door, g),
            *slate(f"{home}_sign", sign, g - 124, label, 120),
        )],
        object_art("hill_guild_banner_blue", 498, g - 38, 32, 86, name="school banner", flip_y=True),
        object_art("fantasy_wall_chart", 619, g - 49, 76, 47, name="school map"),
        *[part for n, x in enumerate((422, 737, 1312, 1750, 2140))
          for part in lamp(f"river_road_{n}", x, g - 152, g)],
        *[house_prop("fantasy_joinery_post_tall", x, g, 18, 382, name=f"stair post {x}", structure=True)
          for x in (1904, 2078)],
        *[house_prop("fantasy_joinery_knee", 1920, y + 42, 34, 35,
                     name=f"stair knee {y}", structure=True) for y in (176, 272, 368, 464)],
        *[house_prop("fantasy_joinery_knee", 2046, y + 42, 34, 35,
                     name=f"east stair knee {y}", structure=True, flip_x=True) for y in (224, 320, 416)],
        *stake_board("downtown_sign_west", 190, g, "THE MILL", "RIVER ROAD"),
        *stake_board("downtown_sign_town", 1636, g, "UP TO HOBFORD", "USE THE STAIRS"),
        *[house_prop("fantasy_joinery_post", x, g, 24, 198, name=f"tailor stall post {n}", structure=True)
          for n, x in enumerate((804, 1264))],
        house_prop("fantasy_joinery_walk_long", 796, g - 172, 500, 24, name="tailor stall lintel", structure=True),
        house_prop("fantasy_wall_textile", 852, g - 76, 69, 81, name="Purl's green cloth"),
        house_prop("fantasy_wall_textile", 1210, g - 71, 55, 68, name="Purl's smaller cloth"),
        house_prop("fantasy_trestle", 1116, g, 94, 42, name="Purl's work table", structure=True),
        house_prop("household_sewing_machine", 1136, g - 42, 54, 34, name="Purl's sewing machine"),
        house_prop("fantasy_textile_rack", 950, g, 112, 81, name="Purl's bolts of cloth", structure=True),
        *slate("downtown_tailor_sign", 1050, g - 170, "PURL'S MENDING", 180),
        *[object_art("hill_oil_crate", x, g, 40, 40) for x in (336, 377)],
        # One crate by the river road is somebody's cache: break it.
        breakable_prop("downtown_cache_crate", "hill_oil_crate", 1760, g, 40, 40,
                       respawn="Persistent", reward="Currency", reward_amount=6),
        *[torch(f"downtown_lamp_{n}", x, g - 100, radius=430)
          for n, x in enumerate((320, 760, 1200, 1670, 2200))],
        npc("npc_hobford_purl", "hobford_purl", "Talk to Purl", 1088, g, brain="walks_to_town", w=48, h=40),
        mark("hobford_tailor_workshop", 1056, g - 1),
        mark("purl_machine", 1163, g - 1),
        mark("purl_bolts", 985, g - 1),
        start(DOWNTOWN, 1900, g),
    ]
    # Laid limestone in lamplight: a street that people built, not a cave.
    return build(DOWNTOWN, e, "HOBFORD DOWNTOWN", VILLAGE_MUSIC, look="math_undercroft", bg="#241f1c",
                 extra='\n    darkness: 36,\n    ambient: "#51433d",')


#: The trophy room's floor and the underside of its ceiling, and where the
#: plate's field begins (`hill_guild_trophy_room` is drawn on these).
TROPHY_FLOOR, TROPHY_CEILING, PLATE_X = 384, 64, 480
#: The trophy room's walls: as thick as its picture's margin.
GUILD_SIDE = 32


def guild_room():
    """THE TROPHY ROOM. The guild's top floor, where somebody fitted the
    gravity plate off the freight upside down. By the door all is as it
    should be; over the plate down is up, so the guild furnished the ceiling
    and hung its trophies on the floor. Walk onto the plate and fall to the
    ceiling; walk off it and drop back by the door. Nothing on the way to
    anywhere goes through it."""
    rid = GUILD
    w, h, f, ceil = GUILD_W, GUILD_H, TROPHY_FLOOR, TROPHY_CEILING
    e = [
        solid("ceiling", 0, 0, w, ceil),
        solid("floor", 0, f, w, h - f),
        # The walls are the room picture's own (it spans 32..w - 32).
        solid("west_wall", 0, ceil, GUILD_SIDE, f - ceil),
        solid("east_wall", w - GUILD_SIDE, ceil, GUILD_SIDE, f - ceil),
        piece("hill_guild_trophy_room", GUILD_SIDE, ceil),
        piece("hill_guild_counter", 175, 333),
        piece("hill_guild_register", 214, 308),
        piece("hill_guild_coat_stand", 347, 282),
        piece("hill_guild_ceiling_rug", 698, ceil),
        piece("hill_guild_ceiling_table", 768, ceil + 3),
        # One upright chair, hung by its feet on either side of the table.
        piece("hill_guild_chair", 722, ceil + 3, px=4, name="hill_guild_ceiling_chair_left", flip_y=True),
        piece("hill_guild_chair", 937, ceil + 3, px=4, name="hill_guild_ceiling_chair_right", flip_x=True, flip_y=True),
        piece("hill_guild_tankard", 835, ceil + 47),
        piece("hill_guild_chandelier", 603, f - 84),
        piece("hill_guild_banner_blue", 1031, f - 158),
        piece("hill_guild_banner_red", 1151, f - 158),
        piece("hill_guild_helmet_display", 732, f - 150),
        piece("hill_guild_cloud_jar", 915, f - 140, id="hobford_guild_cloud_jar",
              breakable=True, respawn="OnRoomReload"),
        threshold("guild_to_hobford", "Out onto the gallery", 88, f,
                  VILLAGE, "hobford_to_guild", "hobford_iron"),
        entity("GravityZone", PLATE_X, ceil, w - GUILD_SIDE - PLATE_X, f - ceil, id="guild_upside_down_plate",
               name="the plate fitted upside down", dir="up", oscillate_amplitude=0.0, oscillate_freq=1.0),
        # What the guild keeps up there, for whoever walks on its ceiling.
        entity("PickupSpawn", 860, ceil + 4, 24, 24, name="the guild's float", kind="currency:30"),
        entity("PickupSpawn", 1120, ceil + 4, 24, 24, name="a lost tip", kind="currency:10"),
        sign("guild_sign_book", 240, f - 120, "MEMBERS SIGN THE BOOK. CLERK UPSTAIRS.", 360),
        sign("guild_sign_plate", 640, ceil + 80, "GRAVITY PLATE (IMPORTED). THIS SIDE UP.", 400),
        sign("guild_sign_trophies", 960, f - 200, "PLEASE DO NOT HANG ON THE TROPHIES.", 360),
        start(rid, 160, f),
    ]
    return build(rid, e, "THE TROPHY ROOM", VILLAGE_MUSIC, look=WORKSHOP_LOOK, bg=BG)


# ------------------------------------------------------------ the woods

#: The hollow oak: a climb up inside its trunk to a nook (a secret).
HOLLOW = [(1700, LOW_FLOOR - 64), (1600, LOW_FLOOR - 128), (1700, LOW_FLOOR - 192)]


#: The woods' two ways east. Below, the forest floor dips into a brook
#: gully (GULLY: x0, x1, its bed). Above, the rangers' high walk: a root,
#: the fallen trunk, two steps, a deck over the gully, a deck against the oak,
#: the deck east of the oak, and the lookout over the trail (x0,
#: x1, top). Each is one jump up or a drop from the one before. The turf shelves
#: follow the tree crowns.
GULLY = (704, 1104, LOW_FLOOR + 64)
CANOPY = [
    ("fallen_trunk", 416, 656, LOW_FLOOR - 112),
    ("low_branch", 592, 752, LOW_FLOOR - 160),
    ("high_branch", 832, 992, LOW_FLOOR - 208),
    ("crown_walk", 1056, 1344, LOW_FLOOR - 240),
    ("oak_crown", 1424, 1584, LOW_FLOOR - 256),
    ("east_crowns", 1856, 2016, LOW_FLOOR - 240),
]
LOOKOUT = (2096, 2256, LOW_FLOOR - 176)


def woods():
    """The stream route and the higher route through the tree crowns."""
    rid = WOODS
    w, h, g = COUNTRY_W, LOW_H, LOW_FLOOR
    gx0, gx1, bed = GULLY
    lx0, lx1, lookout = LOOKOUT
    check_reach(rid, [("floor", g), ("root", g - 48)] + [(name, top) for name, _, _, top in CANOPY])
    check_reach(rid, [("gully", bed), ("floor", g)])
    check_reach(rid, [("floor", g), *[(f"hollow {n}", y) for n, (_, y) in enumerate(HOLLOW)], ("east crowns", CANOPY[-1][3])])
    e = [
        solid("floor_west", 0, g, gx0, h - g),
        solid("gully_bed", gx0, bed, gx1 - gx0, h - bed),
        water(f"{rid}_brook", gx0, bed - 24, gx1 - gx0, 24),
        solid("floor_east", gx1, g, w - gx1, h - g),
        ledge("woodland_brook_bridge", gx0 - 32, g, gx1 - gx0 + 64),
        supports(gx0, g, gx1 - gx0, bed - g, rails=False),
        open_edge("woods_from_lane", "back to Hobford Lane", 0, g, WORKSHOP, "lane_to_woodland"),
        solid("root_1", 304, g - 48, 80, 48),
        piece("hill_woods_root", 304, g - 48, name="root 1"),
        hillside(540, bed, 1220, 306),
        *[part for name, x0, x1, top in CANOPY for part in shelf(name, x0, top, x1 - x0)],
        piece("hill_woods_fallen_trunk", CANOPY[0][1], CANOPY[0][3], name="the fallen trunk"),
        entity("ChestSpawn", 1180, CANOPY[3][3] - 58, 76, 58, name="a magpie's hoard", reward="currency:12"),
        # A spider in the crowns, beside the magpie's hoard: the canopy's
        # fight. In the brook, frogs; a slug on the dry bank above it.
        enemy("woods_crown_spider", "giant_spider", 1300, CANOPY[3][3], 58, 45),
        *[entity("NpcSpawn", x - 10, bed - 15, 20, 15, patrol_radius=48, character_id="wild_frog",
                 brain_override="patrol_peaceful") for n, x in enumerate((820, 980), start=1)],
        slug(rid, 1, gx1 + 120, g),
        npc("faerie", "fantasy_woodland_faerie", "Talk to the woodland faerie", 1290, g - 22,
            brain="turn_to_visitors", w=24, h=32),
        *[part for n, (x, y) in enumerate(HOLLOW) for part in shelf(f"hollow_oak_{n}", x, y, 96)],
        piece("hill_woods_hollow_oak", 1440, 20),
        entity("PickupSpawn", 1740, HOLLOW[-1][1] - 28, 24, 24, name="a can of oil", kind="health:2"),
        hen(rid, 1, 1880, g, dialogue="hobford_lost_hen"),
        # The ranger, short of the lookout over the trail. No goblin is on
        # the way to Hobford: the raid has been, and the next are past the
        # burial hills (Jon, 2026-12-22).
        npc("npc_valley_ranger", "valley_ranger", "Talk to the ranger", 1980, g),
        *shelf("trail_lookout", lx0, lookout, lx1 - lx0),
        entity("PickupSpawn", (lx0 + lx1) // 2 - 12, lookout - 28, 24, 24, name="a coin on the lookout", kind="currency:3"),
        open_edge("woods_to_meadow", "out into the meadow", w - WALL, g, MEADOW, "meadow_from_woods"),
        start(rid, 120, g),
    ]
    return build(rid, e, f"{VILLAGE_NAME.upper()} WOODS", COUNTRY_MUSIC, look=WOODS_LOOK, dangerous=True,
                 extra=spatial_backdrop(rid))


# --------------------------------------------------------- the salt run

#: The way from the arch across the channel to the boss door.
RUN_FLOOR = [
    (0, 320, 192), (320, 480, 240), (480, 640, 288), (640, 800, 336),
    (800, 1504, 400),
    (1504, 1696, 352), (1696, 2400, 352), (2400, 3104, 400), (3104, 3456, 448), (3456, 4096, 400),
]
#: Headroom over the run's floor: a jump and a body under the roof.
RUN_HEADROOM = 192
#: The first crystal is 62 px above the floor. Each bounce reaches the next step.
BRINE_CRYSTALS = [(198, 466), (268, 334)]
BRINE_SHELF = (344, 464, 288)
#: The channel's water: ankle deep.
RACE = (800, 1504, 32)
#: The surveyors' chimney (story: the salt mine's hidden pogo challenge for
#: an early gate authorization device, with the base kit and independent of
#: the slug and the strongbox): over the dip in the run (floor 448), a dark
#: opening in the roof. Its funnel (x0, x1, top) is open over the first
#: crystal; the chimney (x0, x1, top) goes on up to a niche (x0, x1, top).
#: Each crystal is a pogo up from the one before (a jump's feet rise 83, a
#: pogo's 165, measured in the brine cavern).
CHIMNEY_DIP = (3104, 3456, 448)
CHIMNEY_FUNNEL = (3168, 3328, 128)
CHIMNEY = (3232, 3328, 16)
CHIMNEY_CRYSTALS = [(3176, 384), (3248, 250)]
CHIMNEY_NICHE = (3232, 3328, 112)
#: The smugglers' lamps, west of the well and none past it (the hatch's
#: sign says so): (x, y of the bracket's top). Each is a lantern on its
#: bracket and the light it gives (`LightSource`, DR2). Each hangs on the
#: wall over dry floor, a little over a body's head, where the smugglers
#: could reach to light it: the two by the race stand at either bank of the
#: channel, which they light across, not over the water.
LAMPS = [(250, 92), (680, 186), (1540, 200), (1808, 224), (2688, 216)]
LAMP_RADIUS = 260


def lamp(n, x, y, ground):
    """Set the bracket in a post and center the light on the glass."""
    return [
        house_prop("fantasy_joinery_post_tall" if ground - y > 200 else "fantasy_joinery_post", x - 12, ground, 15, ground - y + 6,
                   name=f"lamp post {n}", structure=True),
        piece("hill_salt_run_lantern", x, y, name=f"lantern {n}"),
        entity("LightSource", x + 15 - 16, y + 26 - 16, 32, 32, name=f"salt_run_lamp_{n}", radius=float(LAMP_RADIUS),
               color="#ffc070", intensity=0.95),
    ]


#: The run is dark: it is under the hill (dark rooms, DR1).
UNDERGROUND_DARK = '\n    darkness: 75,\n    ambient: "#0a0806",'
MINE_LIGHT = '\n    darkness: 72,\n    ambient: "#181421",'
BARROW_LIGHT = '\n    darkness: 55,\n    ambient: "#291e19",'
#: The slug's cavern: dim, and light enough to read a wide fight by, also at a
#: quality with no lamps.
CAVERN_LIGHT = '\n    darkness: 34,\n    ambient: "#1d2a33",'
TOMB_LIGHT = '\n    darkness: 44,\n    ambient: "#26212c",'


def salt_adit():
    """Under the gallery: west to the falls, east to the workings."""
    w, h, g = ADIT_W, LOW_H, ADIT_FLOOR
    dx = ROOMS_AT[WORKSHOP][0][0] - ROOMS_AT[SALT_ADIT][0][0]
    shaft = tuple(x + dx for x in MINE_SHAFT)
    e = [
        solid("rock_face", 0, 0, WALL, g - 160),
        solid("lower_road", 0, g, w, h - g),
        edge("adit_to_falls", "Toward the falls", 0, g, FALLS, "falls_to_adit", h=160),
        edge("adit_to_run", "Into the workings", w - WALL, g, SALT_RUN, "salt_run_from_adit", h=192),
        shaft_exit("adit_to_gallery", "Up to the mine's mouth", shaft, 0, WORKSHOP, "gallery_to_adit"),
        *shaft_steps(SALT_ADIT, "adit_to_gallery", shaft, g, (128,)),
        entity("LightSource", sum(shaft) // 2 - 16, 8, 32, 32, name="light from the gallery", radius=240.,
               color="#ffc070", intensity=.9),
        # The gallery above goes on here in the same timber, a little larger
        # for the higher roof; its lanterns are in the picture.
        *[house_prop("hill_salt_gallery", x, g, 480, 192, name=f"adit timbers {x}", structure=True) for x in (0, 480)],
        *[entity("LightSource", x - 16, g - 138, 32, 32, name=f"adit lantern {x}", radius=190.,
                 color="#ffb25b", intensity=.9) for x in (112, 352, 592, 832)],
        *slate("adit_daylight", 472, g - 82, "DAYLIGHT: JUMP UP", 180),
        house_prop("history_salt_slabs", 186, g, 86, 46, name="abandoned salt"),
        start(SALT_ADIT, 660, g),
    ]
    return build(SALT_ADIT, e, "THE SALT ADIT", "vault_in_the_dark", look="cave", bg="#0c0a08",
                 extra=MINE_LIGHT)


#: Lights over the pit, one at each root.
PIT_LIGHTS = tuple(SLUG_X + dx for dx in ROOT_OFFSETS)
#: Where the party stands in the pit, west of the slug: the first wakes it.
PIT_MARKS = (648, 588, 528, 468, 408)


def slug_boss(encounter, x, floor, **fields):
    return entity("BossSpawn", x - SLUG_W // 2, floor - SLUG_H, SLUG_W, SLUG_H, name="Great Puppy Slug",
                  brain="PhaseScript:great_puppy_slug", encounter_id=encounter, **fields)


def salt_pit():
    """The lower part of each root is a loose object that the slug can eat."""
    return [
        solid("gallery", WALL, 304, 176 - WALL, 224),
        *[entity("BreakablePogoOrb", x, top, 64, 54, name=f"salt crystal {n}", max_hp=2,
                 respawn="AfterSeconds:8.0", look="salt_spring")
          for n, (x, top) in enumerate(BRINE_CRYSTALS, start=1)],
        *[object_art("salt_carrot_root", x - 15, 310, 30, 262, name=f"deep root {x}")
          for x in (SLUG_X + dx for dx in ROOT_OFFSETS)],
        # Cut salt at the walls and under the roots, for a floor this long.
        *[house_prop("history_salt_slabs", x, 528, 60, 32, name=f"pit salt {n}")
          for n, x in enumerate((592, 1090, 1400), start=1)],
        object_art("salt_chalk_lunch", 24, 114, 118, 36),
        object_art("salt_carrot_tip", 148, 138, 30, 90, name="a short root"),
    ]


def hall_slug_cavern():
    """Use the same gallery, pit and roots as the mine."""
    at, (w, h) = ROOMS_AT[HALL_SLUG]
    e = [
        solid("west_end", 0, 0, WALL, h),
        solid("roof", WALL, 0, w - WALL, 48),
        solid("east_end", PIT_BARS, 48, w - PIT_BARS, 480),
        solid("pit_floor", 0, 528, w, h - 528),
        *salt_pit(),
        slug_boss(HALL_SLUG_BOSS, SLUG_X, 528),
        torch("hall_slug_door_lamp", 84, 148, 230),
        *[torch(f"hall_slug_cavern_light_{n}", x, 332, 340) for n, x in enumerate(PIT_LIGHTS)],
        door(HALL_SLUG_ENTRY, "back to the hall", 48, 304, HALL, HALL_SLUG_DOOR),
        start(HALL_SLUG, 108, 304),
    ]
    return HALL_SLUG, room(HALL_SLUG, e, at=at, size=(w, h), biome="cave", music="vault_in_the_dark",
                           bg="#0c0a08", title="THE GREAT PUPPY SLUG (PRACTICE)", generator=GENERATOR,
                           extra=TOMB_LIGHT + "\n    practice: true,")


HALL_SLUG_YAML = f"""level_id: {HALL}
entities:
  - type: LoadingZone
    px: [498, 240]
    size: [48, 96]
    fields:
      id: {HALL_SLUG_DOOR}
      name: "to the Great Puppy Slug"
      activation: Door
      target_room: {HALL_SLUG}
      target_zone: {HALL_SLUG_ENTRY}
      bidirectional: true
  - type: Switch
    px: [547, 304]
    size: [24, 32]
    fields:
      id: hall_great_puppy_slug_life_switch
      name: "Great Puppy Slug life switch"
      prompt: "Revive or defeat the Great Puppy Slug"
      target_encounter: {HALL_SLUG_BOSS}
      action: BossLife
"""


def salt_run():
    """The salt workings under the foothills, with an old miners' way out."""
    rid = SALT_RUN
    _, (w, h) = ROOMS_AT[rid]
    floors = [("arch", RUN_FLOOR[0][2])] + [(f"floor {n}", top) for n, (_, _, top) in enumerate(RUN_FLOOR[1:])]
    check_reach(rid, floors)
    # And back: west from the channel up the steps to the arch.
    check_reach(rid, [(n, top) for n, top in reversed(floors)])
    e = [solid("east_end", w - WALL, 0, WALL, h)]
    for n, (x0, x1, top) in enumerate(RUN_FLOOR):
        e.append(solid(f"floor_{n}", x0, top, x1 - x0, h - top))
        roof = top - RUN_HEADROOM
        if (x0, x1, top) == CHIMNEY_DIP:
            # The roof with the surveyors' chimney in it.
            fx0, fx1, ftop = CHIMNEY_FUNNEL
            cx0, cx1, ctop = CHIMNEY
            e += [solid(f"roof_{n}_west", x0, 0, fx0 - x0, roof),
                  solid(f"roof_{n}_funnel", fx0, 0, cx0 - fx0, ftop),
                  solid(f"roof_{n}_chimney_top", cx0, 0, cx1 - cx0, ctop),
                  solid(f"roof_{n}_east", cx1, 0, x1 - cx1, roof)]
            continue
        if roof > 0:
            e.append(solid(f"roof_{n}", x0, 0, x1 - x0, roof))
    x0, x1, depth = RACE
    race_top = next(top for a, _, top in RUN_FLOOR if a == x0)
    e += [
        edge("salt_run_from_adit", "Back up to the cliff", 0, 192, SALT_ADIT, "adit_to_run", h=192),
        *lamp("adit", 112, 32, 192),
        *stake_board("mine_direction", 400, 240, "BRINE CHANNEL", "FOREST EXIT EAST"),
        *[house_prop("history_salt_slabs", x, top, 60, 32, name=f"cut salt {n}")
          for n, (x, top) in enumerate(((532, 288), (1548, 352), (2496, 400)))],
        ledge("brine_walk", x0, 352, x1 - x0),
        supports(x0, 352, x1 - x0, 48, rails=False),
        # Past the well the light is the one you carry: a lantern from
        # Temper's (the story's purchasable lantern superseded the spare one
        # that lay here), or the party's on their trip.
        water(f"{rid}_race", x0, race_top - depth, x1 - x0, depth),
        # Toads in the race's water, in the dark.
        *[entity("NpcSpawn", x - 10, race_top - 14, 20, 14, patrol_radius=48, character_id="wild_toad",
                 brain_override="patrol_peaceful") for n, x in enumerate((1000, 1300), start=1)],
        enemy("salt_run_rat", "giant_rat", 1820, 352, 40, 32),
        enemy("salt_run_elemental_first", "salt_elemental", 2200, 352, 40, 64),
        entity("EnemySpawn", 2714, 209, 78, 45, name="salt_run_ceiling_spider",
               character_id="giant_spider", grounding="Ceiling", respawn="OnRoomReenter"),
        enemy("salt_run_elemental_pair_a", "salt_elemental", 3520, 400, 40, 64),
        enemy("salt_run_elemental_pair_b", "salt_elemental", 3680, 400, 40, 64),
        enemy("salt_run_plague_rat", "plague_rat", 3740, 400, 60, 50),
        # Under the inn, the smugglers' tally on the wall.
        sign("salt_run_sign_tally", 2100, 352 - 150, "IN CHALK: 112 SACKS. 0 TOLLS.", 360),
        # The surveyors' chimney: in the dark, a chalk arrow is all that says so.
        sign("salt_run_sign_chimney", CHIMNEY_FUNNEL[0] - 48, CHIMNEY_DIP[2] - 112, "IN CHALK: AN ARROW, UP.", 240),
        *[entity("BreakablePogoOrb", x, top, 64, 54, name=f"chimney crystal {n}", max_hp=2,
                 respawn="AfterSeconds:4.0", look="salt_spring")
          for n, (x, top) in enumerate(CHIMNEY_CRYSTALS, start=1)],
        ledge("surveyors_niche", CHIMNEY_NICHE[0], CHIMNEY_NICHE[2], CHIMNEY_NICHE[1] - CHIMNEY_NICHE[0]),
        entity("PickupSpawn", (CHIMNEY_NICHE[0] + CHIMNEY_NICHE[1]) // 2 - 16, CHIMNEY_NICHE[2] - 28, 32, 28,
               name="a gate authorization device", kind=f"item:{GATE_DEVICE}", respawn="Never",
               sprite="barrow_salvage_receiver"),
        *[part for n, (x, y) in enumerate(LAMPS) for part in lamp(n, x, y, next(top for a, b, top in RUN_FLOOR if a <= x < b))],
        entity("PickupSpawn", 3820, 400 - 28, 24, 24, name="a lost wage packet", kind="currency:30"),
        mark("salt_mine_boss_approach", 3850, 399),
        # Where the party takes the key and opens the door when nobody is with it.
        mark("salt_mine_key_side", 3916, 399),
        mark("salt_mine_door_side", 4048, 399),
        entity("ChestSpawn", 3879, 313, 114, 87, name="the salt mine key chest",
               reward="item:saltminekey", look="boss_chest", renews=False),
        object_art("boss_door_frame", 4016, 400, 80, 140),
        door("salt_run_boss_door", "The chained door", 4032, 400, SALT_CAVERN, "salt_cavern_west"),
        start(rid, 238, RUN_FLOOR[0][2]),
    ]
    return build(rid, e, "THE SALT MINE", "vault_in_the_dark", look="cave", bg="#0c0a08", dangerous=True,
                 extra=MINE_LIGHT)


def salt_cavern():
    """The gallery lets the party drop in even during the fight."""
    rid = SALT_CAVERN
    _, (w, h) = ROOMS_AT[rid]
    e = [
        solid("west_end", 0, 0, WALL, h),
        solid("east_end", w - WALL, 0, WALL, h),
        solid("roof", WALL, 0, PIT_BARS - WALL, 48),
        *salt_pit(),
        solid("pit_floor", 0, 528, w, h - 528),
        solid("vault_roof", PIT_BARS, 0, w - PIT_BARS, 304),
        entity("LockWall", PIT_BARS, 304, 16, 224, id="salt_cavern_bars", name="the cutters bars",
               gated_by=f"boss.cleared {SLUG_ENCOUNTER}", look="temple_gate_iron"),
        door("salt_cavern_west", "The mine", 48, 304, SALT_RUN, "salt_run_boss_door"),
        door("salt_cavern_east", "The roots", PIT_BARS + 112, 528, SALT_ROOTS, "salt_roots_west"),
        *[mark(f"salt_mine_slug_{n}", x, 527) for n, x in enumerate(PIT_MARKS)],
        start(rid, 108, 304),
        torch("gallery_light", 84, 148, 230),
        *[torch(f"salt_run_cavern_light_{n}", x, 332, 340) for n, x in enumerate(PIT_LIGHTS)],
        torch("vault_light", PIT_BARS + 52, 358, 180),
        slug_boss(SLUG_ENCOUNTER, SLUG_X, 528, respawn="OnRest"),
        ledge("salt_cutters_shelf", BRINE_SHELF[0], BRINE_SHELF[2], BRINE_SHELF[1] - BRINE_SHELF[0]),
        entity("PickupSpawn", (BRINE_SHELF[0] + BRINE_SHELF[1]) // 2 - 12, BRINE_SHELF[2] - 28, 24, 24,
               name="a health cell in a brine jar", kind="item:healthcell", respawn="Persistent"),
        # Renewable treasure (story: the salt mine): the cutters restock
        # their strongbox, so it is full again after Scout rests.
        entity("ChestSpawn", PIT_BARS + 16, 470, 76, 58, name="the salt-cutters' strongbox",
               reward="currency:40", renews=True),
        sign("salt_run_sign_strongbox", PIT_BARS + 42, 384, "CUTTERS' SHARE. RESTOCKED EACH REST.", 256),
    ]
    return build(rid, e, "THE BRINE CAVERN", "vault_in_the_dark", look="cave", bg="#0c0a08", dangerous=True,
                 extra=CAVERN_LIGHT)


def salt_roots():
    """The steps lead to the survey seam and the forest."""
    rid = SALT_ROOTS
    check_reach(rid, [("door", 304), ("step", 256), ("seam", 192)])
    _, (w, h) = ROOMS_AT[rid]
    e = [
        solid("west_end", 0, 0, WALL, h),
        solid("east_end", w - WALL, 0, WALL, h),
        solid("lower_step", 0, 304, 176, h - 304),
        solid("upper_step", 176, 256, 176, h - 256),
        solid("survey_floor", 352, 192, w - 352, h - 192),
        door("salt_roots_west", "The brine cavern", 48, 304, SALT_CAVERN, "salt_cavern_east"),
        start(rid, 104, 304),
        *lamp("roots", 24, 152, 304),
        house_prop("history_salt_slabs", 212, 256, 60, 32, name="cut salt 3"),
        *stake_board("mine_ascent", 284, 256, "TO THE FOREST", "UP THE STEPS"),
        mark("salt_mine_entry_watch", 440, 191),
        mark("salt_mine_supply_stop", 520, 191),
        mark("salt_mine_sample", 600, 191),
        mark("salt_mine_middle_watch", 680, 191),
        mark("salt_mine_forward_watch", 760, 191),
        *lamp("survey", 574, 72, 192),
        house_prop("history_salt_slabs", 614, 192, 78, 41, name="A freshly cut salt seam"),
        piece("hill_salt_run_ladder", w - WALL - 112, 0, name="the roots ladder"),
        torch("salt_run_roots_light", w - WALL - 130, 96, 176),
        entity("LoadingZone", w - WALL - 112, 96, 48, 96, id="salt_run_to_ridge", name="Up to the raised forest",
               activation="Door", target_room=VIADUCT, target_zone="ridge_to_salt_run",
               bidirectional=True, presentation="SceneArt"),
        *stake_board("mine_oak_exit", w - 232, 192, "FOREST EXIT", "INTERACT"),
    ]
    return build(rid, e, "THE SALT MINE", "vault_in_the_dark", look="cave", bg="#0c0a08", dangerous=True,
                 extra=MINE_LIGHT)


#: The iron mine's floors, west to east: (x0, x1, top). Between 1200 and 1488
#: is the stope's bank (`slope`), which is its own ground.
IRON_FLOORS = [(0, 560, 448), (560, 1040, 384), (1040, 1200, 448), (1488, 1696, 560), (1696, 2016, 448)]
#: The boards left over its flooded stope: (x0, x1). Each gap is a run and a
#: jump (112); a miss is a wade back up the bank.
IRON_BOARDS = [(1312, 1392), (1504, 1584)]


def iron_mine():
    """The old iron mine under the meadow: worked out and let go. West, a
    spur the rats have. East, a flooded stope crossed on what is left of its
    staging, to the last shift's pay box. Optional, and made for one jump."""
    rid = IRON_MINE
    _, (w, h) = ROOMS_AT[rid]
    shaft = tuple(x + ROOMS_AT[MEADOW][0][0] - ROOMS_AT[rid][0][0] for x in IRON_SHAFT)
    walk = 448
    check_reach(rid, [("spur", walk), ("landing", 384)])
    foot = lambda x: min(560, walk + round((x - 1200) * 112 / 288) + 6)
    gaps = [b - a for a, b in zip([1200, *(x1 for _, x1 in IRON_BOARDS)], [*(x0 for x0, _ in IRON_BOARDS), 1696])]
    if max(gaps) > 112:
        raise SystemExit(f"{rid}: a gap over the stope is more than one jump: {gaps}")
    e = [
        *[solid(f"floor_{n}", x0, top, x1 - x0, h - top) for n, (x0, x1, top) in enumerate(IRON_FLOORS)],
        solid("west_end", 0, 0, WALL, walk),
        solid("east_end", w - WALL, 0, WALL, walk),
        # The spur is low; the stope goes up to the old stopes' roof.
        solid("roof_west", 0, 0, 560, 256),
        solid("roof_landing_west", 560, 0, shaft[0] - 560, ROOF),
        solid("roof_landing_east", shaft[1], 0, 1040 - shaft[1], ROOF),
        solid("roof_walk", 1040, 0, 160, 256),
        solid("roof_stope", 1200, 0, 496, 128),
        solid("roof_east", 1696, 0, w - 1696, 224),
        *[object_art("fantasy_cave_granite_wall", x, h, 877, 640, name=f"mine rock {n}") for n, x in enumerate((0, 570, 1139))],
        shaft_exit("iron_mine_to_meadow", "Up to the meadow", shaft, 0, MEADOW, "meadow_to_iron_mine"),
        *shaft_steps(rid, "iron_mine_to_meadow", shaft, 384, (320, 256, 192, 128)),
        water(f"{rid}_stope", 1440, 540, 256, 20),
        # The near side is a bank: a body that misses walks back out of the water.
        slope("stope_bank", 1200, walk, 1488, 560),
        *[part for n, (x0, x1) in enumerate(IRON_BOARDS)
          for part in (ledge(f"stope_board_{n}", x0, walk, x1 - x0),
                       *(house_prop("fantasy_joinery_post", x, foot(x), 15, foot(x) - walk, name=f"stope post {n} {x}", structure=True)
                         for x in (x0 + 4, x1 - 19)))],
        enemy("iron_mine_rat", "giant_rat", 250, walk, 40, 32),
        entity("NpcSpawn", 1590, 546, 20, 14, patrol_radius=48, character_id="wild_toad", brain_override="patrol_peaceful"),
        entity("PickupSpawn", 72, walk - 28, 24, 24, name="a miner's dropped coins", kind="currency:8"),
        entity("ChestSpawn", 1850, walk - 58, 76, 58, name="the last shift's pay box", reward="currency:30"),
        object_art("hill_freight_crates", 420, walk, 106, 68, name="ore crates"),
        *lamp("spur", 330, walk - 150, walk),
        *lamp("landing", 1016, 384 - 160, 384),
        *lamp("walk", 1130, walk - 150, walk),
        *lamp("pay", 1760, walk - 150, walk),
        *slate("iron_mine_notice", 906, 384 - 84, "SEAM LOST. WATER EAST", 180),
        start(rid, 900, 384),
    ]
    return build(rid, e, "THE OLD IRON MINE", "vault_in_the_dark", look=RIVER_ROCK, bg="#0c0a08", dangerous=True, extra=MINE_LIGHT)


# -------------------------------------------------------------- the fell

# Each prop's width and the ground position at the center of its image.
DRESSING = {
    "hill_fell_rocks": (128, 52),
    "hill_fell_gorse": (96, 52), "hill_fell_gorse_slope": (96, 52),
}


def dress(kind, x, ground, n, *, name=None, **fields):
    """Dressing piece `kind` whose middle stands at `x` on `ground`."""
    width, foot = DRESSING[kind]
    return piece(kind, x - width // 2, ground - foot,
                 name=name or f"fell {kind.removeprefix('hill_fell_')} {n}", **fields)


#: The wind pump's boards (`hobford_farm_props.PUMP_BOARDS`): x0 and x1 in its
#: frame, and the height over the bank.
PUMP_BOARDS = ((16, 80, 64), (48, 112, 128), (16, 80, 192))


#: The hay barn on the pond's west bank (`hobford_farm_props.BARN_*`): its x,
#: its stacks (x0 and x1 in its frame, height over the bank), its loft and
#: the eave of its roof. The loft is level with the top of the hay wagon.
BARN_X = 1072
BARN_STACKS = ((176, 232, 64), (112, 168, 128))
BARN_LOFT, BARN_EAVE = 176, 240


def hay_road(g, bank, pump):
    """The high road over the pond: from the hay wagon on planks to the barn's
    loft, on the hay sling along its rope, and to the top board of the wind
    pump. The low road goes through the barn and over the pond bridge."""
    loft = bank - BARN_LOFT
    assert loft == g - 64, "the loft is level with the hay wagon"
    check_reach(FARM, [("bank", bank), *[(f"hay stack {up}", bank - up) for _, _, up in BARN_STACKS], ("loft", loft), ("eave", bank - BARN_EAVE)])
    return [
        piece("farm_hay_barn", BARN_X, bank - 300, name="Burdock's hay barn"),
        *[ledge(f"hay_stack_{up}", BARN_X + x0, bank - up, x1 - x0) for x0, x1, up in BARN_STACKS],
        ledge("barn_loft", BARN_X + 16, loft, 224),
        ledge("barn_eave", BARN_X + 8, bank - BARN_EAVE, 240),
        ledge("hay_planks", 768, loft, BARN_X + 16 - 768),
        supports(768, loft, BARN_X + 16 - 768, BARN_LOFT),
        hen(FARM, 9, 1264, loft),
        entity("PickupSpawn", BARN_X + 116, bank - BARN_EAVE - 28, 24, 24, name="a coin in the thatch", kind="currency:12"),
        piece("farm_sling_rope", 1306, loft - 106, name="the sling's rope"),
        entity("MovingPlatform", 1328, loft, 96, 16, id="farm_hay_sling", name="the hay sling",
               speed=72.0, sweep_dx=272.0, one_way=True, visual="farm_hay_sling"),
        torch("barn lantern", BARN_X + 60, bank - 140, radius=220),
    ]


def east_farm():
    """Fields on either side of a pond below the farm road."""
    _, (w, h) = ROOMS_AT[FARM]
    g = LOW_FLOOR
    bank = g + 112
    pump = 1696
    check_reach(FARM, [("bank", bank), *[(f"pump board {up}", bank - up) for _, _, up in PUMP_BOARDS]])
    e = [
        open_edge("east_farm_from_hobford", "west to Hobford", 0, g, VILLAGE, "hobford_to_east_farm"),
        open_edge("east_farm_to_gorge", "on to the gorge bridge", w - WALL, g, FELL, "gorge_from_farm"),
        solid("farm_west_field", 0, g, 752, h - g),
        slope("pond_path_west", 752, g, 1088, bank),
        solid("pond_west_bank", 1088, bank, 224, h - bank),
        solid("pond_bed", 1312, bank + 64, 384, h - bank - 64),
        water("farm_pond", 1312, bank + 12, 384, 52),
        solid("pond_east_bank", 1696, bank, 144, h - bank),
        slope("pond_path_east", 1840, bank, 2176, g),
        solid("farm_east_field", 2176, g, w - 2176, h - g),
        *hay_road(g, bank, pump),
        ledge("farm_pond_bridge", 1296, bank, 416),
        supports(1312, bank, 384, 64),
        *stake_board("east_farm_sign", 280, g, "BURDOCK'S FARM", "POND BELOW"),
        piece("hill_hen_house", 426, g - 64),
        # The hut's turf roof stands a jump up, and a hen has laid on it.
        ledge("farm_hut_roof", 426, g - 64, 176),
        entity("PickupSpawn", 560, g - 64 - 28, 24, 24, name="an egg a hen hid", kind="health:2",
               respawn="OnRoomReload"),
        *[hen(FARM, n, x, g) for n, x in enumerate((240, 484, 642))],
        *[breakable_prop(f"farm_rye_{n}", "fantasy_rye_grass", x, g, 46, 54, respawn="OnRoomReload")
          for n, x in enumerate((174, 220, 554, 2180, 2240))],
        *grass("pond_bank", ((1040, bank), (1728, bank), (1800, bank))),
        # The hay wagon: a hop up from the road, and a hen's way to the roof.
        piece("farm_hay_wagon", 600, g - 96, name="the hay wagon"),
        ledge("hay_wagon_top", 608, g - 64, 128),
        # The wind pump lifts the pond to the fields. Its wheel turns.
        piece("farm_pump_tower", pump, bank - 268, name="the wind pump"),
        piece("farm_pump_wheel", pump, bank - 260 - 64, name="the wind pump's wheel"),
        *[ledge(f"pump_board_{up}", pump + x0, bank - up, x1 - x0) for x0, x1, up in PUMP_BOARDS],
        entity("PickupSpawn", pump + 36, bank - PUMP_BOARDS[-1][2] - 28, 24, 24, name="a coin the wind left", kind="currency:12"),
        piece("farm_fish_leap", 1452, bank + 12 - 66, name="a trout"),
        piece("farm_scarecrow", 2184, g - 118, name="the scarecrow"),
        npc("cow", "hobford_cow", "Look at the cow", 100, g, brain="stand_still", w=96, h=60),
        npc("npc_hobford_burdock", "hobford_burdock", "Talk to Burdock", 690, g, brain="turn_to_visitors", w=52, h=30),
        house_prop("hill_pond_rod", 1142, bank + 13, 184, 70, name="anvil_pond_rod", structure=True),
        house_prop("hill_pond_rod", 1234, bank + 13, 184, 70, name="goose_pond_rod", structure=True),
        mark("hobford_pond_west", 1120, bank - 1),
        mark("hobford_pond_east", 1720, bank - 1),
        start(FARM, 120, g),
    ]
    return build(FARM, e, "THE EAST FARM", COUNTRY_MUSIC, dangerous=True, extra=spatial_backdrop(FARM))


#: The clam divers' store in the gorge's west bank: (x0 of its back wall,
#: top of its roof); its floor is the clam beds' (1056), and its cracked
#: wall (a rock seam) stands at x 272..304, facing the west shelf.
DIVERS_STORE = (176, 976)
DIVERS_WALL_X = 272


def fell():
    """A bridge above the river and footpaths down to the clam beds."""
    w, h, g = FELL_W, FELL_H, FELL_FLOOR
    shelves = [(320, 480, 576), (368, 536, 640), (432, 592, 704),
               (496, 672, 768), (560, 736, 832), (624, 800, 896),
               (688, 864, 960), (768, 984, 1024)]
    river = 1088
    bed = h - 16
    check_reach(FELL, [("river bank", 1056), *[("river steps", y) for _, _, y in reversed(shelves)], ("bridge", g)])
    e = [
        # The west bank, with the clam divers' old store cut into it at the
        # clam beds, walled up: a cracked wall only a bomb breaks (story:
        # bombs open walls swords cannot).
        solid("gorge_west_bank", 0, g, 304, DIVERS_STORE[1] - g),
        solid("gorge_west_bank_low", 0, 1056, 304, h - 1056),
        solid("gorge_west_bank_back", 0, DIVERS_STORE[1], DIVERS_STORE[0], 1056 - DIVERS_STORE[1]),
        entity("BreakablePlatform", DIVERS_WALL_X, DIVERS_STORE[1], 304 - DIVERS_WALL_X, 1056 - DIVERS_STORE[1],
               id="gorge_divers_wall", name="a cracked seam, walled up", look="mine_seam_wall", max_hp=1.0, respawn="Persistent", collision="Solid", trigger="OnHit",
               blast_only=True, break_banner=True),
        entity("ChestSpawn", DIVERS_STORE[0] + 8, 1056 - 58, 76, 58, name="the clam divers' tin", reward="currency:20"),
        # The store's hollow, and the divers' slate on the bank over it.
        object_art("fantasy_cave_wet_wall", DIVERS_STORE[0], 1056, DIVERS_WALL_X - DIVERS_STORE[0], 1056 - DIVERS_STORE[1],
                   name="the divers' store"),
        *slate("gorge_sign_divers", 150, DIVERS_STORE[1] - 52, "DIVERS' STORE. USE POWDER.", 260),
        # A dry recess above the clam beds holds the town's castoffs.
        # Keep the back wall intact until the Barrows passage is open.
        solid("gorge_east_bank", w - 304, g, 304, 832 - g),
        solid("gorge_east_bank_low", w - 304, 992, 304, h - 992),
        solid("salvage_back", w - WALL, 832, WALL, 160),
        solid("gorge_salvage_shelf", w - 528, 992, 224, 64),
        house_prop("fantasy_cave_slate_tile", w - 304, 992, 288, 160, name="gorge_salvage_recess", structure=True),
        object_art("fantasy_cave_granite_fissure", w - 118, 992, 102, 160, name="gorge_salvage_fissure"),
        object_art("fantasy_junk_heap", 1948, 992, 160, 100, name="gorge_junk_heap"),
        object_art("household_vacuum", 1890, 992, 52, 75, flip_x=True),
        object_art("household_toaster", 1844, 992, 38, 30),
        object_art("barrow_salvage_cog", 2112, 992, 40, 44),
        mark("hobford_salvage", 1812, 991),
        open_edge("gorge_from_farm", "back to the East Farm", 0, g, FARM, "east_farm_to_gorge"),
        open_edge("fell_to_moor", "east to the burial hills", w - WALL, g, MOOR, "moor_from_fell"),
        entity("Prop", 160, 480, 1088, 745, name="west face of the gorge", kind="fantasy_barrow_wet_rock_face"),
        entity("Prop", 992, 480, 1088, 735, name="east face of the gorge", kind="fantasy_barrow_wet_rock_face"),
        ledge("burial_road_bridge", 288, g, w - 576),
        supports(304, g, w - 608, river - g),
        *[ledge(f"gorge_west_step_{n}", left, y, right - left)
          for n, (left, right, y) in enumerate(shelves)],
        *[ledge(f"gorge_east_step_{n}", w - right, y, right - left)
          for n, (left, right, y) in enumerate(shelves)],
        solid("gorge_west_shelf", 304, 1056, 680, h - 1056),
        solid("gorge_east_shelf", w - 984, 1056, GORGE_STAIR[0] - (w - 984), h - 1056),
        solid("gorge_salvage_bank", GORGE_STAIR[1], 1056, w - 304 - GORGE_STAIR[1], h - 1056),
        *river_stair("gorge_to_banks", GORGE_STAIR, 1056, h, LOWER_RIVER, "banks_to_gorge", "Down to the clam banks"),
        solid("gorge_river_bed", 984, bed, w - 1968, h - bed),
        water("hobford_gorge_river", 984, river - 8, w - 1968, bed - river + 8),
        solid("gorge_clam_rock", 1072, river - 16, 96, 32),
        *stake_board("gorge_sign", 216, g, "BURIAL HILLS EAST", "CLAM BEDS BELOW"),
        *[object_art("fantasy_cave_rimstone_terrace", x - 8, 1104, 80, 48, name=f"clam bank rock {n}") for n, x in enumerate((756, 860, 1360))],
        *[object_art("hill_oil_crate", x, 1056, 40, 40) for x in (1408, 1464)],
        *grass("gorge_lip", ((120, g), (228, g), (2008, g), (2112, g))),
        mark("hobford_clam_bank", 920, 1055),
        # A reason to go down: a pearl on the clam rock in the river, and
        # otters on the clam banks.
        entity("PickupSpawn", 1108, river - 16 - 28, 24, 24, name="a river pearl", kind="currency:15",
               respawn="Persistent"),
        *[entity("NpcSpawn", x - 18, 1056 - 18, 36, 18, patrol_radius=48, character_id="river_otter",
                     dialogue_id="hobford_otter", prompt="Watch the otter",
                 brain_override="patrol_peaceful") for n, x in enumerate((820, 1420), start=1)],
        start(FELL, 120, g),
    ]
    return build(FELL, e, "THE GORGE BRIDGE", COUNTRY_MUSIC, dangerous=True)


# ---------------------------------------------------------- the moor

#: The moor's ground, west to east: the heather from the fell, a peat cut
#: (a dip with standing water in it), the stone row, the barrow's mound
#: with its door, and the far heather to the valley's edge.
PEAT_CUT = (880, 1200, MOOR_FLOOR + 64)
#: The causeway over the peat cut: laid stones flush with the heather, 48
#: wide, with water showing in 16 px gaps between them, narrower than a
#: body. A body in the peat water cannot jump the 64 out (its jump reaches
#: about 28 there), so the cut must not be a place a body can fall into.
CAUSEWAY = [(896, 944), (960, 1008), (1024, 1072), (1088, 1136), (1152, 1200)]
MOUND = (1600, 1856, 2112, 2368, MOOR_FLOOR - 96)
#: The barrow's door stands at the mound's west foot, set into the hill.
BARROW_DOOR_X = 1552
#: Eli stands between the stone row's knoll and the barrow's door.
ELI_X = 1490
#: The tor west of the peat cut: a rock outcrop in two shelves, (x0, x1,
#: top), each one jump above the ground below it. A crawler from the
#: barrow suns itself on the top shelf.
TOR = [(512, 736, MOOR_FLOOR - 48), (576, 688, MOOR_FLOOR - 112)]
#: The stone row before the barrow's door: a knoll (x0, x1, top) with old
#: stones on it and before it, (x, the ground it stands on). Each stone is
#: 48 high, so the row goes up in hops; the top stone holds an offering.
#: The knoll has standing room east of its stone, so the row is crossed
#: both ways (a stone's top is 96 over the heather: more than a jump).
ROW_KNOLL = (1296, 1424, MOOR_FLOOR - 48)
STONE_ROW = [(1232, MOOR_FLOOR), (1328, MOOR_FLOOR - 48)]
#: Lost freight east of the mound: crates stacked two high,
#: (x0, top), a crate on each side of the top one so the stack is a step
#: both ways. What came out of one of them walks on top.
CACHE = [(2400, MOOR_FLOOR - 48), (2496, MOOR_FLOOR - 48), (2448, MOOR_FLOOR - 96)]
CRATE_W, CRATE_H = 96, 48


def moor():
    """THE MOOR. Past the fell's top, the valley's edge: heather and a peat
    cut crossed on an old causeway, a row of old stones, and the barrow, a grave older than the village,
    in its mound. What the barrow lets out walks here. The goblins are all at
    their camp past the burial hills, and nowhere else in the valley
    (Jon, 2026-12-22)."""
    rid = MOOR
    w, h, g = MOOR_W, MOOR_H, MOOR_FLOOR
    p0, p1, pb = PEAT_CUT
    m0, m1, m2, m3, mt = MOUND
    check_reach(rid, [("peat bottom", pb), ("heather", g)])
    check_reach(rid, [("heather", g)] + [(f"tor {n}", top) for n, (_, _, top) in enumerate(TOR)])
    check_reach(rid, [("heather", g)] + [(f"row stone {n}", y - 48) for n, (_, y) in enumerate(STONE_ROW)])
    check_reach(rid, [("heather", g)] + [(f"crate {n}", top) for n, (_, top) in enumerate(CACHE)])
    e = [
        open_edge("moor_from_fell", "back to the gorge bridge", 0, g, FELL, "fell_to_moor"),
        open_edge("moor_to_cairnfield", "follow the burial road", w - WALL, g, CAIRNFIELD, "cairnfield_to_moor"),
        solid("heather_west", 0, g, p0, h - g),
        solid("peat_bottom", p0, pb, p1 - p0, h - pb),
        water(f"{rid}_peat_water", p0, g + 24, p1 - p0, pb - g - 24),
        *[solid(f"causeway_{n}", x0, g, x1 - x0, pb - g) for n, (x0, x1) in enumerate(CAUSEWAY)],
        *[piece("hill_fell_fold_wall", x0, g, name=f"causeway stone {n}") for n, (x0, _) in enumerate(CAUSEWAY)],
        solid("heather_middle", p1, g, m0 - p1, h - g),
        *stake_board("moor_sign_road", 300, g, "THE MOOR", "TURN BACK, MOSTLY"),
        dress("hill_fell_rocks", 420, g, 1),
        dress("hill_fell_gorse", 1300, g, 2),
        # Clear of the row stones (1232) and the cache crates (2400-2592):
        # a tuft in a solid is a breakable nobody can reach.
        *grass("moor", ((217, g), (470, g), (632, TOR[1][2]), (790, g), (1160, g), (1399, g), (1500, g), (2600, g), (2685, g)), species=2),
        # The tor over the peat cut.
        *[solid(f"tor_{n}", x0, top, x1 - x0, h - top) for n, (x0, x1, top) in enumerate(TOR)],
        dress("hill_fell_rocks", TOR[0][0] + 8, TOR[0][2], 4),
        enemy("moor_tor_crawler", "barrow_crawler", (TOR[1][0] + TOR[1][1]) // 2, TOR[1][2], 58, 30),
        enemy("moor_cut_rat", "giant_rat", 824, g, 44, 30),
        # Eli, a barrow boy with his barrow at the Barrows' door: candles,
        # string and chalk for the people who go in.
        npc("npc_moor_eli", "moor_eli", "Talk to Eli", ELI_X, g, brain="turn_to_visitors"),
        # The stone row: old stones before the mound, up a knoll in hops.
        solid("row_knoll", ROW_KNOLL[0], ROW_KNOLL[2], ROW_KNOLL[1] - ROW_KNOLL[0], h - ROW_KNOLL[2]),
        *[solid(f"stone_row_{n}", x, y - 48, 48, 48) for n, (x, y) in enumerate(STONE_ROW)],
        *[piece("hill_standing_stone", x, y - 48, name=f"row stone {n}") for n, (x, y) in enumerate(STONE_ROW)],
        entity("PickupSpawn", STONE_ROW[-1][0] + 12, STONE_ROW[-1][1] - 48 - 28, 24, 24,
               name="an offering on the stone", kind="currency:20"),
        # Freight that went astray, stacked, and an appliance that got out.
        *[solid(f"cache_crate_{n}", x, top, CRATE_W, CRATE_H) for n, (x, top) in enumerate(CACHE)],
        *[piece("hill_freight_crates", x, top, name=f"cache crate {n}") for n, (x, top) in enumerate(CACHE)],
        enemy("moor_stray_toaster", "barrow_toaster", CACHE[-1][0] + CRATE_W // 2, CACHE[-1][1], 42, 38),
        # The barrow's door at the foot of its mound: into the grave.
        *mound_front("moor_to_barrow", "Into the King's Barrow", BARROW_DOOR_X + 24, g, BARROW, "barrow_from_moor"),
        mark("bob_barrow_survey", BARROW_DOOR_X - 108, g - 24),
        *stake_board("moor_sign_barrow", 1120, g, "THE BARROW", "KNOCK. NOBODY WILL."),
        slope("mound_west", m0, g, m1, mt),
        solid("mound_top", m1, mt, m2 - m1, h - mt),
        enemy("moor_mound_shambler", "barrow_shambler", (m1 + m2) // 2, mt, 30, 54),
        slope("mound_east", m2, mt, m3, g),
        solid("heather_east", m3, g, w - m3, h - g),
        dress("hill_fell_rocks", 2900 - 300, g, 3),
        *grass("moor_summit", ((1874, mt), (2019, mt), (2168, mt)), species=2),
        enemy("moor_road_shambler", "barrow_shambler", 2680, g, 30, 54),
        start(rid, 120, g),
    ]
    return build(rid, e, "THE MOOR", COUNTRY_MUSIC, dangerous=True, extra=spatial_backdrop(rid))


# -------------------------------------------------------- the barrow

#: The barrow's floor, west to east: (x0, x1, top). From the door the
#: passage steps down to the first chamber; a pit with a slab over it; the
#: grave chamber, lower again, where the scavengers keep what they stole.
BARROW_STEPS = [(0, 320, 256), (320, 448, 304), (448, 576, 352), (576, 1040, 400)]
BARROW_PIT = (1040, 1200, 496)
#: The slab over the pit: (x0, x1, top), a stone laid across it.
BARROW_SLAB = (1088, 1152, 400)
BARROW_GRAVE = (1200, BARROW_W, BARROW_FLOOR)
KING_ENCOUNTER = "intro_barrow_king_vigil"
RELIQUARY_ENCOUNTER = "intro_barrow_reliquary_watch"
WARD_KEY = "barrowwardkey"
CROWN_KEY = "barrowcrownkey"
COUNTERWEIGHT = "barrow_counterweight"
SLUICE = "barrow_sluice"


def enemy(name, character, x, feet_y, w, h, brain=None):
    """An enemy standing at `x` on `feet_y`. `brain` overrides the
    character's own (an animal of the catalog is peaceful by default)."""
    fields = {"brain": brain} if brain else {}
    return entity("EnemySpawn", x - w // 2, feet_y - h, w, h, name=name,
                  character_id=character, respawn="OnRoomReenter", **fields)


def shaft_exit(zone, name, shaft, y, to_room, to_zone):
    left, right = shaft
    return entity("LoadingZone", left, y, right - left, WALL, id=zone, name=name,
                  activation="EdgeExit", target_room=to_room, target_zone=to_zone, bidirectional=True)


def shaft_steps(rid, name, shaft, floor, tops):
    """Put alternate ledges on each side of the shaft."""
    centre = sum(shaft) // 2
    # The exit is entered once the body's top reaches its bottom: as if
    # standing a body's height under it.
    check_reach(rid, [("floor", floor), *((name, top) for top in tops), ("shaft", WALL + 2 * ARRIVAL_HALF_H)])
    # A body standing on the top step, or put there arriving from above, must
    # be under the roof the exit is cut through: in the slot it touches the
    # exit (and is sent back up) and cannot walk off the step past the slot's
    # sides; with its head at the roof's underside it catches on the slot's
    # corner. Ledges are drawn on the 16 px grid.
    if tops[-1] // 16 * 16 < ROOF + 2 * ARRIVAL_HALF_H + 16:
        raise SystemExit(f"{rid}: {name}'s top step at {tops[-1]} stands a body in the roof's slot")
    offsets = [(-112, 16)[i % 2] for i in range(len(tops) - 1)] + [-48]
    return [ledge(f"{name}_{i}", centre + offset, top, 96)
            for i, (offset, top) in enumerate(zip(offsets, tops))]


#: A crypt's roof: a floor shaft's exit above is cut through it.
ROOF = 64
#: Where the engine puts a body that arrives through a floor exit: the exit's
#: centre, this far above the room's bottom (`rooms::spawn::EDGE_ARRIVAL_INSET`).
FLOOR_ARRIVAL_INSET = 92
#: Half the arriving body's box, with a margin.
ARRIVAL_HALF_W, ARRIVAL_HALF_H = 20, 24


def drop_shaft_steps(name, shaft, tops, room_h):
    """Leave a clear drop on the east side of the ledges.

    A body that comes up the shaft from below is placed over the exit's
    centre. A step that crosses that place ends short of it, so the arrival
    is not pushed out into the drop, and the steps under it catch it.
    """
    left, right = shaft
    centre = (left + right) // 2
    arrival_y = room_h - FLOOR_ARRIVAL_INSET
    crosses = lambda top: top < arrival_y + ARRIVAL_HALF_H and top + 16 > arrival_y - ARRIVAL_HALF_H
    return [ledge(f"{name}_{i}", left, top,
                  (centre - ARRIVAL_HALF_W - left) if crosses(top) else right - left - 48)
            for i, top in enumerate(tops)]


def chamber_shell(w, h, west, east, roof_slot):
    west_end = h if west is None else west - 96
    east_end = h if east is None else east - 96
    shell = [solid("west_end", 0, 0, WALL, west_end),
             solid("east_end", w - WALL, 0, WALL, east_end)]
    if roof_slot is None:
        return shell + [solid("roof", 0, 0, w, ROOF)]
    left, right = roof_slot
    return shell + [solid("roof_west", 0, 0, left, ROOF), solid("roof_east", right, 0, w - right, ROOF)]


def torch(name, x, y, radius=240):
    return entity("LightSource", x, y, 32, 32, name=name, radius=radius, color="#f8be78", intensity=0.85)


def object_art(kind, x, floor, w, h, *, name=None, **fields):
    return entity("Prop", x, floor - h, w, h, name=name or kind, kind=kind, **fields)


GRASSES = (
    ("hill_wild_grass_tuft", 44, 38),
    ("fantasy_rye_grass", 48, 53),
    ("fantasy_moor_sedge", 55, 30),
)


def grass(prefix, positions, *, species=None):
    """Place cuttable tufts along the walk line."""
    out = []
    for n, (x, floor) in enumerate(positions):
        look, width, height = GRASSES[n % len(GRASSES) if species is None else species]
        out.append(breakable_prop(f"{prefix}_tuft_{n + 1}", look, x, floor, width, height,
                                  respawn="OnRoomReload"))
    return out


def mound_front(zone, title, center, floor, room_id, return_id, *, w=328, h=158):
    """Set a stone entrance into the earth at the foot of a mound."""
    return [
        object_art("fantasy_burial_entry", center - w // 2, floor, w, h),
        threshold(zone, title, center, floor, room_id, return_id, "barrow_vault"),
    ]


def grave_exit(zone, title, center, floor, room_id, return_id):
    """Place the leaf in the center of an indoor stone surround."""
    return [
        object_art("barrow_arch", center - 63, floor, 126, 134),
        threshold(zone, title, center, floor, room_id, return_id, "barrow_vault"),
        torch(f"{zone}_torch", center + 42, floor - 98, 200),
    ]


def salvage_parts(prefix, x, floor):
    return [
        object_art("barrow_salvage_stack", x, floor, 184, 156),
        breakable_prop(f"{prefix}_radio", "barrow_salvage_radio", x + 80, floor - 4, 76, 144,
                       respawn="OnRoomReload"),
        breakable_prop(f"{prefix}_receiver", "barrow_salvage_receiver", x + 12, floor, 108, 92,
                       respawn="OnRoomReload"),
        object_art("barrow_salvage_cog", x + 136, floor - 12, 40, 44),
        object_art("barrow_salvage_circuit", x + 108, floor, 60, 28),
    ]


def crypt(rid, entities, title, *, west=None, east=None, roof_slot=None, lighting=BARROW_LIGHT):
    _, (w, h) = ROOMS_AT[rid]
    return build(rid, chamber_shell(w, h, west, east, roof_slot) + entities, title, "hobford_barrow", look="barrow_vault",
                 bg="#181b23", dangerous=True,
                 extra=lighting + '\n    map_path: "The Barrows",')


def barrow_gate(gate, x, bottom, condition, look, name, *, top=64, gap=112):
    return [
        solid(f"{gate}_lintel", x, top, 48, bottom - gap - top),
        entity("LockWall", x, bottom - gap, 48, gap, id=gate, name=name, gated_by=condition, look=look),
    ]


def barrow_shrine(rid, name, x, floor):
    return entity("ShrineSpawn", x, floor - 80, 44, 80, id=f"{rid}_shrine", name=name)


def barrow():
    """The stairs, family graves, and entrance to the burial vaults."""
    rid = BARROW
    w, h = BARROW_W, BARROW_H
    floors = [(f"step {n}", top) for n, (_, _, top) in enumerate(BARROW_STEPS)]
    check_reach(rid, list(reversed(floors)))
    # Out of the pit onto the grave chamber's floor, and back over the slab.
    check_reach(rid, [("pit", BARROW_PIT[2]), ("grave", BARROW_GRAVE[2]), ("slab", BARROW_SLAB[2]), ("passage", BARROW_STEPS[-1][2])])
    b0, b1, bb = BARROW_PIT
    g0, g1, gy = BARROW_GRAVE
    e = []
    for n, (x0, x1, top) in enumerate(BARROW_STEPS):
        e.append(solid(f"step_{n}", x0, top, x1 - x0, h - top))
    e += [
        *grave_exit("barrow_from_moor", "Out to the moor", 88, BARROW_STEPS[0][2], MOOR, "moor_to_barrow"),
        mark("alice_barrow_search", 268, BARROW_STEPS[0][2] - 24),
        object_art("hill_oil_crate", 288, BARROW_STEPS[0][2], 28, 28, name="survey supply box"),
        sign("barrow_sign_door", 380, 128, "THE CROWN RESTS BELOW. THE HOUSEHOLDS REST HERE.", 580),
        object_art("fantasy_grave_niche", 615, 400, 128, 112),
        breakable_prop("family_grave_bones", "barrow_bone_pile", 754, 400, 72, 37,
                       respawn="OnRoomReload"),
        enemy("barrow_stair_shambler", "barrow_shambler", 855, 400, 30, 54),
        solid("pit_bottom", b0, bb, b1 - b0, h - bb),
        ledge("pit_slab", BARROW_SLAB[0], BARROW_SLAB[2], BARROW_SLAB[1] - BARROW_SLAB[0]),
        breakable_prop("family_pit_ossuary", "barrow_ossuary_heap", 1048, bb, 69, 40,
                       respawn="OnRoomReload"),
        breakable_prop("family_pit_coffer", "barrow_stone_coffer", 1126, bb, 63, 38,
                       respawn="Persistent", reward="Currency", reward_amount=4),
        torch("family_pit_lamp", 1140, bb - 58, 88),
        solid("grave_floor", g0, gy, BARROW_SHAFT[0] - g0, h - gy),
        *drop_shaft_steps("grave_shaft_step", BARROW_SHAFT, (gy + 16, gy + 64, gy + 128), h),
        solid("grave_floor_east", BARROW_SHAFT[1], gy, g1 - BARROW_SHAFT[1], h - gy),
        object_art("fantasy_grave_niche", 1280, gy, 128, 112),
        object_art("fantasy_grave_niche", 1590, gy, 128, 112),
        solid("fallen_arch", 1432, gy - 144, 176, 72),
        enemy("barrow_arch_crawler", "barrow_crawler", 1490, gy, 58, 30),
        edge("barrow_to_votive", "through the votive passage", w - WALL, gy, VOTIVE, "votive_to_barrow"),
        shaft_exit("barrow_to_tally", "down to the tally vault", BARROW_SHAFT, h - WALL, TALLY_VAULT, "tally_to_barrow"),
        sign("barrow_tally_marker", 1880, gy - 120, "TALLY VAULT BELOW", 224),
        torch("stair_lamp", 350, 180), torch("family_lamp", 795, 298), torch("deep_lamp", 1750, 318),
        start(rid, 160, BARROW_STEPS[0][2]),
    ]
    return crypt(rid, e, "THE KING'S BARROW", east=gy,
                 lighting=BARROW_LIGHT.replace("55", "35") + spatial_backdrop(rid))


#: The cairns on the cairnfield's mounds: (name, x, the mound top).
FIELD_CAIRNS = [("votive", 1110, MOOR_FLOOR - 64), ("watch", 2200, MOOR_FLOOR - 80)]


def cairnfield():
    """Two small mounds and the survey shelter beside the burial road. A
    cairn on each mound top; a crow and a shambler about."""
    rid, g = CAIRNFIELD, MOOR_FLOOR
    _, (w, h) = ROOMS_AT[rid]
    check_reach(rid, [(f"{name} top", top) for name, _, top in FIELD_CAIRNS[:1]] + [("votive cairn", FIELD_CAIRNS[0][2] - 48)])
    check_reach(rid, [("watch top", FIELD_CAIRNS[1][2]), ("watch cairn", FIELD_CAIRNS[1][2] - 48)])
    e = [
        open_edge("cairnfield_to_camp", "toward the eastern mountains", w - WALL, g, SIDING, "camp_from_burial_hills"),
        open_edge("cairnfield_to_moor", "back along the burial road", 0, g, MOOR, "moor_to_cairnfield"),
        solid("west_heather", 0, g, 768, h - g),
        slope("votive_mound_west", 768, g, 960, g - 64),
        solid("votive_mound_top", 960, g - 64, 256, h - g + 64),
        slope("votive_mound_east", 1216, g - 64, 1408, g),
        solid("middle_heather", 1408, g, 496, h - g),
        slope("watch_mound_west", 1904, g, 2112, g - 80),
        solid("watch_mound_top", 2112, g - 80, 224, h - g + 80),
        slope("watch_mound_east", 2336, g - 80, 2544, g),
        solid("east_heather", 2544, g, w - 2544, h - g),
        *mound_front("cairnfield_to_votive", "Into the votive mound", 712, g, VOTIVE, "votive_to_field"),
        *mound_front("cairnfield_to_watch", "Into the watch mound", 1832, g, WATCH_CRYPT, "watch_to_field"),
        *grass("cairnfield", ((155,g),(338,g),(495,g),(568,g),(991,g-64),(1190,g-64),
                             (1478,g),(1622,g),(2134,g-80),(2310,g-80),(2564,g)), species=2),
        piece("hill_survey_station", 1460, g - 112),
        # A cairn on each mound's top, one hop up: a stone on the votive
        # cairn, and a crow on the watch cairn.
        *[solid(f"{name}_cairn", x, top - 48, 64, 48) for name, x, top in FIELD_CAIRNS],
        *[piece("hill_fell_cairn", x, top - 48, name=f"the {name} cairn") for name, x, top in FIELD_CAIRNS],
        entity("PickupSpawn", FIELD_CAIRNS[0][1] + 20, FIELD_CAIRNS[0][2] - 48 - 28, 24, 24,
               name="a stone left on the cairn", kind="currency:15"),
        entity("NpcSpawn", FIELD_CAIRNS[1][1] + 14, FIELD_CAIRNS[1][2] - 78, 36, 30,
               character_id="crow", patrol_radius=112),
        # Something that came up out of the votive mound in the night, at
        # the empty survey shelter.
        enemy("cairnfield_shambler", "barrow_shambler", 1580, g, 30, 54),
        *stake_board("cairnfield_waymark", 340, g, "THE CAIRNFIELD", "LEAVE A STONE"),
        start(rid, 120, g),
    ]
    return build(rid, e, "THE CAIRNFIELD", COUNTRY_MUSIC, dangerous=True, extra=spatial_backdrop(rid))


def votive_crypt():
    """A small family grave with a collapsed east wall."""
    rid, g = VOTIVE, VOTIVE_FLOOR
    e = [
        solid("west_floor", 0, g, 448, 160),
        solid("family_floor", 448, g + 48, 448, 112),
        solid("east_floor", 896, g, 336, 160),
        *grave_exit("votive_to_field", "Out to the cairnfield", 232, g, CAIRNFIELD, "cairnfield_to_votive"),
        edge("votive_to_choir", "East to the burial choir", 1232 - WALL, g, CHOIR, "choir_to_votive"),
        edge("votive_to_barrow", "through to the family graves", 0, g, BARROW, "barrow_to_votive"),
        object_art("fantasy_grave_niche", 460, g + 48, 128, 112),
        object_art("fantasy_grave_niche", 670, g + 48, 128, 112),
        enemy("votive_lamp_enemy", "barrow_table_lamp", 360, g, 28, 48),
        enemy("votive_shambler", "barrow_shambler", 722, g + 48, 30, 54),
        ledge("offering_step", 580, g, 160),
        breakable_prop("votive_jar_west", "history_flame_pot", 283, g, 32, 43, respawn="OnRoomReload"),
        breakable_prop("votive_jar_offering", "fracture_olive_jar", 598, g, 35, 46,
                       respawn="OnRoomReload", reward="Currency", reward_amount=3),
        breakable_prop("votive_jar_niche", "history_lapita_pot", 796, g + 48, 32, 39, respawn="OnRoomReload"),
        ledge("warden_shelf", 752, g - 64, 176),
        object_art("barrow_arch", 762, g - 64, 152, 160),
        entity("PickupSpawn", 824, g - 96, 32, 32, name="the bronze ward key",
               kind=f"item:{WARD_KEY}", respawn="Never", sprite="barrow_ward_key"),
        solid("votive_collapse_top", 992, 64, 48, g - 64 - 112),
        entity("BreakablePlatform", 992, g - 112, 48, 112, id="barrow_votive_rubble", name="fallen masonry",
               max_hp=2.0, respawn="Persistent", collision="Solid", trigger="OnHit",
               reward="Currency", reward_amount=2, break_banner=True),
        entity("ChestSpawn", 1064, g - 58, 76, 58, name="the votive bowl", reward="currency:8"),
        object_art("fantasy_strata", 1104, g, 112, 72),
        sign("votive_inscription", 390, 278, "THE WARDEN KEEPS HIS BRONZE WITH THE OFFERINGS.", 520),
        torch("warden_shelf_lamp", 820, 292, 170),
        torch("votive_lamp", 550, 350), start(rid, 152, g),
    ]
    return crypt(rid, e, "THE VOTIVE MOUND", west=g, east=g)


def watch_crypt():
    """Leave the work alcove empty. The service passage joins the tally vault."""
    rid, g = WATCH_CRYPT, WATCH_FLOOR
    e = [
        solid("watch_floor", 0, g, 1440, 144),
        *grave_exit("watch_to_field", "Out to the cairnfield", 88, g, CAIRNFIELD, "cairnfield_to_watch"),
        object_art("fantasy_grave_niche", 338, g, 128, 112),
        supports(552, g - 56, 160, 56),
        solid("fallen_doorhead", 762, g - 160, 160, 80),
        ledge("watch_step", 574, g - 48, 96),
        ledge("watch_corbels", 680, g - 96, 108),
        ledge("watch_east_corbels", 929, g - 96, 128),
        ledge("watch_east_step", 1052, g - 48, 112),
        entity("ChestSpawn", 822, g - 218, 76, 58, name="the watch's lamp fund", reward="currency:10"),
        breakable_prop("watch_corbels_cairn", "barrow_skull_cairn", 980, g - 96, 55, 46,
                       respawn="Persistent", reward="Health", reward_amount=1),
        # An iron stake trap guards the service passage east of the crawler.
        # The cassette sits level with the floor and the head retracts fully
        # into the 144-pixel floor slab, so the hidden box stays behind solid.
        # Extended, the tip rises 56 pixels and the one-way corbels above let
        # the jump pass through. Cross when the head is down. Head first,
        # cassette second, so the housing covers the retracted head.
        entity("DamageVolume", 938, g, 24, 56, name="watch_stake_trap", damage=1.0,
               path_points="950,460;950,404", path_speed=100.0, path_mode="PingPong",
               look="puncture_iron_head"),
        entity("Prop", 930, g, 40, 64, name="watch_stake_trap_cassette", kind="puncture_iron_housing"),
        enemy("watch_dryer", "barrow_hair_dryer", 490, g, 48, 62),
        enemy("watch_crawler", "barrow_crawler", 832, g, 58, 30),
        enemy("watch_ceramic_lamp", "barrow_ceramic_lamp", 1065, g, 28, 48),
        enemy("watch_guard", "barrow_wight", 1198, g, 36, 64),
        edge("watch_to_tally", "through the broken service passage", WATCH_W - WALL, g, TALLY_VAULT, "tally_to_watch"),
        sign("watch_inscription", 470, 236, "THE WATCH KEEPS THE WEST DOOR.", 380),
        torch("watch_entrance_lamp", 316, 324), torch("watch_alcove_lamp", 1110, 324),
        start(rid, 150, g),
    ]
    return crypt(rid, e, "THE WATCH MOUND", east=g)


def tally_vault():
    """The service passages lead to a store of salvage."""
    rid, g = TALLY_VAULT, TALLY_FLOOR
    left, right = TALLY_WHEEL_SHAFT
    e = [
        mark("bob_vault_survey", 360, g - 34),
        solid("tally_floor", 0, g, left, TALLY_H - g),
        *drop_shaft_steps("tally_shaft_step", TALLY_WHEEL_SHAFT, (g + 16, g + 64, g + 112), TALLY_H),
        solid("tally_floor_east", right, g, TALLY_W - right, TALLY_H - g),
        shaft_exit("tally_to_barrow", "up to the family graves", TALLY_BARROW_SHAFT, 0, BARROW, "barrow_to_tally"),
        *shaft_steps(rid, "family_grave_corbel", TALLY_BARROW_SHAFT, g, (384, 320, 256, 192, 128)),
        torch("family_grave_corbel_lamp", 208, 158, 250),
        edge("tally_to_watch", "through to the watch mound", 0, g, WATCH_CRYPT, "watch_to_tally"),
        barrow_shrine(rid, "the candle bench", 438, g),
        shaft_exit("tally_to_wheelworks", "down to the wheelworks", TALLY_WHEEL_SHAFT, TALLY_H - WALL,
                   WHEELWORKS, "wheelworks_to_tally"),
        sign("tally_wheel_marker", 532, g - 124, "WHEELWORKS BELOW", 224),
        solid("sorting_dais", 736, g - 48, 224, 48),
        ledge("tally_inventory_shelf", 928, g - 96, 160),
        object_art("fantasy_junk_heap", 770, g - 48, 160, 100),
        breakable_prop("tally_inventory_box", "barrow_wood_reliquary", 986, g - 96, 62, 40,
                       respawn="Persistent", reward="Currency", reward_amount=3),
        *salvage_parts("tally_salvage", 1192, g),
        object_art("fantasy_junk_heap", 1488, g, 170, 106),
        enemy("tally_microwave", "barrow_microwave", 850, g - 48, 48, 48),
        enemy("tally_wight", "barrow_wight", 1024, g, 36, 64),
        enemy("tally_toaster", "barrow_toaster", 1408, g, 42, 38),
        enemy("tally_blender", "barrow_blender", 1584, g, 32, 60),
        *barrow_gate("barrow_bronze_seal", 1144, g, f"inventory.holds {WARD_KEY}",
                     "barrow_bronze_seal", "requires the bronze ward key"),
        *barrow_gate("barrow_crown_seal", 1712, g, f"inventory.holds {CROWN_KEY}",
                     "barrow_crown_seal", "requires the crown key"),
        sign("tally_key_record", 1026, 230, "BRONZE WARD. SPARE WITH THE VOTIVE KEEPERS.", 420),
        sign("tally_note", 1430, 278, "SOCKETS FACE THE WALL. ONE BIT THE WARDEN.", 420),
        sign("tally_crown_record", 1530, 200, "CROWN KEY. BELOW THE WHEELWORKS.", 350),
        door("tally_to_gaol", "into the king's gaol", TALLY_GAOL_DOOR_X, g, GAOL, "gaol_to_tally"),
        sign("tally_gaol_lintel", TALLY_GAOL_DOOR_X + 24, g - 150, "GAOL", 120),
        edge("tally_to_royal", "enter the royal tomb", TALLY_W - WALL, g, ROYAL_TOMB, "royal_to_tally"),
        torch("tally_light_west", 500, 315), torch("tally_light_east", 1580, 320), start(rid, 155, g),
    ]
    # Dressed by its Scene Composer composition: its sky and a lighter dark.
    return crypt(rid, e, "THE TALLY VAULT", west=g, east=g, roof_slot=TALLY_BARROW_SHAFT,
                 lighting='\n    darkness: 28,\n    ambient: "#291e19",' + spatial_backdrop(rid))


def wheelworks_mechanism(floor):
    """Place the moving parts at their pivots in the gantry."""
    x, y = 193, floor - 216
    def wheel(switch, name, cx, cy, prop):
        return entity("Switch", cx - 32, cy - 32, 64, 64, id=switch, name=name,
                      prompt=f"Turn {name}", action="ToggleFlag", prop=prop)

    parts = [object_art("barrow_counterweights", x, floor, 186, 216)]
    for name, look, cx, cy, w, h in (
        ("wheel_belt_west", "belt", 85, 106, 8, 90),
        ("wheel_belt_east", "belt", 101, 106, 8, 90),
        ("wheel_sheave_west", "sheave", 55, 54, 28, 28),
        ("wheel_sheave_east", "sheave", 131, 54, 28, 28),
        ("wheel_capstan", "capstan", 93, 62, 26, 26),
        ("wheel_weight_west", "weight", 44, 123, 36, 48),
        ("wheel_weight_east", "weight", 142, 173, 36, 48),
    ):
        parts.append(object_art(f"barrow_mechanism_{look}", x + cx - w // 2, y + cy + h // 2, w, h,
                                name=name))
    parts.extend([
        wheel(COUNTERWEIGHT, "the counterweight wheel", x + 93, y + 157, "wheel_crank"),
        object_art("barrow_mechanism_crank", x + 61, y + 189, 64, 64, name="wheel_crank"),
        wheel(SLUICE, "the sluice wheel", 918, floor - 56, "wheel_sluice"),
        object_art("barrow_sluice_pipe", 853, floor, 190, 204),
        object_art("barrow_sluice_handwheel", 886, floor - 24, 64, 64, name="wheel_sluice"),
    ])
    return parts


#: The step east of the sluice: the roof (y 384) is 128 over the floor, more
#: than a jump; the step halves it.
SLUICE_EAST_STEP = 448


def wheelworks():
    """The counterweight trades the lower passage for the upper one."""
    rid, g = WHEELWORKS, WHEEL_FLOOR
    check_reach(rid, [("floor", g), ("sluice east step", SLUICE_EAST_STEP), ("sluice roof", 384)])
    on = f"world.switch_on {COUNTERWEIGHT}"
    off = f"not {on}"
    e = [
        solid("wheelworks_floor", 0, g, 1856, 128),
        shaft_exit("wheelworks_to_tally", "up to the tally vault", WHEEL_SHAFT, 0, TALLY_VAULT, "tally_to_wheelworks"),
        *shaft_steps(rid, "wheelworks_entry_corbel", WHEEL_SHAFT, g, (448, 384, 320, 256, 192, 128)),
        torch("wheelworks_entry_corbel_lamp", 224, 186, 290),
        ledge("wheel_step_west", 344, 464, 110),
        ledge("wheel_landing_west", 426, 416, 82),
        ledge("wheel_crossing", 478, 384, 164),
        ledge("wheel_landing_east", 628, 416, 94),
        ledge("wheel_step_east", 708, 464, 104),
        *barrow_gate("wheel_upper_gate", 512, 384, off, "barrow_latch_weight", "the high passage"),
        *barrow_gate("wheel_lower_gate", 512, g, on, "barrow_latch_weight", "the low passage", top=384, gap=96),
        ledge("sluice_roof_step", 798, 432, 86),
        solid("sluice_roof", 848, 384, 244, 32),
        solid("sluice_end_wall", 1044, 416, 48, 96),
        # The way back west from the reliquary: a step against the sluice's
        # end wall, over the blade's sweep, up to the roof.
        ledge("sluice_east_step", 1092, SLUICE_EAST_STEP, 64),
        entity("LockWall", 848, 416, 48, 96, id="wheel_sluice_recess", name="the sluice recess",
               gated_by=on, look="barrow_latch_weight"),
        *wheelworks_mechanism(g),
        # One blade sweeps the passage between the sluice end wall (x=1092)
        # and the counterweight bolt (x=1232). The sluice bay west of the
        # passage is safe ground; the sweep never enters it.
        entity("DamageVolume", 1098, 468, 44, 44, name="wheelworks_blade", damage=1.0,
               path_points="1120,490;1208,490", path_speed=140.0, path_mode="PingPong",
               look="circular_saw_fantasy"),
        breakable_prop("wheelworks_censer", "barrow_bronze_censer", 684, g, 40, 43,
                       respawn="OnRoomReload"),
        *slate("wheel_weight_clue", 286, 245, "ONE GATE UP. ONE GATE DOWN.", 300),
        *slate("wheel_drain_clue", 948, 258, "TURN SLUICE. RESET WEIGHT.", 300),
        *barrow_gate("wheel_weight_bolt", 1232, g, off, "barrow_latch_weight", "the counterweight bolt"),
        *barrow_gate("wheel_sluice_bolt", 1392, g, f"world.switch_on {SLUICE}",
                     "barrow_latch_water", "the sluice grille"),
        enemy("wheelworks_washer", "barrow_washing_machine", 1740, g, 50, 76),
        enemy("wheelworks_shambler", "barrow_shambler", 745, g, 30, 54),
        enemy("wheelworks_sewing_machine", "barrow_sewing_machine", 1310, g, 56, 72),
        enemy("wheelworks_vacuum", "barrow_vacuum", 1550, g, 32, 64),
        edge("wheelworks_to_reliquary", "into the reliquary", WHEEL_W - WALL, g, RELIQUARY, "reliquary_to_wheelworks"),
        torch("wheel_west_torch", 276, 388, 236), torch("wheel_upper_torch", 576, 278, 150),
        torch("wheel_east_torch", 941, 390, 226),
        torch("wheel_door_torch", 1570, 362, 200), start(rid, 154, g),
    ]
    return crypt(rid, e, "THE WHEELWORKS", east=g, roof_slot=WHEEL_SHAFT)


def reliquary():
    """The crown key lies past the old guard."""
    rid, g = RELIQUARY, RELIQUARY_FLOOR
    e = [
        solid("reliquary_floor", 0, g, 1728, 144),
        edge("reliquary_to_wheelworks", "back to the wheelworks", 0, g, WHEELWORKS, "wheelworks_to_reliquary"),
        shaft_exit("reliquary_to_cistern", "Up to the bell cistern", RELIQUARY_CISTERN_SHAFT, 0,
                   CISTERN, "cistern_to_reliquary"),
        *shaft_steps(rid, "reliquary_cistern_corbels", RELIQUARY_CISTERN_SHAFT, g, (400, 336, 272, 208, 160, 128)),
        torch("reliquary_shaft_lamp", 1578, 177, 183),
        entity("PickupSpawn", 194, g - 24, 24, 24, name="a service can", kind="health:8"),
        entity("EncounterTrigger", 252, 64, 128, g - 64, id=RELIQUARY_ENCOUNTER, name="the wardens' watch"),
        object_art("barrow_arch", 294, g, 182, 218),
        ledge("reliquary_shelf", 576, g - 48, 204),
        object_art("fantasy_grave_niche", 610, g - 48, 134, 120),
        object_art("barrow_sarcophagus", 847, g, 174, 105),
        object_art("household_refrigerator", 870, g, 52, 106),
        ledge("reliquary_footrest", 968, g - 32, 156),
        *barrow_gate("reliquary_screen", 1256, g, f"encounter.cleared {RELIQUARY_ENCOUNTER}",
                     "temple_gate_iron", "the watchers' grille"),
        object_art("barrow_royal_canopy", 1336, g, 294, 264),
        entity("ChestSpawn", 1450, g - 58, 76, 58, name="the crown key casket", reward=f"item:{CROWN_KEY}"),
        enemy("reliquary_refrigerator", "barrow_refrigerator", 1661, g, 52, 106),
        breakable_prop("reliquary_votive_candles", "barrow_votive_candles", 1354, g, 51, 44,
                       respawn="OnRoomReload"),
        breakable_prop("reliquary_bones", "barrow_long_bone_heap", 1570, g, 88, 37,
                       respawn="OnRoomReload"),
        torch("reliquary_entrance_torch", 410, 310, 200), torch("reliquary_vigil_torch", 805, 318, 270),
        torch("reliquary_casket_torch", 1485, 310, 215), start(rid, 153, g),
    ]
    return crypt(rid, e, "THE RELIQUARY", west=g, roof_slot=RELIQUARY_CISTERN_SHAFT)


def bone_choir():
    """An upper bell walk over the keepers' burial aisle."""
    rid, g = CHOIR, VOTIVE_FLOOR
    e = [
        solid("choir_aisle", 0, g, CHOIR_W, CHOIR_H - g),
        edge("choir_to_votive", "West to the votive mound", 0, g, VOTIVE, "votive_to_choir"),
        object_art("barrow_arch", 255, g, 166, 216),
        object_art("fantasy_bell_frame", 694, g - 126, 222, 212),
        *[house_prop("fantasy_joinery_post", x, g, 10, 128, name=f"choir_bell_post_{i}", structure=True)
          for i, x in enumerate((706, 892))],
        *[breakable_prop(f"choir_bronze_bell_{n}", "fantasy_burial_bell", 727 + n * 52,
                         g - 160, 48, 46, respawn="OnRoomReload") for n in range(3)],
        *[ledge(f"choir_gallery_{n}", x, y, w) for n, (x, y, w) in enumerate((
            (352, g - 48, 128), (464, g - 112, 176), (608, g - 160, 192),
            (880, g - 144, 192), (1088, g - 112, 192), (1264, g - 64, 128)))],
        supports(464, g - 112, 176, 112, rails=False), supports(880, g - 144, 192, 144, rails=False),
        supports(1088, g - 112, 192, 112, rails=False),
        *[object_art("fantasy_grave_niche", x, g, 128, 112) for x in (486, 681, 1040, 1360)],
        enemy("choir_archer_balcony", "barrow_skeleton_archer", 1004, g - 144, 37, 58),
        enemy("choir_skeleton_aisle", "barrow_skeleton", 955, g, 33, 57),
        enemy("choir_plague_rat", "plague_rat", 1290, g, 43, 30),
        breakable_prop("choir_ossuary_urn", "barrow_funeral_urn", 493, g, 44, 48, respawn="OnRoomReload"),
        breakable_prop("choir_keeper_offerings", "barrow_offering_bowl", 1119, g, 49, 26, respawn="OnRoomReload"),
        entity("ChestSpawn", 1124, g - 170, 73, 58, name="The bell keepers' fund", reward="currency:18"),
        entity("ChestSpawn", 1663, g - 58, 76, 58, name="An unnamed singer's offerings", reward="currency:12"),
        sign("choir_inscription", 413, g - 220, "RING FOR THE LIVING. LEAVE THE LOWER BELLS QUIET.", 580),
        torch("choir_west_torch", 180, 296, 264), torch("choir_bell_torch", 816, 157, 244),
        torch("choir_tomb_torch", 1530, 297, 244),
        start(rid, 135, g),
    ]
    return crypt(rid, e, "THE BONE CHOIR", west=g)


def bell_cistern():
    """Stone piers cross the pool. The dry gate opens after the king falls."""
    rid, g = CISTERN, ROYAL_FLOOR
    a, b = CISTERN_SHAFT
    e = [
        solid("royal_cistern_walk", 0, g, a, CISTERN_H - g),
        solid("sluice_walk", b, g, 240, CISTERN_H - g),
        *drop_shaft_steps("cistern_ladderless_shaft", CISTERN_SHAFT, (g + 16, g + 64, g + 128), CISTERN_H),
        shaft_exit("cistern_to_reliquary", "Down to the reliquary", CISTERN_SHAFT, CISTERN_H - WALL,
                   RELIQUARY, "reliquary_to_cistern"),
        edge("cistern_to_royal", "Back into the royal tomb", 0, g, ROYAL_TOMB, "royal_to_cistern"),
        *barrow_gate("cistern_royal_grille", 176, g, f"boss.cleared {KING_ENCOUNTER}",
                     "temple_gate_iron", "the king's cistern grille"),
        solid("cistern_pool_bed", 640, g + 80, 640, CISTERN_H - g - 80),
        water("cistern_pool", 640, g + 8, 640, 72),
        solid("cistern_east_abutment", 1280, g, CISTERN_W - 1280, CISTERN_H - g),
        *[solid(f"cistern_pier_{n}", x, y, 64, g + 80 - y)
          for n, (x, y) in enumerate(((720, g + 16), (824, g - 16), (936, g - 48), (1072, g - 16), (1192, g + 16)))],
        object_art("fantasy_cistern_spout", 886, g + 80, 148, 160),
        object_art("fantasy_grave_niche", 450, g, 128, 112),
        ledge("cistern_store_nook", 1328, g - 64, 144),
        supports(1328, g - 64, 144, 64, rails=False),
        enemy("cistern_rat", "giant_rat", 541, g, 44, 30),
        enemy("cistern_warden_statue", "gargoyle", 1368, g, 48, 72),
        breakable_prop("cistern_water_urn", "ceramic_water_pitcher", 485, g, 37, 44, respawn="OnRoomReload"),
        breakable_prop("cistern_shelf_crock", "ceramic_lidded_crock", 1364, g - 64, 36, 36,
                       respawn="OnRoomReload", reward="Health", reward_amount=2),
        entity("ChestSpawn", 1445, g - 62, 78, 62, name="The cistern warden's box", reward="currency:15"),
        sign("cistern_gate_notice", 292, g - 171, "THE CROWN KEEPS THE DRY RETURN.", 410),
        torch("cistern_shaft_lamp", 421, 327), torch("cistern_spout_light", 986, 311, 250),
        torch("cistern_warden_lamp", 1410, 296), start(rid, 502, g),
    ]
    return crypt(rid, e, "THE BELL CISTERN", west=g,
                 lighting='\n    darkness: 49,\n    ambient: "#253134",')


def royal_tomb_floor(placement, ids="royal"):
    """The king's arena; `ids` prefixes its breakables, whose ids are global."""
    g = ROYAL_FLOOR
    e = [
        solid("tomb_floor", 0, g, ROYAL_W, ROYAL_H - g),
        # The king is most of the height of his vault. A view centred on you shows
        # the brick under the floor, and his crown and his words are cut off.
        entity("CameraZone", 0, 0, ROYAL_W, ROYAL_H, id=f"{ids}_vault_view", name="the king's vault", mode="Default",
               priority=1, target_offset_y=-120),
        ledge("royal_west_plinth", 482, g - 64, 128),
        ledge("royal_east_plinth", 994, g - 64, 128),
        entity("BossSpawn", 796, g - 184, 88, 184, name="The Barrow King",
               brain="PhaseScript:barrow_king", encounter_id=placement),
        object_art("barrow_arch", 196, g, 158, 188),
        object_art("barrow_royal_canopy", 702, g, 336, 288),
        object_art("barrow_sarcophagus", 791, g, 152, 94),
        object_art("fantasy_junk_heap", 368, g, 160, 100),
        sign("royal_vigil_inscription", 332, g - 154, "JUMP THE TREMORS. LEAVE THE LAMP'S MARKS.", 496),
        *salvage_parts(placement, 1000, g),
        object_art("fantasy_junk_heap", 1126, g, 96, 60),
        breakable_prop(f"{ids}_west_urn", "barrow_ossuary_jar", 429, g, 47, 53,
                       respawn="OnRoomReload"),
        breakable_prop(f"{ids}_east_urn", "barrow_funeral_urn", 1137, g, 39, 50,
                       respawn="OnRoomReload"),
        torch("royal_vestibule_lamp", 244, 292),
        torch("royal_aisle_lamp", 512, 232, 300),
        torch("royal_dais_lamp", 799, 195, 370),
        torch("royal_goods_lamp", 1355, 310),
    ]
    return e


def royal_tomb():
    """Put the grave goods beyond the king's arena."""
    rid, g = ROYAL_TOMB, ROYAL_FLOOR
    e = royal_tomb_floor(KING_ENCOUNTER) + [
        mark("bob_royal_survey", 290, g - 34),
        edge("royal_to_tally", "back to the tally vault", 0, g, TALLY_VAULT, "tally_to_royal"),
        # The way in shuts while the king fights (Q190), in the passage's own
        # column, so a blow by the wall cannot carry the player out of his tomb.
        entity("LockWall", 0, g - 96, WALL, 96, id="royal_way_in", name="the king's door",
               gated_by=f"boss.at_rest {KING_ENCOUNTER}", look="temple_gate_iron"),
        edge("royal_to_cistern", "Through to the bell cistern", ROYAL_W - WALL, g, CISTERN, "cistern_to_royal"),
        *barrow_gate("royal_treasury_grille", 1216, g, f"boss.cleared {KING_ENCOUNTER}",
                     "temple_gate_iron", "the grave goods grille"),
        # The story's reward for the first victory: the king's bomb bag, and
        # two of his bombs beside it (drawn as the bomb: an item pickup draws
        # its item's held art).
        entity("PickupSpawn", 1268, g - 41, 36, 41, name="the king's bomb bag", kind="item:bombbag",
               respawn="Never", sprite="hill_mill_flour_sack"),
        *[entity("PickupSpawn", x, g - 26, 26, 26, name=f"the king's bomb {n}", kind="item:bomb", respawn="Never")
          for n, x in ((1, 1306), (2, 1326))],
        entity("ChestSpawn", 1350, g - 58, 76, 58, name="the king's grave goods", reward="currency:30"),
        entity("PickupSpawn", 1450, g - 54, 74, 54, name="the king's key ring",
               kind=f"item:{CRYPT_KEY}", respawn="Never", sprite="castle_kitchen_keys"),
        start(rid, 150, g),
    ]
    # Dressed by its Scene Composer composition: its sky and a lighter dark.
    return crypt(rid, e, "THE ROYAL TOMB", west=g, east=g,
                 lighting='\n    darkness: 35,\n    ambient: "#26212c",' + spatial_backdrop(rid))


#: The salt mine's hidden reward (`items.ron`).
GATE_DEVICE = "gateauthorization"
#: The king keeps his prisoner's key with his grave goods.
CRYPT_KEY = "barrowcryptkey"


def gaol():
    """The king's gaol, before his tomb: the gaoler's table and a barred
    cell at the east end, with Bob in it.

    The cell is the room's end. Its bars are the one way out, and they open
    when Bob's talk sets `bob_cage_unlocked` (Scout has the key from the
    king's grave goods). Bob waits by his cot. When Scout comes in, he walks
    to the bars (`bob_comes_to_the_bars`), so Scout can talk
    to him through them: a talk reaches 32 past each body's box.
    """
    rid, g = GAOL, GAOL_FLOOR
    bars, bars_h = GAOL_BARS_X, 144
    e = [
        solid("gaol_floor", 0, g, GAOL_W, GAOL_H - g),
        door("gaol_to_tally", "back to the tally vault", 64, g, TALLY_VAULT, "tally_to_gaol"),
        object_art("fantasy_trestle", 200, g, 106, 58),
        object_art("port_tavern_stool", 318, g, 31, 38),
        breakable_prop("gaol_supper_crock", "ceramic_lidded_crock", 236, g - 58, 36, 36, respawn="OnRoomReload"),
        sign("gaol_key_notice", 252, g - 176, "THE KEY STAYS WITH HIS MAJESTY.", 320),
        *[object_art("fantasy_grave_niche", x, g, 128, 112, name=f"gaol_old_cell_{n}")
          for n, x in enumerate((424, 576))],
        # The cell: a stone lintel from the vault down to the bars.
        solid("gaol_cell_lintel", bars, ROOF, 16, g - bars_h - ROOF),
        entity("LockWall", bars, g - bars_h, 16, bars_h, id="bob_cage_door", name="the cell door",
               gated_by="world.flag_set bob_cage_unlocked", look="temple_gate_iron"),
        sign("gaol_cell_notice", bars - 96, g - bars_h - 40, "TRESPASSERS HELD BY ROYAL ORDER.", 300),
        object_art("ranger_station_cot", 816, g, 150, 38, name="gaol_cell_cot"),
        object_art("hamlet_well_bucket", 976, g, 17, 32, name="gaol_cell_bucket"),
        # The capture brings the existing Bob here if he loses.
        mark("bob_cell_cot", GAOL_BOB_COT_X, g),
        # Where Bob stands to talk through the bars: just inside them.
        mark("bob_cell_bars", bars + 16 + 8, g - 35),
        torch("gaol_table_lamp", 250, 250), torch("gaol_cell_lamp", 700, 260, 220),
        start(rid, 140, g),
    ]
    return crypt(rid, e, "THE KING'S GAOL", lighting=TOMB_LIGHT)


def hall_royal_tomb():
    """Give the hall its own king and a door back."""
    g = ROYAL_FLOOR
    at, size = ROOMS_AT[HALL_TOMB]
    e = chamber_shell(*size, None, None, None) + royal_tomb_floor(HALL_KING, ids="hall_royal") + [
        door(HALL_TOMB_ENTRY, "back to the hall", 48, g, HALL, HALL_DOOR),
        start(HALL_TOMB, 150, g),
    ]
    return HALL_TOMB, room(HALL_TOMB, e, at=at, size=size, biome="barrow_vault", music="hobford_barrow",
                           bg="#181b23", title="THE BARROW KING (PRACTICE)", generator=GENERATOR,
                           extra=TOMB_LIGHT + "\n    practice: true,")


HALL_DOOR_YAML = f"""level_id: {HALL}
entities:
  - type: LoadingZone
    px: [416, 384]
    size: [48, 96]
    fields:
      id: {HALL_DOOR}
      name: "to the Barrow King"
      activation: Door
      target_room: {HALL_TOMB}
      target_zone: {HALL_TOMB_ENTRY}
      bidirectional: true
  - type: Switch
    px: [476, 448]
    size: [24, 32]
    fields:
      id: hall_barrow_king_life_switch
      name: "Barrow King life switch"
      prompt: "Revive or defeat the Barrow King"
      target_encounter: {HALL_KING}
      action: BossLife
"""


# The westward road climbs from the workshop, crosses the pass, and drops to Brackenford.
def mountain_road(rid, flats):
    _, (w, h) = ROOMS_AT[rid]
    assert flats[0][0] == 0 and flats[-1][1] == w
    path = [solid(f"road_floor_{i}", x0, y, x1 - x0, h - y)
            for i, (x0, x1, y) in enumerate(flats)]
    path += [slope(f"road_grade_{i}", x1, y, nx, ny)
             for i, ((_, x1, y), (nx, _, ny)) in enumerate(zip(flats, flats[1:]))]
    return path


def mountain_terraces(rid, landings):
    _, (w, h) = ROOMS_AT[rid]
    assert landings[0][0] == 0 and landings[-1][1] == w
    assert all(a[1] == b[0] for a, b in zip(landings, landings[1:]))
    floors = [(f"terrace {i}", top) for i, (_, _, top) in enumerate(landings)]
    check_reach(rid, floors)
    check_reach(rid, floors[::-1])
    return [solid(f"road_floor_{i}", left, top, right - left, h - top)
            for i, (left, right, top) in enumerate(landings)]


def terrace_rock(landings, x, w, h):
    floor, = [top for left, right, top, *_ in landings if left <= x and x + w <= right]
    return object_art("fantasy_strata", x, floor, w, h)


def mountain_outdoors(rid, e, title, *, dangerous=False, alpine=True, extra="", zoom=None):
    at, size = ROOMS_AT[rid]
    backdrop = "mountain_pass" if alpine else "hobford_gateside"
    return rid, room(rid, e, at=at, size=size, biome=COUNTRY_LOOK, music=COUNTRY_MUSIC,
                     bg="#afc7d9", title=title, generator=GENERATOR, dangerous=dangerous, zoom=zoom,
                     extra=f'\n    backdrop: "{backdrop}",{extra}')


def carved(landings, h, hollows):
    """The ground under `landings` less each rectangle (x0, y0, x1, y1) of
    `hollows`, as solids: columns side by side with the same spans are one."""
    xs = sorted({x for left, right, _ in landings for x in (left, right)} | {x for x0, _, x1, _ in hollows for x in (x0, x1)})
    columns = []
    for a, b in zip(xs, xs[1:]):
        top, = [t for left, right, t in landings if left <= a and b <= right]
        spans = [(top, h)]
        for x0, y0, x1, y1 in hollows:
            if x0 <= a and b <= x1:
                spans = [part for lo, hi in spans for part in ((lo, min(hi, y0)), (max(lo, y1), hi)) if part[1] > part[0]]
        if columns and columns[-1][2] == spans:
            columns[-1][1] = b
        else:
            columns.append([a, b, spans])
    return [solid(f"road_floor_{i}_{n}", a, lo, b - a, hi - lo)
            for i, (a, b, spans) in enumerate(columns) for n, (lo, hi) in enumerate(spans)]


#: The hollow in the mountain path: a second way up, from a slot in the lower
#: road to one in the upper road. (x0, y0, x1, y1) of each part.
HOLLOW_FLOOR = 832
HOLLOW_DOWN, HOLLOW_UP = (1440, 496, 1520, 640), (864, 400, 944, 640)
HOLLOW_HALL, HOLLOW_POOL = (864, 640, 1616, HOLLOW_FLOOR), (1152, HOLLOW_FLOOR, 1312, HOLLOW_FLOOR + 16)
HOLLOW_LIGHT = "#8fd8e6"


def slate_hollow(rid):
    """The hall under the path: quartz in slate, a spring that falls into a
    pool, and what a lost traveler left in the east end."""
    g = HOLLOW_FLOOR
    down, up = HOLLOW_DOWN, HOLLOW_UP
    ways = {
        "hollow_down": [(1472, 1552, g - 64), (1424, 1488, g - 128), (1440, 1480, g - 192), (1480, 1520, g - 256), (1440, 1480, g - 320)],
        "hollow_up": [(904, 968, g - 64), (864, 904, g - 128), (904, 944, g - 192), (864, 904, g - 256), (904, 944, g - 320), (864, 904, g - 384)],
    }
    for name, (_, top, *_), steps in (("the slot", down, ways["hollow_down"]), ("the chimney", up, ways["hollow_up"])):
        check_reach(rid, [("hall", g), *[(f"{name} {n}", y) for n, (_, _, y) in enumerate(steps)], (f"{name}'s lip", top)])
    top = HOLLOW_HALL[1]
    wall = lambda n, x, floor, w, h: object_art("fantasy_cave_deep_wall", x, floor, w, h, name=f"hollow rock {n}")
    hung = lambda kind, x, w, h, n=0: object_art(f"fantasy_cave_{kind}", x, top - 4 + h, w, h, name=f"hollow {kind} {n}")
    stood = lambda kind, x, w, h, n=0: object_art(f"fantasy_cave_{kind}", x, g + 2, w, h, name=f"hollow {kind} {n}")
    glow = lambda name, x, y, radius: entity("LightSource", x, y, 32, 32, name=name, radius=radius, color=HOLLOW_LIGHT, intensity=0.7)
    return [
        # Bedrock under the soil of the whole path, below its last grass.
        look_zone("the bedrock", 0, 608, 1904, ROOMS_AT[rid][1][1], RIVER_ROCK),
        # The rock behind the hollow. No piece rises over the road.
        wall(0, 686, 612, 268, 196), wall(1, 1344, 652, 206, 150),
        *[wall(n + 2, x, 912, 470, 343) for n, x in enumerate((848, 1160))],
        # The far end of the hall, then the slate that carries its roof.
        stood("distant_rock_spires", 1000, 236, 144), stood("distant_rock_spires", 1330, 210, 128, 1),
        hung("slate_vault", 936, 300, 54), hung("slate_vault", 1228, 220, 40, 1),
        stood("slate_column", 1070, 90, 192), stood("slate_column", 1540, 90, 192, 1),
        hung("calcite_curtain", 1000, 74, 49), hung("calcite_curtain", 1180, 60, 40, 1), hung("calcite_curtain", 1340, 88, 58, 2),
        stood("limestone_stalagmite", 1118, 34, 62), stood("limestone_stalagmite", 1318, 44, 80, 1),
        hung("root_drape", 944, 90, 57),
        *[ledge(f"{name}_lip", x0, y0, x1 - x0) for name, (x0, y0, x1, _) in (("hollow_down", down), ("hollow_up", up))],
        *[ledge(f"{name}_{n}", x0, y, x1 - x0) for name, steps in ways.items() for n, (x0, x1, y) in enumerate(steps)],
        water("hollow_pool", HOLLOW_POOL[0], g + 3, HOLLOW_POOL[2] - HOLLOW_POOL[0], HOLLOW_POOL[3] - g - 3),
        object_art("fantasy_cave_water_ribbon", 1264, g + 14, 40, 206, name="the spring"),
        object_art("fantasy_cave_quartz_seam", 962, g - 70, 150, 47, name="quartz in the west wall"),
        object_art("incidental_cave_crystals", 1100, g, 48, 44, name="crystals by the pool"),
        object_art("incidental_cave_crystals", 1484, g, 60, 54, name="crystals under the slot"),
        object_art("incidental_cave_mushrooms", 984, g, 40, 34, name="cave mushrooms"),
        object_art("incidental_cave_mushrooms", 1424, g, 36, 30, name="mushrooms at the step"),
        glow("the light of the pool", 1216, g - 40, 260), glow("the light of the crystals", 1352, g - 60, 200), glow("the light of the seam", 1050, g - 70, 220),
        entity("ChestSpawn", 1540, g - 58, 76, 58, name="a lost traveler's pack", reward="currency:25"),
        entity("NpcSpawn", 1180, g - 14, 20, 14, patrol_radius=20, character_id="wild_toad", brain_override="patrol_peaceful"),
        enemy("hollow_spider", "giant_spider", 1380, g, 58, 45),
    ]


def mountain_ascent():
    rid, w = MOUNTAIN_ASCENT, 2080
    landings = [(0, 448, 240), (448, 608, 288), (608, 800, 336), (800, 960, 400),
                (960, 1408, 448), (1408, 1552, 496), (1552, 1728, 544), (1728, 1904, 592),
                (1904, w, 640)]
    mountain_terraces(rid, landings)  # It checks each step of the road.
    e = [
        *carved(landings, ROOMS_AT[rid][1][1], (HOLLOW_DOWN, HOLLOW_UP, HOLLOW_HALL, HOLLOW_POOL)),
        *slate_hollow(rid),
        open_edge("ascent_to_pass", "toward the high pass", 0, 240, MOUNTAIN_PASS, "pass_to_ascent"),
        open_edge("ascent_to_ridge", "down to the workshop", w - WALL, 640, WORKSHOP, "ridge_to_ascent"),
        npc("npc_fantasy_trail_keeper", "fantasy_trail_keeper", "Talk to Mara", 1260, 448, brain="townsfolk_roam"),
        npc("centaur_ranger", "fantasy_ridge_centaur", "Talk to the trail centaur", 1160, 448, w=80, h=84),
        object_art("fantasy_pines", 1110, 448, 146, 158),
        terrace_rock(landings, 1572, 132, 108),
        terrace_rock(landings, 1936, 142, 120),
        # Campaign phase C: a crumble ledge on an optional mountainside step
        # above the mid-ridge terrace; the stone road stays the required route.
        entity("BreakablePlatform", 980, 400, 128, 16, id="ascent_crumble_ledge",
               name="a crumbled ridge step", max_hp=1.0, respawn="AfterSeconds",
               respawn_seconds=2.5, collision="Solid", trigger="OnStand",
               look="unstable_ledge_limestone", break_banner=True),
        solid("ridge_fold_wall", 344, 192, 48, 48),
        piece("hill_fell_fold_wall", 344, 192),
        enemy("workshop_ridge_imp", "imp", 296, 174, 32, 32),
        start(rid, 1840, 592),
    ]
    return mountain_outdoors(rid, e, "THE MOUNTAIN PATH", dangerous=True)


PASS_WINCH = "high_pass_gallery_winch"
PASS_GALLERY_OPEN = "high_pass_gallery_open"


def mountain_pass():
    """The mountain at the divide. The road climbs over it, past the storm
    shelter in its top. The service gallery is a tunnel through its foot; a
    chimney in the east face goes down into it."""
    rid, w = MOUNTAIN_PASS, 2048
    summit = 224
    gallery = [(0, 224, 304), (224, 320, 336), (320, 496, 384), (496, 592, 416),
               (592, 688, 448), (688, 800, 480), (800, 912, 512), (912, 1088, 544),
               (1088, w, 560)]
    shelves = [(384, 544, 256), (544, 1088, summit), (1088, 1248, 272),
               (1248, 1408, 320), (1408, 1488, 384), (1600, 1744, 432)]
    # The roof of the gallery: (x0, x1, y). Each end is a low mouth.
    roofs = [(384, 592, 320), (592, 688, 336), (688, 800, 368), (800, 912, 400),
             (912, 1088, 432), (1088, 1600, 448), (1600, 1744, 496)]
    over = lambda rows, x: next(y for left, right, y in rows if left <= x < right)
    cuts = sorted({x for left, right, _ in shelves + roofs for x in (left, right)})
    mountain = [(x0, x1, over(shelves, x0), over(roofs, x0)) for x0, x1 in zip(cuts, cuts[1:])
                if any(left <= x0 < right for left, right, _ in shelves)]
    shelf_tops = [("west approach", 288), *[(f"shelf {i}", y) for i, (_, _, y) in enumerate(shelves)],
                  ("east approach", 496), ("east entrance", 560)]
    check_reach(rid, shelf_tops)
    check_reach(rid, shelf_tops[::-1])
    gallery_posts = [post(x, over(roofs, x), over(gallery, x)) for x in (576, 672, 816, 976, 1152, 1312, 1440)]
    e = [
        *mountain_terraces(rid, gallery),
        # The rock of the mountain at the back of the gallery.
        # No piece rises over the ground.
        *[object_art("fantasy_cave_deep_wall", x, floor, rw, round(rw * 343 / 470), name=f"gallery rock {n}")
          for n, (x, floor, rw) in enumerate(((388, 600, 470), (760, 600, 470), (1090, 600, 320), (1390, 568, 200), (1556, 568, 186)))],
        *[solid(f"pass_mountain_{i}", x0, y, x1 - x0, roof - y) for i, (x0, x1, y, roof) in enumerate(mountain)],
        *[look_zone(f"the rock of the pass {i}", x0, y + 16, x1, roof, RIVER_ROCK)
          for i, (x0, x1, y, roof) in enumerate(mountain)],
        # The top of the mountain, behind the shelter's door.
        hillside(697, summit, 404, summit),
        *[entity("LightSource", x, over(gallery, x) - 72, 32, 32, name=f"gallery lantern {x}", radius=190.,
                 color="#ffb25b", intensity=.9) for x in (610, 860, 1230, 1540)],
        ledge("pass_west_approach", 240, 288, 112),
        ledge("pass_east_approach", 1776, 496, 144),
        ledge("pass_lookout_perch", 1112, 192, 104),
        supports(1112, 192, 104, 80, rails=False),
        supports(1776, 496, 144, 64, rails=False),
        entity("PickupSpawn", 1152, 168, 24, 24, name="oil on the lookout", kind="health:2"),
        # From the gallery, this ledge gives access to the east shelf.
        ledge("pass_recovery_ledge", 1456, 496, 64),
        entity("LockWall", 448, 320, 16, 64, id="high_pass_gallery_west", name="west gallery shutter",
               gated_by=f"world.flag_set {PASS_GALLERY_OPEN}", look="hill_gate_barrier"),
        entity("LockWall", 1696, 496, 16, 64, id="high_pass_gallery_east", name="east gallery shutter",
               gated_by=f"world.flag_set {PASS_GALLERY_OPEN}", look="hill_gate_barrier"),
        *[house_prop("fantasy_joinery_post", x, summit, 13, 108,
                     name=f"winch upright {x}", structure=True) for x in (628, 695)],
        house_prop("fantasy_joinery_walk", 619, summit - 99, 98, 12, name="winch beam", structure=True),
        object_art("barrow_mechanism_belt", 656, summit - 34, 7, 59, name="winch west chain"),
        object_art("barrow_mechanism_belt", 673, summit - 34, 7, 59, name="winch east chain"),
        object_art("barrow_mechanism_sheave", 654, summit - 75, 28, 28, name="winch pulley"),
        object_art("barrow_mechanism_crank", 636, summit - 8, 64, 64, name="winch handle"),
        entity("Switch", 636, summit - 72, 64, 64, id=PASS_WINCH, name="the gallery winch",
               prompt="Open the service gallery", action="ToggleFlag", prop="winch handle", on_activate=f"world.set_flag {PASS_GALLERY_OPEN} true"),
        open_edge("pass_to_ascent", "down to the workshop ridge", w - WALL, 560, MOUNTAIN_ASCENT, "ascent_to_pass"),
        open_edge("pass_to_descent", "across the divide", 0, 304, MOUNTAIN_DESCENT, "descent_to_pass"),
        threshold("pass_to_shelter", "Into the storm shelter", 901, summit,
                  MOUNTAIN_SHELTER, "shelter_to_pass", "hobford_iron"),
        object_art("fantasy_shelter_face", 783, summit, 232, 132),
        terrace_rock(shelves, 1258, 108, 82),
        terrace_rock(shelves, 1408, 80, 60),
        piece("hill_fell_cairn", 722, summit - 48),
        *stake_board("pass_east_route", 1916, 560, "HIGH PASS", "TAKE THE STONE SHELVES"),
        sheep(176, 304),
        *grass("pass", ((86, 304), (184, 304), (564, summit), (1010, summit), (1930, 560))),
        entity("CameraZone", 647, 0, 464, 320, id="high_pass_overlook", name="the divide", mode="Default",
               target_offset_y=-116, zoom=0.85),
        enemy("high_pass_greater_imp", "greater_imp", 1380, 304, 44, 50),
        start(rid, 1940, 560),
    ]
    return mountain_outdoors(rid, e, "THE HIGH PASS", dangerous=True,
                             extra=f"\n    {intgrid_ron(structure=gallery_posts)}")


def mountain_shelter():
    rid, g = MOUNTAIN_SHELTER, 352
    at, (w, h) = ROOMS_AT[rid]
    e = [
        *chamber_shell(w, h, west=None, east=None, roof_slot=None),
        solid("shelter_west", 0, g, 480, h - g),
        solid("shelter_pool", 480, g + 32, 320, h - g - 32),
        solid("shelter_east", 800, g, w - 800, h - g),
        object_art("fantasy_shelter_face", 15, g, 188, 144),
        threshold("shelter_to_pass", "Out to the pass", 111, g, MOUNTAIN_PASS,
                  "pass_to_shelter", "hobford_iron"),
        torch("shelter_door_lamp", 170, 260),
        npc("npc_fantasy_wayfarer", "fantasy_wayfarer", "Talk to Anwen", 327, g),
        npc("faerie_trail", "fantasy_shelter_faerie", "Talk to the trail faerie", 710, g + 12,
            brain="turn_to_visitors", w=24, h=32),
        object_art("fantasy_strata", 590, g + 32, 144, 112),
        sign("shelter_mark", 365, 235, "KEEP A LOG DRY FOR THE NEXT TRAVELER.", 360),
        torch("shelter_fire", 225, 283), torch("shelter_far_lamp", 843, 260),
        entity("PickupSpawn", 376, g - 28, 24, 24, name="shelter oil", kind="health:2"),
        entity("ChestSpawn", 928, g - 58, 76, 58, name="the travelers' tin", reward="currency:6"),
        start(rid, 138, g),
    ]
    return rid, room(rid, e, at=at, size=(w, h), biome="cave", music=COUNTRY_MUSIC, bg="#232933",
                     title="THE STORM SHELTER", generator=GENERATOR, extra=UNDERGROUND_DARK)


def mountain_descent():
    rid, w = MOUNTAIN_DESCENT, 2688
    landings = [(0, 288, 880), (288, 448, 816), (448, 608, 768), (608, 784, 704),
                (784, 1168, 656), (1168, 1312, 608), (1312, 1440, 560), (1440, 1616, 496),
                (1616, 1968, 448), (1968, 2128, 384), (2128, 2272, 336), (2272, 2416, 288),
                (2416, w, 256)]
    e = [
        *mountain_terraces(rid, landings),
        open_edge("descent_to_pass", "back up to the pass", w - WALL, 256, MOUNTAIN_PASS, "pass_to_descent"),
        open_edge("descent_to_brackenford", "down to Brackenford", 0, 880, BRACKENFORD, "brackenford_to_descent"),
        terrace_rock(landings, 1980, 132, 108),
        object_art("fantasy_pines", 1728, 448, 146, 158),
        object_art("fantasy_pines", 1018, 656, 146, 158),
        object_art("fantasy_pines", 116, 880, 146, 158),
        object_art("hill_fell_gorse", 935, 656, 84, 48),
        sheep(203, 880), sheep(989, 656),
        *grass("alder_path", ((44, 880), (222, 880), (939, 656), (1100, 656), (1776, 448), (2534, 256))),
        enemy("alder_descent_gargoyle", "gargoyle", 1848, 448, 48, 72),
        enemy("alder_descent_manticore", "manticore", 1080, 656, 78, 76),
        start(rid, 2570, 256),
    ]
    return mountain_outdoors(rid, e, "THE ALDER DESCENT", dangerous=True)


def brackenford():
    rid, w, g = BRACKENFORD, 2688, 416
    e = [
        *mountain_road(rid, [(0, w, g)]),
        open_edge("brackenford_to_descent", "back up the alder road", w - WALL, g, MOUNTAIN_DESCENT, "descent_to_brackenford"),
        open_edge("brackenford_to_watch", "toward the old watch", 0, g, OLD_WATCH, "old_watch_to_brackenford"),
        piece("hill_village_cottage", 400, g - 212),
        piece("hill_village_inn", 1456, g - 212),
        piece("hill_village_well", 1108, g - 142),
        object_art("fantasy_cooper_facade", 2048, g, 316, 204),
        object_art("fantasy_loft_dormer", 1623, g - 112, 88, 86),
        front("brackenford_cottage", 620, g),
        front("brackenford_inn", 1580, g),
        front("brackenford_cooperage", 2240, g),
        threshold("brackenford_inn_balcony", "Into the Alder Arms loft", 1667, g - 112,
                  "brackenford_inn", "brackenford_inn_balcony_out", "hobford_red"),
        ledge("cooperage_loading_step", 2042, g - 48, 120),
        ledge("cooperage_roof", 2085, g - 112, 242),
        ledge("inn_wood_rack", 1432, g - 48, 94),
        ledge("well_market_canopy", 1178, g - 68, 147),
        object_art("fantasy_market_canopy", 1178, g, 147, 74),
        *grass("alder_town", ((128, g), (324, g), (728, g), (939, g), (1326, g),
                              (1882, g), (1956, g), (2380, g), (2560, g))),
        breakable_prop("alder_cooper_barrel", "fracture_stave_barrel", 2129, g, 38, 45, respawn="OnRoomReload"),
        breakable_prop("alder_well_urn", "ceramic_water_pitcher", 997, g, 40, 44, respawn="OnRoomReload"),
        ledge("brackenford_cottage_porch", 420, g - 48, 80),
        ledge("brackenford_cottage_roof", 460, g - 112, 240),
        ledge("brackenford_inn_porch", 1476, g - 48, 80),
        ledge("brackenford_inn_roof", 1516, g - 112, 300),
        solid("brackenford_well_curb", 1120, g - 48, 64, 48),
        entity("PickupSpawn", 1680, g - 112 - 28, 24, 24, name="a coin from the gutter", kind="currency:3"),
        npc("faerie_trail", "fantasy_alder_faerie", "Talk to the roof faerie", 1780, g - 140,
            brain="turn_to_visitors", w=24, h=32),
        npc("dwarf_wayfarer", "fantasy_alder_farrier", "Talk to the farrier", 1981, g, w=37, h=53),
        npc("minotaur", "fantasy_brackenford_minotaur", "Talk to the minotaur", 672, g, w=48, h=88),
        # The mouth of the dragon's cave, in the hill between the cottage and
        # the well. The chamber itself is under the village's west half.
        object_art("fantasy_shelter_face", 784, g, 144, 110),
        threshold("brackenford_to_cave", "Down to the dragon's cave", 856, g, DRAGON_CAVE,
                  "cave_to_brackenford", "hobford_iron"),
        entity("PickupSpawn", 2152, g - 28, 24, 24, name="oil for the pass", kind="health:2"),
        hen(rid, 1, 957, g), hen(rid, 2, 1255, g),
        *stake_board("brackenford_road_board", 2480, g, "BRACKENFORD", "BREAD AT THE INN"),
        *stake_board("brackenford_west_board", 220, g, "THE OLD WATCH", "KEEP OUT OF THE PEN"),
        start(rid, 2400, g),
    ]
    return mountain_outdoors(rid, e, "BRACKENFORD", alpine=False)


def old_watch():
    rid, w, g = OLD_WATCH, 1600, 416
    e = [
        *mountain_road(rid, [(0, 320, 352), (560, w, g)]),
        open_edge("old_watch_to_brackenford", "back to Brackenford", w - WALL, g, BRACKENFORD, "brackenford_to_watch"),
        open_edge("watch_to_slatepine", "west into Slatepine", 0, 352, SLATEPINE, "slatepine_to_watch"),
        solid("ruin_threshold", 608, g - 48, 80, 48),
        solid("watch_fold_wall", 688, g - 48, 48, 48),
        ledge("watch_entry_lookout", 1328, g - 64, 112),
        object_art("fantasy_strata", 1328, g, 112, 64),
        object_art("fantasy_grave_niche", 374, 366, 128, 112),
        object_art("fantasy_strata", 550, g, 140, 94),
        piece("hill_fell_fold_wall", 688, g - 48),
        object_art("fantasy_grave_niche", 782, g, 128, 112),
        enemy("old_watch_bellback", "fantasy_bellback", 220, 352, 66, 54),
        enemy("old_watch_treant", "treant", 974, g, 68, 108),
        entity("ChestSpawn", 110, 352 - 58, 76, 58, name="the watch's toll box", reward="currency:14"),
        *stake_board("old_watch_waymark", 1480, g, "THE OLD WATCH", "MIND THE ROOTS"),
        *stake_board("old_watch_bell_sign", 445, 386, "BELLBACK'S PEN", "PLEASE DO NOT RING"),
        start(rid, 1450, g),
    ]
    return mountain_outdoors(rid, e, "THE OLD WATCH", dangerous=True, alpine=False,
                             extra='\n    entity_identity_fields: {"EnemySpawn": "name"},')


#: The cave under Brackenford. `CAVE_FLOOR` is the walk; `CAVE_BED_TOP` is the
#: rock the dragon lives on, one step above it at the deep end.
CAVE_FLOOR = 448
CAVE_BED_TOP = 384
CAVE_BED_X = 1152


def dragon_cave():
    """THE DRAGON'S CAVE. The chamber under the west half of Brackenford: the
    mouth by the west wall, a walk east, and the dragon's rock bed at the deep
    end. The dragon keeps its own catalog brain, a patrol that paces a little
    way and does not attack; the way out is the door it came in by."""
    rid, g, bed = DRAGON_CAVE, CAVE_FLOOR, CAVE_BED_TOP
    at, (w, h) = ROOMS_AT[rid]
    check_reach(rid, [("the cave floor", g), ("the dragon's bed", bed)])
    e = [
        *chamber_shell(w, h, west=None, east=None, roof_slot=None),
        solid("cave_floor", 0, g, w, h - g),
        solid("dragon_bed", CAVE_BED_X, bed, w - CAVE_BED_X - WALL, g - bed),
        object_art("fantasy_shelter_face", 24, g, 176, 132),
        threshold("cave_to_brackenford", "Back up to Brackenford", 118, g, BRACKENFORD,
                  "brackenford_to_cave", "hobford_iron"),
        start(rid, 240, g),
        torch("cave_mouth_lamp", 208, g - 128),
        object_art("fantasy_strata", 384, g, 160, 128),
        sign("cave_drove_mark", 480, g - 190, "THE OLD DROVE. MIND THE DRAUGHT.", 320),
        entity("PickupSpawn", 640, g - 28, 24, 24, name="a scale it shed", kind="currency:5"),
        object_art("fantasy_strata", 768, g, 128, 96),
        object_art("fantasy_strata", 960, g, 176, 144),
        # Campaign phase C: an optional crumble step to the dragon's bed; the
        # bed is also a direct jump, so nothing here is required.
        entity("BreakablePlatform", 1040, g - 32, 112, 16, id="dragon_cave_crumble_ledge",
               name="a ledge off the drove rock", max_hp=1.0, respawn="AfterSeconds",
               respawn_seconds=2.5, collision="Solid", trigger="OnStand",
               look="unstable_ledge_sandstone", break_banner=True),
        torch("cave_bed_lamp", 1216, bed - 136),
        npc("dragon", "fantasy_dragon_cave", "Talk to the dragon", 1464, bed, w=144, h=132),
        entity("ChestSpawn", 1664, bed - 58, 76, 58, name="the dragon's hoard", reward="currency:24"),
    ]
    return rid, room(rid, e, at=at, size=(w, h), biome="cave", music=COUNTRY_MUSIC,
                     bg="#232933", title="THE DRAGON'S CAVE", generator=GENERATOR,
                     extra=UNDERGROUND_DARK)


def slatepine():
    rid, w, g = SLATEPINE, 2176, 352
    terraces = [(0, 448, g), (448, 704, 400), (704, 1376, 448),
                (1376, 1600, 400), (1600, w, g)]
    e = [
        *mountain_terraces(rid, terraces),
        open_edge("slatepine_to_watch", "back to the Old Watch", w - WALL, g, OLD_WATCH, "watch_to_slatepine"),
        open_edge("slatepine_to_slatewater", "down the quarry road", 0, g, SLATEWATER, "slatewater_to_slatepine"),
        *far_west.slatepine_rope(sys.modules[__name__]),
        start(rid, 2000, g),
        object_art("fantasy_pines", 1800, g, 212, 178),
        object_art("fantasy_pines", 380, g, 178, 156),
        object_art("fantasy_pines", 480, 400, 180, 184),
        object_art("fantasy_pines", 1460, 400, 152, 160),
        object_art("fantasy_strata", 765, 448, 148, 92),
        object_art("fantasy_strata", 1184, 448, 156, 104),
        enemy("slatepine_cockatrice", "cockatrice", 1818, g, 56, 58),
        enemy("slatepine_wyvern", "wyvern", 1030, 378, 136, 108),
        ledge("pine_roots", 1072, 396, 112),
        ledge("pine_outcrop", 1184, 336, 144),
        entity("ChestSpawn", 1250, 278, 76, 58, name="a surveyor's satchel", reward="currency:12"),
        *stake_board("slatepine_waymark", 2072, g, "SLATEPINE", "QUARRY ROAD WEST"),
    ]
    return mountain_outdoors(rid, e, "SLATEPINE TRAVERSE", dangerous=True, zoom=1.23)


def slatewater():
    rid, w, g = SLATEWATER, 2048, 352
    e = [
        *mountain_road(rid, [(0, w, g)]),
        open_edge("slatewater_to_slatepine", "up the quarry road", w - WALL, g, SLATEPINE, "slatepine_to_slatewater"),
        open_edge("slatewater_to_spillway", "follow the spillway", 0, g, SPILLWAY, "spillway_to_slatewater"),
        start(rid, 1890, g),
        object_art("fantasy_cooper_facade", 676, g, 316, 204),
        object_art("fantasy_market_canopy", 1272, g, 184, 84),
        object_art("fantasy_cooper_tool_rack", 708, g - 36, 74, 78),
        object_art("fantasy_trestle", 929, g, 106, 58),
        object_art("fantasy_strata", 1010, g, 95, 74),
        object_art("fantasy_strata", 1144, g, 112, 86),
        object_art("fantasy_service_counter", 1280, g, 168, 26),
        object_art("fantasy_strata", 1584, g, 160, 124),
        *grass("quarry", ((245, g), (514, g), (1056, g), (1720, g))),
        *[part for who, node, prompt, x, other in (
            ("chert", "miner", "Talk to Chert", 1104, 1226), ("mica", "merchant", "Talk at the stall", 1350, 1420), ("gneiss", "inventor", "Talk to Gneiss", 972, 740))
          for part in (npc(f"npc_slatewater_{who}", f"fantasy_slatewater_{node}", prompt, x, g, w=35, h=42, brain="walks_to_town"),
                       entity("DebugLabel", x, g - 1, 1, 1, name=f"slatewater_{who}_post", text=""), entity("DebugLabel", other, g - 1, 1, 1, name=f"slatewater_{who}_round", text=""))],
        front("slatewater_bunkhouse", 868, g),
        entity("ShrineSpawn", 520, g - 80, 44, 80, id="slatewater_bench", name="The quarry bench", after_rest="bench_rest"),
        object_art("fantasy_shelter_face", 1520, g, 192, 144),
        threshold("slatewater_to_adit", "Enter the quarry adit", 1622, g, ADIT,
                  "adit_to_slatewater", "hobford_iron"),
        *stake_board("slatewater_waymark", 1780, g, "SLATEWATER", "SPILLWAY WEST"),
    ]
    return mountain_outdoors(rid, e, "SLATEWATER QUARRY", alpine=False)


def slatewater_spillway():
    rid, w, g = SPILLWAY, 1920, 352
    e = [
        *mountain_terraces(rid, [(0, 656, 448), (656, 1248, 400), (1248, w, g)]),
        open_edge("spillway_to_slatewater", "back to Slatewater", w - WALL, g, SLATEWATER, "slatewater_to_spillway"),
        open_edge("spillway_to_reedwater", "follow the stream", 0, 448, REEDWATER, "reedwater_to_spillway"),
        start(rid, 1750, g),
        object_art("fantasy_pines", 1344, g, 190, 152),
        object_art("fantasy_strata", 512, 448, 140, 116),
        ledge("spillway_broken_weir", 880, 352, 144),
        ledge("spillway_watch_stone", 720, 288, 160),
        entity("PickupSpawn", 776, 268, 24, 24, name="a lost quarry token", kind="currency:6"),
        enemy("slatewater_spillway_ram", "fantasy_bellback", 1060, 400, 66, 54),
        object_art("fantasy_shelter_face", 218, 448, 192, 144),
        threshold("spillway_to_reservoir", "Down to the reservoir", 314, 448, RESERVOIR,
                  "reservoir_to_spillway", "hobford_iron"),
        *stake_board("spillway_waymark", 1550, g, "THE SPILLWAY", "RESERVOIR BELOW"),
    ]
    return mountain_outdoors(rid, e, "SLATEWATER SPILLWAY", dangerous=True, alpine=False)


def slatewater_adit():
    rid, g = ADIT, 448
    at, (w, h) = ROOMS_AT[rid]
    e = [
        *chamber_shell(w, h, west=g, east=None, roof_slot=None),
        solid("adit_floor", 0, g, w, h - g),
        edge("adit_to_reservoir", "follow the drain", 0, g, RESERVOIR, "reservoir_to_adit"),
        object_art("fantasy_shelter_face", 1380, g, 192, 144),
        threshold("adit_to_slatewater", "Up to the quarry", 1478, g, SLATEWATER,
                  "slatewater_to_adit", "hobford_iron"),
        start(rid, 1370, g),
        entity("PickupSpawn", 1320, g - 28, 24, 24, name="a quarry lantern", kind="ability:lantern",
               respawn="Persistent"),
        solid("low_adit_roof", 626, 224, 448, 104),
        object_art("fantasy_strata", 768, g, 148, 72),
        entity("EnemySpawn", 920, 328, 78, 45, name="adit_ceiling_spider",
               character_id="giant_spider", grounding="Ceiling", respawn="OnRoomReenter"),
        torch("adit_entry_lamp", 1190, g - 112),
        torch("adit_drain_lamp", 278, g - 112),
        sign("adit_drain_board", 360, g - 166, "RESERVOIR WEST", 236),
    ]
    return rid, room(rid, e, at=at, size=(w, h), biome="cave", music=COUNTRY_MUSIC,
                     bg="#232933", title="SLATEWATER ADIT", generator=GENERATOR, dangerous=True,
                     extra='\n    darkness: 56,\n    ambient: "#18140f",')


def slatewater_reservoir():
    rid, g = RESERVOIR, 448
    at, (w, h) = ROOMS_AT[rid]
    e = [
        *chamber_shell(w, h, west=None, east=g, roof_slot=None),
        solid("west_walk", 0, g, 528, h - g),
        solid("reservoir_bed", 528, g + 32, 432, h - g - 32),
        solid("east_walk", 960, g, w - 960, h - g),
        water("slatewater_basin", 528, g - 10, 432, 42),
        edge("reservoir_to_adit", "toward the quarry adit", w - WALL, g, ADIT, "adit_to_reservoir"),
        threshold("reservoir_to_spillway", "Up to the spillway", 150, g, SPILLWAY,
                  "spillway_to_reservoir", "hobford_iron"),
        object_art("fantasy_shelter_face", 56, g, 192, 144),
        start(rid, 1330, g),
        ledge("west_sluice_step", 435, g - 48, 134),
        ledge("sluice_bridge", 605, g - 96, 275),
        ledge("east_sluice_step", 922, g - 48, 132),
        supports(424, g - 100, 652, 180),
        torch("sluice_lamp", 720, g - 182),
        torch("reservoir_exit_lamp", 280, g - 112),
        enemy("reservoir_earth_elemental", "earth_elemental", 1170, g, 56, 56),
        entity("ChestSpawn", 686, g - 154, 76, 58, name="the sluice keeper's chest", reward="currency:20"),
        sign("reservoir_spillway_board", 335, g - 166, "STAIRS TO THE SPILLWAY", 260),
    ]
    return rid, room(rid, e, at=at, size=(w, h), biome="cave", music=COUNTRY_MUSIC,
                     bg="#202e32", title="SLATEWATER RESERVOIR", generator=GENERATOR, dangerous=True,
                     extra='\n    darkness: 42,\n    ambient: "#112224",')


def reedwater():
    rid, g = REEDWATER, 448
    at, (w, h) = ROOMS_AT[rid]
    piers = [(x, 96) for x in range(592, 1376, 112)] + [(1376, 64)]
    e = [
        solid("reedwater_west_shore", 0, g, 576, h - g),
        solid("reedwater_channel", 576, g + 32, 880, h - g - 32),
        solid("reedwater_east_shore", 1456, g, 656, h - g),
        water("reedwater_floodplain", 576, g - 8, 880, 40),
        *[solid(f"reedwater_pier_{x}", x, g, width, 32) for x, width in piers],
        *[object_art("hill_stepping_stone", x, g + 32, width, 44) for x, width in piers],
        open_edge("reedwater_to_spillway", "up to the spillway", w - WALL, g, SPILLWAY, "spillway_to_reedwater"),
        open_edge("reedwater_to_ferry", "toward the ferry", 0, g, REED_FERRY, "ferry_to_reedwater"),
        start(rid, 1920, g),
        object_art("fantasy_moor_sedge", 1756, g, 140, 78),
        object_art("fantasy_moor_sedge", 376, g, 126, 70),
        object_art("fantasy_moor_sedge", 790, g + 18, 62, 52),
        object_art("fantasy_moor_sedge", 1205, g + 18, 66, 59),
        enemy("reedwater_siren", "siren", 1184, g, 48, 72),
        enemy("reedwater_kappa", "kappa", 856, g, 54, 60),
        ledge("reedwater_high_bank", 1616, g - 48, 132),
        ledge("reedwater_egret_ledge", 1504, g - 96, 132),
        entity("PickupSpawn", 1550, g - 132, 24, 24, name="a ferry token", kind="currency:5"),
        *stake_board("reedwater_waymark", 1980, g, "REEDWATER", "FERRY WEST"),
    ]
    return rid, room(rid, e, at=at, size=(w, h), biome=WOODS_LOOK, music=COUNTRY_MUSIC,
                     bg="#98b8b3", title="REEDWATER FLOODPLAIN", generator=GENERATOR, dangerous=True,
                     zoom=0.9)


def reed_ferry():
    rid, w, g = REED_FERRY, 1792, 448
    e = [
        open_edge("ferry_to_sedgemoot", "west to Sedgemoot", 0, g, far_west.SEDGEMOOT, "sedgemoot_to_ferry"),
        *far_west.ferry_rope(sys.modules[__name__]), *far_west.ferry_stall(sys.modules[__name__], g),
        npc("npc_sedgemoot_skerry", "sedgemoot_skerry", "Talk", 1010, g, brain="walks_to_town", w=35, h=42),
        *mountain_road(rid, [(0, w, g)]),
        open_edge("ferry_to_reedwater", "out along the reed banks", w - WALL, g, REEDWATER, "reedwater_to_ferry"),
        start(rid, 1616, g),
        object_art("fantasy_market_canopy", 960, g, 198, 106),
        piece("hill_village_cottage", 680, g - 212),
        object_art("history_country_boat", 454, g, 176, 62),
        # The arch of the mound is as wide as the door in it.
        object_art("fantasy_burial_entry", 1232, g, 356, 172),
        threshold("ferry_to_chapel", "Descend to the chapel", 1410, g, REED_CHAPEL,
                  "chapel_to_ferry", "hobford_iron"),
        object_art("fantasy_shelter_face", 170, g, 200, 140),
        threshold("ferry_to_undercroft", "Go down the ferry stairs", 270, g, REED_UNDERCROFT,
                  "undercroft_to_ferry", "hobford_iron"),
        npc("centaur_ranger", "fantasy_reed_ferry_keeper", "Talk to the ferryman", 1080, g, w=84, h=84),
        npc("kobold_merchant", "fantasy_reed_ferry_trader", "Talk to the boatwright", 906, g, w=35, h=42),
        entity("ShrineSpawn", 644, g - 80, 44, 80, id="reed_ferry_bench", name="The ferry bench", after_rest="bench_rest"),
        *stake_board("reed_ferry_waymark", 1640, g, "REED FERRY", "CHAPEL STAIRS"),
        object_art("fantasy_moor_sedge", 398, g, 137, 80),
    ]
    return mountain_outdoors(rid, e, "REED FERRY", alpine=False)


def reed_chapel():
    rid, g = REED_CHAPEL, 416
    at, (w, h) = ROOMS_AT[rid]
    terraces = [(0, 304, g), (304, 528, g + 48), (528, 1056, g + 96),
                (1056, 1248, g + 48), (1248, w, g)]
    e = [
        *chamber_shell(w, h, west=g, east=None, roof_slot=None),
        *mountain_terraces(rid, terraces),
        edge("chapel_to_undercroft", "through the choir arch", 0, g, REED_UNDERCROFT,
             "undercroft_to_chapel"),
        object_art("fantasy_burial_entry", 1248, g, 144, 134),
        threshold("chapel_to_ferry", "Up to the ferry landing", 1320, g, REED_FERRY, "ferry_to_chapel",
                  "hobford_iron"),
        start(rid, 1312, g),
        object_art("barrow_arch", 528, g + 96, 280, 237),
        object_art("barrow_arch", 826, g + 96, 210, 207),
        ledge("chapel_choir_step", 818, g + 32, 146),
        ledge("chapel_gallery", 650, g - 16, 156),
        entity("ChestSpawn", 698, g - 74, 76, 58, name="the bell ringer's purse", reward="currency:14"),
        enemy("reed_chapel_statue", "living_statue", 682, g + 96, 102, 150),
        torch("chapel_east_lamp", 1158, g - 72),
        torch("chapel_choir_lamp", 180, g - 108),
    ]
    return rid, room(rid, e, at=at, size=(w, h), biome="cave", music=COUNTRY_MUSIC,
                     bg="#282838", title="THE REED CHAPEL", generator=GENERATOR, dangerous=True,
                     extra='\n    darkness: 47,\n    ambient: "#211d2a",')


def reed_undercroft():
    rid, g = REED_UNDERCROFT, 416
    at, (w, h) = ROOMS_AT[rid]
    e = [
        *chamber_shell(w, h, west=g, east=g, roof_slot=None),
        solid("crypt_floor", 0, g, w, h - g),
        edge("undercroft_to_hold", "west, to a grate", 0, g, far_west.HOLD, "hold_to_undercroft"),
        edge("undercroft_to_chapel", "toward the choir arch", w - WALL, g, REED_CHAPEL, "chapel_to_undercroft"),
        object_art("fantasy_burial_entry", 68, g, 182, 154),
        threshold("undercroft_to_ferry", "Up the ferry stairs", 158, g, REED_FERRY, "ferry_to_undercroft",
                  "hobford_iron"),
        start(rid, 1280, g),
        solid("crypt_west_step", 376, g - 32, 48, 32),
        solid("crypt_shelf", 424, g - 48, 344, 48),
        solid("crypt_east_step", 768, g - 32, 48, 32),
        ledge("ossuary_step", 702, g - 96, 120),
        ledge("ossuary_ledge", 552, g - 160, 150),
        supports(552, g - 160, 150, 112, rails=False),
        enemy("reed_undercroft_naga", "naga", 874, g, 54, 84),
        object_art("barrow_sarcophagus", 458, g - 48, 200, 96),
        entity("ChestSpawn", 586, g - 218, 76, 58, name="the ferry charter chest", reward="currency:24"),
        torch("undercroft_chart_lamp", 645, g - 198),
        torch("undercroft_exit_lamp", 300, g - 124),
    ]
    return rid, room(rid, e, at=at, size=(w, h), biome="cave", music=COUNTRY_MUSIC,
                     bg="#292331", title="THE REED UNDERCROFT", generator=GENERATOR, dangerous=True,
                     extra='\n    darkness: 52,\n    ambient: "#211d2a",')


# ------------------------------------------- the town under the gate stack

STREET = 608
BOSS = "first_system_boss"
#: Oiler's post: he stands at his workshop, and speaks when a player comes
#: up to him (the scene `oiler_notices`).
OILER_X = 1100


def market():
    """THE DRAIN MARKET. A street under the gate stack, in the town past
    level 1: stalls with awnings over it, Oiler's workshop, the news board,
    the drain cover down to the culvert. East is the gate stack."""
    rid = MARKET
    _, (w, h) = ROOMS_AT[rid]
    g = STREET
    # The awnings step up from the soup stall to the gantry over the street:
    # nothing on them is needed to cross the market.
    awnings = [("awning_soup", 640, 784, g - 64), ("awning_fish", 744, 888, g - 128), ("awning_top", 840, 984, g - 192)]
    gantry = ("gantry", 520, 800, g - 256)
    check_reach(rid, [("street", g), *[(n, top) for n, _, _, top in awnings], (gantry[0], gantry[3])])
    e = [
        solid("ceiling", 0, 0, w, 32),
        solid("street", 0, g, w, h - g),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 96 - 32),
        edge("drain_to_gate_stack", "to the gate stack", w - WALL, g, GATE_STACK, "gate_stack_from_drain"),
        start(rid, 120, g),
        object_art("news_board_v2", 260, g, 80, 80, name="Market board",
                   breakable=True, unbreakable=True, counter_damage=1),
        entity("Switch", 260, g - 80, 80, 80, id="market_news", name="News Board", prop="Market board",
               prompt="Read the news board", dialogue_id="news_board_lab_incident"),
        entity("LoadingZone", 496, g - 96, 48, 96, id="under_town_to_drain", name="down the drain cover", activation="Door",
               target_room=UNDER_TOWN, target_zone="under_town_from_drain", bidirectional=True),
        sign("market_sign_drain", 520, g - 140, "DRAINS: STAFF ONLY", 220),
        *[ledge(n, x0, top, x1 - x0) for n, x0, x1, top in awnings],
        ledge(*gantry[:1], gantry[1], gantry[3], gantry[2] - gantry[1]),
        sign("market_sign_soup", 712, g - 40, "SOUP", 100),
        entity("ChestSpawn", 880, awnings[2][3] - 58, 76, 58, name="a purse on the awning", reward="currency:30"),
        # He is in the capital of the West from the day the player gets there
        # (`capital.workshop`): one person, and one post at a time.
        npc("npc_oiler", "oiler_intro", "Talk to Oiler", OILER_X, g, brain="meets_the_player",
            present_when="not world.flag_set intro_siding_arrival_seen"),
        entity("ShrineSpawn", OILER_X + 80, g - 80, 44, 80, id="drain_alley_oiler_bench", name="Oiler's bench"),
        sign("market_sign_oiler", OILER_X + 40, g - 200, "OILER: REPAIRS. KNEES, PIPES, DOORS. NO SHARKS.", 420),
        entity("LoadingZone", 1300, g - 96, 48, 96, id="drain_from_boss_return", name="the service door", activation="Door",
               target_room=BOSS, target_zone="boss_return_to_drain", bidirectional=True),
        sign("market_sign_food", 300, g - 230, "No swordguns inside the food court", 380),
        sign("market_sign_ripples", 1180, 120, "Report unstable ripples to platform staff", 420),
        sign("market_sign_gates", 1330, g - 160, "GATES", 120),
    ]
    return undertown(rid, e, "THE DRAIN MARKET", extra='\n    entry_cutscene: "drain_market_arrival",')


#: The culvert's far walk.
DRAIN_WALK = 480
#: The sump: (room, x0, y0, x1, y1) of each pit of drain water, painted
#: murky after the rooms are made. It stings (a `DamageVolume`).
SUMP = []


def sump(rid, n, x0, y0, x1, y1):
    SUMP.append((rid, x0, y0, x1, y1))
    return entity("DamageVolume", x0, y0, x1 - x0, y1 - y0, name=f"{rid} sump {n}", damage=1.0)


def culvert():
    """THE CULVERT. The storm drain under the market. From the drain cover
    the upper walk drops to the middle walk; past it the sump runs the rest
    of the way, crossed on stepping stones and, at its widest, on a raft, to
    a dead end where a goblin lookout listens."""
    rid = UNDER_TOWN
    _, (w, h) = ROOMS_AT[rid]
    upper, mid, stone, bed = 256, 416, 448, 624
    stones = [(816, 880), (976, 1040), (1296, 1360)]
    # The way back up from the middle walk to the drain cover.
    back_up = [("crate_ledge", 480, 560, 352), ("pipe_ledge", 400, 480, 288)]
    check_reach(rid, [("middle walk", mid), *[(n, top) for n, _, _, top in back_up], ("upper walk", upper)])
    e = [
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, h - 32),
        solid("east_wall", w - WALL, 32, WALL, h - 32),
        solid("upper_walk", WALL, upper, 400 - WALL, 32),
        entity("LoadingZone", 96, upper - 96, 48, 96, id="under_town_from_drain", name="up to the market",
               activation="Door", target_room=MARKET, target_zone="under_town_to_drain", bidirectional=True),
        *[ledge(n, x0, top, x1 - x0) for n, x0, x1, top in back_up],
        solid("middle_walk", WALL, mid, 720 - WALL, h - mid),
        # Behind a cracked wall at the west end of the middle walk: a dry
        # corner somebody keeps things in.
        entity("BreakablePlatform", 240, upper + 32, 32, mid - upper - 32, id="culvert_cracked_wall",
               name="a cracked wall", max_hp=3.0, respawn="Persistent", collision="Solid", trigger="OnHit",
               reward="Currency", reward_amount=2, break_banner=True),
        entity("PickupSpawn", 108, mid - 34 - 4, 24, 24, name="a can of oil", kind="health:2"),
        solid("sump_bed", 720, bed, 1360 - 720, h - bed),
        sump(rid, 0, 720, bed - 48, 1360, bed),
        *[solid(f"stone_{n}", x0, stone, x1 - x0, bed - stone) for n, (x0, x1) in enumerate(stones)],
        entity("MovingPlatform", 1056, stone, 96, 16, id=f"{rid}_raft", name="a raft of crates", sweep_dx=144.0,
               speed=60.0, one_way=True),
        solid("east_walk", 1360, DRAIN_WALK, w - 1360, h - DRAIN_WALK),
        start(rid, 140, upper),
        slug(rid, 1, 420, mid),
        slug(rid, 2, 600, mid),
        enemy(f"{rid}_raider_1", "npc_goblin_pipe_lookout", 1480, DRAIN_WALK, 32, 48),
        sign("culvert_sign_cover", 120, upper - 140, "MARKET", 140),
        sign("culvert_sign_sump", 1040, stone - 120, "SUMP. KEEP OUT.", 220),
    ]
    return undertown(rid, e, "THE CULVERT", dangerous=True)


#: Move the Royal Tomb, Tally Vault, and Wheelworks before the Watch Mound.
#: Their old positions overlap the new rooms.
#: Move the other eastbound rooms from east to west.
ROOMS = {
    BARROW: barrow, MOOR: moor, CAIRNFIELD: cairnfield, VOTIVE: votive_crypt,
    CHOIR: bone_choir, CISTERN: bell_cistern, ROYAL_TOMB: royal_tomb, GAOL: gaol, HALL_TOMB: hall_royal_tomb, TALLY_VAULT: tally_vault, WHEELWORKS: wheelworks,
    WATCH_CRYPT: watch_crypt, RELIQUARY: reliquary,
    MOUNTAIN_ASCENT: mountain_ascent,
    MOUNTAIN_PASS: mountain_pass, MOUNTAIN_SHELTER: mountain_shelter, MOUNTAIN_DESCENT: mountain_descent,
    BRACKENFORD: brackenford, OLD_WATCH: old_watch, DRAGON_CAVE: dragon_cave,
    SLATEPINE: slatepine, SLATEWATER: slatewater, SPILLWAY: slatewater_spillway,
    ADIT: slatewater_adit, RESERVOIR: slatewater_reservoir,
    REEDWATER: reedwater, REED_FERRY: reed_ferry,
    REED_CHAPEL: reed_chapel, REED_UNDERCROFT: reed_undercroft,
    FELL: fell, FARM: east_farm, SIDING: siding, EAST_PASS: eastern_pass, CLEARING: clearing, FREIGHT_STORE: freight_store,
    VIADUCT: viaduct, MEADOW: meadow, LOW_MEADOW: lower_meadow, WOODS: woods, VILLAGE: village, GUILD: guild_room,
    MILLSTREAM: millstream, DOWNTOWN: downtown, FALLS: headwaters,
    **{rid: lambda rid=rid: river_reach(rid) for rid in (UPPER_RIVER, MILL_RACE, LOWER_RIVER)},
    SALT_ADIT: salt_adit, IRON_MINE: iron_mine, WORKSHOP: workshop, MARKET: market, UNDER_TOWN: culvert, SALT_RUN: salt_run,
    SALT_CAVERN: salt_cavern, SALT_ROOTS: salt_roots, HALL_SLUG: hall_slug_cavern,
}


for far, make_far in far_west.MAKERS.items():
    ROOMS[far] = lambda far=far, make_far=make_far: (far, make_far(sys.modules[__name__]))
ROOMS["brackenford_inn_cellar"] = lambda: watch_cellar(GENERATOR)
for house in COUNTRY_HOUSES:
    ROOMS[house] = lambda house=house: build_house(house, GENERATOR)


def main(argv):
    made = []
    SUMP.clear()
    selected = {rid for arg in argv if arg.startswith("--rooms=") for rid in arg.split("=", 1)[1].split(",")}
    if unknown := selected - ROOMS.keys():
        raise SystemExit(f"--rooms names no room of this generator: {sorted(unknown)}")
    for rid, make in ROOMS.items():
        if selected and rid not in selected:
            continue
        _, text = make()
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        made.append(path)
        print(path)
    if "--apply" not in argv:
        return 0
    overwrite = "--overwrite-hand-edits" in argv
    # `--relayout` puts every room back where `ROOMS_AT` says;
    # `--relayout=<room>,<room>` only those (a room that changed its size or
    # band, as the village did when it grew upward), the rest where they stand.
    moved = {rid for arg in argv if arg.startswith("--relayout=") for rid in arg.split("=", 1)[1].split(",")}
    if unknown := moved - {path.stem for path in made}:
        raise SystemExit(f"--relayout names no room of this generator: {sorted(unknown)}")
    # A room can move to a different world between generator runs.
    owners = worlds_for_levels((path.stem for path in made), sorted(WORLDS.glob("*.ldtk")))
    # The hall's door goes in first: the check of its cavern asks for it.
    if not selected or HALL_SLUG in selected:
        if code := add_entities(HALL_SLUG_YAML, HALL_OF_BOSSES_LDTK, SPEC_OUT / "hall_great_puppy_slug.yaml", unless="hall_great_puppy_slug_life_switch"):
            return code
    batches = {}
    for path in made:
        default = HALL_OF_BOSSES_LDTK if path.stem in (HALL_TOMB, HALL_SLUG) else WORLD_LDTK
        world = owners.setdefault(path.stem, default)
        batches.setdefault(world, []).append(path)
    for world, paths in batches.items():
        relayout = [path for path in paths if "--relayout" in argv or path.stem in moved]
        if code := make_rooms(world, relayout, overwrite_hand_edits=overwrite):
            return code
        if code := make_rooms(world, [path for path in paths if path not in relayout], keep_position=True,
                              overwrite_hand_edits=overwrite):
            return code
    # The sump is murky water (2): a body sinks into it, and it hides what is
    # under its surface.
    for rid, x0, y0, x1, y1 in SUMP:
        if code := paint(owners[rid], rid, "Water", 2, x0, y0, x1 - x0, y1 - y0):
            return code
    for rid, x, y, rope_w, rope_h in far_west.ladders():
        if not selected or rid in selected:
            if code := paint(owners[rid], rid, "Climbable", 1, x, y, rope_w, rope_h):
                return code
    if not selected or HALL_TOMB in selected:
        if code := add_entities(HALL_DOOR_YAML, HALL_OF_BOSSES_LDTK, SPEC_OUT / "hall_barrow_king.yaml", unless=HALL_DOOR):
            return code
    for world in batches:
        code, _ = run("validate", str(world))
        if code:
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
