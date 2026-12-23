"""Build the Museum of Superseded Things. Use --apply to write the LDtk file."""

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools/ambition_ldtk_tools/specs"))

from district_kit import (
    WALL, WORLDS, door, edge, ensure_world, entity, make_rooms, prop, resident, room, run, sign, solid, start,
)

WORLD = WORLDS / "museum.ldtk"
GENERATOR = Path(__file__).resolve().relative_to(ROOT).as_posix()


FIRST = "museum_first_gallery"
PAIRS = "museum_alice_and_bob"
PAIRS_TITLE = "The Ascent of Sprite"
MORNING = "museum_first_morning"
FIRST_WIDTH = 1728
PAIRS_WIDTH = 1344


def plaque(key, x, y, width, lines):
    # The board keeps its aspect ratio. Give each line its own board.
    for index, (name, text) in enumerate(lines):
        row = y + index * 25
        yield prop(f"board_{name}_{key}", "village_dojo_sign_board", x - width // 2, row - 12, width, 34)
        yield sign(f"{name}_{key}", x, row, text, width)


def first_gallery():
    rid = FIRST
    w, h, floor = FIRST_WIDTH, 640, 576
    entities = [
        solid("floor", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, floor - 32),
        solid("east_wall", w - WALL, 32, WALL, floor - 32 - 160),
        edge("gallery_east", PAIRS_TITLE, w - WALL, floor, PAIRS, "pairs_west", h=160),
        door("museum_studio_door", "back to the Curator's studio", 48, floor,
             "art_curators_studio", "studio_museum_door"),
        start(rid, 152, floor),
        resident("npc_geppetto", "art_museum_geppetto", 250, floor, h=70),
    ]
    # Keep the bottom rail of each picture above the visitors.
    for key, title, x, width, height, date, credit in [
        ("cart", "I. The first cart", 444, 270, 180, "2026-05-16", "Claude Opus 4.7"),
        ("creator", "II. The Creator", 724, 144, 192, "2026-05-16", "Claude Opus 4.7"),
        ("puppy_slug", "III. Puppy slug", 1000, 228, 120, "2026-05-23", "Claude Opus 4.7"),
        ("gnu_ton", "IV. GNU-ton", 1416, 402, 306, "2026-05-18", "Claude Sonnet 4.6"),
    ]:
        entities.append(prop(title, f"museum_{key}", x - width // 2, floor - 136 - height, width, height))
        entities.extend(plaque(key, x, floor - 126, 224, [
            ("label", title), ("credit", f"{date}  {credit}"),
        ]))
    return room(rid, entities, at=(0, 0), size=(w, h), biome="art", bg="#2A1E44",
                music="artists_guild_chiaroscuro", title="THE MUSEUM OF SUPERSEDED THINGS", zoom=1.7, generator=GENERATOR)


def procession():
    w, h, floor = PAIRS_WIDTH, 640, 576
    entities = [
        solid("floor", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, floor - 32 - 160),
        solid("east_wall", w - WALL, 32, WALL, floor - 32 - 160),
        edge("pairs_east", "The First Morning", w - WALL, floor, MORNING, "morning_west", h=160),
        edge("pairs_west", "First gallery", 0, floor, FIRST, "gallery_east", h=160),
        start(PAIRS, 120, floor),
    ]
    entities.append(prop("Exhibit title", "village_dojo_sign_board", 524, 124, 296, 36))
    entities.append(sign("pairs_title", 672, 130, PAIRS_TITLE.upper(), 296))
    entities.append(sign("row_a", 190, 175, "A", 32))
    entities.append(sign("row_b", 190, 291, "B", 32))
    # Use the date of the design. Each credit follows its row in the picture.
    puppet = "2026-05-21  Opus 4.7"
    for index, (key, title, alice, bob) in enumerate([
        ("puppets", "I. Jointed puppets", puppet, puppet),
        ("tailors", "II. Coat and tool belt", puppet, puppet),
        ("satchels", "III. Satchels", "2026-07-12  GPT-5.6", "2026-07-12  GPT-5.6"),
        ("ivory", "IV. White coat and wrench", "2026-09-05  GPT-6 Astra", "2026-10-05  Opus 5.5"),
        ("stride", "V. In step", "2026-10-25  Opus 5.5", "2026-12-19  GPT-6"),
    ]):
        x = 172 + index * 200
        entities.append(prop(title, f"museum_{key}", x - 1, floor - 406, 202, 248))
        entities.extend(plaque(key, x + 100, floor - 154, 200, [
            ("label", title), ("alice", f"A   {alice}"), ("bob", f"B   {bob}"),
        ]))
    return room(PAIRS, entities, at=(FIRST_WIDTH, 0), size=(w, h), biome="art", bg="#2A1E44",
                music="artists_guild_chiaroscuro", zoom=1.85, generator=GENERATOR)


def first_morning():
    # The floor in 8e0efb6e09 is 352 px below the top of the room.
    w, h, floor = 1024, 384, 352
    entities = [
        solid("floor", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, WALL),
        solid("west_wall", 0, WALL, WALL, floor - WALL - 160),
        solid("east_wall", w - WALL, WALL, WALL, floor - WALL),
        edge("morning_west", PAIRS_TITLE, 0, floor, PAIRS, "pairs_east", h=160),
        start(MORNING, 72, floor),
        prop("Diagnostic cart", "museum_wake_cart", 120, floor - 124, 192, 128),
        # Place the one-way surface along the top of the straw.
        entity("MovingPlatform", 152, floor - 50, 96, 16, id="morning_cart_deck",
               name="Cart deck", speed=0.0, visual="none", one_way=True),
        prop("Neural console", "lab_neural_console", 336, 235, 128, 128),
        prop("The Creator", "museum_wake_creator", 416, floor - 88, 80, 96),
        prop("The scout", "museum_wake_scout", 496, floor - 56, 48, 56),
        prop("Genesis vat", "lab_genesis_vat", 560, 234, 128, 128),
        prop("Power core", "lab_power_core", 744, 238, 128, 128),
        resident("npc_geppetto", "art_museum_morning", 924, floor, h=70),
        prop("Exhibit title", "village_dojo_sign_board", 302, 48, 420, 46),
        sign("morning_title", 512, 54, "THE FIRST MORNING   |   2026-05-16   Claude Opus 4.7", 420),
    ]
    return room(MORNING, entities, at=(FIRST_WIDTH + PAIRS_WIDTH, 576 - floor),
                size=(w, h), biome="lab", bg="#081E2C",
                music="tech_bros_disruption", zoom=1.85, generator=GENERATOR,
                extra='\n    backdrop: "museum_first_morning",')


def main():
    paths = []
    for rid, build in ((FIRST, first_gallery), (PAIRS, procession), (MORNING, first_morning)):
        spec = Path(tempfile.gettempdir()) / f"{rid}.ron"
        spec.write_text(build())
        paths.append(spec)
        print(spec)
    if "--apply" not in sys.argv:
        return 0
    return (ensure_world(WORLD, 2100000)
            or make_rooms(WORLD, paths, keep_position=True)
            or run("validate", str(WORLD))[0])


if __name__ == "__main__":
    sys.exit(main())
