"""The street doors of the capital: a hall of flats, or a shop of one trade.

Each is one room with the same shell. `LOBBIES` says what stands in it, in
pieces at the size of the people (`targets/props/frontier_furniture_props.py`),
furthest back first. What a careless traveler would break, breaks.
"""

from district_kit import WALL, breakable_prop, entity, prop, resident, sign
from rail_line import hidden

W, H, FLOOR, TOP = 1088, 576, 448, 16
BAY = 176
GALLERY = FLOOR - 144
#: The door of the flat on the ground floor, from the end of the gallery, for a
#: stair at the west (-1) and at the east (1).
FLAT_DOOR = {-1: 34, 1: 110}
RUN = 224


class Hall:
    """The pieces of one room, in the order that they are drawn."""

    def __init__(self, rid):
        self.rid, self.rows, self.n = rid, [], 0

    def put(self, kind, x, y, w, h, **fields):
        """A piece with its foot on `y`."""
        self.n += 1
        look = kind if kind.startswith(("workshop_", "saloon_")) else f"western_{kind}"
        self.rows.append(prop(f"{self.rid}_{kind}_{self.n}", look, x, y - h, w, h, draw="Structure", **fields))

    def loose(self, kind, x, y, w, h, hp=1):
        self.n += 1
        self.rows.append(breakable_prop(f"{self.rid}_{kind}_{self.n}", f"western_{kind}", x, y, w, h, max_hp=float(hp),
                                        respawn="OnRoomReload", draw="Structure"))

    def light(self, x, y, radius, intensity=0.55, color="#ffd49a"):
        self.n += 1
        self.rows.append(entity("LightSource", x - 16, y - 16, 32, 32, name=f"{self.rid}_light_{self.n}", radius=radius,
                                color=color, intensity=intensity))

    def walls(self, skin, windows, bays=6):
        for i in range(bays):
            x = 16 + BAY * i
            self.put(f"{skin}_window_wall" if i in windows else f"{skin}_wall", x, FLOOR, BAY, FLOOR - TOP)
        for i in windows:
            x = 16 + BAY * i
            self.put("workshop_home_pane", x + 50, 308, 76, 116)
            self.put("workshop_home_window", x + 42, 316, 92, 132)
        for x in (130, 402, 686, 958)[:bays - 2]:
            self.put("workshop_pendant_lamp", x - 18, TOP + 154, 36, 154)

    def curtains(self, i):
        x = 16 + BAY * i
        self.put("workshop_curtain", x + 26, 318, 36, 142)
        self.put("workshop_curtain", x + 114, 318, 36, 142, flip_x=True)

    def board(self, x, y, text):
        """A painted board with its words, round `x`. Between the windows there
        is room for 34 letters."""
        assert len(text) <= 34, text
        w = max(200, 12 * len(text) + 28)
        self.put("board", x - w // 2, y + 26, w, 32)
        self.n += 1
        self.rows.append(sign(f"{self.rid}_sign_{self.n}", x, y, text, w - 24))

    def sconce(self, x, y=300):
        self.put("sconce", x - 12, y + 17, 24, 34)
        self.light(x, y - 4, 190)

    def stair(self, side, doors=("blue", "red")):
        """The stair up to a gallery of flats, at the west (-1) or the east (1)."""
        east = side > 0
        x0, end = (W - WALL - 208, 640) if east else (WALL, 224)
        self.put("post", x0 + (4 if east else 190), FLOOR, 14, FLOOR - GALLERY - 24)
        for n, color in enumerate(doors):
            self.put(f"flat_door_{color}", x0 + 22 + n * 100, GALLERY, 64, 104)
        self.put("gallery", x0, GALLERY + 30, 208, 30)
        for n in range(2):
            self.put("rail", x0 + 104 * n, GALLERY, 104, 34)
        self.put("stair", end, FLOOR, RUN, FLOOR - GALLERY + 34, **({} if east else {"flip_x": True}))
        points = f"{end},{FLOOR}; {end + RUN},{GALLERY}" if east else f"{end},{GALLERY}; {end + RUN},{FLOOR}"
        self.rows += [
            hidden(f"{self.rid}_gallery", x0, GALLERY, 208),
            entity("SurfaceChain", end, GALLERY - 16, 16, 16, name=f"{self.rid}_stair", points=points, fill=False),
        ]
        return x0


def flats(skin, side, name, doors, things):
    """A hall of flats: its stair at `side`, and `things` on the other side."""
    def furnish(r):
        r.walls(skin, (1, 4))
        r.curtains(1 if side > 0 else 4)
        x0 = r.stair(side, doors[:2])
        r.put(f"flat_door_{doors[2]}", x0 + FLAT_DOOR[side], FLOOR, 64, 104)
        r.sconce(484), r.sconce(604)
        r.board(544, 244, name)
        base = 16 if side > 0 else 640
        for kind, x, up, w, h, *broken in things:
            (r.loose if broken else r.put)(kind, base + x, FLOOR - up, w, h)
    return furnish


def shop(skin, name, says, things, loose=(), light="#ffd49a"):
    """A shop: its board, its hours, and its stock."""
    def furnish(r):
        r.walls(skin, (1, 4))
        r.sconce(484), r.sconce(604)
        r.board(544, 200, name)
        r.board(544, 244, says)
        for kind, x, up, w, h in things:
            r.put(kind, x, FLOOR - up, w, h)
        for kind, x, up, w, h, *hp in loose:
            r.loose(kind, x, FLOOR - up, w, h, *hp)
        r.light(260, 250, 260, 0.5, light)
        r.light(840, 250, 260, 0.5, light)
    return furnish


# What stands on the free side of a hall: (piece, from its left side, over the
# floor, width, height[, "breaks"]).
POST = ("letter_boxes", 330, 58, 88, 60)
LOBBIES = {
    "arcade_grocer": shop("public", "TARE & DAUGHTER, GROCERS", "BACK AT NOON. WEIGH IT YOURSELF.", (
        ("tins", 40, 0, 96, 100), ("tins", 140, 0, 96, 100), ("hams", 344, 108, 88, 52), ("counter", 300, 0, 144, 44),
        ("scales", 330, 44, 32, 32), ("saloon_till", 400, 44, 32, 32), ("tins", 960, 0, 96, 100), ("sacks", 880, 0, 62, 36),
        ("pram", 620, 0, 54, 44),
    ), (("crate_apples", 690, 0, 48, 32), ("crate_roots", 742, 0, 48, 32), ("crate_oranges", 716, 32, 48, 32), ("barrel", 812, 0, 34, 44, 2), ("jars", 56, 100, 66, 22))),
    "arcade_clothier": shop("paper", "SELVEDGE, CLOTHIER", "HEMS TODAY. SLEEVES TOMORROW.", (
        ("cloth", 40, 0, 92, 96), ("cloth", 136, 0, 92, 96), ("counter", 300, 0, 144, 44), ("saloon_till", 400, 44, 32, 32),
        ("garments", 640, 0, 96, 76), ("garments", 746, 0, 96, 76), ("dress_form", 876, 0, 32, 70), ("sewing", 930, 0, 64, 52),
    ), (("looking_glass", 246, 0, 36, 84), ("dress_form", 1016, 0, 32, 70, 2))),
    "arcade_metal_shop": shop("clay", "PEWTER BROS. METAL BY THE FOOT", "RING THE ANVIL FOR SERVICE.", (
        ("pipes", 40, 0, 88, 104), ("wares", 140, 0, 96, 100), ("pans", 340, 96, 104, 62), ("work_bench", 300, 0, 112, 44),
        ("anvil", 660, 0, 56, 42), ("wares", 750, 0, 96, 100), ("wares", 850, 0, 96, 100), ("pipes", 968, 0, 88, 104),
    ), (("bucket", 420, 0, 18, 22), ("bucket", 730, 0, 18, 22)), "#ffb877"),
    "arcade_corner_store": shop("public", "THE CORNER STORE. NOT ON A CORNER.", "OPEN WHEN THE DOOR IS OPEN.", (
        ("papers", 440, 0, 44, 60), ("tins", 40, 0, 96, 100), ("counter", 230, 0, 144, 44), ("saloon_till", 330, 44, 32, 32),
        ("wares", 970, 0, 96, 100), ("palm", 620, 0, 44, 84), ("bench", 690, 0, 96, 36), ("sacks", 890, 0, 62, 36), ("umbrellas", 800, 0, 24, 46),
    ), (("jars", 246, 44, 66, 22), ("barrel", 148, 0, 34, 44, 2), ("crate_oranges", 836, 0, 48, 32))),
    "arcade_masonry_house": shop("clay", "THE MASONS' HOUSE", "THE LIONS ARE FRIENDLY.", (
        ("blocks", 40, 0, 64, 48), ("capital_stone", 124, 0, 54, 44), ("stone_head", 200, 0, 40, 56), ("work_bench", 300, 0, 112, 44),
        ("stone_head", 336, 44, 30, 42), ("desk", 650, 0, 128, 44), ("desk_things", 690, 44, 52, 26), ("notices", 676, 92, 72, 50),
        ("capital_stone", 830, 0, 54, 44), ("blocks", 900, 0, 64, 48), ("blocks", 976, 0, 64, 48), ("stone_head", 990, 48, 40, 56),
    )),
    "arcade_lodging": flats("paper", 1, "MRS. QUILL'S LODGINGS", ("red", "green", "blue"), (
        ("desk", 60, 0, 128, 44), ("desk_things", 64, 44, 52, 26), ("keys", 88, 90, 72, 54), ("tall_clock", 214, 0, 28, 92),
        ("bench", 262, 0, 96, 36), ("umbrellas", 370, 0, 24, 46, True), ("palm", 412, 0, 44, 84))),
    "cliff_block_0_0": flats("public", -1, "CLIFF BLOCK 1", ("blue", "green", "red"), (
        POST, ("bench", 60, 0, 96, 36), ("palm", 170, 0, 44, 84), ("bicycle", 232, 0, 70, 44), ("tall_clock", 380, 0, 28, 92))),
    "cliff_block_0_1": flats("clay", 1, "CLIFF BLOCK 2", ("green", "red", "green"), (
        ("letter_boxes", 60, 58, 88, 60), ("pram", 74, 0, 54, 44), ("bench", 168, 0, 96, 36), ("notices", 180, 66, 72, 50), ("palm", 300, 0, 44, 84), ("crate_roots", 372, 0, 48, 32, True))),
    "cliff_block_0_2": flats("paper", -1, "CLIFF BLOCK 3", ("red", "blue", "green"), (
        POST, ("tall_clock", 40, 0, 28, 92), ("bench", 90, 0, 96, 36), ("umbrellas", 200, 0, 24, 46, True), ("looking_glass", 250, 0, 36, 84, True), ("pram", 344, 0, 54, 44))),
    "cliff_block_1_0": flats("public", -1, "CLIFF BLOCK 4", ("green", "blue", "blue"), (
        POST, ("bench", 160, 0, 96, 36), ("notices", 172, 66, 72, 50), ("bicycle", 60, 0, 70, 44), ("palm", 276, 0, 44, 84), ("bucket", 360, 0, 18, 22, True))),
    "cliff_block_1_1": flats("clay", -1, "CLIFF BLOCK 5", ("blue", "red", "green"), (
        POST, ("sacks", 60, 0, 62, 36), ("bicycle", 134, 0, 70, 44), ("bench", 220, 0, 96, 36), ("crate_apples", 350, 0, 48, 32, True))),
    "cliff_block_1_2": flats("paper", 1, "CLIFF BLOCK 6", ("green", "green", "red"), (
        ("letter_boxes", 330, 58, 88, 60), ("looking_glass", 48, 0, 36, 84, True), ("bench", 100, 0, 96, 36), ("palm", 210, 0, 44, 84), ("tall_clock", 270, 0, 28, 92), ("pram", 340, 0, 54, 44))),
    "cliff_block_2_0": flats("public", 1, "CLIFF BLOCK 7", ("red", "blue", "green"), (
        ("letter_boxes", 60, 58, 88, 60), ("bicycle", 62, 0, 70, 44), ("bicycle", 150, 0, 70, 44), ("notices", 200, 78, 72, 50), ("bench", 250, 0, 96, 36), ("umbrellas", 372, 0, 24, 46, True))),
    "cliff_block_2_2": flats("clay", 1, "CLIFF BLOCK 9. THERE IS NO 8.", ("blue", "blue", "blue"), (
        ("letter_boxes", 330, 58, 88, 60), ("palm", 50, 0, 44, 84), ("bench", 110, 0, 96, 36), ("wash_tub", 226, 0, 52, 40), ("tall_clock", 300, 0, 28, 92), ("bucket", 346, 0, 18, 22, True))),
    "ward_1_upper_house": flats("paper", -1, "UPPER HOUSE", ("blue", "blue", "red"), (
        ("letter_boxes", 60, 58, 88, 60), ("tall_clock", 176, 0, 28, 92), ("desk", 230, 0, 128, 44), ("desk_things", 268, 44, 52, 26), ("palm", 376, 0, 44, 84))),
    "ward_1_upper_shop": shop("paper", "HIGH TERRACE BOOKS & PAPERS", "NO SCROLLING.", (
        ("papers", 40, 0, 44, 60), ("papers", 92, 0, 44, 60), ("papers", 144, 0, 44, 60), ("tall_clock", 206, 0, 28, 92), ("counter", 290, 0, 144, 44),
        ("saloon_till", 390, 44, 32, 32), ("bench", 650, 0, 96, 36), ("notices", 662, 66, 72, 50), ("palm", 770, 0, 44, 84), ("papers", 846, 0, 44, 60),
        ("papers", 898, 0, 44, 60), ("papers", 950, 0, 44, 60)), (("jars", 306, 44, 66, 22),)),
    "rail_workers_house": flats("clay", 1, "RAIL WORKERS' HOUSE", ("green", "blue", "green"), (
        ("letter_boxes", 330, 58, 88, 60), ("workshop_coat_pegs", 60, 76, 62, 54), ("bench", 44, 0, 96, 36), ("tack_box", 154, 0, 48, 64), ("notices", 214, 72, 72, 50), ("bicycle", 222, 0, 70, 44), ("lantern", 168, 64, 18, 36, True))),
    "rail_workers_courtyard": shop("clay", "THE COURT. NO BALL GAMES.", "WASHING DAY IS ALSO TOMORROW.", (
        ("laundry", 36, 96, 176, 74), ("laundry", 212, 96, 176, 74), ("wash_tub", 70, 0, 52, 40), ("wash_tub", 250, 0, 52, 40), ("hand_pump", 160, 0, 36, 66),
        ("bench", 640, 0, 96, 36), ("palm", 756, 0, 44, 84), ("bicycle", 830, 0, 70, 44), ("trough", 930, 0, 84, 28),
    ), (("bucket", 206, 0, 18, 22), ("bucket", 316, 0, 18, 22))),
    "rail_workers_artisan": shop("public", "POTS BY CLAY FINCH", "YOU BREAK IT, I MAKE ANOTHER.", (
        ("pots", 40, 0, 96, 100), ("wheel", 170, 0, 50, 46), ("wash_tub", 236, 0, 52, 40), ("counter", 310, 0, 144, 44), ("work_bench", 650, 0, 112, 44),
        ("sacks", 780, 0, 62, 36),
    ), (("pots", 860, 0, 96, 100), ("pots", 960, 0, 96, 100))),
}

# Who keeps a room, where they stand, and the two places that they go to in a
# round of the shop: the shelf that they fill, and the other side of the room.
# The breakable pieces have an owner (`property` in `npc_lives.ron`).
KEEPERS = {
    "arcade_grocer": ("grocer", 372, 190, 900), "arcade_clothier": ("clothier", 372, 740, 962),
    "arcade_metal_shop": ("tinsmith", 356, 200, 688), "arcade_corner_store": ("shopkeeper", 302, 100, 460),
    "arcade_lodging": ("landlady", 140, 246, 400), "ward_1_upper_shop": ("bookseller", 362, 116, 890),
    "rail_workers_artisan": ("potter", 382, 196, 706),
}

# The flat behind the ground-floor door of a hall: which side its door is on
# in the hall, its color, its walls, the people who sleep there, in the order
# of their beds, and what else stands in it.
FLATS = {
    "arcade_lodging": (1, "blue", "paper", ("landlady", "nell", "rima"), (("tall_clock", 470, 0, 28, 92),)),
    "cliff_block_0_0": (-1, "red", "public", ("clothier", "tare"), (("dress_form", 330, 0, 32, 70), ("sacks", 392, 0, 62, 36))),
    "cliff_block_0_1": (1, "green", "clay", ("tinsmith",), (("work_bench", 200, 0, 112, 44), ("pans", 176, 96, 104, 62), ("palm", 360, 0, 44, 84))),
    "cliff_block_0_2": (-1, "green", "paper", ("shopkeeper",), (("papers", 200, 0, 44, 60), ("bench", 280, 0, 96, 36), ("palm", 420, 0, 44, 84))),
    "cliff_block_1_0": (-1, "blue", "public", ("merritt",), (("tack_box", 200, 0, 48, 64), ("tack_box", 254, 0, 48, 64), ("bench", 340, 0, 96, 36))),
    "ward_1_upper_house": (-1, "red", "paper", ("bookseller", "mrs_mangle"), (("papers", 420, 0, 44, 60), ("papers", 470, 0, 44, 60), ("papers", 520, 0, 44, 60))),
    "rail_workers_house": (1, "green", "clay", ("potter", "ballast", "finn_plate"), (("wheel", 470, 0, 50, 46), ("pots", 526, 0, 96, 100))),
    "cliff_block_1_1": (-1, "green", "clay", ("penny_black", "wick_tallow"), (("letter_boxes", 410, 58, 88, 60), ("lantern", 530, 0, 18, 36))),
    "cliff_block_1_2": (1, "red", "paper", ("verdi_gris", "flo_sluice"), (("pans", 400, 96, 104, 62), ("work_bench", 400, 0, 112, 44), ("bucket", 530, 0, 18, 22))),
    "cliff_block_2_0": (1, "green", "public", ("shammy", "otis_downes"), (("wash_tub", 410, 0, 52, 40), ("tall_clock", 490, 0, 28, 92), ("umbrellas", 540, 0, 24, 46))),
    "cliff_block_2_2": (1, "blue", "clay", ("corbel_stone", "colonel_prospect"), (("stone_head", 400, 0, 40, 56), ("desk", 460, 0, 128, 44), ("desk_things", 498, 44, 52, 26))),
}
FLAT_BAYS = 4
FLAT_W = 2 * 16 + BAY * FLAT_BAYS
FLAT_EXIT = FLAT_W - 16 - 90
BEDS = ("workshop_bed_fia", "western_cot_clay", "western_cot_green")


def flat_id(key):
    return f"frontier_capital_flat_{key}"


def way_to_flat(rid):
    """The ground-floor door of a hall that has a flat behind it."""
    key = rid.removeprefix("frontier_capital_lobby_")
    if key not in FLATS:
        return []
    side = FLATS[key][0]
    x = (W - 16 - 208 if side > 0 else 16) + FLAT_DOOR[side]
    return [entity("LoadingZone", x, FLOOR - 104, 64, 104, id=f"{rid}_flat", name="into the flat", activation="Door",
                   presentation="SceneArt", target_room=flat_id(key), target_zone=f"{flat_id(key)}_door", bidirectional=True)]


def furnish_flat(key):
    """One room: a bed for each person in it, what they keep, and the door."""
    _, color, skin, people, things = FLATS[key]
    r = Hall(flat_id(key))
    r.walls(skin, (2,), FLAT_BAYS)
    r.curtains(2)
    r.sconce(300)
    for n, who in enumerate(people):
        x = 36 + 130 * n
        r.rows += [prop(f"{who}_bed", BEDS[n], x, FLOOR - 54, 108, 54, draw="Structure"),
                   entity("DebugLabel", x + 54, FLOOR - 1, 1, 1, name=f"{who}_flat", text=""),
                   # Where they pass the evening, by their things.
                   entity("DebugLabel", 96 + 130 * len(people) + 45 * n, FLOOR - 1, 1, 1, name=f"{who}_table", text="")]
    for kind, x, up, w, h in things:
        r.put(kind, x, FLOOR - up, w, h)
    r.put(f"flat_door_{color}", FLAT_EXIT, FLOOR, 64, 104)
    return r.rows


def furnish(rid):
    hall = Hall(rid)
    key = rid.removeprefix("frontier_capital_lobby_")
    LOBBIES[key](hall)
    hall.put("workshop_street_door", W // 2 - 38, FLOOR, 76, 104)
    if key in KEEPERS:
        who, x, shelf, across = KEEPERS[key]
        brain = {"brain": "walks_to_town"}
        hall.rows += [resident(f"npc_capital_{who}", f"capital_{who}", x, FLOOR, **brain),
                      *(entity("DebugLabel", at, FLOOR - 24, 1, 1, name=f"capital_{who}_{place}", text="")
                        for place, at in (("place", x), ("shelf", shelf), ("across", across)))]
    return hall.rows
