"""Exchange Street, east of Records & Processing: money, law and lunch
(`docs/planning/game/business-dimension.md`).

    [ the Patent Office ]   [ the Perpetual Summit ]
             | door               | door
    [ Records ] ==== [ Exchange Street:  the Exchange | the stair down | the Patent Office | the hotel ]
                              | through the floor
                        [ the Write-Off ]

There are two bulls and one bear: the market is up.
"""
from __future__ import annotations

from _put import FRONT, art, bays, behind, chest, floor_way, foe, left, lift, on, painted, walk, way_out
from district_kit import WALL, door, edge, entity, ledge, resident, sign, solid, start

STREET = "business_exchange_street"
PATENTS = "business_patent_office"
SUMMIT = "business_perpetual_summit"

ROOMS_AT = {
    STREET: ((5120, -704), (3072, 1472)),
    PATENTS: ((5296, -1856), (2080, 1088)),
    SUMMIT: ((7540, -1856), (2304, 1088)),
}

G = 1344
#: The hole of the stair to the Write-Off: the same x in both rooms.
STAIR = (1360, 1488)
FLOOR = 1024
#: The Patent Clerk is at his window but for the dinner on the comet.
NOT_AT_DINNER = "not world.flag_set comet_guests_ready or world.flag_set comet_dinner_over"
#: The fight of the court: a lawyer reads a summons, and it comes.
SUMMONS = "business_patents.summons"


def street(records, records_zone, write_off, write_off_zone):
    w, h = ROOMS_AT[STREET][1]
    return [
        art("exchange_front", 220, 828), art("exchange_doors", 590.8, 1032), art("exchange_ticker", 250, 940), art("patent_front", 1626, 620), art("patent_door", 1848, 1166), art("hotel_front", 2316, 444), art("hotel_doors", 2570, 1130),
        *[on("street_lamp", x, G) for x in (120, 1560, 2234)],
        solid("paving_west", 0, G, STAIR[0], h - G), solid("paving_east", STAIR[1], G, w - STAIR[1], h - G),
        solid("west_wall", 0, 0, WALL, G - 96), solid("east_wall", w - WALL, 0, WALL, G),
        edge("exchange_to_records", "to Records & Processing", 0, G, records, records_zone),
        *bays("stair_shaft", STAIR[0] - 16, G, 160, 1), ledge("stair_lid", STAIR[0], G, STAIR[1] - STAIR[0]), on("stair_rail", 1349, G),
        floor_way("exchange_to_write_off", "down to the Write-Off", STAIR[0], h - 16, STAIR[1] - STAIR[0], write_off, write_off_zone),
        start(STREET, 160, G),
        # The Exchange: from the kiosk's counter and roof to the beam and the peak.
        ledge("exchange_steps", 240, 1280, 860),
        painted(door("exchange_floor_door", "onto the trading floor", 647, 1280, "business_trading_floor", "floor_door")),
        # He has a claim, and few words for it.
        resident("npc_paul_diracula", "business_diracula", 1118, G, w=36, h=88),
        ledge("kiosk_counter", 1136, 1292, 192), ledge("kiosk_roof", 1144, 1168, 176), *walk("iron", "exchange_bracket", 1112, 1056, 96), ledge("exchange_beam", 236, 928, 868), ledge("exchange_peak", 612, 832, 116),
        behind("npc_business_justin_case", "business_justin", 1196, G), on("insurance_kiosk", 1140, G),
        # The Patent Office.
        *walk("iron", "patent_sill", 1590, 1232, 90), ledge("patent_name", 1660, 1112, 500), *walk("iron", "patent_drawer_1", 1664, 1000, 130), *walk("iron", "patent_drawer_2", 1800, 888, 130), ledge("patent_roof", 1630, 768, 560),
        painted(door("exchange_patent_door", "into the Patent Office", 1887, G, PATENTS, "patents_door")),
        # The hotel, floor by floor on its bands.
        *walk("iron", "hotel_sill", 2390, 1216, 110), ledge("hotel_canopy", 2510, 1088, 300), ledge("hotel_name", 2446, 1010, 428),
        *[part for n, y in enumerate((904, 816, 728, 640, 552)) for part in walk("iron", f"hotel_band_{n}", 2352 if n % 2 else 2700, y, 260)],
        ledge("hotel_roof", 2320, 448, 680), chest("a lost lanyard", "currency:70", 2820, 448),
        painted(door("exchange_summit_door", "into the Perpetual Summit", 2636, G, SUMMIT, "summit_door")),
        foe(STREET, 0, "market_bull", 660, G, 110, 72), foe(STREET, 1, "market_bull", 940, G, 110, 72), foe(STREET, 2, "asian_black_bear", 2240, G, 72, 56), foe(STREET, 3, "vulture", 1900, 700, 60, 66),
    ]


def patents():
    w, h = ROOMS_AT[PATENTS][1]
    g = FLOOR
    return [
        *bays("patent_drawers", 16, 0, 256, 4), *bays("patent_drawers", 16, 512, 256, 4), *bays("patent_court_wall", 1040, 0, 256, 4), *bays("patent_court_wall", 1040, 512, 256, 4),
        art("patent_queue", 700, 800), art("patent_scales", 1330, 520), on("patent_bench", 1700, g),
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, g - 32), solid("east_wall", w - WALL, 32, WALL, g - 32),
        solid("court_wall", 1032, 512, 16, g - 128 - 512),
        way_out("patents_door", "out to Exchange Street", 72, g, STREET, "exchange_patent_door"),
        start(PATENTS, 150, g),
        # The ladders of the files: up the drawers, over the wall and down to the court.
        *[part for n, (x, y) in enumerate(((180, 904), (340, 792), (180, 680), (340, 568), (500, 456), (680, 344))) for part in walk("wood", f"files_{n}", x, y, 130)],
        *walk("wood", "files_top", 860, 344, 172), *walk("wood", "gallery", 1048, 512, 700), *walk("wood", "gallery_step", 1800, 640, 130), *walk("wood", "gallery_low", 1920, 768, 140), *walk("wood", "gallery_foot", 1944, 896, 116),
        chest("a prior claim", "currency:55", 1640, 512),
        # He is a guest at the dinner on the comet (`generators/comet`).
        behind("special_patent_clerk", "business_patent_clerk", 740, g, present_when=NOT_AT_DINNER), on("patent_window", 640, g),
        sign("patents_sign_court", 1430, 700, "TRIAL BY COMBAT. NO JURY.", 300),
        # The ring: who comes here is served with a literal summons.
        on("patent_ring", 1240, g, **FRONT),
        # Its waves are in `data/encounters/goblin_encounter.ron`. The wall shuts
        # the way out of the court, and the bell sets the case again.
        resident("npc_business_sue_poena", "business_sue_poena", 1190, g),
        entity("Switch", 1100, g - 32, 24, 32, id="patent_bell", name="the bell of the court", prompt="Appeal", action="ResetEncounter", target_encounter=SUMMONS),
        entity("LockWall", 1032, g - 128, 16, 128, id="patent_court_doors", name="the doors of the court"),
        entity("EncounterTrigger", 1300, 560, 48, g - 560, id=SUMMONS, name="the summons", camera_zoom=1.15, reward="currency:90"),
    ]


def summit():
    w, h = ROOMS_AT[SUMMIT][1]
    g = FLOOR
    stage = 1600
    return [
        *bays("summit_wall", 0, 0, 288, 8), *bays("summit_wall", 0, 512, 288, 8),
        *[art("summit_chandelier", x, 32) for x in (420, 1000, 1580)],
        on("summit_stage", stage, g), art("summit_slide", stage + 162, g - 244),
        solid("floor", 0, g, w, h - g), solid("ceiling", 0, 0, w, 32), solid("west_wall", 0, 32, WALL, g - 32), solid("east_wall_over", w - WALL, 32, WALL, 512 - 96 - 32), solid("east_wall", w - WALL, 512, WALL, g - 512),
        solid("stage", stage, g - 52, 640, 52),
        way_out("summit_door", "out to Exchange Street", 72, g, STREET, "exchange_summit_door"),
        start(SUMMIT, 150, g),
        behind("npc_business_kay_note", "business_kay", 2112, g - 52, face="Left"), on("summit_lectern", 2076, g - 52),
        resident("npc_business_annette_works", "business_annette", 830, g),
        on("summit_badges", 200, g), *[on("summit_table", x, g) for x in (560, 900, 1200)],
        # The mezzanine and the gallery over it, by the glass lift.
        *walk("gilt", "mezzanine_west", WALL, 512, 1008), *walk("gilt", "mezzanine_east", 1152, 512, 1136), sign("summit_mountain", 2180, 470 - 84, "THE SUMMIT  →", 180),
        edge("summit_to_mountain", "out to the mountain", w - WALL, 512, "business_mountain", "mountain_to_summit"), *lift("summit_lift", "business_summit_lift", ((1088, g - 8), (1088, 280)), 112),
        *walk("gilt", "gallery_west", 420, 272, 604), *walk("gilt", "gallery_east", 1152, 272, 700), *walk("gilt", "mezzanine_step", 290, 392, 120),
        chest("a gift bag", "currency:45", 1700, 272),
    ]


INSIDE = ((PATENTS, patents, "THE PATENT OFFICE", "business_office"), (SUMMIT, summit, "THE PERPETUAL SUMMIT", "business_office"))
