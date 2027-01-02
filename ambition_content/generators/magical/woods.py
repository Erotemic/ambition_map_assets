"""The Low Wood of the Magical dimension: left and down from the gate.

The leaves close over it, so it lies under the garden and the dell and is not a
cave. Three rooms, and each joins two others:

- `magical_low_wood`: down the hatch at the garden's west end. Its east end is
  the west end of the Starless Hollow, at the same floor.
- `magical_under_pond`: west of it and twice as deep, under the lily pond. The
  boughs are a stair from its floor to a root that comes up beside the pond.
- `magical_old_oak`: under the Low Wood. In from the foot of the pond, and up
  a root to the Low Wood.

The quest is `fallen_stars` (`quests.ron`): three stars fell in the pond and
went on falling. Each sleeps in a room of its own until the player wakes it,
and then it is on a lily pad (`world.flag_set woods_star_*`). No toadstools or
mushrooms.
"""

from district_kit import WALL, edge, entity, ledge, prop, room, sign, solid, start
from district_scenery import piece
from town_kit import scaled, unseen

LOW, UNDER, OAK = "magical_low_wood", "magical_under_pond", "magical_old_oak"
FLOOR, H = 576, 640
LOW_AT, LOW_W = (-1024, 768), 2048
UNDER_AT, UNDER_W, UNDER_H, UNDER_FLOOR = (-2560, 768), 1536, 1280, 1216
OAK_AT, OAK_W = (-1024, 1408), 2048
#: The holes over the wood, 64 wide, by the x of the room that each is in.
GARDEN_HATCH, DELL_ROOT, OAK_ROOT = (96, 160), (96, 160), (1696, 1760)
#: The shelf of the pond's room, level with the Low Wood.
SHELF_X = 1180
#: The stair of boughs, from the bottom: (x, top, width).
BOUGHS = ((420, 1136, 160), (180, 1056, 176), (400, 976, 176), (660, 896, 176), (880, 816, 160), (1040, 736, 128), (1090, 656, 80),
          (860, 560, 176), (620, 480, 176), (380, 400, 160), (600, 320, 176))
STARS = ("gold", "pink", "mint")
BIOME, BACKDROP, MUSIC, BG = "forest", "forest_blossom_walk", "sparse_theme", "#2E4A52"


def canopy(w):
    """The leaves over a room, in front of its top."""
    return [prop("canopy", "woods_canopy", 0, 0, w, 176)]


def shaft(name, x0, zone, label, to_room, to_zone):
    return entity("LoadingZone", x0, 0, 64, 16, id=zone, name=label, activation="EdgeExit", target_room=to_room, target_zone=to_zone, bidirectional=True)


def sleeper(colour, x, floor):
    """A star that sleeps here until it is woken, and the talk with it."""
    gone = f"not world.flag_set woods_star_{colour}"
    return [prop(f"star_{colour}", f"woods_star_{colour}", x - 32, floor - 54, 64, 54, present_when=gone),
            entity("Switch", x - 32, floor - 54, 64, 54, id=f"woods_star_{colour}", name=f"the {colour} star", prompt="Wake the star", target_encounter="",
                   dialogue_id=f"woods_star_{colour}", prop=f"star_{colour}", present_when=gone)]


def on_the_pond(pads, top):
    """The stars that came home, one on each lily pad."""
    return [prop(f"pond_star_{colour}", f"woods_star_{colour}", x + 10, top - 38, 44, 38, present_when=f"world.flag_set woods_star_{colour}") for colour, x in zip(STARS, pads)]


def wisp(rid, n, x, y):
    return entity("EnemySpawn", x, y, 38, 38, name=f"{rid}_wisp_{n}", brain="combatant", character_id="will_o_the_wisp", respawn="OnRoomReenter")


def slop(rid, n, x, floor):
    return entity("EnemySpawn", x - 18, floor - 36, 36, 36, name=f"{rid}_npc_ai_slop_{n}", brain="combatant", character_id="npc_ai_slop", respawn="OnRoomReenter")


def chest(name, reward, x, floor):
    return entity("ChestSpawn", x - 38, floor - 58, 76, 58, name=name, reward=reward)


def _room(rid, e, at, size, title, generator, climbs=()):
    paint = [("Climbable", 1, (x + 16, y0), (32, y1 - y0)) for x, y0, y1 in climbs]
    return rid, room(rid, e, at=at, size=size, biome=BIOME, backdrop=BACKDROP, music=MUSIC, bg=BG, title=title, generator=generator, dangerous=True, paint=paint)


def low_wood(generator, garden, hollow):
    rid, w = LOW, LOW_W
    hatch, root = GARDEN_HATCH[0] - LOW_AT[0], OAK_ROOT
    e = [
        *[scaled(kind, x, FLOOR, high) for kind, x, high in (("fantasy_forest_old_oak", 300, 520), ("fantasy_forest_leaning_oak", 760, 500), ("fantasy_forest_beech", 1320, 540),
                                                            ("fantasy_forest_spreading_oak", 1800, 480))],
        *[scaled("fantasy_forest_ferns", x, FLOOR, 54) for x in (120, 560, 980, 1560)], scaled("fantasy_forest_fallen_log", 900, FLOOR, 60), scaled("fantasy_forest_stump", 1480, FLOOR, 50),
        solid("floor_west", 0, FLOOR, root[0], H - FLOOR), solid("floor_east", root[1], FLOOR, w - root[1], H - FLOOR), ledge("root_hatch", root[0], FLOOR, 64),
        unseen(solid("over_west", 0, 0, hatch, WALL)), unseen(solid("over_east", hatch + 64, 0, w - hatch - 64, WALL)),
        shaft("hatch", hatch, "low_wood_hatch", "up to the gate garden", garden, "garden_wood_hatch"),
        entity("LoadingZone", root[0], H - 16, 64, 16, id="low_wood_root", name="down the root", activation="EdgeExit", target_room=OAK, target_zone="old_oak_root", bidirectional=True),
        unseen(solid("west_over", 0, WALL, WALL, FLOOR - 112)), unseen(solid("east_over", w - WALL, WALL, WALL, FLOOR - 112)),
        edge("low_wood_west", "west, under the pond", 0, FLOOR, UNDER, "under_pond_east"), edge("low_wood_east", "east, where the stars go", w - WALL, FLOOR, hollow, "hollow_west"),
        # A road of boughs over the floor, and the gold star at its west end.
        *[ledge(f"bough_{n}", x, y, wide) for n, (x, y, wide) in enumerate(((880, 496, 144), (680, 416, 160), (430, 352, 176), (180, 288, 192), (1000, 384, 160), (1260, 320, 192), (1500, 400, 144)))],
        *sleeper("gold", 270, 288), chest("a squirrel's whole winter", "currency:60", 1356, 320),
        sign("low_wood_sign", hatch + 150, FLOOR - 210, "THE LOW WOOD: the sky is upstairs", 330), sign("low_wood_root_sign", root[0] + 32, FLOOR - 120, "FURTHER DOWN", 150),
        slop(rid, 1, 620, FLOOR), slop(rid, 2, 1420, FLOOR), wisp(rid, 1, 1120, 290), start(rid, hatch + 110, FLOOR),
    ]
    return _room(rid, [*e, *canopy(w)], LOW_AT, (w, H), "THE LOW WOOD", generator, ((hatch, 0, FLOOR), (root[0], FLOOR - 64, H)))


def under_pond(generator, dell, dell_x):
    rid, w, h, g = UNDER, UNDER_W, UNDER_H, UNDER_FLOOR
    root = DELL_ROOT[0] + dell_x - UNDER_AT[0]
    e = [
        *[scaled(kind, x, floor, high) for kind, x, floor, high in (("fantasy_forest_beech", 300, g, 1000), ("fantasy_forest_old_oak", 820, g, 760), ("fantasy_forest_leaning_oak", 1180, g, 520),
                                                                   ("fantasy_forest_oak", 1400, FLOOR, 420))],
        piece("woods_pond_roots", 988, 0, px=2), *[scaled("fantasy_forest_ferns", x, g, 54) for x in (110, 620, 1020)], scaled("fantasy_forest_fallen_log", 700, g, 60),
        solid("floor", 0, g, w, h - g), solid("shelf", SHELF_X, FLOOR, w - SHELF_X, 64), unseen(solid("west_wall", 0, 0, WALL, g)),
        unseen(solid("over_west", 0, 0, root, WALL)), unseen(solid("over_east", root + 64, 0, w - root - 64, WALL)),
        unseen(solid("east_over", w - WALL, WALL, WALL, FLOOR - 112)), solid("east_bank", w - WALL, FLOOR + 64, WALL, g - 96 - FLOOR - 64),
        shaft("root", root, "under_pond_root", "up the root to the dell", dell, "dell_root"),
        edge("under_pond_east", "east to the Low Wood", w - WALL, FLOOR, LOW, "low_wood_west"), edge("under_pond_foot", "east, among the roots", w - WALL, g, OAK, "old_oak_west"),
        *[ledge(f"bough_{n}", x, y, wide) for n, (x, y, wide) in enumerate(BOUGHS)],
        *sleeper("pink", 268, 1056), chest("a coin for every wish", "currency:90", 460, 400),
        sign("under_pond_sign", 1330, FLOOR - 190, "UNDER THE POND: please do not pull the plug", 400),
        slop(rid, 1, 560, g), slop(rid, 2, 1100, g), wisp(rid, 1, 640, 700), wisp(rid, 2, 300, 250), start(rid, w - 130, FLOOR),
    ]
    # The root hangs from the pond's bank to the top bough.
    return _room(rid, [*e, *canopy(w)], UNDER_AT, (w, h), "UNDER THE POND", generator, ((root, 0, 560),))


def old_oak(generator):
    rid, w = OAK, OAK_W
    root = OAK_ROOT[0]
    e = [
        *[scaled(kind, x, FLOOR, high) for kind, x, high in (("fantasy_forest_oak", 180, 460), ("hill_woods_hollow_oak", 820, 500), ("fantasy_forest_leaning_oak", 1380, 480), ("fantasy_forest_oak", 1880, 500))],
        *[scaled("fantasy_forest_ferns", x, FLOOR, 54) for x in (330, 1160, 1560)], scaled("fantasy_forest_stump", 470, FLOOR, 50),
        solid("floor", 0, FLOOR, w, H - FLOOR), unseen(solid("over_west", 0, 0, root, WALL)), unseen(solid("over_east", root + 64, 0, w - root - 64, WALL)),
        unseen(solid("west_over", 0, WALL, WALL, FLOOR - 112)), solid("east_bank", w - WALL, WALL, WALL, FLOOR - WALL),
        shaft("root", root, "old_oak_root", "up the root to the Low Wood", LOW, "low_wood_root"), edge("old_oak_west", "west, to the foot of the pond", 0, FLOOR, UNDER, "under_pond_foot"),
        *[ledge(f"bough_{n}", x, y, wide) for n, (x, y, wide) in enumerate(((1120, 496, 144), (1300, 416, 144), (1080, 336, 160), (720, 288, 240), (420, 352, 176), (240, 432, 144), (80, 504, 128)))],
        *sleeper("mint", 840, 288), chest("what the oak was keeping", "health:3", 510, 352),
        sign("old_oak_sign", 820, FLOOR - 120, "THE OLD OAK (knock; it is hollow, not rude)", 400),
        slop(rid, 1, 560, FLOOR), slop(rid, 2, 1240, FLOOR), slop(rid, 3, 1500, FLOOR), wisp(rid, 1, 1180, 230), start(rid, 130, FLOOR),
    ]
    return _room(rid, [*e, *canopy(w)], OAK_AT, (w, H), "THE OLD OAK", generator, ((root, 0, FLOOR),))
