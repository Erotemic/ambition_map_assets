"""The field site: a camp at the still end of the cave in the high country,
by the outcrop that takes what is thrown into it.

The samples lie on the west side, a throw from the outcrop, and each grows
back. What the outcrop does with them is `item_wells.ron`. The art is
`targets/props/frontier_field_site_props.py`; the numbers are its.
"""

from district_kit import breakable_prop, entity, prop, resident

#: Each sample: `(held item, middle, size)`. A hand that reaches for one must
#: not find the next, or the part by the rope.
SAMPLES = (("field_stone", 4996, (24, 19)), ("glass_jar", 5042, (20, 29)), ("mine_lantern", 5090, (24, 35)), ("rock_hammer", 5140, (45, 20)))


def camp(floor):
    mark = lambda name, x: entity("DebugLabel", x, floor - 24, 1, 1, name=name, text="")
    stand = lambda name, kind, x, w, h: prop(name, f"frontier_field_{kind}", x, floor - h, w, h)
    return [
        stand("field_tent", "tent", 5046, 224, 114),
        stand("field_bench", "bench", 5054, 160, 82),
        stand("field_tripod", "tripod", 4984, 54, 98),
        stand("field_rope", "rope", 5216, 116, 42),
        breakable_prop("field_board", "frontier_field_board", 5452, floor, 80, 98, max_hp=1.0, respawn="OnRoomReload"),
        breakable_prop("field_crate", "frontier_field_crate", 5564, floor, 64, 35, max_hp=2.0, respawn="OnRoomReload"),
        entity("LightSource", 5166, floor - 78, 32, 32, name="the lamp on the bench", radius=210, color="#ffd9a0", intensity=0.65),
        *(entity("GroundItem", x - w // 2, floor - h, w, h, id=f"field_{kind}", name=kind.replace("_", " "), held_item=kind, regrow_seconds=6.0)
          for kind, x, (w, h) in SAMPLES),
        mark("field_fia", 5186), mark("field_galwah", 5490), mark("field_line", 5210), mark("field_tray", 5236),
        mark("field_reach", 5196), mark("field_scout", 5092), mark("field_oiler", 5130), mark("field_emmy", 5262), mark("field_step", 5160),
        # What was in the rock, on its way to a hand.
        prop("field_stream", "frontier_high_stream", 5190, floor - 142, 176, 128, present_when="world.flag_set west_void_stream"),
        resident("npc_fia_touched", "fia_waits", 5196, floor, w=34, h=64, present_when="world.flag_set west_fia_touched and not world.flag_set west_fia_home"),
    ]
