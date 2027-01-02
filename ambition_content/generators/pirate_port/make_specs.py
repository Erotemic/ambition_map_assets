#!/usr/bin/env python3
"""Write the rooms of the Pirate Port, and the door to it from the pirate cove.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/pirate_port/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/pirate_port/make_specs.py --apply  # and makes the rooms

Run it from the repository root.

The Pirate Port is a seafaring town of the pirate dimension, its own world
file (`pirates_and_ninjas.ldtk`, the PvN dimension of pirates and ninjas). Gate address SAILING arrives in its gate plaza.
The design is in `README.md` here. In short:

- `pirate_port_gate_plaza`: the gate plaza. Travellers arrive at the ring
  (Agent GATE places the ring and its terminal on the clear floor at the
  west end). The dock clerk logs the ring's freight; a traveller is sick
  from the crossing. A stair goes up to the harbour balcony.
- `pirate_port_waterfront`: the market street, and over it the galleries
  and roofs of the houses. The chandler's stall; the tavern's door.
- `pirate_port_tavern`: the tavern, The Drowned Compass.
- `pirate_port_docks`: the pier over the harbour, a brig at her moorings,
  the warehouse, and the gantry. The harbour master; the way to the cove.

THE LOOP: the low road (plaza floor, market street, pier) and the high road
(the brig's rigging, the rope to the warehouse roof, the gantry, the roofs
and galleries of the waterfront, the harbour balcony, the plaza's stair).
Each room joins the next at both heights.

The problem: a page of the clerk's freight log blew away to the crow's nest
of the brig (`flag:pirate_port_manifest_found`). The quest is
`pirate_port_lost_manifest` (`quests.ron`), the talk `pirate_port.yarn`.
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
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_pirate_port_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))
sys.path.insert(0, str(HERE))

from district_scenery import piece  # noqa: E402
from district_kit import (  # noqa: E402
    HUB_ROOM, SANDBOX_LDTK, WALL, WORLDS, add_entities, breakable_prop, door, edge, ensure_world, entity, ledge, make_rooms, paint, resident, room, run, sign, solid, start, water,
)

import props  # noqa: E402  (this directory's scenery)

#: The PvN dimension's world file (Jon, 2026-10-29: the pirate and ninja
#: dimensions are one): the port and the village are both in it.
WORLD_LDTK = WORLDS / "pirates_and_ninjas.ldtk"
UID_OFFSET = 600000
GENERATOR = "game/ambition_map_assets/ambition_content/generators/pirate_port/make_specs.py"

PLAZA = "pirate_port_gate_plaza"
WATERFRONT = "pirate_port_waterfront"
TAVERN = "pirate_port_tavern"
DOCKS = "pirate_port_docks"
#: Out of the port (Jon, 2026-10-30: "out of town zones with enemies"): the
#: Wreckers' Reef, east of the docks by a side exit.
REEF = "pirate_wreckers_reef"
#: Out past the reef, east by a side exit at the east rocks' height.
POINT = "pirate_lighthouse_point"
#: The sail loft inside the net loft, by its door on the waterfront.
LOFT = "pirate_sail_loft"
#: Under the plaza, down its old well (a vertical exit): the cellars where
#: the freight customs never sees goes by.
CELLARS = "pirate_customs_cellars"
#: The well's hole in the plaza's floor, and the cellars' shaft under it
#: (x0, x1): against the plaza's west wall, off the low road, so nobody
#: walking east falls in; no lip of floor beyond it.
WELL = (16, 80)
LOFT_DOOR_X = 2300
#: East of the cellars, through the arch they knocked through, under the
#: waterfront: the smugglers' tunnel, up a drain in the waterfront's street
#: (x0, x1; the tunnel's x is the waterfront's: it is right under it). The
#: drain's grate is shut until the lever in the tunnel is pulled: a shortcut
#: opened from below.
TUNNEL = "pirate_smugglers_tunnel"
DRAIN = (1696, 1760)
DRAIN_LEVER = "pirate_port_drain_lever"
TUNNEL_CUT = (688, 1344)
TUNNEL_BED = 704
TUNNEL_LOADING_TOP = 544
TUNNEL_LOADING_DOCKS = ((624, 752), (1280, 1440))
#: Behind the plank wall at the tunnel's east end (a secret): the hoard.
HOARD = "pirate_smugglers_hoard"

#: The contract with Agent GATE: the arrival point a dialled SAILING names.
ARRIVAL = "pirate_port_gate_arrival"
#: Until GATE's ring and return terminal stand, the arrival zone is a
#: one-way door home for testing: GATE makes it the ring's arrival pad.

#: The Voyage of the Beagle (`docs/planning/game/voyage-of-the-beagle.md`):
#: Charlie and Cam hire a flying ship, which lies over the warehouse roof.
#: Her rooms are in `voyage.ldtk` (generator `voyage`). `door_locks.ron` bars
#: her gangway until the player signs on.
VOYAGE_SHIP = "pvn_voyage_ship"
#: The two are on the pier before the voyage and after it.
ON_THE_PIER = "not world.flag_set beagle_signed_on or world.flag_set beagle_wrapped"

#: The pirate cove (in this dimension's world file since 2026-10-29), and its door to the docks.
COVE = "pirate_cove"
COVE_DOOR = "pirate_cove_port_door"

BIOME = "pirate_port"
BG = "#9CC4D8"
TOWN_MUSIC = "pirates_guild_black_flag_jig"
DOCK_MUSIC = "ten_fathoms_and_a_grudge"

#: Each room: (world_x, world_y), (width, height).
#: The plaza, the waterfront and the docks touch where their side exits join,
#: with the low road (and the high road) level (Jon, 2026-10-30: "a mostly
#: faithful flat map"; `specs/check_flat_map.py`). The tavern is a building.
ROOMS_AT = {
    PLAZA: ((0, 0), (1600, 832)),
    WATERFRONT: ((1600, -64), (2560, 896)),
    DOCKS: ((4160, -64), (2816, 960)),
    REEF: ((4160 + 2816, -64), (2560, 960)),
    # Its floor (y 960) level with the reef's east rocks (y 640 there).
    POINT: ((4160 + 2816 + 2560, -64 - 320), (1600, 1280)),
    # Buildings: under the tunnel, out of its way.
    TAVERN: ((1856, 1600), (1024, 448)),
    LOFT: ((2944, 1600), (1024, 448)),
    # Under the plaza: its shaft under the well.
    CELLARS: ((0, 832), (1600, 640)),
    # East of the cellars, under the waterfront; the hoard east of it.
    TUNNEL: ((1600, 832), (2048, TUNNEL_BED + 64)),
    HOARD: ((3648, 832), (512, 640)),
}

#: The flag of the page in the crow's nest.
PAGE_FLAG = "pirate_port_manifest_found"


#: The view of a street and of open country: wide enough for the people (a tall
#: one is 90 high), the roofs over them and the sky that the ships fly in.
OUTDOORS = {"zoom": 1.7, "view_lift": 140}


def shark_line(rid, y, count, speed, phase=0):
    """The burning sharks that fly over the port all day. Nobody looks up; a
    body can ride one. `y` is where a rider stands."""
    _, (w, _h) = ROOMS_AT[rid]
    lane = w + 320
    return [entity("MovingPlatform", (phase + lane * i // count) % w, y, 120, 22, id=f"{rid}_shark_{i}", name=f"a passing shark {i}",
                   speed=float(speed), loop_dx=float(lane), loop_min_x=-160.0, bob=7.0, visual="burning_flying_shark", one_way=True)
            for i in range(count)]


#: A chest that a person carries between two hands: 75 by 58 cm.
CHEST = (36, 28)


def chest(cx, floor, name, reward):
    """A chest with its middle over `cx`, on `floor`."""
    w, h = CHEST
    return entity("ChestSpawn", cx - w // 2, floor - h, w, h, name=name, reward=reward)


def build(rid, entities, title, music=TOWN_MUSIC, **kw):
    at, size = ROOMS_AT[rid]
    # The room's scenery (`props.py`) is listed first: it draws behind.
    entities = [*props.scenery(rid), *entities]
    return rid, room(rid, entities, at=at, size=size, biome=BIOME, music=music, bg=BG, title=title, generator=GENERATOR, **kw)


def clear_wall(name, x, y, w, h):
    """A solid that the room's art draws, or the end of a room under open sky."""
    return entity("Solid", x, y, w, h, name=name, color="#00000000")


def stake_board(name, cx, ground, first, second):
    """Two lines of words on a board on stakes: a sign under open sky."""
    return [piece("hill_stake_board", cx - 100, ground - 100, name=name),
            sign(f"{name}_1", cx, ground - 92, first, 180), sign(f"{name}_2", cx, ground - 68, second, 180)]


def plaza():
    """The gate plaza. Floor 704. The ring stands on the clear floor of the
    west end (x 160..512 is kept clear to 224 over the floor); the clerk's
    booth and the freight crates are east of it. A stair of three steps goes
    up to the harbour balcony (y 448), and both the floor and the balcony go
    on east to the waterfront."""
    rid = PLAZA
    _, (w, h) = ROOMS_AT[rid]
    floor, balcony = 704, 448
    e = [
        # The ground, and the old well down to the cellars: a ladder down it
        # (`LADDERS`), its bottom the way down.
        solid("ground_east", WELL[1], floor, w - WELL[1], h - floor),
        entity("LoadingZone", WELL[0], h - 16, WELL[1] - WELL[0], 16, id="plaza_well", name="down the old well",
               activation="EdgeExit", target_room=CELLARS, target_zone="cellars_shaft", bidirectional=True),
        sign("plaza_sign_well", 70, 565, "OLD WELL: dry", 104),
        clear_wall("west_end", 0, 0, WALL, floor),
        solid("west_wall", 0, floor, WALL, h - floor),
        # The arrival is the zone of the gate ring (`gate_interface.yaml`, written
        # by specs/gate_network/make_gates.py), added after the rooms are made.
        start(rid, 336, floor),
        # The clerk's booth, and the ring's freight stacked by it.
        ledge("freight_crate_low", 560, floor - 48, 96),
        ledge("freight_crate_high", 584, floor - 96, 48),
        # West of the cargo hoist (x 688..784), not under it.
        resident("npc_port_ines", "pirate_port_ines", 656, floor),
        resident("npc_port_tomas", "pirate_port_tomas", 880, floor),
        sign("plaza_sign_freight", 700, floor - 200, "RING FREIGHT: declare all cargo, livestock and curses", 420),
        sign("plaza_sign_arrivals", 258, floor - 300, "SAILING: arrivals, mind the step and the nausea", 380),
        # The stair to the balcony.
        ledge("stair_1", 1000, floor - 64, 96),
        ledge("stair_2", 1080, floor - 128, 96),
        ledge("stair_3", 1160, floor - 192, 96),
        ledge("harbour_balcony", 1232, balcony, w - 1232),
        sign("plaza_sign_balcony", 1400, balcony - 80, "Harbour balcony: no fishing from it", 300),
        edge("plaza_east_low", "to the waterfront", w - WALL, floor, WATERFRONT, "waterfront_west_low", open_from=balcony + 16),
        edge("plaza_east_high", "along the galleries", w - WALL, balcony, WATERFRONT, "waterfront_west_high", open_from=0),
    ]
    return build(rid, e, "THE PIRATE PORT: THE GATE PLAZA")


NET_ALLEY_DECKS = ((1984, 2080, 704), (2048, 2144, 624), (1952, 2048, 544), (2016, 2112, 464))


def waterfront():
    """The waterfront. The west stair and east net alley join both roads."""
    rid = WATERFRONT
    _, (w, h) = ROOMS_AT[rid]
    street, gallery, roof_a, roof_b = 768, 512, 448, 384
    d0, d1 = DRAIN
    e = [
        solid("street_west", 0, street, d0, h - street),
        solid("street_east", d1, street, w - d1, h - street),
        # The drain down to the smugglers' tunnel: its grate shut until the
        # lever under it is pulled; a ladder (`LADDERS`) down the hole.
        entity("LockWall", d0, street, d1 - d0, h - street, id="pirate_port_drain_grate", name="the drain's grate",
               gated_by=f"world.switch_on {DRAIN_LEVER}", look="port_drain_grate"),
        entity("LoadingZone", d0, h - 16, d1 - d0, 16, id="waterfront_drain", name="down the drain",
               activation="EdgeExit", target_room=TUNNEL, target_zone="tunnel_drain", bidirectional=True),
        solid("west_wall_high", 0, 0, WALL, ROOMS_AT[PLAZA][0][1] - ROOMS_AT[rid][0][1]),
        edge("waterfront_west_low", "to the gate plaza", 0, street, PLAZA, "plaza_east_low", open_from=gallery + 16),
        edge("waterfront_west_high", "to the harbour balcony", 0, gallery, PLAZA, "plaza_east_high", open_from=ROOMS_AT[PLAZA][0][1] - ROOMS_AT[rid][0][1]),
        start(rid, 120, street),
        # The galleries and the roofs.
        ledge("gallery", 16, gallery, 1600 - 16),
        ledge("roof_chandlery", 1664, roof_a, 352),
        ledge("roof_net_loft", 2080, roof_b, w - 2080),
        *[ledge(f"net_alley_deck_{i}", x0, top, x1 - x0) for i, (x0, x1, top) in enumerate(NET_ALLEY_DECKS)],
        # From the street to the galleries: the chandler's stair.
        ledge("chandler_stair_1", 400, street - 64, 96),
        ledge("chandler_stair_2", 480, street - 128, 96),
        ledge("chandler_stair_3", 560, street - 192, 96),
        # The market.
        ledge("chandler_stall_roof", 760, street - 112, 160),
        resident("npc_port_agnes", "pirate_port_agnes", 840, street),
        sign("chandler_sign", 840, street - 180, "AGNES: CHANDLER. Rope, tar, biscuits, remedies", 380),
        door("waterfront_tavern_door", "into The Drowned Compass", 1320, street, TAVERN, "tavern_door"),
        sign("market_sign", 1900, street - 120, "Fish from three seas. Ask which.", 300),
        door("waterfront_loft_door", "into the sail loft", LOFT_DOOR_X, street, LOFT, "loft_door"),
        sign("loft_sign", LOFT_DOOR_X + 24, street - 140, "BOLT: SAILS & FLAGS", 240),
        *shark_line(rid, 392, 2, 62, phase=500),
        edge("waterfront_east_low", "to the docks", w - WALL, street, DOCKS, "docks_west_low", open_from=roof_b + 16),
        edge("waterfront_east_high", "along the roofs to the gantry", w - WALL, roof_b, DOCKS, "docks_west_high", open_from=0),
    ]
    return build(rid, e, "THE WATERFRONT", **OUTDOORS)


TAVERN_GALLERY = (192, 624, 224)
TAVERN_KEG_STEP = (624, 720, 288)
TAVERN_TV_X = 930


def tavern():
    """The Drowned Compass. Steps from the door and bar lead to the chart gallery."""
    rid = TAVERN
    _, (w, h) = ROOMS_AT[rid]
    floor, ceiling = h - 64, 32
    e = [
        solid("floor", 0, floor, w, 64),
        solid("ceiling", 0, 0, w, ceiling),
        solid("west_wall", 0, ceiling, WALL, floor - ceiling),
        solid("east_wall", w - WALL, ceiling, WALL, floor - ceiling),
        door("tavern_door", "out to the waterfront", 40, floor, WATERFRONT, "waterfront_tavern_door"),
        start(rid, 140, floor),
        ledge("counter", 720, floor - 40, 240),
        ledge("keg_step", TAVERN_KEG_STEP[0], TAVERN_KEG_STEP[2], TAVERN_KEG_STEP[1] - TAVERN_KEG_STEP[0]),
        *[ledge(f"tavern_step_{i}", x, y, 72) for i, (x, y) in enumerate(props.TAVERN_STEPS)],
        ledge("chart_gallery", TAVERN_GALLERY[0], TAVERN_GALLERY[2], TAVERN_GALLERY[1] - TAVERN_GALLERY[0]),
        resident("npc_port_wren", "pirate_port_wren", 680, floor),
        resident("npc_pirate_heavy_broadside_bess", "pirate_port_bess", 400, floor, w=64, h=96),
        # The television on the end of the counter shows Charlie's film.
        entity("Prop", TAVERN_TV_X - 22, floor - 76, 44, 36, name="Tavern TV", kind="household_crt_tv_front", breakable=False),
        entity("Switch", TAVERN_TV_X - 22, floor - 76, 44, 36, id="tavern_tv", name="The Compass's Television",
               prop="Tavern TV", prompt="Watch the television", dialogue_id="voyage_film"),
        sign("tavern_sign_rules", 520, ceiling + 40, "No duels. No gate talk before noon.", 360),
    ]
    return build(rid, e, None, backdrop="window_harbour")


LOFT_STEPS = ((208, 304, 320), (128, 304, 272), (128, 304, 208))
LOFT_GALLERY = (352, 960, 160)
LOFT_LADDER_X = 928


def sail_loft():
    """The sail loft inside the net loft: nets on the rafters, bolts of
    canvas, a sail spread half sewn, flags to order pinned up (a skull with
    an eyepatch, a monocle, a moustache, a party hat; a smiling one sent
    back). Tamsin Bolt sews them (`pirate_port.yarn`). The canvas shelves
    lead to the gallery above the sail. A ladder leads to the bench."""
    rid = LOFT
    _, (w, h) = ROOMS_AT[rid]
    floor, ceiling = h - 64, 32
    left, right, gallery_top = LOFT_GALLERY
    e = [
        solid("floor", 0, floor, w, 64),
        solid("ceiling", 0, 0, w, ceiling),
        solid("west_wall", 0, ceiling, WALL, floor - ceiling),
        solid("east_wall", w - WALL, ceiling, WALL, floor - ceiling),
        door("loft_door", "out to the waterfront", 40, floor, WATERFRONT, "waterfront_loft_door"),
        start(rid, 140, floor),
        *[ledge(f"canvas_shelf_{i}", x0, top, x1 - x0) for i, (x0, x1, top) in enumerate(LOFT_STEPS)],
        ledge("rigging_gallery", left, gallery_top, right - left),
        chest(790, gallery_top, "the sailmaker's patch kit", "health:2"),
        resident("npc_port_bolt", "pirate_port_bolt", 830, floor),
        sign("loft_sign_flags", 560, ceiling + 260, "FLAGS TO ORDER: any face you like, on a skull", 420),
    ]
    return build(rid, e, None)


#: The pier spans, the gaps of open water, and the hatch past the brig.
DECK, SEA_FLOOR = 768, 928
SEA_EXIT_HATCH = (2560, 2624)
SPANS = [(0, 720), (832, 1504), (1616, SEA_EXIT_HATCH[0]), (SEA_EXIT_HATCH[1], 2816)]
HULL_X0, HULL_X1, SHIP_DECK = 1760, 2560, 640
FOREMAST = 1968
MAINMAST = 2256
SIGNAL_ROPE = 416
YARDS = [  # (name, x0, x1, y)
    ("fore_yard", 1880, 2040, 528),
    ("main_lower_yard", 2160, 2352, 528),
    ("main_upper_yard", 2176, 2336, 416),
    ("crows_nest", 2216, 2296, 304),
]
WAREHOUSE_ROOF, GANTRY = 448, 384
#: The flying ship's gangway (`port_sky_ship` in the sprite tools is drawn on
#: these): the sill of her entry port, and the plank down to the roof.
GANGWAY = ((1318, 384), (1350, 384), (1390, 384), (1494, 448))
ENTRY_PORT_X = 1330
#: The crane's sling, under the warehouse's hoist: from the pier up to the
#: roof. It is away from the pier's gaps, so that a jump over one does not end
#: on it and lift a player who only goes past.
SLING_X, SLING_LOW = 1227, DECK - 16


def docks():
    """The pier over the harbour. The low road is the pier (y 768), with two
    gaps of open water with ladders on both banks. The hatch past the brig
    connects the water to the east end of the pier. The brig lies on the east span:
    a gangway to her deck (y 640) and a mainmast ladder to the crow's
    nest (y 304) with the clerk's page. The foremast ladder leads to
    the signal rope. The rope leads west to the warehouse roof (y 448).
    The gantry (y 384) leads to the waterfront roofs. The east door
    leads to the pirate cove and the skyship lookout above it."""
    rid = DOCKS
    _, (w, h) = ROOMS_AT[rid]
    e = [
        solid("sea_floor", 0, SEA_FLOOR, w, h - SEA_FLOOR),
        water("harbour", 0, DECK + 16, w, SEA_FLOOR - DECK - 16),
        solid("west_water_wall", 0, DECK + 32, WALL, SEA_FLOOR - DECK - 32),
        solid("east_water_wall", w - WALL, DECK + 32, WALL, SEA_FLOOR - DECK - 32),
        edge("docks_east", "the reef", w - WALL, DECK, REEF, "reef_west", open_from=0),
        edge("docks_west_low", "to the waterfront", 0, DECK, WATERFRONT, "waterfront_east_low", open_from=GANTRY + 16),
        edge("docks_west_high", "along the roofs to the waterfront", 0, GANTRY, WATERFRONT, "waterfront_east_high", open_from=0),
        start(rid, 120, DECK),
    ]
    for i, (x0, x1) in enumerate(SPANS):
        e.append(solid(f"pier_span_{i}", x0, DECK, x1 - x0, 32))
    e.append(ledge("sea_exit_hatch", SEA_EXIT_HATCH[0], DECK, SEA_EXIT_HATCH[1] - SEA_EXIT_HATCH[0]))
    # The brig: a gangway at each end gives access to the deck.
    e += [
        solid("brig_hull", HULL_X0, SHIP_DECK, HULL_X1 - HULL_X0, DECK - SHIP_DECK),
        ledge("gangway", HULL_X0 - 80, DECK - 64, 80),
        ledge("east_gangway", HULL_X1, DECK - 64, 80),
        *[ledge(name, x0, y, x1 - x0) for name, x0, x1, y in YARDS],
        entity("PickupSpawn", 2244, 304 - 32, 24, 24, name="the clerk's page", kind=f"flag:{PAGE_FLAG}", respawn="Never",
               sprite="port_manifest_page"),
        # The high road back west.
        ledge("signal_rope", 1504, SIGNAL_ROPE, 2176 - 1504),
        ledge("warehouse_roof", 864, WAREHOUSE_ROOF, 1504 - 864),
        ledge("gantry", WALL, GANTRY, 864 - WALL),
        # The flying ship over the roof, and the crane's sling up to her.
        entity("SurfaceChain", GANGWAY[0][0], GANGWAY[0][1], 16, 16, name="the ship's gangway",
               points="; ".join(f"{x},{y}" for x, y in GANGWAY), visual="none"),
        entity("LoadingZone", ENTRY_PORT_X, GANGWAY[0][1] - 88, 48, 88, id="docks_voyage_gangway",
               name="up the gangway to the Thrasher", activation="Door", target_room=VOYAGE_SHIP,
               target_zone="voyage_ship_gangway", bidirectional=True, presentation="SceneArt"),
        entity("MovingPlatform", SLING_X, SLING_LOW, 96, 16, id="docks_crane_sling", name="the crane's sling",
               speed=130.0, lift_dy=float(WAREHOUSE_ROOF - DECK), visual="port_plaza_cargo_sling", one_way=True),
        sign("docks_sign_sling", 1300, DECK - 150, "THE THRASHER: ride the sling up", 300),
        resident("npc_charley_beagle_svg", "voyage_charlie_docks", 1040, DECK, h=80, present_when=ON_THE_PIER),
        resident("npc_carmen_canary", "voyage_cam_docks", 1130, DECK, h=72, present_when=ON_THE_PIER),
        *shark_line(rid, 336, 2, 70),
        *stake_board("docks_sign_sharks", 620, GANTRY, "SHARK LINE", "NO SMOKING"),
        # The people of the pier.
        resident("npc_port_jory", "pirate_port_jory", 420, DECK),
        resident("npc_port_bram", "pirate_port_bram", 2640, DECK),
        door("docks_cove_door", "to the cove", 2720, DECK, COVE, COVE_DOOR),
        sign("docks_sign_brig", 2160, SHIP_DECK + 48, "THE BRIG PERSISTENCE: do not climb the rigging", 380),
        sign("docks_sign_warehouse", 1180, WAREHOUSE_ROOF + 120, "BONDED WAREHOUSE: ring freight awaiting a clerk", 420),
    ]
    return build(rid, e, "THE DOCKS", music=DOCK_MUSIC, **OUTDOORS)


#: The reef (the art, `targets/props/pirate_reef_props.py`, is drawn on
#: these): the shore's end (x), the rocks (x0, x1, top), the boarding net,
#: the stern (x0, x1, deck), its aft castle, the bow, the mast stump's top,
#: the east rocks.
REEF_SHORE = 420
REEF_ROCKS = ((500, 580, 720), (700, 780, 720))
REEF_NET = (800, 880, 680)
REEF_STERN = (880, 1480, 616)
REEF_AFT = (1320, 1480, 520)
REEF_BOW = (1760, 2300, 672)
REEF_STUMP = (1960, 2060, 440)
REEF_EAST = (2380, 2544, 640)
# The end points use the top edges of the deck tiles.
REEF_SPAR = ((1456, 608), (1488, 608), (1760, 672), (1784, 672))


def reef_enemy(n, character, x, feet, w, h):
    return entity("EnemySpawn", x, feet - h, w, h, name=f"{REEF}_{character}_{n}", brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def reef():
    """Out of the port: the Wreckers' Reef. A galleon broken in two on the
    reef, and the wreckers who lured her with a false light on the shore.
    The shore (y 768) runs on from the docks; rocks and a boarding net up
    to the stern (y 616) and its aft castle (y 520). The fallen mast
    leads to the bow (y 672). Ladders connect both decks to the water.
    A ladder on the bow leads to the mast stump (y 440).
    Rocks form the east exit. The sea starts at y 784."""
    rid = REEF
    _, (w, h) = ROOMS_AT[rid]
    s0, s1, sd = REEF_STERN
    b0, b1, bd = REEF_BOW
    x0, x1, top = REEF_STUMP
    e = [
        solid("shore", 0, DECK, REEF_SHORE, h - DECK),
        solid("sea_floor", REEF_SHORE, SEA_FLOOR, w - REEF_SHORE, h - SEA_FLOOR),
        water("reef_sea", REEF_SHORE, DECK + 16, w - REEF_SHORE - WALL, SEA_FLOOR - DECK - 16),
        # The rocks' art is the prop `reef_rock`: their cells draw nothing.
        *[entity("Solid", a, t, b - a, SEA_FLOOR - t, name=f"reef_rock_{i}", color="#00000000") for i, (a, b, t) in enumerate(REEF_ROCKS)],
        ledge("boarding_net", REEF_NET[0], REEF_NET[2], REEF_NET[1] - REEF_NET[0]),
        solid("stern", s0, sd, s1 - s0, SEA_FLOOR - sd),
        ledge("aft_castle", REEF_AFT[0], REEF_AFT[2], REEF_AFT[1] - REEF_AFT[0]),
        solid("bow", b0, bd, b1 - b0, SEA_FLOOR - bd),
        entity("SurfaceChain", *REEF_SPAR[0], 16, 16, name="fallen mast",
               points="; ".join(f"{x},{y}" for x, y in REEF_SPAR), visual="none"),
        ledge("mast_stump", x0, top, x1 - x0),
        # Two `reef_rock` draw them.
        clear_wall("east_rocks", REEF_EAST[0], REEF_EAST[2], REEF_EAST[1] - REEF_EAST[0], SEA_FLOOR - REEF_EAST[2]),
        solid("east_wall_low", w - WALL, REEF_EAST[2], WALL, SEA_FLOOR - REEF_EAST[2]),
        edge("reef_east", "on to the lighthouse point", w - WALL, REEF_EAST[2], POINT, "point_west", open_from=0),
        edge("reef_west", "back along the shore to the docks", 0, DECK, DOCKS, "docks_east", open_from=0),
        start(rid, 120, DECK),
        # Nell Brine, beachcombing the shore (`pirate_port.yarn`).
        resident("npc_port_brine", "pirate_port_brine", 240, DECK),
        sign("reef_sign", 300, 588, "WRECKERS' REEF: the lighthouse is lying", 400),
        sign("reef_sign_wreck", 1150, sd + 28, "THE GOOD SHIP PROBABLY (late)", 320),
        chest(REEF_AFT[0] + 78, REEF_AFT[2], "the captain's strongbox", "currency:100"),
        reef_enemy(1, "npc_pirate_cutlass_viper", 1000, sd, 32, 68),
        reef_enemy(2, "npc_pirate_quartermaster", 1200, sd, 34, 71),
        reef_enemy(3, "npc_pirate_cutlass_viper", 1880, bd, 32, 68),
        reef_enemy(4, "npc_pirate_lookout", 1990, top, 32, 65),
    ]
    return build(rid, e, "THE WRECKERS' REEF", music=DOCK_MUSIC, dangerous=True, **OUTDOORS,
                 extra='\n    backdrop: "pirate_headland",')


#: The lighthouse (`pirate_lighthouse_props.py` draws on these): the point's
#: rock, the stair landings inside the tower (x0, x1, y), the gallery.
POINT_FLOOR = 960
POINT_LANDINGS = ((930, 1000, 880), (1000, 1070, 800), (935, 1005, 720), (995, 1065, 640), (940, 1010, 560), (990, 1060, 480))
POINT_GALLERY = (860, 1140, 400)
POINT_OIL_STEP = (1120, 1216, 896)
POINT_WATCH_DECK = (1152, 1520, 832)
#: The sea has broken the rock in pieces: the sea (level with the reef's) and
#: its floor, the keeper's bluff (its east end), the stack in the gap (x0, x1,
#: top), the tower's rock (x0, x1).
POINT_SEA, POINT_SEA_FLOOR = 1104, 1248
POINT_BLUFF = 688
POINT_STACK = (752, 816, 992)
POINT_ROCK = (864, 1136)
#: The wreckers' landing in the sea under the oil deck, the rock at its east
#: end (x0, top), and the steps from it up to the deck.
POINT_JETTY = (1136, 1456, 1072)
POINT_EAST_ROCK = (1456, 1008)
POINT_EAST_STEPS = ((1536, 1584, 944), (1520, 1584, 888))
#: The wreckers' cloth over the lamp: its rope is a lever on the gallery.
LIGHT_ROPE = "pirate_lighthouse_cloth"
#: The flag that the rope sets, for good.
LIGHT_FREE = "pirate_lighthouse_uncovered"


def point_enemy(n, character, x, feet, w, h):
    return entity("EnemySpawn", x, feet - h, w, h, name=f"{POINT}_{character}_{n}", brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def point():
    """Out past the reef: the Lighthouse Point, the honest light the wreckers
    would like out. The keeper's bluff (y 960) is level with the reef's east
    rocks. The sea has cut the tower's rock off from it, with one stack in the
    gap. The tower is cut away: a stair of landings goes up inside to the
    gallery (y 400) and the lamp.

    The wreckers came by boat: their landing (y 1072) is under the oil deck,
    down the ladder at the rock's east end, and steps go up from it to the
    deck (y 832). They have hung a cloth over the east side of the lamp, and
    two of them hold the gallery. The rope takes the cloth off, and the light
    shines to the east again."""
    rid = POINT
    _, (w, h) = ROOMS_AT[rid]
    g = POINT_FLOOR
    gx0, gx1, gy = POINT_GALLERY
    s0, s1, stack = POINT_STACK
    r0, r1 = POINT_ROCK
    j0, j1, jetty = POINT_JETTY
    e0, east = POINT_EAST_ROCK
    down = POINT_SEA_FLOOR
    e = [
        props.piece("point_light_beam", 1000, 240, name="point_light_beam", present_when=f"world.flag_set {LIGHT_FREE}"),
        props.piece("point_light_cloth", 980, 268, name="point_light_cloth", present_when=f"not world.flag_set {LIGHT_FREE}"),
        water("point_sea", POINT_BLUFF, POINT_SEA, w - WALL - POINT_BLUFF, down - POINT_SEA),
        solid("bluff", 0, g, POINT_BLUFF, h - g),
        solid("stack", s0, stack, s1 - s0, down - stack),
        solid("tower_rock", r0, g, r1 - r0, down - g),
        solid("east_rock", e0, east, w - WALL - e0, down - east),
        solid("sea_floor", POINT_BLUFF, down, w - POINT_BLUFF, h - down),
        solid("west_wall_high", 0, 0, WALL, ROOMS_AT[REEF][0][1] - ROOMS_AT[rid][0][1]),
        solid("east_wall", w - WALL, 0, WALL, down),
        edge("point_west", "back to the reef", 0, g, REEF, "reef_east", open_from=ROOMS_AT[REEF][0][1] - ROOMS_AT[rid][0][1]),
        start(rid, 120, g),
        *[ledge(f"landing_{i}", x0, y, x1 - x0) for i, (x0, x1, y) in enumerate(POINT_LANDINGS)],
        ledge("gallery", gx0, gy, gx1 - gx0),
        ledge("oil_step", POINT_OIL_STEP[0], POINT_OIL_STEP[2], POINT_OIL_STEP[1] - POINT_OIL_STEP[0]),
        ledge("oil_deck", POINT_WATCH_DECK[0], POINT_WATCH_DECK[2], POINT_WATCH_DECK[1] - POINT_WATCH_DECK[0]),
        ledge("wreckers_jetty", j0, jetty, j1 - j0),
        *[ledge(f"east_step_{i}", x0, y, x1 - x0) for i, (x0, x1, y) in enumerate(POINT_EAST_STEPS)],
        # Ezra Lamplugh, the keeper, by his cottage (`pirate_port.yarn`).
        resident("npc_port_lamplugh", "pirate_port_lamplugh", 600, g),
        chest(gx0 + 34, gy, "the keeper's oil money", "currency:60"),
        entity("Switch", 1096, gy - 32, 24, 32, id=LIGHT_ROPE, name="the cloth's rope", prompt="Pull the rope", action="ToggleFlag",
               on_activate=f"world.set_flag {LIGHT_FREE} true"),
        *stake_board("point_sign", 286, g, "THE HONEST LIGHT", "WRECKERS: NO"),
        sign("point_sign_landing", 1300, jetty - 72, "LIGHT CLOSED FOR REPAIRS (signed, not wreckers)", 340),
        # The wreckers: one watches the boat, one the oil, and two have the light.
        point_enemy(1, "npc_pirate_cutlass_viper", 1400, jetty, 32, 68),
        point_enemy(2, "npc_pirate_lookout", 1460, POINT_WATCH_DECK[2], 32, 65),
        point_enemy(3, "npc_pirate_cutlass_viper", 950, gy, 32, 68),
        point_enemy(4, "npc_pirate_quartermaster", 1040, gy, 34, 71),
    ]
    return build(rid, e, "THE LIGHTHOUSE POINT", music=DOCK_MUSIC, parallax_theme="cove", **OUTDOORS, extra='\n    backdrop: "pirate_headland",')


#: The cellars (`pirate_cellars_props.py` draws on these): the floor, the
#: vault, the barrel rack's top (x0, x1, y; walked on).
CELLARS_FLOOR, CELLARS_CEIL = 576, 64
CELLARS_BARRELS = (920, 1140, 480)
CELLARS_INSPECTION_TOP = 432
CELLARS_CARGO = ((704, 864, 512), (736, 832, 448), (1168, 1296, CELLARS_INSPECTION_TOP), (1344, 1504, 480))


def cellars_enemy(n, character, x, feet, w, h, rid=CELLARS):
    return entity("EnemySpawn", x, feet - h, w, h, name=f"{rid}_{character}_{n}", brain="combatant",
                  character_id=character, respawn="OnRoomReenter")


def cellars():
    """Under the gate plaza, down the old well: a brick vault where the
    freight that customs never sees goes by. The shaft comes down at the
    west end, by the forger's desk; Fennimore Slipp, import consultant,
    keeps the place; past the idol, the chickens and the crates, his
    tariff-averse colleagues guard the barrels and the still."""
    rid = CELLARS
    _, (w, h) = ROOMS_AT[rid]
    g, top = CELLARS_FLOOR, CELLARS_CEIL
    s0, s1 = WELL
    b0, b1, by = CELLARS_BARRELS
    e = [
        solid("floor", 0, g, w, h - g),
        solid("vault_west", 0, 0, s0, top),
        solid("vault_east", s1, 0, w - s1, top),
        solid("west_wall", 0, top, WALL, g - top),
        solid("east_wall", w - WALL, top, WALL, g - 112 - top),
        edge("cellars_east", "through the arch to the tunnel", w - WALL, g, TUNNEL, "tunnel_west"),
        entity("LoadingZone", s0, 0, s1 - s0, 16, id="cellars_shaft", name="up the well to the plaza",
               activation="EdgeExit", target_room=PLAZA, target_zone="plaza_well", bidirectional=True),
        start(rid, 200, g),
        *[ledge(f"cargo_ledge_{i}", left, y, right - left) for i, (left, right, y) in enumerate(CELLARS_CARGO)],
        ledge("barrel_rack", b0, by, b1 - b0),
        # Fennimore Slipp by his desk (`pirate_port.yarn`).
        resident("npc_port_slipp", "pirate_port_slipp", 340, g),
        sign("cellars_sign", 510, 379, "BONDED CELLARS: bonded to nobody", 324),
        chest(b0 + 108, by, "the undeclared strongbox", "currency:80"),
        # His colleagues, east past the crates.
        cellars_enemy(1, "npc_pirate_cutlass_viper", 880, g, 32, 68),
        cellars_enemy(2, "npc_pirate_quartermaster", 1226, CELLARS_INSPECTION_TOP, 34, 71),
        cellars_enemy(3, "npc_pirate_cutlass_viper", 1440, g, 32, 68),
    ]
    return build(rid, e, "THE CELLARS UNDER CUSTOMS", music=DOCK_MUSIC)


def tunnel():
    """Connect the cellars to the drain and the hoard."""
    rid = TUNNEL
    _, (w, h) = ROOMS_AT[rid]
    g, top = CELLARS_FLOOR, CELLARS_CEIL
    d0, d1 = DRAIN
    cut_west, cut_east = TUNNEL_CUT
    e = [
        solid("west_bank", 0, g, cut_west, h - g),
        solid("east_bank", cut_east, g, w - cut_east, h - g),
        solid("cut_bed", cut_west, TUNNEL_BED, cut_east - cut_west, h - TUNNEL_BED),
        entity("WaterVolume", cut_west, g, cut_east - cut_west, TUNNEL_BED - g,
               id="flooded_freight_cut", name="flooded freight cut", swim_up_impulse=440.0),
        *[ledge(f"loading_dock_{i}", x0, TUNNEL_LOADING_TOP, x1 - x0)
          for i, (x0, x1) in enumerate(TUNNEL_LOADING_DOCKS)],
        entity("MovingPlatform", 720, TUNNEL_LOADING_TOP, 144, 16,
               id="pirate_tunnel_freight_carrier", name="freight carrier",
               speed=110.0, sweep_dx=448.0, one_way=True, visual="pirate_tunnel_freight_carrier"),
        # Campaign phase C: a crumble timber ledge above the flooded cut as an
        # optional perch; the freight carrier stays the required crossing.
        entity("BreakablePlatform", 980, 464, 112, 16, id="tunnel_crumble_ledge",
               name="a crumbled loading ledge", max_hp=1.0, respawn="AfterSeconds",
               respawn_seconds=2.5, collision="Solid", trigger="OnStand",
               look="unstable_ledge_timber", break_banner=True),
        solid("vault_west", 0, 0, d0, top),
        solid("vault_east", d1, 0, w - d1, top),
        solid("west_wall", 0, top, WALL, g - 112 - top),
        solid("east_wall", w - WALL, top, WALL, g - 112 - top),
        edge("tunnel_west", "back through the arch to the cellars", 0, g, CELLARS, "cellars_east"),
        # The plank wall: walked through (`secret_`: the map shows the hoard
        # only once it is found).
        edge("secret_tunnel_east", "a draught through the planks", w - WALL, g, HOARD, "secret_hoard_west"),
        entity("LoadingZone", d0, 0, d1 - d0, 16, id="tunnel_drain", name="up the drain to the waterfront",
               activation="EdgeExit", target_room=WATERFRONT, target_zone="waterfront_drain", bidirectional=True),
        entity("Switch", d1 + 40, g - 32, 24, 32, id=DRAIN_LEVER, name="the drain's lever", prompt="Pull the lever",
               action="ToggleFlag", target_encounter=""),
        start(rid, 200, g),
        sign("tunnel_sign", 900, 120, "NOTHING TO DECLARE", 300),
        sign("tunnel_sign_chute", 820, 330, "THE COMPASS (rum down, money up)", 340),
        sign("tunnel_sign_drain", d0 - 40, 140, "DRAIN: the fish market (lever)", 320),
        breakable_prop("tunnel_chute_barrel", "fracture_stave_barrel", 691, TUNNEL_LOADING_TOP, 45, 51,
                       respawn="OnRoomReload"),
        *[breakable_prop(f"tunnel_rum_barrel_{n}", "fracture_stave_barrel", x, floor, 41, 48,
                         respawn="OnRoomReload")
          for n, (x, floor) in enumerate(((1346, TUNNEL_LOADING_TOP), (1392, TUNNEL_LOADING_TOP), (1450, g)), 1)],
        *[breakable_prop(f"tunnel_freight_crate_{n}", "breakable_wood_crate", x, g, 54, 51,
                         respawn="OnRoomReload") for n, x in enumerate((1832, 1910), 1)],
        cellars_enemy(10, "npc_pirate_cutlass_viper", 640, g, 32, 68, rid=TUNNEL),
        cellars_enemy(11, "npc_pirate_quartermaster", 1460, g, 34, 71, rid=TUNNEL),
        cellars_enemy(12, "npc_pirate_cutlass_viper", 1880, g, 32, 68, rid=TUNNEL),
    ]
    return build(rid, e, "THE SMUGGLERS' TUNNEL", music=DOCK_MUSIC)


HOARD_CREST = 496
HOARD_HEAP = ((112, CELLARS_FLOOR), (144, CELLARS_FLOOR), (200, 552), (244, 520), (280, HOARD_CREST),
              (384, HOARD_CREST), (436, 532), (496, CELLARS_FLOOR))


def hoard():
    """Behind the tunnel's plank wall: the smugglers' hoard, coin heaped, a
    figurehead, somebody's grandmother in oils, a crown on a skull; the last
    smuggler beside the chest. The coin pile rises to the chest."""
    rid = HOARD
    _, (w, h) = ROOMS_AT[rid]
    g, top = CELLARS_FLOOR, CELLARS_CEIL
    e = [
        solid("floor", 0, g, w, h - g),
        solid("vault", 0, 0, w, top),
        solid("west_wall", 0, top, WALL, g - 112 - top),
        solid("east_wall", w - WALL, top, WALL, g - top),
        edge("secret_hoard_west", "back through the planks to the tunnel", 0, g, TUNNEL, "secret_tunnel_east"),
        start(rid, 100, g),
        entity("SurfaceChain", 112, HOARD_CREST, 16, 16, name="coin pile",
               points="; ".join(f"{x},{y}" for x, y in HOARD_HEAP), visual="none"),
        chest(338, HOARD_CREST, "the last smuggler's chest", "currency:150"),
        sign("hoard_sign", 256, 332, "FINDERS KEEPERS (signed, the finders)", 320),
    ]
    return build(rid, e, "THE SMUGGLERS' HOARD", music=DOCK_MUSIC)


# The buildings first (they move out of the tunnel's way); the cellars before
# the plaza: the plaza's well names them, and each room is
# validated as it is made.
ROOMS = (tavern, sail_loft, hoard, tunnel, cellars, plaza, waterfront, docks, reef, point)

#: Climbable rectangles: (room, x, top, bottom).
LADDERS = [
    (LOFT, LOFT_LADDER_X, LOFT_GALLERY[2] - 16, ROOMS_AT[LOFT][1][1] - 64),
    (DOCKS, SPANS[0][1] + 2, DECK - 16, SEA_FLOOR),
    (DOCKS, SPANS[1][0] - 32, DECK - 16, SEA_FLOOR),
    (DOCKS, SPANS[1][1] + 2, DECK - 16, SEA_FLOOR),
    (DOCKS, SPANS[2][0] - 32, DECK - 16, SEA_FLOOR),
    (DOCKS, SEA_EXIT_HATCH[0] + 16, DECK - 16, SEA_FLOOR),
    (DOCKS, FOREMAST - 16, SIGNAL_ROPE - 32, SHIP_DECK),
    (DOCKS, MAINMAST - 16, 304 - 16, SHIP_DECK),
    (REEF, (REEF_STERN[1] + 15) // 16 * 16, REEF_STERN[2] - 16, SEA_FLOOR),
    (REEF, REEF_BOW[0] - 32, REEF_BOW[2] - 16, SEA_FLOOR),
    # On the mast, as on the brig.
    (REEF, (REEF_STUMP[0] + REEF_STUMP[1]) // 2 - 16, REEF_STUMP[2] - 16, REEF_BOW[2]),
    # Out of the sea on each side of the point's gap, and from the tower's
    # rock down to the wreckers' landing.
    (POINT, POINT_BLUFF, POINT_FLOOR - 16, POINT_SEA_FLOOR),
    (POINT, POINT_ROCK[0] - 32, POINT_FLOOR - 16, POINT_SEA_FLOOR),
    (POINT, POINT_ROCK[1], POINT_FLOOR - 16, POINT_SEA_FLOOR),
    # Down the old well (its top over the floor, as the Fractal Woods' hole
    # down to the Mobius Mine), and on down the cellars' shaft.
    (PLAZA, WELL[0] + 16, 704 - 64, ROOMS_AT[PLAZA][1][1]),
    (CELLARS, WELL[0] + 16, 0, CELLARS_FLOOR),
    # Down the drain (its top over the street, as the well), and up the
    # tunnel's shaft.
    (WATERFRONT, DRAIN[0] + 16, 768 - 64, ROOMS_AT[WATERFRONT][1][1]),
    (TUNNEL, DRAIN[0] + 16, 0, CELLARS_FLOOR),
    (TUNNEL, TUNNEL_CUT[0], TUNNEL_LOADING_TOP, TUNNEL_BED),
    (TUNNEL, TUNNEL_CUT[1] - 32, TUNNEL_LOADING_TOP, TUNNEL_BED),
]

COVE_DOOR_YAML = f"""# The pirate cove's door to the Pirate Port's docks. Written by {GENERATOR}.
level_id: {COVE}
entities:
  - type: LoadingZone
    px: [808, 512]
    size: [48, 96]
    fields:
      id: {COVE_DOOR}
      name: to the port's docks
      activation: Door
      target_room: {DOCKS}
      target_zone: docks_cove_door
      bidirectional: true
"""

#: Agent GATE's ring and terminal in the plaza, if it has written them: a
#: regenerate of the rooms puts them back.
GATE_INTERFACE = HERE / "gate_interface.yaml"


def add_distant_ships():
    """Add the ship without a new build of the street or the cove."""
    for rid, x in ((WATERFRONT, 1216), (COVE, 600)):
        name = f"voyage_passage_{rid}"
        source = f"""level_id: {rid}
entities:
  - type: Prop
    px: [{x}, 96]
    size: [144, 66]
    fields:
      name: {name}
      kind: port_sky_ship_distant
      draw: Structure
"""
        if code := add_entities(source, WORLD_LDTK, HERE / "distant_ship.yaml", unless=f'"{name}"'):
            return code
    return 0


def main(argv):
    made = []
    for make in ROOMS:
        rid, text = make()
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        made.append(path)
        print(path)
    if "--apply" not in argv:
        return 0
    if code := ensure_world(WORLD_LDTK, UID_OFFSET):
        return code
    # The cloth over the lighthouse's lamp is there until its rope is pulled.
    code, out = run("def", "update-entity", "Prop", str(WORLD_LDTK), "--add-field", "present_when:String:", "--in-place")
    if code and "already" not in out and "duplicate" not in out.lower():
        return code
    if code := make_rooms(WORLD_LDTK, made):
        return code
    if code := add_entities(COVE_DOOR_YAML, WORLD_LDTK, HERE / "cove_door.yaml", unless=f'"{COVE_DOOR}"'):
        return code
    if code := add_entities(props.cove_scenery_yaml(GENERATOR), WORLD_LDTK, HERE / "cove_scenery.yaml", unless='"cove_cave_0"'):
        return code
    if code := add_distant_ships():
        return code
    # The gate interface is added once: re-adding it would duplicate the
    # arrival zone, and the game refuses two zones of one id in an area.
    if GATE_INTERFACE.exists() and '"pirate_port_gate_arrival"' not in WORLD_LDTK.read_text():
        code, _ = run("entity", "add", str(GATE_INTERFACE), "--ldtk", str(WORLD_LDTK), "--in-place")
        if code:
            return code
    for rid, x, top, bottom in LADDERS:
        if code := paint(WORLD_LDTK, rid, "Climbable", 1, x, top, 32, bottom - top):
            return code
    for checked in (WORLD_LDTK, SANDBOX_LDTK):
        code, _ = run("validate", str(checked))
        if code:
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
