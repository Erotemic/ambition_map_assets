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

The wards are one city from west to east. The city railway crosses all of them
on its trestle, and two great stairs join their streets, so a side of a ward
that has a neighbour is open: the body goes on into the next room with no cut.
"""

import json
from pathlib import Path

import capital_lobbies
import capital_people
import landforms
from district_kit import WALL, door, entity, prop, room, sign, solid, start
from rail_line import hidden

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
SOUTH_WARD = "frontier_capital_south_ward"
RAIL_WORKERS = "frontier_capital_rail_workers"

#: The floor of the city railway's trestle, and the top of every ward. The top
#: puts each street within 6 of a row of the room's grid, where its rock is.
TRESTLE = -680
TOP = -267
#: Where the city is in the world: above the capital's street rooms, clear of
#: every other room.
CITY_AT = (25132, -6468)

#: The ward of Scout's house: the composition draws it, and the routes file has
#: no group for it.
GROUPS["ward-2"] = {
    "id": "ward-2", "ground_elevation": -2880.9, "plane_z": 0.0, "ground_path": [4300, 7100],
    "connected_roofs": ["cliff-block-2-0.roof", "cliff-block-2-2.roof"], "decks": [],
    "connectors": ["cliff-block-2-0-ladder", "cliff-block-2-2-ladder"],
}

# Each ward from west to east: its route groups, its title, and its sides.
WARDS = {
    LOWER_WARDS: dict(groups=["arcade-commercial-row", "ward-0"], title="Lower Wards", sides=(-3660, 260),
                      # The desert ladder leaves the ward under its street;
                      # the hanging walk over the corner house hangs behind it.
                      skip={"arcade-desert-ladder", "suspended-0"}),
    EAST_WARD: dict(groups=["ward-1"], title="East Ward", sides=(260, 3076), skip=set()),
    SOUTH_WARD: dict(groups=["ward-2"], title="South Ward", sides=(3076, 7188), skip=set()),
    RAIL_WORKERS: dict(groups=["rail-workers-terrace"], title="Rail Workers' Terrace", sides=(7188, 10260), skip=set()),
}

#: The open sides between two wards: the ways across, as `(name, city y of the
#: top of the opening, city y of its floor)`. The first is the trestle.
SEAMS = {
    (LOWER_WARDS, EAST_WARD): (("trestle", TOP, TRESTLE), ("stair", -1600, -2240)),
    (EAST_WARD, SOUTH_WARD): (("trestle", TOP, TRESTLE), ("street", -1700, -2331)),
    (SOUTH_WARD, RAIL_WORKERS): (("trestle", TOP, TRESTLE),),
}

#: The ladders from a roof up to the trestle: `(city x, city y of the roof)`.
TRESTLE_LADDERS = {LOWER_WARDS: (-2700, -1117), EAST_WARD: (2250, -1025)}

#: The public lift: the middle of its car, and the street that it goes up from.
LIFT_X, LIFT_FOOT = 7060, -2881

#: The South Ward's service way, in its room: the landings as `(name, left,
#: right, top)`, and the ladders as `(middle, foot, head, height of its art)`.
#: The city's art draws the ladder that has no height here.
SERVICE_LANDINGS = (("service_landing_high", 2337, 2814, 1323), ("service_landing_low", 2596, 3061, 1813))
SERVICE_LADDERS = ((3000, 2100, 1813, 282), (2650, 1813, 1323, None), (2420, 1323, 413, 920))

GROUND = 192
LOBBY_W, LOBBY_H, LOBBY_FLOOR = 1088, 576, 448


#: The front of a street door -> its door prop, by the colours of the front
#: (`frontier_capital_street_scale.PALETTES`).
STREET_DOORS = {f"frontier_street_scale_{front}": f"frontier_street_door_{kind}" for front, kind in (
    ("rowhouse", 0), ("cliff_cottage", 0), ("terrace_shop", 1), ("rail_workers_house", 1),
    ("boarding_house", 2), ("courtyard_shop", 2), ("corner_house", 3), ("artisan_workshop", 3))}


def ground(name, x, y, w, h):
    """Rock of the city, in whole cells of the room: its skin is the ground
    that a body sees under the streets."""
    top = y // 16 * 16
    return solid(name, x, top, w, h + y - top)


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


def meet(x, y, to_x, to_y, floors, w):
    """The end `(x, y)` of a stair to `(to_x, to_y)`, moved along its line to
    the floor beside it: the first tread is drawn over the street, and the
    last one stops short of it."""
    if x <= 0 or x >= w:
        return x, y
    near = [top for lo, hi, top in floors if lo - 48 <= x <= hi + 48 and abs(top - y) <= 40]
    if near:
        top = min(near, key=lambda top: abs(top - y))
        x, y = round(x + (top - y) * (to_x - x) / (to_y - y)), top
    return x, y


def side(rid, name, x, h):
    """A side of a ward: a wall, with an opening for each way into the ward
    beside it."""
    ways, other = (), None
    for (west, east), seam in SEAMS.items():
        if rid == (east if name == "west" else west):
            ways, other = seam, west if name == "west" else east
    opposite = "east" if name == "west" else "west"
    made, y = [], 0
    for way, top, floor in ways:
        top, floor = TOP - top, TOP - floor
        if top > y:
            made.append(solid(f"{name}_wall_over_{way}", x, y, WALL, top - y))
        made.append(entity("LoadingZone", x, top, WALL, floor - top, activation="EdgeExit", id=f"{rid}_{name}_{way}",
                           name=f"{way} {name}", presentation="Continuous", target_room=other,
                           target_zone=f"{other}_{opposite}_{way}", bidirectional=True))
        # The wall is cells of the grid: it starts under the floor of the way.
        y = -(-floor // 16) * 16
    return [*made, solid(f"{name}_wall", x, y, WALL, h - y)]


def ward(rid, spec):
    groups = [GROUPS[g] for g in spec["groups"]]
    left, right = spec["sides"]
    bottom, top = min(g["ground_elevation"] for g in groups), TOP
    # Room sizes are whole cells of the 16-unit grid.
    w = -(-round(right - left) // 16) * 16
    h = -(-round(top - bottom + GROUND) // 16) * 16
    rx = lambda x: round(x - left)  # noqa: E731
    ry = lambda y: round(top - y)  # noqa: E731
    floor_y = ry(bottom)
    entities = [
        *side(rid, "west", 0, h),
        *side(rid, "east", w - WALL, h),
        solid("ceiling", 0, 0, w, WALL),
    ]
    paint = []
    plane = groups[0]["plane_z"]
    traced = TRACED[float(plane)]
    inside = lambda x0, x1, y_top, y_bottom: x1 > left and x0 < right and y_top > bottom - GROUND and y_bottom < top  # noqa: E731
    # The rock and the retaining walls: solid where their art is drawn.
    covered = []
    # The rock goes on past the ends of its street, and into the next ward.
    streets = [(lo - 480, hi + 480, g["ground_elevation"]) for g in GROUPS.values() if g["plane_z"] == plane for lo, hi in [g["ground_path"]]]
    # A stair down from the street at the side: `(card, x, y)` of the place its
    # line leaves the street. The rock under the stair ends there.
    lead = None
    for cid, card in traced["treads"].items():
        (x0, y0), (x1, y1) = stair_line(card["treads"])
        for lo, hi, gy in streets:
            if 0 <= x0 - left < 48 and lo <= x0 <= hi and y0 > y1 and 0 < y0 - gy < 48:
                lead = cid, x0 + (y0 - gy) * (x1 - x0) / (y0 - y1), gy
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
            if lead and y_top == lead[2]:
                x1 = min(x1, lead[1] - (lead[1] - left) % 16)
                if x1 <= x0:
                    continue
            y_bottom = max(y_bottom, bottom - GROUND)
            entities.append(ground(f"{cid}_{n}", rx(x0), ry(y_top), round(x1 - x0), max(16, ry(y_bottom) - ry(y_top))))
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
                entities.append(ground(f"{g['id']}_ground_{round(x)}", rx(x), ry(gy), round(x0 - x), h - ry(gy)))
            x = max(x, x1)
        if hi > x + 16:
            entities.append(ground(f"{g['id']}_ground_{round(x)}", rx(x), ry(gy), round(hi - x), h - ry(gy)))
        for sid in g["connected_roofs"] + g["decks"]:
            (x0, sy, _), (x1, _, _) = SURFACES[sid]["segment"]
            walks.append((min(x0, x1), max(x0, x1), sy))
            entities.append(hidden(sid.replace(".", "_"), rx(min(x0, x1)), ry(sy), round(abs(x1 - x0))))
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
        x0, x1 = max(x0, left), min(x1, right)
        walks.append((x0, x1, y))
        entities.append(hidden(cid, rx(x0), ry(y), round(x1 - x0)))
    # The floors in the room, as `(left, right, top)`: rock is cells of the grid.
    rock = [(lo, hi, gy) for lo, hi, gy in streets] + covered
    floors = [(rx(a), rx(b), ry(y) // 16 * 16) for a, b, y in rock]
    floors += [(rx(a), rx(b), ry(y)) for a, b, y in walks if (a, b, y) not in streets]
    # Each stair drawn on the plane: a one-way line through its treads.
    for cid, card in traced["treads"].items():
        (x0, y0), (x1, y1) = stair_line(card["treads"])
        if not inside(x0, x1, max(y0, y1), min(y0, y1)) or len(card["treads"]) < 3:
            continue
        # A stair that goes on into the next ward ends at the room's side.
        at = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)  # noqa: E731
        lo_x, hi_x = max(x0, left), min(x1, right)
        (x0, y0), (x1, y1) = (lo_x, at(lo_x)), (hi_x, at(hi_x))
        on_street = lead is not None and lead[0] == cid
        if on_street:
            x0, y0 = lead[1:]
        foot_x, foot_y, rising = (x0, y0, True) if y0 < y1 else (x1, y1, False)
        # A walker on a street that goes on under the stair's foot steps onto
        # it only holding up; elsewhere the stair is the way on.
        under = any(abs(wy - foot_y) < 24 and (wx1 > foot_x + 64 if rising else wx0 < foot_x - 64) and wx0 <= foot_x + 8 and wx1 >= foot_x - 8
                    for wx0, wx1, wy in walks + [(a, b, y) for a, b, y in covered])
        ends = [meet(rx(x0), ry(y0), rx(x1), ry(y1), floors, w), meet(rx(x1), ry(y1), rx(x0), ry(y0), floors, w)]
        points = (f"0,{ends[0][1]}; " if on_street else "") + "; ".join(f"{x},{y}" for x, y in ends)
        fields = dict(name=cid, points=points, fill=False)
        if under and not on_street:
            fields["boarding"] = "up"
        entities.append(entity("SurfaceChain", ends[0][0], min(ends[0][1], ends[1][1]) - 16, 16, 16, **fields))
    if rid in TRESTLE_LADDERS:
        x, roof = TRESTLE_LADDERS[rid]
        tall = TRESTLE - roof
        paint.append((rx(x) - 16, ry(TRESTLE) - 24, 32, tall + 24))
        entities.append(prop("trestle_ladder", f"frontier_life_ladder_{tall}", rx(x) - 32, ry(TRESTLE) - 12, 64, tall + 24))
    if rid == SOUTH_WARD:
        # The rock of the street stands on the room's grid, and the car with it.
        street = ry(LIFT_FOOT) // 16 * 16
        entities += [
            entity("MovingPlatform", rx(LIFT_X) - 118, street, 236, 16, id="public_lift", name="the public lift",
                   lift_dy=float(ry(TRESTLE) - street), speed=360.0, one_way=True, visual="frontier_story_lift_car"),
            sign("public_lift_sign", rx(LIFT_X), ry(LIFT_FOOT) - 150, "PUBLIC LIFT  ↑", 220),
        ]
        # The service way beside the lift: from the roof of the east house up
        # two landings on the rock to the trestle.
        for name, x0, x1, y in SERVICE_LANDINGS:
            entities.append(hidden(name, x0, y, x1 - x0))
        for x, foot, head, art in SERVICE_LADDERS:
            paint.append((x - 16, head - 24, 32, foot - head + 24))
            if art:
                entities.append(prop(f"service_ladder_{x}", f"frontier_life_ladder_{art}", x - 32, foot + 12 - (art + 24), 64, art + 24))
        entities += [
            landforms.chest("the window cleaner's savings", "currency:70", 2700, SERVICE_LANDINGS[0][3]),
            # On the walk that hangs from the trestle.
            landforms.chest("the track gang's dinner money", "currency:80", 690, 905),
            landforms.find("a coin on the service landing", "currency:10", 2900, SERVICE_LANDINGS[1][3]),
        ]
    doors = []
    for e in ward_entrances(groups):
        x, y, _ = e["threshold"]
        zone = e["id"].replace(".", "_")
        # The front shows its door shut. The room puts the same door over it,
        # which opens, and the zone draws none.
        kind = STREET_DOORS.get(e["target"], e["target"].replace("frontier_arcade_", "frontier_arcade_door_"))
        entities.append(prop(f"{zone}_door", kind, rx(x) - 64, ry(y) - 158, 128, 158))
        entities.append(door(zone, "in", rx(x) - 24, ry(y), lobby_id(e), f"{lobby_id(e)}_door").replace(
            "activation:", 'presentation: "SceneArt", activation:'))
        doors.append((e, rid, zone))
    first = groups[0]
    entities.append(start(rid, rx(first["ground_path"][0]) + 96, ry(first["ground_elevation"])))
    return (left, top, w, h), entities, paint, doors


def stair_house(zone, label, center, floor, to_room, to_zone):
    """A way with a stair house, as the street rooms of the capital have."""
    return [prop(f"{zone}_house", "frontier_capital_loading_bay", center - 105, floor - 150, 210, 150),
            entity("LoadingZone", center - 38, floor - 104, 76, 104, id=zone, name=label, activation="Door",
                   presentation="SceneArt", target_room=to_room, target_zone=to_zone, bidirectional=True)]


def lobby(entrance, ward_rid, ward_zone, at):
    rid = lobby_id(entrance)
    w, h, floor = LOBBY_W, LOBBY_H, LOBBY_FLOOR
    return rid, room(rid, [
        solid("floor", 0, floor, w, h - floor),
        solid("west_wall", 0, 0, WALL, floor),
        solid("east_wall", w - WALL, 0, WALL, floor),
        solid("ceiling", 0, 0, w, WALL),
        *capital_lobbies.furnish(rid),
        *capital_people.of(rid),
        entity("LoadingZone", w // 2 - 38, floor - 104, 76, 104, id=f"{rid}_door", name="out to the street", activation="Door",
               presentation="SceneArt", target_room=ward_rid, target_zone=ward_zone, bidirectional=True),
        *capital_lobbies.way_to_flat(rid),
        start(rid, w // 2 + 120, floor),
    ], at=at, size=(w, h), biome="frontier_interior", music="halfway_siding", bg="#473830",
        title=None, generator=GENERATOR_NAME, zoom=1.7, extra='backdrop: "frontier_capital",')


def flat(key, at):
    """The flat behind the ground-floor door of the hall `key`."""
    rid, floor = capital_lobbies.flat_id(key), LOBBY_FLOOR
    w, h = capital_lobbies.FLAT_W, LOBBY_H
    return rid, room(rid, [
        solid("floor", 0, floor, w, h - floor),
        solid("west_wall", 0, 0, WALL, floor),
        solid("east_wall", w - WALL, 0, WALL, floor),
        solid("ceiling", 0, 0, w, WALL),
        *capital_lobbies.furnish_flat(key),
        entity("LoadingZone", capital_lobbies.FLAT_EXIT, floor - 104, 64, 104, id=f"{rid}_door", name="out to the hall", activation="Door",
               presentation="SceneArt", target_room=f"frontier_capital_lobby_{key}", target_zone=f"frontier_capital_lobby_{key}_flat", bidirectional=True),
        start(rid, capital_lobbies.FLAT_EXIT - 60, floor),
    ], at=at, size=(w, h), biome="frontier_interior", music="halfway_siding", bg="#473830",
        title=None, generator=GENERATOR_NAME, zoom=1.7, extra='backdrop: "frontier_capital",')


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

#: The way to the top of the city: past the engine house, from the railway's
#: yard up to the Civic Heights.
TOP_DOOR = (RAIL_WORKERS, "rail_workers_heights", 10060, -686, "frontier_capital_heights", "heights_rail_workers", "up to the Civic Heights")
#: The ladder from the arcade's street down to the desert road, and its zone
#: on the belt.
DESERT_LADDER = (LOWER_WARDS, "lower_wards_desert", -3538, "frontier_belt", "frontier_capital_desert_ladder", "down to the desert road")


def rooms(generator, market_door):
    """The ward rooms and their lobbies. `market_door`: (room, zone) of the
    capital door the Lower Wards open on."""
    street_doors = []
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
        if rid == TOP_DOOR[0]:
            _, zone, x, y, *way = TOP_DOOR
            entities += stair_house(zone, way[2], x - left + 24, round(top - y), way[0], way[1])
        if rid == DESERT_LADDER[0]:
            _, zone, x, to_room, to_zone, name = DESERT_LADDER
            floor = round(top - GROUPS["arcade-commercial-row"]["ground_elevation"])
            entities += stair_house(zone, name, x - left, floor, to_room, to_zone)
        entities += capital_people.of(rid)
        yield rid, room(rid, entities, at=(CITY_AT[0] + left, CITY_AT[1] - TOP), size=(w, h), biome="frontier", music="leaden_saddle",
                        bg="#634852", title=spec["title"], generator=generator, zoom=2.1,
                        extra='backdrop: "frontier_capital",' + paint_climbable(paint) if paint else 'backdrop: "frontier_capital",')
        street_doors += doors
    # The South Ward was the last to come: the others keep their places.
    street_doors.sort(key=lambda made: made[1] == SOUTH_WARD)
    for n, (e, ward_rid, zone) in enumerate(street_doors):
        yield lobby(e, ward_rid, zone, (21472 + n * (LOBBY_W + 64), -7616))
    for n, key in enumerate(capital_lobbies.FLATS):
        yield flat(key, (21472 + n * (capital_lobbies.FLAT_W + 64), -7616 - LOBBY_H - 64))
