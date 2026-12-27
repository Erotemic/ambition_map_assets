"""Red Mesa: a mountain that the road goes into and the railway goes through.

The road climbs to an adit in the mesa's side. A fall of rock closes the adit
half way, so the way through is up into the old gallery, over the fall and
down. The crew that came to clear it left its blasting box on the east side:
who gets there can push the plunger, and the road goes straight through after. The gallery's shaft goes on up to the halt, which stands in the rail
tunnel. Outside, scaffolds at each end of the tunnel go up to the mesa's top,
and the miners' chute comes down from there in one drop. Over the cap rock a chimney goes up
to the high country (`high_country.py`).

The art is `targets/props/frontier_red_mesa.py`; the numbers are its.
"""

from district_kit import breakable_wall, entity, ledge, prop, sign

import landforms
import rail_line

RID = rail_line.RED_MESA
WIDTH = 4096
#: The foot of the view.
HEIGHT = 1536
BIOME = "frontier"
ROAD = 1408
RAIL = 720
TOP = 256
#: The cap rock. The sky opens over the room's top (`sky.rs`): a jump from
#: here stays under it.
CAP = 192
#: The mesa, and the height of its adit.
MESA = (944, 3136)
ADIT = 1248
GALLERY = 1024
#: The rail tunnel's roof: the engine's stack goes under it.
TUNNEL_ROOF = 320
#: The cliffs over the rails. The mesa is wider under them, by a bench.
CLIFFS = (1104, 2976)

SKYLINE = (
    (0, ROAD), (944, 720), (1104, TOP), (1488, CAP + 32), (1632, CAP), (1888, CAP + 32), (2032, TOP), (2976, 720), (3136, ROAD),
)
HOLLOWS = (
    # The adit, which the fall closes, the gallery over it, and its two holes.
    (944, ADIT - 160, 3136, ADIT),
    (1376, GALLERY - 144, 2688, GALLERY),
    (1504, GALLERY, 1760, ADIT - 160), (2080, GALLERY, 2336, ADIT - 160),
    # The shaft to the rail tunnel, and the tunnel.
    (2400, RAIL, 2560, GALLERY - 144),
    (944, TUNNEL_ROOF, 3136, RAIL),
    # The assay room and the cracked seam that closes it, and the miners' chute.
    (2688, GALLERY - 112, 3040, GALLERY),
    (2800, TOP, 2880, TUNNEL_ROOF),
)
#: The rock that came down between the holes.
FALL = (1760, 2080)
WALKS = (
    # The steps up to each hole.
    (1504, 1184, 96), (1616, 1120, 96), (2240, 1184, 96), (2128, 1120, 96),
    (1504, 1056, 96), (1664, 1056, 96), (2080, 1056, 96), (2240, 1056, 96),
    (2400, 960, 80), (2480, 896, 80), (2400, 832, 80), (2480, 768, 80),
    # The west scaffold, from the rails to the top.
    (1008, 656, 96), (912, 592, 96), (1008, 528, 96), (912, 464, 96), (1008, 400, 96), (912, 336, 96), (1008, 272, 96),
    # The east one.
    (2976, 656, 96), (3072, 592, 96), (2976, 528, 96), (3072, 464, 96), (2976, 400, 96), (3072, 336, 96), (2976, 272, 96),
)


def talus():
    """The road's climb to the adit on each side of the mesa."""
    def slope(name, x0, y0, x1, y1):
        return entity("SurfaceChain", x0, min(y0, y1) - 16, 16, 16, name=name, fill=True,
                      points=f"{x0 - 32},{y0}; {x0},{y0}; {x1},{y1}; {x1 + 32},{y1}")

    return [slope("west_talus", 544, ROAD, 944, ADIT), slope("east_talus", 3136, ADIT, 3536, ROAD)]


def viaduct():
    """The rail spans up to each tunnel mouth, and the mine's far wall."""
    west, east = CLIFFS
    return [
        *(prop(f"rail_span_{at}", "frontier_belt_rail_span", at, 708, 512, 700) for at in (0, 512, 3072, 3584)),
        prop("chute_back", "frontier_red_mesa_chute", 2800, TOP, 80, TUNNEL_ROOF - TOP),
        *(prop(f"scaffold_{x}", "frontier_timber_frame_192", x, 224, 192, 496) for x in (912, 2976)),
        prop("mine_back", "frontier_red_mesa_mine", west, TUNNEL_ROOF, east - west, ADIT - TUNNEL_ROOF),
        *(prop(f"adit_back_{x}", "frontier_red_mesa_adit", x, ADIT - 160, 160, 160) for x in (MESA[0], east)),
        # The end of the gallery, past the mine's far wall.
        prop("gallery_back", "frontier_red_mesa_adit", east, ADIT - 376, 160, 160),
        *(prop(f"tunnel_rails_{at}", "frontier_red_mesa_rails", at, 708, 512, 24) for at in (944, 1456, 1968, 2480)),
        prop("tunnel_rails_end", "frontier_red_mesa_rails", MESA[1] - 512, 708, 512, 24),
    ]


def blast():
    """The fall, and the box that clears it. It is on the side that a traveler
    from Halfway Siding comes down to."""
    x0, x1 = FALL
    box = x1 + 336
    done = "world.flag_set red_mesa_road_open"
    return [
        prop("adit_rubble", "frontier_red_mesa_rubble", x0, ADIT - 48, x1 - x0, 48),
        entity("LockWall", x0, ADIT - 160, x1 - x0, 160, id="red_mesa_fall", name="the fall in the adit", gated_by=done,
               look="frontier_red_mesa_fall"),
        prop("blasting_wire", "frontier_red_mesa_fuse", x1, ADIT - 160, 337, 126),
        prop("blasting_box", "frontier_red_mesa_blasting_box", box - 24, ADIT - 56, 48, 56),
        entity("Switch", box - 28, ADIT - 64, 56, 64, id="red_mesa_blasting_box", name="the blasting box",
               prompt="Push the plunger", action="Activate", target_encounter="", prop="blasting_box",
               requires=f"not {done}", on_activate="world.set_flag red_mesa_blast true"),
    ]


def works():
    """What the miners left."""
    sets = [(1000, ADIT), (1240, ADIT), (2470, ADIT), (2640, ADIT), (2900, ADIT)]
    return [
        *(prop(f"mine_set_{x}", "mine_brace", x, floor - 160, 111, 160) for x, floor in sets),
        *(prop(f"adit_lamp_{x}", "mine_lamp", x, ADIT - 160, 28, 54) for x in (1180, 1440, 2580, 2840)),
        *(prop(f"gallery_lamp_{x}", "mine_lamp", x, GALLERY - 144, 28, 54) for x in (1420, 1880, 2620)),
        *(prop(f"halt_lamp_{x}", "mine_lamp", x, TUNNEL_ROOF, 28, 54) for x in (1360, 1600, 1840, 2240, 2700)),
        prop("gallery_rails", "mine_rail", 1760, GALLERY - 14, 240, 14),
        prop("gallery_cart", "mine_ore_cart", 1840, GALLERY - 41, 97, 29),
        prop("adit_hopper", "mine_hopper", 2720, ADIT - 104, 146, 104),
        prop("mesa_headframe", "mine_headframe", 2760, TOP - 160, 160, 160),
        *landforms.walks(WALKS, "frontier_cinder_walk"),
        # The chimney of the high country opens over the cap rock.
        ledge("chimney_step", 1648, 128, 96),
        entity("LoadingZone", 1696, 0, 128, 16, id="red_mesa_chimney", name="up the chimney to the high country",
               activation="EdgeExit", target_room="frontier_high_country", target_zone="high_country_chimney", bidirectional=True),
        # The chute's grate: a body goes down it, and not up.
        ledge("chute_grate", 2800, TOP, 80),
    ]


def life():
    return [
        landforms.enemy("mesa_vulture", "vulture", 2300, 160, 60, 66),
        landforms.enemy("mesa_bandit", "one_armed_bandit", 1240, TOP, 48, 70),
        landforms.enemy("mesa_big_bandit", "multi_armed_bandit", 2420, TOP, 74, 96),
        landforms.enemy("gallery_earth", "earth_elemental", 1960, GALLERY, 56, 84),
        landforms.enemy("adit_mite", "npc_exploding_mite", 2820, ADIT, 38, 66),
        entity("NpcSpawn", 3700, ROAD - 100, 128, 100, character_id="camel", brain_override="townsfolk_roam"),
        landforms.find("a coin by the fall", "currency:10", 1664, 1120),
        landforms.find("a coin in the shaft", "currency:10", 2520, 768),
        landforms.find("a flask on the scaffold", "health:2", 960, 336),
        landforms.find("a coin on the cap rock", "currency:25", 1760, CAP),
        landforms.chest("the claim jumper's stake", "currency:120", 1722, CAP),
        breakable_wall("red_mesa_assay_wall", 2688, GALLERY - 112, 48, 112, look="mine_seam_wall", hp=3,
                       name="the cracked seam"),
        landforms.chest("the assayer's float", "currency:80", 2900, GALLERY),
        sign("mesa_sign_west", 700, ADIT - 190, "RED MESA ADIT. ROAD GOES THROUGH.", 330),
        sign("mesa_sign_fall", 1300, ADIT - 100, "ROOF DOWN. USE THE GALLERY.", 270),
        sign("mesa_sign_halt", 1640, 400, "RED MESA HALT", 240),
    ]


def segment(seams):
    """The stretch's entities. `seams` are the edges of the stage that it is at."""
    return [
        *viaduct(), *works(), *blast(), *landforms.rock("mesa", WIDTH, rail_line.FOOT, SKYLINE, HOLLOWS), *talus(),
        *seams, *rail_line.railway(RID), *life(),
    ]
