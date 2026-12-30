#!/usr/bin/env python3
"""Write the three rooms of the Voyage of the Beagle, the pirates' side of the
PvN dimension in the air (`docs/planning/game/voyage-of-the-beagle.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/voyage/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/voyage/make_specs.py --apply  # and makes the rooms

Run it from the repository root. The world file is `voyage.ldtk`.

- `pvn_voyage_ship`: the deck of Captain Badely's ship, high over the sea.
  She flies east. The main deck is at y 832, the quarterdeck at 688 (the
  great cabin is under it) and the forecastle at 736. Ladders and ropes go up
  the three masts to the crow's nest at y 288.
- `pvn_voyage_isle`: the parrots' island under her. The ship's rope ladder
  comes down on the lookout rock. The low road goes down past the pool to the
  beach. The high road goes over the palms and up the great tree. Both come
  to the wreck. A cracked rock face on the beach shuts the parrots' store.
- `pvn_voyage_rival`: the rival's ship, which holds on to the stern of the
  captain's ship from the west. The deck is at y 624, and the hold under it
  has a chest.

A body that falls from a ship is caught by a burning flying shark, which
carries it back over the deck (the level field `fall_rescue`).

# What the story needs from here

Gates, by loading zone:

- `voyage_ship_gangway` (a door) <-> `docks_voyage_gangway` in
  `pirate_port_docks`.
- `voyage_ship_ladder` -> `voyage_isle_landing`, which leads back to the
  arrival `voyage_ship_rail` on the forecastle.
- `voyage_ship_plank` <-> `voyage_rival_plank`. `door_locks.ron` bars the
  ship's side until `encounter.cleared beagle.boarders`.

`beagle.boarders` (`pvn_voyage_ship`): its trigger is in a corner of the sky
that no body reaches, so that it does not start before the island is filmed.
Start it with the command `encounter.start encounter:beagle.boarders`, as the
workshop raid of the intro starts. Body centres stand at y = floor - half of
the body's height. Good places, by x: main deck (floor 832) 800, 960, 1120,
1280, 1440, 1600, 1760; quarterdeck (floor 688) 80, 160; the lower main yard
(floor 640) 1080, 1330; the lower fore yard (floor 608) 1660, 1890.

`beagle.rival_captain` (`pvn_voyage_rival`): its trigger is out of reach in the
same way, and the scene of the captain's speech starts it. A trigger on the
deck started the won fight again when the player went back to the plank.
The main deck (floor 624) is
clear from x 420 to 1540. Good places: the captain at x 620; deckhands at
x 480, 800, 960, 1120, 1280; the stern deck (floor 528) x 120, 240.

`beagle_took_booty` is the reward of the chest in the hold.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL_ROOT = HERE.parents[4] / "tools" / "ambition_ldtk_tools"
TOOL_SPECS = TOOL_ROOT / "specs"
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_voyage_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))
sys.path.insert(0, str(HERE))

import props  # noqa: E402  (this directory's scenery)
from district_kit import (  # noqa: E402
    WALL, WORLDS, breakable_wall, door, edge, ensure_world, entity, ledge, make_rooms, resident, room, run, start, water,
)

WORLD = WORLDS / "voyage.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/voyage/make_specs.py"
UID_OFFSET = 2500000

SHIP, ISLE, RIVAL = "pvn_voyage_ship", "pvn_voyage_isle", "pvn_voyage_rival"
#: The rival lies west of the ship with the plank level; the island is under
#: the ship with the ladder in one line.
ROOMS_AT = {
    SHIP: ((0, 0), (2720, 1216)),
    ISLE: ((0, 1216), (2720, 1280)),
    RIVAL: ((-2304, 128), (2304, 1088)),
}
BIOME = "pirate_port"
BG = "#8fc0dc"
SHARK = "burning_flying_shark"
#: The sky goes by, and a shark catches who falls.
FLYING = f'\n    backdrop: "pirate_high_sea",\n    sky_scroll: -90,\n    fall_rescue: "{SHARK}",'
SIGNED_ON = "world.flag_set beagle_signed_on"
#: The film crew goes back to the pier when the film is made (`ON_THE_PIER` in
#: `pirate_port/make_specs.py` is the opposite of this).
FILMING = SIGNED_ON + " and not world.flag_set beagle_wrapped"

DOCKS = "pirate_port_docks"
BOARDERS, CAPTAIN = "beagle.boarders", "beagle.rival_captain"
#: The rivals of Roo who come aboard (`cutscenes/roo_rivals.ron`): one encounter each.
RIVALS = ("musgrave", "caddick", "bight", "neap", "cornett", "holdfast")

#: Drawn by a prop: the block itself is clear.
CLEAR = "#00000000"


# A chest that a person can carry between two hands.
CHEST = (36, 28)


def chest(cx, floor, name, reward):
    """A chest with its middle over `cx`, on `floor`."""
    w, h = CHEST
    return entity("ChestSpawn", cx - w // 2, floor - h, w, h, name=name, reward=reward)


def hull(name, x, y, w, h):
    """A solid part of a ship or of the island that a prop draws."""
    return entity("Solid", x, y, w, h, name=name, color=CLEAR)


def rope(name, points):
    """A rope or a spar that a body walks on. A prop draws it."""
    x, y = points[0]
    return entity("SurfaceChain", x, y, 16, 16, name=name, points="; ".join(f"{a},{b}" for a, b in points), visual="none")


def down(zone, name, x, y, w, h, to_room, to_zone):
    return entity("LoadingZone", x, y, w, h, id=zone, name=name, activation="EdgeExit", target_room=to_room,
                  target_zone=to_zone, bidirectional=False)


def ladder(x, top, bottom):
    return ("Climbable", 1, (x, top), (32, bottom - top))


def build(rid, entities, title, music, *, extra="", **kw):
    at, size = ROOMS_AT[rid]
    # The room's scenery (`props.py`) is listed first: it draws behind.
    entities = [*props.scenery(rid), *entities]
    return rid, room(rid, entities, at=at, size=size, biome=BIOME, music=music, bg=BG, title=title,
                     generator=GENERATOR, extra=extra, **kw)


# --- the captain's ship -----------------------------------------------------

DECK, QUARTERDECK, FORECASTLE = 832, 688, 736
QD_END, FC_START, BOW = 704, 1952, 2256
#: The rope ladder over the bow.
OVERSIDE = 2272
MIZZEN, MAINMAST, FOREMAST = 400, 1200, 1776
#: (name, x0, x1, y)
YARDS = (
    ("mizzen_yard", 272, 528, 544),
    ("main_lower_yard", 1040, 1360, 640),
    ("main_upper_yard", 1072, 1328, 464),
    ("crows_nest", 1152, 1248, 288),
    ("fore_lower_yard", 1632, 1920, 608),
    ("fore_upper_yard", 1672, 1880, 448),
)
STAYS = (
    ("mizzen stay", ((496, 544), (528, 544), (1040, 640), (1072, 640))),
    ("fore stay", ((1296, 464), (1328, 464), (1672, 448), (1704, 448))),
    ("bowsprit", ((2224, 736), (2256, 736), (2592, 656))),
)


def ship():
    rid = SHIP
    _, (w, h) = ROOMS_AT[rid]
    here = {"present_when": SIGNED_ON}
    e = [
        hull("hull", 0, DECK, BOW, 1040 - DECK),
        hull("forecastle", FC_START, FORECASTLE, BOW - FC_START, DECK - FORECASTLE),
        hull("cabin_stern", 0, QUARTERDECK + 16, WALL, DECK - QUARTERDECK - 16),
        hull("sky_west", 0, 0, WALL, QUARTERDECK - 128),
        hull("sky_east", w - WALL, 0, WALL, h),
        ledge("quarterdeck", 0, QUARTERDECK, QD_END),
        ledge("quarterdeck_step_low", 760, DECK - 48, 48),
        ledge("quarterdeck_step_high", 712, DECK - 96, 48),
        ledge("forecastle_step", FC_START - 64, DECK - 48, 64),
        *[ledge(name, x0, y, x1 - x0) for name, x0, x1, y in YARDS],
        *[rope(name, points) for name, points in STAYS],
        edge("voyage_ship_plank", "over the plank", 0, QUARTERDECK, RIVAL, "voyage_rival_plank", h=128),
        door("voyage_ship_gangway", "down the gangway to the docks", 880, DECK, DOCKS, "docks_voyage_gangway"),
        # Tall, so that a body on the ladder leaves before the shark comes, and
        # wider than tall, so that it is an exit down.
        down("voyage_ship_ladder", "down the ladder to the island", OVERSIDE - 48, h - 112, 128, 112, ISLE, "voyage_isle_landing"),
        # Who climbs up from the island comes over the rail. An arrival at the
        # foot of the ladder falls back out of the room. Nothing marks the place.
        entity("LoadingZone", BOW - 72, FORECASTLE - 96, 48, 96, id="voyage_ship_rail", name="over the rail", activation="Door",
               target_room="", target_zone="", bidirectional=False, presentation="SceneArt"),
        start(rid, 980, DECK),
        entity("EncounterTrigger", w - 64, 32, 32, 32, id=BOARDERS, name="the boarders", camera_zoom=1.15),
        # Roo comes down to the main deck to meet a rival, and goes back to the wheel.
        entity("DebugLabel", 832, DECK - 48, 16, 16, name="roo_meets_a_rival", text=""),
        entity("DebugLabel", 272, QUARTERDECK - 48, 16, 16, name="roo_at_the_wheel", text=""),
        *[entity("EncounterTrigger", w - 64, 32, 32, 32, id=f"roo.{who}", name=f"the visit of Captain {who.title()}", camera_zoom=1.15)
          for who in RIVALS],
        resident("npc_pirate_admiral", "voyage_roo_ship", 280, QUARTERDECK, h=88, **here),
        resident("npc_carmen_canary", "voyage_cam_ship", 490, QUARTERDECK, h=72, present_when=FILMING),
        resident("npc_charley_beagle_svg", "voyage_charlie_ship", 600, QUARTERDECK, h=80, present_when=FILMING),
        resident("npc_pirate_heavy_broadside_bess", "voyage_bess", 1060, DECK, w=64, h=100, **here),
        resident("npc_pirate_heavy_iron_mary", "voyage_mary", 1500, DECK, w=64, h=100, **here),
        resident("npc_pirate_heavy_salt_annet", "voyage_annet", 2100, FORECASTLE, w=64, h=100, **here),
        chest(1198, YARDS[3][3], "the lookout's lunch money", "currency:40"),
        *[entity("MovingPlatform", x, y, 120, 22, id=f"voyage_shark_{n}", name="a burning shark on its way home", speed=speed,
                 loop_dx=-(w + 280), loop_min_x=-140, bob=7.0, visual=SHARK, one_way=True)
          for n, (x, y, speed) in enumerate(((2100, 200, 75.0), (900, 128, 92.0)))],
        resident("stochastic_parrot", "voyage_parrot_ship", 180, QUARTERDECK - 60, w=48, h=40),
    ]
    return build(rid, e, None, "pirates_guild_black_flag_jig", dangerous=True, paint=(
        ladder(MIZZEN - 16, 528, QUARTERDECK), ladder(MAINMAST - 16, 272, DECK), ladder(FOREMAST - 16, 432, DECK),
        ladder(OVERSIDE, FORECASTLE - 16, h)),
        extra=FLYING)


# --- the parrots' island ----------------------------------------------------

BEACH, MEADOW, CLIFF, LOOKOUT = 1120, 960, 832, 704
POOL = (1520, 1776, 1056)
STORE = (960, 1216, 976)
#: The great tree's boughs, and the high road over the palms and the arch.
BOUGHS = (
    ("bough_1", 1056, 1200, 768), ("bough_2", 1184, 1328, 704), ("bough_3", 1024, 1168, 640),
    ("bough_4", 1168, 1344, 576), ("bough_5", 1008, 1152, 512), ("bough_6", 1168, 1312, 448),
    ("bough_7", 1024, 1152, 384), ("roost", 1056, 1312, 320),
)
CROWNS = (("palm_1", 1968, 2080, 656), ("palm_2", 1776, 1888, 624), ("mirror_arch", 1568, 1696, 592), ("palm_4", 1392, 1488, 576))
LOW_STEPS = (("rock_step_1", 2064, 2144, 768), ("rock_step_2", 1984, 2064, 832), ("rock_step_3", 1920, 2000, 896))
BEACH_STEPS = (("beach_step_1", 880, 960, 896), ("beach_step_2", 800, 880, 960), ("beach_step_3", 880, 960, 1040))
WRECK_DECK, WRECK_CASTLE = 960, 848
WRECK_STEPS = (("wreck_rib_1", 688, 768, 1056), ("wreck_rib_2", 608, 688, 1008), ("wreck_aft_step", 416, 480, 896))


def isle():
    rid = ISLE
    _, (w, h) = ROOMS_AT[rid]
    p0, p1, bed = POOL
    s0, s1, roof = STORE
    e = [
        hull("beach", 0, BEACH, s1, h - BEACH),
        hull("cliff", s0, CLIFF, 1344 - s0, roof - CLIFF),
        hull("cliff_foot", s1, roof, 1344 - s1, h - roof),
        hull("meadow_west", 1344, MEADOW, p0 - 1344, h - MEADOW),
        hull("pool_bed", p0, bed, p1 - p0, h - bed),
        hull("meadow_east", p1, MEADOW, 2144 - p1, h - MEADOW),
        hull("lookout", 2144, LOOKOUT, 2496 - 2144, h - LOOKOUT),
        hull("headland", 2496, 544, w - 2496, h - 544),
        hull("sea_rock", 0, 896, 48, BEACH - 896),
        hull("sky_west", 0, 0, WALL, 896),
        hull("sky_east", w - WALL, 0, WALL, 544),
        water("mirror_pool", p0, MEADOW + 8, p1 - p0, bed - MEADOW - 8),
        down("voyage_isle_landing", "up the ladder to the ship", OVERSIDE - 16, 0, 64, 16, SHIP, "voyage_ship_rail"),
        start(rid, 2368, LOOKOUT),
        *[ledge(name, x0, y, x1 - x0) for name, x0, x1, y in (*BOUGHS, *CROWNS, *LOW_STEPS, *BEACH_STEPS)],
        ledge("vine_bough", 848, 640, 128),
        rope("wreck vine", ((848, 640), (880, 640), (640, 736), (608, 736))[::-1]),
        ledge("wreck_top", 512, 736, 128),
        ledge("wreck_deck", 480, WRECK_DECK, 240),
        ledge("wreck_castle", 144, WRECK_CASTLE, 272),
        *[ledge(name, x0, y, x1 - x0) for name, x0, x1, y in WRECK_STEPS],
        breakable_wall("voyage_isle_store_face", s0, roof, 64, BEACH - roof, look="voyage_isle_store_face", name="a cracked rock"),
        chest(1126, BEACH, "the birds' store", "currency:120"),
        *[resident(who, node, x, y, brain="patrol_peaceful", w=48, h=40) for who, node, x, y in (
            ("stochastic_parrot", "parrot_cove", 1900, 520), ("african_grey_parrot", "hall_african_grey_parrot", 2360, 600),
            ("stochastic_parrot", "parrot_cove", 760, 620), ("stochastic_parrot", "parrot_cove", 1420, 420))],
        resident("stochastic_parrot", "voyage_film_roost", 1190, 280, w=48, h=40),
        resident("african_grey_parrot", "voyage_film_pool", 1440, MEADOW - 48, w=48, h=40),
        resident("stochastic_parrot", "voyage_film_wreck", 260, WRECK_CASTLE - 40, w=48, h=40),
    ]
    return build(rid, e, None, "doves_of_the_commons", paint=(ladder(OVERSIDE, 0, LOOKOUT),),
                 extra='\n    backdrop: "pirate_parrot_isle",')


# --- the rival --------------------------------------------------------------

R_DECK, R_STERN, R_PLANK, HOLD = 624, 528, 560, 816
R_BOW = 2000
HATCH = (1360, 1440)
HOLD_X = (640, 1680)


def rival():
    rid = RIVAL
    _, (w, h) = ROOMS_AT[rid]
    h0, h1 = HOLD_X
    a, b = HATCH
    slab = 24
    e = [
        hull("stern_block", 0, R_DECK, h0, 944 - R_DECK),
        hull("bow_block", h1, R_DECK, R_BOW - h1, 944 - R_DECK),
        hull("hold_floor", h0, HOLD, h1 - h0, 944 - HOLD),
        hull("deck_west", h0, R_DECK, a - h0, slab),
        hull("deck_east", b, R_DECK, h1 - b, slab),
        hull("stern_deck", 0, R_STERN, 336, R_DECK - R_STERN),
        ledge("stern_step", 336, R_DECK - 48, 80),
        ledge("hatch", a, R_DECK, b - a),
        ledge("plank", R_BOW - 64, R_PLANK, w - R_BOW + 64),
        ledge("yard", 960, 432, 320),
        hull("sky_west", 0, 0, WALL, R_STERN),
        hull("sky_east", w - WALL, 0, WALL, R_PLANK - 128),
        hull("sky_east_low", w - WALL, R_PLANK, WALL, h - R_PLANK),
        edge("voyage_rival_plank", "back over the plank", w - WALL, R_PLANK, SHIP, "voyage_ship_plank", h=128),
        start(rid, 1900, R_DECK),
        entity("EncounterTrigger", w - 64, 32, 32, 32, id=CAPTAIN, name="the rival captain", camera_zoom=1.15),
        chest(758, HOLD, "the booty", "flag:beagle_took_booty"),
    ]
    return build(rid, e, None, "ten_fathoms_and_a_grudge", dangerous=True, paint=(
        ladder((a + b) // 2 - 16, R_DECK - 16, HOLD), ladder(1104, 416, R_DECK)),
        extra=FLYING)


def main(argv):
    paths = []
    for rid, text in (ship(), isle(), rival()):
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        print(path)
        paths.append(path)
    if "--apply" not in argv:
        return 0
    if code := ensure_world(WORLD, UID_OFFSET):
        return code
    # Fields that the sandbox's definitions do not have.
    for step in (
        ("level", "add-field-def", "dangerous", "--type", "Bool", "--default", "false", "--doc",
         "the room is out of town, where an NPC on the player's side joins the player's fights", str(WORLD), "--in-place"),
        ("def", "update-entity", "Prop", str(WORLD), "--add-field", "flip_x:Bool:false", "--in-place"),
        ("def", "update-entity", "Prop", str(WORLD), "--add-field", "present_when:String:", "--in-place"),
        ("def", "update-entity", "NpcSpawn", str(WORLD), "--add-field", "facing:String:", "--in-place"),
    ):
        code, out = run(*step)
        if code and "already" not in out and "duplicate" not in out.lower():
            return code
    if code := make_rooms(WORLD, paths, keep_position="--relayout" not in argv):
        return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
