"""Make the voyage rooms. Run with --apply to update the map.

The two ships share one walk line at y 688. The rival carries the plank
on a claw. Its last 160 pixels cross the gap to the quarterdeck. The gate
covers the full height at the claw. A jump or a drop cannot skip the fight.
The triggers for the two fights stay above the rigging. The scenes start
them. The player can enter the hold through the hatch after the fight.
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

SHIP, ISLE, RAID = "pvn_voyage_ship", "pvn_voyage_isle", "pvn_voyage_raid"
SHIP_X = 2304
RIVAL_Y = 128
PLANK_X = SHIP_X - 160
ROOMS_AT = {
    SHIP: ((0, 0), (2720, 1216)),
    ISLE: ((0, 1216), (2720, 1280)),
    RAID: ((-5024, 0), (5024, 1216)),
}
BIOME = "pirate_port"
BG = "#8fc0dc"
SHARK = "burning_flying_shark"
#: The sky goes by, and a shark catches who falls.
SAILING = f'\n    backdrop: "pirate_island_passage",\n    sky_scroll: -60,\n    fall_rescue: "{SHARK}",'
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
    if rid == RAID:
        frost = props.row("voyage_ship_frost", "frost", SHIP_X + 520, 430, present_when="world.flag_set voyage_frost")
        entities = [*props.scenery(RAID, dy=RIVAL_Y), *props.scenery(SHIP, dx=SHIP_X), frost, *entities]
    elif rid == SHIP:
        entities = [*props.approach(), *props.scenery(rid), *entities]
    else:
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


def ship(dx, alongside):
    w, h = ROOMS_AT[SHIP][1]
    location = ("world.flag_set beagle_alongside" if alongside else "not world.flag_set beagle_alongside")
    here = {"present_when": SIGNED_ON + " and " + location}
    filming = FILMING + " and " + location
    e = [
        hull("hull", dx, DECK, BOW, 1040 - DECK),
        hull("forecastle", dx + FC_START, FORECASTLE, BOW - FC_START, DECK - FORECASTLE),
        hull("cabin_stern", dx, QUARTERDECK + 16, WALL, DECK - QUARTERDECK - 16),
        hull("sky_east", dx + w - WALL, 0, WALL, h),
        ledge("quarterdeck", dx, QUARTERDECK, QD_END),
        ledge("quarterdeck_step_low", dx + 760, DECK - 48, 48),
        ledge("quarterdeck_step_high", dx + 712, DECK - 96, 48),
        ledge("forecastle_step", dx + FC_START - 64, DECK - 48, 64),
        *[ledge(name, dx + x0, y, x1 - x0) for name, x0, x1, y in YARDS],
        *[rope(name, [(dx + x, y) for x, y in points]) for name, points in STAYS],
        resident("npc_pirate_admiral", "voyage_roo_ship", dx + 280, QUARTERDECK, h=88, **here),
        resident("npc_carmen_canary", "voyage_cam_ship", dx + 490, QUARTERDECK, h=72, present_when=filming),
        resident("npc_charley_beagle_svg", "voyage_charlie_ship", dx + 600, QUARTERDECK, h=80, present_when=filming),
        resident("npc_pirate_heavy_broadside_bess", "voyage_bess", dx + 1060, DECK, w=64, h=100, **here),
        resident("npc_pirate_heavy_iron_mary", "voyage_mary", dx + 1500, DECK, w=64, h=100, **here),
        resident("npc_pirate_heavy_salt_annet", "voyage_annet", dx + 2100, FORECASTLE, w=64, h=100, **here),
        resident("stochastic_parrot", "voyage_parrot_ship", dx + 180, QUARTERDECK - 60, w=48, h=40),
    ]
    paint = [ladder(dx + MIZZEN - 16, 528, QUARTERDECK), ladder(dx + MAINMAST - 16, 272, DECK),
             ladder(dx + FOREMAST - 16, 432, DECK)]
    return e, paint


def passage():
    rid = SHIP
    w, h = ROOMS_AT[SHIP][1]
    e, paint = ship(0, False)
    e.extend([
        hull("sky_west", 0, 0, WALL, QUARTERDECK),
        door("voyage_ship_gangway", "down the gangway to the docks", 880, DECK, DOCKS, "docks_voyage_gangway"),
        # Tall, so that a body on the ladder leaves before the shark comes, and
        # wider than tall, so that it is an exit down.
        down("voyage_ship_ladder", "down the ladder to the island", OVERSIDE - 48, h - 112, 128, 112, ISLE, "voyage_isle_landing"),
        # Who climbs up from the island comes over the rail. An arrival at the
        # foot of the ladder falls back out of the room. Nothing marks the place.
        entity("LoadingZone", BOW - 72, FORECASTLE - 96, 48, 96, id="voyage_ship_rail", name="over the rail", activation="Door",
               target_room="", target_zone="", bidirectional=False, presentation="SceneArt"),
        chest(1198, YARDS[3][3], "the lookout's lunch money", "currency:40"),
        start(rid, 980, DECK),
        # Roo comes down to the main deck to meet a rival, and goes back to the wheel.
        entity("DebugLabel", 832, DECK - 48, 16, 16, name="roo_meets_a_rival", text=""),
        entity("DebugLabel", 272, QUARTERDECK - 48, 16, 16, name="roo_at_the_wheel", text=""),
        *[entity("EncounterTrigger", w - 64, 32, 32, 32, id=f"roo.{who}", name=f"the visit of Captain {who.title()}", camera_zoom=1.15)
          for who in RIVALS],
        *[entity("MovingPlatform", x, y, 120, 22, id=f"voyage_shark_{n}", name="a burning shark on its way home", speed=speed,
                 loop_dx=-(w + 280), loop_min_x=-140, bob=7.0, visual=SHARK, one_way=True)
          for n, (x, y, speed) in enumerate(((2100, 200, 75.0), (900, 128, 92.0)))],
    ])
    paint.append(ladder(OVERSIDE, FORECASTLE - 16, h))
    return build(rid, e, None, "pirates_guild_black_flag_jig", dangerous=True, paint=paint, extra=SAILING)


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


def rival(dy):
    h0, h1 = HOLD_X
    a, b = HATCH
    slab = 24
    e = [
        hull("stern_block", 0, dy + R_DECK, h0, 944 + dy - R_DECK),
        hull("bow_block", h1, dy + R_DECK, R_BOW - h1, 944 + dy - R_DECK),
        hull("hold_floor", h0, dy + HOLD, h1 - h0, 944 + dy - HOLD),
        hull("deck_west", h0, dy + R_DECK, a - h0, slab),
        hull("deck_east", b, dy + R_DECK, h1 - b, slab),
        hull("stern_deck", 0, dy + R_STERN, 336, R_DECK - R_STERN),
        ledge("stern_step", 336, dy + R_DECK - 48, 80),
        ledge("hatch", a, dy + R_DECK, b - a),
        ledge("claw", R_BOW - 64, dy + R_PLANK, PLANK_X - R_BOW + 64, drawn=False),
        ledge("yard", 960, dy + 432, 320),
        hull("sky_west", 0, 0, WALL, dy + R_STERN),
        chest(758, dy + HOLD, "the booty", "flag:beagle_took_booty"),
    ]
    return e, [ladder((a + b) // 2 - 16, dy + R_DECK - 16, dy + HOLD),
               ladder(1104, dy + 416, dy + R_DECK)]


def raid():
    east, paint = ship(SHIP_X, True)
    west, rig = rival(RIVAL_Y)
    w, h = ROOMS_AT[RAID][1]
    assert R_PLANK + RIVAL_Y == QUARTERDECK
    e = [
        *east, *west,
        start(RAID, SHIP_X + 980, DECK),
        ledge("plank", PLANK_X, QUARTERDECK, SHIP_X - PLANK_X, drawn=False),
        entity("LockWall", PLANK_X - 64, 0, 64, h, look="voyage_rival_shields", id="beagle_shields", name="the shield wall",
               gated_by="encounter.cleared beagle.boarders and not world.flag_set voyage_defending"),
        entity("CameraZone", 1840, 224, 1152, 688, id="beagle_plank_view", name="both decks",
               mode="Default", priority=1, easing_hz=2.5, zoom=1.94),
        entity("EncounterTrigger", w - 64, 32, 32, 32, id=BOARDERS, name="the boarders", camera_zoom=1.15),
        entity("EncounterTrigger", 48, 32, 32, 32, id=CAPTAIN, name="the rival captain", camera_zoom=1.15),
        entity("EncounterTrigger", w - 96, 32, 32, 32, id="voyage.defend", name="defend the Thrasher", camera_zoom=1.15),
        entity("EncounterTrigger", 80, 32, 32, 32, id="voyage.attack", name="take the prize", camera_zoom=1.15),
        entity("CutsceneTrigger", 0, 0, PLANK_X - 80, h, cutscene="beagle_thermidor", after_encounter=BOARDERS),
        entity("CutsceneTrigger", SHIP_X + 64, 0, w - SHIP_X - 64, h, cutscene="beagle_part", after_encounter=CAPTAIN),
    ]
    return build(RAID, e, None, "ten_fathoms_and_a_grudge", dangerous=True, paint=paint + rig, extra=FLYING)


def main(argv):
    paths = []
    for rid, text in (passage(), isle(), raid()):
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        print(path)
        paths.append(path)
    if "--apply" not in argv:
        return 0
    if code := ensure_world(WORLD, UID_OFFSET):
        return code
    if '"identifier": "CutsceneTrigger"' not in WORLD.read_text():
        spec = SPEC_OUT / "cutscene_trigger.yaml"
        spec.write_text("""entities:
  - identifier: CutsceneTrigger
    color: "#B07AFF"
    width: 64
    height: 64
    docs: "Start the scene when a participant enters after the fight."
    fields:
      - { name: cutscene, type: String, default: "" }
      - { name: after_encounter, type: String, default: "" }
""")
        code, _ = run("def", "register-entity", str(spec), "--ldtk", str(WORLD), "--in-place", "--no-source-patch")
        if code:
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
