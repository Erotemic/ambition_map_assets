"""Build the Museum of Superseded Things. Use --apply to write the LDtk file."""

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tools/ambition_ldtk_tools/specs"))

from district_kit import (
    WALL, WORLDS, door, ensure_world, make_rooms, prop, resident, room, run, sign, solid, start,
)

WORLD = WORLDS / "museum.ldtk"
GENERATOR = Path(__file__).resolve().relative_to(ROOT).as_posix()


def first_gallery():
    rid = "museum_first_gallery"
    w, h, floor = 1728, 640, 576
    entities = [
        solid("floor", 0, floor, w, h - floor),
        solid("ceiling", 0, 0, w, 32),
        solid("west_wall", 0, 32, WALL, floor - 32),
        solid("east_wall", w - WALL, 32, WALL, floor - 32),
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
                music="artists_guild_chiaroscuro", title="THE MUSEUM OF SUPERSEDED THINGS", generator=GENERATOR)


def main():
    spec = Path(tempfile.gettempdir()) / "museum_first_gallery.ron"
    spec.write_text(first_gallery())
    print(spec)
    if "--apply" not in sys.argv:
        return 0
    return (ensure_world(WORLD, 2100000)
            or make_rooms(WORLD, [spec], keep_position=True)
            or run("validate", str(WORLD))[0])


if __name__ == "__main__":
    sys.exit(main())
