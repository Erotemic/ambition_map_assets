"""The people of the capital's streets, and what is hidden on its climbs.

Each person has a post and a round on one street, a seat in the hall of the
house where they live, and a bed in the flat behind that hall
(`capital_lobbies.FLATS`). Their days are in `npc_lives.ron`.
"""

from district_kit import entity, resident, sign
from landforms import chest, find

# Room -> (person, the floor, their post, the other end of their round).
STREETS = {
    "frontier_capital_lower_wards": (("wick_tallow", 3152, 1740, 2760),),
    "frontier_capital_east_ward": (("penny_black", 1036, 1620, 2240),),
    "frontier_capital_south_ward": (("shammy", 2608, 2240, 2860), ("otis_downes", 2608, 3800, 3640)),
    "frontier_capital_rail_workers": (("ballast", 1333, 1500, 2260), ("finn_plate", 419, 1760, 2420)),
    "frontier_capital_lobby_arcade_masonry_house": (("corbel_stone", 448, 470, 800),),
    "frontier_capital_lobby_rail_workers_courtyard": (("mrs_mangle", 448, 220, 400),),
    "frontier_capital_waterworks": (("flo_sluice", 640, 900, 1180),),
    "frontier_capital_copper_ward": (("verdi_gris", 640, 2300, 2700),),
    "frontier_capital_heights": (("colonel_prospect", 544, 1240, 1560),),
}
# The hall -> (person, their seat in it in the evening).
EVENINGS = {
    "cliff_block_1_1": (("penny_black", 880), ("wick_tallow", 940)),
    "cliff_block_1_2": (("verdi_gris", 130), ("flo_sluice", 190)),
    "cliff_block_2_0": (("shammy", 290), ("otis_downes", 350)),
    "cliff_block_2_2": (("corbel_stone", 150), ("colonel_prospect", 210)),
    "rail_workers_house": (("ballast", 70), ("finn_plate", 130)),
    "ward_1_upper_house": (("mrs_mangle", 1030),),
}
# One small thing for the climb to each of the high places.
FINDS = {
    "frontier_capital_lower_wards": (chest("the pigeon keeper's tin", "currency:60", 640, 850),),
    "frontier_capital_east_ward": (chest("what blew off the washing line", "currency:60", 1760, 758),),
    "frontier_capital_rail_workers": (chest("the glazier's biscuit tin", "currency:70", 2500, 823),),
    "frontier_capital_waterworks": (find("a coin on the cistern walk", "currency:10", 1960, 448),),
    "frontier_capital_copper_ward": (find("a coin behind the water towers", "currency:10", 3520, 448),),
    "frontier_capital_heights": (chest("a hat box from a balloon", "currency:80", 1160, 352),),
}
# The dial that Flo asks for (`west_flo_sluice`): it reads forty-one.
SIGNS = {
    "frontier_capital_waterworks": (sign("cistern_gauge", 1760, 448 - 132, "CISTERN GAUGE  ·  41", 240),),
}


def mark(name, x, floor):
    return entity("DebugLabel", x, floor - 24, 1, 1, name=name, text="")


def of(rid):
    """The people, the finds and the signs of one room."""
    out = []
    for who, floor, post, far in STREETS.get(rid, ()):
        out += [resident(f"npc_west_{who}", f"west_{who}", post, floor, brain="walks_to_town"),
                mark(f"{who}_post", post, floor), mark(f"{who}_round", far, floor)]
    for who, x in EVENINGS.get(rid.removeprefix("frontier_capital_lobby_"), ()):
        out.append(mark(f"{who}_evening", x, 448))
    return [*out, *FINDS.get(rid, ()), *SIGNS.get(rid, ())]
