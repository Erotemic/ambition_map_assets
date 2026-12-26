"""The speedway on the West Salt Plain: a rocket sled, and what is under it.

The plain is flat, so people race on it. A sled goes along a low trestle on
its own timetable. Two arches of salt stand over the rails: a rider crouches,
or the arch sweeps the rider off. The road goes under the trestle.

There is a crack in the road. It is not much of a crack, but it goes down to a
cavern where the salt has grown into beams as long as a train. A traveler
lands where two of them meet. One goes down to the west, and the other up to
the shaft that is the way out.

The art is `targets/props/frontier_salt_speedway.py`; the numbers are its.
"""

from district_kit import entity, ledge, prop, sign

import landforms
import rail_line

RID = rail_line.WEST_SALT
WIDTH = 4096
#: The foot of the view.
HEIGHT = 2176
BIOME = "frontier_salt"
ROAD = 1408

#: The trestle: its deck, its ends, and the length of a part of it.
TRESTLE = 1248
TRACK = (640, 3712)
BENT = 512
#: The steps at each end of it.
STEPS = ((512, 576), (3712, 3776))
#: The sled: its top, its length, where its middle stands at each end, how
#: long it waits there, and its speed.
SLED_TOP, SLED = TRESTLE - 32, 160
SLED_STOPS, SLED_WAIT, SLED_SPEED = (752, 3600), 4, 720
#: The arches over the rails, and the foot of each one's beam: a rider who
#: crouches passes under it.
ARCHES = (1680, 2640)
ARCH_BEAM, ARCH_FOOT = SLED_TOP - 120, SLED_TOP - 40

#: The crack, the cavern, and the way out of it.
CRACK = (1968, ROAD, 2064, 1536)
CAVERN = (1120, 1536, 2912, 2080)
WAY_OUT = (2736, ROAD, 2832, 1536)
SKYLINE = ((0, ROAD),)
HOLLOWS = (CRACK, CAVERN, WAY_OUT)
#: The great crystals, one line from west to east: up from the floor, level
#: under the crack, up again, and level at the shaft.
CRYSTALS = ((1248, 2080), (1936, 1776), (2112, 1776), (2656, 1600), (2720, 1600))

#: The timekeeper's tower, from the road up to the rails.
TOWER = 288
WALKS = (
    *((TOWER + (0 if n % 2 else 96), y, 80) for n, y in enumerate(range(1344, 767, -64))),
    # From the floor of the cavern, past the end of the crystals, to the road.
    *((WAY_OUT[0] + 8, y, 80) for y in (2016, 1952, 1888, 1824, 1760, 1696, 1632, 1584, 1536, 1472, ROAD)),
)

#: The boards by the road: `(name, x, words)` of the low ones, which stand
#: under the trestle, and `(name, x, width, words)` of the others.
LOW_SIGNS = (("speed_sign_crack", 1872, "SMALL CRACK"), ("hermit_sign", 2944, "NEIGHBOR 3 OF 3"))
SIGNS = (
    ("speed_sign_west", 152, 304, "SPEEDWAY. FASTEST MILE ON SALT"),
    ("speed_sign_east", 3936, 304, "FINISH. THE BRAKES ARE A SUGGESTION"),
)


def viaduct():
    return [prop(f"rail_span_{x}", "frontier_belt_rail_span", x, 708, 512, 700) for x in range(0, WIDTH, 512)]


def trestle():
    x0, x1 = TRACK
    middle = SLED_STOPS[0]
    return [
        *(prop(f"trestle_{x}", "frontier_salt_trestle", x, TRESTLE - 8, BENT, ROAD - TRESTLE + 8) for x in range(x0, x1, BENT)),
        rail_line.hidden("speedway_deck", x0, TRESTLE, x1 - x0),
        *(part for side, xs in zip(("west", "east"), STEPS) for n, x in enumerate(xs) for part in (
            prop(f"trestle_step_{side}_{n}", f"frontier_salt_step_{_tall(side, n)}", x, ROAD - _tall(side, n), 64, _tall(side, n)),
            rail_line.hidden(f"trestle_step_{side}_{n}", x, ROAD - _tall(side, n), 64, _tall(side, n), one_way=False))),
        entity("KinematicPath", middle, SLED_TOP, 16, 16, name="rocket_sled path", id="rocket_sled_path", speed=SLED_SPEED, mode="Shuttle",
               points=";".join(f"{x},{SLED_TOP + 8},{SLED_WAIT}" for x in SLED_STOPS)),
        entity("MovingPlatform", middle - SLED // 2, SLED_TOP, SLED, 16, id="rocket_sled", name="the rocket sled",
               path_id="rocket_sled_path", one_way=True, visual="frontier_salt_sled"),
        *(part for x in ARCHES for part in (
            prop(f"salt_arch_{x}", "frontier_salt_arch", x - 128, ARCH_BEAM - 40, 256, ROAD - ARCH_BEAM + 40),
            rail_line.hidden(f"salt_arch_{x}", x - 48, ARCH_BEAM, 96, ARCH_FOOT - ARCH_BEAM, one_way=False))),
        *(landforms.find(f"a coin on the straight {n}", "currency:10", x, SLED_TOP) for n, x in enumerate((1280, 2160, 3120), 1)),
    ]


def _tall(side, n):
    """The height of a step beside the trestle: the nearer one is the higher."""
    return 112 if (side == "west") == bool(n) else 56


def cavern():
    x0, y0, x1, y1 = CAVERN
    made = [
        prop("cavern_back", "frontier_salt_cavern", x0, y0, x1 - x0, y1 - y0),
        prop("crack_back", "frontier_salt_crack", CRACK[0], ROAD, CRACK[2] - CRACK[0], CRACK[3] - ROAD),
        prop("way_out_back", "frontier_salt_way_out", WAY_OUT[0], ROAD, WAY_OUT[2] - WAY_OUT[0], WAY_OUT[3] - ROAD),
    ]
    foot, knee, landing, top, end = CRYSTALS
    made += [
        prop("great_crystal_west", "frontier_salt_beam_west", foot[0] - 48, knee[1] - 24, knee[0] - foot[0] + 96, 424),
        prop("great_crystal_east", "frontier_salt_beam_east", landing[0] - 48, top[1] - 24, top[0] - landing[0] + 96, 296),
        prop("great_crystal_landing", "frontier_salt_beam_landing", knee[0] - 32, knee[1] - 8, landing[0] - knee[0] + 64, 72),
        prop("great_crystal_end", "frontier_salt_beam_end", top[0] - 24, top[1] - 8, end[0] - top[0] + 40, 56),
        entity("SurfaceChain", foot[0], top[1], 16, 16, name="the great crystals", fill=False, visual="none",
               points="; ".join(f"{x},{y}" for x, y in CRYSTALS)),
    ]
    return [
        *made,
        landforms.chest("what fell down the crack", "currency:110", 1136, y1),
        landforms.enemy("cavern_bismuth", "bismuth_elemental", 2360, y1, 44, 64),
        landforms.enemy("cavern_salt", "salt_elemental", 2620, y1, 44, 64),
        landforms.find("a flask in the cavern", "health:2", 2860, y1),
        landforms.find("a coin on the great crystal", "currency:10", 2400, 1660),
    ]


def life():
    return [
        prop("timekeeper", "frontier_salt_tower", TOWER - 16, 744, 208, ROAD - 744),
        prop("timekeeper_flag", "frontier_salt_flag", TOWER + 122, 737, 58, 48),
        prop("grandstand", "frontier_salt_stand", 896, ROAD - 128, 320, 128),
        prop("grandstand_bunting", "frontier_salt_bunting", 1074, ROAD - 122, 128, 46),
        *(ledge(f"grandstand_{n}", 896 + 80 * n, ROAD - 32 * (n + 1), 320 - 80 * n) for n in range(3)),
        prop("hermitage", "frontier_salt_hermitage", 3008, ROAD - 112, 192, 112),
        entity("NpcSpawn", 3216, ROAD - 56, 56, 56, character_id="hermit_crab", brain_override="stand_still"),
        landforms.chest("the timekeeper's lunch", "currency:80", TOWER + 98, 768),
        landforms.enemy("speedway_bandit", "one_armed_bandit", 1360, ROAD, 48, 70),
        landforms.enemy("speedway_vulture", "vulture", 2420, 1040, 60, 66),
        landforms.enemy("speedway_sodium", "sodium_elemental", 3420, ROAD, 40, 60),
        *(part for name, x, text in LOW_SIGNS for part in (
            prop(f"{name}_board", "frontier_salt_board_low", x - 88, ROAD - 104, 176, 104),
            sign(name, x, ROAD - 96, text, 176))),
        *(part for name, x, wide, text in SIGNS for part in (
            prop(f"{name}_board", f"frontier_salt_board_{wide}", x - wide // 2, ROAD - 176, wide, 176),
            sign(name, x, ROAD - 168, text, wide))),
        *(prop(f"salt_crust_{x}", f"frontier_salt_crust_{n % 2 + 1}", x, ROAD - 6, 192, 24) for n, x in enumerate((64, 1232, 2240, 2480, 3300, 3880))),
    ]


def segment(seams):
    """The stretch's entities. `seams` are the edges of the stage that it is at."""
    return [
        *viaduct(), *cavern(), *landforms.rock("speedway", WIDTH, rail_line.FOOT, SKYLINE, HOLLOWS),
        *life(), *landforms.walks(WALKS, "frontier_cinder_walk"), *trestle(), *seams, *rail_line.railway(RID),
    ]
