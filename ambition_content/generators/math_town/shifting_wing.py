"""The shifting wing of Hylbert's Hotel: templates of a seeded dungeon.

Housekeeping rearranges this wing for each stay. The game makes each stay
from these rooms (`ambition_content::hotel::shifting_wing`): it chooses the
rooms, their order, which doors lead where, and which of the guests and
chests below are in each room, from the stay's seed. No room here is
entered as itself, and no zone here names its target: the game states it.

Zones the game reads, by id: `shifting_west` and `shifting_east` (side
exits), `shifting_door_a` and `shifting_door_b` (doors; a door the stay
does not use is taken away with its art), and `shifting_exit` (the door
back to the lobby). Use the Math-town generator to apply it.
"""

ENTRY = "math_shifting_entry"
HALL = "math_shifting_hall"
GAP = "math_shifting_gap"
CLOSET = "math_shifting_closet"
CHECKOUT = "math_shifting_checkout"

# Templates, in a row under the haunted wing, out of the way of it.
ROOMS_AT = {
    ENTRY: (8512, 1280, 640),
    HALL: (9984, 1920, 768),
    GAP: (12112, 1600, 960),
    CLOSET: (13904, 800, 640),
    CHECKOUT: (14912, 1280, 640),
}
FLOORS = {rid: (576 if height == 640 else 704) for rid, (_, _, height) in ROOMS_AT.items()}
ROOMS_Y = {rid: 6400 - FLOORS[rid] for rid in ROOMS_AT}


def builders(kit):
    """The wing's rooms, with the hotel family's helpers."""

    def prop(name, kind, x, y, w, h, flip_x=False):
        return (f'( type: "Prop", px: [{x}, {y}], size: [{w}, {h}], '
                f'fields: ( name: "{name}", kind: "{kind}"{", flip_x: true" if flip_x else ""} ) ),')

    def door(zone, name, x, floor):
        # The door's art is a prop named after its zone, so the game takes
        # both away from a door the stay does not use.
        return [prop(f"{zone}_art", "hylbert_room_door", x - 12, floor - 126, 72, 126),
                kit.pad(zone, name, x, floor - 96, 48, 96, "Door")]

    def side(rid, direction):
        _, w, _ = ROOMS_AT[rid]
        x = w - 16 if direction == "east" else 0
        return kit.pad(f"shifting_{direction}", "on through the shifting wing", x, FLOORS[rid] - 96, 16, 96, "EdgeExit")

    def sealed(rid, direction):
        _, w, _ = ROOMS_AT[rid]
        x = w - 16 if direction == "east" else 0
        return kit.solid(f"{direction}_seal", x, FLOORS[rid] - 96, 16, 96)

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

    def even_cuts(x, w, size):
        n = max(1, round(w / size))
        cuts = [x + round(k * w / n) for k in range(n + 1)]
        return list(zip(cuts, cuts[1:]))

    def marble(name, x, y, w):
        # The haunted wing's floor: each tile a still platform, its art and
        # its contact face the same (`haunted_wing.py`).
        return [(f'( type: "MovingPlatform", px: [{left}, {y}], size: [{right - left}, 32], '
                 f'fields: ( id: "{name}_{i}", name: "{name}_{i}", speed: 0.0, '
                 f'visual: "hylbert_floor_strip", one_way: false ) ),')
                for i, (left, right) in enumerate(even_cuts(x, w, 128))]

    # The luggage on a cart's deck, each a thing that breaks. The deck is 25
    # over the cart's feet (`hylbert_haunt_fittings.py`, `CART_DECK`).
    def loaded_cart(key, x, floor):
        def case(kind, dx, up, w, h):
            return kit.breakable_prop(f"{key}_{kind}", f"hylbert_case_{kind}", x + dx, floor - 25 - up, w, h, respawn="OnRoomReload")

        return [prop(key, "hylbert_luggage_cart", x, floor - 120, 128, 120),
                case("trunk", 16, 0, 60, 33), case("valise", 76, 0, 32, 44), case("open", 18, 27, 52, 49)]

    def shell(rid, spans=None):
        _, w, h = ROOMS_AT[rid]
        floor = FLOORS[rid]
        e = [kit.wing_wall(rid, w, floor)]
        e += [kit.solid("ceiling", 0, 0, w, 32),
              kit.solid("west_wall", 0, 32, 16, floor - 128),
              kit.solid("east_wall", w - 16, 32, 16, floor - 128)]
        for i, (left, right) in enumerate(spans if spans is not None else [(0, w)]):
            e += [kit.solid(f"floor_{i}", left, floor + 32, right - left, h - floor - 32),
                  *marble(f"{rid}_floor_{i}", left, floor, right - left)]
        for i, x in enumerate(range(320, w - 120, 320)):
            e.append(prop(f"{rid}_sconce_{i}", "hylbert_wall_sconce", x, floor - 248, 36, 54))
        # The wing's light comes up through the marble, never under a gap's edge.
        for i, (left, right) in enumerate(spans if spans is not None else [(0, w)]):
            for x in range(left + 190, right - 80, 530):
                e.append(prop(f"{rid}_crack_{i}_{x}", "hylbert_floor_crack", x, floor, 40, 32, flip_x=(x // 10) % 2 == 1))
        e.append(f'( type: "PlayerStart", px: [120, {floor - 48}], size: [28, 48], fields: ( name: "{rid}_spawn" ) ),')
        return e

    def finish(rid, e, title):
        return rid, kit.room(rid, e, title, theme="math_haunted",
                             bg="#1B1430", music="hylbert_haunted_wing")

    def entry():
        rid, floor = ENTRY, FLOORS[ENTRY]
        e = shell(rid)
        e += door("shifting_exit", "back to the lobby", 120, floor)
        e += door("shifting_door_a", "a side room", 760, floor)
        e += [sealed(rid, "west"), side(rid, "east"),
              *loaded_cart("shifting_luggage", 420, floor),
              enemy(rid, 1, "eigenghost", 1000, floor - 48, 48, 60),
              kit.label("shifting_sign", 300, 200, "THE SHIFTING WING / Rearranged nightly", 560)]
        return finish(rid, e, "The shifting wing. Housekeeping has moved the rooms again.")

    def hall():
        rid, floor = HALL, FLOORS[HALL]
        e = shell(rid)
        e += door("shifting_door_a", "a side room", 520, floor)
        e += door("shifting_door_b", "a side room", 1360, floor)
        e += [side(rid, "west"), side(rid, "east")]
        for i, (x, y, w) in enumerate([(280, 560, 160), (720, 480, 192), (1080, 432, 192), (1560, 528, 160)]):
            e.append(kit.ledge(f"hall_ledge_{i}", x, y, w))
        e += [enemy(rid, 1, "decomposing_specter", 640, floor, 36, 70),
              enemy(rid, 2, "eigenghost", 900, 420, 48, 60),
              enemy(rid, 3, "shift_operator", 1180, 380, 48, 78),
              enemy(rid, 4, "spectral_perturbation", 1600, 470, 64, 62),
              chest("a guest's forgotten tips", 1110, 432, 30),
              health("shifting_hall_first_aid", 1720, floor)]
        return finish(rid, e, "A hall of the shifting wing.")

    def gap():
        rid, floor = GAP, FLOORS[GAP]
        e = shell(rid, [(0, 608), (992, 1600)])
        e += door("shifting_door_a", "a side room", 200, floor)
        e += [side(rid, "west"), side(rid, "east"),
              *marble("gap_bottom", 608, 928, 384)]
        for i, (x, y, w) in enumerate([(648, 640, 112), (824, 592, 112),
                                       (624, 848, 112), (752, 768, 112), (872, 688, 112)]):
            e.append(kit.ledge(f"gap_step_{i}", x, y, w))
        e += [enemy(rid, 1, "eigenghost", 610, 536, 48, 60),
              enemy(rid, 2, "spectral_perturbation", 1020, 500, 64, 62),
              enemy(rid, 3, "decomposing_specter", 1260, floor, 36, 70),
              chest("what fell into the gap", 760, 928, 40)]
        return finish(rid, e, "A gap in the shifting wing. Mind it.")

    def closet():
        rid, floor = CLOSET, FLOORS[CLOSET]
        e = shell(rid)
        e += door("shifting_door_a", "back out", 160, floor)
        e += [sealed(rid, "west"), sealed(rid, "east"),
              enemy(rid, 1, "eigenghost", 520, floor - 48, 48, 60),
              enemy(rid, 2, "decomposing_specter", 640, floor, 36, 70),
              chest("the linen chest", 420, floor, 25)]
        return finish(rid, e, "A linen closet. Something has been folding the sheets.")

    def checkout():
        rid, floor = CHECKOUT, FLOORS[CHECKOUT]
        e = shell(rid)
        e += door("shifting_exit", "checkout: back to the lobby", 1080, floor)
        e += [side(rid, "west"), sealed(rid, "east"),
              enemy(rid, 1, "shift_operator", 600, floor, 48, 78),
              enemy(rid, 2, "eigenghost", 820, floor - 60, 48, 60),
              chest("the checkout float", 860, floor, 80),
              health("shifting_checkout_first_aid", 300, floor),
              kit.label("checkout_sign", 760, 200, "CHECKOUT / Leave your key at the desk", 480)]
        return finish(rid, e, "Checkout. The wing will be different tomorrow.")

    return entry, hall, gap, closet, checkout
