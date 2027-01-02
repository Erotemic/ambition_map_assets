#!/usr/bin/env python3
"""Write the rooms of the Noodle dimension round the Noodly Temple: the
village of Brothlehem, the Pilgrims' Way up to the temple, and the road to
Mount Fizzuvius, the soda volcano.

    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/noodle_village/make_specs.py          # writes the specs
    uv run --project tools/ambition_ldtk_tools python game/ambition_map_assets/ambition_content/generators/noodle_village/make_specs.py --apply  # and makes the rooms

Run it from the repository root.

The flat map is a valley. The temple stands on the hill west of the
village, and the volcano stands on the east side. Brothlehem is between them,
in the floor of the valley, and it is the hub of the dimension: the gate ring
(ALDENTE) stands in its square.

                     [temple stair]--door--> noodly_narthex (the temple)
    [durum terraces]-'  (high)
           |  (low)
    [village square]==[village market]--[fizzy flats]--[Fizzuvius slopes]==[Fizzuvius caldera]
                         | door                         (the rim and the soda tube)
                     [curry house], [kitchen arena]

- `noodle_village_square`: the gate ring and its terminal, a shrine, the
  notice board. Richard Duckling studies the pilgrims.
- `noodle_village_market`: the drying racks, where the noodles hang to
  dry; their rails are the high road. Marie Curry's curry house is a door.
- `noodle_village_curry_house`: Marie Curry cooks curry udon, and she knows
  what the soda is.
- `noodle_village_kitchen_arena`: Chairman Quison's cooking contests. The
  room story (`rhai/kitchen_arena.rhai`) runs the rounds.
- `noodle_durum_terraces`: fields of durum wheat (the wheat of pasta) on
  terraces, with paddies of broth. The low field climbs west, the high field
  climbs back east.
- `noodle_temple_stair`: the great stair to the temple's door.
- `noodle_fizzy_flats`: the soda springs at the foot of the volcano, and the
  hermit who lives by them.
- `noodle_fizzuvius_slopes`: the flank of the volcano: shelves of rock
  candy with channels of soda between them.
- `noodle_fizzuvius_caldera`: the crater: a lake of soda with corks that
  drift on it, a bubble lift, the rim path, and the Mint.

THE SODA. The volcano's liquid is soda, not lava. A pool of soda is two
things in one box: murky water (IntGrid `Water` value 2: a body sinks into
it slowly, and it hides what is under its surface) and a `DamageVolume` (the
carbonic acid stings: one damage and a knockback out of the pool). The name
of each volume has "acid" in it, so its hit plays the acid splash. Smoking
Mountain's lava is the same `DamageVolume`.

The village square, the market and the stair touch on the flat map and join
by their edges (`specs/check_flat_map.py noodle.ldtk`); the square and the
market join at two heights (the street and the roofs), so the village is a
loop. The volcano's slopes and caldera join at two heights (the rim, and
the soda tube under it), so the volcano is a loop. The temple and the curry
house are buildings: their ways in are doors. The narthex is LDtk-owned, so
its door to the stair is authored in the map, not here (the temple's
`make_specs.py` writes the same door).

Where a room is in the world is its LDtk editor's: `--apply` regenerates each
room where it stands (`area create --keep-position`), and `ROOMS_AT` places
only a room that is new. `--apply --relayout` puts every room back where
`ROOMS_AT` says.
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
SPEC_OUT = Path(tempfile.gettempdir()) / "ambition_noodle_village_specs"
SPEC_OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(TOOL_SPECS))
sys.path.insert(0, str(TOOL_SPECS / "gate_network"))

from district_kit import (  # noqa: E402
    WALL, WORLDS, breakable_prop, door, entity, ledge, make_rooms, paint, prop, resident, room, run, sign, solid, start, supports,
)
from district_scenery import body_box, piece, pixels_per_unit  # noqa: E402
from ambition_ldtk_tools.area.structure import intgrid_ron, post  # noqa: E402
from town_kit import Town, scaled  # noqa: E402
import gates  # noqa: E402

#: The noodle dimension's world file: the temple's rooms are in it too.
WORLD_LDTK = WORLDS / "noodle.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/noodle_village/make_specs.py"

SQUARE = "noodle_village_square"
MARKET = "noodle_village_market"
CURRY = "noodle_village_curry_house"
ARENA = "noodle_village_kitchen_arena"
REST = "noodle_pilgrims_rest"
#: The villagers: their posts, their evenings and their beds (`npc_lives.ron`).
VILLAGE = Town(None, "noodle", "noodle")
LODGERS = ("penny_ricotta", "mac_aroni", "lin_guini", "colin_dur")
TERRACES = "noodle_durum_terraces"
STAIR = "noodle_temple_stair"
FLATS = "noodle_fizzy_flats"
SLOPES = "noodle_fizzuvius_slopes"
CALDERA = "noodle_fizzuvius_caldera"

#: The temple's first room and the zone of its door to the stair (authored
#: in the narthex, which is LDtk-owned).
NARTHEX = "noodly_narthex"
NARTHEX_DOOR = "noodly_narthex_to_stair"

#: The dimension's gate ring (ALDENTE, `data/gate_network.ron`).
RING_LABEL = "Brothlehem Gate"
RING_ZONE = "noodle_village_gate"
RING_TERMINAL = "noodle_village_gate_terminal"

BIOME = "noodly"
BG = "#15131F"
#: What stands behind each room out of doors: a recipe of `room_themes.json`.
BEHIND = {
    SQUARE: "brothlehem_rooftops", MARKET: "brothlehem_drying_market", TERRACES: "noodly_durum_terraces", STAIR: "noodly_pilgrim_overlook",
    FLATS: "fizzuvius_fizzy_flats", SLOPES: "fizzuvius_rock_candy_slopes", CALDERA: "fizzuvius_spring_overlook",
}
VILLAGE_MUSIC = "pastafarian"
WAY_MUSIC = "ai_dente"
ARENA_MUSIC = "allez_quison"
VOLCANO_MUSIC = "pasta_la_vista"
CRATER_MUSIC = "spaghetti_western"

#: The floor of the valley in the world: the walk line of the square, the
#: market, the flats and the foot of the terraces and of the slopes.
VALLEY = 2624
#: Each room: where it is in the world (its top left), and its size. The
#: temple's rooms are at y 0 to 1408 and x 70000 to 83000; the valley is
#: under them, west of them and under their west end.
ROOMS_AT = {
    TERRACES: ((64000, 1408), (1920, 1280)),
    STAIR: ((65920, 1024), (1920, 1024)),
    SQUARE: ((65920, 2048), (1920, 640)),
    MARKET: ((67840, 2048), (1920, 640)),
    CURRY: ((67840, 2880), (1024, 512)),
    ARENA: ((67840, 3520), (1360, 672)),
    REST: ((65920, 2880), (1360, 512)),
    FLATS: ((69760, 2112), (1920, 640)),
    SLOPES: ((71680, 1408), (1920, 1280)),
    CALDERA: ((73600, 1408), (1920, 1024)),
}


def local(rid, world_y):
    """`world_y` in the coordinates of the room `rid`."""
    return world_y - ROOMS_AT[rid][0][1]


def build(rid, entities, title, music, dangerous=False, extra="", zoom=None):
    at, size = ROOMS_AT[rid]
    return rid, room(rid, entities, at=at, size=size, biome=BIOME, music=music, bg=BG, title=title,
                     generator=GENERATOR, dangerous=dangerous, extra=extra, zoom=zoom, backdrop=BEHIND.get(rid))


def blurb(rid, text, x, y, w=620):
    """What the place is: a line under the title."""
    return sign(f"{rid}_blurb", x, y, text, w)


def ground(name, x0, x1, top, h):
    """Solid ground from `top` to the bottom of the room."""
    return solid(name, x0, top, x1 - x0, h - top)


def passage(rid, zone, name, x, floor, other, arrival, *, above=0, roof=0):
    """Open the shared height above the path. Keep rock beyond the next room."""
    top = max(above, roof, local(rid, ROOMS_AT[other][0][1]))
    if top > above:
        yield solid(f"{zone}_wall", x, above, WALL, top - above)
    yield entity("LoadingZone", x, top, WALL, floor - top, id=zone, name=name,
                 activation="EdgeExit", presentation="Continuous", target_room=other,
                 target_zone=arrival, bidirectional=True)


#: The soda pools: (room, x0, y0, x1, y1) of each, filled in `apply` (the
#: `Water` layer is painted after the rooms are made).
SODA = []
#: The broth: (room, x0, y0, x1, y1) of each paddy (clear water, harmless).
BROTH = []


def soda(rid, n, x0, y0, x1, y1):
    """A pool of soda: murky water (painted later), the sting of its acid, and
    the waves that show both. The acid draws nothing of its own."""
    SODA.append((rid, x0, y0, x1, y1))
    # The art's water line is 18 under the top of the cap (`noodle_liquid_loops.py`).
    cap, body = y0 - 18, y0 + 14
    return [
        entity("DamageVolume", x0, y0, x1 - x0, y1 - y0, name=f"{rid} soda acid {n}", damage=1.0, look="none"),
        *([prop(f"soda_body_{n}", "noodle_soda_body", x0, body, x1 - x0, y1 - body)] if y1 > body else []),
        prop(f"soda_waves_{n}", "noodle_soda_wave_cap", x0, cap, x1 - x0, 32),
    ]


def broth(rid, x0, y0, x1, y1):
    BROTH.append((rid, x0, y0, x1, y1))


def noodling(rid, n, x, y):
    """A noodling, the monster's lesser appendage: it floats, and its box
    foot is at `y`."""
    return entity("EnemySpawn", x - 20, y - 40, 40, 40, name=f"{rid}_npc_fsm_noodling_{n}", brain="combatant",
                  character_id="npc_fsm_noodling", respawn="OnRoomReenter")


def spaghetti(rid, n, x, floor):
    return entity("EnemySpawn", x - 17, floor - 56, 34, 56, name=f"{rid}_npc_spaghetti_event_{n}",
                  brain="medium_striker", character_id="npc_spaghetti_event", respawn="OnRoomReenter")


def parrot(rid, n, x, y):
    return entity("EnemySpawn", x - 38, y - 60, 76, 60, name=f"{rid}_stochastic_parrot_{n}", brain="sky_parrot",
                  character_id="stochastic_parrot", respawn="OnRoomReenter")


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x, floor - 58, 76, 58, name=name, reward=reward)


def raft(rid, n, x, y, w, sweep, speed):
    """A cork that drifts on the soda: a one-way platform that sweeps
    `sweep` px along and back."""
    return entity("MovingPlatform", x, y, w, 16, id=f"{rid}_cork_{n}", name=f"a cork {n}", sweep_dx=float(sweep),
                  speed=float(speed), one_way=True, visual="noodle_caldera_cork")


# ---------------------------------------------------------------- the village

#: The square: its street, and the roofs of its houses (x0, x1, ridge),
#: west to east. Each roof is 64 over the one before it and 80 from it.
SQUARE_FLOOR = local(SQUARE, VALLEY)
SQUARE_ROOFS = [("roof_cart", 880, 1000, 512), ("roof_baker", 1000, 1280, 448), ("roof_pilgrims_rest", 1360, 1640, 384),
                ("roof_bell_house", 1720, 1904, 320)]
#: The roads between the square and the market: the street and the roofs.
VILLAGE_HIGH = 320
SQUARE_DELIVERY_STEPS = [("delivery_crate", 1776, 1872, 512), ("delivery_awning", 1664, 1744, 448),
                        ("delivery_gallery", 1744, 1888, 384)]


def square():
    """BROTHLEHEM, THE GATE SQUARE. The ring stands at the west end, by the
    way out to the terraces. The houses' roofs step up east to the market's
    racks."""
    rid = SQUARE
    _, (w, h) = ROOMS_AT[rid]
    g = SQUARE_FLOOR
    ring = gates.ring(RING_LABEL, RING_ZONE, 128, g, "the gate")
    e = [
        ground("street", 0, w, g, h),
        *passage(rid, "square_west", "out to the durum terraces", 0, g, TERRACES, "terraces_east_low"),
        *passage(rid, "square_east_low", "along the street to the market", w - WALL, g, MARKET, "market_west_low", above=VILLAGE_HIGH + 16),
        *passage(rid, "square_east_high", "over the roofs to the racks", w - WALL, VILLAGE_HIGH, MARKET, "market_west_high"),
        start(rid, 560, g),
        *gates.as_ron(ring),
        *gates.as_ron(gates.terminal(RING_LABEL, RING_TERMINAL, 440, g)),
        entity("ShrineSpawn", 600, g - 80, 44, 80, id=f"{rid}_shrine", name="the shrine of the square"),
        resident("npc_richard_duckling", "noodle_village_duckling", 780, g),
        *[ledge(name, x0, y, x1 - x0) for name, x0, x1, y in (*SQUARE_ROOFS, *SQUARE_DELIVERY_STEPS)],
        piece("noodle_brothlehem_fixtures", 16, 228, px=1.25),
        sign("square_sign_ring", 272, g - 330, "ALDENTE: the gate of Brothlehem", 360),
        sign("square_sign_board", 676, g - 146, "WEST: Pilgrims' Way. EAST: Market and Mount Fizzuvius.", 560),
        sign("square_sign_mints", 676, g - 121, "NO MINTS ON THE MOUNTAIN.", 280),
        sign("square_sign_rest", 1500, g - 110, "THE PILGRIMS' REST: full (it is always full)", 380),
        door("square_rest_door", "into the Pilgrims' Rest", 1476, g, REST, "rest_door"),
        *VILLAGE.lives("penny_ricotta", 1420, g, 1580), *VILLAGE.lives("colin_dur", 1040, g, 700),
    ]
    return build(rid, e + [blurb(rid, "A town of pilgrims under the hill of the Noodly Temple. Everyone here came "
                                 "to see Him. Most of them stayed for lunch.", w // 2, 72)],
                 "BROTHLEHEM: THE GATE SQUARE", VILLAGE_MUSIC)


#: The market's drying racks: rails where the noodles hang to dry, a road
#: over the street (x0, x1, y), west to east.
RACKS = [("rack_west", 16, 400, VILLAGE_HIGH), ("rack_crate", 384, 480, 512), ("rack_low", 304, 464, 448),
         ("rack_spaghetti", 480, 800, 384), ("rack_linguine", 880, 1200, 320), ("rack_lasagne", 1280, 1600, 256),
         ("rack_east", 1680, 1904, 320), ("rack_east_crate", 1760, 1856, 512),
         ("rack_east_bench", 1664, 1776, 432)]
#: The posts of each rack, by left edge: open bays with no brace, so the
#: noodles hang clear and none stands before the curry house's door.
RACK_POSTS = {"rack_west": (16, 192, 384), "rack_low": (304, 448), "rack_spaghetti": (480, 624, 784),
              "rack_linguine": (880, 1024, 1184), "rack_lasagne": (1280, 1584), "rack_east": (1680, 1888),
              "rack_east_bench": (1664, 1760)}
#: The noodles that hang from each rack: (pasta, rail y, left edge of each).
HANKS = [("spaghetti", VILLAGE_HIGH, (44, 112, 216, 280)), ("spaghetti", 384, (508, 574, 662, 728)),
         ("linguine", 320, (908, 974, 1062, 1128)), ("lasagne", 256, (1308, 1372, 1464, 1528)),
         ("linguine", 320, (1724, 1812))]
CURRY_DOOR_X = 1360
#: Between two posts of the linguine rack.
ARENA_DOOR_X = 928


def market():
    """BROTHLEHEM, THE DRYING RACKS. Long racks of noodles drying in the
    steam; their rails are the high road. The curry house is a door off the
    street. The street goes on east, out of town, to the soda springs."""
    rid = MARKET
    _, (w, h) = ROOMS_AT[rid]
    g = local(rid, VALLEY)
    e = [
        ground("street", 0, w, g, h),
        *passage(rid, "market_west_low", "along the street to the square", 0, g, SQUARE, "square_east_low", above=VILLAGE_HIGH + 16),
        *passage(rid, "market_west_high", "over the racks to the roofs", 0, VILLAGE_HIGH, SQUARE, "square_east_high"),
        *passage(rid, "market_east", "out of town, to the soda springs", w - WALL, g, FLATS, "flats_west"),
        start(rid, 120, g),
        piece("noodle_market_curry_entrance", 1264, 382, px=4),
        *[piece("noodle_crate", x0 + (x1 - x0 - 96) // 2, y, px=4, name=name + "_art")
          for name, x0, x1, y in RACKS if "crate" in name],
        # The racks are cells; the noodles hang from their rails.
        *[piece(f"noodle_hank_{pasta}", x, y + 8, px=4, name=f"hank_{x}", **({"flip_x": True} if i % 2 else {}))
          for pasta, y, xs in HANKS for i, x in enumerate(xs)],
        *[ledge(name, x0, y, x1 - x0) for name, x0, x1, y in RACKS],
        door("market_curry_door", "into the curry house", CURRY_DOOR_X, g, CURRY, "curry_door"),
        sign("market_sign_curry", CURRY_DOOR_X + 24, g - 200, "THE CURRY HOUSE: M. Curry, prop. Radiantly hot.", 420),
        sign("market_sign_racks", 640, g - 120, "FRESH NOODLES. DRYING NOODLES. NOODLES OF UNCERTAIN AGE.", 520),
        sign("market_sign_out", 1760, g - 150, "TO THE SPRINGS. Bring a towel.", 260),
        chest("the racks' best", "currency:60", 1400, 256),
        # Dill sells for the pickle factory on market days.
        piece("dill_pickle_cart", 1050, g - 124),
        resident("npc_dill", "noodle_dill", 1228, g, present_when="not party.has player_dill"),
        entity("Prop", 1198, g - 72, 60, 72, kind="noodle_civic_public_notice_board",
               name="Dill's note", present_when="party.has player_dill"),
        entity("Switch", 1198, g - 72, 60, 72, id="noodle_dill_away", name="Dill's message",
               prop="Dill's note", prompt="Read the note", dialogue_id="noodle_dill_away",
               present_when="party.has player_dill"),
        *VILLAGE.lives("mac_aroni", 620, g, 760), *VILLAGE.lives("lin_guini", 1560, g, 1680),
        sign("market_sign_pickles", 1112, g - 150, "PARADISE LOST PICKLES", 200),
        # Chairman Quison's arena is behind the red arch, under the racks.
        piece("noodle_arena_entrance", ARENA_DOOR_X - 56, g - 224),
        door("market_arena_door", "into the Kitchen Arena", ARENA_DOOR_X, g, ARENA, "arena_door"),
        sign("market_sign_quison", ARENA_DOOR_X + 24, g - 296, "KITCHEN ARENA: CHAIRMAN QUISON PRESIDES", 420),
    ]
    return build(rid, e + [blurb(rid, "The market of Brothlehem, where the noodles hang to dry. Climbing on the "
                                 "racks is not allowed. The racks are the only way to the roofs.", w // 2, 72)],
                 "BROTHLEHEM: THE DRYING RACKS", VILLAGE_MUSIC,
                 extra=intgrid_ron(structure=[post(x, y, g) for name, _, _, y in RACKS for x in RACK_POSTS.get(name, ())]))


def curry_house():
    """Marie Curry's curry house. She cooks curry udon, and she knows what
    the soda of the volcano is: carbonic acid."""
    rid = CURRY
    _, (w, h) = ROOMS_AT[rid]
    g = 448
    e = [
        ground("floor", 0, w, g, h),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("curry_door", "out to the market", 40, g, MARKET, "market_curry_door"),
        start(rid, 150, g),
        ledge("counter", 520, g - 48, 240),
        ledge("spice_shelf", 800, g - 160, 192),
        ledge("spice_crate", 912, g - 48, 80),
        ledge("spice_steps", 800, g - 96, 112),
        piece("noodle_curry_house_fixtures", 16, 32, px=1.5),
        piece("noodle_curry_pot", 656, 212, px=1.5),
        piece("noodle_spice_jar_copper", 813, 152, px=1.5),
        piece("noodle_spice_jar_teal", 844, 152, px=1.5),
        piece("noodle_spice_jar_gold", 895, 152, px=1.5),
        piece("noodle_spice_jar_red", 943, 152, px=1.5),
        resident("npc_marie_curry", "noodle_village_curry", 440, g),
        sign("curry_sign_menu", 640, 96, "TODAY: curry udon. TOMORROW: udon curry.", 420),
        chest("the tip jar", "currency:25", 860, g - 160),
        entity("PickupSpawn", 623, g - 48 - 34 - 4, 34, 34, name="a bowl of curry udon", kind="health:2",
               respawn="Never", sprite="noodle_curry_udon_pickup"),
    ]
    return build(rid, e, "THE CURRY HOUSE", VILLAGE_MUSIC)


def pilgrims_rest():
    """The Pilgrims' Rest. Four people live in it, and each came for one night."""
    rid = REST
    _, (w, h) = ROOMS_AT[rid]
    g = 448
    e = [
        ground("floor", 0, w, g, h), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, g - 32), solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("rest_door", "out to the square", 72, g, SQUARE, "square_rest_door"), start(rid, 170, g),
        scaled("math_cafe_table", 420, g, 40), *[scaled("math_cafe_chair", x, g, 48) for x in (350, 490)], scaled("household_floor_lamp", 620, g, 90),
        ledge("loft_step", 640, g - 64, 80), ledge("loft_step_b", 560, g - 128, 80), ledge("loft", 240, g - 192, 304), scaled("art_costume_trunk", 300, g - 192, 52),
        *VILLAGE.beds(LODGERS, 760, g, 140), *VILLAGE.evenings(LODGERS, 330, g, 80),
        sign("rest_sign", 420, g - 130, "ONE NIGHT ONLY (ninth year)", 320), sign("rest_grace", 1020, g - 210, "BLESS THIS BOWL AND THE ONE AFTER IT", 420),
        chest("the offering plate, licked clean", "currency:45", 440, g - 192),
    ]
    return rid, room(rid, e, at=ROOMS_AT[rid][0], size=(w, h), biome=BIOME, music=VILLAGE_MUSIC, bg="#5C4430", title="THE PILGRIMS' REST", generator=GENERATOR, backdrop="interior_empty_plaster")


#: The arena's walks, as its hall is drawn
#: (`targets/props/noodle_kitchen_arena_props.py`).
ARENA_STEPS = [("step_west_1", 312, 392, 520), ("step_west_2", 368, 448, 448), ("step_west_3", 416, 496, 376),
               ("step_east_1", 1184, 1264, 520), ("step_east_2", 1128, 1208, 448), ("step_east_3", 1080, 1160, 376)]
ARENA_SEATS = [("npc_noodle_fe_lafel", "noodle_fe_lafel", 560, 73), ("npc_noodle_al_dente", "noodle_al_dente", 668, 70),
               ("npc_noodle_au_gratin", "noodle_au_gratin", 776, 66), ("npc_noodle_ti_ramisu", "noodle_ti_ramisu", 884, 68)]


#: The places of the rounds, as `rhai/kitchen_arena.rhai` has them: the pans,
#: the noodle posts, the middle of the cake, and where a free piece waits.
ARENA_PANS, ARENA_POSTS, ARENA_CAKE, ARENA_HOME = (480, 1010, 1130), (470, 1000), 1040, (700, 330)
ARENA_LAYERS = ("sponge", "cream", "cocoa")
ARENA_CARDS = ("carrot", "daikon", "eggplant", "leek", "red_onion", "bell_pepper", "cucumber", "napa_cabbage")


def arena_rounds(g):
    """What only one round of a contest shows. The story hides it all at first."""
    def free(kind, name):
        """A piece that the story puts where it wants, from ARENA_HOME."""
        _, _, w, h = body_box(f"noodle_arena_{kind}")
        return piece(f"noodle_arena_{kind}", ARENA_HOME[0] - w // 2, ARENA_HOME[1] - h // 2, name=name)

    def card(k, food):
        kind = f"noodle_ingredient_{food}"
        _, _, w, h = body_box(kind)
        scale = 54 / max(w, h)
        w, h = round(w * scale), round(h * scale)
        return prop(f"arena_card_{k}", kind, 664 - w // 2, 382 - h // 2, w, h)

    return [
        *[piece(f"noodle_arena_fritter_{look}", x - 34, g - 104, name=f"arena_fry_{n}_{look}")
          for n, x in enumerate(ARENA_PANS, 1) for look in ("raw", "gold", "burnt")],
        *[piece("noodle_arena_post", x - 22, g - 180, name=f"arena_post_{n}") for n, x in enumerate(ARENA_POSTS, 1)],
        *[piece(f"noodle_arena_strands_{n}", ARENA_POSTS[0], g - 126, name=f"arena_strands_{n}") for n in range(1, 7)],
        free("skein", "arena_skein"),
        free("bowl", "arena_bowl_held"),
        *[free("cheese_wheel", f"arena_wheel_{n}") for n in (1, 2)],
        *[free("gold_leaf", f"arena_leaf_{n}") for n in range(1, 9)],
        *[free("soot", f"arena_soot_{n}") for n in range(1, 4)],
        piece("noodle_arena_cake_stand", ARENA_CAKE - 70, g - 30, name="arena_stand"),
        piece("noodle_arena_rail", ARENA_CAKE - 190, 350, name="arena_rail"),
        *[piece(f"noodle_arena_layer_{ARENA_LAYERS[n % 3]}", ARENA_CAKE - 58, 364, name=f"arena_layer_{n + 1}") for n in range(8)],
        piece("noodle_arena_order_board", 620, 324, name="arena_order"),
        *[card(k, food) for k, food in enumerate(ARENA_CARDS)],
    ]


def kitchen_arena():
    """THE KITCHEN ARENA. Chairman Quison on his dais, the four metal cooks on
    the gallery, and the floor where a contest is cooked. The parts with a
    `name` move as the contest goes (`rhai/kitchen_arena.rhai`)."""
    rid = ARENA
    _, (w, h) = ROOMS_AT[rid]
    g, deck = 592, 304
    mark = lambda name, x, y: entity("DebugLabel", x - 16, y, 32, 16, name=name, text="", category="Custom")

    def furniture(kind, x, foot, tall):
        """A thing of the pantry set, `tall` high, with its foot at `foot`."""
        _, _, bw, bh = body_box(kind)
        return prop(f"arena_{kind}", kind, x, foot - tall, round(bw * tall / bh), tall)

    e = [
        ground("floor", 0, w, g, h),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, g - 32),
        solid("east_wall", w - WALL, 32, WALL, g - 32),
        door("arena_door", "out to the market", 40, g, MARKET, "market_arena_door"),
        start(rid, 300, g),
        ledge("gallery", 496, deck, 584),
        *[ledge(name, x0, y, x1 - x0) for name, x0, x1, y in ARENA_STEPS],
        solid("dais", 128, g - 48, 160, 48),
        piece("noodle_arena_hall", 16, 32, name="arena_hall"),
        furniture("noodle_restaurant_menu_board", 1190, 330, 116),
        furniture("noodle_restaurant_refrigerator", 1254, g, 124),
        furniture("noodle_restaurant_produce_crate_full", 1196, g, 40),
        piece("noodle_arena_timer", 320, 72, name="arena_timer"),
        piece("noodle_arena_timer_box", 300, 40, name="arena_timer_box"),
        piece("noodle_arena_stove", 700, g - 156, name="arena_stove"),
        piece("noodle_arena_dial", 860, g - 158, name="arena_dial"),
        piece("noodle_arena_needle", 868, g - 150, name="arena_needle"),
        piece("noodle_arena_marker_cook", 356, 334, name="arena_marker_cook"),
        piece("noodle_arena_marker_rival", 430, 334, name="arena_marker_rival"),
        piece("noodle_arena_bowl", 764, g - 196, name="arena_bowl_ready"),
        *[piece("noodle_arena_lamp", x + 26, 204, name=f"arena_lamp_{n}") for n, (_, _, x, _) in enumerate(ARENA_SEATS, 1)],
        *[piece("noodle_arena_bowl", x + 20, deck - 42, name=f"arena_bowl_{n}") for n, (_, _, x, _) in enumerate(ARENA_SEATS, 1)],
        *[mark(f"arena_seat_{n}", x, deck - 16) for n, (_, _, x, _) in enumerate(ARENA_SEATS, 1)],
        mark("arena_counter", 988, deck - 16),
        resident("npc_quison", "noodle_quison", 208, g - 48, h=98),
        *[resident(who, talk, x, deck, h=tall) for who, talk, x, tall in ARENA_SEATS],
        *arena_rounds(g),
        sign("arena_sign", 680, 78, "TODAY'S SECRET INGREDIENT: NOODLES.", 560),
    ]
    # The whole of the contest is in one view.
    return build(rid, e, "THE KITCHEN ARENA", ARENA_MUSIC, zoom=2.0)


# ------------------------------------------------------- the Pilgrims' Way

#: The terraces: the low field climbs west from the square in steps of 64
#: (x0, x1, top); the high field (one-way ledges) climbs back east to the
#: threshing floor, level with the foot of the stair.
TERRACES_LOW = [(1536, 1920, 1216), (1152, 1536, 1152), (768, 1152, 1088), (384, 768, 1024), (0, 384, 960)]
TERRACES_HIGH_EDGE = 256
TERRACES_LIFT_LEFT, TERRACES_LIFT_BOTTOM, TERRACES_LIFT_DOCK = 864, 1072, 640
TERRACES_LIFT_TOP = TERRACES_LIFT_DOCK - 32
#: The fields of the low field that hold a paddy of broth.
PADDY_FIELDS = (1, 3)


def terraces():
    """THE DURUM TERRACES. Durum wheat, the wheat of pasta, on terraces up
    the temple's hill; paddies of broth water the low field. The low field
    climbs west from the square; the high field climbs back east to the
    threshing floor and the way up to the stair."""
    rid = TERRACES
    _, (w, h) = ROOMS_AT[rid]
    low = local(rid, VALLEY)
    e = []
    for n, (x0, x1, top) in enumerate(TERRACES_LOW):
        if n in PADDY_FIELDS:
            # A paddy of broth: a shallow pit in the middle of the field.
            p0, p1 = x0 + 96, x1 - 96
            e += [ground(f"field_{n}_west", x0, p0, top, h), ground(f"paddy_{n}_bed", p0, p1, top + 64, h),
                  ground(f"field_{n}_east", p1, x1, top, h)]
            broth(rid, p0, top + 16, p1, top + 64)
        else:
            e.append(ground(f"field_{n}", x0, x1, top, h))
    # The high field: lasagne terraces, each 64 over the one before it.
    # Each stands on posts down to the terrace or the field under it.
    for n in range(11):
        e.append(ledge(f"terrace_{n}", 32 + 160 * n, 896 - 64 * n, 192))
        e.append(supports(32 + 160 * n, 880 - 64 * n, 192, h - 880 + 64 * n, rails=False))
    e += [
        solid("threshing_floor", 1792, TERRACES_HIGH_EDGE, w - 1792, 32),
        entity("MovingPlatform", TERRACES_LIFT_LEFT, TERRACES_LIFT_BOTTOM, 96, 16,
               id=f"{rid}_grain_lift", name="the grain lift", visual="noodle_terraces_grain_car",
               lift_dy=float(TERRACES_LIFT_TOP - TERRACES_LIFT_BOTTOM), speed=145.0, one_way=True),
        piece("noodle_grain_lift_gantry", 840, 544),
        piece("noodle_grain_lift_sign", 832, 1003),
        piece("noodle_threshing_shed", 1712, 130),
        *[piece("noodle_semolina_jar", x, 222, name=f"a jar of semolina {n + 1}") for n, x in enumerate((1756, 1778))],
        *[piece("noodle_paddy_post", x, TERRACES_LOW[n][2] + 6, name=f"paddy_{n}_post_{side}")
          for n in PADDY_FIELDS
          for side, x in (("west", TERRACES_LOW[n][0] + 79), ("east", TERRACES_LOW[n][1] - 96))],
        *[breakable_prop(f"terraces_wheat_{x}", "noodle_durum_wheat_patch", x, floor, 48, 46,
                         respawn="OnRoomReload")
          for x, floor in ((176, 960), (224, 960), (272, 960), (404, 1024), (701, 1024),
                           (1172, 1152), (1469, 1152), (1596, 1216), (1644, 1216))],
        solid("west_wall", 0, 0, WALL, TERRACES_LOW[-1][2]),
        *passage(rid, "terraces_east_low", "down to Brothlehem", w - WALL, low, SQUARE, "square_west", above=TERRACES_HIGH_EDGE + 32),
        *passage(rid, "terraces_east_high", "up to the temple stair", w - WALL, TERRACES_HIGH_EDGE, STAIR, "stair_west"),
        start(rid, 1800, low),
        sign("terraces_sign_paddy", 1344, 1040, "BROTH PADDIES. Wade if you must. Do not drink the irrigation.", 520),
        sign("terraces_sign_wheat", 560, 920, "DURUM WHEAT: hard, like the temple's doors", 420),
        sign("terraces_sign_mill", 1600, 150, "THE THRESHING FLOOR. The semolina mill is closed for prayer.", 440),
        chest("a gleaner's sack", "currency:40", 1810, TERRACES_HIGH_EDGE),
        noodling(rid, 1, 764, TERRACES_LIFT_DOCK),
        noodling(rid, 2, 1400, 560),
    ]
    return build(rid, e + [blurb(rid, "The fields of the temple's hill. Pasta begins as wheat; the pilgrims "
                                 "begin as tourists.", w // 2, 72)],
                 "THE PILGRIMS' WAY: THE DURUM TERRACES", WAY_MUSIC, dangerous=True)


#: The stair: its foot (level with the threshing floor), the steps of the
#: great stair (each 64 up and 128 along), and the landing at the door.
STAIR_FOOT = local(STAIR, ROOMS_AT[TERRACES][0][1] + TERRACES_HIGH_EDGE)
STAIR_X0, STAIR_RUN, STAIR_RISE, STAIR_STEPS = 480, 128, 64, 6
STAIR_DOOR_X = 1720
STAIR_REST_LEFT, STAIR_REST_RIGHT, STAIR_REST_TOP = 544, 784, 384
STAIR_OVERLOOK = [("overlook_foot", 208, 352, 576), ("overlook_low", 320, 464, 512),
                  ("overlook_mid", 432, 576, 448),
                  ("overlook_rest", STAIR_REST_LEFT, STAIR_REST_RIGHT, STAIR_REST_TOP),
                  ("overlook_return", 752, 960, 320)]


def stair():
    """The last stair to the temple, with a route through an overlook."""
    rid = STAIR
    _, (w, h) = ROOMS_AT[rid]
    foot = STAIR_FOOT
    landing = foot - STAIR_RISE * STAIR_STEPS
    e = [ground("foot", 0, STAIR_X0, foot, h)]
    for n in range(STAIR_STEPS):
        x0 = STAIR_X0 + STAIR_RUN * n
        e.append(ground(f"step_{n}", x0, x0 + STAIR_RUN, foot - STAIR_RISE * (n + 1), h))
    landing_x = STAIR_X0 + STAIR_RUN * STAIR_STEPS
    e += [
        ground("landing", landing_x, w, landing, h),
        solid("east_wall", w - WALL, 0, WALL, landing),
        *passage(rid, "stair_west", "down to the terraces", 0, foot, TERRACES, "terraces_east_high"),
        door("noodle_temple_stair_door", "into the Noodly Temple", STAIR_DOOR_X, landing, NARTHEX, NARTHEX_DOOR),
        start(rid, 200, foot),
        *[ledge(name, left, top, right - left) for name, left, right, top in STAIR_OVERLOOK],
        supports(74, 90, 1830, 550),
        chest("a pilgrim's offering", "currency:30", STAIR_REST_LEFT + 80, STAIR_REST_TOP),
        sign("stair_sign_door", STAIR_DOOR_X - 60, landing - 170, "THE NOODLY TEMPLE. Colanders may be worn.", 400),
        parrot(rid, 1, 1100, 260),
    ]
    return build(rid, e + [blurb(rid, "The last of the hill, and the door of the temple of the Flying Spaghetti "
                                 "Monster. The pilgrims climb it on their knees; you may walk.", w // 2, 72)],
                 "THE PILGRIMS' WAY: THE TEMPLE STAIR", WAY_MUSIC, dangerous=True)


# ------------------------------------------------------- Mount Fizzuvius

FLATS_FLOOR = local(FLATS, VALLEY)
#: The springs: pits in the floor of the flats (x0, x1), each full of soda
#: from 16 under the floor to its bed.
SPRINGS = [(560, 720), (1000, 1200), (1400, 1520)]
SPRING_BED = FLATS_FLOOR + 96
FLATS_WALK = [("walk_step", 800, 928, 448), ("walk_west", 912, 1056, 384), ("walk_middle", 1104, 1264, 384),
              ("walk_turn", 1280, 1424, 416), ("walk_east", 1472, 1616, 416)]


def flats():
    """THE FIZZY FLATS. The foot of Mount Fizzuvius, where the soda comes
    up through the ground in springs. A rock-candy stone stands in the
    widest spring. The hermit lives by the first."""
    rid = FLATS
    _, (w, h) = ROOMS_AT[rid]
    g = FLATS_FLOOR
    e, x = [], 0
    for n, (x0, x1) in enumerate(SPRINGS):
        e.append(ground(f"crust_{n}", x, x0, g, h))
        e.append(ground(f"spring_{n}_bed", x0, x1, SPRING_BED, h))
        e += soda(rid, n, x0, g + 16, x1, SPRING_BED)
        x = x1
    e += [
        ground(f"crust_{len(SPRINGS)}", x, w, g, h),
        solid("candy_stone", 1084, g, 32, SPRING_BED - g),
        *passage(rid, "flats_west", "back to Brothlehem", 0, g, MARKET, "market_east"),
        *passage(rid, "flats_east", "up the mountain", w - WALL, g, SLOPES, "slopes_west"),
        start(rid, 120, g),
        *[ledge(name, left, top, right - left) for name, left, right, top in FLATS_WALK],
        piece("noodle_fizzy_flats_fixtures", 16, 288, px=1.25),
        supports(800, 368, 816, 144),  # the sampling walk's decks
        resident("npc_weird_hermit", "noodle_fizzy_hermit", 330, g),
        sign("flats_sign_hermit", 330, g - 150, "HERMITAGE. No mints. No visitors. (One visitor.)", 420),
        sign("flats_sign_spring", 640, g - 110, "SODA SPRING. FIZZY. Do not drink, do not swim, do not add mints.", 520),
        noodling(rid, 1, 1168, 384),
        noodling(rid, 2, 1650, g),
    ]
    return build(rid, e + [blurb(rid, "The foot of Mount Fizzuvius. The ground is a crust of sugar, and under it the "
                                 "mountain is carbonated.", w // 2, 72)],
                 "MOUNT FIZZUVIUS: THE FIZZY FLATS", VOLCANO_MUSIC, dangerous=True)


#: The slopes: shelves of rock candy east and up (x0, x1, top), with a
#: channel of soda between two pairs of them (x0, x1, surface, bed).
SLOPE_SHELVES = [(0, 320, 1216), (320, 576, 1152), (704, 960, 1088), (960, 1216, 1024), (1344, 1600, 960),
                 (1600, 1760, 896), (1760, 1920, 832)]
SLOPE_CHANNELS = [(576, 704, 1168, 1248), (1216, 1344, 1040, 1120)]
#: The two joins to the caldera: the rim and the soda tube.
RIM = 320
TUBE = 832
#: The upper slope: rock candy outcrops (x0, y), each 160 wide: west from
#: the tube's shelf, then east up to the rim.
SLOPE_OUTCROPS = [(1600, 768), (1408, 704), (1216, 640), (1024, 576), (1216, 512), (1408, 448), (1600, 384)]
SLOPE_LANDINGS = [(768, 912, 704), (912, 1040, 640)]
SLOPE_STEPS = ((752, 1024), (800, 960), (752, 896), (800, 832), (752, 768))


#: The shelves of rock candy that are 160 wide.
CANDY_ROCKS = "abc"


def candy_rocks(name, places, width=160):
    """The rock under each walk (x, y) of `places`. Neighbours are different
    rocks, and a rock that comes again is turned round."""
    looks = [f"noodle_candy_rock_160_{look}" for look in CANDY_ROCKS] if width == 160 else [f"noodle_candy_rock_{width}"]
    out = []
    for n, (x, y) in enumerate(places):
        turned = {"flip_x": True} if n // len(looks) % 2 else {}
        out.append(piece(looks[n % len(looks)], x, y, name=f"{name}_{n}", **turned))
    return out


def soda_fizz(name, x0, x1, surface):
    """The fizz over soda from x0 to x1: one length of art that repeats."""
    _, by, _, bh = body_box("noodle_soda_fizz")
    px = pixels_per_unit("noodle_soda_fizz")
    return prop(name, "noodle_soda_fizz", x0, surface - 29 + by / px, x1 - x0, bh / px)


def slopes():
    """THE SLOPES OF FIZZUVIUS. The flank of the volcano: shelves of rock
    candy, and the soda that runs down between them in channels. The low
    road leads to the soda tube. Rock candy steps from the first dry shelf
    lead to the thermos ledge. The climbs join there."""
    rid = SLOPES
    _, (w, h) = ROOMS_AT[rid]
    e = [ground(f"shelf_{n}", x0, x1, top, h) for n, (x0, x1, top) in enumerate(SLOPE_SHELVES)]
    for n, (x0, x1, surface, bed) in enumerate(SLOPE_CHANNELS):
        e += [ground(f"channel_{n}_bed", x0, x1, bed, h), *soda(rid, n, x0, surface, x1, bed)]
    e += [ledge(f"outcrop_{n}", x, y, 160) for n, (x, y) in enumerate(SLOPE_OUTCROPS)]
    e += [ledge(f"slope_landing_{n}", x0, top, x1 - x0) for n, (x0, x1, top) in enumerate(SLOPE_LANDINGS)]
    e += [
        solid("rim_shelf", 1760, RIM, w - 1760, 32),
        *passage(rid, "slopes_west", "down to the springs", 0, SLOPE_SHELVES[0][2], FLATS, "flats_east"),
        *passage(rid, "slopes_east_tube", "into the soda tube", w - WALL, TUBE, CALDERA, "caldera_west_tube", above=RIM + 32, roof=TUBE - 96),
        *passage(rid, "slopes_east_rim", "over the rim", w - WALL, RIM, CALDERA, "caldera_west_rim"),
        start(rid, 120, SLOPE_SHELVES[0][2]),
        *candy_rocks("outcrop_rock", SLOPE_OUTCROPS),
        piece("noodle_candy_rock_144", 768, 704),
        piece("noodle_candy_rock_128", 912, 640),
        *[line for n, (x0, x1, surface, _) in enumerate(SLOPE_CHANNELS)
          for line in (soda_fizz(f"channel_{n}_fizz", x0, x1, surface),
                       piece("noodle_soda_bank", x0 - 14, surface - 16, name=f"channel_{n}_bank_low"),
                       piece("noodle_soda_bank", x1, surface - 80, name=f"channel_{n}_bank_high"))],
        piece("noodle_slopes_trail_sign", 336, 1056),
        piece("noodle_slopes_ledge_sign", 838, 440),
        piece("noodle_rim_arch", 1836, RIM - 100),
        piece("noodle_tube_arch", 1836, TUBE - 100),
        *[ledge(f"slope_step_{i}", x, y, 96) for i, (x, y) in enumerate(SLOPE_STEPS)],
        *[piece("noodle_fizzuvius_slope_step", x, y, px=1.25) for x, y in SLOPE_STEPS],
        sign("slopes_sign_danger", 452, 1064, "DANGER: CARBONATED", 224),
        sign("slopes_sign_mint", 1104, 448, "FIZZUVIUS has slept for a thousand years. Someone took the mint out.", 560),
        chest("a pilgrim's lost thermos", "health:2", 1044, 576),
        spaghetti(rid, 1, 1080, 1024),
        spaghetti(rid, 2, 1480, 960),
        parrot(rid, 1, 1452, 420),
    ]
    return build(rid, e + [blurb(rid, "The flank of the soda volcano. The rock is rock candy; the streams are not "
                                 "water.", w // 2, 72)],
                 "MOUNT FIZZUVIUS: THE SLOPES", VOLCANO_MUSIC, dangerous=True)


#: The caldera: the west rim, the shore at the tube, the lake of soda
#: (x0, x1, surface, bed), the east shore, the east rim and the crust over
#: the lake (x0, y), each 160 wide.
LAKE = (400, 1520, TUBE + 16, 992)
EAST_RIM_X0 = 1680
CRUST = [(408, 320), (656, 352), (904, 320), (1152, 352), (1400, 320)]
CORK_STOPS = [(688, 752, 800), (1040, 1104, 784)]
#: The bubble lift stands between the last crust and the east rim, so that
#: it rises through nothing.
LIFT_X = 1568
LIFT_CREST = RIM - 64


def caldera():
    """THE CALDERA OF FIZZUVIUS. A lake of soda in the crater. Corks drift
    on it; a bubble lift on the east shore rises when it is stood on; the
    rim path goes back over the lake on the crust. The Mint is on the east
    rim."""
    rid = CALDERA
    _, (w, h) = ROOMS_AT[rid]
    x0, x1, surface, bed = LAKE
    e = [
        ground("west_shore", 0, x0, TUBE, h),
        ground("lake_bed", x0, x1, bed, h),
        *soda(rid, 0, x0, surface, x1, bed),
        ground("east_shore", x1, w, TUBE, h),
        solid("west_rim", 0, RIM, 320, 32),
        ledge("east_rim", EAST_RIM_X0, RIM, w - WALL - EAST_RIM_X0),
        *[ledge(f"crust_{n}", x, y, 160) for n, (x, y) in enumerate(CRUST)],
        *[ledge(f"cork_stop_{n}", left, top, right - left) for n, (left, right, top) in enumerate(CORK_STOPS)],
        solid("east_wall", w - WALL, 0, WALL, TUBE),
        *passage(rid, "caldera_west_rim", "back over the rim", 0, RIM, SLOPES, "slopes_east_rim"),
        *passage(rid, "caldera_west_tube", "back through the soda tube", 0, TUBE, SLOPES, "slopes_east_tube", above=RIM + 32, roof=TUBE - 96),
        start(rid, 160, TUBE),
        *candy_rocks("crust_rock", CRUST),
        *candy_rocks("cork_stop_rock", [(left, top) for left, _, top in CORK_STOPS], width=64),
        piece("noodle_candy_rock_224", EAST_RIM_X0, RIM),
        soda_fizz("lake_fizz", x0, x1, surface),
        piece("noodle_soda_bank", x0 - 14, TUBE, name="lake_bank_west"),
        piece("noodle_soda_bank", x1, TUBE, name="lake_bank_east", flip_x=True),
        piece("noodle_bubble_lift_shaft", 1550, 252),
        piece("noodle_caldera_lake_sign", 100, 722),
        piece("noodle_caldera_lift_sign", 1510, 704),
        piece("noodle_caldera_mint_sign", 1624, 179),
        piece("noodle_mint_vent", 1722, 232),
        # The far ends of the slopes' two arches.
        piece("noodle_rim_arch", 12, RIM - 100, flip_x=True),
        piece("noodle_tube_arch", 12, TUBE - 100, flip_x=True),
        raft(rid, 1, 440, surface - 24, 96, 200, 60),
        raft(rid, 2, 760, surface - 24, 96, 240, 75),
        raft(rid, 3, 1120, surface - 24, 96, 240, 90),
        # The lift goes above the rim before it goes down. Step off onto the rim.
        entity("MovingPlatform", LIFT_X, TUBE - 16, 96, 16, id=f"{rid}_bubble_lift", name="the bubble lift",
               lift_dy=float(LIFT_CREST - (TUBE - 16)), speed=150.0, one_way=True, visual="noodle_caldera_bubble_car"),
        sign("caldera_sign_lake", 240, 728, "CORKS FLOAT. YOU DO NOT.", 272),
        sign("caldera_sign_lift", 1700, 710, "BUBBLE LIFT. Stand still and think fizzy thoughts.", 372),
        sign("caldera_sign_mint", 1760, 186, "THE MINT PLUGGED THIS VENT.", 264),
        sign("caldera_sign_vent", 1760, 211, "DO NOT PUT IT BACK.", 264),
        chest("the Mint of Fizzuvius", "currency:250", 1780, RIM),
        noodling(rid, 1, 768, 655),
        noodling(rid, 2, 1472, 680),
        parrot(rid, 1, 960, 260),
    ]
    return build(rid, e + [blurb(rid, "The crater of the soda volcano: a lake of soda, still fizzing from the last "
                                 "eruption. Mind the corks.", w // 2, 72)],
                 "MOUNT FIZZUVIUS: THE CALDERA", CRATER_MUSIC, dangerous=True)


ROOMS = (square, market, pilgrims_rest, curry_house, kitchen_arena, terraces, stair, flats, slopes, caldera)


def main(argv):
    made = []
    SODA.clear()
    BROTH.clear()
    for make in ROOMS:
        rid, text = make()
        path = SPEC_OUT / f"{rid}.ron"
        path.write_text(text)
        made.append(path)
        print(path)
    if "--apply" not in argv:
        return 0
    keep = "--relayout" not in argv
    if code := make_rooms(WORLD_LDTK, made, keep_position=keep, overwrite_hand_edits="--overwrite-hand-edits" in argv):
        return code
    # The liquids: soda is murky (2), broth is clear (1).
    for value, pools in ((2, SODA), (1, BROTH)):
        for rid, x0, y0, x1, y1 in pools:
            if code := paint(WORLD_LDTK, rid, "Water", value, x0, y0, x1 - x0, y1 - y0):
                return code
    code, _ = run("validate", str(WORLD_LDTK))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
