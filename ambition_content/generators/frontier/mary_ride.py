"""The wagon that hums: what the story of Oiler's ride has on the belt
(`cutscenes/west.ron`, from `west_out_to_the_mary`).

Oiler waits on the platform at the capital. The train stops at Copper Flats,
where two bandits wait for it, and the damper of the box car is mended there.
"""

import rail_line
from district_kit import breakable_prop, entity, prop, resident

#: The west end of the train's first coach at its stop, and the damper by the east truck of the
#: box car.
BOX = next(x for name, x, *_ in rail_line.SURFACES if name == "box")
DAMPER = rail_line.STATIONS[rail_line.COPPER][2] + BOX + 480 - 70 - 27
SHOWN, MENDED = "world.flag_set west_copper_quiet", "world.flag_set west_wagon_mended"
WAITING = "world.flag_set west_hum_found and not world.flag_set west_bandits_went_home"


def place(name, x, floor):
    return entity("DebugLabel", x, floor - 24, 1, 1, name=name, text="")


def things(rid):
    if rid == rail_line.CAPITAL:
        return [place("mary_oiler", 1180, rail_line.PLATFORM)]
    if rid == rail_line.FREIGHT:
        # Past the low bridge.
        (bridge,) = rail_line.TRACKSIDE[rid]["bridges"]
        return [place("mary_low_bridge", bridge + 260, rail_line.ROOF)]
    if rid == rail_line.COPPER:
        return [
            place("mary_at_copper", 1060, rail_line.PLATFORM),
            *(resident(who, "", x, rail_line.PLATFORM, w=w, h=h, present_when=WAITING, id=f"copper_{who}")
              for who, x, w, h in (("one_armed_bandit", 700, 48, 70), ("multi_armed_bandit", 800, 74, 96))),
            breakable_prop("mary_rust_collar", "frontier_line_rust_collar", DAMPER, rail_line.RAIL, 54, 84, max_hp=12.0,
                           respawn="OnRoomReload", present_when=f"{SHOWN} and not {MENDED}"),
            prop("mary_damper_pin", "frontier_line_damper_pin", DAMPER, rail_line.RAIL - 84, 54, 84, present_when=MENDED),
        ]
    return []
