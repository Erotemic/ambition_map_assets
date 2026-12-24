"""Cinder Reach: a cinder hill with the railway halt on its top, and a burnt
cut with a broken trestle over it.

Three ways cross it. The road goes through the hill by a tunnel and over the
trestle, whose middle has burned away. A traveler who falls off the trestle
lands in the cut, and goes back up its east side or through a lava tube into
the hill's crater. The viaduct goes over all of it, and one of its piers stands
in the crater, so the crater joins the tube, the road and the rails.

The art is `targets/props/frontier_cinder_reach.py`; the numbers are its.
"""

from district_kit import breakable_wall, entity, ledge, prop, sign

import landforms
import rail_line

RID = "frontier_belt_cinder_reach"
WIDTH = 4096
#: The foot of the view.
HEIGHT = 2176
#: Clinker, not the red rock of the desert.
BIOME = "frontier_works"
ROAD = 1408
RAIL = 720
FLOOR = 2048
HILL = (224, 2432)
CRATER = (1152, 1792)
CUT = (2432, 3648)
#: A tunnel's height: a mine brace stands in it.
TUNNEL = 160
#: The powder store, a step above the crater's floor.
STORE = (752, 1920, 400, 112)

SKYLINE = (
    (0, ROAD),
    # The hill, from the tunnel's mouth to the rails and down again.
    (224, 1168), (416, 1104), (496, 1040), (560, 976), (656, 912), (704, 848), (800, 784), (864, RAIL),
    (1920, 784), (1984, 848), (2032, 912), (2128, 976), (2176, 1040), (2272, 1104), (2336, 1168),
    # The cut's floor, and its east side up to the road.
    (2432, FLOOR), (2848, 1984), (2960, 1920), (3008, 1856), (3136, 1792), (3184, 1728), (3296, 1664), (3344, 1600),
    (3472, 1536), (3536, 1472), (3648, ROAD),
)
HOLLOWS = (
    (HILL[0], ROAD - TUNNEL, HILL[1], ROAD),
    (CRATER[1], FLOOR - TUNNEL, HILL[1], FLOOR),
    (CRATER[0], RAIL, CRATER[1], FLOOR),
    (STORE[0], STORE[1] - STORE[3], CRATER[0], STORE[1]),
)
OUTCROPS = (
    # The crater's shelves below the road, and above it.
    (1152, 1984, 1312, FLOOR), (1152, 1920, 1232, 1984),
    (1680, 1728, 1792, 1776), (1152, 1536, 1232, 1584),
    (1152, 1152, 1232, 1200), (1680, 960, 1792, 1008), (1152, 784, 1232, 832),
)
#: The timber walks: the crater's, from its floor to the rails, and the ways up
#: each end of the hill. `(x, y, width)`.
WALKS = (
    (1280, 1856, 112), (1440, 1792, 192), (1440, 1664, 192), (1264, 1600, 96), (1280, 1472, 96),
    (1680, 1344, 96), (1440, 1280, 192), (1248, 1216, 112), (1280, 1088, 96), (1440, 1024, 192), (1440, 896, 192),
    (1264, 832, 96),
    (144, 1232, 80), (64, 1296, 80), (144, 1344, 80),
    (2432, 1344, 80), (2512, 1280, 80), (2432, 1216, 80),
)
#: What the walks stand on. `(x, y, width, height)`; the rock hides its foot.
FRAMES = ((1258, 832, 112, 576), (1272, 1472, 112, 576), (64, 1232, 160, 192), (2432, 1216, 160, 192))


def viaduct():
    """The crater's wall, and the rail spans in front of it. The piers go down
    to the rock below the road."""
    out = [prop("crater_back", "frontier_cinder_crater", CRATER[0], RAIL, CRATER[1] - CRATER[0], FLOOR - RAIL)]
    for x in range(0, WIDTH, 512):
        out += [
            prop(f"rail_pier_{pier}", "frontier_line_pier", pier - 6, ROAD - 8, 44, 648)
            for pier in (x + 12, x + 470)
            if any(west <= pier <= east for west, east in (CUT, CRATER))
        ]
        out.append(prop(f"rail_span_{x}", "frontier_belt_rail_span", x, 708, 512, 700))
    return [*out, *(prop(f"walk_frame_{x}_{y}", f"frontier_timber_frame_{w}", x, y, w, h) for x, y, w, h in FRAMES)]


def hollows():
    """The rock behind the tunnels, which hides the piers in it, and what the miners left in them."""
    store_x, store_floor, store_w, store_h = STORE
    return [
        prop("tube_back", "frontier_cinder_tube", CRATER[1], FLOOR - TUNNEL, HILL[1] - CRATER[1], TUNNEL),
        prop("store_back", "frontier_cinder_store", store_x, store_floor - store_h, store_w, store_h),
        prop("tunnel_back_west", "frontier_cinder_tunnel_west", HILL[0], ROAD - TUNNEL, CRATER[0] - HILL[0], TUNNEL),
        prop("tunnel_back_east", "frontier_cinder_tunnel_east", CRATER[1], ROAD - TUNNEL, HILL[1] - CRATER[1], TUNNEL),
        *(prop(f"road_lamp_{x}", "mine_lamp", x, ROAD - TUNNEL, 28, 54) for x in (344, 668, 988, 1908, 2168)),
        prop("tunnel_ore_cart", "mine_ore_cart", 440, ROAD - 29, 97, 29),
    ]


def trestle():
    """The road's burnt bridge. What is left of it is a hop apart. One span of
    loose timber falls when a body stands on it, and comes back later."""
    return [
        prop("trestle_west", "frontier_burnt_trestle_west", 2432, ROAD - 8, 320, 648),
        prop("trestle_fallen", "frontier_burnt_trestle_fallen", 2832, 1464, 128, 592),
        prop("trestle_bent", "frontier_burnt_trestle_bent", 3056, ROAD - 8, 144, 648),
        prop("trestle_east", "frontier_burnt_trestle_east", 3440, ROAD - 8, 208, 648),
        ledge("trestle_west_deck", 2432, ROAD, 320),
        ledge("trestle_fallen_deck", 2832, 1472, 128),
        ledge("trestle_bent_deck", 3056, ROAD, 144),
        entity("BreakablePlatform", 3280, ROAD, 80, 16, id="cinder_loose_span", name="charred span",
               look="unstable_ledge_timber", collision="Solid", trigger="OnStand", max_hp=1.0,
               respawn="AfterSeconds", respawn_seconds=3.0),
        ledge("trestle_east_deck", 3440, ROAD, 208),
    ]


def road_over_the_crater():
    x, w = CRATER[0], CRATER[1] - CRATER[0]
    return [prop("crater_bridge", "frontier_cinder_bridge", x, ROAD - 32, w, 88), ledge("crater_bridge", x, ROAD, w)]


def life():
    store_x, store_floor, store_w, store_h = STORE
    return [
        landforms.enemy("cinder_vulture", "vulture", 3010, 1220, 60, 66),
        landforms.enemy("cinder_tube_fire", "fire_elemental", 2140, FLOOR, 38, 70),
        landforms.enemy("cinder_crater_fire", "fire_elemental", 1480, FLOOR, 38, 70),
        landforms.enemy("cinder_tunnel_bandit", "one_armed_bandit", 800, ROAD, 48, 70),
        landforms.enemy("cinder_hill_bandit", "one_armed_bandit", 2080, 912, 48, 70),
        entity("NpcSpawn", 2560, FLOOR - 88, 172, 88, character_id="strandbeest_dune", brain_override="townsfolk_roam"),
        landforms.find("a coin on the burnt bent", "currency:10", 3128, ROAD),
        landforms.find("a coin on the crater's shelf", "currency:10", 1740, 960),
        landforms.find("a coin the fire left", "currency:10", 1190, 1536),
        landforms.find("a canteen in the lava tube", "health:2", 2350, FLOOR),
        breakable_wall("cinder_powder_store_wall", CRATER[0] - 48, store_floor - store_h, 48, store_h,
                       look="mine_seam_wall", hp=3, name="the cracked seam"),
        landforms.chest("the blasting crew's pay", "currency:80", store_x + 40, store_floor),
        sign("cinder_sign_trestle", 3800, ROAD - 150, "TRESTLE OUT. HILL ROAD BEYOND.", 300),
        sign("cinder_sign_halt", 584, RAIL - 230, "CINDER REACH HALT", 260),
        sign("cinder_sign_tunnel", 120, ROAD - 250, "CINDER HILL TUNNEL", 220),
    ]


def spill():
    """The coal wagon that lies on the rails over the crater while the line is
    closed, its coal in heaps that a blade breaks up, and where Abel Stroud
    stands to it."""
    return [
        prop("spilled_wagon", "frontier_line_tipped_wagon", 1592, RAIL - 136, 340, 136, present_when=rail_line.SPILL),
        *(breakable_wall(f"cinder_coal_heap_{n}", x, RAIL - 60, 96, 60, look=f"frontier_line_coal_heap_{n}", hp=3,
                         name="a heap of coal", reward="Currency", reward_amount=15, present_when=rail_line.SPILL)
          for n, x in ((1, 1270), (2, 1382), (3, 1494))),
        entity("DebugLabel", 1100, RAIL - 24, 1, 1, name="cinder_heaver", text=""),
    ]


def segment(seams):
    """The stretch's entities. `seams` are the edges of the stage that it is at."""
    return [
        *viaduct(), *hollows(), *trestle(), *road_over_the_crater(), *landforms.walks(WALKS, "frontier_cinder_walk"),
        *landforms.rock("cinder", WIDTH, rail_line.FOOT, SKYLINE, HOLLOWS, OUTCROPS),
        *seams, *rail_line.railway(RID), *spill(), *life(),
    ]
