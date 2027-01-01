"""The brakemen's yard, under the rails west of Halfway Siding.

Before the air brake a brakeman ran along the roofs and set the brake of each
car by hand. The line taught it here: over two cars, up the arms of a signal,
across the poles and by the crane to the signal box. A bell starts the clock.
While its hand goes round once, the strongroom of the box is open. Who gets
there in time opens it for good, and can run again for the pleasure of it.

A fall costs the climb only: the road goes under all of it.

The art is `targets/props/frontier_brake_yard.py`; the numbers are its. The
clock is the scene `brakemen_run` in `cutscenes/west.ron`.
"""

from district_kit import entity, prop, sign

import landforms
from rail_line import hidden, parked_car

ROAD = 1408
#: A box car's roof over the road, and how long it is.
ROOF, CAR = ROAD - 240, 480
CARS = (900, 1480)
#: The crates up to the first roof: `(x, top)`.
CRATES = ((708, ROAD - 64), (772, ROAD - 128), (836, ROAD - 192))
#: The signal ladder, and its arms `(x, top)`, 72 wide.
LADDER = (2004, 880)
ARMS = ((2010, 1104), (2100, 1040), (2010, 976), (2100, 912))
#: The poles: `(x, top)`, 48 wide.
POLES = ((2270, 928), (2400, 912), (2530, 944))
#: The crane's load, between its two ends, and its top.
LOAD = (2622, 300, 944)
#: The signal box: its left, its floor, its strongroom.
BOX, FLOOR = 3112, 912
ROOM = (BOX + 88, BOX + 248)
CLOCKS = (620, 2196, 3024)
RUN = "world.flag_set brakemen_run"


def clock(n, x):
    """The three clocks have one name for their hands, and turn together."""
    top = ROAD - 240
    return [prop(f"brakemen_clock_{n}", "frontier_brakemen_clock", x, top, 72, 240),
            prop("brakemen_hand", "frontier_brakemen_clock_hand", x, top, 72, 72)]


def board(name, x, text):
    return [prop(f"{name}_board", "frontier_yard_board", x - 172, ROAD - 132, 344, 132), sign(name, x, ROAD - 124, text, 330)]


def things():
    made = [part for n, x in enumerate(CLOCKS) for part in clock(n, x)]
    made += [
        *board("brake_yard_sign", 350, "BRAKEMEN'S YARD. RING, THEN RUN."),
        *board("brake_yard_rule", 2790, "A BRAKEMAN WHO FALLS IS A PASSENGER."),
        prop("brakemen_bell", "frontier_brakemen_bell", 556, ROAD - 128, 64, 128),
        entity("Switch", 572, ROAD - 72, 40, 72, id="brakemen_bell", name="the yard bell", prompt="Ring the bell",
               action="Activate", target_encounter="", prop="brakemen_bell", requires=f"not {RUN}",
               on_activate="world.set_flag brakemen_run true"),
    ]
    for n, (x, top) in enumerate(CRATES):
        made += [prop(f"brake_crate_{n}_{y}", "frontier_loose_crate", x, y, 64, 64) for y in range(top, ROAD, 64)]
        made.append(hidden(f"brake_crates_{n}", x, top, 64))
    for n, x in enumerate(CARS):
        made += [prop(f"brake_car_{n}", f"frontier_box_car_{4 + n}", x - 14, ROAD - 250, 508, 250), hidden(f"brake_car_{n}_roof", x, ROOF, CAR)]
        made.extend(parked_car(f"brake_car_{n}", x, ROOF, CAR, ROOF + 128, f"brake_car_{n}_roof"))
    made += [
        prop("brake_car_step", "frontier_loose_crate", 1398, ROAD - 64, 64, 64),
        hidden("brake_car_step_top", 1398, ROAD - 64, 64),
    ]
    made.append(prop("signal_ladder", "frontier_signal_ladder", LADDER[0], LADDER[1] - 8, 176, 536))
    made += [hidden(f"signal_arm_{n}", x, top, 72) for n, (x, top) in enumerate(ARMS)]
    for n, (x, top) in enumerate(POLES):
        made += [prop(f"brakeman_pole_{n}", "frontier_brakeman_pole", x, top, 48, ROAD - top), hidden(f"brakeman_pole_{n}_top", x, top, 48)]
    x, sweep, top = LOAD
    made += [
        prop("brake_crane_beam", "frontier_yard_crane_beam", x - 20, 740, sweep + 200, 48),
        entity("MovingPlatform", x, top, 152, 16, id="brake_yard_magnet", name="the crane's magnet",
               sweep_dx=float(sweep), speed=120.0, one_way=True, visual="frontier_yard_magnet"),
    ]
    x0, x1 = ROOM
    made += [
        prop("brakemen_box", "frontier_brakemen_box", BOX, FLOOR - 144, 264, 640),
        hidden("brakemen_box_floor", BOX, FLOOR, 264, 16, one_way=False),
        hidden("brakemen_box_roof", x0 - 6, FLOOR - 144, 182, 32, one_way=False),
        hidden("brakemen_box_wall", x1, FLOOR - 112, 16, 112, one_way=False),
        entity("LockWall", x0, FLOOR - 112, 32, 112, id="brakemen_strongroom", name="the strongroom's screen",
               gated_by=f"{RUN} or world.flag_set brakemen_won", look="mine_lock_screen"),
        landforms.chest("the brakemen's purse", "currency:150", x0 + 58, FLOOR),
        entity("DebugLabel", BOX + 44, FLOOR - 24, 1, 1, name="brakemen_finish", text=""),
        landforms.find("a coin on the second car", "currency:10", 1720, ROOF),
        landforms.find("a coin on the second pole", "currency:25", POLES[1][0] + 24, POLES[1][1]),
    ]
    return made
