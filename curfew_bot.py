import asyncio
import json
import math
import os
import random
import re
import sqlite3
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

PREFIX = "!"
MUTED_ROLE_ID = 1491440030743269497
DASCAT_USER_ID = 442009903809429515

CURFEW_WARNING_SECONDS = 30
CURFEW_MUTE_SECONDS = 30
CURFEW_DEATH_CHANCE = 0.10
HEALTH_DEFEAT_MUTE_SECONDS = 5 * 60
MESSAGE_HEAL_MIN_PERCENT = 0.01
MESSAGE_HEAL_MAX_PERCENT = 0.02

BATTLE_CHALLENGE_TIMEOUT = 60
BATTLE_MAX_CLASHES = 60
BATTLE_MESSAGE_DELAY = 0.85
BATTLE_CLEANUP_DELAY = 60
MAX_LIGHT = 4  # Legacy fallback; battles use the rank-scaled values below.
STARTING_LIGHT = 3
RANK_MAX_LIGHT = {"E": 4, "D": 5, "C": 6, "B": 7, "A": 8, "S": 10}
RANK_STARTING_LIGHT = {"E": 3, "D": 4, "C": 4, "B": 5, "A": 6, "S": 7}
RANK_LIGHT_REGEN = {"E": 1, "D": 1, "C": 1, "B": 2, "A": 2, "S": 3}
RANK_WIN_LIGHT_INTERVAL = {"E": 3, "D": 3, "C": 2, "B": 2, "A": 2, "S": 2}
RANK_WIN_LIGHT_BONUS = {"E": 1, "D": 1, "C": 1, "B": 1, "A": 1, "S": 2}
DECK_SIZE = 5
HAND_SIZE = 4
MAX_CARD_COPIES = 3
SPAR_REWARD_MIN = 1
SPAR_REWARD_MAX = 2
TRAIT_REROLL_COST = 1
GEAR_ROLL_COST = 1
MAX_MULTI_ROLL = 10
UNIQUE_ROLL_MYTHIC_CHANCE = 0.20
BATTLE_POOL_REWARD_MIN = 3
BATTLE_POOL_REWARD_MAX = 5
BATTLE_UNIQUE_TICKET_CHANCE = 0.10
DEATHMATCH_POOL_REWARD_MIN = 5
DEATHMATCH_POOL_REWARD_MAX = 8
DEATHMATCH_UNIQUE_REWARD = 1

# Local Arena XP mirrors the values intended for Juniper EXP. Discord application
# commands are user interactions, so this bot cannot programmatically invoke another
# bot's /exp slash command. We therefore keep an authoritative local ledger plus a
# pending-sync queue that an administrator can apply to Juniper manually.
SPAR_WINNER_XP = 200
SPAR_LOSER_XP = 100
SPAR_DRAW_XP = 150
BATTLE_WINNER_XP = 500
BATTLE_LOSER_XP = 250
BATTLE_DRAW_XP = 375
DEATHMATCH_XP_TRANSFER = 2_000
# V20.1 Balance/PvE hotfix: identity cooldowns, Charge/Thumb impact, Grey Mediocracy, ranged immunity, repeat rewards and training dummy.
# V19.2: raid boss roll protection + Kaysey Desperation/status/passive rebalance.
# V18.2.4: Burn and Bleed use the same rank-scaled per-stack damage formula.
# Specialised Burn builds stay strong by applying more stacks / stronger Burn pages,
# not by multiplying the stored DoT tick after application.
BURN_RANK_HP_PER_STACK = 0.0075
BLEED_RANK_HP_PER_STACK = 0.0075
MAX_STATUS_STACKS = 20
STATUS_DECAY_DIVISOR = 1.50
MAX_EXHAUSTED_PAGES = 20

SERUM_W_DAMAGE_MIN = 12_000
SERUM_W_DAMAGE_MAX = 17_500
SERUM_W_HOP_COUNT = 5
SERUM_W_MESSAGE_LIFETIME = 60
SERUM_W_PREPARE_DELAY = 3.0
SERUM_W_ROUTE_DELAY = 2.0
SERUM_W_HOP_DELAY = 1.5
SERUM_W_IMPACT_DELAY = 2.0

BACKSTREETS_IMAGE_FILE = Path(__file__).with_name("night_in_the_backstreets.jpg")
HEALTH_IMAGE_FILE = Path(__file__).with_name("health_heart.png")
SERUM_W_PREPARE_FILE = Path(__file__).with_name("serum_w_prepare.gif")
SERUM_W_TELEPORT_FILE = Path(__file__).with_name("serum_w_teleport.gif")
SERUM_W_DEATH_FILE = Path(__file__).with_name("serum_w_death.gif")
DATABASE_FILE = Path(__file__).with_name("player_stats.sqlite3")
CARD_ART_DIRECTORY = Path(__file__).with_name("card_art")
RAID_ART_DIRECTORY = Path(__file__).with_name("raid_art")
RAID_THEME_DIRECTORY = Path(__file__).with_name("raid_theme")

BACKSTREETS_IMAGE_FALLBACK_URL = (
    "https://static.wikia.nocookie.net/library-of-ruina/images/2/2d/"
    "CardNightintheBackstreetsArt.png/revision/latest?cb=20210614023517"
)

# V19 UPDATE: Kaysey/Desperate Kaysey raid, global Thumb ammunition, Rèxīniú, hard raids, impact-scaled rewards, trading, Xiao unlock, status-halving and raid-S rebalance.
# Keeps the V14 card-zone lifecycle, V15 arsenal fixes, V16 raid framework and V17 balance pass; Rita is no longer deck-locked and Index pages follow their source-game identities much more closely.
# as raid-exclusive identities, repairs battle gear display, paginates large inventories,
# and audits raid signature/deck handling without replacing persistent player data.
#
# Damage remains decoupled from maximum HP. V12 trims the V11 durability increase from
# 3.0x to 2.5x and, more importantly, makes Shields scale from the original rank
# durability reference rather than the enlarged persistent HP pool. This prevents
# percentage Shield loops from accidentally becoming several full attacks of free HP.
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

# Shields use the old durability curve as their reference instead of current max HP.
# At V12 HP values, a fully capped Shield is only about 8% of real battle HP.
SHIELD_REFERENCE_CAP_PERCENT = 0.20
SHIELD_DECAY_PERCENT_PER_CLASH = 0.20

# Ultimate pages roll from a higher floor on the d20. Strong gear can be equipped by
# lower ranks, but a true S-rank user still pilots it more reliably.
ULTIMATE_ROLL_FLOOR = {"E": 6, "D": 7, "C": 8, "B": 9, "A": 10, "S": 12}
# V18.1 hotfix corrects Rita's Rusted Chain pages/thresholds and rebuilds Singleton/Index mechanics (Multislash, Unlock, Binding Chains, Will of the Prescript, Locked Potential, Decapitation and Castigation).
# V15 heavy-roll pages represent unusually large single dice / signature execution blows.
# They still roll a d20, but cannot roll from the weak end of the die. This is separate
# from the card's explicit clash_bonus, which remains the main translation of canon dice.
HEAVY_ROLL_FLOOR = {"E": 8, "D": 9, "C": 10, "B": 11, "A": 13, "S": 15}
RANK_ORDER = ("E", "D", "C", "B", "A", "S")

# Weighted automatic page selection. Cheap/setup pages have more baseline weight,
# while expensive finishers need their tactical conditions to become attractive.
# Duplicate cards in the five-slot deck still naturally increase draw frequency.
CARD_COST_SELECTION_WEIGHTS = {
    0: 1.35, 1: 1.25, 2: 1.12, 3: 1.00, 4: 0.88,
    5: 0.76, 6: 0.64, 7: 0.54, 8: 0.44, 9: 0.36, 10: 0.30,
}

AMMY_WEAPON_ID = "ammy_golden_lining"
AMMY_OUTFIT_ID = "ammy_sheut_attire"
AMMY_STANCE_CARD_ID = "ammy_stance"
AMMY_IMPROVED_CARD_IDS = frozenset({
    "moulinet", "fleche", "sand_split", "fursiyya", "jamadhar", "the_udjat"
})
AMMY_SEVEN_CARD_IDS = frozenset({"moulinet", "fleche"})
AMMY_MAX_SHEUT_SPIRIT = 5
AMMY_MAX_ANALYSIS = 10
AMMY_SHEUT_EYE = "𓂀"

# V13 character-build constants. Locked decks replace the five editable slots only
# while their matching signature equipment is equipped; stored user decks remain intact.
RED_MIST_WEAPON_ID = "mimicry"
RED_MIST_OUTFIT_ID = "red_mist_coat"
RED_MIST_LOCKED_DECK = ("upstanding_slash", "level_slash", "focus_spirit", "onrush", "spear")
PURPLE_TEAR_WEAPON_ID = "purple_tear_odachi"
PURPLE_TEAR_OFFENSIVE_DECK = ("duel", "great_serpent_impact", "strike_down", "venomous_fangs", "laceration")
PURPLE_TEAR_DEFENSIVE_DECK = ("parry", "serpentine_barrier", "identify_weakpoint", "snake_prey", "serpent_sword_technique")
BINAH_WEAPON_ID = "binah_pillar"
BINAH_LOCKED_DECK = ("degraded_fairy", "degraded_chain", "degraded_pillar", "degraded_shockwave", "degradation_lock")
XIAO_WEAPON_ID = "xiao_iron_lotus_blade"
XIAO_BASE_DECK = ("burning_flash", "violent_flame", "fiery_waltz", "fervid_emotions", "fiery_dragon_slash")
XIAO_EGO_DECK = ("tao_tie", "chi_wen", "jin_ni", "ya_zi", "pu_lao", "bi_xi", "bi_an", "fiery_dragon_slash")
PURPLE_STANCE_SWAP_INTERVAL = 4
RED_MIST_MANIFEST_CLASH = 5
XIAO_MANIFEST_CLASH = 5
HANA_TRIGRAMS = ("Geon", "Gon", "Gam", "Ri")

# V16 identity builds. Agna is a non-Hana Hexagram tank who nevertheless masters and
# improves Hana pages. Zena and Baral are raid-exclusive identity weapons/decks.
AGNA_WEAPON_ID = "agna_omnimorph_hexagrams"
AGNA_OUTFIT_ID = "agna_norweigian_etiquette"
AGNA_HOLLOW_POINT_ID = "hollow_point"
AGNA_MAX_HEXAGRAMS = 30
AGNA_RETALIATION_THRESHOLD = 15
AGNA_TRUE_ARMOUR_PER_HEXAGRAM = 0.01
AGNA_TRUE_ARMOUR_CAP = 0.30
AGNA_MAX_THORNS = 4
AGNA_LOCKED_DECK = (
    "brace_up", "forward_march", "confrontation", "godspeed",
    "celestial_spear", "augury_kick", "divinatory_impact", "double_edged_rencounter",
)
AGNA_HANA_CARD_IDS = frozenset({
    "brace_up", "forward_march", "confrontation", "godspeed", "celestial_spear",
    "augury_kick", "divinatory_impact", "double_edged_rencounter", "impugnatio_ultima",
    "true_trigram_formation", "geon_trigram", "gon_trigram", "gam_trigram", "ri_trigram",
})
AGNA_HEXAGRAM_ICON = "🔺"

LUVRIA_WEAPON_ID = "luvrias_mage_staff"
LUVRIA_OUTFIT_ID = "luvrias_strongest_mage"
LUVRIA_HOPEFUL_TOMORROW_ID = "hopefull_tomorrow"

ZENA_WEAPON_ID = "zena_arbiter_arsenal"
ZENA_OUTFIT_ID = "zena_arbiter_attire"
ZENA_LOCKED_DECK = ("zena_thin_line", "zena_line", "zena_thick_line", "zena_bird_cage", "zena_shockwave")
BARAL_WEAPON_ID = "baral_claw_arm"
BARAL_OUTFIT_ID = "baral_execution_suit"
BARAL_LOCKED_DECK = (
    "baral_consume", "baral_trail", "baral_serum_k", "baral_serum_r",
    "baral_serum_w", "baral_trisereum_cocktail",
)

# V18 raid identities — Silver Chain Rita and Granhier. Their raid loot is slightly
# above ordinary Mythic equipment, while the raid-only encounter rules carry the real
# boss difficulty. Rita upgrades Rusted Chain/Thumb pages; Granhier upgrades B-rank Liu.
RITA_WEAPON_ID = "rita_silver_chain"
RITA_OUTFIT_ID = "rita_silver_chain_ego"
RITA_UP_ID = "rita_up"
RITA_AND_OVER_ID = "rita_and_over"
RITA_RUSH_FORWARD_ID = "rita_rush_forward"
RITA_EGO_ID = "rita_manifest_ego"
# Rita never locks a player's editable deck. Her identity instead supports two coherent
# archetypes: the three actual Rusted Chain/Jikan pages, or a Thumb ranged package.
RITA_JIKAN_CARD_IDS = frozenset({
    "want_a_taste_of_this_chain", "head_to_head", "now_die",
})
RITA_THUMB_CARD_IDS = frozenset({"le_regole", "reload", "bayonet_combat", "shock_round", "suppressing_shot", "focus_fire"})
RITA_IMPROVED_CARD_IDS = frozenset((*RITA_JIKAN_CARD_IDS, *RITA_THUMB_CARD_IDS))
RITA_RAID_BLEED_DECK = (
    "want_a_taste_of_this_chain", "head_to_head", "now_die",
    "want_a_taste_of_this_chain", "head_to_head",
)
RITA_RAID_THUMB_DECK = ("le_regole", "reload", "bayonet_combat", "shock_round", "focus_fire")
RITA_UP_BLEED_REQUIREMENT = 18
RITA_UP_BLEED_COST = 18
RITA_RUSH_BLEED_REQUIREMENT = 24
RITA_SELF_BLEED_CAP = 40
RITA_EGO_TRIGGER_CLASH = 6
RITA_RAID_REGEN_PERCENT = 0.01  # Raid Rita intentionally remains 1%/round; player full-set recovery is 1.5% per completed action.

GRANHIER_WEAPON_ID = "granhier_dragon_claw"
GRANHIER_OUTFIT_ID = "granhier_azure_dragon"
GRANHIER_AZURE_FLAME_ID = "granhier_azure_flame"
GRANHIER_DRAZKHLOR_ID = "granhier_drazkhlor"

# V19 — Kaysey / Rèxīniú / Thumb ammunition / hard-raids.
KAYSEY_WEAPON_ID = "kaysey_white_towel"
KAYSEY_OUTFIT_ID = "kaysey_perfect_body"
KAYSEY_DISTORTED_WEAPON_ID = "distorted_kaysey_memory_core"
KAYSEY_DISTORTED_OUTFIT_ID = "distorted_kaysey_shell"
KAYSEY_MAESTRO_ID = "kaysey_maestro"
KAYSEY_ELEGANCE_MAX = 30
KAYSEY_DESPERATION_START = 30
KAYSEY_DESPERATION_DECAY = 5
KAYSEY_NORMAL_DECK = ("kaysey_take_oath", "kaysey_solve_minor_crisis", "kaysey_captured_moment", "kaysey_mook_workshop", "kaysey_cut_off")
KAYSEY_DESPERATE_DECK = ("kaysey_take_oath_desperate", "kaysey_solve_minor_crisis_desperate", "kaysey_captured_moment_desperate", "kaysey_mook_workshop_desperate", "kaysey_cut_off_desperate")
KAYSEY_DISTORTED_DECK = ("kaysey_memory_locket", "kaysey_postpunk_memory", "kaysey_static_recollection", "kaysey_false_refrain", "kaysey_memory_feedback")
KAYSEY_DISTORTED_CORE_DECK = ("kaysey_postpunk_memory", "kaysey_memory_collapse", "kaysey_static_recollection", "kaysey_false_refrain", "kaysey_memory_feedback")
KAYSEY_RAID_DESPERATE_DECK = (*KAYSEY_DESPERATE_DECK, "kaysey_godflame", "kaysey_day_x_desperate")
KAYSEY_DESPERATE_STAGE_PAGE = {30: "kaysey_take_oath_desperate", 25: "kaysey_solve_minor_crisis_desperate", 20: "kaysey_captured_moment_desperate", 15: "kaysey_mook_workshop_desperate", 10: "kaysey_cut_off_desperate", 5: "kaysey_godflame", 0: "kaysey_day_x_desperate"}

REXINIU_WEAPON_ID = "rexiniu_rhino_cannonblade"
REXINIU_OUTFIT_ID = "rexiniu_north_capo_coat"
REXINIU_CARD_IDS = frozenset({"rexiniu_big_things", "rexiniu_dragging_force"})
MAX_BULLET_ROUNDS = 12
RANGED_BULLET_COSTS = {
    "le_regole": 2, "shock_round": 2, "suppressing_shot": 2, "focus_fire": 4, "summary_judgment": 5, "all_hands_on_deck": 6,
    "atelier_logic": 1, "rexiniu_dragging_force": 2,
    # R Corp rabbit pages are ranged and therefore use the same physical ammunition layer.
    "r_concentrated_fire": 2, "r_pinpoint_shot": 3,
}

# V20.1 Charge system. W Corp/Cane Office normally cap at 10; mastered Legendary S-rank identities reach 20; all Triple-R equipment stores 30.
W_CORP_WEAPON_IDS = frozenset({"w_charge_blade", "rose_warp_blade", "sen_warp_spear", "lesti_warp_cleaver"})
W_CORP_OUTFIT_IDS = frozenset({"w_cleanup_suit", "rose_warp_suit", "sen_warp_suit", "lesti_warp_suit"})
CANE_WEAPON_IDS = frozenset({"nemo_cane_cannon", "martina_cane_spear", "bada_cane_gauntlets"})
CANE_OUTFIT_IDS = frozenset({"nemo_cane_suit", "martina_cane_suit", "bada_cane_suit"})
R_CORP_WEAPON_IDS = frozenset({"myo_rabbit_blades", "maxim_rhino_gauntlets", "rudolph_reindeer_blade", "nikolai_command_saber"})
R_CORP_OUTFIT_IDS = frozenset({"myo_rabbit_suit", "maxim_rhino_suit", "rudolph_reindeer_suit", "nikolai_commander_suit"})
NIKOLAI_WEAPON_ID = "nikolai_command_saber"
NIKOLAI_OUTFIT_ID = "nikolai_commander_suit"
CHARGE_MAX_NORMAL = 10
CHARGE_MAX_TRIPLE_R = 30

CARD_CHARGE_GAINS = {
    "energy_cycle": 3, "rewind": 4, "dimensional_rift": 6, "overcharge": 10,
    "energy_shield": 3, "absorb_impact": 6, "golden_opportunity": 5,
    "r_quick_suppression": 5, "r_bulky_impact": 5, "r_graze_the_grass": 3, "r_concentration": 8,
}
CARD_CHARGE_COSTS = {
    "ripple": 3, "leap": 3, "energy_conversion": 4, "ready_up": 2, "devastating_thrash": 4,
    "uncanny_strike": 6, "energy_beam": 2,
}
CARD_CHARGE_REQUIREMENTS = {
    "rip_space": 10, "r_feral_knives": 20, "r_mind_crush": 20, "r_ground_crash": 20, "r_disposal": 20,
}
CHARGE_SIGNATURE_RESERVE = {
    "rose_warp_blade": ("rip_space", 10),
    "nemo_cane_cannon": ("energy_beam", 0),
    "martina_cane_spear": ("uncanny_strike", 0),
    "bada_cane_gauntlets": ("devastating_thrash", 0),
    "myo_rabbit_blades": ("r_feral_knives", 20),
    "maxim_rhino_gauntlets": ("r_ground_crash", 20),
    "rudolph_reindeer_blade": ("r_mind_crush", 20),
    "nikolai_command_saber": ("r_disposal", 20),
}
HARD_RAID_CHANCE = 0.30
HARD_RAID_HP_MULTIPLIER = 1.75
HARD_RAID_REWARD_MULTIPLIER = 1.20

FINN_GREY_DECK = ("preparation", "youre_too_slow", "struggle", "charge_and_cover", "rampage")
GREY_MEDIOCRACY_BASE_FULL_LIGHT = 10
GREY_MEDIOCRACY_MAX_LIGHT = 40
PVE_REPEAT_XP = {"S": 500, "A": 250, "B": 100, "C": 50, "D": 25, "E": 10}
PVE_REPEAT_POOL_TICKETS = {"S": 3, "A": 2, "B": 1, "C": 1, "D": 1, "E": 0}

AMAMIYA_DEV_WEAPON_ID = "amanmiya_tenkohime_fox_fangs"
AMAMIYA_DEV_OUTFIT_ID = "amanmiya_tenkohime_shrine_attire"
AMAMIYA_BITE_CARD_ID = "amanmiya_bite"
AMAMIYA_YOU_DIE_CARD_ID = "amanmiya_you_die"
KAYSEY_DISTORTED_PHASE_ONE_HP = 1_250_000
KAYSEY_DISTORTED_PHASE_TWO_HP = 2_500_000
KAYSEY_SUPPORT_HP = 325_000

MAX_BUILD_PRESETS = 20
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
}
GRANHIER_LOCKED_DECK = (
    "gale_kick", "frontal_assault", "sturdy_defence", "emotional_turbulence", "fiery_waltz",
)
GRANHIER_LIU_CARD_IDS = frozenset({"gale_kick", "frontal_assault", "sturdy_defence", "emotional_turbulence"})
GRANHIER_MAX_AZURE_FLAME = 30
RIVER_MAX_HP = 1_500
RIVER_APPEAR_CHANCE = 0.24

RAID_ANNOUNCEMENT_CHANNEL_ID = 1535671714015609024
RAID_PING_ROLE_ID = 1535671073625079858
RAID_JOIN_SECONDS = 5 * 60
RAID_RANDOM_MIN_SECONDS = 45 * 60
RAID_RANDOM_MAX_SECONDS = 90 * 60
RAID_MAX_ROUNDS = 60
# Raids are action-economy encounters: eight A-ranks get far more turns than three S-ranks.
# This contribution multiplier lets a compact S-rank strike team compete without making
# ordinary 1v1 combat explode. It applies only when a non-boss damages a raid boss/player.
RAID_PLAYER_DAMAGE_MULTIPLIER = {"E": 0.55, "D": 0.65, "C": 0.75, "B": 0.85, "A": 1.00, "S": 2.25}
# Zena + Baral act twice per boss phase and carry percentage-status pressure on top of
# direct hits. Their individual outgoing scalar is lower so the Head duo is a long
# coordinated raid rather than two simultaneous one-shot bosses.
RAID_BOSS_DAMAGE_MULTIPLIER = {"zena": 0.26, "baral": 0.27}
RAID_POOL_TICKET_MIN = 25
RAID_POOL_TICKET_MAX = 35
RAID_UNIQUE_TICKETS = 5
RAID_LOSS_DEAD_POOL_TICKETS = 4
RAID_LOSS_DEAD_UNIQUE_TICKETS = 1
RAID_LOSS_SURVIVE_POOL_TICKETS = 8
RAID_LOSS_SURVIVE_UNIQUE_TICKETS = 2
RAID_XP_LOSS_DEAD = 2_500
RAID_XP_LOSS_SURVIVE = 5_000
RAID_XP_WIN_DEAD = 5_000
RAID_XP_WIN_SURVIVE = 10_000
RAID_BOSS_STATUS_STACK_MULTIPLIER = 0.40
RAID_BOSS_DOT_DAMAGE_MULTIPLIER = 0.20
RAID_LOOT_CHANCE = 0.50


# Black Silence is a special locked arsenal. V15 restores the complete nine-page
# Workshop/Durandal rotation; Furioso appears only after all nine were used once.
BLACK_SILENCE_WEAPON_ID = "durandal"  # legacy DB id kept so existing owners migrate cleanly
BLACK_SILENCE_OUTFIT_ID = "black_silence_suit"
BLACK_SILENCE_LOCKED_DECK = (
    "allas_workshop", "zelkova_workshop", "wheels_industry", "crystal_atelier",
    "atelier_logic", "ranga_workshop", "old_boys_workshop", "mook_workshop",
    "black_silence_durandal",
)
BLACK_SILENCE_REQUIRED_PAGES = frozenset(BLACK_SILENCE_LOCKED_DECK)
BLACK_SILENCE_FURIOSO_ID = "furioso"

# V18.2.4 raid-only Black Silence phase decks. Player Roland keeps the normal nine-page
# arsenal; these are encounter states used only by the Black Silence raid.
ROLAND_PHASE2_DECK = ("roland_smoke_byproduct", "roland_gnaw", "roland_shredding_flesh", "roland_smoke_byproduct", "roland_gnaw")
ROLAND_PHASE3_DECK = ("roland_unstable_bond", "roland_cooperation", "roland_black_waltz", "roland_white_waltz", "roland_cooperation")
ROLAND_PHASE4_DECK = ("roland_memory_scars", "roland_memory_gaze", "roland_memory_curiosity", "roland_memory_kiss", "roland_memory_gaze")
ROLAND_THORNY_TENTACLE_ID = "roland_thorny_tentacle"
ROLAND_FURIOSO_MASS_ID = "roland_furioso_mass"
ROLAND_SCREAM_ID = "roland_scream"
ROLAND_MEMORY_STATES = ("Scars", "Blood", "Gaze", "Curiosity", "Kiss")

# Extra Light capacity is part of the identity weapon, not the outfit. This keeps the
# locked builds self-sufficient and makes !fixer display the same numbers combat uses.
# Values are: (extra max Light, extra starting Light, extra Light regenerated per clash).
WEAPON_LIGHT_BONUSES = {
    "mikazuki_battleship": (6, 3, 1),
    RED_MIST_WEAPON_ID: (4, 2, 1),
    PURPLE_TEAR_WEAPON_ID: (5, 3, 1),
    BINAH_WEAPON_ID: (4, 2, 1),
    XIAO_WEAPON_ID: (5, 3, 1),
    BLACK_SILENCE_WEAPON_ID: (5, 3, 1),
    AGNA_WEAPON_ID: (3, 2, 0),
    LUVRIA_WEAPON_ID: (4, 3, 0),
    ZENA_WEAPON_ID: (5, 3, 1),
    BARAL_WEAPON_ID: (5, 3, 1),
    RITA_WEAPON_ID: (5, 3, 1),
    GRANHIER_WEAPON_ID: (5, 3, 1),
    KAYSEY_WEAPON_ID: (6, 4, 2),
    NIKOLAI_WEAPON_ID: (2, 1, 0),
}

def weapon_light_bonuses(weapon_id: str) -> Tuple[int, int, int]:
    return WEAPON_LIGHT_BONUSES.get(weapon_id, (0, 0, 0))

@dataclass(frozen=True)
class PersonalityTrait:
    tier: str
    name: str
    description: str
    passive_name: str
    passive_description: str


TRAIT_TIER_WEIGHTS = {
    "Common": 55,
    "Rare": 25,
    "Very Rare": 12,
    "Legendary": 6,
    "Mythic": 2,
}

PERSONALITY_TRAITS = (
    # Common — small, dependable build hooks.
    PersonalityTrait(
        "Common", "Chronic Overconfidence",
        "Treats every terrible idea as a tactical opportunity.",
        "Second Attempt",
        "After losing a clash, gain +1 clash power on the next clash.",
    ),
    PersonalityTrait(
        "Common", "Polite Menace",
        "Says please before becoming someone else's problem.",
        "Courtesy Strike",
        "The first damaging hit deals 8% more damage. Afterwards, pages not repeated from the previous clash gain 3% damage.",
    ),
    PersonalityTrait(
        "Common", "Professional Hater",
        "Can identify a flaw in anything within three seconds.",
        "Constructive Criticism",
        "Deal 8% more damage while the opponent is above 75% HP.",
    ),
    PersonalityTrait(
        "Common", "Weaponized Optimism",
        "Believes things will work out, usually through violence.",
        "It Will Be Fine",
        "All self-healing is 20% stronger. In raids, every 4th round also restores 1 Light to the lowest-HP living ally.",
    ),
    PersonalityTrait(
        "Common", "Backstreet Philosopher",
        "Gives profound advice at the least appropriate moment.",
        "Street Wisdom",
        "Gain 5% Block above 75% HP. The first Block-page clash win restores 1 Light.",
    ),
    PersonalityTrait(
        "Common", "Selective Cowardice",
        "Fearless until the threat becomes personally inconvenient.",
        "Tactical Retreat",
        "Gain 10% Dodge below 35% HP. Successful Dodge also stores +10% damage for the next attack.",
    ),
    PersonalityTrait(
        "Common", "Terminal Curiosity",
        "Will press the button marked DO NOT PRESS.",
        "Experimental Method",
        "The first status hit applies +1 stack. Afterwards Burn/Bleed/Fragile pages gain a small auto-battle preference so status decks actually pursue their engine.",
    ),
    PersonalityTrait(
        "Common", "Suspiciously Calm",
        "Looks relaxed even while the building is collapsing.",
        "Steady Nerves",
        "Ignore the first Burn, Bleed, Fragile, or other negative status applied each battle.",
    ),
    PersonalityTrait(
        "Common", "Disaster Magnet",
        "Trouble does not find them; it schedules appointments.",
        "Hazard Pay",
        "Deal 10% more damage while below 50% HP.",
    ),
    PersonalityTrait(
        "Common", "Deadpan Gremlin",
        "Commits nonsense with a completely serious expression.",
        "Untelegraphed Nonsense",
        "Gain 4% critical-hit chance.",
    ),
    PersonalityTrait(
        "Common", "Unreasonable Loyalty",
        "Will follow a friend into danger while complaining loudly.",
        "No One Gets Left",
        "Whenever you gain Protection, also gain a 2% Guard Shield.",
    ),
    PersonalityTrait(
        "Common", "Main Character Delusion",
        "Interprets every setback as character development.",
        "Character Arc",
        "The first time you fall below 30% HP, your next attack gains 25% damage.",
    ),
    PersonalityTrait(
        "Common", "Licensed Floor Inspector",
        "Has extensive involuntary experience with the pavement.",
        "Familiar Landing",
        "Recoil and self-inflicted card damage are reduced by 50%. After losing a clash, gain 5% Block next clash; every second loss also restores 1 Light.",
    ),
    PersonalityTrait(
        "Common", "Emotional Support Weapon",
        "Feels noticeably calmer while holding something dangerous.",
        "Comfort Grip",
        "Your equipped weapon's damage modifier is 8% stronger and weapon-exclusive pages gain a small auto-battle preference.",
    ),
    PersonalityTrait(
        "Common", "Golden Retriever with a Knife",
        "Friendly, enthusiastic, and a mild public-safety concern.",
        "Pack Energy",
        "Healing pages restore an additional 3% max HP. In raids, every 4th round shares a 2% max-HP heal with the lowest-HP ally.",
    ),
    PersonalityTrait(
        "Common", "Built Different (Incorrectly)",
        "Functions mostly through confidence and questionable anatomy.",
        "Structural Anomaly",
        "The first direct hit each battle is reduced by 20%; later direct hits are reduced by 3%.",
    ),
    PersonalityTrait(
        "Common", "Night Owl",
        "Becomes more awake precisely when everyone should be indoors.",
        "Backstreets Hours",
        "After the 8th clash, gain 10% damage and 5% Dodge. During an active curfew, the bonus is active immediately.",
    ),
    PersonalityTrait(
        "Common", "Unpaid Hana Intern",
        "Judges everyone's rank despite receiving no salary.",
        "Administrative Exposure",
        "Start battles with +1 Light, and friendly spars award 1 additional Pool Ticket.",
    ),
    PersonalityTrait(
        "Common", "Socially Armoured",
        "Cannot be embarrassed because shame fails to penetrate.",
        "Thick Skin",
        "Incoming Burn, Bleed, and Fragile applications are reduced by 1 stack.",
    ),
    PersonalityTrait(
        "Common", "Aggressively Helpful",
        "Will solve your problem whether you consent or not.",
        "Forceful Assistance",
        "All HP recovery is 15% stronger.",
    ),

    # Rare — clear archetype engines.
    PersonalityTrait(
        "Rare", "Grade 9 Fixer on Probation",
        "Technically employed, spiritually already fired.",
        "Entry-Level Fundamentals",
        "E- and D-rank cards gain +2 clash power and 8% damage; C-rank cards gain +1 clash power.",
    ),
    PersonalityTrait(
        "Rare", "Workshop Warranty Void",
        "Every augmentation works, but none of them are legally explainable.",
        "Unsafe Overclock",
        "Every fourth attack deals 25% more damage, but causes 3% max-HP recoil.",
    ),
    PersonalityTrait(
        "Rare", "Seven Association Gossip",
        "Knows the enemy's weakness and everyone they dated.",
        "Information Leak",
        "Gain +3 clash on the first clash. Fragile/control/Pierce pages are preferred and deal 8% more damage against a Fragile enemy.",
    ),
    PersonalityTrait(
        "Rare", "Zwei Doorstop",
        "Defence so dependable that people hang coats on it.",
        "Hold the Line",
        "Block cards gain 8% block and all Shield gained is increased by 20%.",
    ),
    PersonalityTrait(
        "Rare", "K Corp Warranty",
        "If damaged, simply insist it was covered by the policy.",
        "Regeneration Clause",
        "All HP recovery is 35% stronger.",
    ),
    PersonalityTrait(
        "Rare", "WARP Frequent Flyer",
        "Has arrived before leaving and regrets both experiences.",
        "Spatial Lag",
        "Gain 7% dodge. After a successful dodge, the next attack gains 20% damage.",
    ),
    PersonalityTrait(
        "Rare", "R Corp Spare",
        "Nobody remembers which batch this one came from.",
        "Replaceable Asset",
        "Once per battle, lethal damage instead leaves you at 15% HP.",
    ),
    PersonalityTrait(
        "Rare", "Index Messenger",
        "Delivers instructions with terrifying punctuality.",
        "Prescribed Action",
        "Singleton/Prescript pages are preferred by auto-battle. Every third page gains +2 clash and 10% damage; using a new page instead of repeating the last also gains +5% damage.",
    ),
    PersonalityTrait(
        "Rare", "Thumb Bookkeeper",
        "Can calculate interest while loading a firearm.",
        "Balanced Accounts",
        "Each discarded page stores +8% damage. Every third discard also restores 1 Light, making this a dedicated discard-engine trait.",
    ),
    PersonalityTrait(
        "Rare", "Shi Association Overtime",
        "Has not slept since the contract was signed.",
        "Last Assignment",
        "Below 50% HP, gain 15% damage and 10% dodge.",
    ),
    PersonalityTrait(
        "Rare", "Liu Hothead",
        "The argument was over before the fire started.",
        "Rising Heat",
        "Burn pages inflict 1 extra Burn. Against a burning target, Burn-page AI priority rises; stored Burn itself always uses the standard global tick formula.",
    ),
    PersonalityTrait(
        "Rare", "T Corp Late Fee",
        "Every second around them feels contractually expensive.",
        "Borrowed Moment",
        "Ignore the first Burn or Bleed damage tick each battle. Every fourth action also restores 1 Light and grants +1 clash next clash.",
    ),

    # Very Rare — powerful specialisations.
    PersonalityTrait(
        "Very Rare", "E.G.O. Tourist",
        "Saw the manifestation, bought a shirt, learned nothing.",
        "Borrowed Resolve",
        "Below 50% HP, gain 10% damage and 8% block.",
    ),
    PersonalityTrait(
        "Very Rare", "Distortion in Denial",
        "The horns are a fashion choice and the screaming is unrelated.",
        "Not Happening",
        "The first negative status is negated and converted into 15% damage for the next attack.",
    ),
    PersonalityTrait(
        "Very Rare", "Colour Candidate",
        "Strong enough to be noticed and unlucky enough to be evaluated.",
        "Chromatic Pressure",
        "Gain +1 clash power and 5% critical-hit chance.",
    ),
    PersonalityTrait(
        "Very Rare", "Arbiter's Paperwork",
        "Survived a form that was not meant to have survivors.",
        "Administrative Immunity",
        "Erase the first negative status applied each battle and store +20% damage for the next attack.",
    ),
    PersonalityTrait(
        "Very Rare", "Claw's Spare Syringe",
        "Nobody knows what is inside; everyone agrees it is moving.",
        "Serum Residue",
        "Incoming direct damage is reduced by 7%.",
    ),
    PersonalityTrait(
        "Very Rare", "L Corp Survivor",
        "Still hears the warning sirens in quiet rooms.",
        "Containment Habit",
        "Burn and Bleed damage received is reduced by 25%. When a status tick is taken, gain +5% Block for the next clash.",
    ),
    PersonalityTrait(
        "Very Rare", "Library Guest",
        "Returned the book late and somehow returned at all.",
        "Page Memory",
        "If the opponent repeats the same card, gain +2 clash power against it.",
    ),
    PersonalityTrait(
        "Very Rare", "Prescript-Proof",
        "The paper said die. They filed an appeal.",
        "Interpretive Compliance",
        "Ignore the first Fragile application, then gain +15% Block and +1 clash power next clash.",
    ),

    # Raid / team traits — these also form the basis for the future 2v2 support layer.
    PersonalityTrait(
        "Rare", "Emergency Quartermaster",
        "Carries enough spare supplies to make logistics everyone's problem.",
        "Shared Reserves",
        "In raids, every 3rd round restores 1 Light to every living ally. Outside raids, start with +1 Light.",
    ),
    PersonalityTrait(
        "Rare", "Zwei Formation Caller",
        "Cannot see a group of people without arranging them into a defensive line.",
        "Interlocking Guard",
        "In raids, living allies gain +5% Block each round; every 4th round they also gain 1 Protection. The owner gains +5% Block in normal combat.",
    ),
    PersonalityTrait(
        "Very Rare", "Field Medic with Poor Boundaries",
        "Treats 'I am fine' as a request for immediate medical intervention.",
        "Triage Without Permission",
        "At the end of each raid round, heal the lowest-HP living ally for 5% max HP. Healing received by the owner is 15% stronger.",
    ),
    PersonalityTrait(
        "Very Rare", "Combat Relay",
        "Turns individual momentum into a team-wide scheduling problem.",
        "Pass It On",
        "In raids, every 3rd round grants all living allies +1 clash and +10% damage for their next attack. In normal combat, every third different page gains +1 clash.",
    ),
    # Legendary — build-defining passives.
    PersonalityTrait(
        "Legendary", "The Black Silence",
        "The room becomes quiet for all the wrong reasons.",
        "Silent Arsenal",
        "Different consecutive pages gain escalating damage. Black Silence workshop pages are strongly cycled; completing the arsenal makes Furioso the priority finisher.",
    ),
    PersonalityTrait(
        "Legendary", "Blue Reverberation",
        "Every disaster sounds better with an audience.",
        "Resonant Tempo",
        "Consecutive different cards grant +1 clash power per two cards, up to +2.",
    ),
    PersonalityTrait(
        "Legendary", "The Purple Tear",
        "Treats dimensions as suggestions rather than boundaries.",
        "Stance Migration",
        "Offensive cards gain 12% damage, Block cards gain 8% block, and Evade cards gain 7% dodge.",
    ),
    PersonalityTrait(
        "Legendary", "The Red Gaze",
        "A stare that makes self-preservation feel like a reasonable hobby.",
        "Predator's Focus",
        "While the opponent has more HP than you, gain 15% damage and +1 clash power.",
    ),
    PersonalityTrait(
        "Legendary", "Strongest Grade 1",
        "One promotion away from becoming a citywide insurance problem.",
        "Almost a Colour",
        "All clash rolls gain +2 power.",
    ),
    PersonalityTrait(
        "Legendary", "Black Forest Omen",
        "Three shadows follow them, and only one belongs to their body.",
        "Judgement Cycle",
        "Every fourth card gains 20% damage and 10% block.",
    ),
    PersonalityTrait(
        "Legendary", "Angelica's Echo",
        "A familiar rhythm remains after everything else is gone.",
        "Memory of Gloves",
        "Every third consecutive different card deals 30% more damage and heals 3% max HP on hit.",
    ),

    PersonalityTrait(
        "Legendary", "Raid Captain",
        "Somehow everyone starts listening once the enormous health bar appears.",
        "Command Aura",
        "While alive in a raid, all allies gain +1 clash power. Every 4th round, all living allies also gain +15% next-hit damage.",
    ),
    # Mythic — rare enough to be deliberately dramatic.
    PersonalityTrait(
        "Mythic", "Washed-Up Grade 9 Fixer",
        "Claims the glory days were real. The impossible scars support the story.",
        "One Last Contract",
        "Once per battle, lethal damage leaves you at 1 HP and doubles the next hit.",
    ),
    PersonalityTrait(
        "Mythic", "The Red Mist",
        "Violence stops being an action and becomes weather.",
        "Manifested Legend",
        "Below 50% HP gain 20% damage; below 20% gain another 15%. Offensive cards gain +1 clash power.",
    ),
    PersonalityTrait(
        "Mythic", "The Head's Typo",
        "Officially should not exist, which has never stopped them.",
        "Administrative Error",
        "Once per battle, erase the first damaging or negative-status effect that reaches you.",
    ),
    PersonalityTrait(
        "Mythic", "White Night's Favourite",
        "The halo is probably decorative. Probably.",
        "Twelfth Toll",
        "Every 6th landed hit restores 1 Light. On the 12th hit, also restore 20% max HP and gain 1 Protection.",
    ),
    PersonalityTrait(
        "Mythic", "The Perfect Prescript",
        "Every step appears accidental until the outcome becomes unavoidable.",
        "Already Written",
        "One secretly chosen clash each battle gains +6 clash power and 30% damage.",
    ),
    PersonalityTrait(
        "Mythic", "Living Banner",
        "The raid line does not collapse while someone is still holding it together.",
        "Rally the Survivors",
        "In raids, whenever an ally dies, every surviving ally restores 2 Light, gains 1 Protection and stores +20% next-hit damage. Does not revive dead allies.",
    ),
)

# V19 Thumb/team traits.
PERSONALITY_TRAITS = PERSONALITY_TRAITS + (
    PersonalityTrait("Rare", "Thumb Ammunition Clerk", "Counts cartridges faster than people.", "Magazine Discipline", "Start combat with extra Fragile/Burn rounds. Reload pages load one extra alternating round; ranged pages gain +5% damage while any ammo remains."),
    PersonalityTrait("Very Rare", "Capo Ammunition Doctrine", "Every magazine has a purpose and every purpose has a magazine.", "Ordered Volley", "Thumb reload pages load additional rounds. Spending 4+ rounds on one attack grants +1 clash and +12% direct damage."),
    PersonalityTrait("Rare", "WARP Battery Technician", "Has learned which warning lights can safely be ignored.", "Charge Routing", "Start with 2 Charge. Pages that gain Charge gain +1 more. At 8+ Charge, Charge-spending attacks gain +1 clash."),
    PersonalityTrait("Very Rare", "Cane Contract Engineer", "Turns contractual liability into stored electrical potential.", "Reciprocal Current", "Whenever you spend Charge, gain a 3% Guard Shield per Charge spent (max 15% per action). Gaining 4+ Charge stores +5% Block for the next clash."),
    PersonalityTrait("Legendary", "Triple-R Veteran", "Knows exactly how long a cloned body can survive at full output.", "Overclocked Battery", "Charge capacity becomes at least 20. At 11+ Charge gain +1 clash; at 20 Charge gain +12% damage and 6% direct-damage reduction until Charge is spent."),
    PersonalityTrait("Legendary", "R Corp Tactical Relay", "Treats personal Charge as a squad-level resource.", "Shared Targeting", "At 11+ Charge, gain +8% damage. In raids, every third round while above 11 Charge gives living allies +5% next-hit damage."),
)

TRAITS_BY_NAME = {trait.name: trait for trait in PERSONALITY_TRAITS}
TRAITS_BY_TIER = {
    tier: tuple(trait for trait in PERSONALITY_TRAITS if trait.tier == tier)
    for tier in TRAIT_TIER_WEIGHTS
}


def choose_personality_trait() -> PersonalityTrait:
    tiers = tuple(TRAIT_TIER_WEIGHTS)
    weights = tuple(TRAIT_TIER_WEIGHTS[tier] for tier in tiers)
    tier = random.choices(tiers, weights=weights, k=1)[0]
    return random.choice(TRAITS_BY_TIER[tier])




@dataclass(frozen=True)
class CombatCard:
    card_id: str
    name: str
    rank: str
    cost: int
    clash_bonus: int
    damage_multiplier: float
    block_percent: float
    dodge_percent: float
    passive_name: str
    passive_description: str
    art_filename: str
    tags: Tuple[str, ...] = ()
    weapon_only: bool = False


# Combat pages are intentionally simplified for automatic Discord battles.
# The names and central gimmicks follow Library of Ruina, while exact dice
# sequences are converted into one clash roll, damage, defence and statuses.
COMBAT_CARDS = (
    # ------------------------------ E RANK ------------------------------
    CombatCard(
        "prepared_mind", "Prepared Mind", "E", 1, 1, 1.00, 0.30, 0.00,
        "Composed Guard",
        "30% block. On clash win, gain another 15% block for the next clash; below 50% HP also gain 1 Protection.",
        "prepared_mind.jpg", ("block",),
    ),
    CombatCard(
        "set_fire", "Set Fire", "E", 2, 1, 1.30, 0.00, 0.00,
        "Reckless Ignition",
        "Deals 30% more damage. On hit, inflicts 2 Burn; user takes 5% max HP recoil.",
        "set_fire.jpg", ("burn", "offence"),
    ),
    CombatCard(
        "i_can_cook_anything", "I Can Cook Anything", "E", 2, 1, 1.15, 0.05, 0.00,
        "Butcher's Recovery",
        "Deals 15% more damage. On hit, restores 4% of the user's max HP.",
        "i_can_cook_anything.jpg", ("healing", "offence"),
    ),
    CombatCard(
        "rampage", "Rampage", "E", 3, 2, 1.40, 0.00, 0.00,
        "Three-Part Assault",
        "Deals 40% more damage. On hit, inflicts 2 Bleed.",
        "rampage.jpg", ("bleed", "offence"),
    ),
    CombatCard(
        "preparation", "Preparation", "E", 1, 0, 0.95, 0.20, 0.00,
        "Recovered Light",
        "20% block. On clash win, restores 2 Light instead of 1.",
        "preparation.jpg", ("light", "block"),
    ),
    CombatCard(
        "struggle", "Struggle", "E", 2, 0, 0.80, 0.45, 0.00,
        "Protection II",
        "45% block and grants 1 Protection stack for the next incoming hit.",
        "struggle.jpg", ("protection", "block"),
    ),
    CombatCard(
        "youre_too_slow", "You're Too Slow", "E", 2, 2, 0.90, 0.00, 0.35,
        "Outpaced",
        "35% dodge. On clash win, next attack gains 20%; on hit, inflicts 2 Fragile.",
        "youre_too_slow.jpg", ("evade", "fragile"),
    ),
    CombatCard(
        "wallop", "Wallop", "E", 2, 2, 1.25, 0.00, 0.00,
        "Heavy Blows",
        "A reliable blunt page with +25% damage and +2 clash power.",
        "wallop.jpg", ("offence",),
    ),
    CombatCard(
        "focused_strikes", "Focused Strikes", "E", 3, 3, 1.35, 0.00, 0.00,
        "Relentless Sequence",
        "Deals 35% more damage and gains +3 clash power, but offers no defence.",
        "focused_strikes.jpg", ("offence",),
    ),
    CombatCard(
        "charge_and_cover", "Charge and Cover", "E", 2, 1, 1.15, 0.30, 0.00,
        "Covered Advance",
        "Deals 15% more damage while blocking 30% of incoming damage.",
        "charge_and_cover.jpg", ("block", "offence"),
    ),
    CombatCard(
        "light_attack", "Light Attack", "E", 1, 0, 0.90, 0.05, 0.00,
        "Efficient Motion",
        "A cheap attack. On clash win, restores 1 Light; if you started the clash at half Light or less, gain +1 clash next clash.",
        "light_attack.jpg", ("light",),
    ),
    CombatCard(
        "evade", "Evade", "E", 0, 1, 0.35, 0.00, 0.45,
        "Clean Escape",
        "45% dodge, costs no Light, and restores 1 Light on clash win. A successful Dodge also draws 1 page.",
        "evade.jpg", ("evade", "light"),
    ),

    # ------------------------------ D RANK ------------------------------
    CombatCard(
        "gamble", "Gamble", "D", 1, 2, 1.15, 0.00, 0.00,
        "Low-Cost Sacrifice",
        "On use, discards the cheapest other card in hand and triggers all discard passives.",
        "gamble.jpg", ("discard", "light"),
    ),
    CombatCard(
        "loosen_up", "Loosen Up", "D", 0, 0, 0.85, 0.05, 0.00,
        "Catch Your Breath",
        "On hit, restore 1 Light; restore 2 instead if the user had 2 or less Light.",
        "loosen_up.jpg", ("light",),
    ),
    CombatCard(
        "wait_up", "Wait Up!", "D", 0, 1, 0.85, 0.00, 0.15,
        "Discard Tempo",
        "Restore 1 Light. After your build has discarded a page, restore 2 Light instead and draw 1 page.",
        "wait_up.jpg", ("light", "discard", "draw", "evade"),
    ),
    CombatCard(
        "law_and_order", "Law and Order", "D", 0, 1, 1.00, 0.15, 0.00,
        "Protective Sentence",
        "Gain 1 Protection on use. On clash win, deal true damage equal to 2% of the target's max HP.",
        "law_and_order.jpg", ("protection", "block", "tempo"),
    ),
    CombatCard(
        "guardian", "Guardian", "D", 1, 1, 0.90, 0.25, 0.00,
        "Shared Endurance",
        "Gain 1 Endurance for the next two clashes, improving defensive clash power.",
        "guardian.jpg", ("protection", "block"),
    ),
    CombatCard(
        "combat_preparation", "Combat Preparation", "D", 2, 1, 0.85, 0.30, 0.15,
        "Endurance Drill",
        "Gain 2 Endurance for the next two clashes. In 1v1, the original ally buff affects only the user.",
        "combat_preparation.jpg", ("protection", "block", "evade"),
    ),
    CombatCard(
        "your_shield", "Your Shield", "D", 2, 1, 1.00, 0.40, 0.00,
        "Deflecting Guard",
        "40% block. On clash win, gain a 4% Guard Shield and deal 1% max-HP true damage.",
        "your_shield.jpg", ("shield", "block"),
    ),
    CombatCard(
        "crush", "Crush", "D", 2, 1, 1.25, 0.05, 0.00,
        "Crushing Wound",
        "Deals 25% more damage. On hit, inflicts 2 Bleed.",
        "crush.jpg", ("bleed", "offence"),
    ),
    CombatCard(
        "shocking_blow", "Shocking Blow", "D", 2, 3, 1.35, 0.00, 0.00,
        "Unstable Impact",
        "A volatile heavy strike: 25% chance for +60% damage, 15% chance for -20% damage.",
        "shocking_blow.jpg", ("offence", "gamble"),
    ),
    CombatCard(
        "brawl", "Brawl", "D", 3, 1, 1.00, 0.10, 0.00,
        "Borrowed Technique",
        "Copies one random strength from another card in hand: power, damage, block or dodge.",
        "brawl.jpg", ("copy", "discard"),
    ),
    CombatCard(
        "scratch_that", "Scratch That!", "D", 3, 6, 1.65, 0.00, 0.00,
        "Unrestrained Swing",
        "Huge base power, but loses 2 clash power on use and the next attack deals 15% less damage.",
        "scratch_that.jpg", ("offence", "recoil"),
    ),
    CombatCard(
        "daring_decision", "Daring Decision", "D", 3, 3, 1.75, 0.00, 0.00,
        "All-In Discard",
        "Discards the rest of the hand. Gains +12% damage per discarded card and immediately draws a fresh hand after the clash.",
        "daring_decision.jpg", ("discard", "finisher"),
    ),

    # ------------------------------ C RANK ------------------------------
    CombatCard(
        "relay", "Relay", "C", 1, 2, 0.95, 0.00, 0.30,
        "Passing Momentum",
        "When discarded, draw 1 page and gain +2 clash power next clash. On hit, inflict 1 Fragile.",
        "relay.jpg", ("discard", "draw", "evade", "fragile"),
    ),
    CombatCard(
        "sakura", "Sakura", "C", 3, 3, 1.45, 0.12, 0.20,
        "Four-Card Bloom",
        "Discard up to 4 other pages. Gain +1 clash power and +12% damage per discarded page; at 4, gain 1 Protection.",
        "sakura.jpg", ("discard", "finisher", "evade", "protection"),
    ),
    CombatCard(
        "shuffle_hands", "Shuffle Hands", "C", 2, 2, 1.05, 0.30, 0.00,
        "Lowest-Cost Exchange",
        "Discard the cheapest page in hand, then draw 1 page. Discard-trigger pages activate normally.",
        "shuffle_hands.jpg", ("discard", "draw", "block"),
    ),
    CombatCard(
        "flip_the_table", "Flip the Table", "C", 2, 3, 1.15, 0.05, 0.00,
        "Paralysing Reversal",
        "When discarded, gain +2 clash power and +15% damage for the next attack. On hit, the enemy loses 2 clash power next clash.",
        "flip_the_table.jpg", ("discard", "tempo", "offence"),
    ),
    CombatCard(
        "refine", "Refine", "C", 3, 5, 1.40, 0.10, 0.00,
        "Piercing Calibration",
        "A high-power Pierce page. On clash win, the next Pierce page gains 15% damage.",
        "refine.jpg", ("pierce", "offence", "setup"),
    ),
    CombatCard(
        "mend_weapon", "Mend Weapon", "C", 1, 2, 0.90, 0.10, 0.00,
        "Maintained Point",
        "Restore 1 Light on use and gain +2 clash power for this Pierce attack.",
        "mend_weapon.jpg", ("pierce", "light", "setup"),
    ),
    CombatCard(
        "now_die", "Now Die", "C", 3, 6, 1.75, 0.15, 0.00,
        "Blood-Fuelled Execution",
        "On use, inflict 5 Bleed on self; the page gains its power from fighting through that wound. On hit, inflict Bleed. Rita's Silver Chain improvement greatly magnifies both sides of the exchange.",
        "now_die.jpg", ("bleed", "offence", "self_bleed", "finisher"),
    ),
    CombatCard(
        "head_to_head", "Head-to-Head", "C", 2, 4, 1.35, 0.10, 0.00,
        "Mutual Bloodletting",
        "Inflict 1 Bleed on yourself on use. On hit, inflict 2 Bleed and gain +10% damage next attack.",
        "head_to_head.jpg", ("bleed", "offence", "self_bleed"),
    ),
    CombatCard(
        "want_a_taste_of_this_chain", "Want a Taste of this Chain?", "C", 0, 2, 0.95, 0.00, 0.00,
        "Chain Starter",
        "Inflict 1 Bleed on yourself and restore 1 Light on use. On hit, inflict 1 Bleed.",
        "want_a_taste_of_this_chain.jpg", ("bleed", "light", "self_bleed"),
    ),
    CombatCard(
        "searing_sword", "Searing Sword", "C", 2, 3, 1.35, 0.00, 0.00,
        "Double Ignition",
        "On hit, inflict 4 Burn. Gains strong value from Liu and Dawn Office Burn passives.",
        "searing_sword.jpg", ("burn", "offence"),
    ),
    CombatCard(
        "feather_shield", "Feather Shield", "C", 2, 2, 0.75, 0.55, 0.00,
        "Burning Guard",
        "55% block. On clash win, inflict 2 Burn and gain a 2% Guard Shield.",
        "feather_shield.jpg", ("burn", "block", "shield"),
    ),
    CombatCard(
        "sunset_blade", "Sunset Blade", "C", 2, 3, 1.30, 0.05, 0.00,
        "Threefold Embers",
        "On hit, inflict 3 Burn. Reliable multi-hit Burn pressure in simplified form.",
        "sunset_blade.jpg", ("burn", "offence"),
    ),
    CombatCard(
        "handle_request", "Handle Request", "C", 0, 1, 0.85, 0.25, 0.00,
        "Free Ember",
        "Costs no Light, blocks 25%, and inflicts 1 Burn on hit.",
        "handle_request.jpg", ("burn", "block", "light"),
    ),
    CombatCard(
        "eject", "Eject", "C", 2, 3, 1.10, 0.25, 0.00,
        "Power Suppression",
        "On use, reduce the opponent's clash power by 2 this clash and by 1 next clash.",
        "eject.jpg", ("tempo", "block", "pierce"),
    ),
    CombatCard(
        "flash_of_sunup", "Flash of Sunup", "C", 1, 2, 1.05, 0.00, 0.25,
        "Sunup Cycle",
        "Draw 1 page on use. On hit, inflict 1 Burn. On clash win, the enemy loses 2 clash power next clash.",
        "flash_of_sunup.jpg", ("burn", "draw", "evade", "tempo"),
    ),
    CombatCard(
        "collision", "Collision", "C", 3, 5, 1.55, 0.15, 0.00,
        "Rebounding Spear",
        "On clash win, restore 2 Light. High-power Pierce page for expensive decks.",
        "collision.jpg", ("pierce", "light", "offence"),
    ),
    CombatCard(
        "sparking_spear", "Sparking Spear", "C", 2, 4, 1.35, 0.05, 0.00,
        "Piercing Draw",
        "Draw 1 page on use. A consistent Pierce attack that keeps the hand supplied.",
        "sparking_spear.jpg", ("pierce", "draw", "offence"),
    ),
    CombatCard(
        "transpierce", "Transpierce", "C", 3, 6, 1.75, 0.25, 0.00,
        "Through the Guard",
        "On clash win, deal additional true damage equal to 3% of the target's max HP.",
        "transpierce.jpg", ("pierce", "finisher", "block", "offence"),
    ),
    CombatCard(
        "clean_up", "Clean Up", "C", 1, 2, 1.00, 0.05, 0.00,
        "Efficient Bloodwork",
        "Restore 2 Light on use. On hit, inflict 1 Bleed.",
        "clean_up.jpg", ("bleed", "light", "slash"),
    ),
    CombatCard(
        "rules_of_the_backstreets", "Rules of the Backstreets", "C", 0, 2, 0.95, 0.00, 0.00,
        "Streetwise Cycle",
        "On hit, draw 1 page and inflict 1 Bleed. Costs no Light.",
        "rules_of_the_backstreets.jpg", ("bleed", "draw", "slash", "light"),
    ),
    CombatCard(
        "silent_mist", "Silent Mist", "C", 2, 3, 1.05, 0.35, 0.00,
        "Veiled Protection",
        "Gain 2 Protection on use. On hit, inflict 1 Bleed.",
        "silent_mist.jpg", ("bleed", "protection", "block"),
    ),
    CombatCard(
        "sharpened_blade", "Sharpened Blade", "C", 2, 5, 1.25, 0.15, 0.00,
        "Dark-Cloud Edge",
        "High Slash clash power. On hit, inflict 2 Bleed; deals 10% more damage while the enemy is already bleeding.",
        "sharpened_blade.jpg", ("bleed", "slash", "offence"),
    ),
    CombatCard(
        "ink_over", "Ink Over", "C", 4, 3, 1.50, 0.25, 0.00,
        "Hand-Fed Finisher",
        "Gain +1 clash power and +10% damage for each other page in hand. On hit, inflict 3 Bleed.",
        "ink_over.jpg", ("bleed", "hand", "finisher", "slash"),
    ),

    # ------------------------------ B RANK ------------------------------
    CombatCard(
        "gale_kick", "Gale Kick", "B", 3, 5, 1.45, 0.05, 0.15,
        "Rising Ember",
        "On use, draw 1 page. On hit, inflict 3 Burn. Designed as a costly Liu draw engine rather than a free cycle.",
        "gale_kick.jpg", ("burn", "draw", "offence"),
    ),
    CombatCard(
        "frontal_assault", "Frontal Assault", "B", 0, 2, 0.95, 0.10, 0.00,
        "Aggressive Recovery",
        "Restore 1 Light on use. On hit, inflict 1 Burn. Cheap Liu setup with modest damage.",
        "frontal_assault.jpg", ("burn", "light", "offence"),
    ),
    CombatCard(
        "sturdy_defence", "Sturdy Defence", "B", 3, 3, 0.85, 0.55, 0.10,
        "Mountain Guard",
        "Gain 2 Protection on use. On clash win, draw 1 page. A high-cost defensive anchor.",
        "sturdy_defence.jpg", ("block", "protection", "draw"),
    ),
    CombatCard(
        "emotional_turbulence", "Emotional Turbulence", "B", 4, 6, 1.60, 0.15, 0.00,
        "Fervent Escalation",
        "Gains +1 clash power for every four pages used this battle. On hit, inflict 5 Burn.",
        "emotional_turbulence.jpg", ("burn", "offence", "finisher"),
    ),
    CombatCard(
        "a_critical_moment", "A Critical Moment", "B", 3, 5, 1.50, 0.05, 0.18,
        "Opening the Wound",
        "Draw 1 page on use and carries 18% Dodge. On clash win, inflict 4 Bleed. Dong-hwan's Pursuit turns dodges into a stronger follow-up.",
        "a_critical_moment.jpg", ("bleed", "draw", "offence", "evade"),
    ),
    CombatCard(
        "mangle", "Mangle", "B", 1, 3, 1.22, 0.05, 0.15,
        "Carve the Scar",
        "15% Dodge. On hit, inflict 3 Bleed. Deals 12% more direct damage against an already bleeding target and serves as a cheap evade/Bleed bridge.",
        "mangle.jpg", ("bleed", "slash", "offence", "evade"),
    ),
    CombatCard(
        "overthrow", "Overthrow", "B", 3, 5, 1.45, 0.10, 0.00,
        "Homeland Stance",
        "On use, the next Slash page gains +2 clash power. On hit, inflict 2 Bleed.",
        "overthrow.jpg", ("bleed", "slash", "setup"),
    ),
    CombatCard(
        "slay", "Slay", "B", 2, 4, 1.30, 0.05, 0.00,
        "Victorious Draw",
        "On clash win, gain +1 clash power next clash. On hit, restore 1 Light and inflict 1 Bleed.",
        "slay.jpg", ("bleed", "slash", "light", "tempo"),
    ),
    CombatCard(
        "draw_of_the_sword", "Draw of the Sword", "B", 0, 2, 0.90, 0.05, 0.00,
        "Measured Unsheathing",
        "Restore 1 Light on use. If another Slash page is in hand, draw 1 page.",
        "draw_of_the_sword.jpg", ("slash", "light", "draw"),
    ),
    CombatCard(
        "moulinet", "Moulinet", "B", 3, 5, 1.40, 0.15, 0.00,
        "Rolling Pressure",
        "On clash win, inflict 2 Fragile and gain +1 clash power next clash.",
        "moulinet.jpg", ("fragile", "tempo", "offence"),
    ),
    CombatCard(
        "fleche", "Flèche", "B", 2, 4, 1.35, 0.00, 0.15,
        "Direct Line",
        "Ignores 15 percentage points of Block. On hit, gain +1 clash power next clash.",
        "fleche.jpg", ("pierce", "evade", "tempo", "offence"),
    ),
    CombatCard(
        "night_in_the_backstreets", "Night in the Backstreets", "B", 1, 5, 1.15, 0.15, 0.00,
        "Liquefied Recovery",
        "Loses 2 clash power on use, but heals 5% max HP on hit. A Sweeper sustain page.",
        "night_in_the_backstreets.jpg", ("healing", "blunt", "pierce"),
    ),
    CombatCard(
        "333_1973", "333… 1973", "B", 2, 4, 1.15, 0.15, 0.00,
        "Persistence",
        "Single-use. Gain Persistence for three clashes: the first lethal hit during it leaves you at 1 HP.",
        "333_1973.jpg", ("exhaust", "persistence", "block"),
    ),
    CombatCard(
        "trash_disposal", "Trash Disposal", "B", 2, 4, 1.30, 0.25, 0.00,
        "Recycling Maw",
        "Single-use. On hit, heal 4% max HP. Has a 25% chance to recycle its final strike for greatly increased damage.",
        "trash_disposal.jpg", ("exhaust", "healing", "gamble", "offence"),
    ),
    CombatCard(
        "extract_fuel", "Extract Fuel", "B", 1, 3, 1.00, 0.20, 0.00,
        "Fuel Recovery",
        "Restore 2 Light on use. On hit, heal 3% max HP.",
        "extract_fuel.jpg", ("light", "healing", "pierce"),
    ),
    CombatCard(
        "desperate_struggle", "Desperate Struggle", "B", 1, 4, 1.25, 0.10, 0.00,
        "Pain-Fuelled Focus",
        "Take 3% max-HP recoil on use and gain +2 clash power. Below 25% HP, also gain 20% damage.",
        "desperate_struggle.jpg", ("recoil", "low_hp", "offence"),
    ),
    CombatCard(
        "to_overcome_crisis", "To Overcome Crisis", "B", 0, 2, 0.85, 0.00, 0.15,
        "Crisis Cycle",
        "Draw 1 page on use. At 25% HP or lower, restore 2 Light.",
        "to_overcome_crisis.jpg", ("draw", "light", "low_hp", "evade"),
    ),
    CombatCard(
        "endless_battle", "Endless Battle", "B", 2, 4, 1.30, 0.15, 0.00,
        "Last Reserve",
        "At 25% HP or lower, gain +3 clash power and 25% damage.",
        "endless_battle.jpg", ("low_hp", "offence", "block"),
    ),
    CombatCard(
        "extreme_edge", "Extreme Edge", "B", 2, 6, 1.45, 0.00, 0.00,
        "Disarming Cut",
        "On hit, the opponent loses 2 clash power on their next clash.",
        "extreme_edge.jpg", ("slash", "tempo", "offence"),
    ),
    CombatCard(
        "le_regole", "Le Regole", "B", 3, 5, 1.55, 0.00, 0.00,
        "Sottocapo Volley",
        "Ranged and exhausted after use. Consumes 2 loaded rounds; spent Fragile/Burn rounds apply their payload on hit. Also inflicts 3 Bleed and strengthens the next ranged page by 15%.",
        "le_regole.jpg", ("ranged", "exhaust", "bleed", "offence"),
    ),
    CombatCard(
        "reload", "Reload", "B", 1, 1, 0.70, 0.20, 0.00,
        "Fresh Magazine",
        "Restore one random exhausted ranged page, draw 1 page, restore 1 Light, and load Fragile/Burn ammunition.",
        "reload.jpg", ("reload", "draw", "light", "block"),
    ),
    CombatCard(
        "bayonet_combat", "Bayonet Combat", "B", 2, 4, 1.20, 0.20, 0.00,
        "Reload Under Pressure",
        "Restore up to two exhausted ranged pages, load Fragile/Burn ammunition, and inflict 1 Bleed on hit.",
        "bayonet_combat.jpg", ("reload", "bleed", "block", "offence"),
    ),
    CombatCard(
        "shock_round", "Shock Round", "B", 3, 6, 1.60, 0.00, 0.00,
        "Ammunition Sacrifice",
        "Ranged and exhausted after use. Consumes 2 loaded rounds. Discard the two cheapest pages, gaining +1 clash per discard, then draw 1 page and inflict 1 Fragile plus the loaded ammunition payload on hit.",
        "shock_round.jpg", ("ranged", "exhaust", "discard", "draw", "fragile"),
    ),


    # ------------------------------ A RANK ------------------------------
    # Night Awls / Pierce-control package.
    CombatCard(
        "seize_ya_chance", "Seize Ya Chance", "A", 2, 5, 1.30, 0.10, 0.22,
        "Predatory Tempo",
        "Gain 2 Endurance for two clashes. On hit, the enemy loses 2 clash power next clash.",
        "seize_ya_chance.jpg", ("pierce", "evade", "tempo"),
    ),
    CombatCard(
        "prod_the_weakness", "Prod the Weakness", "A", 4, 8, 1.90, 0.10, 0.00,
        "Chink in the Armour",
        "On clash win, inflict 2 Fragile and reduce the enemy's next clash power by 2. Deals 20% more damage to Fragile targets.",
        "prod_the_weakness.jpg", ("pierce", "fragile", "finisher", "offence"),
    ),

    # Udjat / Protection package.
    CombatCard(
        "sand_split", "Sand Split", "A", 1, 4, 1.15, 0.28, 0.00,
        "Haboob Guard",
        "On clash win, gain 1 Protection. If already protected, gain a 3% Guard Shield instead.",
        "sand_split.jpg", ("protection", "block", "shield"),
    ),
    CombatCard(
        "fursiyya", "Furūsiyya", "A", 3, 6, 1.35, 0.32, 0.00,
        "Desert Endurance",
        "Gain 2 Endurance for two clashes and 1 Protection. High-grade defensive pressure.",
        "fursiyya.jpg", ("protection", "block", "pierce"),
    ),
    CombatCard(
        "jamadhar", "Jamadhar", "A", 3, 6, 1.45, 0.38, 0.00,
        "Perfect Deflection",
        "On clash win while Block reaches 35% or more, gain +25% damage and +2 clash power next clash.",
        "jamadhar.jpg", ("block", "pierce", "tempo"),
    ),

    # Liu Section 1 / high-intensity Burn package.
    CombatCard(
        "burning_flash", "Burning Flash", "S", 3, 9, 1.72, 0.05, 0.00,
        "Twin Ignition",
        "If another Burning Flash is in hand, discard it: gain +3 clash, +50% damage and draw 1 page. On hit, inflict 3 Burn.",
        "burning_flash.jpg", ("burn", "discard", "draw", "offence"),
    ),
    CombatCard(
        "violent_flame", "Violent Flame", "S", 2, 7, 1.45, 0.10, 0.00,
        "Accelerant",
        "On use, empower the next two Burn applications by +2 stacks. On hit, inflict 2 Burn.",
        "violent_flame.jpg", ("burn", "setup", "offence"),
    ),
    CombatCard(
        "fiery_waltz", "Fiery Waltz", "S", 4, 10, 1.90, 0.12, 0.00,
        "Spreading Fire",
        "On hit, inflict 4 Burn. Against a target with 4+ Burn, gain +25% damage and inflict 3 additional Burn.",
        "fiery_waltz.jpg", ("burn", "finisher", "offence"),
    ),
    CombatCard(
        "fervid_emotions", "Fervid Emotions", "S", 5, 12, 2.20, 0.15, 0.00,
        "Emotion Furnace",
        "Gain +1 clash power for every four pages used this battle, up to +4. On hit, inflict 6 Burn.",
        "fervid_emotions.jpg", ("burn", "finisher", "offence"),
    ),

    # Index / Singleton package. V18.1 follows the source-game identities rather than
    # turning every Singleton page into a generic damage steroid.
    CombatCard(
        "multislash", "Multislash", "A", 1, 5, 1.20, 0.05, 0.00,
        "Singleton Economy",
        "On use draw 1 page. If the five-card deck is Singleton, restore 2 Light as well.",
        "multislash.jpg", ("singleton", "draw", "light", "slash"),
    ),
    CombatCard(
        "unlock_i", "Unlock I", "A", 0, 2, 0.80, 0.05, 0.00,
        "Unlock Sequence I",
        "Single-use. On use add Unlock II to hand. This sequence does not itself grant Blade Unlocked; that state comes from Locked Potential after six unique pages are used.",
        "unlock_123.jpg", ("singleton", "exhaust", "setup", "slash"),
    ),
    CombatCard(
        "somber_procuration", "Somber Procuration", "A", 2, 6, 1.45, 0.28, 0.00,
        "Prescript Pressure",
        "A guarded Pierce page. If Singleton, the decisive Pierce portion gains +4 power, translated here as +4 clash power.",
        "somber_procuration.jpg", ("singleton", "block", "pierce", "offence"),
    ),
    CombatCard(
        "execute", "Execute", "A", 2, 6, 1.50, 0.05, 0.00,
        "Singleton Execution",
        "If Singleton, gain +4 clash power. Otherwise this remains a normal two-hit Slash page.",
        "execute.jpg", ("singleton", "slash", "offence"),
    ),
    CombatCard(
        "binding_chains", "Binding Chains", "A", 2, 7, 1.35, 0.18, 0.00,
        "Bind the Prescript",
        "At clash start, if Singleton, reduce the opponent's clash power by 1. On clash win, reduce their next clash by another 2.",
        "binding_chains.jpg", ("singleton", "control", "block", "pierce"),
    ),
    CombatCard(
        "will_of_the_prescript", "Will of the Prescript", "A", 3, 7, 1.55, 0.05, 0.18,
        "The Prescript Provides",
        "On use, if Singleton, draw 3 pages. A premium Index hand-refill page with a defensive opening die.",
        "will_of_the_prescript.jpg", ("singleton", "draw", "evade", "pierce"),
    ),

    # Mirae / Irina discard-insurance package.
    CombatCard(
        "switcheroo", "Switcheroo", "A", 0, 3, 0.95, 0.05, 0.20,
        "Liquid Asset",
        "When discarded, draw 2 pages and restore 1 Light. On use, draw 1 page and gain 10% dodge next clash.",
        "switcheroo.jpg", ("discard", "draw", "light", "evade"),
    ),
    CombatCard(
        "equivalent_exchange", "Equivalent Exchange", "A", 2, 5, 1.35, 0.10, 0.00,
        "Paid in Advance",
        "Discard a random page, restore 2 Light and draw 1 page. On hit, inflict 3 Bleed.",
        "equivalent_exchange.jpg", ("discard", "draw", "light", "bleed"),
    ),
    CombatCard(
        "life_insurance", "Life Insurance", "A", 2, 3, 0.90, 0.38, 0.10,
        "Emergency Payout",
        "At 35% HP or lower, heal 10% max HP and gain 1 Protection. When discarded, heal 5% max HP and restore 2 Light.",
        "life_insurance.jpg", ("discard", "healing", "protection", "block"),
    ),

    # Generated / signature A-rank pages.
    CombatCard(
        "unlock_ii", "Unlock II", "A", 0, 3, 0.90, 0.08, 0.00,
        "Unlock Sequence II",
        "Generated by Unlock I. Single-use; on use add Unlock III to hand.",
        "unlock_123.jpg", ("singleton", "exhaust", "setup"), True,
    ),
    CombatCard(
        "unlock_iii", "Unlock III", "A", 0, 5, 1.10, 0.10, 0.00,
        "Unlock Sequence III",
        "Generated by Unlock II. On use restore 1 Light and draw 1 page. Unlike I/II, Unlock III remains in normal circulation.",
        "unlock_123.jpg", ("singleton", "light", "draw", "setup"), True,
    ),
    CombatCard(
        "the_udjat", "The Udjat", "A", 5, 8, 1.75, 0.45, 0.00,
        "Hawk's Eye",
        "Gain 2 Protection and a 6% Guard Shield. On hit, gain another Protection. Exclusive Udjat signature.",
        "the_udjat.jpg", ("protection", "shield", "block", "finisher"), True,
    ),
    CombatCard(
        "stiletto", "Stiletto", "A", 5, 10, 2.15, 0.00, 0.20,
        "Merciless Point",
        "Bypasses 20 percentage points of Block. Gains +15% damage per Fragile stack on the target (max 75%). On hit, inflict 3 Fragile.",
        "stiletto.jpg", ("pierce", "fragile", "finisher", "evade"), True,
    ),
    CombatCard(
        "ready_position", "Ready Position", "A", 4, 2, 0.30, 0.48, 0.00,
        "Readied Position",
        "Take 3 Fragile, gain 2 Protection and add Pinpoint Breakthrough to hand. Next attack gains +4 clash and +35% damage.",
        "ready_position.jpg", ("setup", "protection", "block", "fragile"), True,
    ),
    CombatCard(
        "pinpoint_breakthrough", "Pinpoint Breakthrough", "A", 0, 11, 2.55, 0.00, 0.00,
        "Breakthrough",
        "Generated by Ready Position. Single-use. Bypasses Dodge and ignores 20 percentage points of Block; inflicts 3 Fragile.",
        "pinpoint_breakthrough.jpg", ("pierce", "finisher", "exhaust", "no_dodge"), True,
    ),
    CombatCard(
        "flaming_dragon_fist", "Flaming Dragon Fist", "A", 7, 13, 2.90, 0.22, 0.00,
        "Dragon's Furnace",
        "A costly Liu signature. On hit, inflict 9 Burn; against 6+ Burn, gain another +35% damage.",
        "flaming_dragon_fist.jpg", ("burn", "finisher", "offence"), True,
    ),
    CombatCard(
        "decapitation", "Decapitation", "A", 4, 18, 2.65, 0.05, 0.00,
        "Hubert's Exclusive — Decapitation",
        "Only usable after Blade Unlocked. A huge 13–25-style Slash translated as a heavy roll; on hit inflict 8 Bleed and Feeble (enemy loses clash power next clash).",
        "decapitation.jpg", ("singleton", "bleed", "finisher", "slash", "heavy_roll"), True,
    ),
    CombatCard(
        "castigation", "Castigation", "A", 4, 5, 2.60, 0.20, 0.00,
        "Esther's Exclusive — Castigation",
        "Only usable after Blade Unlocked. Its printed roll is deliberately modest, but it suppresses 12 enemy clash power while clashing. On hit, the natural 1–5 Castigation result is converted into a very large 7× rank-scaled bonus hit, preserving the source page's low-roll/high-damage identity in this bot.",
        "castigation.jpg", ("singleton", "pierce", "finisher", "offence"), True,
    ),
    CombatCard(
        "multi_party_compensation", "Multi-party Compensation", "A", 4, 8, 1.85, 0.20, 0.00,
        "Policy Settlement",
        "Discard up to 2 pages. Gain +2 clash and +20% damage per discarded page; then draw the same amount and restore 1 Light per discard. On hit, inflict 3 Bleed.",
        "multi_party_compensation.jpg", ("discard", "draw", "light", "bleed", "finisher"), True,
    ),

    # ------------------------------ S RANK / V13 ------------------------------
    # Blue Reverberation — general S pages; Final Impromptu is signature-only.
    CombatCard("preludio", "Preludio", "S", 2, 7, 1.25, 0.20, 0.15, "Opening Measure", "Builds 1 Vibration. Different pages build Resonance faster; repeated pages cash it out less efficiently.", "preludio.jpg", ("resonance", "setup", "block")),
    CombatCard("trails_of_blue", "Trails of Blue", "S", 3, 8, 1.45, 0.10, 0.28, "Blue Trail", "Build 1 Vibration; on a successful Dodge build another. Resonance pages scale from stored Vibration.", "trails_of_blue.jpg", ("resonance", "evade", "tempo")),
    CombatCard("resonate", "Resonate", "S", 4, 10, 1.70, 0.18, 0.10, "Resonance", "Consumes up to 5 Vibration. Each stack grants +1 clash and +8% damage; at 4+ Vibration inflicts 2 Fragile.", "resonate.jpg", ("resonance", "finisher", "fragile")),
    CombatCard("tempestuous_danza", "Tempestuous Danza", "S", 7, 13, 2.25, 0.10, 0.18, "Tempestuous Danza", "A sweeping high-cost page. Gains +2 clash and +20% damage at 3+ Vibration, then consumes 3 Vibration.", "tempestuous_danza.jpg", ("resonance", "finisher", "ultimate")),
    CombatCard("final_impromptu", "Final Impromptu", "S", 8, 16, 2.80, 0.25, 0.10, "Final Impromptu", "Argalia's signature finale. Purges negative statuses, consumes all Vibration for +1 clash and +10% damage per stack, and cannot be Dodged at 5 stacks.", "final_impromptu.jpg", ("resonance", "finisher", "ultimate"), True),

    # The Red Mist — all pages are locked to Mimicry's unique deck.
    CombatCard("upstanding_slash", "Upstanding Slash", "S", 2, 8, 1.70, 0.08, 0.00, "Momentum Through Violence", "On clash win draw 1 page. On hit restore 1 Light, letting Kali keep momentum without relying on a permanent cost mutation.", "upstanding_slash.jpg", ("slash", "draw", "red_mist"), True),
    CombatCard("spear", "Spear", "S", 2, 8, 1.70, 0.04, 0.00, "Piercing Momentum", "On clash win draw 1 page. On hit restore 1 Light, sustaining Kali's locked deck and aggressive tempo.", "spear.jpg", ("pierce", "draw", "red_mist"), True),
    CombatCard("level_slash", "Level Slash", "S", 2, 7, 1.65, 0.10, 0.00, "Level the Field", "On clash win restore 2 Light. On hit inflict 4 Bleed; if the target is already bleeding, draw 1 page.", "level_slash.jpg", ("slash", "bleed", "light", "red_mist"), True),
    CombatCard("focus_spirit", "Focus Spirit", "S", 3, 9, 1.40, 0.30, 0.00, "Focused Spirit", "Gain +3 clash on the next clash and +20% damage on the next attack. In E.G.O, also gain 1 Protection.", "focus_spirit.jpg", ("block", "setup", "red_mist"), True),
    CombatCard("onrush", "Onrush", "S", 4, 15, 2.55, 0.05, 0.00, "Onrush", "Heavy execution page. If the target ends the hit below 25% HP, restore 2 Light and draw 1 page.", "onrush.jpg", ("slash", "finisher", "heavy_roll", "red_mist"), True),
    CombatCard("manifest_ego_red_mist", "Manifest E.G.O", "S", 3, 4, 0.20, 0.55, 0.25, "Manifest E.G.O", "Generated after enough clashes. Single-use: heal 20% max HP, restore 4 Light, gain Protection, permanently awaken E.G.O, and unlock Great Split: Horizontal.", "manifest_ego.jpg", ("manifest", "healing", "block", "exhaust", "red_mist"), True),
    CombatCard("great_split_vertical_red_mist", "Great Split: Vertical", "S", 6, 19, 3.10, 0.00, 0.00, "Vertical Split", "Always available to the Red Mist. Heavy-roll Mythic Slash: bypasses Dodge, inflicts 5 Bleed, pierces 25 percentage points of Block and deals bonus true damage on hit.", "great_split_vertical.jpg", ("slash", "bleed", "finisher", "no_dodge", "ultimate", "heavy_roll", "red_mist"), True),
    CombatCard("great_split_horizontal", "Great Split: Horizontal", "S", 8, 21, 3.25, 0.00, 0.00, "Horizontal Split", "Unlocked only after Manifest E.G.O. Single-use heavy-roll Mythic mass strike; bypasses Dodge, inflicts 7 Bleed, pierces 30 percentage points of Block and deals bonus true damage on hit.", "great_split_horizontal.jpg", ("slash", "bleed", "finisher", "no_dodge", "ultimate", "heavy_roll", "exhaust", "red_mist"), True),

    # Purple Tear — two locked stances plus Mirage Storm.
    CombatCard("identify_weakpoint", "Identify Weakpoint", "S", 3, 9, 1.75, 0.25, 0.00, "Identify Weakpoint", "Ignores 18 percentage points of Block and marks the enemy with 2 Fragile on hit.", "identify_weakpoint.jpg", ("pierce", "fragile", "purple_tear"), True),
    CombatCard("parry", "Parry", "S", 2, 5, 0.45, 0.55, 0.35, "Counter Stance", "Extremely defensive. If it loses the clash, gain +3 clash next clash; if it Dodges, draw 1 page.", "parry.jpg", ("block", "evade", "purple_tear"), True),
    CombatCard("serpentine_barrier", "Serpentine Barrier", "S", 3, 6, 0.55, 0.60, 0.20, "Serpentine Barrier", "Gain 2 Protection on use. On clash win, gain a small Guard Shield.", "serpentine_barrier.jpg", ("block", "protection", "shield", "purple_tear"), True),
    CombatCard("duel", "Duel", "S", 4, 11, 1.85, 0.18, 0.00, "Duelist's Answer", "If the opponent used an offensive page, gain +2 clash and +20% damage.", "duel.jpg", ("offence", "purple_tear"), True),
    CombatCard("great_serpent_impact", "Great Serpent Impact", "S", 5, 16, 2.55, 0.12, 0.00, "Great Serpent Impact", "Heavy-roll stance finisher. On hit inflict 3 Fragile and reduce enemy clash by 2 next clash.", "great_serpent_impact.jpg", ("offence", "fragile", "finisher", "heavy_roll", "purple_tear"), True),
    CombatCard("strike_down", "Strike Down", "S", 3, 10, 1.80, 0.12, 0.00, "Strike Down", "Reliable pressure. Restore 2 Light on use; on hit, gain +15% damage next attack.", "strike_down.jpg", ("offence", "light", "purple_tear"), True),
    CombatCard("venomous_fangs", "Venomous Fangs", "S", 3, 9, 1.65, 0.05, 0.10, "Venomous Fangs", "On hit inflict 5 Bleed; against bleeding targets gain +15% damage.", "venomous_fangs.jpg", ("bleed", "evade", "purple_tear"), True),
    CombatCard("laceration", "Laceration", "S", 4, 11, 2.05, 0.05, 0.00, "Laceration", "On hit inflict 6 Bleed. At 8+ enemy Bleed, restore 1 Light.", "laceration.jpg", ("bleed", "finisher", "purple_tear"), True),
    CombatCard("snake_prey", "Snake Prey", "S", 2, 8, 1.30, 0.20, 0.38, "Snake Prey", "Successful Dodge restores 2 Light and grants +2 clash and +20% damage to the next attack.", "snake_prey.jpg", ("evade", "light", "setup", "purple_tear"), True),
    CombatCard("snake_hit", "Snake Hit", "S", 2, 8, 1.40, 0.18, 0.12, "Coiling Strike", "On clash win draw 1 page and gain +1 clash next clash.", "snake_hit.jpg", ("draw", "tempo", "purple_tear"), True),
    CombatCard("violent_blade", "Violent Blade", "S", 4, 11, 2.05, 0.10, 0.00, "Violent Blade", "Deals +25% damage if the previous Purple Tear page was defensive.", "violent_blade.jpg", ("slash", "finisher", "purple_tear"), True),
    CombatCard("serpent_sword_technique", "Serpent Sword Technique", "S", 3, 10, 1.70, 0.38, 0.20, "Serpent Sword Technique", "Balanced defensive technique. On clash win restore 1 Light and gain 1 Protection; on clash loss store +10% Dodge for the next clash.", "serpent_sword_technique.jpg", ("block", "evade", "light", "purple_tear"), True),
    CombatCard("mirage_storm", "Mirage Storm", "S", 7, 20, 2.95, 0.12, 0.12, "Mirage Storm", "Purple Tear's heavy-roll Mythic signature. Gains +20% damage after each stance switch (max +60%), bypasses Dodge, pierces Block, and inflicts Bleed + Fragile.", "mirage_storm.jpg", ("finisher", "ultimate", "heavy_roll", "no_dodge", "purple_tear"), True),

    # Binah — locked Arbiter deck.
    CombatCard("degraded_fairy", "Degraded Fairy", "S", 0, 8, 1.10, 0.05, 0.10, "Fairy", "Restore 1 Light. On hit inflict 3 Fairy; Fairy deals max-HP damage whenever its victim plays an offensive page, then decays.", "degraded_fairy.jpg", ("fairy", "light", "binah"), True),
    CombatCard("degraded_chain", "Degraded Chain", "S", 3, 11, 1.55, 0.22, 0.00, "Chain", "On hit drain 1 enemy Light, restore 1 of Binah's Light, and reduce enemy clash by 2 next clash.", "degraded_chain.jpg", ("control", "block", "light", "binah"), True),
    CombatCard("degraded_pillar", "Degraded Pillar", "S", 5, 18, 2.65, 0.10, 0.00, "Pillar", "Heavy-roll Arbiter finisher. Bypasses Dodge, inflicts 5 Fairy, pierces 30 percentage points of Block, and deals bonus true damage on hit.", "degraded_pillar.jpg", ("fairy", "finisher", "heavy_roll", "no_dodge", "binah"), True),
    CombatCard("degraded_shockwave", "Degraded Shockwave", "S", 4, 13, 1.65, 0.58, 0.00, "Shockwave", "Gain 3 Protection and a Guard Shield. On clash win inflict 2 Fairy and restore 1 Light. In Binah raids this is scheduled as a Mass Attack, so every living raider clashes against it.", "degraded_shockwave.jpg", ("block", "protection", "shield", "fairy", "light", "binah", "mass_attack"), True),
    CombatCard("degradation_lock", "Degradation Lock", "S", 4, 11, 1.75, 0.28, 0.00, "Lock", "Drain 2 enemy Light on hit and inflict -3 clash on their next clash.", "degradation_lock.jpg", ("control", "block", "binah"), True),

    # Distorted Yan — strong S control/Light pages. Distorted Blade is signature-only.
    CombatCard("will_of_the_city", "The Will of the City", "S", 2, 7, 1.20, 0.12, 0.00, "Will of the City", "Restore 2 Light and draw 1 page on use.", "will_of_the_city.jpg", ("light", "draw", "control")),
    CombatCard("sword_of_volition", "Sword of Volition", "S", 6, 12, 2.15, 0.10, 0.00, "Sword of Volition", "Gets +1 clash and +8% damage for every Light remaining after payment. On win restore 2 Light.", "sword_of_volition.jpg", ("light", "finisher", "control")),
    CombatCard("yan_lock", "Lock", "S", 5, 12, 1.85, 0.32, 0.00, "Prescript Lock", "On clash win drain 2 enemy Light and suppress 3 enemy clash power next clash.", "yan_lock.jpg", ("control", "block")),
    CombatCard("baleful_brand", "Baleful Brand", "S", 4, 10, 1.80, 0.12, 0.00, "Baleful Brand", "On hit inflict 3 Fragile and 3 Bleed; repeated enemy pages increase the Bleed by 2.", "baleful_brand.jpg", ("fragile", "bleed", "control")),
    CombatCard("distorted_blade", "Distorted Blade", "S", 8, 16, 2.65, 0.05, 0.00, "Distorted Blade", "Yan's signature ultimate. Bypasses Dodge, inflicts 4 Fragile and 4 Bleed, and restores all Light on clash win.", "distorted_blade.jpg", ("finisher", "ultimate", "no_dodge"), True),

    # Xiao — base page plus E.G.O-only Nine Sons pages.
    CombatCard("fiery_dragon_slash", "Fiery Dragon Slash", "S", 4, 11, 1.90, 0.15, 0.00, "Fiery Dragon Slash", "On hit inflict 5 Burn. Against 6+ Burn, gain +20% damage and 1 Protection.", "fiery_dragon_slash.jpg", ("burn", "offence", "xiao"), False),
    CombatCard("manifest_ego_xiao", "Manifest E.G.O — Iron Lotus", "S", 3, 5, 0.25, 0.50, 0.10, "Iron Lotus", "Generated after enough clashes or Burn pressure. Single-use: heal 15% max HP, restore 4 Light, and permanently unlock Xiao's E.G.O deck.", "raging_storm_love.jpg", ("manifest", "healing", "block", "exhaust", "xiao"), True),
    CombatCard("tao_tie", "Tāo Tiè", "S", 5, 14, 2.30, 0.20, 0.00, "Devouring Flame", "On hit inflict 6 Burn and heal 4% max HP. At 8+ enemy Burn restore 2 Light.", "tao_tie.jpg", ("burn", "healing", "light", "xiao"), True),
    CombatCard("chi_wen", "Chī Wěn", "S", 4, 10, 1.65, 0.42, 0.00, "Flame Guard", "Gain 2 Protection; on clash win inflict 4 Burn and gain a small Guard Shield.", "chi_wen.jpg", ("burn", "block", "protection", "shield", "xiao"), True),
    CombatCard("jin_ni", "Jīn Ní", "S", 4, 11, 1.85, 0.15, 0.15, "Blazing Pursuit", "On hit inflict 5 Burn. Successful Dodge makes the next Burn page cost 1 less via a Light refund.", "jin_ni.jpg", ("burn", "evade", "xiao"), True),
    CombatCard("ya_zi", "Yá Zì", "S", 5, 13, 2.20, 0.05, 0.00, "Wrathful Dragon", "Inflicts 7 Burn. Gains +1 clash for every 4 Burn on the target, up to +4.", "ya_zi.jpg", ("burn", "finisher", "xiao"), True),
    CombatCard("pu_lao", "Pú Láo", "S", 3, 11, 1.70, 0.30, 0.10, "Dragon's Cry", "Restore 2 Light on win and inflict 3 Burn. If enemy already burns, reduce their next clash by 2.", "pu_lao.jpg", ("burn", "control", "light", "xiao"), True),
    CombatCard("bi_xi", "Bì Xì", "S", 4, 10, 1.45, 0.55, 0.00, "Burden-Bearing Dragon", "Gain 3 Protection. If struck through this page, the attacker receives 3 Burn.", "bi_xi.jpg", ("block", "protection", "burn", "xiao"), True),
    CombatCard("bi_an", "Bì Àn", "S", 5, 12, 2.05, 0.25, 0.00, "Judgement of Flame", "On hit inflict 6 Burn and 2 Fragile; against 10+ Burn, deal +30% damage.", "bi_an.jpg", ("burn", "fragile", "finisher", "xiao"), True),
    CombatCard("raging_storm_love", "Raging Storm: Love", "S", 7, 21, 3.10, 0.08, 0.00, "Raging Storm: Love", "Xiao's heavy-roll E.G.O ultimate. Single-use, bypasses Dodge, inflicts 10 Burn, pierces Block, and scales +5% damage per 2 Burn already on the target (max +40%).", "raging_storm_love.jpg", ("burn", "finisher", "ultimate", "heavy_roll", "no_dodge", "exhaust", "xiao"), True),

    # Hana — normal S pages plus passive Trigrams and formation signature.
    CombatCard("brace_up", "Brace Up", "S", 0, 7, 1.10, 0.28, 0.00, "Brace Up", "Discard 1 page from hand and immediately draw 2 replacements; a strong Hana hand-cycling setup page.", "brace_up.jpg", ("block", "discard", "draw", "setup")),
    CombatCard("forward_march", "Forward March", "S", 0, 6, 1.15, 0.12, 0.08, "Forward March", "Restore 1 Light on use; clash win grants +1 clash next clash. Hana's zero-cost tempo page.", "forward_march.jpg", ("light", "tempo")),
    CombatCard("confrontation", "Confrontation", "S", 3, 10, 1.65, 0.25, 0.00, "Confrontation", "If opponent's page costs 4+, gain +2 clash and 1 Protection.", "confrontation.jpg", ("block", "protection", "offence")),
    CombatCard("godspeed", "Godspeed", "S", 3, 9, 1.55, 0.05, 0.35, "Godspeed", "Successful Dodge restores 1 Light and gives +2 clash next clash.", "godspeed.jpg", ("evade", "light")),
    CombatCard("celestial_spear", "Celestial Spear", "S", 4, 12, 2.05, 0.10, 0.00, "Celestial Spear", "Draw 1 page on use. Pierces 15 percentage points of Block and inflicts 2 Fragile on hit.", "celestial_spear.jpg", ("pierce", "fragile", "draw", "finisher")),
    CombatCard("augury_kick", "Augury Kick", "S", 3, 10, 1.70, 0.10, 0.12, "Augury Kick", "On hit reduce enemy clash by 2 next clash; if they are Fragile, draw 1 page.", "augury_kick.jpg", ("control", "draw")),
    CombatCard("divinatory_impact", "Divinatory Impact", "S", 4, 11, 1.90, 0.30, 0.00, "Divinatory Impact", "Gain 2 Protection on use. On win, next attack gains +20% damage.", "divinatory_impact.jpg", ("block", "protection", "setup")),
    CombatCard("double_edged_rencounter", "Double-edged Rencounter", "S", 4, 12, 2.00, 0.25, 0.00, "Rencounter", "On clash win gain +3 clash and +15% damage for the next attack.", "double_edged_rencounter.jpg", ("block", "setup", "offence")),
    CombatCard("impugnatio_ultima", "Impugnatio Ultima", "S", 6, 14, 2.35, 0.20, 0.00, "Impugnatio Ultima", "Discard the remaining hand; gain +1 clash and +12% damage per discarded page, then draw a fresh hand. The assault pierces 25 percentage points of enemy Evade.", "impugnatio_ultima.jpg", ("discard", "finisher", "evade_pierce_25")),
    CombatCard("true_trigram_formation", "True Trigram Formation", "S", 6, 14, 2.25, 0.35, 0.15, "True Trigram Formation", "Hana signature. Gains a different bonus from the currently active Trigram and then advances the cycle.", "true_trigram_formation.jpg", ("trigram", "finisher"), True),
    CombatCard("geon_trigram", "Geon of Four Trigrams", "S", 0, 0, 0.10, 0.00, 0.00, "Geon", "+2 clash and +20% damage for the current clash.", "geon_four_trigrams.jpg", ("trigram",), True),
    CombatCard("gon_trigram", "Gon of Four Trigrams", "S", 0, 0, 0.10, 0.00, 0.00, "Gon", "+20% Block and 1 Protection for the current clash.", "gon_four_trigrams.jpg", ("trigram",), True),
    CombatCard("gam_trigram", "Gam of Four Trigrams", "S", 0, 0, 0.10, 0.00, 0.00, "Gam", "Restore 1 Light and gain +1 clash for the current clash.", "gam_four_trigrams.jpg", ("trigram",), True),
    CombatCard("ri_trigram", "Ri of Four Trigrams", "S", 0, 0, 0.10, 0.00, 0.00, "Ri", "+20% Dodge and draw 1 page after a successful Dodge.", "ri_four_trigrams.jpg", ("trigram",), True),

    # Elena / Tanya — S pages; their mass/signature pages remain gear-locked.
    CombatCard("sanguine_nails", "Sanguine Nails", "S", 2, 8, 1.45, 0.10, 0.00, "Sanguine Nails", "On hit heal 5% max HP and inflict 2 Bleed.", "sanguine_nails.jpg", ("healing", "bleed", "offence")),
    CombatCard("inject", "Inject", "S", 2, 8, 1.30, 0.10, 0.30, "Inject", "Successful Dodge heals 3% max HP; on hit gain +2 clash next clash.", "inject.jpg", ("evade", "healing", "setup")),
    CombatCard("bloodspreading", "Bloodspreading", "S", 7, 15, 2.40, 0.10, 0.00, "Bloodspreading", "Elena's signature ultimate. On hit heal 12% max HP, inflict 5 Bleed, and bypass Dodge.", "bloodspreading.jpg", ("healing", "bleed", "ultimate", "no_dodge", "finisher"), True),
    CombatCard("beatdown", "Beatdown", "S", 4, 11, 2.05, 0.20, 0.00, "Beatdown", "On clash win gain +1 clash and +15% damage next attack.", "beatdown.jpg", ("offence", "block")),
    CombatCard("lupine_onslaught", "Lupine Onslaught", "S", 3, 10, 1.75, 0.25, 0.10, "Lupine Onslaught", "Power-lock style page: ignores positive and negative temporary clash modifiers and gains 1 Protection on win.", "lupine_onslaught.jpg", ("block", "power_lock", "offence")),
    CombatCard("overspeed", "Overspeed", "S", 2, 10, 1.55, 0.05, 0.28, "Overspeed", "Successful Dodge grants +3 clash next clash and restores 1 Light.", "overspeed.jpg", ("evade", "light", "setup")),
    CombatCard("kicks_and_stomps", "Kicks and Stomps", "S", 3, 10, 1.80, 0.18, 0.00, "Kicks and Stomps", "On hit inflict 2 Fragile and gain +10% damage next attack.", "kicks_and_stomps.jpg", ("fragile", "offence")),
    CombatCard("pitch_black_pulverizer", "Pitch Black Pulverizer", "S", 7, 16, 2.75, 0.35, 0.00, "Pitch Black Pulverizer", "Tanya's signature crushing finisher. Bypasses Dodge, ignores 15 percentage points of Block, and inflicts 3 Fragile.", "pitch_black_pulverizer.jpg", ("finisher", "ultimate", "no_dodge", "block"), True),

    # Weapon-exclusive signature pages. They cannot be selected in normal deck slots.
    CombatCard(
        "forming_storm", "Forming Storm", "B", 6, 10, 2.25, 0.24, 0.00,
        "Raging Storm",
        "Single-use. Gain 2 Protection and, on hit, inflict 8 Burn. Lowell's costly finisher.",
        "forming_storm.jpg", ("burn", "protection", "finisher", "exhaust"), True,
    ),
    CombatCard(
        "tieshankao", "Tiěshānkào", "B", 5, 9, 2.05, 0.38, 0.00,
        "Iron Mountain Inferno",
        "On hit, inflict 5 Burn plus 1 additional Burn for every four pages used this battle.",
        "tieshankao.jpg", ("burn", "block", "finisher"), True,
    ),
    CombatCard(
        "disgorge_innards", "Disgorge Innards", "B", 5, 10, 1.85, 0.00, 0.22,
        "Rupture Wound",
        "25% Dodge. Deals 6% more damage per Bleed stack on the target, up to 60%. On hit, inflict 4 Bleed; at 8+ enemy Bleed, restore 1 Light.",
        "disgorge_innards.jpg", ("bleed", "finisher", "offence", "evade"), True,
    ),
    CombatCard(
        "yield_my_flesh", "Yield My Flesh", "B", 2, 4, 1.15, 0.30, 0.00,
        "Flesh Yielded",
        "If this page loses a clash, add To Claim Their Bones to the user's hand.",
        "yield_my_flesh.jpg", ("slash", "block", "setup"), True,
    ),
    CombatCard(
        "to_claim_their_bones", "To Claim Their Bones", "B", 0, 13, 3.20, 0.00, 0.00,
        "Bones Claimed",
        "Generated by Yield My Flesh. A single-use execution that inflicts 5 Bleed.",
        "to_claim_their_bones.jpg", ("slash", "bleed", "finisher", "exhaust"), True,
    ),
    CombatCard(
        "blazing_strike", "Blazing Strike", "B", 8, 13, 3.35, 0.00, 0.00,
        "Waxen Cataclysm",
        "Single-use. A catastrophic E.G.O strike that inflicts 8 Burn and uses S-rank damage scaling.",
        "blazing_strike.jpg", ("burn", "finisher", "exhaust", "s_rank_damage"), True,
    ),
    CombatCard(
        "discipline", "Discipline", "B", 5, 13, 2.25, 0.36, 0.00,
        "Unalterable Force",
        "Ignores positive and negative clash-power modifiers. Boris consumes his entire loaded magazine, INCLUDING any Come, Let’s Dance! reserve, before the clash; every round increases Discipline’s clash/damage and the hit detonates the ammunition for a rank-scaled burst plus its Fragile/Burn payload. On hit also inflicts 3 Bleed and gains 2 Protection.",
        "discipline.jpg", ("blunt", "bleed", "protection", "power_lock"), True,
    ),
    CombatCard(
        "focus_fire", "Focus Fire", "A", 5, 12, 2.45, 0.00, 0.00,
        "All Ammunition",
        "A-rank common ranged finisher. Consumes up to 4 loaded rounds and releases their Fragile/Burn payload. Discard up to four 0-cost pages; gain +2 clash and +18% damage per discard. Exhausts after firing.",
        "focus_fire.jpg", ("ranged", "exhaust", "discard", "fragile", "finisher"), False,
    ),
    CombatCard(
        "suppressing_shot", "Suppressing Shot", "A", 2, 9, 1.75, 0.05, 0.00,
        "Suppressive Fire",
        "A-rank common ranged page. Consumes 2 loaded rounds. On hit inflicts 2 Fragile and suppresses the enemy by 2 clash power next action, in addition to the ammunition payload.",
        "suppressing_shot.jpg", ("ranged", "fragile", "control", "offence"), False,
    ),
    CombatCard(
        "summary_judgment", "Summary Judgment", "B", 6, 15, 2.95, 0.06, 0.00,
        "Capo dei Capi's Verdict",
        "Kalo's exclusive signature. Normally consumes up to 5 rounds, but a Come, Let’s Dance! reserve detonates in full. Every fired round—including banked rounds—raises clash and damage. Bypasses ordinary Dodge, releases all ammunition statuses, and on hit inflicts Bleed + Fragile.",
        "summary_judgment.jpg", ("ranged", "bleed", "fragile", "heavy_roll", "no_dodge", "finisher"), True,
    ),
    CombatCard(
        "all_hands_on_deck", "ALL HANDS ON DECK", "S", 10, 10, 2.15, 0.08, 0.00,
        "Broadside Declaration",
        "Mythic ranged broadside. Requires up to 6 loaded rounds, then discards the rest of the hand, gaining +1 clash and +10% damage per discarded page. Uses S-rank damage, releases ammunition payload, inflicts Burn, bypasses Dodge, and exhausts after firing.",
        "all_hands_on_deck.png", ("ranged", "exhaust", "discard", "burn", "finisher", "ultimate", "s_rank_damage", "no_dodge"), True,
    ),
    CombatCard(
        "concept_of_nullification", "Concept of Nullification", "S", 7, 18, 2.90, 0.32, 0.18,
        "Consumed Concepts",
        "Mythic ultimate with an elevated clash-roll floor. Uses S-rank damage. Consumes up to 15 Concepts: each grants +1 clash and +10% damage; stored Concepts also pierce Block and deal bonus true damage on hit. At 8+ Concepts, the page cannot be Dodged.",
        "concept_of_nullification.jpg", ("finisher", "ultimate", "heavy_roll", "s_rank_damage", "nullification"), True,
    ),

    # Weapon-exclusive sixth cards. They cannot be selected in the normal deck.
    # V16 — Agna / Luvria identity specials.
    CombatCard(
        "hollow_point", "Hollow Point", "S", 7, 23, 3.35, 0.20, 0.00,
        "Rupture of Unified Sigil",
        "Generated at 30 Hexagrams. Heavy-roll execution that cannot be Dodged, pierces Block, applies every major negative status, deals bonus true damage, and resets Hexagrams to 0 on use.",
        "hollow_point.png", ("finisher", "ultimate", "heavy_roll", "no_dodge", "hexagram", "offence"), True,
    ),
    CombatCard(
        "hopefull_tomorrow", "Hopefull Tomorrow", "S", 0, 12, 1.75, 0.32, 0.12,
        "A Tomorrow Worth Reaching",
        "Luvria special page. Costs 0 Light, restores 3 Light, draws 2 pages, and attempts to inflict Burn, Bleed, Fragile and Fairy on Luvria. Her nullification converts those statuses into Concepts and Guard Shield instead.",
        "hopefull_tomorrow.png", ("light", "draw", "block", "nullification", "luvrias_special"), True,
    ),

    CombatCard(
        "crack_of_the_dawn", "Crack of the Dawn", "C", 3, 8, 2.10, 0.42, 0.00,
        "Veteran's Dawn",
        "Gain 2 Protection on use. On hit, inflict 3 Burn. Exclusive to Salvador's Stigma Blade.",
        "crack_of_the_dawn.jpg", ("burn", "protection", "block", "finisher"), True,
    ),
    CombatCard(
        "boundary_of_death", "Boundary of Death", "B", 4, 1, 0.80, 0.00, 0.00,
        "Natural Maximum",
        "30% chance to cross the Boundary, gaining +18 clash power and a huge damage boost. It bypasses Dodge but is still reduced by Block and Protection.",
        "boundary_of_death.jpg", ("gamble", "finisher", "no_dodge"), True,
    ),
    CombatCard(
        "greater_split_vertical", "Greater Split: Vertical", "S", 4, 16, 2.85, 0.00, 0.00,
        "Mimicry's Hunger",
        "A heavy-roll vertical cut. On hit, restores 8% max HP and inflicts 3 Bleed.",
        "greater_split_vertical.jpg", ("bleed", "healing", "finisher", "heavy_roll"), True,
    ),
    CombatCard(
        "ammy_stance", "Sheut Dual Stance", "S", 6, 8, 1.45, 0.45, 0.00,
        "The Sheut ⇄ Analysis Counterattack",
        "One weapon page with two alternating forms. The Sheut requires 3 Sheut Spirit and awakens Shin; Analysis Counterattack requires 5 Analysis and forges 1 Mang ring (max 3). After one form is used, the other form is shuffled back into the deck.",
        "the_sheut.png", ("stance", "setup", "block", "protection"), True,
    ),
)


# V15 — The Black Silence locked nine-page arsenal. These are not general pool pages.
COMBAT_CARDS = COMBAT_CARDS + (
    CombatCard("allas_workshop", "Allas Workshop", "S", 2, 11, 1.75, 0.08, 0.05,
        "Opening Thrust", "On hit suppress the enemy by 2 clash next clash. First use in a Furioso cycle is strongly prioritised.",
        "allas_workshop.jpg", ("pierce", "offence", "black_silence"), True),
    CombatCard("zelkova_workshop", "Zelkova Workshop", "S", 0, 7, 1.25, 0.08, 0.05,
        "Weapon Rotation", "0 Light. On use draw 1 page. Built to keep the workshop rotation moving without becoming a repeat-loop.",
        "zelkova_workshop.jpg", ("draw", "tempo", "black_silence"), True),
    CombatCard("wheels_industry", "Wheels Industry", "S", 4, 19, 2.70, 0.30, 0.00,
        "Heavy Industry", "Heavy-roll Blunt execution. On hit reduce the enemy's next clash by 3 and gain 1 Protection.",
        "wheels_industry.jpg", ("block", "finisher", "offence", "heavy_roll", "black_silence"), True),
    CombatCard("crystal_atelier", "Crystal Atelier", "S", 3, 12, 1.90, 0.12, 0.40,
        "Butterfly Counter", "High Dodge. A successful Dodge draws 1 page and grants +20% damage to the next attack.",
        "crystal_atelier.jpg", ("evade", "slash", "tempo", "black_silence"), True),
    CombatCard("atelier_logic", "Atelier Logic", "S", 2, 11, 1.78, 0.05, 0.05,
        "Logic Fire", "Reusable ranged page. Consumes 1 loaded round under the global ammunition system; on hit inflicts 2 Fragile plus the round payload. Unlike Thumb finisher pages it does not Exhaust.",
        "atelier_logic.jpg", ("ranged", "pierce", "offence", "black_silence"), True),
    CombatCard("ranga_workshop", "Ranga Workshop", "S", 0, 9, 1.42, 0.04, 0.20,
        "Silent Rush", "0 Light. On hit inflict 4 Bleed; against a bleeding target gain +1 clash next clash.",
        "ranga_workshop.jpg", ("bleed", "evade", "offence", "black_silence"), True),
    CombatCard("old_boys_workshop", "Old Boys Workshop", "S", 1, 11, 1.78, 0.42, 0.00,
        "Old Guard", "On use restore 3 Light and draw 1 page. On clash win gain 1 Protection and a Guard Shield.",
        "old_boys_workshop.jpg", ("block", "protection", "shield", "light", "draw", "black_silence"), True),
    CombatCard("mook_workshop", "Mook Workshop", "S", 2, 15, 2.10, 0.05, 0.00,
        "Decisive Slash", "On use restore 3 Light and draw 1 page. Heavy Slash pressure; on hit deals additional true damage.",
        "mook_workshop.jpg", ("slash", "light", "draw", "heavy_roll", "offence", "black_silence"), True),
    CombatCard("black_silence_durandal", "Durandal", "S", 2, 12, 1.88, 0.08, 0.00,
        "Old Friend", "On clash win gain +2 clash and +20% damage for the next attack.",
        "black_silence_durandal.jpg", ("slash", "offence", "tempo", "black_silence"), True),
    CombatCard("furioso", "Furioso", "S", 5, 24, 3.45, 0.12, 0.00,
        "Furioso", "Generated only after all nine arsenal pages were used in the current cycle. Heavy-roll Mythic execution: bypasses Dodge, pierces 35 percentage points of Block, inflicts Bleed and Fragile, deals bonus true damage, then resets the arsenal cycle.",
        "furioso.jpg", ("ultimate", "finisher", "heavy_roll", "no_dodge", "slash", "black_silence"), True),
)


# V18.2.4 — raid-only Black Silence phase pages. These model the reception's four
# top-level encounter states without changing the player-owned nine-page arsenal.
COMBAT_CARDS = COMBAT_CARDS + (
    CombatCard("roland_smoke_byproduct", "Smoke Byproduct", "S", 1, 12, 1.45, 0.22, 0.08, "Suffocating Haze", "Phase II pressure. Draws out weak footing and builds smoke-like Fragile pressure.", "black_silence_durandal.jpg", ("raid", "roland_phase2", "control", "block"), True),
    CombatCard("roland_gnaw", "Gnaw", "S", 2, 15, 1.85, 0.08, 0.05, "Gnaw", "Phase II predatory strike. Inflicts Bleed and suppresses the victim's next clash.", "black_silence_durandal.jpg", ("raid", "roland_phase2", "bleed", "offence"), True),
    CombatCard("roland_shredding_flesh", "Shredding Flesh", "S", 4, 18, 2.30, 0.12, 0.00, "Shredding Flesh", "Phase II heavy strike. Inflicts Bleed and Fragile.", "black_silence_durandal.jpg", ("raid", "roland_phase2", "bleed", "fragile", "heavy_roll"), True),
    CombatCard(ROLAND_THORNY_TENTACLE_ID, "Thorny Tentacle", "S", 7, 21, 2.70, 0.12, 0.00, "Thorny Tentacle", "Phase II Mass Attack used on a cadence; every living raider clashes against it.", "furioso.jpg", ("raid", "roland_phase2", "mass_attack", "heavy_roll", "fragile", "bleed"), True),
    CombatCard("roland_unstable_bond", "Unstable Bond", "S", 2, 16, 1.85, 0.30, 0.05, "Soul Connection", "Phase III Roland/Angelica coordination page. The Soul Link reduces incoming damage until raiders win enough clashes to sever it.", "black_silence_durandal.jpg", ("raid", "roland_phase3", "block", "control"), True),
    CombatCard("roland_cooperation", "Cooperation", "S", 4, 19, 2.30, 0.16, 0.05, "Roland & Angelica", "Phase III coordinated strike; the duo attacks the party with increased action coverage.", "black_silence_durandal.jpg", ("raid", "roland_phase3", "bleed", "offence"), True),
    CombatCard("roland_black_waltz", "Black Waltz", "S", 5, 20, 2.50, 0.10, 0.06, "Black Aura", "Phase III offensive waltz. Heavy-roll Bleed pressure.", "furioso.jpg", ("raid", "roland_phase3", "heavy_roll", "bleed"), True),
    CombatCard("roland_white_waltz", "White Waltz", "S", 5, 20, 2.35, 0.32, 0.00, "White Aura", "Phase III defensive waltz. Strong Block and clash suppression.", "furioso.jpg", ("raid", "roland_phase3", "block", "control"), True),
    CombatCard("roland_memory_scars", "Memory — Scars", "S", 2, 16, 1.80, 0.34, 0.00, "Scars", "Phase IV memory cycle: defensive pressure and a chance to blunt direct raid hits.", "black_silence_durandal.jpg", ("raid", "roland_phase4", "block"), True),
    CombatCard("roland_memory_gaze", "Memory — Gaze", "S", 3, 18, 2.10, 0.12, 0.00, "Gaze", "Phase IV memory cycle: aggressive clash pressure and Fragile.", "black_silence_durandal.jpg", ("raid", "roland_phase4", "fragile", "control"), True),
    CombatCard("roland_memory_curiosity", "Memory — Curiosity", "S", 2, 15, 1.65, 0.14, 0.10, "Curiosity", "Phase IV memory cycle: refills Light/draw and disrupts the victim's resources.", "black_silence_durandal.jpg", ("raid", "roland_phase4", "light", "draw", "control"), True),
    CombatCard("roland_memory_kiss", "Memory — Kiss", "S", 4, 19, 2.20, 0.12, 0.00, "Kiss", "Phase IV memory cycle. A successful hit restrains the victim's next action.", "black_silence_durandal.jpg", ("raid", "roland_phase4", "control", "heavy_roll"), True),
    CombatCard(ROLAND_FURIOSO_MASS_ID, "Furioso — Gone Angels", "S", 8, 23, 3.00, 0.12, 0.00, "Gone Angels", "Phase IV raid Furioso. Mass Attack; every living raider clashes against it.", "furioso.jpg", ("raid", "roland_phase4", "mass_attack", "ultimate", "heavy_roll", "no_dodge", "bleed", "fragile"), True),
    CombatCard(ROLAND_SCREAM_ID, "Scream", "S", 6, 21, 2.55, 0.18, 0.00, "The Last Cry", "Triggered once after the Phase IV remnants are broken. Mass Attack that punishes a party which spends all resources on the break.", "furioso.jpg", ("raid", "roland_phase4", "mass_attack", "heavy_roll", "fragile", "control"), True),
)

# V16 — raid-exclusive Arbiter Zena and Claw Baral pages. Looted identity gear can
# equip these locked decks, but the equipment itself is never obtainable from rolls.
COMBAT_CARDS = COMBAT_CARDS + (
    CombatCard("zena_thin_line", "Thin Line", "S", 1, 8, 1.60, 0.12, 0.16, "Singularity Thread", "Fast Arbiter line pressure. On hit inflicts 2 Fragile and 2 Fairy.", "zena_thin_line.webp", ("raid", "pierce", "fragile", "fairy", "control"), True),
    CombatCard("zena_line", "Line", "S", 3, 9, 1.5, 0.18, 0.05, "Arbiter Line", "On hit inflicts 3 Fairy and suppresses 2 enemy clash power next clash.", "zena_line.webp", ("raid", "pierce", "fairy", "control", "offence"), True),
    CombatCard("zena_thick_line", "Thick Line", "S", 5, 10, 2.00, 0.24, Remove-Item -Recurse -Force .git.00, "Execution Line", "Heavy-roll Arbiter execution. Cannot be Dodged, pierces heavy Block and inflicts 4 Fairy plus 2 Fragile.", "zena_thick_line.webp", ("raid", "heavy_roll", "no_dodge", "fairy", "fragile", "finisher"), True),
    CombatCard("zena_bird_cage", "Bird Cage", "S", 4, 12, 1.50, 0.50, 0.00, "Lock the Cage", "Defensive singularity page. Gains heavy Block; on clash win drains 2 enemy Light and inflicts 3 Fairy.", "zena_bird_cage.webp", ("raid", "block", "control", "fairy"), True),
    CombatCard("zena_shockwave", "Shockwave", "S", 8, 15, 2.30, 0.18, 0.00, "Arbiter Mass Attack", "Raid mass attack. Every living participant clashes against the same Shockwave one by one. Heavy-roll, anti-Dodge, inflicts Fairy and Fragile.", "zena_shockwave.webp", ("raid", "mass_attack", "ultimate", "heavy_roll", "no_dodge", "fairy", "fragile"), True),
    CombatCard("baral_consume", "Consume", "S", 3, 9, 2.05, 0.12, 0.05, "Consume", "On hit heals Baral and consumes one layer of enemy defence while inflicting Bleed.", "baral_consume.webp", ("raid", "healing", "bleed", "offence"), True),
    CombatCard("baral_trail", "Trail", "S", 1, 8, 1.50, 0.05, 0.28, "Predatory Trail", "Fast pursuit page. Successful Dodge restores Light; on hit inflicts 2 Fragile.", "baral_trail.webp", ("raid", "evade", "fragile", "light", "tempo"), True),
    CombatCard("baral_serum_k", "Serum K", "S", 4, 9, 1.50, 0.46, 0.00, "K Corp Serum", "Regenerative defensive injection. Restores HP, grants Protection, and blocks heavily.", "baral_serum_k.webp", ("raid", "block", "healing", "protection"), True),
    CombatCard("baral_serum_r", "Serum R", "S", 4, 10, 2.15, 0.10, 0.08, "R Corp Serum", "Overclocks the Claw. Gains extra clash and damage and inflicts Bleed on hit.", "baral_serum_r.webp", ("raid", "offence", "bleed", "heavy_roll"), True),
    CombatCard("baral_serum_w", "Serum W", "S", 6, 11, 2.30, 0.05, 0.00, "W Corp Serum", "Heavy-roll spatial execution. Cannot be Dodged, pierces Block, inflicts Fragile and deals bonus true damage.", "baral_serum_w.webp", ("raid", "ultimate", "heavy_roll", "no_dodge", "fragile", "finisher"), True),
    CombatCard("baral_trisereum_cocktail", "Trisereum Cocktail", "S", 9, 9, 2.65, 0.16, 0.00, "Three Serums at Once", "Raid mass attack combining K/R/W serum effects. Every living participant clashes against it; survivors are left under severe status pressure.", "baral_trisereum_cocktail.webp", ("raid", "mass_attack", "ultimate", "heavy_roll", "no_dodge", "bleed", "fragile"), True),
)

# V18 — Silver Chain / Granhier identity pages.
COMBAT_CARDS = COMBAT_CARDS + (
    CombatCard(
        RITA_UP_ID, "Up...", "S", 5, 20, 2.70, 0.08, 0.00,
        "The Chain Goes Up",
        "Requires at least 20 self-Bleed and consumes 20 on use. Heavy roll and cannot be Dodged. Using it switches the Silver Chain rotation to Rush Forward, so Up... cannot return until Rush Forward is used. On a successful hit the victim is fully restrained for the one-shot And Over! follow-up.",
        "rita_up.png", ("raid", "bleed", "heavy_roll", "no_dodge", "finisher", "rita"), True,
    ),
    CombatCard(
        RITA_AND_OVER_ID, "And Over!", "S", 0, 23, 3.00, 0.10, 0.00,
        "Over the Shoulder",
        "Generated after Up... connects. In raids this is a Mass Attack: every surviving raider clashes against the same slam, while the chained victim is unable to roll. Inflicts severe Bleed and Fragile.",
        "rita_and_over.png", ("raid", "mass_attack", "bleed", "fragile", "heavy_roll", "no_dodge", "rita"), True,
    ),
    CombatCard(
        RITA_RUSH_FORWARD_ID, "Rush Forward", "S", 6, 18, 2.55, 0.12, 0.08,
        "Blood-Linked Rush",
        "Requires at least 30 self-Bleed. Heavy rush that scales with Rita's self-Bleed. Using it switches the Silver Chain rotation back to Up.... On hit, all Bleed still carried by Rita is transferred to the victim, then Rita's Bleed is cleared.",
        "rita_rush_forward.png", ("raid", "bleed", "heavy_roll", "finisher", "rita"), True,
    ),
    CombatCard(
        RITA_EGO_ID, "Manifest E.G.O — Silver Chain", "S", 0, 14, 0.40, 0.35, 0.05,
        "Silver Chain of King's Row",
        "Single-use E.G.O manifestation. Restores 15% max HP, refills 4 Light and grants +2 clash/+20% next-hit damage. Any unfinished Up... grab/And Over! follow-up is cancelled on manifestation. Raid Rita manifests automatically below 50% HP instead.",
        "rita_ego.png", ("manifest", "healing", "setup", "rita", "exhaust"), True,
    ),
    CombatCard(
        GRANHIER_AZURE_FLAME_ID, "Azure Flame", "S", 6, 18, 2.40, 0.14, 0.00,
        "Flame Beyond Combustion",
        "Converts every self-Burn stack into persistent Azure Flame (cap 30); the reservoir does not decay. Heavy-roll strike gains capped pressure and deals 3–8% max-HP true damage from the reservoir. If River was killed, only the first successful Azure Flame hit burns away 30% max HP once.",
        "granhier_azure_flame.gif", ("raid", "burn", "heavy_roll", "ultimate", "granhier"), True,
    ),
    CombatCard(
        GRANHIER_DRAZKHLOR_ID, "Drazk'hlor", "S", 3, 16, 2.05, 0.24, 0.00,
        "Dragon's Furnace",
        "Feeds Granhier 5 self-Burn, restores 2 Light, then gains a capped +0–3 clash/+0–30% damage from Burn and Azure Flame. With the full set, Burn is harmless fuel and does not naturally decay.",
        "granhier_drazkhlor.jpg", ("raid", "burn", "light", "heavy_roll", "granhier"), True,
    ),
)

# V19 — Kaysey / Rèxīniú pages. Kaysey pages are locked by White Towel;
# Rèxīniú pages are S-rank pool pages whose full mechanics awaken with her weapon.
COMBAT_CARDS = COMBAT_CARDS + (
    CombatCard("kaysey_take_oath", "Take Oath", "S", 1, 8, 1.72, 0.18, 0.12, "Measured Promise", "Economical Crescendo strike. Bypasses ordinary Dodge, restores Light on hit, builds Elegance quickly and inflicts Bleed + Fragile.", "kaysey_take_oath.png", ("kaysey", "bleed", "offence", "no_dodge"), True),
    CombatCard("kaysey_solve_minor_crisis", "Solve Minor Crisis", "S", 0, 6, 1.20, 0.24, 0.32, "Composure", "Zero-Light high-Evade setup. Restores Light immediately; a successful Dodge grants a large Elegance burst, more Light and +1 clash next page. Its ordinary Evade was trimmed so Perfect Body, rather than one page, carries the identity.", "kaysey_solve_minor_crisis.png", ("kaysey", "evade", "light", "setup"), True),
    CombatCard("kaysey_captured_moment", "Captured Moment", "S", 2, 10, 1.95, 0.10, 0.13, "Perfect Timing", "Bypasses ordinary Dodge. On hit inflicts Bleed + Fragile, restores Light and rapidly builds Elegance; gains extra damage after a prior Evade.", "kaysey_captured_moment.png", ("kaysey", "fragile", "offence", "no_dodge"), True),
    CombatCard("kaysey_mook_workshop", "Mook Workshop", "S", 2, 9, 1.88, 0.27, 0.04, "Borrowed Workshop", "Reliable mixed Slash/guard page that bypasses ordinary Dodge. On hit restores Light, gains Elegance and inflicts Bleed + Fragile.", "kaysey_mook.png", ("kaysey", "slash", "bleed", "block", "no_dodge"), True),
    CombatCard("kaysey_cut_off", "Cut Off", "S", 3, 12, 2.28, 0.05, 0.07, "Sever the Thread", "Heavy anti-Dodge cut. On hit restores Light, inflicts Bleed + Fragile and suppresses the enemy's next clash while building Elegance.", "kaysey_cut_off.png", ("kaysey", "bleed", "control", "finisher", "no_dodge"), True),
    CombatCard("kaysey_day_x", "Day X", "S", 4, 16, 2.75, 0.10, 0.05, "The Appointed Day", "High-Elegance anti-Dodge special. Restores Light on hit and inflicts Burn, Bleed and Fragile. Cooldown prevents repeated use.", "kaysey_day_x.png", ("kaysey", "burn", "bleed", "fragile", "finisher", "ultimate", "no_dodge", "heavy_roll"), True),
    CombatCard("kaysey_maestro", "Maestro", "S", 4, 21, 3.40, 0.12, 0.08, "Crescendo", "Forced immediately at 30 Elegance. Heavy-roll anti-Dodge crescendo; consumes all Elegance, restores momentum and enters a seven-step Desperate sequence (30→0), followed by Envy as the finale.", "kaysey_maestro.png", ("kaysey", "ultimate", "heavy_roll", "finisher", "no_dodge"), True),

    CombatCard("kaysey_take_oath_desperate", "Take Oath — Desperate", "S", 1, 15, 2.55, 0.12, 0.10, "Blood Oath", "Anti-Dodge Desperate strike. Inflicts very high Bleed and Fragile while restoring Light.", "kaysey_take_oath_desperate.png", ("kaysey", "desperate", "bleed", "offence", "no_dodge"), True),
    CombatCard("kaysey_solve_minor_crisis_desperate", "Solve Minor Crisis — Desperate", "S", 0, 0, 0.00, 0.05, 0.65, "Impossible Step", "Zero-Light pure Evade page. Restores Light immediately, adds +20 percentage points True Evade, and a successful Dodge counterattacks for heavy damage.", "kaysey_solve_minor_crisis_desperate.png", ("kaysey", "desperate", "evade", "pure_evade", "counter", "light"), True),
    CombatCard("kaysey_captured_moment_desperate", "Captured Moment — Desperate", "S", 2, 17, 2.95, 0.05, 0.14, "Moment Refuses to End", "Bypasses ordinary Dodge. If it loses the clash, it still deals 50% attack damage. On hit inflicts heavy Bleed + Fragile and restores Light.", "kaysey_captured_moment_desperate.png", ("kaysey", "desperate", "fragile", "offence", "no_dodge"), True),
    CombatCard("kaysey_mook_workshop_desperate", "Mook Workshop — Desperate", "S", 2, 14, 2.05, 0.20, 0.04, "Relentless Workshop", "Anti-Dodge multi-hit. After the main hit it has a 50% chance to repeat, up to three total hits in the SAME action; repeats do not consume Desperation and apply Bleed + Fragile. Restores Light on hit.", "kaysey_mook_desperate.png", ("kaysey", "desperate", "fragile", "multi_hit", "no_dodge"), True),
    CombatCard("kaysey_cut_off_desperate", "Cut Off — Desperate", "S", 3, 19, 3.15, 0.00, 0.08, "Cut the Last Thread", "Heavy anti-Dodge Desperate execution. Inflicts Bleed, Fragile and -2 clash next action; restores Light on hit.", "kaysey_cut_off_desperate.png", ("kaysey", "desperate", "bleed", "fragile", "control", "finisher", "no_dodge", "heavy_roll"), True),
    CombatCard("kaysey_envy", "Envy", "S", 3, 19, 3.05, 0.18, 0.10, "Covet the Better Moment", "Desperate finale, not a starting page. After the 30→0 Desperation sequence, Envy is forced before Kaysey returns to normal. Anti-Dodge; copies visible enemy clash momentum and inflicts Fairy, Bleed and Fragile.", "kaysey_envy.png", ("kaysey", "desperate", "fairy", "fragile", "finisher", "no_dodge", "heavy_roll"), True),
    CombatCard("kaysey_godflame", "Godflame", "S", 5, 22, 3.30, 0.05, 0.00, "Flame Beyond the Page", "Desperate anti-Dodge ultimate. Bypasses Shield, deals capped proportional true damage, inflicts Burn, and locks the victim's weapon-signature page for two actions.", "kaysey_godflame.png", ("kaysey", "desperate", "burn", "ultimate", "heavy_roll", "no_dodge"), True),
    CombatCard("kaysey_day_x_desperate", "Day X — Desperate", "S", 4, 21, 3.35, 0.08, 0.00, "Nothing After Today", "Heavy anti-Dodge Desperate Day X. Inflicts Burn, Bleed, Fragile and Fairy and restores Light on hit.", "kaysey_day_x_desperate.png", ("kaysey", "desperate", "burn", "bleed", "fragile", "fairy", "ultimate", "heavy_roll", "no_dodge"), True),
    CombatCard("kaysey_i_will_succeed", "I Will Succeed!", "S", 0, 22, 3.20, 0.20, 0.10, "Refuse the Ending", "Forced on the action after Kaysey survives lethal damage in Desperate form. Costs no Light, bypasses ordinary Dodge and restores momentum.", "kaysey_i_will_succeed.png", ("kaysey", "desperate", "finisher", "heavy_roll", "no_dodge"), True),

    CombatCard("rexiniu_big_things", "Yeah, I Like Big Things", "S", 1, 8, 1.20, 0.24, 0.00, "Heavy Reload", "Draw 2 pages, reload ranged pages, and load extra Fragile/Burn rounds. Rèxīniú uses this to feed her cannonblade.", "rexiniu_big_things.png", ("reload", "draw", "light", "thumb", "rexiniu")),
    CombatCard("rexiniu_dragging_force", "Dragging Force", "S", 3, 12, 2.05, 0.12, 0.00, "Rhino Drag", "Rèxīniú-exclusive ranged signature. Detonates the entire Dancing Magazine, then gains its ordinary ammunition bonus. Spends one Rhino Mark for +4 clash/+45% page damage; the second spent Mark loads the enhanced Ballistic Round. Cooldown 4.", "rexiniu_dragging_force.png", ("ranged", "burn", "thumb", "rexiniu", "offence"), True),
    CombatCard("rexiniu_come_lets_dance", "Come, Let's Dance!", "S", 2, 8, 1.20, 0.26, 0.00, "Thumb Formation — Dancing Magazine", "Universal Thumb page for current and future identities. Consumes up to 6 loaded rounds and stores each as 2 Dancing rounds. The next page that spends bullets detonates the entire bank on that SAME attack: +1 clash per 3 banked rounds (max +8), +5% damage per banked round (max +120%), and banked Fragile/Burn payload resolves at 1.5x strength. Cooldown 3.", "rexiniu_come_lets_dance.png", ("setup", "ammo_bank", "draw", "thumb")),

    # Distorted Kaysey raid pages: memory pressure rather than player loot pages.
    CombatCard("kaysey_memory_locket", "Memory Locket", "S", 3, 14, 1.95, 0.34, 0.12, "Memory of What Was", "Distortion page. Inflicts Fairy and reduces the target's next clash.", "distorted_kaysey_intro.png", ("raid", "kaysey_distorted", "fairy", "control"), True),
    CombatCard("kaysey_postpunk_memory", "Memory of the Postpunk World", "S", 4, 16, 2.30, 0.14, 0.06, "A World That Stayed", "Distortion page. Inflicts Burn, Bleed and Fragile in one heavy recollection.", "distorted_kaysey_intro.png", ("raid", "kaysey_distorted", "burn", "bleed", "fragile", "heavy_roll"), True),
    CombatCard("kaysey_static_recollection", "Static Recollection", "S", 2, 13, 1.75, 0.25, 0.10, "White Noise", "Distortion control page. Drains Light and inflicts Fragile.", "distorted_kaysey_intro.png", ("raid", "kaysey_distorted", "control", "fragile"), True),
    CombatCard("kaysey_false_refrain", "False Refrain", "S", 5, 17, 2.50, 0.10, 0.00, "Refrain", "A violent repeated memory. Inflicts Bleed/Fairy and stores damage for the next Distorted page.", "distorted_kaysey_intro.png", ("raid", "kaysey_distorted", "bleed", "fairy", "finisher"), True),
    CombatCard("kaysey_memory_feedback", "Memory Feedback", "S", 3, 15, 2.10, 0.22, 0.08, "Feedback Loop", "Reflective distortion pressure: gain Protection and inflict Burn on hit.", "distorted_kaysey_intro.png", ("raid", "kaysey_distorted", "burn", "protection"), True),
    CombatCard("kaysey_memory_collapse", "Memory Collapse", "S", 7, 20, 2.85, 0.10, 0.00, "Everything at Once", "Phase-two Mass Attack. Every living target clashes against the same collapsing memory and suffers multiple statuses on hit.", "distorted_kaysey_intro.png", ("raid", "kaysey_distorted", "mass_attack", "ultimate", "heavy_roll", "no_dodge", "burn", "bleed", "fragile"), True),
)

# V20 — Charge archetypes adapted from W Corp, Cane Office and R Corp.
COMBAT_CARDS = COMBAT_CARDS + (
    # W Corp — B rank.
    CombatCard("energy_cycle", "Energy Cycle", "B", 0, 3, 1.05, 0.08, 0.00, "Cycle the Battery", "Gain 3 Charge. On hit restore 1 Light. Cheap generator used to start W Corp rotations.", "energy_cycle.jpg", ("charge", "charge_gain", "light", "offence")),
    CombatCard("rewind", "Rewind", "B", 1, 5, 1.18, 0.18, 0.16, "Rewind Current", "Gain 4 Charge. On hit recover a small amount of HP. A flexible generator with defence.", "rewind.jpg", ("charge", "charge_gain", "healing", "evade", "block")),
    CombatCard("leap", "Leap", "B", 1, 5, 1.20, 0.04, 0.12, "Temporal Leap", "If 3 Charge is available, spend 3 to draw 2 pages and gain +1 clash next action. Otherwise functions as a light mobile attack.", "leap.jpg", ("charge", "charge_spend", "draw", "evade")),
    CombatCard("dimensional_rift", "Dimensional Rift", "B", 2, 7, 1.45, 0.08, 0.00, "Open the Rift", "Gain 6 Charge. Reliable mid-cost generator for Rip Space and expensive Charge pages.", "dimensional_rift.jpg", ("charge", "charge_gain", "offence")),
    CombatCard("ripple", "Ripple", "B", 3, 8, 1.65, 0.06, 0.18, "Charged Ripple", "Spend 3 Charge to gain +3 clash and +25% damage. On hit suppress the enemy by 2 clash next action.", "ripple.jpg", ("charge", "charge_spend", "control", "evade", "offence")),
    CombatCard("overcharge", "Overcharge", "B", 3, 10, 1.90, 0.18, 0.00, "Unsafe Overcharge", "Gain 10 Charge immediately. The next action suffers -2 clash from overload. Strong generator with a real tempo cost.", "overcharge.jpg", ("charge", "charge_gain", "heavy_roll", "offence")),
    CombatCard("rip_space", "Rip Space", "B", 2, 8, 1.65, 0.02, 0.02, "Rip Space", "Rosa-exclusive. Normally requires 10 Charge. If an S-rank fighter equips Rosa's Legendary WARP Gloves, capacity/reserve become 20: at 20 Charge Rip Space gains +11 clash/+160% page damage, Heavy Roll, anti-Evade, and 30-point Block penetration. Otherwise it spends all Charge for +8 clash/+110% page damage and 20-point Block penetration. Draw 2.", "rip_space.jpg", ("charge", "charge_spend", "finisher", "ultimate", "no_dodge"), True),

    # Cane Office — A rank Legendary identities.
    CombatCard("energy_shield", "Energy Shield", "A", 1, 6, 1.12, 0.38, 0.00, "Charge Barrier", "Gain 3 Charge. If the page loses its clash, gain 1 additional Charge. Strong defensive generator.", "energy_shield.jpg", ("charge", "charge_gain", "block")),
    CombatCard("energy_conversion", "Energy Conversion", "A", 1, 6, 1.28, 0.04, 0.00, "Convert Charge", "Spend 4 Charge to restore 3 Light. On hit draw 1 page. Auto-battle uses it when Light is actually needed.", "energy_conversion.jpg", ("charge", "charge_spend", "light", "draw", "offence")),
    CombatCard("absorb_impact", "Absorb Impact", "A", 2, 8, 1.55, 0.32, 0.00, "Impact Battery", "Gain 6 Charge. If the user blocks at least 25% of the incoming hit, also gains a small Guard Shield.", "absorb_impact.jpg", ("charge", "charge_gain", "block", "shield")),
    CombatCard("golden_opportunity", "A Golden Opportunity!", "A", 2, 8, 1.45, 0.12, 0.22, "Golden Opportunity", "Gain 5 Charge. A successful Dodge gains 2 more Charge and stores +10% damage for the next attack.", "golden_opportunity.jpg", ("charge", "charge_gain", "evade", "setup")),
    CombatCard("ready_up", "Ready Up!", "A", 2, 8, 1.40, 0.34, 0.10, "Ready the Office", "Spend 2 Charge to gain 1 Protection and a 5% Guard Shield. A compact defensive Charge sink.", "ready_up.jpg", ("charge", "charge_spend", "block", "protection", "shield", "support")),
    CombatCard("devastating_thrash", "Devastating Thrash", "A", 3, 10, 1.90, 0.10, 0.00, "Devastating Thrash", "Bada-exclusive. Normally spends 4 Charge for +2 clash/+30% damage and 2 Fragile. At S rank with Bada's Legendary identity, requires/spends 20 Charge for +8 clash/+100% page damage, anti-Evade and 25-point Block penetration. Cooldown 3.", "devastating_thrash.jpg", ("charge", "charge_spend", "fragile", "finisher"), True),
    CombatCard("uncanny_strike", "Uncanny Strike", "A", 2, 10, 1.78, 0.20, 0.00, "Uncanny Strike", "Martina-exclusive. Normally spends up to 6 Charge in 2-Charge bursts. At S rank with Martina's Legendary identity, requires/spends 20 Charge for +7 clash/+90% page damage, anti-Evade and 22-point Block penetration; its impact true-damage scaling uses all 20 spent Charge. Cooldown 3.", "uncanny_strike.jpg", ("charge", "charge_spend", "bleed", "finisher"), True),
    CombatCard("energy_beam", "Energy Beam", "A", 4, 13, 2.38, 0.04, 0.00, "Energy Beam", "Nemo-exclusive Heavy Roll. Normally spends 2 Charge for +2 clash/+20% page damage and -2 enemy clash. At S rank with Nemo's Legendary identity, requires/spends 20 Charge for +9 clash/+120% page damage, anti-Evade and 30-point Block penetration. Cooldown 4.", "energy_beam.jpg", ("charge", "charge_spend", "heavy_roll", "pierce", "finisher", "no_dodge"), True),

    # R Corp — S-rank Legendary pages. Ranged Rabbit pages also use global ammunition.
    CombatCard("r_graze_the_grass", "Graze the Grass", "S", 0, 6, 1.15, 0.20, 0.00, "Graze the Grass", "Restore 1 Light and gain 3 Charge. The basic Triple-R economy page.", "graze_the_grass.jpg", ("charge", "charge_gain", "light", "block")),
    CombatCard("r_quick_suppression", "Quick Suppression", "S", 2, 9, 1.72, 0.04, 0.17, "Quick Suppression", "Gain 5 Charge. On hit inflict 3 Bleed. Rabbit-compatible and cooldown 2 to prevent permanent spam.", "quick_suppression.jpg", ("charge", "charge_gain", "bleed", "evade", "offence")),
    CombatCard("r_bulky_impact", "Bulky Impact", "S", 2, 9, 1.68, 0.34, 0.00, "Bulky Impact", "Gain 5 Charge. At 11+ Charge, also gain a 5% Guard Shield.", "bulky_impact.jpg", ("charge", "charge_gain", "block", "shield")),
    CombatCard("r_concentration", "Concentration", "S", 3, 11, 1.88, 0.26, 0.00, "Concentration", "Gain 8 Charge and store +1 clash for the next action. Core 20-Charge setup.", "concentration.jpg", ("charge", "charge_gain", "block", "setup")),
    CombatCard("r_rapid_gashes", "Rapid Gashes", "S", 4, 12, 2.22, 0.18, 0.00, "Rapid Gashes", "Common S-rank page. No Charge requirement. For every additional Rapid Gashes copy across your live deck zones, this page gains +1 clash and +15% damage (max 3 extra copies). Clone prioritizes Rapid Gashes when available, enabling a dedicated copy-scaling build. On hit inflicts 3 Bleed.", "rapid_gashes.jpg", ("bleed", "offence", "clone_synergy")),
    CombatCard("r_clone", "Clone", "S", 1, 5, 0.95, 0.24, 0.00, "Clone", "Copy the highest-cost non-Clone page currently in hand into the draw pile, then draw 1 page. Exhausts after use.", "clone.jpg", ("charge", "draw", "setup", "exhaust")),
    CombatCard("r_concentrated_fire", "Concentrated Fire", "S", 2, 10, 1.82, 0.16, 0.00, "Concentrated Fire", "Ranged. Uses 2 ammunition. At 11+ Charge gains +1 clash and +10% damage.", "concentrated_fire.jpg", ("ranged", "charge", "offence")),
    CombatCard("r_pinpoint_shot", "Pinpoint Shot", "S", 3, 13, 2.28, 0.00, 0.00, "Pinpoint Shot", "Ranged Heavy Roll. Uses 3 ammunition; at 11+ Charge gains +2 clash and inflicts 3 Bleed. Cooldown 3.", "pinpoint_shot.jpg", ("ranged", "charge", "bleed", "heavy_roll", "finisher")),
    CombatCard("r_battle_command", "Battle Command", "S", 3, 10, 1.72, 0.28, 0.00, "Battle Command", "At 11+ Charge, grant +1 clash and +10% damage to the next action. Nikolai/R Corp relay passives handle squad-wide raid support separately.", "battle_command.jpg", ("charge", "block", "support")),
    CombatCard("r_feral_knives", "Feral Knives", "S", 6, 17, 2.90, 0.05, 0.00, "Feral Knives", "Myo-exclusive. Requires 20 Charge. Heavy anti-Dodge execution that spends 10 Charge, inflicts 7 Bleed and deals bonus true damage. Cooldown 5.", "feral_knives.jpg", ("charge", "charge_spend", "bleed", "heavy_roll", "ultimate", "no_dodge", "finisher"), True),
    CombatCard("r_mind_crush", "Mind Crush", "S", 6, 17, 2.85, 0.08, 0.00, "Mind Crush", "Rudolph-exclusive. Requires 20 Charge; spends 10 Charge for +4 clash and heavy true damage/control. Cooldown 5.", "mind_crush.jpg", ("charge", "charge_spend", "heavy_roll", "ultimate", "control", "no_dodge"), True),
    CombatCard("r_ground_crash", "Ground Crash", "S", 6, 18, 3.00, 0.12, 0.00, "Ground Crash", "Maxim-exclusive. Requires and spends 20 Charge for +10 clash, huge Heavy-Roll damage and Guard penetration. Cooldown 5.", "ground_crash.jpg", ("charge", "charge_spend", "heavy_roll", "ultimate", "finisher", "no_dodge"), True),
    CombatCard("r_disposal", "Disposal", "S", 5, 18, 3.05, 0.04, 0.00, "Disposal", "Nikolai-exclusive. Requires 20 Charge and does not consume it. At 50% enemy HP or lower the page deals ×1.70 damage. Nikolai marks a target only after landing 3 attacks on that same target; marked targets take +25% direct page damage from all attackers and Disposal adds 10% rank-reference true damage. Ignores 35 percentage points of Block. Cooldown 5.", "disposal.jpg", ("charge", "heavy_roll", "ultimate", "finisher", "no_dodge"), True),
)

CARDS_BY_ID = {card.card_id: card for card in COMBAT_CARDS}
CARDS_BY_NORMALISED_NAME = {
    re.sub(r"[^a-z0-9]", "", card.name.lower()): card for card in COMBAT_CARDS
}

AMAMIYA_BITE_CARD = CombatCard(
    AMAMIYA_BITE_CARD_ID, "Bite", "E", 0, 1, 0.30, 0.10, 0.08,
    "Training Dummy Bite", "Training-only page. Amanmiya uses Bite every scene.",
    "amanmiya_bite.png", ("training", "offence"), True,
)
AMAMIYA_YOU_DIE_CARD = CombatCard(
    AMAMIYA_YOU_DIE_CARD_ID, "You Die", "S", 0, 99, 10.0, 0.0, 0.0,
    "???", "Developer training event.",
    "amanmiya_you_die.jpg", ("training", "secret", "ultimate", "heavy_roll", "no_dodge"), True,
)
CARDS_BY_ID[AMAMIYA_BITE_CARD_ID] = AMAMIYA_BITE_CARD
CARDS_BY_ID[AMAMIYA_YOU_DIE_CARD_ID] = AMAMIYA_YOU_DIE_CARD

# Internal fallback action. It is deliberately NOT part of COMBAT_CARDS, the card
# browser, a saved deck, or a reshuffle. A fighter who cannot afford anything catches
# their breath instead of magically importing Evade (or another starter page) from a
# completely unrelated deck.
SYSTEM_REST_CARD = CombatCard(
    "system_catch_breath", "Catch Breath", "E", 0, -2, 0.0, 0.25, 0.10,
    "No Affordable Page",
    "Generated only when no page in the fighter's real hand can be afforded. Restore 2 Light and defend; this action never enters any deck pile.",
    "__system_catch_breath__.png", ("rest", "block", "light"), True,
)
CARDS_BY_ID[SYSTEM_REST_CARD.card_id] = SYSTEM_REST_CARD

SYSTEM_LOCKED_CARD = CombatCard(
    "system_dice_locked", "Chained — Action Skipped", "E", 0, -99, 0.0, 0.0, 0.0,
    "Dice Locked",
    "The fighter is restrained and skips this action. No page is played, no Light is spent, and no deck zone is changed.",
    "__system_dice_locked__.png", ("rest",), True,
)
CARDS_BY_ID[SYSTEM_LOCKED_CARD.card_id] = SYSTEM_LOCKED_CARD


def signature_card_rarity(card_id: str) -> Optional[str]:
    rarities = [w.rarity for w in WEAPONS if w.unique_card_id == card_id]
    if not rarities:
        return None
    return max(rarities, key=lambda value: RARITY_SORT_ORDER.get(value, -1))


def card_cooldown_turns(card: CombatCard) -> int:
    # Explicit identity overrides win first. Every Legendary/Mythic weapon signature
    # receives a real cooldown even when the page is also Exhaust/Manifest; exhaustion
    # remains the stricter restriction, while the cooldown keeps generated copies honest.
    if card.card_id in CARD_COOLDOWN_OVERRIDES:
        return CARD_COOLDOWN_OVERRIDES[card.card_id]
    rarity = signature_card_rarity(card.card_id)
    if rarity == "Mythic":
        return 4
    if rarity == "Legendary":
        return 3
    if card_has_tag(card, "ultimate"):
        return 4
    if card_has_tag(card, "exhaust") or card_has_tag(card, "manifest"):
        return 0
    if card.weapon_only and card_has_tag(card, "finisher"):
        return 3
    return 0


def begin_card_cooldown(fighter: "FighterState", card: CombatCard) -> None:
    turns = card_cooldown_turns(card)
    if turns > 0:
        fighter.card_cooldowns[card.card_id] = max(fighter.card_cooldowns.get(card.card_id, 0), turns)


def tick_card_cooldowns(fighter: "FighterState", just_used: Optional[str] = None) -> None:
    for card_id in list(fighter.card_cooldowns):
        if card_id == just_used:
            continue
        remaining = fighter.card_cooldowns[card_id] - 1
        if remaining <= 0:
            fighter.card_cooldowns.pop(card_id, None)
        else:
            fighter.card_cooldowns[card_id] = remaining

CARD_TAG_LABELS = {
    "burn": "Burn",
    "bleed": "Bleed",
    "block": "Block",
    "evade": "Dodge",
    "protection": "Protection",
    "shield": "Shield",
    "healing": "Healing",
    "light": "Light",
    "discard": "Discard",
    "draw": "Draw",
    "fragile": "Fragile",
    "finisher": "Finisher",
    "pierce": "Pierce",
    "slash": "Slash",
    "tempo": "Control",
    "hand": "Hand Size",
    "ranged": "Ranged",
    "reload": "Reload",
    "exhaust": "Single-use",
    "low_hp": "Low HP",
    "persistence": "Persistence",
    "nullification": "Status Devour",
    "singleton": "Singleton",
    "no_dodge": "Anti-Dodge",
    "evade_pierce_25": "25% Evade Pierce",
    "setup": "Setup",
    "resonance": "Resonance",
    "fairy": "Fairy",
    "trigram": "Trigram",
    "manifest": "Transformation",
    "red_mist": "Red Mist",
    "purple_tear": "Purple Tear",
    "xiao": "E.G.O",
    "control": "Control",
    "power_lock": "Power Lock",
    "black_silence": "Arsenal",
    "heavy_roll": "Heavy Roll",
    "hexagram": "Hexagram",
    "thorns": "Thorns",
    "mass_attack": "Mass Attack",
    "raid": "Raid",
    "rita": "Silver Chain",
    "granhier": "Azure Flame",
    "luvrias_special": "Luvria",
    "agna_improved": "Agna Improvement",
    "rest": "Recovery",
}


def card_build_label(card: CombatCard) -> str:
    labels = []
    for tag in card.tags:
        label = CARD_TAG_LABELS.get(tag)
        if label and label not in labels:
            labels.append(label)
        if len(labels) >= 3:
            break
    return " / ".join(labels) if labels else "General"


def player_value(player, key: str, default=None):
    """Read a player field from dict-like records or sqlite3.Row safely."""
    try:
        value = player[key]
    except (KeyError, IndexError, TypeError):
        getter = getattr(player, "get", None)
        if getter is None:
            return default
        value = getter(key, default)
    return default if value is None else value


def player_has_ammy_improvement(player: dict) -> bool:
    return (
        str(player_value(player, "weapon_id", "") or "") == AMMY_WEAPON_ID
        or str(player_value(player, "outfit_id", "") or "") == AMMY_OUTFIT_ID
    )


def ammy_improved_card(card: CombatCard) -> CombatCard:
    """Return Ammy's S-rank interpretation of Udjat/Seven pages."""
    if card.card_id not in AMMY_IMPROVED_CARD_IDS or "ammy_improved" in card.tags:
        return card
    tags = tuple(dict.fromkeys((*card.tags, "s_rank_damage", "ammy_improved")))
    description_map = {
        "moulinet": "Improvement: S-rank damage, +3 clash, +35% damage and stronger tempo. On clash win inflict 3 Fragile, gain +2 clash next clash, and deal 2% target max-HP true damage.",
        "fleche": "Improvement: S-rank damage, +3 clash and +35% damage. Ignores 25 percentage points of Block and, on hit, deals 3% target max-HP true damage.",
        "sand_split": "Improvement: S-rank scaling. On use restore 2 Light; on clash win gain 2 Protection and a 6% Guard Shield.",
        "fursiyya": "Improvement: S-rank scaling. Gain 3 Endurance for two clashes, 2 Protection and a 6% Guard Shield on use.",
        "jamadhar": "Improvement: S-rank scaling. On clash win gain +35% next-hit damage, +3 clash power next clash and a 5% Guard Shield.",
        "the_udjat": "Improvement: S-rank scaling. Gain 3 Protection and a 12% Guard Shield on use; winning the clash grants another Protection.",
    }
    return replace(
        card,
        rank="S",
        clash_bonus=card.clash_bonus + 3,
        damage_multiplier=card.damage_multiplier + 0.35,
        block_percent=min(0.70, card.block_percent + 0.12),
        dodge_percent=min(0.55, card.dodge_percent + 0.05),
        passive_name=f"Improved {card.passive_name}",
        passive_description=description_map.get(card.card_id, card.passive_description),
        tags=tags,
    )


def player_has_agna_improvement(player: dict) -> bool:
    # Agna's identity/deck is granted by Omnimorph Hexagrams, never by the outfit.
    # This prevents mixing Luvria (or any other weapon) with Norwegian Etiquette and
    # accidentally gaining improved Hana pages / Hollow Point.
    return str(player_value(player, "weapon_id", "") or "") == AGNA_WEAPON_ID


def agna_improved_card(card: CombatCard) -> CombatCard:
    """Agna's S-rank reinterpretation of every Hana combat page."""
    if card.card_id not in AGNA_HANA_CARD_IDS or "agna_improved" in card.tags:
        return card
    tags = tuple(dict.fromkeys((*card.tags, "s_rank_damage", "agna_improved", "hexagram")))
    # Agna is a Block specialist, not an evade/clash-stat monster. Her improvement is
    # deliberately milder than Ammy's offensive improvement and trades most Evade away.
    agna_evade = min(0.08, card.dodge_percent * 0.25)
    return replace(
        card,
        rank="S",
        clash_bonus=card.clash_bonus + 2,
        damage_multiplier=card.damage_multiplier + 0.18,
        block_percent=min(0.72, card.block_percent + 0.12),
        dodge_percent=agna_evade,
        passive_name=f"Hexagram-Improved {card.passive_name}",
        passive_description=(
            f"Agna Improvement: S-rank scaling, +2 clash, +18% damage and +12% Block; Evade is capped extremely low. "
            f"Using this page builds Hexagrams; its original effect remains active. {card.passive_description}"
        ),
        tags=tags,
    )


def luvria_build_active(fighter: "FighterState") -> bool:
    """Absolute status nullification is the outfit passive, not a staff passive."""
    return fighter.outfit.outfit_id == LUVRIA_OUTFIT_ID

def luvria_full_build(fighter: "FighterState") -> bool:
    return fighter.weapon.weapon_id == LUVRIA_WEAPON_ID and fighter.outfit.outfit_id == LUVRIA_OUTFIT_ID


def luvria_status_shield_percent(fighter: "FighterState") -> float:
    # Outfit-only immunity is intentionally modest; the staff upgrades the conversion
    # engine rather than granting immunity by itself.
    return 0.014 if luvria_full_build(fighter) else 0.007



def player_has_rita_improvement(player: dict) -> bool:
    return (
        str(player_value(player, "weapon_id", "") or "") == RITA_WEAPON_ID
        or str(player_value(player, "outfit_id", "") or "") == RITA_OUTFIT_ID
    )


def rita_improved_card(card: CombatCard) -> CombatCard:
    if card.card_id not in RITA_IMPROVED_CARD_IDS or "rita_improved" in card.tags:
        return card
    is_jikan = card.card_id in RITA_JIKAN_CARD_IDS
    flavour = "Rusted Chain" if is_jikan else "Thumb"
    return replace(
        card,
        rank="S",
        clash_bonus=card.clash_bonus + (3 if is_jikan else 2),
        damage_multiplier=card.damage_multiplier + (0.30 if is_jikan else 0.22),
        block_percent=min(0.62, card.block_percent + (0.06 if is_jikan else 0.04)),
        dodge_percent=min(0.34, card.dodge_percent + 0.02),
        passive_name=f"Silver Chain {card.passive_name}",
        passive_description=(
            f"Rita Improvement ({flavour}): S-rank scaling with controlled rather than runaway roll bonuses. "
            + ("Only Want a Taste of this Chain?, Head-to-Head and Now Die receive the Rusted Chain upgrade; they build very large self-Bleed and inflict heavy Bleed. " if is_jikan else "Thumb pages remain a separate ranged/reload archetype: stronger shots, better economy and extra Bleed, without forcing a mixed deck. ")
            + card.passive_description
        ),
        tags=tuple(dict.fromkeys((*card.tags, "s_rank_damage", "rita_improved", "rita"))),
    )


def player_has_granhier_improvement(player: dict) -> bool:
    return str(player_value(player, "weapon_id", "") or "") == GRANHIER_WEAPON_ID



def granhier_improved_card(card: CombatCard) -> CombatCard:
    if card.card_id not in GRANHIER_LIU_CARD_IDS or "granhier_improved" in card.tags:
        return card
    return replace(
        card,
        rank="S",
        clash_bonus=card.clash_bonus + 3,
        damage_multiplier=card.damage_multiplier + 0.30,
        block_percent=min(0.68, card.block_percent + 0.08),
        dodge_percent=min(0.38, card.dodge_percent + 0.02),
        passive_name=f"Dragon-Improved {card.passive_name}",
        passive_description=(
            "Granhier Improvement: the Dragon Claw raises this B-rank Liu page to S-rank scaling with +3 clash, +30% damage and modestly stronger defence. "
            + card.passive_description
        ),
        tags=tuple(dict.fromkeys((*card.tags, "s_rank_damage", "granhier_improved", "granhier"))),
    )



def legendary_rank_scaled_card(card: CombatCard, player: dict) -> CombatCard:
    weapon = WEAPONS_BY_ID.get(str(player_value(player, "weapon_id", "") or "")) if "WEAPONS_BY_ID" in globals() else None
    outfit = OUTFITS_BY_ID.get(str(player_value(player, "outfit_id", "") or "")) if "OUTFITS_BY_ID" in globals() else None
    legendary_signature = False
    if "WEAPONS" in globals():
        legendary_signature = any(w.rarity == "Legendary" and w.unique_card_id == card.card_id for w in WEAPONS)
    if not ((weapon and weapon.rarity == "Legendary") or (outfit and outfit.rarity == "Legendary") or legendary_signature):
        return card
    if card.rank not in {"C", "B", "A"} or "s_rank_damage" in card.tags:
        return card
    player_rank = str(player_value(player, "rank", card.rank) or card.rank)
    steps = max(0, min(3, rank_index(player_rank) - rank_index(card.rank)))
    if steps <= 0:
        return card
    clash = steps
    damage = 0.08 * steps
    block = 0.02 * steps if card.block_percent > 0 else 0.0
    dodge = 0.015 * steps if card.dodge_percent > 0 else 0.0
    return replace(
        card,
        clash_bonus=card.clash_bonus + clash,
        damage_multiplier=card.damage_multiplier + damage,
        block_percent=min(0.75, card.block_percent + block),
        dodge_percent=min(0.60, card.dodge_percent + dodge),
        passive_description=(
            f"{card.passive_description} Legendary Rank Mastery: +{clash} clash, +{damage:.0%} damage"
            + (f", +{block:.0%} Block" if block else "")
            + (f", +{dodge:.0%} Evade" if dodge else "")
            + f" from fighting {steps} rank tier(s) above the page's printed rank."
        ),
        tags=tuple(dict.fromkeys((*card.tags, "legendary_rank_mastery"))),
    )


def grey_mediocracy_active_player(player: dict) -> bool:
    return bool(player.get("grey_mediocracy_active")) and str(player_value(player, "rank", "E")) == "S"


def grey_mediocracy_card(card: CombatCard, player: dict) -> CombatCard:
    if not grey_mediocracy_active_player(player) or card.rank not in {"E", "D"}:
        return card
    base_clash = 5 if card.rank == "E" else 4
    effective = replace(
        card,
        rank="S",
        clash_bonus=card.clash_bonus + base_clash,
        damage_multiplier=card.damage_multiplier + 0.30,
        block_percent=min(0.75, card.block_percent + (0.10 if card.block_percent > 0 else 0.0)),
        dodge_percent=min(0.60, card.dodge_percent + (0.08 if card.dodge_percent > 0 else 0.0)),
        tags=tuple(dict.fromkeys((*card.tags, "grey_mediocracy", "s_rank_damage"))),
        passive_description=f"{card.passive_description} Grey Mediocracy: converted from {card.rank} to S rank, +{base_clash} clash and +30% page damage.",
    )
    if card.card_id == "preparation":
        effective = replace(effective, cost=30, clash_bonus=10, damage_multiplier=1.35, block_percent=0.65, passive_name="Grey Preparation", passive_description="Grey Mediocracy Legendary page. Costs 30 stored Light. 65% Block; on use gains +2 clash/+10% page damage per forged Mang ring (max 3) and 2 Protection. On clash win restores 2 Light.")
    elif card.card_id == "youre_too_slow":
        effective = replace(effective, clash_bonus=8, damage_multiplier=1.35, dodge_percent=0.55, passive_name="Grey Outpaced", passive_description="Grey Mediocracy Legendary page. +8 printed clash, 55% Dodge, S-rank damage. Gains +1 additional clash per forged Mang ring. On clash win stores +20% next-hit damage; on hit inflicts 2 Fragile.")
    elif card.card_id == "struggle":
        effective = replace(effective, clash_bonus=7, damage_multiplier=1.30, block_percent=0.60, passive_name="Grey Struggle", passive_description="Grey Mediocracy Legendary page. +7 printed clash, 60% Block, S-rank damage. Grants 1 Protection normally; with Shin active it grants 2 Protection.")
    return effective


def card_for_player_preview(card: CombatCard, player: dict) -> CombatCard:
    effective = card
    if player_has_agna_improvement(player):
        effective = agna_improved_card(effective)
    elif player_has_rita_improvement(player):
        effective = rita_improved_card(effective)
    elif player_has_granhier_improvement(player):
        effective = granhier_improved_card(effective)
    elif player_has_ammy_improvement(player):
        effective = ammy_improved_card(effective)
    effective = grey_mediocracy_card(effective, player)
    return legendary_rank_scaled_card(effective, player)



def combat_page_selection_weight(card: CombatCard) -> float:
    weight = CARD_COST_SELECTION_WEIGHTS.get(card.cost, 0.25)
    if card.weapon_only:
        weight *= 4.00  # V15: exclusive/signature pages win close score ties decisively.
    if card_has_tag(card, "heavy_roll"):
        weight *= 1.25
    if card_has_tag(card, "setup"):
        weight *= 1.10
    if card_has_tag(card, "finisher"):
        weight *= 1.05
    if card_has_tag(card, "mass_attack"):
        weight *= 1.20
    return max(0.05, weight)


DEFAULT_E_DECK = (
    "prepared_mind",
    "set_fire",
    "i_can_cook_anything",
    "rampage",
    "preparation",
)


@dataclass(frozen=True)
class WeaponItem:
    weapon_id: str
    name: str
    rank: str
    rarity: str
    damage_multiplier: float
    clash_bonus: int
    passive_name: str
    passive_description: str
    unique_card_id: Optional[str] = None


@dataclass(frozen=True)
class OutfitItem:
    outfit_id: str
    name: str
    rank: str
    rarity: str
    block_percent: float
    dodge_percent: float
    passive_name: str
    passive_description: str
    max_hp_bonus_percent: float = 0.0
    bonus_hp_healable: bool = True


GEAR_RARITY_WEIGHTS = {
    "Common": 55,
    "Rare": 27,
    "Very Rare": 12,
    "Legendary": 5,
    "Mythic": 1,
}

WEAPONS = (
    WeaponItem("office_baton", "Office-Issue Baton", "E", "Common", 1.03, 0, "First Assignment", "The first damaging hit in a battle deals 5% more damage."),
    WeaponItem("rusted_pipe", "Rusted Backstreet Pipe", "E", "Common", 1.06, -1, "Ugly Momentum", "Deals 8% more damage to targets below 40% HP."),
    WeaponItem("bent_kitchen_knife", "Bent Kitchen Knife", "E", "Common", 1.04, 0, "Improvised Edge", "Healing pages deal 8% more damage and restore 8% more HP."),
    WeaponItem("old_revolver", "Old Office Revolver", "E", "Rare", 1.07, 1, "Opening Shot", "The first attack each battle gains 20% damage and +1 clash power."),
    WeaponItem("backstreet_axe", "Backstreet Fire Axe", "E", "Very Rare", 1.10, 0, "Desperate Chop", "Below 50% HP, offensive pages deal 15% more damage."),
    WeaponItem("workshop_knife", "Cheap Workshop Knife", "E", "Rare", 1.04, 1, "Serrated Edge", "25% chance for offensive hits to inflict 1 Bleed."),
    WeaponItem("zwei_training_blade", "Zwei Training Blade", "D", "Common", 1.08, 1, "Guarded Form", "Block cards gain 5% additional block."),
    WeaponItem("workshop_spear", "Workshop Practice Spear", "D", "Common", 1.09, 1, "Measured Thrust", "Pierce pages deal 8% more damage."),
    WeaponItem("iron_brotherhood_fists", "Iron Brotherhood Fists", "D", "Rare", 1.11, 0, "Guard Breaker", "Pages with Block also deal 10% more damage."),
    WeaponItem("rats_shiv", "Rats' Lucky Shiv", "D", "Very Rare", 1.12, 1, "Dirty Cut", "Offensive hits have a 35% chance to inflict 1 Bleed."),
    WeaponItem("molar_scrap_cleaver", "Molar Scrap Cleaver", "D", "Rare", 1.11, 0, "Best Choice", "Whenever a card is discarded, the next attack gains 10% damage."),
    WeaponItem("stray_dog_gauntlets", "Stray Dog Gauntlets", "D", "Rare", 1.13, 0, "Solar Plexus", "Bleed cards deal 8% more direct damage."),
    WeaponItem("hook_office_shiv", "Hook Office Shiv", "C", "Common", 1.15, 1, "Open Wound", "Bleed inflicted by cards is increased by 1."),
    WeaponItem("dawn_office_longsword", "Dawn Office Longsword", "C", "Rare", 1.16, 2, "Dawn Kindling", "The first Burn page each battle inflicts 2 additional Burn."),
    WeaponItem("gaze_office_spear", "Gaze Office Spear", "C", "Rare", 1.14, 2, "Measured Reach", "Gain +1 clash power against damaged opponents."),
    WeaponItem("full_stop_rifle", "Full-Stop Office Rifle", "C", "Very Rare", 1.18, 2, "Concentrated Fire", "The first three offensive pages gain 15% damage."),
    WeaponItem("workshop_carbine", "Workshop Carbine", "C", "Very Rare", 1.18, 1, "Opening Volley", "The first two attacks each battle gain 15% damage."),
    WeaponItem("sayo_katana", "Sayo's Kurokumo Katana", "C", "Very Rare", 1.19, 2, "Dark Cloud", "Slash pages inflict 1 additional Bleed and deal 10% more damage to bleeding targets."),
    WeaponItem("oscar_wedge_spear", "Oscar's Wedge Spear", "C", "Very Rare", 1.20, 3, "Piercer", "Pierce pages gain 10% damage; drawing a page grants +1 clash power next clash."),
    WeaponItem("hanafuda_loaded_deck", "Hanafuda's Loaded Deck", "C", "Legendary", 1.21, 3, "Stacked Odds", "Every discarded page stores +8% damage. Every third discard restores 1 Light. Adds Sakura as a signature sixth page.", "sakura"),
    WeaponItem("salvador_stigma_blade", "Salvador's Stigma Blade", "C", "Legendary", 1.27, 3, "Veteran Stigma", "Burn pages inflict 1 extra Burn and deal 12% more damage. Adds Crack of the Dawn as a sixth card.", "crack_of_the_dawn"),
    WeaponItem("jikan_rusted_chain", "Jikan's Rusted Chain", "C", "Legendary", 1.25, 3, "Blood-Linked Chain", "Bleed pages deal 15% more damage. Self-inflicted Bleed damage is reduced by 35%. Adds Now Die as a sixth card.", "now_die"),
    WeaponItem("liu_flame_gauntlets", "Liu Flame Gauntlets", "B", "Rare", 1.19, 1, "Stigma Heat", "Burn cards inflict 1 additional Burn."),
    WeaponItem("shi_assassin_blade", "Shi Assassin Blade", "B", "Very Rare", 1.22, 2, "Overbreathing", "Below 50% HP, gain 10% damage and 5% dodge."),
    WeaponItem("w_charge_blade", "W Corp Charge Blade", "B", "Very Rare", 1.24, 3, "WARP Charge Circuit", "Charge capacity 10. Charge pages gain +6% damage; successful Dodge gains 1 Charge. Built to use the new global Charge resource rather than a one-off damage flag."),
    WeaponItem("yujin_sword", "Yujin's Sword and Eyes", "B", "Legendary", 1.30, 3, "Eye of Death / Boundary Access", "Pages costing 4+ Light gain +1 clash and +10% direct page damage. Adds Boundary of Death as a permanent sixth card; the Exhausted Shi coat supplies the separate low-HP engine.", "boundary_of_death"),
    WeaponItem("bamboo_kim_blade", "Bamboo-Hatted Kim's Blade", "B", "Legendary", 1.31, 5, "Swordplay of the Homeland", "Slash pages gain 15% damage and inflict 1 additional Bleed. Adds Yield My Flesh as a sixth page.", "yield_my_flesh"),
    WeaponItem("philip_waxen_pinion", "Philip's Waxen Pinion", "B", "Legendary", 1.28, 4, "Unstable E.G.O", "Burn pages inflict 2 additional Burn. Adds Blazing Strike as a sixth page.", "blazing_strike"),
    WeaponItem("mei_iron_gauntlets", "Mei's Iron-Mountain Gauntlets", "B", "Legendary", 1.27, 4, "Fervent Palm", "Burn pages deal 15% more direct damage and inflict 1 additional Burn. Adds Tiěshānkào.", "tieshankao"),
    WeaponItem("lowell_liu_sword", "Lowell's Liu Sword", "B", "Legendary", 1.29, 4, "Never Retreat", "Every third consecutively different page stores 1 Flame Momentum. The next Burn-tagged page consumes 1 Momentum for +25% page damage. Adds Forming Storm.", "forming_storm"),
    WeaponItem("dong_hwan_cleaver", "Dong-hwan's Grade 1 Cleaver", "B", "Legendary", 1.31, 5, "Scarlet Pursuit", "Bleed pages gain 12% damage. Every successful Dodge stores Pursuit; the next Bleed page consumes it for +2 clash and +20% damage per charge. Adds Disgorge Innards.", "disgorge_innards"),
    WeaponItem("boris_steel_knuckles", "Boris's Steel Knuckles", "B", "Legendary", 1.35, 6, "Blunt Mastery", "Block pages deal 25% more damage. Discipline consumes the entire magazine: +1 clash per 2 consumed rounds (max +6), +8% page damage per round (max +96%), then detonates 3% target rank-reference HP per round (max 30%) while releasing the Fragile/Burn ammunition payload. Dancing Magazine rounds also keep their universal Dance bonus.", "discipline"),
    WeaponItem("kalo_sottocapo_rifle", "Kalo's Sottocapo Rifle", "B", "Legendary", 1.34, 5, "Pierce Mastery", "Ranged pages deal 25% more damage; Reload and Bayonet Combat load extra Fragile/Burn rounds. Adds Kalo's exclusive Summary Judgment; Focus Fire and Suppressing Shot remain universal A-rank pages.", "summary_judgment"),
    WeaponItem("luvrias_mage_staff", "Strongest Mage's Staff", "S", "Mythic", 1.43, 6, "Arcane Reservoir", "Raises max Light and strengthens Concept conversion when paired with The Strongest Mage outfit. Every three converted status stacks restore 1 Light. Adds Concept of Nullification plus Hopefull Tomorrow; the staff by itself does NOT grant status immunity.", "concept_of_nullification"),
    # A-rank build-defining equipment.
    WeaponItem("index_proselyte_blade", "Index Proselyte Blade", "A", "Rare", 1.28, 4, "Grace of the Prescript", "Singleton pages gain 12% damage. Every third different page restores 1 Light, giving the early Index package a real economy engine."),
    WeaponItem("liu_section1_gauntlets", "Liu Section 1 Gauntlets", "A", "Rare", 1.26, 3, "Scorching Sequence", "Burn pages inflict 1 extra Burn after another Burn page was used consecutively."),
    WeaponItem("night_awl_stiletto", "Night Awl Stiletto", "A", "Very Rare", 1.29, 4, "Piercing Tempo", "Pierce pages deal 12% more damage and gain +1 clash against Fragile targets."),
    WeaponItem("udjat_jamadhar", "Udjat Jamadhar", "A", "Very Rare", 1.29, 4, "Haboob Edge", "Protection gained also stores +8% damage for the next hit. Adds The Udjat.", "the_udjat"),
    WeaponItem("chun_dragon_gauntlet", "Chun's Dragon Gauntlet", "A", "Very Rare", 1.31, 4, "Dragon Ember", "Burn pages inflict 1 extra Burn; expensive Burn pages gain 10% damage. Adds Flaming Dragon Fist.", "flaming_dragon_fist"),
    WeaponItem("miris_dragon_gauntlet", "Miris' Dragon Gauntlet", "A", "Legendary", 1.38, 6, "Coordinated Flame", "Burn pages inflict 2 extra Burn and deal 15% more damage against burning targets. Adds Flaming Dragon Fist.", "flaming_dragon_fist"),
    WeaponItem("bayard_breakthrough_spear", "Bayard's Breakthrough Spear", "A", "Legendary", 1.39, 6, "Offensive Position", "While self-inflicted Fragile is present, gain +2 clash and +18% damage. Adds Ready Position.", "ready_position"),
    WeaponItem("allen_stiletto", "Allen's Stiletto", "A", "Legendary", 1.36, 6, "Chink in One's Armour", "Pierce pages ignore 10% Block; against Fragile targets gain +15% damage. Adds Stiletto.", "stiletto"),
    WeaponItem("hubert_proxy_gauntlets", "Hubert's Proxy Gauntlets", "A", "Legendary", 1.39, 6, "Breaking Pressure", "Against defensive pages gain +1 clash (translation of defensive dice losing Power). Singleton attacks also ignore 12% Block. Decapitation is generated only after Blade Unlocked.", "decapitation"),
    WeaponItem("esther_proxy_blade", "Esther's Prescript Blade", "A", "Legendary", 1.39, 6, "Raging Torrent", "Every fourth unique page used draws 1 page. Castigation is generated only after Blade Unlocked and suppresses the opposing clash by 12.", "castigation"),
    WeaponItem("irina_policy_case", "Irina's Policy Case", "A", "Legendary", 1.34, 5, "Premium Settlement", "Each discard stores +10% damage; every second discard restores 1 Light. Adds Multi-party Compensation.", "multi_party_compensation"),
    WeaponItem("mikazuki_battleship", "The Mikazuki", "S", "Mythic", 1.40, 6, "Fleet Doctrine", "Ranged pages gain 12% damage. Discarding pages loads a steadier broadside: each discarded page stores +6% ranged damage (capped at +30%), and every second discard restores 1 Light. With Wokou Sonae Admiral's Outfit, discards also build guard. Raises max Light by 6, starting Light by 3 and regeneration by 1. Adds ALL HANDS ON DECK.", "all_hands_on_deck"),
    WeaponItem("ammy_golden_lining", "Golden Lining", "S", "Mythic", 1.40, 6, "Seven Analysis", "Opponent pages generate Analysis: +1 for a new page, +2 when they repeat one, up to 10. Every Analysis grants +2% critical chance. Adds the alternating Sheut Dual Stance page.", "ammy_stance"),
    WeaponItem(AGNA_WEAPON_ID, "Omnimorph Hexagrams", "S", "Mythic", 1.42, 4, "Thirty Hexagrams", "Locks Agna to her improved Hana arsenal. Every Hexagram converts 1% of ordinary defence into unpierceable True Armour, capped at 30%. At 15, lost clashes still deal one-third attack damage. At 30, the strengthened Hollow Point is generated and prioritised.", AGNA_HOLLOW_POINT_ID),
    WeaponItem(ZENA_WEAPON_ID, "Zena's Arbiter Arsenal", "S", "Mythic", 1.48, 7, "Arbiter of the Head", "Raid-exclusive. Locks the battle deck to Thin Line, Line, Thick Line, Bird Cage and Shockwave.", None),
    WeaponItem(BARAL_WEAPON_ID, "Baral's Claw Arm", "S", "Mythic", 1.45, 6, "Executioner of the Head", "Raid-exclusive. Locks the deck to Consume, Trail and Serum K/R/W plus Trisereum Cocktail. Serum W has a 5-action cooldown; Serum pages are intentionally lower-clash than other raid ultimates but gain sustain, status pressure and Heavy Roll floors.", None),
    WeaponItem(RITA_WEAPON_ID, "Silver Chain of King's Row", "S", "Mythic", 1.48, 7, "Capo dei Capi — Silver Chain", "Raid-exclusive. Does NOT lock the deck. Upgrades the three Rusted Chain pages (Want a Taste of this Chain?, Head-to-Head, Now Die) and all Thumb pages, allowing a dedicated Bleed build or a dedicated Thumb build. Full set heals 1.5% max HP each completed action, resists 75% of Bleed damage and turns self-Bleed into clash/damage momentum. Up... requires/consumes 20 self-Bleed and then locks itself until the 30-Bleed Rush Forward is used; Rush Forward then rotates back to Up....", RITA_UP_ID),
    WeaponItem(GRANHIER_WEAPON_ID, "Granhier's Dragon Claw", "S", "Mythic", 1.47, 6, "Azure Dragon Furnace", "Raid-exclusive. The Dragon Claw upgrades B-rank Liu pages into controlled S-rank techniques. The full set is immune to Burn and converts it into persistent Azure Flame; fuel bonuses are capped instead of scaling explosively. Adds Drazk'hlor and Azure Flame.", GRANHIER_DRAZKHLOR_ID),
    WeaponItem("hana_judgement_blade", "Hana Judgement Blade", "A", "Rare", 1.24, 3, "Official Assessment", "Gain +1 clash power for every two rank tiers above the opponent."),
    WeaponItem("purple_tear_replica", "Purple Tear Replica", "A", "Very Rare", 1.23, 3, "Adaptive Stance", "Exact passive: +5% direct page damage, +3 percentage points Block and +3 percentage points Dodge on every clash."),
    WeaponItem("durandal", "Silencing Gloves", "S", "Mythic", 1.47, 7, "The Black Silence's Arsenal", "Locks the battle deck to all nine Workshop/Durandal pages. Raises max Light by 5, starting Light by 3 and regeneration by 1. After all nine pages are used, Furioso is generated and receives overwhelming selection priority.", "furioso"),
    WeaponItem("claw_execution_blade", "Claw Execution Blade", "S", "Legendary", 1.41, 4, "Serum-Coated Edge", "Below 35% enemy HP gain +1 clash and +15% damage; below 20% HP the damage bonus becomes +30%. A direct execution passive that now has an actual S-rank payoff instead of filler text."),
    WeaponItem("blue_reverb_scythe", "Blue Reverberation's Scythe", "S", "Legendary", 1.38, 6, "Resonance", "Each consecutively different page builds +1 Vibration (max 6). Preludio/Trails build an additional stack; Trails gains another stack on successful Dodge. Resonate consumes up to 5 for +1 clash/+8% page damage each. Adds Final Impromptu.", "final_impromptu"),
    WeaponItem("purple_tear_odachi", "The Purple Tear's Odachi", "S", "Mythic", 1.49, 8, "Four Stances", "Locks the user into alternating Offensive and Defensive five-page decks. Raises max Light by 5, starting Light by 3 and regeneration by 1; each stance swap restores 3 Light. Adds Mirage Storm as a high-priority signature page.", "mirage_storm"),
    WeaponItem("binah_pillar", "Binah's Degraded Pillar", "S", "Mythic", 1.49, 8, "Arbiter Arsenal", "Locks the deck to Binah's five Degraded singularity pages. Raises max Light by 4, starting Light by 2 and regeneration by 1. Pillar is a heavy-roll priority finisher; Fairy and Chain control enemy Light.", None),
    WeaponItem("xiao_iron_lotus_blade", "Xiao's Iron Lotus Blade", "S", "Mythic", 1.49, 8, "Nine Sons of the Dragon", "Xiao now uses an editable S-rank Burn deck. Raises max Light by 5, starting Light by 3 and regeneration by 1. Manifest E.G.O receives transformation priority; after use her E.G.O pages enter circulation without overwriting the saved custom deck.", None),
    WeaponItem("yan_distorted_blade", "Distorted Yan's Prescript Blade", "S", "Legendary", 1.42, 7, "Prescript Distortion", "Light/control pages gain 15% damage and Yan pages gain +1 clash. Adds Distorted Blade.", "distorted_blade"),
    WeaponItem("olivier_hana_gloves", "Olivier's Hana Gloves", "S", "Legendary", 1.38, 6, "Twelve Fixers / Four Trigrams", "Passively cycles Geon, Gon, Gam and Ri each clash. Adds True Trigram Formation.", "true_trigram_formation"),
    WeaponItem("harold_hana_spear", "Harold's Hana Spear", "S", "Very Rare", 1.34, 5, "Four Trigrams", "Passively cycles Geon, Gon, Gam and Ri each clash. Adds True Trigram Formation.", "true_trigram_formation"),
    WeaponItem("hana_section3_blade", "Hana Section 3 Blade", "S", "Rare", 1.31, 4, "Four Trigrams", "Passively cycles Geon, Gon, Gam and Ri each clash. Adds True Trigram Formation.", "true_trigram_formation"),
    WeaponItem("elena_blood_blade", "Elena's Blood-red Night Blade", "S", "Legendary", 1.39, 6, "Blood-red Night", "Healing from attacks is 25% stronger and Bleed pages deal +12% damage. Adds Bloodspreading.", "bloodspreading"),
    WeaponItem("tanya_wolf_gauntlets", "Tanya's Wolf Gauntlets", "S", "Legendary", 1.42, 6, "Guts", "Blunt/offensive pages gain +12% damage; below 50% HP gain +2 clash. Adds Pitch Black Pulverizer.", "pitch_black_pulverizer"),
    WeaponItem("mimicry", "Mimicry", "S", "Mythic", 1.51, 8, "The Red Mist", "Locks the five-card deck to Kali's exclusive pages. Raises max Light by 4, starting Light by 2 and regeneration by 1. Great Split: Vertical is a heavy-roll signature; Manifest E.G.O is generated after enough clashes and unlocks the high-priority Great Split: Horizontal.", "great_split_vertical_red_mist"),
)

OUTFITS = (
    OutfitItem("threadbare_office_suit", "Threadbare Office Suit", "E", "Common", 0.10, 0.06, "Office Habit", "The first clash each battle gains +1 power."),
    OutfitItem("patched_backstreet_coat", "Patched Backstreet Coat", "E", "Common", 0.14, 0.04, "Hidden Padding", "Start battle with a 2% Guard Shield."),
    OutfitItem("rats_hoodie", "Rats' Oversized Hoodie", "E", "Common", 0.08, 0.12, "Cornered Rat", "Below 50% HP, gain another 6% dodge."),
    OutfitItem("office_vest", "Second-Hand Office Vest", "E", "Rare", 0.16, 0.08, "Spare Plates", "Start battle with a 3% Guard Shield."),
    OutfitItem("street_acrobat_coat", "Street Acrobat Coat", "E", "Very Rare", 0.08, 0.20, "Landing Practice", "A successful dodge restores 1 Light and grants +1 clash next clash."),
    OutfitItem("runner_clothes", "Backstreet Runner Clothes", "E", "Rare", 0.06, 0.14, "Keep Moving", "After a successful dodge, restore 1 Light."),
    OutfitItem("zwei_trainee_uniform", "Zwei Trainee Uniform", "D", "Common", 0.18, 0.08, "Hold the Line", "Gaining Protection also grants a 2% Guard Shield."),
    OutfitItem("iron_brotherhood_plate", "Iron Brotherhood Plate", "D", "Common", 0.24, 0.05, "Heavy Frame", "Incoming direct damage is reduced by 5%."),
    OutfitItem("yun_office_coat", "Yun Office Coat", "D", "Rare", 0.16, 0.14, "Cheap Insurance", "The first hit received each battle is reduced by 20%."),
    OutfitItem("molar_gambler_jacket", "Molar Gambler Jacket", "D", "Very Rare", 0.14, 0.20, "Loaded Sleeve", "The first discard each clash draws 1 replacement page."),
    OutfitItem("zwei_patrol_coat", "Zwei Patrol Coat", "D", "Very Rare", 0.28, 0.10, "Patrol Formation", "Protection stacks reduce 12% damage each instead of 10%."),
    OutfitItem("molar_office_jacket", "Molar Office Jacket", "D", "Rare", 0.12, 0.16, "Margin", "Discarding the last card in hand restores 1 Light."),
    OutfitItem("stray_dog_leathers", "Stray Dog Leathers", "D", "Rare", 0.20, 0.08, "Tough Hide", "Bleed damage received is reduced by 20%."),
    OutfitItem("hook_fixers_harness", "Hook Fixer's Harness", "C", "Common", 0.18, 0.18, "Predatory Footwork", "Gain 5% dodge against bleeding targets."),
    OutfitItem("dawn_office_uniform", "Dawn Office Uniform", "C", "Rare", 0.24, 0.14, "Ember Discipline", "Burn tick damage uses the standard per-stack formula; Burn received is reduced by 15%."),
    OutfitItem("workshop_plated_coat", "Workshop-Plated Coat", "C", "Rare", 0.25, 0.08, "Layered Plates", "Shield gained is increased by 20%."),
    OutfitItem("full_stop_tactical_coat", "Full-Stop Tactical Coat", "C", "Very Rare", 0.22, 0.20, "Prepared Position", "The first two hits received each battle are reduced by 12%."),
    OutfitItem("gaze_tactical_suit", "Gaze Tactical Suit", "C", "Very Rare", 0.20, 0.20, "Read the Motion", "After losing a clash, gain +1 clash power next clash."),
    OutfitItem("sayo_kurokumo_robe", "Sayo's Kurokumo Robe", "C", "Very Rare", 0.22, 0.24, "Dark-Cloud Flow", "Slash and Bleed pages gain 5% dodge; Bleed inflicted is increased by 1 while above 50% HP."),
    OutfitItem("hanafuda_gambler_suit", "Hanafuda's Gambler Suit", "C", "Legendary", 0.24, 0.28, "Best Choice / Margin", "Best Choice: each discard stores +6% damage and gives +1 clash this same action per discarded page (max +2). Margin: if the hand empties, queue a fresh hand after the clash and restore 2 Light."),
    OutfitItem("salvador_veteran_coat", "Salvador's Dawn Office Coat", "C", "Legendary", 0.30, 0.16, "Veteran of the Dawn", "Burn pages keep normal per-stack tick damage. Against burning targets, gain +1 clash power; Salvador still increases Burn mainly by adding stacks."),
    OutfitItem("jikan_chain_coat", "Jikan's Rusted Chain Coat", "C", "Legendary", 0.26, 0.18, "Pain Is Momentum", "Self-inflicted Bleed damage is reduced by 35%. While bleeding, gain +1 clash power and 10% Bleed-page damage."),
    OutfitItem("liu_combat_uniform", "Liu Combat Uniform", "B", "Rare", 0.30, 0.18, "Fireproof Weave", "Burn damage received is reduced by 30%; Burn-tagged pages deal 15% more direct page damage. Stored Burn ticks keep the global per-stack formula."),
    OutfitItem("shi_section_coat", "Shi Section Coat", "B", "Very Rare", 0.22, 0.30, "Desperate Focus", "Gain 25% battle-only max HP that cannot be healed. Below 50% HP, gain another 7% dodge.", 0.25, False),
    OutfitItem("w_corp_insulated_suit", "W Corp Insulated Suit", "B", "Very Rare", 0.28, 0.22, "Dimensional Buffer", "The first successful hit received each battle is reduced by 25%."),
    OutfitItem("bamboo_kim_robe", "Bamboo-Hatted Kim's Robe", "B", "Legendary", 0.30, 0.30, "Unrelenting / Swordplay", "Slash pages gain +2 clash power. Once per battle, a lethal direct hit leaves the wearer at 1 HP."),
    OutfitItem("philip_ego_garb", "Philip's Unstable E.G.O Garb", "B", "Legendary", 0.32, 0.24, "Feather Shield / Searing Sword", "Take 25% less Burn damage. When directly hit, inflict 1 Burn on the attacker; Burn pages inflict 1 extra Burn."),
    OutfitItem("mei_liu_uniform", "Mei's Liu Section 2 Uniform", "B", "Legendary", 0.34, 0.24, "Remain Vigilant in Peace", "Start with 1 Protection. Burn tick damage uses the standard per-stack formula; at full Light gain +1 clash power."),
    OutfitItem("lowell_liu_coat", "Lowell's Liu Section 2 Coat", "B", "Legendary", 0.36, 0.22, "Firm as a Great Mountain", "Start with 2 Protection. Every fourth clash grants 1 Protection and makes the next Burn page inflict 2 extra Burn."),
    OutfitItem("dong_hwan_coat", "Dong-hwan's Grade 1 Coat", "B", "Legendary", 0.24, 0.38, "Rupture Footwork", "Dedicated evade/Bleed style. Gain +8% Dodge against bleeding targets. Successful Dodges inflict 2 Bleed, store Pursuit, and every second successful Dodge restores 1 Light."),
    OutfitItem("boris_capo_coat", "Boris's Capo Coat", "B", "Legendary", 0.42, 0.17, "Grit / Respiration", "Reduce direct damage by 10%. If Light reaches 0, restore 2 Light at the next clash."),
    OutfitItem("kalo_sottocapo_coat", "Kalo's Sottocapo Coat", "B", "Legendary", 0.37, 0.28, "Stay Calm / Ammunition Command", "Reload effects restore one extra ranged page. Every second ranged hit inflicts 2 Bleed; Kalo's Summary Judgment restores 2 Light after firing and his Focus Fire still restores 1."),
    OutfitItem("luvrias_strongest_mage", "The Strongest Mage", "S", "Mythic", 0.38, 0.22, "Absolute Status Nullification", "The outfit grants immunity to Burn, Bleed, Fragile and Fairy. Attempted negative statuses become Concepts with a modest Guard Shield. The staff upgrades the conversion economy; outfit-only builds do not receive Arcane Reservoir Light refunds."),
    # A-rank build-defining outfits.
    OutfitItem("index_proselyte_mantle", "Index Proselyte Mantle", "A", "Rare", 0.30, 0.24, "Prescript Rhythm", "If the five-card deck is Singleton, gain +1 clash power every third clash and draw 1 extra page at battle start."),
    OutfitItem("liu_section1_uniform", "Liu Section 1 Uniform", "A", "Rare", 0.32, 0.24, "Combustion Drill", "Burn tick damage uses the standard per-stack formula; using a 4+ Light Burn page grants 1 Protection."),
    OutfitItem("mirae_insurer_suit", "Mirae Insurer Suit", "A", "Very Rare", 0.30, 0.28, "Insurance Benefits", "After losing a clash, restore 1 Light. Discarding a page grants 5% Block next clash."),
    OutfitItem("udjat_desert_mantle", "Udjat Desert Mantle", "A", "Very Rare", 0.38, 0.24, "Hawk's Eye / Haboob", "Protection stacks reduce 13% damage each. On clash loss, gain 1 Protection for the next hit."),
    OutfitItem("chun_liu_uniform", "Chun's Liu Section 1 Uniform", "A", "Very Rare", 0.33, 0.28, "Intensifying Flame", "Burn pages keep normal per-stack tick damage. At 6+ Burn on the enemy, gain +1 clash power; Chun retains stack/direct-damage synergy."),
    OutfitItem("miris_liu_uniform", "Miris' Liu Section 1 Uniform", "A", "Legendary", 0.36, 0.28, "Fervent Command", "Burn pages keep normal per-stack tick damage. Clash wins with Burn pages add 1 extra Burn and restore 1 Light every second win; against 6+ Burn, gain +1 clash."),
    OutfitItem("bayard_office_coat", "Bayard's Office Coat", "A", "Legendary", 0.34, 0.26, "Readied Position", "While suffering Fragile, gain +2 clash power and +20% damage. Clash wins remove 1 self Fragile and grant 1 Protection."),
    OutfitItem("allen_night_awl_coat", "Allen's Night Awl Coat", "A", "Legendary", 0.28, 0.36, "Mercy / Stiletto", "Against Fragile targets, gain +2 clash power and 12% damage. Successful dodges inflict 1 Fragile and prime +12% next-hit damage."),
    OutfitItem("hubert_proxy_coat", "Hubert's Proxy Coat", "A", "Legendary", 0.37, 0.24, "Locked Potential", "After using six unique pages in a Singleton deck, enter Blade Unlocked and gain permanent +1 clash power. This unlocks Decapitation."),
    OutfitItem("esther_proxy_coat", "Esther's Proxy Coat", "A", "Legendary", 0.35, 0.30, "Locked Potential / Raging Torrent", "After six unique pages in a Singleton deck, enter Blade Unlocked (+1 clash). Every fourth unique page used draws 1 page; Castigation becomes available after unlocking."),
    OutfitItem("irina_executive_suit", "Irina's Mirae Executive Suit", "A", "Legendary", 0.32, 0.30, "Policy Form / Insurance Benefits", "Losing a clash restores 1 Light. Every third discard removes 1 Burn or Bleed from self and draws 1 page."),
    OutfitItem("wokou_sonae_admiral", "Wokou Sonae Admiral's Outfit", "S", "Mythic", 0.40, 0.34, "Abyssal Vanguard", "A sustained ranged/discard stance instead of a glass cannon. Winning a clash grants +25% damage to that hit, +1 clash next clash, and ranged wins create a 3% Guard Shield. Losing only causes 2 self-Burn; every second loss restores 1 Light. Burn decays twice as fast. With The Mikazuki, each discarded page also stores +3% Block next clash."),
    OutfitItem("ammy_sheut_attire", "Sheut Founder's Attire", "S", "Mythic", 0.42, 0.22, "Improvement / Sheut Spirit", "Ammy identity is immune to Ranged-page damage and on-hit payloads through ultrasonic ears, even in mixed gear. Udjat and Seven pages are rebuilt at S-rank power. Losing a clash grants 1 𓂀 Sheut Spirit (max 5); each stack adds 4% Block and 5% reduction against true/shield-bypassing damage. Analysis Counterattack forges 1 Mang ring per use, max 3."),
    OutfitItem(AGNA_OUTFIT_ID, "The Norweigian Etiquette", "S", "Mythic", 0.42, 0.02, "Norwegian Etiquette", "Extremely Block-heavy armour with almost no Evade. The outfit alone does not grant Hexagrams, improved Hana pages, Thorns or Hollow Point; those mechanics require Omnimorph Hexagrams as the equipped weapon."),
    OutfitItem(ZENA_OUTFIT_ID, "Zena's Arbiter Attire", "S", "Mythic", 0.42, 0.24, "The Head's Authority", "Raid-exclusive. The first negative status each battle is erased. While the enemy has Fairy, gain +1 clash and 10% damage. The outfit is control-oriented rather than raw damage armour."),
    OutfitItem(BARAL_OUTFIT_ID, "Baral's Execution Suit", "S", "Mythic", 0.41, 0.26, "Claw Reinforcement", "Raid-exclusive. Direct hits are reduced by 8%. Serum K healing is 25% stronger; using any Serum restores 1 Light once per action. The suit rewards rotating serums instead of repeatedly fishing Serum W."),
    OutfitItem(RITA_OUTFIT_ID, "Rita's Silver Chain E.G.O", "S", "Mythic", 0.40, 0.20, "Silver Chain Body", "Raid-exclusive. Bleed damage is reduced and self-Bleed becomes offensive momentum; the full Rita set reaches 75% Bleed resistance and 1.5% max-HP passive recovery each completed action."),
    OutfitItem(GRANHIER_OUTFIT_ID, "Granhier's Azure Dragon Form", "S", "Mythic", 0.39, 0.18, "Dragon Beyond Flame", "Raid-exclusive. Strong Burn resistance and dragon pressure; with Granhier's Claw, Burn becomes harmless non-decaying fuel and can be crystallised into Azure Flame."),
    OutfitItem("hana_officer_uniform", "Hana Officer Uniform", "A", "Rare", 0.34, 0.22, "Rank Authority", "Gain 5% damage and block against lower-rank opponents."),
    OutfitItem("k_corp_regenerator_coat", "K Corp Regenerator Coat", "A", "Very Rare", 0.30, 0.20, "Ampule Feed", "All healing received is increased by 30%."),
    OutfitItem("yujin_exhausted_coat", "Yujin's Exhausted Coat", "B", "Legendary", 0.26, 0.34, "Kizuna / Overbreathing", "Gain 50% battle-only max HP that cannot be healed. Below 50% HP, gain +2 clash, +20% damage and +8% dodge. After using a 4+ Light page, refund 2 Light.", 0.50, False),
    OutfitItem("red_mist_coat", "Red Mist's Coat", "S", "Mythic", 0.42, 0.30, "The Strongest / Retaliate", "The Red Mist gains +2 clash and +15% damage below 50% HP. After Manifest E.G.O, gain another +2 clash, +20% damage, and 10% healing effectiveness."),
    OutfitItem("arbiter_attire", "Arbiter Attire", "S", "Mythic", 0.42, 0.28, "Incomplete Arbiter", "Locks Binah to her five Degraded pages. The first negative status is ignored; Fairy and control pages gain enhanced S-rank pressure."),
    OutfitItem("blue_reverb_attire", "Blue Reverberation's Attire", "S", "Legendary", 0.36, 0.36, "Blue Reverberation", "Blue Reverberation identity is immune to Ranged-page damage and on-hit payloads, even in mixed gear. Each consecutively different page builds 1 Vibration (max 6); every third different page also restores 1 Light."),
    OutfitItem("purple_tear_coat", "Purple Tear's Coat", "S", "Mythic", 0.42, 0.42, "Stance Switching", "Offensive stance gains +2 clash/+15% damage; Defensive stance gains +12% Block/+10% Dodge. Stance swaps every four clashes and the Odachi restores Light on each swap."),
    OutfitItem("xiao_iron_lotus_ego", "Xiao's Iron Lotus E.G.O", "S", "Mythic", 0.40, 0.30, "Fervor / Pu Lao", "After E.G.O manifests, Burn pages inflict +2 Burn, gain +15% damage against burning targets, and every third Burn-page win restores 1 Light."),
    OutfitItem("yan_distorted_attire", "Distorted Yan's Attire", "S", "Legendary", 0.40, 0.30, "Prescript's Will", "Whenever the opponent repeats a page, gain +1 clash next clash; every second repeat restores 1 Light and every third stores +12% next-hit damage."),
    OutfitItem("olivier_hana_suit", "Olivier's Hana Suit", "S", "Legendary", 0.42, 0.30, "Four Trigrams", "Cycles a Trigram each clash. Formation pages gain stronger Trigram effects; Geon/Gon/Gam/Ri each support a different combat plan."),
    OutfitItem("harold_hana_suit", "Harold's Hana Suit", "S", "Very Rare", 0.40, 0.28, "Four Trigrams", "Cycles a Trigram each clash and strengthens Hana pages matching the current formation."),
    OutfitItem("hana_section3_suit", "Hana Section 3 Suit", "S", "Rare", 0.37, 0.26, "Four Trigrams", "Cycles Geon, Gon, Gam and Ri passively during battle."),
    OutfitItem("elena_bloodred_dress", "Elena's Blood-red Night Attire", "S", "Legendary", 0.34, 0.34, "Bloodfiend Regeneration", "Successful damaging hits heal 2% max HP; healing pages are 20% stronger. At 8+ enemy Bleed gain +2 clash."),
    OutfitItem("tanya_lheure_du_loup", "Tanya's L'heure du Loup Attire", "S", "Legendary", 0.40, 0.30, "Guts / Overspeed", "Below 50% HP gain +2 clash, +20% damage and +8% Dodge. Losing a clash grants +1 clash next clash rather than a defensive collapse."),
    OutfitItem("black_silence_suit", "Black Silence Suit", "S", "Mythic", 0.34, 0.38, "Perception Blocking Mask", "Different-page chains gain tempo; every fourth consecutive different page restores 1 Light and stores +25% damage. Furioso gains an additional 10% damage with the full set."),
)

# V20 Charge equipment identities.
WEAPONS = WEAPONS + (
    WeaponItem("rose_warp_blade", "Rosa's WARP Gloves", "B", "Legendary", 1.31, 5, "Quantum Routing", "Charge capacity 10 normally. At S rank the Legendary identity masters to 20 Charge and reserves all 20 for an empowered Rip Space. Charge generators of 3+ gain +1 Charge. Adds Rip Space.", "rip_space"),
    WeaponItem("sen_warp_spear", "Sen's WARP Spear", "B", "Very Rare", 1.25, 4, "Dimensional Sections", "Charge pages gain +8% damage. At 8+ Charge, Pierce pages gain +1 clash."),
    WeaponItem("lesti_warp_cleaver", "Lesti's WARP Cleaver", "B", "Very Rare", 1.25, 4, "Refraction", "Successful Dodge gains 1 Charge; Charge spenders gain +8% damage."),
    WeaponItem("nemo_cane_cannon", "Nemo's Patent Cannon", "A", "Legendary", 1.38, 6, "Energy Discharge", "Charge capacity 10 normally; at S rank capacity becomes 20 and auto-battle reserves 20 for the empowered Energy Beam. Emergency Resuscitation can still consume stored Charge as a lethal save. Adds Energy Beam.", "energy_beam"),
    WeaponItem("martina_cane_spear", "Martina's Contract Spear", "A", "Legendary", 1.38, 6, "Heavy-hearted Forte", "Charge capacity 10 normally; at S rank capacity becomes 20 and auto-battle reserves 20 for empowered Uncanny Strike. Clash wins with Charge pages gain +1 Charge. Adds Uncanny Strike.", "uncanny_strike"),
    WeaponItem("bada_cane_gauntlets", "Bada's Notary Gauntlets", "A", "Legendary", 1.39, 6, "Force Field", "Charge capacity 10 normally; at S rank capacity becomes 20 and auto-battle reserves 20 for empowered Devastating Thrash. Spending 4+ Charge gives 1 Protection and +5% next Block. Adds Devastating Thrash.", "devastating_thrash"),
    WeaponItem("myo_rabbit_blades", "Myo's Rabbit Blades", "S", "Legendary", 1.43, 7, "Rabbit Augmentation", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +1 clash on offensive pages and +8% damage. Adds Feral Knives.", "r_feral_knives"),
    WeaponItem("maxim_rhino_gauntlets", "Maxim's Rhino Gauntlets", "S", "Legendary", 1.43, 7, "Maximum Crash", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +6% Block; at 20 Charge gain +10% damage. Adds Ground Crash.", "r_ground_crash"),
    WeaponItem("rudolph_reindeer_blade", "Rudolph's Reindeer Blade", "S", "Legendary", 1.43, 7, "Reindeer Treatment", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +1 clash; losing a clash while above 11 Charge stores +10% next-hit damage. Adds Mind Crush.", "r_mind_crush"),
    WeaponItem(NIKOLAI_WEAPON_ID, "Nikolai's Command Saber", "S", "Mythic", 1.46, 7, "The Commander / Finishing Touch", "Rollable Mythic. Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +1 clash and +10% damage. Finishing Touch marks an enemy only after Nikolai lands 3 attacks on that same target; while marked, all direct page damage from any attacker is amplified by 25% against it. Adds Disposal.", "r_disposal"),
)
OUTFITS = OUTFITS + (
    OutfitItem("w_cleanup_suit", "W Corp Cleanup Suit", "B", "Rare", 0.26, 0.16, "WARP Stabilizer", "Charge capacity 10. At 6+ Charge gain +4% Block and +4% Dodge."),
    OutfitItem("rose_warp_suit", "Rosa's W Corp Suit", "B", "Legendary", 0.30, 0.19, "Refraction Harness", "At 8+ Charge gain +5% Dodge and reduce direct damage by 4%."),
    OutfitItem("sen_warp_suit", "Sen's W Corp Suit", "B", "Very Rare", 0.29, 0.16, "Section Stabilizer", "At 8+ Charge gain +5% Block."),
    OutfitItem("lesti_warp_suit", "Lesti's W Corp Suit", "B", "Very Rare", 0.25, 0.20, "Quick Refraction", "Successful Dodge gains 1 Charge, once per action."),
    OutfitItem("nemo_cane_suit", "Nemo's Cane Office Suit", "A", "Legendary", 0.38, 0.10, "Emergency Resuscitation Protocol", "At lethal damage, once per battle spend all Charge; each Charge restores 1.5% max HP, minimum 8%. At 6+ Charge gain +5% Block."),
    OutfitItem("martina_cane_suit", "Martina's Cane Office Suit", "A", "Legendary", 0.34, 0.14, "Charged Shield", "If Charge was gained this action, store +5% Block for the next clash. At 6+ Charge gain +4% direct-damage reduction."),
    OutfitItem("bada_cane_suit", "Bada's Cane Office Suit", "A", "Legendary", 0.36, 0.10, "Force Field", "Spending Charge grants a 2% Guard Shield per Charge spent, up to 12% per action."),
    OutfitItem("myo_rabbit_suit", "Myo's Rabbit Team Suit", "S", "Legendary", 0.34, 0.20, "Rabbit Procedure", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +5% Dodge and +5% critical chance."),
    OutfitItem("maxim_rhino_suit", "Maxim's Rhino Team Suit", "S", "Legendary", 0.44, 0.02, "Rhino Procedure", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +8% Block and 5% direct-damage reduction."),
    OutfitItem("rudolph_reindeer_suit", "Rudolph's Reindeer Team Suit", "S", "Legendary", 0.38, 0.12, "Reindeer Procedure", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +1 clash after losing a clash and +5% damage."),
    OutfitItem(NIKOLAI_OUTFIT_ID, "Nikolai's Commander Suit", "S", "Mythic", 0.40, 0.14, "The Commander", "Rollable Mythic. Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge, Nikolai gains +1 clash/+8% damage; in raids every living ally gains +5% next-hit damage each third round while she remains charged. Finishing Touch requires 3 landed attacks on one target."),
)

# V19 raid/Mythic equipment.
WEAPONS = WEAPONS + (
    WeaponItem(KAYSEY_WEAPON_ID, "White Towel", "S", "Mythic", 1.50, 8, "Crescendo", "Locks Kaysey's five-page identity deck. Hits/Evades build Elegance; at 30, Maestro is forced. Maestro starts the 30→0 Desperation sequence at 5 Desperation per action, grants +20% True Evade, and forces Envy only after the seven desperate steps. Kaysey mixes Bleed/Fragile pressure with strong Light recovery.", KAYSEY_MAESTRO_ID),
    WeaponItem(KAYSEY_DISTORTED_WEAPON_ID, "Distorted Memory Core", "S", "Mythic", 1.42, 6, "Broken Recollection", "Encounter-only Distorted Kaysey memory engine."),
    WeaponItem(REXINIU_WEAPON_ID, "Devastation Gunblade", "S", "Mythic", 1.43, 6, "North Capo Ballistics", "Starts with 2 Rhino Marks and extra ammunition. Dragging Force spends one Mark; spending the second loads a Ballistic Round and awakens Shin + Mang for the rest of battle. Shin grants defensive reinforcement, Mang improves critical/ranged pressure. Adds the exclusive Dragging Force page.", "rexiniu_dragging_force"),
)
OUTFITS = OUTFITS + (
    OutfitItem(KAYSEY_OUTFIT_ID, "Perfect Body", "S", "Mythic", 0.40, 0.40, "Impossible Crescendo", "With White Towel, half of total Evade becomes True Evade that remains valid against anti-Dodge pages. Desperate form adds +20 percentage points True Evade; Solve Minor Crisis — Desperate can temporarily push it higher, still capped at 70%."),
    OutfitItem(KAYSEY_DISTORTED_OUTFIT_ID, "Distorted Kaysey Shell", "S", "Mythic", 0.44, 0.18, "Memory Husk", "Encounter-only distortion shell built for a long group fight."),
    OutfitItem(REXINIU_OUTFIT_ID, "Rèxīniú North Capo 3rd Division Coat", "S", "Mythic", 0.42, 0.00, "Rhino Doctrine — Shin / Mang", "0% ordinary Evade and 50% Burn resistance. When Devastation Gunblade awakens Shin/Mang, the coat amplifies Shin to +8% Block / 8% direct-damage reduction and Mang to +8% critical chance / +15% ranged damage. Without the coat, the awakened weapon still grants smaller Shin/Mang bonuses."),
)

WEAPONS = WEAPONS + (
    WeaponItem(AMAMIYA_DEV_WEAPON_ID, "Tenkohime Fox-Fang Claws [DEV]", "S", "Mythic", 1.00, 0, "Training Bite", "Developer-only training weapon. Not rollable or unlockable; used only by Amanmiya no Chihaya Tenkohime. Bite is forced every scene."),
)
OUTFITS = OUTFITS + (
    OutfitItem(AMAMIYA_DEV_OUTFIT_ID, "Tenkohime Shrine Attire [DEV]", "S", "Mythic", 0.20, 0.10, "Fox Training Shell", "Developer-only cute fox shrine attire for the Amanmiya training dummy. It has no hidden player reward and cannot appear in gear rolls."),
)

WEAPONS_BY_ID = {item.weapon_id: item for item in WEAPONS}
OUTFITS_BY_ID = {item.outfit_id: item for item in OUTFITS}

RARITY_SORT_ORDER = {"Common": 0, "Rare": 1, "Very Rare": 2, "Legendary": 3, "Mythic": 4}

# These identity sets are loot-only. Admin grant commands still work, but normal and
# Unique Ticket rolls cannot produce them.
RAID_ONLY_WEAPON_IDS = frozenset({
    RED_MIST_WEAPON_ID, BLACK_SILENCE_WEAPON_ID, PURPLE_TEAR_WEAPON_ID, BINAH_WEAPON_ID,
    XIAO_WEAPON_ID, ZENA_WEAPON_ID, BARAL_WEAPON_ID, RITA_WEAPON_ID, GRANHIER_WEAPON_ID, KAYSEY_WEAPON_ID, KAYSEY_DISTORTED_WEAPON_ID,
})
RAID_ONLY_OUTFIT_IDS = frozenset({
    RED_MIST_OUTFIT_ID, BLACK_SILENCE_OUTFIT_ID, "purple_tear_coat", "arbiter_attire",
    "xiao_iron_lotus_ego", ZENA_OUTFIT_ID, BARAL_OUTFIT_ID, RITA_OUTFIT_ID, GRANHIER_OUTFIT_ID, KAYSEY_OUTFIT_ID, KAYSEY_DISTORTED_OUTFIT_ID,
})
DEV_ONLY_WEAPON_IDS = frozenset({AMAMIYA_DEV_WEAPON_ID})
DEV_ONLY_OUTFIT_IDS = frozenset({AMAMIYA_DEV_OUTFIT_ID})
NON_ROLLABLE_WEAPON_IDS = RAID_ONLY_WEAPON_IDS | DEV_ONLY_WEAPON_IDS
NON_ROLLABLE_OUTFIT_IDS = RAID_ONLY_OUTFIT_IDS | DEV_ONLY_OUTFIT_IDS

@dataclass(frozen=True)
class RaidBossSpec:
    key: str
    name: str
    weapon_id: str
    outfit_id: str
    deck: Tuple[str, ...]
    max_hp: int
    loot_weapon_id: str
    loot_outfit_id: str
    mass_signature_id: Optional[str] = None
    phase_two_ratio: Optional[float] = None
    phase_two_name: Optional[str] = None
    damage_scale: float = 1.0
    phase_two_filename: Optional[str] = None

@dataclass(frozen=True)
class RaidDefinition:
    key: str
    title: str
    announcement: str
    bosses: Tuple[RaidBossSpec, ...]
    intro_filename: Optional[str] = None

@dataclass(frozen=True)
class PvENPCSpec:
    key: str
    name: str
    rank: str
    weapon_id: str
    outfit_id: str
    deck: Tuple[str, ...]
    max_hp: int
    xp_reward: int
    pool_tickets: int
    unique_tickets: int = 0
    unlock_deck: bool = True
    training_dummy: bool = False


PVE_NPCS: Dict[str, PvENPCSpec] = {
    "amanmiya_training": PvENPCSpec("amanmiya_training", "Amanmiya no Chihaya Tenkohime — Training Dummy", "E", AMAMIYA_DEV_WEAPON_ID, AMAMIYA_DEV_OUTFIT_ID, (AMAMIYA_BITE_CARD_ID,), 100_000, 0, 0, 0, False, True),
    "finn": PvENPCSpec("finn", "Finn — Yun Office Rookie", "E", "office_baton", "threadbare_office_suit", FINN_GREY_DECK, 300, 450, 2),
    "olga": PvENPCSpec("olga", "Olga — Molar Office", "D", "molar_scrap_cleaver", "molar_office_jacket", ("daring_decision", "wait_up", "loosen_up", "scratch_that", "brawl"), 850, 850, 3),
    "sayo": PvENPCSpec("sayo", "Sayo — Kurokumo Clan", "C", "sayo_katana", "sayo_kurokumo_robe", ("sharpened_blade", "clean_up", "head_to_head", "mangle", "to_overcome_crisis"), 2_100, 1_450, 4),
    "rose": PvENPCSpec("rose", "Rosa — W Corp Cleanup Captain", "B", "rose_warp_blade", "rose_warp_suit", ("energy_cycle", "dimensional_rift", "rewind", "ripple", "leap"), 6_000, 2_500, 6),
    "kalo": PvENPCSpec("kalo", "Kalo — Thumb Sottocapo", "B", "kalo_sottocapo_rifle", "kalo_sottocapo_coat", ("reload", "le_regole", "shock_round", "bayonet_combat", "focus_fire"), 8_500, 3_100, 7),
    "boris": PvENPCSpec("boris", "Boris — Thumb Capo", "B", "boris_steel_knuckles", "boris_capo_coat", ("reload", "le_regole", "shock_round", "bayonet_combat", "tieshankao"), 10_500, 3_300, 7),
    "nemo": PvENPCSpec("nemo", "Nemo — Cane Office", "A", "nemo_cane_cannon", "nemo_cane_suit", ("energy_shield", "energy_conversion", "absorb_impact", "golden_opportunity", "ready_up"), 16_000, 4_200, 8, 1),
    "proselyte": PvENPCSpec("proselyte", "Index Proselyte", "A", "index_proselyte_blade", "index_proselyte_mantle", ("multislash", "somber_procuration", "execute", "binding_chains", "will_of_the_prescript"), 20_000, 4_600, 8),
    "esther": PvENPCSpec("esther", "Esther — Index Proxy", "A", "esther_proxy_blade", "esther_proxy_coat", ("multislash", "somber_procuration", "execute", "binding_chains", "will_of_the_prescript"), 28_000, 5_200, 9, 1),
    "myo": PvENPCSpec("myo", "Myo — Rabbit Team Captain", "S", "myo_rabbit_blades", "myo_rabbit_suit", ("r_graze_the_grass", "r_quick_suppression", "r_concentration", "r_bulky_impact", "r_rapid_gashes"), 46_000, 7_500, 12, 1),
}
PVE_ALIASES = {"rose":"rose","rosa":"rose","nemo":"nemo","myo":"myo","finn":"finn","olga":"olga","sayo":"sayo","warp":"rose","cane":"nemo","rabbit":"myo","kalo":"kalo","boris":"boris","thumb":"kalo","proselyte":"proselyte","index":"proselyte","esther":"esther","amanmiya":"amanmiya_training","amamiya":"amanmiya_training","dummy":"amanmiya_training","training":"amanmiya_training"}


RAID_DEFINITIONS: Dict[str, RaidDefinition] = {
    "head": RaidDefinition(
        "head", "TABOO OF THE HEAD — EXECUTION ORDER",
        "This server has broken a Taboo of the Head. **Zena, an Arbiter, and Baral, a Claw, have been dispatched to erase everyone present.** The Head grants five minutes before execution begins.",
        (
            RaidBossSpec("zena", "Zena — Arbiter", ZENA_WEAPON_ID, ZENA_OUTFIT_ID, ZENA_LOCKED_DECK, 360_000, ZENA_WEAPON_ID, ZENA_OUTFIT_ID, "zena_shockwave", damage_scale=0.80),
            RaidBossSpec("baral", "Baral — Claw", BARAL_WEAPON_ID, BARAL_OUTFIT_ID, BARAL_LOCKED_DECK, 360_000, BARAL_WEAPON_ID, BARAL_OUTFIT_ID, "baral_trisereum_cocktail", damage_scale=0.72),
        ),
        "zena_baral_intro.jpg",
    ),
    "red_mist": RaidDefinition(
        "red_mist", "THE RED MIST",
        "A red haze has swallowed the district. **The Red Mist has entered the area.** Anyone seeking Mimicry and the Red Mist's Coat has five minutes to assemble.",
        (RaidBossSpec("red_mist", "The Red Mist", RED_MIST_WEAPON_ID, RED_MIST_OUTFIT_ID, RED_MIST_LOCKED_DECK, 950_000, RED_MIST_WEAPON_ID, RED_MIST_OUTFIT_ID, None, 0.55, "Manifest E.G.O — The Red Mist"),),
        "red_mist_intro.png",
    ),
    "black_silence": RaidDefinition(
        "black_silence", "THE BLACK SILENCE",
        "The channel has gone quiet. **The Black Silence is here.** Nine Workshop weapons answer the gloves; Furioso waits at the end of the rotation.",
        (RaidBossSpec("black_silence", "The Black Silence", BLACK_SILENCE_WEAPON_ID, BLACK_SILENCE_OUTFIT_ID, BLACK_SILENCE_LOCKED_DECK, 1_250_000, BLACK_SILENCE_WEAPON_ID, BLACK_SILENCE_OUTFIT_ID),),
        "black_silence_intro.webp",
    ),
    "purple_tear": RaidDefinition(
        "purple_tear", "THE PURPLE TEAR",
        "Space folds across the district. **The Purple Tear has opened a path here.** Her stance will keep changing until either the raid party or the Tear is gone.",
        (RaidBossSpec("purple_tear", "The Purple Tear", PURPLE_TEAR_WEAPON_ID, "purple_tear_coat", PURPLE_TEAR_OFFENSIVE_DECK, 850_000, PURPLE_TEAR_WEAPON_ID, "purple_tear_coat"),),
        "purple_tear_intro.webp",
    ),
    "binah": RaidDefinition(
        "binah", "THE ARBITER — BINAH",
        "Fairies gather around black pillars. **An Arbiter has appeared.** Binah's degraded singularities will test every defence in the raid party.",
        (RaidBossSpec("binah", "Binah — Arbiter", BINAH_WEAPON_ID, "arbiter_attire", BINAH_LOCKED_DECK, 980_000, BINAH_WEAPON_ID, "arbiter_attire", "degraded_shockwave", damage_scale=1.08),),
        "binah_intro.jpg",
    ),
    "xiao": RaidDefinition(
        "xiao", "IRON LOTUS — XIAO",
        "The air is igniting. **Xiao has entered the battlefield.** If the fight lasts, the Iron Lotus will manifest and the raid will be buried in flame.",
        (RaidBossSpec("xiao", "Xiao — Iron Lotus", XIAO_WEAPON_ID, "xiao_iron_lotus_ego", XIAO_BASE_DECK, 850_000, XIAO_WEAPON_ID, "xiao_iron_lotus_ego", None, 0.55, "Manifest E.G.O — Iron Lotus"),),
        "xiao_intro.png",
    ),
    "silver_chain": RaidDefinition(
        "silver_chain", "SILVER CHAIN OF KING'S ROW — RITA",
        "Chains scrape across the street before the music cuts out. **Rita, the Silver Chain of King's Row, has arrived.** Small strike teams are safer here: when her E.G.O manifests, extra bodies become extra weapons for her.",
        (RaidBossSpec(
            "rita", "Rita — The Silver Chain", RITA_WEAPON_ID, RITA_OUTFIT_ID, RITA_RAID_BLEED_DECK,
            1_160_000, RITA_WEAPON_ID, RITA_OUTFIT_ID, None, 0.50, "Silver Chain E.G.O", 0.86, "rita_ego.png"
        ),),
        "silver_chain.webp",
    ),
    "granhier": RaidDefinition(
        "granhier", "AZURE DRAGON — GRANHIER",
        "Blue fire is spreading without consuming its fuel. **Granhier has descended into the district.** Her Burn is not a weakness; it is a furnace. If River appears, control your attack before the dragon gets a reason to stop holding back.",
        (RaidBossSpec(
            "granhier", "Granhier — Azure Dragon", GRANHIER_WEAPON_ID, GRANHIER_OUTFIT_ID, GRANHIER_LOCKED_DECK,
            800_000, GRANHIER_WEAPON_ID, GRANHIER_OUTFIT_ID, None, None, None, 0.66
        ),),
        "granhier.jpg",
    ),
    "distorted_kaysey": RaidDefinition(
        "distorted_kaysey", "DISTORTED KAYSEY",
        "A broken memory has started writing over the district. **Distorted Kaysey has manifested.** The first body is only the shell; if the party brings her to the edge, Desperate Kaysey will step into the fight and the real undistortion begins.",
        (RaidBossSpec(
            "distorted_kaysey", "Distorted Kaysey", KAYSEY_DISTORTED_WEAPON_ID, KAYSEY_DISTORTED_OUTFIT_ID, KAYSEY_DISTORTED_DECK,
            KAYSEY_DISTORTED_PHASE_ONE_HP, KAYSEY_WEAPON_ID, KAYSEY_OUTFIT_ID, "kaysey_memory_collapse", None, None, 0.72
        ),),
        "distorted_kaysey_intro.png",
    ),
}

RAID_ALIASES = {
    "head": "head", "zena": "head", "baral": "head", "zena and baral": "head",
    "red mist": "red_mist", "redmist": "red_mist", "kali": "red_mist",
    "black silence": "black_silence", "blacksilence": "black_silence", "roland": "black_silence",
    "purple tear": "purple_tear", "purpletear": "purple_tear",
    "binah": "binah", "xiao": "xiao",
    "rita": "silver_chain", "silver chain": "silver_chain", "silverchain": "silver_chain", "kings row": "silver_chain",
    "granhier": "granhier", "azure dragon": "granhier",
    "kaysey": "distorted_kaysey", "distorted kaysey": "distorted_kaysey", "distortion kaysey": "distorted_kaysey",
}

# Rank damage still follows the original V10 curve while HP is 2.5x the old durability.
# Shields separately use the old reference curve, so neither HP nor reserve outfits inflate barriers.
RANK_DAMAGE = {
    rank: (
        max(1, round(reference_hp * 0.07)),
        max(2, round(reference_hp * 0.15)),
    )
    for rank, reference_hp in RANK_DAMAGE_REFERENCE_HP.items()
}
RANK_CLASH_BONUS = {"E": 0, "D": 1, "C": 2, "B": 3, "A": 4, "S": 6}


@dataclass
class FighterState:
    member: discord.Member
    player: dict
    hp: int
    max_hp: int
    base_max_hp: int
    healable_hp_cap: int
    rank: str
    weapon: WeaponItem
    outfit: OutfitItem
    light: int = STARTING_LIGHT
    max_light: int = MAX_LIGHT
    light_regen: int = 1
    clash_wins: int = 0
    win_light_interval: int = 3
    win_light_bonus: int = 1
    hanafuda_discard_counter: int = 0
    mikazuki_discard_counter: int = 0
    abyssal_loss_counter: int = 0
    dong_hwan_dodge_counter: int = 0
    dong_hwan_pursuit: int = 0
    luvria_devour_counter: int = 0
    nullification_consumed: int = 0
    hexagrams: int = 0
    agna_thorns: int = 0
    raid_boss_key: Optional[str] = None
    raid_phase: int = 1
    raid_damage_scale: float = 1.0
    raid_hard_mode: bool = False
    # Recalculated from living party size every raid round; ignored in normal battles.
    raid_party_clash_bonus: int = 0
    raid_party_damage_bonus: float = 0.0
    raid_party_direct_reduction: float = 0.0
    # V18 Silver Chain / Azure Dragon encounter state.
    rita_ego: bool = False
    rita_manifest_added: bool = False
    rita_and_over_pending: bool = False
    rita_grabbed_target_id: Optional[int] = None
    # Up... and Rush Forward alternate like Ammy's two stance forms.
    # "up" is the opening state; using either special switches to the other.
    rita_next_special: str = "up"
    dice_locked_turns: int = 0
    raid_phase_started_round: int = -1
    azure_flame: int = 0
    granhier_river_appeared: bool = False
    granhier_river_dead: bool = False
    granhier_enraged_azure: bool = False
    # V18.2.4 Black Silence raid phase state.
    roland_soul_link: int = 0
    roland_remnants: int = 0
    roland_scream_pending: bool = False
    roland_memory_state: str = ""
    irina_discard_counter: int = 0
    miris_burn_wins: int = 0
    burn_boost_charges: int = 0
    lowell_distinct_counter: int = 0
    lowell_burn_power_charges: int = 0
    all_hands_discards: int = 0
    # V19 global Thumb ammunition.
    ammo_fragile: int = 0
    ammo_burn: int = 0
    last_spent_fragile_rounds: int = 0
    last_spent_burn_rounds: int = 0
    rhino_marks: int = 0
    ballistic_rounds: int = 0
    # Rèxīniú Dance bank: rounds remain visible to the ammo AI until the next ranged attack.
    dance_fragile_rounds: int = 0
    dance_burn_rounds: int = 0
    dance_primed: bool = False
    dance_payload_multiplier: float = 1.0
    last_spent_banked_fragile_rounds: int = 0
    last_spent_banked_burn_rounds: int = 0
    # V20 Charge state.
    charge: int = 0
    charge_gained_this_action: int = 0
    charge_spent_this_action: int = 0
    overcharge_penalty_turns: int = 0
    charge_spender_bonus_used: bool = False
    nikolai_marked_target_id: Optional[int] = None
    nikolai_mark_progress_target_id: Optional[int] = None
    nikolai_mark_hits: int = 0
    nikolai_finishing_touch_mark: bool = False
    nemo_resuscitation_used: bool = False
    # V19 Kaysey identity state.
    elegance: int = 0
    desperation: int = 0
    kaysey_desperate: bool = False
    kaysey_desperate_started_action: int = -1
    kaysey_true_evade_bonus: float = 0.0
    kaysey_last_dodge: bool = False
    kaysey_will_succeed_used: bool = False
    kaysey_will_succeed_pending: bool = False
    kaysey_transition_pending: bool = False
    kaysey_envy_finale_pending: bool = False
    # Rèxīniú awakens Shin/Mang after both Rhino Marks are spent. These are
    # separate from Ammy's stance flags so the identities never cross-activate.
    rexiniu_shin: bool = False
    rexiniu_mang: bool = False
    singleton: bool = False
    blade_unlocked: bool = False
    index_prescript_triggered: bool = False
    esther_torrent_triggered: bool = False
    esther_torrent_milestones: int = 0
    unique_cards_used: Set[str] = field(default_factory=set)
    # AI diversity memory. Counts how often each page ID was actually played this
    # battle so one high-value engine page cannot dominate every second clash.
    page_use_counts: Dict[str, int] = field(default_factory=dict)
    card_cooldowns: Dict[str, int] = field(default_factory=dict)
    discard_draw_used_this_clash: bool = False
    first_hit_reductions_used: int = 0
    dawn_kindling_used: bool = False
    protection: int = 0
    shield: int = 0
    burn: int = 0
    burn_tick_multiplier: float = 1.0
    bleed: int = 0
    bleed_tick_multiplier: float = 1.0
    fragile: int = 0
    endurance: int = 0
    endurance_turns: int = 0
    next_damage_bonus: float = 0.0
    next_block_bonus: float = 0.0
    next_clash_bonus: int = 0
    next_attack_penalty: float = 0.0
    temporary_damage_bonus: float = 0.0
    temporary_block_bonus: float = 0.0
    temporary_dodge_bonus: float = 0.0
    temporary_clash_bonus: int = 0
    discard_damage_bonus: float = 0.0
    discards_this_battle: int = 0
    draw_pile: List[str] = field(default_factory=list)
    discard_pile: List[str] = field(default_factory=list)
    exhausted_pages: List[str] = field(default_factory=list)
    hand: List[str] = field(default_factory=list)
    devoured_statuses: int = 0
    persistence_turns: int = 0
    persistence_used: bool = False
    next_ranged_damage_bonus: float = 0.0
    next_slash_clash_bonus: int = 0
    last_card_id: Optional[str] = None
    previous_card_id: Optional[str] = None
    distinct_card_chain: int = 0
    attacks_landed: int = 0
    first_hit_done: bool = False
    first_damage_taken: bool = False
    fresh_hand_after_clash: bool = False
    # V14 card lifecycle: played/discarded pages are staged until the clash ends.
    # This prevents a page from discarding itself, reshuffling immediately, and being
    # drawn again during its own effect (the Paid in Advance loop).
    active_card_id: Optional[str] = None
    active_card_destination: str = "discard"
    pending_discards: List[str] = field(default_factory=list)
    # Black Silence arsenal cycle.
    black_silence_used_pages: Set[str] = field(default_factory=set)
    black_silence_furioso_generated: bool = False
    mythic_save_used: bool = False
    rare_save_used: bool = False
    head_negation_used: bool = False
    status_guard_used: bool = False
    dot_guard_used: bool = False
    terminal_curiosity_used: bool = False
    main_character_triggered: bool = False
    actions_taken: int = 0
    successful_hits: int = 0
    prescript_clash: int = 0
    ammy_sheut_spirit: int = 0
    ammy_analysis: int = 0
    ammy_seen_opponent_pages: Set[str] = field(default_factory=set)
    ammy_next_stance: str = "defensive"
    ammy_shin: bool = False
    ammy_mang: bool = False
    ammy_mang_rings: int = 0
    fairy: int = 0
    red_mist_ego: bool = False
    red_mist_manifest_added: bool = False
    red_mist_horizontal_added: bool = False
    purple_tear_stance: str = "offensive"
    purple_tear_switches: int = 0
    purple_last_switch_action: int = -1
    xiao_ego: bool = False
    xiao_manifest_added: bool = False
    blue_vibration: int = 0
    blue_distinct_counter: int = 0
    grey_mediocracy: bool = False
    grey_shin: bool = False
    grey_mang_rings: int = 0
    yan_repeat_counter: int = 0
    yan_seen_opponent_pages: Set[str] = field(default_factory=set)
    hana_trigram_index: int = 0
    hana_last_cycle_action: int = -1
    persistent_hp_start: int = 0
    battle_start_hp: int = 0


@dataclass
class ClashOutcome:
    winner: Optional[FighterState]
    loser: Optional[FighterState]
    attacker_card: CombatCard
    defender_card: CombatCard
    attacker_roll: int
    defender_roll: int
    damage: int
    dodged: bool
    blocked_percent: float
    notes: List[str]


@dataclass
class BattleChallenge:
    guild_id: int
    channel_id: int
    challenger_id: int
    target_id: int
    mode: str
    created_at: float


class BattleChallengeView(discord.ui.View):
    def __init__(self, challenge: BattleChallenge):
        super().__init__(timeout=BATTLE_CHALLENGE_TIMEOUT)
        self.challenge = challenge
        self.message: Optional[discord.Message] = None
        self.resolved = False

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.challenge.target_id:
            await interaction.response.send_message(
                "Only the challenged member can answer this battle request.",
                ephemeral=True,
            )
            return False
        return True

    @discord.ui.button(label="Accept", style=discord.ButtonStyle.success, emoji="⚔️")
    async def accept(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        if self.resolved:
            return
        self.resolved = True
        
        for item in self.children:
            if hasattr(item, "disabled"):
                item.disabled = True
        await interaction.response.edit_message(
            content="Challenge accepted. Preparing the automatic battle…",
            view=self,
        )
        self.stop()
        asyncio.create_task(start_accepted_battle(interaction, self.challenge))

    @discord.ui.button(label="Decline", style=discord.ButtonStyle.danger, emoji="✖️")
    async def decline(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        if self.resolved:
            return
        self.resolved = True
        
        for item in self.children:
            if hasattr(item, "disabled"):
                item.disabled = True
        await interaction.response.edit_message(
            content="The challenge was declined.",
            view=self,
        )
        self.stop()
        clear_battle_reservations(self.challenge)

    async def on_timeout(self) -> None:
        if self.resolved:
            return
        self.resolved = True
        
        for item in self.children:
            if hasattr(item, "disabled"):
                item.disabled = True
        clear_battle_reservations(self.challenge)
        if self.message is not None:
            try:
                await self.message.edit(content="The battle challenge expired.", view=self)
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                pass


class DeckSlotSelect(discord.ui.Select):
    def __init__(self, owner_view: "CardSelectionView") -> None:
        self.owner_view = owner_view
        options = [
            discord.SelectOption(
                label=f"Deck Slot {slot}",
                value=str(slot),
                description=f"Replace the card equipped in slot {slot}.",
                default=slot == owner_view.selected_slot,
            )
            for slot in range(1, DECK_SIZE + 1)
        ]
        super().__init__(
            placeholder="1. Choose a deck slot",
            min_values=1,
            max_values=1,
            options=options,
            row=0,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        self.owner_view.selected_slot = int(self.values[0])
        self.owner_view.refresh_components()
        await interaction.response.edit_message(
            embed=self.owner_view.build_embed(),
            view=self.owner_view,
        )


class CardRankSelect(discord.ui.Select):
    def __init__(self, owner_view: "CardSelectionView") -> None:
        self.owner_view = owner_view
        options = [
            discord.SelectOption(
                label=f"{rank} Rank Cards",
                value=rank,
                description=f"Browse combat cards from {rank} Rank.",
                default=rank == owner_view.selected_rank,
            )
            for rank in owner_view.available_ranks
        ]
        super().__init__(
            placeholder="2. Choose a card rank",
            min_values=1,
            max_values=1,
            options=options,
            row=1,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        self.owner_view.selected_rank = self.values[0]
        self.owner_view.card_page = 0
        cards = self.owner_view.cards_for_selected_rank()
        self.owner_view.selected_card_id = cards[0].card_id if cards else None
        self.owner_view.refresh_components()
        await interaction.response.edit_message(
            embed=self.owner_view.build_embed(),
            view=self.owner_view,
        )


class CombatCardSelect(discord.ui.Select):
    def __init__(self, owner_view: "CardSelectionView") -> None:
        self.owner_view = owner_view
        page_cards = owner_view.cards_on_page()
        options = [
            discord.SelectOption(
                label=card.name[:100],
                value=card.card_id,
                description=(
                    f"{owner_view.display_card(card).cost} Light • "
                    f"{card_build_label(owner_view.display_card(card))} • "
                    f"{owner_view.display_card(card).passive_name}"
                )[:100],
                default=card.card_id == owner_view.selected_card_id,
            )
            for card in page_cards
        ]
        if not options:
            options = [
                discord.SelectOption(
                    label="No cards available",
                    value="none",
                    description="No selectable cards exist in this rank.",
                )
            ]
        super().__init__(
            placeholder="3. Choose a combat card",
            min_values=1,
            max_values=1,
            options=options,
            disabled=not page_cards,
            row=2,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        selected = self.values[0]
        if selected == "none":
            await interaction.response.defer()
            return
        self.owner_view.selected_card_id = selected
        self.owner_view.refresh_components()
        await interaction.response.edit_message(
            embed=self.owner_view.build_embed(),
            view=self.owner_view,
        )
        await self.owner_view.send_preview(interaction)


class CardSelectionView(discord.ui.View):
    """Interactive five-card deck builder used by !cards."""

    PAGE_SIZE = 25

    def __init__(
        self,
        member: discord.Member,
        player: dict,
        deck: List[str],
    ) -> None:
        super().__init__(timeout=180)
        self.member = member
        self.player = player
        self.deck = deck[:]
        self.message: Optional[discord.Message] = None
        self.selected_slot = 1
        self.available_ranks = [
            rank
            for rank in RANK_ORDER
            if rank_allows_card(str(player["rank"]), rank)
            and any(
                card.rank == rank and not card.weapon_only
                for card in COMBAT_CARDS
            )
        ]
        if not self.available_ranks:
            self.available_ranks = ["E"]
        self.selected_rank = self.available_ranks[-1]
        self.card_page = 0
        rank_cards = self.cards_for_selected_rank()
        self.selected_card_id: Optional[str] = (
            rank_cards[0].card_id if rank_cards else None
        )
        self.refresh_components()

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.member.id:
            await interaction.response.send_message(
                "This deck selection belongs to someone else. Use `!cards` to open your own.",
                ephemeral=True,
            )
            return False
        return True

    def display_card(self, card: CombatCard) -> CombatCard:
        return card_for_player_preview(card, self.player)

    def cards_for_selected_rank(self) -> List[CombatCard]:
        return sorted(
            [
                card
                for card in COMBAT_CARDS
                if card.rank == self.selected_rank
                and not card.weapon_only
                and rank_allows_card(str(self.player["rank"]), card.rank)
            ],
            key=lambda card: (card.cost, card.name.lower()),
        )

    def page_count(self) -> int:
        total = len(self.cards_for_selected_rank())
        return max(1, math.ceil(total / self.PAGE_SIZE))

    def cards_on_page(self) -> List[CombatCard]:
        cards = self.cards_for_selected_rank()
        start = self.card_page * self.PAGE_SIZE
        return cards[start : start + self.PAGE_SIZE]

    def refresh_components(self) -> None:
        self.clear_items()
        self.add_item(DeckSlotSelect(self))
        self.add_item(CardRankSelect(self))
        self.add_item(CombatCardSelect(self))

        previous_button = discord.ui.Button(
            label="Previous",
            style=discord.ButtonStyle.secondary,
            emoji="⬅️",
            disabled=self.card_page <= 0,
            row=3,
        )
        previous_button.callback = self.previous_page
        self.add_item(previous_button)

        next_button = discord.ui.Button(
            label="Next",
            style=discord.ButtonStyle.secondary,
            emoji="➡️",
            disabled=self.card_page >= self.page_count() - 1,
            row=3,
        )
        next_button.callback = self.next_page
        self.add_item(next_button)

        equip_button = discord.ui.Button(
            label="Equip Selected Card" if not player_has_locked_deck(self.player) else "Signature Deck Locked",
            style=discord.ButtonStyle.success,
            emoji="✅" if not player_has_locked_deck(self.player) else "🔒",
            disabled=self.selected_card_id is None or player_has_locked_deck(self.player),
            row=3,
        )
        equip_button.callback = self.equip_selected
        self.add_item(equip_button)

        done_button = discord.ui.Button(
            label="Done",
            style=discord.ButtonStyle.danger,
            emoji="✖️",
            row=3,
        )
        done_button.callback = self.close_view
        self.add_item(done_button)

    def build_embed(self, notice: Optional[str] = None) -> discord.Embed:
        deck_lines = []
        for slot, card_id in enumerate(self.deck, start=1):
            card = CARDS_BY_ID[card_id]
            shown = self.display_card(card)
            marker = "➡️" if slot == self.selected_slot else "•"
            improved = " 𓂀" if shown is not card else ""
            deck_lines.append(
                f"{marker} `{slot}` **{shown.name}**{improved} — {shown.cost} Light | {card_build_label(shown)} | {shown.passive_name}"
            )

        selected = (
            CARDS_BY_ID.get(self.selected_card_id)
            if self.selected_card_id is not None
            else None
        )
        if player_has_locked_deck(self.player):
            intro = (
                "🔒 **Your current signature weapon uses a locked battle deck.** You can still browse pages here, "
                "but equip another non-locked weapon before editing your saved five-card deck.\n\n"
            )
        else:
            intro = (
                "Use the dropdowns in order: choose a slot, choose a rank, then choose a card. "
                "The **Equip Selected Card** button saves the change permanently.\n\n"
            )
        description = intro + "\n".join(deck_lines)
        if selected is not None:
            shown = self.display_card(selected)
            improvement_note = "\n𓂀 **Improvement active:** this is the Ammy-set version shown exactly as it will enter combat." if shown is not selected else ""
            description += (
                f"\n\n**Selected:** {shown.name} — {shown.cost} Light\n"
                f"**{shown.passive_name}:** {shown.passive_description}"
                f"{improvement_note}"
            )
        if notice:
            description += f"\n\n{notice}"

        embed = discord.Embed(
            title=f"{self.member.display_name}'s Card Selection",
            description=description,
            colour=discord.Colour.dark_teal(),
        )
        embed.set_footer(
            text=(
                f"Rank {self.player['rank']} • Browsing {self.selected_rank} cards • "
                f"Page {self.card_page + 1}/{self.page_count()} • Max {MAX_CARD_COPIES} copies"
            )
        )
        return embed

    async def send_preview(self, interaction: discord.Interaction) -> None:
        card = CARDS_BY_ID.get(self.selected_card_id or "")
        if card is None:
            return
        shown = self.display_card(card)
        embed = discord.Embed(
            title=f"{shown.name} — {shown.rank} Rank" + (" — 𓂀 IMPROVED" if shown is not card else ""),
            description=(
                f"**Cost:** {shown.cost} Light\n"
                f"**Clash:** +{shown.clash_bonus}\n"
                f"**Damage:** {shown.damage_multiplier:.0%}\n"
                f"**Block:** {shown.block_percent:.0%}\n"
                f"**Dodge:** {shown.dodge_percent:.0%}\n\n"
                f"**{shown.passive_name}**\n{shown.passive_description}"
            ),
            colour=discord.Colour.orange(),
        )
        art = card_art_path(shown)
        if art.exists():
            attachment_name = f"preview_{self.member.id}_{art.name}"
            file = discord.File(art, filename=attachment_name)
            embed.set_image(url=f"attachment://{attachment_name}")
            await interaction.followup.send(
                embed=embed,
                file=file,
                ephemeral=True,
            )
        else:
            await interaction.followup.send(embed=embed, ephemeral=True)

    async def previous_page(self, interaction: discord.Interaction) -> None:
        self.card_page = max(0, self.card_page - 1)
        cards = self.cards_on_page()
        self.selected_card_id = cards[0].card_id if cards else None
        self.refresh_components()
        await interaction.response.edit_message(
            embed=self.build_embed(),
            view=self,
        )

    async def next_page(self, interaction: discord.Interaction) -> None:
        self.card_page = min(self.page_count() - 1, self.card_page + 1)
        cards = self.cards_on_page()
        self.selected_card_id = cards[0].card_id if cards else None
        self.refresh_components()
        await interaction.response.edit_message(
            embed=self.build_embed(),
            view=self,
        )

    async def equip_selected(self, interaction: discord.Interaction) -> None:
        card = CARDS_BY_ID.get(self.selected_card_id or "")
        if card is None:
            await interaction.response.send_message(
                "Choose a card first.", ephemeral=True
            )
            return
        success, message = await replace_deck_card(
            self.member,
            self.selected_slot,
            card,
        )
        if success:
            self.deck = await get_deck(self.member)
        self.refresh_components()
        prefix = "✅" if success else "⚠️"
        await interaction.response.edit_message(
            embed=self.build_embed(f"{prefix} {message}"),
            view=self,
        )

    async def close_view(self, interaction: discord.Interaction) -> None:
        for item in self.children:
            item.disabled = True
        await interaction.response.edit_message(
            embed=self.build_embed("✅ Deck selection closed."),
            view=self,
        )
        self.stop()

    async def on_timeout(self) -> None:
        for item in self.children:
            item.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(
                    embed=self.build_embed("⌛ Deck selection expired. Use `!cards` again."),
                    view=self,
                )
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                pass



@dataclass
class CurfewState:
    phase: str = "off"  # off, warning, active
    deaths: int = 0
    muted_members: Set[int] = field(default_factory=set)
    countdown_task: Optional[asyncio.Task] = None


@dataclass
class DamageResult:
    old_hp: int
    new_hp: int
    max_hp: int
    rank: str
    knocked_out: bool
    already_knocked_out: bool = False
    revive_at: Optional[float] = None


curfew_states: Dict[int, CurfewState] = {}
health_revival_tasks: Dict[Tuple[int, int], asyncio.Task] = {}
serum_w_active_guilds: Set[int] = set()
active_battle_users: Set[Tuple[int, int]] = set()
pending_battle_users: Set[Tuple[int, int]] = set()
active_battle_guilds: Set[int] = set()
active_raid: Optional["RaidLobby"] = None
raid_scheduler_task: Optional[asyncio.Task] = None
database_lock = asyncio.Lock()

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(
    command_prefix=PREFIX,
    intents=intents,
    case_insensitive=True,
    help_command=None,
)


def open_database() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS players (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            rank TEXT NOT NULL,
            max_hp INTEGER NOT NULL,
            hp INTEGER NOT NULL,
            trait_name TEXT NOT NULL,
            trait_description TEXT NOT NULL,
            trait_tier TEXT,
            passive_name TEXT,
            passive_description TEXT,
            knocked_out_until REAL,
            reroll_credits INTEGER NOT NULL DEFAULT 0,
            unique_tickets INTEGER NOT NULL DEFAULT 0,
            gear_name TEXT NOT NULL DEFAULT 'Empty',
            gear_effect TEXT NOT NULL DEFAULT 'No gear equipped.',
            weapon_id TEXT NOT NULL DEFAULT 'office_baton',
            outfit_id TEXT NOT NULL DEFAULT 'threadbare_office_suit',
            PRIMARY KEY (guild_id, user_id)
        )
        """
    )

    existing_columns = {
        row["name"] for row in connection.execute("PRAGMA table_info(players)")
    }
    migrations = {
        "trait_tier": "ALTER TABLE players ADD COLUMN trait_tier TEXT",
        "passive_name": "ALTER TABLE players ADD COLUMN passive_name TEXT",
        "passive_description": (
            "ALTER TABLE players ADD COLUMN passive_description TEXT"
        ),
        "reroll_credits": (
            "ALTER TABLE players ADD COLUMN reroll_credits INTEGER NOT NULL DEFAULT 0"
        ),
        "unique_tickets": (
            "ALTER TABLE players ADD COLUMN unique_tickets INTEGER NOT NULL DEFAULT 0"
        ),
        "gear_name": (
            "ALTER TABLE players ADD COLUMN gear_name TEXT NOT NULL DEFAULT 'Empty'"
        ),
        "gear_effect": (
            "ALTER TABLE players ADD COLUMN gear_effect TEXT NOT NULL DEFAULT 'No gear equipped.'"
        ),
        "weapon_id": (
            "ALTER TABLE players ADD COLUMN weapon_id TEXT NOT NULL DEFAULT 'office_baton'"
        ),
        "outfit_id": (
            "ALTER TABLE players ADD COLUMN outfit_id TEXT NOT NULL DEFAULT 'threadbare_office_suit'"
        ),
    }
    for column_name, statement in migrations.items():
        if column_name not in existing_columns:
            connection.execute(statement)

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS decks (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            slot INTEGER NOT NULL,
            card_id TEXT NOT NULL,
            PRIMARY KEY (guild_id, user_id, slot)
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS gear_inventory (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            item_type TEXT NOT NULL,
            item_id TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            obtained_at REAL NOT NULL DEFAULT 0,
            PRIMARY KEY (guild_id, user_id, item_type, item_id)
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS trait_inventory (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            trait_name TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            obtained_at REAL NOT NULL DEFAULT 0,
            PRIMARY KEY (guild_id, user_id, trait_name)
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS build_presets (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            preset_slot INTEGER NOT NULL,
            name TEXT NOT NULL DEFAULT '',
            weapon_id TEXT NOT NULL,
            outfit_id TEXT NOT NULL,
            trait_name TEXT NOT NULL,
            cards_json TEXT NOT NULL,
            saved_at REAL NOT NULL DEFAULT 0,
            PRIMARY KEY (guild_id, user_id, preset_slot)
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS pve_unlocks (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            npc_key TEXT NOT NULL,
            wins INTEGER NOT NULL DEFAULT 0,
            unlocked_at REAL NOT NULL DEFAULT 0,
            PRIMARY KEY (guild_id, user_id, npc_key)
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS arena_xp (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            net_xp INTEGER NOT NULL DEFAULT 0,
            xp_earned INTEGER NOT NULL DEFAULT 0,
            xp_lost INTEGER NOT NULL DEFAULT 0,
            wins INTEGER NOT NULL DEFAULT 0,
            losses INTEGER NOT NULL DEFAULT 0,
            draws INTEGER NOT NULL DEFAULT 0,
            spars INTEGER NOT NULL DEFAULT 0,
            battles INTEGER NOT NULL DEFAULT 0,
            deathmatches INTEGER NOT NULL DEFAULT 0,
            pending_juniper_delta INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (guild_id, user_id)
        )
        """
    )

    connection.commit()
    return connection



DB = open_database()


def curfew_state_for(guild_id: int) -> CurfewState:
    return curfew_states.setdefault(guild_id, CurfewState())


def can_control_curfew(member: discord.Member) -> bool:
    return (
        member.id == DASCAT_USER_ID
        or member.guild_permissions.manage_guild
        or member.guild_permissions.administrator
    )


def can_manage_health(member: discord.Member) -> bool:
    return can_control_curfew(member)


def can_use_admin_give(member: discord.Member) -> bool:
    return member.id == DASCAT_USER_ID or member.guild_permissions.administrator


def rank_from_member(member: discord.Member) -> str:
    """Read the highest E/D/C/B/A/S rank from the member's Discord roles."""
    found_ranks: Set[str] = set()

    for role in member.roles:
        name = role.name.strip().lower()
        compact = re.sub(r"[^a-z0-9]", "", name)

        # Supports names such as: E Rank, Rank E, E-Rank, Grade E, or simply E.
        if compact in {"e", "d", "c", "b", "a", "s"}:
            found_ranks.add(compact.upper())
            continue

        matches = re.findall(
            r"(?:rank|grade)\s*[-:|]?\s*([edcbas])\b|"
            r"\b([edcbas])\s*[-:|]?\s*(?:rank|grade)",
            name,
            flags=re.IGNORECASE,
        )
        for left, right in matches:
            found_ranks.add((left or right).upper())

    for rank in reversed(RANK_ORDER):
        if rank in found_ranks:
            return rank

    return "E"



def rank_index(rank: str) -> int:
    try:
        return RANK_ORDER.index(rank)
    except ValueError:
        return 0


def rank_allows_card(member_rank: str, card_rank: str) -> bool:
    return rank_index(member_rank) >= rank_index(card_rank)


def normalise_card_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def find_card(value: str) -> Optional[CombatCard]:
    key = normalise_card_name(value)
    if key in CARDS_BY_ID:
        return CARDS_BY_ID[key]
    return CARDS_BY_NORMALISED_NAME.get(key)


def _ensure_deck_locked(guild_id: int, user_id: int) -> List[str]:
    rows = DB.execute(
        """
        SELECT slot, card_id FROM decks
        WHERE guild_id = ? AND user_id = ?
        ORDER BY slot ASC
        """,
        (guild_id, user_id),
    ).fetchall()

    # V4 used 12 equipped cards. V4.1 keeps only the first five valid cards,
    # so existing users retain as much of their chosen deck as possible.
    equipped: List[str] = []
    for row in rows:
        card_id = str(row["card_id"])
        if card_id not in CARDS_BY_ID or CARDS_BY_ID[card_id].weapon_only:
            continue
        if equipped.count(card_id) >= MAX_CARD_COPIES:
            continue
        equipped.append(card_id)
        if len(equipped) == DECK_SIZE:
            break

    # New or incomplete decks are filled from the balanced E-rank starter deck.
    for card_id in DEFAULT_E_DECK:
        if len(equipped) == DECK_SIZE:
            break
        if equipped.count(card_id) < MAX_CARD_COPIES:
            equipped.append(card_id)

    # This is only a final safety fallback if the starter deck is edited later.
    for card in COMBAT_CARDS:
        if len(equipped) == DECK_SIZE:
            break
        if card.weapon_only:
            continue
        if equipped.count(card.card_id) < MAX_CARD_COPIES:
            equipped.append(card.card_id)

    slots_are_current = (
        len(rows) == DECK_SIZE
        and [int(row["slot"]) for row in rows] == list(range(1, DECK_SIZE + 1))
        and [str(row["card_id"]) for row in rows] == equipped
    )
    if slots_are_current:
        return equipped

    DB.execute(
        "DELETE FROM decks WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    )
    for slot, card_id in enumerate(equipped, start=1):
        DB.execute(
            "INSERT INTO decks (guild_id, user_id, slot, card_id) VALUES (?, ?, ?, ?)",
            (guild_id, user_id, slot, card_id),
        )
    DB.commit()
    return equipped


async def get_deck(member: discord.Member) -> List[str]:
    async with database_lock:
        _ensure_player_locked(member)
        return _ensure_deck_locked(member.guild.id, member.id)


async def save_build_preset(member: discord.Member, slot: int, name: str = "") -> Tuple[bool, str]:
    if slot < 1 or slot > MAX_BUILD_PRESETS:
        return False, f"Preset slot must be between 1 and {MAX_BUILD_PRESETS}."
    async with database_lock:
        row = _ensure_player_locked(member)
        cards = _ensure_deck_locked(member.guild.id, member.id)
        label = (name.strip() or f"Preset {slot}")[:60]
        DB.execute(
            """INSERT INTO build_presets
               (guild_id,user_id,preset_slot,name,weapon_id,outfit_id,trait_name,cards_json,saved_at)
               VALUES (?,?,?,?,?,?,?,?,?)
               ON CONFLICT(guild_id,user_id,preset_slot) DO UPDATE SET
                 name=excluded.name, weapon_id=excluded.weapon_id, outfit_id=excluded.outfit_id,
                 trait_name=excluded.trait_name, cards_json=excluded.cards_json, saved_at=excluded.saved_at""",
            (member.guild.id, member.id, slot, label, str(row["weapon_id"]), str(row["outfit_id"]),
             str(row["trait_name"]), json.dumps(cards), time.time()),
        )
        DB.commit()
    return True, f"Saved **{label}** to preset **{slot}**."


async def list_build_presets(member: discord.Member) -> List[dict]:
    async with database_lock:
        _ensure_player_locked(member)
        rows = DB.execute(
            "SELECT preset_slot,name,weapon_id,outfit_id,trait_name,cards_json,saved_at FROM build_presets WHERE guild_id=? AND user_id=? ORDER BY preset_slot",
            (member.guild.id, member.id),
        ).fetchall()
        return [dict(row) for row in rows]


async def delete_build_preset(member: discord.Member, slot: int) -> Tuple[bool, str]:
    if slot < 1 or slot > MAX_BUILD_PRESETS:
        return False, f"Preset slot must be between 1 and {MAX_BUILD_PRESETS}."
    async with database_lock:
        cur = DB.execute("DELETE FROM build_presets WHERE guild_id=? AND user_id=? AND preset_slot=?", (member.guild.id, member.id, slot))
        DB.commit()
    if cur.rowcount <= 0:
        return False, f"Preset **{slot}** is empty."
    return True, f"Deleted preset **{slot}**."


async def load_build_preset(member: discord.Member, slot: int) -> Tuple[bool, str]:
    if slot < 1 or slot > MAX_BUILD_PRESETS:
        return False, f"Preset slot must be between 1 and {MAX_BUILD_PRESETS}."
    async with database_lock:
        row = _ensure_player_locked(member)
        _ensure_equipped_inventory_locked(row)
        _ensure_trait_inventory_locked(row)
        saved = DB.execute("SELECT * FROM build_presets WHERE guild_id=? AND user_id=? AND preset_slot=?", (member.guild.id, member.id, slot)).fetchone()
        if saved is None:
            return False, f"Preset **{slot}** is empty."
        weapon_id, outfit_id, trait_name = str(saved["weapon_id"]), str(saved["outfit_id"]), str(saved["trait_name"])
        if weapon_id not in WEAPONS_BY_ID or outfit_id not in OUTFITS_BY_ID or trait_name not in TRAITS_BY_NAME:
            return False, "That preset contains an item or trait no longer recognised by this bot version."
        for item_type, item_id in (("weapon", weapon_id), ("outfit", outfit_id)):
            owned = DB.execute("SELECT quantity FROM gear_inventory WHERE guild_id=? AND user_id=? AND item_type=? AND item_id=?", (member.guild.id, member.id, item_type, item_id)).fetchone()
            if owned is None or int(owned["quantity"] or 0) <= 0:
                return False, f"You no longer own the saved {item_type}: **{item_id}**."
        owned_trait = DB.execute("SELECT quantity FROM trait_inventory WHERE guild_id=? AND user_id=? AND trait_name=?", (member.guild.id, member.id, trait_name)).fetchone()
        if owned_trait is None or int(owned_trait["quantity"] or 0) <= 0:
            return False, f"You no longer own the saved trait: **{trait_name}**."
        try:
            cards = list(json.loads(str(saved["cards_json"])))
        except (TypeError, ValueError, json.JSONDecodeError):
            return False, "That preset's saved deck is corrupted."
        if len(cards) != DECK_SIZE or any(cid not in CARDS_BY_ID or CARDS_BY_ID[cid].weapon_only for cid in cards):
            return False, "That preset contains an invalid normal deck."
        if any(cards.count(cid) > MAX_CARD_COPIES for cid in set(cards)):
            return False, "That preset violates the current card-copy limit."
        current_rank = str(row["rank"])
        if any(not rank_allows_card(current_rank, CARDS_BY_ID[cid].rank) for cid in cards):
            return False, f"That preset contains a page above your current {current_rank} Rank."
        trait = TRAITS_BY_NAME[trait_name]
        DB.execute(
            """UPDATE players SET weapon_id=?,outfit_id=?,trait_name=?,trait_description=?,trait_tier=?,passive_name=?,passive_description=?
               WHERE guild_id=? AND user_id=?""",
            (weapon_id,outfit_id,trait.name,trait.description,trait.tier,trait.passive_name,trait.passive_description,member.guild.id,member.id),
        )
        DB.execute("DELETE FROM decks WHERE guild_id=? AND user_id=?", (member.guild.id, member.id))
        for idx, card_id in enumerate(cards, 1):
            DB.execute("INSERT INTO decks (guild_id,user_id,slot,card_id) VALUES (?,?,?,?)", (member.guild.id, member.id, idx, card_id))
        DB.commit()
        label = str(saved["name"])
    return True, f"Loaded preset **{slot} — {label}**: weapon, outfit, trait and saved five-card deck restored."


def locked_deck_for_player(player: dict, stored_deck: List[str], stance: str = "offensive") -> List[str]:
    wid = str(player_value(player, "weapon_id", "") or "")
    if wid == RED_MIST_WEAPON_ID:
        return list(RED_MIST_LOCKED_DECK)
    if wid == BINAH_WEAPON_ID:
        return list(BINAH_LOCKED_DECK)
    if wid == BLACK_SILENCE_WEAPON_ID:
        return list(BLACK_SILENCE_LOCKED_DECK)
    if wid == AGNA_WEAPON_ID:
        return list(AGNA_LOCKED_DECK)
    if wid == ZENA_WEAPON_ID:
        return list(ZENA_LOCKED_DECK)
    if wid == BARAL_WEAPON_ID:
        return list(BARAL_LOCKED_DECK)
    if wid == GRANHIER_WEAPON_ID:
        return list(GRANHIER_LOCKED_DECK)
    if wid == KAYSEY_WEAPON_ID:
        return list(KAYSEY_DESPERATE_DECK if bool(player_value(player, "kaysey_desperate", False)) else KAYSEY_NORMAL_DECK)
    if wid == PURPLE_TEAR_WEAPON_ID:
        return list(PURPLE_TEAR_DEFENSIVE_DECK if stance == "defensive" else PURPLE_TEAR_OFFENSIVE_DECK)
    return list(stored_deck)


def player_has_locked_deck(player: dict) -> bool:
    return str(player_value(player, "weapon_id", "") or "") in {
        RED_MIST_WEAPON_ID, BINAH_WEAPON_ID, PURPLE_TEAR_WEAPON_ID,
        BLACK_SILENCE_WEAPON_ID, AGNA_WEAPON_ID, ZENA_WEAPON_ID, BARAL_WEAPON_ID,
        GRANHIER_WEAPON_ID, KAYSEY_WEAPON_ID,
    }


def hana_build_active(fighter: FighterState) -> bool:
    return (
        fighter.weapon.weapon_id in {"olivier_hana_gloves", "harold_hana_spear", "hana_section3_blade", AGNA_WEAPON_ID}
        or fighter.outfit.outfit_id in {"olivier_hana_suit", "harold_hana_suit", "hana_section3_suit"}
    )


def agna_build_active(fighter: FighterState) -> bool:
    # Hexagrams, improved Hana pages, Trigram cycling, Thorns and Hollow Point all
    # belong to the weapon identity. The outfit is armour only.
    return fighter.weapon.weapon_id == AGNA_WEAPON_ID


INDEX_WEAPON_IDS = frozenset({
    "index_proselyte_blade", "hubert_proxy_gauntlets", "esther_proxy_blade",
})
INDEX_OUTFIT_IDS = frozenset({
    "index_proselyte_mantle", "hubert_proxy_coat", "esther_proxy_coat",
})
INDEX_PROXY_WEAPON_IDS = frozenset({"hubert_proxy_gauntlets", "esther_proxy_blade"})
INDEX_PROXY_OUTFIT_IDS = frozenset({"hubert_proxy_coat", "esther_proxy_coat"})


def index_build_active(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id in INDEX_WEAPON_IDS or fighter.outfit.outfit_id in INDEX_OUTFIT_IDS


def index_proxy_build_active(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id in INDEX_PROXY_WEAPON_IDS or fighter.outfit.outfit_id in INDEX_PROXY_OUTFIT_IDS


def rita_build_active(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id == RITA_WEAPON_ID or fighter.outfit.outfit_id == RITA_OUTFIT_ID


def rita_full_build(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id == RITA_WEAPON_ID and fighter.outfit.outfit_id == RITA_OUTFIT_ID


def add_rita_self_bleed(fighter: FighterState, amount: int, notes: List[str], source: str) -> int:
    """Rita can deliberately carry more Bleed than the ordinary status cap.

    This is identity fuel for the 18/24-Bleed special thresholds. It does not make other
    Bleed builds inherit a 40-stack global cap.
    """
    if amount <= 0:
        return 0
    old = fighter.bleed
    fighter.bleed = min(RITA_SELF_BLEED_CAP, fighter.bleed + int(amount))
    gained = fighter.bleed - old
    if gained > 0:
        notes.append(f"⛓️ **{source}:** Rita gained **{gained} self-Bleed** ({fighter.bleed}/{RITA_SELF_BLEED_CAP}).")
    return gained


def _remove_card_from_fighter_zones(fighter: FighterState, card_id: str) -> None:
    """Remove generated identity pages from every non-active card zone."""
    for pile in (fighter.hand, fighter.draw_pile, fighter.discard_pile, fighter.exhausted_pages, fighter.pending_discards):
        while card_id in pile:
            pile.remove(card_id)


def clear_rita_and_over(fighter: FighterState, *, keep_target: bool = False) -> None:
    """Clear a stale grab/follow-up so And Over! can never repeat without a fresh Up....

    Raid resolution may temporarily keep the grabbed target id long enough to make that
    one raider skip the Mass Attack clash; the id is cleared immediately afterwards.
    """
    fighter.rita_and_over_pending = False
    if not keep_target:
        fighter.rita_grabbed_target_id = None
    _remove_card_from_fighter_zones(fighter, RITA_AND_OVER_ID)


def switch_rita_special(fighter: FighterState, next_special: str, notes: Optional[List[str]] = None) -> None:
    """Alternate Up... <-> Rush Forward and shuffle the new form back into the deck.

    The previous form is purged from all inactive zones. The newly active form is put
    into the draw pile rather than directly into hand, matching the alternating rhythm
    used by Ammy's stance page while preserving Rita's 18/24 self-Bleed requirements.
    """
    next_special = "rush" if next_special == "rush" else "up"
    fighter.rita_next_special = next_special
    for cid in (RITA_UP_ID, RITA_RUSH_FORWARD_ID):
        _remove_card_from_fighter_zones(fighter, cid)
    next_id = RITA_RUSH_FORWARD_ID if next_special == "rush" else RITA_UP_ID
    if fighter.active_card_id != next_id and next_id not in fighter.draw_pile:
        fighter.draw_pile.append(next_id)
        random.shuffle(fighter.draw_pile)
    if notes is not None:
        label = "Rush Forward" if next_special == "rush" else "Up..."
        notes.append(f"⛓️ **Silver Chain Rotation:** {label} was shuffled back into Rita's deck; the other special is locked until it is used.")


def granhier_build_active(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id == GRANHIER_WEAPON_ID



def granhier_full_build(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id == GRANHIER_WEAPON_ID and fighter.outfit.outfit_id == GRANHIER_OUTFIT_ID


def agna_true_armour_percent(fighter: FighterState) -> float:
    if not agna_build_active(fighter) or fighter.hexagrams <= 0:
        return 0.0
    return min(AGNA_TRUE_ARMOUR_CAP, fighter.hexagrams * AGNA_TRUE_ARMOUR_PER_HEXAGRAM)


def agna_convert_block_to_true_armour(fighter: FighterState, ordinary_block: float) -> float:
    """Convert part of Agna's pierceable Block into universal True Armour without double dipping."""
    true_armour = agna_true_armour_percent(fighter)
    ordinary_block = max(0.0, min(0.80, ordinary_block))
    if true_armour <= 0.0:
        return ordinary_block
    if ordinary_block <= true_armour:
        return 0.0
    return max(0.0, min(0.80, (ordinary_block - true_armour) / max(0.01, 1.0 - true_armour)))


def gain_hexagrams(fighter: FighterState, amount: int, notes: List[str], source: str) -> int:
    if not agna_build_active(fighter) or amount <= 0:
        return 0
    old = fighter.hexagrams
    fighter.hexagrams = min(AGNA_MAX_HEXAGRAMS, fighter.hexagrams + amount)
    gained = fighter.hexagrams - old
    if gained:
        notes.append(f"{AGNA_HEXAGRAM_ICON} **{source}:** +{gained} Hexagram(s) ({fighter.hexagrams}/{AGNA_MAX_HEXAGRAMS}); True Armour {agna_true_armour_percent(fighter):.0%}.")
    return gained


def current_hana_trigram(fighter: FighterState) -> str:
    return HANA_TRIGRAMS[fighter.hana_trigram_index % len(HANA_TRIGRAMS)]


def special_page_present(fighter: FighterState, card_id: str) -> bool:
    return (
        card_id in fighter.hand
        or card_id in fighter.draw_pile
        or card_id in fighter.discard_pile
        or card_id in fighter.exhausted_pages
        or card_id in fighter.pending_discards
        or fighter.active_card_id == card_id
    )


def rebuild_character_deck(fighter: FighterState, card_ids: List[str], *, include_signature: bool = True) -> None:
    fighter.hand.clear()
    fighter.draw_pile = list(card_ids)
    fighter.discard_pile.clear()
    fighter.pending_discards.clear()
    fighter.exhausted_pages.clear()
    if include_signature and fighter.weapon.unique_card_id and fighter.weapon.unique_card_id in CARDS_BY_ID:
        fighter.draw_pile.append(fighter.weapon.unique_card_id)
    random.shuffle(fighter.draw_pile)
    draw_until_hand(fighter)


def prepare_character_special_pages(fighter: FighterState, opponent: FighterState) -> None:
    # Red Mist: Manifest E.G.O enters the hand once, then Horizontal is unlocked by using it.
    if fighter.weapon.weapon_id == RED_MIST_WEAPON_ID and not fighter.red_mist_ego and fighter.raid_boss_key != "red_mist":
        if fighter.actions_taken >= RED_MIST_MANIFEST_CLASH and not fighter.red_mist_manifest_added:
            fighter.red_mist_manifest_added = True
            if "manifest_ego_red_mist" not in fighter.hand:
                fighter.hand.append("manifest_ego_red_mist")
    # Purple Tear: alternate two genuine decks every four actions without touching saved deck data.
    if fighter.weapon.weapon_id == PURPLE_TEAR_WEAPON_ID and fighter.actions_taken > 0 and fighter.actions_taken % PURPLE_STANCE_SWAP_INTERVAL == 0:
        wanted = "defensive" if fighter.purple_tear_stance == "offensive" else "offensive"
        if fighter.purple_last_switch_action != fighter.actions_taken:
            fighter.purple_last_switch_action = fighter.actions_taken
            fighter.purple_tear_stance = wanted
            fighter.purple_tear_switches += 1
            fighter.light = min(fighter.max_light, fighter.light + 3)
            deck = PURPLE_TEAR_DEFENSIVE_DECK if wanted == "defensive" else PURPLE_TEAR_OFFENSIVE_DECK
            rebuild_character_deck(fighter, list(deck), include_signature=True)
            if "mirage_storm" in fighter.draw_pile and "mirage_storm" not in fighter.hand:
                fighter.draw_pile.remove("mirage_storm")
                fighter.hand.append("mirage_storm")
    # Black Silence: Furioso exists only after every supplied workshop page has been used once.
    if fighter.weapon.weapon_id == BLACK_SILENCE_WEAPON_ID:
        ready = BLACK_SILENCE_REQUIRED_PAGES.issubset(fighter.black_silence_used_pages)
        if ready and not fighter.black_silence_furioso_generated and not special_page_present(fighter, BLACK_SILENCE_FURIOSO_ID):
            fighter.hand.append(BLACK_SILENCE_FURIOSO_ID)
            fighter.black_silence_furioso_generated = True

    # Agna: Hollow Point exists only at the full 30-Hexagram threshold.
    if agna_build_active(fighter) and fighter.hexagrams >= AGNA_MAX_HEXAGRAMS:
        if not special_page_present(fighter, AGNA_HOLLOW_POINT_ID):
            fighter.hand.append(AGNA_HOLLOW_POINT_ID)

    # Luvria's second identity special remains in circulation alongside Concept of Nullification.
    if fighter.weapon.weapon_id == LUVRIA_WEAPON_ID and not special_page_present(fighter, LUVRIA_HOPEFUL_TOMORROW_ID):
        fighter.draw_pile.append(LUVRIA_HOPEFUL_TOMORROW_ID)

    # Rita: Up... and Rush Forward are mutually exclusive alternating specials.
    # A fresh battle starts on Up.... Once one form is used, only the other form can
    # circulate until it is used. And Over! exists only as a successful Up... follow-up.
    if fighter.weapon.weapon_id == RITA_WEAPON_ID:
        wanted_id = RITA_RUSH_FORWARD_ID if fighter.rita_next_special == "rush" else RITA_UP_ID
        wanted_requirement = RITA_RUSH_BLEED_REQUIREMENT if wanted_id == RITA_RUSH_FORWARD_ID else RITA_UP_BLEED_REQUIREMENT
        wrong_id = RITA_UP_ID if wanted_id == RITA_RUSH_FORWARD_ID else RITA_RUSH_FORWARD_ID
        _remove_card_from_fighter_zones(fighter, wrong_id)
        if fighter.bleed >= wanted_requirement and not special_page_present(fighter, wanted_id):
            fighter.hand.append(wanted_id)
        if fighter.rita_and_over_pending and not special_page_present(fighter, RITA_AND_OVER_ID):
            fighter.hand.append(RITA_AND_OVER_ID)
        if (
            fighter.raid_boss_key != "rita"
            and not fighter.rita_ego
            and fighter.actions_taken >= RITA_EGO_TRIGGER_CLASH
            and not fighter.rita_manifest_added
        ):
            fighter.rita_manifest_added = True
            if not special_page_present(fighter, RITA_EGO_ID):
                fighter.hand.append(RITA_EGO_ID)

    # Kaysey: White Towel owns the locked normal/desperate deck and the Crescendo loop.
    if kaysey_build_active(fighter):
        raid_desperate_locked = (
            (fighter.raid_boss_key == "distorted_kaysey" and fighter.raid_phase >= 2)
            or fighter.member.display_name.startswith("Desperate Kaysey — Support")
        )
        if fighter.kaysey_desperate:
            elapsed = max(0, fighter.actions_taken - fighter.kaysey_desperate_started_action)
            if raid_desperate_locked:
                # Raid/support Kaysey remains permanently Desperate. Envy is withheld
                # until the core desperate pages and both raid specials have appeared.
                fighter.desperation = max(fighter.desperation, KAYSEY_DESPERATION_START)
                required = (*KAYSEY_DESPERATE_DECK, "kaysey_godflame", "kaysey_day_x_desperate")
                if all(fighter.page_use_counts.get(cid, 0) > 0 for cid in required) and not special_page_present(fighter, "kaysey_envy"):
                    fighter.hand.append("kaysey_envy")
            else:
                # Seven actual desperate actions: 30,25,20,15,10,5,0. Envy is an
                # eighth/finale action and only then returns Kaysey to normal form.
                fighter.desperation = max(0, KAYSEY_DESPERATION_START - elapsed * KAYSEY_DESPERATION_DECAY)
                if elapsed >= 7:
                    fighter.kaysey_envy_finale_pending = True
                    _remove_card_from_fighter_zones(fighter, "kaysey_envy")
                    fighter.hand.insert(0, "kaysey_envy")
                    fighter.light = max(fighter.light, min(fighter.max_light, CARDS_BY_ID["kaysey_envy"].cost))
                else:
                    preferred = KAYSEY_DESPERATE_STAGE_PAGE.get(fighter.desperation)
                    if preferred:
                        _remove_card_from_fighter_zones(fighter, preferred)
                        fighter.hand.insert(0, preferred)
                        fighter.light = max(fighter.light, min(fighter.max_light, CARDS_BY_ID[preferred].cost))
            if fighter.kaysey_will_succeed_pending and not special_page_present(fighter, "kaysey_i_will_succeed"):
                fighter.hand.insert(0, "kaysey_i_will_succeed")
        else:
            if fighter.elegance >= 16 and not special_page_present(fighter, "kaysey_day_x"):
                fighter.draw_pile.append("kaysey_day_x")
            if fighter.elegance >= KAYSEY_ELEGANCE_MAX:
                # Maestro is a forced Crescendo, not an optional page that can be starved by Light or AI.
                if not special_page_present(fighter, KAYSEY_MAESTRO_ID):
                    fighter.hand.insert(0, KAYSEY_MAESTRO_ID)
                maestro_cost = CARDS_BY_ID[KAYSEY_MAESTRO_ID].cost
                fighter.light = max(fighter.light, min(fighter.max_light, maestro_cost))

    # Granhier always keeps Azure Flame in circulation beside the Liu/Drazk'hlor engine.
    if fighter.weapon.weapon_id == GRANHIER_WEAPON_ID and not special_page_present(fighter, GRANHIER_AZURE_FLAME_ID):
        fighter.draw_pile.append(GRANHIER_AZURE_FLAME_ID)

    # Index Proxies get access to the Unlock chain as an identity setup page when
    # running Singleton. This preserves the source game's six-unique-page Locked
    # Potential inside this bot's much smaller five-slot normal deck.
    proxy_build = index_proxy_build_active(fighter)
    if proxy_build and fighter.singleton and not special_page_present(fighter, "unlock_i"):
        fighter.hand.append("unlock_i")

    # Index Proxies: exclusive pages do not clog the hand before Locked Potential.
    if fighter.blade_unlocked:
        proxy_signature = None
        if fighter.weapon.weapon_id == "esther_proxy_blade":
            proxy_signature = "castigation"
        elif fighter.weapon.weapon_id == "hubert_proxy_gauntlets":
            proxy_signature = "decapitation"
        if proxy_signature and not special_page_present(fighter, proxy_signature):
            fighter.hand.append(proxy_signature)

    # Xiao: E.G.O becomes available either by time or by sufficiently igniting the enemy.
    if fighter.weapon.weapon_id == XIAO_WEAPON_ID and not fighter.xiao_ego and fighter.raid_boss_key != "xiao":
        if (fighter.actions_taken >= XIAO_MANIFEST_CLASH or opponent.burn >= 8) and not fighter.xiao_manifest_added:
            fighter.xiao_manifest_added = True
            fighter.hand.append("manifest_ego_xiao")


async def replace_deck_card(
    member: discord.Member,
    slot: int,
    card: CombatCard,
) -> Tuple[bool, str]:
    if slot < 1 or slot > DECK_SIZE:
        return False, f"Deck slot must be between 1 and {DECK_SIZE}."
    if card.weapon_only:
        return False, "Weapon-exclusive cards cannot be equipped in the five normal slots."

    async with database_lock:
        player = _ensure_player_locked(member)
        if player_has_locked_deck(player):
            return False, "Your equipped signature weapon locks the five normal deck slots. Equip another weapon to edit the saved deck."
        if not rank_allows_card(str(player["rank"]), card.rank):
            return False, f"{card.name} requires {card.rank} Rank or higher."

        deck = _ensure_deck_locked(member.guild.id, member.id)
        current_count = sum(1 for card_id in deck if card_id == card.card_id)
        replacing_same = deck[slot - 1] == card.card_id
        if current_count >= MAX_CARD_COPIES and not replacing_same:
            return False, f"A deck can contain at most {MAX_CARD_COPIES} copies of one card."

        DB.execute(
            """
            UPDATE decks SET card_id = ?
            WHERE guild_id = ? AND user_id = ? AND slot = ?
            """,
            (card.card_id, member.guild.id, member.id, slot),
        )
        DB.commit()
        return True, f"Slot {slot} now contains **{card.name}**."


async def add_reroll_credits(member: discord.Member, amount: int) -> int:
    async with database_lock:
        _ensure_player_locked(member)
        DB.execute(
            """
            UPDATE players
            SET reroll_credits = COALESCE(reroll_credits, 0) + ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (max(0, int(amount)), member.guild.id, member.id),
        )
        DB.commit()
        row = DB.execute(
            "SELECT reroll_credits FROM players WHERE guild_id = ? AND user_id = ?",
            (member.guild.id, member.id),
        ).fetchone()
        return int(row["reroll_credits"])


async def reroll_personality(member: discord.Member) -> Tuple[bool, str, Optional[PersonalityTrait]]:
    async with database_lock:
        row = _ensure_player_locked(member)
        credits = int(row["reroll_credits"] or 0)
        if credits < TRAIT_REROLL_COST:
            return False, "You need **1 Pool Ticket**. Earn tickets from battles.", None

        old_name = str(row["trait_name"])
        _ensure_trait_inventory_locked(row)
        new_trait = choose_personality_trait()
        for _ in range(20):
            if new_trait.name != old_name:
                break
            new_trait = choose_personality_trait()

        _add_trait_inventory_locked(member.guild.id, member.id, new_trait.name)
        DB.execute(
            """
            UPDATE players
            SET trait_name = ?, trait_description = ?, trait_tier = ?,
                passive_name = ?, passive_description = ?,
                reroll_credits = reroll_credits - ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (
                new_trait.name,
                new_trait.description,
                new_trait.tier,
                new_trait.passive_name,
                new_trait.passive_description,
                TRAIT_REROLL_COST,
                member.guild.id,
                member.id,
            ),
        )
        DB.commit()
        return True, old_name, new_trait




async def add_unique_tickets(member: discord.Member, amount: int) -> int:
    async with database_lock:
        _ensure_player_locked(member)
        DB.execute(
            "UPDATE players SET unique_tickets = MAX(0, COALESCE(unique_tickets, 0) + ?) WHERE guild_id = ? AND user_id = ?",
            (int(amount), member.guild.id, member.id),
        )
        DB.commit()
        row = DB.execute(
            "SELECT unique_tickets FROM players WHERE guild_id = ? AND user_id = ?",
            (member.guild.id, member.id),
        ).fetchone()
        return int(row["unique_tickets"] or 0)


def _ensure_arena_xp_row_locked(guild_id: int, user_id: int) -> None:
    DB.execute(
        """
        INSERT OR IGNORE INTO arena_xp (guild_id, user_id)
        VALUES (?, ?)
        """,
        (guild_id, user_id),
    )


async def record_arena_xp_result(
    member: discord.Member,
    delta: int,
    mode: str,
    result: str,
) -> dict:
    """Record XP earned/lost specifically through this battle bot.

    pending_juniper_delta is deliberately stored separately because a Discord bot
    cannot invoke Juniper's /exp slash command as though it were a user.
    """
    delta = int(delta)
    async with database_lock:
        _ensure_player_locked(member)
        _ensure_arena_xp_row_locked(member.guild.id, member.id)
        earned = max(0, delta)
        lost = max(0, -delta)
        win = 1 if result == "win" else 0
        loss = 1 if result == "loss" else 0
        draw = 1 if result == "draw" else 0
        spars = 1 if mode == "spar" else 0
        battles = 1 if mode == "battle" else 0
        deathmatches = 1 if mode == "deathmatch" else 0
        DB.execute(
            """
            UPDATE arena_xp
            SET net_xp = net_xp + ?,
                xp_earned = xp_earned + ?,
                xp_lost = xp_lost + ?,
                wins = wins + ?,
                losses = losses + ?,
                draws = draws + ?,
                spars = spars + ?,
                battles = battles + ?,
                deathmatches = deathmatches + ?,
                pending_juniper_delta = pending_juniper_delta + ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (
                delta, earned, lost, win, loss, draw, spars, battles, deathmatches,
                delta, member.guild.id, member.id,
            ),
        )
        DB.commit()
        row = DB.execute(
            "SELECT * FROM arena_xp WHERE guild_id = ? AND user_id = ?",
            (member.guild.id, member.id),
        ).fetchone()
        return dict(row)


async def get_arena_xp(member: discord.Member) -> dict:
    async with database_lock:
        _ensure_player_locked(member)
        _ensure_arena_xp_row_locked(member.guild.id, member.id)
        DB.commit()
        row = DB.execute(
            "SELECT * FROM arena_xp WHERE guild_id = ? AND user_id = ?",
            (member.guild.id, member.id),
        ).fetchone()
        return dict(row)


async def clear_pending_juniper_xp(guild_id: int) -> None:
    async with database_lock:
        DB.execute(
            "UPDATE arena_xp SET pending_juniper_delta = 0 WHERE guild_id = ?",
            (guild_id,),
        )
        DB.commit()


def _add_trait_inventory_locked(guild_id: int, user_id: int, trait_name: str, quantity: int = 1) -> None:
    DB.execute(
        """
        INSERT INTO trait_inventory (guild_id, user_id, trait_name, quantity, obtained_at)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(guild_id, user_id, trait_name)
        DO UPDATE SET quantity = quantity + excluded.quantity, obtained_at = excluded.obtained_at
        """,
        (guild_id, user_id, trait_name, max(1, int(quantity)), time.time()),
    )


def _ensure_trait_inventory_locked(row: sqlite3.Row) -> None:
    _add_trait_inventory_locked(int(row["guild_id"]), int(row["user_id"]), str(row["trait_name"]), 1) if DB.execute(
        "SELECT 1 FROM trait_inventory WHERE guild_id = ? AND user_id = ? AND trait_name = ?",
        (int(row["guild_id"]), int(row["user_id"]), str(row["trait_name"])),
    ).fetchone() is None else None


def choose_unique_personality_trait() -> PersonalityTrait:
    tier = "Mythic" if random.random() < UNIQUE_ROLL_MYTHIC_CHANCE else "Legendary"
    pool = TRAITS_BY_TIER.get(tier) or TRAITS_BY_TIER["Legendary"]
    return random.choice(pool)


def _unique_gear_choice(items):
    legendary = [item for item in items if item.rarity == "Legendary"]
    mythic = [item for item in items if item.rarity == "Mythic"]
    if mythic and random.random() < UNIQUE_ROLL_MYTHIC_CHANCE:
        return random.choice(mythic)
    return random.choice(legendary or mythic or list(items))


async def get_trait_inventory(member: discord.Member) -> List[dict]:
    async with database_lock:
        row = _ensure_player_locked(member)
        _ensure_trait_inventory_locked(row)
        DB.commit()
        rows = DB.execute(
            "SELECT trait_name, quantity, obtained_at FROM trait_inventory WHERE guild_id = ? AND user_id = ? ORDER BY obtained_at DESC, trait_name",
            (member.guild.id, member.id),
        ).fetchall()
        return [dict(r) for r in rows]


async def equip_trait_from_inventory(member: discord.Member, trait_name: str) -> Tuple[bool, str]:
    trait = find_trait(trait_name)
    if trait is None:
        return False, "Unknown trait."
    async with database_lock:
        row = _ensure_player_locked(member)
        _ensure_trait_inventory_locked(row)
        owned = DB.execute(
            "SELECT quantity FROM trait_inventory WHERE guild_id = ? AND user_id = ? AND trait_name = ?",
            (member.guild.id, member.id, trait.name),
        ).fetchone()
        if owned is None or int(owned["quantity"] or 0) <= 0:
            return False, "That trait is not in your trait storage."
        DB.execute(
            """UPDATE players SET trait_name = ?, trait_description = ?, trait_tier = ?, passive_name = ?, passive_description = ?
               WHERE guild_id = ? AND user_id = ?""",
            (trait.name, trait.description, trait.tier, trait.passive_name, trait.passive_description, member.guild.id, member.id),
        )
        DB.commit()
    return True, f"Equipped **{trait.tier} — {trait.name}**."


async def roll_traits_for(member: discord.Member, count: int = 1, unique: bool = False) -> Tuple[bool, str, List[PersonalityTrait]]:
    count = max(1, min(MAX_MULTI_ROLL, int(count)))
    async with database_lock:
        row = _ensure_player_locked(member)
        currency = int(row["unique_tickets"] or 0) if unique else int(row["reroll_credits"] or 0)
        cost = count
        if currency < cost:
            label = "Unique Ticket" if unique else "Pool Ticket"
            return False, f"You need **{cost} {label}(s)** for that roll.", []
        results = [choose_unique_personality_trait() if unique else choose_personality_trait() for _ in range(count)]
        _ensure_trait_inventory_locked(row)
        for trait in results:
            _add_trait_inventory_locked(member.guild.id, member.id, trait.name)
        best = max(results, key=lambda t: list(TRAIT_TIER_WEIGHTS).index(t.tier))
        currency_col = "unique_tickets" if unique else "reroll_credits"
        DB.execute(
            f"""UPDATE players SET trait_name = ?, trait_description = ?, trait_tier = ?, passive_name = ?, passive_description = ?,
                {currency_col} = {currency_col} - ? WHERE guild_id = ? AND user_id = ?""",
            (best.name, best.description, best.tier, best.passive_name, best.passive_description, cost, member.guild.id, member.id),
        )
        DB.commit()
        return True, best.name, results


async def roll_gear_batch(member: discord.Member, item_type: str, count: int = 1, unique: bool = False):
    count = max(1, min(MAX_MULTI_ROLL, int(count)))
    if item_type not in {"weapon", "outfit"}:
        return False, "Unknown gear type.", []
    async with database_lock:
        row = _ensure_player_locked(member)
        currency_col = "unique_tickets" if unique else "reroll_credits"
        currency = int(row[currency_col] or 0)
        if currency < count:
            label = "Unique Ticket" if unique else "Pool Ticket"
            return False, f"You need **{count} {label}(s)** for that roll.", []
        if item_type == "weapon":
            pool = [item for item in WEAPONS if item.weapon_id not in NON_ROLLABLE_WEAPON_IDS]
        else:
            pool = [item for item in OUTFITS if item.outfit_id not in NON_ROLLABLE_OUTFIT_IDS]
        results = []
        current_id = str(row["weapon_id"] if item_type == "weapon" else row["outfit_id"])
        for _ in range(count):
            item = _unique_gear_choice(pool) if unique else _weighted_gear_choice(pool, current_id, str(row["rank"]))
            results.append(item)
            iid = item.weapon_id if item_type == "weapon" else item.outfit_id
            _add_inventory_item_locked(member.guild.id, member.id, item_type, iid)
        rarity_order = {"Common": 0, "Rare": 1, "Very Rare": 2, "Legendary": 3, "Mythic": 4}
        best = max(results, key=lambda i: (rarity_order.get(i.rarity, 0), rank_index(i.rank)))
        best_id = best.weapon_id if item_type == "weapon" else best.outfit_id
        column = "weapon_id" if item_type == "weapon" else "outfit_id"
        DB.execute(
            f"UPDATE players SET {column} = ?, {currency_col} = {currency_col} - ? WHERE guild_id = ? AND user_id = ?",
            (best_id, count, member.guild.id, member.id),
        )
        DB.commit()
        return True, best_id, results


async def admin_remove_inventory(member: discord.Member, category: str, value: str, amount: int = 1) -> str:
    category = category.lower().strip()
    amount = max(1, int(amount))
    async with database_lock:
        row = _ensure_player_locked(member)
        if category in {"ticket", "tickets", "pool", "poolticket", "pooltickets", "credit", "credits"}:
            DB.execute("UPDATE players SET reroll_credits = MAX(0, reroll_credits - ?) WHERE guild_id = ? AND user_id = ?", (amount, member.guild.id, member.id))
            DB.commit()
            return f"removed {amount} Pool Ticket(s)"
        if category in {"unique", "uniqueticket", "uniquetickets"}:
            DB.execute("UPDATE players SET unique_tickets = MAX(0, unique_tickets - ?) WHERE guild_id = ? AND user_id = ?", (amount, member.guild.id, member.id))
            DB.commit()
            return f"removed {amount} Unique Ticket(s)"
        if category in {"weapon", "wep"}:
            item = find_weapon(value)
            item_type = "weapon"
            fallback = "office_baton"
            column = "weapon_id"
        elif category in {"outfit", "armor", "armour", "clothes"}:
            item = find_outfit(value)
            item_type = "outfit"
            fallback = "threadbare_office_suit"
            column = "outfit_id"
        elif category in {"trait", "personality", "passive"}:
            trait = find_trait(value)
            if trait is None:
                raise ValueError("Unknown trait")
            rec = DB.execute("SELECT quantity FROM trait_inventory WHERE guild_id = ? AND user_id = ? AND trait_name = ?", (member.guild.id, member.id, trait.name)).fetchone()
            if rec is None:
                raise ValueError("Trait is not stored")
            newq = max(0, int(rec["quantity"]) - amount)
            if newq:
                DB.execute("UPDATE trait_inventory SET quantity = ? WHERE guild_id = ? AND user_id = ? AND trait_name = ?", (newq, member.guild.id, member.id, trait.name))
            else:
                DB.execute("DELETE FROM trait_inventory WHERE guild_id = ? AND user_id = ? AND trait_name = ?", (member.guild.id, member.id, trait.name))
            if str(row["trait_name"]) == trait.name and newq == 0:
                fallback_trait = PERSONALITY_TRAITS[0]
                _add_trait_inventory_locked(member.guild.id, member.id, fallback_trait.name)
                DB.execute("UPDATE players SET trait_name=?, trait_description=?, trait_tier=?, passive_name=?, passive_description=? WHERE guild_id=? AND user_id=?", (fallback_trait.name, fallback_trait.description, fallback_trait.tier, fallback_trait.passive_name, fallback_trait.passive_description, member.guild.id, member.id))
            DB.commit()
            return f"removed {amount} copy/copies of trait {trait.name}"
        else:
            raise ValueError("Unknown removal category")
        if item is None:
            raise ValueError("Unknown equipment")
        item_id = item.weapon_id if item_type == "weapon" else item.outfit_id
        rec = DB.execute("SELECT quantity FROM gear_inventory WHERE guild_id = ? AND user_id = ? AND item_type = ? AND item_id = ?", (member.guild.id, member.id, item_type, item_id)).fetchone()
        if rec is None:
            raise ValueError("Item is not stored")
        newq = max(0, int(rec["quantity"]) - amount)
        if newq:
            DB.execute("UPDATE gear_inventory SET quantity = ? WHERE guild_id = ? AND user_id = ? AND item_type = ? AND item_id = ?", (newq, member.guild.id, member.id, item_type, item_id))
        else:
            DB.execute("DELETE FROM gear_inventory WHERE guild_id = ? AND user_id = ? AND item_type = ? AND item_id = ?", (member.guild.id, member.id, item_type, item_id))
        if str(row[column]) == item_id and newq == 0:
            DB.execute(f"UPDATE players SET {column} = ? WHERE guild_id = ? AND user_id = ?", (fallback, member.guild.id, member.id))
            _add_inventory_item_locked(member.guild.id, member.id, item_type, fallback)
        DB.commit()
        return f"removed {amount} copy/copies of {item.name}"


def weapon_for_player(player: dict) -> WeaponItem:
    # Equipment grade is intentionally independent from the member's Discord rank.
    return WEAPONS_BY_ID.get(
        str(player_value(player, "weapon_id", "") or ""),
        WEAPONS_BY_ID["office_baton"],
    )


def outfit_for_player(player: dict) -> OutfitItem:
    # Any rank may equip any rolled or admin-granted outfit.
    return OUTFITS_BY_ID.get(
        str(player_value(player, "outfit_id", "") or ""),
        OUTFITS_BY_ID["threadbare_office_suit"],
    )


def normalise_gear_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def find_weapon(value: str) -> Optional[WeaponItem]:
    key = normalise_gear_name(value)
    for item in WEAPONS:
        if key in {normalise_gear_name(item.weapon_id), normalise_gear_name(item.name)}:
            return item
    return None


def find_outfit(value: str) -> Optional[OutfitItem]:
    key = normalise_gear_name(value)
    for item in OUTFITS:
        if key in {normalise_gear_name(item.outfit_id), normalise_gear_name(item.name)}:
            return item
    return None


def _add_inventory_item_locked(
    guild_id: int,
    user_id: int,
    item_type: str,
    item_id: str,
    quantity: int = 1,
) -> None:
    DB.execute(
        """
        INSERT INTO gear_inventory (
            guild_id, user_id, item_type, item_id, quantity, obtained_at
        ) VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(guild_id, user_id, item_type, item_id)
        DO UPDATE SET quantity = quantity + excluded.quantity
        """,
        (guild_id, user_id, item_type, item_id, max(1, int(quantity)), time.time()),
    )


def _ensure_equipped_inventory_locked(row: sqlite3.Row) -> None:
    guild_id = int(row["guild_id"])
    user_id = int(row["user_id"])
    for item_type, item_id in (
        ("weapon", str(row["weapon_id"] or "office_baton")),
        ("outfit", str(row["outfit_id"] or "threadbare_office_suit")),
    ):
        DB.execute(
            """
            INSERT OR IGNORE INTO gear_inventory (
                guild_id, user_id, item_type, item_id, quantity, obtained_at
            ) VALUES (?, ?, ?, ?, 1, ?)
            """,
            (guild_id, user_id, item_type, item_id, time.time()),
        )


def _gear_roll_weight(item, player_rank: str) -> float:
    # Gear rolls are rank-independent: an E-rank member can roll S-rank gear
    # and an S-rank member can still roll E-rank gear. Rarity alone controls odds.
    return max(0.01, float(GEAR_RARITY_WEIGHTS.get(item.rarity, 1)))


def _weighted_gear_choice(items, current_id: str, player_rank: str):
    choices = [
        item for item in items
        if getattr(item, "weapon_id", getattr(item, "outfit_id", "")) != current_id
    ]
    if not choices:
        choices = list(items)
    weights = [_gear_roll_weight(item, player_rank) for item in choices]
    return random.choices(choices, weights=weights, k=1)[0]


async def roll_weapon_for(member: discord.Member) -> Tuple[bool, str, Optional[WeaponItem]]:
    async with database_lock:
        row = _ensure_player_locked(member)
        credits = int(row["reroll_credits"] or 0)
        if credits < GEAR_ROLL_COST:
            return False, "You need **1 Pool Ticket**. Friendly spars award them.", None

        rank = str(row["rank"])
        pool = [item for item in WEAPONS if item.weapon_id not in NON_ROLLABLE_WEAPON_IDS]
        current_id = str(row["weapon_id"] or "office_baton")
        item = _weighted_gear_choice(pool, current_id, rank)
        _ensure_equipped_inventory_locked(row)
        _add_inventory_item_locked(member.guild.id, member.id, "weapon", item.weapon_id)
        DB.execute(
            """
            UPDATE players
            SET weapon_id = ?, reroll_credits = reroll_credits - ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (item.weapon_id, GEAR_ROLL_COST, member.guild.id, member.id),
        )
        DB.commit()
        return True, current_id, item


async def roll_outfit_for(member: discord.Member) -> Tuple[bool, str, Optional[OutfitItem]]:
    async with database_lock:
        row = _ensure_player_locked(member)
        credits = int(row["reroll_credits"] or 0)
        if credits < GEAR_ROLL_COST:
            return False, "You need **1 Pool Ticket**. Friendly spars award them.", None

        rank = str(row["rank"])
        pool = [item for item in OUTFITS if item.outfit_id not in NON_ROLLABLE_OUTFIT_IDS]
        current_id = str(row["outfit_id"] or "threadbare_office_suit")
        item = _weighted_gear_choice(pool, current_id, rank)
        _ensure_equipped_inventory_locked(row)
        _add_inventory_item_locked(member.guild.id, member.id, "outfit", item.outfit_id)
        DB.execute(
            """
            UPDATE players
            SET outfit_id = ?, reroll_credits = reroll_credits - ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (item.outfit_id, GEAR_ROLL_COST, member.guild.id, member.id),
        )
        DB.commit()
        return True, current_id, item


async def set_player_hp(member: discord.Member, hp: int) -> None:
    async with database_lock:
        row = _ensure_player_locked(member)
        max_hp = int(row["max_hp"])
        safe_hp = max(0, min(max_hp, int(hp)))
        DB.execute(
            """
            UPDATE players SET hp = ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (safe_hp, member.guild.id, member.id),
        )
        DB.commit()


def _ensure_player_locked(member: discord.Member) -> sqlite3.Row:
    """Create/synchronise a player. Caller must hold database_lock."""
    guild_id = member.guild.id
    user_id = member.id
    current_rank = rank_from_member(member)
    current_max_hp = RANK_MAX_HP[current_rank]

    row = DB.execute(
        "SELECT * FROM players WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    ).fetchone()

    if row is None:
        trait = choose_personality_trait()
        DB.execute(
            """
            INSERT INTO players (
                guild_id, user_id, rank, max_hp, hp,
                trait_name, trait_description, trait_tier,
                passive_name, passive_description, knocked_out_until
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)
            """,
            (
                guild_id,
                user_id,
                current_rank,
                current_max_hp,
                current_max_hp,
                trait.name,
                trait.description,
                trait.tier,
                trait.passive_name,
                trait.passive_description,
            ),
        )
        DB.commit()
        row = DB.execute(
            "SELECT * FROM players WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        ).fetchone()
        _ensure_equipped_inventory_locked(row)
        _ensure_trait_inventory_locked(row)
        DB.commit()
        return row

    # Preserve the permanent trait name, but synchronise its current passive
    # description whenever a new bot version rebalances that trait.
    known_trait = TRAITS_BY_NAME.get(str(row["trait_name"]))
    if known_trait is not None:
        stored_values = (
            str(row["trait_description"] or ""),
            str(row["trait_tier"] or ""),
            str(row["passive_name"] or ""),
            str(row["passive_description"] or ""),
        )
        current_values = (
            known_trait.description,
            known_trait.tier,
            known_trait.passive_name,
            known_trait.passive_description,
        )
        if stored_values != current_values:
            DB.execute(
                """
                UPDATE players
                SET trait_description = ?, trait_tier = ?,
                    passive_name = ?, passive_description = ?
                WHERE guild_id = ? AND user_id = ?
                """,
                (*current_values, guild_id, user_id),
            )
            DB.commit()
            row = DB.execute(
                "SELECT * FROM players WHERE guild_id = ? AND user_id = ?",
                (guild_id, user_id),
            ).fetchone()
    elif (
        not row["trait_tier"]
        or not row["passive_name"]
        or not row["passive_description"]
    ):
        # Unknown traits from older private builds are kept rather than rerolled.
        DB.execute(
            """
            UPDATE players
            SET trait_tier = 'Common', passive_name = 'Legacy Instinct',
                passive_description = 'Incoming direct damage is reduced by 3%.'
            WHERE guild_id = ? AND user_id = ?
            """,
            (guild_id, user_id),
        )
        DB.commit()
        row = DB.execute(
            "SELECT * FROM players WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        ).fetchone()

    old_rank = row["rank"]
    old_max_hp = max(1, int(row["max_hp"]))
    old_hp = int(row["hp"])

    if old_rank != current_rank or old_max_hp != current_max_hp:
        # Full-health members stay full after ranking up. Damaged members retain
        # approximately the same health percentage. Knocked-out members stay at 0.
        if old_hp <= 0:
            adjusted_hp = 0
        elif old_hp >= old_max_hp:
            adjusted_hp = current_max_hp
        else:
            adjusted_hp = max(1, round((old_hp / old_max_hp) * current_max_hp))

        DB.execute(
            """
            UPDATE players
            SET rank = ?, max_hp = ?, hp = ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (current_rank, current_max_hp, adjusted_hp, guild_id, user_id),
        )
        DB.commit()
        row = DB.execute(
            "SELECT * FROM players WHERE guild_id = ? AND user_id = ?",
            (guild_id, user_id),
        ).fetchone()

    _ensure_equipped_inventory_locked(row)
    _ensure_trait_inventory_locked(row)
    DB.commit()
    return row



async def get_player(member: discord.Member) -> dict:
    async with database_lock:
        row = _ensure_player_locked(member)
        return dict(row)


async def get_gear_inventory(member: discord.Member) -> List[dict]:
    async with database_lock:
        row = _ensure_player_locked(member)
        _ensure_equipped_inventory_locked(row)
        DB.commit()
        rows = DB.execute(
            """
            SELECT item_type, item_id, quantity, obtained_at
            FROM gear_inventory
            WHERE guild_id = ? AND user_id = ?
            ORDER BY item_type, obtained_at DESC, item_id
            """,
            (member.guild.id, member.id),
        ).fetchall()
        return [dict(item) for item in rows]


async def equip_inventory_item(
    member: discord.Member,
    item_type: str,
    item_id: str,
) -> Tuple[bool, str]:
    if item_type not in {"weapon", "outfit"}:
        return False, "Unknown equipment type."
    async with database_lock:
        row = _ensure_player_locked(member)
        owned = DB.execute(
            """
            SELECT quantity FROM gear_inventory
            WHERE guild_id = ? AND user_id = ? AND item_type = ? AND item_id = ?
            """,
            (member.guild.id, member.id, item_type, item_id),
        ).fetchone()
        if owned is None or int(owned["quantity"] or 0) <= 0:
            return False, "That item is not in your inventory."

        if item_type == "weapon":
            item = WEAPONS_BY_ID.get(item_id)
            column = "weapon_id"
        else:
            item = OUTFITS_BY_ID.get(item_id)
            column = "outfit_id"
        if item is None:
            return False, "That stored item is no longer recognised by this bot version."
        DB.execute(
            f"UPDATE players SET {column} = ? WHERE guild_id = ? AND user_id = ?",
            (item_id, member.guild.id, member.id),
        )
        DB.commit()
        return True, f"Equipped **{item.name}**."


async def admin_grant_gear(
    member: discord.Member,
    item_type: str,
    item_id: str,
) -> str:
    """Add equipment to inventory and equip it immediately."""
    if item_type not in {"weapon", "outfit"}:
        raise ValueError("Unknown gear type")
    async with database_lock:
        row = _ensure_player_locked(member)
        _ensure_equipped_inventory_locked(row)
        _add_inventory_item_locked(member.guild.id, member.id, item_type, item_id)
        column = "weapon_id" if item_type == "weapon" else "outfit_id"
        DB.execute(
            f"UPDATE players SET {column} = ? WHERE guild_id = ? AND user_id = ?",
            (item_id, member.guild.id, member.id),
        )
        DB.commit()
    item = WEAPONS_BY_ID[item_id] if item_type == "weapon" else OUTFITS_BY_ID[item_id]
    return item.name


async def admin_set_trait(member: discord.Member, trait: PersonalityTrait) -> None:
    async with database_lock:
        _ensure_player_locked(member)
        DB.execute(
            """
            UPDATE players
            SET trait_name = ?, trait_description = ?, trait_tier = ?,
                passive_name = ?, passive_description = ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (
                trait.name,
                trait.description,
                trait.tier,
                trait.passive_name,
                trait.passive_description,
                member.guild.id,
                member.id,
            ),
        )
        DB.commit()


async def grant_inventory_gear(member: discord.Member, item_type: str, item_id: str) -> str:
    """Raid loot grant that never overwrites the recipient's current loadout."""
    if item_type not in {"weapon", "outfit"}:
        raise ValueError("Unknown gear type")
    async with database_lock:
        row = _ensure_player_locked(member)
        _ensure_equipped_inventory_locked(row)
        _add_inventory_item_locked(member.guild.id, member.id, item_type, item_id)
        DB.commit()
    item = WEAPONS_BY_ID[item_id] if item_type == "weapon" else OUTFITS_BY_ID[item_id]
    return item.name


async def admin_give_hp(member: discord.Member, value: str) -> Tuple[int, int]:
    async with database_lock:
        row = _ensure_player_locked(member)
        current = int(row["hp"])
        maximum = int(row["max_hp"])
        if value.strip().lower() in {"full", "max", "maximum"}:
            updated = maximum
        else:
            amount = int(value.replace(",", ""))
            updated = max(0, min(maximum, current + amount))
        DB.execute(
            """
            UPDATE players
            SET hp = ?, knocked_out_until = NULL
            WHERE guild_id = ? AND user_id = ?
            """,
            (updated, member.guild.id, member.id),
        )
        DB.commit()
        return updated, maximum


def find_trait(value: str) -> Optional[PersonalityTrait]:
    key = normalise_gear_name(value)
    for trait in PERSONALITY_TRAITS:
        if key == normalise_gear_name(trait.name):
            return trait
    return None


async def heal_from_message(member: discord.Member) -> int:
    """Restore a random 1% to 2% of maximum HP for each message."""
    async with database_lock:
        row = _ensure_player_locked(member)
        knocked_out_until = row["knocked_out_until"]

        if knocked_out_until is not None:
            # HP stays frozen at zero until the recovery task clears this field.
            return 0

        hp = int(row["hp"])
        max_hp = int(row["max_hp"])
        if hp >= max_hp:
            return 0

        heal_percent = random.uniform(
            MESSAGE_HEAL_MIN_PERCENT,
            MESSAGE_HEAL_MAX_PERCENT,
        )
        healed_amount = max(1, round(max_hp * heal_percent))
        new_hp = min(max_hp, hp + healed_amount)

        DB.execute(
            """
            UPDATE players SET hp = ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (new_hp, member.guild.id, member.id),
        )
        DB.commit()
        return new_hp - hp



async def apply_damage(member: discord.Member, amount: int) -> DamageResult:
    amount = max(0, int(amount))

    async with database_lock:
        row = _ensure_player_locked(member)
        now = time.time()
        knocked_out_until = row["knocked_out_until"]

        if knocked_out_until is not None:
            return DamageResult(
                old_hp=0,
                new_hp=0,
                max_hp=int(row["max_hp"]),
                rank=str(row["rank"]),
                knocked_out=True,
                already_knocked_out=True,
                revive_at=float(knocked_out_until),
            )

        old_hp = int(row["hp"])
        new_hp = max(0, old_hp - amount)
        knocked_out = new_hp == 0 and old_hp > 0
        new_knocked_out_until = (
            now + HEALTH_DEFEAT_MUTE_SECONDS if knocked_out else None
        )

        DB.execute(
            """
            UPDATE players
            SET hp = ?, knocked_out_until = ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (
                new_hp,
                new_knocked_out_until,
                member.guild.id,
                member.id,
            ),
        )
        DB.commit()

        return DamageResult(
            old_hp=old_hp,
            new_hp=new_hp,
            max_hp=int(row["max_hp"]),
            rank=str(row["rank"]),
            knocked_out=knocked_out,
            revive_at=new_knocked_out_until,
        )


def schedule_health_revival(guild_id: int, user_id: int, revive_at: float) -> None:
    key = (guild_id, user_id)
    existing = health_revival_tasks.get(key)
    if existing is not None and not existing.done():
        existing.cancel()

    health_revival_tasks[key] = asyncio.create_task(
        revive_after_health_defeat(guild_id, user_id, revive_at)
    )


async def revive_after_health_defeat(
    guild_id: int,
    user_id: int,
    revive_at: float,
) -> None:
    key = (guild_id, user_id)

    try:
        await asyncio.sleep(max(0.0, revive_at - time.time()))

        guild = bot.get_guild(guild_id)
        member: Optional[discord.Member] = None
        if guild is not None:
            member = guild.get_member(user_id)
            if member is None:
                try:
                    member = await guild.fetch_member(user_id)
                except (discord.NotFound, discord.HTTPException):
                    member = None

        async with database_lock:
            row = DB.execute(
                "SELECT * FROM players WHERE guild_id = ? AND user_id = ?",
                (guild_id, user_id),
            ).fetchone()
            if row is None:
                return

            stored_until = row["knocked_out_until"]
            if stored_until is None:
                return

            # A newer defeat may have replaced this timer.
            if abs(float(stored_until) - revive_at) > 1.0:
                return

            if member is not None:
                row = _ensure_player_locked(member)

            DB.execute(
                """
                UPDATE players
                SET hp = max_hp, knocked_out_until = NULL
                WHERE guild_id = ? AND user_id = ?
                """,
                (guild_id, user_id),
            )
            DB.commit()

        if guild is not None and member is not None:
            muted_role = guild.get_role(MUTED_ROLE_ID)
            if muted_role is not None and muted_role in member.roles:
                try:
                    await member.remove_roles(
                        muted_role,
                        reason="Five-minute HP defeat ended; health restored",
                    )
                except discord.Forbidden:
                    print(
                        f"Could not remove Muted role from {member}; check role order."
                    )
                except discord.HTTPException as exc:
                    print(f"Could not remove Muted role from {member}: {exc}")
    except asyncio.CancelledError:
        return
    finally:
        current = health_revival_tasks.get(key)
        if current is asyncio.current_task():
            health_revival_tasks.pop(key, None)


async def restore_pending_health_defeats() -> None:
    async with database_lock:
        rows = DB.execute(
            """
            SELECT guild_id, user_id, knocked_out_until
            FROM players
            WHERE knocked_out_until IS NOT NULL
            """
        ).fetchall()

    for row in rows:
        schedule_health_revival(
            int(row["guild_id"]),
            int(row["user_id"]),
            float(row["knocked_out_until"]),
        )


def health_percentage(hp: int, max_hp: int) -> float:
    if max_hp <= 0:
        return 0.0
    return max(0.0, min(100.0, hp / max_hp * 100.0))


def health_assessment(percent: float) -> str:
    if percent >= 100:
        return "Perfect condition — not even cosmetically inconvenienced."
    if percent >= 90:
        return "Excellent — barely scratched."
    if percent >= 75:
        return "Doing well — still confidently operational."
    if percent >= 50:
        return "Holding up — damaged, but far from finished."
    if percent >= 25:
        return "Badly hurt — this is becoming a medical situation."
    if percent > 0:
        return "Critical — one bad decision away from the floor."
    return "Defeated — currently waiting to recover."


def health_bar(percent: float, length: int = 20) -> str:
    filled = round(length * max(0.0, min(100.0, percent)) / 100.0)
    return "█" * filled + "░" * (length - filled)


def trait_colour(tier: str) -> discord.Colour:
    colours = {
        "Common": discord.Colour.light_grey(),
        "Rare": discord.Colour.blue(),
        "Very Rare": discord.Colour.purple(),
        "Legendary": discord.Colour.gold(),
        "Mythic": discord.Colour.red(),
    }
    return colours.get(tier, discord.Colour.red())


async def send_backstreets_embed(
    channel: discord.abc.Messageable,
    *,
    title: str,
    description: str,
    colour: discord.Colour,
) -> None:
    embed = discord.Embed(title=title, description=description, colour=colour)

    if BACKSTREETS_IMAGE_FILE.exists():
        image = discord.File(
            BACKSTREETS_IMAGE_FILE,
            filename="night_in_the_backstreets.jpg",
        )
        embed.set_image(url="attachment://night_in_the_backstreets.jpg")
        await channel.send(embed=embed, file=image)
    else:
        embed.set_image(url=BACKSTREETS_IMAGE_FALLBACK_URL)
        await channel.send(embed=embed)


async def remove_curfew_muted_role_after(
    member: discord.Member,
    role: discord.Role,
    state: CurfewState,
) -> None:
    try:
        await asyncio.sleep(CURFEW_MUTE_SECONDS)

        guild = member.guild
        current_member = guild.get_member(member.id)
        if current_member is None:
            try:
                current_member = await guild.fetch_member(member.id)
            except (discord.NotFound, discord.HTTPException):
                return

        if role in current_member.roles:
            await current_member.remove_roles(
                role,
                reason="Thirty-second Night in the Backstreets death ended",
            )
    except discord.Forbidden:
        print(f"Could not remove Muted role from {member} due to role permissions.")
    except discord.HTTPException as exc:
        print(f"Could not remove Muted role from {member}: {exc}")
    finally:
        state.muted_members.discard(member.id)


def mute_setup_error(
    guild: discord.Guild,
    target: discord.Member,
) -> Optional[str]:
    muted_role = guild.get_role(MUTED_ROLE_ID)
    bot_member = guild.me

    if muted_role is None:
        return "The configured **Muted** role could not be found."
    if bot_member is None or not bot_member.guild_permissions.manage_roles:
        return "I need the **Manage Roles** permission."
    if muted_role >= bot_member.top_role:
        return "My highest role must be above the **Muted** role."
    if target.id == guild.owner_id:
        return "The server owner cannot be defeated with a Muted role."
    if target.guild_permissions.administrator:
        return "Administrators cannot be meaningfully muted by the Muted role."
    if target.top_role >= bot_member.top_role:
        return "My highest role must be above the target member's highest role."
    return None


async def rollback_failed_knockout(
    member: discord.Member,
    old_hp: int,
) -> None:
    async with database_lock:
        DB.execute(
            """
            UPDATE players
            SET hp = ?, knocked_out_until = NULL
            WHERE guild_id = ? AND user_id = ?
            """,
            (max(1, old_hp), member.guild.id, member.id),
        )
        DB.commit()


async def complete_health_knockout(
    member: discord.Member,
    result: DamageResult,
    *,
    reason: str,
) -> Tuple[bool, Optional[str]]:
    """Apply the five-minute Muted role after HP reaches zero."""
    if not result.knocked_out:
        return True, None

    error = mute_setup_error(member.guild, member)
    if error is not None:
        await rollback_failed_knockout(member, result.old_hp)
        return False, error

    muted_role = member.guild.get_role(MUTED_ROLE_ID)
    assert muted_role is not None

    try:
        await member.add_roles(muted_role, reason=reason)
    except (discord.Forbidden, discord.HTTPException) as exc:
        await rollback_failed_knockout(member, result.old_hp)
        return False, f"I could not apply the Muted role: `{exc}`"

    revive_at = result.revive_at or (time.time() + HEALTH_DEFEAT_MUTE_SECONDS)
    async with database_lock:
        DB.execute(
            """
            UPDATE players SET knocked_out_until = ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (revive_at, member.guild.id, member.id),
        )
        DB.commit()

    schedule_health_revival(member.guild.id, member.id, revive_at)
    return True, None


async def delete_message_later(
    message: discord.Message,
    delay: float = SERUM_W_MESSAGE_LIFETIME,
) -> None:
    await asyncio.sleep(delay)
    try:
        await message.delete()
    except (discord.Forbidden, discord.NotFound, discord.HTTPException):
        pass


def channel_label(channel: discord.abc.GuildChannel) -> str:
    mention = getattr(channel, "mention", None)
    if mention:
        return mention
    return f"`#{getattr(channel, 'name', 'unknown-channel')}`"


def serum_channel_is_usable(
    channel: discord.TextChannel,
    bot_member: discord.Member,
) -> bool:
    permissions = channel.permissions_for(bot_member)
    return (
        permissions.view_channel
        and permissions.send_messages
        and permissions.attach_files
        and permissions.embed_links
    )


def build_serum_hops(
    guild: discord.Guild,
    origin: discord.abc.GuildChannel,
) -> list[discord.TextChannel]:
    bot_member = guild.me
    if bot_member is None:
        return []

    candidates = [
        channel
        for channel in guild.text_channels
        if channel.id != getattr(origin, "id", None)
        and serum_channel_is_usable(channel, bot_member)
    ]
    if not candidates:
        return []

    random.shuffle(candidates)
    if len(candidates) >= SERUM_W_HOP_COUNT:
        return random.sample(candidates, SERUM_W_HOP_COUNT)

    hops = candidates.copy()
    while len(hops) < SERUM_W_HOP_COUNT:
        choices = candidates
        if len(candidates) > 1 and hops:
            choices = [channel for channel in candidates if channel.id != hops[-1].id]
        hops.append(random.choice(choices))
    return hops


async def send_serum_message(
    channel: discord.abc.Messageable,
    *,
    title: str,
    description: str,
    colour: discord.Colour,
    gif_path: Optional[Path] = None,
    ping_users: bool = False,
) -> discord.Message:
    embed = discord.Embed(
        title=title,
        description=description,
        colour=colour,
    )

    kwargs = {
        "embed": embed,
        "delete_after": SERUM_W_MESSAGE_LIFETIME,
        "allowed_mentions": (
            discord.AllowedMentions(users=True)
            if ping_users
            else discord.AllowedMentions.none()
        ),
    }

    if gif_path is not None and gif_path.exists():
        filename = gif_path.name
        embed.set_image(url=f"attachment://{filename}")
        kwargs["file"] = discord.File(gif_path, filename=filename)

    return await channel.send(**kwargs)


async def run_serum_w(
    ctx: commands.Context,
    target: discord.Member,
) -> None:
    if not isinstance(ctx.author, discord.Member):
        return

    if not ctx.author.guild_permissions.administrator:
        await ctx.send(
            "Only server administrators can deploy **Serum W**.",
            delete_after=SERUM_W_MESSAGE_LIFETIME,
        )
        return

    if target.bot:
        await ctx.send(
            "Serum W cannot target a bot account.",
            delete_after=SERUM_W_MESSAGE_LIFETIME,
        )
        return

    if ctx.guild.id in serum_w_active_guilds:
        await ctx.send(
            "A Serum W execution route is already active in this server.",
            delete_after=SERUM_W_MESSAGE_LIFETIME,
        )
        return

    setup_error = mute_setup_error(ctx.guild, target)
    if setup_error is not None:
        await ctx.send(
            setup_error,
            delete_after=SERUM_W_MESSAGE_LIFETIME,
        )
        return

    missing_files = [
        path.name
        for path in (
            SERUM_W_PREPARE_FILE,
            SERUM_W_TELEPORT_FILE,
            SERUM_W_DEATH_FILE,
        )
        if not path.exists()
    ]
    if missing_files:
        await ctx.send(
            "Missing Serum W media file(s): " + ", ".join(missing_files),
            delete_after=SERUM_W_MESSAGE_LIFETIME,
        )
        return

    player = await get_player(target)
    knocked_out_until = player["knocked_out_until"]
    if knocked_out_until is not None:
        await ctx.send(
            f"{target.mention} is already defeated and recovering.",
            delete_after=SERUM_W_MESSAGE_LIFETIME,
        )
        return

    hops = build_serum_hops(ctx.guild, ctx.channel)
    if not hops:
        await ctx.send(
            "I need access to at least one other text channel with **View "
            "Channel**, **Send Messages**, **Embed Links**, and **Attach Files**.",
            delete_after=SERUM_W_MESSAGE_LIFETIME,
        )
        return

    serum_w_active_guilds.add(ctx.guild.id)
    asyncio.create_task(delete_message_later(ctx.message))

    try:
        await send_serum_message(
            ctx.channel,
            title="SERUM W — EXECUTION ORDER",
            description=(
                f"{target.mention}, **prepare to get executed by the Claw.**\n"
                "A dimensional pursuit route is being calculated."
            ),
            colour=discord.Colour.dark_red(),
            gif_path=SERUM_W_PREPARE_FILE,
            ping_users=True,
        )
        await asyncio.sleep(SERUM_W_PREPARE_DELAY)

        route_channels = [ctx.channel, *hops, ctx.channel]
        route_text = " → ".join(channel_label(channel) for channel in route_channels)
        await send_serum_message(
            ctx.channel,
            title="W-CORP TRANSIT PATH LOCKED",
            description=(
                f"**Target:** {target.mention}\n"
                f"**Route:** {route_text}\n"
                f"**Return point:** {channel_label(ctx.channel)}"
            ),
            colour=discord.Colour.blurple(),
        )
        await asyncio.sleep(SERUM_W_ROUTE_DELAY)

        previous_channel = ctx.channel
        for index, destination in enumerate(hops, start=1):
            await send_serum_message(
                destination,
                title=f"SPATIAL BREACH {index}/{SERUM_W_HOP_COUNT}",
                description=(
                    f"**The Claw moved from {channel_label(previous_channel)} "
                    f"to {channel_label(destination)}.**\n"
                    f"Target lock on **{target.display_name}** remains stable."
                ),
                colour=discord.Colour.dark_purple(),
                gif_path=SERUM_W_TELEPORT_FILE,
            )
            previous_channel = destination
            await asyncio.sleep(SERUM_W_HOP_DELAY)

        await asyncio.sleep(SERUM_W_IMPACT_DELAY)
        damage_amount = random.randint(SERUM_W_DAMAGE_MIN, SERUM_W_DAMAGE_MAX)
        result = await apply_damage(target, damage_amount)

        if result.already_knocked_out:
            await send_serum_message(
                ctx.channel,
                title="EXECUTION ABORTED",
                description=(
                    f"{target.mention} was already at **0 HP** when the Claw "
                    "returned."
                ),
                colour=discord.Colour.dark_grey(),
            )
            return

        if result.knocked_out:
            success, error = await complete_health_knockout(
                target,
                result,
                reason="Executed by Serum W",
            )
            if not success:
                await send_serum_message(
                    ctx.channel,
                    title="SERUM W MALFUNCTION",
                    description=error or "The knockout could not be completed.",
                    colour=discord.Colour.orange(),
                )
                return

            await send_serum_message(
                ctx.channel,
                title="EXECUTION COMPLETE",
                description=(
                    f"**Final breach:** {channel_label(previous_channel)} → "
                    f"{channel_label(ctx.channel)}\n"
                    f"{target.mention} received **{damage_amount:,} damage** and "
                    f"was reduced to **0/{result.max_hp:,} HP**.\n"
                    "☠️ **They were killed by the Claw.**\n"
                    "They are muted for **5 minutes**. HP returns only after the "
                    "recovery timer ends."
                ),
                colour=discord.Colour.red(),
                gif_path=SERUM_W_DEATH_FILE,
                ping_users=True,
            )
            return

        percent = health_percentage(result.new_hp, result.max_hp)
        await send_serum_message(
            ctx.channel,
            title="SERUM W IMPACT",
            description=(
                f"**Final breach:** {channel_label(previous_channel)} → "
                f"{channel_label(ctx.channel)}\n"
                f"{target.mention} received **{damage_amount:,} damage**.\n"
                f"❤️ **{result.new_hp:,}/{result.max_hp:,} HP** — "
                f"**{percent:.1f}%**\n"
                "**The target survived the execution attempt.**"
            ),
            colour=discord.Colour.orange(),
            ping_users=True,
        )
    except discord.Forbidden:
        await ctx.send(
            "The Serum W cinematic stopped because I lost permission to send "
            "messages or files in one of the route channels.",
            delete_after=SERUM_W_MESSAGE_LIFETIME,
        )
    except discord.HTTPException as exc:
        await ctx.send(
            f"The Serum W cinematic encountered a Discord API error: `{exc}`",
            delete_after=SERUM_W_MESSAGE_LIFETIME,
        )
    finally:
        serum_w_active_guilds.discard(ctx.guild.id)


@dataclass
class RaidLobby:
    definition_key: str
    guild_id: int
    channel_id: int
    participant_ids: Set[int] = field(default_factory=set)
    created_at: float = field(default_factory=time.time)
    message: Optional[discord.Message] = None
    start_task: Optional[asyncio.Task] = None
    running: bool = False
    hard_mode: bool = False


class RaidBossMember:
    """Minimal member-like object used by the existing FighterState combat helpers."""
    _next_id = -1000

    def __init__(self, name: str):
        self.display_name = name
        self.name = name
        self.mention = f"**{name}**"
        self.bot = True
        self.id = RaidBossMember._next_id
        RaidBossMember._next_id -= 1


class RaidJoinView(discord.ui.View):
    def __init__(self, lobby: RaidLobby):
        super().__init__(timeout=RAID_JOIN_SECONDS)
        self.lobby = lobby

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.guild is None or interaction.guild.id != self.lobby.guild_id:
            await interaction.response.send_message("This raid lobby belongs to another server.", ephemeral=True)
            return False
        if interaction.user.bot:
            return False
        return True

    @discord.ui.button(label="Join Raid", style=discord.ButtonStyle.danger, emoji="⚔️")
    async def join_raid(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        key = battle_user_key(self.lobby.guild_id, interaction.user.id)
        if key in active_battle_users or key in pending_battle_users:
            await interaction.response.send_message("Finish your current battle before joining the raid.", ephemeral=True)
            return
        self.lobby.participant_ids.add(interaction.user.id)
        await interaction.response.send_message(
            f"Joined the raid. **{len(self.lobby.participant_ids)}** participant(s) are assembled.", ephemeral=True
        )

    @discord.ui.button(label="Leave Raid", style=discord.ButtonStyle.secondary, emoji="↩️")
    async def leave_raid(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        self.lobby.participant_ids.discard(interaction.user.id)
        await interaction.response.send_message(
            f"Left the raid. **{len(self.lobby.participant_ids)}** participant(s) remain.", ephemeral=True
        )


def raid_definition_from_name(value: str) -> Optional[RaidDefinition]:
    key = re.sub(r"[_-]+", " ", value.strip().lower())
    canonical = RAID_ALIASES.get(key, key.replace(" ", "_"))
    return RAID_DEFINITIONS.get(canonical)


def build_raid_boss(spec: RaidBossSpec, *, hard_mode: bool = False) -> FighterState:
    encounter_hp = int(round(spec.max_hp * (HARD_RAID_HP_MULTIPLIER if hard_mode else 1.0)))
    player = {
        "rank": "S", "trait_name": "Raid Boss", "trait_description": "Raid Boss",
        "trait_tier": "Mythic", "passive_name": "Boss Scale", "passive_description": ("Hard Boss: +3 clash on every raid roll, ordinary d20 floor 7, 1.75x HP." if hard_mode else "Raid Boss: control suppression is cleansed between raid attacks; standard boss HP/rolls."),
        "weapon_id": spec.weapon_id, "outfit_id": spec.outfit_id,
        "hp": encounter_hp, "max_hp": encounter_hp,
    }
    weapon = WEAPONS_BY_ID[spec.weapon_id]
    outfit = OUTFITS_BY_ID[spec.outfit_id]
    deck_source = spec.deck
    if spec.key == "rita":
        deck_source = random.choice((RITA_RAID_BLEED_DECK, RITA_RAID_THUMB_DECK))
    deck = [cid for cid in deck_source if cid != spec.mass_signature_id]
    if (
        weapon.unique_card_id and weapon.unique_card_id in CARDS_BY_ID
        and weapon.unique_card_id != spec.mass_signature_id
        and weapon.unique_card_id not in deck
        and spec.weapon_id not in {BLACK_SILENCE_WEAPON_ID, AGNA_WEAPON_ID, RITA_WEAPON_ID, KAYSEY_DISTORTED_WEAPON_ID}
    ):
        deck.append(weapon.unique_card_id)
    fighter = FighterState(
        member=RaidBossMember(spec.name), player=player, hp=encounter_hp, max_hp=encounter_hp,
        base_max_hp=RANK_MAX_HP["S"], healable_hp_cap=encounter_hp, rank="S",
        weapon=weapon, outfit=outfit, light=16, max_light=20, light_regen=5,
        win_light_interval=2, win_light_bonus=2, draw_pile=deck,
        singleton=(len(deck) == len(set(deck))), persistent_hp_start=encounter_hp,
        battle_start_hp=encounter_hp, raid_boss_key=spec.key, raid_damage_scale=spec.damage_scale, raid_hard_mode=hard_mode,
        prescript_clash=random.randint(3, 8),
    )
    if spec.weapon_id == GRANHIER_WEAPON_ID:
        fighter.draw_pile.append(GRANHIER_AZURE_FLAME_ID); fighter.burn = 6
    if spec.key == "rita" and deck_source == RITA_RAID_THUMB_DECK:
        fighter.ammo_fragile = fighter.ammo_burn = 3
    random.shuffle(fighter.draw_pile)
    draw_until_hand(fighter)
    if spec.weapon_id in {RED_MIST_WEAPON_ID, PURPLE_TEAR_WEAPON_ID} and weapon.unique_card_id:
        sid = weapon.unique_card_id
        if sid in fighter.draw_pile and sid not in fighter.hand:
            fighter.draw_pile.remove(sid); fighter.hand.append(sid)
    return fighter


def build_kaysey_support(*, hard_mode: bool = False) -> FighterState:
    hp = int(round(KAYSEY_SUPPORT_HP * (1.25 if hard_mode else 1.0)))
    player = {
        "rank":"S", "trait_name":"Desperate Support", "trait_description":"Undistortion support",
        "trait_tier":"Mythic", "passive_name":"I Will Reach You", "passive_description":"Allied Kaysey support.",
        "weapon_id":KAYSEY_WEAPON_ID, "outfit_id":KAYSEY_OUTFIT_ID, "hp":hp, "max_hp":hp,
    }
    fighter = FighterState(
        member=RaidBossMember("Desperate Kaysey — Support"), player=player, hp=hp, max_hp=hp,
        base_max_hp=RANK_MAX_HP["S"], healable_hp_cap=hp, rank="S",
        weapon=WEAPONS_BY_ID[KAYSEY_WEAPON_ID], outfit=OUTFITS_BY_ID[KAYSEY_OUTFIT_ID],
        light=14, max_light=18, light_regen=4, win_light_interval=2, win_light_bonus=2,
        draw_pile=list(KAYSEY_DESPERATE_DECK), persistent_hp_start=hp, battle_start_hp=hp,
        singleton=True, prescript_clash=5, kaysey_desperate=True, desperation=KAYSEY_DESPERATION_START,
        kaysey_desperate_started_action=0,
    )
    random.shuffle(fighter.draw_pile); draw_until_hand(fighter)
    return fighter

def raid_card_block_pierce(card: CombatCard) -> float:
    table = {
        "great_split_vertical_red_mist": 0.25, "great_split_horizontal": 0.30,
        "degraded_pillar": 0.30, "mirage_storm": 0.25, "raging_storm_love": 0.25,
        BLACK_SILENCE_FURIOSO_ID: 0.35, AGNA_HOLLOW_POINT_ID: 0.30,
        "zena_thick_line": 0.30, "zena_shockwave": 0.25,
        "baral_serum_w": 0.30, "baral_trisereum_cocktail": 0.25,
        RITA_UP_ID: 0.20, RITA_AND_OVER_ID: 0.25, RITA_RUSH_FORWARD_ID: 0.18,
        GRANHIER_AZURE_FLAME_ID: 0.22, GRANHIER_DRAZKHLOR_ID: 0.15,
        "r_disposal": 0.35,
    }
    if card.card_id in {"rip_space", "energy_beam"}:
        return 0.30 if card_has_tag(card, "charge_mastery_ultimate") else 0.20
    if card.card_id == "devastating_thrash" and card_has_tag(card, "charge_mastery_ultimate"):
        return 0.25
    if card.card_id == "uncanny_strike" and card_has_tag(card, "charge_mastery_ultimate"):
        return 0.22
    return table.get(card.card_id, 0.0)


def raid_effective_roll(fighter: FighterState, opponent: FighterState, card: CombatCard) -> int:
    if card.card_id == SYSTEM_LOCKED_CARD.card_id:
        if fighter.dice_locked_turns > 0:
            fighter.dice_locked_turns -= 1
        return 0

    # Raid bosses must actually roll. With 8–12 raiders, one-use clash debuffs were
    # accumulating between player attacks because the boss is not a normal clash
    # participant during the player phase. That produced absurd -20/-30 modifiers.
    # Bosses are therefore immune to dice-lock and negative clash-power suppression;
    # positive self-buffs still work. Players retain the ordinary control rules.
    if fighter.raid_boss_key:
        fighter.dice_locked_turns = 0
        fighter.next_clash_bonus = max(0, fighter.next_clash_bonus)
        fighter.temporary_clash_bonus = max(0, fighter.temporary_clash_bonus)
    elif fighter.dice_locked_turns > 0:
        fighter.dice_locked_turns -= 1
        return 0

    party_bonus = 0 if fighter.raid_boss_key else fighter.raid_party_clash_bonus
    die = clash_die_roll(fighter, card)
    hard_bonus = 0
    if fighter.raid_boss_key and fighter.raid_hard_mode:
        if not card_has_tag(card, "heavy_roll") and not card_has_tag(card, "ultimate"):
            die = max(7, die)
        hard_bonus = 3
    result = (
        die + card.clash_bonus + RANK_CLASH_BONUS[fighter.rank]
        + trait_clash_bonus(fighter, card, opponent) + weapon_clash_bonus(fighter, card, opponent)
        + party_bonus + hard_bonus
    )
    # next_clash_bonus is explicitly a one-use value in normal combat. Consume it in
    # raids as well so positive or negative momentum cannot snowball across rounds.
    fighter.next_clash_bonus = 0
    return result


def raid_power_null_roll(fighter: FighterState, card: CombatCard) -> int:
    """Printed clash + rank only. Power Lock strips gear, traits, stored power and hard-mode +3."""
    if card.card_id == SYSTEM_LOCKED_CARD.card_id:
        if fighter.dice_locked_turns > 0:
            fighter.dice_locked_turns -= 1
        return 0
    die = clash_die_roll(fighter, card)
    # Hard mode keeps its safer die floor, but the +3 Power itself is genuinely nullified.
    if fighter.raid_boss_key and fighter.raid_hard_mode and not card_has_tag(card, "heavy_roll") and not card_has_tag(card, "ultimate"):
        die = max(7, die)
    fighter.next_clash_bonus = 0
    return die + card.clash_bonus + RANK_CLASH_BONUS[fighter.rank] + (1 if card_has_tag(card, "power_lock") else 0)


def raid_clash_roll_pair(
    left: FighterState, left_card: CombatCard, right: FighterState, right_card: CombatCard, notes: Optional[List[str]] = None
) -> Tuple[int, int]:
    """Resolve a raid clash pair with literal Power Nullification semantics."""
    if card_has_tag(left_card, "power_lock") or card_has_tag(right_card, "power_lock"):
        if notes is not None:
            notes.append("🜄 **Power Nullified:** both pages use only die + printed clash + rank; gear, traits, stored clash Power and hard-mode +3 are removed. The nullifying page receives +1 edge.")
        return raid_power_null_roll(left, left_card), raid_power_null_roll(right, right_card)
    return raid_effective_roll(left, right, left_card), raid_effective_roll(right, left, right_card)


def raid_cleanse_boss_clash_suppression(boss: FighterState) -> None:
    """Prevent crowd-size from turning control into permanent boss roll deletion."""
    if not boss.raid_boss_key:
        return
    boss.next_clash_bonus = max(0, boss.next_clash_bonus)
    boss.temporary_clash_bonus = max(0, boss.temporary_clash_bonus)
    boss.dice_locked_turns = 0


def raid_apply_hit(attacker: FighterState, defender: FighterState, card: CombatCard, guild_id: int, notes: List[str], *, scale: float = 1.0) -> int:
    if card_has_tag(card, "ranged") and ranged_page_immunity(defender):
        label = "Ultrasonic Ears" if ammy_build_active(defender) else "Blue Reverberation"
        notes.append(f"🔇 **{label}:** the Ranged raid page dealt 0 damage and its on-hit payload was cancelled.")
        return 0
    damage_rank = "S" if card_has_tag(card, "s_rank_damage") else attacker.rank
    low, high = RANK_DAMAGE[damage_rank]
    raw = random.randint(low, high)
    multiplier = card.damage_multiplier * scale * (attacker.raid_damage_scale if attacker.raid_boss_key else 1.0)
    if not attacker.raid_boss_key:
        multiplier *= RAID_PLAYER_DAMAGE_MULTIPLIER.get(attacker.rank, 1.0)
        multiplier *= 1.0 + attacker.raid_party_damage_bonus
    else:
        multiplier *= RAID_BOSS_DAMAGE_MULTIPLIER.get(attacker.raid_boss_key, 1.0)
    multiplier *= trait_damage_multiplier(attacker, defender, guild_id, card)
    multiplier *= weapon_damage_multiplier(attacker, defender, card)
    multiplier *= trait_incoming_multiplier(defender)
    multiplier *= max(0.05, 1.0 + attacker.temporary_damage_bonus + attacker.next_damage_bonus - attacker.next_attack_penalty)
    attacker.next_damage_bonus = 0.0
    attacker.next_attack_penalty = 0.0
    if defender.fragile > 0:
        fragile_before = defender.fragile
        multiplier *= 1.0 + 0.10 * fragile_before
        defender.fragile = fragile_before // 2
        notes.append(f"💔 Fragile increased raid damage by {10 * fragile_before}% and decayed {fragile_before} → {defender.fragile}.")
    defending_card = card_for_player_preview(CARDS_BY_ID.get(defender.last_card_id or "prepared_mind", CARDS_BY_ID["prepared_mind"]), defender.player)
    block = min(0.80, defending_card.block_percent + trait_block_bonus(defender, defending_card) + outfit_block_bonus(defender, attacker) + defender.next_block_bonus + defender.temporary_block_bonus + 0.10 * defender.protection)
    if agna_build_active(defender):
        block = agna_convert_block_to_true_armour(defender, block)
    defender.next_block_bonus = 0.0
    if defender.protection > 0:
        defender.protection -= 1
    block = max(0.0, block - raid_card_block_pierce(card))
    damage = max(1, round(raw * multiplier * (1.0 - block)))
    if defender.raid_boss_key == "black_silence":
        if defender.raid_phase == 3 and defender.roland_soul_link > 0:
            damage = max(1, round(damage * 0.70))
            notes.append(f"🖤🤍 **Soul Connection:** {defender.roland_soul_link} link(s) reduced incoming damage by 30%.")
        elif defender.raid_phase == 4 and defender.roland_remnants > 0:
            damage = max(1, round(damage * 0.65))
            notes.append(f"🎭 **Memory Remnants:** {defender.roland_remnants} remnant(s) reduced incoming damage by 35%.")
        if defender.raid_phase == 4 and defender.roland_memory_state == "Scars" and random.random() < 0.15:
            notes.append("🩹 **Scars:** Roland blunted the direct hit completely.")
            damage = 0
    actual = 0 if damage <= 0 else inflict_fighter_damage(defender, damage, "raid", notes, card.name)
    if actual > 0:
        apply_on_hit_effects(attacker, defender, card, "raid", notes)
        if defender.raid_boss_key:
            raid_cleanse_boss_clash_suppression(defender)
        if agna_build_active(defender) and defender.agna_thorns > 0:
            reflect_pct = min(0.09, 0.03 + 0.015 * defender.agna_thorns)
            reflected = max(1, round(actual * reflect_pct))
            reflected_actual = inflict_fighter_damage(attacker, reflected, "raid", notes, "Agna Thorns", bypass_shield=True, direct=False)
            defender.agna_thorns = max(0, defender.agna_thorns - 1)
            notes.append(f"🌵 **Thorns:** reflected {reflected_actual:,} raid damage; {defender.agna_thorns} Thorn stack(s) remain.")
    return actual


def raid_force_mass_signature(boss: FighterState, spec: RaidBossSpec, round_number: int) -> bool:
    if not spec.mass_signature_id:
        return False
    # The Head duo staggers party-wide attacks: Zena fires on 4/12/20..., Baral on
    # 8/16/24.... The mass page is sequestered outside normal draw/discard circulation
    # between those rounds so it cannot accidentally fire early after a reshuffle.
    if spec.key == "zena":
        due = round_number % 8 == 4
    elif spec.key == "baral":
        due = round_number % 8 == 0
    elif spec.key == "distorted_kaysey":
        # Phase I periodically collapses the whole party. Phase II has its own
        # Desperate Kaysey Day X/Godflame mass schedule below.
        due = boss.raid_phase == 1 and round_number % 5 == 0
    else:
        due = round_number % 4 == 0
    cid = spec.mass_signature_id
    for pile in (boss.hand, boss.draw_pile, boss.discard_pile, boss.exhausted_pages, boss.pending_discards):
        while cid in pile:
            pile.remove(cid)
    if boss.active_card_id == cid:
        boss.active_card_id = None
    if due:
        boss.hand.append(cid)
    return due


def raid_choose_card(fighter: FighterState, opponent: FighterState) -> CombatCard:
    return choose_combat_card(fighter, opponent)


def raid_agna_lost_clash_damage(agna: FighterState, opponent: FighterState, card: CombatCard, guild_id: int, notes: List[str]) -> int:
    if not agna_build_active(agna) or agna.hexagrams < AGNA_RETALIATION_THRESHOLD or card.damage_multiplier <= 0 or card.card_id == SYSTEM_REST_CARD.card_id:
        return 0
    damage_rank = "S" if card_has_tag(card, "s_rank_damage") else agna.rank
    low, high = RANK_DAMAGE[damage_rank]
    raw = random.randint(low, high)
    multiplier = card.damage_multiplier * weapon_damage_multiplier(agna, opponent, card) * trait_damage_multiplier(agna, opponent, guild_id, card)
    damage = max(1, round(raw * multiplier / 3.0))
    actual = inflict_fighter_damage(opponent, damage, "raid", notes, "15-Hexagram Threshold", direct=True)
    notes.append(f"{AGNA_HEXAGRAM_ICON} **15-Hexagram Threshold:** the lost raid clash still dealt {actual:,} damage (one-third attack output).")
    return actual



def raid_kaysey_lost_clash_damage(kaysey: FighterState, opponent: FighterState, card: CombatCard, guild_id: int, notes: List[str]) -> int:
    """Desperate Captured Moment keeps half of its damage even after losing the clash."""
    if card.card_id != "kaysey_captured_moment_desperate" or not kaysey_build_active(kaysey) or card.damage_multiplier <= 0:
        return 0
    actual = raid_apply_hit(kaysey, opponent, card, guild_id, notes, scale=0.50)
    if actual:
        notes.append(f"📸 **Moment Refuses to End:** the lost clash still dealt **{actual:,}** damage at 50% output.")
    return actual


def raid_roland_clash_progress(boss: FighterState, notes: List[str]) -> None:
    if boss.raid_boss_key != "black_silence":
        return
    if boss.raid_phase == 3 and boss.roland_soul_link > 0:
        boss.roland_soul_link -= 1
        notes.append(f"🖤🤍 **Soul Connection severed:** {boss.roland_soul_link} link(s) remain.")
    elif boss.raid_phase == 4 and boss.roland_remnants > 0:
        boss.roland_remnants -= 1
        notes.append(f"🎭 **Memory remnant broken:** {boss.roland_remnants} remain.")
        if boss.roland_remnants == 0:
            boss.roland_scream_pending = True
            notes.append("📣 **All remnants broke. Scream is primed for Roland's next action.**")


def raid_roland_round_state(boss: FighterState, fighters: Dict[int, FighterState], round_number: int) -> List[str]:
    if boss.raid_boss_key != "black_silence" or boss.hp <= 0:
        return []
    lines: List[str] = []
    phase_age = max(1, round_number - max(0, boss.raid_phase_started_round) + 1)
    if boss.raid_phase == 2:
        living = [f for f in fighters.values() if f.hp > 0]
        if living:
            targets = random.sample(living, min(2, len(living)))
            for target in targets:
                target.fragile = min(6, target.fragile + 1)
            lines.append("🌫️ **Suffocating Haze:** two raiders (or all remaining) gained 1 Fragile.")
    elif boss.raid_phase == 4:
        state = ROLAND_MEMORY_STATES[(phase_age - 1) % len(ROLAND_MEMORY_STATES)]
        boss.roland_memory_state = state
        if state == "Blood":
            boss.next_block_bonus = max(boss.next_block_bonus, 0.15)
        elif state == "Gaze":
            boss.temporary_clash_bonus += 2
        elif state == "Curiosity":
            boss.light = boss.max_light
            draw_until_hand(boss)
        lines.append(f"🕯️ **Memory Cycle — {state}:** Roland shifted to the next Library memory.")
    return lines

def raid_player_attack(player: FighterState, boss: FighterState, guild_id: int) -> Tuple[str, List[str]]:
    notes: List[str] = []
    card = raid_choose_card(player, boss)
    effective = apply_card_on_use(player, boss, card, notes, "raid")
    if card_has_tag(effective, "power_lock"):
        roll = clash_die_roll(player, effective) + effective.clash_bonus + RANK_CLASH_BONUS[player.rank] + 1
        guard_roll = random.randint(12, 20) + RANK_CLASH_BONUS["S"]
        notes.append("🜄 **Power Nullified:** the raid guard's weapon/clash Power was removed; the nullifying page gets +1 edge.")
    else:
        roll = raid_effective_roll(player, boss, effective)
        guard_roll = random.randint(12, 20) + RANK_CLASH_BONUS["S"] + max(0, boss.weapon.clash_bonus // 2) + (3 if boss.raid_hard_mode else 0)
    if roll > guard_roll:
        apply_on_clash_win(player, boss, card, "raid", notes)
        apply_rank_light_on_clash_win(player, notes)
        dealt = raid_apply_hit(player, boss, effective, guild_id, notes)
        raid_cleanse_boss_clash_suppression(boss)
        raid_roland_clash_progress(boss, notes)
        line = f"⚔️ {player.member.display_name} — **{effective.name}** {roll} > {guard_roll}: **{dealt:,}** damage to {boss.member.display_name}."
    else:
        apply_on_clash_loss(player, notes)
        agna_dealt = raid_agna_lost_clash_damage(player, boss, effective, guild_id, notes)
        kaysey_dealt = raid_kaysey_lost_clash_damage(player, boss, effective, guild_id, notes)
        dealt = agna_dealt + kaysey_dealt
        suffix = ""
        if agna_dealt:
            suffix += f", Hexagrams forced **{agna_dealt:,}** damage through"
        if kaysey_dealt:
            suffix += f", Captured Moment forced **{kaysey_dealt:,}** damage through"
        line = f"🛡️ {player.member.display_name} — **{effective.name}** {roll} ≤ {guard_roll}: {boss.member.display_name} stopped the clash" + (suffix + "." if suffix else ".")
    # Player pages can apply clash suppression on-use even when the player loses the
    # guard check. With ten raiders this used to accumulate into absurd -30/-40 boss
    # power before the boss scene. Raid bosses never carry that crowd-stacked penalty.
    raid_cleanse_boss_clash_suppression(boss)
    finish_clash_state(player)
    return line, notes


def raid_kaysey_evade_success(
    target: FighterState,
    boss: FighterState,
    player_card: CombatCard,
    incoming_card: CombatCard,
    guild_id: int,
    notes: List[str],
) -> bool:
    """Kaysey keeps her Crescendo Evade identity inside raids, including True Evade."""
    if not kaysey_full_build(target):
        return False
    ordinary = min(
        0.80,
        max(0.0, player_card.dodge_percent)
        + trait_dodge_bonus(target, player_card, guild_id)
        + outfit_dodge_bonus(target, boss)
        + max(0.0, target.temporary_dodge_bonus),
    )
    anti_dodge = card_has_tag(incoming_card, "no_dodge") or incoming_card.card_id == "boundary_of_death"
    if anti_dodge:
        chance = kaysey_true_evade_chance(target, ordinary)
        if player_card.card_id == "kaysey_solve_minor_crisis_desperate":
            chance = min(0.70, chance + 0.20)
        label = "True Evade"
    else:
        chance = ordinary
        label = "Evade"
    if chance <= 0 or random.random() >= chance:
        return False
    notes.append(f"✨ **{label}:** {target.member.display_name} slipped through {incoming_card.name} ({chance:.0%}).")
    apply_on_successful_dodge(target, boss, notes)
    return True


def raid_boss_attack(boss: FighterState, target: FighterState, guild_id: int) -> Tuple[str, List[str]]:
    notes: List[str] = []
    boss_card = raid_choose_card(boss, target)
    player_card = raid_choose_card(target, boss)
    boss_eff = apply_card_on_use(boss, target, boss_card, notes, "raid")
    player_eff = apply_card_on_use(target, boss, player_card, notes, "raid")
    boss_roll, player_roll = raid_clash_roll_pair(boss, boss_eff, target, player_eff, notes)
    if boss_roll > player_roll:
        apply_on_clash_win(boss, target, boss_card, "raid", notes)
        apply_rank_light_on_clash_win(boss, notes)
        apply_on_clash_loss(target, notes)
        if raid_kaysey_evade_success(target, boss, player_eff, boss_eff, guild_id, notes):
            dealt = 0
            ghost = 0
            line = f"✨ {target.member.display_name} lost the clash to **{boss_eff.name}** {boss_roll} > {player_roll}, but Crescendo Evade avoided the hit."
        else:
            dealt = raid_apply_hit(boss, target, boss_eff, guild_id, notes)
            ghost = raid_agna_lost_clash_damage(target, boss, player_eff, guild_id, notes)
            line = f"💀 {boss.member.display_name} — **{boss_eff.name}** {boss_roll} > {player_roll}: **{dealt:,}** damage to {target.member.display_name}." + (f" Hexagram counter: **{ghost:,}**." if ghost else "")
    elif player_roll > boss_roll:
        apply_on_clash_win(target, boss, player_card, "raid", notes)
        apply_rank_light_on_clash_win(target, notes)
        apply_on_clash_loss(boss, notes)
        raid_cleanse_boss_clash_suppression(boss)
        dealt = raid_apply_hit(target, boss, player_eff, guild_id, notes, scale=0.60)
        line = f"⚡ {target.member.display_name} countered **{boss_eff.name}** {player_roll} > {boss_roll}: **{dealt:,}** counter damage."
    else:
        dealt = 0
        line = f"⚖️ {boss.member.display_name} and {target.member.display_name} tied at **{boss_roll}**."
    finish_clash_state(boss)
    finish_clash_state(target)
    return line, notes


def raid_take_specific_card(fighter: FighterState, card_id: str) -> CombatCard:
    """Consume a known hand page without letting weighted AI swap it for another page."""
    if card_id not in fighter.hand:
        return choose_combat_card(fighter, fighter)
    fighter.hand.remove(card_id)
    card = CARDS_BY_ID[card_id]
    shown = card_for_player_preview(card, fighter.player)
    fighter.active_card_id = card_id
    fighter.active_card_destination = "remove" if card_id in {RITA_UP_ID, RITA_RUSH_FORWARD_ID, RITA_AND_OVER_ID} else ("exhaust" if (card_has_tag(shown, "exhaust") or card_has_tag(shown, "mass_attack")) else "discard")
    fighter.light = max(0, fighter.light - shown.cost)
    fighter.actions_taken += 1
    fighter.page_use_counts[card_id] = fighter.page_use_counts.get(card_id, 0) + 1
    fighter.unique_cards_used.add(card_id)
    begin_card_cooldown(fighter, shown)
    fighter.previous_card_id = fighter.last_card_id
    fighter.last_card_id = card_id
    return shown


def raid_mass_attack(boss: FighterState, targets: List[FighterState], guild_id: int, mass_card_id: Optional[str] = None) -> Tuple[List[str], List[str]]:
    notes: List[str] = []
    if not targets:
        return [], notes
    available_mass = [cid for cid in boss.hand if cid in CARDS_BY_ID and card_has_tag(CARDS_BY_ID[cid], "mass_attack") and CARDS_BY_ID[cid].cost <= boss.light]
    if mass_card_id in available_mass:
        chosen_mass = mass_card_id
    elif available_mass:
        chosen_mass = max(available_mass, key=lambda cid: (CARDS_BY_ID[cid].clash_bonus, CARDS_BY_ID[cid].damage_multiplier))
    else:
        return [f"⚠️ {boss.member.display_name} prepared a mass attack but no legal mass page remained in hand."], notes
    boss_card = raid_take_specific_card(boss, chosen_mass)
    boss_eff = apply_card_on_use(boss, targets[0], boss_card, notes, "raid")
    base_roll = raid_effective_roll(boss, targets[0], boss_eff)
    lines = [f"🌊 **MASS ATTACK — {boss.member.display_name}: {boss_eff.name}** (base roll {base_roll})"]
    for target in targets:
        if target.hp <= 0:
            continue
        grabbed = chosen_mass == RITA_AND_OVER_ID and getattr(target.member, "id", None) == boss.rita_grabbed_target_id
        if grabbed:
            player_card = SYSTEM_LOCKED_CARD
            player_eff = SYSTEM_LOCKED_CARD
            player_roll = 0
            if target.dice_locked_turns > 0:
                target.dice_locked_turns -= 1
            target.actions_taken += 1
            target.previous_card_id = target.last_card_id
            target.last_card_id = SYSTEM_LOCKED_CARD.card_id
            notes.append(f"⛓️ **And Over! restraint:** {target.member.display_name} skips the action without playing a page or spending Light.")
        else:
            player_card = raid_choose_card(target, boss)
            player_eff = apply_card_on_use(target, boss, player_card, notes, "raid")
            if card_has_tag(boss_eff, "power_lock") or card_has_tag(player_eff, "power_lock"):
                boss_roll, player_roll = raid_clash_roll_pair(boss, boss_eff, target, player_eff, notes)
            else:
                player_roll = raid_effective_roll(target, boss, player_eff)
                boss_roll = max(1, base_roll + random.randint(-2, 2))
        if grabbed:
            boss_roll = max(1, base_roll + random.randint(-2, 2))
        if boss_roll > player_roll:
            apply_on_clash_win(boss, target, boss_card, "raid", notes)
            apply_rank_light_on_clash_win(boss, notes)
            apply_on_clash_loss(target, notes)
            if (not grabbed) and raid_kaysey_evade_success(target, boss, player_eff, boss_eff, guild_id, notes):
                dealt = 0
                ghost = 0
                lines.append(f"  ✨ {target.member.display_name}: {player_eff.name} **{player_roll} < {boss_roll}** — Crescendo Evade avoided the mass hit.")
            else:
                dealt = raid_apply_hit(boss, target, boss_eff, guild_id, notes, scale=0.90)
                ghost = raid_agna_lost_clash_damage(target, boss, player_eff, guild_id, notes)
                lines.append(f"  💥 {target.member.display_name}: {player_eff.name} **{player_roll} < {boss_roll}** — took **{dealt:,}**" + (f", Hexagram counter **{ghost:,}**." if ghost else "."))
        else:
            apply_on_clash_win(target, boss, player_card, "raid", notes)
            apply_rank_light_on_clash_win(target, notes)
            apply_on_clash_loss(boss, notes)
            raid_cleanse_boss_clash_suppression(boss)
            raid_roland_clash_progress(boss, notes)
            lines.append(f"  ✅ {target.member.display_name}: {player_eff.name} **{player_roll} ≥ {boss_roll}** — resisted.")
        finish_clash_state(target)
    if chosen_mass == RITA_AND_OVER_ID:
        clear_rita_and_over(boss)
    finish_clash_state(boss)
    return lines, notes


def raid_boss_attack_specific_card(
    boss: FighterState,
    target: FighterState,
    guild_id: int,
    card_id: str,
    *,
    label: Optional[str] = None,
) -> Tuple[str, List[str]]:
    """Resolve one forced boss page while preserving the normal clash/card lifecycle."""
    notes: List[str] = []
    card = CARDS_BY_ID[card_id]
    if card_id not in boss.hand:
        # Generated/encounter pages are allowed to enter hand here, but never become
        # permanent deck copies. The staging system moves them normally after use.
        boss.hand.append(card_id)
    boss_card = raid_take_specific_card(boss, card_id)
    player_card = raid_choose_card(target, boss)
    boss_eff = apply_card_on_use(boss, target, boss_card, notes, "raid")
    player_eff = apply_card_on_use(target, boss, player_card, notes, "raid")
    boss_roll, player_roll = raid_clash_roll_pair(boss, boss_eff, target, player_eff, notes)
    prefix = label or boss_eff.name
    if boss_roll > player_roll:
        apply_on_clash_win(boss, target, boss_card, "raid", notes)
        apply_rank_light_on_clash_win(boss, notes)
        apply_on_clash_loss(target, notes)
        if raid_kaysey_evade_success(target, boss, player_eff, boss_eff, guild_id, notes):
            dealt = 0
            ghost = 0
            line = f"✨ {target.member.display_name} lost the clash to **{prefix}** {boss_roll} > {player_roll}, but Crescendo Evade avoided the hit."
        else:
            dealt = raid_apply_hit(boss, target, boss_eff, guild_id, notes)
            ghost = raid_agna_lost_clash_damage(target, boss, player_eff, guild_id, notes)
            line = f"💀 {boss.member.display_name} — **{prefix}** {boss_roll} > {player_roll}: **{dealt:,}** damage to {target.member.display_name}." + (f" Hexagram counter: **{ghost:,}**." if ghost else "")
    elif player_roll > boss_roll:
        apply_on_clash_win(target, boss, player_card, "raid", notes)
        apply_rank_light_on_clash_win(target, notes)
        apply_on_clash_loss(boss, notes)
        raid_cleanse_boss_clash_suppression(boss)
        dealt = raid_apply_hit(target, boss, player_eff, guild_id, notes, scale=0.60)
        line = f"⚡ {target.member.display_name} countered **{prefix}** {player_roll} > {boss_roll}: **{dealt:,}** counter damage."
    else:
        line = f"⚖️ {boss.member.display_name} and {target.member.display_name} tied at **{boss_roll}** during {prefix}."
    finish_clash_state(boss)
    finish_clash_state(target)
    return line, notes



def raid_boss_multi_target_attack(
    boss: FighterState,
    targets: List[FighterState],
    guild_id: int,
    *,
    card_id: Optional[str] = None,
    label: Optional[str] = None,
) -> Tuple[List[str], List[str], Dict[int, int]]:
    """One boss page threatens several targets without charging its cost/action repeatedly."""
    notes: List[str] = []
    contributions: Dict[int, int] = {}
    targets = [t for t in targets if t.hp > 0]
    if not targets:
        return [], notes, contributions
    if card_id is not None:
        if card_id not in boss.hand:
            boss.hand.append(card_id)
        boss_card = raid_take_specific_card(boss, card_id)
    else:
        boss_card = raid_choose_card(boss, targets[0])
    if boss_card.card_id == SYSTEM_REST_CARD.card_id:
        finish_clash_state(boss)
        return [f"💨 {boss.member.display_name} could not afford an attack and caught breath."], notes, contributions
    boss_eff = apply_card_on_use(boss, targets[0], boss_card, notes, "raid")
    base_roll = raid_effective_roll(boss, targets[0], boss_eff)
    title = label or boss_eff.name
    lines = [f"🎯 **MULTI-TARGET — {boss.member.display_name}: {title}** threatens {len(targets)} raider(s) (base roll {base_roll})."]
    boss_won_any = False
    for target in targets:
        player_card = raid_choose_card(target, boss)
        player_eff = apply_card_on_use(target, boss, player_card, notes, "raid")
        if card_has_tag(boss_eff, "power_lock") or card_has_tag(player_eff, "power_lock"):
            boss_roll, player_roll = raid_clash_roll_pair(boss, boss_eff, target, player_eff, notes)
        else:
            player_roll = raid_effective_roll(target, boss, player_eff)
            boss_roll = max(1, base_roll + random.randint(-2, 2))
        if boss_roll > player_roll:
            boss_won_any = True
            apply_on_clash_win(boss, target, boss_card, "raid", notes)
            apply_on_clash_loss(target, notes)
            if raid_kaysey_evade_success(target, boss, player_eff, boss_eff, guild_id, notes):
                dealt = 0
                ghost = 0
                lines.append(f"  ✨ {target.member.display_name}: {player_eff.name} **{player_roll} < {boss_roll}** — Crescendo Evade avoided the hit.")
            else:
                dealt = raid_apply_hit(boss, target, boss_eff, guild_id, notes, scale=0.78)
                ghost = raid_agna_lost_clash_damage(target, boss, player_eff, guild_id, notes)
                lines.append(f"  💥 {target.member.display_name}: {player_eff.name} **{player_roll} < {boss_roll}** — took **{dealt:,}**" + (f", Hexagram counter **{ghost:,}**." if ghost else "."))
        elif player_roll > boss_roll:
            apply_on_clash_win(target, boss, player_card, "raid", notes)
            apply_rank_light_on_clash_win(target, notes)
            apply_on_clash_loss(boss, notes)
            raid_cleanse_boss_clash_suppression(boss)
            dealt = raid_apply_hit(target, boss, player_eff, guild_id, notes, scale=0.35)
            if dealt:
                contributions[getattr(target.member, "id", -1)] = contributions.get(getattr(target.member, "id", -1), 0) + dealt
            raid_roland_clash_progress(boss, notes)
            lines.append(f"  ⚡ {target.member.display_name}: **{player_roll} > {boss_roll}** — countered for **{dealt:,}**.")
        else:
            lines.append(f"  ⚖️ {target.member.display_name}: tied at **{boss_roll}**.")
        finish_clash_state(target)
    if boss_won_any:
        apply_rank_light_on_clash_win(boss, notes)
    finish_clash_state(boss)
    return lines, notes, contributions

def raid_rita_wildcard_attack(boss: FighterState, target: FighterState, guild_id: int) -> Tuple[str, List[str]]:
    """Every third round Rita borrows an S-rank page outside her own arsenal and overclocks it."""
    excluded = set(RITA_RAID_BLEED_DECK) | set(RITA_RAID_THUMB_DECK) | {RITA_UP_ID, RITA_AND_OVER_ID, RITA_RUSH_FORWARD_ID, RITA_EGO_ID}
    pool = [
        card for card in COMBAT_CARDS
        if card.rank == "S"
        and card.card_id not in excluded
        and not card_has_tag(card, "raid")
        and not card_has_tag(card, "mass_attack")
        and not card_has_tag(card, "manifest")
        and card.card_id != SYSTEM_REST_CARD.card_id
    ]
    if not pool:
        return raid_boss_attack(boss, target, guild_id)
    borrowed = random.choice(pool)
    boosted = replace(
        borrowed,
        cost=0,
        clash_bonus=borrowed.clash_bonus + 5,
        damage_multiplier=borrowed.damage_multiplier + 0.45,
        block_percent=min(0.80, borrowed.block_percent + 0.10),
        dodge_percent=min(0.70, borrowed.dodge_percent + 0.10),
        tags=tuple(dict.fromkeys((*borrowed.tags, "heavy_roll", "rita_wildcard"))),
    )
    notes: List[str] = [f"🎲 **Capo's Repertoire:** Rita borrowed {borrowed.name} and overclocked every roll/modifier."]
    player_card = raid_choose_card(target, boss)
    player_eff = apply_card_on_use(target, boss, player_card, notes, "raid")
    boss.actions_taken += 1
    boss.previous_card_id = boss.last_card_id
    boss.last_card_id = borrowed.card_id
    boss_roll, player_roll = raid_clash_roll_pair(boss, boosted, target, player_eff, notes)
    if boss_roll > player_roll:
        apply_on_clash_win(boss, target, borrowed, "raid", notes)
        apply_rank_light_on_clash_win(boss, notes)
        apply_on_clash_loss(target, notes)
        dealt = raid_apply_hit(boss, target, boosted, guild_id, notes)
        line = f"🎲 Rita's borrowed **{borrowed.name}** {boss_roll} > {player_roll}: **{dealt:,}** damage to {target.member.display_name}."
    else:
        apply_on_clash_win(target, boss, player_card, "raid", notes)
        apply_rank_light_on_clash_win(target, notes)
        apply_on_clash_loss(boss, notes)
        raid_cleanse_boss_clash_suppression(boss)
        dealt = raid_apply_hit(target, boss, player_eff, guild_id, notes, scale=0.60) if player_roll > boss_roll else 0
        line = f"🎲 {target.member.display_name} resisted Rita's borrowed **{borrowed.name}** ({player_roll} ≥ {boss_roll})" + (f" and dealt **{dealt:,}** counter damage." if dealt else ".")
    finish_clash_state(boss)
    finish_clash_state(target)
    return line, notes


def raid_rita_friendly_fire_due(boss: FighterState, round_number: int) -> bool:
    if boss.raid_boss_key != "rita" or boss.raid_phase < 2 or boss.raid_phase_started_round < 0:
        return False
    elapsed = round_number - boss.raid_phase_started_round
    return elapsed == 0 or (elapsed > 0 and elapsed % 3 == 0)


def raid_rita_forced_friendly_fire(
    fighters: Dict[int, FighterState],
    boss: FighterState,
    guild_id: int,
) -> List[str]:
    living = [f for f in fighters.values() if f.hp > 0]
    if len(living) < 2:
        return ["⛓️ **Silver Chain Compulsion:** no second living raider exists to target."]
    lines = ["⛓️ **SILVER CHAIN COMPULSION — every raider is forced to target another raider.**"]
    # Snapshot attackers so somebody killed early in the sequence does not take a later
    # action. Crowded raids create more friendly-fire clashes by design.
    for attacker in list(living):
        if attacker.hp <= 0:
            continue
        candidates = [f for f in fighters.values() if f.hp > 0 and f is not attacker]
        if not candidates:
            break
        target = random.choice(candidates)
        notes: List[str] = []
        attack_card = raid_choose_card(attacker, target)
        defend_card = raid_choose_card(target, attacker)
        attack_eff = apply_card_on_use(attacker, target, attack_card, notes, "raid")
        defend_eff = apply_card_on_use(target, attacker, defend_card, notes, "raid")
        attack_roll, defend_roll = raid_clash_roll_pair(attacker, attack_eff, target, defend_eff, notes)
        if attack_roll > defend_roll:
            # Party formation does not protect the party from the E.G.O's compulsion.
            saved_reduction = target.raid_party_direct_reduction
            target.raid_party_direct_reduction = 0.0
            dealt = raid_apply_hit(attacker, target, attack_eff, guild_id, notes, scale=0.60)
            target.raid_party_direct_reduction = saved_reduction
            apply_on_clash_win(attacker, target, attack_card, "raid", notes)
            apply_on_clash_loss(target, notes)
            lines.append(f"  🩸 {attacker.member.display_name} → {target.member.display_name}: **{dealt:,}** friendly-fire damage ({attack_roll}>{defend_roll}).")
        else:
            apply_on_clash_win(target, attacker, defend_card, "raid", notes)
            apply_on_clash_loss(attacker, notes)
            lines.append(f"  🛡️ {target.member.display_name} resisted {attacker.member.display_name} ({defend_roll}≥{attack_roll}).")
        finish_clash_state(attacker)
        finish_clash_state(target)
    return lines


def raid_granhier_river_event(
    fighters: Dict[int, FighterState],
    boss: FighterState,
    guild_id: int,
    round_number: int,
) -> List[str]:
    if boss.raid_boss_key != "granhier" or boss.granhier_river_appeared or round_number < 2:
        return []
    # Random entrance with a soft guarantee by round 7 so the mechanic actually appears.
    if round_number < 7 and random.random() >= RIVER_APPEAR_CHANCE:
        return []
    living = [f for f in fighters.values() if f.hp > 0]
    if not living:
        return []
    boss.granhier_river_appeared = True
    attacker = random.choice(living)
    river_player = {
        "rank": "E", "trait_name": "River", "trait_description": "NPC",
        "trait_tier": "Common", "passive_name": "STOP!", "passive_description": "Please stop.",
        "weapon_id": "office_baton", "outfit_id": "threadbare_office_suit",
        "hp": RIVER_MAX_HP, "max_hp": RIVER_MAX_HP,
    }
    river = FighterState(
        member=RaidBossMember("River"), player=river_player, hp=RIVER_MAX_HP, max_hp=RIVER_MAX_HP,
        base_max_hp=RIVER_MAX_HP, healable_hp_cap=RIVER_MAX_HP, rank="E",
        weapon=WEAPONS_BY_ID["office_baton"], outfit=OUTFITS_BY_ID["threadbare_office_suit"],
        light=3, max_light=4, light_regen=1, draw_pile=["prepared_mind"],
        persistent_hp_start=RIVER_MAX_HP, battle_start_hp=RIVER_MAX_HP,
    )
    card = raid_choose_card(attacker, river)
    notes: List[str] = []
    effective = apply_card_on_use(attacker, river, card, notes, "raid")
    # The accidental attack is not a clash; River appears directly in its path.
    dealt = raid_apply_hit(attacker, river, effective, guild_id, notes, scale=0.65)
    finish_clash_state(attacker)
    lines = [
        "🫧 **RIVER APPEARS — \"STOP!\"**",
        f"  ⚠️ {attacker.member.display_name}'s **{effective.name}** struck River for **{dealt:,}** ({max(0, river.hp):,}/{RIVER_MAX_HP} HP).",
    ]
    if river.hp <= 0:
        boss.granhier_river_dead = True
        boss.granhier_enraged_azure = True
        boss.next_clash_bonus += 4
        boss.next_damage_bonus += 0.35
        if GRANHIER_AZURE_FLAME_ID not in boss.hand:
            boss.hand.append(GRANHIER_AZURE_FLAME_ID)
        lines.append("  🐉 **River died. Granhier stops holding back.** Her next action is forced Azure Flame; if it lands, it burns away **30% max HP** once.")
    else:
        lines.append("  💨 River survives and retreats before another attack can reach her.")
    return lines


def raid_phase_transition(spec: RaidBossSpec, boss: FighterState, round_number: int) -> Optional[str]:
    # Black Silence uses four top-level encounter states instead of the generic two-phase
    # helper. Rita is intentionally left on her existing raid tuning.
    if spec.key == "black_silence":
        transition = None
        if boss.raid_phase == 1 and boss.hp <= boss.max_hp * 0.75:
            boss.raid_phase = 2
            boss.raid_phase_started_round = round_number
            rebuild_character_deck(boss, list(ROLAND_PHASE2_DECK), include_signature=False)
            boss.black_silence_used_pages.clear()
            boss.black_silence_furioso_generated = False
            heal_fighter(boss, max(1, math.ceil(boss.max_hp * 0.06)), [], "Suffocating Haze")
            transition = "🌫️ **PHASE II — SUFFOCATING HAZE.** Roland's shape collapses into the smoke-blackened monster; Gnaw/Shredding Flesh replace the Workshop rotation."
        elif boss.raid_phase == 2 and boss.hp <= boss.max_hp * 0.50:
            boss.raid_phase = 3
            boss.raid_phase_started_round = round_number
            boss.roland_soul_link = 4
            rebuild_character_deck(boss, list(ROLAND_PHASE3_DECK), include_signature=False)
            heal_fighter(boss, max(1, math.ceil(boss.max_hp * 0.07)), [], "Soul Connection")
            transition = "🖤🤍 **PHASE III — ROLAND & ANGELICA.** Soul Connection forms with **4 links**; while links remain, incoming raid damage is reduced. Win clashes to sever them."
        elif boss.raid_phase == 3 and boss.hp <= boss.max_hp * 0.25:
            boss.raid_phase = 4
            boss.raid_phase_started_round = round_number
            boss.roland_soul_link = 0
            boss.roland_remnants = 4
            boss.roland_scream_pending = False
            boss.roland_memory_state = "Scars"
            rebuild_character_deck(boss, list(ROLAND_PHASE4_DECK), include_signature=False)
            heal_fighter(boss, max(1, math.ceil(boss.max_hp * 0.08)), [], "Gone Angels")
            transition = "🎭 **PHASE IV — GONE ANGELS.** Roland cycles the Library's memories behind **4 remnants**. Break the remnants before Furioso and survive the Scream that follows."
        if transition:
            boss.light = boss.max_light
            boss.protection = min(3, boss.protection + 1)
        return transition

    if boss.raid_phase >= 2 or spec.phase_two_ratio is None or boss.hp > boss.max_hp * spec.phase_two_ratio:
        return None
    trigger_ratio = boss.hp / max(1, boss.max_hp)
    boss.raid_phase = 2
    boss.raid_phase_started_round = round_number
    boss.light = boss.max_light
    boss.protection = min(3, boss.protection + 1)
    if spec.key == "red_mist":
        boss.red_mist_ego = True
        boss.red_mist_manifest_added = True
        rebuild_character_deck(boss, list(RED_MIST_LOCKED_DECK), include_signature=False)
        for cid in ("great_split_vertical_red_mist", "great_split_horizontal"):
            if cid not in boss.hand:
                boss.hand.append(cid)
        heal_fighter(boss, max(1, math.ceil(boss.max_hp * 0.08)), [], "Raid E.G.O Manifestation")
    elif spec.key == "xiao":
        boss.xiao_ego = True
        boss.xiao_manifest_added = True
        rebuild_character_deck(boss, list(XIAO_EGO_DECK), include_signature=False)
        if "raging_storm_love" not in boss.hand:
            boss.hand.append("raging_storm_love")
        heal_fighter(boss, max(1, math.ceil(boss.max_hp * 0.06)), [], "Iron Lotus Manifestation")
    elif spec.key == "rita":
        clear_rita_and_over(boss)
        boss.rita_ego = True
        boss.rita_manifest_added = True
        heal_fighter(boss, max(1, math.ceil(boss.max_hp * 0.15)), [], "Silver Chain E.G.O")
        boss.next_clash_bonus += 2
        boss.next_damage_bonus += 0.20
    return f"🌑 **PHASE II — {spec.phase_two_name or boss.member.display_name}** manifested at {trigger_ratio:.0%} HP. Light refilled and the boss entered its second-state rules."



def raid_apply_team_auras(
    fighters: Dict[int, FighterState],
    round_number: int,
    lines: List[str],
    *,
    preserve_legacy_formation: bool = False,
) -> None:
    living = [f for f in fighters.values() if f.hp > 0]
    if not living:
        return
    starting_count = max(1, len(fighters))
    alive_count = len(living)
    starting_allies = max(0, starting_count - 1)
    if preserve_legacy_formation:
        # Rita raid is explicitly frozen at its old tuning for this hotfix.
        allies = max(0, alive_count - 1)
        coordination_clash = min(10, allies * 2)
        coordination_damage = min(0.50, allies * 0.10)
        coordination_reduction = min(0.28, allies * 0.04)
    else:
        survival_ratio = alive_count / starting_count
        full_clash = min(10, starting_allies * 2)
        full_damage = min(0.50, starting_allies * 0.10)
        full_reduction = min(0.28, starting_allies * 0.04)
        coordination_clash = max(0, round(full_clash * survival_ratio))
        coordination_damage = full_damage * survival_ratio
        coordination_reduction = full_reduction * survival_ratio
    for ally in living:
        ally.raid_party_clash_bonus = coordination_clash
        ally.raid_party_damage_bonus = coordination_damage
        ally.raid_party_direct_reduction = coordination_reduction
    for fighter in fighters.values():
        if fighter.hp <= 0:
            fighter.raid_party_clash_bonus = 0
            fighter.raid_party_damage_bonus = 0.0
            fighter.raid_party_direct_reduction = 0.0
    if starting_count > 1:
        mode = "legacy Rita formation" if preserve_legacy_formation else f"{alive_count}/{starting_count} alive"
        lines.append(
            f"🤝 **Raid Formation ({mode}):** +{coordination_clash} clash, +{coordination_damage:.0%} damage, "
            f"{coordination_reduction:.0%} direct-hit reduction."
        )

    traits = [str(f.player.get("trait_name", "")) for f in living]
    if "Raid Captain" in traits:
        for ally in living:
            ally.temporary_clash_bonus += 1
            if round_number % 4 == 0:
                ally.next_damage_bonus += 0.15
        lines.append("🎖️ **Command Aura:** Raid Captain granted +1 clash to the living party" + (" and +15% next-hit damage." if round_number % 4 == 0 else "."))
    callers = traits.count("Zwei Formation Caller")
    if callers:
        for ally in living:
            ally.next_block_bonus = min(0.35, ally.next_block_bonus + min(0.15, 0.05 * callers))
            if round_number % 4 == 0:
                ally.protection = min(3, ally.protection + 1)
        lines.append("🛡️ **Interlocking Guard:** the raid line gained shared Block" + (" and Protection." if round_number % 4 == 0 else "."))
    if "Emergency Quartermaster" in traits and round_number % 3 == 0:
        for ally in living:
            ally.light = min(ally.max_light, ally.light + 1)
        lines.append("🎒 **Shared Reserves:** every living raider restored 1 Light.")
    if "Combat Relay" in traits and round_number % 3 == 0:
        for ally in living:
            ally.next_clash_bonus = min(6, ally.next_clash_bonus + 1)
            ally.next_damage_bonus += 0.10
        lines.append("🔁 **Pass It On:** every living raider gained +1 clash and +10% next-hit damage.")
    if "Weaponized Optimism" in traits and round_number % 4 == 0:
        target = min(living, key=lambda f: f.hp / max(1, f.max_hp))
        target.light = min(target.max_light, target.light + 1)
        lines.append(f"☀️ **It Will Be Fine:** restored 1 Light to {target.member.display_name}.")
    if "Golden Retriever with a Knife" in traits and round_number % 4 == 0:
        target = min(living, key=lambda f: f.hp / max(1, f.max_hp))
        healed = heal_fighter(target, max(1, math.ceil(target.max_hp * 0.02)), [], "Pack Energy")
        if healed:
            lines.append(f"🐕 **Pack Energy:** shared a {healed:,} HP heal with {target.member.display_name}.")
    relay_sources = [f for f in living if str(f.player.get("trait_name", "")) == "R Corp Tactical Relay" and f.charge >= 11]
    commander_sources = [f for f in living if f.outfit.outfit_id == NIKOLAI_OUTFIT_ID and f.charge >= 11]
    if round_number % 3 == 0 and (relay_sources or commander_sources):
        shared = min(0.15, 0.05 * (len(relay_sources) + len(commander_sources)))
        for ally in living:
            ally.next_damage_bonus += shared
        lines.append(f"📡 **R Corp Tactical Relay:** charged command units granted the living party +{shared:.0%} next-hit damage.")




def raid_apply_end_round_support(fighters: Dict[int, FighterState], lines: List[str]) -> None:
    living = [f for f in fighters.values() if f.hp > 0]
    medics = [f for f in living if str(f.player.get("trait_name", "")) == "Field Medic with Poor Boundaries"]
    if medics and living:
        target = min(living, key=lambda f: f.hp / max(1, f.max_hp))
        amount = max(1, math.ceil(target.max_hp * min(0.10, 0.05 * len(medics))))
        healed = heal_fighter(target, amount, [], "Raid Triage")
        if healed:
            lines.append(f"🩺 **Triage Without Permission:** healed {target.member.display_name} for {healed:,} HP.")


def raid_apply_death_rally(fighters: Dict[int, FighterState], alive_before: Set[int], lines: List[str]) -> None:
    dead_now = [uid for uid in alive_before if uid in fighters and fighters[uid].hp <= 0]
    if not dead_now:
        return
    living = [f for f in fighters.values() if f.hp > 0]
    if not any(str(f.player.get("trait_name", "")) == "Living Banner" for f in living):
        return
    for _ in dead_now:
        for ally in living:
            ally.light = min(ally.max_light, ally.light + 2)
            ally.protection = min(3, ally.protection + 1)
            ally.next_damage_bonus += 0.20
    lines.append(f"🚩 **Rally the Survivors:** {len(dead_now)} ally death(s) restored 2 Light, 1 Protection and +20% next-hit damage per loss to every survivor.")


async def award_raid_rewards(
    definition: RaidDefinition,
    members: List[discord.Member],
    fighters: Dict[int, FighterState],
    victory: bool,
    raid_damage: Dict[int, int],
    *,
    hard_mode: bool = False,
) -> List[str]:
    lines: List[str] = []
    total_damage = max(1, sum(max(0, raid_damage.get(m.id, 0)) for m in members))
    expected_share = 1.0 / max(1, len(members))
    for member in members:
        fighter = fighters.get(member.id)
        survived = fighter is not None and fighter.hp > 0
        dealt = max(0, raid_damage.get(member.id, 0))
        share = dealt / total_damage
        relative_impact = share / expected_share if expected_share > 0 else 1.0
        # Contribution matters, but participation always preserves a meaningful floor.
        xp_mult = max(0.70, min(1.35, 0.78 + 0.32 * relative_impact))
        ticket_mult = max(0.80, min(1.25, 0.86 + 0.22 * relative_impact))
        if hard_mode:
            xp_mult *= HARD_RAID_REWARD_MULTIPLIER
            ticket_mult *= HARD_RAID_REWARD_MULTIPLIER

        if victory:
            rolled_pool = random.randint(RAID_POOL_TICKET_MIN, RAID_POOL_TICKET_MAX)
            if survived:
                base_pool, base_unique, base_xp = rolled_pool, RAID_UNIQUE_TICKETS, RAID_XP_WIN_SURVIVE
            else:
                base_pool, base_unique, base_xp = max(1, rolled_pool // 2), max(1, RAID_UNIQUE_TICKETS // 2), RAID_XP_WIN_DEAD
        elif survived:
            base_pool, base_unique, base_xp = RAID_LOSS_SURVIVE_POOL_TICKETS, RAID_LOSS_SURVIVE_UNIQUE_TICKETS, RAID_XP_LOSS_SURVIVE
        else:
            base_pool, base_unique, base_xp = RAID_LOSS_DEAD_POOL_TICKETS, RAID_LOSS_DEAD_UNIQUE_TICKETS, RAID_XP_LOSS_DEAD

        pool = max(1, round(base_pool * ticket_mult))
        unique = max(1, round(base_unique * max(0.80, min(1.20, ticket_mult))))
        xp = max(500, round(base_xp * xp_mult / 100) * 100)
        balance = await add_reroll_credits(member, pool)
        unique_balance = await add_unique_tickets(member, unique)
        xp_stats = await record_arena_xp_result(member, xp, "raid", "win" if victory else "loss")

        loot: List[str] = []
        if victory:
            for boss in definition.bosses:
                if hard_mode:
                    # HARD clears guarantee both identity drops to every participant,
                    # even fallen raiders; the encounter itself is the premium gate.
                    loot.append("⚔️ " + await grant_inventory_gear(member, "weapon", boss.loot_weapon_id))
                    loot.append("🧥 " + await grant_inventory_gear(member, "outfit", boss.loot_outfit_id))
                elif survived:
                    if random.random() < RAID_LOOT_CHANCE:
                        loot.append("⚔️ " + await grant_inventory_gear(member, "weapon", boss.loot_weapon_id))
                    if random.random() < RAID_LOOT_CHANCE:
                        loot.append("🧥 " + await grant_inventory_gear(member, "outfit", boss.loot_outfit_id))
        loot_text = "; ".join(loot) if loot else ("no equipment dropped" if victory and survived else "no equipment eligibility")
        lines.append(
            f"{member.mention}: **{pool} Pool** (bal {balance}) + **{unique} Unique** (bal {unique_balance}) + "
            f"**{xp:,} XP** (net {xp_stats['net_xp']:+,}) — **{share:.1%} tracked impact**, "
            f"{'survived' if survived else 'fell'}; {loot_text}."
        )
    return lines


async def run_raid_encounter(lobby: RaidLobby) -> None:
    global active_raid
    definition = RAID_DEFINITIONS[lobby.definition_key]
    guild = bot.get_guild(lobby.guild_id)
    channel = bot.get_channel(lobby.channel_id)
    if guild is None or channel is None:
        active_raid = None
        return
    members = [guild.get_member(uid) for uid in list(lobby.participant_ids)]
    members = [m for m in members if isinstance(m, discord.Member) and not m.bot]
    if not members:
        await channel.send("⚠️ The raid expired because nobody joined.")
        active_raid = None
        return

    # Wait briefly if an already-running normal battle happens to overlap the five-minute lobby.
    wait_cycles = 0
    while guild.id in active_battle_guilds and wait_cycles < 12:
        await asyncio.sleep(10)
        wait_cycles += 1
    if guild.id in active_battle_guilds:
        await channel.send("⚠️ Raid start aborted because another automatic battle never released the server combat lock.")
        active_raid = None
        return

    lobby.running = True
    active_battle_guilds.add(guild.id)
    fighters: Dict[int, FighterState] = {}
    for member in members:
        key = battle_user_key(guild.id, member.id)
        active_battle_users.add(key)
        try:
            fighters[member.id] = await build_fighter(member, "raid")
        except Exception:
            active_battle_users.discard(key)
    members = [m for m in members if m.id in fighters]
    bosses = [(spec, build_raid_boss(spec, hard_mode=lobby.hard_mode)) for spec in definition.bosses]
    kaysey_support: Optional[FighterState] = build_kaysey_support(hard_mode=lobby.hard_mode) if definition.key == "distorted_kaysey" else None
    raid_damage: Dict[int, int] = {member.id: 0 for member in members}
    death_round: Dict[int, int] = {}
    death_order: List[int] = []
    final_round_number = 0

    def capture_raid_deaths(round_number: int) -> None:
        for member in members:
            fighter = fighters.get(member.id)
            if fighter is not None and fighter.hp <= 0 and member.id not in death_round:
                death_round[member.id] = round_number
                death_order.append(member.id)

    start = discord.Embed(
        title=f"☠️ {'HARD ' if lobby.hard_mode else ''}RAID START — {definition.title}",
        description=(
            f"**Participants:** {len(members)}\n"
            + "\n".join(f"• {boss.member.display_name}: **{boss.hp:,} HP**" for _, boss in bosses)
            + "\n\nDead participants remain dead for the rest of this raid. Raid HP is battle-local and does not overwrite persistent HP."
        ),
        colour=discord.Colour.dark_red(),
    )
    await channel.send(embed=start)

    if definition.key == "distorted_kaysey":
        support_art = RAID_ART_DIRECTORY / "desperate_kaysey.png"
        support_embed = discord.Embed(
            title="🤍 ALLIED SUPPORT — DESPERATE KAYSEY",
            description="Desperate Kaysey is fighting beside the raid from the opening scene. The party is trying to undistort the shell, not simply erase it.",
            colour=discord.Colour.light_grey(),
        )
        if support_art.exists():
            support_file = discord.File(support_art, filename=support_art.name)
            support_embed.set_image(url=f"attachment://{support_art.name}")
            await channel.send(embed=support_embed, file=support_file)
        else:
            await channel.send(embed=support_embed)
        opening_theme = RAID_THEME_DIRECTORY / "kaysey_distorted_theme.mp3"
        if opening_theme.exists():
            await channel.send(
                "🎵 **Distorted Kaysey Theme — Mili: To Your Oblivion**\nYou have **3 seconds** to mute/stop the attachment before combat begins.",
                file=discord.File(opening_theme, filename=opening_theme.name),
            )
            await asyncio.sleep(3.0)

    victory = False
    try:
        for round_number in range(1, RAID_MAX_ROUNDS + 1):
            final_round_number = round_number
            living_players = [f for f in fighters.values() if f.hp > 0]
            living_bosses = [(spec, b) for spec, b in bosses if b.hp > 0]
            if not living_players or not living_bosses:
                victory = bool(living_players and not living_bosses)
                break
            round_lines: List[str] = []
            alive_before = {uid for uid, f in fighters.items() if f.hp > 0}
            raid_apply_team_auras(fighters, round_number, round_lines, preserve_legacy_formation=(definition.key == "silver_chain"))

            # Player phase: each survivor attacks the most wounded living boss by HP ratio.
            for player in living_players:
                living_bosses = [(spec, b) for spec, b in bosses if b.hp > 0]
                if not living_bosses:
                    break
                spec, target = min(living_bosses, key=lambda sb: sb[1].hp / max(1, sb[1].max_hp))
                boss_hp_before = target.hp
                line, _ = raid_player_attack(player, target, guild.id)
                raid_damage[player.member.id] += max(0, boss_hp_before - target.hp)
                round_lines.append(line)

            # Desperate Kaysey is the raid's allied support during the Distorted shell.
            # Her damage is deliberately not credited to any player for impact rewards.
            if definition.key == "distorted_kaysey" and kaysey_support is not None and kaysey_support.hp > 0:
                phase_one_targets = [(spec, b) for spec, b in bosses if b.hp > 0 and b.raid_phase == 1]
                if phase_one_targets:
                    spec, target = phase_one_targets[0]
                    support_line, _ = raid_player_attack(kaysey_support, target, guild.id)
                    round_lines.append("🤍 **Support:** " + support_line)

            # Distorted Kaysey stops at 10 HP. Then the ally steps forward and becomes
            # the true second-phase boss: Desperate Kaysey with 2.5M base HP.
            if definition.key == "distorted_kaysey":
                for spec, boss in bosses:
                    if spec.key == "distorted_kaysey" and boss.kaysey_transition_pending and boss.raid_phase == 1:
                        boss.kaysey_transition_pending = False
                        boss.raid_phase = 2
                        boss.member = RaidBossMember("Desperate Kaysey")
                        boss.weapon = WEAPONS_BY_ID[KAYSEY_WEAPON_ID]
                        boss.outfit = OUTFITS_BY_ID[KAYSEY_OUTFIT_ID]
                        boss.player["weapon_id"] = KAYSEY_WEAPON_ID
                        boss.player["outfit_id"] = KAYSEY_OUTFIT_ID
                        boss.max_hp = int(round(KAYSEY_DISTORTED_PHASE_TWO_HP * (HARD_RAID_HP_MULTIPLIER if lobby.hard_mode else 1.0)))
                        boss.base_max_hp = RANK_MAX_HP["S"]
                        boss.healable_hp_cap = boss.max_hp
                        boss.hp = boss.max_hp
                        boss.max_light = 22
                        boss.light = 22
                        boss.light_regen = 6
                        boss.raid_damage_scale = max(boss.raid_damage_scale, 0.96)
                        boss.kaysey_desperate = True
                        boss.desperation = KAYSEY_DESPERATION_START
                        boss.kaysey_desperate_started_action = boss.actions_taken
                        boss.kaysey_true_evade_bonus = 0.20
                        boss.kaysey_will_succeed_used = False
                        boss.kaysey_will_succeed_pending = False
                        rebuild_character_deck(boss, list(KAYSEY_RAID_DESPERATE_DECK), include_signature=False)
                        kaysey_support = None
                        transition = "🕰️ **Distorted Kaysey froze at 10 HP. Desperate Kaysey stepped forward… and turned on the raid. The first fight was only the shell. The real undistortion begins now.**"
                        round_lines.append(transition)
                        art = RAID_ART_DIRECTORY / "desperate_kaysey.png"
                        if art.exists():
                            e = discord.Embed(title="⚔️ PHASE II — DESPERATE KAYSEY", description=transition + f"\n\n**HP: {boss.max_hp:,}**", colour=discord.Colour.dark_purple())
                            f = discord.File(art, filename=art.name); e.set_image(url=f"attachment://{art.name}")
                            await channel.send(embed=e, file=f)
                        phase_theme = RAID_THEME_DIRECTORY / "kaysey_desperate_theme.mp3"
                        if phase_theme.exists():
                            await channel.send(
                                "🎵 **Desperate Kaysey Theme — DK**\nYou have **3 seconds** to mute/stop the attachment before Phase II starts.",
                                file=discord.File(phase_theme, filename=phase_theme.name),
                            )
                            await asyncio.sleep(3.0)

            living_bosses = [(spec, b) for spec, b in bosses if b.hp > 0]
            if not living_bosses:
                victory = True
                break
            for spec, boss in living_bosses:
                phase_line = raid_phase_transition(spec, boss, round_number)
                if phase_line:
                    round_lines.append(phase_line)
                    if spec.phase_two_filename:
                        phase_path = RAID_ART_DIRECTORY / spec.phase_two_filename
                        if phase_path.exists():
                            phase_embed = discord.Embed(
                                title=f"🌑 {spec.phase_two_name or boss.member.display_name}",
                                description=phase_line,
                                colour=discord.Colour.dark_purple(),
                            )
                            phase_file = discord.File(phase_path, filename=phase_path.name)
                            phase_embed.set_image(url=f"attachment://{phase_path.name}")
                            await channel.send(embed=phase_embed, file=phase_file)

            # Rita's E.G.O turns raid population into a liability on the first Phase-II
            # round and every third round after it.
            for spec, boss in living_bosses:
                if raid_rita_friendly_fire_due(boss, round_number):
                    round_lines.extend(raid_rita_forced_friendly_fire(fighters, boss, guild.id))
            capture_raid_deaths(round_number)

            # River is a one-time stochastic Granhier encounter event.
            for spec, boss in living_bosses:
                round_lines.extend(raid_granhier_river_event(fighters, boss, guild.id, round_number))

            # Black Silence phase hazards/memory cycle resolve once before his action.
            for spec, boss in living_bosses:
                if spec.key == "black_silence":
                    round_lines.extend(raid_roland_round_state(boss, fighters, round_number))

            # Boss phase: one page per surviving boss, but ordinary raid bosses now threaten
            # at least three raiders with that page. Rita's raid remains on its existing tuning.
            for spec, boss in living_bosses:
                living_players = [f for f in fighters.values() if f.hp > 0]
                if not living_players:
                    break
                mass_ready = raid_force_mass_signature(boss, spec, round_number)
                prepare_character_special_pages(boss, random.choice(living_players))
                if spec.key == "rita" and boss.rita_and_over_pending:
                    if RITA_AND_OVER_ID not in boss.hand:
                        boss.hand.append(RITA_AND_OVER_ID)
                    lines, _ = raid_mass_attack(boss, living_players, guild.id, RITA_AND_OVER_ID)
                    round_lines.extend(lines)
                elif spec.key == "rita" and round_number % 3 == 0:
                    target = random.choice(living_players)
                    boss_hp_before = boss.hp
                    line, _ = raid_rita_wildcard_attack(boss, target, guild.id)
                    raid_damage[target.member.id] += max(0, boss_hp_before - boss.hp)
                    round_lines.append(line)
                elif spec.key == "rita":
                    # Explicitly preserve Rita raid tuning while the other raids are reworked.
                    target = random.choice(living_players)
                    boss_hp_before = boss.hp
                    line, _ = raid_boss_attack(boss, target, guild.id)
                    raid_damage[target.member.id] += max(0, boss_hp_before - boss.hp)
                    round_lines.append(line)
                elif spec.key == "distorted_kaysey" and boss.raid_phase >= 2 and round_number % 6 == 0:
                    if "kaysey_godflame" not in boss.hand:
                        boss.hand.append("kaysey_godflame")
                    lines, _ = raid_mass_attack(boss, living_players, guild.id, "kaysey_godflame")
                    round_lines.append("🔥 **DESPERATE MASS ATTACK — GODFLAME**")
                    round_lines.extend(lines)
                elif spec.key == "distorted_kaysey" and boss.raid_phase >= 2 and round_number % 4 == 0:
                    if "kaysey_day_x_desperate" not in boss.hand:
                        boss.hand.append("kaysey_day_x_desperate")
                    lines, _ = raid_mass_attack(boss, living_players, guild.id, "kaysey_day_x_desperate")
                    round_lines.append("🗓️ **DESPERATE MASS ATTACK — DAY X**")
                    round_lines.extend(lines)
                elif spec.key == "black_silence":
                    phase_age = max(1, round_number - max(0, boss.raid_phase_started_round) + 1)
                    if boss.raid_phase == 2 and phase_age % 3 == 0:
                        if ROLAND_THORNY_TENTACLE_ID not in boss.hand:
                            boss.hand.append(ROLAND_THORNY_TENTACLE_ID)
                        lines, _ = raid_mass_attack(boss, living_players, guild.id, ROLAND_THORNY_TENTACLE_ID)
                        round_lines.extend(lines)
                    elif boss.raid_phase == 4 and boss.roland_scream_pending:
                        if ROLAND_SCREAM_ID not in boss.hand:
                            boss.hand.append(ROLAND_SCREAM_ID)
                        lines, _ = raid_mass_attack(boss, living_players, guild.id, ROLAND_SCREAM_ID)
                        boss.roland_scream_pending = False
                        round_lines.extend(lines)
                    elif boss.raid_phase == 4 and phase_age % 5 == 0:
                        if ROLAND_FURIOSO_MASS_ID not in boss.hand:
                            boss.hand.append(ROLAND_FURIOSO_MASS_ID)
                        lines, _ = raid_mass_attack(boss, living_players, guild.id, ROLAND_FURIOSO_MASS_ID)
                        round_lines.extend(lines)
                    else:
                        count = 4 if boss.raid_phase == 3 else 3
                        targets = random.sample(living_players, min(count, len(living_players)))
                        lines, _, counters = raid_boss_multi_target_attack(boss, targets, guild.id)
                        round_lines.extend(lines)
                        for uid, dealt in counters.items():
                            if uid in raid_damage:
                                raid_damage[uid] += dealt
                elif mass_ready:
                    lines, _ = raid_mass_attack(boss, living_players, guild.id, spec.mass_signature_id)
                    round_lines.extend(lines)
                else:
                    desired = 4 if spec.key == "distorted_kaysey" and boss.raid_phase >= 2 else 3
                    count = min(desired, len(living_players))
                    targets = random.sample(living_players, count)
                    forced = GRANHIER_AZURE_FLAME_ID if spec.key == "granhier" and boss.granhier_enraged_azure else None
                    label = "ENRAGED AZURE FLAME" if forced else None
                    lines, _, counters = raid_boss_multi_target_attack(boss, targets, guild.id, card_id=forced, label=label)
                    round_lines.extend(lines)
                    for uid, dealt in counters.items():
                        if uid in raid_damage:
                            raid_damage[uid] += dealt
                capture_raid_deaths(round_number)

            # Rita's passive regeneration is once per raid round, not once for every
            # player who attacked her. This keeps the intended 1% raid recovery independent
            # of party size and avoids accidental 8%+ healing in three-player raids.
            for spec, boss in living_bosses:
                if spec.key == "rita" and boss.hp > 0:
                    before_hp = boss.hp
                    heal_fighter(boss, max(1, math.ceil(boss.max_hp * RITA_RAID_REGEN_PERCENT)), [], "Silver Chain Regeneration")
                    restored = boss.hp - before_hp
                    if restored > 0:
                        round_lines.append(f"⛓️ **Silver Chain Regeneration:** Rita recovered **{restored:,} HP** ({RITA_RAID_REGEN_PERCENT:.2%} raid max HP).")

            raid_apply_death_rally(fighters, alive_before, round_lines)

            # DoT ticks once per raid round rather than once per participant action.
            dot_notes: List[str] = []
            for fighter in [*fighters.values(), *[b for _, b in bosses]]:
                if fighter.hp > 0:
                    apply_burn_tick(fighter, "raid", dot_notes)
                    if fighter.fairy > 0:
                        fighter.fairy = max(0, fighter.fairy - 1)
                        dot_notes.append(f"🧚 Fairy decayed by 1 at end of raid round → {fighter.fairy}.")
            if dot_notes:
                round_lines.append("🔥 End-of-round statuses resolved.")
            capture_raid_deaths(round_number)
            raid_apply_end_round_support(fighters, round_lines)

            for fighter in [*fighters.values(), *[b for _, b in bosses]]:
                if fighter.hp > 0:
                    fighter.light = min(fighter.max_light, fighter.light + fighter.light_regen)
                    draw_until_hand(fighter)
                    if luvria_build_active(fighter):
                        devour_negative_statuses(fighter, [])

            status = " | ".join(f"{b.member.display_name}: {max(0,b.hp):,}/{b.max_hp:,}" for _, b in bosses)
            alive_count = sum(1 for f in fighters.values() if f.hp > 0)
            text = "\n".join(round_lines)
            if len(text) > 3600:
                text = text[:3550] + "\n…round log truncated…"
            embed = discord.Embed(
                title=f"Raid Round {round_number}",
                description=f"{text}\n\n**Boss HP:** {status}\n**Raiders alive:** {alive_count}/{len(fighters)}",
                colour=discord.Colour.orange(),
            )
            await channel.send(embed=embed)
            await asyncio.sleep(1.0)
        else:
            victory = all(b.hp <= 0 for _, b in bosses)

        survivors = sum(1 for f in fighters.values() if f.hp > 0)
        reward_lines = await award_raid_rewards(definition, members, fighters, victory, raid_damage, hard_mode=lobby.hard_mode)
        result = discord.Embed(
            title="🏆 RAID CLEARED" if victory else "☠️ RAID FAILED",
            description=(
                ("The raid bosses were defeated." if victory else "The raid party was wiped out or ran out of rounds.")
                + f"\n**Survivors:** {survivors}/{len(fighters)}\n\n" + "\n".join(reward_lines)
            ),
            colour=discord.Colour.gold() if victory else discord.Colour.dark_red(),
        )
        await channel.send(embed=result)

        capture_raid_deaths(final_round_number or RAID_MAX_ROUNDS)
        total_tracked = sum(raid_damage.values())
        ranking = sorted(members, key=lambda m: raid_damage.get(m.id, 0), reverse=True)
        performance_lines: List[str] = []
        for place, member in enumerate(ranking, 1):
            fighter = fighters.get(member.id)
            damage = raid_damage.get(member.id, 0)
            share = (damage / total_tracked * 100.0) if total_tracked > 0 else 0.0
            fate = f"died round {death_round[member.id]}" if member.id in death_round else f"survived — {max(0, fighter.hp) if fighter else 0:,} HP"
            performance_lines.append(f"**#{place} {member.display_name}** — **{damage:,}** tracked damage ({share:.1f}%) • {fate}")
        if death_order:
            first_member = guild.get_member(death_order[0])
            first_name = first_member.display_name if first_member is not None else str(death_order[0])
            order_names = []
            for uid in death_order:
                found = guild.get_member(uid)
                order_names.append(found.display_name if found is not None else str(uid))
            casualty = f"**First casualty:** {first_name} (round {death_round[death_order[0]]})\n**Death order:** " + " → ".join(order_names)
        else:
            casualty = "**Casualties:** none."
        report_text = "\n".join(performance_lines) + "\n\n" + casualty + "\n\n*Tracked damage assigns direct attacks and single-target counters to the raider who caused them. Anonymous end-of-round DoT and mass-attack retaliation are not assigned to an individual.*"
        report_chunks = [report_text[i:i+3800] for i in range(0, len(report_text), 3800)] or ["No contribution data."]
        for idx, chunk in enumerate(report_chunks):
            perf = discord.Embed(
                title="📊 Raid Performance Report" + (f" — {idx+1}/{len(report_chunks)}" if len(report_chunks) > 1 else ""),
                description=chunk,
                colour=discord.Colour.blurple(),
            )
            await channel.send(embed=perf)
    finally:
        active_battle_guilds.discard(guild.id)
        for member in members:
            active_battle_users.discard(battle_user_key(guild.id, member.id))
        active_raid = None


async def begin_raid_after_lobby(lobby: RaidLobby) -> None:
    await asyncio.sleep(RAID_JOIN_SECONDS)
    if active_raid is not lobby:
        return
    await run_raid_encounter(lobby)


async def spawn_raid(channel: discord.abc.Messageable, definition: RaidDefinition) -> Tuple[bool, str]:
    global active_raid
    guild = getattr(channel, "guild", None)
    if guild is None:
        return False, "Raid announcements require a guild text channel."
    if active_raid is not None:
        return False, "A raid lobby or raid battle is already active."
    hard_mode = random.random() < HARD_RAID_CHANCE
    lobby = RaidLobby(definition.key, guild.id, channel.id, hard_mode=hard_mode)
    active_raid = lobby
    boss_lines = "\n".join(
        f"• **{boss.name}** — {round(boss.max_hp * (HARD_RAID_HP_MULTIPLIER if hard_mode else 1.0)):,} HP"
        for boss in definition.bosses
    )
    embed = discord.Embed(
        title=f"🚨 {'HARD RAID — ' if hard_mode else ''}{definition.title}",
        description=(
            f"{definition.announcement}\n\n{boss_lines}\n\n"
            f"Press **Join Raid**. The battle starts in **5 minutes**. " + ("🔥 **HARD MODE:** 75% more boss HP, +20% contribution rewards, and both raid gear drops are guaranteed to every participant on victory. " if hard_mode else "") + "Failed raids pay reduced tickets; surviving doubles the failure reward. "
            f"A full victory pays 25–35 Pool + 5 Unique to survivors and half tickets to fallen victors. "
            f"On victory, each surviving raider gets an independent **50% weapon** and **50% outfit** drop roll for every defeated boss."
        ),
        colour=discord.Colour.red(),
    )
    view = RaidJoinView(lobby)
    intro_file = None
    if definition.intro_filename:
        art_path = RAID_ART_DIRECTORY / definition.intro_filename
        if art_path.exists():
            intro_file = discord.File(art_path, filename=definition.intro_filename)
            embed.set_image(url=f"attachment://{definition.intro_filename}")
    role_ping = f"<@&{RAID_PING_ROLE_ID}>"
    mentions = discord.AllowedMentions(roles=True, users=False, everyone=False)
    if intro_file is not None:
        lobby.message = await channel.send(content=role_ping, embed=embed, view=view, file=intro_file, allowed_mentions=mentions)
    else:
        lobby.message = await channel.send(content=role_ping, embed=embed, view=view, allowed_mentions=mentions)
    lobby.start_task = asyncio.create_task(begin_raid_after_lobby(lobby))
    return True, definition.title


async def raid_scheduler_loop() -> None:
    await bot.wait_until_ready()
    while not bot.is_closed():
        await asyncio.sleep(random.randint(RAID_RANDOM_MIN_SECONDS, RAID_RANDOM_MAX_SECONDS))
        if active_raid is not None:
            continue
        channel = bot.get_channel(RAID_ANNOUNCEMENT_CHANNEL_ID)
        if channel is None:
            continue
        definition = random.choice(tuple(RAID_DEFINITIONS.values()))
        try:
            await spawn_raid(channel, definition)
        except Exception as exc:
            print(f"Raid scheduler failed: {type(exc).__name__}: {exc}")


@bot.group(name="raid", invoke_without_command=True)
@commands.guild_only()
async def raid_group(ctx: commands.Context) -> None:
    if active_raid is None:
        await ctx.send("No raid is currently active. Random raids appear every 45–90 minutes. Admins: `!raid summon <head|red mist|black silence|purple tear|binah|xiao|rita|granhier|kaysey>`." )
        return
    definition = RAID_DEFINITIONS[active_raid.definition_key]
    phase = "running" if active_raid.running else "recruiting"
    await ctx.send(f"🚨 **{definition.title}** is {phase}. Participants joined: **{len(active_raid.participant_ids)}**.")


@raid_group.command(name="summon", aliases=["spawn"])
@commands.guild_only()
async def raid_summon(ctx: commands.Context, *, raid_name: str) -> None:
    if not isinstance(ctx.author, discord.Member) or not can_use_admin_give(ctx.author):
        await ctx.send("Only Dascat or a server administrator can summon raids manually.")
        return
    definition = raid_definition_from_name(raid_name)
    if definition is None:
        await ctx.send("Unknown raid. Use: `head`, `red mist`, `black silence`, `purple tear`, `binah`, `xiao`, `rita`, `granhier`, or `kaysey`.")
        return
    channel = bot.get_channel(RAID_ANNOUNCEMENT_CHANNEL_ID)
    if channel is None:
        await ctx.send(f"I could not find raid announcement channel `{RAID_ANNOUNCEMENT_CHANNEL_ID}`.")
        return
    success, message = await spawn_raid(channel, definition)
    await ctx.send(("✅ Summoned **" if success else "⚠️ ") + message + ("** in the raid channel." if success else ""))


@bot.event
async def on_ready() -> None:
    global raid_scheduler_task
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    await restore_pending_health_defeats()
    if raid_scheduler_task is None or raid_scheduler_task.done():
        raid_scheduler_task = asyncio.create_task(raid_scheduler_loop())


@bot.command(name="fixer", aliases=["profile", "sheet"])
@commands.guild_only()
async def fixer_profile(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member):
        return

    player = await get_player(ctx.author)
    hp = int(player["hp"])
    max_hp = int(player["max_hp"])
    percent = health_percentage(hp, max_hp)
    knocked_out_until = player["knocked_out_until"]
    tier = str(player["trait_tier"] or "Common")
    weapon = weapon_for_player(player)
    outfit = outfit_for_player(player)
    battle_max_hp = max_hp + round(max_hp * outfit.max_hp_bonus_percent)
    weapon_max_light_bonus, weapon_start_light_bonus, weapon_regen_bonus = weapon_light_bonuses(weapon.weapon_id)
    effective_max_light = RANK_MAX_LIGHT[str(player['rank'])] + weapon_max_light_bonus
    effective_start_light = min(
        effective_max_light,
        RANK_STARTING_LIGHT[str(player['rank'])] + weapon_start_light_bonus,
    )
    effective_light_regen = RANK_LIGHT_REGEN[str(player['rank'])] + weapon_regen_bonus
    arena = await get_arena_xp(ctx.author)

    description = (
        f"**Rank:** {player['rank']} Rank\n"
        f"**Base battle damage:** {RANK_DAMAGE[str(player['rank'])][0]:,}–{RANK_DAMAGE[str(player['rank'])][1]:,}\n"
        f"**Battle Light:** starts {effective_start_light}/{effective_max_light}, "
        f"regenerates +{effective_light_regen} each clash\n"
        f"**Clash-win Light:** +{RANK_WIN_LIGHT_BONUS[str(player['rank'])]} every "
        f"{RANK_WIN_LIGHT_INTERVAL[str(player['rank'])]} wins\n"
        f"**Persistent HP:** {hp:,}/{max_hp:,}\n"
        f"**Battle max HP with outfit:** {battle_max_hp:,}"
        + (" *(bonus reserve cannot be healed)*\n" if outfit.max_hp_bonus_percent and not outfit.bonus_hp_healable else "\n")
        + f"**Health:** {percent:.1f}%\n"
        f"`{health_bar(percent)}`\n"
        f"**Condition:** {health_assessment(percent)}\n"
        f"**Pool Tickets:** {int(player.get('reroll_credits') or 0)} | **Unique:** {int(player.get('unique_tickets') or 0)}\n"
        f"**Arena XP:** {int(arena['net_xp']):+,} net | {int(arena['xp_earned']):,} earned | {int(arena['xp_lost']):,} lost"
    )

    if knocked_out_until is not None and float(knocked_out_until) > time.time():
        remaining = max(0, round(float(knocked_out_until) - time.time()))
        minutes, seconds = divmod(remaining, 60)
        description += f"\n**Recovery:** {minutes}m {seconds:02d}s remaining"

    embed = discord.Embed(
        title=f"{ctx.author.display_name}'s Fixer Profile",
        description=description,
        colour=trait_colour(tier),
    )
    embed.add_field(
        name=f"{tier} Permanent Trait — {player['trait_name']}",
        value=player["trait_description"],
        inline=False,
    )
    embed.add_field(
        name=f"Passive — {player['passive_name']}",
        value=player["passive_description"],
        inline=False,
    )
    weapon_text = (
        f"**{weapon.rarity} — {weapon.name}**\n"
        f"Damage ×{weapon.damage_multiplier:.2f} | Clash {weapon.clash_bonus:+d}\n"
        f"**{weapon.passive_name}:** {weapon.passive_description}"
    )
    if weapon.unique_card_id and weapon.unique_card_id in CARDS_BY_ID:
        weapon_text += f"\n**Sixth card:** {CARDS_BY_ID[weapon.unique_card_id].name}"
    embed.add_field(name="Weapon", value=weapon_text, inline=False)
    embed.add_field(
        name="Outfit",
        value=(
            f"**{outfit.rarity} — {outfit.name}**\n"
            f"Block +{outfit.block_percent:.0%} | Dodge +{outfit.dodge_percent:.0%}\n"
            + (
                f"Battle max HP +{outfit.max_hp_bonus_percent:.0%}"
                + (" (unhealable reserve)\n" if not outfit.bonus_hp_healable else "\n")
                if outfit.max_hp_bonus_percent else ""
            )
            + f"**{outfit.passive_name}:** {outfit.passive_description}"
        ),
        inline=False,
    )
    embed.set_footer(
        text=(
            "Rank is read from Discord roles. Every message restores a random "
            "1%–2% of maximum HP. Use !deck, !cards and !spar to access the "
            "automatic combat system."
        )
    )

    if HEALTH_IMAGE_FILE.exists():
        image = discord.File(HEALTH_IMAGE_FILE, filename="health_heart.png")
        embed.set_image(url="attachment://health_heart.png")
        await ctx.send(embed=embed, file=image)
    else:
        await ctx.send(embed=embed)



@bot.command(name="damage")
@commands.guild_only()
async def damage(
    ctx: commands.Context,
    target: discord.Member,
    amount: int,
) -> None:
    """Manager testing/game-master command: !damage @member amount"""
    if not isinstance(ctx.author, discord.Member) or not can_manage_health(ctx.author):
        await ctx.send("Only Dascat or a server manager can deal direct HP damage.")
        return

    if amount <= 0:
        await ctx.send("Damage must be a positive whole number.")
        return

    result = await apply_damage(target, amount)

    if result.already_knocked_out:
        await ctx.send(f"☠️ {target.mention} is already defeated and recovering.")
        return

    if result.knocked_out:
        success, error = await complete_health_knockout(
            target,
            result,
            reason="HP reached zero",
        )
        if not success:
            await ctx.send(error or "The knockout could not be completed.")
            return

        await ctx.send(
            f"💥 {target.mention} took **{amount:,} damage** and reached **0/"
            f"{result.max_hp:,} HP**.\n"
            f"☠️ They were defeated and muted for **5 minutes**. Their HP will "
            "return to full only when the five minutes end."
        )
        return

    percent = health_percentage(result.new_hp, result.max_hp)
    await ctx.send(
        f"💥 {target.mention} took **{amount:,} damage**.\n"
        f"❤️ **{result.new_hp:,}/{result.max_hp:,} HP** — **{percent:.1f}%**"
    )


@bot.command(name="serumw", aliases=["sereumw"])
@commands.guild_only()
async def serum_w_compact(
    ctx: commands.Context,
    target: discord.Member,
) -> None:
    """Administrator command: !serumw @member"""
    await run_serum_w(ctx, target)


@bot.group(
    name="serum",
    aliases=["sereum"],
    invoke_without_command=True,
    case_insensitive=True,
)
@commands.guild_only()
async def serum_group(ctx: commands.Context) -> None:
    await ctx.send(
        "Usage: `!serum W @member` or `!serumw @member`",
        delete_after=SERUM_W_MESSAGE_LIFETIME,
    )


@serum_group.command(name="w")
async def serum_group_w(
    ctx: commands.Context,
    target: discord.Member,
) -> None:
    """Administrator command: !serum W @member"""
    await run_serum_w(ctx, target)




def battle_user_key(guild_id: int, user_id: int) -> Tuple[int, int]:
    return guild_id, user_id


def clear_battle_reservations(challenge: BattleChallenge) -> None:
    pending_battle_users.discard(
        battle_user_key(challenge.guild_id, challenge.challenger_id)
    )
    pending_battle_users.discard(
        battle_user_key(challenge.guild_id, challenge.target_id)
    )


def card_art_path(card: CombatCard) -> Path:
    return CARD_ART_DIRECTORY / card.art_filename


def build_card_art_embed(
    card: CombatCard,
    *,
    title: str,
    filename_prefix: str,
    colour: discord.Colour,
) -> Tuple[discord.Embed, Optional[discord.File]]:
    """Build one card-art embed and its optional local attachment."""
    damage_scale = max(0.0, card.damage_multiplier) * 100.0
    embed = discord.Embed(
        title=title,
        description=(
            f"**Light:** {card.cost} | **Rank:** {card.rank} | **Clash modifier:** {card.clash_bonus:+d}\n"
            f"**Damage Scale:** {damage_scale:.0f}% | **Block:** {card.block_percent:.0%} | **Evade:** {card.dodge_percent:.0%}\n"
            f"**{card.passive_name}**\n{card.passive_description}"
        ),
        colour=colour,
    )
    art = card_art_path(card)
    if not art.exists():
        return embed, None

    safe_prefix = re.sub(r"[^a-zA-Z0-9_-]", "_", filename_prefix)
    attachment_name = f"{safe_prefix}_{art.name}"
    file = discord.File(art, filename=attachment_name)
    embed.set_image(url=f"attachment://{attachment_name}")
    return embed, file


async def delete_battle_messages_later(
    messages: List[discord.Message],
    delay: int = BATTLE_CLEANUP_DELAY,
) -> None:
    """Delete only the bot's battle sequence after the fight has finished."""
    await asyncio.sleep(max(0, delay))
    seen_ids: Set[int] = set()
    for message in messages:
        if message.id in seen_ids:
            continue
        seen_ids.add(message.id)
        try:
            await message.delete()
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            pass


def draw_until_hand(fighter: FighterState, target_size: int = HAND_SIZE) -> None:
    """Draw only from this fighter's own battle piles.

    V13 used DEFAULT_E_DECK as an emergency fallback. That was the source of
    impossible foreign pages such as Evade/Taste-My-Bat-style starter pages appearing
    inside unrelated decks. If every legal page is currently staged, active or
    exhausted, the hand is allowed to remain temporarily below target size.
    """
    safety = 0
    while len(fighter.hand) < target_size and safety < 100:
        safety += 1
        if not fighter.draw_pile:
            if fighter.discard_pile:
                fighter.draw_pile = fighter.discard_pile[:]
                fighter.discard_pile.clear()
                random.shuffle(fighter.draw_pile)
            else:
                break
        if not fighter.draw_pile:
            break
        fighter.hand.append(fighter.draw_pile.pop())


def card_has_tag(card: CombatCard, tag: str) -> bool:
    return tag in card.tags


def restore_exhausted_pages(
    fighter: FighterState,
    count: int,
    notes: List[str],
    source: str,
) -> int:
    restored = 0
    for _ in range(max(0, count)):
        if not fighter.exhausted_pages:
            break
        card_id = random.choice(fighter.exhausted_pages)
        fighter.exhausted_pages.remove(card_id)
        fighter.draw_pile.append(card_id)
        restored += 1
    if restored:
        random.shuffle(fighter.draw_pile)
        notes.append(
            f"🔄 **{source}:** restored {restored} exhausted ranged page(s) to the draw pile."
        )
    return restored


def devour_negative_statuses(fighter: FighterState, notes: List[str]) -> int:
    if not luvria_build_active(fighter):
        return 0
    consumed = fighter.burn + fighter.bleed + fighter.fragile + fighter.fairy
    if consumed > 0:
        fighter.burn = 0
        fighter.bleed = 0
        fighter.fragile = 0
        fighter.fairy = 0
        fighter.devoured_statuses = min(40, fighter.devoured_statuses + consumed)
        fighter.luvria_devour_counter += consumed
        gain_shield(
            fighter,
            max(1, math.ceil(fighter.max_hp * luvria_status_shield_percent(fighter) * consumed)),
            notes,
            "Absolute Nullification",
        )
        # The staff upgrades the outfit's immunity into an Arcane Reservoir; outfit-only
        # builds stay immune but do not turn every status into free Light.
        if fighter.weapon.weapon_id == LUVRIA_WEAPON_ID:
            light_triggers, fighter.luvria_devour_counter = divmod(fighter.luvria_devour_counter, 3)
            if light_triggers:
                before = fighter.light
                fighter.light = min(fighter.max_light, fighter.light + light_triggers)
                if fighter.light > before:
                    notes.append(f"🜄 **Arcane Reservoir:** restored {fighter.light - before} Light.")
        if consumed >= 3 and luvria_full_build(fighter):
            fighter.next_clash_bonus = min(4, fighter.next_clash_bonus + 1)
            notes.append("🜄 **Arcane Saturation:** full-set conversion granted +1 clash next clash.")
        notes.append(f"🜄 **Absolute Nullification:** devoured {consumed} existing negative-status stack(s) into Concepts/Shield ({fighter.devoured_statuses}/40 Concepts).")
    elif luvria_full_build(fighter):
        fighter.luvria_devour_counter += 1
        if fighter.luvria_devour_counter >= 3:
            fighter.luvria_devour_counter = 0
            fighter.devoured_statuses = min(40, fighter.devoured_statuses + 1)
            notes.append("🜄 **Ambient Concept:** three status-free clashes condensed 1 Concept.")
    return consumed



def draw_cards(fighter: FighterState, count: int) -> int:
    old_size = len(fighter.hand)
    draw_until_hand(fighter, old_size + max(0, count))
    return len(fighter.hand) - old_size


def on_specific_card_discarded(
    fighter: FighterState,
    card_id: str,
    notes: List[str],
) -> None:
    if card_id == "relay":
        drawn = draw_cards(fighter, 1)
        fighter.next_clash_bonus += 2
        notes.append(
            f"🔁 **Relay discarded:** drew {drawn} page and gained +2 clash power next clash."
        )
    elif card_id == "flip_the_table":
        fighter.next_clash_bonus += 2
        fighter.next_damage_bonus += 0.15
        notes.append(
            "🪑 **Flip the Table discarded:** +2 clash power and +15% damage for the next attack."
        )
    elif card_id == "switcheroo":
        drawn = draw_cards(fighter, 2)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(f"🔄 **Switcheroo discarded:** drew {drawn} page(s) and restored {fighter.light - before} Light.")
    elif card_id == "life_insurance":
        heal_fighter(fighter, max(1, math.ceil(fighter.max_hp * 0.05)), notes, "Life Insurance payout", from_card=True)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(f"💼 **Life Insurance discarded:** restored {fighter.light - before} Light.")


def ammy_build_active(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id == AMMY_WEAPON_ID or fighter.outfit.outfit_id == AMMY_OUTFIT_ID


def observe_ammy_analysis(fighter: FighterState, opponent_card: CombatCard, notes: List[str]) -> None:
    if not ammy_build_active(fighter):
        return
    repeated = opponent_card.card_id in fighter.ammy_seen_opponent_pages
    gain = 2 if repeated else 1
    fighter.ammy_seen_opponent_pages.add(opponent_card.card_id)
    old = fighter.ammy_analysis
    fighter.ammy_analysis = min(AMMY_MAX_ANALYSIS, fighter.ammy_analysis + gain)
    actual = fighter.ammy_analysis - old
    if actual > 0:
        notes.append(
            f"🔎 **Analysis:** {'repeated page' if repeated else 'new page'} observed; "
            f"+{actual} Analysis ({fighter.ammy_analysis}/{AMMY_MAX_ANALYSIS})."
        )


def ammy_stance_available(fighter: FighterState) -> bool:
    if fighter.ammy_next_stance == "defensive":
        return fighter.ammy_sheut_spirit >= 3
    return fighter.ammy_analysis >= 5


def ammy_stance_variant(fighter: FighterState, base: CombatCard) -> CombatCard:
    if fighter.ammy_next_stance == "defensive":
        return replace(
            base,
            name="The Sheut",
            cost=6,
            clash_bonus=9,
            damage_multiplier=1.20,
            block_percent=0.65,
            dodge_percent=0.00,
            passive_name="The Sheut — Requires 3 𓂀 Spirit",
            passive_description="Consumes 3 Sheut Spirit. Gain 3 Protection, a 15% Guard Shield and heavy Block. Awakens Shin for the rest of the battle. The next use of this page becomes Analysis Counterattack.",
            art_filename="the_sheut.png",
            tags=("stance", "block", "protection", "shield", "ammy_sheut"),
        )
    return replace(
        base,
        name="Analysis Counterattack",
        cost=7,
        clash_bonus=11,
        damage_multiplier=2.15,
        block_percent=0.10,
        dodge_percent=0.00,
        passive_name="Analysis Counterattack — Requires 5 Analysis",
        passive_description="Consumes 5 Analysis for a severe S-rank counterattack. Forges 1 persistent Mang ring (max 3); each ring grants +4% critical chance and +0.07 critical multiplier. On hit, deals an additional 4% target max-HP true damage. The next use becomes The Sheut.",
        art_filename="analysis_counterattack.png",
        tags=("stance", "offence", "finisher", "s_rank_damage", "ammy_analysis_counter"),
    )


def trait_preferred_card_tags(fighter: FighterState) -> Set[str]:
    trait = str(fighter.player.get("trait_name", ""))
    mapping = {
        "Liu Hothead": {"burn"},
        "Thumb Bookkeeper": {"discard", "draw"},
        "WARP Frequent Flyer": {"evade"},
        "Zwei Doorstop": {"block", "shield", "protection"},
        "Shi Association Overtime": {"low_hp", "evade", "offence"},
        "Index Messenger": {"singleton", "draw", "light"},
        "The Perfect Prescript": {"singleton", "control"},
        "Seven Association Gossip": {"fragile", "control", "pierce"},
        "The Purple Tear": {"evade", "block", "offence"},
        "The Red Mist": {"offence", "slash"},
        "The Black Silence": {"black_silence", "tempo"},
        "Blue Reverberation": {"resonance", "tempo"},
        "L Corp Survivor": {"block", "healing"},
        "Terminal Curiosity": {"burn", "bleed", "fragile"},
    }
    tags = set(mapping.get(trait, set()))
    wid, oid = fighter.weapon.weapon_id, fighter.outfit.outfit_id
    if wid in {"hanafuda_loaded_deck", "irina_policy_case", "molar_scrap_cleaver", "mikazuki_battleship"}:
        tags.update({"discard", "draw"})
    if "liu" in wid or "liu" in oid or wid in {"salvador_stigma_blade", "xiao_iron_lotus_blade"}:
        tags.add("burn")
    if wid in {"jikan_rusted_chain", "dong_hwan_cleaver", "sayo_katana", "elena_blood_blade"}:
        tags.add("bleed")
    if oid in {"dong_hwan_coat", "street_acrobat_coat"}:
        tags.add("evade")
    if wid == BLACK_SILENCE_WEAPON_ID:
        tags.update({"black_silence", "tempo"})
    return tags


def magazine_rounds(fighter: FighterState) -> int:
    return max(0, fighter.ammo_fragile) + max(0, fighter.ammo_burn)


def banked_dance_rounds(fighter: FighterState) -> int:
    return max(0, fighter.dance_fragile_rounds) + max(0, fighter.dance_burn_rounds)


def total_loaded_rounds(fighter: FighterState) -> int:
    # AI/card legality sees the Dance bank as real ammunition. Reload pages therefore
    # stop wasting actions merely because the visible magazine was moved into the setup.
    return magazine_rounds(fighter) + banked_dance_rounds(fighter)


def load_thumb_rounds(fighter: FighterState, fragile: int, burn: int, notes: List[str], source: str) -> int:
    room = max(0, MAX_BULLET_ROUNDS - magazine_rounds(fighter))
    if room <= 0:
        return 0
    bonus = 0
    trait = str(fighter.player.get("trait_name", ""))
    if trait == "Thumb Ammunition Clerk":
        bonus += 1
    elif trait == "Capo Ammunition Doctrine":
        bonus += 2
    if fighter.weapon.weapon_id == "kalo_sottocapo_rifle":
        bonus += 1
    # Extra rounds alternate so both ammunition identities remain usable.
    fragile += (bonus + 1) // 2
    burn += bonus // 2
    add_f = min(room, max(0, fragile)); room -= add_f
    add_b = min(room, max(0, burn)); room -= add_b
    fighter.ammo_fragile += add_f
    fighter.ammo_burn += add_b
    loaded = add_f + add_b
    if loaded:
        notes.append(f"🔫 **{source}:** loaded {add_f} Fragile round(s) and {add_b} Burn round(s) — **{magazine_rounds(fighter)}/{MAX_BULLET_ROUNDS}** magazine ammo.")
    return loaded


def spend_loaded_rounds(fighter: FighterState, amount: int, notes: List[str], source: str) -> Tuple[int, int]:
    # A normal ranged page spends only its printed ammunition requirement.
    # Come, Let's Dance! is deliberately different: once a Dancing Magazine exists,
    # the NEXT ammo-consuming page detonates the ENTIRE stored reserve in one action.
    # The reserve itself satisfies the page's ammo requirement; only any missing part
    # is taken from the visible magazine afterwards.
    requested = max(0, amount)
    spent_f = spent_b = 0
    bank_f_spent = bank_b_spent = 0
    banked_used = 0

    if fighter.dance_primed and requested > 0 and banked_dance_rounds(fighter) > 0:
        bank_f_spent = max(0, fighter.dance_fragile_rounds)
        bank_b_spent = max(0, fighter.dance_burn_rounds)
        banked_used = bank_f_spent + bank_b_spent
        fighter.dance_fragile_rounds = 0
        fighter.dance_burn_rounds = 0
        fighter.dance_primed = False
        spent_f += bank_f_spent
        spent_b += bank_b_spent
        # Every banked round counts toward satisfying the ranged page's printed cost.
        requested = max(0, requested - banked_used)

    # If there was no bank, or the bank was smaller than the page's cost, finish paying
    # the requirement from the ordinary magazine. Never consume unrelated extra magazine
    # rounds merely because the Dancing reserve exploded.
    requested = min(requested, magazine_rounds(fighter))
    take_fragile = fighter.ammo_fragile >= fighter.ammo_burn
    for _ in range(requested):
        if take_fragile and fighter.ammo_fragile > 0:
            fighter.ammo_fragile -= 1; spent_f += 1
        elif fighter.ammo_burn > 0:
            fighter.ammo_burn -= 1; spent_b += 1
        elif fighter.ammo_fragile > 0:
            fighter.ammo_fragile -= 1; spent_f += 1
        take_fragile = not take_fragile

    fighter.last_spent_fragile_rounds = spent_f
    fighter.last_spent_burn_rounds = spent_b
    fighter.last_spent_banked_fragile_rounds = bank_f_spent
    fighter.last_spent_banked_burn_rounds = bank_b_spent
    fighter.dance_payload_multiplier = 1.5 if banked_used > 0 else 1.0

    if banked_used > 0:
        clash_boost = min(8, max(1, banked_used // 3))
        damage_boost = min(1.20, 0.05 * banked_used)
        notes.append(
            f"💃💥 **DANCING MAGAZINE DETONATED:** all **{banked_used}** stored round(s) fired at once on THIS page "
            f"(+{clash_boost} clash / +{round(damage_boost*100)}% page damage; banked bullet statuses resolve at 1.5x)."
        )
    if spent_f + spent_b:
        notes.append(f"💥 **{source}:** spent {spent_f + spent_b} round(s) ({spent_f} Fragile / {spent_b} Burn).")
    return spent_f, spent_b


def thumb_signature_ammo_bonus(card_id: str, consumed_rounds: int) -> Tuple[int, float]:
    """Return (clash bonus, additive damage multiplier) for Thumb weapon signatures.

    The count is the ACTUAL number of rounds consumed this action, so a detonated
    Come, Let's Dance! reserve contributes every stored round rather than merely
    the page's printed ammunition cost. Caps keep an enormous Dance bank explosive
    without turning the modifier into an uncapped one-shot multiplier.
    """
    n = max(0, int(consumed_rounds))
    if n <= 0:
        return 0, 0.0
    if card_id == "discipline":
        return min(6, n // 2), min(0.96, 0.08 * n)
    if card_id == "summary_judgment":
        return min(7, (n + 1) // 2), min(1.00, 0.09 * n)
    if card_id == "rexiniu_dragging_force":
        return min(8, (n + 1) // 2), min(1.10, 0.10 * n)
    return 0, 0.0


def ranged_bullet_cost(card: CombatCard) -> int:
    if not card_has_tag(card, "ranged"):
        return 0
    return max(1, int(RANGED_BULLET_COSTS.get(card.card_id, 1)))


def apply_spent_bullet_payload(source: FighterState, target: FighterState, notes: List[str], *, multiplier: float = 1.0) -> None:
    fragile = source.last_spent_fragile_rounds
    burn = source.last_spent_burn_rounds
    bank_f = min(fragile, max(0, source.last_spent_banked_fragile_rounds))
    bank_b = min(burn, max(0, source.last_spent_banked_burn_rounds))
    normal_f = max(0, fragile - bank_f)
    normal_b = max(0, burn - bank_b)
    bank_multiplier = max(1.0, float(multiplier))
    fragile_payload = normal_f + math.ceil(bank_f * bank_multiplier)
    burn_payload = normal_b + math.ceil(bank_b * bank_multiplier)
    if fragile_payload:
        apply_status(source, target, "fragile", fragile_payload, notes, "🔴 **Fragile Rounds:**")
    if burn_payload:
        apply_status(source, target, "burn", burn_payload, notes, "🟠 **Incendiary Rounds:**")


def charge_build_active(fighter: FighterState) -> bool:
    return (
        fighter.weapon.weapon_id in W_CORP_WEAPON_IDS | CANE_WEAPON_IDS | R_CORP_WEAPON_IDS
        or fighter.outfit.outfit_id in W_CORP_OUTFIT_IDS | CANE_OUTFIT_IDS | R_CORP_OUTFIT_IDS
        or str(fighter.player.get("trait_name", "")) in {"WARP Battery Technician", "Cane Contract Engineer", "Triple-R Veteran", "R Corp Tactical Relay"}
    )


def legendary_charge_mastery_active(fighter: FighterState) -> bool:
    return fighter.rank == "S" and (
        (fighter.weapon.weapon_id in {"rose_warp_blade", "nemo_cane_cannon", "martina_cane_spear", "bada_cane_gauntlets"} and fighter.weapon.rarity == "Legendary")
        or (fighter.outfit.outfit_id in {"rose_warp_suit", "nemo_cane_suit", "martina_cane_suit", "bada_cane_suit"} and fighter.outfit.rarity == "Legendary")
    )


def charge_capacity(fighter: FighterState) -> int:
    cap = CHARGE_MAX_TRIPLE_R if (fighter.weapon.weapon_id in R_CORP_WEAPON_IDS or fighter.outfit.outfit_id in R_CORP_OUTFIT_IDS) else CHARGE_MAX_NORMAL
    if legendary_charge_mastery_active(fighter):
        cap = max(cap, 20)
    if str(fighter.player.get("trait_name", "")) == "Triple-R Veteran":
        cap = max(cap, CHARGE_MAX_TRIPLE_R)
    return cap


def gain_charge(fighter: FighterState, amount: int, notes: List[str], source: str) -> int:
    if amount <= 0:
        return 0
    trait = str(fighter.player.get("trait_name", ""))
    bonus = 1 if trait == "WARP Battery Technician" else 0
    if fighter.weapon.weapon_id == "rose_warp_blade" and amount >= 3:
        bonus += 1
    before = fighter.charge
    fighter.charge = min(charge_capacity(fighter), fighter.charge + amount + bonus)
    gained = fighter.charge - before
    fighter.charge_gained_this_action += gained
    if gained:
        notes.append(f"⚡ **{source}:** +{gained} Charge → **{fighter.charge}/{charge_capacity(fighter)}**.")
    return gained


def spend_charge(fighter: FighterState, amount: int, notes: List[str], source: str, *, require_full: bool = True) -> int:
    amount = max(0, int(amount))
    if require_full and fighter.charge < amount:
        return 0
    spent = min(amount, fighter.charge)
    if spent <= 0:
        return 0
    fighter.charge -= spent
    fighter.charge_spent_this_action += spent
    notes.append(f"🔋 **{source}:** spent {spent} Charge → **{fighter.charge}/{charge_capacity(fighter)}**.")
    trait = str(fighter.player.get("trait_name", ""))
    if trait == "Cane Contract Engineer":
        gain_shield(fighter, max(1, math.ceil(shield_reference_hp(fighter) * min(0.15, 0.03 * spent))), notes, "Reciprocal Current")
    if fighter.outfit.outfit_id == "bada_cane_suit":
        gain_shield(fighter, max(1, math.ceil(shield_reference_hp(fighter) * min(0.12, 0.02 * spent))), notes, "Force Field")
    if fighter.weapon.weapon_id == "bada_cane_gauntlets" and spent >= 4:
        fighter.protection = min(3, fighter.protection + 1)
        fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.05)
    return spent


def card_charge_requirement(card: CombatCard, fighter: Optional[FighterState] = None) -> int:
    if fighter is not None and legendary_charge_mastery_active(fighter):
        empowered = {"rip_space", "energy_beam", "uncanny_strike", "devastating_thrash"}
        if card.card_id in empowered and fighter.weapon.unique_card_id == card.card_id:
            return 20
    return int(CARD_CHARGE_REQUIREMENTS.get(card.card_id, 0))


def charge_signature_reserve(fighter: FighterState) -> Tuple[Optional[str], int]:
    signature_id, reserve = CHARGE_SIGNATURE_RESERVE.get(fighter.weapon.weapon_id, (None, 0))
    if signature_id and legendary_charge_mastery_active(fighter) and fighter.weapon.weapon_id in {"rose_warp_blade", "nemo_cane_cannon", "martina_cane_spear", "bada_cane_gauntlets"}:
        return signature_id, 20
    return signature_id, reserve


def charge_page_legal(fighter: FighterState, card: CombatCard) -> bool:
    requirement = card_charge_requirement(card, fighter)
    return requirement <= 0 or fighter.charge >= requirement


def kaysey_build_active(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id == KAYSEY_WEAPON_ID


def kaysey_full_build(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id == KAYSEY_WEAPON_ID and fighter.outfit.outfit_id == KAYSEY_OUTFIT_ID


def kaysey_true_evade_chance(fighter: FighterState, total_dodge: float) -> float:
    base = (max(0.0, total_dodge) * 0.50) if kaysey_full_build(fighter) else 0.0
    return min(0.70, base + max(0.0, fighter.kaysey_true_evade_bonus))


def rexiniu_build_active(fighter: FighterState) -> bool:
    return fighter.weapon.weapon_id == REXINIU_WEAPON_ID


def choose_combat_card(fighter: FighterState, opponent: FighterState) -> CombatCard:
    """Choose one legal page from this fighter's real hand.

    V14 deliberately separates *deck state* from *AI preference*. The AI may prefer a
    page, but it cannot invent it, steal it from the opponent, or immediately recycle a
    page discarded/played during the same clash.
    """
    if luvria_build_active(fighter):
        luvrias_nullify_debuffs(fighter, [])
    if fighter.dice_locked_turns > 0:
        # A true skipped action: no page leaves the hand and no Light is spent. The lock
        # is consumed when the virtual action resolves, keeping normal clash timing intact.
        fighter.actions_taken += 1
        fighter.previous_card_id = fighter.last_card_id
        fighter.last_card_id = SYSTEM_LOCKED_CARD.card_id
        fighter.distinct_card_chain = 0
        return SYSTEM_LOCKED_CARD
    prepare_character_special_pages(fighter, opponent)
    fighter.light = min(fighter.max_light, fighter.light + fighter.light_regen)
    update_grey_mediocracy_state(fighter)
    draw_until_hand(fighter)

    def effective_cost(card_id: str) -> int:
        base = CARDS_BY_ID[card_id]
        if card_id == AMMY_STANCE_CARD_ID:
            return ammy_stance_variant(fighter, base).cost
        return card_for_player_preview(base, fighter.player).cost

    affordable = [
        card_id for card_id in fighter.hand
        if effective_cost(card_id) <= fighter.light
        and not (card_id == AMMY_STANCE_CARD_ID and not ammy_stance_available(fighter))
        and not (card_id == RITA_UP_ID and (fighter.bleed < RITA_UP_BLEED_REQUIREMENT or fighter.rita_next_special != "up"))
        and not (card_id == RITA_RUSH_FORWARD_ID and (fighter.bleed < RITA_RUSH_BLEED_REQUIREMENT or fighter.rita_next_special != "rush"))
        and fighter.card_cooldowns.get(card_id, 0) <= 0
        and not (card_id in {"castigation", "decapitation"} and not fighter.blade_unlocked)
        and charge_page_legal(fighter, CARDS_BY_ID[card_id])
    ]

    # No legal page: use a virtual recovery action, never an unrelated deck page.
    if not affordable:
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        chosen = SYSTEM_REST_CARD
        fighter.actions_taken += 1
        fighter.previous_card_id = fighter.last_card_id
        fighter.last_card_id = chosen.card_id
        fighter.distinct_card_chain = 0
        return chosen

    # Kaysey's forced pages are deterministic rather than merely high AI preferences.
    if kaysey_build_active(fighter) and fighter.kaysey_will_succeed_pending and "kaysey_i_will_succeed" in affordable:
        affordable = ["kaysey_i_will_succeed"]
    elif kaysey_build_active(fighter) and fighter.kaysey_envy_finale_pending and "kaysey_envy" in affordable:
        affordable = ["kaysey_envy"]
    elif (
        kaysey_build_active(fighter)
        and fighter.kaysey_desperate
        and not fighter.raid_boss_key
        and not fighter.member.display_name.startswith("Desperate Kaysey — Support")
    ):
        preferred = KAYSEY_DESPERATE_STAGE_PAGE.get(fighter.desperation)
        if preferred in affordable:
            affordable = [preferred]
    elif kaysey_build_active(fighter) and fighter.elegance >= KAYSEY_ELEGANCE_MAX and KAYSEY_MAESTRO_ID in affordable:
        # Reaching 30 Elegance means Maestro is the very next legal action.
        affordable = [KAYSEY_MAESTRO_ID]

    # If at least one different page is playable, do not immediately repeat the same
    # page. This is the hard guard against Paid in Advance / cheap-cycle spam. A repeat
    # remains legal when it is literally the only affordable option.
    non_repeats = [cid for cid in affordable if cid != fighter.last_card_id]
    if non_repeats:
        affordable = non_repeats

    health_ratio = fighter.hp / max(1, fighter.max_hp)
    opponent_ratio = opponent.hp / max(1, opponent.max_hp)
    trait = str(fighter.player.get("trait_name", ""))
    preferred_tags = trait_preferred_card_tags(fighter)
    scored: List[Tuple[float, str]] = []
    min_affordable_uses = min((fighter.page_use_counts.get(cid, 0) for cid in affordable), default=0)
    index_cycle_active = fighter.singleton and index_build_active(fighter)
    index_proxy_cycle = fighter.singleton and index_proxy_build_active(fighter) and not fighter.blade_unlocked

    for card_id in affordable:
        card = card_for_player_preview(CARDS_BY_ID[card_id], fighter.player)
        if card_id == AMMY_STANCE_CARD_ID:
            card = ammy_stance_variant(fighter, card)

        score = random.uniform(0.0, 1.8)
        score += card.clash_bonus * 0.68
        score += (card.damage_multiplier - 1.0) * 4.6
        score += card.block_percent * (7.0 if health_ratio < 0.50 else 2.8)
        score += card.dodge_percent * (8.0 if health_ratio < 0.40 else 3.2)

        # General tactical roles.
        if card_has_tag(card, "healing"):
            score += 3.3 if health_ratio < 0.70 else -0.8
        if card_has_tag(card, "block") and health_ratio < 0.58:
            score += 2.0
        if card_has_tag(card, "protection") and health_ratio < 0.65:
            score += 2.3
        if card_has_tag(card, "shield"):
            shield_cap = max(1, math.ceil(shield_reference_hp(fighter) * SHIELD_REFERENCE_CAP_PERCENT))
            score += 2.2 if fighter.shield < shield_cap * 0.55 else -1.8
        if card_has_tag(card, "finisher") and opponent_ratio < 0.40:
            score += 3.8
        if card_has_tag(card, "draw") and len(fighter.hand) <= 2:
            score += 1.4
        if card_has_tag(card, "light") and fighter.light <= max(2, fighter.max_light // 2):
            score += 1.8
        if card_has_tag(card, "discard"):
            # Discard pages need fuel. Do not spam them with an empty/near-empty hand.
            score += 1.4 if len(fighter.hand) >= 2 else -3.0
        if card_has_tag(card, "reload"):
            ammo = total_loaded_rounds(fighter)
            score += (14.0 if ammo <= 2 else (7.0 if ammo <= 5 else 1.0))
            if fighter.exhausted_pages:
                score += 4.0
        if card_has_tag(card, "ranged"):
            ammo = total_loaded_rounds(fighter)
            need = ranged_bullet_cost(card)
            if ammo <= 0:
                score -= 18.0
            elif ammo < need:
                score -= 7.0
            else:
                score += min(5.0, ammo * 0.55)
        if rexiniu_build_active(fighter):
            dance_bank = banked_dance_rounds(fighter)
            dance_target = 24  # two full 6-round Dance conversions = 24 stored rounds.
            if card.card_id == "rexiniu_dragging_force":
                base_drag = 90.0 if fighter.rhino_marks > 0 else (220.0 if fighter.ballistic_rounds > 0 else 4.0)
                # Once Dance has started, Rèxīniú deliberately holds her ranged finisher
                # until the bank is large enough to make the eventual shot worth it.
                if fighter.dance_primed and dance_bank < dance_target:
                    base_drag -= 70.0
                elif dance_bank >= dance_target:
                    base_drag += 160.0
                score += base_drag
            elif card.card_id == "rexiniu_big_things":
                if fighter.dance_primed and dance_bank < dance_target:
                    score += 34.0 if magazine_rounds(fighter) <= 5 else 14.0
                else:
                    score += 18.0 if total_loaded_rounds(fighter) <= 5 else -2.0
            elif card.card_id == "rexiniu_come_lets_dance":
                if magazine_rounds(fighter) >= 3 and dance_bank < dance_target:
                    score += 85.0 + min(20.0, magazine_rounds(fighter) * 2.0)
                else:
                    score -= 30.0
            elif card_has_tag(card, "ranged") and fighter.dance_primed:
                # Preserve the reserve while it is still being built; once the target is
                # reached, strongly prefer any ammo page so the entire bank goes BOOM.
                score += 75.0 if dance_bank >= dance_target else -45.0
        if card_has_tag(card, "low_hp") and health_ratio <= 0.30:
            score += 4.0
        if card_has_tag(card, "nullification") and fighter.devoured_statuses > 0:
            score += 5.0 + min(6.0, fighter.devoured_statuses * 0.45)
        if card_has_tag(card, "ultimate"):
            score += 2.5 if opponent_ratio < 0.65 else -0.3
        if card_has_tag(card, "singleton") and fighter.singleton:
            score += 3.5

        if fighter.grey_mediocracy:
            if card.card_id == "preparation":
                score += 260.0 if fighter.light >= 30 else -500.0
            elif fighter.light < 30:
                score += max(0.0, 18.0 - 6.0 * card.cost)
            if card.card_id in {"youre_too_slow", "struggle"}:
                score += 5.0

        # Universal Thumb Dance page: any current/future bullet identity can bank ammunition.
        if card.card_id == "rexiniu_come_lets_dance":
            if magazine_rounds(fighter) >= 3:
                score += 35.0 + min(18.0, magazine_rounds(fighter) * 2.0)
                if banked_dance_rounds(fighter) >= 12:
                    score -= 12.0
            else:
                score -= 45.0

        # Charge planning: build toward a signature first, then spend efficiently.
        if charge_build_active(fighter) or card_has_tag(card, "charge"):
            cap = charge_capacity(fighter)
            signature_id, reserve = charge_signature_reserve(fighter)
            signature_ready = bool(signature_id and fighter.card_cooldowns.get(signature_id, 0) <= 0)
            is_gain = card_has_tag(card, "charge_gain") or card.card_id in CARD_CHARGE_GAINS
            is_spend = card_has_tag(card, "charge_spend") or card.card_id in CARD_CHARGE_COSTS
            if is_gain:
                missing = max(0, cap - fighter.charge)
                score += min(24.0, 4.0 + missing * 1.8)
                if signature_ready and fighter.charge < reserve:
                    score += 24.0
                if fighter.charge >= cap:
                    score -= 18.0
            if is_spend:
                cost = CARD_CHARGE_COSTS.get(card.card_id, 0)
                if cost and fighter.charge < cost:
                    score -= 14.0
                if signature_ready and reserve > 0 and card.card_id != signature_id and fighter.charge - cost < reserve:
                    score -= 45.0
                elif fighter.charge >= max(6, reserve) and cost:
                    score += 6.0
            if signature_id and card.card_id == signature_id:
                score += 180.0 if fighter.charge >= reserve else -300.0
            if card.card_id == "energy_conversion":
                score += 22.0 if fighter.light <= max(2, fighter.max_light // 2) and fighter.charge >= 4 else -8.0
            if card.card_id == "leap":
                score += 8.0 if fighter.charge >= 3 and len(fighter.hand) <= 2 else -2.0
            if card.card_id == "r_disposal" and fighter.charge >= 20:
                score += 130.0 + (60.0 if opponent_ratio <= 0.50 else 0.0)

        # Index / Proxy cycling: these decks are supposed to reveal many different
        # Prescripts quickly. Before Blade Unlocked, a page the fighter has not used
        # yet is vastly more valuable than repeating a familiar one. The generated
        # Unlock chain gets near-forced priority so Locked Potential can actually
        # reach its six-unique-page condition in a reasonable number of clashes.
        if index_cycle_active:
            if card.card_id not in fighter.unique_cards_used:
                score += 42.0
            else:
                score -= 6.0

            if index_proxy_cycle:
                if card.card_id == "unlock_i":
                    score += 150.0
                elif card.card_id == "unlock_ii":
                    score += 170.0
                elif card.card_id == "unlock_iii":
                    score += 145.0 if card.card_id not in fighter.unique_cards_used else 20.0
                elif card.card_id not in fighter.unique_cards_used:
                    score += 28.0

                # Hand economy pages help expose the rest of the Singleton deck once
                # the immediate Unlock step is not available.
                if card.card_id in {"multislash", "will_of_the_prescript"}:
                    score += 12.0

        # Build/status synergy.
        if card_has_tag(card, "burn"):
            if trait == "Liu Hothead" or "liu" in fighter.weapon.weapon_id or "liu" in fighter.outfit.outfit_id:
                score += 3.0
            if opponent.burn > 0:
                score += min(2.0, opponent.burn * 0.12)
        if card_has_tag(card, "bleed"):
            if fighter.weapon.weapon_id in {"hook_office_shiv", "stray_dog_gauntlets", "jikan_rusted_chain", "dong_hwan_cleaver", "sayo_katana"} or fighter.outfit.outfit_id in {"jikan_chain_coat", "dong_hwan_coat", "sayo_kurokumo_robe"}:
                score += 2.8
            if opponent.bleed > 0:
                score += min(2.2, opponent.bleed * 0.14)
        if card_has_tag(card, "discard") and (
            trait == "Thumb Bookkeeper"
            or fighter.weapon.weapon_id in {"molar_scrap_cleaver", "hanafuda_loaded_deck", "kalo_sottocapo_rifle", "irina_policy_case", "mikazuki_battleship"}
            or fighter.outfit.outfit_id in {"molar_office_jacket", "hanafuda_gambler_suit", "kalo_sottocapo_coat", "irina_executive_suit", "wokou_sonae_admiral"}
        ):
            score += 3.0
        if card_has_tag(card, "ranged") and fighter.weapon.weapon_id in {"kalo_sottocapo_rifle", "mikazuki_battleship"}:
            score += 2.7
        if card_has_tag(card, "evade") and (
            trait in {"WARP Frequent Flyer", "Shi Association Overtime", "The Purple Tear"}
            or fighter.outfit.dodge_percent >= 0.25
            or fighter.weapon.weapon_id == "w_charge_blade"
        ):
            score += 2.2

        score += 0.90 * sum(1 for tag in preferred_tags if card_has_tag(card, tag))

        # Signature pages: V15 gives them decisive priority once they are actually in
        # hand and affordable. Generated transformations/finishers are even stronger,
        # so an unlocked E.G.O or arsenal payoff is not ignored for ten clashes.
        if fighter.weapon.unique_card_id == card.card_id:
            score += 38.0
        if card.card_id == "boundary_of_death":
            score += 42.0 if opponent_ratio < 0.65 else 34.0
        if card.card_id in {"manifest_ego_red_mist", "manifest_ego_xiao"}:
            score += 150.0
        if card.card_id == "great_split_vertical_red_mist":
            score += 85.0
        if card.card_id == "great_split_horizontal" and fighter.red_mist_ego:
            score += 135.0
        if card.card_id == "degraded_pillar" and fighter.weapon.weapon_id == BINAH_WEAPON_ID:
            score += 62.0
        if card.card_id == "final_impromptu":
            score += 55.0 if fighter.blue_vibration >= 3 else 24.0
        if card.card_id == "mirage_storm":
            score += 110.0 + min(15.0, fighter.purple_tear_switches * 3.0)
        if card.card_id == "raging_storm_love" and fighter.xiao_ego:
            score += 130.0
        if card.card_id == "distorted_blade":
            score += 52.0
        if card.card_id == "true_trigram_formation" and hana_build_active(fighter):
            score += 50.0
        if card.card_id in {"bloodspreading", "pitch_black_pulverizer"}:
            score += 48.0
        if card.card_id == AGNA_HOLLOW_POINT_ID:
            score += 320.0 if fighter.hexagrams >= AGNA_MAX_HEXAGRAMS else -320.0
        if card.card_id == LUVRIA_HOPEFUL_TOMORROW_ID:
            score += 22.0 + (12.0 if fighter.light <= max(2, fighter.max_light // 2) else 0.0)
        if card.card_id == RITA_EGO_ID:
            score += 210.0 if not fighter.rita_ego else -250.0
        if card.card_id == RITA_AND_OVER_ID:
            score += 300.0 if fighter.rita_and_over_pending else -300.0
        if card.card_id == RITA_UP_ID:
            score += (42.0 + min(8.0, fighter.bleed * 0.20)) if fighter.bleed >= RITA_UP_BLEED_REQUIREMENT else -300.0
        if card.card_id == RITA_RUSH_FORWARD_ID:
            score += (58.0 + min(10.0, fighter.bleed * 0.25)) if fighter.bleed >= RITA_RUSH_BLEED_REQUIREMENT else -300.0
        if card.card_id in {"multislash", "will_of_the_prescript"} and fighter.singleton and len(fighter.hand) <= 2:
            score += 8.0
        if card.card_id in {"castigation", "decapitation"}:
            score += 90.0 if fighter.blade_unlocked else -300.0
        if card.card_id == GRANHIER_AZURE_FLAME_ID:
            score += 14.0 + min(26.0, (fighter.burn + fighter.azure_flame) * 1.2)
            if fighter.granhier_enraged_azure:
                score += 260.0
        if card.card_id == GRANHIER_DRAZKHLOR_ID:
            score += 12.0 + (10.0 if fighter.light <= fighter.max_light // 2 else 0.0)
        if kaysey_build_active(fighter):
            if card.card_id == KAYSEY_MAESTRO_ID:
                score += 1500.0 if fighter.elegance >= KAYSEY_ELEGANCE_MAX else -400.0
            elif card.card_id == "kaysey_i_will_succeed":
                score += 500.0 if fighter.kaysey_will_succeed_pending else -400.0
            elif fighter.kaysey_desperate:
                if card.card_id == "kaysey_envy":
                    score += 1400.0 if fighter.kaysey_envy_finale_pending else -260.0
                elif card.card_id in KAYSEY_DESPERATE_DECK:
                    uses = fighter.page_use_counts.get(card.card_id, 0)
                    score += 65.0 - 18.0 * uses
                    if uses == 0 and card.card_id in {"kaysey_captured_moment_desperate", "kaysey_mook_workshop_desperate"}:
                        score += 34.0
                elif card.card_id in {"kaysey_godflame", "kaysey_day_x_desperate"}:
                    score += 58.0 if fighter.desperation <= 10 else 12.0
            elif card.card_id == "kaysey_day_x":
                score += 25.0 if fighter.elegance >= 16 else 4.0

        if fighter.raid_boss_key and card_has_tag(card, "mass_attack"):
            # Raid mass attacks are encounter mechanics, not optional flavour. Once the
            # scheduler places one in hand it should beat ordinary signature priorities.
            score += 260.0

        # Long-term diversity pressure. This is intentionally softer than a hard
        # cooldown: engines can repeat when tactically correct, but a page that has
        # already been spammed is less attractive than an equally viable page that
        # has barely been used. This specifically prevents Paid in Advance /
        # Equivalent Exchange from becoming every-other-clash autopilot.
        excess_uses = max(0, fighter.page_use_counts.get(card.card_id, 0) - min_affordable_uses)
        score -= 1.85 * excess_uses

        # Residual repeat penalty (previous-previous card); immediate repeats were
        # already filtered above whenever an alternative existed.
        if fighter.previous_card_id == card.card_id:
            score -= 1.5
        if card.cost == fighter.light:
            score += 0.35

        # Black Silence: use every supplied workshop exactly as an arsenal rotation.
        if fighter.weapon.weapon_id == BLACK_SILENCE_WEAPON_ID:
            if card.card_id == BLACK_SILENCE_FURIOSO_ID:
                score += 300.0 if BLACK_SILENCE_REQUIRED_PAGES.issubset(fighter.black_silence_used_pages) else -300.0
            elif card.card_id in BLACK_SILENCE_REQUIRED_PAGES:
                score += 24.0 if card.card_id not in fighter.black_silence_used_pages else -18.0

        scored.append((score, card_id))

    scored.sort(reverse=True)
    best_score = scored[0][0]
    near_best = [card_id for score, card_id in scored if score >= best_score - 1.5]
    near_best_weights = [combat_page_selection_weight(CARDS_BY_ID[card_id]) for card_id in near_best]
    chosen_id = random.choices(near_best, weights=near_best_weights, k=1)[0]

    # Remove only from THIS fighter's hand and stage movement until clash end.
    fighter.hand.remove(chosen_id)
    chosen = card_for_player_preview(CARDS_BY_ID[chosen_id], fighter.player)
    if chosen_id == AMMY_STANCE_CARD_ID:
        chosen = ammy_stance_variant(fighter, chosen)

    fighter.active_card_id = chosen_id
    if chosen_id in {BLACK_SILENCE_FURIOSO_ID, AGNA_HOLLOW_POINT_ID, RITA_UP_ID, RITA_RUSH_FORWARD_ID, RITA_AND_OVER_ID, KAYSEY_MAESTRO_ID, "kaysey_day_x", "kaysey_day_x_desperate", "kaysey_envy", "kaysey_godflame", "kaysey_i_will_succeed"}:
        fighter.active_card_destination = "remove"
    elif card_has_tag(chosen, "exhaust"):
        fighter.active_card_destination = "exhaust"
    else:
        fighter.active_card_destination = "discard"
    fighter.light = max(0, fighter.light - chosen.cost)

    fighter.actions_taken += 1
    if fighter.weapon.weapon_id == BLACK_SILENCE_WEAPON_ID:
        if chosen.card_id in BLACK_SILENCE_REQUIRED_PAGES:
            fighter.black_silence_used_pages.add(chosen.card_id)
        elif chosen.card_id == BLACK_SILENCE_FURIOSO_ID:
            fighter.black_silence_used_pages.clear()
            fighter.black_silence_furioso_generated = False

    fighter.page_use_counts[chosen.card_id] = fighter.page_use_counts.get(chosen.card_id, 0) + 1
    fighter.unique_cards_used.add(chosen.card_id)
    begin_card_cooldown(fighter, chosen)
    proxy_locked_potential = index_proxy_build_active(fighter)
    if proxy_locked_potential and fighter.singleton and len(fighter.unique_cards_used) >= 6 and not fighter.blade_unlocked:
        fighter.blade_unlocked = True
        signature_id = "castigation" if fighter.weapon.weapon_id == "esther_proxy_blade" else ("decapitation" if fighter.weapon.weapon_id == "hubert_proxy_gauntlets" else None)
        if signature_id and not special_page_present(fighter, signature_id):
            fighter.hand.append(signature_id)
    fighter.previous_card_id = fighter.last_card_id
    fighter.last_card_id = chosen.card_id
    if fighter.previous_card_id and fighter.previous_card_id != chosen.card_id:
        fighter.distinct_card_chain = min(5, fighter.distinct_card_chain + 1)
    else:
        fighter.distinct_card_chain = 0
    return chosen


def trait_clash_bonus(
    fighter: FighterState,
    card: CombatCard,
    opponent: FighterState,
) -> int:
    trait = str(fighter.player.get("trait_name", ""))
    bonus = 0
    if trait == "Strongest Grade 1":
        bonus += 2
    elif trait == "Colour Candidate":
        bonus += 1
    if trait == "Grade 9 Fixer on Probation":
        if card.rank in {"E", "D"}:
            bonus += 2
        elif card.rank == "C":
            bonus += 1
    if trait == "The Red Mist" and card_has_tag(card, "offence"):
        bonus += 1
    if trait == "The Red Gaze" and opponent.hp > fighter.hp:
        bonus += 1
    if trait == "Seven Association Gossip" and fighter.actions_taken == 1:
        bonus += 3
    if trait == "Index Messenger" and fighter.actions_taken % 3 == 0:
        bonus += 2
    if trait == "Combat Relay" and fighter.actions_taken > 0 and fighter.actions_taken % 3 == 0 and fighter.distinct_card_chain >= 1:
        bonus += 1
    if trait == "Blue Reverberation":
        bonus += min(2, fighter.distinct_card_chain // 2)
    if (
        trait == "Library Guest"
        and opponent.previous_card_id is not None
        and opponent.last_card_id == opponent.previous_card_id
    ):
        bonus += 2
    if trait == "The Perfect Prescript" and fighter.actions_taken == fighter.prescript_clash:
        bonus += 6
    if card_has_tag(card, "block") or card_has_tag(card, "evade"):
        bonus += fighter.endurance
    if card_has_tag(card, "slash") and fighter.next_slash_clash_bonus:
        bonus += fighter.next_slash_clash_bonus
    bonus += fighter.next_clash_bonus + fighter.temporary_clash_bonus
    if fighter.grey_mediocracy:
        bonus += (1 if fighter.grey_shin else 0) + fighter.grey_mang_rings
    return bonus


def trait_dodge_bonus(fighter: FighterState, card: CombatCard, guild_id: int) -> float:
    trait = str(fighter.player.get("trait_name", ""))
    bonus = 0.0
    if trait == "Selective Cowardice" and fighter.hp <= fighter.max_hp * 0.35:
        bonus += 0.10
    if trait == "Night Owl" and (fighter.actions_taken >= 8 or curfew_state_for(guild_id).phase == "active"):
        bonus += 0.05
    if trait == "WARP Frequent Flyer":
        bonus += 0.07
    if trait == "Shi Association Overtime" and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 0.10
    if trait == "The Purple Tear" and card_has_tag(card, "evade"):
        bonus += 0.07
    return bonus


def legendary_gear_rank_steps(fighter: FighterState, item_rank: str, rarity: str) -> int:
    if rarity != "Legendary":
        return 0
    return max(0, min(3, rank_index(fighter.rank) - rank_index(item_rank)))


def outfit_dodge_bonus(fighter: FighterState, opponent: FighterState) -> float:
    bonus = fighter.outfit.dodge_percent
    if fighter.weapon.weapon_id == "purple_tear_replica":
        bonus += 0.03
    if fighter.outfit.outfit_id == "hook_fixers_harness" and opponent.bleed > 0:
        bonus += 0.05
    if fighter.outfit.outfit_id == "dong_hwan_coat" and opponent.bleed > 0:
        bonus += 0.08
    if fighter.outfit.outfit_id == "shi_section_coat" and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 0.07
    if fighter.outfit.outfit_id == "rats_hoodie" and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 0.06
    if fighter.outfit.outfit_id == "yujin_exhausted_coat" and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 0.08
    if fighter.weapon.weapon_id == "shi_assassin_blade" and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 0.05
    if fighter.outfit.outfit_id == "allen_night_awl_coat":
        bonus += 0.04
    if fighter.outfit.outfit_id == "sayo_kurokumo_robe" and (
        card_has_tag(CARDS_BY_ID.get(fighter.last_card_id or "", CARDS_BY_ID["evade"]), "slash")
        or card_has_tag(CARDS_BY_ID.get(fighter.last_card_id or "", CARDS_BY_ID["evade"]), "bleed")
    ):
        bonus += 0.05
    if fighter.outfit.outfit_id == "purple_tear_coat" and fighter.purple_tear_stance == "defensive":
        bonus += 0.10
    if fighter.outfit.outfit_id == "tanya_lheure_du_loup" and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 0.08
    if fighter.outfit.outfit_id == "rose_warp_suit" and fighter.charge >= 8:
        bonus += 0.05
    if fighter.outfit.outfit_id == "w_cleanup_suit" and fighter.charge >= 6:
        bonus += 0.04
    if fighter.grey_mediocracy:
        bonus += (0.05 if fighter.grey_shin else 0.0) + 0.03 * fighter.grey_mang_rings
    if fighter.outfit.outfit_id == "sen_warp_suit" and fighter.charge >= 8:
        bonus += 0.05
    if fighter.outfit.outfit_id == "myo_rabbit_suit" and fighter.charge >= 11:
        bonus += 0.05
    mastery_steps = legendary_gear_rank_steps(fighter, fighter.outfit.rank, fighter.outfit.rarity)
    if mastery_steps:
        bonus += min(0.04, 0.01 * mastery_steps)
    return bonus


def trait_block_bonus(fighter: FighterState, card: CombatCard) -> float:
    trait = str(fighter.player.get("trait_name", ""))
    bonus = 0.0
    if trait == "Backstreet Philosopher" and fighter.hp >= fighter.max_hp * 0.75:
        bonus += 0.05
    if trait == "Zwei Formation Caller":
        bonus += 0.05
    if trait == "Zwei Doorstop" and card_has_tag(card, "block"):
        bonus += 0.08
    if trait == "E.G.O. Tourist" and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 0.08
    if trait == "The Purple Tear" and card_has_tag(card, "block"):
        bonus += 0.08
    if trait == "Black Forest Omen" and fighter.actions_taken % 4 == 0:
        bonus += 0.10
    return bonus


def outfit_block_bonus(fighter: FighterState, opponent: FighterState) -> float:
    bonus = fighter.outfit.block_percent
    if fighter.weapon.weapon_id == "purple_tear_replica":
        bonus += 0.03
    if ammy_build_active(fighter):
        bonus += 0.04 * fighter.ammy_sheut_spirit
        if fighter.ammy_shin:
            bonus += 0.10
    if rexiniu_build_active(fighter) and fighter.rexiniu_shin:
        bonus += 0.08 if fighter.outfit.outfit_id == REXINIU_OUTFIT_ID else 0.04
    if (
        fighter.outfit.outfit_id == "hana_officer_uniform"
        and rank_index(fighter.rank) > rank_index(opponent.rank)
    ):
        bonus += 0.05
    if fighter.weapon.weapon_id == "zwei_training_blade":
        bonus += 0.05
    if fighter.outfit.outfit_id == "udjat_desert_mantle" and fighter.protection > 0:
        bonus += 0.04
    if fighter.outfit.outfit_id == "purple_tear_coat" and fighter.purple_tear_stance == "defensive":
        bonus += 0.12
    if fighter.outfit.outfit_id == "w_cleanup_suit" and fighter.charge >= 6:
        bonus += 0.04
    if fighter.outfit.outfit_id == "sen_warp_suit" and fighter.charge >= 8:
        bonus += 0.05
    if fighter.outfit.outfit_id == "nemo_cane_suit" and fighter.charge >= 6:
        bonus += 0.05
    if fighter.outfit.outfit_id == "maxim_rhino_suit" and fighter.charge >= 11:
        bonus += 0.08
    if fighter.grey_mediocracy:
        bonus += (0.05 if fighter.grey_shin else 0.0) + 0.03 * fighter.grey_mang_rings
    mastery_steps = legendary_gear_rank_steps(fighter, fighter.outfit.rank, fighter.outfit.rarity)
    if mastery_steps:
        bonus += min(0.06, 0.015 * mastery_steps)
    return bonus


def weapon_clash_bonus(
    fighter: FighterState,
    card: CombatCard,
    opponent: FighterState,
) -> int:
    bonus = fighter.weapon.clash_bonus
    if fighter.weapon.weapon_id == "gaze_office_spear" and opponent.hp < opponent.max_hp:
        bonus += 1
    if fighter.weapon.weapon_id == "yujin_sword" and card.cost >= 4:
        bonus += 1
    if fighter.weapon.weapon_id == "hana_judgement_blade":
        bonus += max(0, (rank_index(fighter.rank) - rank_index(opponent.rank)) // 2)
    if fighter.outfit.outfit_id == "yujin_exhausted_coat" and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 2
    if fighter.weapon.weapon_id == "old_revolver" and fighter.actions_taken == 1:
        bonus += 1
    if (
        fighter.weapon.weapon_id == "full_stop_rifle"
        and fighter.actions_taken <= 3
        and card_has_tag(card, "offence")
    ):
        bonus += 1
    if fighter.outfit.outfit_id == "threadbare_office_suit" and fighter.actions_taken == 1:
        bonus += 1
    if fighter.outfit.outfit_id == "jikan_chain_coat" and fighter.bleed > 0:
        bonus += 1
    if fighter.outfit.outfit_id == "salvador_veteran_coat" and opponent.burn > 0:
        bonus += 1
    if fighter.weapon.weapon_id == "oscar_wedge_spear" and card_has_tag(card, "pierce"):
        bonus += 1
    if fighter.outfit.outfit_id == "bamboo_kim_robe" and card_has_tag(card, "slash"):
        bonus += 2
    if fighter.outfit.outfit_id == "mei_liu_uniform" and fighter.light >= fighter.max_light:
        bonus += 1
    if fighter.blade_unlocked:
        bonus += 1
    if fighter.outfit.outfit_id in {"chun_liu_uniform", "miris_liu_uniform"} and opponent.burn >= 6:
        bonus += 1
    if fighter.outfit.outfit_id == "bayard_office_coat" and fighter.fragile > 0:
        bonus += 2
    if fighter.outfit.outfit_id == "allen_night_awl_coat" and opponent.fragile > 0:
        bonus += 2
    if fighter.weapon.weapon_id == "night_awl_stiletto" and card_has_tag(card, "pierce") and opponent.fragile > 0:
        bonus += 1
    if fighter.weapon.weapon_id == "bayard_breakthrough_spear" and fighter.fragile > 0:
        bonus += 2
    if fighter.weapon.weapon_id == "hubert_proxy_gauntlets":
        opponent_card = CARDS_BY_ID.get(opponent.active_card_id or "")
        if opponent_card is not None and (card_has_tag(opponent_card, "block") or card_has_tag(opponent_card, "evade")):
            bonus += 1
    if fighter.outfit.outfit_id == "index_proselyte_mantle" and fighter.singleton and fighter.actions_taken > 0 and fighter.actions_taken % 3 == 0:
        bonus += 1
    if fighter.weapon.weapon_id == "claw_execution_blade" and opponent.hp <= opponent.max_hp * 0.35:
        bonus += 1
    if fighter.outfit.outfit_id == ZENA_OUTFIT_ID and opponent.fairy > 0:
        bonus += 1
    if fighter.outfit.outfit_id == RED_MIST_OUTFIT_ID and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 2
    if fighter.red_mist_ego and fighter.weapon.weapon_id == RED_MIST_WEAPON_ID:
        bonus += 2
    if fighter.weapon.weapon_id == PURPLE_TEAR_WEAPON_ID:
        bonus += 2 if fighter.purple_tear_stance == "offensive" else 0
    if fighter.outfit.outfit_id == "tanya_lheure_du_loup" and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 2
    if fighter.outfit.outfit_id == "elena_bloodred_dress" and opponent.bleed >= 8:
        bonus += 2
    if rita_build_active(fighter):
        # Self-Bleed is fuel, not a second weapon. The old +1 per four stacks snowballed too hard.
        bonus += min(3, fighter.bleed // 12)
        if fighter.rita_ego:
            bonus += 1
    if fighter.weapon.weapon_id == GRANHIER_WEAPON_ID:
        bonus += min(2, (fighter.burn + fighter.azure_flame) // 10)
    if fighter.weapon.weapon_id == "yan_distorted_blade" and card.card_id in {"will_of_the_city", "sword_of_volition", "yan_lock", "baleful_brand", "distorted_blade"}:
        bonus += 1
    # Charge equipment thresholds.
    if fighter.weapon.weapon_id == "rose_warp_blade" and fighter.charge >= 8 and card_has_tag(card, "charge"):
        bonus += 1
    if fighter.weapon.weapon_id == "sen_warp_spear" and fighter.charge >= 8 and card_has_tag(card, "charge"):
        bonus += 1
    if fighter.weapon.weapon_id in {"myo_rabbit_blades", "rudolph_reindeer_blade", NIKOLAI_WEAPON_ID} and fighter.charge >= 11 and card_has_tag(card, "offence"):
        bonus += 1
    if fighter.weapon.weapon_id in R_CORP_WEAPON_IDS and fighter.charge >= 30 and card_has_tag(card, "offence"):
        bonus += 1
    if fighter.outfit.outfit_id == NIKOLAI_OUTFIT_ID and fighter.charge >= 11:
        bonus += 1
    if str(fighter.player.get("trait_name", "")) == "Triple-R Veteran" and fighter.charge >= 11:
        bonus += 1
    if str(fighter.player.get("trait_name", "")) == "WARP Battery Technician" and card_has_tag(card, "charge_spend") and fighter.charge >= 8:
        bonus += 1
    # Mythic identities receive only a narrow +1 edge on ordinary identity pages;
    # signatures/ultimates keep their own explicit numbers so tuned Legendary builds can still clash them out.
    is_signature = fighter.weapon.unique_card_id == card.card_id
    if (fighter.weapon.rarity == "Mythic" or fighter.outfit.rarity == "Mythic") and not is_signature and not card_has_tag(card, "ultimate"):
        bonus += 1
    mastery_steps = legendary_gear_rank_steps(fighter, fighter.weapon.rank, fighter.weapon.rarity)
    if mastery_steps:
        bonus += (mastery_steps + 1) // 2
    return bonus


def update_grey_mediocracy_state(fighter: FighterState, notes: Optional[List[str]] = None) -> None:
    if not fighter.grey_mediocracy:
        return
    if fighter.light > GREY_MEDIOCRACY_BASE_FULL_LIGHT and not fighter.grey_shin:
        fighter.grey_shin = True
        if notes is not None:
            notes.append("⚪ **Grey Mediocracy — Shin:** overflowing past 10 Light awakened Shin (+1 clash). Excess Light remains stored instead of being discarded.")
    rings = 0
    for threshold in (15, 22, 30):
        if fighter.light >= threshold:
            rings += 1
    if rings > fighter.grey_mang_rings:
        gained = rings - fighter.grey_mang_rings
        fighter.grey_mang_rings = rings
        if notes is not None:
            notes.append(f"⭕ **Grey Mediocracy — Mang:** forged {gained} ring(s); now {fighter.grey_mang_rings}/3. Rings persist for the battle.")


def ranged_page_immunity(fighter: FighterState) -> bool:
    # Intrinsic identity immunity: changing one gear slot for a mixed build does not
    # switch off Argalia's Reverberation or Ammy's ultrasonic-ear defence.
    return (
        fighter.weapon.weapon_id == "blue_reverb_scythe"
        or fighter.outfit.outfit_id == "blue_reverb_attire"
        or ammy_build_active(fighter)
    )


def rapid_gashes_extra_copies(fighter: FighterState) -> int:
    zones = [fighter.hand, fighter.draw_pile, fighter.discard_pile, fighter.pending_discards]
    count = sum(zone.count("r_rapid_gashes") for zone in zones)
    count += 1 if fighter.active_card_id == "r_rapid_gashes" else 0
    return min(3, max(0, count - 1))


def trait_damage_multiplier(
    fighter: FighterState,
    opponent: FighterState,
    guild_id: int,
    card: CombatCard,
) -> float:
    trait = str(fighter.player.get("trait_name", ""))
    multiplier = 1.0

    if trait == "Polite Menace" and not fighter.first_hit_done:
        multiplier *= 1.08
    if trait == "Professional Hater" and opponent.hp >= opponent.max_hp * 0.75:
        multiplier *= 1.08
    if trait == "Disaster Magnet" and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.10
    if trait == "The Red Mist":
        if fighter.hp <= fighter.max_hp * 0.50:
            multiplier *= 1.20
        if fighter.hp <= fighter.max_hp * 0.20:
            multiplier *= 1.15
    if trait == "The Red Gaze" and opponent.hp > fighter.hp:
        multiplier *= 1.15
    if trait == "Shi Association Overtime" and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.15
    if trait == "Night Owl" and (curfew_state_for(guild_id).phase == "active" or fighter.actions_taken >= 8):
        multiplier *= 1.10
    if trait == "E.G.O. Tourist" and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.10
    if trait == "The Black Silence":
        multiplier *= 1.0 + (0.05 * min(5, fighter.distinct_card_chain))
    if trait == "Index Messenger" and fighter.actions_taken % 3 == 0:
        multiplier *= 1.10
    if trait == "Black Forest Omen" and fighter.actions_taken % 4 == 0:
        multiplier *= 1.20
    if (
        trait == "Angelica's Echo"
        and fighter.actions_taken % 3 == 0
        and fighter.distinct_card_chain >= 2
    ):
        multiplier *= 1.30
    if trait == "The Perfect Prescript" and fighter.actions_taken == fighter.prescript_clash:
        multiplier *= 1.30
    if trait == "The Purple Tear" and card_has_tag(card, "offence"):
        multiplier *= 1.12
    if trait == "Grade 9 Fixer on Probation" and card.rank in {"E", "D"}:
        multiplier *= 1.08
    if trait == "Combat Relay" and fighter.actions_taken > 0 and fighter.actions_taken % 3 == 0 and fighter.distinct_card_chain >= 1:
        multiplier *= 1.10
    if fighter.grey_mediocracy:
        multiplier *= 1.0 + 0.06 * fighter.grey_mang_rings

    return multiplier


def weapon_damage_multiplier(
    fighter: FighterState,
    opponent: FighterState,
    card: CombatCard,
) -> float:
    multiplier = fighter.weapon.damage_multiplier
    wid = fighter.weapon.weapon_id
    if wid == "office_baton" and not fighter.first_hit_done:
        multiplier *= 1.05
    elif wid == "rusted_pipe" and opponent.hp <= opponent.max_hp * 0.40:
        multiplier *= 1.08
    elif wid == "bent_kitchen_knife" and card_has_tag(card, "healing"):
        multiplier *= 1.08
    elif wid == "old_revolver" and fighter.actions_taken == 1:
        multiplier *= 1.20
    elif wid == "yujin_sword" and card.cost >= 4:
        multiplier *= 1.10
    elif wid == "backstreet_axe" and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.15
    elif wid == "workshop_spear" and card_has_tag(card, "pierce"):
        multiplier *= 1.08
    elif wid == "iron_brotherhood_fists" and card_has_tag(card, "block"):
        multiplier *= 1.10
    elif wid == "dawn_office_longsword" and card_has_tag(card, "burn"):
        multiplier *= 1.08
    elif wid == "full_stop_rifle" and fighter.actions_taken <= 3 and card_has_tag(card, "offence"):
        multiplier *= 1.15
    elif wid == "stray_dog_gauntlets" and card_has_tag(card, "bleed"):
        multiplier *= 1.08
    elif wid == "shi_assassin_blade" and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.10
    elif wid == "w_charge_blade" and card_has_tag(card, "charge"):
        multiplier *= 1.06
    elif wid == "claw_execution_blade" and opponent.hp <= opponent.max_hp * 0.35:
        multiplier *= 1.30 if opponent.hp <= opponent.max_hp * 0.20 else 1.15
    elif wid == "purple_tear_replica":
        multiplier *= 1.05
    elif wid == "durandal":
        multiplier *= 1.0 + min(0.20, fighter.distinct_card_chain * 0.04)
    elif wid == "workshop_carbine" and fighter.attacks_landed < 2:
        multiplier *= 1.15
    elif wid == "salvador_stigma_blade" and card_has_tag(card, "burn"):
        multiplier *= 1.12
    elif wid == "jikan_rusted_chain" and card_has_tag(card, "bleed"):
        multiplier *= 1.15
    elif wid == "dong_hwan_cleaver" and card_has_tag(card, "bleed"):
        multiplier *= 1.12
    elif wid == "sayo_katana" and card_has_tag(card, "slash") and opponent.bleed > 0:
        multiplier *= 1.10
    elif wid == "oscar_wedge_spear" and card_has_tag(card, "pierce"):
        multiplier *= 1.10
    elif wid == "bamboo_kim_blade" and card_has_tag(card, "slash"):
        multiplier *= 1.15
    elif wid == "mei_iron_gauntlets" and card_has_tag(card, "burn"):
        multiplier *= 1.15
    elif wid == "boris_steel_knuckles" and card_has_tag(card, "block"):
        multiplier *= 1.20
    elif wid == "kalo_sottocapo_rifle" and card_has_tag(card, "ranged"):
        multiplier *= 1.25
    if rexiniu_build_active(fighter) and fighter.rexiniu_mang and card_has_tag(card, "ranged"):
        multiplier *= 1.15 if fighter.outfit.outfit_id == REXINIU_OUTFIT_ID else 1.10
    elif wid == "index_proselyte_blade" and fighter.singleton and card_has_tag(card, "singleton"):
        multiplier *= 1.08
    elif wid == "liu_section1_gauntlets" and card_has_tag(card, "burn"):
        multiplier *= 1.08
    elif wid == "night_awl_stiletto" and card_has_tag(card, "pierce"):
        multiplier *= 1.12
    elif wid == "miris_dragon_gauntlet" and card_has_tag(card, "burn"):
        multiplier *= 1.15 if opponent.burn > 0 else 1.08
    elif wid == "chun_dragon_gauntlet" and card_has_tag(card, "burn") and card.cost >= 4:
        multiplier *= 1.10
    elif wid == "bayard_breakthrough_spear" and fighter.fragile > 0:
        multiplier *= 1.18
    elif wid == "allen_stiletto" and card_has_tag(card, "pierce") and opponent.fragile > 0:
        multiplier *= 1.15
    elif wid == "mikazuki_battleship" and card_has_tag(card, "ranged"):
        multiplier *= 1.12
    elif wid == RED_MIST_WEAPON_ID:
        if fighter.red_mist_ego:
            multiplier *= 1.20
        if fighter.hp <= fighter.max_hp * 0.50:
            multiplier *= 1.15
    elif wid == PURPLE_TEAR_WEAPON_ID and fighter.purple_tear_stance == "offensive":
        multiplier *= 1.15
    elif wid == "xiao_iron_lotus_blade" and fighter.xiao_ego and card_has_tag(card, "burn"):
        multiplier *= 1.15 if opponent.burn > 0 else 1.05
    elif wid == "elena_blood_blade" and card_has_tag(card, "bleed"):
        multiplier *= 1.12
    elif wid == "tanya_wolf_gauntlets" and (card_has_tag(card, "offence") or card.card_id in {"beatdown", "kicks_and_stomps"}):
        multiplier *= 1.12

    if fighter.outfit.outfit_id == "tanya_lheure_du_loup" and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.20

    if ammy_build_active(fighter) and fighter.ammy_analysis > 0:
        multiplier *= 1.0 + min(0.20, 0.02 * fighter.ammy_analysis)

    if fighter.outfit.outfit_id == "jikan_chain_coat" and fighter.bleed > 0 and card_has_tag(card, "bleed"):
        multiplier *= 1.10
    if fighter.outfit.outfit_id == "liu_combat_uniform" and card_has_tag(card, "burn"):
        multiplier *= 1.15

    if str(fighter.player.get("trait_name", "")) == "Emotional Support Weapon":
        multiplier *= 1.08
    if (
        fighter.outfit.outfit_id == "hana_officer_uniform"
        and rank_index(fighter.rank) > rank_index(opponent.rank)
    ):
        multiplier *= 1.05
    if fighter.outfit.outfit_id == "yujin_exhausted_coat" and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.20
    if fighter.outfit.outfit_id == "red_mist_coat" and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.15
    if fighter.outfit.outfit_id == "black_silence_suit" and fighter.distinct_card_chain >= 4:
        multiplier *= 1.25
    if fighter.weapon.weapon_id == BLACK_SILENCE_WEAPON_ID and fighter.outfit.outfit_id == BLACK_SILENCE_OUTFIT_ID and card.card_id == BLACK_SILENCE_FURIOSO_ID:
        multiplier *= 1.10
    if fighter.outfit.outfit_id == "bayard_office_coat" and fighter.fragile > 0:
        multiplier *= 1.20
    if fighter.outfit.outfit_id == "allen_night_awl_coat" and opponent.fragile > 0:
        multiplier *= 1.12
    if rita_build_active(fighter):
        multiplier *= 1.0 + min(0.20, 0.006 * fighter.bleed)
        if fighter.rita_ego:
            multiplier *= 1.05
    if fighter.weapon.weapon_id == GRANHIER_WEAPON_ID:
        multiplier *= 1.0 + min(0.20, 0.006 * fighter.burn + 0.008 * fighter.azure_flame)
    if fighter.outfit.outfit_id == ZENA_OUTFIT_ID and opponent.fairy > 0:
        multiplier *= 1.10
    if fighter.weapon.weapon_id == "yan_distorted_blade" and (card_has_tag(card, "control") or card_has_tag(card, "light")):
        multiplier *= 1.15
    if fighter.weapon.weapon_id in {"sen_warp_spear", "lesti_warp_cleaver"} and card_has_tag(card, "charge"):
        multiplier *= 1.08
    if fighter.weapon.weapon_id == "myo_rabbit_blades" and fighter.charge >= 11 and card_has_tag(card, "offence"):
        multiplier *= 1.08
    if fighter.weapon.weapon_id == "maxim_rhino_gauntlets" and fighter.charge >= 20:
        multiplier *= 1.10
    if fighter.weapon.weapon_id == "rudolph_reindeer_blade" and fighter.charge >= 11:
        multiplier *= 1.05
    if fighter.weapon.weapon_id == NIKOLAI_WEAPON_ID and fighter.charge >= 11:
        multiplier *= 1.10
    if fighter.outfit.outfit_id == NIKOLAI_OUTFIT_ID and fighter.charge >= 11:
        multiplier *= 1.08
    if str(fighter.player.get("trait_name", "")) == "Triple-R Veteran" and fighter.charge >= 20:
        multiplier *= 1.12
    if str(fighter.player.get("trait_name", "")) == "R Corp Tactical Relay" and fighter.charge >= 11:
        multiplier *= 1.08
    if fighter.weapon.weapon_id in R_CORP_WEAPON_IDS and fighter.charge >= 30:
        multiplier *= 1.10
    mastery_steps = legendary_gear_rank_steps(fighter, fighter.weapon.rank, fighter.weapon.rarity)
    if mastery_steps:
        multiplier *= 1.0 + 0.04 * mastery_steps
    return multiplier


def trait_incoming_multiplier(fighter: FighterState) -> float:
    trait = str(fighter.player.get("trait_name", ""))
    multiplier = 1.0
    if trait == "Claw's Spare Syringe":
        multiplier *= 0.93
    if trait == "Built Different (Incorrectly)":
        multiplier *= 0.97
    if str(fighter.player.get("passive_name", "")) == "Legacy Instinct":
        multiplier *= 0.97
    if fighter.outfit.outfit_id == "iron_brotherhood_plate":
        multiplier *= 0.95
    if fighter.outfit.outfit_id == "boris_capo_coat":
        multiplier *= 0.90
    if fighter.outfit.outfit_id == BARAL_OUTFIT_ID:
        multiplier *= 0.92
    if fighter.outfit.outfit_id == "rose_warp_suit" and fighter.charge >= 8:
        multiplier *= 0.96
    if fighter.outfit.outfit_id == "martina_cane_suit" and fighter.charge >= 6:
        multiplier *= 0.96
    if fighter.outfit.outfit_id == "maxim_rhino_suit" and fighter.charge >= 11:
        multiplier *= 0.95
    if str(fighter.player.get("trait_name", "")) == "Triple-R Veteran" and fighter.charge >= 20:
        multiplier *= 0.94
    if fighter.nikolai_finishing_touch_mark:
        multiplier *= 1.25
    return multiplier


def healing_multiplier(fighter: FighterState) -> float:
    trait = str(fighter.player.get("trait_name", ""))
    multiplier = 1.0
    if trait == "K Corp Warranty":
        multiplier *= 1.35
    if trait == "Aggressively Helpful":
        multiplier *= 1.15
    if trait == "Weaponized Optimism":
        multiplier *= 1.20
    if trait == "Field Medic with Poor Boundaries":
        multiplier *= 1.15
    if fighter.weapon.weapon_id == "bent_kitchen_knife":
        multiplier *= 1.08
    if fighter.outfit.outfit_id == "k_corp_regenerator_coat":
        multiplier *= 1.30
    if fighter.outfit.outfit_id == "red_mist_coat" and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.15
    if fighter.outfit.outfit_id == BARAL_OUTFIT_ID and fighter.last_card_id == "baral_serum_k":
        multiplier *= 1.25
    return multiplier


def shield_gain_multiplier(fighter: FighterState) -> float:
    multiplier = 1.0
    if str(fighter.player.get("trait_name", "")) == "Zwei Doorstop":
        multiplier *= 1.20
    if fighter.outfit.outfit_id == "workshop_plated_coat":
        multiplier *= 1.20
    return multiplier


def burn_inflict_bonus(fighter: FighterState) -> int:
    bonus = 0
    if str(fighter.player.get("trait_name", "")) == "Liu Hothead":
        bonus += 1
    if fighter.weapon.weapon_id == "liu_flame_gauntlets":
        bonus += 1
    if fighter.weapon.weapon_id == "salvador_stigma_blade":
        bonus += 1
    if fighter.weapon.weapon_id == "philip_waxen_pinion":
        bonus += 2
    if fighter.weapon.weapon_id == "mei_iron_gauntlets":
        bonus += 1
    if fighter.weapon.weapon_id == "chun_dragon_gauntlet":
        bonus += 1
    if fighter.weapon.weapon_id == "miris_dragon_gauntlet":
        bonus += 2
    if fighter.weapon.weapon_id == "liu_section1_gauntlets":
        current = CARDS_BY_ID.get(fighter.last_card_id or "")
        previous = CARDS_BY_ID.get(fighter.previous_card_id or "")
        if current is not None and previous is not None and card_has_tag(current, "burn") and card_has_tag(previous, "burn"):
            bonus += 1
    current = CARDS_BY_ID.get(fighter.last_card_id or "")
    if fighter.weapon.weapon_id == GRANHIER_WEAPON_ID and current is not None and current.card_id in GRANHIER_LIU_CARD_IDS:
        bonus += 1
    if fighter.burn_boost_charges > 0:
        bonus += 2
        fighter.burn_boost_charges -= 1
    if fighter.outfit.outfit_id == "philip_ego_garb":
        bonus += 1
    if (
        fighter.outfit.outfit_id == "lowell_liu_coat"
        and fighter.actions_taken > 0
        and fighter.actions_taken % 4 == 0
    ):
        bonus += 2
    if fighter.weapon.weapon_id == "dawn_office_longsword" and not fighter.dawn_kindling_used:
        fighter.dawn_kindling_used = True
        bonus += 2
    return bonus


def burn_source_multiplier(fighter: FighterState) -> float:
    """Burn now uses the exact same per-stack damage formula as Bleed.

    Liu/Philip/Miris specialisation should create *more stacks* and stronger direct
    Burn-page pressure, not silently multiply every future Burn tick on the victim.
    Keeping this at 1.0 prevents a trait + weapon + outfit combination from turning
    one ordinary stack reservoir into a multiplicative DoT bomb.
    """
    return 1.0


def burn_received_multiplier(fighter: FighterState) -> float:
    if granhier_full_build(fighter):
        return 0.0
    # Raid bosses receive the globally reduced DoT coefficient. Their giant HP pools
    # should not make Burn a mandatory raid-delete button.
    multiplier = RAID_BOSS_DOT_DAMAGE_MULTIPLIER if fighter.raid_boss_key else 1.0
    if fighter.outfit.outfit_id in {GRANHIER_OUTFIT_ID, REXINIU_OUTFIT_ID}:
        multiplier *= 0.50
    if fighter.outfit.outfit_id == "liu_combat_uniform":
        multiplier *= 0.70
    if fighter.outfit.outfit_id == "dawn_office_uniform":
        multiplier *= 0.85
    if fighter.outfit.outfit_id == "philip_ego_garb":
        multiplier *= 0.75
    if str(fighter.player.get("trait_name", "")) == "L Corp Survivor":
        multiplier *= 0.75
    return multiplier


def bleed_received_multiplier(fighter: FighterState) -> float:
    # Player Rita keeps her 75% Bleed resistance. Raid Rita instead uses the common
    # raid-boss DoT coefficient so the doubled raid HP is the durability gate rather
    # than stacking two unrelated resistance systems.
    if rita_full_build(fighter):
        return RAID_BOSS_DOT_DAMAGE_MULTIPLIER if fighter.raid_boss_key else 0.25
    multiplier = RAID_BOSS_DOT_DAMAGE_MULTIPLIER if fighter.raid_boss_key else 1.0
    if rita_build_active(fighter):
        multiplier *= 0.50
    if fighter.outfit.outfit_id == "stray_dog_leathers":
        multiplier *= 0.80
    if fighter.outfit.outfit_id == "jikan_chain_coat":
        multiplier *= 0.65
    if fighter.weapon.weapon_id == "jikan_rusted_chain":
        multiplier *= 0.65
    if str(fighter.player.get("trait_name", "")) == "L Corp Survivor":
        multiplier *= 0.75
    return multiplier


def recoil_multiplier(fighter: FighterState) -> float:
    return 0.50 if str(fighter.player.get("trait_name", "")) == "Licensed Floor Inspector" else 1.0


def crit_chance(fighter: FighterState) -> float:
    chance = 0.03
    if ammy_build_active(fighter):
        chance += 0.02 * fighter.ammy_analysis
        chance += 0.04 * fighter.ammy_mang_rings
    if fighter.grey_mediocracy:
        chance += 0.03 * fighter.grey_mang_rings
    if rexiniu_build_active(fighter) and fighter.rexiniu_mang:
        chance += 0.08 if fighter.outfit.outfit_id == REXINIU_OUTFIT_ID else 0.05
    if fighter.outfit.outfit_id == "myo_rabbit_suit" and fighter.charge >= 11:
        chance += 0.05
    trait = str(fighter.player.get("trait_name", ""))
    if trait == "Deadpan Gremlin":
        chance += 0.04
    if trait == "Colour Candidate":
        chance += 0.05
    return chance


def shield_reference_hp(fighter: FighterState) -> int:
    return max(1, int(RANK_DAMAGE_REFERENCE_HP.get(fighter.rank, fighter.base_max_hp)))


def gain_shield(fighter: FighterState, amount: int, notes: List[str], source: str) -> int:
    if agna_build_active(fighter):
        notes.append(f"🔺 **True Etiquette:** {source} could not create Guard Shield; Agna relies on Block/True Armour instead.")
        return 0
    # Most shield sources request a percentage of current max HP. Convert that amount
    # back onto the old rank reference so the enlarged V12 health pool does not also
    # multiply every barrier by 2.5x.
    normalized = amount * shield_reference_hp(fighter) / max(1, fighter.max_hp)
    gained = max(0, round(normalized * shield_gain_multiplier(fighter)))
    if gained <= 0:
        return 0
    cap = max(1, math.ceil(shield_reference_hp(fighter) * SHIELD_REFERENCE_CAP_PERCENT))
    old = fighter.shield
    fighter.shield = min(cap, fighter.shield + gained)
    actual = fighter.shield - old
    if actual > 0:
        notes.append(
            f"🟦 **{source}** granted {fighter.member.display_name} a **{actual:,} Shield**."
        )
    return actual


def gain_protection(fighter: FighterState, amount: int, notes: List[str], source: str) -> int:
    old = fighter.protection
    protection_cap = 1 if agna_build_active(fighter) else 3
    fighter.protection = min(protection_cap, fighter.protection + max(0, amount))
    gained = fighter.protection - old
    if gained > 0:
        notes.append(f"🛡️ **{source}:** {fighter.member.display_name} gained {gained} Protection.")
        if fighter.weapon.weapon_id == "udjat_jamadhar":
            fighter.next_damage_bonus += 0.08 * gained
            notes.append(f"🏜️ **Haboob Edge:** stored +{8 * gained}% damage for the next attack.")
        bonus_shields = 0
        if str(fighter.player.get("trait_name", "")) == "Unreasonable Loyalty":
            bonus_shields += 1
        if fighter.outfit.outfit_id == "zwei_trainee_uniform":
            bonus_shields += 1
        for _ in range(bonus_shields):
            gain_shield(
                fighter,
                max(1, math.ceil(fighter.max_hp * 0.02)),
                notes,
                "Hold the Line",
            )
    return gained


def on_card_discarded(fighter: FighterState, count: int, notes: List[str]) -> None:
    if count <= 0:
        return
    fighter.discards_this_battle += count
    trait = str(fighter.player.get("trait_name", ""))
    bonus_per_card = 0.0
    if trait == "Thumb Bookkeeper":
        bonus_per_card += 0.08
        before_bucket = (fighter.discards_this_battle - count) // 3
        after_bucket = fighter.discards_this_battle // 3
        triggers = max(0, after_bucket - before_bucket)
        if triggers:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + triggers)
            if fighter.light > before:
                notes.append(f"📒 **Balanced Accounts:** three discards restored {fighter.light-before} Light.")
        # Thumb Bookkeeper now turns discarded paperwork into actual ammunition.
        if count > 0:
            load_thumb_rounds(fighter, math.ceil(count / 2), count // 2, notes, "Balanced Accounts")
    if fighter.weapon.weapon_id == "molar_scrap_cleaver":
        bonus_per_card += 0.10
    if fighter.weapon.weapon_id == "hanafuda_loaded_deck":
        bonus_per_card += 0.08
        fighter.hanafuda_discard_counter += count
        light_triggers, fighter.hanafuda_discard_counter = divmod(
            fighter.hanafuda_discard_counter, 3
        )
        if light_triggers:
            before = fighter.light
            fighter.light = min(
                fighter.max_light, fighter.light + light_triggers
            )
            notes.append(
                f"🎴 **Stacked Odds:** restored {fighter.light - before} Light after three discards."
            )
    if fighter.weapon.weapon_id == "irina_policy_case":
        bonus_per_card += 0.10
        fighter.irina_discard_counter += count
        triggers, fighter.irina_discard_counter = divmod(fighter.irina_discard_counter, 2)
        if triggers:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + triggers)
            notes.append(f"💼 **Premium Settlement:** restored {fighter.light - before} Light.")
    if fighter.weapon.weapon_id == "mikazuki_battleship":
        fighter.next_ranged_damage_bonus = min(0.30, fighter.next_ranged_damage_bonus + 0.06 * count)
        fighter.mikazuki_discard_counter += count
        triggers, fighter.mikazuki_discard_counter = divmod(fighter.mikazuki_discard_counter, 2)
        if triggers:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + triggers)
            notes.append(f"🚢 **Fleet Doctrine:** restored {fighter.light - before} Light from loaded discards.")
        if fighter.outfit.outfit_id == "wokou_sonae_admiral":
            fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.03 * count)
            gain_shield(
                fighter,
                max(1, math.ceil(fighter.max_hp * 0.015 * count)),
                notes,
                "Abyssal Bulkheads",
            )
            notes.append(f"🌊 **Abyssal Bulkheads:** stored +{3 * count}% Block for the next clash.")
    if fighter.outfit.outfit_id == "hanafuda_gambler_suit":
        bonus_per_card += 0.06
        fighter.temporary_clash_bonus += min(2, count)
        notes.append(
            f"🎴 **Best Choice:** gained +{min(2, count)} clash power for this action."
        )
    if bonus_per_card > 0:
        fighter.discard_damage_bonus += bonus_per_card * count
        notes.append(
            f"🗑️ Discard synergy stored **+{bonus_per_card * count:.0%}** damage for the next hit."
        )

    if (
        fighter.outfit.outfit_id == "molar_gambler_jacket"
        and not fighter.discard_draw_used_this_clash
    ):
        fighter.discard_draw_used_this_clash = True
        drawn = draw_cards(fighter, 1)
        notes.append(f"🃏 **Loaded Sleeve:** drew {drawn} replacement page.")

    if fighter.outfit.outfit_id == "molar_office_jacket" and not fighter.hand:
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        if fighter.light > before:
            notes.append("💡 **Margin:** emptying the hand restored 1 Light.")

    if fighter.outfit.outfit_id == "mirae_insurer_suit":
        fighter.next_block_bonus = min(0.40, fighter.next_block_bonus + 0.05 * count)
        notes.append(f"📑 **Insurance Benefits:** stored +{5 * count}% Block for the next clash.")

    if fighter.outfit.outfit_id == "irina_executive_suit":
        fighter.irina_discard_counter += count
        triggers, fighter.irina_discard_counter = divmod(fighter.irina_discard_counter, 3)
        for _ in range(triggers):
            if fighter.burn > 0:
                fighter.burn -= 1
            elif fighter.bleed > 0:
                fighter.bleed -= 1
            drawn = draw_cards(fighter, 1)
            notes.append(f"📑 **Policy Form:** removed 1 status stack and drew {drawn} page.")

    if fighter.outfit.outfit_id == "hanafuda_gambler_suit" and not fighter.hand:
        # Pending discards are intentionally unavailable until clash end. Mark the
        # redraw for finish_clash_state() instead of illegally recycling them now.
        fighter.fresh_hand_after_clash = True
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(
            f"🎴 **Margin:** emptied the hand; a fresh hand is queued after the clash and {fighter.light - before} Light was restored."
        )


def discard_card_ids(fighter: FighterState, card_ids: List[str], notes: List[str]) -> int:
    """Discard pages from *this fighter's hand* into a clash-local staging pile.

    Staged discards cannot be reshuffled and redrawn until the clash finishes. This
    fixes discard loops and guarantees discard effects can never reach into the
    opponent's deck.
    """
    discarded_ids: List[str] = []
    for card_id in list(card_ids):
        if card_id in fighter.hand:
            fighter.hand.remove(card_id)
            fighter.pending_discards.append(card_id)
            discarded_ids.append(card_id)
    if discarded_ids:
        on_card_discarded(fighter, len(discarded_ids), notes)
        for discarded_id in discarded_ids:
            on_specific_card_discarded(fighter, discarded_id, notes)
    return len(discarded_ids)


def minimum_hp_for_mode(fighter: FighterState, mode: str) -> int:
    if mode == "battle":
        # Extreme Fatigue starts Yujin at 25% of her normal HP. Using 50% of her
        # displayed reserve max as the safety floor would end a controlled battle
        # before the first clash, so her safety limit is half of her exhausted
        # battle-start HP instead.
        if fighter.outfit.outfit_id == "yujin_exhausted_coat" and fighter.battle_start_hp > 0:
            return math.ceil(fighter.battle_start_hp * 0.50)
        return math.ceil(fighter.max_hp * 0.50)
    return 0


def trigger_main_character(fighter: FighterState, notes: List[str]) -> None:
    if (
        str(fighter.player.get("trait_name", "")) == "Main Character Delusion"
        and not fighter.main_character_triggered
        and fighter.hp > 0
        and fighter.hp <= fighter.max_hp * 0.30
    ):
        fighter.main_character_triggered = True
        fighter.next_damage_bonus += 0.25
        notes.append("🎬 **Character Arc:** the next attack gains 25% damage.")


def inflict_fighter_damage(
    fighter: FighterState,
    amount: int,
    mode: str,
    notes: List[str],
    source: str,
    *,
    bypass_shield: bool = False,
    self_inflicted: bool = False,
    direct: bool = True,
) -> int:
    amount = max(0, int(amount))
    if amount <= 0:
        return 0

    if self_inflicted:
        amount = max(1, round(amount * recoil_multiplier(fighter)))

    # Hexagrams convert part of Agna's normal armour into universal True Armour.
    # The matching amount is removed from ordinary Block in clash resolution, so this
    # does not stack as a second full defence layer.
    if agna_build_active(fighter) and fighter.hexagrams > 0 and not self_inflicted:
        reduction = agna_true_armour_percent(fighter)
        reduced = max(0, round(amount * (1.0 - reduction)))
        if reduced < amount:
            notes.append(f"{AGNA_HEXAGRAM_ICON} **True Armour {reduction:.0%}:** reduced {source} by {amount-reduced:,} damage.")
        amount = reduced
        if amount <= 0:
            return 0

    if (
        mode == "raid"
        and direct
        and not self_inflicted
        and not fighter.raid_boss_key
        and fighter.raid_party_direct_reduction > 0
    ):
        formation_reduction = min(0.28, max(0.0, fighter.raid_party_direct_reduction))
        before_formation = amount
        amount = max(1, round(amount * (1.0 - formation_reduction)))
        if amount < before_formation:
            notes.append(f"🤝 **Raid Formation:** reduced the direct hit by {formation_reduction:.0%}.")

    if ammy_build_active(fighter) and bypass_shield and fighter.ammy_sheut_spirit > 0:
        reduction = min(0.25, 0.05 * fighter.ammy_sheut_spirit)
        amount = max(1, round(amount * (1.0 - reduction)))
        notes.append(f"{AMMY_SHEUT_EYE} **Sheut Spirit:** reduced shield-bypassing/true damage by {reduction:.0%}.")
    if ammy_build_active(fighter) and fighter.ammy_shin and direct:
        amount = max(1, round(amount * 0.90))
    if rexiniu_build_active(fighter) and fighter.rexiniu_shin and direct:
        amount = max(1, round(amount * (0.92 if fighter.outfit.outfit_id == REXINIU_OUTFIT_ID else 0.96)))

    if (
        str(fighter.player.get("trait_name", "")) == "The Head's Typo"
        and not fighter.head_negation_used
    ):
        fighter.head_negation_used = True
        notes.append(
            f"🜲 {fighter.member.display_name}'s **Administrative Error** erased {source}."
        )
        return 0

    if direct and not self_inflicted:
        if not fighter.first_damage_taken:
            if str(fighter.player.get("trait_name", "")) == "Built Different (Incorrectly)":
                amount = max(1, round(amount * 0.80))
                notes.append("🦴 **Structural Anomaly:** the first direct hit was reduced by 20%.")
            fighter.first_damage_taken = True
            if fighter.outfit.outfit_id == "w_corp_insulated_suit":
                amount = max(1, round(amount * 0.75))
                notes.append("🌀 **Dimensional Buffer:** the first hit was reduced by 25%.")
            if fighter.outfit.outfit_id == "yun_office_coat":
                amount = max(1, round(amount * 0.80))
                notes.append("🧥 **Cheap Insurance:** the first hit was reduced by 20%.")
        if (
            fighter.outfit.outfit_id == "full_stop_tactical_coat"
            and fighter.first_hit_reductions_used < 2
        ):
            fighter.first_hit_reductions_used += 1
            amount = max(1, round(amount * 0.88))
            notes.append("🎯 **Prepared Position:** reduced the hit by 12%.")

    remaining = amount
    if not bypass_shield and fighter.shield > 0:
        absorbed = min(fighter.shield, remaining)
        fighter.shield -= absorbed
        remaining -= absorbed
        notes.append(
            f"🟦 {fighter.member.display_name}'s Shield absorbed **{absorbed:,} damage**."
        )
        if remaining <= 0:
            return 0

    floor_hp = minimum_hp_for_mode(fighter, mode)
    proposed = max(floor_hp, fighter.hp - remaining)

    # Distorted Kaysey's first raid body cannot be killed by follow-up true damage,
    # bonus hits, DoT, or any other secondary damage after the direct strike. Every
    # damage path is clamped here so Phase I always stops at exactly 10 HP.
    if fighter.raid_boss_key == "distorted_kaysey" and fighter.raid_phase == 1 and proposed <= 10:
        actual = max(0, fighter.hp - 10)
        fighter.hp = 10
        fighter.kaysey_transition_pending = True
        if actual > 0:
            notes.append("🕰️ **The distortion refused to die.** Distorted Kaysey is locked at **10 HP**; the undistortion transition is ready.")
        return actual

    if proposed <= 0 and fighter.outfit.outfit_id == "nemo_cane_suit" and not fighter.nemo_resuscitation_used and fighter.charge > 0:
        fighter.nemo_resuscitation_used = True
        charge_before = fighter.charge
        fighter.charge = 0
        fighter.charge_spent_this_action += charge_before
        restored_ratio = max(0.08, min(0.30, charge_before * 0.015))
        saved_hp = max(1, math.ceil(fighter.max_hp * restored_ratio))
        actual = max(0, fighter.hp - saved_hp)
        fighter.hp = saved_hp
        notes.append(
            f"🟧 **Emergency Resuscitation Protocol:** lethal damage was nullified; "
            f"{charge_before} Charge discharged and restored **{saved_hp:,} HP ({restored_ratio:.0%})**."
        )
        return actual

    if proposed <= 0 and kaysey_build_active(fighter) and fighter.kaysey_desperate and not fighter.kaysey_will_succeed_used:
        fighter.kaysey_will_succeed_used = True
        fighter.kaysey_will_succeed_pending = True
        saved_hp = max(1, math.ceil(fighter.max_hp * 0.05))
        actual = max(0, fighter.hp - saved_hp)
        fighter.hp = saved_hp
        notes.append(f"🕰️ **I Will Succeed!:** lethal damage was refused; Kaysey returned at **{saved_hp:,} HP (5%)** and will force the page next action.")
        return actual

    if proposed <= 0 and fighter.persistence_turns > 0 and not fighter.persistence_used:
        fighter.persistence_used = True
        actual = max(0, fighter.hp - 1)
        fighter.hp = 1
        notes.append(
            f"♻️ **Persistence:** {fighter.member.display_name} endured the lethal hit at 1 HP."
        )
        return actual

    if (
        proposed <= 0
        and fighter.outfit.outfit_id == "bamboo_kim_robe"
        and not fighter.rare_save_used
    ):
        fighter.rare_save_used = True
        actual = max(0, fighter.hp - 1)
        fighter.hp = 1
        notes.append(
            f"🎋 **Unrelenting:** {fighter.member.display_name} refused the lethal blow and remained at 1 HP."
        )
        return actual

    if (
        proposed <= 0
        and str(fighter.player.get("trait_name", "")) == "R Corp Spare"
        and not fighter.rare_save_used
    ):
        fighter.rare_save_used = True
        saved_hp = max(1, math.ceil(fighter.max_hp * 0.15))
        actual = max(0, fighter.hp - saved_hp)
        fighter.hp = saved_hp
        notes.append(
            f"🐇 **Replaceable Asset:** {fighter.member.display_name} survived at {saved_hp:,} HP."
        )
        trigger_main_character(fighter, notes)
        return actual

    if (
        proposed <= 0
        and str(fighter.player.get("trait_name", "")) == "Washed-Up Grade 9 Fixer"
        and not fighter.mythic_save_used
    ):
        fighter.mythic_save_used = True
        actual = max(0, fighter.hp - 1)
        fighter.hp = 1
        fighter.next_damage_bonus += 1.0
        notes.append(
            f"🩸 {fighter.member.display_name}'s **One Last Contract** left them at 1 HP; their next hit is doubled."
        )
        trigger_main_character(fighter, notes)
        return actual

    actual = max(0, fighter.hp - proposed)
    fighter.hp = proposed
    trigger_main_character(fighter, notes)
    return actual


def heal_fighter(
    fighter: FighterState,
    amount: int,
    notes: List[str],
    source: str,
    *,
    from_card: bool = False,
) -> int:
    amount = max(0, int(amount))
    amount = round(amount * healing_multiplier(fighter))
    if from_card and str(fighter.player.get("trait_name", "")) == "Golden Retriever with a Knife":
        amount += max(1, math.ceil(fighter.max_hp * 0.03))
    old_hp = fighter.hp
    # Battle-only reserve HP cannot be restored. Healing while above the
    # normal cap must also never delete that remaining reserve.
    if fighter.hp >= fighter.healable_hp_cap:
        return 0
    fighter.hp = min(fighter.healable_hp_cap, fighter.hp + amount)
    restored = fighter.hp - old_hp
    if restored > 0:
        notes.append(
            f"💚 {source} restored **{restored:,} HP** to {fighter.member.display_name}."
        )
    return restored


def should_negate_status(
    target: FighterState,
    status_name: str,
    notes: List[str],
) -> bool:
    trait = str(target.player.get("trait_name", ""))
    if trait == "The Head's Typo" and not target.head_negation_used:
        target.head_negation_used = True
        notes.append("🜲 **Administrative Error** erased the negative status.")
        return True
    if trait == "Prescript-Proof" and status_name == "fragile" and not target.status_guard_used:
        target.status_guard_used = True
        target.next_block_bonus += 0.15
        target.next_clash_bonus = min(4, target.next_clash_bonus + 1)
        notes.append("📜 **Interpretive Compliance:** Fragile was ignored; +15% Block and +1 clash next clash.")
        return True
    if (
        trait in {"Suspiciously Calm", "Arbiter's Paperwork", "Distortion in Denial"}
        or target.outfit.outfit_id in {"arbiter_attire", ZENA_OUTFIT_ID}
    ) and not target.status_guard_used:
        target.status_guard_used = True
        if trait == "Distortion in Denial":
            target.next_damage_bonus += 0.15
            notes.append("🫥 **Not Happening:** status negated; next attack gains 15% damage.")
        elif trait == "Arbiter's Paperwork":
            target.next_damage_bonus += 0.20
            notes.append("⚖️ **Stamped Out:** status erased; next attack gains 20% damage.")
        else:
            notes.append("🛡️ The first negative status was ignored.")
        return True
    return False


def luvrias_nullify_debuffs(target: FighterState, notes: List[str]) -> int:
    """The Strongest Mage outfit converts negative combat-state penalties into Concepts."""
    if not luvria_build_active(target):
        return 0
    converted = 0
    if target.next_clash_bonus < 0:
        converted += abs(target.next_clash_bonus)
        target.next_clash_bonus = 0
    if target.temporary_clash_bonus < 0:
        converted += abs(target.temporary_clash_bonus)
        target.temporary_clash_bonus = 0
    if target.next_attack_penalty > 0:
        converted += max(1, math.ceil(target.next_attack_penalty * 10))
        target.next_attack_penalty = 0.0
    if converted:
        target.devoured_statuses = min(40, target.devoured_statuses + converted)
        pct = 0.010 if luvria_full_build(target) else 0.005
        gain_shield(target, max(1, math.ceil(target.max_hp * pct * converted)), notes, "Debuff Nullification")
        notes.append(f"🜄 **Debuff Nullification:** converted {converted} negative power unit(s) into Concepts/Shield.")
    return converted



def apply_status(
    source: FighterState,
    target: FighterState,
    status_name: str,
    amount: int,
    notes: List[str],
    label: str,
) -> int:
    if amount <= 0:
        return 0
    # Fairy used to silently fail at generic call sites because this function only
    # handled Burn/Bleed/Fragile. Route it through the dedicated Fairy pipeline so
    # Kaysey, Zena/Binah and future status pages all behave consistently.
    if status_name == "fairy":
        return apply_fairy_status(source, target, amount, notes, label)
    if luvria_build_active(target) and status_name in {"burn", "bleed", "fragile"}:
        converted = max(1, int(amount))
        target.devoured_statuses = min(40, target.devoured_statuses + converted)
        target.luvria_devour_counter += converted
        shield_pct = luvria_status_shield_percent(target)
        gain_shield(target, max(1, math.ceil(target.max_hp * shield_pct * converted)), notes, "Status Nullification")
        before = target.light
        if target.weapon.weapon_id == LUVRIA_WEAPON_ID and target.luvria_devour_counter >= 3:
            light_gain, target.luvria_devour_counter = divmod(target.luvria_devour_counter, 3)
            target.light = min(target.max_light, target.light + light_gain)
        notes.append(f"🜄 **Status Nullification:** converted {converted} {status_name.title()} stack(s) into Concepts/Shield ({target.devoured_statuses}/40 Concepts)." + (f" Restored {target.light-before} Light." if target.light > before else ""))
        return 0
    if should_negate_status(target, status_name, notes):
        return 0

    if (
        str(source.player.get("trait_name", "")) == "Terminal Curiosity"
        and not source.terminal_curiosity_used
    ):
        source.terminal_curiosity_used = True
        amount += 1
        notes.append("🧪 **Experimental Method:** applied 1 extra status stack.")

    raid_boss_target = bool(target.raid_boss_key)

    if status_name == "burn":
        amount += burn_inflict_bonus(source)
        if raid_boss_target:
            amount = max(1, math.ceil(amount * RAID_BOSS_STATUS_STACK_MULTIPLIER))
        target.burn = min(MAX_STATUS_STACKS, target.burn + amount)
        target.burn_tick_multiplier = max(
            target.burn_tick_multiplier,
            burn_source_multiplier(source),
        )
    elif status_name == "bleed":
        if source.weapon.weapon_id == "hook_office_shiv":
            amount += 1
        current_card = CARDS_BY_ID.get(source.last_card_id or "")
        if (
            source.weapon.weapon_id == "sayo_katana"
            and current_card is not None
            and card_has_tag(current_card, "slash")
        ):
            amount += 1
        if source.outfit.outfit_id == "sayo_kurokumo_robe" and source.hp > source.max_hp * 0.50:
            amount += 1
        if raid_boss_target:
            amount = max(1, math.ceil(amount * RAID_BOSS_STATUS_STACK_MULTIPLIER))
        new_bleed = min(MAX_STATUS_STACKS, target.bleed + amount)
        target.bleed = max(target.bleed, new_bleed)
        target.bleed_tick_multiplier = max(target.bleed_tick_multiplier, 1.0)
    elif status_name == "fragile":
        if raid_boss_target:
            amount = max(1, math.ceil(amount * RAID_BOSS_STATUS_STACK_MULTIPLIER))
        target.fragile = min(6, target.fragile + amount)
    else:
        return 0

    if str(target.player.get("trait_name", "")) == "Socially Armoured":
        reduced = 1
        if status_name == "burn":
            target.burn = max(0, target.burn - reduced)
        elif status_name == "bleed":
            target.bleed = max(0, target.bleed - reduced)
        elif status_name == "fragile":
            target.fragile = max(0, target.fragile - reduced)
        amount = max(0, amount - reduced)
        notes.append("🧱 **Thick Skin:** reduced the status by 1 stack.")

    if amount > 0:
        notes.append(f"{label} inflicted **{amount} {status_name.title()}**.")
    return amount


def apply_card_on_use(
    fighter: FighterState,
    opponent: FighterState,
    card: CombatCard,
    notes: List[str],
    mode: str,
) -> CombatCard:
    effective = card_for_player_preview(card, fighter.player)

    # V19: every ranged page uses physical ammunition. Reload pages manufacture
    # Fragile/Burn rounds; a forced dry-fire remains legal but is deliberately weak.
    fighter.last_spent_fragile_rounds = 0
    fighter.last_spent_burn_rounds = 0
    fighter.last_spent_banked_fragile_rounds = 0
    fighter.last_spent_banked_burn_rounds = 0
    if card_has_tag(effective, "ranged"):
        requested = ranged_bullet_cost(effective)
        available = total_loaded_rounds(fighter)
        spent_f, spent_b = spend_loaded_rounds(fighter, min(requested, available), notes, effective.name)
        spent = spent_f + spent_b
        if spent <= 0:
            effective = replace(effective, clash_bonus=effective.clash_bonus - 4, damage_multiplier=max(0.45, effective.damage_multiplier * 0.65))
            notes.append("🫥 **Dry Fire:** no rounds were loaded; -4 clash and heavily reduced damage.")
        elif spent < requested:
            ratio = spent / max(1, requested)
            effective = replace(effective, clash_bonus=effective.clash_bonus - 2, damage_multiplier=effective.damage_multiplier * (0.75 + 0.25 * ratio))
            notes.append(f"⚠️ **Partial Magazine:** only {spent}/{requested} required rounds were available.")
        trait = str(fighter.player.get("trait_name", ""))
        if spent >= 4 and trait == "Capo Ammunition Doctrine":
            effective = replace(effective, clash_bonus=effective.clash_bonus + 1, damage_multiplier=effective.damage_multiplier + 0.12)
        banked = fighter.last_spent_banked_fragile_rounds + fighter.last_spent_banked_burn_rounds
        if banked > 0:
            dance_clash = min(8, max(1, banked // 3))
            dance_damage = min(1.20, 0.05 * banked)
            effective = replace(effective, clash_bonus=effective.clash_bonus + dance_clash, damage_multiplier=effective.damage_multiplier + dance_damage)

    # Thumb weapon signatures scale from ACTUAL ammunition consumed, including the
    # entire Come, Let's Dance! bank. Discipline is a melee knuckle page, so it
    # explicitly consumes Boris's whole magazine here instead of going through the
    # generic ranged-page ammunition path.
    if card.card_id == "discipline" and fighter.weapon.weapon_id == "boris_steel_knuckles":
        available = total_loaded_rounds(fighter)
        if available > 0:
            spend_loaded_rounds(fighter, available, notes, "Boris Knuckle Magazine")
        consumed = fighter.last_spent_fragile_rounds + fighter.last_spent_burn_rounds
        clash_up, damage_up = thumb_signature_ammo_bonus(card.card_id, consumed)
        if consumed > 0:
            effective = replace(effective, clash_bonus=effective.clash_bonus + clash_up, damage_multiplier=effective.damage_multiplier + damage_up)
            banked = fighter.last_spent_banked_fragile_rounds + fighter.last_spent_banked_burn_rounds
            if banked > 0:
                effective = replace(effective, clash_bonus=effective.clash_bonus + min(8, max(1, banked // 3)), damage_multiplier=effective.damage_multiplier + min(1.20, 0.05 * banked))
            notes.append(f"👊💥 **Discipline — Loaded Knuckles:** {consumed} consumed round(s) gave +{clash_up} clash and +{round(damage_up*100)}% signature damage before payload resolution.")

    # V20 Charge on-use layer. Charge pages are deliberately centralized so AI,
    # previews and every identity share one resource instead of bespoke counters.
    fighter.charge_gained_this_action = 0
    fighter.charge_spent_this_action = 0
    if card.card_id in CARD_CHARGE_GAINS:
        gain_charge(fighter, CARD_CHARGE_GAINS[card.card_id], notes, effective.name)
    if fighter.overcharge_penalty_turns > 0 and card.card_id != "overcharge":
        effective = replace(effective, clash_bonus=effective.clash_bonus - 2)
        fighter.overcharge_penalty_turns -= 1
        notes.append("⚠️ **Overcharge Lag:** -2 clash on this action.")

    if card.card_id == "rip_space" and fighter.charge >= card_charge_requirement(card, fighter):
        mastered = legendary_charge_mastery_active(fighter) and fighter.weapon.weapon_id == "rose_warp_blade"
        spent = spend_charge(fighter, fighter.charge, notes, "Rip Space")
        clash_add = 11 if mastered and spent >= 20 else 8
        damage_add = 1.60 if mastered and spent >= 20 else 1.10
        effective = replace(effective, clash_bonus=effective.clash_bonus + clash_add, damage_multiplier=effective.damage_multiplier + damage_add, tags=tuple(dict.fromkeys((*effective.tags, "heavy_roll", "no_dodge", *(('charge_mastery_ultimate',) if mastered else ())))))
        drawn = draw_cards(fighter, 2)
        notes.append(f"🌀 **Rip Space succeeded:** {spent} Charge collapsed into +{clash_add} clash/+{round(damage_add*100)}% page damage; drew {drawn} page(s).")
    elif card.card_id == "ripple" and fighter.charge >= 3:
        spend_charge(fighter, 3, notes, "Ripple")
        effective = replace(effective, clash_bonus=effective.clash_bonus + 3, damage_multiplier=effective.damage_multiplier + 0.25)
    elif card.card_id == "leap" and fighter.charge >= 3:
        spend_charge(fighter, 3, notes, "Leap")
        drawn = draw_cards(fighter, 2)
        fighter.next_clash_bonus += 1
        notes.append(f"🌀 **Leap:** drew {drawn} page(s) and stored +1 clash.")
    elif card.card_id == "absorb_impact":
        gain_shield(fighter, max(1, math.ceil(shield_reference_hp(fighter) * 0.05)), notes, "Absorb Impact")
    elif card.card_id == "energy_conversion" and fighter.charge >= 4:
        spend_charge(fighter, 4, notes, "Energy Conversion")
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 3)
        notes.append(f"💡 **Energy Conversion:** restored {fighter.light-before} Light.")
    elif card.card_id == "ready_up" and fighter.charge >= 2:
        spend_charge(fighter, 2, notes, "Ready Up!")
        gain_protection(fighter, 1, notes, "Ready Up!")
        gain_shield(fighter, max(1, math.ceil(shield_reference_hp(fighter) * 0.05)), notes, "Ready Up!")
    elif card.card_id == "devastating_thrash" and fighter.charge >= card_charge_requirement(card, fighter):
        mastered = legendary_charge_mastery_active(fighter) and fighter.weapon.weapon_id == "bada_cane_gauntlets"
        cost = 20 if mastered else 4
        spend_charge(fighter, cost, notes, "Devastating Thrash")
        effective = replace(effective, clash_bonus=effective.clash_bonus + (8 if mastered else 2), damage_multiplier=effective.damage_multiplier + (1.00 if mastered else 0.30), tags=tuple(dict.fromkeys((*effective.tags, *(('no_dodge','charge_mastery_ultimate') if mastered else ())))))
    elif card.card_id == "uncanny_strike":
        mastered = legendary_charge_mastery_active(fighter) and fighter.weapon.weapon_id == "martina_cane_spear"
        if mastered and fighter.charge >= 20:
            spend_charge(fighter, 20, notes, "Uncanny Strike — Mastery")
            effective = replace(effective, clash_bonus=effective.clash_bonus + 7, damage_multiplier=effective.damage_multiplier + 0.90, tags=tuple(dict.fromkeys((*effective.tags, "no_dodge", "charge_mastery_ultimate"))))
            fighter.next_damage_bonus += 0.25
            notes.append("⚡ **Uncanny Strike Mastery:** 20 Charge discharged into the full impact chain.")
        else:
            chunks = min(3, fighter.charge // 2)
            if chunks:
                spend_charge(fighter, chunks * 2, notes, "Uncanny Strike")
                effective = replace(effective, damage_multiplier=effective.damage_multiplier + 0.18 * chunks)
                fighter.next_damage_bonus += 0.05 * chunks
                notes.append(f"⚡ **Uncanny Strike:** {chunks} charged impact(s) primed bonus true damage.")
    elif card.card_id == "energy_beam" and fighter.charge >= card_charge_requirement(card, fighter):
        mastered = legendary_charge_mastery_active(fighter) and fighter.weapon.weapon_id == "nemo_cane_cannon"
        cost = 20 if mastered else 2
        spend_charge(fighter, cost, notes, "Energy Beam")
        effective = replace(effective, clash_bonus=effective.clash_bonus + (9 if mastered else 2), damage_multiplier=effective.damage_multiplier + (1.20 if mastered else 0.20), tags=tuple(dict.fromkeys((*effective.tags, *(('charge_mastery_ultimate',) if mastered else ())))))
        opponent.next_clash_bonus -= 3 if mastered else 2
    elif card.card_id == "r_rapid_gashes":
        extra = rapid_gashes_extra_copies(fighter)
        if extra:
            effective = replace(effective, clash_bonus=effective.clash_bonus + extra, damage_multiplier=effective.damage_multiplier + 0.15 * extra)
            notes.append(f"🧬 **Rapid Gashes copy chain:** {extra} extra copy/copies granted +{extra} clash/+{15*extra}% page damage.")
    elif card.card_id == "r_feral_knives" and fighter.charge >= 20:
        spend_charge(fighter, 10, notes, "Feral Knives")
        effective = replace(effective, clash_bonus=effective.clash_bonus + 4, damage_multiplier=effective.damage_multiplier + 0.60)
    elif card.card_id == "r_mind_crush" and fighter.charge >= 20:
        spend_charge(fighter, 10, notes, "Mind Crush")
        effective = replace(effective, clash_bonus=effective.clash_bonus + 4, damage_multiplier=effective.damage_multiplier + 0.40)
        opponent.next_clash_bonus -= 3
    elif card.card_id == "r_ground_crash" and fighter.charge >= 20:
        spend_charge(fighter, 20, notes, "Ground Crash")
        effective = replace(effective, clash_bonus=effective.clash_bonus + 10, damage_multiplier=effective.damage_multiplier + 0.70)
    elif card.card_id == "r_disposal" and fighter.charge >= 20:
        if opponent.hp <= opponent.max_hp * 0.50:
            effective = replace(effective, damage_multiplier=effective.damage_multiplier * 1.70)
            notes.append("🗑️ **Disposal:** target below 50% HP — execution damage greatly increased.")
    elif card.card_id == "overcharge":
        fighter.overcharge_penalty_turns = max(fighter.overcharge_penalty_turns, 1)
    elif card.card_id == "r_battle_command" and fighter.charge >= 11:
        fighter.next_clash_bonus += 1
        fighter.next_damage_bonus += 0.10
        notes.append("📣 **Battle Command:** charged command stored +1 clash and +10% next-hit damage.")
    elif card.card_id == "r_clone":
        candidates = [cid for cid in fighter.hand if cid != "r_clone" and cid in CARDS_BY_ID]
        if candidates:
            copied = "r_rapid_gashes" if "r_rapid_gashes" in candidates else max(candidates, key=lambda cid: (CARDS_BY_ID[cid].cost, CARDS_BY_ID[cid].clash_bonus))
            fighter.draw_pile.append(copied)
            drawn = draw_cards(fighter, 1)
            notes.append(f"🧬 **Clone:** copied **{CARDS_BY_ID[copied].name}** and drew {drawn} page.")

    # Kaysey's transformation page is a state transition as well as a heavy hit.
    if kaysey_build_active(fighter) and card.card_id in {"kaysey_solve_minor_crisis", "kaysey_solve_minor_crisis_desperate"}:
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(f"🤍 **Composure:** restored {fighter.light-before} Light on use.")
    if card.card_id == KAYSEY_MAESTRO_ID and kaysey_build_active(fighter) and fighter.elegance >= KAYSEY_ELEGANCE_MAX:
        fighter.elegance = 0
        fighter.kaysey_desperate = True
        fighter.desperation = KAYSEY_DESPERATION_START
        fighter.kaysey_desperate_started_action = fighter.actions_taken
        fighter.kaysey_true_evade_bonus = 0.20
        fighter.kaysey_envy_finale_pending = False
        for cid in (*KAYSEY_DESPERATE_DECK, "kaysey_godflame", "kaysey_day_x_desperate", "kaysey_envy"):
            fighter.page_use_counts.pop(cid, None)
        rebuild_character_deck(fighter, list(KAYSEY_DESPERATE_DECK), include_signature=False)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 5)
        notes.append(f"🎼 **Maestro — Crescendo:** 30 Elegance collapsed into 30 Desperation. Every base page became its Desperate form for the 30→0 sequence; +20% True Evade awakened; restored {fighter.light-before} Light.")
    elif card.card_id == "kaysey_i_will_succeed":
        fighter.kaysey_will_succeed_pending = False
        fighter.desperation = max(fighter.desperation, 12)
        fighter.next_damage_bonus += 0.15
        notes.append("🕰️ **I Will Succeed!:** Kaysey refused the ending and recovered desperate momentum.")
    elif card.card_id == "kaysey_envy":
        stolen = min(3, max(0, opponent.temporary_clash_bonus + opponent.next_clash_bonus))
        if stolen:
            effective = replace(effective, clash_bonus=effective.clash_bonus + stolen)
        notes.append(f"💚 **Envy:** copied {stolen} point(s) of visible enemy clash momentum.")

    if card.card_id == "rexiniu_dragging_force" and rexiniu_build_active(fighter):
        if fighter.rhino_marks > 0:
            fighter.rhino_marks -= 1
            effective = replace(effective, clash_bonus=effective.clash_bonus + 4, damage_multiplier=effective.damage_multiplier + 0.45)
            fighter.next_damage_bonus += 0.10
            notes.append(f"🦏 **Rhino Mark:** spent 1 Mark for +4 clash/+60% damage and primed +10% follow-up; {fighter.rhino_marks} remain.")
            if fighter.rhino_marks == 0:
                fighter.ballistic_rounds = min(1, fighter.ballistic_rounds + 1)
                notes.append("🟡 **Enhanced Ballistic Round loaded:** the next Dragging Force becomes a true burst execution.")
                if not fighter.rexiniu_shin:
                    fighter.rexiniu_shin = True
                    notes.append("✨ **Shin awakened:** defensive reinforcement is active for the rest of battle.")
                if not fighter.rexiniu_mang:
                    fighter.rexiniu_mang = True
                    notes.append("⭕ **Mang awakened:** critical/ranged reinforcement is active for the rest of battle.")
        elif fighter.ballistic_rounds > 0:
            fighter.ballistic_rounds -= 1
            effective = replace(effective, clash_bonus=effective.clash_bonus + 12, damage_multiplier=effective.damage_multiplier + 1.80, tags=tuple(dict.fromkeys((*effective.tags, "heavy_roll", "no_dodge", "ballistic_burst"))))
            notes.append("💣 **Enhanced Ballistic Dragging Force:** +12 clash/+180% damage, Heavy Roll and anti-Dodge; the Ballistic Round is consumed.")
        consumed = fighter.last_spent_fragile_rounds + fighter.last_spent_burn_rounds
        clash_up, damage_up = thumb_signature_ammo_bonus(card.card_id, consumed)
        if consumed > 0:
            effective = replace(effective, clash_bonus=effective.clash_bonus + clash_up, damage_multiplier=effective.damage_multiplier + damage_up)
            notes.append(f"🦏💥 **Dragging Force — Ammunition Drive:** {consumed} consumed round(s), including the full Dance bank, added +{clash_up} clash and +{round(damage_up*100)}% damage.")
    elif card.card_id == "rexiniu_come_lets_dance":
        # Consume up to six REAL magazine rounds, then duplicate each one into TWO
        # Dancing rounds. Repeated uses stack the reserve. Nothing is released until
        # a later page with an ammunition cost is actually used.
        to_bank = min(6, magazine_rounds(fighter))
        consumed_f = consumed_b = 0
        take_fragile = fighter.ammo_fragile >= fighter.ammo_burn
        for _ in range(to_bank):
            if take_fragile and fighter.ammo_fragile > 0:
                fighter.ammo_fragile -= 1; consumed_f += 1
            elif fighter.ammo_burn > 0:
                fighter.ammo_burn -= 1; consumed_b += 1
            elif fighter.ammo_fragile > 0:
                fighter.ammo_fragile -= 1; consumed_f += 1
            take_fragile = not take_fragile

        stored_f = consumed_f * 2
        stored_b = consumed_b * 2
        fighter.dance_fragile_rounds += stored_f
        fighter.dance_burn_rounds += stored_b
        fighter.dance_primed = banked_dance_rounds(fighter) > 0
        drawn = draw_cards(fighter, 1)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(
            f"💃 **Come, Let's Dance!:** consumed {consumed_f+consumed_b} magazine round(s), then doubled them into "
            f"**{stored_f+stored_b} Dancing rounds** ({stored_f} Fragile/{stored_b} Burn). "
            f"Stored reserve is now **{banked_dance_rounds(fighter)}** and can stack until the next ammo-consuming attack. "
            f"Drew {drawn} and restored {fighter.light-before} Light."
        )

    if fighter.outfit.outfit_id == BARAL_OUTFIT_ID and card.card_id in {"baral_serum_k", "baral_serum_r", "baral_serum_w"}:
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        if fighter.light > before:
            notes.append(f"💉 **Claw Reinforcement:** serum rotation restored {fighter.light-before} Light.")

    if card_has_tag(effective, "rita_improved"):
        # Silver Chain tension gives even the Thumb archetype some fuel; the actual
        # Rusted Chain pages build dramatically more and therefore reach specials faster.
        if card.card_id in RITA_JIKAN_CARD_IDS:
            extra_self = {
                "want_a_taste_of_this_chain": 7,
                "head_to_head": 9,
                "now_die": 13,
            }.get(card.card_id, 0)
            add_rita_self_bleed(fighter, extra_self, notes, "Silver Chain — Rusted Chain")
        elif card.card_id in RITA_THUMB_CARD_IDS:
            add_rita_self_bleed(fighter, 4, notes, "Silver Chain — Thumb recoil")

    if card.card_id == RITA_UP_ID:
        consumed = min(RITA_UP_BLEED_COST, fighter.bleed)
        fighter.bleed = max(0, fighter.bleed - consumed)
        notes.append(f"⛓️ **Up...:** consumed {consumed} self-Bleed; {fighter.bleed} remain.")
        switch_rita_special(fighter, "rush", notes)
    elif card.card_id == RITA_AND_OVER_ID:
        # The follow-up is one-shot. Clearing on use (not only on hit) prevents a lost
        # clash or E.G.O transition from leaving a permanent And Over! loop behind.
        # Raid Mass Attack resolution keeps the grabbed target id only until the forced
        # skip has been resolved.
        clear_rita_and_over(fighter, keep_target=(mode == "raid"))

    if card.card_id == RITA_EGO_ID:
        clear_rita_and_over(fighter)
        fighter.rita_ego = True
        fighter.rita_manifest_added = True
        heal_fighter(fighter, max(1, math.ceil(fighter.max_hp * 0.15)), notes, "Silver Chain E.G.O", from_card=True)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 4)
        fighter.next_clash_bonus += 2
        fighter.next_damage_bonus += 0.20
        notes.append(f"⛓️ **Silver Chain E.G.O:** restored {fighter.light-before} Light; +2 clash and +20% next-hit damage. Any unfinished grab was released.")
    elif card.card_id == RITA_RUSH_FORWARD_ID:
        carried = min(RITA_SELF_BLEED_CAP, fighter.bleed)
        effective = replace(
            effective,
            clash_bonus=effective.clash_bonus + min(4, carried // 10),
            damage_multiplier=effective.damage_multiplier + min(0.50, carried * 0.015),
        )
        notes.append(f"⛓️ **Rush Forward:** {carried} self-Bleed grants +{min(4, carried // 10)} clash and +{min(50, round(carried * 1.5))}% damage.")
        switch_rita_special(fighter, "up", notes)
    elif card.card_id == GRANHIER_DRAZKHLOR_ID:
        fighter.burn = min(MAX_STATUS_STACKS, fighter.burn + 5)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        furnace = fighter.burn + fighter.azure_flame
        effective = replace(
            effective,
            clash_bonus=effective.clash_bonus + min(3, furnace // 10),
            damage_multiplier=effective.damage_multiplier + min(0.30, furnace * 0.010),
        )
        notes.append(f"🐉 **Drazk'hlor:** +5 self-Burn ({fighter.burn}), restored {fighter.light-before} Light; controlled furnace pressure {furnace}.")
    elif card.card_id == GRANHIER_AZURE_FLAME_ID:
        converted = fighter.burn
        fighter.burn = 0
        fighter.azure_flame = min(GRANHIER_MAX_AZURE_FLAME, fighter.azure_flame + converted)
        effective = replace(
            effective,
            clash_bonus=effective.clash_bonus + min(4, fighter.azure_flame // 8),
            damage_multiplier=effective.damage_multiplier + min(0.40, fighter.azure_flame * 0.012),
        )
        notes.append(f"🔵 **Azure Flame:** converted {converted} Burn into persistent Azure Flame ({fighter.azure_flame}/{GRANHIER_MAX_AZURE_FLAME}).")

    if agna_build_active(fighter) and card.card_id != AGNA_HOLLOW_POINT_ID:
        # One base stack, plus one extra every second improved Hana action. Clash wins still
        # award their existing bonus stack, making Hollow Point slightly faster without spam.
        gain_hexagrams(fighter, 1, notes, "Committed page")
        if card_has_tag(effective, "agna_improved") and fighter.actions_taken > 0 and fighter.actions_taken % 2 == 0:
            gain_hexagrams(fighter, 1, notes, "Omnimorph cadence")
    if card_has_tag(effective, "agna_improved") and card_has_tag(effective, "block"):
        fighter.agna_thorns = min(AGNA_MAX_THORNS, fighter.agna_thorns + 1)
        notes.append(f"🌵 **Thorns:** defensive Hana technique raised Thorns to {fighter.agna_thorns}/{AGNA_MAX_THORNS}.")
    if card.card_id == AGNA_HOLLOW_POINT_ID:
        fighter.hexagrams = 0
        effective = replace(effective, damage_multiplier=effective.damage_multiplier + 0.05 * min(AGNA_MAX_THORNS, fighter.agna_thorns))
        notes.append(f"{AGNA_HEXAGRAM_ICON} **Hollow Point:** all 30 Hexagrams collapsed into the shot; Hexagrams reset to 0.")
    elif card.card_id == LUVRIA_HOPEFUL_TOMORROW_ID:
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 3)
        drawn = draw_cards(fighter, 2)
        notes.append(f"🌅 **Hopefull Tomorrow:** restored {fighter.light-before} Light and drew {drawn} page(s).")
        apply_status(fighter, fighter, "burn", 2, notes, "🌅 Hopefull Tomorrow")
        apply_status(fighter, fighter, "bleed", 2, notes, "🌅 Hopefull Tomorrow")
        apply_status(fighter, fighter, "fragile", 1, notes, "🌅 Hopefull Tomorrow")
        apply_fairy_status(fighter, fighter, 2, notes, "🌅 **Hopefull Tomorrow:**")
    if fighter.outfit.outfit_id == BLACK_SILENCE_OUTFIT_ID and fighter.previous_card_id and fighter.previous_card_id != fighter.last_card_id:
        if fighter.distinct_card_chain > 0 and fighter.distinct_card_chain % 4 == 0:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 1)
            fighter.next_damage_bonus += 0.25
            notes.append(f"🔇 **Perception Blocking Mask:** restored {fighter.light-before} Light and stored +25% damage after four different pages.")
    if fighter.weapon.weapon_id == "lowell_liu_sword" and fighter.previous_card_id and fighter.previous_card_id != fighter.last_card_id:
        fighter.lowell_distinct_counter += 1
        if fighter.lowell_distinct_counter >= 3:
            fighter.lowell_distinct_counter = 0
            fighter.lowell_burn_power_charges = min(3, fighter.lowell_burn_power_charges + 1)
            notes.append(f"🔥 **Never Retreat:** stored Flame Momentum ({fighter.lowell_burn_power_charges}/3).")
    if fighter.weapon.weapon_id == "lowell_liu_sword" and fighter.lowell_burn_power_charges > 0 and card_has_tag(effective, "burn"):
        fighter.lowell_burn_power_charges -= 1
        effective = replace(effective, damage_multiplier=effective.damage_multiplier + 0.25)
        notes.append("🔥 **Never Retreat:** consumed Flame Momentum for +25% page damage.")
    if (fighter.weapon.weapon_id == "blue_reverb_scythe" or fighter.outfit.outfit_id == "blue_reverb_attire") and fighter.previous_card_id and fighter.previous_card_id != fighter.last_card_id:
        fighter.blue_vibration = min(6, fighter.blue_vibration + 1)
        notes.append(f"🎼 **Resonance chain:** different page built Vibration → {fighter.blue_vibration}/6.")
    if fighter.outfit.outfit_id == "blue_reverb_attire" and fighter.previous_card_id and fighter.previous_card_id != fighter.last_card_id:
        fighter.blue_distinct_counter += 1
        if fighter.blue_distinct_counter % 3 == 0:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 1)
            if fighter.light > before:
                notes.append("🎼 **Blue Reverberation:** three different pages restored 1 Light.")
    if hana_build_active(fighter):
        trigram = current_hana_trigram(fighter)
        if trigram == "Geon":
            effective = replace(effective, clash_bonus=effective.clash_bonus + 2, damage_multiplier=effective.damage_multiplier + 0.20)
        elif trigram == "Gon":
            effective = replace(effective, block_percent=min(0.80, effective.block_percent + 0.20))
            gain_protection(fighter, 1, notes, "Gon")
        elif trigram == "Gam":
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 1)
            effective = replace(effective, clash_bonus=effective.clash_bonus + 1)
            if fighter.light > before:
                notes.append("💧 **Gam:** restored 1 Light.")
        elif trigram == "Ri":
            # Agna reads Ri as positioning rather than a full evade stance.
            ri_evade = 0.03 if agna_build_active(fighter) else 0.20
            effective = replace(effective, dodge_percent=min(0.80, effective.dodge_percent + ri_evade))
    if (
        fighter.weapon.weapon_id == "dong_hwan_cleaver"
        and fighter.dong_hwan_pursuit > 0
        and card_has_tag(effective, "bleed")
    ):
        charges = fighter.dong_hwan_pursuit
        fighter.dong_hwan_pursuit = 0
        effective = replace(
            effective,
            clash_bonus=effective.clash_bonus + (2 * charges),
            damage_multiplier=effective.damage_multiplier + (0.20 * charges),
        )
        notes.append(f"🪓 **Scarlet Pursuit:** consumed {charges} charge(s) for +{2 * charges} clash and +{20 * charges}% damage.")
    if card_has_tag(effective, "ammy_improved"):
        notes.append(f"{AMMY_SHEUT_EYE} **Improvement:** {card.name} entered combat as an S-rank enhanced page.")
    if card.card_id == AMMY_STANCE_CARD_ID:
        if card_has_tag(card, "ammy_sheut"):
            fighter.ammy_sheut_spirit = max(0, fighter.ammy_sheut_spirit - 3)
            gain_protection(fighter, 3, notes, "The Sheut")
            gain_shield(fighter, max(1, math.ceil(fighter.max_hp * 0.15)), notes, "The Sheut")
            fighter.temporary_block_bonus += 0.20
            if not fighter.ammy_shin:
                fighter.ammy_shin = True
                notes.append("✨ **Shin awakened:** +10% permanent battle Block and 10% direct-damage reinforcement for the rest of the battle.")
            fighter.ammy_next_stance = "offensive"
        elif card_has_tag(card, "ammy_analysis_counter"):
            fighter.ammy_analysis = max(0, fighter.ammy_analysis - 5)
            fighter.ammy_mang_rings = min(3, fighter.ammy_mang_rings + 1)
            fighter.ammy_mang = fighter.ammy_mang_rings > 0
            notes.append(f"⭕ **Mang ring forged:** {fighter.ammy_mang_rings}/3. Each ring grants +4% critical chance and +0.07 critical multiplier.")
            fighter.ammy_next_stance = "defensive"
    elif card.card_id == "manifest_ego_red_mist":
        fighter.red_mist_ego = True
        heal_fighter(fighter, max(1, math.ceil(fighter.max_hp * 0.20)), notes, "Manifest E.G.O", from_card=True)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 4)
        gain_protection(fighter, 2, notes, "Manifest E.G.O")
        fighter.next_clash_bonus += 2
        fighter.next_damage_bonus += 0.20
        if not fighter.red_mist_horizontal_added:
            fighter.red_mist_horizontal_added = True
            if "great_split_horizontal" not in fighter.hand:
                fighter.hand.append("great_split_horizontal")
        notes.append(f"🔴 **E.G.O Manifested:** restored {fighter.light - before} Light; Great Split: Horizontal is now unlocked for the rest of the battle.")
    elif card.card_id == "manifest_ego_xiao":
        fighter.xiao_ego = True
        heal_fighter(fighter, max(1, math.ceil(fighter.max_hp * 0.15)), notes, "Iron Lotus", from_card=True)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 4)
        for ego_id in XIAO_EGO_DECK:
            if not special_page_present(fighter, ego_id):
                fighter.draw_pile.append(ego_id)
        if "raging_storm_love" not in fighter.hand:
            fighter.hand.append("raging_storm_love")
        notes.append(f"🐉 **Iron Lotus Manifested:** restored {fighter.light - before} Light; Xiao keeps the user's custom deck while her E.G.O pages are added to circulation.")
    elif card.card_id == "baral_serum_k":
        heal_fighter(fighter, max(1, math.ceil(fighter.max_hp * 0.06)), notes, "Serum K", from_card=True)
        gain_protection(fighter, 2, notes, "Serum K")
        fighter.temporary_block_bonus += 0.15
    elif card.card_id == "baral_serum_r":
        effective = replace(effective, clash_bonus=effective.clash_bonus + 2, damage_multiplier=effective.damage_multiplier + 0.15)
        notes.append("🟠 **Serum R:** +2 clash and +15% damage this action.")
    elif card.card_id == "preparation" and fighter.grey_mediocracy:
        effective = replace(effective, clash_bonus=effective.clash_bonus + 2 * fighter.grey_mang_rings, damage_multiplier=effective.damage_multiplier + 0.10 * fighter.grey_mang_rings)
        gain_protection(fighter, 2, notes, "Grey Preparation")
        notes.append(f"⚪ **Grey Preparation:** {fighter.grey_mang_rings} Mang ring(s) added +{2*fighter.grey_mang_rings} clash/+{10*fighter.grey_mang_rings}% page damage.")
    elif card.card_id == "youre_too_slow" and fighter.grey_mediocracy:
        effective = replace(effective, clash_bonus=effective.clash_bonus + fighter.grey_mang_rings)
    elif card.card_id == "struggle" and fighter.grey_mediocracy and fighter.grey_shin:
        gain_protection(fighter, 1, notes, "Grey Shin")
    elif card.card_id == "preludio":
        fighter.blue_vibration = min(6, fighter.blue_vibration + 1)
        notes.append(f"🎼 **Vibration:** {fighter.blue_vibration}/6.")
    elif card.card_id == "trails_of_blue":
        fighter.blue_vibration = min(6, fighter.blue_vibration + 1)
    elif card.card_id == "resonate":
        spent = min(5, fighter.blue_vibration)
        fighter.blue_vibration -= spent
        effective = replace(effective, clash_bonus=effective.clash_bonus + spent, damage_multiplier=effective.damage_multiplier + 0.08 * spent)
        notes.append(f"🎵 **Resonate:** consumed {spent} Vibration for +{spent} clash and +{8*spent}% damage.")
    elif card.card_id == "tempestuous_danza" and fighter.blue_vibration >= 3:
        fighter.blue_vibration -= 3
        effective = replace(effective, clash_bonus=effective.clash_bonus + 2, damage_multiplier=effective.damage_multiplier + 0.20)
        notes.append("🎻 **Tempestuous Danza:** consumed 3 Vibration for +2 clash and +20% damage.")
    elif card.card_id == "final_impromptu":
        fighter.burn = fighter.bleed = fighter.fragile = 0
        spent = fighter.blue_vibration
        fighter.blue_vibration = 0
        effective = replace(effective, clash_bonus=effective.clash_bonus + spent, damage_multiplier=effective.damage_multiplier + 0.10 * spent, tags=tuple(dict.fromkeys((*effective.tags, *(('no_dodge',) if spent >= 5 else ())))))
        notes.append(f"🎼 **Final Impromptu:** purged statuses and consumed {spent} Vibration.")
    elif card.card_id == "mirage_storm":
        stance_bonus = min(0.60, 0.20 * fighter.purple_tear_switches)
        if stance_bonus > 0:
            effective = replace(effective, damage_multiplier=effective.damage_multiplier + stance_bonus)
            notes.append(f"🟣 **Mirage Storm:** {fighter.purple_tear_switches} stance switch(es) granted +{stance_bonus:.0%} damage.")
    elif card.card_id == "duel":
        enemy_card = CARDS_BY_ID.get(opponent.last_card_id or "")
        if enemy_card and (card_has_tag(enemy_card, "offence") or enemy_card.damage_multiplier >= 1.35):
            effective = replace(effective, clash_bonus=effective.clash_bonus + 2, damage_multiplier=effective.damage_multiplier + 0.20)
            notes.append("⚔️ **Duel:** answered an offensive page with +2 clash and +20% damage.")
    elif card.card_id == "venomous_fangs" and opponent.bleed > 0:
        effective = replace(effective, damage_multiplier=effective.damage_multiplier + 0.15)
        notes.append("🐍 **Venomous Fangs:** +15% damage against a bleeding target.")
    elif card.card_id == "fiery_dragon_slash" and opponent.burn >= 6:
        effective = replace(effective, damage_multiplier=effective.damage_multiplier + 0.20)
        gain_protection(fighter, 1, notes, "Fiery Dragon Slash")
        notes.append("🐉 **Fiery Dragon Slash:** +20% damage against 6+ Burn.")
    elif card.card_id == "chi_wen":
        gain_protection(fighter, 2, notes, "Chī Wěn")
    elif card.card_id == "bi_xi":
        gain_protection(fighter, 3, notes, "Bì Xì")
    elif card.card_id == "bi_an" and opponent.burn >= 10:
        effective = replace(effective, damage_multiplier=effective.damage_multiplier + 0.30)
        notes.append("⚖️ **Bì Àn:** +30% damage against 10+ Burn.")
    elif card.card_id == "violent_blade":
        defensive_ids = {"parry", "serpentine_barrier", "snake_prey", "serpent_sword_technique", "identify_weakpoint"}
        if fighter.previous_card_id in defensive_ids:
            effective = replace(effective, damage_multiplier=effective.damage_multiplier + 0.25)
            notes.append("🐍 **Violent Blade:** defensive setup converted into +25% damage.")
    elif card.card_id == "ya_zi":
        extra = min(4, opponent.burn // 4)
        if extra:
            effective = replace(effective, clash_bonus=effective.clash_bonus + extra)
            notes.append(f"🐉 **Yá Zì:** enemy Burn granted +{extra} clash.")
    elif card.card_id == "raging_storm_love":
        bonus = min(0.40, 0.05 * (opponent.burn // 2))
        if bonus:
            effective = replace(effective, damage_multiplier=effective.damage_multiplier + bonus)
            notes.append(f"❤️‍🔥 **Raging Storm: Love:** existing Burn granted +{bonus:.0%} damage.")
    elif card.card_id == "focus_spirit":
        fighter.next_clash_bonus += 3
        fighter.next_damage_bonus += 0.20
        if fighter.red_mist_ego:
            gain_protection(fighter, 1, notes, "Focused E.G.O")
    elif card.card_id == "will_of_the_city":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        drawn = draw_cards(fighter, 1)
        notes.append(f"📜 **Will of the City:** restored {fighter.light-before} Light and drew {drawn} page.")
    elif card.card_id == "sword_of_volition":
        remaining = fighter.light
        effective = replace(effective, clash_bonus=effective.clash_bonus + remaining, damage_multiplier=effective.damage_multiplier + 0.08 * remaining)
    elif card.card_id == "degraded_fairy":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(f"🧚 **Degraded Fairy:** restored {fighter.light-before} Light.")
    elif card.card_id == "degraded_shockwave":
        gain_protection(fighter, 3, notes, "Degraded Shockwave")
        gain_shield(fighter, max(1, math.ceil(fighter.max_hp * 0.06)), notes, "Degraded Shockwave")
    elif card.card_id == "degradation_lock":
        opponent.next_clash_bonus -= 2
    elif card.card_id == "serpentine_barrier":
        gain_protection(fighter, 2, notes, "Serpentine Barrier")
    elif card.card_id == "strike_down":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(f"🟣 **Strike Down:** restored {fighter.light-before} Light.")
    elif card.card_id == "brace_up":
        if fighter.hand:
            discarded_id = random.choice(fighter.hand)
            discard_card_ids(fighter, [discarded_id], notes)
        drawn = draw_cards(fighter, 2)
        notes.append(f"☯️ **Brace Up:** recycled the hand and drew {drawn} page(s).")
    elif card.card_id == "forward_march":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(f"☯️ **Forward March:** restored {fighter.light-before} Light.")
    elif card.card_id == "celestial_spear":
        drawn = draw_cards(fighter, 1)
        if drawn:
            notes.append("☯️ **Celestial Spear:** drew 1 page.")
    elif card.card_id == "confrontation" and opponent.last_card_id and CARDS_BY_ID.get(opponent.last_card_id, card).cost >= 4:
        effective = replace(effective, clash_bonus=effective.clash_bonus + 2)
        fighter.temporary_damage_bonus += 0.20
        gain_protection(fighter, 1, notes, "Confrontation")
    elif card.card_id == "divinatory_impact":
        gain_protection(fighter, 2, notes, "Divinatory Impact")
    elif card.card_id == "impugnatio_ultima":
        discarded = discard_card_ids(fighter, fighter.hand[:], notes)
        fighter.fresh_hand_after_clash = True
        effective = replace(effective, clash_bonus=effective.clash_bonus + discarded, damage_multiplier=effective.damage_multiplier + 0.12 * discarded)
    elif card.card_id == "true_trigram_formation" and hana_build_active(fighter):
        trigram = current_hana_trigram(fighter)
        if trigram == "Geon":
            effective = replace(effective, clash_bonus=effective.clash_bonus + 3, damage_multiplier=effective.damage_multiplier + 0.25)
        elif trigram == "Gon":
            effective = replace(effective, block_percent=min(0.80, effective.block_percent + 0.25))
            gain_protection(fighter, 2, notes, "Gon Formation")
        elif trigram == "Gam":
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 2)
            draw_cards(fighter, 1)
            notes.append(f"💧 **Gam Formation:** restored {fighter.light-before} Light and drew 1 page.")
        elif trigram == "Ri":
            ri_bonus = 0.06 if agna_build_active(fighter) else 0.25
            effective = replace(effective, dodge_percent=min(0.80, effective.dodge_percent + ri_bonus), clash_bonus=effective.clash_bonus + 1)
        notes.append(f"☯️ **True Trigram Formation — {trigram}.**")
    elif card.card_id == "zelkova_workshop":
        drawn = draw_cards(fighter, 1)
        notes.append(f"🔇 **Zelkova Workshop:** drew {drawn} page.")
    elif card.card_id in {"old_boys_workshop", "mook_workshop"}:
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 3)
        drawn = draw_cards(fighter, 1)
        notes.append(f"🔇 **{card.name}:** restored {fighter.light-before} Light and drew {drawn} page.")
    elif card.card_id == "furioso":
        notes.append("🎼 **Furioso:** the full workshop rotation is complete; the arsenal cycle will reset after this clash.")
    elif card.card_id == "struggle":
        gain_protection(fighter, 1, notes, "Struggle")
    elif card.card_id == "gamble" and fighter.hand:
        cheapest_cost = min(CARDS_BY_ID[card_id].cost for card_id in fighter.hand)
        candidates = [
            card_id
            for card_id in fighter.hand
            if CARDS_BY_ID[card_id].cost == cheapest_cost
        ]
        discarded_id = random.choice(candidates)
        discard_card_ids(fighter, [discarded_id], notes)
        notes.append(f"🎲 **Gamble:** discarded {CARDS_BY_ID[discarded_id].name}.")
    elif card.card_id == "wait_up":
        before = fighter.light
        amount = 2 if fighter.discards_this_battle > 0 else 1
        fighter.light = min(fighter.max_light, fighter.light + amount)
        restored = fighter.light - before
        if fighter.discards_this_battle > 0:
            drawn = draw_cards(fighter, 1)
            notes.append(
                f"💡 **Wait Up!:** discard synergy restored {restored} Light and drew {drawn} page."
            )
        elif restored > 0:
            notes.append(f"💡 **Wait Up!:** restored {restored} Light.")
    elif card.card_id == "law_and_order":
        gain_protection(fighter, 1, notes, "Law and Order")
    elif card.card_id == "relay":
        pass
    elif card.card_id == "sakura":
        targets = fighter.hand[:4]
        discarded = discard_card_ids(fighter, targets, notes)
        if discarded:
            effective = replace(
                card,
                clash_bonus=card.clash_bonus + discarded,
                damage_multiplier=card.damage_multiplier + (0.12 * discarded),
            )
            notes.append(
                f"🌸 **Sakura:** discarded {discarded} page(s), gaining +{discarded} clash and +{12 * discarded}% damage."
            )
            if discarded >= 4:
                gain_protection(fighter, 1, notes, "Sakura")
    elif card.card_id == "shuffle_hands" and fighter.hand:
        cheapest_cost = min(CARDS_BY_ID[card_id].cost for card_id in fighter.hand)
        candidates = [
            card_id for card_id in fighter.hand
            if CARDS_BY_ID[card_id].cost == cheapest_cost
        ]
        discarded_id = random.choice(candidates)
        discard_card_ids(fighter, [discarded_id], notes)
        drawn = draw_cards(fighter, 1)
        notes.append(
            f"🃏 **Shuffle Hands:** discarded {CARDS_BY_ID[discarded_id].name} and drew {drawn} page."
        )
    elif card.card_id == "mend_weapon":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        effective = replace(card, clash_bonus=card.clash_bonus + 2)
        notes.append(
            f"🔧 **Mend Weapon:** restored {fighter.light - before} Light and refined this attack (+2 clash)."
        )
    elif card.card_id == "now_die":
        apply_status(fighter, fighter, "bleed", 5, notes, "🩸 **Now Die:**")
    elif card.card_id == "head_to_head":
        apply_status(fighter, fighter, "bleed", 1, notes, "🩸 **Head-to-Head:**")
    elif card.card_id == "want_a_taste_of_this_chain":
        apply_status(fighter, fighter, "bleed", 1, notes, "⛓️ **Chain recoil:**")
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(f"💡 **Chain Starter:** restored {fighter.light - before} Light.")
    elif card.card_id == "eject":
        opponent.temporary_clash_bonus -= 2
        opponent.next_clash_bonus -= 1
        notes.append("📤 **Eject:** enemy loses 2 clash power now and 1 next clash.")
    elif card.card_id in {"flash_of_sunup", "sparking_spear"}:
        drawn = draw_cards(fighter, 1)
        notes.append(f"📖 **{card.name}:** drew {drawn} page.")
    elif card.card_id == "clean_up":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(f"💡 **Clean Up:** restored {fighter.light - before} Light.")
    elif card.card_id == "silent_mist":
        gain_protection(fighter, 2, notes, "Silent Mist")
    elif card.card_id == "ink_over":
        hand_count = len(fighter.hand)
        effective = replace(
            card,
            clash_bonus=card.clash_bonus + hand_count,
            damage_multiplier=card.damage_multiplier + (0.10 * hand_count),
        )
        notes.append(
            f"🖋️ **Ink Over:** {hand_count} page(s) in hand granted +{hand_count} clash and +{10 * hand_count}% damage."
        )
    elif card.card_id == "crack_of_the_dawn":
        gain_protection(fighter, 2, notes, "Crack of Dawn")
    elif card.card_id == "guardian":
        fighter.endurance = min(4, fighter.endurance + 1)
        fighter.endurance_turns = max(fighter.endurance_turns, 2)
        notes.append("🔷 **Guardian:** gained 1 Endurance for two clashes.")
    elif card.card_id == "combat_preparation":
        fighter.endurance = min(4, fighter.endurance + 2)
        fighter.endurance_turns = max(fighter.endurance_turns, 2)
        notes.append("🔷 **Combat Preparation:** gained 2 Endurance for two clashes.")
    elif card.card_id == "daring_decision":
        discarded = discard_card_ids(fighter, fighter.hand[:], notes)
        fighter.fresh_hand_after_clash = True
        if discarded:
            fighter.temporary_damage_bonus += 0.12 * discarded
            notes.append(
                f"🃏 **Daring Decision:** discarded {discarded} page(s), gaining +{12 * discarded}% damage."
            )
    elif card.card_id == "brawl":
        candidates = [
            CARDS_BY_ID[card_id]
            for card_id in fighter.hand
            if CARDS_BY_ID[card_id].cost <= 4
        ]
        if candidates:
            copied = random.choice(candidates)
            effective = replace(
                card,
                clash_bonus=copied.clash_bonus,
                damage_multiplier=copied.damage_multiplier,
                block_percent=copied.block_percent,
                dodge_percent=copied.dodge_percent,
                tags=copied.tags,
            )
            notes.append(f"🥊 **Brawl:** copied the combat profile of **{copied.name}**.")
    elif card.card_id == "scratch_that":
        effective = replace(card, clash_bonus=max(0, card.clash_bonus - 2))
        notes.append("💢 **Scratch That!:** loses 2 clash power on use.")
    elif card.card_id == "gale_kick":
        drawn = draw_cards(fighter, 1)
        notes.append(f"🌪️ **Gale Kick:** drew {drawn} page.")
    elif card.card_id == "frontal_assault":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(f"💡 **Frontal Assault:** restored {fighter.light - before} Light.")
    elif card.card_id == "sturdy_defence":
        gain_protection(fighter, 2, notes, "Sturdy Defence")
    elif card.card_id == "emotional_turbulence":
        effective = replace(card, clash_bonus=card.clash_bonus + (fighter.actions_taken // 4))
    elif card.card_id == "a_critical_moment":
        drawn = draw_cards(fighter, 1)
        notes.append(f"📖 **A Critical Moment:** drew {drawn} page.")
    elif card.card_id == "overthrow":
        fighter.next_slash_clash_bonus = max(fighter.next_slash_clash_bonus, 2)
        notes.append("⚔️ **Overthrow:** the next Slash page gains +2 clash power.")
    elif card.card_id == "draw_of_the_sword":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        if any(card_has_tag(CARDS_BY_ID[cid], "slash") for cid in fighter.hand):
            drawn = draw_cards(fighter, 1)
            notes.append(f"🗡️ **Draw of the Sword:** restored {fighter.light - before} Light and drew {drawn} page.")
        else:
            notes.append(f"🗡️ **Draw of the Sword:** restored {fighter.light - before} Light.")
    elif card.card_id == "night_in_the_backstreets":
        effective = replace(card, clash_bonus=max(0, card.clash_bonus - 2))
        notes.append("🌙 **Night in the Backstreets:** loses 2 clash power for its heavy recovery.")
    elif card.card_id == "333_1973":
        fighter.persistence_turns = max(fighter.persistence_turns, 3)
        fighter.persistence_used = False
        notes.append("♻️ **333… 1973:** gained Persistence for three clashes.")
    elif card.card_id == "extract_fuel":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(f"⛽ **Extract Fuel:** restored {fighter.light - before} Light.")
    elif card.card_id == "desperate_struggle":
        recoil = max(1, math.ceil(fighter.max_hp * 0.03))
        actual = inflict_fighter_damage(
            fighter,
            recoil,
            mode,
            notes,
            "Desperate Struggle",
            self_inflicted=True,
            direct=False,
        )
        bonus_damage = 0.20 if fighter.hp <= fighter.max_hp * 0.25 else 0.0
        effective = replace(card, clash_bonus=card.clash_bonus + 2, damage_multiplier=card.damage_multiplier + bonus_damage)
        notes.append(f"🩸 **Desperate Struggle:** took {actual:,} recoil and gained +2 clash power.")
    elif card.card_id == "to_overcome_crisis":
        drawn = draw_cards(fighter, 1)
        notes.append(f"📖 **To Overcome Crisis:** drew {drawn} page.")
        if fighter.hp <= fighter.max_hp * 0.25:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 2)
            notes.append(f"💡 **Crisis Cycle:** restored {fighter.light - before} Light.")
    elif card.card_id == "endless_battle" and fighter.hp <= fighter.max_hp * 0.25:
        effective = replace(card, clash_bonus=card.clash_bonus + 3, damage_multiplier=card.damage_multiplier + 0.25)
        notes.append("⚔️ **Last Reserve:** +3 clash power and +25% damage.")
    elif card.card_id == "reload":
        extra = 1 if fighter.weapon.weapon_id == "kalo_sottocapo_rifle" or fighter.outfit.outfit_id == "kalo_sottocapo_coat" else 0
        restore_exhausted_pages(fighter, 1 + extra, notes, "Reload")
        drawn = draw_cards(fighter, 1)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        load_thumb_rounds(fighter, 1, 1, notes, "Reload")
        notes.append(f"📖 **Reload:** drew {drawn} page and restored {fighter.light - before} Light.")
    elif card.card_id == "bayonet_combat":
        extra = 1 if fighter.weapon.weapon_id == "kalo_sottocapo_rifle" or fighter.outfit.outfit_id == "kalo_sottocapo_coat" else 0
        restore_exhausted_pages(fighter, 2 + extra, notes, "Bayonet Combat")
        load_thumb_rounds(fighter, 1, 1, notes, "Bayonet Combat")
    elif card.card_id == "rexiniu_big_things":
        restore_exhausted_pages(fighter, 3, notes, "Yeah, I Like Big Things")
        drawn = draw_cards(fighter, 2)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        load_thumb_rounds(fighter, 2, 2, notes, "Big Things Reload")
        notes.append(f"🦏 **Yeah, I Like Big Things:** drew {drawn}, restored {fighter.light-before} Light and cycled heavy ranged pages.")
    elif card.card_id == "shock_round":
        cheapest = sorted(fighter.hand, key=lambda cid: CARDS_BY_ID[cid].cost)[:2]
        discarded = discard_card_ids(fighter, cheapest, notes)
        effective = replace(card, clash_bonus=card.clash_bonus + discarded)
        drawn = draw_cards(fighter, 1)
        notes.append(f"💥 **Shock Round:** discarded {discarded} page(s), gained +{discarded} clash and drew {drawn} page.")
    elif card.card_id == "summary_judgment":
        spent = fighter.last_spent_fragile_rounds + fighter.last_spent_burn_rounds
        clash_up, damage_up = thumb_signature_ammo_bonus(card.card_id, spent)
        effective = replace(effective, clash_bonus=effective.clash_bonus + clash_up, damage_multiplier=effective.damage_multiplier + damage_up)
        notes.append(f"⚖️ **Summary Judgment:** {spent} fired round(s), including Dancing rounds, granted +{clash_up} clash and +{round(damage_up*100)}% damage.")
    elif card.card_id == "focus_fire":
        zero_cost = [cid for cid in fighter.hand if CARDS_BY_ID[cid].cost == 0][:4]
        discarded = discard_card_ids(fighter, zero_cost, notes)
        effective = replace(card, clash_bonus=card.clash_bonus + 2 * discarded, damage_multiplier=card.damage_multiplier + 0.18 * discarded)
        if fighter.weapon.weapon_id == "kalo_sottocapo_rifle" or fighter.outfit.outfit_id == "kalo_sottocapo_coat":
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 1)
            if fighter.light > before:
                notes.append("🔫 **Stay Calm:** Focus Fire restored 1 Light.")
        notes.append(f"🎯 **Focus Fire:** consumed {discarded} zero-cost page(s).")
    elif card.card_id == "forming_storm":
        gain_protection(fighter, 2, notes, "Forming Storm")
    elif card.card_id == "tieshankao":
        extra_burn = fighter.actions_taken // 4
        effective = replace(card, damage_multiplier=card.damage_multiplier + min(0.40, extra_burn * 0.05))
    elif card.card_id == "discipline":
        gain_protection(fighter, 2, notes, "Discipline")
    elif card.card_id == "seize_ya_chance":
        fighter.endurance = min(4, fighter.endurance + 2)
        fighter.endurance_turns = max(fighter.endurance_turns, 2)
        notes.append("🦉 **Seize Ya Chance:** gained 2 Endurance for two clashes.")
    elif card.card_id == "fursiyya":
        improved = ammy_build_active(fighter)
        fighter.endurance = min(4, fighter.endurance + (3 if improved else 2))
        fighter.endurance_turns = max(fighter.endurance_turns, 2)
        gain_protection(fighter, 2 if improved else 1, notes, "Furūsiyya")
        if improved:
            gain_shield(fighter, max(1, math.ceil(fighter.max_hp * 0.06)), notes, "Improved Furūsiyya")
    elif card.card_id == "burning_flash":
        copies = [cid for cid in fighter.hand if cid == "burning_flash"]
        if copies:
            discard_card_ids(fighter, [copies[0]], notes)
            effective = replace(card, clash_bonus=card.clash_bonus + 3, damage_multiplier=card.damage_multiplier + 0.50)
            drawn = draw_cards(fighter, 1)
            notes.append(f"🔥 **Twin Ignition:** discarded another Burning Flash, gained +3 clash/+50% damage and drew {drawn} page.")
    elif card.card_id == "violent_flame":
        fighter.burn_boost_charges += 2
        notes.append("🔥 **Accelerant:** next two Burn applications gain +2 stacks.")
    elif card.card_id == "fiery_waltz" and opponent.burn >= 4:
        effective = replace(card, damage_multiplier=card.damage_multiplier + 0.25)
        notes.append("💃 **Spreading Fire:** +25% damage against a heavily burning target.")
    elif card.card_id == "fervid_emotions":
        effective = replace(card, clash_bonus=card.clash_bonus + min(4, fighter.actions_taken // 4))
    elif card.card_id == "multislash":
        drawn = draw_cards(fighter, 1)
        restored = 0
        if fighter.singleton:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 2)
            restored = fighter.light - before
        notes.append(f"📜 **Multislash:** drew {drawn} page; Singleton restored {restored} Light." if fighter.singleton else f"📜 **Multislash:** drew {drawn} page.")
    elif card.card_id == "unlock_i":
        if not special_page_present(fighter, "unlock_ii"):
            fighter.hand.append("unlock_ii")
        notes.append("🔓 **Unlock I:** exhausted itself and added Unlock II to hand.")
    elif card.card_id == "unlock_ii":
        if not special_page_present(fighter, "unlock_iii"):
            fighter.hand.append("unlock_iii")
        notes.append("🔓 **Unlock II:** exhausted itself and added Unlock III to hand.")
    elif card.card_id == "unlock_iii":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        drawn = draw_cards(fighter, 1)
        notes.append(f"🔓 **Unlock III:** restored {fighter.light - before} Light and drew {drawn} page.")
    elif card.card_id == "somber_procuration" and fighter.singleton:
        effective = replace(effective, clash_bonus=effective.clash_bonus + 4)
        notes.append("📜 **Singleton:** Somber Procuration gained +4 clash power.")
    elif card.card_id == "execute" and fighter.singleton:
        effective = replace(effective, clash_bonus=effective.clash_bonus + 4)
        notes.append("📜 **Singleton:** Execute gained +4 clash power.")
    elif card.card_id == "binding_chains" and fighter.singleton:
        opponent.temporary_clash_bonus -= 1
        notes.append("⛓️ **Binding Chains:** Singleton reduced the opponent's clash power by 1 this clash.")
    elif card.card_id == "will_of_the_prescript" and fighter.singleton:
        drawn = draw_cards(fighter, 3)
        notes.append(f"📜 **Will of the Prescript:** Singleton drew {drawn} page(s).")
    elif card.card_id == "switcheroo":
        drawn = draw_cards(fighter, 1)
        fighter.temporary_dodge_bonus += 0.10
        notes.append(f"🔄 **Switcheroo:** drew {drawn} page and gained 10% dodge this clash.")
    elif card.card_id == "equivalent_exchange":
        if fighter.hand:
            discarded = random.choice(fighter.hand)
            discard_card_ids(fighter, [discarded], notes)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        drawn = draw_cards(fighter, 1)
        notes.append(f"💱 **Equivalent Exchange:** restored {fighter.light - before} Light and drew {drawn} page.")
    elif card.card_id == "life_insurance" and fighter.hp <= fighter.max_hp * 0.35:
        heal_fighter(fighter, max(1, math.ceil(fighter.max_hp * 0.10)), notes, "Emergency Payout", from_card=True)
        gain_protection(fighter, 1, notes, "Life Insurance")
    elif card.card_id == "the_udjat":
        improved = ammy_build_active(fighter)
        gain_protection(fighter, 3 if improved else 2, notes, "The Udjat")
        gain_shield(fighter, max(1, math.ceil(fighter.max_hp * (0.12 if improved else 0.06))), notes, "Hawk's Eye")
    elif card.card_id == "ready_position":
        apply_status(fighter, fighter, "fragile", 3, notes, "🪓 **Offensive Position:**")
        gain_protection(fighter, 2, notes, "Readied Position")
        fighter.next_clash_bonus += 4
        fighter.next_damage_bonus += 0.35
        if "pinpoint_breakthrough" not in fighter.hand:
            fighter.hand.append("pinpoint_breakthrough")
        notes.append("📍 **Ready Position:** added Pinpoint Breakthrough to hand; next attack gains +4 clash/+35% damage.")
    elif card.card_id == "flaming_dragon_fist":
        if opponent.burn >= 6:
            effective = replace(card, damage_multiplier=card.damage_multiplier + 0.35)
    elif card.card_id == "decapitation" and fighter.blade_unlocked:
        notes.append("🗡️ **Decapitation:** Blade Unlocked permits Hubert's exclusive execution page.")
    elif card.card_id == "castigation" and fighter.blade_unlocked:
        opponent.temporary_clash_bonus -= 12
        notes.append("⚖️ **Castigation:** all opposing clash power is suppressed by 12 for this clash.")
    elif card.card_id == "multi_party_compensation":
        targets = sorted(fighter.hand, key=lambda cid: CARDS_BY_ID[cid].cost)[:2]
        discarded = discard_card_ids(fighter, targets, notes)
        drawn = draw_cards(fighter, discarded)
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + discarded)
        effective = replace(card, clash_bonus=card.clash_bonus + 2 * discarded, damage_multiplier=card.damage_multiplier + 0.20 * discarded)
        notes.append(f"💼 **Policy Settlement:** discarded {discarded}, drew {drawn}, restored {fighter.light - before} Light.")
    elif card.card_id == "all_hands_on_deck":
        discarded = discard_card_ids(fighter, fighter.hand[:], notes)
        fighter.all_hands_discards = discarded
        effective = replace(card, clash_bonus=card.clash_bonus + discarded, damage_multiplier=card.damage_multiplier + 0.10 * discarded)
        notes.append(f"🚢 **ALL HANDS ON DECK:** discarded {discarded} page(s), gaining +{discarded} clash and +{10 * discarded}% damage.")
    elif card.card_id == "concept_of_nullification":
        consumed = min(15, fighter.devoured_statuses)
        fighter.nullification_consumed = consumed
        tags = card.tags + (("no_dodge",) if consumed >= 8 and "no_dodge" not in card.tags else ())
        effective = replace(
            card,
            clash_bonus=card.clash_bonus + consumed,
            damage_multiplier=card.damage_multiplier + consumed * 0.10,
            tags=tags,
        )
        fighter.devoured_statuses = max(0, fighter.devoured_statuses - consumed)
        notes.append(
            f"🜄 **Concept of Nullification:** consumed {consumed} concept(s), gaining +{consumed} clash and +{consumed * 10}% damage."
        )
        if consumed >= 8:
            notes.append("🜄 **Total Nullification:** 8+ Concepts made the ultimate impossible to Dodge.")

    if ammy_build_active(fighter) and card.card_id == "sand_split":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(f"{AMMY_SHEUT_EYE} **Improved Sand Split:** restored {fighter.light - before} Light.")

    # A-rank build engines that trigger from page identity / deck diversity.
    if fighter.outfit.outfit_id == "liu_section1_uniform" and card_has_tag(card, "burn") and card.cost >= 4:
        gain_protection(fighter, 1, notes, "Combustion Drill")
    if fighter.weapon.weapon_id == "index_proselyte_blade" and fighter.singleton and len(fighter.unique_cards_used) >= 3 and not fighter.index_prescript_triggered:
        fighter.index_prescript_triggered = True
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(f"📜 **Grace of the Prescript:** three different pages restored {fighter.light - before} Light.")
    if (fighter.weapon.weapon_id == "esther_proxy_blade" or fighter.outfit.outfit_id == "esther_proxy_coat") and fighter.singleton:
        reached = len(fighter.unique_cards_used) // 4
        if reached > fighter.esther_torrent_milestones:
            triggers = reached - fighter.esther_torrent_milestones
            fighter.esther_torrent_milestones = reached
            drawn = draw_cards(fighter, triggers)
            notes.append(f"🌊 **Raging Torrent:** {4 * reached} unique-page milestone drew {drawn} page(s).")

    if fighter.outfit.outfit_id == "yujin_exhausted_coat" and card.cost >= 4:
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(
            f"💡 **Overbreathing:** refunded {fighter.light - before} Light after a {card.cost}-Light page."
        )

    # Luvria also nullifies non-stack combat debuffs (negative clash power and
    # attack penalties). Resolve them immediately so a newly applied debuff cannot
    # leak into the same clash before her immunity gets a chance to act.
    luvrias_nullify_debuffs(fighter, notes)
    luvrias_nullify_debuffs(opponent, notes)
    update_grey_mediocracy_state(fighter, notes)
    return effective


def status_damage_reference_hp(fighter: FighterState) -> int:
    """Normal max-HP reference for Burn/Bleed, independent of inflated raid/reserve HP.

    For ordinary fighters this is their normal rank-scaled maximum HP. Raid bosses keep
    the same S-rank reference instead of multiplying DoT by their encounter HP pool.
    Status damage bypasses ordinary armour and Shield; explicit status resistance and
    Agna's converted True Armour remain valid counters.
    """
    return max(1, int(fighter.base_max_hp or RANK_MAX_HP.get(fighter.rank, 1)))


def decay_status_stack(value: int, divisor: float = STATUS_DECAY_DIVISOR) -> int:
    """Slower diminishing decay: stacks can still build, but never remain forever.

    20→13→8→5→3→2→1→0 with the default 1.5 divisor.
    """
    value = max(0, int(value))
    if value <= 1:
        return 0
    return min(value - 1, max(1, math.floor(value / max(1.01, divisor))))


def apply_pre_clash_bleed(
    fighter: FighterState,
    card: CombatCard,
    mode: str,
    notes: List[str],
) -> None:
    if fighter.bleed <= 0 or not (
        card_has_tag(card, "offence") or card.damage_multiplier >= 0.75
    ):
        return
    if (
        str(fighter.player.get("trait_name", "")) == "T Corp Late Fee"
        and not fighter.dot_guard_used
    ):
        fighter.dot_guard_used = True
        notes.append("⏱️ **Borrowed Moment:** ignored the first Bleed tick.")
        fighter.bleed = decay_status_stack(fighter.bleed)
        return
    tick = max(
        1,
        math.ceil(
            status_damage_reference_hp(fighter)
            * BLEED_RANK_HP_PER_STACK
            * fighter.bleed
            * fighter.bleed_tick_multiplier
            * bleed_received_multiplier(fighter)
        ),
    )
    actual = inflict_fighter_damage(
        fighter,
        tick,
        mode,
        notes,
        "Bleed",
        bypass_shield=True,
        direct=False,
    )
    if str(fighter.player.get("trait_name", "")) == "L Corp Survivor":
        fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.05)
        notes.append("🚨 **Containment Habit:** surviving Bleed stored +5% Block next clash.")
    notes.append(
        f"🩸 **Bleed {fighter.bleed}** dealt {actual:,} damage to {fighter.member.display_name}."
    )
    fighter.bleed = decay_status_stack(fighter.bleed)


def apply_burn_tick(fighter: FighterState, mode: str, notes: List[str]) -> None:
    if fighter.burn <= 0:
        return
    if granhier_full_build(fighter):
        notes.append(f"🐉 **Dragon Furnace:** {fighter.burn} Burn is harmless fuel and does not decay.")
        return
    if (
        str(fighter.player.get("trait_name", "")) == "T Corp Late Fee"
        and not fighter.dot_guard_used
    ):
        fighter.dot_guard_used = True
        notes.append("⏱️ **Borrowed Moment:** ignored the first Burn tick.")
        fighter.burn = decay_status_stack(fighter.burn)
        return
    tick = max(
        1,
        math.ceil(
            status_damage_reference_hp(fighter)
            * BURN_RANK_HP_PER_STACK
            * fighter.burn
            * fighter.burn_tick_multiplier
            * burn_received_multiplier(fighter)
        ),
    )
    actual = inflict_fighter_damage(
        fighter,
        tick,
        mode,
        notes,
        "Burn",
        bypass_shield=True,
        direct=False,
    )
    if str(fighter.player.get("trait_name", "")) == "L Corp Survivor":
        fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.05)
        notes.append("🚨 **Containment Habit:** surviving Burn stored +5% Block next clash.")
    notes.append(
        f"🔥 **Burn {fighter.burn}** dealt {actual:,} damage to {fighter.member.display_name}."
    )
    fighter.burn = decay_status_stack(fighter.burn)
    if fighter.outfit.outfit_id == "wokou_sonae_admiral" and fighter.burn > 0:
        fighter.burn = max(0, fighter.burn - 1)


def apply_on_clash_win(
    fighter: FighterState,
    opponent: FighterState,
    card: CombatCard,
    mode: str,
    notes: List[str],
) -> None:
    if fighter.weapon.weapon_id == "martina_cane_spear" and fighter.last_card_id in CARDS_BY_ID and card_has_tag(CARDS_BY_ID[fighter.last_card_id], "charge"):
        gain_charge(fighter, 1, notes, "Heavy-hearted Forte")
    if agna_build_active(fighter) and card.card_id in AGNA_HANA_CARD_IDS:
        gain_hexagrams(fighter, 1, notes, "Won clash with improved Hana page")
        if card_has_tag(agna_improved_card(card), "block"):
            fighter.agna_thorns = min(AGNA_MAX_THORNS, fighter.agna_thorns + 1)
    if card.card_id == "prepared_mind":
        fighter.next_block_bonus = min(0.40, fighter.next_block_bonus + 0.15)
        notes.append("🧠 **Prepared Mind:** +15% block next clash.")
        if fighter.hp <= fighter.max_hp * 0.50:
            gain_protection(fighter, 1, notes, "Prepared Mind")
    elif card.card_id == "preparation":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(f"💡 **Preparation:** restored {fighter.light - before} Light.")
    elif card.card_id in {"light_attack", "evade"}:
        before = fighter.light
        was_low = fighter.light <= max(1, fighter.max_light // 2)
        fighter.light = min(fighter.max_light, fighter.light + 1)
        if fighter.light > before:
            notes.append(f"💡 **{card.passive_name}:** restored 1 Light.")
        if card.card_id == "light_attack" and was_low:
            fighter.next_clash_bonus = min(4, fighter.next_clash_bonus + 1)
            notes.append("⚡ **Efficient Motion:** low Light granted +1 clash next clash.")
    elif card.card_id == "youre_too_slow":
        fighter.next_damage_bonus = min(1.5, fighter.next_damage_bonus + 0.20)
        notes.append("💨 **Outpaced:** next attack gains 20% damage.")
    elif card.card_id == "law_and_order":
        true_damage = max(1, math.ceil(opponent.max_hp * 0.02))
        actual = inflict_fighter_damage(
            opponent,
            true_damage,
            mode,
            notes,
            "Law and Order",
            bypass_shield=True,
        )
        notes.append(f"⚖️ **Law and Order:** dealt {actual:,} true damage.")
    elif card.card_id == "your_shield":
        gain_shield(
            fighter,
            max(1, math.ceil(fighter.max_hp * 0.04)),
            notes,
            "Your Shield",
        )
        true_damage = max(1, math.ceil(opponent.max_hp * 0.01))
        actual = inflict_fighter_damage(
            opponent,
            true_damage,
            mode,
            notes,
            "Your Shield counter",
            bypass_shield=True,
        )
        notes.append(f"🛡️ **Your Shield:** countered for {actual:,} true damage.")
    elif card.card_id == "refine":
        fighter.next_damage_bonus += 0.15
        notes.append("🗡️ **Refine:** next attack gains 15% damage.")
    elif card.card_id == "feather_shield":
        apply_status(fighter, opponent, "burn", 2, notes, "🔥 **Feather Shield:**")
        gain_shield(
            fighter,
            max(1, math.ceil(fighter.max_hp * 0.02)),
            notes,
            "Feather Shield",
        )
    elif card.card_id == "flash_of_sunup":
        opponent.next_clash_bonus -= 2
        notes.append("🌅 **Flash of Sunup:** enemy loses 2 clash power next clash.")
    elif card.card_id == "binding_chains" and fighter.singleton:
        opponent.next_clash_bonus -= 2
        notes.append("⛓️ **Binding Chains:** clash win reduced the opponent's next clash by 2.")
    elif card.card_id == "collision":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(f"⚔️ **Collision:** restored {fighter.light - before} Light.")
    elif card.card_id == "transpierce":
        true_damage = max(1, math.ceil(opponent.max_hp * 0.03))
        actual = inflict_fighter_damage(
            opponent,
            true_damage,
            mode,
            notes,
            "Transpierce",
            bypass_shield=True,
        )
        notes.append(f"📍 **Transpierce:** dealt {actual:,} true damage.")
    elif card.card_id == "sturdy_defence":
        drawn = draw_cards(fighter, 1)
        notes.append(f"🛡️ **Mountain Guard:** drew {drawn} page.")
    elif card.card_id == "a_critical_moment":
        apply_status(fighter, opponent, "bleed", 4, notes, "🩸 **A Critical Moment:**")
    elif card.card_id == "slay":
        fighter.next_clash_bonus += 1
        notes.append("⚔️ **Slay:** +1 clash power next clash.")
    elif card.card_id == "moulinet":
        improved = ammy_build_active(fighter)
        apply_status(fighter, opponent, "fragile", 3 if improved else 2, notes, "🌀 **Moulinet:**")
        fighter.next_clash_bonus += 2 if improved else 1
    elif card.card_id == "yield_my_flesh":
        pass
    elif card.card_id == "sand_split":
        if ammy_build_active(fighter):
            gain_protection(fighter, 2, notes, "Improved Sand Split")
            gain_shield(fighter, max(1, math.ceil(fighter.max_hp * 0.06)), notes, "Improved Haboob Guard")
        elif fighter.protection > 0:
            gain_shield(fighter, max(1, math.ceil(fighter.max_hp * 0.03)), notes, "Haboob Guard")
        else:
            gain_protection(fighter, 1, notes, "Sand Split")
    elif card.card_id == "jamadhar":
        improved = ammy_build_active(fighter)
        fighter.next_damage_bonus += 0.35 if improved else 0.25
        fighter.next_clash_bonus += 3 if improved else 2
        if improved:
            gain_shield(fighter, max(1, math.ceil(fighter.max_hp * 0.05)), notes, "Improved Jamadhar")
        notes.append(f"🗡️ **Perfect Deflection:** next attack +{35 if improved else 25}% damage and +{3 if improved else 2} clash.")
    elif card.card_id == "prod_the_weakness":
        apply_status(fighter, opponent, "fragile", 2, notes, "🦉 **Prod the Weakness:**")
        opponent.next_clash_bonus -= 2
    elif card.card_id == "the_udjat":
        gain_protection(fighter, 1, notes, "The Udjat")
    elif card.card_id == "forward_march":
        fighter.next_clash_bonus = min(5, fighter.next_clash_bonus + 1)
        notes.append("☯️ **Forward March:** +1 clash next clash.")
    elif card.card_id == "serpentine_barrier":
        gain_shield(fighter, max(1, math.ceil(fighter.max_hp * 0.04)), notes, "Serpentine Barrier")
    elif card.card_id == "serpent_sword_technique":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        gain_protection(fighter, 1, notes, "Serpent Sword Technique")
        notes.append(f"🟣 **Serpent Sword Technique:** restored {fighter.light-before} Light on clash win.")
    elif card.card_id == "degraded_shockwave":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        if fighter.light > before:
            notes.append("🧚 **Shockwave:** restored 1 Light on clash win.")
    elif card.card_id == "chi_wen":
        gain_shield(fighter, max(1, math.ceil(fighter.max_hp * 0.04)), notes, "Chī Wěn")
    elif card.card_id == "pu_lao":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        if opponent.burn > 0:
            opponent.next_clash_bonus -= 2
        notes.append(f"🐉 **Pú Láo:** restored {fighter.light-before} Light" + (" and suppressed 2 enemy clash." if opponent.burn > 0 else "."))
    if fighter.outfit.outfit_id == "bayard_office_coat" and fighter.fragile > 0:
        fighter.fragile = max(0, fighter.fragile - 1)
        gain_protection(fighter, 1, notes, "Readied Position")
    if fighter.outfit.outfit_id == "miris_liu_uniform" and card_has_tag(card, "burn"):
        fighter.miris_burn_wins += 1
        apply_status(fighter, opponent, "burn", 1, notes, "🔥 **Fervent Command:**")
        if fighter.miris_burn_wins % 2 == 0:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 1)
            notes.append(f"💡 **Fervent Command:** restored {fighter.light - before} Light.")
    if fighter.outfit.outfit_id == "wokou_sonae_admiral":
        fighter.temporary_damage_bonus += 0.25
        fighter.next_clash_bonus += 1
        if card_has_tag(card, "ranged"):
            gain_shield(
                fighter,
                max(1, math.ceil(fighter.max_hp * 0.03)),
                notes,
                "Abyssal Vanguard",
            )
        notes.append("🌊 **Abyssal Vanguard:** clash victory grants +25% damage to this hit and +1 clash power next clash; ranged wins reinforce the hull.")


def apply_on_clash_loss(fighter: FighterState, notes: List[str]) -> None:
    if fighter.last_card_id == "energy_shield":
        gain_charge(fighter, 1, notes, "Energy Shield — Clash Loss")
    if fighter.weapon.weapon_id == "rudolph_reindeer_blade" and fighter.charge >= 11:
        fighter.next_damage_bonus += 0.10
        notes.append("🦌 **Reindeer Treatment:** lost clash stored +10% next-hit damage.")
    if fighter.outfit.outfit_id == "rudolph_reindeer_suit" and fighter.charge >= 11:
        fighter.next_clash_bonus = min(5, fighter.next_clash_bonus + 1)
        notes.append("🦌 **Reindeer Procedure:** lost clash stored +1 clash next action.")
    trait = str(fighter.player.get("trait_name", ""))
    if trait == "Chronic Overconfidence":
        fighter.next_clash_bonus = min(2, fighter.next_clash_bonus + 1)
        notes.append("😤 **Second Attempt:** +1 clash power next clash.")
    if trait == "Licensed Floor Inspector":
        fighter.next_block_bonus = min(0.25, fighter.next_block_bonus + 0.05)
        if fighter.actions_taken % 2 == 0:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 1)
            notes.append(f"🧱 **Familiar Landing:** +5% Block next clash and restored {fighter.light-before} Light.")
        else:
            notes.append("🧱 **Familiar Landing:** +5% Block next clash.")
    if fighter.outfit.outfit_id == "gaze_tactical_suit":
        fighter.next_clash_bonus = min(3, fighter.next_clash_bonus + 1)
        notes.append("👁️ **Read the Motion:** +1 clash power next clash.")
    if fighter.outfit.outfit_id == "udjat_desert_mantle":
        gain_protection(fighter, 1, notes, "Haboob")
    if fighter.outfit.outfit_id in {"mirae_insurer_suit", "irina_executive_suit"}:
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(f"💼 **Insurance Benefits:** restored {fighter.light - before} Light.")
    if ammy_build_active(fighter):
        old_spirit = fighter.ammy_sheut_spirit
        fighter.ammy_sheut_spirit = min(AMMY_MAX_SHEUT_SPIRIT, fighter.ammy_sheut_spirit + 1)
        if fighter.ammy_sheut_spirit > old_spirit:
            notes.append(f"{AMMY_SHEUT_EYE} **Sheut Spirit:** clash loss granted 1 stack ({fighter.ammy_sheut_spirit}/{AMMY_MAX_SHEUT_SPIRIT}).")
    if fighter.outfit.outfit_id == "wokou_sonae_admiral":
        applied_backwash = apply_status(fighter, fighter, "burn", 2, notes, "🔥 **Abyssal Backwash:**")
        fighter.abyssal_loss_counter += 1
        if applied_backwash > 0:
            notes.append("🔥 **Abyssal Backwash:** self-inflicted 2 Burn instead of the old catastrophic punishment.")
        elif luvria_build_active(fighter):
            notes.append("🜄 **Abyssal Backwash:** the self-Burn was nullified into Concepts/Shield.")
        if fighter.abyssal_loss_counter % 2 == 0:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 1)
            notes.append(f"⚓ **Damage Control:** two lost clashes restored {fighter.light - before} Light.")
    if fighter.outfit.outfit_id == "tanya_lheure_du_loup":
        fighter.next_clash_bonus = min(4, fighter.next_clash_bonus + 1)
        notes.append("🐺 **Guts:** clash loss granted +1 clash next clash.")
    if fighter.last_card_id == "parry":
        fighter.next_clash_bonus = min(5, fighter.next_clash_bonus + 3)
        notes.append("🟣 **Parry:** stored +3 clash for the counterattack.")
    if fighter.last_card_id == "serpent_sword_technique":
        fighter.temporary_dodge_bonus = min(0.35, fighter.temporary_dodge_bonus + 0.10)
        notes.append("🟣 **Serpent Sword Technique:** clash loss stored +10% Dodge for the next clash.")
    if fighter.last_card_id == "yield_my_flesh":
        if "to_claim_their_bones" not in fighter.hand:
            fighter.hand.append("to_claim_their_bones")
            notes.append("🩸 **Flesh Yielded:** added **To Claim Their Bones** to the hand.")


def apply_on_successful_dodge(fighter: FighterState, opponent: FighterState, notes: List[str]) -> None:
    trait = str(fighter.player.get("trait_name", ""))
    if fighter.last_card_id == "trails_of_blue":
        fighter.blue_vibration = min(6, fighter.blue_vibration + 1)
        notes.append(f"🎼 **Trails of Blue — Dodge:** +1 Vibration → {fighter.blue_vibration}/6.")
    if fighter.last_card_id == "golden_opportunity":
        gain_charge(fighter, 2, notes, "A Golden Opportunity! — dodge")
        fighter.next_damage_bonus += 0.10
        notes.append("🟨 **Golden Opportunity:** successful dodge stored +10% next-hit damage.")
    if fighter.weapon.weapon_id == "lesti_warp_cleaver" and fighter.last_card_id in CARDS_BY_ID and card_has_tag(CARDS_BY_ID[fighter.last_card_id], "charge"):
        gain_charge(fighter, 1, notes, "Lesti Refraction")
    if kaysey_build_active(fighter):
        fighter.kaysey_last_dodge = True
        if not fighter.kaysey_desperate:
            gain = 8 if fighter.last_card_id == "kaysey_solve_minor_crisis" else 6
            fighter.elegance = min(KAYSEY_ELEGANCE_MAX, fighter.elegance + gain)
            notes.append(f"✨ **Crescendo:** successful Evade gained {gain} Elegance → **{fighter.elegance}/{KAYSEY_ELEGANCE_MAX}**.")
        if fighter.last_card_id == "kaysey_solve_minor_crisis":
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 2)
            fighter.next_clash_bonus += 1
            notes.append(f"🤍 **Solve Minor Crisis:** restored {fighter.light-before} Light and stored +1 clash.")
        elif fighter.last_card_id == "kaysey_solve_minor_crisis_desperate":
            low, high = RANK_DAMAGE["S"]
            counter = max(1, round(random.randint(low, high) * 2.15 * fighter.weapon.damage_multiplier))
            actual = inflict_fighter_damage(opponent, counter, "raid" if fighter.raid_boss_key or opponent.raid_boss_key else "battle", notes, "Desperate Counterattack", bypass_shield=False, direct=True)
            notes.append(f"🗡️ **Impossible Step Counter:** dealt **{actual:,}** damage after the successful Evade.")
    if fighter.last_card_id == "inject":
        heal_fighter(fighter, max(1, math.ceil(fighter.max_hp * 0.03)), notes, "Inject", from_card=True)
    if fighter.last_card_id == "parry":
        drawn = draw_cards(fighter, 1)
        notes.append(f"🟣 **Parry:** successful Dodge drew {drawn} page.")
    if fighter.last_card_id == "jin_ni":
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(f"🐉 **Jīn Ní:** successful Dodge refunded {fighter.light-before} Light.")
    if fighter.last_card_id == "overspeed":
        fighter.next_clash_bonus += 3
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        notes.append(f"🐺 **Overspeed:** +3 clash next clash and restored {fighter.light-before} Light.")
    if fighter.last_card_id == "snake_prey":
        fighter.next_clash_bonus += 2
        fighter.next_damage_bonus += 0.20
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 2)
        notes.append(f"🐍 **Snake Prey:** restored {fighter.light-before} Light and primed +2 clash/+20% damage.")
    if hana_build_active(fighter) and current_hana_trigram(fighter) == "Ri":
        drawn = draw_cards(fighter, 1)
        if drawn:
            notes.append("☲ **Ri:** successful Dodge drew 1 page.")
    if fighter.last_card_id == "evade":
        drawn = draw_cards(fighter, 1)
        if drawn:
            notes.append("💨 **Clean Escape:** successful Dodge drew 1 page.")
    if fighter.last_card_id == "crystal_atelier":
        drawn = draw_cards(fighter, 1)
        fighter.next_damage_bonus += 0.20
        notes.append(f"🦋 **Crystal Atelier:** successful Dodge drew {drawn} page and stored +20% damage.")
    if fighter.outfit.outfit_id == "dong_hwan_coat":
        fighter.dong_hwan_pursuit = min(2, fighter.dong_hwan_pursuit + 1)
        fighter.dong_hwan_dodge_counter += 1
        apply_status(fighter, opponent, "bleed", 2, notes, "🩸 **Rupture Footwork:**")
        notes.append(f"🪓 **Scarlet Pursuit:** stored {fighter.dong_hwan_pursuit} Pursuit charge(s).")
        if fighter.dong_hwan_dodge_counter % 2 == 0:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 1)
            if fighter.light > before:
                notes.append("💡 **Rupture Footwork:** two successful Dodges restored 1 Light.")
    if trait == "Selective Cowardice" and fighter.hp <= fighter.max_hp * 0.35:
        fighter.next_damage_bonus += 0.10
        notes.append("🏃 **Tactical Retreat:** successful Dodge stored +10% damage.")
    if trait == "WARP Frequent Flyer":
        fighter.next_damage_bonus += 0.20
        notes.append("🌀 **Spatial Lag:** next attack gains 20% damage.")
    if fighter.outfit.outfit_id == "lesti_warp_suit":
        gain_charge(fighter, 1, notes, "Quick Refraction")
    if fighter.weapon.weapon_id == "w_charge_blade":
        gain_charge(fighter, 1, notes, "WARP Charge Circuit")
    if fighter.outfit.outfit_id == "allen_night_awl_coat":
        fighter.next_damage_bonus += 0.12
        apply_status(fighter, opponent, "fragile", 1, notes, "🦉 **Night Awl Footwork:**")
        notes.append("🦉 **Night Awl Footwork:** next attack also gains +12% damage.")
    if fighter.outfit.outfit_id in {"runner_clothes", "street_acrobat_coat"}:
        before = fighter.light
        fighter.light = min(fighter.max_light, fighter.light + 1)
        if fighter.light > before:
            passive = "Landing Practice" if fighter.outfit.outfit_id == "street_acrobat_coat" else "Keep Moving"
            notes.append(f"🏃 **{passive}:** restored 1 Light.")
        if fighter.outfit.outfit_id == "street_acrobat_coat":
            fighter.next_clash_bonus = min(3, fighter.next_clash_bonus + 1)
            notes.append("🤸 **Landing Practice:** +1 clash power next clash.")


def apply_fairy_status(
    source: FighterState,
    target: FighterState,
    amount: int,
    notes: List[str],
    label: str,
) -> int:
    """Apply Fairy through the same negative-status pipeline used by Luvria."""
    if amount <= 0:
        return 0
    if luvria_build_active(target):
        converted = max(1, int(amount))
        target.devoured_statuses = min(40, target.devoured_statuses + converted)
        target.luvria_devour_counter += converted
        gain_shield(
            target,
            max(1, math.ceil(target.max_hp * luvria_status_shield_percent(target) * converted)),
            notes,
            "Fairy Nullification",
        )
        before = target.light
        if target.weapon.weapon_id == LUVRIA_WEAPON_ID and target.luvria_devour_counter >= 3:
            light_gain, target.luvria_devour_counter = divmod(target.luvria_devour_counter, 3)
            target.light = min(target.max_light, target.light + light_gain)
        notes.append(
            f"🜄 **Fairy Nullification:** converted {converted} Fairy stack(s) into Concepts/Shield "
            f"({target.devoured_statuses}/40 Concepts)."
            + (f" Restored {target.light-before} Light." if target.light > before else "")
        )
        return 0
    if should_negate_status(target, "fairy", notes):
        return 0
    applied = max(1, int(amount))
    if target.raid_boss_key:
        applied = max(1, math.ceil(applied * RAID_BOSS_STATUS_STACK_MULTIPLIER))
    target.fairy = min(12, target.fairy + applied)
    notes.append(f"{label} inflicted **{applied} Fairy** ({target.fairy}).")
    return applied



def apply_on_hit_effects(
    winner: FighterState,
    loser: FighterState,
    card: CombatCard,
    mode: str,
    notes: List[str],
) -> None:
    # V19 ammunition payload. Ranged cards always spent their rounds on use;
    # a successful hit now releases the loaded status payload.
    if card_has_tag(card, "ranged"):
        apply_spent_bullet_payload(winner, loser, notes, multiplier=max(1.0, winner.dance_payload_multiplier))

    # Charge/R Corp hit effects.
    if card.card_id == "rewind":
        heal_fighter(winner, max(1, math.ceil(status_damage_reference_hp(winner) * 0.02)), notes, "Rewind", from_card=True)
    elif card.card_id == "energy_conversion":
        drawn = draw_cards(winner, 1)
        notes.append(f"📖 **Energy Conversion:** drew {drawn} page.")
    elif card.card_id == "ripple":
        loser.next_clash_bonus -= 2
        notes.append("🌊 **Ripple:** target loses 2 clash next action.")
    elif card.card_id == "devastating_thrash":
        apply_status(winner, loser, "fragile", 2, notes, "💥 **Devastating Thrash:**")
    elif card.card_id == "uncanny_strike":
        chunks = max(0, winner.charge_spent_this_action // 2)
        if chunks:
            apply_status(winner, loser, "bleed", chunks, notes, "⚡ **Uncanny Strike:**")
            bonus = max(1, math.ceil(status_damage_reference_hp(loser) * 0.018 * chunks))
            actual = inflict_fighter_damage(loser, bonus, mode, notes, "Uncanny Strike impacts", bypass_shield=True, direct=False)
            notes.append(f"⚡ **Uncanny impacts:** dealt {actual:,} bonus true damage.")
    elif card.card_id == "r_quick_suppression":
        apply_status(winner, loser, "bleed", 3, notes, "🐇 **Quick Suppression:**")
    elif card.card_id == "r_rapid_gashes":
        apply_status(winner, loser, "bleed", 3, notes, "🗡️ **Rapid Gashes:**")
    elif card.card_id == "r_pinpoint_shot":
        apply_status(winner, loser, "bleed", 3 if winner.charge >= 11 else 2, notes, "🎯 **Pinpoint Shot:**")
    elif card.card_id == "r_feral_knives":
        apply_status(winner, loser, "bleed", 7, notes, "🐇 **Feral Knives:**")
        bonus = max(1, math.ceil(status_damage_reference_hp(loser) * 0.08))
        actual = inflict_fighter_damage(loser, bonus, mode, notes, "Feral Knives", bypass_shield=True, direct=False)
        notes.append(f"🐇 **Selected target:** +{actual:,} true damage.")
    elif card.card_id == "r_mind_crush":
        bonus = max(1, math.ceil(status_damage_reference_hp(loser) * 0.10))
        actual = inflict_fighter_damage(loser, bonus, mode, notes, "Mind Crush", bypass_shield=True, direct=False)
        loser.next_clash_bonus -= 2
        notes.append(f"🧠 **Mind Crush:** dealt {actual:,} true damage and -2 clash next action.")
    elif card.card_id == "r_ground_crash":
        apply_status(winner, loser, "fragile", 3, notes, "🦏 **Ground Crash:**")
    elif card.card_id == "r_disposal":
        marked = winner.nikolai_marked_target_id == getattr(loser.member, "id", None)
        if marked:
            bonus = max(1, math.ceil(status_damage_reference_hp(loser) * 0.10))
            actual = inflict_fighter_damage(loser, bonus, mode, notes, "Finishing Touch", bypass_shield=True, direct=False)
            notes.append(f"🎖️ **Finishing Touch:** marked target suffered {actual:,} true damage.")
    if winner.weapon.weapon_id == NIKOLAI_WEAPON_ID and winner.nikolai_marked_target_id is None:
        target_id = getattr(loser.member, "id", None)
        if winner.nikolai_mark_progress_target_id != target_id:
            winner.nikolai_mark_progress_target_id = target_id
            winner.nikolai_mark_hits = 0
        winner.nikolai_mark_hits += 1
        if winner.nikolai_mark_hits >= 3:
            winner.nikolai_marked_target_id = target_id
            loser.nikolai_finishing_touch_mark = True
            notes.append("🎖️ **Finishing Touch:** third landed attack marked the target; ALL direct page damage from any attacker is amplified by 25% against it for this battle.")
        else:
            notes.append(f"🎖️ **Finishing Touch:** mark progress {winner.nikolai_mark_hits}/3 on this target.")

    if card.card_id == AMAMIYA_YOU_DIE_CARD_ID:
        lethal = max(loser.max_hp * 3, loser.hp + loser.max_hp)
        actual = inflict_fighter_damage(loser, lethal, mode, notes, "You Die", bypass_shield=True, direct=False)
        notes.append(f"🦊 **You Die.** The training event dealt {actual:,} unavoidable damage.")

    # Kaysey identity status/elegance engine.
    if kaysey_build_active(winner):
        gain = 6
        if card.card_id in {"kaysey_captured_moment", "kaysey_cut_off", "kaysey_day_x", "kaysey_mook_workshop"}:
            gain += 2
        if not winner.kaysey_desperate:
            winner.elegance = min(KAYSEY_ELEGANCE_MAX, winner.elegance + gain)
            notes.append(f"✨ **Elegance:** successful hit gained {gain} Elegance → **{winner.elegance}/{KAYSEY_ELEGANCE_MAX}**.")
        light_refund = 0
        if card.card_id in {"kaysey_take_oath", "kaysey_captured_moment", "kaysey_mook_workshop", "kaysey_cut_off", "kaysey_take_oath_desperate", "kaysey_captured_moment_desperate", "kaysey_mook_workshop_desperate", "kaysey_cut_off_desperate"}:
            light_refund = 1
        elif card.card_id in {"kaysey_day_x", "kaysey_day_x_desperate", "kaysey_envy", "kaysey_godflame"}:
            light_refund = 2
        if light_refund:
            before = winner.light
            winner.light = min(winner.max_light, winner.light + light_refund)
            if winner.light > before:
                notes.append(f"🤍 **Crescendo economy:** restored {winner.light-before} Light.")
    if card.card_id == "kaysey_take_oath":
        apply_status(winner, loser, "bleed", 4, notes, "🤍 **Take Oath:**")
        apply_status(winner, loser, "fragile", 1, notes, "🤍 **Take Oath:**")
    elif card.card_id == "kaysey_captured_moment":
        apply_status(winner, loser, "bleed", 2, notes, "📸 **Captured Moment:**")
        apply_status(winner, loser, "fragile", 2, notes, "📸 **Captured Moment:**")
    elif card.card_id == "kaysey_mook_workshop":
        apply_status(winner, loser, "bleed", 3, notes, "⚔️ **Mook Workshop:**")
        apply_status(winner, loser, "fragile", 1, notes, "⚔️ **Mook Workshop:**")
    elif card.card_id == "kaysey_cut_off":
        apply_status(winner, loser, "bleed", 4, notes, "✂️ **Cut Off:**")
        apply_status(winner, loser, "fragile", 1, notes, "✂️ **Cut Off:**")
        loser.next_clash_bonus -= 1
    elif card.card_id == "kaysey_day_x":
        apply_status(winner, loser, "burn", 3, notes, "🗓️ **Day X:**")
        apply_status(winner, loser, "bleed", 3, notes, "🗓️ **Day X:**")
        apply_status(winner, loser, "fragile", 2, notes, "🗓️ **Day X:**")
    elif card.card_id == "kaysey_take_oath_desperate":
        apply_status(winner, loser, "bleed", 8, notes, "🩸 **Desperate Oath:**")
        apply_status(winner, loser, "fragile", 1, notes, "🩸 **Desperate Oath:**")
    elif card.card_id == "kaysey_captured_moment_desperate":
        apply_status(winner, loser, "bleed", 4, notes, "📸 **Desperate Moment:**")
        apply_status(winner, loser, "fragile", 3, notes, "📸 **Desperate Moment:**")
    elif card.card_id == "kaysey_mook_workshop_desperate":
        apply_status(winner, loser, "bleed", 3, notes, "⚔️ **Relentless Mook:**")
        apply_status(winner, loser, "fragile", 2, notes, "⚔️ **Relentless Mook:**")
        # Up to three total strikes: main hit + up to two 50% repeats.
        repeats = 0
        while repeats < 2 and random.random() < 0.50 and loser.hp > 0:
            repeats += 1
            low, high = RANK_DAMAGE["S"]
            extra = max(1, round(random.randint(low, high) * 0.85 * winner.weapon.damage_multiplier))
            actual = inflict_fighter_damage(loser, extra, mode, notes, "Mook Workshop repeat", direct=True)
            apply_status(winner, loser, "bleed", 2, notes, "⚔️ **Mook Repeat:**")
            apply_status(winner, loser, "fragile", 1, notes, "⚔️ **Mook Repeat:**")
            notes.append(f"⚔️ **Mook Workshop repeat {repeats}:** dealt {actual:,} extra damage in the same action; Desperation was not consumed again.")
    elif card.card_id == "kaysey_cut_off_desperate":
        apply_status(winner, loser, "bleed", 5, notes, "✂️ **Desperate Cut Off:**")
        apply_status(winner, loser, "fragile", 2, notes, "✂️ **Desperate Cut Off:**")
        loser.next_clash_bonus -= 2
    elif card.card_id == "kaysey_envy":
        apply_status(winner, loser, "fairy", 3, notes, "💚 **Envy:**")
        apply_status(winner, loser, "bleed", 5, notes, "💚 **Envy:**")
        apply_status(winner, loser, "fragile", 3, notes, "💚 **Envy:**")
    elif card.card_id == "kaysey_godflame":
        apply_status(winner, loser, "burn", 6, notes, "🔥 **Godflame:**")
        # 8% normal target HP, but raid targets use a rank-reference cap.
        proportional = math.ceil(loser.max_hp * 0.08)
        capped = math.ceil(status_damage_reference_hp(loser) * 0.35) if loser.raid_boss_key else proportional
        actual = inflict_fighter_damage(loser, min(proportional, capped), mode, notes, "Godflame", bypass_shield=True, direct=False)
        sig = loser.weapon.unique_card_id
        if sig:
            loser.card_cooldowns[sig] = max(loser.card_cooldowns.get(sig, 0), 2)
        notes.append(f"🔥 **Godflame:** burned through Shield for {actual:,} proportional damage" + (f" and locked **{CARDS_BY_ID[sig].name}** for 2 actions." if sig in CARDS_BY_ID else "."))
    elif card.card_id == "kaysey_day_x_desperate":
        for status, amount in (("burn",5),("bleed",5),("fragile",2),("fairy",3)):
            apply_status(winner, loser, status, amount, notes, "🩸 **Desperate Day X:**")
    elif card.card_id == "kaysey_i_will_succeed":
        apply_status(winner, loser, "fragile", 2, notes, "🕰️ **I Will Succeed:**")

    # Distorted Kaysey is a status-heavy memory boss.
    if card.card_id == "kaysey_memory_locket":
        apply_status(winner, loser, "fairy", 3, notes, "🕰️ **Memory Locket:**"); loser.next_clash_bonus -= 2
    elif card.card_id == "kaysey_postpunk_memory":
        for status, amount in (("burn",4),("bleed",4),("fragile",2)):
            apply_status(winner, loser, status, amount, notes, "📼 **Postpunk Memory:**")
    elif card.card_id == "kaysey_static_recollection":
        loser.light = max(0, loser.light - 2); apply_status(winner, loser, "fragile", 2, notes, "📺 **Static Recollection:**")
    elif card.card_id == "kaysey_false_refrain":
        apply_status(winner, loser, "bleed", 4, notes, "🎵 **False Refrain:**"); apply_status(winner, loser, "fairy", 3, notes, "🎵 **False Refrain:**")
        winner.next_damage_bonus += 0.20
    elif card.card_id == "kaysey_memory_feedback":
        apply_status(winner, loser, "burn", 4, notes, "🔊 **Memory Feedback:**"); gain_protection(winner, 1, notes, "Memory Feedback")
    elif card.card_id == "kaysey_memory_collapse":
        for status, amount in (("burn",5),("bleed",5),("fragile",3)):
            apply_status(winner, loser, status, amount, notes, "🕳️ **Memory Collapse:**")

    # V18 Silver Chain / Azure Dragon identity effects.
    if card_has_tag(card, "rita_improved"):
        if card.card_id in RITA_JIKAN_CARD_IDS:
            apply_status(winner, loser, "bleed", 5, notes, "⛓️ **Silver Chain Rusted Chain:**")
        elif card.card_id in RITA_THUMB_CARD_IDS:
            apply_status(winner, loser, "bleed", 3, notes, "🔫 **Silver Chain Thumb:**")

    if card.card_id == RITA_UP_ID:
        apply_status(winner, loser, "bleed", 4, notes, "⛓️ **Up...:**")
        loser.dice_locked_turns = max(loser.dice_locked_turns, 1)
        winner.rita_and_over_pending = True
        winner.rita_grabbed_target_id = getattr(loser.member, "id", None)
        notes.append(f"⛓️ **Up...:** fully restrained {loser.member.display_name}'s next action and prepared And Over!.")
    elif card.card_id == RITA_AND_OVER_ID:
        apply_status(winner, loser, "bleed", 6, notes, "⛓️ **And Over!:**")
        apply_status(winner, loser, "fragile", 2, notes, "⛓️ **And Over!:**")
    elif card.card_id == RITA_RUSH_FORWARD_ID:
        transferred = min(RITA_SELF_BLEED_CAP, winner.bleed)
        if transferred > 0:
            winner.bleed = 0
            before = loser.bleed
            # Rush Forward is allowed to exceed the ordinary 20-stack Bleed cap because
            # its identity is explicitly "transfer all carried Bleed". Later normal
            # applications never reduce an already-overcap value.
            loser.bleed = min(RITA_SELF_BLEED_CAP, loser.bleed + transferred)
            notes.append(f"🏃 **Rush Forward:** transferred all {transferred} carried Bleed ({before}→{loser.bleed}) and cleared Rita's self-Bleed.")
    elif card.card_id == GRANHIER_DRAZKHLOR_ID:
        apply_status(winner, loser, "burn", 5, notes, "🐉 **Drazk'hlor:**")
    elif card.card_id == GRANHIER_AZURE_FLAME_ID:
        if winner.granhier_enraged_azure:
            true_pct = 0.30
            winner.granhier_enraged_azure = False
            label = "River's Death — Azure Flame"
        else:
            true_pct = min(0.08, 0.03 + winner.azure_flame * 0.0017)
            label = "Azure Flame"
        true_damage = max(1, math.ceil(loser.max_hp * true_pct))
        actual_true = inflict_fighter_damage(loser, true_damage, mode, notes, label, bypass_shield=True, direct=False)
        apply_status(winner, loser, "burn", 4, notes, "🔵 **Azure Flame:**")
        notes.append(f"🔵 **{label}:** burned away {actual_true:,} HP ({true_pct:.0%} target max HP).")

    if card.card_id == "roland_gnaw":
        apply_status(winner, loser, "bleed", 3, notes, "🌫️ **Gnaw:**")
        loser.next_clash_bonus -= 1
    elif card.card_id == "roland_shredding_flesh":
        apply_status(winner, loser, "bleed", 2, notes, "🌫️ **Shredding Flesh:**")
        apply_status(winner, loser, "fragile", 2, notes, "🌫️ **Shredding Flesh:**")
    elif card.card_id == ROLAND_THORNY_TENTACLE_ID:
        apply_status(winner, loser, "bleed", 2, notes, "🌫️ **Thorny Tentacle:**")
        apply_status(winner, loser, "fragile", 2, notes, "🌫️ **Thorny Tentacle:**")
    elif card.card_id in {"roland_cooperation", "roland_black_waltz"}:
        apply_status(winner, loser, "bleed", 2 if card.card_id == "roland_cooperation" else 3, notes, "🖤🤍 **Soul Waltz:**")
    elif card.card_id == "roland_white_waltz":
        loser.next_clash_bonus -= 2
    elif card.card_id == "roland_memory_gaze":
        apply_status(winner, loser, "fragile", 2, notes, "👁️ **Gaze:**")
    elif card.card_id == "roland_memory_curiosity":
        loser.light = max(0, loser.light - 2)
        notes.append("❓ **Curiosity:** drained 2 Light.")
    elif card.card_id == "roland_memory_kiss":
        loser.dice_locked_turns = max(loser.dice_locked_turns, 1)
        notes.append(f"💋 **Kiss:** {loser.member.display_name}'s next action is restrained.")
    elif card.card_id == ROLAND_FURIOSO_MASS_ID:
        apply_status(winner, loser, "bleed", 4, notes, "🎼 **Gone Angels:**")
        apply_status(winner, loser, "fragile", 2, notes, "🎼 **Gone Angels:**")
    elif card.card_id == ROLAND_SCREAM_ID:
        apply_status(winner, loser, "fragile", 2, notes, "📣 **Scream:**")
        loser.next_clash_bonus -= 2

    # V16 identity effects. Agna's improved Hana pages collectively cover every major
    # negative-status family used by this combat engine.
    if agna_build_active(winner) and card.card_id in AGNA_HANA_CARD_IDS:
        mapping = {
            "forward_march": ("burn", 2),
            "confrontation": ("bleed", 3),
            "celestial_spear": ("fragile", 2),
            "augury_kick": ("burn", 3),
            "divinatory_impact": ("bleed", 2),
        }
        if card.card_id == "double_edged_rencounter":
            apply_fairy_status(winner, loser, 2, notes, "🧚 **Hexagram Rencounter:**")
        elif card.card_id in mapping:
            status_name, stacks = mapping[card.card_id]
            apply_status(winner, loser, status_name, stacks, notes, f"{AGNA_HEXAGRAM_ICON} **Hexagram Technique:**")

    if card.card_id == AGNA_HOLLOW_POINT_ID:
        apply_status(winner, loser, "burn", 5, notes, "🔺 **Hollow Point:**")
        apply_status(winner, loser, "bleed", 5, notes, "🔺 **Hollow Point:**")
        apply_status(winner, loser, "fragile", 4, notes, "🔺 **Hollow Point:**")
        apply_fairy_status(winner, loser, 4, notes, "🔺 **Hollow Point:**")
        loser.next_clash_bonus -= 3
        true_damage = max(1, math.ceil(loser.max_hp * 0.05))
        if loser.raid_boss_key:
            true_damage = min(true_damage, max(1, math.ceil(status_damage_reference_hp(loser) * 0.20)))
        actual_true = inflict_fighter_damage(loser, true_damage, mode, notes, "Hollow Point", bypass_shield=True, direct=False)
        notes.append(f"🔺 **Hollow Point:** inflicted heavy status pressure and dealt {actual_true:,} bonus true damage.")
    elif card.card_id == "zena_thin_line":
        apply_status(winner, loser, "fragile", 2, notes, "⚖️ **Thin Line:**")
        apply_fairy_status(winner, loser, 2, notes, "⚖️ **Thin Line:**")
    elif card.card_id == "zena_line":
        apply_fairy_status(winner, loser, 3, notes, "⚖️ **Line:**")
        loser.next_clash_bonus -= 2
    elif card.card_id == "zena_thick_line":
        apply_fairy_status(winner, loser, 4, notes, "⚖️ **Thick Line:**")
        apply_status(winner, loser, "fragile", 2, notes, "⚖️ **Thick Line:**")
    elif card.card_id == "zena_bird_cage":
        apply_fairy_status(winner, loser, 3, notes, "🕊️ **Bird Cage:**")
        before = loser.light
        loser.light = max(0, loser.light - 2)
        notes.append(f"🕊️ **Bird Cage:** drained {before-loser.light} Light and inflicted 3 Fairy.")
    elif card.card_id == "zena_shockwave":
        apply_fairy_status(winner, loser, 4, notes, "⚖️ **Shockwave:**")
        apply_status(winner, loser, "fragile", 3, notes, "⚖️ **Shockwave:**")
    elif card.card_id == "baral_consume":
        apply_status(winner, loser, "bleed", 3, notes, "🩸 **Consume:**")
        heal_fighter(winner, max(1, math.ceil(winner.max_hp * 0.015)), notes, "Consume", from_card=True)
        loser.protection = max(0, loser.protection - 1)
        loser.shield = max(0, round(loser.shield * 0.70))
    elif card.card_id == "baral_trail":
        apply_status(winner, loser, "fragile", 2, notes, "🟢 **Trail:**")
    elif card.card_id == "baral_serum_r":
        apply_status(winner, loser, "bleed", 4, notes, "🟠 **Serum R:**")
    elif card.card_id == "baral_serum_w":
        apply_status(winner, loser, "fragile", 3, notes, "🔵 **Serum W:**")
        true_damage = max(1, math.ceil(loser.max_hp * 0.04))
        inflict_fighter_damage(loser, true_damage, mode, notes, "Serum W", bypass_shield=True, direct=False)
    elif card.card_id == "baral_trisereum_cocktail":
        apply_status(winner, loser, "burn", 4, notes, "🧪 **Trisereum Cocktail:**")
        apply_status(winner, loser, "bleed", 5, notes, "🧪 **Trisereum Cocktail:**")
        apply_status(winner, loser, "fragile", 3, notes, "🧪 **Trisereum Cocktail:**")

    # V14: these effects were accidentally living in apply_card_on_use() in V13,
    # where `winner`/`loser` did not even exist. Keeping hit effects here makes the
    # phase model explicit and prevents runtime NameErrors.
    if card.card_id == "resonate":
        if loser.fragile < 2:
            apply_status(winner, loser, "fragile", 2, notes, "🎵 **Resonance:**")
    elif card.card_id in {"upstanding_slash", "spear"}:
        drawn = draw_cards(winner, 1)
        before = winner.light
        winner.light = min(winner.max_light, winner.light + 1)
        notes.append(f"🔴 **{card.name}:** drew {drawn} page and restored {winner.light-before} Light.")
    elif card.card_id == "level_slash":
        already_bleeding = loser.bleed > 0
        apply_status(winner, loser, "bleed", 4, notes, "🩸 **Level Slash:**")
        before = winner.light
        winner.light = min(winner.max_light, winner.light + 2)
        if already_bleeding:
            draw_cards(winner, 1)
        notes.append(f"💡 **Level Slash:** restored {winner.light-before} Light" + (" and drew 1 page." if already_bleeding else "."))
    elif card.card_id == "onrush" and loser.hp <= loser.max_hp * 0.25:
        before = winner.light
        winner.light = min(winner.max_light, winner.light + 2)
        draw_cards(winner, 1)
        notes.append(f"🔴 **Onrush:** execution momentum restored {winner.light-before} Light and drew 1 page.")
    elif card.card_id == "great_split_vertical_red_mist":
        apply_status(winner, loser, "bleed", 5, notes, "🩸 **Great Split: Vertical:**")
        true_damage = max(1, math.ceil(loser.max_hp * 0.03))
        actual_true = inflict_fighter_damage(loser, true_damage, mode, notes, "Vertical Split", bypass_shield=True, direct=False)
        notes.append(f"🔴 **Vertical Split:** dealt {actual_true:,} true damage (3% max HP).")
    elif card.card_id == "great_split_horizontal":
        apply_status(winner, loser, "bleed", 7, notes, "🩸 **Great Split: Horizontal:**")
        true_damage = max(1, math.ceil(loser.max_hp * 0.05))
        actual_true = inflict_fighter_damage(loser, true_damage, mode, notes, "Horizontal Split", bypass_shield=True, direct=False)
        notes.append(f"🔴 **Horizontal Split:** dealt {actual_true:,} true damage (5% max HP).")
    elif card.card_id == "identify_weakpoint":
        apply_status(winner, loser, "fragile", 2, notes, "🔍 **Identify Weakpoint:**")
    elif card.card_id == "great_serpent_impact":
        apply_status(winner, loser, "fragile", 3, notes, "🐍 **Great Serpent Impact:**")
        loser.next_clash_bonus -= 2
    elif card.card_id == "strike_down":
        winner.next_damage_bonus += 0.15
        notes.append("🟣 **Strike Down:** stored +15% damage for the next attack.")
    elif card.card_id == "venomous_fangs":
        apply_status(winner, loser, "bleed", 5, notes, "🐍 **Venomous Fangs:**")
    elif card.card_id == "laceration":
        heavy = loser.bleed >= 8
        apply_status(winner, loser, "bleed", 6, notes, "🩸 **Laceration:**")
        if heavy:
            before = winner.light
            winner.light = min(winner.max_light, winner.light + 2)
            notes.append(f"🟣 **Laceration:** restored {winner.light-before} Light against heavy Bleed.")
    elif card.card_id == "mirage_storm":
        apply_status(winner, loser, "bleed", 6, notes, "🟣 **Mirage Storm:**")
        apply_status(winner, loser, "fragile", 4, notes, "🟣 **Mirage Storm:**")
    elif card.card_id == "degraded_fairy":
        apply_fairy_status(winner, loser, 3, notes, "🧚 **Degraded Fairy:**")
    elif card.card_id == "degraded_pillar":
        apply_fairy_status(winner, loser, 5, notes, "🧚 **Degraded Pillar:**")
        true_damage = max(1, math.ceil(loser.max_hp * 0.03))
        actual_true = inflict_fighter_damage(loser, true_damage, mode, notes, "Degraded Pillar", bypass_shield=True, direct=False)
        notes.append(f"🧚 **Pillar:** dealt {actual_true:,} true damage (3% max HP).")
    elif card.card_id == "degraded_shockwave":
        apply_fairy_status(winner, loser, 2, notes, "🧚 **Degraded Shockwave:**")
    elif card.card_id == "degraded_chain":
        before = loser.light
        loser.light = max(0, loser.light - 1)
        loser.next_clash_bonus -= 2
        own_before = winner.light
        winner.light = min(winner.max_light, winner.light + 1)
        notes.append(f"⛓️ **Degraded Chain:** drained {before-loser.light} enemy Light, restored {winner.light-own_before} Light, and suppressed the next clash.")
    elif card.card_id == "degradation_lock":
        before = loser.light
        loser.light = max(0, loser.light - 2)
        notes.append(f"🔒 **Lock:** drained {before-loser.light} Light.")
    elif card.card_id == "baleful_brand":
        apply_status(winner, loser, "fragile", 3, notes, "📜 **Baleful Brand:**")
        apply_status(winner, loser, "bleed", 3, notes, "📜 **Baleful Brand:**")
    elif card.card_id == "distorted_blade":
        apply_status(winner, loser, "fragile", 4, notes, "🜲 **Distorted Blade:**")
        apply_status(winner, loser, "bleed", 4, notes, "🜲 **Distorted Blade:**")
        winner.light = winner.max_light
        notes.append("💡 **Distorted Blade:** restored all Light.")
    elif card.card_id in {"fiery_dragon_slash", "tao_tie", "chi_wen", "jin_ni", "ya_zi", "pu_lao", "bi_an", "raging_storm_love"}:
        burn_values = {"fiery_dragon_slash":5,"tao_tie":6,"chi_wen":4,"jin_ni":5,"ya_zi":7,"pu_lao":3,"bi_an":6,"raging_storm_love":10}
        amount = burn_values[card.card_id] + (2 if winner.xiao_ego and winner.outfit.outfit_id == "xiao_iron_lotus_ego" else 0)
        apply_status(winner, loser, "burn", amount, notes, "🐉 **Dragon Flame:**")
        if card.card_id == "tao_tie":
            heal_fighter(winner, max(1, math.ceil(winner.max_hp * 0.04)), notes, "Tāo Tiè", from_card=True)
            if loser.burn >= 8:
                before = winner.light
                winner.light = min(winner.max_light, winner.light + 2)
                notes.append(f"🐉 **Tāo Tiè:** restored {winner.light-before} Light against 8+ Burn.")
        if card.card_id == "bi_an":
            apply_status(winner, loser, "fragile", 2, notes, "⚖️ **Bì Àn:**")
    elif card.card_id == "celestial_spear":
        apply_status(winner, loser, "fragile", 2, notes, "☯️ **Celestial Spear:**")
    elif card.card_id == "augury_kick":
        loser.next_clash_bonus -= 2
        if loser.fragile:
            draw_cards(winner, 1)
    elif card.card_id == "sanguine_nails":
        apply_status(winner, loser, "bleed", 2, notes, "🩸 **Sanguine Nails:**")
        heal_fighter(winner, max(1, math.ceil(winner.max_hp * 0.05)), notes, "Sanguine Nails", from_card=True)
    elif card.card_id == "bloodspreading":
        apply_status(winner, loser, "bleed", 5, notes, "🌑 **Bloodspreading:**")
        heal_fighter(winner, max(1, math.ceil(winner.max_hp * 0.12)), notes, "Bloodspreading", from_card=True)
    elif card.card_id == "kicks_and_stomps":
        apply_status(winner, loser, "fragile", 2, notes, "🐺 **Kicks and Stomps:**")
        winner.next_damage_bonus += 0.10
    elif card.card_id == "pitch_black_pulverizer":
        apply_status(winner, loser, "fragile", 3, notes, "🐺 **Pitch Black Pulverizer:**")
    elif card.card_id == "allas_workshop":
        loser.next_clash_bonus -= 2
        notes.append("🔇 **Allas Workshop:** suppressed 2 enemy clash power next clash.")
    elif card.card_id == "wheels_industry":
        loser.next_clash_bonus -= 3
        gain_protection(winner, 1, notes, "Wheels Industry")
    elif card.card_id == "atelier_logic":
        apply_status(winner, loser, "fragile", 2, notes, "🔫 **Atelier Logic:**")
    elif card.card_id == "ranga_workshop":
        apply_status(winner, loser, "bleed", 4, notes, "🩸 **Ranga Workshop:**")
        if loser.bleed > 0:
            winner.next_clash_bonus += 1
    elif card.card_id == "old_boys_workshop":
        gain_protection(winner, 1, notes, "Old Boys Workshop")
        gain_shield(winner, max(1, math.ceil(winner.max_hp * 0.025)), notes, "Old Boys Workshop")
    elif card.card_id == "mook_workshop":
        true_damage = max(1, math.ceil(loser.max_hp * 0.02))
        actual_true = inflict_fighter_damage(loser, true_damage, mode, notes, "Mook Workshop", bypass_shield=True, direct=False)
        notes.append(f"🔇 **Mook Workshop:** decisive slash dealt {actual_true:,} true damage (2% max HP).")
    elif card.card_id == "black_silence_durandal":
        winner.next_clash_bonus += 2
        winner.next_damage_bonus += 0.20
        notes.append("🗡️ **Durandal:** +2 clash and +20% damage for the next attack.")
    elif card.card_id == "furioso":
        apply_status(winner, loser, "bleed", 6, notes, "🔇 **Furioso:**")
        apply_status(winner, loser, "fragile", 4, notes, "🔇 **Furioso:**")
        loser.next_clash_bonus -= 4
        true_damage = max(1, math.ceil(loser.max_hp * 0.06))
        actual_true = inflict_fighter_damage(loser, true_damage, mode, notes, "Furioso", bypass_shield=True, direct=False)
        notes.append(f"🔇 **Furioso:** dealt {actual_true:,} true damage (6% max HP) and shattered tempo (-4 clash next clash).")

    if card.card_id == "set_fire":
        apply_status(winner, loser, "burn", 2, notes, "🔥 **Set Fire:**")
        recoil = max(1, math.ceil(winner.max_hp * 0.05))
        actual = inflict_fighter_damage(
            winner,
            recoil,
            mode,
            notes,
            "Set Fire recoil",
            self_inflicted=True,
            direct=False,
        )
        notes.append(f"🔥 **Recoil:** dealt {actual:,} damage to {winner.member.display_name}.")
    elif card.card_id == "i_can_cook_anything":
        heal_fighter(
            winner,
            max(1, math.ceil(winner.max_hp * 0.04)),
            notes,
            "Butcher's Recovery",
            from_card=True,
        )
    elif card.card_id == "rampage":
        apply_status(winner, loser, "bleed", 2, notes, "🩸 **Rampage:**")
    elif card.card_id == "youre_too_slow":
        apply_status(winner, loser, "fragile", 2, notes, "💔 **You're Too Slow:**")
    elif card.card_id == "loosen_up":
        before = winner.light
        winner.light = min(winner.max_light, winner.light + 1)
        if winner.light > before:
            notes.append("💡 **Loosen Up:** restored 1 Light on hit.")
    elif card.card_id == "crush":
        apply_status(winner, loser, "bleed", 2, notes, "🩸 **Crush:**")
    elif card.card_id == "relay":
        apply_status(winner, loser, "fragile", 1, notes, "🔁 **Relay:**")
    elif card.card_id == "flip_the_table":
        loser.next_clash_bonus -= 2
        notes.append("🪑 **Flip the Table:** enemy loses 2 clash power next clash.")
    elif card.card_id == "now_die":
        apply_status(winner, loser, "bleed", 3, notes, "🩸 **Now Die:**")
    elif card.card_id == "head_to_head":
        apply_status(winner, loser, "bleed", 2, notes, "🩸 **Head-to-Head:**")
        winner.next_damage_bonus += 0.10
        notes.append("⛓️ **Head-to-Head:** next attack gains 10% damage.")
    elif card.card_id == "want_a_taste_of_this_chain":
        apply_status(winner, loser, "bleed", 1, notes, "⛓️ **Chain:**")
    elif card.card_id == "searing_sword":
        apply_status(winner, loser, "burn", 4, notes, "🔥 **Searing Sword:**")
    elif card.card_id == "sunset_blade":
        apply_status(winner, loser, "burn", 3, notes, "🌇 **Sunset Blade:**")
    elif card.card_id == "handle_request":
        apply_status(winner, loser, "burn", 1, notes, "📨 **Handle Request:**")
    elif card.card_id == "flash_of_sunup":
        apply_status(winner, loser, "burn", 1, notes, "🌅 **Flash of Sunup:**")
    elif card.card_id == "clean_up":
        apply_status(winner, loser, "bleed", 1, notes, "🧹 **Clean Up:**")
    elif card.card_id == "rules_of_the_backstreets":
        apply_status(winner, loser, "bleed", 1, notes, "📜 **Rules of the Backstreets:**")
        drawn = draw_cards(winner, 1)
        notes.append(f"📖 **Streetwise Cycle:** drew {drawn} page.")
    elif card.card_id == "silent_mist":
        apply_status(winner, loser, "bleed", 1, notes, "🌫️ **Silent Mist:**")
    elif card.card_id == "sharpened_blade":
        apply_status(winner, loser, "bleed", 2, notes, "🗡️ **Sharpened Blade:**")
    elif card.card_id == "ink_over":
        apply_status(winner, loser, "bleed", 3, notes, "🖋️ **Ink Over:**")
    elif card.card_id == "crack_of_the_dawn":
        apply_status(winner, loser, "burn", 3, notes, "🌄 **Crack of the Dawn:**")
    elif card.card_id == "greater_split_vertical":
        apply_status(winner, loser, "bleed", 3, notes, "🩸 **Greater Split:**")
        heal_fighter(
            winner,
            max(1, math.ceil(winner.max_hp * 0.08)),
            notes,
            "Mimicry's Hunger",
            from_card=True,
        )
    elif card.card_id == "gale_kick":
        apply_status(winner, loser, "burn", 3, notes, "🔥 **Gale Kick:**")
    elif card.card_id == "frontal_assault":
        apply_status(winner, loser, "burn", 1, notes, "🔥 **Frontal Assault:**")
    elif card.card_id == "emotional_turbulence":
        apply_status(winner, loser, "burn", 5, notes, "🔥 **Emotional Turbulence:**")
    elif card.card_id == "mangle":
        apply_status(winner, loser, "bleed", 3, notes, "🩸 **Mangle:**")
    elif card.card_id == "overthrow":
        apply_status(winner, loser, "bleed", 2, notes, "🩸 **Overthrow:**")
    elif card.card_id == "slay":
        apply_status(winner, loser, "bleed", 1, notes, "🩸 **Slay:**")
        before = winner.light
        winner.light = min(winner.max_light, winner.light + 1)
        notes.append(f"💡 **Victorious Draw:** restored {winner.light - before} Light.")
    elif card.card_id == "night_in_the_backstreets":
        heal_fighter(winner, max(1, math.ceil(winner.max_hp * 0.05)), notes, "Liquefied Recovery", from_card=True)
    elif card.card_id == "trash_disposal":
        heal_fighter(winner, max(1, math.ceil(winner.max_hp * 0.04)), notes, "Recycling Maw", from_card=True)
    elif card.card_id == "extract_fuel":
        heal_fighter(winner, max(1, math.ceil(winner.max_hp * 0.03)), notes, "Fuel Recovery", from_card=True)
    elif card.card_id == "extreme_edge":
        loser.next_clash_bonus -= 2
        notes.append("🗡️ **Extreme Edge:** enemy loses 2 clash power next clash.")
    elif card.card_id == "le_regole":
        apply_status(winner, loser, "bleed", 3, notes, "🔫 **Le Regole:**")
        winner.next_ranged_damage_bonus += 0.15
    elif card.card_id == "bayonet_combat":
        apply_status(winner, loser, "bleed", 1, notes, "🔪 **Bayonet Combat:**")
    elif card.card_id == "shock_round":
        apply_status(winner, loser, "fragile", 1, notes, "💥 **Shock Round:**")
    elif card.card_id == "forming_storm":
        apply_status(winner, loser, "burn", 8, notes, "🌪️ **Forming Storm:**")
    elif card.card_id == "tieshankao":
        apply_status(winner, loser, "burn", 5 + winner.actions_taken // 4, notes, "🔥 **Tiěshānkào:**")
    elif card.card_id == "disgorge_innards":
        had_heavy_bleed = loser.bleed >= 8
        apply_status(winner, loser, "bleed", 4, notes, "🩸 **Disgorge Innards:**")
        if had_heavy_bleed:
            before = winner.light
            winner.light = min(winner.max_light, winner.light + 1)
            if winner.light > before:
                notes.append("💡 **Rupture Wound:** exploiting 8+ Bleed restored 1 Light.")
    elif card.card_id == "to_claim_their_bones":
        apply_status(winner, loser, "bleed", 5, notes, "🗡️ **To Claim Their Bones:**")
    elif card.card_id == "blazing_strike":
        apply_status(winner, loser, "burn", 8, notes, "☀️ **Blazing Strike:**")
    elif card.card_id == "discipline":
        apply_status(winner, loser, "bleed", 3, notes, "👊 **Discipline:**")
        if winner.weapon.weapon_id == "boris_steel_knuckles":
            f = max(0, winner.last_spent_fragile_rounds)
            b = max(0, winner.last_spent_burn_rounds)
            stored = f + b
            if stored > 0:
                # Discipline is not tagged ranged, so release the spent ammunition payload here.
                # Dancing rounds still receive their 1.5x status multiplier.
                apply_spent_bullet_payload(winner, loser, notes, multiplier=max(1.0, winner.dance_payload_multiplier))
                burst = max(1, round(status_damage_reference_hp(loser) * min(0.30, 0.03 * stored)))
                actual = inflict_fighter_damage(loser, burst, mode, notes, "Discipline Ammunition Burst", bypass_shield=True, direct=True)
                notes.append(f"💣 **Boris — Knuckle Magazine:** detonated {stored} consumed round(s) for {actual:,} bonus damage.")
    elif card.card_id == "focus_fire":
        apply_status(winner, loser, "fragile", 3, notes, "🎯 **Focus Fire:**")
    elif card.card_id == "suppressing_shot":
        apply_status(winner, loser, "fragile", 2, notes, "🔫 **Suppressing Shot:**")
        loser.next_clash_bonus -= 2
        notes.append("🔇 **Suppressing Shot:** enemy loses 2 clash power next action.")
    elif card.card_id == "summary_judgment":
        apply_status(winner, loser, "bleed", 5, notes, "⚖️ **Summary Judgment:**")
        apply_status(winner, loser, "fragile", 3, notes, "⚖️ **Summary Judgment:**")
        if winner.weapon.weapon_id == "kalo_sottocapo_rifle":
            before = winner.light
            winner.light = min(winner.max_light, winner.light + 2)
            if winner.light > before:
                notes.append(f"🔫 **Stay Calm:** Summary Judgment restored {winner.light-before} Light.")
    elif card.card_id == "seize_ya_chance":
        loser.next_clash_bonus -= 2
        notes.append("🦉 **Predatory Tempo:** enemy loses 2 clash power next clash.")
    elif card.card_id == "prod_the_weakness":
        apply_status(winner, loser, "fragile", 2, notes, "🦉 **Prod the Weakness:**")
    elif card.card_id == "burning_flash":
        apply_status(winner, loser, "burn", 3, notes, "🔥 **Burning Flash:**")
    elif card.card_id == "violent_flame":
        apply_status(winner, loser, "burn", 2, notes, "🔥 **Violent Flame:**")
    elif card.card_id == "fiery_waltz":
        extra = 3 if loser.burn >= 4 else 0
        apply_status(winner, loser, "burn", 4 + extra, notes, "🔥 **Fiery Waltz:**")
    elif card.card_id == "fervid_emotions":
        apply_status(winner, loser, "burn", 6, notes, "🔥 **Fervid Emotions:**")
    elif card.card_id == "equivalent_exchange":
        apply_status(winner, loser, "bleed", 3, notes, "💱 **Equivalent Exchange:**")
    elif card.card_id == "the_udjat":
        gain_protection(winner, 1, notes, "The Udjat")
    elif card.card_id == "stiletto":
        apply_status(winner, loser, "fragile", 3, notes, "🦉 **Stiletto:**")
    elif card.card_id == "pinpoint_breakthrough":
        apply_status(winner, loser, "fragile", 3, notes, "📍 **Pinpoint Breakthrough:**")
    elif card.card_id == "flaming_dragon_fist":
        apply_status(winner, loser, "burn", 9, notes, "🐉 **Flaming Dragon Fist:**")
    elif card.card_id == "decapitation":
        apply_status(winner, loser, "bleed", 8, notes, "🗡️ **Decapitation:**")
        loser.next_clash_bonus -= 1
        notes.append("🗡️ **Decapitation:** Feeble reduces the target's next clash by 1.")
    elif card.card_id == "castigation":
        natural = random.randint(1, 5)
        # Source Castigation turns a deceptively small natural result into enormous
        # damage. 2.5% of the old rank-durability reference per 7×natural factor makes
        # it a real post-Unlock finisher without turning it into a raid-style %HP nuke.
        unit = max(1, round(RANK_DAMAGE_REFERENCE_HP.get(winner.rank, winner.base_max_hp) * 0.025))
        bonus = 7 * natural * unit
        actual = inflict_fighter_damage(loser, bonus, mode, notes, "Castigation", bypass_shield=True, direct=False)
        notes.append(f"⚖️ **Castigation:** natural roll {natural}; 7×{natural} rank-scaled conversion dealt **{actual:,}** bonus damage.")
    elif card.card_id == "multi_party_compensation":
        apply_status(winner, loser, "bleed", 3, notes, "💼 **Multi-party Compensation:**")
    elif card.card_id == "all_hands_on_deck":
        burn = 4 + winner.all_hands_discards
        apply_status(winner, loser, "burn", burn, notes, "🚢 **ALL HANDS ON DECK:**")
        winner.all_hands_discards = 0

    if winner.outfit.outfit_id == "philip_ego_garb" and card_has_tag(card, "burn"):
        apply_status(winner, loser, "burn", 1, notes, "🪽 **Searing Sword:**")
    if (winner.weapon.weapon_id == "bamboo_kim_blade" and card_has_tag(card, "slash")):
        apply_status(winner, loser, "bleed", 1, notes, "🎋 **Razor Strike:**")
    if (
        winner.outfit.outfit_id == "kalo_sottocapo_coat"
        and card_has_tag(card, "ranged")
        and winner.successful_hits % 2 == 0
    ):
        apply_status(winner, loser, "bleed", 2, notes, "🔫 **Ammunition Command:**")
    if (
        winner.weapon.weapon_id == "workshop_knife"
        and card_has_tag(card, "offence")
        and random.random() < 0.25
    ):
        apply_status(winner, loser, "bleed", 1, notes, "🔪 **Serrated Edge:**")
    if (
        winner.weapon.weapon_id == "rats_shiv"
        and card_has_tag(card, "offence")
        and random.random() < 0.35
    ):
        apply_status(winner, loser, "bleed", 1, notes, "🐀 **Dirty Cut:**")

    if winner.outfit.outfit_id == "elena_bloodred_dress":
        heal_fighter(winner, max(1, math.ceil(winner.max_hp * 0.02)), notes, "Bloodfiend Regeneration", from_card=True)

    winner.attacks_landed += 1
    winner.successful_hits += 1
    winner.first_hit_done = True

    if (
        str(winner.player.get("trait_name", "")) == "Angelica's Echo"
        and winner.actions_taken % 3 == 0
        and winner.distinct_card_chain >= 2
    ):
        heal_fighter(
            winner,
            max(1, math.ceil(winner.max_hp * 0.03)),
            notes,
            "Memory of Gloves",
            from_card=True,
        )

    if str(winner.player.get("trait_name", "")) == "White Night's Favourite":
        if winner.successful_hits % 6 == 0:
            before = winner.light
            winner.light = min(winner.max_light, winner.light + 1)
            if winner.light > before:
                notes.append("🔔 **Sixth Toll:** restored 1 Light.")
        if winner.successful_hits == 12:
            heal_fighter(
                winner,
                max(1, math.ceil(winner.max_hp * 0.20)),
                notes,
                "Twelfth Toll",
            )
            gain_protection(winner, 1, notes, "Twelfth Toll")


def finish_clash_state(fighter: FighterState) -> None:
    just_used_card_id = fighter.active_card_id
    # Commit clash-local card movement only now. Draw/discard effects during a clash
    # therefore cannot immediately recycle the page being played or the pages they
    # just discarded.
    if fighter.pending_discards:
        fighter.discard_pile.extend(fighter.pending_discards)
        fighter.pending_discards.clear()
    if fighter.active_card_id:
        active = fighter.active_card_id
        destination = fighter.active_card_destination
        if destination == "exhaust":
            if len(fighter.exhausted_pages) < MAX_EXHAUSTED_PAGES:
                fighter.exhausted_pages.append(active)
        elif destination == "discard":
            fighter.discard_pile.append(active)
        # "remove" intentionally leaves the page outside circulation until its
        # character engine generates it again.
        fighter.active_card_id = None
        fighter.active_card_destination = "discard"

    if fighter.shield > 0:
        decay = max(1, math.ceil(fighter.shield * SHIELD_DECAY_PERCENT_PER_CLASH))
        fighter.shield = max(0, fighter.shield - decay)
    fighter.nullification_consumed = 0
    if fighter.fairy > 0 and not fighter.raid_boss_key:
        fighter.fairy = max(0, fighter.fairy - 1)
    if fighter.fresh_hand_after_clash:
        fighter.fresh_hand_after_clash = False
        draw_until_hand(fighter, HAND_SIZE)
    if fighter.endurance_turns > 0:
        fighter.endurance_turns -= 1
        if fighter.endurance_turns <= 0:
            fighter.endurance = 0
    fighter.temporary_damage_bonus = 0.0
    fighter.temporary_block_bonus = 0.0
    fighter.temporary_dodge_bonus = 0.0
    fighter.temporary_clash_bonus = 0
    fighter.discard_draw_used_this_clash = False
    # Missed ranged attacks still consume their magazine; never carry a spent payload
    # into the next unrelated attack.
    fighter.last_spent_fragile_rounds = 0
    fighter.last_spent_burn_rounds = 0
    fighter.last_spent_banked_fragile_rounds = 0
    fighter.last_spent_banked_burn_rounds = 0
    fighter.dance_payload_multiplier = 1.0
    if fighter.persistence_turns > 0:
        fighter.persistence_turns -= 1
    if rita_build_active(fighter) and fighter.hp > 0 and not fighter.raid_boss_key:
        # Player Rita identities recover after their own completed clash. Raid Rita is
        # resolved separately once per raid round; otherwise three attackers would make
        # her heal 6%+ simply because she defended three times in the same scene.
        recovery_pct = 0.015 if rita_full_build(fighter) else 0.0075
        heal_fighter(fighter, max(1, math.ceil(fighter.max_hp * recovery_pct)), [], "Silver Chain Regeneration")
    # A completed Desperate step consumes exactly 5 Desperation immediately. Mook's
    # internal repeat hits never enter this lifecycle, so they cannot consume extra stacks.
    if (
        fighter.kaysey_desperate
        and just_used_card_id in set(KAYSEY_DESPERATE_STAGE_PAGE.values())
        and not fighter.raid_boss_key
        and not fighter.member.display_name.startswith("Desperate Kaysey — Support")
    ):
        fighter.desperation = max(0, fighter.desperation - KAYSEY_DESPERATION_DECAY)

    # Player Kaysey exits Desperate form only after the forced Envy finale resolves.
    # Raid/support Kaysey is intentionally locked in the desperate encounter state.
    if (
        just_used_card_id == "kaysey_envy"
        and fighter.kaysey_envy_finale_pending
        and not fighter.raid_boss_key
        and not fighter.member.display_name.startswith("Desperate Kaysey — Support")
    ):
        fighter.kaysey_desperate = False
        fighter.kaysey_envy_finale_pending = False
        fighter.desperation = 0
        fighter.kaysey_true_evade_bonus = 0.0
        fighter.elegance = 0
        rebuild_character_deck(fighter, list(KAYSEY_NORMAL_DECK), include_signature=False)

    if fighter.charge_gained_this_action >= 4 and str(fighter.player.get("trait_name", "")) == "Cane Contract Engineer":
        fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.05)
    if fighter.outfit.outfit_id == "martina_cane_suit" and fighter.charge_gained_this_action > 0:
        fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.05)
    if fighter.outfit.outfit_id == "boris_capo_coat" and fighter.light == 0:
        fighter.light = min(fighter.max_light, fighter.light + 2)
    if fighter.outfit.outfit_id == "lowell_liu_coat" and fighter.actions_taken > 0 and fighter.actions_taken % 4 == 0:
        fighter.protection = min(3, fighter.protection + 1)
    if str(fighter.player.get("trait_name", "")) == "T Corp Late Fee" and fighter.actions_taken > 0 and fighter.actions_taken % 4 == 0:
        fighter.light = min(fighter.max_light, fighter.light + 1)
        fighter.next_clash_bonus = min(3, fighter.next_clash_bonus + 1)
    if hana_build_active(fighter):
        fighter.hana_trigram_index = (fighter.hana_trigram_index + 1) % len(HANA_TRIGRAMS)
    if fighter.xiao_ego and fighter.outfit.outfit_id == "xiao_iron_lotus_ego" and fighter.clash_wins > 0 and fighter.clash_wins % 3 == 0:
        fighter.light = min(fighter.max_light, fighter.light + 1)
    fighter.charge_gained_this_action = 0
    fighter.charge_spent_this_action = 0
    fighter.charge_spender_bonus_used = False
    tick_card_cooldowns(fighter, just_used_card_id)


def apply_rank_light_on_clash_win(fighter: FighterState, notes: List[str]) -> None:
    fighter.clash_wins += 1
    if fighter.clash_wins % fighter.win_light_interval != 0:
        return
    before = fighter.light
    fighter.light = min(fighter.max_light, fighter.light + fighter.win_light_bonus)
    restored = fighter.light - before
    if restored > 0:
        notes.append(
            f"💡 **Rank momentum:** {fighter.clash_wins} clash wins restored "
            f"{restored} Light ({fighter.light}/{fighter.max_light})."
        )
    update_grey_mediocracy_state(fighter, notes)


def clash_die_roll(fighter: FighterState, card: CombatCard) -> int:
    floor = 1
    if card_has_tag(card, "ultimate"):
        floor = max(floor, ULTIMATE_ROLL_FLOOR.get(fighter.rank, 6))
    if card_has_tag(card, "heavy_roll"):
        floor = max(floor, HEAVY_ROLL_FLOOR.get(fighter.rank, 8))
    return random.randint(floor, 20)


def observe_yan_prescript(fighter: FighterState, opponent_card: CombatCard, notes: List[str]) -> None:
    if fighter.outfit.outfit_id != "yan_distorted_attire":
        return
    cid = opponent_card.card_id
    if cid in fighter.yan_seen_opponent_pages:
        fighter.next_clash_bonus = min(5, fighter.next_clash_bonus + 1)
        fighter.yan_repeat_counter += 1
        notes.append(f"📜 **Prescript's Will:** repeated **{opponent_card.name}** granted +1 clash next clash.")
        if fighter.yan_repeat_counter % 2 == 0:
            before = fighter.light
            fighter.light = min(fighter.max_light, fighter.light + 1)
            if fighter.light > before:
                notes.append("💡 **Prescript's Will:** two repeated pages restored 1 Light.")
        if fighter.yan_repeat_counter % 3 == 0:
            fighter.next_damage_bonus += 0.12
            notes.append("🕯️ **Shadow Prescript:** three repeat reads stored +12% next-hit damage.")
    else:
        fighter.yan_seen_opponent_pages.add(cid)



def resolve_clash(
    left: FighterState,
    right: FighterState,
    left_card: CombatCard,
    right_card: CombatCard,
    mode: str,
    guild_id: int,
) -> ClashOutcome:
    notes: List[str] = []
    observe_ammy_analysis(left, right_card, notes)
    observe_ammy_analysis(right, left_card, notes)
    observe_yan_prescript(left, right_card, notes)
    observe_yan_prescript(right, left_card, notes)
    devour_negative_statuses(left, notes)
    devour_negative_statuses(right, notes)
    left_effective = apply_card_on_use(left, right, left_card, notes, mode)
    right_effective = apply_card_on_use(right, left, right_card, notes, mode)
    apply_pre_clash_bleed(left, left_effective, mode, notes)
    apply_pre_clash_bleed(right, right_effective, mode, notes)
    for victim, used_card in ((left, left_effective), (right, right_effective)):
        if victim.fairy > 0 and card_has_tag(used_card, "offence"):
            fairy_damage = max(1, math.ceil(victim.max_hp * 0.0025 * victim.fairy))
            actual_fairy = inflict_fighter_damage(victim, fairy_damage, mode, notes, "Fairy", bypass_shield=True, direct=False)
            notes.append(f"🧚 **Fairy opened the wound:** {actual_fairy:,} damage; {victim.fairy} stack(s) remain until end-of-turn decay.")

    left_special_damage = 1.0
    right_special_damage = 1.0
    left_special_roll = 0
    right_special_roll = 0

    if left_card.card_id == "boundary_of_death":
        if random.random() < 0.30:
            left_special_roll += 18
            left_special_damage *= 3.2
            notes.append("⚫ **Boundary of Death activated!** The natural maximum was rolled.")
        else:
            notes.append("⚪ **Boundary of Death failed** to cross the boundary.")
    if right_card.card_id == "boundary_of_death":
        if random.random() < 0.30:
            right_special_roll += 18
            right_special_damage *= 3.2
            notes.append("⚫ **Boundary of Death activated!** The natural maximum was rolled.")
        else:
            notes.append("⚪ **Boundary of Death failed** to cross the boundary.")

    for card, is_left in ((left_card, True), (right_card, False)):
        if card.card_id == "trash_disposal" and random.random() < 0.25:
            if is_left:
                left_special_damage *= random.choice((1.75, 2.25, 2.75))
            else:
                right_special_damage *= random.choice((1.75, 2.25, 2.75))
            notes.append("♻️ **Trash Disposal recycled its final strike!**")
        if card.card_id != "shocking_blow":
            continue
        roll = random.random()
        if roll < 0.25:
            if is_left:
                left_special_damage *= 1.60
            else:
                right_special_damage *= 1.60
            notes.append("⚡ **Shocking Blow surged:** +60% damage.")
        elif roll < 0.40:
            if is_left:
                left_special_damage *= 0.80
            else:
                right_special_damage *= 0.80
            notes.append("📉 **Shocking Blow fizzled:** -20% damage.")

    power_nullified = card_has_tag(left_effective, "power_lock") or card_has_tag(right_effective, "power_lock")
    if power_nullified:
        # A Power-null page nullifies BOTH combatants' external Power. The nullifier
        # itself receives a small +1 edge so these pages reliably perform their stated role.
        left_roll = clash_die_roll(left, left_effective) + left_effective.clash_bonus + RANK_CLASH_BONUS[left.rank] + (1 if card_has_tag(left_effective, "power_lock") else 0)
        right_roll = clash_die_roll(right, right_effective) + right_effective.clash_bonus + RANK_CLASH_BONUS[right.rank] + (1 if card_has_tag(right_effective, "power_lock") else 0)
        notes.append("🜄 **Power Nullified:** trait, weapon, stored and temporary clash Power was ignored for both pages; each nullifying page receives +1 nullification edge.")
    else:
        left_roll = (
            clash_die_roll(left, left_effective) + left_effective.clash_bonus + RANK_CLASH_BONUS[left.rank]
            + trait_clash_bonus(left, left_effective, right) + weapon_clash_bonus(left, left_effective, right) + left_special_roll
        )
        right_roll = (
            clash_die_roll(right, right_effective) + right_effective.clash_bonus + RANK_CLASH_BONUS[right.rank]
            + trait_clash_bonus(right, right_effective, left) + weapon_clash_bonus(right, right_effective, left) + right_special_roll
        )
    if card_has_tag(left_effective, "pure_evade") and not card_has_tag(right_effective, "pure_evade"):
        left_roll = -1
    if card_has_tag(right_effective, "pure_evade") and not card_has_tag(left_effective, "pure_evade"):
        right_roll = -1

    if left.dice_locked_turns > 0:
        left.dice_locked_turns -= 1
        left_roll = 0
        notes.append(f"⛓️ **Dice Locked:** {left.member.display_name} cannot roll this clash.")
    if right.dice_locked_turns > 0:
        right.dice_locked_turns -= 1
        right_roll = 0
        notes.append(f"⛓️ **Dice Locked:** {right.member.display_name} cannot roll this clash.")

    # Stored clash bonuses are one-use. Any new bonus granted by losing this
    # clash is applied after these values are consumed.
    left.next_clash_bonus = 0
    right.next_clash_bonus = 0
    if card_has_tag(left_effective, "slash"):
        left.next_slash_clash_bonus = 0
    if card_has_tag(right_effective, "slash"):
        right.next_slash_clash_bonus = 0

    if left_roll == right_roll:
        notes.append("⚖️ Both pages cancelled each other out.")
        apply_burn_tick(left, mode, notes)
        apply_burn_tick(right, mode, notes)
        finish_clash_state(left)
        finish_clash_state(right)
        return ClashOutcome(
            None,
            None,
            left_card,
            right_card,
            left_roll,
            right_roll,
            0,
            False,
            0.0,
            notes,
        )

    winner, loser = (left, right) if left_roll > right_roll else (right, left)
    winning_card = left_card if winner is left else right_card
    losing_card = right_card if winner is left else left_card
    winning_effective = left_effective if winner is left else right_effective
    losing_effective = right_effective if winner is left else left_effective
    special_damage = left_special_damage if winner is left else right_special_damage

    apply_on_clash_win(winner, loser, winning_card, mode, notes)
    apply_rank_light_on_clash_win(winner, notes)
    apply_on_clash_loss(loser, notes)

    ranged_immune_hit = card_has_tag(winning_effective, "ranged") and ranged_page_immunity(loser)
    dodge_chance = min(
        0.80,
        losing_effective.dodge_percent
        + trait_dodge_bonus(loser, losing_effective, guild_id)
        + outfit_dodge_bonus(loser, winner)
        + loser.temporary_dodge_bonus,
    )
    if card_has_tag(winning_effective, "evade_pierce_25"):
        before_evade = dodge_chance
        dodge_chance = max(0.0, dodge_chance - 0.25)
        notes.append(f"🗡️ **Evade Pierce:** {winning_card.name} removed 25 percentage points of Evade ({before_evade:.0%} → {dodge_chance:.0%}).")
    if card_has_tag(winning_effective, "no_dodge") or winning_card.card_id == "boundary_of_death":
        true_evade = kaysey_true_evade_chance(loser, dodge_chance)
        if losing_card.card_id == "kaysey_solve_minor_crisis_desperate":
            true_evade = min(0.70, true_evade + 0.20)
        dodge_chance = true_evade
        if dodge_chance > 0:
            notes.append(f"✨ **True Evade:** anti-Dodge removed ordinary Evade, but Kaysey retains **{dodge_chance:.0%}** True Evade.")
        else:
            notes.append("🎯 **Anti-Dodge:** this attack cannot be evaded.")
    dodged = False if ranged_immune_hit else (random.random() < dodge_chance)
    blocked_percent = 0.0
    actual_damage = 0

    if dodged:
        notes.append(
            f"💨 {loser.member.display_name} dodged the winning attack ({dodge_chance:.0%} chance)."
        )
        apply_on_successful_dodge(loser, winner, notes)
    else:
        damage_rank = "S" if card_has_tag(winning_effective, "s_rank_damage") else winner.rank
        min_damage, max_damage = RANK_DAMAGE[damage_rank]
        base_damage = random.randint(min_damage, max_damage)
        multiplier = winning_effective.damage_multiplier
        multiplier *= special_damage
        multiplier *= trait_damage_multiplier(winner, loser, guild_id, winning_effective)
        multiplier *= weapon_damage_multiplier(winner, loser, winning_effective)
        multiplier *= trait_incoming_multiplier(loser)
        multiplier *= 1.0 + winner.temporary_damage_bonus
        if winning_card.card_id == "sharpened_blade" and loser.bleed > 0:
            multiplier *= 1.10
            notes.append("🩸 **Dark-Cloud Edge:** +10% damage against a bleeding target.")
        if winning_card.card_id == "mangle" and loser.bleed > 0:
            multiplier *= 1.12
        if winning_card.card_id == "disgorge_innards":
            rupture_bonus = min(0.60, loser.bleed * 0.06)
            multiplier *= 1.0 + rupture_bonus
            notes.append(f"🩸 **Rupture Wound:** Bleed amplified damage by {rupture_bonus:.0%}.")
        if winning_card.card_id == "stiletto" and loser.fragile > 0:
            multiplier *= 1.0 + min(0.75, loser.fragile * 0.15)
        if winning_card.card_id == "prod_the_weakness" and loser.fragile > 0:
            multiplier *= 1.20
        if (not ranged_immune_hit) and card_has_tag(winning_effective, "ranged") and winner.next_ranged_damage_bonus > 0:
            multiplier *= 1.0 + winner.next_ranged_damage_bonus
            notes.append(f"🔫 Consumed +{winner.next_ranged_damage_bonus:.0%} ranged damage.")
            winner.next_ranged_damage_bonus = 0.0

        if (not ranged_immune_hit) and winner.discard_damage_bonus > 0:
            multiplier *= 1.0 + winner.discard_damage_bonus
            notes.append(
                f"🗑️ Consumed **+{winner.discard_damage_bonus:.0%} discard damage**."
            )
            winner.discard_damage_bonus = 0.0

        if (not ranged_immune_hit) and winner.next_damage_bonus > 0:
            multiplier *= 1.0 + winner.next_damage_bonus
            notes.append(
                f"⬆️ {winner.member.display_name} consumed a +{winner.next_damage_bonus:.0%} attack bonus."
            )
            winner.next_damage_bonus = 0.0

        if (not ranged_immune_hit) and winner.next_attack_penalty > 0:
            multiplier *= max(0.10, 1.0 - winner.next_attack_penalty)
            winner.next_attack_penalty = 0.0

        if (
            (not ranged_immune_hit)
            and str(winner.player.get("trait_name", "")) == "Workshop Warranty Void"
            and winner.actions_taken % 4 == 0
        ):
            multiplier *= 1.25
            recoil = max(1, math.ceil(winner.max_hp * 0.03))
            actual_recoil = inflict_fighter_damage(
                winner,
                recoil,
                mode,
                notes,
                "Unsafe Overclock recoil",
                self_inflicted=True,
                direct=False,
            )
            notes.append(f"🔧 **Unsafe Overclock:** +25% damage; {actual_recoil:,} recoil.")

        critical = (not ranged_immune_hit) and random.random() < crit_chance(winner)
        if critical:
            crit_multiplier = (1.50 + 0.07 * winner.ammy_mang_rings) if ammy_build_active(winner) and winner.ammy_mang_rings > 0 else 1.50
            multiplier *= crit_multiplier
            notes.append(f"💥 **Critical hit!** ×{crit_multiplier:.2f}")

        if (not ranged_immune_hit) and loser.fragile > 0:
            fragile_before = loser.fragile
            multiplier *= 1.0 + (0.10 * fragile_before)
            loser.fragile = decay_status_stack(fragile_before)
            notes.append(f"💔 Fragile increased damage by {10 * fragile_before}% and decayed {fragile_before} → {loser.fragile}.")

        blocked_percent = min(
            0.80,
            losing_effective.block_percent
            + loser.next_block_bonus
            + trait_block_bonus(loser, losing_effective)
            + outfit_block_bonus(loser, winner)
            + loser.temporary_block_bonus
            + ((0.13 if loser.outfit.outfit_id == "udjat_desert_mantle" else (0.12 if loser.outfit.outfit_id == "zwei_patrol_coat" else 0.10)) * loser.protection),
        )
        if agna_build_active(loser):
            blocked_percent = agna_convert_block_to_true_armour(loser, blocked_percent)
        if (not ranged_immune_hit) and loser.next_block_bonus > 0:
            loser.next_block_bonus = 0.0
        if (not ranged_immune_hit) and loser.protection > 0:
            loser.protection -= 1

        if winning_card.card_id == "fleche":
            old_block = blocked_percent
            ignore = 0.25 if ammy_build_active(winner) else 0.15
            blocked_percent = max(0.0, blocked_percent - ignore)
            if old_block > blocked_percent:
                notes.append(f"📍 **Direct Line:** ignored {ignore:.0%} Block.")
        block_pierce = 0.0
        if winning_card.card_id in {"stiletto", "pinpoint_breakthrough"}:
            block_pierce += 0.20
        if winning_card.card_id == "identify_weakpoint":
            block_pierce += 0.18
        if winning_card.card_id == "degraded_pillar":
            block_pierce += 0.30
        if winning_card.card_id == "great_split_vertical_red_mist":
            block_pierce += 0.25
        if winning_card.card_id == "great_split_horizontal":
            block_pierce += 0.30
        if winning_card.card_id == "celestial_spear":
            block_pierce += 0.15
        if winning_card.card_id == "pitch_black_pulverizer":
            block_pierce += 0.15
        if winning_card.card_id == BLACK_SILENCE_FURIOSO_ID:
            block_pierce += 0.35
        if winning_card.card_id == AGNA_HOLLOW_POINT_ID:
            block_pierce += 0.30
        if winning_card.card_id == "zena_thick_line":
            block_pierce += 0.30
        if winning_card.card_id == "zena_shockwave":
            block_pierce += 0.25
        if winning_card.card_id == "baral_serum_w":
            block_pierce += 0.30
        if winning_card.card_id == "baral_trisereum_cocktail":
            block_pierce += 0.25
        if winning_card.card_id == "energy_beam":
            block_pierce += 0.30 if card_has_tag(winning_effective, "charge_mastery_ultimate") else 0.20
        if winning_card.card_id == "rip_space":
            block_pierce += 0.30 if card_has_tag(winning_effective, "charge_mastery_ultimate") else 0.20
        if winning_card.card_id == "devastating_thrash" and card_has_tag(winning_effective, "charge_mastery_ultimate"):
            block_pierce += 0.25
        if winning_card.card_id == "uncanny_strike" and card_has_tag(winning_effective, "charge_mastery_ultimate"):
            block_pierce += 0.22
        if winning_card.card_id == "r_ground_crash":
            block_pierce += 0.35
        if winning_card.card_id == "r_disposal":
            block_pierce += 0.35
        if winning_card.card_id == "mirage_storm":
            block_pierce += 0.25
        if winning_card.card_id == "raging_storm_love":
            block_pierce += 0.25
        if winner.weapon.weapon_id == "allen_stiletto" and card_has_tag(winning_effective, "pierce"):
            block_pierce += 0.10
        if winner.weapon.weapon_id == "hubert_proxy_gauntlets" and winner.singleton:
            block_pierce += 0.12
        if winning_card.card_id == "concept_of_nullification" and winner.nullification_consumed > 0:
            block_pierce += min(0.30, 0.025 * winner.nullification_consumed)
        if block_pierce > 0:
            old_block = blocked_percent
            blocked_percent = max(0.0, blocked_percent - block_pierce)
            if old_block > blocked_percent:
                notes.append(f"🗡️ **Guard penetration:** ignored {min(old_block, block_pierce):.0%} Block.")
        if ranged_immune_hit:
            raw_damage = reduced_damage = actual_damage = 0
            blocked_percent = 1.0
            label = "Ultrasonic Ears" if ammy_build_active(loser) else "Blue Reverberation"
            notes.append(f"🔇 **{label}:** the Ranged page dealt 0 damage and its on-hit payload was cancelled.")
        elif winning_card.card_id == SYSTEM_REST_CARD.card_id:
            raw_damage = 0
            reduced_damage = 0
            actual_damage = 0
            notes.append(f"💨 **Catch Breath:** {winner.member.display_name} defended and recovered Light instead of attacking.")
        else:
            raw_damage = max(1, round(base_damage * multiplier))
            reduced_damage = max(1, round(raw_damage * (1.0 - blocked_percent)))
            actual_damage = inflict_fighter_damage(
            loser,
            reduced_damage,
            mode,
            notes,
                winning_card.name,
            )
        if blocked_percent > 0 and actual_damage > 0:
            notes.append(f"🛡️ Defence reduced the hit by {blocked_percent:.0%}.")

        if actual_damage > 0:
            apply_on_hit_effects(winner, loser, winning_card, mode, notes)
            if winning_card.card_id == "rexiniu_dragging_force" and card_has_tag(winning_effective, "ballistic_burst"):
                burst = max(1, math.ceil(status_damage_reference_hp(loser) * 0.18))
                burst_actual = inflict_fighter_damage(loser, burst, mode, notes, "Enhanced Ballistic Round", bypass_shield=True, direct=False)
                apply_status(winner, loser, "burn", 9, notes, "💣 **Ballistic incendiary:**")
                apply_status(winner, loser, "fragile", 4, notes, "💣 **Ballistic rupture:**")
                notes.append(f"💣 **Enhanced Ballistic burst:** dealt {burst_actual:,} bonus true damage.")
            if losing_card.card_id == "bi_xi":
                apply_status(loser, winner, "burn", 3, notes, "🐉 **Bì Xì Counter:**")
            if ammy_build_active(winner) and winning_card.card_id in AMMY_SEVEN_CARD_IDS:
                true_pct = 0.03 if winning_card.card_id == "fleche" else 0.02
                true_damage = max(1, math.ceil(loser.max_hp * true_pct))
                actual_true = inflict_fighter_damage(
                    loser, true_damage, mode, notes, f"Improved {winning_card.name}",
                    bypass_shield=True, direct=False,
                )
                notes.append(f"{AMMY_SHEUT_EYE} **Seven Improvement:** dealt {actual_true:,} true damage ({true_pct:.0%} max HP).")
            if winning_card.card_id == "concept_of_nullification" and winner.nullification_consumed > 0:
                true_pct = min(0.07, 0.0045 * winner.nullification_consumed)
                true_damage = max(1, math.ceil(loser.max_hp * true_pct))
                actual_true = inflict_fighter_damage(
                    loser, true_damage, mode, notes, "Concept of Nullification",
                    bypass_shield=True, direct=False,
                )
                notes.append(f"🜄 **Nullified Defence:** dealt {actual_true:,} bonus true damage ({true_pct:.1%} max HP).")
            if card_has_tag(winning_card, "ammy_analysis_counter"):
                true_damage = max(1, math.ceil(loser.max_hp * 0.04))
                actual_true = inflict_fighter_damage(
                    loser, true_damage, mode, notes, "Analysis Counterattack",
                    bypass_shield=True, direct=False,
                )
                notes.append(f"🔎 **Analysis Counterattack:** dealt {actual_true:,} bonus true damage (4% max HP).")
            if loser.outfit.outfit_id == "philip_ego_garb":
                apply_status(loser, winner, "burn", 1, notes, "🪽 **Feather Shield retaliation:**")
            if agna_build_active(loser) and loser.agna_thorns > 0 and actual_damage > 0:
                reflect_pct = min(0.09, 0.03 + 0.015 * loser.agna_thorns)
                reflected = max(1, round(actual_damage * reflect_pct))
                actual_reflect = inflict_fighter_damage(winner, reflected, mode, notes, "Agna Thorns", bypass_shield=True, direct=False)
                loser.agna_thorns = max(0, loser.agna_thorns - 1)
                notes.append(f"🌵 **Thorns:** reflected {actual_reflect:,} damage; {loser.agna_thorns} Thorn stack(s) remain.")

    # At 15+ Hexagrams Agna's attack cannot be completely erased by losing a clash.
    # It resolves even if she dodges the incoming winning hit; the losing page still
    # produces one-third of its normal attack output, without triggering on-hit statuses.
    if agna_build_active(loser) and loser.hexagrams >= AGNA_RETALIATION_THRESHOLD and losing_card.damage_multiplier > 0 and losing_card.card_id != SYSTEM_REST_CARD.card_id:
        damage_rank = "S" if card_has_tag(losing_effective, "s_rank_damage") else loser.rank
        low, high = RANK_DAMAGE[damage_rank]
        ghost_raw = random.randint(low, high) * losing_effective.damage_multiplier * weapon_damage_multiplier(loser, winner, losing_effective)
        ghost_damage = max(1, round(ghost_raw / 3.0))
        ghost_actual = inflict_fighter_damage(winner, ghost_damage, mode, notes, "Half-formed Hexagram counter", direct=True)
        notes.append(f"{AGNA_HEXAGRAM_ICON} **15-Hexagram Threshold:** the lost clash still dealt {ghost_actual:,} damage (one-third attack output).")

    if losing_card.card_id == "kaysey_captured_moment_desperate" and loser.hp > 0 and winner.hp > 0:
        low, high = RANK_DAMAGE[loser.rank]
        half_damage = max(1, round(random.randint(low, high) * losing_effective.damage_multiplier * loser.weapon.damage_multiplier * 0.50))
        forced = inflict_fighter_damage(winner, half_damage, mode, notes, "Captured Moment — Desperate", direct=True)
        notes.append(f"📸 **Captured Moment refused the loss:** still dealt {forced:,} damage at 50% output.")

    apply_burn_tick(left, mode, notes)
    apply_burn_tick(right, mode, notes)
    finish_clash_state(left)
    finish_clash_state(right)

    return ClashOutcome(
        winner,
        loser,
        winning_card,
        losing_card,
        left_roll if winner is left else right_roll,
        right_roll if winner is left else left_roll,
        actual_damage,
        dodged,
        blocked_percent,
        notes,
    )


def battle_has_ended(left: FighterState, right: FighterState, mode: str) -> bool:
    if mode == "battle":
        return (
            left.hp <= minimum_hp_for_mode(left, mode)
            or right.hp <= minimum_hp_for_mode(right, mode)
        )
    return left.hp <= 0 or right.hp <= 0


def fighter_status_line(fighter: FighterState) -> str:
    status_parts = []
    if fighter.hexagrams:
        status_parts.append(f"{AGNA_HEXAGRAM_ICON} Hexagrams {fighter.hexagrams}/{AGNA_MAX_HEXAGRAMS} ({agna_true_armour_percent(fighter):.0%} True Armour)")
    if fighter.agna_thorns:
        status_parts.append(f"🌵 Thorns {fighter.agna_thorns}")
    if total_loaded_rounds(fighter):
        bank = banked_dance_rounds(fighter)
        status_parts.append(f"Ammo {total_loaded_rounds(fighter)} (Mag F{fighter.ammo_fragile}/B{fighter.ammo_burn}" + (f", Dance {bank}" if bank else "") + ")")
    if charge_build_active(fighter) or fighter.charge > 0:
        status_parts.append(f"⚡ Charge {fighter.charge}/{charge_capacity(fighter)}")
    if kaysey_build_active(fighter):
        if fighter.kaysey_desperate:
            status_parts.append(f"Desperation {fighter.desperation}")
        else:
            status_parts.append(f"Elegance {fighter.elegance}/{KAYSEY_ELEGANCE_MAX}")
    if rexiniu_build_active(fighter):
        status_parts.append(f"Rhino Marks {fighter.rhino_marks} / Ballistic {fighter.ballistic_rounds}")
        if fighter.rexiniu_shin:
            status_parts.append("Shin")
        if fighter.rexiniu_mang:
            status_parts.append("Mang")
    if fighter.shield:
        status_parts.append(f"Shield {fighter.shield:,}")
    if fighter.protection:
        status_parts.append(f"Protection {fighter.protection}")
    if fighter.endurance:
        status_parts.append(f"Endurance {fighter.endurance}")
    if fighter.burn:
        status_parts.append(f"Burn {fighter.burn}")
    if fighter.bleed:
        status_parts.append(f"Bleed {fighter.bleed}")
    if fighter.fragile:
        status_parts.append(f"Fragile {fighter.fragile}")
    if fighter.exhausted_pages:
        status_parts.append(f"Exhausted {len(fighter.exhausted_pages)}")
    if fighter.devoured_statuses:
        status_parts.append(f"Concepts {fighter.devoured_statuses}")
    if fighter.fairy:
        status_parts.append(f"Fairy {fighter.fairy}")
    if fighter.red_mist_ego:
        status_parts.append("Red Mist E.G.O")
    if fighter.xiao_ego:
        status_parts.append("Iron Lotus E.G.O")
    if fighter.weapon.weapon_id == PURPLE_TEAR_WEAPON_ID:
        status_parts.append(f"Purple {fighter.purple_tear_stance.title()}")
    if fighter.blue_vibration:
        status_parts.append(f"Vibration {fighter.blue_vibration}")
    if fighter.grey_mediocracy:
        status_parts.append(f"Grey Light {fighter.light}/{fighter.max_light}")
        if fighter.grey_shin:
            status_parts.append("Grey Shin")
        if fighter.grey_mang_rings:
            status_parts.append(f"Grey Mang×{fighter.grey_mang_rings}")
    if hana_build_active(fighter):
        status_parts.append(f"Trigram {current_hana_trigram(fighter)}")
    if ammy_build_active(fighter):
        status_parts.append(f"{AMMY_SHEUT_EYE} Spirit {fighter.ammy_sheut_spirit}/{AMMY_MAX_SHEUT_SPIRIT}")
        status_parts.append(f"Analysis {fighter.ammy_analysis}/{AMMY_MAX_ANALYSIS}")
        if fighter.ammy_shin:
            status_parts.append("Shin")
        if fighter.ammy_mang_rings:
            status_parts.append(f"Mang×{fighter.ammy_mang_rings}")
    status_text = ", ".join(status_parts) if status_parts else "No statuses"
    reserve = (
        f" (healable to {fighter.healable_hp_cap:,})"
        if fighter.healable_hp_cap < fighter.max_hp else ""
    )
    return (
        f"❤️ {fighter.hp:,}/{fighter.max_hp:,}{reserve} | 💡 {fighter.light}/{fighter.max_light} | "
        f"{status_text}"
    )


async def send_clash_embed(
    channel: discord.abc.Messageable,
    clash_number: int,
    left: FighterState,
    right: FighterState,
    left_card: CombatCard,
    right_card: CombatCard,
    outcome: ClashOutcome,
) -> discord.Message:
    if outcome.winner is None:
        result_text = "**Draw — both pages cancelled.**"
        colour = discord.Colour.dark_grey()
    elif outcome.dodged:
        result_text = (
            f"**{outcome.winner.member.display_name} won the clash**, but "
            f"{outcome.loser.member.display_name} dodged the attack."
        )
        colour = discord.Colour.blurple()
    else:
        result_text = (
            f"**{outcome.winner.member.display_name} won the clash** and dealt "
            f"**{outcome.damage:,} damage**."
        )
        colour = discord.Colour.red()

    summary_embed = discord.Embed(
        title=f"Clash {clash_number}",
        description=result_text,
        colour=colour,
    )
    summary_embed.add_field(
        name=f"{left.member.display_name} — {left_card.name}",
        value=(
            f"Roll: **{left_roll_display(outcome, left, left_card, right_card)}** | "
            f"Cost: {left_card.cost}\n{left_card.passive_name}: {left_card.passive_description}"
        ),
        inline=False,
    )
    summary_embed.add_field(
        name=f"{right.member.display_name} — {right_card.name}",
        value=(
            f"Roll: **{right_roll_display(outcome, right, left_card, right_card)}** | "
            f"Cost: {right_card.cost}\n{right_card.passive_name}: {right_card.passive_description}"
        ),
        inline=False,
    )
    summary_embed.add_field(
        name="Current condition",
        value=(
            f"**{left.member.display_name}:** {fighter_status_line(left)}\n"
            f"**{right.member.display_name}:** {fighter_status_line(right)}"
        ),
        inline=False,
    )
    if outcome.notes:
        summary_embed.add_field(name="Effects", value="\n".join(outcome.notes[-6:]), inline=False)

    # Discord supports multiple embeds in one message. This lets both selected
    # card arts appear under the clash result without creating extra messages.
    left_art_embed, left_file = build_card_art_embed(
        left_card,
        title=f"{left.member.display_name}'s Page — {left_card.name}",
        filename_prefix=f"clash_{clash_number}_left",
        colour=discord.Colour.blue(),
    )
    right_art_embed, right_file = build_card_art_embed(
        right_card,
        title=f"{right.member.display_name}'s Page — {right_card.name}",
        filename_prefix=f"clash_{clash_number}_right",
        colour=discord.Colour.red(),
    )

    embeds = [summary_embed, left_art_embed, right_art_embed]
    files = [file for file in (left_file, right_file) if file is not None]
    return await channel.send(embeds=embeds, files=files)


def left_roll_display(
    outcome: ClashOutcome,
    left: FighterState,
    left_card: CombatCard,
    right_card: CombatCard,
) -> int:
    if outcome.winner is None:
        return outcome.attacker_roll
    return outcome.attacker_roll if outcome.winner is left else outcome.defender_roll


def right_roll_display(
    outcome: ClashOutcome,
    right: FighterState,
    left_card: CombatCard,
    right_card: CombatCard,
) -> int:
    if outcome.winner is None:
        return outcome.defender_roll
    return outcome.attacker_roll if outcome.winner is right else outcome.defender_roll


class _PvEMember:
    def __init__(self, name: str, guild: object, user_id: int = -1):
        self.display_name = name
        self.name = name
        self.id = user_id
        self.guild = guild
        self.mention = f"**{name}**"


def build_pve_npc_fighter(spec: PvENPCSpec, guild: object) -> FighterState:
    member = _PvEMember(spec.name, guild, -1000 - list(PVE_NPCS).index(spec.key))
    weapon = WEAPONS_BY_ID[spec.weapon_id]
    outfit = OUTFITS_BY_ID[spec.outfit_id]
    player = {
        "rank": spec.rank, "weapon_id": spec.weapon_id, "outfit_id": spec.outfit_id,
        "trait_name": "", "passive_name": weapon.passive_name, "passive_description": weapon.passive_description,
        "hp": spec.max_hp, "max_hp": spec.max_hp,
    }
    draw = list(spec.deck)
    if weapon.unique_card_id and weapon.unique_card_id in CARDS_BY_ID:
        draw.append(weapon.unique_card_id)
    random.shuffle(draw)
    f = FighterState(
        member=member, player=player, hp=spec.max_hp, max_hp=spec.max_hp, base_max_hp=RANK_MAX_HP[spec.rank],
        healable_hp_cap=spec.max_hp, rank=spec.rank, weapon=weapon, outfit=outfit,
        light=RANK_STARTING_LIGHT[spec.rank], max_light=RANK_MAX_LIGHT[spec.rank], light_regen=RANK_LIGHT_REGEN[spec.rank],
        win_light_interval=RANK_WIN_LIGHT_INTERVAL[spec.rank], win_light_bonus=RANK_WIN_LIGHT_BONUS[spec.rank],
        draw_pile=draw, singleton=(len(spec.deck)==len(set(spec.deck))), persistent_hp_start=spec.max_hp, battle_start_hp=spec.max_hp,
    )
    if charge_build_active(f):
        f.charge = 4 if f.weapon.weapon_id in R_CORP_WEAPON_IDS else 0
    if any(cid in CARDS_BY_ID and card_has_tag(CARDS_BY_ID[cid], "ranged") for cid in spec.deck) or f.weapon.weapon_id in {"kalo_sottocapo_rifle", "myo_rabbit_blades"}:
        f.ammo_fragile = max(f.ammo_fragile, 2); f.ammo_burn = max(f.ammo_burn, 2)
    if f.weapon.weapon_id == "kalo_sottocapo_rifle":
        f.ammo_fragile += 1; f.ammo_burn += 1
    draw_until_hand(f)
    return f


async def pve_unlock(member: discord.Member, npc_key: str) -> None:
    async with database_lock:
        DB.execute(
            """INSERT INTO pve_unlocks(guild_id,user_id,npc_key,wins,unlocked_at) VALUES(?,?,?,?,?)
               ON CONFLICT(guild_id,user_id,npc_key) DO UPDATE SET wins=wins+1""",
            (member.guild.id, member.id, npc_key, 1, time.time()),
        )
        DB.commit()


async def pve_win_count(member: discord.Member, npc_key: str) -> int:
    async with database_lock:
        row = DB.execute("SELECT wins FROM pve_unlocks WHERE guild_id=? AND user_id=? AND npc_key=?", (member.guild.id, member.id, npc_key)).fetchone()
        return int(row["wins"]) if row else 0


async def pve_is_unlocked(member: discord.Member, npc_key: str) -> bool:
    async with database_lock:
        row = DB.execute("SELECT wins FROM pve_unlocks WHERE guild_id=? AND user_id=? AND npc_key=?", (member.guild.id, member.id, npc_key)).fetchone()
        return bool(row and int(row["wins"]) > 0)


async def equip_pve_deck(member: discord.Member, npc_key: str) -> Tuple[bool, str]:
    spec = PVE_NPCS.get(npc_key)
    if spec is None:
        return False, "Unknown PvE NPC."
    if not spec.unlock_deck:
        return False, "That entry is a training dummy and has no unlockable player deck or developer gear reward."
    player = await get_player(member)
    if rank_index(str(player["rank"])) < rank_index(spec.rank):
        return False, f"That reception is {spec.rank} Rank; your current rank is {player['rank']}."
    if not await pve_is_unlocked(member, npc_key):
        return False, "Defeat that NPC in PvE first to unlock their deck."
    if player_has_locked_deck(player):
        return False, "Your current signature weapon locks the normal five-card deck. Equip another weapon before loading a PvE deck."
    async with database_lock:
        DB.execute("DELETE FROM decks WHERE guild_id=? AND user_id=?", (member.guild.id, member.id))
        for slot, cid in enumerate(spec.deck, 1):
            DB.execute("INSERT INTO decks(guild_id,user_id,slot,card_id) VALUES(?,?,?,?)", (member.guild.id, member.id, slot, cid))
        DB.commit()
    if npc_key == "finn" and str(player["rank"]) == "S":
        return True, "Equipped **Grey Mediocracy** — Finn's S-rank Legendary ascension deck. E/D pages are upgraded in battle; Light can overflow to 40 with Grey +3 scene regeneration."
    return True, f"Equipped **{spec.name}**'s five-page deck."


async def build_fighter(member: discord.Member, mode: str) -> FighterState:
    player = await get_player(member)
    stored_deck = await get_deck(member)
    deck = locked_deck_for_player(player, stored_deck)
    grey_active = str(player["rank"]) == "S" and len(deck) == len(FINN_GREY_DECK) and set(deck) == set(FINN_GREY_DECK)
    player["grey_mediocracy_active"] = grey_active
    base_max_hp = int(player["max_hp"])
    weapon = weapon_for_player(player)
    outfit = outfit_for_player(player)
    bonus_hp = max(0, round(base_max_hp * outfit.max_hp_bonus_percent))
    max_hp = base_max_hp + bonus_hp
    base_current_hp = base_max_hp if mode == "spar" else int(player["hp"])
    starting_hp = min(max_hp, base_current_hp + bonus_hp)
    healable_hp_cap = max_hp if outfit.bonus_hp_healable else base_max_hp
    if outfit.outfit_id == "yujin_exhausted_coat":
        # Canonical Extreme Fatigue: Yujin starts at 25% HP. The huge reserve max HP
        # remains visible for low-HP scaling, but healing cannot exceed the battle's
        # initial exhausted HP. This is battle-local; changing decks/gear never edits
        # the saved persistent HP by itself.
        starting_hp = max(1, math.ceil(base_max_hp * 0.25))
        healable_hp_cap = starting_hp
    draw_pile = deck[:]
    if (
        weapon.unique_card_id
        and weapon.unique_card_id in CARDS_BY_ID
        and weapon.weapon_id not in {BLACK_SILENCE_WEAPON_ID, AGNA_WEAPON_ID, RITA_WEAPON_ID, KAYSEY_WEAPON_ID, "esther_proxy_blade", "hubert_proxy_gauntlets"}
    ):
        draw_pile.append(weapon.unique_card_id)
    if weapon.weapon_id == LUVRIA_WEAPON_ID:
        draw_pile.append(LUVRIA_HOPEFUL_TOMORROW_ID)
    if weapon.weapon_id == GRANHIER_WEAPON_ID:
        draw_pile.append(GRANHIER_AZURE_FLAME_ID)
    random.shuffle(draw_pile)
    rank = str(player["rank"])
    weapon_max_light_bonus, weapon_start_light_bonus, weapon_regen_bonus = weapon_light_bonuses(weapon.weapon_id)
    fighter = FighterState(
        member=member,
        player=player,
        hp=starting_hp,
        max_hp=max_hp,
        base_max_hp=base_max_hp,
        healable_hp_cap=healable_hp_cap,
        rank=rank,
        weapon=weapon,
        outfit=outfit,
        light=min(
            (GREY_MEDIOCRACY_MAX_LIGHT if grey_active else RANK_MAX_LIGHT[rank] + weapon_max_light_bonus),
            RANK_STARTING_LIGHT[rank] + weapon_start_light_bonus,
        ),
        max_light=(GREY_MEDIOCRACY_MAX_LIGHT if grey_active else RANK_MAX_LIGHT[rank] + weapon_max_light_bonus),
        light_regen=(3 if grey_active else RANK_LIGHT_REGEN[rank] + weapon_regen_bonus),
        win_light_interval=(2 if grey_active else RANK_WIN_LIGHT_INTERVAL[rank]),
        win_light_bonus=(2 if grey_active else RANK_WIN_LIGHT_BONUS[rank]),
        draw_pile=draw_pile,
        prescript_clash=random.randint(3, 8),
        singleton=(len(deck) == len(set(deck))),
        persistent_hp_start=int(player["hp"]),
        battle_start_hp=starting_hp,
    )
    fighter.grey_mediocracy = grey_active
    if grey_active:
        update_grey_mediocracy_state(fighter)
    if str(player.get("trait_name", "")) in {"Unpaid Hana Intern", "Emergency Quartermaster"}:
        fighter.light = min(fighter.max_light, fighter.light + 1)
    if weapon.weapon_id == PURPLE_TEAR_WEAPON_ID:
        fighter.purple_tear_stance = "offensive"
    if weapon.weapon_id == RED_MIST_WEAPON_ID:
        # Vertical is the always-available Red Mist signature; Manifest/Horizontal are generated later.
        pass
    if ammy_build_active(fighter) and weapon.weapon_id == AMMY_WEAPON_ID and outfit.outfit_id == AMMY_OUTFIT_ID:
        fighter.ammy_sheut_spirit = 1
        fighter.ammy_analysis = 1
    if agna_build_active(fighter):
        fighter.hexagrams = 0
        fighter.agna_thorns = 0
    if luvria_build_active(fighter):
        fighter.devoured_statuses = 2 if weapon.weapon_id == LUVRIA_WEAPON_ID and outfit.outfit_id == LUVRIA_OUTFIT_ID else 0
    if granhier_full_build(fighter):
        fighter.burn = 4
    if outfit.outfit_id == "patched_backstreet_coat":
        fighter.shield = max(1, math.ceil(shield_reference_hp(fighter) * 0.02))
    elif outfit.outfit_id == "office_vest":
        fighter.shield = max(1, math.ceil(shield_reference_hp(fighter) * 0.03))
    if outfit.outfit_id == "mei_liu_uniform":
        fighter.protection = 1
    elif outfit.outfit_id == "lowell_liu_coat":
        fighter.protection = 2
    # Any ranged build starts with a small magazine so it can fire before finding Reload.
    if any(cid in CARDS_BY_ID and card_has_tag(CARDS_BY_ID[cid], "ranged") for cid in deck) or weapon.weapon_id in {"kalo_sottocapo_rifle", "mikazuki_battleship", BLACK_SILENCE_WEAPON_ID, REXINIU_WEAPON_ID}:
        fighter.ammo_fragile = 1
        fighter.ammo_burn = 1
    if weapon.weapon_id == "kalo_sottocapo_rifle":
        fighter.ammo_fragile += 1
        fighter.ammo_burn += 1
    if str(player.get("trait_name", "")) in {"Thumb Ammunition Clerk", "Capo Ammunition Doctrine"}:
        fighter.ammo_fragile += 1
        fighter.ammo_burn += 1
    if rexiniu_build_active(fighter):
        fighter.rhino_marks = 2
        fighter.ammo_fragile = max(fighter.ammo_fragile, 2)
        fighter.ammo_burn = max(fighter.ammo_burn, 2)
    if charge_build_active(fighter):
        fighter.charge = 2 if str(player.get("trait_name", "")) == "WARP Battery Technician" else 0
        if weapon.weapon_id in R_CORP_WEAPON_IDS:
            fighter.charge = max(fighter.charge, 4)
    if weapon.weapon_id == "myo_rabbit_blades":
        fighter.ammo_fragile = max(fighter.ammo_fragile, 2)
        fighter.ammo_burn = max(fighter.ammo_burn, 2)
    if kaysey_build_active(fighter):
        fighter.elegance = 0
        fighter.desperation = 0
        fighter.kaysey_desperate = False
        fighter.kaysey_envy_finale_pending = False
        fighter.kaysey_true_evade_bonus = 0.0
    draw_until_hand(fighter)
    if weapon.weapon_id in {RED_MIST_WEAPON_ID, PURPLE_TEAR_WEAPON_ID} and weapon.unique_card_id:
        signature_id = weapon.unique_card_id
        if signature_id in fighter.draw_pile and signature_id not in fighter.hand:
            fighter.draw_pile.remove(signature_id)
            fighter.hand.append(signature_id)
    if outfit.outfit_id == "index_proselyte_mantle" and fighter.singleton:
        draw_cards(fighter, 1)
    return fighter


async def finalize_battle(
    channel: discord.abc.Messageable,
    left: FighterState,
    right: FighterState,
    mode: str,
    clashes: int,
) -> discord.Message:
    if left.hp == right.hp:
        winner = None
        loser = None
    elif left.hp > right.hp:
        winner, loser = left, right
    else:
        winner, loser = right, left

    if mode == "spar":
        left_reward = random.randint(SPAR_REWARD_MIN, SPAR_REWARD_MAX)
        right_reward = random.randint(SPAR_REWARD_MIN, SPAR_REWARD_MAX)
        if str(left.player.get("trait_name", "")) == "Unpaid Hana Intern":
            left_reward += 1
        if str(right.player.get("trait_name", "")) == "Unpaid Hana Intern":
            right_reward += 1
        left_balance = await add_reroll_credits(left.member, left_reward)
        right_balance = await add_reroll_credits(right.member, right_reward)
        reward_text = (
            f"🎟️ {left.member.mention} earned **{left_reward} Pool Ticket(s)** (balance: {left_balance}).\n"
            f"🎟️ {right.member.mention} earned **{right_reward} Pool Ticket(s)** (balance: {right_balance})."
        )
    else:
        def persistent_result_hp(fighter: FighterState) -> int:
            if fighter.outfit.outfit_id == "yujin_exhausted_coat":
                battle_damage = max(0, fighter.battle_start_hp - max(0, fighter.hp))
                return max(0, fighter.persistent_hp_start - battle_damage)
            return fighter.hp

        await set_player_hp(left.member, persistent_result_hp(left))
        await set_player_hp(right.member, persistent_result_hp(right))
        if mode == "battle":
            rewards = []
            for fighter in (left, right):
                amount = random.randint(BATTLE_POOL_REWARD_MIN, BATTLE_POOL_REWARD_MAX)
                balance = await add_reroll_credits(fighter.member, amount)
                unique_text = ""
                if random.random() < BATTLE_UNIQUE_TICKET_CHANCE:
                    ubal = await add_unique_tickets(fighter.member, 1)
                    unique_text = f" + **1 Unique Ticket** (unique: {ubal})"
                rewards.append(f"🎟️ {fighter.member.mention}: **{amount} Pool Tickets** (balance: {balance}){unique_text}")
            reward_text = "\n".join(rewards)
        else:
            rewards = []
            for fighter in (left, right):
                amount = random.randint(DEATHMATCH_POOL_REWARD_MIN, DEATHMATCH_POOL_REWARD_MAX)
                balance = await add_reroll_credits(fighter.member, amount)
                ubal = await add_unique_tickets(fighter.member, DEATHMATCH_UNIQUE_REWARD)
                rewards.append(f"☠️ {fighter.member.mention}: **{amount} Pool Tickets** + **1 Unique Ticket** (balances: {balance}/{ubal})")
            reward_text = "\n".join(rewards)

    # Arena XP is tracked locally and queued for optional manual Juniper sync.
    if winner is None:
        if mode == "spar":
            left_delta = right_delta = SPAR_DRAW_XP
        elif mode == "battle":
            left_delta = right_delta = BATTLE_DRAW_XP
        else:
            left_delta = right_delta = 0
        left_xp = await record_arena_xp_result(left.member, left_delta, mode, "draw")
        right_xp = await record_arena_xp_result(right.member, right_delta, mode, "draw")
        xp_text = (
            f"\n\n🏆 **Arena XP:** {left.member.mention} **+{left_delta}** (net {left_xp['net_xp']:+,}); "
            f"{right.member.mention} **+{right_delta}** (net {right_xp['net_xp']:+,})."
        )
    else:
        if mode == "spar":
            winner_delta, loser_delta = SPAR_WINNER_XP, SPAR_LOSER_XP
        elif mode == "battle":
            winner_delta, loser_delta = BATTLE_WINNER_XP, BATTLE_LOSER_XP
        else:
            winner_delta, loser_delta = DEATHMATCH_XP_TRANSFER, -DEATHMATCH_XP_TRANSFER
        winner_xp = await record_arena_xp_result(winner.member, winner_delta, mode, "win")
        loser_xp = await record_arena_xp_result(loser.member, loser_delta, mode, "loss")
        transfer_word = "transfer" if mode == "deathmatch" else "reward"
        xp_text = (
            f"\n\n🏆 **Arena XP {transfer_word}:** {winner.member.mention} **{winner_delta:+,} XP** "
            f"(net {winner_xp['net_xp']:+,}); {loser.member.mention} **{loser_delta:+,} XP** "
            f"(net {loser_xp['net_xp']:+,})."
        )

    knockout_text = ""
    if mode == "deathmatch":
        defeated = [fighter for fighter in (left, right) if fighter.hp <= 0]
        for fighter in defeated:
            # apply_damage establishes the five-minute persistent recovery timer.
            current = await get_player(fighter.member)
            if int(current["hp"]) > 0:
                result = await apply_damage(fighter.member, int(current["hp"]))
            else:
                result = DamageResult(
                    old_hp=0,
                    new_hp=0,
                    max_hp=fighter.max_hp,
                    rank=fighter.rank,
                    knocked_out=True,
                    already_knocked_out=False,
                    revive_at=time.time() + HEALTH_DEFEAT_MUTE_SECONDS,
                )
            success, error = await complete_health_knockout(
                fighter.member,
                result,
                reason="Defeated in a deathmatch",
            )
            if success:
                knockout_text += (
                    f"\n☠️ {fighter.member.mention} reached **0 HP**, was muted for "
                    "**5 minutes**, and will recover only after the timer ends."
                )
            else:
                knockout_text += f"\n⚠️ Could not complete knockout: {error}"

    if winner is None:
        result_title = "Battle ended in a draw"
        result_line = "Both fighters finished with equal HP."
        colour = discord.Colour.dark_grey()
    else:
        result_title = f"{winner.member.display_name} wins"
        if mode == "battle":
            result_line = (
                f"The medium battle stopped when {loser.member.display_name} reached "
                "the 50% HP safety limit."
            )
        elif mode == "spar":
            result_line = "The spar used temporary HP; nobody's real HP was damaged."
        else:
            result_line = f"{loser.member.display_name} was defeated in a deathmatch."
        colour = discord.Colour.gold()

    embed = discord.Embed(
        title=result_title,
        description=(
            f"{result_line}\n\n"
            f"**Clashes:** {clashes}\n"
            f"**{left.member.display_name}:** {left.hp:,}/{left.max_hp:,} HP\n"
            f"**{right.member.display_name}:** {right.hp:,}/{right.max_hp:,} HP"
            f"{knockout_text}\n\n{reward_text}{xp_text}"
        ),
        colour=colour,
    )
    embed.set_footer(
        text=f"This battle log will be cleared in {BATTLE_CLEANUP_DELAY} seconds."
    )
    return await channel.send(embed=embed)


async def run_automatic_battle(
    channel: discord.abc.Messageable,
    challenger: discord.Member,
    target: discord.Member,
    mode: str,
    challenge_message: Optional[discord.Message] = None,
) -> None:
    left = await build_fighter(challenger, mode)
    right = await build_fighter(target, mode)
    battle_messages: List[discord.Message] = []
    if challenge_message is not None:
        battle_messages.append(challenge_message)

    mode_titles = {
        "spar": "Friendly Spar",
        "battle": "Controlled Battle",
        "deathmatch": "Deathmatch",
    }
    description = (
        f"{challenger.mention} **vs** {target.mention}\n"
        f"Both fighters automatically play their 5-card decks; unique weapons may add a sixth exclusive card.\n"
        f"{challenger.display_name}: {left.light}/{left.max_light} starting Light, +{left.light_regen} each clash. "
        f"{target.display_name}: {right.light}/{right.max_light} starting Light, +{right.light_regen} each clash.\n"
        "Winning several clashes also restores bonus Light. Both selected card arts will be shown."
    )
    if mode == "spar":
        description += "\nThis uses temporary HP and awards 1–2 Pool Tickets to each participant."
    elif mode == "battle":
        description += "\nReal HP is used, but neither fighter can be reduced below 50% max HP."
    else:
        description += "\nReal HP is used. Reaching 0 HP causes the normal five-minute defeat mute."

    start_embed = discord.Embed(
        title=mode_titles[mode],
        description=description,
        colour=discord.Colour.dark_red() if mode == "deathmatch" else discord.Colour.blurple(),
    )
    start_embed.add_field(
        name=challenger.display_name,
        value=(
            f"{left.rank} Rank | {left.hp:,}/{left.max_hp:,} HP\n"
            f"Trait: {left.player['trait_name']}\n"
            f"Weapon: {left.weapon.name}\nOutfit: {left.outfit.name}"
        ),
    )
    start_embed.add_field(
        name=target.display_name,
        value=(
            f"{right.rank} Rank | {right.hp:,}/{right.max_hp:,} HP\n"
            f"Trait: {right.player['trait_name']}\n"
            f"Weapon: {right.weapon.name}\nOutfit: {right.outfit.name}"
        ),
    )
    start_embed.set_footer(
        text=f"The complete battle log will disappear {BATTLE_CLEANUP_DELAY} seconds after the result."
    )
    battle_messages.append(await channel.send(embed=start_embed))

    clashes = 0
    while clashes < BATTLE_MAX_CLASHES and not battle_has_ended(left, right, mode):
        clashes += 1
        left_card = choose_combat_card(left, right)
        right_card = choose_combat_card(right, left)
        outcome = resolve_clash(
            left,
            right,
            left_card,
            right_card,
            mode,
            challenger.guild.id,
        )
        clash_message = await send_clash_embed(
            channel,
            clashes,
            left,
            right,
            left_card,
            right_card,
            outcome,
        )
        battle_messages.append(clash_message)
        await asyncio.sleep(BATTLE_MESSAGE_DELAY)

    battle_messages.append(await finalize_battle(channel, left, right, mode, clashes))
    asyncio.create_task(delete_battle_messages_later(battle_messages))


async def start_accepted_battle(
    interaction: discord.Interaction,
    challenge: BattleChallenge,
) -> None:
    guild = interaction.guild
    if guild is None:
        clear_battle_reservations(challenge)
        return

    challenger = guild.get_member(challenge.challenger_id)
    target = guild.get_member(challenge.target_id)
    channel = guild.get_channel(challenge.channel_id) or interaction.channel
    clear_battle_reservations(challenge)

    if challenger is None or target is None or channel is None:
        if interaction.channel is not None:
            await interaction.channel.send("The battle could not start because a participant or channel disappeared.")
        return

    if guild.id in active_battle_guilds:
        await channel.send("Another automatic battle is already running in this server.")
        return

    active_battle_guilds.add(guild.id)
    active_battle_users.add(battle_user_key(guild.id, challenger.id))
    active_battle_users.add(battle_user_key(guild.id, target.id))
    try:
        await run_automatic_battle(
            channel,
            challenger,
            target,
            challenge.mode,
            challenge_message=interaction.message,
        )
    except Exception as exc:
        await channel.send(f"⚠️ The automatic battle stopped because of an error: `{type(exc).__name__}: {exc}`")
        raise
    finally:
        active_battle_guilds.discard(guild.id)
        active_battle_users.discard(battle_user_key(guild.id, challenger.id))
        active_battle_users.discard(battle_user_key(guild.id, target.id))


async def create_battle_challenge(
    ctx: commands.Context,
    target: discord.Member,
    mode: str,
) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    if target.bot:
        await ctx.send("Bots cannot participate in this battle system.")
        return
    if target.id == ctx.author.id:
        await ctx.send("You cannot challenge yourself.")
        return

    author_key = battle_user_key(ctx.guild.id, ctx.author.id)
    target_key = battle_user_key(ctx.guild.id, target.id)
    if (
        author_key in active_battle_users
        or target_key in active_battle_users
        or author_key in pending_battle_users
        or target_key in pending_battle_users
    ):
        await ctx.send("One of those members already has an active or pending battle.")
        return

    if ctx.guild.id in active_battle_guilds:
        await ctx.send("Another automatic battle is already running in this server.")
        return

    author_player = await get_player(ctx.author)
    target_player = await get_player(target)
    if author_player["knocked_out_until"] is not None or target_player["knocked_out_until"] is not None:
        await ctx.send("A defeated member cannot enter a battle until their recovery timer ends.")
        return

    if mode == "battle":
        for member, player in ((ctx.author, author_player), (target, target_player)):
            if int(player["hp"]) <= math.ceil(int(player["max_hp"]) * 0.50):
                await ctx.send(
                    f"{member.mention} must be above **50% HP** before starting a controlled battle."
                )
                return

    challenge = BattleChallenge(
        guild_id=ctx.guild.id,
        channel_id=ctx.channel.id,
        challenger_id=ctx.author.id,
        target_id=target.id,
        mode=mode,
        created_at=time.time(),
    )
    pending_battle_users.add(author_key)
    pending_battle_users.add(target_key)

    labels = {
        "spar": "a friendly spar",
        "battle": "a controlled battle to 50% HP",
        "deathmatch": "a deathmatch",
    }
    view = BattleChallengeView(challenge)
    message = await ctx.send(
        f"⚔️ {target.mention}, {ctx.author.mention} challenged you to **{labels[mode]}**. "
        f"Accept or decline within {BATTLE_CHALLENGE_TIMEOUT} seconds.",
        view=view,
        allowed_mentions=discord.AllowedMentions(users=True),
    )
    view.message = message


@bot.command(name="spar")
@commands.guild_only()
async def spar(ctx: commands.Context, target: discord.Member) -> None:
    await create_battle_challenge(ctx, target, "spar")


@bot.command(name="battle")
@commands.guild_only()
async def battle_command(ctx: commands.Context, target: discord.Member) -> None:
    await create_battle_challenge(ctx, target, "battle")


@bot.command(name="deathmatch", aliases=["deathbattle"])
@commands.guild_only()
async def deathmatch(ctx: commands.Context, target: discord.Member) -> None:
    await create_battle_challenge(ctx, target, "deathmatch")


@bot.command(name="deck")
@commands.guild_only()
async def deck_command(
    ctx: commands.Context,
    target: Optional[discord.Member] = None,
) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    target = target or ctx.author
    player = await get_player(target)
    stored_deck = await get_deck(target)
    deck = locked_deck_for_player(player, stored_deck)
    grey_deck = str(player["rank"]) == "S" and len(deck) == len(FINN_GREY_DECK) and set(deck) == set(FINN_GREY_DECK)
    player["grey_mediocracy_active"] = grey_deck
    lines: List[str] = []
    if grey_deck:
        lines.append("⚪ **Grey Mediocracy — Legendary Finn Ascension:** Light can overflow to 40 with +3 Light per scene and +2 every two clash wins. Crossing 10 awakens Shin; reaching 15/22/30 Light forges up to 3 persistent Mang rings. E/D pages become S-rank pages, and Preparation costs 30 Light.")
    art_entries: List[Tuple[discord.Embed, Optional[discord.File]]] = []

    for slot, card_id in enumerate(deck, start=1):
        card = CARDS_BY_ID.get(card_id)
        if card is None:
            lines.append(f"`{slot:02d}` ⚠️ Unknown page `{card_id}`")
            continue
        shown = card_for_player_preview(card, player)
        improvement = " 🔺" if "agna_improved" in shown.tags else (" 𓂀" if shown is not card else "")
        lines.append(
            f"`{slot:02d}` **{shown.name}**{improvement} — {shown.cost} Light | Clash {shown.clash_bonus:+d} | "
            f"DMG {shown.damage_multiplier*100:.0f}% | Block {shown.block_percent:.0%} | Evade {shown.dodge_percent:.0%} | CD {card_cooldown_turns(shown)}\n"
            f"↳ **{shown.passive_name}:** {shown.passive_description}"
        )
        art_entries.append(build_card_art_embed(
            shown, title=f"Slot {slot} — {shown.name}", filename_prefix=f"deck_{target.id}_slot_{slot}", colour=discord.Colour.blurple(),
        ))

    weapon = weapon_for_player(player)
    unique_card = None
    if weapon.unique_card_id and weapon.unique_card_id in CARDS_BY_ID:
        unique_card = CARDS_BY_ID[weapon.unique_card_id]
        unique_label = "The Sheut ⇄ Analysis Counterattack" if unique_card.card_id == AMMY_STANCE_CARD_ID else unique_card.name
        condition = ""
        if weapon.weapon_id == BLACK_SILENCE_WEAPON_ID:
            condition = " | Generated after full 9-page arsenal rotation"
        elif weapon.weapon_id == AGNA_WEAPON_ID:
            condition = " | Generated only at 30 Hexagrams"
        elif weapon.weapon_id == RITA_WEAPON_ID:
            condition = " | 20 self-Bleed; alternates with Rush Forward"
        shown_unique = card_for_player_preview(unique_card, player)
        lines.append(
            f"`{len(deck)+1:02d}` **{unique_label}** — {shown_unique.cost} Light | Clash {shown_unique.clash_bonus:+d} | "
            f"DMG {shown_unique.damage_multiplier*100:.0f}% | Block {shown_unique.block_percent:.0%} | Evade {shown_unique.dodge_percent:.0%} | CD {card_cooldown_turns(shown_unique)}{condition}\n"
            f"↳ **{shown_unique.passive_name}:** {shown_unique.passive_description}"
        )
        art_entries.append(build_card_art_embed(unique_card, title=f"Weapon Signature — {unique_card.name}", filename_prefix=f"deck_{target.id}_weapon_signature", colour=discord.Colour.gold()))

    if weapon.weapon_id == LUVRIA_WEAPON_ID:
        hope = CARDS_BY_ID[LUVRIA_HOPEFUL_TOMORROW_ID]
        lines.append(f"`SP` **{hope.name}** — 0 Light | Clash {hope.clash_bonus:+d} | DMG {hope.damage_multiplier*100:.0f}% | Block {hope.block_percent:.0%} | Evade {hope.dodge_percent:.0%} | CD {card_cooldown_turns(hope)}\n↳ **{hope.passive_name}:** {hope.passive_description}")
        art_entries.append(build_card_art_embed(hope, title=f"Luvria Special — {hope.name}", filename_prefix=f"deck_{target.id}_luvrias_hope", colour=discord.Colour.purple()))

    if weapon.weapon_id == RITA_WEAPON_ID:
        for tag, cid in (("SP", RITA_RUSH_FORWARD_ID), ("EGO", RITA_EGO_ID), ("CHAIN", RITA_AND_OVER_ID)):
            special = CARDS_BY_ID[cid]
            lines.append(
                f"`{tag}` **{special.name}** — {special.cost} Light | Clash {special.clash_bonus:+d} | DMG {special.damage_multiplier*100:.0f}% | Block {special.block_percent:.0%} | Evade {special.dodge_percent:.0%} | CD {card_cooldown_turns(special)}\n"
                f"↳ **{special.passive_name}:** {special.passive_description}"
            )
            art_entries.append(build_card_art_embed(special, title=f"Rita Special — {special.name}", filename_prefix=f"deck_{target.id}_rita_{cid}", colour=discord.Colour.dark_red()))
    elif weapon.weapon_id == GRANHIER_WEAPON_ID:
        special = CARDS_BY_ID[GRANHIER_AZURE_FLAME_ID]
        lines.append(
            f"`SP` **{special.name}** — {special.cost} Light | Clash {special.clash_bonus:+d} | DMG {special.damage_multiplier*100:.0f}% | Block {special.block_percent:.0%} | Evade {special.dodge_percent:.0%} | CD {card_cooldown_turns(special)}\n"
            f"↳ **{special.passive_name}:** {special.passive_description}"
        )
        art_entries.append(build_card_art_embed(special, title=f"Granhier Special — {special.name}", filename_prefix=f"deck_{target.id}_granhier_azure", colour=discord.Colour.blue()))

    if weapon.weapon_id == BLACK_SILENCE_WEAPON_ID:
        lines.append("🔇 **Locked Arsenal:** use all 9 Workshop/Durandal pages once; Furioso is then generated with overwhelming priority.")
        lines.append("🔄 Furioso resets the cycle. Mook Workshop is part of the required nine-page rotation.")
    elif weapon.weapon_id == AGNA_WEAPON_ID:
        lines.append("🔺 **Hexagrams:** pages build 0–30 Hexagrams. Every stack converts 1% of ordinary defence into unpierceable True Armour (max 30%); 15+ enables one-third damage on lost clashes; 30 generates Hollow Point.")
        lines.append("🌵 **Thorns:** Block techniques build retaliation stacks. Agna cycles Geon/Gon/Gam/Ri despite not belonging to Hana.")
    elif weapon.weapon_id == RED_MIST_WEAPON_ID:
        lines.append("`G1` **Manifest E.G.O** — generated after 5 clashes; single-use")
        lines.append("`G2` **Great Split: Horizontal** — unlocked only after E.G.O manifests")
    elif weapon.weapon_id == PURPLE_TEAR_WEAPON_ID:
        lines.append("🟣 **Defensive alternate deck:** " + ", ".join(CARDS_BY_ID[c].name for c in PURPLE_TEAR_DEFENSIVE_DECK))
        lines.append("🟪 Stance swaps automatically every 4 clashes.")
    elif weapon.weapon_id == XIAO_WEAPON_ID:
        lines.append("🔥 **Manifest E.G.O — Iron Lotus** is generated after 5 clashes or at 8+ enemy Burn.")
        lines.append("🐉 After manifestation the pool is replaced by Xiao's E.G.O pages + Raging Storm: Love.")
    elif weapon.weapon_id == ZENA_WEAPON_ID:
        lines.append("⚖️ **Raid identity deck:** Thin Line / Line / Thick Line / Bird Cage / Shockwave.")
    elif weapon.weapon_id == BARAL_WEAPON_ID:
        lines.append("💉 **Raid identity deck:** Consume / Trail / Serum K / Serum R / Serum W / Trisereum Cocktail.")
    elif weapon.weapon_id == RITA_WEAPON_ID:
        lines.append("⛓️ **Silver Chain:** your normal five-card deck stays editable. Want a Taste of this Chain?, Head-to-Head and Now Die form the improved Rusted Chain route; Thumb pages form a separate improved ranged route. **Up... requires and consumes 18 self-Bleed; Rush Forward requires 24.** Full set heals 1.5% per completed action and resists 75% of Bleed damage.")
    elif weapon.weapon_id == GRANHIER_WEAPON_ID:
        lines.append("🔵 **Azure Dragon:** the Dragon Claw upgrades B-rank Liu pages to controlled S-rank versions. Full set is Burn-immune; Azure Flame caps at 30 and its clash/damage scaling is bounded.")

    def split_deck_summary(entries: List[str], limit: int = 3600) -> List[str]:
        chunks: List[str] = []
        current: List[str] = []
        length = 0
        for entry in entries:
            extra = len(entry) + (2 if current else 0)
            if current and length + extra > limit:
                chunks.append("\n\n".join(current))
                current = [entry]
                length = len(entry)
            else:
                current.append(entry)
                length += extra
        if current:
            chunks.append("\n\n".join(current))
        return chunks or ["No pages."]

    summary_chunks = split_deck_summary(lines)
    summary_embeds = [
        discord.Embed(
            title=((f"{target.display_name}'s Grey Mediocracy — Legendary" if grey_deck else f"{target.display_name}'s Deck") + (f" — {index+1}/{len(summary_chunks)}" if len(summary_chunks) > 1 else "")),
            description=chunk,
            colour=discord.Colour.blurple(),
        )
        for index, chunk in enumerate(summary_chunks)
    ]
    summary_embed = summary_embeds[0]
    footer_text = (f"Rank: {player['rank']} | " + ("Signature locked deck" if player_has_locked_deck(player) else "Five normal slots") + (" + weapon/special pages." if unique_card or weapon.weapon_id in {LUVRIA_WEAPON_ID, RITA_WEAPON_ID, GRANHIER_WEAPON_ID} else ".") + (" Equip another weapon to edit your saved five-card deck." if player_has_locked_deck(player) else f" Up to {MAX_CARD_COPIES} copies per normal card. Use !setcard <slot> <card name>."))
    for embed in summary_embeds:
        embed.set_footer(text=footer_text)
    for embed in summary_embeds:
        await ctx.send(embed=embed)

    # Art is sent separately in legal batches. This remains safe even for long locked
    # arsenals and newly generated identity pages.
    for index in range(0, len(art_entries), 10):
        chunk = art_entries[index:index+10]
        await ctx.send(embeds=[e for e, _ in chunk], files=[f for _, f in chunk if f is not None])


@bot.command(name="cards", aliases=["cardpool"])
@commands.guild_only()
async def cards_command(ctx: commands.Context) -> None:
    """Open an interactive card browser and five-slot deck builder."""
    if not isinstance(ctx.author, discord.Member):
        return
    player = await get_player(ctx.author)
    deck = await get_deck(ctx.author)
    view = CardSelectionView(ctx.author, player, deck)
    message = await ctx.send(embed=view.build_embed(), view=view)
    view.message = message


@bot.command(name="card")
@commands.guild_only()
async def card_command(ctx: commands.Context, *, card_name: str) -> None:
    card = find_card(card_name)
    if card is None:
        await ctx.send("I could not find that card. Use `!cards` to see the available names.")
        return

    shown = card
    if isinstance(ctx.author, discord.Member):
        player = await get_player(ctx.author)
        shown = card_for_player_preview(card, player)
    embed = discord.Embed(
        title=f"{shown.name} — {shown.rank} Rank" + (" — 𓂀 IMPROVED" if shown is not card else ""),
        description=(
            f"**Cost:** {shown.cost} Light\n"
            f"**Cooldown:** {card_cooldown_turns(shown)} completed action(s)\n"
            f"**Clash bonus:** +{shown.clash_bonus}\n"
            f"**Damage modifier:** {shown.damage_multiplier:.0%}\n"
            f"**Block:** {shown.block_percent:.0%}\n"
            f"**Dodge:** {shown.dodge_percent:.0%}\n\n"
            f"**{shown.passive_name}**\n{shown.passive_description}"
        ),
        colour=discord.Colour.orange(),
    )
    art = card_art_path(shown)
    if art.exists():
        file = discord.File(art, filename=art.name)
        embed.set_image(url=f"attachment://{art.name}")
        await ctx.send(embed=embed, file=file)
    else:
        await ctx.send(embed=embed)


@bot.command(name="setcard", aliases=["deckset"])
@commands.guild_only()
async def setcard_command(
    ctx: commands.Context,
    slot: int,
    *,
    card_name: str,
) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    card = find_card(card_name)
    if card is None:
        await ctx.send("I could not find that card. Use `!cards` for exact names.")
        return
    success, message = await replace_deck_card(ctx.author, slot, card)
    await ctx.send(("✅ " if success else "⚠️ ") + message)


@bot.command(name="rerolltrait", aliases=["rerollpassive", "reroll", "rolltrait"])
@commands.guild_only()
async def rerolltrait_command(ctx: commands.Context, count: int = 1) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    count = max(1, min(MAX_MULTI_ROLL, count))
    success, best_or_error, results = await roll_traits_for(ctx.author, count=count, unique=False)
    if not success:
        await ctx.send(best_or_error)
        return
    player = await get_player(ctx.author)
    lines = [f"• **{t.tier} — {t.name}** — {t.passive_name}" for t in results]
    embed = discord.Embed(
        title=f"Trait Roll ×{count}",
        description="\n".join(lines) + f"\n\n⭐ Equipped best result: **{best_or_error}**\n🎟️ Pool Tickets left: **{int(player['reroll_credits'] or 0)}**",
        colour=trait_colour(max(results, key=lambda t: list(TRAIT_TIER_WEIGHTS).index(t.tier)).tier),
    )
    embed.set_footer(text="Every rolled trait is saved. Use !traits and !equiptrait <name>.")
    await ctx.send(embed=embed)


async def send_gear_roll_embed(ctx: commands.Context, item_type: str, results, unique: bool) -> None:
    player = await get_player(ctx.author)
    rarity_order = {"Common": 0, "Rare": 1, "Very Rare": 2, "Legendary": 3, "Mythic": 4}
    best = max(results, key=lambda i: (rarity_order.get(i.rarity, 0), rank_index(i.rank)))
    lines = []
    for item in results:
        extra = ""
        unique_card_id = getattr(item, "unique_card_id", None)
        if unique_card_id and unique_card_id in CARDS_BY_ID:
            extra = f" • +{CARDS_BY_ID[unique_card_id].name}"
        lines.append(f"• **{item.rarity} — {item.name}** ({item.rank}){extra}")
    ticket_name = "Unique Tickets" if unique else "Pool Tickets"
    ticket_value = int(player['unique_tickets'] or 0) if unique else int(player['reroll_credits'] or 0)
    embed = discord.Embed(
        title=f"{'Unique ' if unique else ''}{item_type.title()} Roll ×{len(results)}",
        description="\n".join(lines) + f"\n\n⭐ Equipped best result: **{best.name}**\n🎟️ {ticket_name} left: **{ticket_value}**",
        colour=trait_colour(best.rarity),
    )
    embed.set_footer(text="All results are saved in !inventory.")
    await ctx.send(embed=embed)


@bot.command(name="rollweapon", aliases=["weaponroll", "rollwep"])
@commands.guild_only()
async def rollweapon_command(ctx: commands.Context, count: int = 1) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    count = max(1, min(MAX_MULTI_ROLL, count))
    success, error_or_best, results = await roll_gear_batch(ctx.author, "weapon", count=count, unique=False)
    if not success:
        await ctx.send(error_or_best)
        return
    await send_gear_roll_embed(ctx, "weapon", results, False)


@bot.command(name="rolloutfit", aliases=["outfitroll", "rollarmor", "rollarmour"])
@commands.guild_only()
async def rolloutfit_command(ctx: commands.Context, count: int = 1) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    count = max(1, min(MAX_MULTI_ROLL, count))
    success, error_or_best, results = await roll_gear_batch(ctx.author, "outfit", count=count, unique=False)
    if not success:
        await ctx.send(error_or_best)
        return
    await send_gear_roll_embed(ctx, "outfit", results, False)


@bot.command(name="unique", aliases=["uniqueroll", "rollunique"])
@commands.guild_only()
async def unique_roll_command(ctx: commands.Context, category: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    kind = category.lower().strip()
    if kind in {"weapon", "wep"}:
        success, error_or_best, results = await roll_gear_batch(ctx.author, "weapon", 1, unique=True)
        if not success:
            await ctx.send(error_or_best)
            return
        await send_gear_roll_embed(ctx, "weapon", results, True)
    elif kind in {"outfit", "armor", "armour"}:
        success, error_or_best, results = await roll_gear_batch(ctx.author, "outfit", 1, unique=True)
        if not success:
            await ctx.send(error_or_best)
            return
        await send_gear_roll_embed(ctx, "outfit", results, True)
    elif kind in {"trait", "personality", "passive"}:
        success, best_or_error, results = await roll_traits_for(ctx.author, 1, unique=True)
        if not success:
            await ctx.send(best_or_error)
            return
        trait = results[0]
        player = await get_player(ctx.author)
        embed = discord.Embed(
            title=f"Unique Trait Roll — {trait.tier}",
            description=f"**{trait.name}**\n{trait.description}\n\n**{trait.passive_name}**\n{trait.passive_description}\n\n🎟️ Unique Tickets left: **{int(player['unique_tickets'] or 0)}**",
            colour=trait_colour(trait.tier),
        )
        await ctx.send(embed=embed)
    else:
        await ctx.send("Use `!unique weapon`, `!unique outfit`, or `!unique trait`.")


class InventoryView(discord.ui.View):
    PAGE_SIZE = 12

    def __init__(
        self,
        owner: discord.Member,
        player: dict,
        gear_rows: List[dict],
        trait_rows: List[dict],
        *,
        category: str = "weapons",
    ):
        super().__init__(timeout=180)
        self.owner = owner
        self.player = player
        self.category = category
        self.page = 0
        self.message: Optional[discord.Message] = None
        rarity = RARITY_SORT_ORDER

        weapons = []
        outfits = []
        for row in gear_rows:
            item_type = str(row.get("item_type", ""))
            item_id = str(row.get("item_id", ""))
            quantity = int(row.get("quantity", 0) or 0)
            item = WEAPONS_BY_ID.get(item_id) if item_type == "weapon" else OUTFITS_BY_ID.get(item_id)
            if item is None:
                continue
            entry = (item, quantity)
            (weapons if item_type == "weapon" else outfits).append(entry)
        weapons.sort(key=lambda pair: (-rarity.get(pair[0].rarity, 0), -rank_index(pair[0].rank), pair[0].name.lower()))
        outfits.sort(key=lambda pair: (-rarity.get(pair[0].rarity, 0), -rank_index(pair[0].rank), pair[0].name.lower()))

        traits = []
        for row in trait_rows:
            trait = TRAITS_BY_NAME.get(str(row.get("trait_name", "")))
            if trait is not None:
                traits.append((trait, int(row.get("quantity", 0) or 0)))
        traits.sort(key=lambda pair: (-rarity.get(pair[0].tier, 0), pair[0].name.lower()))
        self.entries = {"weapons": weapons, "outfits": outfits, "traits": traits}
        self._sync_buttons()

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner.id:
            await interaction.response.send_message("This inventory belongs to another player.", ephemeral=True)
            return False
        return True

    def total_pages(self) -> int:
        count = len(self.entries[self.category])
        return max(1, math.ceil(count / self.PAGE_SIZE))

    def _sync_buttons(self) -> None:
        pages = self.total_pages()
        self.page = max(0, min(self.page, pages - 1))
        self.prev_page.disabled = self.page <= 0
        self.next_page.disabled = self.page >= pages - 1
        self.weapons_button.disabled = self.category == "weapons"
        self.outfits_button.disabled = self.category == "outfits"
        self.traits_button.disabled = self.category == "traits"

    def build_embed(self) -> discord.Embed:
        self._sync_buttons()
        title_map = {"weapons": "Weapons", "outfits": "Outfits", "traits": "Traits"}
        icon_map = {"weapons": "⚔️", "outfits": "🥼", "traits": "🧬"}
        all_entries = self.entries[self.category]
        start = self.page * self.PAGE_SIZE
        page_entries = all_entries[start:start + self.PAGE_SIZE]
        lines: List[str] = []
        equipped_weapon = str(player_value(self.player, "weapon_id", "office_baton") or "office_baton")
        equipped_outfit = str(player_value(self.player, "outfit_id", "threadbare_office_suit") or "threadbare_office_suit")
        equipped_trait = str(player_value(self.player, "trait_name", "") or "")
        if self.category == "weapons":
            for item, quantity in page_entries:
                marker = " **[EQUIPPED]**" if item.weapon_id == equipped_weapon else ""
                lines.append(f"• **{item.rarity} — {item.name}** ×{quantity} — {item.rank} Rank{marker}")
        elif self.category == "outfits":
            for item, quantity in page_entries:
                marker = " **[EQUIPPED]**" if item.outfit_id == equipped_outfit else ""
                lines.append(f"• **{item.rarity} — {item.name}** ×{quantity} — {item.rank} Rank{marker}")
        else:
            for trait, quantity in page_entries:
                marker = " **[EQUIPPED]**" if trait.name == equipped_trait else ""
                lines.append(f"• **{trait.tier} — {trait.name}** ×{quantity}{marker} — {trait.passive_name}")
        if not lines:
            lines = [f"No saved {title_map[self.category].lower()}."]
        embed = discord.Embed(
            title=f"{icon_map[self.category]} {self.owner.display_name}'s Inventory — {title_map[self.category]}",
            description="\n".join(lines),
            colour=discord.Colour.dark_gold(),
        )
        embed.set_footer(
            text=f"Page {self.page + 1}/{self.total_pages()} • Sorted Mythic → Common. Use !equipweapon / !equipoutfit / !equiptrait."
        )
        return embed

    async def _switch(self, interaction: discord.Interaction, category: Optional[str] = None, delta: int = 0) -> None:
        if category is not None:
            self.category = category
            self.page = 0
        else:
            self.page += delta
        self._sync_buttons()
        await interaction.response.edit_message(embed=self.build_embed(), view=self)

    @discord.ui.button(label="Weapons", emoji="⚔️", style=discord.ButtonStyle.primary, row=0)
    async def weapons_button(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._switch(interaction, "weapons")

    @discord.ui.button(label="Outfits", emoji="🥼", style=discord.ButtonStyle.primary, row=0)
    async def outfits_button(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._switch(interaction, "outfits")

    @discord.ui.button(label="Traits", emoji="🧬", style=discord.ButtonStyle.primary, row=0)
    async def traits_button(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._switch(interaction, "traits")

    @discord.ui.button(label="Previous", emoji="◀️", style=discord.ButtonStyle.secondary, row=1)
    async def prev_page(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._switch(interaction, delta=-1)

    @discord.ui.button(label="Next", emoji="▶️", style=discord.ButtonStyle.secondary, row=1)
    async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._switch(interaction, delta=1)

    async def on_timeout(self) -> None:
        for child in self.children:
            if isinstance(child, discord.ui.Button):
                child.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


async def send_inventory_view(ctx: commands.Context, *, category: str = "weapons") -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    player = await get_player(ctx.author)
    rows = await get_gear_inventory(ctx.author)
    trait_rows = await get_trait_inventory(ctx.author)
    view = InventoryView(ctx.author, player, rows, trait_rows, category=category)
    message = await ctx.send(embed=view.build_embed(), view=view)
    view.message = message


@bot.command(name="traits", aliases=["traitstorage", "traitinventory"])
@commands.guild_only()
async def traits_command(ctx: commands.Context) -> None:
    await send_inventory_view(ctx, category="traits")


@bot.command(name="equiptrait", aliases=["usetrait", "traituse"])
@commands.guild_only()
async def equiptrait_command(ctx: commands.Context, *, trait_name: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    success, message = await equip_trait_from_inventory(ctx.author, trait_name)
    await ctx.send(("✅ " if success else "⚠️ ") + message)


@bot.command(name="preset", aliases=["presets", "buildpreset", "loadoutpreset"])
@commands.guild_only()
async def preset_command(ctx: commands.Context, action: str = "list", slot: Optional[int] = None, *, name: str = "") -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    action = action.strip().lower()
    if action in {"list", "show", "ls"}:
        rows = await list_build_presets(ctx.author)
        if not rows:
            await ctx.send(f"No build presets saved. Use `!preset save 1 My Build` — up to **{MAX_BUILD_PRESETS}** slots.")
            return
        lines: List[str] = []
        for row in rows:
            weapon = WEAPONS_BY_ID.get(str(row["weapon_id"]))
            outfit = OUTFITS_BY_ID.get(str(row["outfit_id"]))
            try:
                cards = [CARDS_BY_ID[c].name for c in json.loads(str(row["cards_json"])) if c in CARDS_BY_ID]
            except Exception:
                cards = ["<corrupt deck>"]
            lines.append(f"`{int(row['preset_slot']):02d}` **{row['name']}** — {weapon.name if weapon else row['weapon_id']} / {outfit.name if outfit else row['outfit_id']} / {row['trait_name']}\n↳ " + ", ".join(cards))
        chunks: List[str] = []
        current: List[str] = []
        current_length = 0
        for line in lines:
            extra = len(line) + 2
            if current and current_length + extra > 3600:
                chunks.append("\n\n".join(current)); current = [line]; current_length = len(line)
            else:
                current.append(line); current_length += extra
        if current:
            chunks.append("\n\n".join(current))
        for idx, chunk in enumerate(chunks):
            embed = discord.Embed(title=f"{ctx.author.display_name}'s Build Presets" + (f" — {idx+1}/{len(chunks)}" if len(chunks) > 1 else ""), description=chunk, colour=discord.Colour.dark_teal())
            embed.set_footer(text="Save: !preset save <1-20> <name> • Load: !preset load <slot> • Delete: !preset delete <slot>")
            await ctx.send(embed=embed)
        return
    if slot is None:
        await ctx.send("Use `!preset save <slot> [name]`, `!preset load <slot>`, `!preset delete <slot>`, or `!preset list`.")
        return
    if action in {"save", "set"}:
        ok, message = await save_build_preset(ctx.author, slot, name)
    elif action in {"load", "use", "equip"}:
        ok, message = await load_build_preset(ctx.author, slot)
    elif action in {"delete", "del", "remove"}:
        ok, message = await delete_build_preset(ctx.author, slot)
    else:
        await ctx.send("Unknown preset action. Use save, load, delete, or list.")
        return
    await ctx.send(("✅ " if ok else "⚠️ ") + message)


@bot.command(name="inventory", aliases=["inv", "bag"])
@commands.guild_only()
async def inventory_command(ctx: commands.Context) -> None:
    await send_inventory_view(ctx, category="weapons")


@bot.command(name="equipweapon", aliases=["weaponequip", "useweapon"])
@commands.guild_only()
async def equipweapon_command(ctx: commands.Context, *, weapon_name: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    item = find_weapon(weapon_name)
    if item is None:
        await ctx.send("I could not find that weapon. Use `!inventory` for saved names.")
        return
    success, message = await equip_inventory_item(ctx.author, "weapon", item.weapon_id)
    await ctx.send(("✅ " if success else "⚠️ ") + message)


@bot.command(name="equipoutfit", aliases=["outfitequip", "useoutfit", "equiparmor", "equiparmour"])
@commands.guild_only()
async def equipoutfit_command(ctx: commands.Context, *, outfit_name: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    item = find_outfit(outfit_name)
    if item is None:
        await ctx.send("I could not find that outfit. Use `!inventory` for saved names.")
        return
    success, message = await equip_inventory_item(ctx.author, "outfit", item.outfit_id)
    await ctx.send(("✅ " if success else "⚠️ ") + message)


@bot.command(name="gear", aliases=["equipment", "loadout"])
@commands.guild_only()
async def gear_command(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    player = await get_player(ctx.author)
    weapon = weapon_for_player(player)
    outfit = outfit_for_player(player)
    embed = discord.Embed(
        title=f"{ctx.author.display_name}'s Equipment",
        description=f"**Rank:** {player['rank']} | **Credits:** {int(player['reroll_credits'] or 0)}",
        colour=discord.Colour.dark_gold(),
    )
    weapon_text = (
        f"**{weapon.rarity} — {weapon.name}**\n"
        f"Damage ×{weapon.damage_multiplier:.2f} | Clash {weapon.clash_bonus:+d}\n"
        f"**{weapon.passive_name}:** {weapon.passive_description}"
    )
    if weapon.unique_card_id and weapon.unique_card_id in CARDS_BY_ID:
        weapon_text += f"\n**Sixth card:** {CARDS_BY_ID[weapon.unique_card_id].name}"
    embed.add_field(name="Weapon", value=weapon_text, inline=False)
    embed.add_field(
        name="Outfit",
        value=(
            f"**{outfit.rarity} — {outfit.name}**\n"
            f"Block +{outfit.block_percent:.0%} | Dodge +{outfit.dodge_percent:.0%}\n"
            + (
                f"Battle max HP +{outfit.max_hp_bonus_percent:.0%}"
                + (" (unhealable reserve)\n" if not outfit.bonus_hp_healable else "\n")
                if outfit.max_hp_bonus_percent else ""
            )
            + f"**{outfit.passive_name}:** {outfit.passive_description}"
        ),
        inline=False,
    )
    embed.set_footer(text="All grades can roll and equip all gear. Use !inventory to switch saved items.")
    await ctx.send(embed=embed)


@bot.command(name="give", aliases=["grant"])
@commands.guild_only()
async def give_command(
    ctx: commands.Context,
    target: discord.Member,
    category: str,
    *,
    value: str,
) -> None:
    """Administrator cheat command for credits, HP, equipment and traits."""
    if not isinstance(ctx.author, discord.Member) or not can_use_admin_give(ctx.author):
        await ctx.send("Only Dascat or a server administrator can use `!give`.")
        return

    kind = category.strip().lower()
    try:
        if kind in {"ticket", "tickets", "credit", "credits", "pool", "poolticket", "pooltickets"}:
            amount = int(value.replace(",", ""))
            if amount <= 0:
                raise ValueError("Ticket amount must be positive.")
            balance = await add_reroll_credits(target, amount)
            await ctx.send(
                f"🎟️ Gave {target.mention} **{amount} Pool Ticket(s)**. New balance: **{balance}**."
            )
            return

        if kind in {"unique", "uniqueticket", "uniquetickets", "uticket", "utickets"}:
            amount = int(value.replace(",", ""))
            if amount <= 0:
                raise ValueError("Unique Ticket amount must be positive.")
            balance = await add_unique_tickets(target, amount)
            await ctx.send(f"🌟 Gave {target.mention} **{amount} Unique Ticket(s)**. New balance: **{balance}**.")
            return

        if kind in {"arenaxp", "battlexp", "xp"}:
            amount = int(value.replace(",", ""))
            if amount == 0:
                raise ValueError("Arena XP amount cannot be zero.")
            stats = await record_arena_xp_result(target, amount, "admin", "admin")
            await ctx.send(f"🏆 Adjusted {target.mention}'s Arena XP by **{amount:+,}**. New net: **{int(stats['net_xp']):+,}**.")
            return

        if kind in {"weapon", "wep"}:
            item = find_weapon(value)
            if item is None:
                await ctx.send("Unknown weapon. Use its exact roll or inventory name.")
                return
            name = await admin_grant_gear(target, "weapon", item.weapon_id)
            await ctx.send(f"⚔️ Added and equipped **{name}** for {target.mention}.")
            return

        if kind in {"outfit", "armor", "armour", "clothes"}:
            item = find_outfit(value)
            if item is None:
                await ctx.send("Unknown outfit. Use its exact roll or inventory name.")
                return
            name = await admin_grant_gear(target, "outfit", item.outfit_id)
            await ctx.send(f"🧥 Added and equipped **{name}** for {target.mention}.")
            return

        if kind in {"trait", "personality", "passive"}:
            trait = choose_personality_trait() if value.strip().lower() in {"random", "roll"} else find_trait(value)
            if trait is None:
                await ctx.send("Unknown trait. Use the exact trait name shown by the bot, or `random`.")
                return
            await admin_set_trait(target, trait)
            async with database_lock:
                _add_trait_inventory_locked(target.guild.id, target.id, trait.name)
                DB.commit()
            await ctx.send(
                f"🧬 Set {target.mention}'s trait to **{trait.tier} — {trait.name}** "
                f"(`{trait.passive_name}`)."
            )
            return

        if kind in {"hp", "health"}:
            updated, maximum = await admin_give_hp(target, value)
            await ctx.send(f"❤️ {target.mention} now has **{updated:,}/{maximum:,} HP**.")
            return

        await ctx.send("Unknown category. Use `tickets`, `unique`, `arenaxp`, `weapon`, `outfit`, `trait`, or `hp`.")
    except ValueError as exc:
        await ctx.send(f"Invalid value: {exc}")



@bot.command(name="remove", aliases=["take", "revoke"])
@commands.guild_only()
async def remove_command(ctx: commands.Context, target: discord.Member, category: str, *, value: str) -> None:
    if not isinstance(ctx.author, discord.Member) or not can_use_admin_give(ctx.author):
        await ctx.send("Only Dascat or a server administrator can use `!remove`.")
        return
    try:
        amount = 1
        raw = value.strip()
        if category.lower() in {"arenaxp", "battlexp", "xp"}:
            amount = int(raw.replace(",", ""))
            if amount <= 0:
                raise ValueError("Arena XP removal amount must be positive")
            stats = await record_arena_xp_result(target, -amount, "admin", "admin")
            await ctx.send(f"🗑️ {target.mention}: removed **{amount:,} Arena XP** (net {int(stats['net_xp']):+,}).")
            return
        if category.lower() in {"ticket", "tickets", "pool", "poolticket", "pooltickets", "unique", "uniqueticket", "uniquetickets"}:
            amount = int(raw.replace(",", ""))
            detail = await admin_remove_inventory(target, category, "", amount)
        else:
            detail = await admin_remove_inventory(target, category, raw, 1)
        await ctx.send(f"🗑️ {target.mention}: {detail}.")
    except ValueError as exc:
        await ctx.send(f"⚠️ Could not remove item: {exc}")


@bot.group(name="pve", invoke_without_command=True)
@commands.guild_only()
async def pve_command(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    lines=[]
    for spec in PVE_NPCS.values():
        if spec.training_dummy:
            lines.append(f"**{spec.name}** — Training • no XP/tickets/deck reward • forced Bite page")
            continue
        wins = await pve_win_count(ctx.author, spec.key)
        gate = "✅ deck unlocked" if wins > 0 else "🔒 deck locked"
        repeat_xp = PVE_REPEAT_XP[spec.rank]
        repeat_pool = PVE_REPEAT_POOL_TICKETS[spec.rank]
        lines.append(
            f"**{spec.name}** — {spec.rank} Rank • first clear {spec.xp_reward:,} XP/{spec.pool_tickets} Pool"
            + (f" + {spec.unique_tickets} Unique" if spec.unique_tickets else "")
            + f" • repeats {repeat_xp} XP/{repeat_pool} Pool • {gate}"
        )
    embed=discord.Embed(
        title="PvE Receptions",
        description=(
            "Fight curated NPCs for Arena XP, tickets and permanent access to their five-page deck. First clear pays the full reward; repeats use the rank-scaled reduced reward. "
            "You must be at least the NPC's rank.\n\n" + "\n".join(lines)
        ),
        colour=discord.Colour.orange(),
    )
    embed.set_footer(text="Use !pve fight <name> • !pve equip <name>")
    await ctx.send(embed=embed)


@pve_command.command(name="fight")
@commands.guild_only()
async def pve_fight_command(ctx: commands.Context, *, npc_name: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    norm = normalise_card_name(npc_name)
    key=PVE_ALIASES.get(norm, norm)
    if key not in PVE_NPCS:
        for candidate,spec in PVE_NPCS.items():
            if normalise_card_name(spec.name).startswith(norm):
                key=candidate
                break
    spec=PVE_NPCS.get(key)
    if spec is None:
        await ctx.send("Unknown PvE NPC. Use `!pve` to see available receptions.")
        return
    player=await get_player(ctx.author)
    if rank_index(str(player["rank"])) < rank_index(spec.rank):
        await ctx.send(f"🔒 **{spec.name}** requires {spec.rank} Rank. You are {player['rank']} Rank.")
        return
    user_key=battle_user_key(ctx.guild.id, ctx.author.id)
    if user_key in active_battle_users or user_key in pending_battle_users:
        await ctx.send("You are already committed to another battle/raid.")
        return
    active_battle_users.add(user_key)
    try:
        user=await build_fighter(ctx.author, "spar")
        npc=build_pve_npc_fighter(spec, ctx.guild)
        await ctx.send(
            f"⚔️ **PvE Reception — {spec.name}**\n"
            f"{ctx.author.mention} enters with **{user.hp:,} HP**. {spec.name} has **{npc.hp:,} HP**."
        )
        clashes=0
        while user.hp>0 and npc.hp>0 and clashes<45:
            clashes += 1
            uc=choose_combat_card(user,npc)
            if spec.training_dummy:
                nc = AMAMIYA_YOU_DIE_CARD if random.random() < 0.01 else AMAMIYA_BITE_CARD
                npc.actions_taken += 1
                npc.previous_card_id = npc.last_card_id
                npc.last_card_id = nc.card_id
            else:
                nc=choose_combat_card(npc,user)
            outcome=resolve_clash(user,npc,uc,nc,"spar",ctx.guild.id)
            if clashes<=5 or clashes%5==0 or user.hp<=0 or npc.hp<=0:
                await send_clash_embed(ctx.channel, clashes, user, npc, uc, nc, outcome)
            if user.hp<=0 or npc.hp<=0:
                break
            await asyncio.sleep(0.20)
        won = npc.hp<=0 and user.hp>0
        if spec.training_dummy:
            await ctx.send("🦊 **Training ended.** Amanmiya grants no XP, tickets, deck unlock, weapon or outfit; the developer items remain dev-only.")
        elif won:
            previous_wins = await pve_win_count(ctx.author, spec.key)
            first_clear = previous_wins == 0
            await pve_unlock(ctx.author,spec.key)
            xp_reward = spec.xp_reward if first_clear else PVE_REPEAT_XP[spec.rank]
            pool_reward = spec.pool_tickets if first_clear else PVE_REPEAT_POOL_TICKETS[spec.rank]
            unique_reward = spec.unique_tickets if first_clear else 0
            if pool_reward:
                await add_reroll_credits(ctx.author,pool_reward)
            if unique_reward:
                await add_unique_tickets(ctx.author,unique_reward)
            await record_arena_xp_result(ctx.author,xp_reward,"pve","win")
            reward_bits = f"+{xp_reward:,} Arena XP, +{pool_reward} Pool"
            if unique_reward:
                reward_bits += f", +{unique_reward} Unique"
            clear_label = "FIRST CLEAR" if first_clear else "REPEAT CLEAR"
            await ctx.send(
                f"🏆 **{clear_label}: {spec.name}!** {reward_bits}.\n"
                + (f"📚 Their five-page deck is now unlocked: `!pve equip {spec.key}`." if first_clear and spec.unlock_deck else "♻️ Repeat rewards are intentionally reduced.")
            )
        else:
            consolation=max(5,PVE_REPEAT_XP[spec.rank]//2)
            await record_arena_xp_result(ctx.author,consolation,"pve","loss")
            await ctx.send(
                f"💀 **Reception failed.** You gain **{consolation:,} Arena XP**. "
                "The deck unlock requires a win."
            )
    finally:
        active_battle_users.discard(user_key)


@pve_command.command(name="equip")
@commands.guild_only()
async def pve_equip_command(ctx: commands.Context, *, npc_name: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    norm=normalise_card_name(npc_name)
    key=PVE_ALIASES.get(norm,norm)
    ok,msg=await equip_pve_deck(ctx.author,key)
    await ctx.send(("✅ " if ok else "⚠️ ")+msg)


@bot.command(name="commands", aliases=["comands", "commandlist"])
@commands.guild_only()
async def commands_list_command(ctx: commands.Context) -> None:
    embed = discord.Embed(
        title="Hana Association Bot Commands",
        description="Commands are not case-sensitive. Mention a member where `@member` is shown.",
        colour=discord.Colour.blurple(),
    )
    embed.add_field(
        name="Profile and Builds",
        value=(
            "`!fixer` — HP, rank, trait, passive and gear\n"
            "`!deck` — view your five equipped cards and their art\n"
            "`!cards` — interactive card selection and deck builder\n"
            "`!card <name>` — inspect one card\n"
            "`!setcard <1-5> <name>` — text-based deck edit\n"
            "`!gear` — inspect equipped weapon and outfit\n"
            "`!inventory` — paginated saved weapons, outfits and traits\n"
            "`!preset save/load/list/delete` — 20 full build presets (weapon + outfit + trait + five saved pages)\n"
            "`!equipweapon <name>` / `!equipoutfit <name>` / `!equiptrait <name>` — equip saved build pieces"
        ),
        inline=False,
    )
    embed.add_field(
        name="Battles",
        value=(
            "`!spar @member` — temporary HP; tickets + 200/100 Arena XP for winner/loser\n"
            "`!battle @member` — stops at 50%; tickets + 500/250 Arena XP\n"
            "`!deathmatch @member` — fights to 0; 5–8 Pool + guaranteed Unique; transfers 2,000 Arena XP\n"
            "`!raid` — show the active raid/lobby; raid bosses use multi-target and Mass Attacks\n"
            "`!pve` / `!pve fight <name>` / `!pve equip <name>` — rank-gated NPC receptions, XP/tickets and deck unlocks\n"
            "`!arenaxp [@member]` / `!xpleaderboard` — personal Arena XP and Top 10"
        ),
        inline=False,
    )
    embed.add_field(
        name="Tickets, Rolls and Storage",
        value=(
            "`!balance` — check Pool and Unique Tickets\n"
            "`!rerolltrait [1-10]` — normal trait rolls; every result is stored\n"
            "`!rollweapon [1-10]` / `!rolloutfit [1-10]` — normal multi-rolls\n"
            "`!unique <weapon|outfit|trait>` — spend one Unique Ticket for guaranteed Legendary/Mythic\n"
            "`!traits` / `!equiptrait <name>` — view and equip saved traits\n"
            "`!trade give/request/swap` — give equipment away, request an item, or propose a two-sided trade"
        ),
        inline=False,
    )
    embed.add_field(
        name="Other and Admin",
        value=(
            "`!tutorial` — short explanation of the entire system\n"
            "`!rates` / `!weights` — show gear rarity weights and automatic page-selection weights\n"
            "`!curfew` / `!curfewend` — Night in the Backstreets\n"
            "`!serumw @member` — administrator Claw execution\n"
            "`!damage @member <amount>` — manager HP testing\n"
            "`!raid summon <boss>` — admin-only immediate raid lobby in the raid channel\n"
            "`!give @member <tickets|unique|arenaxp|weapon|outfit|trait|hp> <value>` — admin grant tool\n"
            "`!remove @member <tickets|unique|arenaxp|weapon|outfit|trait> <value>` — admin removal tool\n"
            "`!xpsync` / `!xpsyncclear` — admin queue for manually applying Arena XP deltas to Juniper"
        ),
        inline=False,
    )
    await ctx.send(embed=embed)


@bot.command(name="arenaxp", aliases=["myxp", "battlexp"])
@commands.guild_only()
async def arena_xp_command(ctx: commands.Context, target: Optional[discord.Member] = None) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    member = target or ctx.author
    stats = await get_arena_xp(member)
    await ctx.send(
        f"🏆 **{member.display_name}'s Arena XP**\n"
        f"Net: **{int(stats['net_xp']):+,} XP** | Earned: **{int(stats['xp_earned']):,}** | "
        f"Lost: **{int(stats['xp_lost']):,}**\n"
        f"Record: **{int(stats['wins'])}W / {int(stats['losses'])}L / {int(stats['draws'])}D** "
        f"across {int(stats['spars'])} spars, {int(stats['battles'])} battles and {int(stats['deathmatches'])} deathmatches."
    )


@bot.command(name="xpleaderboard", aliases=["xplb", "arenaboard", "battleboard"])
@commands.guild_only()
async def xp_leaderboard_command(ctx: commands.Context) -> None:
    rows = DB.execute(
        """
        SELECT user_id, net_xp, xp_earned, xp_lost, wins, losses
        FROM arena_xp
        WHERE guild_id = ?
        ORDER BY net_xp DESC, xp_earned DESC, wins DESC
        LIMIT 10
        """,
        (ctx.guild.id,),
    ).fetchall()
    if not rows:
        await ctx.send("No Arena XP has been earned in this server yet.")
        return
    lines = []
    for index, row in enumerate(rows, start=1):
        member = ctx.guild.get_member(int(row["user_id"]))
        name = member.display_name if member else f"User {row['user_id']}"
        lines.append(
            f"**{index}. {name}** — {int(row['net_xp']):+,} net XP "
            f"({int(row['xp_earned']):,} earned / {int(row['xp_lost']):,} lost, "
            f"{int(row['wins'])}W-{int(row['losses'])}L)"
        )
    embed = discord.Embed(
        title="🏆 Arena XP Leaderboard",
        description="\n".join(lines),
        colour=discord.Colour.gold(),
    )
    embed.set_footer(text="This tracks XP won/lost through this battle bot, not Juniper's full server EXP total.")
    await ctx.send(embed=embed)


@bot.command(name="xpsync")
@commands.guild_only()
async def xp_sync_command(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member) or not can_manage_health(ctx.author):
        await ctx.send("Only Dascat or a server manager can view the Juniper XP sync queue.")
        return
    rows = DB.execute(
        """
        SELECT user_id, pending_juniper_delta
        FROM arena_xp
        WHERE guild_id = ? AND pending_juniper_delta != 0
        ORDER BY ABS(pending_juniper_delta) DESC
        """,
        (ctx.guild.id,),
    ).fetchall()
    if not rows:
        await ctx.send("✅ No pending Arena XP changes are waiting for Juniper sync.")
        return
    lines = []
    for row in rows[:25]:
        member = ctx.guild.get_member(int(row["user_id"]))
        who = member.mention if member else f"`{row['user_id']}`"
        lines.append(f"{who}: **{int(row['pending_juniper_delta']):+,} EXP**")
    await ctx.send(
        "📋 **Pending Juniper EXP changes**\n"
        + "\n".join(lines)
        + "\n\nApply these signed values with Juniper's `/exp` command, then run `!xpsyncclear`. "
          "Discord does not let this bot invoke another bot's slash command automatically."
    )


@bot.command(name="xpsyncclear")
@commands.guild_only()
async def xp_sync_clear_command(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member) or not can_manage_health(ctx.author):
        await ctx.send("Only Dascat or a server manager can clear the Juniper XP sync queue.")
        return
    await clear_pending_juniper_xp(ctx.guild.id)
    await ctx.send("✅ Cleared the pending Juniper EXP sync queue.")


@bot.command(name="rates", aliases=["weights", "droprates"])
@commands.guild_only()
async def rates_command(ctx: commands.Context) -> None:
    await ctx.send(
        "🎲 **Normal gear rarity weights** — Common 55 | Rare 27 | Very Rare 12 | Legendary 5 | Mythic 1\n"
        "🎟️ **Unique Ticket** — Legendary 80% | Mythic 20%\n"
        "⚔️ **Auto-battle page weights** — 0L 1.35×, 1L 1.25×, 2L 1.12×, 3L 1.00×, 4L 0.88×, 5L 0.76×, 6L 0.64×, 7L 0.54×, 8L 0.44×, 9L 0.36×, 10L 0.30× before tactical scoring."
    )


@bot.command(name="tutorial", aliases=["guide", "howtoplay"])
@commands.guild_only()
async def tutorial_command(ctx: commands.Context) -> None:
    embed = discord.Embed(
        title="Automatic Battle System — Tutorial",
        description=(
            "**1. Rank and HP**\n"
            "Use `!fixer` to view your rank, HP, trait, passive and equipment. Real HP and rank damage are deliberately decoupled: the current durability curve is 2.5× the old reference curve while normal attack damage still uses the old reference values. Every normal message heals 1–2% max HP.\n\n"
            "**2. Build, draw, discard and exhaust**\n"
            "Use `!cards` and equip five normal pages. At battle start the bot shuffles those pages, draws up to four into your hand, and automatically chooses an affordable page. Used melee pages enter the discard pile; when the draw pile empties, that pile is shuffled back. A discard effect removes pages from the current hand and can activate discard-build rewards. Ranged pages instead become **Exhausted** after use and cannot return naturally: `Reload` restores one random exhausted page, while `Bayonet Combat` restores several. Unique weapons add a sixth signature page outside the five normal slots.\n\n"
            "**2b. Page weights**\n"
            "Automatic combat uses tactical page weights again: cheap/setup pages have a higher baseline selection weight, while expensive finishers are naturally rarer until their conditions make them valuable. Your actual five-card draw/discard pile still matters, and duplicate cards naturally appear more often.\n\n"
            "**3. Light by rank**\n"
            "Higher grades have more maximum Light and stronger passive regeneration. Every clash restores the grade's normal Light amount before choosing a page, and winning several clashes restores an additional Light burst. Pages and gear can restore even more.\n\n"
            "**4. Trait, gear and inventory**\n"
            "Your permanent trait changes how a build works. `!rollweapon` and `!rolloutfit` can roll gear from any grade; every result is saved and equipped automatically. Use `!inventory`, `!equipweapon`, and `!equipoutfit` to switch between owned items. Some Shi outfits add battle-only reserve HP: it raises starting/max battle HP, but once lost it cannot be healed. Hanafuda rewards discarding, Liu gear supports Burn, Kurokumo supports Bleed, and Dong-hwan is now a Dodge→Bleed pursuit deck. Kalo supports ranged reload loops. Luvria's **outfit** grants status nullification into Concepts/Shield; her staff upgrades that engine and supplies Concept of Nullification + Hopefull Tomorrow. Agna improves Hana pages into a Hexagram/True-Armour/Thorns deck and generates Hollow Point at 30 Hexagrams; her Evade is intentionally tiny and she cannot gain Guard Shield. Shields are temporary Guard HP based on the old rank durability curve rather than enlarged real HP; they have a strict cap and decay by 20% after every clash. Mythic/S-rank ultimate pages use a higher minimum clash die roll so a 9–10 Light finisher is less likely to lose to a random low roll.\n\n"
            "**5. Fight and status damage**\n"
            "Challenge someone with `!spar`, `!battle`, or `!deathmatch`. They must accept. The bot draws pages and resolves every clash automatically. **Burn and Bleed scale from the target's normal max-HP reference and stack count, not inflated raid/reserve HP. In V18.2.4 both are 0.75% of that reference per stack. Burn specialists increase stack application/direct Burn-page pressure instead of multiplying stored tick damage. Both bypass ordinary Block, outfit armour and Guard Shield; explicit status resistance and Agna's weapon-generated True Armour still work.**\n\n"
            "**6. Earn and spend**\n"
            "Spars award tickets plus 200 Arena XP to the winner and 100 to the loser. Controlled battles award 500/250. Deathmatches transfer 2,000 Arena XP from loser to victor. `!arenaxp` and `!xpleaderboard` track this bot's combat economy. Because Discord slash commands are user interactions, the bot cannot automatically invoke Juniper's `/exp`; admins can use `!xpsync` to see the exact pending signed deltas to apply there. Normal roll commands accept a number up to 10.\n\n"
            "**7. Build identities**\n"
            "**Draw/discard was rebuilt in V14 and retained in V15:** the played page and newly discarded pages stay in a clash-local staging zone until the clash ends. They cannot immediately reshuffle into their own draw effect, and the bot never injects DEFAULT E-rank pages when a pile is empty. Singleton means all five normal deck slots contain different pages; Index pages reward that diversity and the Unlock chain permanently strengthens the fighter for that battle. Irina/Hanafuda builds intentionally discard pages for Light, draw and stored damage. Liu chains Burn and expensive finishers. Udjat converts Protection into defence and momentum. Night Awls exploit Fragile with Pierce. Shizuko's Mikazuki is a sustained Mythic ranged/discard engine. Ammy's Sheut/Seven set upgrades selected Udjat/Seven pages and alternates The Sheut with Analysis Counterattack. Signature builds such as **Kali/Mimicry, Binah, Purple Tear and Xiao lock or transform their battle decks without overwriting your saved deck. V15 completes the Black Silence as a locked nine-page arsenal by adding Mook Workshop.** Black Silence only generates Furioso after every supplied Workshop/Durandal page has been used once in the current cycle. Purple Tear alternates Offensive/Defensive decks every four clashes; Red Mist and Xiao manifest E.G.O only once; Hana cycles Geon/Gon/Gam/Ri every clash; Binah uses Fairy as max-HP control pressure. Signature/ultimate pages now have decisive automatic selection priority once affordable, and heavy-roll pages cannot roll from the weak end of the d20. V18.2 adds ultimate cooldowns, build presets, raid contribution reports and the Rita restraint/DoT hotfix. V18.1 corrected **Rita / Silver Chain** and the **Index/Singleton** package: Rita never locks the player's deck, improves exactly Want a Taste of this Chain?, Head-to-Head and Now Die for her Rusted Chain route while separately supporting Thumb pages, and gates Up.../Rush Forward behind 18/24 self-Bleed. Index Singleton now uses canonical Multislash/Unlock economy, six-unique-page Locked Potential, and Blade-Unlocked Proxy exclusives such as Castigation/Decapitation."
        ),
        colour=discord.Colour.dark_teal(),
    )
    # Discord embed descriptions hard-cap at 4096 characters. The tutorial had grown
    # beyond that limit by V17, so split it safely instead of letting !tutorial fail.
    tutorial_text = embed.description or ""
    tutorial_chunks: List[str] = []
    current = ""
    for paragraph in tutorial_text.split("\n\n"):
        candidate = paragraph if not current else current + "\n\n" + paragraph
        if current and len(candidate) > 3800:
            tutorial_chunks.append(current)
            current = paragraph
        else:
            current = candidate
    if current:
        tutorial_chunks.append(current)
    for index, chunk in enumerate(tutorial_chunks or [tutorial_text]):
        page = discord.Embed(
            title="Automatic Battle System — Tutorial" + (f" — {index+1}/{len(tutorial_chunks)}" if len(tutorial_chunks) > 1 else ""),
            description=chunk,
            colour=discord.Colour.dark_teal(),
        )
        page.set_footer(text="Use !commands for the full command list.")
        await ctx.send(embed=page)


@bot.command(name="balance", aliases=["credits", "money"])
@commands.guild_only()
async def balance_command(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    player = await get_player(ctx.author)
    arena = await get_arena_xp(ctx.author)
    await ctx.send(
        f"🎟️ {ctx.author.mention}, you have **{int(player['reroll_credits'] or 0)} Pool Ticket(s)** and "
        f"🌟 **{int(player['unique_tickets'] or 0)} Unique Ticket(s)**. "
        f"🏆 Arena XP: **{int(arena['net_xp']):+,}**. Normal rolls can be done ×10; "
        "Unique Tickets guarantee Legendary-or-Mythic results."
    )


@bot.command(name="curfew")
@commands.guild_only()
async def curfew(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member) or not can_control_curfew(ctx.author):
        await ctx.send("Only Dascat or a server manager can start the curfew.")
        return

    state = curfew_state_for(ctx.guild.id)
    if state.phase != "off":
        await ctx.send("The Night in the Backstreets is already starting or active.")
        return

    muted_role = ctx.guild.get_role(MUTED_ROLE_ID)
    bot_member = ctx.guild.me

    if muted_role is None:
        await ctx.send("The configured Muted role could not be found.")
        return

    if bot_member is None or not bot_member.guild_permissions.manage_roles:
        await ctx.send("I need the **Manage Roles** permission.")
        return

    if muted_role >= bot_member.top_role:
        await ctx.send("My highest role must be above the **Muted** role.")
        return

    state.phase = "warning"
    state.deaths = 0

    await send_backstreets_embed(
        ctx.channel,
        title="Night in the Backstreets",
        description=(
            "**Night in the Backstreets is starting.**\n"
            "In **30 seconds**, it will no longer be safe on the streets."
        ),
        colour=discord.Colour.dark_red(),
    )

    async def begin_night() -> None:
        try:
            await asyncio.sleep(CURFEW_WARNING_SECONDS)
            if state.phase != "warning":
                return

            state.phase = "active"
            await send_backstreets_embed(
                ctx.channel,
                title="The Night Has Begun",
                description=(
                    "**Night in the Backstreets has begun.**\n"
                    "Every message now carries a **10% chance of death**."
                ),
                colour=discord.Colour.red(),
            )
        except asyncio.CancelledError:
            return

    state.countdown_task = asyncio.create_task(begin_night())


@bot.command(name="curfewend")
@commands.guild_only()
async def curfew_end(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member) or not can_control_curfew(ctx.author):
        await ctx.send("Only Dascat or a server manager can end the curfew.")
        return

    state = curfew_state_for(ctx.guild.id)
    if state.phase == "off":
        await ctx.send("There is no active curfew.")
        return

    if state.countdown_task is not None and not state.countdown_task.done():
        state.countdown_task.cancel()

    deaths = state.deaths
    state.phase = "off"
    state.countdown_task = None

    person_word = "person" if deaths == 1 else "people"
    await send_backstreets_embed(
        ctx.channel,
        title="Dawn",
        description=(
            "**Night in the Backstreets is over.**\n"
            f"**{deaths} {person_word} died.**"
        ),
        colour=discord.Colour.dark_grey(),
    )



# ------------------------------ V19 PLAYER TRADING ------------------------------
@dataclass(frozen=True)
class TradeItem:
    kind: str
    item_id: str
    name: str


def resolve_trade_item(kind: str, value: str) -> Optional[TradeItem]:
    kind = kind.strip().lower()
    if kind in {"weapon", "wep"}:
        item = find_weapon(value)
        return TradeItem("weapon", item.weapon_id, item.name) if item else None
    if kind in {"outfit", "armor", "armour", "clothes"}:
        item = find_outfit(value)
        return TradeItem("outfit", item.outfit_id, item.name) if item else None
    if kind in {"trait", "personality", "passive"}:
        item = find_trait(value)
        return TradeItem("trait", item.name, item.name) if item else None
    return None


def _trade_owned_locked(member: discord.Member, item: TradeItem) -> int:
    if item.kind == "trait":
        row = DB.execute(
            "SELECT quantity FROM trait_inventory WHERE guild_id=? AND user_id=? AND trait_name=?",
            (member.guild.id, member.id, item.item_id),
        ).fetchone()
    else:
        row = DB.execute(
            "SELECT quantity FROM gear_inventory WHERE guild_id=? AND user_id=? AND item_type=? AND item_id=?",
            (member.guild.id, member.id, item.kind, item.item_id),
        ).fetchone()
    return int(row["quantity"] or 0) if row is not None else 0


def _trade_transfer_locked(giver: discord.Member, receiver: discord.Member, item: TradeItem) -> None:
    grow = _ensure_player_locked(giver)
    _ensure_player_locked(receiver)
    if _trade_owned_locked(giver, item) <= 0:
        raise ValueError(f"{giver.display_name} no longer owns {item.name}.")
    if item.kind == "trait":
        row = DB.execute("SELECT quantity FROM trait_inventory WHERE guild_id=? AND user_id=? AND trait_name=?", (giver.guild.id, giver.id, item.item_id)).fetchone()
        newq = int(row["quantity"]) - 1
        if newq > 0:
            DB.execute("UPDATE trait_inventory SET quantity=? WHERE guild_id=? AND user_id=? AND trait_name=?", (newq, giver.guild.id, giver.id, item.item_id))
        else:
            DB.execute("DELETE FROM trait_inventory WHERE guild_id=? AND user_id=? AND trait_name=?", (giver.guild.id, giver.id, item.item_id))
        _add_trait_inventory_locked(receiver.guild.id, receiver.id, item.item_id, 1)
        if str(grow["trait_name"]) == item.item_id and newq <= 0:
            fallback = PERSONALITY_TRAITS[0]
            _add_trait_inventory_locked(giver.guild.id, giver.id, fallback.name, 1)
            DB.execute(
                "UPDATE players SET trait_name=?,trait_description=?,trait_tier=?,passive_name=?,passive_description=? WHERE guild_id=? AND user_id=?",
                (fallback.name, fallback.description, fallback.tier, fallback.passive_name, fallback.passive_description, giver.guild.id, giver.id),
            )
    else:
        row = DB.execute("SELECT quantity FROM gear_inventory WHERE guild_id=? AND user_id=? AND item_type=? AND item_id=?", (giver.guild.id, giver.id, item.kind, item.item_id)).fetchone()
        newq = int(row["quantity"]) - 1
        if newq > 0:
            DB.execute("UPDATE gear_inventory SET quantity=? WHERE guild_id=? AND user_id=? AND item_type=? AND item_id=?", (newq, giver.guild.id, giver.id, item.kind, item.item_id))
        else:
            DB.execute("DELETE FROM gear_inventory WHERE guild_id=? AND user_id=? AND item_type=? AND item_id=?", (giver.guild.id, giver.id, item.kind, item.item_id))
        _add_inventory_item_locked(receiver.guild.id, receiver.id, item.kind, item.item_id)
        column = "weapon_id" if item.kind == "weapon" else "outfit_id"
        if str(grow[column]) == item.item_id and newq <= 0:
            fallback = "office_baton" if item.kind == "weapon" else "threadbare_office_suit"
            _add_inventory_item_locked(giver.guild.id, giver.id, item.kind, fallback)
            DB.execute(f"UPDATE players SET {column}=? WHERE guild_id=? AND user_id=?", (fallback, giver.guild.id, giver.id))


async def transfer_trade_item(giver: discord.Member, receiver: discord.Member, item: TradeItem) -> Tuple[bool, str]:
    if giver.guild.id != receiver.guild.id:
        return False, "Trades only work inside the same server."
    if giver.id == receiver.id:
        return False, "You cannot trade with yourself."
    async with database_lock:
        try:
            _trade_transfer_locked(giver, receiver, item)
            DB.commit()
        except ValueError as exc:
            DB.rollback()
            return False, str(exc)
    return True, f"{giver.display_name} gave **{item.name}** to {receiver.display_name}."


class TradeConfirmView(discord.ui.View):
    def __init__(self, requester: discord.Member, target: discord.Member, offer: Optional[TradeItem], want: TradeItem):
        super().__init__(timeout=90)
        self.requester = requester
        self.target = target
        self.offer = offer
        self.want = want
        self.resolved = False

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.target.id:
            await interaction.response.send_message("Only the requested trade partner can answer this offer.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Accept Trade", style=discord.ButtonStyle.success, emoji="🤝")
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if self.resolved:
            return
        self.resolved = True
        async with database_lock:
            try:
                _ensure_player_locked(self.requester); _ensure_player_locked(self.target)
                if _trade_owned_locked(self.target, self.want) <= 0:
                    raise ValueError(f"{self.target.display_name} no longer owns {self.want.name}.")
                if self.offer is not None and _trade_owned_locked(self.requester, self.offer) <= 0:
                    raise ValueError(f"{self.requester.display_name} no longer owns {self.offer.name}.")
                if self.offer is not None:
                    _trade_transfer_locked(self.requester, self.target, self.offer)
                _trade_transfer_locked(self.target, self.requester, self.want)
                DB.commit()
                text = f"✅ Trade complete: {self.requester.mention} received **{self.want.name}**"
                if self.offer is not None:
                    text += f" and {self.target.mention} received **{self.offer.name}**."
                else:
                    text += f" from {self.target.mention}."
            except ValueError as exc:
                DB.rollback(); text = f"⚠️ Trade failed: {exc}"
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(content=text, view=self)
        self.stop()

    @discord.ui.button(label="Decline", style=discord.ButtonStyle.danger, emoji="✖️")
    async def decline(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if self.resolved:
            return
        self.resolved = True
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(content="Trade declined.", view=self)
        self.stop()


@bot.group(name="trade", invoke_without_command=True)
@commands.guild_only()
async def trade_group(ctx: commands.Context) -> None:
    await ctx.send(
        "**Trading:** `!trade give @user weapon/outfit/trait <name>` • "
        "`!trade request @user weapon/outfit/trait <name>` • "
        "`!trade swap @user offer_kind offer name | want_kind wanted name`"
    )


@trade_group.command(name="give")
async def trade_give(ctx: commands.Context, target: discord.Member, kind: str, *, value: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    item = resolve_trade_item(kind, value)
    if item is None:
        await ctx.send("Unknown trade item or category."); return
    ok, text = await transfer_trade_item(ctx.author, target, item)
    await ctx.send(("🎁 " if ok else "⚠️ ") + text)


@trade_group.command(name="request")
async def trade_request(ctx: commands.Context, target: discord.Member, kind: str, *, value: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    item = resolve_trade_item(kind, value)
    if item is None:
        await ctx.send("Unknown requested item."); return
    view = TradeConfirmView(ctx.author, target, None, item)
    await ctx.send(f"🤝 {target.mention}, {ctx.author.mention} requests **{item.name}**. Accepting transfers one copy.", view=view)


@trade_group.command(name="swap")
async def trade_swap(ctx: commands.Context, target: discord.Member, *, terms: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    if "|" not in terms:
        await ctx.send("Use: `!trade swap @user weapon My Item | outfit Their Item`"); return
    left, right = [part.strip() for part in terms.split("|", 1)]
    try:
        offer_kind, offer_name = left.split(maxsplit=1)
        want_kind, want_name = right.split(maxsplit=1)
    except ValueError:
        await ctx.send("Each side needs a category and item name."); return
    offer = resolve_trade_item(offer_kind, offer_name)
    want = resolve_trade_item(want_kind, want_name)
    if offer is None or want is None:
        await ctx.send("One of those trade items could not be found."); return
    view = TradeConfirmView(ctx.author, target, offer, want)
    await ctx.send(
        f"🤝 {target.mention}, **{ctx.author.display_name}** offers **{offer.name}** for your **{want.name}**.",
        view=view,
    )


@bot.event
async def on_command_error(ctx: commands.Context, error: commands.CommandError) -> None:
    if isinstance(error, commands.CommandNotFound):
        return
    if isinstance(error, commands.MissingRequiredArgument):
        if ctx.command and ctx.command.name == "damage":
            await ctx.send("Usage: `!damage @member amount`")
            return
        if ctx.command and ctx.command.name == "give":
            await ctx.send(
                "Usage: `!give @member tickets 10`, `!give @member weapon <name>`, "
                "`!give @member outfit <name>`, `!give @member trait <name>`, "
                "or `!give @member hp <amount|full>`."
            )
            return
        if ctx.command and ctx.command.name in {"serumw", "w"}:
            await ctx.send(
                "Usage: `!serumw @member` or `!serum W @member`",
                delete_after=SERUM_W_MESSAGE_LIFETIME,
            )
            return
        if ctx.command and ctx.command.name in {"spar", "battle", "deathmatch"}:
            await ctx.send(f"Usage: `!{ctx.command.name} @member`")
            return
        if ctx.command and ctx.command.name == "setcard":
            await ctx.send("Usage: `!setcard <slot 1-5> <card name>`")
            return
        if ctx.command and ctx.command.name == "card":
            await ctx.send("Usage: `!card <card name>`")
            return
    if isinstance(error, commands.MemberNotFound):
        serum_command = ctx.command and ctx.command.name in {"serumw", "w"}
        await ctx.send(
            "I could not find that server member. Mention them directly.",
            delete_after=(SERUM_W_MESSAGE_LIFETIME if serum_command else None),
        )
        return
    if isinstance(error, commands.BadArgument):
        serum_command = ctx.command and ctx.command.name in {"serumw", "w"}
        await ctx.send(
            "One of the command arguments was invalid.",
            delete_after=(SERUM_W_MESSAGE_LIFETIME if serum_command else None),
        )
        return
    raise error


@bot.event
async def on_message(message: discord.Message) -> None:
    if message.author.bot or message.guild is None:
        return

    if not isinstance(message.author, discord.Member):
        return

    # Every message restores a random 1%–2% of maximum HP before commands run.
    # Active battle participants are frozen so chat messages cannot alter the
    # automatic simulation while it is running.
    if battle_user_key(message.guild.id, message.author.id) not in active_battle_users:
        await heal_from_message(message.author)

    # Process commands before the curfew roll. This allows !curfewend to turn
    # the night off before its own command message is checked for death.
    await bot.process_commands(message)

    state = curfew_state_for(message.guild.id)
    if state.phase != "active":
        return

    muted_role = message.guild.get_role(MUTED_ROLE_ID)
    if muted_role is None:
        return

    # Do not interfere with an existing moderation mute or a curfew death
    # whose 30-second timer is already active.
    if muted_role in message.author.roles or message.author.id in state.muted_members:
        return

    if random.random() >= CURFEW_DEATH_CHANCE:
        return

    state.muted_members.add(message.author.id)

    try:
        await message.author.add_roles(
            muted_role,
            reason="Killed during the Night in the Backstreets",
        )
    except discord.Forbidden:
        state.muted_members.discard(message.author.id)
        print(
            f"Could not mute {message.author}; place the bot role above their roles "
            "and grant Manage Roles."
        )
        return
    except discord.HTTPException as exc:
        state.muted_members.discard(message.author.id)
        print(f"Could not mute {message.author}: {exc}")
        return

    state.deaths += 1

    await message.channel.send(
        f"☠️ {message.author.mention} **was killed during the Night in the "
        f"Backstreets.** They will return in **{CURFEW_MUTE_SECONDS} seconds**."
    )

    asyncio.create_task(
        remove_curfew_muted_role_after(message.author, muted_role, state)
    )


def main() -> None:
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN is missing. Put it in your .env file.")
    bot.run(token)


if __name__ == "__main__":
    main()
