"""The haunted wing of Hylbert's Hotel. Use the Math-town generator to apply it."""

LANDING = "math_hotel_spectral_landing"
GALLERY = "math_hotel_eigen_gallery"
STAIR = "math_hotel_grand_stair"
GAP = "math_hotel_spectral_gap"
SUITES = "math_hotel_shifted_suites"
CHUTE = "math_hotel_laundry_chute"
SERVICE = "math_hotel_service_landing"
ARENA = "math_hotel_gram_reaper"
VAULT = "math_hotel_spectral_treasury"
SHORTCUT = "math_hotel_service_lift"
BOSS = "hylbert_hotel.gram_reaper"
REAPER_SIZE = (220, 340)
#: The fight of the suites (`encounters/goblin_encounter.ron`).
TURNDOWN = "spectral_turndown"

#: What `rhai/basis_lens.rhai` writes when the crystals of a room make a line
#: through its lens. The seal of the Reaper's floor asks for the two branches.
GALLERY_LIT = "spectral_lens_gallery"
GAP_LIT = "spectral_lens_gap"
SUITES_LIT = "spectral_lens_suites"
EITHER_BRANCH = f"world.flag_set {GAP_LIT} or world.flag_set {SUITES_LIT}"
BOTH_BRANCHES = f"world.flag_set {GAP_LIT} and world.flag_set {SUITES_LIT}"

# The wing has three levels round one stair:
#
#                     stair  -- suites --+
#   landing - gallery - stair  --  gap  -- chute
#                     stair  -- service - arena - vault
#
# The gap and the suites meet in the chute, so the two are one loop. The
# service landing's lift goes back to the wing's entrance, and the vault's to
# the lobby. Each number is the world y of a level's floor.
UPPER, ENTRY, LOWER = 4000, 4768, 5728
#: Each room: its world x, its size, and its floor from its top.
_ROOMS = {
    LANDING: (20000, 1280, 640, 576, ENTRY),
    GALLERY: (21280, 1920, 768, 704, ENTRY),
    STAIR: (23200, 1120, 2496, 2432, LOWER),
    SUITES: (24320, 2240, 768, 704, UPPER),
    GAP: (24320, 2240, 960, 704, ENTRY),
    CHUTE: (26560, 640, 1408, 1344, ENTRY),
    SERVICE: (24320, 1120, 640, 576, LOWER),
    ARENA: (25440, 1600, 768, 704, LOWER),
    VAULT: (27040, 800, 640, 576, LOWER),
}
ROOMS_AT = {rid: (x, w, h) for rid, (x, w, h, _, _) in _ROOMS.items()}
FLOORS = {rid: floor for rid, (_, _, _, floor, _) in _ROOMS.items()}
ROOMS_Y = {rid: level - floor for rid, (_, _, _, floor, level) in _ROOMS.items()}
#: The higher landings of the two tall rooms, from their tops.
STAIR_UPPER, STAIR_ENTRY = (level - ROOMS_Y[STAIR] for level in (UPPER, ENTRY))
CHUTE_UPPER = UPPER - ROOMS_Y[CHUTE]

#: A shove moves a crystal one cell. The crystals and the lenses are on the
#: same grid, so a player can make the line exact.
CELL = 32
#: No step that a player must take is higher. A single jump is 88.
STEP = 64


def builders(kit):
    """Use the hotel family's room, doorway, and collision helpers."""

    def prop(name, kind, x, y, w, h, flip_x=False):
        return (f'( type: "Prop", px: [{x}, {y}], size: [{w}, {h}], '
                f'fields: ( name: "{name}", kind: "{kind}"{", flip_x: true" if flip_x else ""} ) ),')

    def even_cuts(x, w, size):
        # `w` cut into equal pieces as near `size` as divide it: a strip of
        # tiles drawn to their boxes, none squeezed narrower than the rest.
        n = max(1, round(w / size))
        cuts = [x + round(k * w / n) for k in range(n + 1)]
        return list(zip(cuts, cuts[1:]))

    def marble(name, x, y, w):
        # A floor: each native tile is a still platform. Its art and its
        # contact face agree.
        return [(f'( type: "MovingPlatform", px: [{left}, {y}], size: [{right - left}, 32], '
                 f'fields: ( id: "{name}_{i}", name: "{name}_{i}", speed: 0.0, '
                 f'visual: "hylbert_floor_strip", one_way: false ) ),')
                for i, (left, right) in enumerate(even_cuts(x, w, 128))]

    def platform(name, x, y, w):
        # A ledge of the wing's marble: the skin (`math_haunted`) faces it,
        # holds it up on corbels and curls its ends (`terrain/hotel_roles.py`).
        return [kit.ledge(name, x, y, w)]

    def painted_door(zone, name, x, floor, to_room, to_zone):
        return [kit.wing_door(zone, x, floor),
                kit.door(zone, name, x, floor, to_room, to_zone, scene_art=True)]

    def enemy(rid, n, character, x, feet, w, h):
        return (f'( type: "EnemySpawn", px: [{x}, {feet - h}], size: [{w}, {h}], '
                f'fields: ( name: "{rid}_{n}", character_id: "{character}", '
                'brain: "combatant", respawn: "OnRoomReenter" ) ),')

    def chest(name, x, floor, amount):
        return (f'( type: "ChestSpawn", px: [{x}, {floor - 58}], size: [76, 58], '
                f'fields: ( name: "{name}", reward: "currency:{amount}" ) ),')

    def health(name, x, floor):
        return (f'( type: "PickupSpawn", px: [{x}, {floor - 28}], size: [24, 24], '
                f'fields: ( name: "{name}", kind: "health:2", respawn: "Never" ) ),')

    def packed_case(name, hinge, floor, packing, opened):
        state = "open" if opened else "closed"
        return kit.breakable_prop(name, f"math_luggage_{packing}_{state}", hinge - 50, floor + 4, 128, 104,
                                  max_hp=1.0, respawn="OnRoomReload")

    # The luggage on a cart's deck, each a thing that breaks. The deck is 25
    # over the cart's feet (`hylbert_haunt_fittings.py`, `CART_DECK`).
    def loaded_cart(key, x, floor):
        def case(kind, dx, up, w, h):
            return kit.breakable_prop(f"{key}_{kind}", f"hylbert_case_{kind}", x + dx, floor - 25 - up, w, h, respawn="OnRoomReload")

        return [prop(key, "hylbert_luggage_cart", x, floor - 120, 128, 120),
                case("trunk", 16, 0, 60, 33), case("valise", 76, 0, 32, 44), case("open", 18, 27, 52, 49)]

    def crystal(rid, n, kind, x, y):
        """A crystal of a lens, with its middle at (x, y). `kind` is the way
        it slides: "" for the one that breaks."""
        character = "hylbert_basis_crystal" + (f"_{kind}" if kind else "")
        return (f'( type: "EnemySpawn", px: [{x - 21}, {y - 21}], size: [42, 42], '
                f'fields: ( name: "{rid}_crystal_{n}", character_id: "{character}", '
                'brain: "combatant", respawn: "OnRoomReenter" ) ),')

    def lens_art(name, flag, x, y, size=64):
        """A lens with its middle at (x, y): dark, and lit once `flag` is set."""
        box = f"px: [{x - size // 2}, {y - size // 2}], size: [{size}, {size}]"
        return [f'( type: "Prop", {box}, fields: ( name: "{name}", kind: "hylbert_basis_lens" ) ),',
                f'( type: "Prop", {box}, fields: ( name: "{name}_lit", kind: "hylbert_basis_lens_lit", '
                f'present_when: "world.flag_set {flag}" ) ),']

    def lintel(name, x, top, floor):
        """The wall over a gate 72 wide at `x`. Its sides are on the grid of
        the collision (16), so it is no wider than it is authored."""
        w = 80 if (x - 4) % 16 == 0 else 64
        assert (x + 36 - w // 2) % 16 == 0, f"{name}: a gate at {x} has no lintel on the grid"
        return kit.solid(name, x + 36 - w // 2, top, w, floor - 126 - top)

    def lens_gate(rid, x, floor, up, flag, opened_by, area):
        """A gate across the room, with the lens over it that opens it. `up`
        is the height of the lens over the floor. `area` is the box that the
        crystals stay in (left, top, right, bottom)."""
        left, top, right, bottom = area
        middle, y = x + 36, floor - up
        return [lintel("lens_lintel", x, 32, floor),
                kit.lock_wall(f"{rid}_lens_gate", "the lens gate", x, floor - 126, 72, 126, opened_by, "hylbert_treasury_seal"),
                *lens_art(f"{rid}_lens", flag, middle, y),
                mark("basis_lens", middle, y),
                mark("basis_area_from", left, top), mark("basis_area_to", right, bottom)]

    def mark(name, x, y):
        """A point that the room's script reads."""
        return f'( type: "DebugLabel", px: [{x - 8}, {y - 8}], size: [16, 16], fields: ( name: "{name}", text: "", category: "Custom" ) ),'

    def carrier(name, x, y, w, **motion):
        return kit.entity("MovingPlatform", x, y, w, 16, id=name, name=name, one_way=True, visual="hylbert_floor_strip", **motion)

    def crumbling(name, x, y, w):
        """A ledge that falls under a body and comes back."""
        return kit.entity("BreakablePlatform", x, y, w, 16, id=name, name="a loose ledge", max_hp=1.0, respawn="AfterSeconds",
                          respawn_seconds=2.5, collision="Solid", trigger="OnStand", look="unstable_ledge_limestone", break_banner=False)

    def side_wall(name, x, height, openings):
        """A wall with a way through over each floor in `openings`."""
        out, y = [], 32
        for floor in sorted(openings):
            out.append(kit.solid(f"{name}_{y}", x, y, 16, floor - 96 - y))
            y = floor
        if y < height:
            out.append(kit.solid(f"{name}_{y}", x, y, 16, height - y))
        return out

    def storeys(rid, floors):
        """The wall of a tall room: one storey of paper over each floor, with
        its sconces."""
        _, w, _ = ROOMS_AT[rid]
        out, top = [], 0
        for i, floor in enumerate(floors):
            period = kit.wing_section(floor - top)
            out.append(kit.recessed_wall(f"{rid}_wall_{i}", "hylbert_wallpaper_panel", w, top, floor, period))
            out += [kit.on_wall(f"{rid}_sconce_{i}_{k}", "hylbert_wall_sconce", round(k * period / 4) - 18, floor - 200, 36, 54)
                    for k in range(1, int((w - 60) / (period / 4)) + 1)]
            top = floor
        return out

    def flight(name, steps):
        """Ledges given as (x, y, width), in the order that a body climbs them."""
        out = []
        for i, (x, y, w) in enumerate(steps):
            assert i == 0 or steps[i - 1][1] - y <= STEP, f"{name} {i} is too high a step"
            out += platform(f"{name}_{i}", x, y, w)
        return out

    def shell(rid, spans=None):
        _, w, h = ROOMS_AT[rid]
        floor = FLOORS[rid]
        e = [kit.wing_wall(rid, w, floor)]
        e += [kit.solid("ceiling", 0, 0, w, 32),
              kit.solid("west_wall", 0, 32, 16, floor - 128),
              kit.solid("east_wall", w - 16, 32, 16, floor - 128)]
        spans = spans if spans is not None else [(0, w)]
        for i, (left, right) in enumerate(spans):
            e += [kit.solid(f"floor_{i}", left, floor + 32, right - left, h - floor - 32),
                  *marble(f"{rid}_floor_{i}", left, floor, right - left)]
        e += kit.wing_sconces(rid, w, floor)
        # The wing's light comes up through the marble, never under a gap's edge.
        for i, (left, right) in enumerate(spans):
            for x in range(left + 190, right - 80, 530):
                e.append(prop(f"{rid}_crack_{i}_{x}", "hylbert_floor_crack", x, floor, 40, 32, flip_x=(x // 10) % 2 == 1))
        e += [prop(f"{rid}_chandelier", "hylbert_chandelier", w // 2 - 80, 32, 160, 128),
              f'( type: "PlayerStart", px: [80, {floor - 48}], size: [28, 48], fields: ( name: "{rid}_spawn" ) ),']
        return e

    def way(rid, name, side, floor, other, other_zone):
        """The way through a side wall at `floor`."""
        _, w, _ = ROOMS_AT[rid]
        return kit.edge(f"{rid}_{name}", "through the haunted wing", w - 16 if side == "east" else 0, floor - 96, 96,
                        other, f"{other}_{other_zone}", continuous=True)

    def join(rid, direction, other, other_zone=None):
        opposite = "west" if direction == "east" else "east"
        return way(rid, direction, direction, FLOORS[rid], other, other_zone or opposite)

    def finish(rid, e, title):
        return rid, kit.room(rid, e, title, theme="math_haunted",
                             bg="#20142B", music="hylbert_haunted_wing")

    def landing():
        rid, floor = LANDING, FLOORS[LANDING]
        e = shell(rid)
        e += painted_door(f"{rid}_entry", "back to the lobby", 80, floor,
                          kit.LOBBY, f"{kit.LOBBY}_spectral")
        e += painted_door(f"{rid}_service", "the service lift", 360, floor - 160,
                          SERVICE, f"{SERVICE}_lift")
        e += platform("service_lift_step", 168, floor - 56, 120)
        e += platform("service_lift_step_upper", 252, floor - 112, 112)
        e += platform("service_lift_landing", 340, floor - 160, 112)
        e += [kit.solid("landing_west_wall", 0, floor - 96, 16, 96),
              # The lift's gate, shut over its door until the breaker below
              # is thrown: the barrier is drawn as what it is.
              kit.lock_wall(f"{rid}_lift_lock", "the service lift gate", 348, floor - 286, 72, 126,
                            f"world.switch_on {SHORTCUT}", "hylbert_lift_gate"),
              *loaded_cart("abandoned_luggage", 560, floor),
              packed_case("landing_packing", 760, floor, "bidwell17", True),
              enemy(rid, 1, "eigenghost", 900, floor - 48, 48, 60),
              join(rid, "east", GALLERY),
              kit.label("wing_notice", 80, 240, "THE SPECTRAL WING / Service lift: locked from below", 680)]
        return finish(rid, e, "The haunted floors. The guests have not checked out.")

    def gallery():
        # A walk with the bellhops, then the first lens, with nobody near it:
        # two crystals that slide level.
        rid, floor = GALLERY, FLOORS[GALLERY]
        e = shell(rid)
        e += [join(rid, "west", LANDING), join(rid, "east", STAIR)]
        e += flight("gallery_ledge", [(280, 640, 144), (460, 576, 144), (640, 512, 208)])
        e += [enemy(rid, 1, "decomposing_specter", 480, floor, 36, 70),
              enemy(rid, 2, "eigenghost", 760, 460, 48, 60),
              enemy(rid, 3, "decomposing_specter", 920, floor, 36, 70),
              chest("the guest's lost deposit", 710, 512, 45),
              health("gallery_first_aid", 1090, floor),
              *lens_gate(rid, 1740, floor, 176, GALLERY_LIT, f"world.flag_set {GALLERY_LIT}", (1200, 560, 1680, 680)),
              crystal(rid, 1, "level", 1520, floor - 112), crystal(rid, 2, "level", 1392, floor - 48),
              kit.label("lens_notice", 1180, 330, "TWO VECTORS, ONE LINE / Strike a crystal to slide it. Send the line through the lens.", 520)]
        return finish(rid, e, "The Eigen Gallery. The bellhops still offer room service.")

    def stair():
        # The heart of the wing: the shrine and the Reaper's seal at its foot,
        # and a branch at each of the two levels over it.
        rid, floor = STAIR, FLOORS[STAIR]
        _, w, h = ROOMS_AT[rid]
        e = storeys(rid, (STAIR_UPPER, STAIR_ENTRY, floor))
        e += [kit.solid("ceiling", 0, 0, w, 32), kit.solid("floor_0", 0, floor + 32, w, h - floor - 32),
              *marble(f"{rid}_floor", 0, floor, w),
              *marble(f"{rid}_entry_west", 16, STAIR_ENTRY, 304), *marble(f"{rid}_entry_east", 800, STAIR_ENTRY, 304),
              *marble(f"{rid}_upper_east", 816, STAIR_UPPER, 288),
              *side_wall("west_wall", 0, floor, [STAIR_ENTRY]),
              *side_wall("east_wall", w - 16, floor, [STAIR_UPPER, STAIR_ENTRY, floor]),
              way(rid, "west", "west", STAIR_ENTRY, GALLERY, "east"),
              way(rid, "east", "east", STAIR_ENTRY, GAP, "west"),
              way(rid, "upper", "east", STAIR_UPPER, SUITES, "west"),
              way(rid, "lower", "east", floor, SERVICE, "west"),
              f'( type: "PlayerStart", px: [80, {STAIR_ENTRY - 48}], size: [28, 48], fields: ( name: "{rid}_spawn" ) ),',
              prop(f"{rid}_chandelier", "hylbert_chandelier", w // 2 - 120, 32, 240, 192)]
        # Two ledges carry a body over the well at the entry's level.
        e += platform("well_west", 392, STAIR_ENTRY, 128)
        e += platform("well_east", 600, STAIR_ENTRY, 128)
        # Up to the suites: a zigzag, with a rest on the west wall.
        e += flight("upper_stair", [(400, 1408, 144), (580, 1344, 144), (760, 1280, 144), (944, 1216, 160), (760, 1152, 144),
                                    (580, 1088, 144), (400, 1024, 144), (220, 960, 144), (16, 896, 176), (228, 832, 144),
                                    (420, 768, 144), (612, STAIR_UPPER, 128)])
        # Down to the shrine: the same, the other way about.
        e += flight("lower_stair", [(640, 2368, 144), (460, 2304, 144), (280, 2240, 144), (100, 2176, 144), (280, 2112, 144),
                                    (460, 2048, 144), (640, 1984, 144), (820, 1920, 144), (944, 1856, 160), (780, 1792, 128),
                                    (600, 1728, 144), (420, 1664, 144), (240, 1600, 144), (420, 1536, 144)])
        e += [f'( type: "ShrineSpawn", px: [420, {floor - 80}], size: [44, 80], fields: ( id: "{rid}_shrine", name: "the shrine of the grand stair" ) ),',
              # The Reaper's floor: a porch, and the seal in it under the two
              # lenses that the branches light.
              kit.solid("seal_porch", 928, 2224, 176, 48), lintel("seal_lintel", 948, 2272, floor),
              kit.lock_wall(f"{rid}_seal", "the seal of the last checkout", 948, floor - 126, 72, 126, BOTH_BRANCHES, "hylbert_treasury_seal"),
              *lens_art(f"{rid}_lens_gap", GAP_LIT, 976, 2184, 56), *lens_art(f"{rid}_lens_suites", SUITES_LIT, 1056, 2184, 56),
              enemy(rid, 1, "eigenghost", 700, 1120, 48, 60),
              enemy(rid, 2, "spectral_perturbation", 420, 900, 64, 62),
              enemy(rid, 3, "eigenghost", 380, 1900, 48, 60),
              enemy(rid, 4, "decomposing_specter", 700, floor, 36, 70),
              chest("a tip for the lift boy", 40, 896, 40),
              health("stair_first_aid", 120, floor),
              kit.label("stair_notice", 60, STAIR_ENTRY - 220, "UP: the suites / ACROSS: the gap / DOWN: final checkout", 520),
              kit.label("seal_notice", 480, floor - 190, "RANK 2 REQUIRED / Light both lenses.", 420)]
        return finish(rid, e, "The Grand Stair. Every floor of the wing leaves from here.")

    def spectral_gap():
        # Two holes to cross: a carrier over the first, loose ledges over the
        # second. A fall costs the climb back out. The lens at the end takes a
        # crystal that slides level and one that rises.
        rid, floor = GAP, FLOORS[GAP]
        _, w, _ = ROOMS_AT[rid]
        holes = [(416, 800), (1024, 1408)]
        e = shell(rid, [(0, 416), (800, 1024), (1408, w)])
        e += [way(rid, "west", "west", floor, STAIR, "east"), way(rid, "east", "east", floor, CHUTE, "west")]
        for i, (left, right) in enumerate(holes):
            e += [prop(f"the_spectral_gap_{i}", "hylbert_spectral_gap", left, floor - 112, 384, 336),
                  *marble(f"gap_bottom_{i}", left, 928, 384)]
            e += flight(f"gap_return_{i}", [(left + 24, 864, 112), (left + 160, 800, 112), (left + 272, 736, 112)])
        e += [carrier("gap_carrier", 424, 672, 112, sweep_dx=248.0, speed=95.0),
              crumbling("gap_loose_0", 1072, 656, 96), crumbling("gap_loose_1", 1216, 624, 96),
              *flight("gap_high", [(860, 640, 104), (1000, 576, 112), (1160, 512, 176)]),
              enemy(rid, 1, "eigenghost", 600, 560, 48, 60),
              enemy(rid, 2, "spectral_perturbation", 1230, 420, 64, 62),
              enemy(rid, 3, "decomposing_specter", 900, floor, 36, 70),
              enemy(rid, 4, "decomposing_specter", 1240, 928, 36, 70),
              enemy(rid, 5, "spectral_perturbation", 1900, 420, 64, 62),
              chest("the missing eigenvalue", 1200, 512, 70),
              health("gap_first_aid", 580, 928),
              *lens_gate(rid, 2100, floor, 224, GAP_LIT, EITHER_BRANCH, (1480, 440, 2040, 680)),
              crystal(rid, 1, "level", 1624, floor - 48), crystal(rid, 2, "rise", 1848, floor - 72),
              *platform("gap_lens_step", 1700, 640, 96),
              kit.label("gap_notice", 60, 320, "THE SPECTRAL GAP / The hole keeps this floor stable.", 340),
              kit.label("gap_lens_notice", 1500, 330, "Strike it from below to raise it, from above to lower it.", 460)]
        return finish(rid, e, "The Spectral Gap. Mind the gap; it holds the space together.")

    def suites():
        # Housekeeping holds the floor: a fight, then a lens with one crystal
        # that has no place on the line.
        rid, floor = SUITES, FLOORS[SUITES]
        e = shell(rid)
        e += [way(rid, "west", "west", floor, STAIR, "upper"), way(rid, "east", "east", floor, CHUTE, "upper")]
        e += flight("suite_balcony", [(420, 640, 160), (620, 576, 176), (840, 512, 208), (1090, 576, 160)])
        e += [lintel("suite_lock_lintel", 180, 32, floor),
              kit.entity("LockWall", 180, floor - 126, 72, 126, id=f"{rid}_lock", name=f"{rid}_lock", look="hylbert_lift_gate"),
              kit.entity("EncounterTrigger", 320, 32, 64, floor - 32, id=TURNDOWN, name=f"{TURNDOWN}_trigger", camera_zoom=1.1),
              kit.entity("Switch", 110, floor - 32, 24, 32, id=f"{rid}_again", name="the bell of the suites", prompt="Ring for service again",
                         action="ResetEncounter", target_encounter=TURNDOWN),
              lintel("suite_lintel", 1396, 32, floor),
              kit.lock_wall(f"{rid}_grille", "the grille of the suites", 1396, floor - 126, 72, 126,
                            f"encounter.cleared {TURNDOWN}", "hylbert_lift_gate"),
              *loaded_cart("suite_luggage", 700, floor),
              packed_case("suite_fallen_case", 850, floor, "gobel10", False),
              packed_case("suite_open_case", 1000, floor, "trump11", True),
              chest("the room n plus one gratuity", 906, 512, 55),
              enemy(rid, 1, "shift_operator", 1980, 460, 48, 78),
              *lens_gate(rid, 2100, floor, 208, SUITES_LIT, EITHER_BRANCH, (1540, 440, 2040, 680)),
              crystal(rid, 1, "level", 1592, floor - 48), crystal(rid, 2, "free", 1832, floor - 64), crystal(rid, 3, "", 1720, floor - 192),
              *platform("suite_lens_step", 1660, 608, 112),
              kit.label("suite_lens_notice", 1500, 330, "Every crystal must lie on the line. One of these can break.", 480)]
        return finish(rid, e, "The Shifted Suites. Housekeeping moves every guest one room along.")

    def chute():
        # The way between the two branches: a climb with a lift in it.
        rid, floor = CHUTE, FLOORS[CHUTE]
        _, w, h = ROOMS_AT[rid]
        e = storeys(rid, (CHUTE_UPPER, floor))
        e.append(packed_case("chute_packing", 408, floor, "gobel5", True))
        e += [kit.solid("ceiling", 0, 0, w, 32), kit.solid("floor_0", 0, floor + 32, w, h - floor - 32),
              *marble(f"{rid}_floor", 0, floor, w), *marble(f"{rid}_upper", 16, CHUTE_UPPER, 240),
              *side_wall("west_wall", 0, floor, [CHUTE_UPPER, floor]), *side_wall("east_wall", w - 16, floor, []),
              way(rid, "west", "west", floor, GAP, "east"), way(rid, "upper", "west", CHUTE_UPPER, SUITES, "east"),
              f'( type: "PlayerStart", px: [80, {floor - 48}], size: [28, 48], fields: ( name: "{rid}_spawn" ) ),',
              carrier("chute_lift", 264, floor - 32, 80, lift_dy=-(floor - 32 - CHUTE_UPPER), speed=120.0)]
        # The ledges go up each side of the lift, for a body that does not wait.
        e += flight("chute_east", [(496 if k % 2 else 352, floor - STEP * k, 128) for k in range(1, 13)])
        e += [enemy(rid, 1, "spectral_perturbation", 500, 760, 64, 62),
              enemy(rid, 2, "eigenghost", 140, 940, 48, 60),
              *platform("chute_shelf", 16, floor - 384, 176), chest("the odd sock", 60, floor - 384, 65)]
        return finish(rid, e, "The Laundry Chute. Everything comes out one floor away.")

    def service():
        rid, floor = SERVICE, FLOORS[SERVICE]
        e = shell(rid)
        e += [way(rid, "west", "west", floor, STAIR, "lower"), join(rid, "east", ARENA),
              (f'( type: "Switch", px: [320, {floor - 32}], size: [24, 32], '
               f'fields: ( id: "{SHORTCUT}", name: "service lift breaker", prompt: "Restore the service lift", '
               'action: "ResetEncounter", target_encounter: "" ) ),'),
              health("service_first_aid", 560, floor),
              kit.label("reaper_notice", 480, 240, "GRAM REAPER / Final checkout", 540)]
        e += platform("service_lift_step_lower", 520, floor - 64, 112)
        e += platform("service_lift_step_upper", 368, floor - 112, 128)
        e += painted_door(f"{rid}_lift", "the service lift to the wing entrance", 388, floor - 112,
                          LANDING, f"{LANDING}_service")
        e.append(kit.lock_wall(f"{rid}_lift_lock", "the service lift gate", 376, floor - 238, 72, 126,
                               f"world.switch_on {SHORTCUT}", "hylbert_lift_gate"))
        return finish(rid, e, "The service landing. Restore the lift before the last guest.")

    def arena():
        rid, floor = ARENA, FLOORS[ARENA]
        boss_w, boss_h = REAPER_SIZE
        e = shell(rid)
        e += [join(rid, "west", SERVICE), join(rid, "east", VAULT),
              # The way in shuts while he fights (Q190), in the passage's own
              # column: a blow by the west wall carried the player out of the
              # room, and the fight with it.
              kit.lock_wall("hylbert_reaper_way_in", "the Reaper's checkout gate", 0, floor - 96, 16, 96,
                            f"boss.at_rest {BOSS}", "hylbert_treasury_seal"),
              kit.solid("treasury_lintel", 1408, 32, 72, floor - 158),
              # The treasury's grille and its seal, under the lintel: a
              # barrier, not a door, until the reaper falls.
              kit.lock_wall("hylbert_reaper_treasury_seal", "the treasury seal", 1408, floor - 126, 72, 126,
                            f"boss.cleared {BOSS}", "hylbert_treasury_seal"),
              (f'( type: "BossSpawn", px: [{955 - boss_w // 2}, {floor - 14 - boss_h}], size: [{boss_w}, {boss_h}], '
               f'fields: ( name: "Gram Reaper", brain: "PhaseScript:gram_reaper_boss", encounter_id: "{BOSS}" ) ),')]
        # Each step is under its ledge: beside it, a body that walks off the
        # step hangs from the ledge's lip.
        for i, (x, y, w) in enumerate([(176, 656, 96), (144, 608, 160), (1232, 608, 160), (1264, 656, 96)]):
            e += platform(f"reaper_ledge_{i}", x, y, w)
        return finish(rid, e, "The Gram Reaper. The treasury opens after the final checkout.")

    def vault():
        rid, floor = VAULT, FLOORS[VAULT]
        e = shell(rid)
        e += [join(rid, "west", ARENA), kit.solid("vault_east_wall", 784, floor - 96, 16, 96),
              chest("the spectral wing's unclaimed deposits", 420, floor, 250),
              health("treasury_first_aid", 580, floor),
              packed_case("treasury_closed_case", 290, floor, "bidwell17", False),
              packed_case("treasury_open_case", 660, floor, "gobel10", True)]
        e += painted_door(f"{rid}_return", "staff lift to the lobby", 160, floor,
                          kit.LOBBY, f"{kit.LOBBY}_staff")
        # The staff door in the lobby is for arrivals.
        e[-1] = e[-1].replace("bidirectional: true", "bidirectional: false")
        return finish(rid, e, "The unclaimed deposits. The hotel can always take one more.")

    return landing, gallery, stair, spectral_gap, suites, chute, service, arena, vault
