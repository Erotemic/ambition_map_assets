"""Build the Museum of Superseded Things. Use --apply to write the LDtk file."""

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools/ambition_ldtk_tools/specs"))

from district_kit import (
    WALL, WORLDS, door, edge, ensure_world, make_rooms, prop, resident, room, run, sign, solid, start,
)

WORLD = WORLDS / "museum.ldtk"
GENERATOR = Path(__file__).resolve().relative_to(ROOT).as_posix()


FIRST = "museum_first_gallery"
PAIRS = "museum_alice_and_bob"
FIRST_WIDTH = 1728


def first_gallery():
    rid = FIRST
    w, h, floor = FIRST_WIDTH, 640, 576
    entities = [
        solid("floor", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, floor - 32),
        solid("east_wall", w - WALL, 32, WALL, floor - 32 - 160),
        edge("gallery_east", "Alice and Bob", w - WALL, floor, PAIRS, "pairs_west", h=160),
        door("museum_studio_door", "back to the Curator's studio", 48, floor,
             "art_curators_studio", "studio_museum_door"),
        start(rid, 152, floor),
        resident("npc_geppetto", "art_museum_geppetto", 250, floor, h=70),
    ]
    # Keep the bottom rail of each picture above the visitors.
    for key, title, x, width, height in [
        ("cart", "I. The first cart", 444, 270, 180),
        ("creator", "II. The Creator", 724, 144, 192),
        ("puppy_slug", "III. Puppy slug", 1000, 228, 120),
        ("gnu_ton", "IV. GNU-ton", 1416, 402, 306),
    ]:
        entities.append(prop(title, f"museum_{key}", x - width // 2, floor - 136 - height, width, height))
        entities.append(sign(f"label_{key}", x, floor - 126, title, 224))
    return room(rid, entities, at=(0, 0), size=(w, h), biome="art", bg="#2A1E44",
                music="artists_guild_chiaroscuro", title="THE MUSEUM OF SUPERSEDED THINGS", zoom=1.7, generator=GENERATOR)


def procession():
    w, h, floor = 1344, 640, 576
    entities = [
        solid("floor", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, floor - 32 - 160),
        solid("east_wall", w - WALL, 32, WALL, floor - 32),
        edge("pairs_west", "First gallery", 0, floor, FIRST, "gallery_east", h=160),
        start(PAIRS, 120, floor),
    ]
    entities.append(prop("Exhibit title", "village_dojo_sign_board", 524, 178, 296, 36))
    entities.append(sign("pairs_title", 672, 184, "ALICE AND BOB  |  IN STEP", 296))
    for index, (key, title) in enumerate([
        ("puppets", "I. Jointed puppets"),
        ("tailors", "II. Coat and tool belt"),
        ("satchels", "III. Satchels"),
        ("ivory", "IV. White coat and wrench"),
        ("stride", "V. In step"),
    ]):
        x = 172 + index * 200
        entities.append(prop(title, f"museum_{key}", x - 1, floor - 352, 202, 248))
        entities.append(prop(f"board_{key}", "village_dojo_sign_board", x, floor - 112, 200, 34))
        entities.append(sign(f"label_{key}", x + 100, floor - 100, title, 200))
    return room(PAIRS, entities, at=(FIRST_WIDTH, 0), size=(w, h), biome="art", bg="#2A1E44",
                music="artists_guild_chiaroscuro", zoom=1.85, generator=GENERATOR)


def main():
    paths = []
    for rid, build in ((FIRST, first_gallery), (PAIRS, procession)):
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
