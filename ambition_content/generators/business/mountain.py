"""The mountain of the Perpetual Summit, east of its ballroom
(`docs/planning/game/business-dimension.md`).

The way in is the east end of the ballroom's mezzanine. There are four
summits. Each of the first three is a place to stop: it has a flag, a pavilion
and a board that says it is the top, and the rock goes down behind it before it
goes up again. Ledges over the dips let a visitor who can jump go on without the
walk down. The last one is over the end, and has a book.
"""
from __future__ import annotations

from _put import chest, on
from district_kit import WALL, edge, ledge, resident, sign, solid, start

MOUNTAIN = "business_mountain"
H, FOOT = 1920, 1728
#: The profile, from the west: how wide each step is, and its top.
STEPS = (
    (320, 1728), *((80, 1728 - 64 * n) for n in range(1, 5)), (640, 1408),
    (112, 1472), (176, 1536), *((96, 1536 - 64 * n) for n in range(1, 7)), (640, 1088),
    (96, 1152), (160, 1216), *((80, 1216 - 64 * n) for n in range(1, 8)), (656, 704),
    (96, 768), (144, 832), *((80, 832 - 64 * n) for n in range(1, 6)), (416, 448),
)
W = sum(wide for wide, _ in STEPS)
#: The mezzanine of the ballroom is at world y -1344, and its east side at x 9844.
ROOMS_AT = {MOUNTAIN: ((9844, -1344 - FOOT), (W, H))}

BOARDS = ("THE SUMMIT. GENERAL ADMISSION.", "THE SUMMIT. SPEAKERS.", "THE SUMMIT. HEADS OF STATE.")


def mountain(ballroom):
    e, x, flats = [], 0, []
    for n, (wide, top) in enumerate(STEPS):
        e.append(solid(f"rock_{n}", x, top, wide, H - top))
        if wide >= 400:
            flats.append((x, wide, top))
        x += wide
    for n, ((x0, wide, top), text) in enumerate(zip(flats, BOARDS)):
        e += [on("mountain_pavilion", x0 + 8, top), on("mountain_flag", x0 + wide - 76, top), on("mountain_board", x0 + 308, top, name=f"board_{n}"),
              sign(f"summit_{n}", x0 + 448, top - 108, text, 250),
              ledge(f"over_{n}", x0 + wide + 48, top - 48, 112), ledge(f"over_{n}_b", x0 + wide + 224, top - 96, 96)]
    x0, wide, top = flats[-1]
    return [
        solid("west_over", 0, 0, WALL, FOOT - 96), solid("east_end", W - WALL, 0, WALL, STEPS[-1][1]),
        edge("mountain_to_summit", "back to the conference", 0, FOOT, ballroom, "summit_to_mountain"), start(MOUNTAIN, 120, FOOT),
        *e, *[on("mountain_pine", px, FOOT) for px in (60, 180)], sign("mountain_sign", 190, FOOT - 210, "TO THE SUMMIT: 5 MINUTES", 260),
        resident("npc_business_pete_rising", "business_pete_rising", flats[1][0] + 450, flats[1][2]),
        # The top that is the top: back over the last camp, in the open air.
        ledge("air_a", x0 + 144, top - 72, 96), ledge("air_b", x0 + 16, top - 144, 80), ledge("air_c", x0 - 128, top - 208, 80), solid("the_top", x0 - 480, top - 272, 272, 48),
        on("mountain_register", x0 - 430, top - 272), sign("register_sign", x0 - 344, top - 450, "THE SUMMIT. SIGN HERE.", 230), chest("what the last one left", "currency:120", x0 - 300, top - 272),
        sign("last_camp", x0 + 250, top - 160, "THE SUMMIT. (UNDER CONSTRUCTION)", 320), chest("a lost lanyard", "currency:40", x0 + 300, top),
    ]
