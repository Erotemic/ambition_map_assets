"""The Capital Rail Cut: the wreckers' yard, where the railway's old rolling
stock comes to be broken up.

Condemned carriages stand in a stack on the road. The way through is inside
them: up by the hatch in the first one's roof, through the mail car on top of
the crushed one, and down to the yard. A third carriage on the stack goes up to
the rails. Then the sorting pit, by its bales and its haul road or on the back
of the crane's magnet, and over the engine that came off the viaduct. A drain
goes under the stack from the pit to the first carriage.

The art is `targets/props/frontier_wreckers_cut.py`; the numbers are its.
"""

from district_kit import entity, ledge, prop, resident, sign

import landforms
import rail_line
from rail_line import hidden

RID = "frontier_capital_rail_cut"
WIDTH = 4096
#: The foot of the view.
HEIGHT = 1792
BIOME = "frontier"
ROAD = 1408
RAIL = 720
#: The sorting pit, its floor, and where its haul road starts.
PIT = (1984, 2880)
FLOOR = 1664
HAUL = 2336
#: Where a body that fell from the rails lies, and where a visit starts.
SOFT_GROUND = (2280, FLOOR)
#: The drain, and the shaft from it into the first carriage.
DRAIN = (576, 1552)
SHAFT = (576, 704)
#: A carriage: its length, and from its floor to its roof.
LENGTH, TALL, SKIN = 640, 160, 16
#: `kind: (hatch's x and width, crates under it as (x, width, height))`.
HULKS = {
    "coach": ((528, 80), ((480, 48, 40), (528, 64, 80))),
    "mail": ((96, 80), ((160, 48, 40), (96, 64, 80))),
}
#: The stack: each carriage's kind, its west end and its floor.
STACK = (("coach", 512, ROAD), ("mail", 1152, ROAD - TALL), ("coach", 848, ROAD - 2 * TALL))
ROOF = ROAD - 3 * TALL
#: Scrap bales: the west side of each column, its foot, and how many are in it.
BALES = (
    (1792, ROAD, 2), (1856, ROAD, 1),
    (2048, FLOOR, 3), (2112, FLOOR, 2), (2176, FLOOR, 1),
    (2944, ROAD, 1), (3008, ROAD, 2), (3072, ROAD, 3),
    # From the top carriage's roof to the rails.
    (944, ROOF, 1), (880, ROOF, 2),
)
#: The engine's back: from its tender down to the road.
ENGINE = ((3136, 1152), (3776, ROAD))

SKYLINE = ((0, ROAD), (PIT[0], FLOOR), (PIT[1], ROAD))
HOLLOWS = ((DRAIN[0], DRAIN[1], PIT[0], FLOOR), (SHAFT[0], ROAD, SHAFT[1], DRAIN[1]))
SHAFT_WALKS = ((624, 1600, 80), (576, 1536, 80), (624, 1472, 80))


def viaduct():
    piers = [pier for x in range(0, WIDTH, 512) for pier in (x + 12, x + 470) if PIT[0] <= pier <= PIT[1]]
    return [
        *(prop(f"rail_pier_{pier}", "frontier_line_pier_short", pier - 6, ROAD - 8, 44, 272) for pier in piers),
        *(prop(f"rail_span_{x}", "frontier_belt_rail_span", x, 708, 512, 700) for x in range(0, WIDTH, 512)),
    ]


def carriage(kind, x, floor):
    """A carriage hulk: open at its ends, with a hatch in its roof over two crates."""
    (hatch, gap), crates = HULKS[kind]
    name, top = f"hulk_{kind}_{x}", floor - TALL
    return [
        prop(name, f"frontier_hulk_{kind}", x - 6, top, LENGTH + 12, TALL + 28),
        hidden(f"{name}_roof_west", x, top, hatch, SKIN, one_way=False),
        hidden(f"{name}_hatch", x + hatch, top, gap),
        hidden(f"{name}_roof_east", x + hatch + gap, top, LENGTH - hatch - gap, SKIN, one_way=False),
        *(hidden(f"{name}_crate_{at}", x + at, floor - h, w, h, one_way=False) for at, w, h in crates),
    ]


def stack():
    (_, first, _), (_, mail, mail_floor), (_, top, top_floor) = STACK
    return [
        prop("hulk_frame", "frontier_timber_frame_320", top - 8, top_floor, 320, TALL),
        # The top carriage's floor, where it stands out over the first one.
        hidden("hulk_top_floor", top, top_floor, mail - top, SKIN, one_way=False),
        prop("hulk_crushed", "frontier_hulk_crushed", mail, mail_floor, LENGTH, TALL),
        hidden("hulk_crushed", mail, mail_floor, LENGTH, TALL, one_way=False),
        *(part for hulk in STACK for part in carriage(*hulk)),
        ledge("drain_cover", SHAFT[0], ROAD, SHAFT[1] - SHAFT[0]),
    ]


def bales():
    return [part for x, foot, count in BALES for n in range(count) for part in (
        prop(f"bale_{x}_{n}", f"frontier_scrap_bale_{(x // 64 + n) % 3 + 1}", x, foot - 64 * (n + 1), 64, 64),
        hidden(f"bale_{x}_{n}", x, foot - 64 * (n + 1), 64, 64, one_way=False),
    )]


def crane():
    """It carries its magnet from the stack to the engine and back."""
    return [
        *(prop(f"crane_leg_{x}", "frontier_yard_crane_leg", x, 900, 72, 528) for x in (1912, 2952)),
        *(prop(f"crane_beam_{x}", "frontier_yard_crane_beam", x, 896, 560, 48) for x in (1904, 2464)),
        entity("MovingPlatform", 1856, 1120, 152, 16, id="yard_magnet", name="the crane's magnet",
               sweep_dx=1080.0, speed=130.0, one_way=True, visual="frontier_yard_magnet"),
    ]


def engine():
    (x0, y0), (x1, y1) = ENGINE
    fall = (y1 - y0) / (x1 - x0)
    return [
        prop("fallen_engine", "frontier_fallen_engine", x0 - 90, y0 - 80, 780, 360),
        entity("SurfaceChain", x0, y0 - 16, 16, 16, name="the engine's back", fill=False, visual="none",
               points=f"{x0 - 32},{y0}; {x0},{y0}; {x1},{y1}; {x1 + 32},{y1}"),
        *(hidden(f"engine_body_{x}", x, y, 64, ROAD - y, one_way=False)
          for x in range(x0, x1 - 64, 64) for y in [round(y0 + fall * (x + 64 - x0)) + 8]),
    ]


def pit():
    x0, y0, x1, y1 = HAUL, FLOOR, PIT[1], ROAD
    return [
        *(prop(f"drain_back_{x}", "frontier_yard_culvert", x, DRAIN[1], 704, FLOOR - DRAIN[1]) for x in (DRAIN[0], DRAIN[0] + 704)),
        prop("shaft_back", "frontier_yard_shaft", SHAFT[0], ROAD, SHAFT[1] - SHAFT[0], DRAIN[1] - ROAD),
        *landforms.walks(SHAFT_WALKS, "frontier_cinder_walk"),
        entity("SurfaceChain", x0, y1 - 16, 16, 16, name="haul road", fill=True,
               points=f"{x0 - 32},{y0}; {x0},{y0}; {x1},{y1}; {x1 + 32},{y1}"),
        # Nothing of the desert grows in the drain or on the carriages' floors.
        entity("LookZone", DRAIN[0] - 16, STACK[2][2] - TALL, PIT[0] - DRAIN[0] + 16, FLOOR - STACK[2][2] + TALL + 32,
               name="yard_stack_look", terrain=BIOME, bare=True),
        # The yard has its own part of the music. A rider on the rails over it
        # keeps the line's.
        entity("LookZone", 0, RAIL + 80, WIDTH, HEIGHT - RAIL - 80, name="yard_music", terrain=BIOME, bare=False,
               music_track="halfway_siding:sprocket"),
    ]


def life():
    return [
        landforms.enemy("yard_mail_bandit", "one_armed_bandit", 1600, ROAD - TALL, 48, 70),
        landforms.enemy("yard_drain_mite", "npc_dividing_mite", 960, FLOOR, 38, 66),
        landforms.enemy("yard_drain_mite_2", "npc_exploding_mite", 1720, FLOOR, 38, 66),
        landforms.enemy("yard_top_bandit", "one_armed_bandit", 980, ROAD - 2 * TALL, 48, 70),
        *(entity("NpcSpawn", x, y - 30, 32, 30, character_id="crow", brain_override="stand_still")
          for x, y in ((1700, ROAD - 2 * TALL), (3200, 1152), (1240, ROOF))),
        # Odile Grist, who breaks the carriages.
        resident("npc_frontier_wrecker", "frontier_wrecker", 3900, ROAD),
        landforms.chest("the wreckers' float", "currency:100", 1240, FLOOR),
        landforms.chest("unclaimed luggage", "currency:60", 1130, ROOF),
        landforms.find("a coin on the bales", "currency:10", 2080, 1472),
        landforms.find("a coin from the mail", "currency:10", 1740, ROAD - 2 * TALL),
        landforms.find("a flask on the tender", "health:2", 3168, 1152),
        sign("yard_sign_west", 300, ROAD - 190, "WRECKERS. MIND YOUR HEAD.", 300),
        sign("yard_sign_stack", 1950, ROAD - 210, "SORTING PIT", 160),
        sign("yard_sign_east", 3900, ROAD - 190, "WRECKERS. ROAD GOES THROUGH.", 320),
    ]


def segment(seams):
    """The stretch's entities. `seams` are the edges of the stage that it is at."""
    return [
        *viaduct(), *pit(), *crane(), *stack(), *engine(), *bales(),
        *landforms.rock("yard", WIDTH, rail_line.FOOT, SKYLINE, HOLLOWS),
        *seams, *rail_line.railway(RID, begin=SOFT_GROUND), *life(),
    ]
