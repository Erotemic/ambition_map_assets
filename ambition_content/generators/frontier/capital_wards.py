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
#: The walkable geometry traced from the city's art (`asset_index.scene_collision`):
#: the silhouettes of its rock shelves and retaining walls, and the treads of
#: its stairs, by card and plane. Regenerate it with the command in
#: `capital_wards.trace_command()` when the composition changes.
TRACED = {p["plane_z"]: p for p in json.loads((AUTHORING / "western_capital_traced_collision.json").read_text())["planes"]}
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
                      # The desert ladder leaves the ward under its street;
                      # the hanging walk over the corner house hangs behind it.
                      skip={"arcade-desert-ladder", "suspended-0"}),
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


def trace_command():
    """The command that writes `western_capital_traced_collision.json`."""
    return ("cd tools/ambition_editor && python3 -m asset_index.scene_collision frontier_western_capital_lower_wards_study"
            " --plane 0 --plane -540 --solid '*neighborhood_bench*' --solid '*rock_shelf*' --solid '*arcade_retaining*'"
            " --stair '*stair*' --deck '*rail_bracket*' --deck '*rail_apron*' --deck '*hanging_walk*:thickest' --deck '*hanging_freight*:thickest'"
            " --out authoring/western_capital_traced_collision.json")


def stair_line(treads):
    """The walk line of a stair: a straight fit through the tops of its treads
    (`[x0, x1, y]`, city units), from the outer edge of its first tread to the
    outer edge of its last."""
    cx = [(t[0] + t[1]) / 2 for t in treads]
    ys = [t[2] for t in treads]
    n = len(treads)
    mx, my = sum(cx) / n, sum(ys) / n
    var = sum((x - mx) ** 2 for x in cx) or 1.0
    k = sum((x - mx) * (y - my) for x, y in zip(cx, ys)) / var
    x0, x1 = min(t[0] for t in treads), max(t[1] for t in treads)
    return (x0, my + k * (x0 - mx)), (x1, my + k * (x1 - mx))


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
    plane = groups[0]["plane_z"]
    traced = TRACED[float(plane)]
    inside = lambda x0, x1, y_top, y_bottom: x1 > left and x0 < right and y_top > bottom - GROUND and y_bottom < top  # noqa: E731
    # The rock and the retaining walls: solid where their art is drawn.
    covered = []
    streets = [(*g["ground_path"], g["ground_elevation"]) for g in groups]
    for cid, card in traced["solids"].items():
        for n, (x0, x1, y_top, y_bottom) in enumerate(card["strips"]):
            if not inside(x0, x1, y_top, y_bottom):
                continue
            # The top face of a slab is drawn above the street line the
            # buildings stand on: a strip under a street is walked at the street.
            for lo, hi, gy in streets:
                if x1 > lo and x0 < hi and abs(y_top - gy) < 64:
                    y_top = gy
            x0, x1 = max(x0, left), min(x1, right)
            y_bottom = max(y_bottom, bottom - GROUND)
            entities.append(solid(f"{cid}_{n}", rx(x0), ry(y_top), round(x1 - x0), max(16, ry(y_bottom) - ry(y_top))))
            covered.append((x0, x1, y_top))
    walks = []  # (x0, x1, y) of each walk surface, to know where a stair's foot stands
    for g in groups:
        lo, hi = g["ground_path"]
        gy = g["ground_elevation"]
        walks.append((lo, hi, gy))
        # Where no art carries the street, it is solid down to the room's foot.
        x = lo
        for x0, x1, _ in sorted(c for c in covered if abs(c[2] - gy) < 24):
            if x0 > x + 16:
                entities.append(solid(f"{g['id']}_ground_{round(x)}", rx(x), ry(gy), round(x0 - x), h - ry(gy)))
            x = max(x, x1)
        if hi > x + 16:
            entities.append(solid(f"{g['id']}_ground_{round(x)}", rx(x), ry(gy), round(hi - x), h - ry(gy)))
        for sid in g["connected_roofs"] + g["decks"]:
            (x0, sy, _), (x1, _, _) = SURFACES[sid]["segment"]
            walks.append((min(x0, x1), max(x0, x1), sy))
            entities.append(ledge(sid.replace(".", "_"), rx(min(x0, x1)), ry(sy), round(abs(x1 - x0))))
        for cid in g["connectors"]:
            if cid in spec["skip"]:
                continue
            c = CONNECTORS[cid]
            (x0, y0, _), (x1, y1, _) = c["endpoints"]
            if c["kind"] == "ladder":
                top_y, bottom_y = ry(max(y0, y1)), ry(min(y0, y1))
                paint.append((rx(x0) - 16, top_y - 24, 32, bottom_y - top_y + 24))
    # The floors of the rail's trestle, the station apron and the hanging
    # walks: one-way, where their art puts them.
    for cid, card in traced.get("decks", {}).items():
        x0, x1, y = card["deck"]
        # A floor with no room for a body over it (the trestle under a ward's
        # ceiling) is not one.
        if cid in spec["skip"] or not inside(x0, x1, y, y) or ry(y) < WALL + 96:
            continue
        x0, x1 = max(x0, left + WALL), min(x1, right - WALL)
        walks.append((x0, x1, y))
        entities.append(ledge(cid, rx(x0), ry(y), round(x1 - x0)))
    # Each stair drawn on the plane: a one-way line through its treads.
    for cid, card in traced["treads"].items():
        (x0, y0), (x1, y1) = stair_line(card["treads"])
        if not inside(x0, x1, max(y0, y1), min(y0, y1)) or len(card["treads"]) < 3:
            continue
        # A stair that goes on out of the room ends at its wall.
        at = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)  # noqa: E731
        lo_x, hi_x = max(x0, left + WALL), min(x1, right - WALL)
        (x0, y0), (x1, y1) = (lo_x, at(lo_x)), (hi_x, at(hi_x))
        foot_x, foot_y, rising = (x0, y0, True) if y0 < y1 else (x1, y1, False)
        # A walker on a street that goes on under the stair's foot steps onto
        # it only holding up; elsewhere the stair is the way on.
        under = any(abs(wy - foot_y) < 24 and (wx1 > foot_x + 64 if rising else wx0 < foot_x - 64) and wx0 <= foot_x + 8 and wx1 >= foot_x - 8
                    for wx0, wx1, wy in walks + [(a, b, y) for a, b, y in covered])
        points = f"{rx(x0)},{ry(y0)}; {rx(x1)},{ry(y1)}"
        fields = dict(name=cid, points=points, fill=False)
        if under:
            fields["boarding"] = "up"
        entities.append(entity("SurfaceChain", rx(x0), min(ry(y0), ry(y1)) - 16, 16, 16, **fields))
    doors = []
    for e in ward_entrances(groups):
        x, y, _ = e["threshold"]
        zone = e["id"].replace(".", "_")
        # The building's art draws its door: the zone draws no door of its own.
        entities.append(door(zone, "in", rx(x) - 24, ry(y), lobby_id(e), f"{lobby_id(e)}_door").replace(
            "activation:", 'presentation: "SceneArt", activation:'))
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
            # Through the arcade's open gateway, the arch between the clothier
            # and the lodging house: the way up the hill to the market.
            g = GROUPS["arcade-commercial-row"]
            (gx0, _, _), (gx1, _, _) = SURFACES["arcade-gateway.roof"]["segment"]
            x = round((gx0 + gx1) / 2 - left) - 24
            entities.append(door("lower_wards_market", "up to Terrace Market", x, round(top - g["ground_elevation"]),
                                 market_door[0], market_door[1]))
            entities.append(sign("lower_wards_market_sign", x + 24, round(top - g["ground_elevation"]) - 150,
                                 "TERRACE MARKET  ↑", 260))
        for ward_rid, group, zone, to_room, to_zone, name in LINKS:
            if ward_rid == rid:
                g = GROUPS[group]
                # Through the ward's open archway where it has one, else at the
                # street's west end: never on a building's face.
                arch = [p for p in ROUTES["open_passages"] if p["id"] == f"{group}-covered-passage"]
                x = round(sum(arch[0]["x_interval"]) / 2 - left) - 24 if arch else round(g["ground_path"][0] - left) + 40
                floor = round(top - g["ground_elevation"])
                entities.append(door(zone, name, x, floor, to_room, to_zone))
        yield rid, room(rid, entities, at=spec["at"], size=(w, h), biome="frontier", music="leaden_saddle",
                        bg="#634852", title=spec["title"], generator=generator, zoom=2.1,
                        extra='backdrop: "frontier_capital",' + paint_climbable(paint) if paint else 'backdrop: "frontier_capital",')
        for e, ward_rid, zone in doors:
            yield lobby(e, ward_rid, zone, (lobby_x, -7616))
            lobby_x += LOBBY_W + 64
