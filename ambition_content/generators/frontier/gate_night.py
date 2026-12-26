"""The Civic Concourse on the night of the operation (`west_operation_*` in
`cutscenes/west.ron`).

It is a room of its own: its guards are enemies, and it has none by day. They
are guards with eyes (`watching_guard`), so a player goes behind them, behind a
crate, or over them by the walk. Four floodlights stand between the pump house
and the gate, two in the street and two on the walk. When they are all out,
Fia and Oiler come.
"""

import capital
import gates
from capital import checkpoint_pieces, fixture, promenade, steps
from rail_line import hidden

from district_kit import WALL, breakable_prop, edge, entity, prop, resident, solid, start

RID = "frontier_gate_night"
#: East of the night mail, under the belt.
AT = (11264, 6144)
WIDTH, HEIGHT = capital.CIVIC_W, 768
FLOOR, WALK = capital.FLOOR, capital.WALK
#: `(x, floor)` of each.
LAMPS = ((560, FLOOR), (860, WALK), (1290, FLOOR), (1500, WALK))
CRATES = (300, 742, 1180)
#: `(character, x, floor, height)`.
GUARDS = (("npc_authority_patrol", 660, FLOOR, 69), ("npc_authority_soldier", 1150, WALK, 70), ("npc_authority_soldier", 1420, FLOOR, 70))


def entities():
    # The ring and its light, with no zone: only the lever by it goes anywhere.
    ring = [line for line in gates.as_ron(gates.ring("Iron Road Gate", "frontier_gate_night_ring", 1000, FLOOR, "Iron Road Gate")) if "LoadingZone" not in line]
    return [
        fixture("civic_hall", 144, FLOOR, 1536, 528),
        solid("ground", 0, FLOOR, WIDTH, HEIGHT - FLOOR),
        start(RID, 104, FLOOR),
        edge("gate_night_west", "back to the pump house", 0, FLOOR, capital.WATERWORKS, f"{capital.WATERWORKS}_east"),
        solid("east_wall", WIDTH - WALL, 0, WALL, FLOOR),
        *promenade(RID, WIDTH, None),
        *ring,
        *steps("civic_steps", [(464, 576, 144), (600, 512, 144)]),
        *checkpoint_pieces(),
        *[part for x in CRATES for part in (
            solid(f"crate_{x}", x, FLOOR - 72, 72, 72), prop(f"crate_{x}_art", "frontier_ga_crate", x, FLOOR - 72, 72, 72))],
        *(breakable_prop(f"gate_lamp_{n}", "frontier_ga_floodlight", x - 32, floor, 64, 160, max_hp=1.0, respawn="OnRoomReload")
          for n, (x, floor) in enumerate(LAMPS, 1)),
        *(entity("EnemySpawn", x - 16, floor - h, 32, h, name=f"{RID}_guard_{n}", character_id=who, brain_profile="watching_guard",
                 respawn="OnRoomReenter") for n, (who, x, floor, h) in enumerate(GUARDS, 1)),
        # After the lamps.
        resident("npc_fia_touched", "operation_waits", 1282, FLOOR, w=34, h=64, present_when="world.flag_set west_lamps_out and not world.flag_set west_independent"),
        resident("npc_oiler", "operation_waits", 1446, FLOOR, w=36, h=69, present_when="world.flag_set west_lamps_out and not world.flag_set west_independent"),
        prop("gate_dialer", "gate_dialer_triangle", 1336, FLOOR - 56, 64, 56),
        prop("gate_stream", "frontier_high_stream", 1290, FLOOR - 116, 88, 64, present_when="world.flag_set west_void_stream"),
        prop("gate_sovereign", "workshop_sovereign", 1347, FLOOR - 86, 42, 34, present_when="world.flag_set west_sovereign_on"),
        entity("Switch", 1356, FLOOR - 44, 24, 32, id="gate_night_dial", name="the Iron Road Gate's dial", prompt="Dial SIDING", action="Activate",
               target_encounter="", prop="gate_dialer", requires="world.flag_set west_gate_ready", on_activate="world.set_flag west_gate_dialed true"),
        hidden("gate_night_floor", 1100, FLOOR, 380),
    ]
