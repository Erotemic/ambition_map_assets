"""Place the railway approach and the first blocks of the Western capital."""

import brine_mills
import capital_home
import capital_people
import gates
import high_belt
import high_country
import rail_belt

from district_kit import WALL, door, edge, entity, ledge, prop, resident, room, sign, solid, start, supports

TERMINUS = "frontier_capital_terminus"
MARKET = "frontier_capital_market"
SALVAGE = "frontier_capital_salvage"
WORKSHOP = capital_home.ROOM
WATERWORKS = "frontier_capital_waterworks"
CIVIC = "frontier_capital_civic"
LOCKUP = "frontier_capital_lockup"
COPPER_WARD = "frontier_capital_copper_ward"
HEIGHTS = "frontier_capital_heights"

FLOOR = 640
WALK = 448
TERMINUS_W, MARKET_W, SALVAGE_W = 2816, 3072, 2304
WATERWORKS_W, CIVIC_W, COPPER_W = 2112, 1984, 4096
CITY_X = rail_belt.POSITIONS[rail_belt.CAPITAL][0]
ROOMS = {
    TERMINUS: ((CITY_X, -1536), (TERMINUS_W, 768)),
    MARKET: ((CITY_X + TERMINUS_W, -1536), (MARKET_W, 768)),
    SALVAGE: ((27360, -1536), (SALVAGE_W, 768)),
    WATERWORKS: ((29664, -1536), (WATERWORKS_W, 768)),
    LOCKUP: ((31776, -3008), (1200, 768)),
    CIVIC: ((31776, -1536), (CIVIC_W, 768)),
    COPPER_WARD: ((rail_belt.POSITIONS[rail_belt.COPPER][0], -1536), (COPPER_W, 768)),
    HEIGHTS: ((31776, -2176), (1984, 640)),
    WORKSHOP: ((25600, -1696 - capital_home.SIZE[1]), capital_home.SIZE),
}


def exterior(rid, west, east=None):
    _, (w, h) = ROOMS[rid]
    entities = [
        solid("ground", 0, FLOOR, w, h - FLOOR),
        start(rid, 104, FLOOR),
    ]
    if west:
        entities.append(edge(f"{rid}_west", west[0], 0, FLOOR, *west[1:]))
    else:
        entities.append(solid("west_wall", 0, 0, WALL, FLOOR))

    if east:
        entities.append(edge(f"{rid}_east", east[0], w - WALL, FLOOR, *east[1:]))
    else:
        entities.append(solid("east_wall", w - WALL, 0, WALL, FLOOR))
    return entities


def steps(name, points, *, scene_art=False):
    if scene_art:
        return [
            entity("MovingPlatform", x, y, w, 4, id=f"{name}_{i + 1}", name=f"{name}_{i + 1}",
                   speed=0.0, one_way=True, visual="none")
            for i, (x, y, w) in enumerate(points)
        ]
    return [ledge(f"{name}_{i + 1}", x, y, w) for i, (x, y, w) in enumerate(points)]


def fixture(kind, x, floor, w, h, *, name=None):
    return prop(name or kind, f"frontier_capital_{kind}", x, floor - h, w, h)


def mark(name, x, floor=FLOOR):
    """A place on the floor that a routine or a scene names."""
    return entity("DebugLabel", x, floor - 24, 1, 1, name=name, text="")


def threshold(zone, name, center, to_room, to_zone, floor=FLOOR):
    return entity("LoadingZone", center - 38, floor - 104, 76, 104,
                  id=zone, name=name, activation="Door", presentation="SceneArt",
                  target_room=to_room, target_zone=to_zone, bidirectional=True)


def terminus():
    return [
        fixture("depot", 200, FLOOR, 1472, 470),
        fixture("station_walk", 480, FLOOR, 1568, 192),
        fixture("signal", 1680, FLOOR, 112, 296),
        prop("station_east_walk", "frontier_belt_walk_span", 2048, WALK, 768, 192),
        fixture("station_awning", 2048, FLOOR, 768, 308),
        *exterior(TERMINUS, ("to the high country", high_country.RID, "high_country_east"), ("to Terrace Market", MARKET, f"{MARKET}_west")),
        *rail_belt.stairs("capital_terminus_stairs", "down to the railway platform", 432, FLOOR,
                           rail_belt.CAPITAL, "frontier_capital_platform_stairs"),
        *steps("station_platform_steps", [(480, 576, 136), (608, 512, 152),
                                          (752, WALK, TERMINUS_W - 752)], scene_art=True),
        edge(f"{TERMINUS}_gallery_east", "over the market", TERMINUS_W - WALL, WALK,
             MARKET, f"{MARKET}_gallery_west", h=84),
        resident("npc_capital_dispatcher", "capital_dispatcher", 910, FLOOR, brain="walks_to_town", w=36, h=66),
        mark("terminus_nell", 910),
        mark("terminus_nell_board", 1090),
        sign("capital_train_notice", 1540, FLOOR - 104, "PASSENGERS  →  TERRACE MARKET", 300),
    ]


def market():
    return [
        fixture("market_block", 0, FLOOR, 1184, 460),
        fixture("shop_front", 1352, FLOOR, 640, 320),
        fixture("shop_doors", 1616, FLOOR, 112, 117),
        fixture("bread_stall", 522, FLOOR, 178, 152),
        fixture("market_block", 1888, FLOOR, 1184, 460, name="upper_market_buildings"),
        *exterior(MARKET, ("to the passenger terminus", TERMINUS, f"{TERMINUS}_east"),
                  ("to the salvage yard", SALVAGE, f"{SALVAGE}_west")),
        edge(f"{MARKET}_gallery_west", "over the passenger terminus", 0, WALK,
             TERMINUS, f"{TERMINUS}_gallery_east", h=84),
        *steps("market_platform_steps", [(0, WALK, 1168), (1152, 512, 144), (1290, 576, 146)]),
        threshold("capital_market_shop", "into Oiler’s workshop", 1672, WORKSHOP, "capital_shop_market"),
        *rail_belt.stairs("capital_market_lower_wards", "down to the Lower Wards", 2584, FLOOR, "frontier_capital_lower_wards", "lower_wards_market"),
        sign("capital_market_lower_wards_sign", 2584, FLOOR - 150, "LOWER WARDS  ↓", 240),
        resident("npc_capital_vendor", "capital_vendor", 632, FLOOR, brain="walks_to_town", w=32, h=62),
        mark("market_rima", 632),
        mark("market_rima_oven", 545),
        mark("market_rima_counter", 724),
        resident("npc_galwah", "capital_galwah", 970, WALK, w=32, h=65),
        entity("DebugLabel", 970, WALK - 24, 1, 1, name="market_galwah", text=""),
        resident("npc_capital_doctor", "capital_doctor", 2300, FLOOR, w=36, h=65, present_when="not world.flag_set west_doctor_out"),
        # Everybody copies the declaration.
        *(prop(f"declaration_{x}", "frontier_declaration", x, y, 64, 52, present_when="world.flag_set west_galwah_shot")
          for x, y in ((452, FLOOR - 118), (1236, FLOOR - 124), (2020, FLOOR - 118))),
    ]


def salvage():
    return [
        fixture("crane", 172, FLOOR, 768, 400),
        fixture("railcar", 1210, FLOOR, 608, 196, name="retired_passenger_car"),
        fixture("loading_bay", 255, FLOOR, 210, 150),
        fixture("yard_shed", 1680, FLOOR, 624, 328),
        prop("coal_supply_wagon", "frontier_ore_car", 1720, FLOOR - 153, 474, 153),
        *exterior(SALVAGE, ("back to Terrace Market", MARKET, f"{MARKET}_east"),
                  ("to the waterworks", WATERWORKS, f"{WATERWORKS}_west")),
        *steps("salvage_gantry", [(384, 576, 120), (496, 512, 144), (630, 448, 308),
                                  (932, 512, 148), (1070, 576, 148), (1220, 512, 112), (1320, 464, 356)]),
        supports(372, WALK - 16, 1312, FLOOR - WALK + 16, rails=False),
        prop("salvage_east_catwalk", "frontier_belt_walk_span", SALVAGE_W - 768, WALK, 768, 192),
        *steps("salvage_east_catwalk", [(SALVAGE_W - 768, WALK, 768)], scene_art=True),
        edge(f"{SALVAGE}_upper_east", "east along the promenade", SALVAGE_W - WALL, WALK,
             WATERWORKS, f"{WATERWORKS}_upper_west"),
        threshold("capital_salvage_shop", "into the workshop loading bay", 360, WORKSHOP, "capital_shop_salvage"),
        *rail_belt.stairs("capital_salvage_east_ward", "up to the East Ward", 2144, FLOOR, "frontier_capital_east_ward", "east_ward_salvage"),
        resident("npc_capital_salvager", "capital_salvager", 1060, FLOOR, brain="walks_to_town", w=36, h=68),
        mark("yard_merritt", 1060),
        mark("yard_merritt_rack", 1120),
        mark("yard_merritt_car", 1240),
        resident("npc_coal_bear", "frontier_coal_bear", 1848, FLOOR, w=54, h=95,
                 present_when="not world.flag_set west_bear_away"),
        # The warrant (`cutscenes/west.ron`): the sheriff, her two witnesses,
        # and where Fia stands.
        *(resident(who, says, x, FLOOR, w=w, h=h,
                   present_when="world.flag_set west_witnesses_agreed and not world.flag_set west_bear_in_custody")
          for who, says, x, w, h in (("npc_frontier_sheriff", "capital_sheriff", 1700, 36, 66),
                                     ("npc_peyote_lean", "basin_outlaws", 1560, 36, 68),
                                     ("npc_rocq", "basin_outlaws", 1450, 64, 168))),
        entity("DebugLabel", 1630, FLOOR - 24, 1, 1, name="yard_fia", text=""),
        entity("DebugLabel", 1690, FLOOR - 24, 1, 1, name="yard_oiler", text=""),
        sign("capital_salvage_bay", 360, FLOOR - 136, "WORKSHOP LOADING BAY", 248),
        sign("capital_coal_supply", 1960, FLOOR - 227, "COAL SUPPLY", 190),
    ]


def promenade(rid, width, west, east=None):
    result = [
        prop("promenade_west_span", "frontier_belt_walk_span", 0, WALK, 768, 192),
        *steps("promenade", [(0, WALK, width if east else width - 512)], scene_art=True),
    ]
    if west:
        result.append(edge(f"{rid}_upper_west", "west along the promenade", 0, WALK, west, f"{west}_upper_east"))
    if east:
        result.append(edge(f"{rid}_upper_east", "east along the promenade", width - WALL, WALK,
                           east, f"{east}_upper_west"))
    for x in range(768, (width if east else width - 512) - 767, 768):
        result.append(prop(f"promenade_span_{x}", "frontier_belt_walk_span", x, WALK, 768, 192))
    end = width if east else width - 512
    if end % 768:
        x = end - 768
        result.append(prop("promenade_end_span", "frontier_belt_walk_span", x, WALK, 768, 192))
    return result


def waterworks():
    return [
        fixture("pumpworks", 100, FLOOR, 1280, 480),
        fixture("yard_shed", 1440, FLOOR, 624, 328),
        *exterior(WATERWORKS, ("to the salvage yard", SALVAGE, f"{SALVAGE}_east"),
                  ("to the Civic Concourse", CIVIC, f"{CIVIC}_west")),
        *promenade(WATERWORKS, WATERWORKS_W, SALVAGE, CIVIC),
        *steps("waterworks_steps", [(296, 576, 144), (432, 512, 144)]),
        sign("waterworks_sign", 382, FLOOR - 108, "PUMP HOUSE  ·  CISTERN WALK", 310),
        *rail_belt.stairs("capital_waterworks_rail_workers", "up to the Rail Workers' Terrace", 1384, FLOOR, "frontier_capital_rail_workers", "rail_workers_waterworks"),
    ]


def checkpoint_pieces(**when):
    """What the Authority bolted down: by day and on the night of the operation."""
    put = lambda kind, x, y, w, h: prop(f"checkpoint_{kind}_{x}", f"frontier_ga_{kind}", x, y, w, h, draw="Structure", **when)
    deck, step = FLOOR - 96, FLOOR - 48
    return [
        put("banner", 1452, 470, 56, 134), put("banner", 860, 470, 56, 134),
        put("barrier", 1412, FLOOR - 180, 72, 180),
        put("board", 1520, 482, 248, 34),
        put("desk", 1580, FLOOR - 64, 128, 64),
        put("step", 1712, step, 64, 48),
        put("watch_post", 1776, deck - 40, 160, 136),
        *steps("checkpoint", [(1712, step, 64), (1776, deck, 160)], scene_art=True),
        sign("checkpoint_sign", 1644, 489, "GATE DECLARATIONS", 220),
    ]


def checkpoint():
    """The Authority's checkpoint, east of the gate. Its three guards are
    friends (`friend_groups` in `npc_lives.ron`): who strikes one fights all."""
    deck = FLOOR - 96
    theirs = "not world.flag_set west_independent"
    return [
        *(piece for piece in checkpoint_pieces() if "banner" not in piece and "barrier" not in piece),
        *(prop(f"checkpoint_{kind}_{x}", f"frontier_ga_{kind}", x, y, w, h, draw="Structure", present_when=theirs)
          for kind, x, y, w, h in (("banner", 1452, 470, 56, 134), ("banner", 860, 470, 56, 134), ("barrier", 1412, FLOOR - 180, 72, 180))),
        # What the nine towns put up in their place.
        *(prop(f"west_banner_{x}", "frontier_west_banner", x, 470, 56, 134, draw="Structure", present_when="world.flag_set west_independent")
          for x in (860, 1452)),
        prop("west_declaration", "frontier_declaration", 1524, 502, 64, 52, present_when="world.flag_set west_independent"),
        prop("gate_sovereign", "workshop_sovereign", 1347, FLOOR - 86, 42, 34, present_when="world.flag_set west_independent"),
        resident("npc_frontier_sheriff", "acting_sheriff", 1500, FLOOR, w=36, h=66, present_when="world.flag_set west_independent"),
        resident("npc_authority_soldier", "capital_gate_trooper", 1510, FLOOR, present_when=theirs),
        # Two of them are at the inquiry after the shooting (`cutscenes/west.ron`).
        resident("npc_authority_patrol", "capital_gate_officer", 1644, FLOOR, present_when="not world.flag_set west_gate_inquiry and not world.flag_set west_independent"),
        resident("npc_authority_soldier_female", "capital_gate_lookout", 1806, deck, present_when="not world.flag_set west_galwah_shot"),
        resident("npc_authority_registrar", "gate_registrar", 1644, FLOOR, present_when="world.flag_set west_gate_inquiry or world.flag_set west_independent"),
        prop("doctor_case", "workshop_doctor_case", 1666, FLOOR - 62, 36, 26,
             present_when="world.flag_set west_errand_began and not world.flag_set west_errand_case"),
        prop("declaration", "frontier_declaration", 1524, 502, 64, 52, present_when="world.flag_set west_declaration_on_the_board"),
        mark("gate_galwah", 1576), mark("gate_officer", 1616),
    ]


def lockup():
    w, h = ROOMS[LOCKUP][1]
    return [
        solid("floor", 0, FLOOR, w, h - FLOOR),
        solid("west_wall", 0, 0, WALL, FLOOR),
        solid("east_wall", w - WALL, 0, WALL, FLOOR),
        door("lockup_out", "to the Civic Concourse", 96, FLOOR, CIVIC, "civic_lockup"),
        start(LOCKUP, 774, FLOOR),
        prop("spare cot", "ranger_station_cot", 248, FLOOR - 48, 142, 48),
        sign("lockup_notice", 186, FLOOR - 182, "CIVIC HALL · ORDINANCE ELEVEN", 400),
        solid("door_header", 592, 0, 32, FLOOR - 152),
        prop("open cell door", "temple_gate_iron", 592, FLOOR - 304, 32, 152),
        sign("lockup_honor", 656, FLOOR - 184, "THE DOOR IS OPEN. IT IS RUDE TO LEAVE.", 460),
        prop("lockup cot", "ranger_station_cot", 900, FLOOR - 48, 142, 48),
        entity("Switch", 900, FLOOR - 48, 142, 48, id="lockup_cot", name="lockup cot",
               prop="lockup cot", prompt="Sit on the cot", dialogue_id="law_capital_cot"),
    ]


def civic():
    return [
        fixture("civic_hall", 144, FLOOR, 1536, 528),
        *exterior(CIVIC, ("to the waterworks", WATERWORKS, f"{WATERWORKS}_east"),
                  ("to Copper Ward", COPPER_WARD, f"{COPPER_WARD}_west")),
        *promenade(CIVIC, CIVIC_W, WATERWORKS, COPPER_WARD),
        *gates.as_ron(gates.ring("Iron Road Gate", "frontier_capital_gate", 1000, FLOOR, "Iron Road Gate")),
        *gates.as_ron(gates.terminal("Iron Road Gate", "frontier_capital_terminal", 1336, FLOOR)),
        *rail_belt.stairs("capital_civic_heights", "up to the Civic Heights", 356, FLOOR, HEIGHTS, "heights_to_civic"),
        door("civic_lockup", "into the Civic Hall lockup", 724, FLOOR, LOCKUP, "lockup_out"),
        *steps("civic_steps", [(464, 576, 144), (600, 512, 144)]),
        resident("npc_frontier_sheriff", "civic_sheriff", 1560, FLOOR, w=36, h=66,
                 present_when="world.flag_set west_bear_in_custody and not world.flag_set west_rode_the_mary"),
        *checkpoint(),
        sign("iron_road_address", 1170, FLOOR - 235, "GATE ADDRESS: SIDELINE", 300),
    ]


def copper_ward():
    return [
        fixture("market_block", 0, FLOOR, 1184, 460, name="copper_ward_west"),
        fixture("yard_shed", 1344, FLOOR, 624, 328, name="tram_barn"),
        fixture("market_block", 2112, FLOOR, 1184, 460, name="copper_ward_east"),
        fixture("pumpworks", 2790, FLOOR, 1280, 480, name="water_towers"),
        *exterior(COPPER_WARD, ("to the Civic Concourse", CIVIC, f"{CIVIC}_east"), ("to the brine mills", brine_mills.RID, "brine_mills_west")),
        *promenade(COPPER_WARD, COPPER_W, CIVIC),
        *rail_belt.stairs("capital_copper_stairs", "down to the railway platform", 432, FLOOR,
                           rail_belt.COPPER, "frontier_copper_platform_stairs"),
        *steps("copper_steps", [(1440, 576, 144), (1576, 512, 144), (3068, 576, 144), (2932, 512, 144)]),
        sign("copper_street_sign", 1380, FLOOR - 112, "COPPER WARD · EAST STATION", 330),
    ]


def heights():
    floor, width = 544, 1984
    return [
        fixture("heights", 144, floor, 1536, 528),
        solid("heights_ground", 0, floor, width, 640 - floor),
        solid("west_wall", 0, 0, WALL, floor),
        solid("east_wall", width - WALL, 0, WALL, floor),
        start(HEIGHTS, 490, floor),
        *high_belt.foot(HEIGHTS, 130, floor),
        *rail_belt.stairs("heights_to_civic", "down to the Civic Concourse", 356, floor, CIVIC, "capital_civic_heights"),
        *rail_belt.stairs("heights_rail_workers", "down to the railway yard", 1864, floor, "frontier_capital_rail_workers", "rail_workers_heights"),
        *steps("heights_platforms", [(640, 480, 144), (776, 416, 144), (912, 352, 560),
                                     (1464, 416, 144), (1600, 480, 144)]),
    ]


def rooms(generator):
    for rid, make, title, backdrop, cue, zoom in (
        (TERMINUS, terminus, "Western Capital · Passenger Terminus", "frontier_capital", "halfway_siding", 2.18),
        (MARKET, market, "Terrace Market", "frontier_capital", "leaden_saddle", 2.15),
        (SALVAGE, salvage, "Capital Salvage Yard", "frontier_capital", "clinker_flats", 2.15),
        # Close in (a camera zone's zoom is how much of the room it shows): a
        # small shop where you can see the two who work in it.
        (WORKSHOP, lambda: capital_home.workshop(threshold, MARKET, SALVAGE), "Oiler’s Workshop", "frontier_capital", "halfway_siding", 1.1),
        (WATERWORKS, waterworks, "Capital Waterworks", "frontier_capital", "clinker_flats", 2.15),
        (LOCKUP, lockup, "Civic Hall · Lockup", "frontier_capital", "leaden_saddle", 1.1),
        (CIVIC, civic, "Civic Concourse", "frontier_capital", "leaden_saddle", 2.22),
        (COPPER_WARD, copper_ward, "Copper Ward", "frontier_capital", "leaden_saddle", 2.12),
        (HEIGHTS, heights, "Civic Heights", "frontier_capital", "leaden_saddle", 2.15),
    ):
        at, size = ROOMS[rid]
        theme = "frontier_interior" if rid in (WORKSHOP, LOCKUP) else "frontier"
        yield rid, room(rid, [*make(), *capital_people.of(rid)], at=at, size=size,
                        biome=theme, music=cue, bg="#261e20" if rid in (WORKSHOP, LOCKUP) else "#634852",
                        title=title, generator=generator, zoom=zoom, extra=f'backdrop: "{backdrop}",')
