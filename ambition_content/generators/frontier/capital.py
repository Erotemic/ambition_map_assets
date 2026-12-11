"""Place the railway approach and the first blocks of the Western capital."""

from district_kit import WALL, edge, entity, ledge, prop, resident, room, sign, solid, start, supports

RAIL_CUT = "frontier_capital_rail_cut"
TERMINUS = "frontier_capital_terminus"
MARKET = "frontier_capital_market"
SALVAGE = "frontier_capital_salvage"
WORKSHOP = "frontier_capital_workshop"

FLOOR = 640
WALK = 448
RAIL_CUT_W, TERMINUS_W, MARKET_W, SALVAGE_W = 2944, 2048, 2304, 1920
ROOMS = {
    RAIL_CUT: ((-10400, -1536), (RAIL_CUT_W, 768)),
    TERMINUS: ((-7456, -1536), (TERMINUS_W, 768)),
    MARKET: ((-5408, -1536), (MARKET_W, 768)),
    SALVAGE: ((-3104, -1536), (SALVAGE_W, 768)),
    WORKSHOP: ((-4288, -2336), (1280, 640)),
}


def exterior(rid, west, east=None):
    _, (w, h) = ROOMS[rid]
    entities = [
        solid("ground", 0, FLOOR, w, h - FLOOR),
        edge(f"{rid}_west", west[0], 0, FLOOR, *west[1:]),
        start(rid, 104, FLOOR),
    ]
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


def threshold(zone, name, center, to_room, to_zone, floor=FLOOR):
    return entity("LoadingZone", center - 38, floor - 104, 76, 104,
                  id=zone, name=name, activation="Door", presentation="SceneArt",
                  target_room=to_room, target_zone=to_zone, bidirectional=True)


def rail_cut():
    return [
        fixture("signal", 344, FLOOR, 112, 296, name="sprocket_signal"),
        fixture("signal", 2424, FLOOR, 112, 296, name="capital_signal"),
        fixture("railcar", 700, FLOOR, 608, 196, name="maintenance_car"),
        fixture("crane", 1730, FLOOR, 768, 400, name="ballast_loading_crane"),
        *exterior(RAIL_CUT, ("back to Sprocket Row", "frontier_sprocket_row", "sprocket_to_capital"),
                  ("to the passenger terminus", TERMINUS, f"{TERMINUS}_west")),
        *steps("maintenance_car_steps", [(576, 576, 120), (692, 512, 144), (832, 464, 320), (1144, 512, 162),
                                         (1296, 576, 112)]),
        sign("capital_rail_cut_milepost", 1230, FLOOR - 244, "CAPITAL LINE  →", 212),
    ]


def terminus():
    return [
        fixture("depot", 200, FLOOR, 1472, 470),
        fixture("station_walk", 480, FLOOR, 1568, 192),
        fixture("signal", 1680, FLOOR, 112, 296),
        *exterior(TERMINUS, ("west down the capital line", RAIL_CUT, f"{RAIL_CUT}_east"),
                  ("to Terrace Market", MARKET, f"{MARKET}_west")),
        *steps("station_platform_steps", [(480, 576, 136), (608, 512, 152),
                                          (752, WALK, TERMINUS_W - 752)], scene_art=True),
        edge(f"{TERMINUS}_gallery_east", "over the market", TERMINUS_W - WALL, WALK,
             MARKET, f"{MARKET}_gallery_west", h=84),
        resident("npc_capital_dispatcher", "capital_dispatcher", 910, FLOOR, w=36, h=66),
        sign("capital_train_notice", 1540, FLOOR - 104, "PASSENGERS  →  TERRACE MARKET", 300),
    ]


def market():
    return [
        fixture("market_block", 0, FLOOR, 1184, 460),
        fixture("shop_front", 1352, FLOOR, 640, 320),
        fixture("bread_stall", 522, FLOOR, 178, 152),
        *exterior(MARKET, ("to the passenger terminus", TERMINUS, f"{TERMINUS}_east"),
                  ("to the salvage yard", SALVAGE, f"{SALVAGE}_west")),
        edge(f"{MARKET}_gallery_west", "over the passenger terminus", 0, WALK,
             TERMINUS, f"{TERMINUS}_gallery_east", h=84),
        *steps("market_platform_steps", [(0, WALK, 1168), (1152, 512, 144), (1290, 576, 146)]),
        threshold("capital_market_shop", "into Oiler’s workshop", 1672, WORKSHOP, "capital_shop_market"),
        resident("npc_capital_vendor", "capital_vendor", 632, FLOOR, w=32, h=62),
        resident("npc_galwah", "capital_galwah", 970, WALK, w=32, h=65),
    ]


def salvage():
    return [
        fixture("crane", 172, FLOOR, 768, 400),
        fixture("railcar", 1210, FLOOR, 608, 196, name="retired_passenger_car"),
        fixture("loading_bay", 255, FLOOR, 210, 150),
        *exterior(SALVAGE, ("back to Terrace Market", MARKET, f"{MARKET}_east")),
        *steps("salvage_gantry", [(384, 576, 120), (496, 512, 144), (630, 448, 308),
                                  (932, 512, 148), (1070, 576, 148), (1220, 512, 112), (1320, 464, 356)]),
        supports(372, WALK - 16, 1312, FLOOR - WALK + 16, rails=False),
        threshold("capital_salvage_shop", "into the workshop loading bay", 360, WORKSHOP, "capital_shop_salvage"),
        resident("npc_capital_salvager", "capital_salvager", 1060, FLOOR, w=36, h=68),
        sign("capital_salvage_bay", 360, FLOOR - 136, "WORKSHOP LOADING BAY", 248),
    ]


def workshop():
    floor, w, h = 560, 1280, 640
    return [
        fixture("shop_room", 0, floor, w, 560),
        solid("floor", 0, floor, w, h - floor),
        solid("west_wall", 0, 0, WALL, floor),
        solid("east_wall", w - WALL, 0, WALL, floor),
        solid("ceiling", 0, 0, w, WALL),
        start(WORKSHOP, 194, floor),
        threshold("capital_shop_market", "out to Terrace Market", 108, MARKET, "capital_market_shop", floor),
        threshold("capital_shop_salvage", "out to the salvage yard", 1172, SALVAGE, "capital_salvage_shop", floor),
        *steps("shop_gantry", [(468, 496, 144), (604, 432, 168), (762, 368, 352)]),
        resident("npc_oiler", "capital_oiler", 398, floor, w=36, h=69),
        resident("npc_fia", "capital_fia", 888, floor, w=34, h=64),
    ]


def rooms(generator):
    for rid, make, title, backdrop, cue, zoom in (
        (RAIL_CUT, rail_cut, "Capital Rail Cut", "frontier_rail_country", "halfway_siding", 2.05),
        (TERMINUS, terminus, "Western Capital · Passenger Terminus", "frontier_capital", "halfway_siding", 2.18),
        (MARKET, market, "Terrace Market", "frontier_capital", "leaden_saddle", 2.15),
        (SALVAGE, salvage, "Capital Salvage Yard", "frontier_capital", "clinker_flats", 2.15),
        (WORKSHOP, workshop, "Oiler’s Workshop", "frontier_interior", "halfway_siding", 1.66),
    ):
        at, size = ROOMS[rid]
        theme = "frontier_interior" if rid == WORKSHOP else "frontier"
        yield rid, room(rid, make(), at=at, size=size,
                        biome=theme, music=cue, bg="#261e20" if rid == WORKSHOP else "#634852",
                        title=title, generator=generator, zoom=zoom, extra=f'backdrop: "{backdrop}",')
