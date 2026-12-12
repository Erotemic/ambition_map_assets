#!/usr/bin/env python3
"""Build the Sandbox rooms for combat review."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools" / "ambition_ldtk_tools" / "specs"))

from ambition_ldtk_tools import generated_record, ron_parse
from ambition_ldtk_tools.area_authoring import compile_area_create_plan
from ambition_ldtk_tools.edit.postprocess import finish_prepared_edit
from ambition_ldtk_tools.ldtk.transaction import LdtkTransaction
from district_kit import WORLDS, edge, entity, ledge, resident, room, selected_rooms, sign, solid, start, water

WORLD = WORLDS / "sandbox.ldtk"
GENERATOR = "game/ambition_map_assets/ambition_content/generators/npc_combat_review/make_specs.py"
WIDTH, HEIGHT, FLOOR = 960, 464, 400
ROOMS = (
    ("npc_review_cyclops", "cyclops", 130, 80),
    ("npc_review_drake", "drake", 88, 104),
    ("npc_review_kobold", "kobold_spearman", 54, 32),
)
GOBLIN_ROOMS = (
    ("npc_review_raider", "npc_lab_raider", 48, 32),
    ("npc_review_forest_spear", "npc_goblin_forest_spear", 48, 32),
    ("npc_review_goblin_brute", "npc_goblin_brute", 56, 32),
)
GROUP_ROOM = "npc_review_goblin_group"
GROUP_PLACEMENTS = ((440, FLOOR), (700, FLOOR - 72), (828, FLOOR))
PAIR_ROOM = "npc_review_frost_and_bow"
DAGGER_WARD_ROOM = "npc_review_dagger_and_ward"
FANTASY_ROOMS = (
    ("npc_review_bugbear", "bugbear", 84, 54),
    ("npc_review_dragon", "dragon", 132, 170),
    ("npc_review_wyvern", "wyvern", 108, 136),
    ("npc_review_hydra", "hydra", 118, 180),
    ("npc_review_troll", "troll", 100, 56),
    ("npc_review_sphinx", "sphinx", 110, 110),
    ("npc_review_lich", "lich", 72, 48),
    ("npc_review_kappa", "kappa", 60, 48),
    ("npc_review_kitsune", "kitsune", 48, 64),
    ("npc_review_karasu_tengu", "karasu_tengu", 70, 48),
    ("npc_review_daitengu", "daitengu", 80, 56),
    ("npc_review_sea_serpent", "sea_serpent", 92, 168),
    ("npc_review_burning_shark", "npc_burning_flying_shark", 92, 128),
    ("npc_review_ogre", "ogre", 118, 58),
    ("npc_review_orc", "orc", 77, 47),
    ("npc_review_kobold_shaman", "kobold_shaman", 44, 35),
    ("npc_review_kraken_arm", "kraken_arm", 96, 56),
    ("npc_review_clay_golem", "clay_golem", 90, 70),
    ("npc_review_cockatrice", "cockatrice", 58, 50),
    ("npc_review_air_elemental", "air_elemental", 58, 36),
    ("npc_review_fire_elemental", "fire_elemental", 70, 38),
    ("npc_review_water_elemental", "water_elemental", 64, 44),
    ("npc_review_earth_elemental", "earth_elemental", 84, 56),
    ("npc_review_loom_spider", "loom_spider", 34, 54),
    ("npc_review_kiln_sprite", "kiln_sprite", 40, 32),
    ("npc_review_bookworm", "bookworm", 30, 59),
    ("npc_review_red_herring", "red_herring", 26, 40),
    ("npc_review_paper_tiger", "paper_tiger", 64, 95),
    ("npc_review_living_statue", "living_statue", 150, 112),
    ("npc_review_brush_knight", "brush_knight", 84, 55),
    ("npc_review_squelch", "squelch", 48, 34),
    ("npc_review_war_drum", "war_drum", 72, 76),
    ("npc_review_discord_note", "discord_note", 44, 36),
    ("npc_review_feedback_wail", "feedback_wail", 52, 44),
    ("npc_review_stagehand", "stagehand", 56, 30),
    ("npc_review_critic", "critic", 60, 34),
    ("npc_review_mime", "mime", 60, 30),
    ("npc_review_will_o_the_wisp", "will_o_the_wisp", 27, 27),
    ("npc_review_intrusive_thought", "intrusive_thought", 40, 40),
    ("npc_review_attention_head", "attention_head", 36, 36),
    ("npc_review_sunk_cost_fallacy", "sunk_cost_fallacy", 72, 38),
    ("npc_review_anchoring_bias", "anchoring_bias", 84, 45),
    ("npc_review_motor_neuron", "motor_neuron", 75, 41),
    ("npc_review_brainstorm", "brainstorm", 50, 47),
    ("npc_review_halo_horns_effect", "halo_horns_effect", 56, 38),
    ("npc_review_loan_shark", "loan_shark", 84, 48),
    ("npc_review_hedge_fund", "hedge_fund", 76, 78),
    ("npc_review_moving_goalposts", "moving_goalposts", 82, 60),
    ("npc_review_spaghetti_event", "npc_spaghetti_event", 56, 34),
    ("npc_review_crag_ibex", "crag_ibex", 43, 44),
    ("npc_review_chupacabra", "chupacabra", 54, 28),
    ("npc_review_lightning_elemental", "lightning_elemental", 64, 43),
    ("npc_review_naga", "naga", 84, 31),
    ("npc_review_siren", "siren", 72, 19),
    ("npc_review_kelpie", "kelpie", 86, 69),
    ("npc_review_winged_kobold", "kobold_winged", 42, 21),
    ("npc_review_oriotoko", "oriotoko", 70, 48),
    ("npc_review_surprise_elemental", "surprise_elemental", 48, 38),
    ("npc_review_danger_elemental", "danger_elemental", 62, 66),
    ("npc_review_truth_elemental", "truth_elemental", 66, 41),
    ("npc_review_cave_dagger", "npc_goblin_cave_dagger", 45, 30),
    ("npc_review_frost_sword", "npc_goblin_frost_sword", 47, 32),
    ("npc_review_desert_skirmisher", "npc_ranged_skirmisher", 46, 32),
    ("npc_review_goblin_shaman", "npc_goblin_shaman_staff", 47, 32),
    ("npc_review_dwarf_guard", "dwarf_guard", 50, 38),
    ("npc_review_quantum_die", "quantum_die", 40, 40),
    ("npc_review_dealers_hand", "dealers_hand", 56, 56),
    ("npc_review_cactus_cat", "cactus_cat", 36, 48),
    ("npc_review_snake_eyes", "snake_eyes", 38, 46),
    ("npc_review_card_shark", "card_shark", 76, 33),
    ("npc_review_power_creep_1", "power_creep_1", 24, 31),
    ("npc_review_power_creep_2", "power_creep_2", 48, 60),
    ("npc_review_power_creep_3", "power_creep_3", 85, 94),
    ("npc_review_power_creep_4", "power_creep_4", 150, 162),
    ("npc_review_power_creep_5", "power_creep_5", 240, 259),
    ("npc_review_goblin_bruiser", "npc_goblin_bruiser", 57, 36),
    ("npc_review_giant_spider", "giant_spider", 45, 78),
)
WIDE_ARENAS = {
    "npc_review_power_creep_4": (1280, 512, 1.45),
    "npc_review_power_creep_5": (1920, 592, 2.0),
}


def combatant(character, height, width, x, feet):
    return entity("EnemySpawn", x - width // 2, feet - height, width, height,
                  name=character, character_id=character, respawn="OnRoomReenter")


def specs():
    rooms = [room_id for room_id, *_ in ROOMS + GOBLIN_ROOMS] + [GROUP_ROOM]
    fantasy_rooms = [room_id for room_id, *_ in FANTASY_ROOMS]
    fantasy_rooms.insert(fantasy_rooms.index("npc_review_desert_skirmisher") + 1, PAIR_ROOM)
    fantasy_rooms.insert(fantasy_rooms.index("npc_review_quantum_die"), DAGGER_WARD_ROOM)
    casts = {
        room_id: (f"Combat review / {character}", [resident(character, f"hall_{character}", 480, FLOOR, w=width, h=height)])
        for room_id, character, height, width in ROOMS
    }
    casts.update({
        room_id: (f"Combat review / {character}", [combatant(character, height, width, 480, FLOOR)])
        for room_id, character, height, width in GOBLIN_ROOMS
    })
    casts[GROUP_ROOM] = ("Combat review / Goblin group", [
        combatant(character, height, width, x, feet)
        for (_, character, height, width), (x, feet) in zip(GOBLIN_ROOMS, GROUP_PLACEMENTS, strict=True)
    ])
    casts[PAIR_ROOM] = ("Combat review / Frost Sword and Desert Skirmisher", [
        combatant("npc_goblin_frost_sword", 47, 32, 435, FLOOR),
        combatant("npc_ranged_skirmisher", 46, 32, 630, FLOOR),
    ])
    casts[DAGGER_WARD_ROOM] = ("Combat review / Cave Dagger and Goblin Shaman", [
        combatant("npc_goblin_cave_dagger", 45, 30, 435, FLOOR),
        combatant("npc_goblin_shaman_staff", 47, 32, 595, FLOOR),
    ])
    for room_id, character, height, width in FANTASY_ROOMS:
        if character == "giant_spider":
            body = combatant(character, height, width, 704, FLOOR)
        elif character.startswith("power_creep_"):
            arena_width, floor, _ = WIDE_ARENAS.get(room_id, (WIDTH, FLOOR, None))
            body = combatant(character, height, width, arena_width // 2, floor)
        elif character in (
            "bugbear", "kraken_arm", "clay_golem", "cockatrice", "earth_elemental",
            "loom_spider", "bookworm", "paper_tiger", "living_statue", "brush_knight", "squelch", "war_drum",
            "stagehand", "critic", "mime",
            "sunk_cost_fallacy", "anchoring_bias", "motor_neuron",
            "loan_shark", "hedge_fund", "moving_goalposts",
            "npc_spaghetti_event",
            "crag_ibex", "chupacabra", "naga", "siren", "kelpie",
            "npc_goblin_cave_dagger", "npc_goblin_frost_sword", "npc_ranged_skirmisher",
            "npc_goblin_shaman_staff", "npc_goblin_bruiser",
        ):
            body = combatant(character, height, width, 480, FLOOR)
        elif character == "npc_burning_flying_shark":
            body = combatant(character, height, width, 480, FLOOR - 64)
        elif character in (
            "air_elemental", "fire_elemental", "water_elemental", "kiln_sprite", "red_herring",
            "discord_note", "feedback_wail", "will_o_the_wisp",
            "intrusive_thought", "attention_head", "brainstorm", "halo_horns_effect",
            "lightning_elemental", "kobold_winged", "surprise_elemental", "danger_elemental",
            "truth_elemental",
            "quantum_die", "dealers_hand",
        ):
            body = combatant(character, height, width, 480, FLOOR - 24)
        else:
            body = resident(character, f"hall_{character}", 480, FLOOR, w=width, h=height)
        casts[room_id] = (f"Combat review / {character}", [body])
    for room_id in rooms + fantasy_rooms:
        row, west = (rooms, 97536) if room_id in rooms else (fantasy_rooms, 106112)
        index = row.index(room_id)
        room_width, floor, zoom = WIDE_ARENAS.get(room_id, (WIDTH, FLOOR, None))
        room_height = floor + HEIGHT - FLOOR
        room_x = west + sum(WIDE_ARENAS.get(prior, (WIDTH, FLOOR))[0] for prior in row[:index])
        title, bodies = casts[room_id]
        entities = [
            solid("floor", 0, floor, room_width, HEIGHT - FLOOR),
            solid("ceiling", 0, 0, room_width, 16),
            start(room_id, 192, floor),
            *bodies,
        ]
        if room_id not in WIDE_ARENAS:
            entities.extend([
                ledge("lower step", 640, FLOOR - 72, 112),
                ledge("upper platform", 688 if room_id == "npc_review_giant_spider" else 752, FLOOR - 144, 144),
            ])
        entities.append(sign("review sign", 192, 192, title))
        if room_id == "npc_review_kappa":
            entities.append(water("kappa_shallows", 664, FLOOR - 52, 280, 52))
        if room_id == "npc_review_siren":
            entities.append(water("siren_shallows", 704, FLOOR - 48, 240, 48))
        if room_id == "npc_review_kelpie":
            entities.append(water("kelpie_shallows", 688, FLOOR - 52, 256, 52))
        if room_id == "npc_review_giant_spider":
            entities.extend([
                solid("crawl overhang", 672, 144, 288, 32),
                ledge("east foothold", 890, 330, 54),
            ])
        for step, x in ((-1, 0), (1, room_width - 16)):
            neighbor = index + step
            if 0 <= neighbor < len(row):
                other_room = row[neighbor]
                inward = "west" if step < 0 else "east"
                outward = "east" if step < 0 else "west"
                # Keep the original zone IDs between the first two rooms.
                first_link = row is rooms and index + neighbor == 1
                origin_id = f"{room_id}_edge" if first_link else f"{room_id}_{inward}"
                destination_id = f"{other_room}_edge" if first_link else f"{other_room}_{outward}"
                entities.append(edge(origin_id, "next review room", x, floor, other_room, destination_id))
            else:
                entities.append(solid("outer wall", x, 0, 16, floor))
        yield room_id, room(
            room_id, entities, at=(room_x, FLOOR - floor),
            size=(room_width, room_height), title=title,
            biome="basement", music="tech_bros_disruption", bg="#1e1a1a",
            generator=GENERATOR, zoom=zoom,
        )


def main():
    tx = LdtkTransaction(WORLD, in_place=True)
    existing = {level["identifier"]: level for level in tx.project["levels"]}
    owned = set(generated_record.load(WORLD)["ldtk_owned"])
    requested = selected_rooms()
    room_ids = {room_id for room_id, *_ in ROOMS + GOBLIN_ROOMS + FANTASY_ROOMS} | {
        GROUP_ROOM, PAIR_ROOM, DAGGER_WARD_ROOM,
    }
    if requested is not None and requested.isdisjoint(room_ids):
        return 0
    made = {}
    for room_id, text in specs():
        if requested is not None and room_id not in requested:
            continue
        if room_id in owned:
            continue
        if room_id in existing and "--overwrite-hand-edits" not in sys.argv[1:]:
            if reason := generated_record.check(WORLD, existing[room_id]):
                raise SystemExit(reason)
        plan, _, _ = compile_area_create_plan(
            tx.project, ron_parse.load(text), replace_existing=True,
        )
        tx.note_changed(plan.apply(tx.project))
        made[room_id] = GENERATOR

    # Validate the exits in the same edit.
    if result := finish_prepared_edit(tx, validate=True, schema=None):
        return result
    generated_record.record(WORLD, list(made), made)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
