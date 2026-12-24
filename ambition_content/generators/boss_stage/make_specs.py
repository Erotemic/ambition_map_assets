#!/usr/bin/env python3
"""Write the rooms of the Boss dimension: the final boss's stage
(`docs/planning/game/final-boss.md`).

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/boss_stage/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/boss_stage/make_specs.py --apply  # and makes the rooms
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/boss_stage/make_specs.py --apply --hall  # and the hall's door

Run it from the repository root. Change the script, not the rooms.

The bossofthegame's last show. Its ring's address is LEGACY
(`data/gate_network.ron`, hidden): it dials straight to the lobby, one walk
from the stage. The world file is `boss.ldtk`. The rooms stand edge to edge,
and the way through is a side exit where their floors meet:

    [ the lobby ] -side-> [ the main stage ] -side (shut until his defeat)-> [ the green room ]

The way home is the way in, over the stage: the band is there to talk to.

- `boss_lobby`: the ring and its terminal at the west end, the tour's
  posters, a toy guitar to take in, and steps up to a landing that goes on to the stage.
- `boss_main_stage`: the arena. Full Stack, the giant amp-stack robot, stands
  at the centre and the Boss stands on its shoulders. Tiered risers at each
  side (low, middle, high) and a lighting truss over each side reach the
  height of its top. The player walks in on the west truss, at the height of
  the fight. The way on to the green room is in an alcove past the east wall,
  behind a grille that his defeat opens.
- `boss_green_room`: where he takes a break (a `CutsceneTrigger`,
  `boss_early_access`), a few steps from the way in.
- `hall_bossofthegame_stage`: the Hall of Bosses' practice copy of the stage
  (placement `hall.bossofthegame`), by a door on the hall's lower floor.

The robot's numbers (`platformer_defaults.ron`): a jump rises 83 px, a jump
and a double jump 139 px; the body is 30 x 48. Each tier here is 128 over
the one under it: a double jump.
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
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_boss_stage_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))
sys.path.insert(0, str(TOOL_SPECS / "gate_network"))

from district_kit import HALL_OF_BOSSES_LDTK, WALL, WORLDS, add_entities, door, ensure_world, entity, ledge, make_rooms, room, run, sign, solid, start  # noqa: E402

import gates  # noqa: E402

WORLD = WORLDS / "boss.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/boss_stage/make_specs.py"
UID_OFFSET = 1400000

LOBBY = "boss_lobby"
STAGE = "boss_main_stage"
GREEN = "boss_green_room"
#: The Hall of Bosses' practice copy of the stage, behind a door of the hall.
HALL_STAGE = "hall_bossofthegame_stage"
HALL_STAGE_ENTRY = "hall_bossofthegame_stage_entry"
HALL = "hall_of_bosses"
HALL_DOOR = "hall_to_bossofthegame_portal"
HALL_SWITCH = "hall_bossofthegame_life_switch"
HALL_PLACEMENT = "hall.bossofthegame"

#: The Boss's placement. His defeat is saved under this id, and it opens the
#: way to the green room (`boss.cleared <id>`).
PLACEMENT = "boss_stage.bossofthegame"

#: The show: a stadium at night, its light rig, the crowd and the LED wall
#: of the tour (the renderer's `backgrounds/boss_stage.py`, and the biome's
#: skin, decor, door and confetti in `terrain/`).
BIOME = "boss_stage"
BG = "#0C0818"
LOBBY_MUSIC = "scaling_laws"
GREEN_MUSIC = "a_possible_morning"

#: Each room: where it is in the world, and its size.
#: The lobby's landing (512) meets the stage's truss (608), and the stage's
#: floor (1088) meets the green room's (576).
ROOMS_AT = {
    LOBBY: ((0, 0), (1600, 768)),
    STAGE: ((1600, -96), (2560, 1152)),
    GREEN: ((4160, 416), (800, 640)),
    HALL_STAGE: ((9760, 0), (2560, 1152)),
}

#: The stage: its floor, and the alcove of the way on past the east wall.
STAGE_FLOOR = 1088
ALCOVE_X = 2432
ALCOVE_TOP = STAGE_FLOOR - 160
#: How far the stage's view opens (the room's own camera zone, clamped to the
#: room). The view is about 305 units high at scale 1 and grows with the
#: zoom. 1.4 makes it about 430: the fight at the player's level, and from
#: the risers Full Stack's top and the Boss. (2.6 held the whole hall at once
#: and was far too wide: Jon, 2026-11-13.)
STAGE_ZOOM = 1.4
#: The view of the lane at the height of Full Stack's top, where the fight is.
LANE_ZOOM = 1.7
LANE_LOOK_Y = -96.0
#: How far over the lane its view goes on: a jump from it stays in the view.
LANE_VIEW_UP = 360
#: Each tier is a double jump over the one under it.
TIER = 128
#: A stage lift throws a body a little over a truss (480 up).
LIFT_IMPULSE = -1600
#: Full Stack's body box (its feet on the floor, its middle at the stage's
#: middle). The catalog row `npc_full_stack` has the same size.
STACK_W, STACK_H = 400, 480
#: Where the Boss stands on its top, right of its middle (the catalog's saddle).
SADDLE_X = 140
#: Where the player stands when the fight starts, 520 from the Boss.
OPENING_X = 900
#: Clause's drum kit on the east truss, this far east of the stage's middle:
#: the band's drummer sits at it as the show opens
#: (`ambition_content_modules::bossofthegame::BAND`; change the two together).
DRUMS_X = 760
#: The kit's box, at the scale of a body (`SIZE_CM` of `band_drum_kit.py`).
DRUMS_W, DRUMS_H = 76, 64
#: One strip of the audience (`targets/props/boss_crowd.py`).
CROWD_W, CROWD_H = 360, 132
#: How far under the lane the strips are: their lights stay under the feet of
#: the fight, at the bottom of its view.
CROWD_DROP = 76
#: The throne, from the west side of the box: it is under Clause. He faces
#: east, so the kit is mirrored.
THRONE_X = 10


def side(zone, name, x, floor, to_room, to_zone) -> str:
    """A side exit in the wall at `x`, over the floor `floor`."""
    return entity("LoadingZone", x, floor - 96, WALL, 96, id=zone, name=name, activation="EdgeExit",
                  target_room=to_room, target_zone=to_zone, bidirectional=True)


def toy_guitar(rid, x, floor) -> str:
    """The toy guitar on the floor: `Attack` takes it, and `Attack` plays its
    riff (`MeleeActionSpec::Riff`)."""
    return entity("GroundItem", x, floor - 19, 48, 19, id=f"{rid}_toy_guitar", name="toy guitar", held_item="toy_guitar")


def lobby():
    rid = LOBBY
    w, h = ROOMS_AT[rid][1]
    floor = 704
    landing = floor - 192
    e = [
        solid("ground", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, floor - 32),
        solid("east_wall", w - WALL, 32, WALL, landing - 96 - 32),
        solid("east_wall_low", w - WALL, landing, WALL, floor - landing),
        start(rid, 560, floor),
        # The ring (LEGACY) and its terminal: the way in and the way home.
        *gates.as_ron(gates.ring("Lobby Gate", "boss_lobby_gate", 96, floor, "the gate")),
        *gates.as_ron(gates.terminal("Lobby Gate", "boss_lobby_gate_terminal", 400, floor)),
        sign("lobby_sign_gate", 240, floor - 360, "LEGACY: the last stop on the network", 380),
        sign("lobby_sign_poster", 860, floor - 300, "TONIGHT ONLY: THE BOSSOFTHEGAME, FINAL TOUR", 520),
        sign("lobby_sign_support", 860, floor - 268, "with special guest FULL STACK", 360),
        sign("lobby_sign_rules", 860, floor - 236, "NO REFUNDS. NO RESPAWNS. (THERE ARE RESPAWNS.)", 480),
        # Something of the merchandise, to take in with you.
        toy_guitar(rid, 900, floor),
        sign("lobby_sign_guitar", 924, floor - 96, "A toy guitar. Attack takes it, and Attack plays it.", 440),
        # Three steps up to the landing, which goes on to the stage.
        solid("step_1", 1040, floor - 64, w - WALL - 1040, 64),
        solid("step_2", 1136, floor - 128, w - WALL - 1136, 64),
        solid("step_3", 1232, landing, w - WALL - 1232, 64),
        side("boss_lobby_stage_door", "to the main stage", w - WALL, landing, STAGE, "boss_stage_entry"),
        sign("lobby_sign_stage", 1460, landing - 140, "MAIN STAGE", 220),
    ]
    at = ROOMS_AT[rid][0]
    return rid, room(rid, e, at=at, size=(w, h), biome=BIOME, music=LOBBY_MUSIC, bg=BG, title="THE LOBBY",
                     generator=GENERATOR, extra='\n    backdrop: "boss_foyer",')


def placed(etype, x, y, w, h, ref, **fields) -> str:
    """An entity another entity names by `ref` (a mount its rider rides)."""
    return entity(etype, x, y, w, h, **fields).replace(f'( type: "{etype}", ', f'( type: "{etype}", ref: "{ref}", ', 1)


def stage_floor_plan(rid, placement, *, way_in, **boss):
    """The stage: the risers, the truss, Full Stack and the Boss on it. The
    main game's and the hall's copy share it. `way_in`: the west wall, with
    the way in through it or before it at the height of the truss."""
    w, h = ROOMS_AT[rid][1]
    floor = STAGE_FLOOR
    # The low riser is a double jump off the floor; each tier over it is
    # another; the truss is at the height of the robot's top.
    truss = floor - STACK_H
    high, mid, low = truss + TIER, truss + 2 * TIER, truss + 3 * TIER
    mount = f"{rid}_full_stack"
    stack_x = w // 2 - STACK_W // 2
    return [
        solid("stage_floor", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, 32),
        *way_in,
        # The way in is at the height of the fight: a catwalk to the west truss.
        ledge("catwalk_west", WALL, truss, 360 - WALL),
        start(rid, 176, truss),
        # The tour's name over the show. It is a sign and not part of the
        # backdrop, which some rooms draw mirrored.
        sign(f"{rid}_tour_banner", w // 2, 120, "THE BOSSOFTHEGAME  -  FINAL TOUR", 720),
        # The risers, west: low by the robot, high by the wall, each a double
        # jump over the one under it; the truss over them reaches the height
        # of the robot's top.
        ledge("riser_west_low", 560, low, 240),
        ledge("riser_west_mid", 320, mid, 240),
        ledge("riser_west_high", 80, high, 240),
        ledge("truss_west", 360, truss, 640),
        # And east, the same.
        ledge("riser_east_low", 1760, low, 240),
        ledge("riser_east_mid", 2000, mid, 240),
        ledge("riser_east_high", 2176, high, 240),
        ledge("truss_east", 1560, truss, 640),
        # The stage lifts: a body that falls to the floor is back on a truss at
        # once. The risers are the slow way.
        entity("ReboundPad", 836, floor - 16, 128, 16, name="the west stage lift", impulseX=0, impulseY=LIFT_IMPULSE),
        entity("ReboundPad", 1596, floor - 16, 128, 16, name="the east stage lift", impulseX=0, impulseY=LIFT_IMPULSE),
        sign(f"{rid}_lift_sign", 900, floor - 150, "STAGE LIFT", 200),
        # The fight's own view, over the lane (the robot's top and the two
        # trusses): it opens to `LANE_ZOOM` and looks up, so that the note
        # highway over the robot's head is in the picture.
        entity("CameraZone", 0, truss - LANE_VIEW_UP, w, LANE_VIEW_UP + 48, id=f"{rid}_lane_camera", name="the lane", mode="Default",
               priority=1, easing_hz=1.6, zoom=LANE_ZOOM, target_offset_y=LANE_LOOK_Y),
        # The band's drum kit, where Clause plays it until the Boss calls him.
        entity("Prop", w // 2 + DRUMS_X - THRONE_X, truss - DRUMS_H, DRUMS_W, DRUMS_H, name="the drum kit",
               kind="band_drum_kit", draw="Structure", flip_x=True),
        # The front rows, under each truss, with their lights below the
        # lane. They are for him or for you as the fight goes
        # (`ambition_rhythm::final_boss`).
        *[entity("Prop", x, truss + CROWD_DROP, CROWD_W, CROWD_H, name=f"the front rows {i}", kind="boss_crowd", draw="Structure", flip_x=bool(i % 2))
          for i, x in enumerate((16, 376, 736, 1464, 1824, 2184))],
        # Full Stack at the middle of the stage, behind the playable plane,
        # and the Boss on its right shoulder (the catalog's saddle, 140 right
        # of its middle, beside its robot's head).
        placed("EnemySpawn", stack_x, floor - STACK_H, STACK_W, STACK_H, mount, name="Full Stack", brain="stand_still",
               character_id="npc_full_stack", disposition="Peaceful", respawn="OnRoomReenter", depth_plane="Behind"),
        entity("BossSpawn", w // 2 + SADDLE_X - 27, floor - STACK_H - 96, 54, 96, name="the bossofthegame",
               brain="PhaseScript:bossofthegame", mounted_on=mount, encounter_id=placement, **boss),
    ]


def stage():
    rid = STAGE
    w, h = ROOMS_AT[rid][1]
    floor = STAGE_FLOOR
    truss = floor - STACK_H
    way_in = [
        solid("west_wall", 0, 32, WALL, truss - 96 - 32),
        solid("west_wall_low", 0, truss, WALL, floor - truss),
        side("boss_stage_entry", "back", 0, truss, LOBBY, "boss_lobby_stage_door"),
        # The way in shuts while he fights (Q190), in the passage's own column,
        # so a blow on the west truss cannot carry the player off the stage.
        entity("LockWall", 0, truss - 96, WALL, 96, id="boss_stage_way_in", name="the stage door",
               gated_by=f"boss.at_rest {PLACEMENT}", look="temple_gate_iron"),
    ]
    e = stage_floor_plan(rid, PLACEMENT, way_in=way_in,
                         # He briefs Full Stack before the first chord.
                         wakes_when="world.flag_set boss_vibe_kill_seen") + [
        # Where the player walks to in the briefing: near the end of the truss,
        # half a view from the Boss.
        entity("DebugLabel", OPENING_X, truss - 24, 1, 1, name="boss_stage_opening_mark", text=""),
        # The band when the show is over: at its instruments on the trusses,
        # and willing to talk. The fight's agents leave as these arrive.
        *[entity("NpcSpawn", w // 2 + dx - 16, STAGE_FLOOR - STACK_H - 48, 32, 48, character_id=f"npc_{who}", prompt="Talk",
                 dialogue_id=f"boss_band_{who}", present_when="world.flag_set boss_band_rests")
          for who, dx in (("geppetto", -500), ("wren", 520), ("clause", DRUMS_X))],
        # Where each fighter walks back to when it is over.
        *[entity("DebugLabel", w // 2 + dx, truss - 24, 1, 1, name=f"boss_band_mark_{who}", text="")
          for who, dx in (("geppetto", -500), ("wren", 520), ("clause", DRUMS_X))],
        # The way on: an alcove past the east wall, behind a grille that the
        # Boss's defeat opens.
        solid("east_wall", ALCOVE_X, 32, WALL, ALCOVE_TOP - 32),
        solid("alcove_roof", ALCOVE_X + WALL, ALCOVE_TOP - 32, w - ALCOVE_X - 2 * WALL, 32),
        solid("alcove_back", w - WALL, 32, WALL, floor - 96 - 32),
        entity("LockWall", ALCOVE_X, ALCOVE_TOP, WALL, floor - ALCOVE_TOP, id="boss_stage_green_grille",
               name="the grille of the green room", gated_by=f"boss.cleared {PLACEMENT}", look="temple_gate_iron"),
        side("boss_stage_green_door", "to the green room", w - WALL, floor, GREEN, "boss_green_stage_door"),
    ]
    at = ROOMS_AT[rid][0]
    return rid, room(rid, e, at=at, size=(w, h), biome=BIOME, music=LOBBY_MUSIC, bg=BG, title="THE MAIN STAGE",
                     generator=GENERATOR, zoom=STAGE_ZOOM, dangerous=True, extra='\n    entry_cutscene: "boss_vibe_kill",')


def hall_stage():
    """The Hall of Bosses' copy of the stage: a practice boss of its own
    (`hall.bossofthegame`), its door back to the hall and no way on."""
    rid = HALL_STAGE
    w, h = ROOMS_AT[rid][1]
    way_in = [
        solid("west_wall", 0, 32, WALL, STAGE_FLOOR - 32),
        door(HALL_STAGE_ENTRY, "back", 48, STAGE_FLOOR - STACK_H, HALL, HALL_DOOR),
    ]
    e = stage_floor_plan(rid, HALL_PLACEMENT, way_in=way_in) + [
        solid("east_wall", w - WALL, 32, WALL, STAGE_FLOOR - 32),
        toy_guitar(rid, 240, STAGE_FLOOR - STACK_H),
    ]
    at = ROOMS_AT[rid][0]
    return rid, room(rid, e, at=at, size=(w, h), biome=BIOME, music=LOBBY_MUSIC, bg=BG, title="THE BOSSOFTHEGAME (PRACTICE)",
                     generator=GENERATOR, zoom=STAGE_ZOOM, dangerous=True, extra="\n    practice: true,")


def green_room():
    rid = GREEN
    w, h = ROOMS_AT[rid][1]
    floor = 576
    e = [
        solid("ground", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, floor - 96 - 32),
        solid("east_wall", w - WALL, 32, WALL, floor - 32),
        side("boss_green_stage_door", "back to the stage", 0, floor, STAGE, "boss_stage_green_door"),
        start(rid, 160, floor),
        # A low dais in the middle, where he stands: in the view of a body that
        # comes in from the stage.
        solid("dais", 320, floor - 32, 240, 32),
        entity("NpcSpawn", 384, floor - 32 - 48, 32, 48, character_id="npc_bossofthegame", prompt="Talk",
               dialogue_id="boss_band_boss", brain_override="stand_still"),
        sign("green_sign", w // 2, 300, "GREEN ROOM: PERFORMERS ONLY", 420),
        entity("CutsceneTrigger", 176, floor - 160, 128, 160, cutscene="boss_early_access"),
    ]
    at = ROOMS_AT[rid][0]
    return rid, room(rid, e, at=at, size=(w, h), biome=BIOME, music=GREEN_MUSIC, bg=BG, title="THE GREEN ROOM",
                     generator=GENERATOR, extra='\n    backdrop: "boss_backstage",')


ROOMS = (lobby, stage, green_room, hall_stage)

#: The sandbox's defs have no `CutsceneTrigger` (the intro's world has it):
#: the green room's conversation is one.
CUTSCENE_TRIGGER_DEF = """entities:
  - identifier: CutsceneTrigger
    color: "#B07AFF"
    width: 64
    height: 64
    docs: "Starts a cutscene when a player body is inside the rectangle, in this level's room. `cutscene` is the id of a script in the cutscene library; the script must have a seen flag, so it plays once."
    fields:
      - { name: cutscene, type: String, default: "" }
"""


def ensure_cutscene_trigger_def() -> int:
    if '"identifier": "CutsceneTrigger"' in WORLD.read_text():
        return 0
    spec = SPEC_OUT / "cutscene_trigger_def.yaml"
    spec.write_text(CUTSCENE_TRIGGER_DEF)
    code, _ = run("def", "register-entity", str(spec), "--ldtk", str(WORLD), "--in-place", "--no-source-patch")
    return code


#: The hall's door to its copy and the copy's life switch, on the hall's lower
#: floor east of the Overflow's door (`hall_of_bosses.ldtk`).
HALL_DOOR_YAML = f"""# The Hall of Bosses' door to its copy of the final boss's stage. Written by
# {GENERATOR}.
level_id: {HALL}
entities:
  - type: LoadingZone
    px: [1616, 384]
    size: [48, 96]
    fields:
      id: {HALL_DOOR}
      name: "to the bossofthegame"
      activation: Door
      target_room: {HALL_STAGE}
      target_zone: {HALL_STAGE_ENTRY}
      bidirectional: true
  - type: Switch
    px: [1676, 448]
    size: [24, 32]
    fields:
      id: {HALL_SWITCH}
      name: "bossofthegame life switch"
      prompt: "Revive or defeat the bossofthegame"
      target_encounter: {HALL_PLACEMENT}
      action: BossLife
"""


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
    # A world made from the sandbox's defs has no `dangerous` level field.
    code, out = run("level", "add-field-def", "dangerous", "--type", "Bool", "--default", "false", "--doc",
                    "Out of town: an NPC on the player's side joins the player's fights here (RoomMetadata::dangerous).",
                    str(WORLD), "--in-place")
    if code and "already" not in out:
        return code
    # The lobby and the green room are inside, each with a wall of its own.
    code, out = run("level", "add-field-def", "backdrop", "--type", "String", "--doc",
                    "The background's own theme when it is not the room's (RoomVisualProfile::backdrop).",
                    str(WORLD), "--in-place")
    if code and "already" not in out:
        return code
    # Clause's kit is mirrored.
    for world in (WORLD, HALL_OF_BOSSES_LDTK):
        code, out = run("def", "update-entity", "Prop", str(world), "--add-field", "flip_x:Bool:false", "--in-place")
        if code and "already" not in out:
            return code
    if code := ensure_cutscene_trigger_def():
        return code
    keep_position = "--relayout" not in argv
    overwrite = "--overwrite-hand-edits" in argv
    if code := make_rooms(WORLD, [path for path in paths if path.stem != HALL_STAGE], keep_position=keep_position,
                          overwrite_hand_edits=overwrite):
        return code
    hall_path = SPEC_OUT / f"{HALL_STAGE}.ron"
    if code := make_rooms(HALL_OF_BOSSES_LDTK, [hall_path], keep_position=keep_position, overwrite_hand_edits=overwrite):
        return code
    if "--hall" in argv:
        if code := add_entities(HALL_DOOR_YAML, HALL_OF_BOSSES_LDTK, SPEC_OUT / "hall_door.yaml", unless=HALL_DOOR):
            return code
    code, _ = run("validate", str(HALL_OF_BOSSES_LDTK))
    if code:
        return code
    code, _ = run("validate", str(WORLD))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
