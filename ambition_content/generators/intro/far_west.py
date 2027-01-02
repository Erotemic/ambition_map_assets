"""The western end of the Fantasy road, past the slate quarry and the ferry.

- `fantasy_high_heath`, `fantasy_roost`: the road over the top. Up a rope from
  Slatepine, over the heath, past the wyvern's nest, and down beside the ferry.
- `fantasy_sedgemoot`: a village of reed cutters on the water, west of the
  ferry. People and kobolds live in one street. One of them keeps a stall at
  the ferry by day, and goes home by the road.
- `fantasy_drowned_weir`, `fantasy_weir_hold`: under the village, the weir that
  the old road was built on. A drake has its hold at the end. Past the hold
  a lever opens the grate to the Reed Undercroft: the short way home.

`make_specs.py` gives its helpers as `kit`, and keeps the rooms' places.
"""

HEATH, ROOST, SEDGEMOOT = "fantasy_high_heath", "fantasy_roost", "fantasy_sedgemoot"
WEIR, HOLD = "fantasy_drowned_weir", "fantasy_weir_hold"
LONGHOUSE = "sedgemoot_longhouse"
DRAKE, GRATE_LEVER = "fantasy_weir_drake", "fantasy_weir_grate_lever"
ROOMS_AT = {
    HEATH: ((-17184, 576), (4096, 960)),
    ROOST: ((-21472, 576), (4288, 960)),
    SEDGEMOOT: ((-24544, 1280), (3072, 896)),
    WEIR: ((-25344, 2240), (1792, 640)),
    HOLD: ((-23552, 2240), (1408, 576)),
}
#: The two ropes, 64 wide, each by the x of the room under it.
SLATEPINE_ROPE, FERRY_ROPE = 320, 96
SUNDAY = "doves_of_the_commons"


def _up(kit, zone, name, x, to_room, to_zone):
    return kit.entity("LoadingZone", x, 0, 64, 16, id=zone, name=name, activation="EdgeExit", target_room=to_room, target_zone=to_zone, bidirectional=True)


def _hole(kit, zone, name, x, top, h, to_room, to_zone):
    return [kit.ledge(f"{zone}_lid", x, top, 64),
            kit.entity("LoadingZone", x, h - 16, 64, 16, id=zone, name=name, activation="EdgeExit", target_room=to_room, target_zone=to_zone, bidirectional=True)]


def slatepine_rope(kit):
    return [_up(kit, "slatepine_rope", "up the rope to the heath", SLATEPINE_ROPE, HEATH, "heath_rope"),
            kit.sign("slatepine_rope_sign", SLATEPINE_ROPE + 32, 180, "THE HIGH ROAD (wind)", 220)]


def ferry_rope(kit):
    return [_up(kit, "ferry_rope", "up the rope to the roost", FERRY_ROPE, ROOST, "roost_rope")]


def ladders():
    """(room, x, y, w, h) of each rope, painted after the rooms are made."""
    heath_x, roost_x = SLATEPINE_ROPE + kit_x("slatepine") - ROOMS_AT[HEATH][0][0], FERRY_ROPE + kit_x("ferry") - ROOMS_AT[ROOST][0][0]
    return [("fantasy_slatepine", SLATEPINE_ROPE + 16, 0, 32, 352), (HEATH, heath_x + 16, 768, 32, 192),
            ("fantasy_reed_ferry", FERRY_ROPE + 16, 0, 32, 448), (ROOST, roost_x + 16, 768, 32, 192)]


def kit_x(name):
    return {"slatepine": -13600, "ferry": -21472}[name]


def _cut(kit, rid, landings, x):
    """The terraces with a hole 64 wide through the one that holds `x`."""
    out = []
    _, (_, h) = ROOMS_AT[rid]
    for part in landings:
        left, right, top = part
        out += [(left, x, top), (x + 64, right, top)] if left < x < right else [part]
    return [kit.solid(f"road_floor_{i}", left, top, right - left, h - top) for i, (left, right, top) in enumerate(out)]


def heath(kit):
    rid = HEATH
    _, (w, h) = ROOMS_AT[rid]
    hole = SLATEPINE_ROPE + kit_x("slatepine") - ROOMS_AT[rid][0][0]
    lands = [(0, 560, 640), (560, 900, 688), (900, 1400, 736), (1400, 1900, 784), (1900, 2200, 736), (2200, 2760, 688), (2760, 3180, 736), (3180, 3560, 784), (3560, w, 832)]
    kit.check_reach(rid, [(str(i), top) for i, (_, _, top) in enumerate(lands)][::-1])
    art, e = kit.object_art, _cut(kit, rid, lands, hole)
    e += [
        kit.open_edge("heath_to_roost", "west, along the ridge", 0, 640, ROOST, "roost_to_heath"), kit.unseen(kit.solid("east_end", w - 16, 0, 16, 832)),
        *_hole(kit, "heath_rope", "down the rope to Slatepine", hole, 832, h, "fantasy_slatepine", "slatepine_rope"), kit.start(rid, hole - 90, 832),
        art("fantasy_pines", 3600, 832, 212, 178), art("fantasy_pines", 2230, 688, 190, 170), art("fantasy_pines", 620, 688, 150, 140),
        art("fantasy_barrow_cairnfield_ruined_trilithon", 2420, 688, 300, 190), art("fantasy_strata", 1480, 784, 156, 104), art("fantasy_strata", 3260, 784, 148, 92),
        *[art("fantasy_moor_sedge", x, y, 120, 66, name=f"heather {x}") for x, y in ((1010, 736), (1700, 784), (2850, 736), (3040, 736), (180, 640))],
        # Over the hollow, from the outcrop to the stones.
        kit.ledge("outcrop_step", 1480, 704, 128), kit.ledge("outcrop", 1640, 624, 160), kit.ledge("lintel_step", 2040, 640, 112), kit.ledge("lintel", 2440, 498, 260), kit.ledge("lintel_hold", 2240, 576, 120),
        kit.entity("ChestSpawn", 2532, 440, 76, 58, name="left on the lintel, for luck", reward="currency:40"),
        kit.enemy("heath_cockatrice", "cockatrice", 1240, 736, 56, 58), kit.enemy("heath_treant", "treant", 2920, 736, 68, 108), kit.enemy("heath_bellback", "fantasy_bellback", 1780, 784, 66, 54),
        *kit.stake_board("heath_waymark", 3420, 784, "THE HIGH ROAD", "ROOST WEST"),
    ]
    return kit.kit_room(rid, e, at=ROOMS_AT[rid][0], size=(w, h), biome=kit.COUNTRY_LOOK, backdrop="mountain_pass_high_heath", music=kit.COUNTRY_MUSIC, bg="#afc7d9", title="THE HIGH HEATH",
                        generator=kit.GENERATOR, dangerous=True, zoom=1.15)


def roost(kit):
    rid = ROOST
    _, (w, h) = ROOMS_AT[rid]
    lands = [(0, 420, 832), (420, 760, 784), (760, 1160, 736), (1160, 1480, 688), (1480, 1760, 640), (1760, 1980, 592), (1980, 2420, 544), (2420, 2660, 592), (2660, 3500, 640), (3500, 3800, 592), (3800, w, 640)]
    kit.check_reach(rid, [(str(i), top) for i, (_, _, top) in enumerate(lands)])
    kit.check_reach(rid, [(str(i), top) for i, (_, _, top) in enumerate(lands)][::-1])
    art, e = kit.object_art, _cut(kit, rid, lands, FERRY_ROPE)
    e += [
        kit.open_edge("roost_to_heath", "east, along the ridge", w - 16, 640, HEATH, "heath_to_roost"), kit.unseen(kit.solid("west_end", 0, 0, 16, 832)),
        *_hole(kit, "roost_rope", "down the rope to the ferry", FERRY_ROPE, 832, h, "fantasy_reed_ferry", "ferry_rope"), kit.start(rid, w - 160, 640),
        art("fantasy_strata", 2020, 544, 156, 104), art("fantasy_strata", 2240, 544, 148, 92), art("fantasy_strata", 840, 736, 156, 104), art("fantasy_pines", 480, 784, 178, 156), art("fantasy_pines", 3560, 592, 152, 150),
        *[art("fantasy_moor_sedge", x, y, 120, 66, name=f"heather {x}") for x, y in ((250, 832), (1240, 688), (2760, 640), (3320, 640), (4020, 640))],
        # The nest is on the top of the crag. The road goes under it.
        kit.ledge("crag_step", 1820, 480, 128), kit.ledge("crag_step_east", 2440, 480, 128), kit.ledge("nest_rock", 2040, 400, 320), art("fantasy_moor_sedge", 2110, 404, 180, 40, name="the nest"),
        kit.entity("ChestSpawn", 2162, 342, 76, 58, name="a nest with somebody's spoons in it", reward="currency:60"),
        kit.enemy("roost_wyvern", "wyvern", 3080, 540, 136, 108), kit.enemy("roost_drake", "drake", 980, 736, 120, 88, brain="combatant"),
        *kit.stake_board("roost_waymark", 3980, 640, "THE ROOST", "DO NOT WAVE"),
    ]
    return kit.kit_room(rid, e, at=ROOMS_AT[rid][0], size=(w, h), biome=kit.COUNTRY_LOOK, backdrop="mountain_pass_open_ridge", music=kit.COUNTRY_MUSIC, bg="#afc7d9", title="THE ROOST",
                        generator=kit.GENERATOR, dangerous=True, zoom=1.15)


#: The people of Sedgemoot: who, the post and the far end of their round.
PEOPLE = (("marsha_fenn", 2560, 2400), ("pete_bogge", 620, 820), ("sedge", 1990, 2120))


def sedgemoot(kit):
    rid, g = SEDGEMOOT, 704
    _, (w, h) = ROOMS_AT[rid]
    art = kit.object_art
    walk = [(x, 160) for x in range(960, 1920, 160)]
    e = [
        kit.solid("west_bank", 0, g, 960, h - g), kit.solid("channel", 960, g + 80, 960, h - g - 80), kit.solid("east_bank", 1920, g, w - 1920, h - g), kit.water("sedgemoot_water", 960, g + 20, 960, 60),
        *[kit.ledge(f"boardwalk_{n}", x, g, wide) for n, (x, wide) in enumerate(walk)], kit.supports(960, g, 960, 80, rails=False),
        kit.unseen(kit.solid("west_end", 0, 0, 16, g)), kit.unseen(kit.solid("east_over", w - 16, 0, 16, g - 448)), kit.edge("sedgemoot_to_ferry", "east to Reed Ferry", w - 16, g, "fantasy_reed_ferry", "ferry_to_sedgemoot", h=448),
        kit.start(rid, w - 170, g),
        kit.piece("hill_village_cottage", 2640, g - 212, name="Marsha's house"), kit.piece("hill_village_cottage", 2100, g - 212, name="the longhouse"), kit.piece("hill_village_cottage", 660, g - 212, name="Pete's house"),
        kit.front(LONGHOUSE, 2216, g), art("fantasy_market_canopy", 2400, g, 198, 106), art("history_country_boat", 1500, g + 34, 176, 62), art("history_country_boat", 1080, g + 34, 176, 62, name="the other boat"),
        *[art("fantasy_moor_sedge", x, y, 126, 76, name=f"reeds {x}") for x, y in ((880, g), (1290, g + 60), (1720, g + 60), (1930, g), (500, g), (2930, g))],
        # Over the water, along the drying poles.
        *[kit.ledge(f"pole_walk_{n}", x, y, wide) for n, (x, y, wide) in enumerate(((1040, 640, 128), (1210, 576, 160), (1440, 512, 192), (1700, 576, 144)))], kit.supports(1040, 512, 804, 192, rails=False),
        kit.entity("ChestSpawn", 1498, 454, 76, 58, name="eel money", reward="currency:45"),
        art("fantasy_burial_entry", 180, g, 356, 172), kit.threshold("sedgemoot_to_weir", "Down to the old weir", 358, g, WEIR, "weir_to_sedgemoot", "hobford_iron"),
        *[line for who, post, round_end in PEOPLE for line in (
            kit.npc(f"npc_sedgemoot_{who}", f"sedgemoot_{who}", "Talk", post, g, brain="walks_to_town", **(dict(w=35, h=42) if who == "sedge" else dict(h=60))), *_marks(kit, who, g, post=post, round=round_end))],
        kit.sign("sedgemoot_boat_sign", 1590, g - 64, "BOATS: ask. They are all Pete's.", 260), *kit.stake_board("sedgemoot_waymark", 2920, g, "SEDGEMOOT", "FEET DRY, MOSTLY"),
        kit.sign("sedgemoot_weir_sign", 358, g - 210, "THE WEIR: it was here first", 260),
    ]
    return kit.kit_room(rid, e, at=ROOMS_AT[rid][0], size=(w, h), biome=kit.WOODS_LOOK, backdrop="forest_shared_floodplain", music=SUNDAY, bg="#98b8b3", title="SEDGEMOOT", generator=kit.GENERATOR, zoom=1.1)


def _marks(kit, who, g, **at):
    return [kit.entity("DebugLabel", x, g - 1, 1, 1, name=f"sedgemoot_{who}_{what}", text="", category="Custom") for what, x in at.items()]


def ferry_stall(kit, g):
    """Skerry's place at the ferry by day (`npc_lives.ron`)."""
    return _marks(kit, "skerry", g, post=1010, round=1130)


def weir(kit):
    rid, g = WEIR, 416
    _, (w, h) = ROOMS_AT[rid]
    art = kit.object_art
    e = [
        *kit.chamber_shell(w, h, west=None, east=g, roof_slot=None),
        kit.solid("landing", 0, g, 420, h - g), kit.solid("race_bed", 420, g + 112, 860, h - g - 112), kit.solid("east_sill", 1280, g, w - 1280, h - g),
        *[kit.solid(f"weir_pier_{x}", x, g, 96, 112) for x in (560, 780, 1000)], kit.water("weir_race", 420, g + 24, 860, 88),
        art("fantasy_burial_entry", 68, g, 182, 154), kit.threshold("weir_to_sedgemoot", "Up to Sedgemoot", 158, g, SEDGEMOOT, "sedgemoot_to_weir", "hobford_iron"),
        kit.edge("weir_to_hold", "east, where the water goes", w - 16, g, HOLD, "hold_to_weir"), kit.start(rid, 270, g),
        # The sluice walk goes over the race.
        kit.ledge("sluice_step", 440, 352, 112), kit.ledge("sluice_walk", 600, 272, 420), kit.ledge("sluice_step_east", 1080, 336, 128), kit.supports(600, 272, 420, 144, rails=False),
        kit.entity("ChestSpawn", 772, 214, 76, 58, name="the weir keeper's wages, unspent", reward="currency:50"),
        kit.enemy("weir_kappa_west", "kappa", 828, g, 54, 60), kit.enemy("weir_kappa_east", "kappa", 1048, g, 54, 60), kit.enemy("weir_statue", "living_statue", 1480, g, 102, 150),
        kit.torch("weir_landing_lamp", 300, g - 130), kit.torch("weir_walk_lamp", 800, 150), kit.torch("weir_sill_lamp", 1620, g - 140),
        kit.sign("weir_sign", 340, g - 190, "KEEP THE RACE CLEAR", 220),
    ]
    return kit.kit_room(rid, e, at=ROOMS_AT[rid][0], size=(w, h), biome="cave", music=kit.COUNTRY_MUSIC, bg="#1f2c34", title="THE DROWNED WEIR", generator=kit.GENERATOR, dangerous=True,
                        extra='\n    darkness: 47,\n    ambient: "#1c2a30",')


def hold(kit):
    rid, g = HOLD, 416
    _, (w, h) = ROOMS_AT[rid]
    wall = lambda name, x, gate: kit.entity("LockWall", x, 48, 32, g - 48, id=name, name=name.replace("fantasy_", "").replace("_", " "), look="temple_gate_iron", **gate)
    e = [
        *kit.chamber_shell(w, h, west=g, east=g, roof_slot=None), kit.solid("floor", 0, g, w, h - g),
        kit.edge("hold_to_weir", "west, over the weir", 0, g, WEIR, "weir_to_hold"), kit.edge("hold_to_undercroft", "east, into the Reed Undercroft", w - 16, g, "fantasy_reed_undercroft", "undercroft_to_hold"), kit.start(rid, 90, g),
        # The way in shuts while the fight is on, and the way on opens when it is won.
        wall("fantasy_weir_lock", 128, {}), wall("fantasy_weir_sluice", 1024, dict(gated_by=f"encounter.cleared {DRAKE}")),
        kit.entity("EncounterTrigger", 232, 48, 64, g - 48, id=DRAKE, name="the drake of the weir", camera_zoom=1.15, reward="currency:60"),
        kit.ledge("hold_sill_west", 320, 304, 144), kit.ledge("hold_sill_east", 800, 304, 144), kit.ledge("hold_beam", 540, 224, 184), kit.supports(320, 224, 624, 192, rails=False),
        kit.object_art("barrow_arch", 480, g, 280, 237),
        kit.entity("ChestSpawn", 1080, g - 58, 76, 58, name="what the drake was sitting on", reward="health:3"),
        # From here only: a lever for the short way home.
        kit.entity("Switch", 1196, g - 36, 28, 36, id=GRATE_LEVER, name="the lever of the grate", prompt="Pull the lever", action="ToggleFlag", target_encounter=""),
        wall("fantasy_weir_grate", 1264, dict(gated_by=f"world.switch_on {GRATE_LEVER}")),
        kit.sign("hold_grate_sign", 1335, g - 190, "OPENS FROM THE WEIR", 120),
        kit.torch("hold_west_lamp", 210, g - 150), kit.torch("hold_mid_lamp", 616, 120), kit.torch("hold_east_lamp", 1150, g - 170),
    ]
    return kit.kit_room(rid, e, at=ROOMS_AT[rid][0], size=(w, h), biome="cave", music=kit.COUNTRY_MUSIC, bg="#1f2c34", title="THE WEIR HOLD", generator=kit.GENERATOR, dangerous=True,
                        extra='\n    darkness: 40,\n    ambient: "#1c2a30",')


MAKERS = {HEATH: heath, ROOST: roost, SEDGEMOOT: sedgemoot, WEIR: weir, HOLD: hold}
