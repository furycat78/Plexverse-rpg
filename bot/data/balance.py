"""Rank / combat balance tables and selection weights."""
from __future__ import annotations

from bot.data.identities import (
    AGNA_HOLLOW_POINT_ID,
    AMMY_STANCE_CARD_ID,
    GRANHIER_AZURE_FLAME_ID,
    GRANHIER_DRAZKHLOR_ID,
    RITA_RUSH_FORWARD_ID,
    RITA_UP_ID,
)

RANK_MAX_LIGHT = {"E": 4, "D": 5, "C": 6, "B": 7, "A": 8, "S": 10}
RANK_STARTING_LIGHT = {"E": 3, "D": 4, "C": 4, "B": 5, "A": 6, "S": 7}
RANK_LIGHT_REGEN = {"E": 1, "D": 1, "C": 1, "B": 2, "A": 2, "S": 3}
RANK_WIN_LIGHT_INTERVAL = {"E": 3, "D": 3, "C": 2, "B": 2, "A": 2, "S": 2}
RANK_WIN_LIGHT_BONUS = {"E": 1, "D": 1, "C": 1, "B": 1, "A": 1, "S": 2}

RANK_DAMAGE_REFERENCE_HP = {
    "E": 100,
    "D": 275,
    "C": 760,
    "B": 2_100,
    "A": 5_800,
    "S": 16_000,
}
RANK_MAX_HP = {
    "E": 250,
    "D": 690,
    "C": 1_900,
    "B": 5_250,
    "A": 14_500,
    "S": 40_000,
}

ULTIMATE_ROLL_FLOOR = {"E": 6, "D": 7, "C": 8, "B": 9, "A": 10, "S": 12}
HEAVY_ROLL_FLOOR = {"E": 8, "D": 9, "C": 10, "B": 11, "A": 13, "S": 15}
RANK_ORDER = ("E", "D", "C", "B", "A", "S")
RANK_XP_THRESHOLDS = {
    "E": 0,
    "D": 1_000,
    "C": 5_000,
    "B": 25_000,
    "A": 100_000,
    "S": 250_000,
}

CARD_COST_SELECTION_WEIGHTS = {
    0: 1.35, 1: 1.25, 2: 1.12, 3: 1.00, 4: 0.88,
    5: 0.76, 6: 0.64, 7: 0.54, 8: 0.44, 9: 0.36, 10: 0.30,
}

GEAR_RARITY_WEIGHTS = {
    "Common": 55,
    "Rare": 27,
    "Very Rare": 12,
    "Legendary": 5,
    "Mythic": 1,
}
RARITY_SORT_ORDER = {"Common": 0, "Rare": 1, "Very Rare": 2, "Legendary": 3, "Mythic": 4}

PVE_REPEAT_XP = {"S": 500, "A": 250, "B": 100, "C": 50, "D": 25, "E": 10}
PVE_REPEAT_POOL_TICKETS = {"S": 24, "A": 18, "B": 12, "C": 8, "D": 6, "E": 4}

RAID_PLAYER_DAMAGE_MULTIPLIER = {"E": 0.55, "D": 0.65, "C": 0.75, "B": 0.85, "A": 1.00, "S": 2.25}
RAID_BOSS_DAMAGE_MULTIPLIER = {"zena": 0.26, "baral": 0.27}

CARD_COOLDOWN_OVERRIDES = {
    RITA_UP_ID: 4, RITA_RUSH_FORWARD_ID: 5,
    "concept_of_nullification": 5, "all_hands_on_deck": 6, "mirage_storm": 5,
    "great_split_vertical_red_mist": 4, "great_split_horizontal": 5,
    "final_impromptu": 4, "bloodspreading": 4, "pitch_black_pulverizer": 4,
    "true_trigram_formation": 4, "distorted_blade": 4, "boundary_of_death": 4,
    "focus_fire": 3, "summary_judgment": 4, "discipline": 3, "tieshankao": 3, "disgorge_innards": 3,
    "stiletto": 3, "flaming_dragon_fist": 4, "castigation": 4, "decapitation": 4,
    "multi_party_compensation": 3, "degraded_pillar": 3, "zena_thick_line": 3,
    "baral_serum_w": 5, GRANHIER_AZURE_FLAME_ID: 4, GRANHIER_DRAZKHLOR_ID: 3,
    "rexiniu_come_lets_dance": 3, "rexiniu_dragging_force": 4,
    "rip_space": 4, "overcharge": 3, "energy_beam": 4, "devastating_thrash": 3, "uncanny_strike": 3,
    "r_quick_suppression": 2, "r_feral_knives": 5, "r_mind_crush": 5,
    "r_ground_crash": 5, "r_disposal": 5, "r_pinpoint_shot": 3,
    "furioso": 5, AGNA_HOLLOW_POINT_ID: 5, AMMY_STANCE_CARD_ID: 3,
    "frostnova": 5, "shac": 5,
}

RANK_DAMAGE = {
    rank: (
        max(1, round(reference_hp * 0.07)),
        max(2, round(reference_hp * 0.15)),
    )
    for rank, reference_hp in RANK_DAMAGE_REFERENCE_HP.items()
}
RANK_CLASH_BONUS = {"E": 0, "D": 1, "C": 2, "B": 3, "A": 4, "S": 6}
