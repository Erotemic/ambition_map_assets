"""The Western capital's wards, built from the capital's city composition.

The city is one Scene Composer composition (`frontier_western_capital_*_study`,
416 cards); its authoring notes record the walkable surfaces, ladders and
stairs of each district (`western_capital_urban_routes.json`) and the street
doors of its generic buildings (`western_capital_street_entrances.json`).
Each ward room here is one district at its own play plane: its collision is
those surfaces, its climbing those ladders, and each street door opens on a
lobby of its own. The city's art is the room's scenery
(`room_scenery.json`, the rows named here), drawn relative to the district's
plane, so the buildings stand where their doors are.

City coordinates are the composition's: x right, y up, z toward the camera.
A room keeps the city's x and y: room x = city x - left, room y = top - city y.
"""

import json
from pathlib import Path

from district_kit import WALL, door, entity, ledge, room, sign, solid, start

REPO = Path(__file__).resolve().parents[5]
AUTHORING = REPO / "tools/ambition_editor/authoring"
ROUTES = json.loads((AUTHORING / "western_capital_urban_routes.json").read_text())
ENTRANCES = json.loads((AUTHORING / "western_capital_street_entrances.json").read_text())["entrances"]
SURFACES = {s["id"]: s for s in ROUTES["surfaces"]}
CONNECTORS = {c["id"]: c for c in ROUTES["connectors"]}
GROUPS = {g["id"]: g for g in ROUTES["route_groups"]}

LOWER_WARDS = "frontier_capital_lower_wards"
EAST_WARD = "frontier_capital_east_ward"
RAIL_WORKERS = "frontier_capital_rail_workers"

# Each ward: its route groups, its title, its world position (above the
# capital's street rooms, clear of every other room), and the door that joins
# it to the capital: (room, zone, city x, ground group) of its end.
WARDS = {
    LOWER_WARDS: dict(groups=["arcade-commercial-row", "ward-0"], title="Lower Wards", at=(21472, -6208),
                      skip={"arcade-desert-ladder"}),
    EAST_WARD: dict(groups=["ward-1"], title="East Ward", at=(26208, -5008), skip=set()),
    RAIL_WORKERS: dict(groups=["rail-workers-terrace"], title="Rail Workers' Terrace", at=(29712, -4416), skip=set()),
}

MARGIN = 160
HEADROOM = 420
GROUND = 192
LOBBY_W, LOBBY_H, LOBBY_FLOOR = 1088, 576, 448


def ward_entrances(groups):
    """The street doors of the groups' buildings: on their plane, over their ground."""
    out = []
    for g in groups:
        lo, hi = g["ground_path"]
        heights = [g["ground_elevation"]] + [SURFACES[s]["segment"][0][1] for s in g["connected_roofs"] + g["decks"] if s in SURFACES]
        for e in ENTRANCES:
            x, y, z = e["threshold"]
            if abs(z - g["plane_z"]) < 1 and lo - 64 <= x <= hi + 64 and any(abs(y - h) < 8 for h in heights):
                out.append(e)
    return list({e["id"]: e for e in out}.values())


def extent(groups, skip):
    """(left, right, bottom, top) of the groups' ground, surfaces and ladders, in city units."""
    xs, ys = [], []
    for g in groups:
        xs += g["ground_path"]
        ys.append(g["ground_elevation"])
        for sid in g["connected_roofs"] + g["decks"]:
            for p in SURFACES[sid]["segment"]:
                xs.append(p[0])
                ys.append(p[1])
        for cid in g["connectors"]:
            if cid in skip:
                continue
            for p in CONNECTORS[cid]["endpoints"]:
                xs.append(p[0])
                ys.append(p[1])
    return min(xs) - MARGIN, max(xs) + MARGIN, min(ys), max(ys) + HEADROOM


def lobby_id(entrance):
    return "frontier_capital_lobby_" + entrance["id"].replace(".street", "").replace("-", "_")


def ward(rid, spec):
    groups = [GROUPS[g] for g in spec["groups"]]
    left, right, bottom, top = extent(groups, spec["skip"])
    # Room sizes are whole cells of the 16-unit grid.
    w = -(-round(right - left) // 16) * 16
    h = -(-round(top - bottom + GROUND) // 16) * 16
    rx = lambda x: round(x - left)  # noqa: E731
    ry = lambda y: round(top - y)  # noqa: E731
    floor_y = ry(bottom)
    entities = [
        solid("west_wall", 0, 0, WALL, h),
        solid("east_wall", w - WALL, 0, WALL, h),
        solid("ceiling", 0, 0, w, WALL),
    ]
    paint = []
    for g in groups:
        lo, hi = g["ground_path"]
        y = ry(g["ground_elevation"])
        # The district's ground: the street, solid down to the room's foot.
        entities.append(solid(f"{g['id']}_ground", rx(lo), y, round(hi - lo), h - y))
        for sid in g["connected_roofs"] + g["decks"]:
            (x0, sy, _), (x1, _, _) = SURFACES[sid]["segment"]
            entities.append(ledge(sid.replace(".", "_"), rx(min(x0, x1)), ry(sy), round(abs(x1 - x0))))
        for cid in g["connectors"]:
            if cid in spec["skip"]:
                continue
            c = CONNECTORS[cid]
            (x0, y0, _), (x1, y1, _) = c["endpoints"]
            if c["kind"] == "ladder":
                top_y, bottom_y = ry(max(y0, y1)), ry(min(y0, y1))
                paint.append((rx(x0) - 16, top_y - 24, 32, bottom_y - top_y + 24))
            else:
                # A stair: twelve treads between its ends, each a one-way
                # step a short hop above the last.
                for i in range(12):
                    t = (i + 0.5) / 12
                    tx, ty = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                    step = abs(x1 - x0) / 12
                    entities.append(ledge(f"{cid}_{i}", rx(tx - step / 2), ry(ty), round(step + 2)))
    doors = []
    for e in ward_entrances(groups):
        x, y, _ = e["threshold"]
        zone = e["id"].replace(".", "_")
        entities.append(door(zone, "in", rx(x) - 24, ry(y), lobby_id(e), f"{lobby_id(e)}_door"))
        doors.append((e, rid, zone))
    first = groups[0]
    entities.append(start(rid, rx(first["ground_path"][0]) + 96, ry(first["ground_elevation"])))
    return (left, top, w, h), entities, paint, doors


def lobby(entrance, ward_rid, ward_zone, at):
    rid = lobby_id(entrance)
    w, h, floor = LOBBY_W, LOBBY_H, LOBBY_FLOOR
    return rid, room(rid, [
        solid("floor", 0, floor, w, h - floor),
        solid("west_wall", 0, 0, WALL, floor),
        solid("east_wall", w - WALL, 0, WALL, floor),
        solid("ceiling", 0, 0, w, WALL),
        door(f"{rid}_door", "out to the street", w // 2 - 24, floor, ward_rid, ward_zone),
        start(rid, w // 2 + 120, floor),
    ], at=at, size=(w, h), biome="frontier_interior", music="halfway_siding", bg="#473830",
        title=None, generator=GENERATOR_NAME, zoom=1.7, extra='backdrop: "frontier_interior",')


GENERATOR_NAME = "generators/frontier/make_specs.py"


def frames():
    """Each ward's room frame (left, top in city units; size), for its scenery row."""
    return {rid: ward(rid, spec)[0] for rid, spec in WARDS.items()}


def paint_climbable(paint):
    return "\n    intgrid: (climbable: [\n" + "".join(
        f'        (kind: "Ladder", px: [{x}, {y}], size: [{w}, {hh}]),\n' for x, y, w, hh in paint) + "    ]),"


#: Each ward's door to the capital's street rooms: (ward, route group, its
#: zone, the capital room, that room's zone, the way the door names).
LINKS = [
    (EAST_WARD, "ward-1", "east_ward_salvage", "frontier_capital_salvage", "capital_salvage_east_ward", "down to the salvage yard"),
    (RAIL_WORKERS, "rail-workers-terrace", "rail_workers_waterworks", "frontier_capital_waterworks",
     "capital_waterworks_rail_workers", "down to the waterworks"),
]


def rooms(generator, market_door):
    """The ward rooms and their lobbies. `market_door`: (room, zone) of the
    capital door the Lower Wards open on."""
    lobby_x = 21472
    for rid, spec in WARDS.items():
        (left, top, w, h), entities, paint, doors = ward(rid, spec)
        if rid == LOWER_WARDS:
            g = GROUPS["arcade-commercial-row"]
            x = round(g["ground_path"][1] - left) - 240
            entities.append(door("lower_wards_market", "up to Terrace Market", x, round(top - g["ground_elevation"]),
                                 market_door[0], market_door[1]))
            entities.append(sign("lower_wards_market_sign", x + 24, round(top - g["ground_elevation"]) - 150,
                                 "TERRACE MARKET  ↑", 260))
        for ward_rid, group, zone, to_room, to_zone, name in LINKS:
            if ward_rid == rid:
                g = GROUPS[group]
                x = round(g["ground_path"][0] - left) + 200
                floor = round(top - g["ground_elevation"])
                entities.append(door(zone, name, x, floor, to_room, to_zone))
        yield rid, room(rid, entities, at=spec["at"], size=(w, h), biome="frontier", music="leaden_saddle",
                        bg="#634852", title=spec["title"], generator=generator, zoom=2.1,
                        extra='backdrop: "frontier_capital",' + paint_climbable(paint) if paint else 'backdrop: "frontier_capital",')
        for e, ward_rid, zone in doors:
            yield lobby(e, ward_rid, zone, (lobby_x, -7616))
            lobby_x += LOBBY_W + 64
