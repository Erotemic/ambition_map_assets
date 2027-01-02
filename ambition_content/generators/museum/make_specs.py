"""Build the Museum of Superseded Things. Use --apply to write the LDtk file."""

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools/ambition_ldtk_tools/specs"))

from gate_network import gates
from district_kit import (
    WALL, WORLDS, door, edge, pad, ensure_world, entity, ledge, make_rooms, prop, resident, room, run, sign, solid, start,
)

WORLD = WORLDS / "museum.ldtk"
GENERATOR = Path(__file__).resolve().relative_to(ROOT).as_posix()


# The studio door targets the original gallery ID.
HALL = "museum_first_gallery"
STORE = "museum_storeroom"
EARLY = "museum_early_works"
PAIRS = "museum_alice_and_bob"
MORNING = "museum_first_morning"

# The maintainer assigns unsigned designs to the newest GPT of the month.
MAY_ATTRIBUTION = "GPT 5.5"

# Select the work for this release. The other works go to the open stores.
FEATURED = "shark"
COLLECTION = {
    "shark": ("Burning Flying Shark", "2026-05", MAY_ATTRIBUTION, (216, 152)),
    "watch": ("Lookout and Navigator", "2026-05", "Opus 4.7", (280, 152)),
    "command": ("Admiral and Quartermaster", "2026-05", "Opus 4.7", (280, 152)),
    "galwah": ("Galwah at the Lectern", "2026-05", MAY_ATTRIBUTION, (96, 120)),
}


def plaque(key, x, y, width, lines):
    height = 36 + (len(lines) - 1) * 25
    yield entity("SceneryCard", x - width // 2, y - 18, width, height,
                 id=f"board_{key}", kind="museum_tablet", depth=-2.0)
    for index, (name, text) in enumerate(lines):
        # Each label starts 12 units above its centre.
        yield sign(f"{name}_{key}", x, y + index * 25 - 12, text, width)


def hang(key, x, bottom, scale):
    title, date, credit, (width, height) = COLLECTION[key]
    w, h = round(width * scale), round(height * scale)
    yield prop(title, f"museum_{key}", x - w // 2, bottom - h, w, h)
    yield from plaque(key, x, bottom + 22, 268, [
        ("label", title), ("credit", f"{date}  {credit}"),
    ])


def tour_stop(x, floor):
    """Give the guide a place to wait at body center height."""
    return entity("DebugLabel", x, floor - 35, 1, 1, name="tour_stop", text="")


def mezzanine(w, floor):
    """The upper walk has a stair at each end. The ground floor stays clear."""
    top = floor - 448
    yield wall_card("museum_balcony", w, top, depth=-16, repeat=round(w / 320))
    yield floor_surface("upper_walk", w, top, -16, 0)
    yield ledge("Upper walk", 0, top, w, drawn=False)
    for x in range(0, w, 128):
        yield prop(f"Balcony rail {x}", "museum_shelf", min(x, w - 128), top, 128, 20)
    for side in ("west", "east"):
        for i in range(1, 7):
            offset = 24 if i % 2 else 120
            x = offset if side == "west" else w - offset - 112
            y = floor - i * 64
            name = f"{side} step {i}"
            yield ledge(name, x, y, 112, drawn=False)
            yield prop(name, "museum_shelf", x, y, 112, 18)


def grand_hall(w, floor):
    mid = w // 2
    yield wall_card("museum_vestibule", w, floor, top=floor - 448, depth=-12)
    yield prop("Studio threshold", "museum_shelf", mid - 40, floor - 12, 80, 12)
    yield door("museum_studio_door", "Curator's studio", mid - 24, floor,
               "art_curators_studio", "studio_museum_door")
    yield door("museum_front_door", "to Ultramarine", mid - 144, floor,
               "art_ultramarine_street", "street_museum_door")
    yield tour_stop(mid + 104, floor)
    yield resident("npc_geppetto", "art_museum_geppetto", mid + 104, floor, h=70)
    yield prop("Director's register", "museum_register", mid + 138, floor - 88, 64, 88)
    yield from plaque("museum", mid, floor - 372, 364, [("title", "THE MUSEUM OF SUPERSEDED THINGS")])
    yield from hang(FEATURED, mid, floor - 192, 1.0)
    west = [gallery.title for gallery in reversed(WEST) if gallery.id != "museum_old_gates"]
    east = [gallery.title for gallery in EAST]
    for side, direction, lines in [
        ("west", -1, ["<  WEST WING", *west]),
        ("east", 1, ["EAST WING  >", *east]),
    ]:
        x = mid + direction * 414
        yield prop(f"{side} chandelier", "hylbert_chandelier", x - 60, floor - 448, 120, 96)
        for i, offset in enumerate((-158, 158)):
            yield prop(f"{side} column {i}", "museum_pillar", x + offset - 36, floor - 392, 72, 392)
        # Centre the directions on the velvet banner above the star.
        for i, text in enumerate(lines):
            yield sign(f"{i}_{side}", x, floor - 270 + 24*i - 12*(len(lines)-1), text, 208)
        yield prop(f"{side} bust", "history_bust", x - 48, floor - 120, 96, 120)


def storeroom(w, floor):
    yield wall_card("museum_wall", w, floor, top=floor - 448, depth=-12, repeat=5)
    yield tour_stop(w - 416, floor)
    yield from plaque("stores", w // 2, floor - 352, 320, [("title", "OPEN STORES   |   Reserve collection")])
    for i, key in enumerate(k for k in COLLECTION if k != FEATURED):
        x = 400 + i * 400
        if x != w // 2:
            yield prop(f"lamp {i}", "art_palace_catwalk_lamp_amber", x - 34, floor - 426, 68, 84)
        yield from hang(key, x, floor - 160, 1.1)
        yield prop(f"packing case {i}", "unfinished_shipping_crate", x - 74, floor - 72, 88, 72)
        yield prop(f"sea chest {i}", "unfinished_small_crate", x + 14, floor - 48, 60, 48)
        yield prop(f"small case {i}", "unfinished_small_crate", x - 150, floor - 48, 60, 48)
    yield prop("Packing bench", "art_easel", 42, floor - 126, 96, 126)
    yield prop("Shipping papers", "museum_register", w - 158, floor - 88, 64, 88)


FLOOR_FRONT = 3
WALL_BACK = -32


def wall_card(kind, width, floor, *, top=0, depth=WALL_BACK, repeat=1):
    """Cover the sides and the joints when the camera looks along the wall."""
    bleed = -depth * 2
    return entity("SceneryCard", -bleed, top - bleed, width + 2 * bleed, floor - top + bleed,
                  id=kind, kind=kind, depth=float(depth), repeat_x=repeat,
                  skirt=float(bleed), foot=0.998)


def floor_surface(name, width, floor, back, front):
    """Join the recessed wall to the front trim at the height of the feet."""
    return entity("SceneryCard", 0, floor, width, front - back, id=name, plane="xz",
                  kind="museum_inlay", depth=float(front), repeat_x=round(width / 192))


def steps(w, floor):
    yield wall_card("museum_light_table", w, floor)
    yield from plaque("strip", 284, 423, 280, [
        ("title", "EIGHT STEPS"),
        ("credit", "Goblin   2026-05   Opus 4.7"),
    ])
    yield prop("Take one", "museum_projector", 490, floor - 144, 144, 144)
    yield prop("The whole walk", "museum_goblin", 668, floor - 184, 184, 184)
    yield tour_stop(936, floor)
    yield from plaque("film", 1216, 421, 228, [("note", "8 drawings   /   0.76 seconds")])


def matinee(w, floor):
    yield tour_stop(566, floor)
    yield wall_card("museum_proscenium", w, floor)
    yield from plaque("matinee", w // 2, 204, 264, [
        ("title", "THE MATINEE   |   A new staging"),
        ("credit", "The Goblin and the Last Boss"),
    ])
    yield prop("The challenger", "museum_goblin", 263, 230, 272, 272)
    yield prop("The last boss", "museum_zeta", 630, 224, 272, 272)
    yield from plaque("challenger", 322, 204, 232, [
        ("label", "Goblin"), ("credit", "2026-05   Opus 4.7"),
    ])
    yield from plaque("phantom", 1020, 204, 208, [
        ("label", "AI Slop Zeta"), ("credit", f"2026-05   {MAY_ATTRIBUTION}"),
    ])
    yield ledge("Footlights", 176, 496, 928)
    yield prop("Projection booth", "museum_projector", 74, floor - 144, 144, 144)


def old_gates(w, floor):
    yield from gates.as_ron(gates.ring("Museum Old Gate", "museum_old_gate_zone", 96, floor, "the gate", shape="steel"))
    yield from gates.as_ron(gates.terminal("Museum Old Gate", "museum_gate_terminal", 400, floor, "steel"))
    yield from gates.as_ron(gates.ring("Museum Bronze Gate", "museum_bronze_gate_zone", 560, floor, "the gate", shape="round"))
    yield from gates.as_ron(gates.terminal("Museum Bronze Gate", "museum_bronze_terminal", 864, floor, "round"))
    yield from plaque("old_gate", 240, 180, 260, [
        ("title", "THE STEEL RING"), ("credit", "2026-09   Opus 5.5"),
        ("status", "STALE   /   Pass required"),
    ])
    yield from plaque("old_arch", 704, 180, 260, [
        ("title", "THE BRONZE ARCH"), ("credit", "2026-10   Opus 5.5"),
        ("status", "GILT   /   Pass required"),
    ])


def recovery(w, floor):
    yield pad("lounge_arrival", "from the old gates", 64, floor)
    yield from plaque("recovery", w // 2, floor - 248, 308, [
        ("title", "RECOVERY LOUNGE"), ("note", "Please sit until the room stops moving."),
    ])
    yield prop("Fern", "jean_parlour_fern", 144, floor - 104, 80, 104)
    yield prop("Sofa", "jean_parlour_sofa", w // 2 - 104, floor - 96, 208, 96)
    yield prop("Reading lamp", "household_floor_lamp", w // 2 + 128, floor - 132, 64, 132)
    yield prop("Clock", "jean_parlour_regulator", w - 168, floor - 168, 80, 168)


def orrery(w, floor):
    yield wall_card("museum_orrery", w, floor)
    mid = w // 2
    yield from plaque("orrery", mid, 680, 264, [
        ("title", "THE MISSING MODEL"),
        ("hint", "Please climb the exhibits."),
    ])
    yield tour_stop(mid, floor)
    for number, x, key, date, credit in [
        (0, 496, "zero", "2026-05", "Opus 4.7"),
        (2, w - 496, "two", "2026-05", MAY_ATTRIBUTION),
    ]:
        yield entity("SceneryCard", x-104, floor-268, 208, 200, id=key, kind="museum_case", depth=-8.0)
        yield prop(key, f"museum_{key}", x-64, floor-235, 128, 128)
        yield from plaque(key, x, floor-62, 224, [
            ("model", f"Player robot   v{number}"), ("credit", f"{date}   {credit}"),
        ])
    # The two approaches meet above the sun. The floor stays clear.
    for side in (-1, 1):
        for i in range(9):
            x = mid + side * (656 - i*56)
            y = floor - 64*(i+1)
            name = f"Orbit {side} {i}"
            yield prop(name, "museum_plinth", x-80, y, 160, 48)
            yield ledge(name, x-80, y, 160)
    yield ledge("Zenith", mid-128, 320, 256)
    yield prop("Crown", "museum_plinth", mid-128, 320, 256, 77)
    yield prop("Vacant", "museum_case", mid-104, 120, 208, 200)
    yield from plaque("one", mid, 165, 168, [
        ("model", "Player robot   v1"), ("status", "Never issued"),
    ])
    yield entity("ChestSpawn", mid-254, 326, 76, 58, name="Unclaimed warranty", reward="currency:101")


def early_works(w, floor):
    yield wall_card("museum_wall", w, floor, top=floor - 448, depth=-12, repeat=5)
    yield from plaque("early", w // 2, floor - 370, 300, [("title", "I. EARLY WORKS")])
    yield tour_stop(516, floor)
    # Keep the bottom rail of each picture above the visitors.
    for key, title, x, width, height, date, credit in [
        ("cart", "I. The first cart", 384, 270, 180, "2026-05", "Opus 4.7"),
        ("creator", "II. The Creator", 664, 144, 192, "2026-05", "Opus 4.7"),
        ("puppy_slug", "III. Puppy slug", 940, 228, 120, "2026-05", "Opus 4.7"),
        ("gnu_ton", "IV. GNU-ton", 1356, 288, 219, "2026-05", "Sonnet 4.6"),
    ]:
        yield prop(title, f"museum_{key}", x - width // 2, floor - 136 - height, width, height)
        yield from plaque(key, x, floor - 114, 240, [
            ("label", title), ("credit", f"{date}  {credit}"),
        ])


def procession(w, floor):
    entities = [tour_stop(128, floor), wall_card("museum_wall", w, floor, depth=-12, repeat=5)]
    entities.extend(plaque("pairs", w // 2, 116, 296, [("title", "THE ASCENT OF SPRITE")]))
    entities.extend(plaque("procession_credit", 1260, 116, 390, [
        ("source", "VI. Trace: Opus 4.6   /   Art: GPT 6.3-astra?"),
    ]))
    entities.append(sign("row_a", 110, 214, "A", 32))
    entities.append(sign("row_b", 110, 376, "B", 32))
    # Use the date of the design. Each credit follows its row in the picture.
    puppet = "2026-05  Opus 4.7"
    for index, (key, title, alice, bob) in enumerate([
        ("puppets", "I. Jointed puppets", puppet, puppet),
        ("tailors", "II. Coat and tool belt", puppet, puppet),
        ("satchels", "III. Satchels", "2026-07  GPT 5.6", "2026-07  GPT 5.6"),
        ("ivory", "IV. Coat and wrench", "2026-09  GPT 6-astra", "2026-10  Opus 5.5"),
        ("courier", "V. Long coat and scarf", "2026-10  Opus 5.5", "2026-12  GPT 6"),
        ("stride", "VI. In step", "2026-12  Opus 4.6", "2026-12  Opus 4.6"),
    ]):
        x = 176 + index * 208
        entities.append(prop(title, f"museum_{key}", x - 1, floor - 430, 210, 326))
        entities.extend(plaque(key, x + 104, floor - 84, 204, [
            ("label", title), ("alice", f"A   {alice}"), ("bob", f"B   {bob}"),
        ]))
    return entities


def first_morning(w, floor):
    return [
        prop("Diagnostic cart", "museum_wake_cart", 128, floor - 124, 192, 128),
        # Place the one-way surface along the top of the straw.
        ledge("Cart deck", 160, floor - 48, 96),
        prop("Neural console", "lab_neural_console", 336, 235, 128, 128),
        prop("The Creator", "museum_wake_creator", 416, floor - 88, 80, 96),
        prop("The scout", "museum_wake_scout", 496, floor - 56, 48, 56),
        prop("Genesis vat", "lab_genesis_vat", 560, 234, 128, 128),
        prop("Power core", "lab_power_core", 744, 238, 128, 128),
        tour_stop(660, floor),
        prop("Exhibit title", "village_dojo_sign_board", 302, 84, 420, 46),
        sign("morning_title", 512, 92, "THE FIRST MORNING   |   2026-05   Opus 4.7", 420),
    ]


@dataclass(frozen=True)
class Gallery:
    id: str
    title: str
    width: int
    contents: Callable[[int, int], Iterable[str]]
    scene: str = "interior_vaulted_hall"
    height: int = 640
    floor: int = 576
    zoom: float = 1.3
    view_lift: int = 130
    biome: str = "art"
    music: str = "artists_guild_chiaroscuro"
    trim: int = WALL
    theme: str = "art"
    colour: str = "#2A1E44"
    spawn: int = 120

    @property
    def balcony(self):
        return self.id in (HALL, STORE, EARLY)


# Keep the hall at x=0 when the reserve collection grows to the west.
STORES = Gallery(STORE, "Open Stores", 400 * len(COLLECTION), storeroom,
                 scene="", height=832, floor=768, zoom=1.22, view_lift=114)
WEST = [
    Gallery("museum_old_gates", "Old Gates (pass)", 1088, old_gates, scene="interior_vaulted_library", spawn=496),
    Gallery("museum_recovery", "Recovery Lounge", 832, recovery, scene="interior_lancet_gallery"),
    Gallery("museum_orrery", "The Missing Model", 1536, orrery, scene="", height=1024,
            floor=960, spawn=1352, zoom=1.1, view_lift=88),
    Gallery("museum_matinee", "The Matinee", 1280, matinee, scene="", zoom=1.35, view_lift=140),
    Gallery("museum_steps", "Eight Steps", 1536, steps, scene="", zoom=1.4, view_lift=150),
    STORES,
]
EAST = [
    Gallery(EARLY, "Early Works", 1728, early_works, scene="",
            height=832, floor=768, zoom=1.24, view_lift=126),
    Gallery(PAIRS, "The Ascent of Sprite", 1600, procession, scene="", zoom=1.4, view_lift=150),
    Gallery(MORNING, "The First Morning", 1024, first_morning, scene="", height=384, floor=352,
            zoom=1.0, view_lift=84, biome="lab", music="tech_bros_disruption", trim=32, theme=MORNING,
            colour="#081E2C", spawn=72),
]


ROOMS = [*WEST, Gallery(HALL, "Grand Hall", 1728, grand_hall, scene="", spawn=864,
                      height=832, floor=768, zoom=1.26, view_lift=144), *EAST]


def galleries():
    left = -sum(room.width for room in WEST)
    for index, gallery in enumerate(ROOMS):
        rid, w, h, floor = gallery.id, gallery.width, gallery.height, gallery.floor
        trim = gallery.trim
        entities = [
            entity("Solid", 0, floor, w, h - floor, name="floor", color="#00000000")
            if gallery.biome == "art" else solid("floor", 0, floor, w, h - floor),
            entity("Solid", 0, 0, w, 32, name="ceiling", color="#00000000")
            if gallery.biome == "art" else solid("ceiling", 0, 0, w, 32),
            start(rid, gallery.spawn, floor),
        ]
        if gallery.balcony:
            entities.extend(mezzanine(w, floor))
        for side, step, opposite in [("west", -1, "east"), ("east", 1, "west")]:
            neighbor = index + step
            opening = 0
            # A visitor can leave the collection without a pass. There is no way in from the lounge.
            if rid == "museum_old_gates" and side == "east":
                opening = 160
                entities.append(entity("LoadingZone", w - WALL, floor - opening, WALL, opening,
                                       id="museum_old_gates_east", name="Recovery Lounge", activation="EdgeExit",
                                       target_room="museum_recovery", target_zone="lounge_arrival", bidirectional=False))
            elif 0 <= neighbor < len(ROOMS) and ROOMS[neighbor].id != "museum_old_gates":
                target = ROOMS[neighbor]
                opening = 160
                entities.append(edge(f"{rid}_{side}", target.title, 0 if step < 0 else w - WALL, floor,
                                     target.id, f"{target.id}_{opposite}", h=opening))
            x = 0 if step < 0 else w - trim
            wall_top = 32
            if gallery.balcony and ROOMS[neighbor].balcony:
                upper = floor - 448
                entities.append(edge(f"{rid}_{side}_upper", target.title, x, upper,
                                     target.id, f"{target.id}_{opposite}_upper", h=160))
                entities.append(solid(f"{side}_arch", x, 32, trim, upper - 160 - 32))
                wall_top = upper
            entities.append(solid(f"{side}_wall", x, wall_top, trim, floor - opening - wall_top))
        if gallery.biome == "art":
            entities.append(entity("SceneryCard", 0, 0, w, 32, id="cornice",
                                   kind="museum_inlay", depth=float(FLOOR_FRONT), repeat_x=round(w / 128)))
            entities.append(floor_surface("floor_surface", w, floor, WALL_BACK, FLOOR_FRONT))
            entities.append(entity("SceneryCard", 0, floor, w, h - floor, id="inlay",
                                   kind="museum_inlay", depth=float(FLOOR_FRONT), repeat_x=round(w / 192)))
        entities.extend(gallery.contents(w, floor))
        yield rid, room(rid, entities, at=(left, 576 - floor), size=(w, h),
                        biome=gallery.biome, bg=gallery.colour, music=gallery.music,
                        zoom=gallery.zoom, view_lift=gallery.view_lift, generator=GENERATOR, parallax_theme=gallery.theme,
                        extra=f'\n    backdrop: "{gallery.scene}",' if gallery.scene else "")
        left += w


def main():
    paths = []
    for rid, spec_text in galleries():
        spec = Path(tempfile.gettempdir()) / f"{rid}.ron"
        spec.write_text(spec_text)
        paths.append(spec)
        print(spec)
    if "--apply" not in sys.argv:
        return 0
    # Move the outer rooms first so that each wing can grow.
    order = paths[:len(WEST)] + paths[len(WEST):][::-1]
    return (ensure_world(WORLD, 2100000)
            or make_rooms(WORLD, order)
            or run("validate", str(WORLD))[0])


if __name__ == "__main__":
    sys.exit(main())
