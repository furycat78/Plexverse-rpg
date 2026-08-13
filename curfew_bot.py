import asyncio
import io
import json
import math
import os
import random
import re
import sqlite3
import subprocess
import time
import traceback
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

import discord
from discord.ext import commands

from bot.config import (
    BACKSTREETS_IMAGE_FALLBACK_URL,
    BACKSTREETS_IMAGE_FILE,
    BATTLE_CHALLENGE_TIMEOUT,
    BATTLE_CLEANUP_DELAY,
    BATTLE_DRAW_XP,
    BATTLE_LOSER_XP,
    BATTLE_MAX_CLASHES,
    BATTLE_MESSAGE_DELAY,
    BATTLE_POOL_REWARD_MAX,
    BATTLE_POOL_REWARD_MIN,
    BATTLE_UNIQUE_TICKET_CHANCE,
    BATTLE_WINNER_XP,
    BOSS_DOT_APPLIER_HP_MULT,
    BURN_BLEED_FULL_TICK_DAMAGE,
    BURN_BLEED_FULL_TICK_STACKS,
    BURN_RANK_HP_PER_STACK,
    CARD_ART_DIRECTORY,
    CHARGE_MAX_NORMAL,
    CHARGE_MAX_TRIPLE_R,
    CURFEW_DEATH_CHANCE,
    CURFEW_MUTE_SECONDS,
    CURFEW_WARNING_SECONDS,
    DATABASE_FILE,
    DASCAT_USER_ID,
    DEATHMATCH_POOL_REWARD_MAX,
    DEATHMATCH_POOL_REWARD_MIN,
    DEATHMATCH_UNIQUE_REWARD,
    DEATHMATCH_XP_TRANSFER,
    DECK_SIZE,
    FAIRY_RANK_HP_PER_STACK,
    DUPLICATE_SELL_POOL_TICKETS,
    GEAR_ROLL_COST,
    GREY_MEDIOCRACY_BASE_FULL_LIGHT,
    GREY_MEDIOCRACY_MAX_LIGHT,
    HAND_SIZE,
    HARD_RAID_CHANCE,
    HARD_RAID_HP_MULTIPLIER,
    HARD_RAID_REWARD_MULTIPLIER,
    HEALTH_DEFEAT_MUTE_SECONDS,
    HEALTH_IMAGE_FILE,
    KAYSEY_DISTORTED_PHASE_ONE_HP,
    KAYSEY_DISTORTED_PHASE_TWO_HP,
    KAYSEY_SUPPORT_HP,
    MAX_BUILD_PRESETS,
    MAX_BULLET_ROUNDS,
    MAX_CARD_COPIES,
    MAX_EXHAUSTED_PAGES,
    MAX_LIGHT,
    MAX_MULTI_ROLL,
    MAX_STATUS_STACKS,
    MESSAGE_HEAL_MAX_PERCENT,
    MESSAGE_HEAL_MIN_PERCENT,
    MUTED_ROLE_ID,
    POOL_TO_UNIQUE_RATE,
    PREFIX,
    PROFILE_IMAGE_DIR,
    PROFILE_IMAGE_MAX_BYTES,
    PURPLE_STANCE_SWAP_INTERVAL,
    RAID_ANNOUNCEMENT_CHANNEL_ID,
    RAID_ART_DIRECTORY,
    RAID_BOSS_DOT_DAMAGE_MULTIPLIER,
    RAID_BOSS_STATUS_CAP_MULTIPLIER,
    RAID_BOSS_STATUS_DECAY,
    RAID_BOSS_STATUS_DECAY_INTERVAL,
    RAID_BOSS_STATUS_STACK_MULTIPLIER,
    RAID_JOIN_SECONDS,
    RAID_LOOT_CHANCE,
    RAID_LOSS_DEAD_POOL_TICKETS,
    RAID_LOSS_DEAD_UNIQUE_TICKETS,
    RAID_LOSS_SURVIVE_POOL_TICKETS,
    RAID_LOSS_SURVIVE_UNIQUE_TICKETS,
    RAID_MAX_ROUNDS,
    RAID_BOSS_BASE_CLASH,
    RAID_DAMAGE_TOP_REWARD_MULT,
    RAID_EMPOWER_CLASH_BONUS,
    RAID_EMPOWER_CLASH_BONUS_NORMAL,
    RAID_EMPOWER_DAMAGE_MULTIPLIER,
    RAID_EMPOWER_DAMAGE_MULTIPLIER_NORMAL,
    RAID_FOCUS_CLASH_PER_WIN,
    RAID_FOCUS_DAMAGE_WINDOW_ROUNDS,
    RAID_FOCUS_NIGHTMARE_CLASH_PER_WIN,
    RAID_HELP_CHANCE,
    RAID_HP_PER_PARTICIPANT,
    RAID_HP_PER_PARTICIPANT_LARGE,
    RAID_HP_PER_PARTICIPANT_LARGE_NORMAL,
    RAID_HP_PER_PARTICIPANT_NORMAL,
    RAID_PING_ROLE_ID,
    RAID_POOL_TICKET_MAX,
    RAID_POOL_TICKET_MIN,
    RAID_RANDOM_MAX_SECONDS,
    RAID_RANDOM_MIN_SECONDS,
    RAID_DIALOGUE_DELAY,
    RAID_NIGHTMARE_RAGE_DAMAGE,
    RAID_ROUND_LOG_DELAY,
    RAID_SHIELD_DELAY,
    RAID_VICTORY_STRIKE_DELAY,
    MAX_DIALOGUE_LINE_LENGTH,
    MAX_PLAYER_DIALOGUE_LINES,
    RAID_SAFE_REGEN_PERCENT,
    RAID_SAFE_ROUNDS_FOR_REGEN,
    RAID_SUMMON_USERNAMES,
    RAID_SUPPORT_TOP_REWARD_MULT,
    RAID_THEME_DIRECTORY,
    RAID_UNIQUE_TICKETS,
    RAID_XP_LOSS_DEAD,
    RAID_XP_LOSS_SURVIVE,
    RAID_XP_WIN_DEAD,
    RAID_XP_WIN_SURVIVE,
    RED_MIST_MANIFEST_CLASH,
    RIVER_APPEAR_CHANCE,
    RIVER_MAX_HP,
    SERUM_W_DAMAGE_MAX,
    SERUM_W_DAMAGE_MIN,
    SERUM_W_DEATH_FILE,
    SERUM_W_HOP_COUNT,
    SERUM_W_HOP_DELAY,
    SERUM_W_IMPACT_DELAY,
    SERUM_W_MESSAGE_LIFETIME,
    SERUM_W_PREPARE_DELAY,
    SERUM_W_PREPARE_FILE,
    SERUM_W_ROUTE_DELAY,
    SERUM_W_TELEPORT_FILE,
    SHIELD_DECAY_PERCENT_PER_CLASH,
    SHIELD_REFERENCE_CAP_PERCENT,
    SPAR_DRAW_XP,
    SPAR_LOSER_XP,
    SPAR_REWARD_MAX,
    SPAR_REWARD_MIN,
    SPAR_WINNER_XP,
    STARTING_LIGHT,
    STATUS_DECAY_DIVISOR,
    TRAIT_REROLL_COST,
    UNIQUE_ROLL_MYTHIC_CHANCE,
    UNIQUE_TO_MYTHICAL_RATE,
    XIAO_MANIFEST_CLASH,
)
from bot.data import (
    AGNA_HANA_CARD_IDS,
    AGNA_HEXAGRAM_ICON,
    AGNA_HOLLOW_POINT_ID,
    AGNA_LOCKED_DECK,
    AGNA_MAX_HEXAGRAMS,
    AGNA_MAX_THORNS,
    AGNA_OUTFIT_ID,
    AGNA_RETALIATION_THRESHOLD,
    AGNA_TRUE_ARMOUR_CAP,
    AGNA_TRUE_ARMOUR_PER_HEXAGRAM,
    AGNA_WEAPON_ID,
    AMAMIYA_BITE_CARD,
    AMAMIYA_BITE_CARD_ID,
    AMAMIYA_DEV_OUTFIT_ID,
    AMAMIYA_DEV_WEAPON_ID,
    AMAMIYA_YOU_DIE_CARD,
    AMAMIYA_YOU_DIE_CARD_ID,
    AMMY_IMPROVED_CARD_IDS,
    AMMY_MAX_ANALYSIS,
    AMMY_MAX_SHEUT_SPIRIT,
    AMMY_OUTFIT_ID,
    AMMY_SEVEN_CARD_IDS,
    AMMY_SHEUT_EYE,
    AMMY_STANCE_CARD_ID,
    AMMY_WEAPON_ID,
    BARAL_LOCKED_DECK,
    BARAL_OUTFIT_ID,
    BARAL_WEAPON_ID,
    BINAH_LOCKED_DECK,
    BINAH_WEAPON_ID,
    BLACK_SILENCE_FURIOSO_ID,
    BLACK_SILENCE_LOCKED_DECK,
    BLACK_SILENCE_OUTFIT_ID,
    BLACK_SILENCE_REQUIRED_PAGES,
    BLACK_SILENCE_WEAPON_ID,
    CANE_OUTFIT_IDS,
    CANE_WEAPON_IDS,
    CARD_CHARGE_COSTS,
    CARD_CHARGE_GAINS,
    CARD_CHARGE_REQUIREMENTS,
    CARD_COOLDOWN_OVERRIDES,
    CARD_COST_SELECTION_WEIGHTS,
    CARD_TAG_LABELS,
    CARDS_BY_ID,
    CARDS_BY_NORMALISED_NAME,
    CHARGE_SIGNATURE_RESERVE,
    COMBAT_CARDS,
    CombatCard,
    DEFAULT_E_DECK,
    DEV_ONLY_OUTFIT_IDS,
    DEV_ONLY_WEAPON_IDS,
    FINN_GREY_DECK,
    GEAR_RARITY_WEIGHTS,
    GRANHIER_AZURE_FLAME_ID,
    GRANHIER_DRAZKHLOR_ID,
    GRANHIER_LIU_CARD_IDS,
    GRANHIER_LOCKED_DECK,
    GRANHIER_MAX_AZURE_FLAME,
    GRANHIER_OUTFIT_ID,
    GRANHIER_WEAPON_ID,
    HANA_TRIGRAMS,
    HEAVY_ROLL_FLOOR,
    IMPLANT_FILENAME,
    IMPLANT_SLOT_COLUMNS,
    IMPLANT_SLOT_LABELS,
    IMPLANT_SLOTS,
    IMPLANT_TICKET_COLUMNS,
    IMPLANT_TICKET_LABELS,
    IMPLANT_XP_PER_TICKET,
    implant_arm_damage_bonus,
    implant_body_hp_bonus,
    implant_bonus_text,
    implant_leg_clash_bonus,
    implant_level,
    implant_progress,
    implant_xp_from_player,
    implant_xp_to_next,
    KAYSEY_DESPERATE_DECK,
    KAYSEY_DESPERATE_STAGE_PAGE,
    KAYSEY_DESPERATION_DECAY,
    KAYSEY_DESPERATION_START,
    KAYSEY_DISTORTED_CORE_DECK,
    KAYSEY_DISTORTED_DECK,
    KAYSEY_DISTORTED_OUTFIT_ID,
    KAYSEY_DISTORTED_WEAPON_ID,
    KAYSEY_ELEGANCE_MAX,
    KAYSEY_MAESTRO_ID,
    KAYSEY_NORMAL_DECK,
    KAYSEY_OUTFIT_ID,
    KAYSEY_RAID_DESPERATE_DECK,
    KAYSEY_WEAPON_ID,
    JACK_OUTFIT_ID,
    JACK_WEAPON_ID,
    LUVRIA_HOPEFUL_TOMORROW_ID,
    LUVRIA_OUTFIT_ID,
    LUVRIA_WEAPON_ID,
    NIKOLAI_OUTFIT_ID,
    NIKOLAI_WEAPON_ID,
    NON_ROLLABLE_OUTFIT_IDS,
    NON_ROLLABLE_WEAPON_IDS,
    OUTFITS,
    OUTFITS_BY_ID,
    OutfitItem,
    PERSONALITY_TRAITS,
    PURPLE_TEAR_DEFENSIVE_DECK,
    PURPLE_TEAR_OFFENSIVE_DECK,
    PURPLE_TEAR_WEAPON_ID,
    PVE_ALIASES,
    PVE_NPCS,
    PVE_REPEAT_POOL_TICKETS,
    PVE_REPEAT_XP,
    PersonalityTrait,
    PvENPCSpec,
    R_CORP_OUTFIT_IDS,
    R_CORP_WEAPON_IDS,
    RAID_ALIASES,
    RAID_BOSS_DAMAGE_MULTIPLIER,
    RAID_DEFINITIONS,
    format_raid_ticket_drop,
    raid_ticket_drop,
    RAID_ONLY_OUTFIT_IDS,
    RAID_ONLY_WEAPON_IDS,
    RAID_PLAYER_DAMAGE_MULTIPLIER,
    RANK_CLASH_BONUS,
    RANK_DAMAGE,
    RANK_DAMAGE_REFERENCE_HP,
    RANK_LIGHT_REGEN,
    RANK_MAX_HP,
    RANK_MAX_LIGHT,
    RANK_ORDER,
    RANK_STARTING_LIGHT,
    RANK_WIN_LIGHT_BONUS,
    RANK_WIN_LIGHT_INTERVAL,
    RANK_XP_THRESHOLDS,
    RANGED_BULLET_COSTS,
    RARITY_SORT_ORDER,
    RED_MIST_LOCKED_DECK,
    RED_MIST_OUTFIT_ID,
    RED_MIST_WEAPON_ID,
    REXINIU_CARD_IDS,
    REXINIU_OUTFIT_ID,
    REXINIU_WEAPON_ID,
    RITA_AND_OVER_ID,
    RITA_EGO_ID,
    RITA_EGO_TRIGGER_CLASH,
    RITA_IMPROVED_CARD_IDS,
    RITA_JIKAN_CARD_IDS,
    RITA_OUTFIT_ID,
    RITA_RAID_BLEED_DECK,
    RITA_RAID_REGEN_PERCENT,
    RITA_RAID_THUMB_DECK,
    RITA_RUSH_BLEED_REQUIREMENT,
    RITA_RUSH_FORWARD_ID,
    RITA_SELF_BLEED_CAP,
    RITA_THUMB_CARD_IDS,
    RITA_UP_BLEED_COST,
    RITA_UP_BLEED_REQUIREMENT,
    RITA_UP_ID,
    RITA_WEAPON_ID,
    ROLAND_FURIOSO_MASS_ID,
    ROLAND_MEMORY_STATES,
    ROLAND_PHASE2_DECK,
    ROLAND_PHASE3_DECK,
    ROLAND_PHASE4_DECK,
    ROLAND_SCREAM_ID,
    ROLAND_THORNY_TENTACLE_ID,
    RaidBossSpec,
    RaidDefinition,
    SYSTEM_LOCKED_CARD,
    SYSTEM_REST_CARD,
    TRAITS_BY_NAME,
    TRAITS_BY_TIER,
    TRAIT_TIER_WEIGHTS,
    ULTIMATE_ROLL_FLOOR,
    W_CORP_OUTFIT_IDS,
    W_CORP_WEAPON_IDS,
    WEAPON_LIGHT_BONUSES,
    WEAPONS,
    WEAPONS_BY_ID,
    WeaponItem,
    XIAO_BASE_DECK,
    XIAO_EGO_DECK,
    XIAO_WEAPON_ID,
    ZENA_LOCKED_DECK,
    ZENA_OUTFIT_ID,
    ZENA_WEAPON_ID,
    choose_personality_trait,
    weapon_light_bonuses,
)
from bot.data.lyozes import EGO_GIFTS
from bot.data.fixer_notes import (
    NOTE_CATEGORIES,
    NOTE_CATEGORY_ICONS,
    NOTE_CATEGORY_LABELS,
    catalog_entries,
    catalog_total,
    card_status_keys,
    fighter_status_keys,
    install_fixer_notes_schema,
    note_detail_text,
    note_entry_known,
    offer_discoveries,
    related_discoveries,
)
from bot.data.status_effects import (
    CHILL_STACK_CAP,
    STATUS_ICONS,
    apply_chill as apply_chill_status,
    apply_fragile_to_damage,
    begin_frozen_action,
    clamp_light,
    decay_chill_turn,
    effective_max_light as chill_max_light,
    finish_frozen_action,
    fragile_damage_multiplier,
    gain_light as grant_chill_light,
    reduce_chill,
    standard_negative_status_parts,
)
from bot.data.roguelike import (
    ROGUE_BOSS_TEMPLATES,
    ROGUE_TICKET_MAX,
    ROGUE_TICKET_MIN,
    apply_offer_to_member_state,
    choose_rogue_boss_locked,
    delete_rogue_run_locked,
    dumps_json,
    generate_rogue_offers_locked,
    install_rogue_schema,
    is_boss_floor,
    loads_json,
    member_has_pending_offers,
    pending_offers,
    rogue_enemy_bonuses,
    rogue_enemy_hp,
    rogue_member_rows_locked,
    rogue_regular_templates,
    rogue_run_locked,
    rogue_tier,
    roll_rogue_starter_loadout,
    roll_rogue_ticket_payout,
)
from bot.data.raid_dialogue import (
    DIALOGUE_KIND_LABELS,
    DIALOGUE_KINDS,
    pick_raid_death_line,
    pick_raid_kind_line,
    pick_raid_medicament_line,
    pick_raid_trickster_line,
    pick_raid_victory_line,
)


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
    clash_losses: int = 0
    backstreet_block_light_used: bool = False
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
    raid_focus_clash_bonus: int = 0
    raid_focus_locked: bool = False
    raid_focus_leader_id: Optional[int] = None
    raid_focus_loss_streak: int = 0
    raid_focus_stage: int = 0
    anchored_fragile: int = 0
    anchored_fragile_actions: int = 0
    raid_status_hp_reference: int = 0
    raid_round_status_damage: Dict[str, int] = field(default_factory=dict)
    raid_total_status_damage: Dict[str, int] = field(default_factory=dict)
    raid_medicament_round_heals: List[Tuple[str, int]] = field(default_factory=list)
    raid_medicament_heal_total: int = 0
    raid_medicament_fail_bonus: int = 0
    raid_shield_fail_bonus: int = 0
    raid_trickster_fail_bonus: int = 0
    raid_trickster_enraged: bool = False
    raid_trickster_rolled_this_round: bool = False
    raid_trickster_stolen_from_id: Optional[int] = None
    raid_trickster_punish_hits: int = 0
    raid_trickster_forced_attack: bool = False
    raid_trickster_fail_note: Optional[str] = None
    raid_trickster_pending_event: Optional["RaidTricksterSteal"] = None
    raid_lethal_hit_damage: int = 0
    raid_lethal_boss_key: str = ""
    raid_dialogues: Dict[str, List[str]] = field(default_factory=dict)
    implant_damage_bonus: float = 0.0
    implant_clash_bonus: int = 0
    raid_finale_cinematic_done: bool = False
    # Consecutive raid rounds without taking HP damage (out-of-combat regen).
    raid_safe_rounds: int = 0
    raid_round_start_hp: int = 0
    # V18 Silver Chain / Azure Dragon encounter state.
    rita_ego: bool = False
    rita_manifest_added: bool = False
    rita_and_over_pending: bool = False
    rita_grabbed_target_id: Optional[int] = None
    # Up... and Rush Forward alternate like Ammy's two stance forms.
    # "up" is the opening state; using either special switches to the other.
    rita_next_special: str = "up"
    dice_locked_turns: int = 0
    frozen_actions_queued: int = 0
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
    kaysey_phase_three_pending: bool = False
    kaysey_phase_three_announce: bool = False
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
    chill: int = 0
    bloodfeast: int = 0
    madness: int = 0
    madness_turns: int = 0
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
    run_traits: Set[str] = field(default_factory=set)
    ego_gifts: Set[str] = field(default_factory=set)
    card_mastery: Dict[str, int] = field(default_factory=dict)
    rogue_clash_bonus: int = 0
    rogue_damage_bonus: float = 0.0
    rogue_enemy: bool = False
    burn_applier_ref_hp: int = 0
    bleed_applier_ref_hp: int = 0
    fairy_applier_ref_hp: int = 0
    burn_applier_stacks: Dict[int, int] = field(default_factory=dict)
    bleed_applier_stacks: Dict[int, int] = field(default_factory=dict)
    fairy_applier_stacks: Dict[int, int] = field(default_factory=dict)
    pending_dot_credits: Dict[int, int] = field(default_factory=dict)
    eureka_natural_max_used: bool = False
    frozen_action_pending: bool = False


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
    left_notes: List[str] = field(default_factory=list)
    right_notes: List[str] = field(default_factory=list)
    left_clash_roll: int = 0
    right_clash_roll: int = 0
    raw_damage: int = 0
    damage_reason: str = ""


@dataclass
class BattleChallenge:
    guild_id: int
    channel_id: int
    challenger_id: int
    target_id: int
    mode: str
    created_at: float


@dataclass
class TeamBattleChallenge:
    guild_id: int
    channel_id: int
    challenger_id: int
    ally_id: int
    enemy1_id: int
    enemy2_id: int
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


class TeamBattleChallengeView(discord.ui.View):
    """2v2 challenge: any one enemy may Accept; challenger or either enemy may Decline."""

    def __init__(self, challenge: TeamBattleChallenge):
        super().__init__(timeout=BATTLE_CHALLENGE_TIMEOUT)
        self.challenge = challenge
        self.message: Optional[discord.Message] = None
        self.resolved = False

    def _enemy_ids(self) -> Set[int]:
        return {self.challenge.enemy1_id, self.challenge.enemy2_id}

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        uid = interaction.user.id
        # Accept/Decline buttons check roles individually; allow both enemies + challenger into the view.
        if uid in self._enemy_ids() or uid == self.challenge.challenger_id:
            return True
        await interaction.response.send_message(
            "Only a challenged enemy can Accept, and only an enemy or the challenger can Decline.",
            ephemeral=True,
        )
        return False

    @discord.ui.button(label="Accept", style=discord.ButtonStyle.success, emoji="⚔️")
    async def accept(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        if self.resolved:
            return
        if interaction.user.id not in self._enemy_ids():
            await interaction.response.send_message(
                "Only one of the challenged enemies can Accept this 2v2 fight.",
                ephemeral=True,
            )
            return
        self.resolved = True
        for item in self.children:
            if hasattr(item, "disabled"):
                item.disabled = True
        await interaction.response.edit_message(
            content=(
                f"2v2 challenge accepted by {interaction.user.mention}. "
                "Preparing the automatic team battle…"
            ),
            view=self,
        )
        self.stop()
        asyncio.create_task(start_accepted_team_battle(interaction, self.challenge))

    @discord.ui.button(label="Decline", style=discord.ButtonStyle.danger, emoji="✖️")
    async def decline(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        if self.resolved:
            return
        if interaction.user.id not in self._enemy_ids() and interaction.user.id != self.challenge.challenger_id:
            await interaction.response.send_message(
                "Only a challenged enemy or the challenger can Decline.",
                ephemeral=True,
            )
            return
        self.resolved = True
        for item in self.children:
            if hasattr(item, "disabled"):
                item.disabled = True
        await interaction.response.edit_message(
            content="The 2v2 challenge was declined.",
            view=self,
        )
        self.stop()
        clear_team_battle_reservations(self.challenge)

    async def on_timeout(self) -> None:
        if self.resolved:
            return
        self.resolved = True
        for item in self.children:
            if hasattr(item, "disabled"):
                item.disabled = True
        clear_team_battle_reservations(self.challenge)
        if self.message is not None:
            try:
                await self.message.edit(content="The 2v2 battle challenge expired.", view=self)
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
active_rogue_encounters: Set[int] = set()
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

INSTANCE_LOCK_HANDLE = None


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
        "trait_mythic": "ALTER TABLE players ADD COLUMN trait_mythic TEXT NOT NULL DEFAULT ''",
        "trait_legendary": "ALTER TABLE players ADD COLUMN trait_legendary TEXT NOT NULL DEFAULT ''",
        "trait_flex": "ALTER TABLE players ADD COLUMN trait_flex TEXT NOT NULL DEFAULT ''",
        "mythical_tickets": (
            "ALTER TABLE players ADD COLUMN mythical_tickets INTEGER NOT NULL DEFAULT 0"
        ),
        "implant_arms_xp": (
            "ALTER TABLE players ADD COLUMN implant_arms_xp INTEGER NOT NULL DEFAULT 0"
        ),
        "implant_body_xp": (
            "ALTER TABLE players ADD COLUMN implant_body_xp INTEGER NOT NULL DEFAULT 0"
        ),
        "implant_legs_xp": (
            "ALTER TABLE players ADD COLUMN implant_legs_xp INTEGER NOT NULL DEFAULT 0"
        ),
    }
    for column_name, statement in migrations.items():
        if column_name not in existing_columns:
            connection.execute(statement)

    # One-time migrate legacy single trait_name into the rarity-gated slot columns.
    connection.execute(
        """
        UPDATE players
        SET trait_mythic = trait_name
        WHERE COALESCE(trait_mythic, '') = ''
          AND COALESCE(trait_tier, '') = 'Mythic'
          AND COALESCE(trait_name, '') != ''
        """
    )
    connection.execute(
        """
        UPDATE players
        SET trait_legendary = trait_name
        WHERE COALESCE(trait_legendary, '') = ''
          AND COALESCE(trait_tier, '') = 'Legendary'
          AND COALESCE(trait_name, '') != ''
        """
    )
    connection.execute(
        """
        UPDATE players
        SET trait_flex = trait_name
        WHERE COALESCE(trait_flex, '') = ''
          AND COALESCE(trait_tier, '') IN ('Common', 'Rare', 'Very Rare')
          AND COALESCE(trait_name, '') != ''
        """
    )
    connection.execute(
        """
        UPDATE players
        SET trait_flex = trait_name
        WHERE COALESCE(trait_flex, '') = ''
          AND COALESCE(trait_mythic, '') = ''
          AND COALESCE(trait_legendary, '') = ''
          AND COALESCE(trait_name, '') != ''
        """
    )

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
        CREATE TABLE IF NOT EXISTS player_dialogues (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            kind TEXT NOT NULL,
            slot INTEGER NOT NULL,
            line TEXT NOT NULL,
            PRIMARY KEY (guild_id, user_id, kind, slot)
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
    preset_columns = {
        row[1] for row in connection.execute("PRAGMA table_info(build_presets)").fetchall()
    }
    for column_name, statement in {
        "trait_mythic": "ALTER TABLE build_presets ADD COLUMN trait_mythic TEXT NOT NULL DEFAULT ''",
        "trait_legendary": "ALTER TABLE build_presets ADD COLUMN trait_legendary TEXT NOT NULL DEFAULT ''",
        "trait_flex": "ALTER TABLE build_presets ADD COLUMN trait_flex TEXT NOT NULL DEFAULT ''",
    }.items():
        if column_name not in preset_columns:
            connection.execute(statement)
    connection.execute(
        """
        UPDATE build_presets
        SET trait_mythic = trait_name
        WHERE COALESCE(trait_mythic, '') = ''
          AND COALESCE(trait_legendary, '') = ''
          AND COALESCE(trait_flex, '') = ''
          AND COALESCE(trait_name, '') != ''
          AND EXISTS (
            SELECT 1 FROM players p
            WHERE p.guild_id = build_presets.guild_id
              AND p.user_id = build_presets.user_id
              AND p.trait_name = build_presets.trait_name
              AND COALESCE(p.trait_tier, '') = 'Mythic'
          )
        """
    )
    connection.execute(
        """
        UPDATE build_presets
        SET trait_legendary = trait_name
        WHERE COALESCE(trait_mythic, '') = ''
          AND COALESCE(trait_legendary, '') = ''
          AND COALESCE(trait_flex, '') = ''
          AND COALESCE(trait_name, '') != ''
          AND EXISTS (
            SELECT 1 FROM players p
            WHERE p.guild_id = build_presets.guild_id
              AND p.user_id = build_presets.user_id
              AND p.trait_name = build_presets.trait_name
              AND COALESCE(p.trait_tier, '') = 'Legendary'
          )
        """
    )
    connection.execute(
        """
        UPDATE build_presets
        SET trait_flex = trait_name
        WHERE COALESCE(trait_mythic, '') = ''
          AND COALESCE(trait_legendary, '') = ''
          AND COALESCE(trait_flex, '') = ''
          AND COALESCE(trait_name, '') != ''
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
        CREATE TABLE IF NOT EXISTS combat_locks (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            started_at REAL NOT NULL DEFAULT 0,
            PRIMARY KEY (guild_id, user_id)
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
    install_rogue_schema(connection)
    install_fixer_notes_schema(connection)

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


def can_summon_raid(member: discord.Member) -> bool:
    if can_use_admin_give(member):
        return True
    username = (member.name or "").strip().lower()
    return username in RAID_SUMMON_USERNAMES


TRAIT_YOUR_SHIELD = "Your Shield"
TRAIT_THE_NIGHTMARE = "The Nightmare"
TRAIT_THE_MEDICAMENT = "The Medicament"
TRAIT_THE_TRICKSTER = "The Trickster"


@dataclass(frozen=True)
class RaidMedicamentRevive:
    holder_id: int
    target_id: int
    restored: int


@dataclass(frozen=True)
class RaidTricksterSteal:
    holder_id: int
    victim_id: int
    boss_key: str
    boss_name: str


RAID_MEDICAMENT_REVIVE_CHANCE = 0.05
RAID_MEDICAMENT_REVIVE_FAIL_BONUS = 0.03
RAID_MEDICAMENT_REVIVE_INTERVAL = 2
RAID_MEDICAMENT_REVIVE_HP_PERCENT = 0.25
RAID_TRICKSTER_CHANCE = 0.25
RAID_TRICKSTER_LOW_HP_CHANCE = 0.40
RAID_TRICKSTER_FAIL_BONUS = 0.15
RAID_TRICKSTER_LOW_HP_RATIO = 0.30
RAID_TRICKSTER_PUNISH_MULT = 2.0
RAID_TRICKSTER_FORCED_CLASH = 10
RAID_SHIELD_SAVE_CHANCE = 0.60
RAID_SHIELD_FAIL_BONUS = 0.25
RAID_SHIELD_REFLECT_MULT = 3
RAID_SHIELD_THANKS_LINE = "Thanks."
RAID_KAYSEY_PHASE_THREE_CHANCE = 0.25
RAID_KAYSEY_PHASE_THREE_HP_BONUS = 0.25
TRAIT_FLEX_TIERS = frozenset({"Common", "Rare", "Very Rare"})


def trait_slot_column(tier: str) -> Optional[str]:
    if tier == "Mythic":
        return "trait_mythic"
    if tier == "Legendary":
        return "trait_legendary"
    if tier in TRAIT_FLEX_TIERS:
        return "trait_flex"
    return None


def equipped_trait_names(player: Optional[dict]) -> List[str]:
    if not player:
        return []
    names: List[str] = []
    for key in ("trait_mythic", "trait_legendary", "trait_flex"):
        value = str(player.get(key) or "").strip()
        if value and value not in names:
            names.append(value)
    # Legacy single-slot fallback for NPC/boss stubs and pre-migration rows.
    legacy = str(player.get("trait_name") or "").strip()
    if legacy and legacy not in names and not any(
        player.get(k) for k in ("trait_mythic", "trait_legendary", "trait_flex")
    ):
        names.append(legacy)
    return names


def has_trait(source: object, name: str) -> bool:
    player = getattr(source, "player", source)
    if isinstance(player, dict) and name in equipped_trait_names(player):
        return True
    run_traits = getattr(source, "run_traits", None)
    return bool(run_traits) and name in run_traits


def primary_equipped_trait(player: Optional[dict]) -> Optional[PersonalityTrait]:
    for name in equipped_trait_names(player):
        trait = TRAITS_BY_NAME.get(name)
        if trait is not None:
            return trait
    return None


def raid_unique_trait_holder(
    living: List["FighterState"],
    trait_name: str,
) -> Optional["FighterState"]:
    holders = [
        fighter
        for fighter in living
        if fighter.hp > 0
        and not fighter.raid_boss_key
        and has_trait(fighter, trait_name)
        and getattr(fighter.member, "id", None) is not None
    ]
    if not holders:
        return None
    holders.sort(key=lambda fighter: int(fighter.member.id))
    return holders[0]


def _sync_primary_trait_display_locked(guild_id: int, user_id: int) -> None:
    row = DB.execute(
        "SELECT trait_mythic, trait_legendary, trait_flex FROM players WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    ).fetchone()
    if row is None:
        return
    player = dict(row)
    trait = primary_equipped_trait(
        {
            "trait_mythic": player.get("trait_mythic", ""),
            "trait_legendary": player.get("trait_legendary", ""),
            "trait_flex": player.get("trait_flex", ""),
        }
    )
    if trait is None:
        DB.execute(
            """UPDATE players SET trait_name = '', trait_description = '', trait_tier = '',
               passive_name = '', passive_description = '' WHERE guild_id = ? AND user_id = ?""",
            (guild_id, user_id),
        )
        return
    DB.execute(
        """UPDATE players SET trait_name = ?, trait_description = ?, trait_tier = ?,
           passive_name = ?, passive_description = ? WHERE guild_id = ? AND user_id = ?""",
        (
            trait.name,
            trait.description,
            trait.tier,
            trait.passive_name,
            trait.passive_description,
            guild_id,
            user_id,
        ),
    )


def _set_trait_slot_locked(guild_id: int, user_id: int, trait: PersonalityTrait) -> Optional[str]:
    column = trait_slot_column(trait.tier)
    if column is None:
        return f"Trait tier **{trait.tier}** cannot be equipped."
    DB.execute(
        f"UPDATE players SET {column} = ? WHERE guild_id = ? AND user_id = ?",
        (trait.name, guild_id, user_id),
    )
    _sync_primary_trait_display_locked(guild_id, user_id)
    return None


def _clear_trait_from_slots_locked(guild_id: int, user_id: int, trait_name: str) -> None:
    row = DB.execute(
        "SELECT trait_mythic, trait_legendary, trait_flex FROM players WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    ).fetchone()
    if row is None:
        return
    for column in ("trait_mythic", "trait_legendary", "trait_flex"):
        if str(row[column] or "") == trait_name:
            DB.execute(
                f"UPDATE players SET {column} = '' WHERE guild_id = ? AND user_id = ?",
                (guild_id, user_id),
            )
    _sync_primary_trait_display_locked(guild_id, user_id)


def rank_from_arena_xp(net_xp: int) -> str:
    """Highest combat rank unlocked by current Arena XP. Discord roles are ignored."""
    xp = int(net_xp)
    current = "E"
    for rank in RANK_ORDER:
        if xp >= int(RANK_XP_THRESHOLDS[rank]):
            current = rank
    return current


def next_rank_threshold(net_xp: int) -> Tuple[Optional[str], Optional[int]]:
    """Return (next_rank, xp_required_for_that_rank), or (None, None) at S."""
    rank = rank_from_arena_xp(net_xp)
    index = rank_index(rank)
    if index >= len(RANK_ORDER) - 1:
        return None, None
    nxt = RANK_ORDER[index + 1]
    return nxt, int(RANK_XP_THRESHOLDS[nxt])


def arena_rank_change_text(stats: dict) -> str:
    previous = str(stats.get("previous_rank") or "")
    current = str(stats.get("rank") or "")
    if not previous or not current or previous == current:
        return ""
    arrow = "⬆️" if rank_index(current) > rank_index(previous) else "⬇️"
    return f" {arrow} **{previous} → {current} Rank**"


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
        mythic = str(row["trait_mythic"] or "")
        legendary = str(row["trait_legendary"] or "")
        flex = str(row["trait_flex"] or "")
        primary = primary_equipped_trait(dict(row))
        display_trait = primary.name if primary is not None else str(row["trait_name"] or "")
        DB.execute(
            """INSERT INTO build_presets
               (guild_id,user_id,preset_slot,name,weapon_id,outfit_id,trait_name,
                trait_mythic,trait_legendary,trait_flex,cards_json,saved_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(guild_id,user_id,preset_slot) DO UPDATE SET
                 name=excluded.name, weapon_id=excluded.weapon_id, outfit_id=excluded.outfit_id,
                 trait_name=excluded.trait_name, trait_mythic=excluded.trait_mythic,
                 trait_legendary=excluded.trait_legendary, trait_flex=excluded.trait_flex,
                 cards_json=excluded.cards_json, saved_at=excluded.saved_at""",
            (
                member.guild.id,
                member.id,
                slot,
                label,
                str(row["weapon_id"]),
                str(row["outfit_id"]),
                display_trait,
                mythic,
                legendary,
                flex,
                json.dumps(cards),
                time.time(),
            ),
        )
        DB.commit()
    return True, f"Saved **{label}** to preset **{slot}**."


def _preset_trait_names(saved: sqlite3.Row) -> List[str]:
    names: List[str] = []
    for key in ("trait_mythic", "trait_legendary", "trait_flex"):
        try:
            value = str(saved[key] or "").strip()
        except (KeyError, IndexError):
            value = ""
        if value and value not in names:
            names.append(value)
    if names:
        return names
    legacy = str(saved["trait_name"] or "").strip()
    if not legacy:
        return []
    trait = TRAITS_BY_NAME.get(legacy)
    if trait is None:
        return [legacy]
    column = trait_slot_column(trait.tier)
    # Legacy single-name presets still resolve to one equipped trait.
    return [legacy]


async def list_build_presets(member: discord.Member) -> List[dict]:
    async with database_lock:
        _ensure_player_locked(member)
        rows = DB.execute(
            """SELECT preset_slot,name,weapon_id,outfit_id,trait_name,
                      trait_mythic,trait_legendary,trait_flex,cards_json,saved_at
               FROM build_presets WHERE guild_id=? AND user_id=? ORDER BY preset_slot""",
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
        weapon_id, outfit_id = str(saved["weapon_id"]), str(saved["outfit_id"])
        trait_names = _preset_trait_names(saved)
        if weapon_id not in WEAPONS_BY_ID or outfit_id not in OUTFITS_BY_ID:
            return False, "That preset contains an item or trait no longer recognised by this bot version."
        if any(name not in TRAITS_BY_NAME for name in trait_names):
            return False, "That preset contains an item or trait no longer recognised by this bot version."
        for item_type, item_id in (("weapon", weapon_id), ("outfit", outfit_id)):
            owned = DB.execute("SELECT quantity FROM gear_inventory WHERE guild_id=? AND user_id=? AND item_type=? AND item_id=?", (member.guild.id, member.id, item_type, item_id)).fetchone()
            if owned is None or int(owned["quantity"] or 0) <= 0:
                return False, f"You no longer own the saved {item_type}: **{item_id}**."
        for trait_name in trait_names:
            owned_trait = DB.execute(
                "SELECT quantity FROM trait_inventory WHERE guild_id=? AND user_id=? AND trait_name=?",
                (member.guild.id, member.id, trait_name),
            ).fetchone()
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
        DB.execute(
            """UPDATE players SET weapon_id=?, outfit_id=?,
               trait_mythic='', trait_legendary='', trait_flex=''
               WHERE guild_id=? AND user_id=?""",
            (weapon_id, outfit_id, member.guild.id, member.id),
        )
        for trait_name in trait_names:
            trait = TRAITS_BY_NAME[trait_name]
            error = _set_trait_slot_locked(member.guild.id, member.id, trait)
            if error:
                return False, error
        if not trait_names:
            _sync_primary_trait_display_locked(member.guild.id, member.id)
        DB.execute("DELETE FROM decks WHERE guild_id=? AND user_id=?", (member.guild.id, member.id))
        for idx, card_id in enumerate(cards, 1):
            DB.execute("INSERT INTO decks (guild_id,user_id,slot,card_id) VALUES (?,?,?,?)", (member.guild.id, member.id, idx, card_id))
        DB.commit()
        label = str(saved["name"])
    trait_label = ", ".join(trait_names) if trait_names else "no traits"
    return True, f"Loaded preset **{slot} — {label}**: weapon, outfit, traits ({trait_label}) and saved five-card deck restored."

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
    if include_signature:
        for sid in weapon_signature_ids(fighter.weapon):
            if sid not in fighter.draw_pile:
                fighter.draw_pile.append(sid)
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
            restore_light(fighter, 3)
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
                    clamp_light(fighter)
                else:
                    preferred = KAYSEY_DESPERATE_STAGE_PAGE.get(fighter.desperation)
                    if preferred:
                        _remove_card_from_fighter_zones(fighter, preferred)
                        fighter.hand.insert(0, preferred)
                        fighter.light = max(fighter.light, min(fighter.max_light, CARDS_BY_ID[preferred].cost))
                        clamp_light(fighter)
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
                clamp_light(fighter)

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


async def add_mythical_tickets(member: discord.Member, amount: int) -> int:
    async with database_lock:
        _ensure_player_locked(member)
        DB.execute(
            "UPDATE players SET mythical_tickets = MAX(0, COALESCE(mythical_tickets, 0) + ?) WHERE guild_id = ? AND user_id = ?",
            (int(amount), member.guild.id, member.id),
        )
        DB.commit()
        row = DB.execute(
            "SELECT mythical_tickets FROM players WHERE guild_id = ? AND user_id = ?",
            (member.guild.id, member.id),
        ).fetchone()
        return int(row["mythical_tickets"] or 0)


def _duplicate_sell_price(rarity_or_tier: str) -> int:
    return int(DUPLICATE_SELL_POOL_TICKETS.get(str(rarity_or_tier), 1))


async def sell_all_duplicate_copies(member: discord.Member) -> Tuple[int, int]:
    """Sell quantity-1 of every stored gear/trait copy. Returns (items_sold, tickets_earned)."""
    async with database_lock:
        _ensure_player_locked(member)
        sold = 0
        tickets = 0
        gear_rows = DB.execute(
            "SELECT item_type, item_id, quantity FROM gear_inventory WHERE guild_id = ? AND user_id = ?",
            (member.guild.id, member.id),
        ).fetchall()
        for row in gear_rows:
            quantity = int(row["quantity"] or 0)
            extra = max(0, quantity - 1)
            if extra <= 0:
                continue
            item_type = str(row["item_type"])
            item_id = str(row["item_id"])
            item = WEAPONS_BY_ID.get(item_id) if item_type == "weapon" else OUTFITS_BY_ID.get(item_id)
            rarity = item.rarity if item is not None else "Common"
            price = _duplicate_sell_price(rarity)
            tickets += extra * price
            sold += extra
            DB.execute(
                "UPDATE gear_inventory SET quantity = 1 WHERE guild_id = ? AND user_id = ? AND item_type = ? AND item_id = ?",
                (member.guild.id, member.id, item_type, item_id),
            )
        trait_rows = DB.execute(
            "SELECT trait_name, quantity FROM trait_inventory WHERE guild_id = ? AND user_id = ?",
            (member.guild.id, member.id),
        ).fetchall()
        for row in trait_rows:
            quantity = int(row["quantity"] or 0)
            extra = max(0, quantity - 1)
            if extra <= 0:
                continue
            trait = TRAITS_BY_NAME.get(str(row["trait_name"]))
            tier = trait.tier if trait is not None else "Common"
            price = _duplicate_sell_price(tier)
            tickets += extra * price
            sold += extra
            DB.execute(
                "UPDATE trait_inventory SET quantity = 1 WHERE guild_id = ? AND user_id = ? AND trait_name = ?",
                (member.guild.id, member.id, str(row["trait_name"])),
            )
        if tickets:
            DB.execute(
                "UPDATE players SET reroll_credits = COALESCE(reroll_credits, 0) + ? WHERE guild_id = ? AND user_id = ?",
                (tickets, member.guild.id, member.id),
            )
        DB.commit()
        return sold, tickets


async def forge_pool_to_unique(member: discord.Member, *, all_available: bool = False) -> Tuple[bool, str]:
    async with database_lock:
        row = _ensure_player_locked(member)
        pool = int(row["reroll_credits"] or 0)
        rate = max(1, int(POOL_TO_UNIQUE_RATE))
        conversions = pool // rate if all_available else (1 if pool >= rate else 0)
        if conversions <= 0:
            return False, f"Need **{rate} Pool Tickets** to forge 1 Unique Ticket (you have {pool})."
        spent = conversions * rate
        DB.execute(
            """
            UPDATE players
            SET reroll_credits = reroll_credits - ?,
                unique_tickets = COALESCE(unique_tickets, 0) + ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (spent, conversions, member.guild.id, member.id),
        )
        DB.commit()
    return True, f"Forged **{conversions} Unique Ticket(s)** from **{spent} Pool Tickets**."


async def forge_unique_to_mythical(member: discord.Member, *, all_available: bool = False) -> Tuple[bool, str]:
    async with database_lock:
        row = _ensure_player_locked(member)
        unique = int(row["unique_tickets"] or 0)
        rate = max(1, int(UNIQUE_TO_MYTHICAL_RATE))
        conversions = unique // rate if all_available else (1 if unique >= rate else 0)
        if conversions <= 0:
            return False, f"Need **{rate} Unique Tickets** to forge 1 Mythical Ticket (you have {unique})."
        spent = conversions * rate
        DB.execute(
            """
            UPDATE players
            SET unique_tickets = unique_tickets - ?,
                mythical_tickets = COALESCE(mythical_tickets, 0) + ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (spent, conversions, member.guild.id, member.id),
        )
        DB.commit()
    return True, f"Forged **{conversions} Mythical Ticket(s)** from **{spent} Unique Tickets**."


def apply_fighter_implants(fighter: FighterState, player: dict) -> None:
    """Attach persistent implant combat bonuses. Raid/NPC stubs without XP stay at 0."""
    if fighter.raid_boss_key:
        return
    arms_level = implant_level(implant_xp_from_player(player, "arms"))
    legs_level = implant_level(implant_xp_from_player(player, "legs"))
    fighter.implant_damage_bonus = implant_arm_damage_bonus(arms_level)
    fighter.implant_clash_bonus = implant_leg_clash_bonus(legs_level)


def implant_outgoing_damage_mult(fighter: FighterState) -> float:
    return 1.0 + max(0.0, float(getattr(fighter, "implant_damage_bonus", 0.0) or 0.0))


def player_implant_hp_bonus(player: dict) -> int:
    base = max(1, int(player.get("max_hp") or 0))
    level = implant_level(implant_xp_from_player(player, "body"))
    return max(0, round(base * implant_body_hp_bonus(level)))


async def feed_implant_xp(
    member: discord.Member,
    slot: str,
    ticket_kind: str,
    amount: int,
) -> Tuple[bool, str]:
    """Spend pool/unique/mythical tickets into one implant slot. amount <= 0 spends all."""
    slot = str(slot or "").strip().lower()
    ticket_kind = str(ticket_kind or "").strip().lower()
    xp_column = IMPLANT_SLOT_COLUMNS.get(slot)
    ticket_column = IMPLANT_TICKET_COLUMNS.get(ticket_kind)
    xp_each = IMPLANT_XP_PER_TICKET.get(ticket_kind)
    if xp_column is None or ticket_column is None or xp_each is None:
        return False, "Unknown implant or ticket type."
    async with database_lock:
        row = _ensure_player_locked(member)
        have = max(0, int(row[ticket_column] or 0))
        spend = have if amount <= 0 else min(have, max(0, int(amount)))
        if spend <= 0:
            label = IMPLANT_TICKET_LABELS[ticket_kind]
            return False, f"You have no {label}s to feed into {IMPLANT_SLOT_LABELS[slot]}."
        old_xp = max(0, int(row[xp_column] or 0))
        gained = spend * int(xp_each)
        new_xp = old_xp + gained
        DB.execute(
            f"UPDATE players SET {ticket_column} = {ticket_column} - ?, {xp_column} = ? "
            "WHERE guild_id = ? AND user_id = ?",
            (spend, new_xp, member.guild.id, member.id),
        )
        DB.commit()
    old_level = implant_level(old_xp)
    new_level, into_level, need = implant_progress(new_xp)
    slot_name = IMPLANT_SLOT_LABELS[slot]
    ticket_name = IMPLANT_TICKET_LABELS[ticket_kind] + ("s" if spend != 1 else "")
    bonus = implant_bonus_text(slot, new_level)
    if new_level > old_level:
        return True, (
            f"Fed **{spend} {ticket_name}** into **{slot_name}** (+{gained:,} XP). "
            f"**Lv {old_level} → Lv {new_level}** ({bonus}). "
            f"Next: **{into_level:,}/{need:,} XP**."
        )
    return True, (
        f"Fed **{spend} {ticket_name}** into **{slot_name}** (+{gained:,} XP). "
        f"Still **Lv {new_level}** ({bonus}). Next: **{into_level:,}/{need:,} XP**."
    )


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
    Rank is derived from net Arena XP and is applied as soon as a threshold is crossed.
    """
    delta = int(delta)
    async with database_lock:
        player = _ensure_player_locked(member)
        old_rank = str(player["rank"])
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
        player = _ensure_player_locked(member)
        DB.commit()
        row = DB.execute(
            "SELECT * FROM arena_xp WHERE guild_id = ? AND user_id = ?",
            (member.guild.id, member.id),
        ).fetchone()
        payload = dict(row)
        payload["previous_rank"] = old_rank
        payload["rank"] = str(player["rank"])
        return payload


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
    _discover_note_locked(guild_id, user_id, "trait", trait_name)


def _ensure_trait_inventory_locked(row: sqlite3.Row) -> None:
    guild_id = int(row["guild_id"])
    user_id = int(row["user_id"])
    names = equipped_trait_names(dict(row))
    for name in names:
        if not name:
            continue
        exists = DB.execute(
            "SELECT 1 FROM trait_inventory WHERE guild_id = ? AND user_id = ? AND trait_name = ?",
            (guild_id, user_id, name),
        ).fetchone()
        if exists is None:
            _add_trait_inventory_locked(guild_id, user_id, name, 1)


def _owned_trait_names_locked(guild_id: int, user_id: int) -> Set[str]:
    rows = DB.execute(
        """
        SELECT trait_name FROM trait_inventory
        WHERE guild_id = ? AND user_id = ? AND COALESCE(quantity, 0) > 0
        """,
        (guild_id, user_id),
    ).fetchall()
    return {str(row["trait_name"]).strip() for row in rows if str(row["trait_name"] or "").strip()}


def _owned_gear_ids_locked(guild_id: int, user_id: int, item_type: str) -> Set[str]:
    rows = DB.execute(
        """
        SELECT item_id FROM gear_inventory
        WHERE guild_id = ? AND user_id = ? AND item_type = ? AND COALESCE(quantity, 0) > 0
        """,
        (guild_id, user_id, item_type),
    ).fetchall()
    return {str(row["item_id"]).strip() for row in rows if str(row["item_id"] or "").strip()}


def _gear_item_id(item) -> str:
    return str(getattr(item, "weapon_id", None) or getattr(item, "outfit_id", "") or "")


def choose_mythic_personality_trait(
    exclude: Optional[Set[str]] = None,
) -> Optional[PersonalityTrait]:
    catalog = list(TRAITS_BY_TIER.get("Mythic") or [])
    if not catalog:
        catalog = list(TRAITS_BY_TIER.get("Legendary") or [])
    blocked = exclude or set()
    pool = [trait for trait in catalog if trait.name not in blocked]
    if not pool:
        return None
    return random.choice(pool)


def choose_unique_personality_trait() -> PersonalityTrait:
    tier = "Mythic" if random.random() < UNIQUE_ROLL_MYTHIC_CHANCE else "Legendary"
    pool = TRAITS_BY_TIER.get(tier) or TRAITS_BY_TIER["Legendary"]
    return random.choice(pool)


def _mythic_gear_choice(items, exclude_ids: Optional[Set[str]] = None):
    blocked = exclude_ids or set()
    mythic = [
        item for item in items
        if item.rarity == "Mythic" and _gear_item_id(item) not in blocked
    ]
    if not mythic:
        return None
    return random.choice(mythic)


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
    slot = trait_slot_column(trait.tier)
    if slot is None:
        return False, f"**{trait.tier}** traits cannot be equipped in the current slot rules."
    async with database_lock:
        row = _ensure_player_locked(member)
        _ensure_trait_inventory_locked(row)
        owned = DB.execute(
            "SELECT quantity FROM trait_inventory WHERE guild_id = ? AND user_id = ? AND trait_name = ?",
            (member.guild.id, member.id, trait.name),
        ).fetchone()
        if owned is None or int(owned["quantity"] or 0) <= 0:
            return False, "That trait is not in your trait storage."
        error = _set_trait_slot_locked(member.guild.id, member.id, trait)
        if error:
            return False, error
        DB.commit()
    slot_label = {"trait_mythic": "Mythic", "trait_legendary": "Legendary", "trait_flex": "Flex"}.get(slot, slot)
    return True, f"Equipped **{trait.tier} — {trait.name}** into the **{slot_label}** slot."


async def roll_traits_for(
    member: discord.Member,
    count: int = 1,
    unique: bool = False,
    mythical: bool = False,
) -> Tuple[bool, str, List[PersonalityTrait]]:
    requested = max(1, min(MAX_MULTI_ROLL, int(count)))
    async with database_lock:
        row = _ensure_player_locked(member)
        if mythical:
            currency_col = "mythical_tickets"
            label = "Mythical Ticket"
            picker = choose_mythic_personality_trait
        elif unique:
            currency_col = "unique_tickets"
            label = "Unique Ticket"
            picker = choose_unique_personality_trait
        else:
            currency_col = "reroll_credits"
            label = "Pool Ticket"
            picker = choose_personality_trait
        currency = int(row[currency_col] or 0)
        if currency <= 0:
            return False, f"You have no {label}s left.", []
        cost = min(requested, currency)
        owned: Set[str] = set()
        if mythical:
            _ensure_trait_inventory_locked(row)
            owned = _owned_trait_names_locked(member.guild.id, member.id)
        results: List[PersonalityTrait] = []
        for _ in range(cost):
            if mythical:
                trait = choose_mythic_personality_trait(owned)
                if trait is None:
                    break
                owned.add(trait.name)
            else:
                trait = picker()
            results.append(trait)
        if not results:
            if mythical:
                return False, "You already own every Mythic trait. The Mythical Ticket was not spent.", []
            return False, f"You have no {label}s left.", []
        cost = len(results)
        _ensure_trait_inventory_locked(row)
        for trait in results:
            _add_trait_inventory_locked(member.guild.id, member.id, trait.name)
        best = max(results, key=lambda t: list(TRAIT_TIER_WEIGHTS).index(t.tier))
        _set_trait_slot_locked(member.guild.id, member.id, best)
        DB.execute(
            f"UPDATE players SET {currency_col} = {currency_col} - ? WHERE guild_id = ? AND user_id = ?",
            (cost, member.guild.id, member.id),
        )
        DB.commit()
        return True, best.name, results


async def roll_gear_batch(
    member: discord.Member,
    item_type: str,
    count: int = 1,
    unique: bool = False,
    mythical: bool = False,
):
    requested = max(1, min(MAX_MULTI_ROLL, int(count)))
    if item_type not in {"weapon", "outfit"}:
        return False, "Unknown gear type.", []
    async with database_lock:
        row = _ensure_player_locked(member)
        if mythical:
            currency_col = "mythical_tickets"
            label = "Mythical Ticket"
        elif unique:
            currency_col = "unique_tickets"
            label = "Unique Ticket"
        else:
            currency_col = "reroll_credits"
            label = "Pool Ticket"
        currency = int(row[currency_col] or 0)
        if currency <= 0:
            return False, f"You have no {label}s left.", []
        cost = min(requested, currency)
        if item_type == "weapon":
            pool = [item for item in WEAPONS if item.weapon_id not in NON_ROLLABLE_WEAPON_IDS]
        else:
            pool = [item for item in OUTFITS if item.outfit_id not in NON_ROLLABLE_OUTFIT_IDS]
        results = []
        current_id = str(row["weapon_id"] if item_type == "weapon" else row["outfit_id"])
        owned_ids: Set[str] = set()
        if mythical:
            _ensure_equipped_inventory_locked(row)
            owned_ids = _owned_gear_ids_locked(member.guild.id, member.id, item_type)
        for _ in range(cost):
            if mythical:
                item = _mythic_gear_choice(pool, owned_ids)
                if item is None:
                    break
                owned_ids.add(_gear_item_id(item))
            elif unique:
                item = _unique_gear_choice(pool)
            else:
                item = _weighted_gear_choice(pool, current_id, str(row["rank"]))
            results.append(item)
            iid = item.weapon_id if item_type == "weapon" else item.outfit_id
            _add_inventory_item_locked(member.guild.id, member.id, item_type, iid)
        if not results:
            if mythical:
                return False, f"You already own every Mythic {item_type}. The Mythical Ticket was not spent.", []
            return False, f"You have no {label}s left.", []
        cost = len(results)
        rarity_order = {"Common": 0, "Rare": 1, "Very Rare": 2, "Legendary": 3, "Mythic": 4}
        best = max(results, key=lambda i: (rarity_order.get(i.rarity, 0), rank_index(i.rank)))
        best_id = best.weapon_id if item_type == "weapon" else best.outfit_id
        column = "weapon_id" if item_type == "weapon" else "outfit_id"
        DB.execute(
            f"UPDATE players SET {column} = ?, {currency_col} = {currency_col} - ? WHERE guild_id = ? AND user_id = ?",
            (best_id, cost, member.guild.id, member.id),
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
        if category in {"mythical", "mythic", "mythicalticket", "mythicaltickets"}:
            DB.execute("UPDATE players SET mythical_tickets = MAX(0, COALESCE(mythical_tickets, 0) - ?) WHERE guild_id = ? AND user_id = ?", (amount, member.guild.id, member.id))
            DB.commit()
            return f"removed {amount} Mythical Ticket(s)"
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
            if trait.name in equipped_trait_names(dict(row)) and newq == 0:
                _clear_trait_from_slots_locked(member.guild.id, member.id, trait.name)
                refreshed = DB.execute(
                    "SELECT trait_mythic, trait_legendary, trait_flex FROM players WHERE guild_id=? AND user_id=?",
                    (member.guild.id, member.id),
                ).fetchone()
                if refreshed is not None and not any(
                    str(refreshed[c] or "") for c in ("trait_mythic", "trait_legendary", "trait_flex")
                ):
                    fallback_trait = PERSONALITY_TRAITS[0]
                    _add_trait_inventory_locked(member.guild.id, member.id, fallback_trait.name)
                    _set_trait_slot_locked(member.guild.id, member.id, fallback_trait)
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
    _discover_note_locked(guild_id, user_id, item_type, item_id)


def _discover_note_locked(guild_id: int, user_id: int, category: str, entry_id: str) -> None:
    entry_id = str(entry_id or "")
    if category == "mastery":
        category = "card"
    if not note_entry_known(category, entry_id):
        return
    seen: Set[Tuple[str, str]] = set()
    stack: List[Tuple[str, str]] = [(category, entry_id)]
    while stack:
        cat, eid = stack.pop()
        key = (cat, eid)
        if key in seen:
            continue
        seen.add(key)
        if not note_entry_known(cat, eid):
            continue
        DB.execute(
            """INSERT OR IGNORE INTO fixer_notes(guild_id,user_id,category,entry_id,discovered_at)
               VALUES(?,?,?,?,?)""",
            (int(guild_id), int(user_id), cat, eid, time.time()),
        )
        stack.extend(related_discoveries(cat, eid))


def _discover_notes_locked(guild_id: int, user_id: int, pairs: Sequence[Tuple[str, str]]) -> None:
    for category, entry_id in pairs:
        _discover_note_locked(guild_id, user_id, category, entry_id)


def seed_fixer_notes_locked(guild_id: int, user_id: int) -> None:
    for row in DB.execute(
        "SELECT item_type, item_id FROM gear_inventory WHERE guild_id=? AND user_id=? AND COALESCE(quantity,0)>0",
        (int(guild_id), int(user_id)),
    ):
        item_type = str(row["item_type"] or "")
        category = "weapon" if item_type == "weapon" else "outfit"
        _discover_note_locked(guild_id, user_id, category, str(row["item_id"]))
    for row in DB.execute(
        "SELECT trait_name FROM trait_inventory WHERE guild_id=? AND user_id=? AND COALESCE(quantity,0)>0",
        (int(guild_id), int(user_id)),
    ):
        _discover_note_locked(guild_id, user_id, "trait", str(row["trait_name"]))
    for row in DB.execute(
        "SELECT card_id FROM decks WHERE guild_id=? AND user_id=?",
        (int(guild_id), int(user_id)),
    ):
        _discover_note_locked(guild_id, user_id, "card", str(row["card_id"]))
    try:
        mastery_rows = DB.execute(
            "SELECT card_id FROM card_mastery WHERE guild_id=? AND user_id=?",
            (int(guild_id), int(user_id)),
        )
    except sqlite3.OperationalError:
        mastery_rows = []
    for row in mastery_rows:
        _discover_note_locked(guild_id, user_id, "card", str(row["card_id"]))
    try:
        gift_rows = DB.execute(
            "SELECT gift_id FROM ego_gift_inventory WHERE guild_id=? AND user_id=? AND COALESCE(quantity,0)>0",
            (int(guild_id), int(user_id)),
        )
    except sqlite3.OperationalError:
        gift_rows = []
    for row in gift_rows:
        _discover_note_locked(guild_id, user_id, "gift", str(row["gift_id"]))
    player = DB.execute(
        """SELECT weapon_id, outfit_id, trait_name, trait_mythic, trait_legendary, trait_flex
           FROM players WHERE guild_id=? AND user_id=?""",
        (int(guild_id), int(user_id)),
    ).fetchone()
    if player is None:
        return
    _discover_note_locked(guild_id, user_id, "weapon", str(player["weapon_id"] or ""))
    _discover_note_locked(guild_id, user_id, "outfit", str(player["outfit_id"] or ""))
    for name in (player["trait_name"], player["trait_mythic"], player["trait_legendary"], player["trait_flex"]):
        if name:
            _discover_note_locked(guild_id, user_id, "trait", str(name))


def load_fixer_notes_locked(guild_id: int, user_id: int) -> Dict[str, Set[str]]:
    discovered = {category: set() for category in NOTE_CATEGORIES}
    for row in DB.execute(
        "SELECT category, entry_id FROM fixer_notes WHERE guild_id=? AND user_id=?",
        (int(guild_id), int(user_id)),
    ):
        category = str(row["category"])
        if category in discovered:
            discovered[category].add(str(row["entry_id"]))
    return discovered


async def load_fixer_notes(member: discord.Member) -> Dict[str, Set[str]]:
    async with database_lock:
        seed_fixer_notes_locked(member.guild.id, member.id)
        discovered = load_fixer_notes_locked(member.guild.id, member.id)
        DB.commit()
        return discovered


def fixer_note_member(fighter: FighterState) -> Optional[discord.Member]:
    if getattr(fighter, "raid_boss_key", None) or getattr(fighter, "rogue_enemy", False):
        return None
    member = getattr(fighter, "member", None)
    if not isinstance(member, discord.Member) or member.bot:
        return None
    return member


async def discover_combat_notes(
    left: FighterState,
    right: FighterState,
    left_card: CombatCard,
    right_card: CombatCard,
) -> None:
    jobs: List[Tuple[discord.Member, List[Tuple[str, str]]]] = []
    for fighter, own_card, other_card in (
        (left, left_card, right_card),
        (right, right_card, left_card),
    ):
        member = fixer_note_member(fighter)
        if member is None:
            continue
        found: List[Tuple[str, str]] = [("status", key) for key in fighter_status_keys(fighter)]
        found.extend(("status", key) for key in card_status_keys(own_card))
        found.extend(("status", key) for key in card_status_keys(other_card))
        if found:
            jobs.append((member, found))
    if not jobs:
        return
    async with database_lock:
        for member, found in jobs:
            _discover_notes_locked(member.guild.id, member.id, found)
        DB.commit()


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
        _discover_note_locked(guild_id, user_id, item_type, item_id)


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


def _apply_xp_rank_to_player_locked(guild_id: int, user_id: int) -> Optional[sqlite3.Row]:
    """Set rank and persistent HP from Arena XP. Player row must already exist."""
    _ensure_arena_xp_row_locked(guild_id, user_id)
    xp_row = DB.execute(
        "SELECT net_xp FROM arena_xp WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    ).fetchone()
    current_rank = rank_from_arena_xp(int(xp_row["net_xp"] or 0) if xp_row else 0)
    current_max_hp = RANK_MAX_HP[current_rank]
    row = DB.execute(
        "SELECT * FROM players WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    ).fetchone()
    if row is None:
        return None
    old_rank = row["rank"]
    old_max_hp = max(1, int(row["max_hp"]))
    old_hp = int(row["hp"])
    if old_rank == current_rank and old_max_hp == current_max_hp:
        return row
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
    return DB.execute(
        "SELECT * FROM players WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    ).fetchone()


def _resync_all_ranks_from_xp_locked() -> int:
    rows = list(DB.execute("SELECT guild_id, user_id FROM players"))
    for row in rows:
        _apply_xp_rank_to_player_locked(int(row["guild_id"]), int(row["user_id"]))
    return len(rows)


def _ensure_player_locked(member: discord.Member) -> sqlite3.Row:
    """Create/synchronise a player. Caller must hold database_lock."""
    guild_id = member.guild.id
    user_id = member.id
    _ensure_arena_xp_row_locked(guild_id, user_id)
    xp_row = DB.execute(
        "SELECT net_xp FROM arena_xp WHERE guild_id = ? AND user_id = ?",
        (guild_id, user_id),
    ).fetchone()
    current_rank = rank_from_arena_xp(int(xp_row["net_xp"] or 0) if xp_row else 0)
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
                passive_name, passive_description, knocked_out_until,
                trait_mythic, trait_legendary, trait_flex
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, ?, ?)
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
                trait.name if trait_slot_column(trait.tier) == "trait_mythic" else "",
                trait.name if trait_slot_column(trait.tier) == "trait_legendary" else "",
                trait.name if trait_slot_column(trait.tier) == "trait_flex" else "",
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

    row = _apply_xp_rank_to_player_locked(guild_id, user_id) or row

    _ensure_equipped_inventory_locked(row)
    _ensure_trait_inventory_locked(row)
    DB.commit()
    return row



async def get_player(member: discord.Member) -> dict:
    async with database_lock:
        row = _ensure_player_locked(member)
        return dict(row)


def _player_dialogue_map_locked(guild_id: int, user_id: int) -> Dict[str, List[str]]:
    rows = DB.execute(
        """
        SELECT kind, slot, line
        FROM player_dialogues
        WHERE guild_id = ? AND user_id = ?
        ORDER BY kind, slot
        """,
        (int(guild_id), int(user_id)),
    ).fetchall()
    mapping: Dict[str, List[str]] = {kind: [] for kind in DIALOGUE_KINDS}
    for row in rows:
        kind = str(row["kind"] or "").strip().lower()
        line = str(row["line"] or "").strip()
        if kind not in mapping or not line:
            continue
        mapping[kind].append(line)
    return mapping


def _replace_player_dialogue_kind_locked(
    guild_id: int,
    user_id: int,
    kind: str,
    lines: Sequence[str],
) -> List[str]:
    cleaned: List[str] = []
    seen: Set[str] = set()
    for raw in lines:
        text = " ".join(str(raw or "").split()).strip()
        if not text or text.casefold() in seen:
            continue
        seen.add(text.casefold())
        cleaned.append(text[:MAX_DIALOGUE_LINE_LENGTH])
        if len(cleaned) >= MAX_PLAYER_DIALOGUE_LINES:
            break
    DB.execute(
        "DELETE FROM player_dialogues WHERE guild_id = ? AND user_id = ? AND kind = ?",
        (int(guild_id), int(user_id), str(kind)),
    )
    for slot, line in enumerate(cleaned):
        DB.execute(
            """
            INSERT INTO player_dialogues (guild_id, user_id, kind, slot, line)
            VALUES (?, ?, ?, ?, ?)
            """,
            (int(guild_id), int(user_id), str(kind), slot, line),
        )
    DB.commit()
    return cleaned


async def get_player_dialogues(member: discord.Member) -> Dict[str, List[str]]:
    async with database_lock:
        _ensure_player_locked(member)
        return _player_dialogue_map_locked(member.guild.id, member.id)


async def add_player_dialogue_line(member: discord.Member, kind: str, line: str) -> Tuple[bool, str]:
    name = str(kind or "").strip().lower()
    if name not in DIALOGUE_KINDS:
        return False, "Unknown dialogue category."
    text = " ".join(str(line or "").split()).strip()
    if not text:
        return False, "Write a line first."
    if len(text) > MAX_DIALOGUE_LINE_LENGTH:
        return False, f"Keep it under {MAX_DIALOGUE_LINE_LENGTH} characters."
    async with database_lock:
        _ensure_player_locked(member)
        current = _player_dialogue_map_locked(member.guild.id, member.id).get(name, [])
        if any(item.casefold() == text.casefold() for item in current):
            return False, "That line is already on the list."
        if len(current) >= MAX_PLAYER_DIALOGUE_LINES:
            return False, f"This list is full ({MAX_PLAYER_DIALOGUE_LINES} lines)."
        updated = _replace_player_dialogue_kind_locked(
            member.guild.id, member.id, name, [*current, text],
        )
    return True, f"Saved ({len(updated)}/{MAX_PLAYER_DIALOGUE_LINES})."


async def remove_player_dialogue_line(member: discord.Member, kind: str, index: int) -> Tuple[bool, str]:
    name = str(kind or "").strip().lower()
    if name not in DIALOGUE_KINDS:
        return False, "Unknown dialogue category."
    async with database_lock:
        _ensure_player_locked(member)
        current = list(_player_dialogue_map_locked(member.guild.id, member.id).get(name, []))
        if index < 0 or index >= len(current):
            return False, "That line is not on the list."
        current.pop(index)
        _replace_player_dialogue_kind_locked(member.guild.id, member.id, name, current)
    return True, "Removed."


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


def _clip_embed_text(text: str, limit: int = 1024) -> str:
    value = str(text or "").strip() or "—"
    if len(value) <= limit:
        return value
    return value[: max(1, limit - 1)] + "…"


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
    roster_message: Optional[discord.Message] = None
    start_task: Optional[asyncio.Task] = None
    roster_refresh_task: Optional[asyncio.Task] = None
    roster_pending: bool = False
    running: bool = False
    hard_mode: bool = False


@dataclass
class RaidRosterPerson:
    member: discord.Member
    rank: str
    hp: int
    max_hp: int
    preset_name: str
    alive: Optional[bool] = None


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
        await request_raid_roster_refresh(self.lobby)

    @discord.ui.button(label="Leave Raid", style=discord.ButtonStyle.secondary, emoji="↩️")
    async def leave_raid(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        self.lobby.participant_ids.discard(interaction.user.id)
        await interaction.response.send_message(
            f"Left the raid. **{len(self.lobby.participant_ids)}** participant(s) remain.", ephemeral=True
        )
        await request_raid_roster_refresh(self.lobby)


RAID_ROSTER_FILENAME = "raid_roster.jpg"
RAID_ROSTER_COLUMNS = 4
RAID_ROSTER_AVATAR = 128
RAID_ROSTER_PAD = 14
RAID_ROSTER_TEXT_H = 82
_RAID_ROSTER_FONTS: Dict[int, object] = {}


def _raid_roster_font(size: int):
    cached = _RAID_ROSTER_FONTS.get(size)
    if cached is not None:
        return cached
    from PIL import ImageFont

    font = None
    for path in (
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    ):
        if path.exists():
            try:
                font = ImageFont.truetype(str(path), size)
                break
            except OSError:
                continue
    if font is None:
        font = ImageFont.load_default()
    _RAID_ROSTER_FONTS[size] = font
    return font


def _fit_drawn_text(draw, text: str, font, max_width: int) -> str:
    value = str(text or "").strip() or "—"
    if draw.textlength(value, font=font) <= max_width:
        return value
    ellipsis = "…"
    while value and draw.textlength(value + ellipsis, font=font) > max_width:
        value = value[:-1]
    return (value + ellipsis) if value else ellipsis


def matching_preset_name(player: dict, presets: List[dict]) -> str:
    weapon = str(player.get("weapon_id") or "")
    outfit = str(player.get("outfit_id") or "")
    current = (
        str(player.get("trait_mythic") or "").strip(),
        str(player.get("trait_legendary") or "").strip(),
        str(player.get("trait_flex") or "").strip(),
    )
    for row in presets:
        mythic = str(row.get("trait_mythic") or "").strip()
        legendary = str(row.get("trait_legendary") or "").strip()
        flex = str(row.get("trait_flex") or "").strip()
        if not (mythic or legendary or flex):
            legacy = str(row.get("trait_name") or "").strip()
            if legacy:
                trait = TRAITS_BY_NAME.get(legacy)
                column = trait_slot_column(trait.tier) if trait is not None else "trait_flex"
                if column == "trait_mythic":
                    mythic = legacy
                elif column == "trait_legendary":
                    legendary = legacy
                else:
                    flex = legacy
        if (
            str(row.get("weapon_id") or "") == weapon
            and str(row.get("outfit_id") or "") == outfit
            and (mythic, legendary, flex) == current
        ):
            return str(row.get("name") or "").strip() or "Preset"
    return "Custom"


async def load_member_portrait_image(member: discord.Member):
    from PIL import Image

    path = profile_image_path_for(member)
    if path is not None:
        try:
            with Image.open(path) as opened:
                return opened.convert("RGBA")
        except OSError:
            pass
    avatar = getattr(member, "display_avatar", None) or getattr(member, "avatar", None)
    if avatar is None:
        return None
    try:
        data = await asyncio.wait_for(avatar.read(), timeout=8.0)
        with Image.open(io.BytesIO(data)) as opened:
            return opened.convert("RGBA")
    except (OSError, discord.HTTPException, asyncio.TimeoutError, ValueError, TypeError):
        return None


def _square_portrait(image, size: int):
    from PIL import Image

    w, h = image.size
    side = max(1, min(w, h))
    left = (w - side) // 2
    top = (h - side) // 2
    cropped = image.crop((left, top, left + side, top + side))
    return cropped.resize((size, size), Image.Resampling.LANCZOS)


def _draw_alive_overlay(avatar, alive: bool):
    from PIL import Image, ImageDraw

    overlay = Image.new("RGBA", avatar.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = avatar.size
    radius = max(18, w // 5)
    cx, cy = w - radius - 8, h - radius - 8
    fill = (46, 204, 113, 235) if alive else (220, 70, 70, 235)
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=fill)
    width = max(3, radius // 5)
    if alive:
        draw.line(
            [(cx - radius // 2, cy), (cx - radius // 7, cy + radius // 2), (cx + radius // 2, cy - radius // 2)],
            fill=(255, 255, 255, 255),
            width=width,
        )
    else:
        inset = radius // 2
        draw.line([(cx - inset, cy - inset), (cx + inset, cy + inset)], fill=(255, 255, 255, 255), width=width)
        draw.line([(cx + inset, cy - inset), (cx - inset, cy + inset)], fill=(255, 255, 255, 255), width=width)
    base = avatar.convert("RGBA")
    if not alive:
        dim = Image.new("RGBA", avatar.size, (0, 0, 0, 90))
        base = Image.alpha_composite(base, dim)
    return Image.alpha_composite(base, overlay)


async def collect_raid_roster_people(
    guild: discord.Guild,
    member_ids: List[int],
    *,
    fighters: Optional[Dict[int, FighterState]] = None,
    members: Optional[List[discord.Member]] = None,
) -> List[RaidRosterPerson]:
    people: List[RaidRosterPerson] = []
    source: List[discord.Member] = []
    if members is not None:
        source = [member for member in members if isinstance(member, discord.Member) and not member.bot]
    else:
        for uid in member_ids:
            member = guild.get_member(uid)
            if isinstance(member, discord.Member) and not member.bot:
                source.append(member)
    for member in source:
        player = await get_player(member)
        presets = await list_build_presets(member)
        fighter = (fighters or {}).get(member.id)
        if fighter is not None:
            hp = max(0, int(fighter.hp))
            max_hp = max(1, int(fighter.max_hp or fighter.base_max_hp or 1))
            alive = fighter.hp > 0
        else:
            hp = int(player.get("hp") or 0)
            max_hp = max(1, int(player.get("max_hp") or 1))
            alive = None
        people.append(
            RaidRosterPerson(
                member=member,
                rank=str(player.get("rank") or "E"),
                hp=hp,
                max_hp=max_hp,
                preset_name=matching_preset_name(player, presets),
                alive=alive,
            )
        )
    return people


async def build_raid_roster_image(people: List[RaidRosterPerson]) -> Optional[discord.File]:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None

    avatar_size = RAID_ROSTER_AVATAR
    pad = RAID_ROSTER_PAD
    text_h = RAID_ROSTER_TEXT_H
    cell_w = avatar_size + pad * 2
    cell_h = avatar_size + text_h + pad
    bg = (32, 34, 37, 255)
    name_font = _raid_roster_font(16)
    meta_font = _raid_roster_font(14)

    if not people:
        canvas = Image.new("RGBA", (480, 160), bg)
        draw = ImageDraw.Draw(canvas)
        label = "Waiting for raiders…"
        tw = draw.textlength(label, font=name_font)
        draw.text(((480 - tw) / 2, 68), label, font=name_font, fill=(220, 221, 222, 255))
    else:
        cols = min(RAID_ROSTER_COLUMNS, len(people))
        rows = math.ceil(len(people) / cols)
        canvas = Image.new("RGBA", (cols * cell_w, rows * cell_h), bg)
        draw = ImageDraw.Draw(canvas)
        placeholder = Image.new("RGBA", (avatar_size, avatar_size), (54, 57, 63, 255))
        for index, person in enumerate(people):
            col, row = index % cols, index // cols
            x = col * cell_w + pad
            y = row * cell_h + pad
            portrait = await load_member_portrait_image(person.member)
            avatar = _square_portrait(portrait, avatar_size) if portrait is not None else placeholder.copy()
            if person.alive is not None:
                avatar = _draw_alive_overlay(avatar, person.alive)
            canvas.paste(avatar, (x, y), avatar)
            text_x = col * cell_w + pad
            text_y = y + avatar_size + 6
            max_w = avatar_size
            name = _fit_drawn_text(draw, person.member.display_name, name_font, max_w)
            rank = _fit_drawn_text(draw, f"{person.rank} Rank", meta_font, max_w)
            hp = _fit_drawn_text(draw, f"{person.hp:,}/{person.max_hp:,} HP", meta_font, max_w)
            preset = _fit_drawn_text(draw, person.preset_name, meta_font, max_w)
            draw.text((text_x, text_y), name, font=name_font, fill=(255, 255, 255, 255))
            draw.text((text_x, text_y + 18), rank, font=meta_font, fill=(185, 187, 190, 255))
            draw.text((text_x, text_y + 34), hp, font=meta_font, fill=(185, 187, 190, 255))
            draw.text((text_x, text_y + 50), preset, font=meta_font, fill=(88, 196, 221, 255))
            if person.alive is not None:
                status = "ALIVE" if person.alive else "DEAD"
                color = (46, 204, 113, 255) if person.alive else (231, 76, 60, 255)
                draw.text((text_x, text_y + 66), status, font=meta_font, fill=color)

    buffer = io.BytesIO()
    canvas.convert("RGB").save(buffer, format="JPEG", quality=85)
    buffer.seek(0)
    return discord.File(buffer, filename=RAID_ROSTER_FILENAME)


RAID_DEATH_FILENAME = "raid_death.png"
RAID_REVIEW_FILENAME = "raid_review.png"
RAID_DIALOGUE_FILENAME = "raid_dialogue.png"
RAID_TRICKSTER_FILENAME = "raid_trickster.png"
RAID_VICTORY_FILENAME = "raid_final_strike.png"
RAID_NIGHTMARE_FILENAME = "raid_rage_attack.png"
RAID_SHIELD_FILENAME = "raid_power_guard.png"
RAID_KAYSEY_WHAT_FILENAME = "raid_kaysey_what.png"
RAID_DEATH_WIDTH = 1280
RAID_DEATH_HEIGHT = 720
RAID_DEATH_AVATAR = 360
_RAID_DEATH_FONTS: Dict[Tuple[int, str], object] = {}
_RAID_DIALOGUE_FONTS: Dict[Tuple[int, str], object] = {}


def _raid_death_font(size: int, *, heavy: bool = False):
    key = (size, "heavy" if heavy else "regular")
    cached = _RAID_DEATH_FONTS.get(key)
    if cached is not None:
        return cached
    from PIL import ImageFont

    paths = (
        (
            Path(r"C:\Windows\Fonts\impact.ttf"),
            Path(r"C:\Windows\Fonts\ariblk.ttf"),
            Path(r"C:\Windows\Fonts\arialbd.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        )
        if heavy
        else (
            Path(r"C:\Windows\Fonts\arialbd.ttf"),
            Path(r"C:\Windows\Fonts\segoeuib.ttf"),
            Path(r"C:\Windows\Fonts\arial.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        )
    )
    font = None
    for path in paths:
        if path.exists():
            try:
                font = ImageFont.truetype(str(path), size)
                break
            except OSError:
                continue
    if font is None:
        font = ImageFont.load_default()
    _RAID_DEATH_FONTS[key] = font
    return font


def _raid_dialogue_font(size: int, *, heavy: bool = False):
    key = (size, "heavy" if heavy else "regular")
    cached = _RAID_DIALOGUE_FONTS.get(key)
    if cached is not None:
        return cached
    from PIL import ImageFont

    paths = (
        (
            Path(r"C:\Windows\Fonts\georgiab.ttf"),
            Path(r"C:\Windows\Fonts\pala.ttf"),
            Path(r"C:\Windows\Fonts\timesbd.ttf"),
            Path(r"C:\Windows\Fonts\arialbd.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
        )
        if heavy
        else (
            Path(r"C:\Windows\Fonts\georgia.ttf"),
            Path(r"C:\Windows\Fonts\palab.ttf"),
            Path(r"C:\Windows\Fonts\times.ttf"),
            Path(r"C:\Windows\Fonts\arial.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"),
        )
    )
    font = None
    for path in paths:
        if path.exists():
            try:
                font = ImageFont.truetype(str(path), size)
                break
            except OSError:
                continue
    if font is None:
        font = ImageFont.load_default()
    _RAID_DIALOGUE_FONTS[key] = font
    return font


def _circle_portrait(image, size: int):
    from PIL import Image, ImageDraw

    square = _square_portrait(image, size)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((1, 1, size - 2, size - 2), fill=255)
    circled = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    circled.paste(square, (0, 0), mask)
    return circled


def _cover_portrait(image, width: int, height: int):
    from PIL import Image

    width = max(1, int(width))
    height = max(1, int(height))
    src_w, src_h = image.size
    scale = max(width / max(1, src_w), height / max(1, src_h))
    new_w = max(width, int(round(src_w * scale)))
    new_h = max(height, int(round(src_h * scale)))
    resized = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = max(0, (new_w - width) // 2)
    top = max(0, (new_h - height) // 2)
    return resized.crop((left, top, left + width, top + height)).convert("RGBA")


async def compose_implant_skeleton_image(member: discord.Member, player: dict) -> Optional[discord.File]:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    width, height = 720, 960
    portrait = await load_member_portrait_image(member)
    canvas = Image.new("RGBA", (width, height), (8, 10, 16, 255))
    draw = ImageDraw.Draw(canvas)
    if portrait is not None:
        covered = _cover_portrait(portrait, width, height)
        dim = Image.new("RGBA", (width, height), (4, 8, 16, 150))
        canvas = Image.alpha_composite(covered, dim)
        draw = ImageDraw.Draw(canvas)
    bone = (210, 230, 245, 255)
    bone_dim = (140, 165, 190, 220)
    cx, cy = width // 2, int(height * 0.22)
    skull_r = 58
    draw.ellipse((cx - skull_r, cy - skull_r, cx + skull_r, cy + skull_r), outline=bone, width=6)
    draw.ellipse((cx - 18, cy - 8, cx - 4, cy + 8), fill=bone_dim)
    draw.ellipse((cx + 4, cy - 8, cx + 18, cy + 8), fill=bone_dim)
    spine_top = cy + skull_r
    pelvis_y = int(height * 0.58)
    draw.line((cx, spine_top, cx, pelvis_y), fill=bone, width=8)
    for index, rib_y in enumerate((int(height * 0.32), int(height * 0.38), int(height * 0.44), int(height * 0.50))):
        spread = 70 + index * 8
        draw.arc((cx - spread, rib_y - 18, cx + spread, rib_y + 28), start=200, end=340, fill=bone, width=5)
    left_hand = (int(width * 0.18), int(height * 0.42))
    right_hand = (int(width * 0.82), int(height * 0.42))
    shoulder_y = int(height * 0.30)
    draw.line((cx - 52, shoulder_y, left_hand[0], left_hand[1]), fill=bone, width=7)
    draw.line((cx + 52, shoulder_y, right_hand[0], right_hand[1]), fill=bone, width=7)
    draw.line((cx - 40, pelvis_y, cx + 40, pelvis_y), fill=bone, width=8)
    left_foot = (int(width * 0.34), int(height * 0.88))
    right_foot = (int(width * 0.66), int(height * 0.88))
    draw.line((cx - 22, pelvis_y, left_foot[0], left_foot[1]), fill=bone, width=8)
    draw.line((cx + 22, pelvis_y, right_foot[0], right_foot[1]), fill=bone, width=8)

    arms_level = implant_level(implant_xp_from_player(player, "arms"))
    body_level = implant_level(implant_xp_from_player(player, "body"))
    legs_level = implant_level(implant_xp_from_player(player, "legs"))
    body_center = (cx, int(height * 0.40))
    nodes = (
        (left_hand, arms_level, (80, 190, 255), "L"),
        (right_hand, arms_level, (80, 190, 255), "R"),
        (body_center, body_level, (255, 92, 140), "C"),
        (left_foot, legs_level, (120, 255, 170), "L"),
        (right_foot, legs_level, (120, 255, 170), "R"),
    )
    font = _raid_death_font(28, heavy=True)
    small = _raid_death_font(22)
    for (x, y), level, colour, _side in nodes:
        radius = 34
        glow = (colour[0], colour[1], colour[2], 70 if level else 30)
        draw.ellipse((x - radius - 10, y - radius - 10, x + radius + 10, y + radius + 10), fill=glow)
        fill = colour if level else (70, 78, 90)
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=fill, outline=(255, 255, 255, 255), width=4)
        label = str(level)
        tw = draw.textlength(label, font=font)
        draw.text((x - tw / 2, y - 16), label, font=font, fill=(8, 10, 16, 255))
    legend_font = _raid_death_font(26, heavy=True)
    draw.text((24, 18), "IMPLANTS", font=legend_font, fill=(236, 244, 255, 255))
    draw.text((24, height - 86), f"Arms Lv {arms_level}   Body Lv {body_level}   Legs Lv {legs_level}", font=small, fill=(220, 230, 245, 255))
    buffer = io.BytesIO()
    canvas.convert("RGB").save(buffer, format="PNG")
    buffer.seek(0)
    return discord.File(buffer, filename=IMPLANT_FILENAME)


def _wrap_drawn_text(draw, text: str, font, max_width: int) -> List[str]:
    words = str(text or "").strip().split()
    if not words:
        return ["…"]
    lines: List[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
            continue
        if current:
            lines.append(current)
        if draw.textlength(word, font=font) <= max_width:
            current = word
            continue
        chunk = ""
        for char in word:
            piece = chunk + char
            if chunk and draw.textlength(piece, font=font) > max_width:
                lines.append(chunk)
                chunk = char
            else:
                chunk = piece
        current = chunk
    if current:
        lines.append(current)
    return lines or ["…"]


def compose_raid_fate_image(
    portrait,
    display_name: str,
    *,
    caption: str,
    filename: str,
    review: bool = False,
) -> Optional[discord.File]:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None

    width, height = RAID_DEATH_WIDTH, RAID_DEATH_HEIGHT
    avatar_size = RAID_DEATH_AVATAR
    if review:
        fill = (2, 12, 4, 255)
        border = (18, 140, 48, 255)
        ring = (28, 210, 72, 255)
        dim_tint = (0, 90, 24, 55)
        placeholder_fill = (10, 36, 16, 255)
        overlay = (36, 220, 88, 255)
        overlay_shadow = (0, 48, 16, 255)
        caption_fill = (32, 210, 78, 255)
        caption_shadow = (0, 50, 16, 255)
    else:
        fill = (10, 0, 0, 255)
        border = (140, 18, 18, 255)
        ring = (210, 24, 24, 255)
        dim_tint = (90, 0, 0, 70)
        placeholder_fill = (36, 10, 10, 255)
        overlay = (230, 28, 28, 255)
        overlay_shadow = (40, 0, 0, 255)
        caption_fill = (220, 18, 18, 255)
        caption_shadow = (60, 0, 0, 255)

    canvas = Image.new("RGBA", (width, height), fill)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, width, height), fill=fill)
    draw.rectangle((24, 24, width - 25, height - 25), outline=border, width=4)

    if portrait is not None:
        avatar = _circle_portrait(portrait, avatar_size)
    else:
        placeholder = Image.new("RGBA", (avatar_size, avatar_size), placeholder_fill)
        avatar = _circle_portrait(placeholder, avatar_size)
    dim = Image.new("RGBA", avatar.size, dim_tint)
    avatar = Image.alpha_composite(avatar, dim)

    cx = width // 2
    cy = 70 + avatar_size // 2
    ax = cx - avatar_size // 2
    ay = cy - avatar_size // 2
    canvas.paste(avatar, (ax, ay), avatar)

    ring_pad = 10
    ring_width = 16
    draw.ellipse(
        (ax - ring_pad, ay - ring_pad, ax + avatar_size + ring_pad - 1, ay + avatar_size + ring_pad - 1),
        outline=ring,
        width=ring_width,
    )
    inset = int(avatar_size * 0.20)
    bar = max(18, avatar_size // 14)
    if review:
        mx = ax + avatar_size // 2
        my = ay + avatar_size // 2
        plus_span = avatar_size - 2 * inset
        for color, extra in ((overlay_shadow, 8), (overlay, 0)):
            w = bar + extra
            draw.rectangle(
                (mx - plus_span // 2, my - w // 2, mx + plus_span // 2, my + w // 2),
                fill=color,
            )
            draw.rectangle(
                (mx - w // 2, my - plus_span // 2, mx + w // 2, my + plus_span // 2),
                fill=color,
            )
    else:
        for color, extra in ((overlay_shadow, 8), (overlay, 0)):
            w = bar + extra
            draw.line(
                [(ax + inset, ay + inset), (ax + avatar_size - inset, ay + avatar_size - inset)],
                fill=color,
                width=w,
            )
            draw.line(
                [(ax + avatar_size - inset, ay + inset), (ax + inset, ay + avatar_size - inset)],
                fill=color,
                width=w,
            )

    name_font = _raid_death_font(54)
    caption_font = _raid_death_font(132, heavy=True)
    name = _fit_drawn_text(draw, str(display_name or "Unknown"), name_font, width - 80)
    label = str(caption or "").upper()
    name_w = draw.textlength(name, font=name_font)
    caption_w = draw.textlength(label, font=caption_font)
    name_y = ay + avatar_size + 36
    caption_y = name_y + 68
    draw.text(((width - name_w) / 2, name_y), name, font=name_font, fill=(245, 245, 245, 255))
    draw.text(((width - caption_w) / 2 + 3, caption_y + 3), label, font=caption_font, fill=caption_shadow)
    draw.text(((width - caption_w) / 2, caption_y), label, font=caption_font, fill=caption_fill)

    buffer = io.BytesIO()
    canvas.convert("RGB").save(buffer, format="PNG")
    buffer.seek(0)
    return discord.File(buffer, filename=filename)


def compose_raid_death_image(portrait, display_name: str) -> Optional[discord.File]:
    return compose_raid_fate_image(
        portrait, display_name, caption="DEATH", filename=RAID_DEATH_FILENAME, review=False,
    )


def compose_raid_review_image(portrait, display_name: str) -> Optional[discord.File]:
    return compose_raid_fate_image(
        portrait, display_name, caption="REVIEW", filename=RAID_REVIEW_FILENAME, review=True,
    )


def compose_lor_dialogue_image(
    portrait,
    speaker_name: str,
    quote: str,
    *,
    tone: str = "death",
    filename: str = RAID_DIALOGUE_FILENAME,
) -> Optional[discord.File]:
    try:
        from PIL import Image, ImageChops, ImageDraw
    except ImportError:
        return None

    width, height = RAID_DEATH_WIDTH, RAID_DEATH_HEIGHT
    tone_key = str(tone or "").strip().lower()
    if tone_key == "medicament":
        fill = (4, 10, 8, 255)
        box_fill = (10, 28, 18, 245)
        box_inner = (18, 46, 30, 255)
        border = (196, 168, 72, 255)
        accent = (48, 196, 110, 255)
        name_fill = (214, 236, 196, 255)
        text_fill = (236, 246, 230, 255)
        placeholder_fill = (10, 36, 16, 255)
        fade_tint = (0, 18, 10, 70)
    elif tone_key == "trickster":
        fill = (16, 8, 0, 255)
        box_fill = (46, 22, 4, 245)
        box_inner = (72, 36, 8, 255)
        border = (232, 148, 36, 255)
        accent = (255, 140, 24, 255)
        name_fill = (255, 214, 150, 255)
        text_fill = (255, 236, 210, 255)
        placeholder_fill = (48, 24, 4, 255)
        fade_tint = (28, 10, 0, 80)
    elif tone_key == "victory":
        fill = (28, 0, 18, 255)
        box_fill = (72, 8, 40, 245)
        box_inner = (110, 16, 58, 255)
        border = (255, 90, 180, 255)
        accent = (255, 64, 160, 255)
        name_fill = (255, 210, 230, 255)
        text_fill = (255, 236, 246, 255)
        placeholder_fill = (64, 8, 32, 255)
        fade_tint = (40, 0, 22, 80)
    elif tone_key == "nightmare":
        fill = (0, 8, 28, 255)
        box_fill = (6, 22, 72, 245)
        box_inner = (10, 36, 110, 255)
        border = (80, 140, 255, 255)
        accent = (40, 90, 255, 255)
        name_fill = (190, 214, 255, 255)
        text_fill = (230, 238, 255, 255)
        placeholder_fill = (8, 20, 64, 255)
        fade_tint = (0, 10, 40, 80)
    elif tone_key == "shield":
        fill = (28, 4, 8, 255)
        box_fill = (72, 12, 16, 245)
        box_inner = (110, 20, 24, 255)
        border = (255, 220, 220, 255)
        accent = (220, 24, 40, 255)
        name_fill = (255, 236, 236, 255)
        text_fill = (255, 245, 245, 255)
        placeholder_fill = (48, 8, 12, 255)
        fade_tint = (40, 0, 8, 80)
    elif tone_key == "thanks":
        fill = (24, 18, 16, 255)
        box_fill = (52, 36, 28, 245)
        box_inner = (78, 52, 40, 255)
        border = (232, 210, 186, 255)
        accent = (255, 236, 214, 255)
        name_fill = (255, 244, 228, 255)
        text_fill = (255, 250, 240, 255)
        placeholder_fill = (40, 28, 22, 255)
        fade_tint = (20, 12, 8, 70)
    else:
        fill = (8, 4, 4, 255)
        box_fill = (28, 14, 10, 245)
        box_inner = (46, 22, 16, 255)
        border = (214, 176, 84, 255)
        accent = (176, 36, 36, 255)
        name_fill = (246, 228, 186, 255)
        text_fill = (245, 236, 220, 255)
        placeholder_fill = (36, 10, 10, 255)
        fade_tint = (12, 0, 0, 80)

    canvas = Image.new("RGBA", (width, height), fill)
    portrait_w = int(width * 0.58)
    if portrait is not None:
        bust = _cover_portrait(portrait, portrait_w, height)
    else:
        bust = Image.new("RGBA", (portrait_w, height), placeholder_fill)

    h_fade = Image.new("L", (portrait_w, 1), 255)
    h_px = h_fade.load()
    fade_start = int(portrait_w * 0.42)
    for x in range(portrait_w):
        if x <= fade_start:
            alpha = 255
        else:
            t = (x - fade_start) / max(1, portrait_w - fade_start)
            alpha = int(255 * (1.0 - t))
        h_px[x, 0] = alpha
    h_fade = h_fade.resize((portrait_w, height), Image.Resampling.BILINEAR)

    v_fade = Image.new("L", (1, height), 255)
    v_px = v_fade.load()
    bottom_start = height - int(height * 0.42)
    for y in range(height):
        if y < bottom_start:
            alpha = 255
        else:
            t = (y - bottom_start) / max(1, height - bottom_start)
            alpha = int(255 * (1.0 - t * 0.92))
        v_px[0, y] = alpha
    v_fade = v_fade.resize((portrait_w, height), Image.Resampling.BILINEAR)

    bust = bust.convert("RGBA")
    _r, _g, _b, alpha = bust.split()
    bust.putalpha(ImageChops.darker(alpha, ImageChops.darker(h_fade, v_fade)))
    canvas.paste(bust, (0, 0), bust)

    wash = Image.new("RGBA", (width, height), fade_tint)
    canvas = Image.alpha_composite(canvas, wash)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((18, 18, width - 19, height - 19), outline=accent, width=2)
    draw.rectangle((24, 24, width - 25, height - 25), outline=border, width=2)

    box_left, box_right = 56, width - 56
    box_top, box_bottom = height - 236, height - 48
    draw.rectangle((box_left, box_top, box_right, box_bottom), fill=box_fill)
    draw.rectangle((box_left + 6, box_top + 6, box_right - 6, box_bottom - 6), outline=box_inner, width=2)
    draw.rectangle((box_left, box_top, box_right, box_bottom), outline=border, width=3)

    name_font = _raid_dialogue_font(34, heavy=True)
    quote_font = _raid_dialogue_font(30)
    name = _fit_drawn_text(draw, str(speaker_name or "Unknown"), name_font, 420)
    name_w = int(draw.textlength(name, font=name_font))
    plate_left = box_left + 18
    plate_top = box_top - 38
    plate_right = plate_left + name_w + 36
    plate_bottom = box_top + 8
    draw.rectangle((plate_left, plate_top, plate_right, plate_bottom), fill=box_fill)
    draw.rectangle((plate_left, plate_top, plate_right, plate_bottom), outline=border, width=3)
    draw.text((plate_left + 18, plate_top + 4), name, font=name_font, fill=name_fill)

    quote_max_w = (box_right - box_left) - 56
    lines = _wrap_drawn_text(draw, str(quote or "").strip() or "…", quote_font, quote_max_w)
    if len(lines) > 4:
        lines = lines[:4]
        lines[-1] = _fit_drawn_text(draw, lines[-1], quote_font, quote_max_w)
    line_h = 38
    text_y = box_top + 36
    for line in lines:
        draw.text((box_left + 28, text_y), line, font=quote_font, fill=text_fill)
        text_y += line_h

    buffer = io.BytesIO()
    canvas.convert("RGB").save(buffer, format="PNG")
    buffer.seek(0)
    return discord.File(buffer, filename=filename)


async def send_raid_player_death_screen(
    channel: discord.abc.Messageable,
    member: discord.Member,
) -> None:
    try:
        portrait = await load_member_portrait_image(member)
        image = compose_raid_death_image(portrait, member.display_name)
        embed = discord.Embed(colour=discord.Colour.dark_red())
        if image is None:
            embed.title = f"{member.display_name} DEATH"
            avatar = getattr(member, "display_avatar", None) or getattr(member, "avatar", None)
            if avatar is not None:
                embed.set_thumbnail(url=str(avatar.url))
            await channel.send(embed=embed)
            return
        embed.set_image(url=f"attachment://{RAID_DEATH_FILENAME}")
        await channel.send(embed=embed, file=image)
    except (discord.HTTPException, OSError, asyncio.TimeoutError, ValueError, TypeError):
        return


async def send_raid_player_dialogue(
    channel: discord.abc.Messageable,
    member: discord.Member,
    quote: str,
    *,
    tone: str = "death",
) -> None:
    try:
        portrait = await load_member_portrait_image(member)
        image = compose_lor_dialogue_image(portrait, member.display_name, quote, tone=tone)
        colour_map = {
            "medicament": discord.Colour.dark_green(),
            "trickster": discord.Colour.orange(),
            "victory": discord.Colour.from_rgb(255, 64, 160),
            "nightmare": discord.Colour.from_rgb(40, 90, 255),
            "shield": discord.Colour.from_rgb(220, 24, 40),
            "thanks": discord.Colour.from_rgb(232, 210, 186),
        }
        colour = colour_map.get(str(tone or "").strip().lower(), discord.Colour.dark_red())
        embed = discord.Embed(
            colour=colour,
            description=f"**{member.display_name}**\n*{quote}*",
        )
        if image is None:
            avatar = getattr(member, "display_avatar", None) or getattr(member, "avatar", None)
            if avatar is not None:
                embed.set_thumbnail(url=str(avatar.url))
            await channel.send(embed=embed)
            return
        embed.set_image(url=f"attachment://{RAID_DIALOGUE_FILENAME}")
        await channel.send(embed=embed, file=image)
    except (discord.HTTPException, OSError, asyncio.TimeoutError, ValueError, TypeError):
        return


def raid_record_lethal_boss_hit(attacker: FighterState, defender: FighterState, incoming: int) -> None:
    amount = max(0, int(incoming or 0))
    if (
        amount > 0
        and attacker.raid_boss_key
        and not defender.raid_boss_key
        and defender.hp <= 0
        and int(getattr(defender, "raid_lethal_hit_damage", 0) or 0) <= 0
    ):
        defender.raid_lethal_hit_damage = amount
        defender.raid_lethal_boss_key = str(attacker.raid_boss_key or "")


async def raid_try_power_guard_save(
    channel: discord.abc.Messageable,
    victim_member: discord.Member,
    victim: "FighterState",
    fighters: Dict[int, "FighterState"],
    bosses: Sequence["FighterState"],
    members_by_id: Dict[int, discord.Member],
    death_order: List[int],
    death_round: Dict[int, int],
) -> bool:
    if victim.hp > 0:
        return False
    living = [fighter for fighter in fighters.values() if fighter.hp > 0 and not fighter.raid_boss_key]
    holder = raid_unique_trait_holder(living, TRAIT_YOUR_SHIELD)
    if holder is None:
        return False
    holder_id = int(holder.member.id)
    victim_id = int(victim.member.id)
    if holder_id == victim_id:
        return False
    holder_member = members_by_id.get(holder_id)
    if holder_member is None:
        return False
    misses = max(0, int(getattr(holder, "raid_shield_fail_bonus", 0) or 0))
    chance = min(1.0, RAID_SHIELD_SAVE_CHANCE + misses * RAID_SHIELD_FAIL_BONUS)
    guaranteed = misses >= 2 or chance >= 1.0
    if (not guaranteed) and random.random() >= chance:
        holder.raid_shield_fail_bonus = misses + 1
        return False
    boss_key = str(getattr(victim, "raid_lethal_boss_key", "") or "")
    boss = next((item for item in bosses if str(getattr(item, "raid_boss_key", "") or "") == boss_key), None)
    if boss is None:
        boss = next((item for item in bosses if item.hp > 0), bosses[0] if bosses else None)
    if boss is None:
        holder.raid_shield_fail_bonus = misses + 1
        return False
    holder.raid_shield_fail_bonus = 0
    lethal = max(1, int(getattr(victim, "raid_lethal_hit_damage", 0) or 0))
    victim.hp = 1
    victim.raid_safe_rounds = 0
    death_round.pop(victim_id, None)
    if victim_id in death_order:
        death_order.remove(victim_id)
    reflected = max(1, lethal * RAID_SHIELD_REFLECT_MULT)
    inflict_fighter_damage(boss, reflected, "raid", [], "POWER GUARD", bypass_shield=True)
    victim.raid_lethal_hit_damage = 0
    victim.raid_lethal_boss_key = ""
    await send_raid_power_guard_cinematic(
        channel, holder_member, victim_member, boss, reflected, fighters,
    )
    return True


async def send_raid_power_guard_cinematic(
    channel: discord.abc.Messageable,
    holder_member: discord.Member,
    victim_member: discord.Member,
    boss: "FighterState",
    reflected: int,
    fighters: Optional[Dict[int, "FighterState"]] = None,
) -> None:
    death_quote = pick_raid_kind_line(
        "death",
        victim_member.id,
        fighter_custom_dialogue_lines(fighters, victim_member.id, "death"),
    )
    if death_quote:
        try:
            await send_raid_player_dialogue(
                channel, victim_member, death_quote, tone="death",
            )
        except (discord.HTTPException, OSError, asyncio.TimeoutError):
            pass
        await asyncio.sleep(RAID_DIALOGUE_DELAY)
    try:
        await send_raid_player_death_screen(channel, victim_member)
    except (discord.HTTPException, OSError, asyncio.TimeoutError):
        pass
    await asyncio.sleep(RAID_DIALOGUE_DELAY)
    quote = pick_raid_kind_line(
        "shield",
        holder_member.id,
        fighter_custom_dialogue_lines(fighters, holder_member.id, "shield"),
    )
    if quote:
        try:
            await send_raid_player_dialogue(
                channel, holder_member, quote, tone="shield",
            )
        except (discord.HTTPException, OSError, asyncio.TimeoutError):
            pass
        await asyncio.sleep(RAID_SHIELD_DELAY)
    caption = f"{boss.member.display_name} took {max(0, int(reflected)):,}"
    try:
        image = compose_raid_power_guard_image()
        embed = discord.Embed(colour=discord.Colour.from_rgb(220, 24, 40))
        if image is None:
            embed.title = "POWER GUARD"
            embed.description = f"**{caption}**"
            await channel.send(embed=embed)
        else:
            embed.set_image(url=f"attachment://{RAID_SHIELD_FILENAME}")
            embed.add_field(name="\u200b", value=f"**{caption}**", inline=False)
            await channel.send(embed=embed, file=image)
    except (discord.HTTPException, OSError, asyncio.TimeoutError, ValueError, TypeError):
        pass
    await asyncio.sleep(RAID_SHIELD_DELAY)
    try:
        await send_raid_player_dialogue(
            channel, victim_member, RAID_SHIELD_THANKS_LINE, tone="thanks",
        )
    except (discord.HTTPException, OSError, asyncio.TimeoutError):
        pass


async def send_raid_round_death_screens(
    channel: discord.abc.Messageable,
    members: List[discord.Member],
    death_order: List[int],
    death_round: Dict[int, int],
    round_number: int,
    fighters: Optional[Dict[int, "FighterState"]] = None,
    bosses: Optional[Sequence["FighterState"]] = None,
) -> None:
    dead_ids = [uid for uid in death_order if death_round.get(uid) == round_number]
    by_id = {member.id: member for member in members}
    roster = fighters or {}
    boss_list = list(bosses or [])
    remaining: List[int] = []
    for uid in dead_ids:
        member = by_id.get(uid)
        victim = roster.get(uid)
        if member is None or victim is None:
            remaining.append(uid)
            continue
        if await raid_try_power_guard_save(
            channel, member, victim, roster, boss_list, by_id, death_order, death_round,
        ):
            continue
        remaining.append(uid)
    for uid in remaining:
        member = by_id.get(uid)
        if member is None:
            continue
        quote = pick_raid_kind_line(
            "death", member.id, fighter_custom_dialogue_lines(roster, member.id, "death"),
        )
        if not quote:
            continue
        try:
            await send_raid_player_dialogue(
                channel, member, quote, tone="death",
            )
            await asyncio.sleep(RAID_DIALOGUE_DELAY)
            await send_raid_player_death_screen(channel, member)
            await asyncio.sleep(RAID_DIALOGUE_DELAY)
        except (discord.HTTPException, OSError):
            continue


async def send_raid_player_review_screen(
    channel: discord.abc.Messageable,
    member: discord.Member,
) -> None:
    portrait = await load_member_portrait_image(member)
    image = compose_raid_review_image(portrait, member.display_name)
    embed = discord.Embed(colour=discord.Colour.dark_green())
    if image is None:
        embed.title = f"{member.display_name} REVIEW"
        avatar = getattr(member, "display_avatar", None) or getattr(member, "avatar", None)
        if avatar is not None:
            embed.set_thumbnail(url=str(avatar.url))
        await channel.send(embed=embed)
        return
    embed.set_image(url=f"attachment://{RAID_REVIEW_FILENAME}")
    await channel.send(embed=embed, file=image)


async def send_raid_round_review_screens(
    channel: discord.abc.Messageable,
    members: List[discord.Member],
    revived_ids: Sequence[int],
) -> None:
    if not revived_ids:
        return
    by_id = {member.id: member for member in members}
    for uid in revived_ids:
        member = by_id.get(uid)
        if member is None:
            continue
        try:
            await send_raid_player_review_screen(channel, member)
        except (discord.HTTPException, OSError):
            continue


async def send_raid_medicament_revive_cinematics(
    channel: discord.abc.Messageable,
    members: List[discord.Member],
    events: Sequence["RaidMedicamentRevive"],
    fighters: Optional[Dict[int, "FighterState"]] = None,
) -> None:
    if not events:
        return
    by_id = {member.id: member for member in members}
    for event in events:
        holder = by_id.get(int(event.holder_id))
        target = by_id.get(int(event.target_id))
        if holder is not None:
            quote = pick_raid_kind_line(
                "medicament",
                holder.id,
                fighter_custom_dialogue_lines(fighters, holder.id, "medicament"),
            )
            if quote:
                try:
                    await send_raid_player_dialogue(
                        channel,
                        holder,
                        quote,
                        tone="medicament",
                    )
                except (discord.HTTPException, OSError):
                    pass
                await asyncio.sleep(RAID_DIALOGUE_DELAY)
        if target is not None:
            try:
                await send_raid_player_review_screen(channel, target)
            except (discord.HTTPException, OSError):
                continue
            await asyncio.sleep(RAID_DIALOGUE_DELAY)


def load_raid_boss_portrait_image(boss: "FighterState"):
    try:
        from PIL import Image
    except ImportError:
        return None
    key = str(getattr(boss, "raid_boss_key", "") or "").strip().lower()
    filenames: List[str] = []
    for definition in RAID_DEFINITIONS.values():
        if any(spec.key == key for spec in definition.bosses):
            if definition.intro_filename:
                filenames.append(definition.intro_filename)
            for spec in definition.bosses:
                if spec.key == key and spec.phase_two_filename:
                    filenames.append(spec.phase_two_filename)
    filenames.extend(
        [
            f"{key}.png",
            f"{key}.jpg",
            f"{key}.webp",
            "desperate_kaysey.png",
        ]
    )
    seen: Set[str] = set()
    for name in filenames:
        if not name or name in seen:
            continue
        seen.add(name)
        path = RAID_ART_DIRECTORY / name
        if not path.exists():
            continue
        try:
            with Image.open(path) as opened:
                return opened.convert("RGBA")
        except OSError:
            continue
    return None


def compose_raid_trickster_image(
    trickster_portrait,
    victim_portrait,
    boss_portrait,
    trickster_name: str,
    victim_name: str,
    boss_name: str,
) -> Optional[discord.File]:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None

    width, height = RAID_DEATH_WIDTH, RAID_DEATH_HEIGHT
    fill = (16, 8, 0, 255)
    border = (232, 148, 36, 255)
    accent = (255, 140, 24, 255)
    player_size = 240
    boss_size = 320
    placeholder_player = (48, 24, 4, 255)
    placeholder_boss = (36, 16, 4, 255)

    canvas = Image.new("RGBA", (width, height), fill)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((18, 18, width - 19, height - 19), outline=accent, width=3)
    draw.rectangle((26, 26, width - 27, height - 27), outline=border, width=4)

    def paste_circle(portrait, size: int, xy: Tuple[int, int], ring, placeholder):
        if portrait is not None:
            avatar = _circle_portrait(portrait, size)
        else:
            avatar = _circle_portrait(Image.new("RGBA", (size, size), placeholder), size)
        ax, ay = xy
        canvas.paste(avatar, (ax, ay), avatar)
        pad = 8
        draw.ellipse(
            (ax - pad, ay - pad, ax + size + pad - 1, ay + size + pad - 1),
            outline=ring,
            width=10,
        )

    left_y = 150
    trick_x = 70
    victim_x = 360
    boss_x = width - 80 - boss_size
    boss_y = 130
    paste_circle(trickster_portrait, player_size, (trick_x, left_y), accent, placeholder_player)
    paste_circle(victim_portrait, player_size, (victim_x, left_y), (180, 70, 20, 255), placeholder_player)
    paste_circle(boss_portrait, boss_size, (boss_x, boss_y), border, placeholder_boss)

    arrow_y = left_y + player_size // 2
    draw.line([(trick_x + player_size + 18, arrow_y), (victim_x - 18, arrow_y)], fill=accent, width=10)
    draw.polygon(
        [
            (victim_x - 14, arrow_y),
            (victim_x - 42, arrow_y - 18),
            (victim_x - 42, arrow_y + 18),
        ],
        fill=accent,
    )

    name_font = _raid_death_font(32)
    caption_font = _raid_death_font(56, heavy=True)
    label_font = _raid_death_font(22)
    trick_label = _fit_drawn_text(draw, str(trickster_name or "Trickster"), name_font, player_size + 20)
    victim_label = _fit_drawn_text(draw, str(victim_name or "Focus"), name_font, player_size + 20)
    boss_label = _fit_drawn_text(draw, str(boss_name or "Boss"), name_font, boss_size + 20)
    draw.text((trick_x, left_y + player_size + 24), trick_label, font=name_font, fill=(255, 220, 170, 255))
    draw.text((trick_x, left_y + player_size + 60), "TRICKSTER", font=label_font, fill=accent)
    draw.text((victim_x, left_y + player_size + 24), victim_label, font=name_font, fill=(255, 210, 160, 255))
    draw.text((victim_x, left_y + player_size + 60), "INTERCEPTED", font=label_font, fill=(220, 90, 30, 255))
    draw.text((boss_x, boss_y + boss_size + 24), boss_label, font=name_font, fill=(255, 220, 170, 255))
    caption = "FOCUS INTERCEPTED"
    cap_w = draw.textlength(caption, font=caption_font)
    draw.text(((width - cap_w) / 2 + 3, 48 + 3), caption, font=caption_font, fill=(80, 32, 0, 255))
    draw.text(((width - cap_w) / 2, 48), caption, font=caption_font, fill=accent)

    buffer = io.BytesIO()
    canvas.convert("RGB").save(buffer, format="PNG")
    buffer.seek(0)
    return discord.File(buffer, filename=RAID_TRICKSTER_FILENAME)


def compose_raid_final_strike_image(
    player_portrait,
    boss_portrait,
    player_name: str,
    boss_name: str,
) -> Optional[discord.File]:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    width, height = RAID_DEATH_WIDTH, RAID_DEATH_HEIGHT
    fill = (36, 0, 22, 255)
    accent = (255, 64, 160, 255)
    border = (255, 120, 196, 255)
    player_size = 260
    boss_size = 300
    canvas = Image.new("RGBA", (width, height), fill)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((18, 18, width - 19, height - 19), outline=accent, width=6)
    draw.rectangle((28, 28, width - 29, height - 29), outline=border, width=3)

    def paste_circle(portrait, size: int, xy: Tuple[int, int], ring, placeholder):
        if portrait is not None:
            avatar = _circle_portrait(portrait, size)
        else:
            avatar = _circle_portrait(Image.new("RGBA", (size, size), placeholder), size)
        ax, ay = xy
        canvas.paste(avatar, (ax, ay), avatar)
        pad = 8
        draw.ellipse(
            (ax - pad, ay - pad, ax + size + pad - 1, ay + size + pad - 1),
            outline=ring,
            width=10,
        )

    left_x, left_y = 90, 180
    right_x = width - 90 - boss_size
    paste_circle(player_portrait, player_size, (left_x, left_y), accent, (64, 8, 32, 255))
    paste_circle(boss_portrait, boss_size, (right_x, 160), (255, 90, 170, 255), (48, 4, 24, 255))
    name_font = _raid_death_font(32)
    caption_font = _raid_death_font(72, heavy=True)
    draw.text((left_x, left_y + player_size + 22), _fit_drawn_text(draw, player_name, name_font, player_size + 20), font=name_font, fill=(255, 220, 236, 255))
    draw.text((right_x, 160 + boss_size + 22), _fit_drawn_text(draw, boss_name, name_font, boss_size + 20), font=name_font, fill=(255, 210, 230, 255))
    caption = "FINAL STRIKE"
    cap_w = draw.textlength(caption, font=caption_font)
    draw.text(((width - cap_w) / 2 + 4, 46 + 4), caption, font=caption_font, fill=(80, 0, 40, 255))
    draw.text(((width - cap_w) / 2, 46), caption, font=caption_font, fill=accent)
    buffer = io.BytesIO()
    canvas.convert("RGB").save(buffer, format="PNG")
    buffer.seek(0)
    return discord.File(buffer, filename=RAID_VICTORY_FILENAME)


def compose_raid_nightmare_rage_image(
    player_portrait,
    boss_portrait,
    player_name: str,
    boss_name: str,
    damage: int = 0,
) -> Optional[discord.File]:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    width, height = RAID_DEATH_WIDTH, RAID_DEATH_HEIGHT
    fill = (0, 12, 48, 255)
    accent = (40, 90, 255, 255)
    border = (120, 170, 255, 255)
    size = 220
    canvas = Image.new("RGBA", (width, height), fill)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((18, 18, width - 19, height - 19), outline=accent, width=6)
    draw.rectangle((28, 28, width - 29, height - 29), outline=border, width=3)

    def paste_circle(portrait, xy: Tuple[int, int], ring, placeholder):
        if portrait is not None:
            avatar = _circle_portrait(portrait, size)
        else:
            avatar = _circle_portrait(Image.new("RGBA", (size, size), placeholder), size)
        ax, ay = xy
        canvas.paste(avatar, (ax, ay), avatar)
        pad = 8
        draw.ellipse(
            (ax - pad, ay - pad, ax + size + pad - 1, ay + size + pad - 1),
            outline=ring,
            width=10,
        )

    cx = (width - size) // 2
    player_y = 158
    boss_y = 420
    paste_circle(player_portrait, (cx, player_y), accent, (8, 20, 64, 255))
    paste_circle(boss_portrait, (cx, boss_y), (90, 140, 255, 255), (4, 12, 40, 255))
    heart_y = player_y + size + 18
    hx, hy, hs = width // 2, heart_y + 28, 34
    heart_fill = (255, 70, 110, 255)
    draw.ellipse((hx - hs, hy - hs // 2, hx, hy + hs // 2), fill=heart_fill)
    draw.ellipse((hx, hy - hs // 2, hx + hs, hy + hs // 2), fill=heart_fill)
    draw.polygon([(hx - hs, hy), (hx + hs, hy), (hx, hy + int(hs * 1.35))], fill=heart_fill)
    crack = (230, 240, 255, 255)
    draw.line([(hx, hy - 18), (hx - 8, hy + 6), (hx + 10, hy + 22), (hx, hy + 44)], fill=crack, width=7)
    name_font = _raid_death_font(30)
    caption_font = _raid_death_font(64, heavy=True)
    draw.text((cx, player_y + size + 8), _fit_drawn_text(draw, player_name, name_font, size + 40), font=name_font, fill=(200, 220, 255, 255))
    draw.text((cx, boss_y + size + 16), _fit_drawn_text(draw, boss_name, name_font, size + 40), font=name_font, fill=(190, 214, 255, 255))
    caption = "RAGE ATTACK"
    cap_w = draw.textlength(caption, font=caption_font)
    draw.text(((width - cap_w) / 2 + 4, 36 + 4), caption, font=caption_font, fill=(0, 20, 80, 255))
    draw.text(((width - cap_w) / 2, 36), caption, font=caption_font, fill=accent)
    if damage > 0:
        sub_font = _raid_death_font(28)
        subtitle = f"{player_name} dealt {int(damage):,}"
        subtitle = _fit_drawn_text(draw, subtitle, sub_font, width - 100)
        sub_w = draw.textlength(subtitle, font=sub_font)
        draw.text(((width - sub_w) / 2 + 2, 108 + 2), subtitle, font=sub_font, fill=(0, 20, 80, 255))
        draw.text(((width - sub_w) / 2, 108), subtitle, font=sub_font, fill=(200, 220, 255, 255))
    buffer = io.BytesIO()
    canvas.convert("RGB").save(buffer, format="PNG")
    buffer.seek(0)
    return discord.File(buffer, filename=RAID_NIGHTMARE_FILENAME)


def compose_raid_power_guard_image() -> Optional[discord.File]:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    width, height = RAID_DEATH_WIDTH, RAID_DEATH_HEIGHT
    band = Image.new("RGB", (1, height))
    pixels = band.load()
    for y in range(height):
        t = y / max(1, height - 1)
        pixels[0, y] = (
            255,
            int(255 * (1.0 - t) + 18 * t),
            int(255 * (1.0 - t) + 28 * t),
        )
    canvas = band.resize((width, height), getattr(Image, "Resampling", Image).BILINEAR).convert("RGBA")
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((18, 18, width - 19, height - 19), outline=(255, 255, 255, 255), width=8)
    draw.rectangle((32, 32, width - 33, height - 33), outline=(200, 16, 32, 255), width=4)
    caption_font = _raid_death_font(118, heavy=True)
    caption = "POWER GUARD"
    cap_w = draw.textlength(caption, font=caption_font)
    cap_x = (width - cap_w) / 2
    cap_y = (height - 118) / 2
    draw.text((cap_x + 6, cap_y + 6), caption, font=caption_font, fill=(80, 0, 12, 255))
    draw.text((cap_x, cap_y), caption, font=caption_font, fill=(255, 255, 255, 255))
    buffer = io.BytesIO()
    canvas.convert("RGB").save(buffer, format="PNG")
    buffer.seek(0)
    return discord.File(buffer, filename=RAID_SHIELD_FILENAME)


def compose_kaysey_what_image(portraits: Sequence[object]) -> Optional[discord.File]:
    try:
        from PIL import Image, ImageDraw
        width, height = RAID_DEATH_WIDTH, RAID_DEATH_HEIGHT
        fill = (28, 0, 18, 255)
        accent = (255, 64, 160, 255)
        canvas = Image.new("RGBA", (width, height), fill)
        draw = ImageDraw.Draw(canvas)
        draw.rectangle((18, 18, width - 19, height - 19), outline=accent, width=8)
        draw.rectangle((32, 32, width - 33, height - 33), outline=(255, 210, 230, 255), width=3)
        caption_font = _raid_death_font(96, heavy=True)
        caption = "-WHAT!??!?!?"
        cap_w = draw.textlength(caption, font=caption_font)
        cap_x = (width - cap_w) / 2
        cap_y = 70
        draw.text((cap_x + 6, cap_y + 6), caption, font=caption_font, fill=(80, 0, 40, 255))
        draw.text((cap_x, cap_y), caption, font=caption_font, fill=(255, 236, 246, 255))
        count = max(1, len(portraits))
        cols = min(8, count)
        rows = math.ceil(count / cols)
        size = 118 if count <= 8 else 96
        gap = 18
        total_w = cols * size + (cols - 1) * gap
        start_x = max(48, (width - total_w) // 2)
        start_y = 250 if rows == 1 else 230
        placeholder = Image.new("RGBA", (size, size), (64, 8, 32, 255))
        for index, portrait in enumerate(portraits):
            col, row = index % cols, index // cols
            ax = start_x + col * (size + gap)
            ay = start_y + row * (size + gap)
            try:
                avatar = _circle_portrait(portrait if portrait is not None else placeholder, size)
            except Exception:
                avatar = _circle_portrait(placeholder, size)
            canvas.paste(avatar, (ax, ay), avatar)
            draw.ellipse((ax - 6, ay - 6, ax + size + 5, ay + size + 5), outline=accent, width=6)
        buffer = io.BytesIO()
        canvas.convert("RGB").save(buffer, format="PNG")
        buffer.seek(0)
        return discord.File(buffer, filename=RAID_KAYSEY_WHAT_FILENAME)
    except Exception:
        return None


def fighter_custom_dialogue_lines(
    fighters: Optional[Dict[int, "FighterState"]],
    user_id: Optional[int],
    kind: str,
) -> List[str]:
    if fighters is None or user_id is None:
        return []
    fighter = fighters.get(int(user_id))
    if fighter is None:
        return []
    return list((getattr(fighter, "raid_dialogues", None) or {}).get(kind) or [])



async def send_raid_trickster_dialogue(
    channel: discord.abc.Messageable,
    members: List[discord.Member],
    events: Sequence["RaidTricksterSteal"],
    fighters: Optional[Dict[int, "FighterState"]] = None,
) -> None:
    if not events:
        return
    by_id = {member.id: member for member in members}
    for event in events:
        holder = by_id.get(int(event.holder_id))
        if holder is None:
            continue
        quote = pick_raid_kind_line(
            "trickster",
            holder.id,
            fighter_custom_dialogue_lines(fighters, holder.id, "trickster"),
        )
        if not quote:
            continue
        try:
            await send_raid_player_dialogue(
                channel,
                holder,
                quote,
                tone="trickster",
            )
        except (discord.HTTPException, OSError):
            continue


async def send_raid_trickster_panel(
    channel: discord.abc.Messageable,
    members: List[discord.Member],
    events: Sequence["RaidTricksterSteal"],
    bosses: Sequence["FighterState"],
) -> None:
    if not events:
        return
    by_id = {member.id: member for member in members}
    bosses_by_key = {
        str(getattr(boss, "raid_boss_key", "") or ""): boss
        for boss in bosses
        if getattr(boss, "raid_boss_key", None)
    }
    for event in events:
        holder = by_id.get(int(event.holder_id))
        victim = by_id.get(int(event.victim_id))
        boss = bosses_by_key.get(str(event.boss_key or ""))
        if boss is None and bosses:
            boss = next((item for item in bosses if item.hp > 0), bosses[0])
        try:
            trick_portrait = await load_member_portrait_image(holder) if holder is not None else None
            victim_portrait = await load_member_portrait_image(victim) if victim is not None else None
            boss_portrait = load_raid_boss_portrait_image(boss) if boss is not None else None
            image = compose_raid_trickster_image(
                trick_portrait,
                victim_portrait,
                boss_portrait,
                holder.display_name if holder is not None else "Trickster",
                victim.display_name if victim is not None else "Focus",
                event.boss_name,
            )
            embed = discord.Embed(colour=discord.Colour.orange())
            if image is None:
                embed.title = "FOCUS INTERCEPTED"
                embed.description = (
                    f"**{holder.display_name if holder else 'Trickster'}** intercepted focus from "
                    f"**{victim.display_name if victim else 'the marked raider'}**."
                )
                await channel.send(embed=embed)
            else:
                embed.set_image(url=f"attachment://{RAID_TRICKSTER_FILENAME}")
                await channel.send(embed=embed, file=image)
        except (discord.HTTPException, OSError):
            continue


async def send_raid_trickster_cinematic(
    channel: discord.abc.Messageable,
    members: List[discord.Member],
    events: Sequence["RaidTricksterSteal"],
    fighters: Optional[Dict[int, "FighterState"]],
    bosses: Sequence["FighterState"],
) -> None:
    """Dialogue and FOCUS INTERCEPTED fire together — no pause between them."""
    if not events:
        return
    await send_raid_trickster_dialogue(channel, members, events, fighters)
    await send_raid_trickster_panel(channel, members, events, bosses)


async def send_raid_victory_cinematic(
    channel: discord.abc.Messageable,
    member: discord.Member,
    boss: "FighterState",
    fighters: Optional[Dict[int, "FighterState"]] = None,
) -> None:
    quote = pick_raid_kind_line(
        "victory",
        member.id,
        fighter_custom_dialogue_lines(fighters, member.id, "victory"),
    )
    if quote:
        try:
            await send_raid_player_dialogue(channel, member, quote, tone="victory")
        except (discord.HTTPException, OSError):
            pass
    try:
        player_portrait = await load_member_portrait_image(member)
        boss_portrait = load_raid_boss_portrait_image(boss)
        image = compose_raid_final_strike_image(
            player_portrait,
            boss_portrait,
            member.display_name,
            str(getattr(getattr(boss, "member", None), "display_name", None) or "Boss"),
        )
        embed = discord.Embed(colour=discord.Colour.from_rgb(255, 64, 160))
        if (
            getattr(boss, "raid_boss_key", None) == "distorted_kaysey"
            and int(getattr(boss, "raid_phase", 1) or 1) == 1
            and getattr(boss, "kaysey_transition_pending", False)
        ):
            embed.description = f"**{member.display_name}** dropped Distorted Kaysey to **10 HP**."
        if image is None:
            embed.title = "FINAL STRIKE"
            if not embed.description:
                embed.description = f"**{member.display_name}** landed the finishing blow."
            await channel.send(embed=embed)
        else:
            embed.set_image(url=f"attachment://{RAID_VICTORY_FILENAME}")
            await channel.send(embed=embed, file=image)
    except (discord.HTTPException, OSError, asyncio.TimeoutError, ValueError, TypeError):
        pass
    await asyncio.sleep(RAID_VICTORY_STRIKE_DELAY)


async def send_kaysey_what_cinematic(
    channel: discord.abc.Messageable,
    members: List[discord.Member],
    fighters: Dict[int, "FighterState"],
) -> None:
    living = [
        member
        for member in members
        if (fighters.get(member.id) is not None and fighters[member.id].hp > 0)
    ]
    portraits = []
    for member in living:
        try:
            portraits.append(await asyncio.wait_for(load_member_portrait_image(member), timeout=8.0))
        except Exception:
            portraits.append(None)
    try:
        image = compose_kaysey_what_image(portraits)
        embed = discord.Embed(
            colour=discord.Colour.from_rgb(255, 64, 160),
            title="-WHAT!??!?!?",
            description="She's still at **10 HP**.",
        )
        if image is None:
            names = ", ".join(member.display_name for member in living) or "the raid"
            embed.description = f"{embed.description}\n{names}"
            await asyncio.wait_for(channel.send(embed=embed), timeout=20.0)
        else:
            embed.set_image(url=f"attachment://{RAID_KAYSEY_WHAT_FILENAME}")
            await asyncio.wait_for(channel.send(embed=embed, file=image), timeout=20.0)
    except Exception as exc:
        print(f"Kaysey WHAT cinematic failed: {type(exc).__name__}: {exc}")
    await asyncio.sleep(RAID_VICTORY_STRIKE_DELAY)


async def send_raid_nightmare_cinematic(
    channel: discord.abc.Messageable,
    member: discord.Member,
    boss: "FighterState",
    fighters: Optional[Dict[int, "FighterState"]] = None,
    dealt: int = 0,
) -> None:
    custom = fighter_custom_dialogue_lines(fighters, member.id, "nightmare")
    quote = pick_raid_kind_line("nightmare", member.id, custom) if custom else None
    if quote:
        try:
            await send_raid_player_dialogue(channel, member, quote, tone="nightmare")
        except (discord.HTTPException, OSError):
            pass
    caption = f"{member.display_name} dealt {max(0, int(dealt)):,}"
    try:
        player_portrait = await load_member_portrait_image(member)
        boss_portrait = load_raid_boss_portrait_image(boss)
        image = compose_raid_nightmare_rage_image(
            player_portrait,
            boss_portrait,
            member.display_name,
            str(getattr(getattr(boss, "member", None), "display_name", None) or "Boss"),
            damage=max(0, int(dealt)),
        )
        embed = discord.Embed(colour=discord.Colour.from_rgb(40, 90, 255))
        if image is None:
            embed.title = "RAGE ATTACK"
            embed.description = f"**{caption}**"
            await channel.send(embed=embed)
        else:
            embed.set_image(url=f"attachment://{RAID_NIGHTMARE_FILENAME}")
            embed.add_field(name="\u200b", value=f"**{caption}**", inline=False)
            await channel.send(embed=embed, file=image)
    except (discord.HTTPException, OSError):
        pass


def build_raid_roster_embed(
    people: List[RaidRosterPerson],
    *,
    title: str,
    final: bool,
    image_attached: bool,
) -> discord.Embed:
    count = len(people)
    if final:
        alive = sum(1 for person in people if person.alive)
        description = f"**{count}** raider(s) — **{alive}** alive, **{count - alive}** fallen."
    elif count:
        description = f"**{count}** raider(s) assembled. Updates when someone joins or leaves."
    else:
        description = "Waiting for raiders. Press **Join Raid** on the announcement above."
    if not image_attached:
        if people:
            lines = []
            for person in people:
                fate = ""
                if person.alive is True:
                    fate = " — ALIVE"
                elif person.alive is False:
                    fate = " — DEAD"
                lines.append(
                    f"**{person.member.display_name}** — {person.rank} Rank — "
                    f"{person.hp:,}/{person.max_hp:,} HP — {person.preset_name}{fate}"
                )
            description = _clip_embed_text(description + "\n\n" + "\n".join(lines), 4096)
        else:
            description += "\n\nNo portraits available (Pillow is not installed)."
    embed = discord.Embed(
        title=title,
        description=description,
        colour=discord.Colour.dark_gold() if not final else discord.Colour.dark_red(),
    )
    if image_attached:
        embed.set_image(url=f"attachment://{RAID_ROSTER_FILENAME}")
    return embed


async def publish_raid_roster(
    lobby: RaidLobby,
    *,
    final: bool = False,
    fighters: Optional[Dict[int, FighterState]] = None,
    members: Optional[List[discord.Member]] = None,
) -> None:
    guild = bot.get_guild(lobby.guild_id)
    channel = bot.get_channel(lobby.channel_id)
    if guild is None or channel is None:
        return
    definition = RAID_DEFINITIONS.get(lobby.definition_key)
    raid_title = definition.title if definition is not None else "Raid"
    if members is not None:
        member_ids = [member.id for member in members]
    else:
        member_ids = list(lobby.participant_ids)
    people = await collect_raid_roster_people(
        guild, member_ids, fighters=fighters, members=members,
    )
    roster_file = await build_raid_roster_image(people)
    title = f"{'Raid Result' if final else 'Raid Roster'} — {raid_title}"
    embed = build_raid_roster_embed(people, title=title, final=final, image_attached=roster_file is not None)
    send_kwargs = {"embed": embed}
    if roster_file is not None:
        send_kwargs["file"] = roster_file
    if final:
        await channel.send(**send_kwargs)
        return
    if lobby.roster_message is None:
        lobby.roster_message = await channel.send(**send_kwargs)
        return
    try:
        await lobby.roster_message.edit(
            embed=embed,
            attachments=[roster_file] if roster_file is not None else [],
        )
    except discord.HTTPException:
        lobby.roster_message = await channel.send(**send_kwargs)


async def request_raid_roster_refresh(lobby: RaidLobby) -> None:
    lobby.roster_pending = True
    if lobby.roster_refresh_task is not None and not lobby.roster_refresh_task.done():
        return

    async def _run() -> None:
        try:
            while lobby.roster_pending:
                lobby.roster_pending = False
                await asyncio.sleep(0.4)
                if lobby.roster_pending:
                    continue
                try:
                    await publish_raid_roster(lobby)
                except (discord.HTTPException, OSError):
                    pass
        finally:
            lobby.roster_refresh_task = None

    lobby.roster_refresh_task = asyncio.create_task(_run())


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
    if spec.weapon_id not in {BLACK_SILENCE_WEAPON_ID, AGNA_WEAPON_ID, RITA_WEAPON_ID, KAYSEY_DISTORTED_WEAPON_ID}:
        for sid in weapon_signature_ids(weapon):
            if sid != spec.mass_signature_id and sid not in deck:
                deck.append(sid)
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


def apply_kaysey_phase_three(boss: FighterState) -> str:
    """I Will Succeed rebuilds Desperate Kaysey at 125% of her Phase II max HP."""
    phase_two_max = max(1, int(boss.max_hp))
    new_max = max(phase_two_max + 1, int(round(phase_two_max * (1.0 + RAID_KAYSEY_PHASE_THREE_HP_BONUS))))
    boss.raid_phase = 3
    boss.raid_finale_cinematic_done = False
    boss.kaysey_phase_three_pending = False
    boss.kaysey_phase_three_announce = True
    boss.max_hp = new_max
    boss.healable_hp_cap = new_max
    boss.hp = new_max
    boss.light = boss.max_light
    clamp_light(boss)
    return (
        f"🕰️ **PHASE III:** I Will Succeed rebuilt Desperate Kaysey at **{new_max:,} HP** "
        f"(+{int(RAID_KAYSEY_PHASE_THREE_HP_BONUS * 100)}% over Phase II)."
    )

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
    return result + raid_trickster_clash_bonus(fighter)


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
    return die + card.clash_bonus + RANK_CLASH_BONUS[fighter.rank] + (1 if card_has_tag(card, "power_lock") else 0) + raid_trickster_clash_bonus(fighter) + int(getattr(fighter, "implant_clash_bonus", 0) or 0)


def raid_clash_roll_pair(
    left: FighterState, left_card: CombatCard, right: FighterState, right_card: CombatCard, notes: Optional[List[str]] = None
) -> Tuple[int, int]:
    """Resolve a raid clash pair with literal Power Nullification semantics."""
    if card_has_tag(left_card, "power_lock") or card_has_tag(right_card, "power_lock"):
        if notes is not None:
            notes.append("🜄 **Power Nullified:** both pages use only die + printed clash + rank; gear, traits, stored clash Power and hard-mode +3 are removed. The nullifying page receives +1 edge.")
        left_roll, right_roll = raid_power_null_roll(left, left_card), raid_power_null_roll(right, right_card)
    else:
        left_roll, right_roll = raid_effective_roll(left, right, left_card), raid_effective_roll(right, left, right_card)
    if notes is not None:
        for fighter in (left, right):
            bonus = raid_trickster_clash_bonus(fighter)
            if bonus > 0:
                notes.append(
                    f"🎭 **{TRAIT_THE_TRICKSTER}:** {fighter.member.display_name} is forced to clash "
                    f"(+{bonus} clash)."
                )
                break
    return left_roll, right_roll


def raid_trickster_clash_bonus(fighter: FighterState) -> int:
    """Stolen-focus victim must clash this round and gets a flat +10."""
    if getattr(fighter, "raid_boss_key", None):
        return 0
    if getattr(fighter, "raid_trickster_forced_attack", False):
        return RAID_TRICKSTER_FORCED_CLASH
    return 0


def raid_cleanse_boss_clash_suppression(boss: FighterState) -> None:
    """Prevent crowd-size from turning control into permanent boss roll deletion."""
    if not boss.raid_boss_key:
        return
    boss.next_clash_bonus = max(0, boss.next_clash_bonus)
    boss.temporary_clash_bonus = max(0, boss.temporary_clash_bonus)
    boss.dice_locked_turns = 0


def raid_credit_round_status_damage(fighter: FighterState, status: str, amount: int) -> None:
    dealt = max(0, int(amount or 0))
    if dealt <= 0:
        return
    key = str(status).strip().lower()
    bucket = getattr(fighter, "raid_round_status_damage", None)
    if not isinstance(bucket, dict):
        fighter.raid_round_status_damage = {}
        bucket = fighter.raid_round_status_damage
    bucket[key] = int(bucket.get(key, 0) or 0) + dealt
    if not getattr(fighter, "raid_boss_key", None):
        return
    totals = getattr(fighter, "raid_total_status_damage", None)
    if not isinstance(totals, dict):
        fighter.raid_total_status_damage = {}
        totals = fighter.raid_total_status_damage
    totals[key] = int(totals.get(key, 0) or 0) + dealt


def raid_sum_status_damage(bosses: List["FighterState"], attr: str) -> Dict[str, int]:
    summed: Dict[str, int] = {}
    for boss in bosses:
        bucket = getattr(boss, attr, None) or {}
        for key, value in bucket.items():
            status = str(key).strip().lower()
            summed[status] = summed.get(status, 0) + max(0, int(value or 0))
    return summed


def format_raid_status_damage_block(
    totals: Optional[Dict[str, int]],
    this_round: Optional[Dict[str, int]] = None,
) -> str:
    """Cumulative raid status damage to bosses; this-round delta in parentheses."""
    labels = (
        ("burn", f"{STATUS_ICONS['burn']} Burn"),
        ("bleed", f"{STATUS_ICONS['bleed']} Bleed"),
        ("fragile", f"{STATUS_ICONS['fragile']} Fragile"),
        ("fairy", "🧚 Fairy"),
    )
    lines: List[str] = []
    grand = 0
    seen: Set[str] = set()
    for key, label in labels:
        seen.add(key)
        total = max(0, int((totals or {}).get(key, 0) or 0))
        round_amt = max(0, int((this_round or {}).get(key, 0) or 0))
        extra = f"  (+{round_amt:,} this round)" if round_amt > 0 else ""
        lines.append(f"{label} — **{total:,}**{extra}")
        grand += total
    extra_keys = sorted(
        key for key in set(totals or {}) | set(this_round or {})
        if key not in seen
        and (int((totals or {}).get(key, 0) or 0) > 0 or int((this_round or {}).get(key, 0) or 0) > 0)
    )
    for key in extra_keys:
        total = max(0, int((totals or {}).get(key, 0) or 0))
        round_amt = max(0, int((this_round or {}).get(key, 0) or 0))
        extra = f" (+{round_amt:,})" if round_amt > 0 else ""
        lines.append(f"{key.title()} — **{total:,}**{extra}")
        grand += total
    if not lines:
        return "none"
    lines.append(f"**Total — {grand:,}**")
    return "\n".join(lines)


def record_raid_medicament_heal(healer: "FighterState", target: "FighterState", amount: int) -> None:
    restored = max(0, int(amount or 0))
    if restored <= 0:
        return
    name = str(getattr(getattr(target, "member", None), "display_name", None) or "Unknown")
    heals = getattr(healer, "raid_medicament_round_heals", None)
    if heals is None:
        healer.raid_medicament_round_heals = []
        heals = healer.raid_medicament_round_heals
    heals.append((name, restored))
    healer.raid_medicament_heal_total = int(getattr(healer, "raid_medicament_heal_total", 0) or 0) + restored


def format_raid_medicament_heal_block(fighters: Dict[int, "FighterState"]) -> str:
    round_rows: List[str] = []
    total_round = 0
    total_raid = 0
    for fighter in fighters.values():
        if getattr(fighter, "raid_boss_key", None):
            continue
        healer_name = str(getattr(getattr(fighter, "member", None), "display_name", None) or "Unknown")
        raid_total = max(0, int(getattr(fighter, "raid_medicament_heal_total", 0) or 0))
        total_raid += raid_total
        for target_name, amount in list(getattr(fighter, "raid_medicament_round_heals", None) or []):
            restored = max(0, int(amount or 0))
            if restored <= 0:
                continue
            target = str(target_name or "Unknown")
            arrow = "self" if target == healer_name else target
            round_rows.append(f"{healer_name} → {arrow} **{restored:,} HP**")
            total_round += restored
    if not round_rows and total_raid <= 0:
        return ""
    lines = ["💊 **The Medicament**"]
    lines.extend(round_rows[-6:])
    if total_round > 0:
        lines.append(f"This round: **{total_round:,} HP**")
    if total_raid > 0:
        lines.append(f"Raid total: **{total_raid:,} HP**")
    return "\n".join(lines)


def uses_applier_dot_reference(fighter: FighterState) -> bool:
    """Raid bosses and roguelike enemies tick DoT from the applier's max HP, not rank tables."""
    return bool(getattr(fighter, "raid_boss_key", None) or getattr(fighter, "rogue_enemy", False))


def remember_dot_applier(
    target: FighterState,
    source: FighterState,
    status_name: str,
    amount: int = 0,
) -> None:
    """Keep the strongest 2×-applier-max-HP reference and stack credit for Burn/Bleed/Fairy."""
    if not uses_applier_dot_reference(target):
        return
    if uses_applier_dot_reference(source):
        return
    name = str(status_name).strip().lower()
    hp_attr = {
        "burn": "burn_applier_ref_hp",
        "bleed": "bleed_applier_ref_hp",
        "fairy": "fairy_applier_ref_hp",
    }.get(name)
    if not hp_attr:
        return
    ref = max(1, int(getattr(source, "max_hp", 0) or 0)) * max(1, int(BOSS_DOT_APPLIER_HP_MULT))
    setattr(target, hp_attr, max(int(getattr(target, hp_attr, 0) or 0), ref))
    uid = getattr(source.member, "id", None)
    if uid is None or getattr(source, "raid_boss_key", None):
        return
    stack_attr = {
        "burn": "burn_applier_stacks",
        "bleed": "bleed_applier_stacks",
        "fairy": "fairy_applier_stacks",
    }[name]
    bucket = getattr(target, stack_attr, None)
    if not isinstance(bucket, dict):
        setattr(target, stack_attr, {})
        bucket = getattr(target, stack_attr)
    bucket[int(uid)] = int(bucket.get(int(uid), 0) or 0) + max(1, int(amount or 0) or 1)


def credit_dot_tick_to_appliers(target: FighterState, status: str, actual: int) -> None:
    """Split a boss/rogue DoT tick among players who applied that status."""
    dealt = max(0, int(actual or 0))
    if dealt <= 0:
        return
    if not uses_applier_dot_reference(target):
        return
    name = str(status).strip().lower()
    stack_attr = {
        "burn": "burn_applier_stacks",
        "bleed": "bleed_applier_stacks",
        "fairy": "fairy_applier_stacks",
    }.get(name)
    if not stack_attr:
        return
    contributions = getattr(target, stack_attr, None) or {}
    items = [(int(uid), max(0, int(stacks or 0))) for uid, stacks in contributions.items() if int(stacks or 0) > 0]
    if not items:
        return
    total_stacks = sum(stacks for _, stacks in items)
    if total_stacks <= 0:
        return
    credits = getattr(target, "pending_dot_credits", None)
    if not isinstance(credits, dict):
        target.pending_dot_credits = {}
        credits = target.pending_dot_credits
    remaining = dealt
    for index, (uid, stacks) in enumerate(items):
        share = remaining if index == len(items) - 1 else dealt * stacks // total_stacks
        remaining -= share
        if share > 0:
            credits[uid] = int(credits.get(uid, 0) or 0) + share


def harvest_pending_dot_credits(
    bosses: List["FighterState"],
    raid_damage: Dict[int, int],
    raid_dot_damage: Dict[int, int],
    round_damage: Optional[Dict[int, int]] = None,
) -> None:
    for boss in bosses:
        pending = getattr(boss, "pending_dot_credits", None) or {}
        if not pending:
            continue
        for uid, amount in list(pending.items()):
            amt = max(0, int(amount or 0))
            if amt <= 0:
                continue
            user_id = int(uid)
            raid_damage[user_id] = raid_damage.get(user_id, 0) + amt
            raid_dot_damage[user_id] = raid_dot_damage.get(user_id, 0) + amt
            if round_damage is not None:
                round_damage[user_id] = round_damage.get(user_id, 0) + amt
        boss.pending_dot_credits = {}


def applier_dot_reference_hp(fighter: FighterState, status_name: str) -> int:
    """2× applier max HP for boss/rogue Burn, Bleed, and Fairy ticks."""
    name = str(status_name).strip().lower()
    stored = 0
    if name == "burn":
        stored = int(getattr(fighter, "burn_applier_ref_hp", 0) or 0)
    elif name == "bleed":
        stored = int(getattr(fighter, "bleed_applier_ref_hp", 0) or 0)
    elif name == "fairy":
        stored = int(getattr(fighter, "fairy_applier_ref_hp", 0) or 0)
    if stored <= 0:
        stored = max(
            int(getattr(fighter, "burn_applier_ref_hp", 0) or 0),
            int(getattr(fighter, "bleed_applier_ref_hp", 0) or 0),
            int(getattr(fighter, "fairy_applier_ref_hp", 0) or 0),
        )
    if stored > 0:
        return max(1, stored)
    raid_ref = int(getattr(fighter, "raid_status_hp_reference", 0) or 0)
    if raid_ref > 0:
        return max(1, raid_ref * max(1, int(BOSS_DOT_APPLIER_HP_MULT)))
    rank_hp = int(fighter.base_max_hp or RANK_MAX_HP.get(fighter.rank, 1))
    return max(1, rank_hp * max(1, int(BOSS_DOT_APPLIER_HP_MULT)))


def apply_bleed_tick(fighter: FighterState, mode: str, notes: List[str]) -> int:
    """End-of-round / raid Bleed tick (same math as pre-clash Bleed without a page gate)."""
    if fighter.bleed <= 0:
        return 0
    if (
        has_trait(fighter, "T Corp Late Fee")
        and not fighter.dot_guard_used
    ):
        fighter.dot_guard_used = True
        notes.append("⏱️ **Borrowed Moment:** ignored the first Bleed tick.")
        fighter.bleed = decay_status_stack(fighter.bleed)
        return 0
    tick = max(
        1,
        math.ceil(
            burn_bleed_tick_amount(fighter.bleed)
            * fighter.bleed_tick_multiplier
            * bleed_received_multiplier(fighter, apply_raid_global=False)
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
    raid_credit_round_status_damage(fighter, "bleed", actual)
    credit_dot_tick_to_appliers(fighter, "bleed", actual)
    if has_trait(fighter, "L Corp Survivor"):
        fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.05)
        notes.append("🚨 **Containment Habit:** surviving Bleed stored +5% Block next clash.")
    notes.append(
        f"🩸 **Bleed {fighter.bleed}** dealt {actual:,} damage to {fighter.member.display_name}."
    )
    if not fighter.raid_boss_key:
        fighter.bleed = decay_status_stack(fighter.bleed)
    return max(0, int(actual))


def decay_raid_boss_status_stacks(
    boss: FighterState,
    notes: List[str],
    round_number: int,
) -> None:
    """Raid bosses shed 1 stack of each status every two rounds. Fragile decays last."""
    if not boss.raid_boss_key:
        return
    if round_number <= 0 or round_number % RAID_BOSS_STATUS_DECAY_INTERVAL != 0:
        return
    amount = max(1, int(RAID_BOSS_STATUS_DECAY))
    for attr, label in (
        ("burn", f"{STATUS_ICONS['burn']} Burn"),
        ("bleed", f"{STATUS_ICONS['bleed']} Bleed"),
        ("fairy", "🧚 Fairy"),
        ("chill", f"{STATUS_ICONS['chill']} Chill"),
        ("fragile", f"{STATUS_ICONS['fragile']} Fragile"),
    ):
        before = int(getattr(boss, attr, 0) or 0)
        if before <= 0:
            continue
        after = max(0, before - amount)
        setattr(boss, attr, after)
        notes.append(
            f"{label} on {boss.member.display_name} decayed {before} → {after} "
            f"(−{amount} every {RAID_BOSS_STATUS_DECAY_INTERVAL} rounds)."
        )


def apply_fairy_wound(
    fighter: FighterState,
    card: CombatCard,
    mode: str,
    notes: List[str],
) -> int:
    """Fairy opens a wound when the afflicted fighter plays an offence page.

    Raid bosses and roguelike enemies skip this path; they take Fairy as a Burn-shaped
    HP tick from ``apply_fairy_tick`` instead.
    """
    if uses_applier_dot_reference(fighter):
        return 0
    if fighter.fairy <= 0 or not card_has_tag(card, "offence"):
        return 0
    fairy_damage = max(
        1,
        math.ceil(
            status_damage_reference_hp(fighter)
            * 0.0025
            * fighter.fairy
            * raid_boss_dot_multiplier(fighter)
        ),
    )
    actual = inflict_fighter_damage(
        fighter, fairy_damage, mode, notes, "Fairy", bypass_shield=True, direct=False,
    )
    raid_credit_round_status_damage(fighter, "fairy", actual)
    notes.append(
        f"🧚 **Fairy opened the wound:** {actual:,} damage; "
        f"{fighter.fairy} stack(s) remain until end-of-turn decay."
    )
    return max(0, int(actual))


RAID_BOSS_DEBUFF_NOTE_MARKERS = (
    "burn", "bleed", "fragile", "fairy", "chill", "thorns",
    "inflicted", "status", "hexagram",
)
RAID_SELF_BUFF_NOTE_MARKERS = (
    "discard damage", "restored", "stored +", "protection", "guard shield",
    "charge", "drew ", "light", "next attack", "next-hit", "next clash",
    "pack energy", "shared reserves",
)


def filter_damaging_status_notes(notes: List[str]) -> List[str]:
    """Player raid rows: only Burn/Bleed/Fairy ticks that actually dealt damage this action."""
    kept: List[str] = []
    for note in notes:
        lowered = note.lower()
        is_tick = (
            "dealt" in lowered
            or "opened the wound" in lowered
            or "burned" in lowered and "damage" in lowered
        )
        if not is_tick:
            if "raid boss immunity" in lowered:
                kept.append(note)
            continue
        if any(marker in lowered for marker in ("burn", "bleed", "fairy", "fragile")):
            kept.append(note)
    return kept


def truncate_embed_text(text: str, limit: int = 1000) -> str:
    if len(text) <= limit:
        return text
    return text[: max(0, limit - 20)].rstrip() + "\n…truncated…"


def format_raid_round_embed(
    *,
    round_number: int,
    player_rows: List[Tuple[str, List[str], int]],
    boss_lines: List[str],
    raid_damage: Dict[int, int],
    members: List[discord.Member],
    fighters: Dict[int, "FighterState"],
    bosses: List["FighterState"],
    status_damage_lines: List[str],
    focus_target_name: Optional[str],
    aura_lines: Optional[List[str]] = None,
    status_damage: Optional[Dict[str, int]] = None,
    status_damage_totals: Optional[Dict[str, int]] = None,
    raid_dot_damage: Optional[Dict[int, int]] = None,
) -> discord.Embed:
    ranked_rows = sorted(player_rows, key=lambda row: int(row[2]), reverse=True)
    player_lines: List[str] = []
    for line, notes, _dealt in ranked_rows:
        ticks = filter_damaging_status_notes(notes)
        if ticks:
            player_lines.append(f"{line}\n↳ " + "; ".join(ticks[:4]))
        else:
            player_lines.append(line)
    if aura_lines:
        player_lines = list(aura_lines) + player_lines
    if not player_lines:
        player_lines = ["—"]

    boss_block = "\n".join(boss_lines) if boss_lines else "—"
    ranking = sorted(members, key=lambda m: raid_damage.get(m.id, 0), reverse=True)
    top_lines = []
    for place, member in enumerate(ranking[:10], 1):
        dmg = raid_damage.get(member.id, 0)
        dot = max(0, int((raid_dot_damage or {}).get(member.id, 0) or 0))
        extra = f" ({dot:,})" if dot > 0 else ""
        top_lines.append(f"**{place}.** {member.display_name} — **{dmg:,}**{extra}")
    if not top_lines:
        top_lines = ["—"]
    status_block = format_raid_status_damage_block(status_damage_totals, status_damage)
    if status_block == "none" and status_damage_lines:
        status_block = "\n".join(status_damage_lines)
    medicament_block = format_raid_medicament_heal_block(fighters)
    if medicament_block:
        status_block = medicament_block if status_block == "none" else f"{status_block}\n\n{medicament_block}"

    fallback_damage = {
        str(key).strip().lower(): max(0, int(value or 0))
        for key, value in (status_damage or {}).items()
    }
    use_shared_fallback = len(bosses) <= 1
    boss_status_parts = []
    for boss in bosses:
        per_boss = {
            str(key).strip().lower(): max(0, int(value or 0))
            for key, value in (getattr(boss, "raid_round_status_damage", None) or {}).items()
        }
        per_boss_total = {
            str(key).strip().lower(): max(0, int(value or 0))
            for key, value in (getattr(boss, "raid_total_status_damage", None) or {}).items()
        }
        round_dmg = per_boss if per_boss else (fallback_damage if use_shared_fallback else {})
        rows = [
            f"**{boss.member.display_name}**",
            f"HP: **{max(0, boss.hp):,} / {boss.max_hp:,}**",
        ]
        status_total = 0
        for key, label, stacks, cap in (
            ("burn", f"{STATUS_ICONS['burn']} Burn", int(getattr(boss, "burn", 0) or 0), status_stack_cap(boss, "burn")),
            ("bleed", f"{STATUS_ICONS['bleed']} Bleed", int(getattr(boss, "bleed", 0) or 0), status_stack_cap(boss, "bleed")),
            ("fragile", f"{STATUS_ICONS['fragile']} Fragile", int(getattr(boss, "fragile", 0) or 0), status_stack_cap(boss, "fragile")),
            ("fairy", "🧚 Fairy", int(getattr(boss, "fairy", 0) or 0), status_stack_cap(boss, "fairy")),
            ("chill", f"{STATUS_ICONS['chill']} Chill", int(getattr(boss, "chill", 0) or 0), status_stack_cap(boss, "chill")),
        ):
            stack_text = f"{stacks}/{cap}" if cap is not None else str(stacks)
            dealt = int(round_dmg.get(key, 0) or 0)
            raid_dealt = int(per_boss_total.get(key, 0) or 0)
            line = f"{label}: **{stack_text}**"
            extras: List[str] = []
            if dealt > 0:
                extras.append(f"{dealt:,} this round")
            if raid_dealt > 0:
                extras.append(f"{raid_dealt:,} raid total")
            if extras:
                line += f" — {'; '.join(extras)}"
            rows.append(line)
            status_total += raid_dealt if raid_dealt > 0 else dealt
        if status_total > 0:
            rows.append(f"Total status damage (raid): **{status_total:,}**")
        leftover = fighter_status_line(
            boss,
            omit={"burn", "bleed", "fairy", "chill", "fragile"},
            vitals="light",
        )
        if leftover:
            rows.append(leftover)
        boss_status_parts.append("\n".join(rows))
    if (
        len(bosses) > 1
        and fallback_damage
        and not any(getattr(boss, "raid_round_status_damage", None) for boss in bosses)
    ):
        shared_rows = []
        shared_total = 0
        for key, label in (
            ("burn", f"{STATUS_ICONS['burn']} Burn"),
            ("bleed", f"{STATUS_ICONS['bleed']} Bleed"),
            ("fairy", "🧚 Fairy"),
        ):
            dealt = int(fallback_damage.get(key, 0) or 0)
            if dealt <= 0:
                continue
            shared_rows.append(f"{label} — {dealt:,}")
            shared_total += dealt
        if shared_rows:
            shared_rows.append(f"Total status: **{shared_total:,}**")
            boss_status_parts.append("This round:\n" + "\n".join(shared_rows))
    if focus_target_name:
        boss_status_parts.append(f"Focus: **{focus_target_name}**")
    boss_status = "\n\n".join(boss_status_parts) if boss_status_parts else "—"

    alive = sum(1 for f in fighters.values() if f.hp > 0)
    embed = discord.Embed(
        title=f"Raid Round {round_number}",
        description=truncate_embed_text("\n".join(player_lines), 1800),
        colour=discord.Colour.orange(),
    )
    embed.add_field(name="BOSS ATTACK", value=truncate_embed_text(boss_block, 1000), inline=False)
    embed.add_field(
        name="TOP DAMAGE AT THIS MOMENT",
        value=truncate_embed_text("\n".join(top_lines), 1000),
        inline=True,
    )
    embed.add_field(
        name="STATUSES DAMAGE (TOTAL)",
        value=truncate_embed_text(status_block, 1000),
        inline=True,
    )
    embed.add_field(
        name="BOSS STATUS",
        value=truncate_embed_text(boss_status, 1000),
        inline=False,
    )
    embed.set_footer(text=f"Raiders alive: {alive}/{len(fighters)}")
    return embed


def format_team_clash_notes(
    outcome: "ClashOutcome",
    left: "FighterState",
    right: "FighterState",
    *,
    limit: int = 6,
) -> str:
    """Render per-fighter effect notes for team battle logs."""
    left_fx = list(outcome.left_notes or [])[-max(1, limit // 2):]
    right_fx = list(outcome.right_notes or [])[-max(1, limit // 2):]
    chunks: List[str] = []
    if left_fx:
        chunks.append(f"**{left.member.display_name}:** " + " · ".join(left_fx))
    if right_fx:
        chunks.append(f"**{right.member.display_name}:** " + " · ".join(right_fx))
    if chunks:
        return "\n".join(chunks)
    return "\n".join(outcome.notes[:limit])


def partition_clash_notes(
    notes: List[str],
    left: "FighterState",
    right: "FighterState",
    left_card: Optional["CombatCard"] = None,
    right_card: Optional["CombatCard"] = None,
) -> Tuple[List[str], List[str]]:
    """Split clash notes so each fighter's log omits the opponent's self-buffs."""
    left_name = left.member.display_name
    right_name = right.member.display_name
    left_card_name = (getattr(left_card, "name", "") or "").lower()
    right_card_name = (getattr(right_card, "name", "") or "").lower()
    self_buff_keys = (
        "discard damage", "stored +", "restored", "protection", "guard shield",
        "charge →", "+1 charge", "drew ", "next attack", "next-hit", "next clash",
        "bloodfeast", "madness", "thorns →", "consumed a +", "consumed +",
        "magazine ammo", "loaded", "spent", "round(s)", "dancing magazine",
        "dancing rounds", "ballistic", "ammunition", "knuckle magazine",
        "fragile round", "burn round", "hexagram", "true armour",
        "shin awakened", "mang awakened", "rhino mark",
    )
    shared_keys = (
        "both pages cancelled",
        "cancelled each other",
        "power nullified",
    )

    def mentions_card(note: str, card_name: str) -> bool:
        return bool(card_name) and card_name in note.lower()

    def assign_unscoped(note: str) -> str:
        left_hit = mentions_card(note, left_card_name)
        right_hit = mentions_card(note, right_card_name)
        if left_hit and not right_hit:
            return "left"
        if right_hit and not left_hit:
            return "right"
        lowered = note.lower()
        ammoish = any(
            key in lowered
            for key in ("magazine", "round", "ammo", "ballistic", "dancing", "ammunition", "knuckle")
        )
        if ammoish:
            left_ammo = (
                total_loaded_rounds(left) > 0
                or left.ballistic_rounds > 0
                or banked_dance_rounds(left) > 0
            )
            right_ammo = (
                total_loaded_rounds(right) > 0
                or right.ballistic_rounds > 0
                or banked_dance_rounds(right) > 0
            )
            if left_ammo and not right_ammo:
                return "left"
            if right_ammo and not left_ammo:
                return "right"
        return "left"

    left_notes: List[str] = []
    right_notes: List[str] = []
    for note in notes:
        lowered = note.lower()
        mentions_left = left_name.lower() in lowered
        mentions_right = right_name.lower() in lowered
        is_shared = any(key in lowered for key in shared_keys)
        is_self_buff = any(key in lowered for key in self_buff_keys)

        if is_shared:
            left_notes.append(note)
            right_notes.append(note)
            continue

        if is_self_buff:
            if mentions_left and not mentions_right:
                left_notes.append(note)
            elif mentions_right and not mentions_left:
                right_notes.append(note)
            elif assign_unscoped(note) == "right":
                right_notes.append(note)
            else:
                left_notes.append(note)
            continue

        if mentions_left and not mentions_right:
            left_notes.append(note)
        elif mentions_right and not mentions_left:
            right_notes.append(note)
        elif mentions_card(note, left_card_name) and not mentions_card(note, right_card_name):
            left_notes.append(note)
        elif mentions_card(note, right_card_name) and not mentions_card(note, left_card_name):
            right_notes.append(note)
        else:
            left_notes.append(note)
            right_notes.append(note)
    return left_notes, right_notes


def raid_participant_hp_multiplier(participant_count: int, *, hard_mode: bool = False) -> float:
    """Boss HP scale by raid size.

    Hard: first 5 at +50% each, then +100% each.
    Normal: first 5 at +25% each, then +50% each.
    """
    n = max(1, int(participant_count))
    first_band = min(n, 5)
    extra = max(0, n - 5)
    if hard_mode:
        per_first = RAID_HP_PER_PARTICIPANT
        per_extra = RAID_HP_PER_PARTICIPANT_LARGE
    else:
        per_first = RAID_HP_PER_PARTICIPANT_NORMAL
        per_extra = RAID_HP_PER_PARTICIPANT_LARGE_NORMAL
    return 1.0 + (per_first * first_band) + (per_extra * extra)


def raid_scale_boss_hp(boss: FighterState, participant_count: int, *, hard_mode: bool = False) -> None:
    mult = raid_participant_hp_multiplier(participant_count, hard_mode=hard_mode)
    new_max = max(1, int(round(boss.max_hp * mult)))
    ratio = boss.hp / max(1, boss.max_hp)
    boss.max_hp = new_max
    boss.healable_hp_cap = new_max
    boss.hp = max(1, int(round(new_max * ratio)))
    boss.persistent_hp_start = new_max
    boss.battle_start_hp = boss.hp
    boss.player["hp"] = boss.hp
    boss.player["max_hp"] = new_max


def raid_select_helpers(living_players: List[FighterState]) -> List[FighterState]:
    """Roll Clash Aid at RAID_HELP_CHANCE; re-roll until at least one helper appears.

    Solo raiders cannot aid themselves — return an empty helper list.
    Unique Your Shield holders are always forced into the helper list when not solo.
    """
    pool = [p for p in living_players if p.hp > 0]
    if len(pool) <= 1:
        return []
    aid_pool = [p for p in pool if not getattr(p, "raid_trickster_forced_attack", False)]
    if not aid_pool:
        return []
    helpers: List[FighterState] = []
    for _ in range(64):
        helpers = [player for player in aid_pool if random.random() < RAID_HELP_CHANCE]
        if helpers:
            break
    else:
        helpers = [random.choice(aid_pool)]
    shield = raid_unique_trait_holder(pool, TRAIT_YOUR_SHIELD)
    if (
        shield is not None
        and shield not in helpers
        and not getattr(shield, "raid_trickster_forced_attack", False)
    ):
        helpers.append(shield)
    return helpers


def raid_helper_member_ids(helpers: Optional[List[FighterState]]) -> Set[int]:
    return {
        int(h.member.id)
        for h in (helpers or [])
        if getattr(h.member, "id", None) is not None
    }


def raid_helper_personal_roll(helper: FighterState, card: CombatCard) -> int:
    """Helper clash contribution: own die + page + rank only (no raid formation bonus)."""
    die = clash_die_roll(helper, card)
    return die + card.clash_bonus + RANK_CLASH_BONUS[helper.rank] + int(getattr(helper, "implant_clash_bonus", 0) or 0)


def raid_helper_contribute(
    helper: FighterState,
    boss: FighterState,
    guild_id: int,
    notes: List[str],
    *,
    support_help: Optional[Dict[int, int]] = None,
    living_players: Optional[List[FighterState]] = None,
) -> int:
    """Spend a page to add clash help and apply statuses; no attack damage."""
    card = raid_choose_card(helper, boss)
    effective = apply_card_on_use(helper, boss, card, notes, "raid")
    apply_on_hit_effects(helper, boss, effective, "raid", notes)
    help_roll = raid_helper_personal_roll(helper, effective)
    notes.append(
        f"🤝 **Clash Aid — {helper.member.display_name}:** spent **{effective.name}** "
        f"(+{help_roll} personal clash help, no raid formation bonus). "
        "Statuses still apply; no attack damage."
    )
    finish_clash_state(helper)
    amount = max(0, help_roll)
    living = living_players or ([helper] if helper.hp > 0 else [])
    shield = raid_unique_trait_holder(living, TRAIT_YOUR_SHIELD)
    if (
        shield is not None
        and getattr(shield.member, "id", None) is not None
        and getattr(helper.member, "id", None) == getattr(shield.member, "id", None)
    ):
        amount += 10
        notes.append(
            f"🛡️ **{TRAIT_YOUR_SHIELD}:** +10 personal Clash Aid help "
            f"(total +{amount})."
        )
    if support_help is not None and amount > 0 and getattr(helper.member, "id", None) is not None:
        uid = int(helper.member.id)
        support_help[uid] = support_help.get(uid, 0) + amount
    return amount


def raid_empower_round(round_number: int) -> bool:
    return round_number > 0


def raid_empower_clash_bonus(hard_mode: bool) -> int:
    return RAID_EMPOWER_CLASH_BONUS if hard_mode else RAID_EMPOWER_CLASH_BONUS_NORMAL


def raid_empower_damage_multiplier(hard_mode: bool) -> float:
    return RAID_EMPOWER_DAMAGE_MULTIPLIER if hard_mode else RAID_EMPOWER_DAMAGE_MULTIPLIER_NORMAL


def raid_sum_damage_window(window: List[Dict[int, int]]) -> Dict[int, int]:
    totals: Dict[int, int] = {}
    for round_map in window:
        for uid, dealt in round_map.items():
            totals[uid] = totals.get(uid, 0) + int(dealt)
    return totals


def raid_damage_ranking(
    raid_damage: Dict[int, int],
    fighters: Dict[int, FighterState],
) -> List[int]:
    living = [
        (uid, int(raid_damage.get(uid, 0)))
        for uid, fighter in fighters.items()
        if fighter.hp > 0
    ]
    living.sort(key=lambda pair: (-pair[1], pair[0]))
    return [uid for uid, _ in living]


def raid_damage_leader_id(
    raid_damage: Dict[int, int],
    fighters: Dict[int, FighterState],
) -> Optional[int]:
    ranking = raid_damage_ranking(raid_damage, fighters)
    return ranking[0] if ranking else None


def raid_effective_focus_leader_id(
    raid_damage: Optional[Dict[int, int]],
    fighters: Optional[Dict[int, FighterState]],
    helper_member_ids: Optional[Set[int]] = None,
) -> Optional[int]:
    """Highest damager who is not currently a Clash Aid helper (top-2 if top-1 is aiding)."""
    if not raid_damage or not fighters:
        return None
    skipped = helper_member_ids or set()
    for uid in raid_damage_ranking(raid_damage, fighters):
        if uid not in skipped:
            return uid
    ranking = raid_damage_ranking(raid_damage, fighters)
    return ranking[0] if ranking else None


def raid_helpers_excluding_target(
    helpers: List[FighterState],
    target: Optional[FighterState],
) -> List[FighterState]:
    """The player being hit cannot spend their action on Clash Aid."""
    if target is None:
        return list(helpers)
    target_id = getattr(target.member, "id", None)
    return [
        helper
        for helper in helpers
        if getattr(helper.member, "id", None) != target_id
    ]


def raid_try_trickster_steal(
    natural: FighterState,
    living_players: List[FighterState],
    fighters: Optional[Dict[int, FighterState]],
) -> FighterState:
    """Roll once to arm Trickster intercept for the upcoming round."""
    holder = raid_unique_trait_holder(living_players, TRAIT_THE_TRICKSTER)
    if holder is None or natural is None:
        return natural
    natural_id = getattr(natural.member, "id", None)
    holder_id = getattr(holder.member, "id", None)
    if natural_id is None or holder_id is None or int(natural_id) == int(holder_id):
        return natural
    if holder.raid_trickster_rolled_this_round:
        if holder.raid_trickster_stolen_from_id is not None and holder.hp > 0:
            return holder
        return natural
    holder.raid_trickster_rolled_this_round = True
    bosses = [fighter for fighter in (fighters or {}).values() if fighter.raid_boss_key]
    if any(
        boss.hp > 0
        and boss.max_hp > 0
        and boss.hp / boss.max_hp < RAID_TRICKSTER_LOW_HP_RATIO
        for boss in bosses
    ):
        holder.raid_trickster_enraged = True
    base = RAID_TRICKSTER_LOW_HP_CHANCE if holder.raid_trickster_enraged else RAID_TRICKSTER_CHANCE
    chance = min(1.0, base + max(0, int(holder.raid_trickster_fail_bonus or 0)) * RAID_TRICKSTER_FAIL_BONUS)
    if random.random() >= chance:
        holder.raid_trickster_fail_bonus = max(0, int(holder.raid_trickster_fail_bonus or 0)) + 1
        holder.raid_trickster_stolen_from_id = None
        holder.raid_trickster_pending_event = None
        next_chance = min(
            1.0,
            base + holder.raid_trickster_fail_bonus * RAID_TRICKSTER_FAIL_BONUS,
        )
        holder.raid_trickster_fail_note = (
            f"🎭 **{TRAIT_THE_TRICKSTER}:** intercept failed "
            f"(next chance **{next_chance:.0%}**)."
        )
        return natural
    holder.raid_trickster_fail_bonus = 0
    holder.raid_trickster_fail_note = None
    victim_id = int(natural_id)
    holder.raid_trickster_stolen_from_id = victim_id
    natural.raid_trickster_punish_hits = 1
    natural.raid_trickster_forced_attack = True
    living_bosses = [boss for boss in bosses if boss.hp > 0]
    boss = None
    if living_bosses:
        boss = min(living_bosses, key=lambda item: item.hp / max(1, item.max_hp))
    elif bosses:
        boss = bosses[0]
    holder.raid_trickster_pending_event = RaidTricksterSteal(
        holder_id=int(holder_id),
        victim_id=victim_id,
        boss_key=str(getattr(boss, "raid_boss_key", "") or "") if boss is not None else "",
        boss_name=str(getattr(getattr(boss, "member", None), "display_name", None) or "Boss") if boss is not None else "Boss",
    )
    return holder


def raid_apply_armed_trickster(
    picked: FighterState,
    living_players: List[FighterState],
) -> FighterState:
    """Use an intercept already rolled at the end of the previous round."""
    holder = raid_unique_trait_holder(living_players, TRAIT_THE_TRICKSTER)
    if holder is None or holder.hp <= 0:
        return picked
    if holder.raid_trickster_stolen_from_id is None:
        return picked
    return holder


def raid_collect_trickster_round_start(
    fighters: Dict[int, FighterState],
    round_lines: List[str],
) -> List[RaidTricksterSteal]:
    events: List[RaidTricksterSteal] = []
    for fighter in fighters.values():
        note = getattr(fighter, "raid_trickster_fail_note", None)
        if note:
            round_lines.append(note)
            fighter.raid_trickster_fail_note = None
        event = getattr(fighter, "raid_trickster_pending_event", None)
        if event is None:
            continue
        if fighter.hp <= 0:
            fighter.raid_trickster_pending_event = None
            fighter.raid_trickster_stolen_from_id = None
            continue
        victim = fighters.get(int(event.victim_id))
        victim_name = victim.member.display_name if victim is not None else "the focus target"
        round_lines.append(
            f"🎭 **{TRAIT_THE_TRICKSTER}:** {fighter.member.display_name} intercepted focus from "
            f"{victim_name}. {victim_name} must attack this round with "
            f"+{RAID_TRICKSTER_FORCED_CLASH} clash, and takes ×{RAID_TRICKSTER_PUNISH_MULT:.0f} "
            f"damage on their next boss hit (after Fragile)."
        )
        events.append(event)
        fighter.raid_trickster_pending_event = None
    return events


def raid_arm_trickster_for_next_round(
    fighters: Dict[int, FighterState],
    raid_damage: Optional[Dict[int, int]],
) -> Optional[RaidTricksterSteal]:
    """After a round ends, roll whether Trickster intercepts the next round's focus."""
    for fighter in fighters.values():
        if fighter.raid_boss_key:
            continue
        fighter.raid_trickster_stolen_from_id = None
        fighter.raid_trickster_rolled_this_round = False
        fighter.raid_trickster_pending_event = None
        fighter.raid_trickster_forced_attack = False
    living = [fighter for fighter in fighters.values() if fighter.hp > 0 and not fighter.raid_boss_key]
    if not living:
        return None
    try:
        natural = raid_pick_focus_target(living, raid_damage, fighters, apply_trickster=False)
    except ValueError:
        return None
    raid_try_trickster_steal(natural, living, fighters)
    holder = raid_unique_trait_holder(living, TRAIT_THE_TRICKSTER)
    if holder is None:
        return None
    return holder.raid_trickster_pending_event


def raid_pick_focus_target(
    living_players: List[FighterState],
    raid_damage: Optional[Dict[int, int]],
    fighters: Optional[Dict[int, FighterState]],
    *,
    helper_member_ids: Optional[Set[int]] = None,
    apply_trickster: bool = True,
) -> FighterState:
    """Boss focus: damage-table #1, or the next living non-helper if #1 is aiding."""
    if not living_players:
        raise ValueError("no living players")
    by_id = {
        int(player.member.id): player
        for player in living_players
        if getattr(player.member, "id", None) is not None
    }
    ranking = raid_damage_ranking(raid_damage or {}, fighters or {})
    skipped = helper_member_ids or set()
    picked: Optional[FighterState] = None
    for uid in ranking:
        if uid in skipped:
            continue
        player = by_id.get(uid)
        if player is not None:
            picked = player
            break
    if picked is None:
        for uid in ranking:
            player = by_id.get(uid)
            if player is not None:
                picked = player
                break
    if picked is None:
        picked = living_players[0]
    if apply_trickster:
        return raid_apply_armed_trickster(picked, living_players)
    return picked


def raid_sample_focus_targets(
    living_players: List[FighterState],
    count: int,
    raid_damage: Optional[Dict[int, int]],
    fighters: Optional[Dict[int, FighterState]],
    *,
    helper_member_ids: Optional[Set[int]] = None,
) -> List[FighterState]:
    """Multi-target picks always include the current boss focus when possible."""
    if count <= 0 or not living_players:
        return []
    count = min(count, len(living_players))
    leader = raid_pick_focus_target(
        living_players, raid_damage, fighters, helper_member_ids=helper_member_ids,
    )
    others = [player for player in living_players if player is not leader]
    if count == 1:
        return [leader]
    picked = [leader] + random.sample(others, min(count - 1, len(others)))
    return picked


def raid_sync_participant_status_hp(
    bosses: List[FighterState],
    fighters: Dict[int, FighterState],
) -> None:
    """Boss Burn/Bleed ticks use participant max HP, never boss encounter HP."""
    refs = [
        max(1, int(fighter.base_max_hp or fighter.max_hp or 1))
        for fighter in fighters.values()
        if fighter.hp > 0
    ]
    reference = max(refs) if refs else max(1, int(RANK_MAX_HP.get("C", 1)))
    for boss in bosses:
        boss.raid_status_hp_reference = reference


def raid_focus_clash_growth(
    leader_id: Optional[int],
    fighters: Optional[Dict[int, FighterState]],
) -> int:
    """+20 per focus-target win; unique Nightmare holder escalates +30 instead."""
    if leader_id is None or not fighters:
        return RAID_FOCUS_CLASH_PER_WIN
    living = [f for f in fighters.values() if f.hp > 0 and not f.raid_boss_key]
    nightmare = raid_unique_trait_holder(living, TRAIT_THE_NIGHTMARE)
    if (
        nightmare is not None
        and getattr(nightmare.member, "id", None) is not None
        and int(nightmare.member.id) == int(leader_id)
    ):
        return RAID_FOCUS_NIGHTMARE_CLASH_PER_WIN
    return RAID_FOCUS_CLASH_PER_WIN


def raid_sync_focus_leader(boss: FighterState, leader_id: Optional[int]) -> None:
    if leader_id is None:
        return
    if boss.raid_focus_leader_id != leader_id:
        boss.raid_focus_leader_id = leader_id
        boss.raid_focus_clash_bonus = 0
        boss.raid_focus_locked = False
        boss.raid_focus_loss_streak = 0
        boss.raid_focus_stage = 0


def raid_defensive_focus_clash(
    boss: FighterState,
    attacker: FighterState,
    raid_damage: Optional[Dict[int, int]],
    fighters: Optional[Dict[int, FighterState]],
    *,
    helper_member_ids: Optional[Set[int]] = None,
) -> Tuple[int, str]:
    """Focus Fire guard bonus vs the true damage-table #1. Saved if #1 is currently aiding."""
    if not raid_damage or not fighters or not boss.raid_boss_key:
        return 0, ""
    leader_id = raid_damage_leader_id(raid_damage, fighters)
    attacker_id = getattr(attacker.member, "id", None)
    if leader_id is None or attacker_id != leader_id:
        return 0, ""
    raid_sync_focus_leader(boss, leader_id)
    clash_bonus = max(0, int(boss.raid_focus_clash_bonus))
    if clash_bonus <= 0:
        return 0, ""
    locked = " (locked)" if boss.raid_focus_locked else ""
    note = f"🎯 **Focus Fire** (defensive): boss guard +{clash_bonus} clash vs focus target{locked}."
    return clash_bonus, note


def raid_defensive_focus_resolve(
    boss: FighterState,
    attacker: FighterState,
    *,
    leader_won_clash: bool,
    raid_damage: Optional[Dict[int, int]],
    fighters: Optional[Dict[int, FighterState]],
    notes: List[str],
    helper_member_ids: Optional[Set[int]] = None,
) -> None:
    """Grow +20 per true-#1 win; freeze when the boss stops them; reset only if #1 changes."""
    if not raid_damage or not fighters or not boss.raid_boss_key:
        return
    leader_id = raid_damage_leader_id(raid_damage, fighters)
    attacker_id = getattr(attacker.member, "id", None)
    if leader_id is None or attacker_id != leader_id:
        return
    raid_sync_focus_leader(boss, leader_id)
    if boss.raid_focus_locked:
        return
    if not leader_won_clash:
        boss.raid_focus_locked = True
        notes.append(
            f"🎯 **Focus Fire locked** at +{boss.raid_focus_clash_bonus} after the boss stopped the focus target."
        )
        return
    growth = raid_focus_clash_growth(leader_id, fighters)
    boss.raid_focus_clash_bonus += growth
    nightmare_note = (
        f" ({TRAIT_THE_NIGHTMARE} +{growth}/win)"
        if growth != RAID_FOCUS_CLASH_PER_WIN
        else ""
    )
    notes.append(
        f"🎯 **Focus Fire:** boss guard now +{boss.raid_focus_clash_bonus} clash vs the focus target.{nightmare_note}"
    )


def credit_support_avoided(
    support_avoided: Optional[Dict[int, int]],
    helpers: Optional[List[FighterState]],
    avoided: int,
    *,
    exclude: Optional[FighterState] = None,
) -> None:
    if not support_avoided or avoided <= 0 or not helpers:
        return
    eligible = [
        h for h in helpers
        if h.hp > 0 and h is not exclude and getattr(h.member, "id", None) is not None
    ]
    if not eligible:
        return
    share = max(1, avoided // len(eligible))
    remainder = max(0, avoided - share * len(eligible))
    for index, helper in enumerate(eligible):
        amount = share + (remainder if index == 0 else 0)
        uid = int(helper.member.id)
        support_avoided[uid] = support_avoided.get(uid, 0) + amount


def raid_hit_raw_and_block(
    attacker: FighterState,
    defender: FighterState,
    card: CombatCard,
    guild_id: int,
    *,
    scale: float = 1.0,
    mutate: bool = True,
    notes: Optional[List[str]] = None,
    fighters: Optional[Dict[int, FighterState]] = None,
    raid_damage: Optional[Dict[int, int]] = None,
) -> Tuple[int, float, int]:
    """Shared raid hit math. Returns (raw, block, tentative_damage). Optionally mutates attacker/defender."""
    notes = notes if notes is not None else []
    if card_has_tag(card, "ranged") and ranged_page_immunity(defender):
        if mutate:
            label = "Ultrasonic Ears" if ammy_build_active(defender) else "Blue Reverberation"
            notes.append(f"🔇 **{label}:** the Ranged raid page dealt 0 damage and its on-hit payload was cancelled.")
        return 0, 0.0, 0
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
    multiplier *= implant_outgoing_damage_mult(attacker)
    multiplier *= trait_incoming_multiplier(defender)
    multiplier *= max(0.05, 1.0 + attacker.temporary_damage_bonus + attacker.next_damage_bonus - attacker.next_attack_penalty)
    if (
        not attacker.raid_boss_key
        and defender.raid_boss_key
        and fighters is not None
    ):
        living = [f for f in fighters.values() if f.hp > 0 and not f.raid_boss_key]
        nightmare = raid_unique_trait_holder(living, TRAIT_THE_NIGHTMARE)
        if (
            nightmare is not None
            and getattr(nightmare.member, "id", None) is not None
            and getattr(attacker.member, "id", None) == getattr(nightmare.member, "id", None)
        ):
            ranking = raid_damage_ranking(raid_damage or {}, fighters)
            leader_id = ranking[0] if ranking else None
            nightmare_mult = 4.0 if leader_id == int(attacker.member.id) else 2.0
            multiplier *= nightmare_mult
            if mutate:
                notes.append(
                    f"👹 **{TRAIT_THE_NIGHTMARE}:** boss damage ×{nightmare_mult:.0f}"
                    + (" (damage leader)." if nightmare_mult >= 4.0 else " (not damage leader).")
                )
    if mutate:
        attacker.next_damage_bonus = 0.0
        attacker.next_attack_penalty = 0.0
    if attacker.discard_damage_bonus > 0:
        multiplier *= 1.0 + attacker.discard_damage_bonus
        if mutate:
            notes.append(f"🗑️ Consumed **+{attacker.discard_damage_bonus:.0%} discard damage**.")
            attacker.discard_damage_bonus = 0.0
    fragile_before = max(0, int(defender.fragile))
    fragile_amp = fragile_damage_multiplier(fragile_before)
    if fragile_before > 0 and mutate and not defender.raid_boss_key:
        if int(getattr(defender, "anchored_fragile_actions", 0) or 0) > 0:
            notes.append(
                f"⚓ Anchored Fragile held at {defender.fragile} "
                f"({int(defender.anchored_fragile_actions)} action(s) remaining)."
            )
        else:
            defender.fragile = fragile_before // 2
            notes.append(
                f"{STATUS_ICONS['fragile']} Fragile applied ×{fragile_amp:.0%} "
                f"after other damage modifiers (and cut Block by {10 * fragile_before}%) "
                f"and decayed {fragile_before} → {defender.fragile}."
            )
    defending_card = card_for_player_preview(
        CARDS_BY_ID.get(defender.last_card_id or "prepared_mind", CARDS_BY_ID["prepared_mind"]),
        defender.player,
    )
    block = combat_block_percent(defender, defending_card, attacker)
    if mutate:
        defender.next_block_bonus = 0.0
    block, prot_dr = apply_incoming_hit_mitigation(
        defender,
        block,
        fragile_stacks=fragile_before,
        mutate=mutate,
    )
    block = max(0.0, block - raid_card_block_pierce(card))
    pre_mitigation = max(1, round(raw * multiplier))
    pre_mitigation = apply_fragile_to_damage(pre_mitigation, fragile_before)
    if (
        pre_mitigation > 0
        and attacker.raid_boss_key
        and not defender.raid_boss_key
        and int(getattr(defender, "raid_trickster_punish_hits", 0) or 0) > 0
    ):
        pre_mitigation = max(1, int(round(pre_mitigation * RAID_TRICKSTER_PUNISH_MULT)))
        if mutate:
            defender.raid_trickster_punish_hits = 0
            notes.append(
                f"🎭 **{TRAIT_THE_TRICKSTER}:** stolen focus marked "
                f"{defender.member.display_name} for ×{RAID_TRICKSTER_PUNISH_MULT:.0f} "
                f"after Fragile."
            )
    damage = max(1, round(pre_mitigation * (1.0 - block) * (1.0 - prot_dr)))
    if mutate and prot_dr > 0:
        notes.append(
            f"{STATUS_ICONS['protection']} Protection reduced remaining raid damage by {int(prot_dr * 100)}%."
        )
    if defender.raid_boss_key == "black_silence":
        if defender.raid_phase == 3 and defender.roland_soul_link > 0:
            damage = max(1, round(damage * 0.70))
            if mutate:
                notes.append(f"🖤🤍 **Soul Connection:** {defender.roland_soul_link} link(s) reduced incoming damage by 30%.")
        elif defender.raid_phase == 4 and defender.roland_remnants > 0:
            damage = max(1, round(damage * 0.65))
            if mutate:
                notes.append(f"🎭 **Memory Remnants:** {defender.roland_remnants} remnant(s) reduced incoming damage by 35%.")
        if defender.raid_phase == 4 and defender.roland_memory_state == "Scars" and random.random() < 0.15:
            if mutate:
                notes.append("🩹 **Scars:** Roland blunted the direct hit completely.")
            damage = 0
    if mutate and fragile_before > 0 and defender.raid_boss_key and damage > 0:
        without_fragile = (
            max(1, round(damage / fragile_amp)) if fragile_amp > 1.0 else damage
        )
        fragile_extra = max(0, damage - without_fragile)
        raid_credit_round_status_damage(defender, "fragile", fragile_extra)
        notes.append(
            f"{STATUS_ICONS['fragile']} **{attacker.member.display_name}:** Fragile {fragile_before} "
            f"on {defender.member.display_name} dealt **+{fragile_extra:,}** damage "
            f"(×{fragile_amp:.0%} after other modifiers, Block −{10 * fragile_before}%; "
            f"boss Fragile holds until end-of-round decay)."
        )
    return raw, block, damage


def raid_estimate_hit_damage(
    attacker: FighterState,
    defender: FighterState,
    card: CombatCard,
    guild_id: int,
    *,
    scale: float = 1.0,
    fighters: Optional[Dict[int, FighterState]] = None,
    raid_damage: Optional[Dict[int, int]] = None,
) -> int:
    """Estimate what a raid hit would deal without resolving statuses or HP."""
    _, _, damage = raid_hit_raw_and_block(
        attacker,
        defender,
        card,
        guild_id,
        scale=scale,
        mutate=False,
        fighters=fighters,
        raid_damage=raid_damage,
    )
    return max(0, int(damage))


def raid_apply_hit(
    attacker: FighterState,
    defender: FighterState,
    card: CombatCard,
    guild_id: int,
    notes: List[str],
    *,
    scale: float = 1.0,
    fighters: Optional[Dict[int, FighterState]] = None,
    raid_damage: Optional[Dict[int, int]] = None,
) -> int:
    _, _, damage = raid_hit_raw_and_block(
        attacker,
        defender,
        card,
        guild_id,
        scale=scale,
        mutate=True,
        notes=notes,
        fighters=fighters,
        raid_damage=raid_damage,
    )
    if damage <= 0 and card_has_tag(card, "ranged") and ranged_page_immunity(defender):
        return 0
    # The Medicament: unique holder converts boss HP damage into ally healing.
    if (
        damage > 0
        and defender.raid_boss_key
        and not attacker.raid_boss_key
        and fighters is not None
    ):
        living = [f for f in fighters.values() if f.hp > 0 and not f.raid_boss_key]
        medicament = raid_unique_trait_holder(living, TRAIT_THE_MEDICAMENT)
        if (
            medicament is not None
            and getattr(medicament.member, "id", None) is not None
            and getattr(attacker.member, "id", None) == getattr(medicament.member, "id", None)
        ):
            allies = living if living else [attacker]
            target = min(
                allies,
                key=lambda f: (int(f.hp), int(getattr(f.member, "id", 0) or 0)),
            )
            healed = heal_fighter(target, damage, notes, TRAIT_THE_MEDICAMENT)
            if healed > 0:
                record_raid_medicament_heal(medicament, target, healed)
            notes.append(
                f"💊 **{TRAIT_THE_MEDICAMENT}:** diverted **{damage:,}** boss damage into "
                f"**{healed:,}** heal for {target.member.display_name}."
            )
            return 0
    hp_before = defender.hp
    actual = 0 if damage <= 0 else inflict_fighter_damage(defender, damage, "raid", notes, card.name)
    if hp_before > 0:
        raid_record_lethal_boss_hit(attacker, defender, max(int(damage or 0), int(actual or 0)))
    apply_statuses = actual > 0 or (
        actual <= 0
        and not attacker.raid_boss_key
        and bool(defender.raid_boss_key)
    )
    if apply_statuses:
        apply_on_hit_effects(attacker, defender, card, "raid", notes)
    if actual > 0:
        if defender.raid_boss_key:
            raid_cleanse_boss_clash_suppression(defender)
        if agna_build_active(defender) and defender.agna_thorns > 0:
            reflect_pct = min(0.09, 0.03 + 0.015 * defender.agna_thorns)
            reflected = max(1, round(actual * reflect_pct))
            reflected_actual = inflict_fighter_damage(
                attacker, reflected, "raid", notes, "Agna Thorns", bypass_shield=True, direct=False
            )
            defender.agna_thorns = max(0, defender.agna_thorns - 1)
            notes.append(
                f"🌵 **Thorns:** reflected {reflected_actual:,} raid damage; {defender.agna_thorns} Thorn stack(s) remain."
            )
    return actual


def raid_defense_dodge_success(
    target: FighterState,
    boss: FighterState,
    player_card: CombatCard,
    incoming_card: CombatCard,
    guild_id: int,
    notes: List[str],
) -> bool:
    """General raid dodge vs boss hits; Kaysey True Evade still bypasses anti-Dodge."""
    dodge_chance = min(
        0.80,
        max(0.0, player_card.dodge_percent)
        + trait_dodge_bonus(target, player_card, guild_id)
        + outfit_dodge_bonus(target, boss)
        + max(0.0, target.temporary_dodge_bonus),
    )
    if card_has_tag(incoming_card, "evade_pierce_25"):
        before = dodge_chance
        dodge_chance = max(0.0, dodge_chance - 0.25)
        notes.append(
            f"🗡️ **Evade Pierce:** {incoming_card.name} removed 25 percentage points of Evade "
            f"({before:.0%} → {dodge_chance:.0%})."
        )
    anti_dodge = card_has_tag(incoming_card, "no_dodge") or incoming_card.card_id == "boundary_of_death"
    if anti_dodge:
        if kaysey_full_build(target):
            dodge_chance = kaysey_true_evade_chance(target, dodge_chance)
            if player_card.card_id == "kaysey_solve_minor_crisis_desperate":
                dodge_chance = min(0.70, dodge_chance + 0.20)
            label = "True Evade"
            if dodge_chance > 0:
                notes.append(
                    f"✨ **True Evade:** anti-Dodge removed ordinary Evade, but Kaysey retains **{dodge_chance:.0%}** True Evade."
                )
            else:
                notes.append("🎯 **Anti-Dodge:** this attack cannot be evaded.")
                return False
        else:
            notes.append("🎯 **Anti-Dodge:** this attack cannot be evaded.")
            return False
    else:
        label = "Evade"
    if dodge_chance <= 0 or random.random() >= dodge_chance:
        return False
    notes.append(f"💨 **{label}:** {target.member.display_name} dodged {incoming_card.name} ({dodge_chance:.0%}).")
    apply_on_successful_dodge(target, boss, notes)
    return True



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
    multiplier = card.damage_multiplier * weapon_damage_multiplier(agna, opponent, card) * trait_damage_multiplier(agna, opponent, guild_id, card) * implant_outgoing_damage_mult(agna)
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
            clamp_light(boss)
            draw_until_hand(boss)
        lines.append(f"🕯️ **Memory Cycle — {state}:** Roland shifted to the next Library memory.")
    return lines

def raid_player_attack(
    player: FighterState,
    boss: FighterState,
    guild_id: int,
    *,
    helpers: Optional[List[FighterState]] = None,
    player_aid_used: Optional[List[bool]] = None,
    raid_damage: Optional[Dict[int, int]] = None,
    fighters: Optional[Dict[int, FighterState]] = None,
    support_help: Optional[Dict[int, int]] = None,
) -> Tuple[str, List[str]]:
    notes: List[str] = []
    helper_member_ids = raid_helper_member_ids(helpers)
    card = raid_choose_card(player, boss)
    effective = apply_card_on_use(player, boss, card, notes, "raid")
    apply_fairy_wound(player, effective, "raid", notes)
    focus_clash, focus_note = raid_defensive_focus_clash(
        boss, player, raid_damage, fighters, helper_member_ids=helper_member_ids,
    )
    if card_has_tag(effective, "power_lock"):
        roll = clash_die_roll(player, effective) + effective.clash_bonus + RANK_CLASH_BONUS[player.rank] + 1
        roll += raid_trickster_clash_bonus(player)
        guard_roll = random.randint(12, 20) + RANK_CLASH_BONUS["S"] + RAID_BOSS_BASE_CLASH + focus_clash
        notes.append("🜄 **Power Nullified:** the raid guard's weapon/clash Power was removed; the nullifying page gets +1 edge.")
    else:
        roll = raid_effective_roll(player, boss, effective)
        guard_roll = (
            random.randint(12, 20)
            + RANK_CLASH_BONUS["S"]
            + max(0, boss.weapon.clash_bonus // 2)
            + (3 if boss.raid_hard_mode else 0)
            + RAID_BOSS_BASE_CLASH
            + focus_clash
        )
    steal_bonus = raid_trickster_clash_bonus(player)
    if steal_bonus:
        notes.append(
            f"🎭 **{TRAIT_THE_TRICKSTER}:** {player.member.display_name} is forced to attack "
            f"(+{steal_bonus} clash)."
        )
    if focus_note:
        notes.append(focus_note)

    # Player-phase Clash Aid: once per round, helpers may rescue ONE losing player (never self).
    aid_available = (
        helpers
        and player_aid_used is not None
        and not player_aid_used[0]
        and roll <= guard_roll
    )
    if aid_available:
        help_bonus = 0
        living = [f for f in (fighters or {}).values() if f.hp > 0 and not f.raid_boss_key] if fighters else None
        for helper in helpers or []:
            if helper.hp <= 0 or helper is player:
                continue
            if getattr(helper.member, "id", None) == getattr(player.member, "id", None):
                continue
            help_bonus += raid_helper_contribute(
                helper, boss, guild_id, notes, support_help=support_help, living_players=living,
            )
        if help_bonus:
            roll += help_bonus
            player_aid_used[0] = True
            notes.append(f"🤝 **Player Clash Aid:** +{help_bonus} rescued the clash roll for {player.member.display_name}.")

    leader_won = roll > guard_roll
    if leader_won:
        apply_on_clash_win(player, boss, card, "raid", notes)
        apply_rank_light_on_clash_win(player, notes)
        dealt = raid_apply_hit(
            player, boss, effective, guild_id, notes, fighters=fighters, raid_damage=raid_damage,
        )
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
    raid_defensive_focus_resolve(
        boss,
        player,
        leader_won_clash=leader_won,
        raid_damage=raid_damage,
        fighters=fighters,
        notes=notes,
        helper_member_ids=helper_member_ids,
    )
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
    """Compatibility wrapper — general dodge now covers Kaysey True Evade."""
    return raid_defense_dodge_success(target, boss, player_card, incoming_card, guild_id, notes)


def raid_boss_attack(
    boss: FighterState,
    target: FighterState,
    guild_id: int,
    *,
    empowered: bool = False,
    helpers: Optional[List[FighterState]] = None,
    raid_damage: Optional[Dict[int, int]] = None,
    fighters: Optional[Dict[int, FighterState]] = None,
    support_avoided: Optional[Dict[int, int]] = None,
    support_help: Optional[Dict[int, int]] = None,
) -> Tuple[str, List[str]]:
    notes: List[str] = []
    help_bonus = 0
    living = [f for f in (fighters or {}).values() if f.hp > 0 and not f.raid_boss_key] if fighters else None
    empower_clash = raid_empower_clash_bonus(boss.raid_hard_mode)
    empower_mult = raid_empower_damage_multiplier(boss.raid_hard_mode)
    if empowered:
        for helper in helpers or []:
            if helper.hp <= 0 or helper is target:
                continue
            if getattr(helper.member, "id", None) == getattr(target.member, "id", None):
                continue
            help_bonus += raid_helper_contribute(
                helper, boss, guild_id, notes, support_help=support_help, living_players=living,
            )
    boss_card = raid_choose_card(boss, target)
    player_card = raid_choose_card(target, boss)
    boss_eff = apply_card_on_use(boss, target, boss_card, notes, "raid")
    player_eff = apply_card_on_use(target, boss, player_card, notes, "raid")
    apply_fairy_wound(boss, boss_eff, "raid", notes)
    apply_fairy_wound(target, player_eff, "raid", notes)
    boss_roll, player_roll = raid_clash_roll_pair(boss, boss_eff, target, player_eff, notes)
    if empowered:
        boss_roll += empower_clash
        notes.append(
            f"💢 **Empowered Attack:** +{empower_clash} clash and "
            f"+{int((empower_mult - 1) * 100)}% damage on this page."
        )
    unaided_player_roll = player_roll
    player_roll += help_bonus
    hit_scale = empower_mult if empowered else 1.0
    if (
        help_bonus
        and boss_roll > unaided_player_roll
        and player_roll > boss_roll
    ):
        avoided = raid_estimate_hit_damage(
            boss, target, boss_eff, guild_id, scale=hit_scale, fighters=fighters, raid_damage=raid_damage,
        )
        credit_support_avoided(support_avoided, helpers, avoided, exclude=target)
    if boss_roll > player_roll:
        apply_on_clash_win(boss, target, boss_card, "raid", notes)
        apply_rank_light_on_clash_win(boss, notes)
        apply_on_clash_loss(target, notes)
        if raid_defense_dodge_success(target, boss, player_eff, boss_eff, guild_id, notes):
            dealt = 0
            ghost = 0
            line = f"✨ {target.member.display_name} lost the clash to **{boss_eff.name}** {boss_roll} > {player_roll}, but Evade avoided the hit."
        else:
            dealt = raid_apply_hit(
                boss, target, boss_eff, guild_id, notes, scale=hit_scale, fighters=fighters, raid_damage=raid_damage,
            )
            ghost = raid_agna_lost_clash_damage(target, boss, player_eff, guild_id, notes)
            tag = " [EMPOWERED]" if empowered else ""
            line = f"💀 {boss.member.display_name} — **{boss_eff.name}**{tag} {boss_roll} > {player_roll}: **{dealt:,}** damage to {target.member.display_name}." + (f" Hexagram counter: **{ghost:,}**." if ghost else "")
    elif player_roll > boss_roll:
        apply_on_clash_win(target, boss, player_card, "raid", notes)
        apply_rank_light_on_clash_win(target, notes)
        apply_on_clash_loss(boss, notes)
        raid_cleanse_boss_clash_suppression(boss)
        dealt = raid_apply_hit(
            target, boss, player_eff, guild_id, notes, scale=0.60, fighters=fighters, raid_damage=raid_damage,
        )
        line = f"⚡ {target.member.display_name} countered **{boss_eff.name}** {player_roll} > {boss_roll}: **{dealt:,}** counter damage."
    else:
        dealt = 0
        apply_on_clash_win(target, boss, player_card, "raid", notes)
        apply_on_hit_effects(target, boss, player_eff, "raid", notes)
        raid_cleanse_boss_clash_suppression(boss)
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
    remove_ids = {
        RITA_UP_ID, RITA_RUSH_FORWARD_ID, RITA_AND_OVER_ID,
        "kaysey_godflame", "kaysey_day_x_desperate", "kaysey_memory_collapse",
        "kaysey_i_will_succeed",
    }
    fighter.active_card_destination = (
        "remove" if card_id in remove_ids
        else ("exhaust" if (card_has_tag(shown, "exhaust") or card_has_tag(shown, "mass_attack")) else "discard")
    )
    fighter.light = max(0, fighter.light - shown.cost)
    fighter.actions_taken += 1
    fighter.page_use_counts[card_id] = fighter.page_use_counts.get(card_id, 0) + 1
    fighter.unique_cards_used.add(card_id)
    begin_card_cooldown(fighter, shown)
    fighter.previous_card_id = fighter.last_card_id
    fighter.last_card_id = card_id
    return shown


def raid_mass_attack(
    boss: FighterState,
    targets: List[FighterState],
    guild_id: int,
    mass_card_id: Optional[str] = None,
    *,
    empowered: bool = False,
    helpers: Optional[List[FighterState]] = None,
    raid_damage: Optional[Dict[int, int]] = None,
    fighters: Optional[Dict[int, FighterState]] = None,
    support_avoided: Optional[Dict[int, int]] = None,
    support_help: Optional[Dict[int, int]] = None,
    helper_member_ids: Optional[Set[int]] = None,
) -> Tuple[List[str], List[str]]:
    notes: List[str] = []
    if not targets:
        return [], notes
    chosen_mass: Optional[str] = None
    if mass_card_id and mass_card_id in CARDS_BY_ID:
        if mass_card_id not in boss.hand:
            boss.hand.append(mass_card_id)
        needed = CARDS_BY_ID[mass_card_id].cost
        if needed > boss.light:
            boss.light = min(boss.max_light, max(boss.light, needed))
        if CARDS_BY_ID[mass_card_id].cost <= boss.light:
            chosen_mass = mass_card_id
    if chosen_mass is None:
        available_mass = [
            cid for cid in boss.hand
            if cid in CARDS_BY_ID and card_has_tag(CARDS_BY_ID[cid], "mass_attack") and CARDS_BY_ID[cid].cost <= boss.light
        ]
        if available_mass:
            chosen_mass = max(available_mass, key=lambda cid: (CARDS_BY_ID[cid].clash_bonus, CARDS_BY_ID[cid].damage_multiplier))
    if chosen_mass is None:
        return [f"⚠️ {boss.member.display_name} prepared a mass attack but no legal mass page remained in hand."], notes
    boss_card = raid_take_specific_card(boss, chosen_mass)
    boss_eff = apply_card_on_use(boss, targets[0], boss_card, notes, "raid")
    base_roll = raid_effective_roll(boss, targets[0], boss_eff)
    living = [t for t in targets if t.hp > 0]
    skipped_helpers = helper_member_ids if helper_member_ids is not None else raid_helper_member_ids(helpers)
    empower_target = (
        raid_pick_focus_target(living, raid_damage, fighters, helper_member_ids=skipped_helpers)
        if empowered and living else None
    )
    help_bonus = 0
    empower_clash = raid_empower_clash_bonus(boss.raid_hard_mode)
    empower_mult = raid_empower_damage_multiplier(boss.raid_hard_mode)
    living_players = [f for f in (fighters or {}).values() if f.hp > 0 and not f.raid_boss_key] if fighters else living
    if empowered and empower_target is not None:
        for helper in helpers or []:
            if helper.hp <= 0 or helper is empower_target:
                continue
            if getattr(helper.member, "id", None) == getattr(empower_target.member, "id", None):
                continue
            help_bonus += raid_helper_contribute(
                helper, boss, guild_id, notes, support_help=support_help, living_players=living_players,
            )
        notes.append(
            f"💢 **Empowered mass focus:** {empower_target.member.display_name} alone takes "
            f"+{empower_clash} clash / ×{empower_mult:g} damage."
            + (f" Clash Aid +{help_bonus}." if help_bonus else "")
        )
    lines = [f"🌊 **MASS ATTACK — {boss.member.display_name}: {boss_eff.name}** (base roll {base_roll})"]
    for target in targets:
        if target.hp <= 0:
            continue
        is_empower = empowered and target is empower_target
        hit_scale = 0.90 * (empower_mult if is_empower else 1.0)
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
        unaided_player_roll = player_roll
        if is_empower:
            boss_roll += empower_clash
            player_roll += help_bonus
            if (
                help_bonus
                and boss_roll > unaided_player_roll
                and player_roll > boss_roll
            ):
                avoided = raid_estimate_hit_damage(
                    boss, target, boss_eff, guild_id, scale=hit_scale, fighters=fighters, raid_damage=raid_damage,
                )
                credit_support_avoided(support_avoided, helpers, avoided, exclude=target)
        if boss_roll > player_roll:
            apply_on_clash_win(boss, target, boss_card, "raid", notes)
            apply_rank_light_on_clash_win(boss, notes)
            apply_on_clash_loss(target, notes)
            if (not grabbed) and raid_defense_dodge_success(target, boss, player_eff, boss_eff, guild_id, notes):
                lines.append(f"  ✨ {target.member.display_name}: {player_eff.name} **{player_roll} < {boss_roll}** — dodged the mass hit.")
            else:
                dealt = raid_apply_hit(
                    boss, target, boss_eff, guild_id, notes, scale=hit_scale, fighters=fighters, raid_damage=raid_damage,
                )
                ghost = raid_agna_lost_clash_damage(target, boss, player_eff, guild_id, notes)
                tag = " [EMPOWERED]" if is_empower else ""
                lines.append(f"  💥 {target.member.display_name}: {player_eff.name} **{player_roll} < {boss_roll}**{tag} — took **{dealt:,}**" + (f", Hexagram counter **{ghost:,}**." if ghost else "."))
        else:
            apply_on_clash_win(target, boss, player_card, "raid", notes)
            apply_rank_light_on_clash_win(target, notes)
            apply_on_clash_loss(boss, notes)
            raid_cleanse_boss_clash_suppression(boss)
            raid_roland_clash_progress(boss, notes)
            apply_on_hit_effects(target, boss, player_eff, "raid", notes)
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
        apply_on_clash_win(target, boss, player_card, "raid", notes)
        apply_on_hit_effects(target, boss, player_eff, "raid", notes)
        raid_cleanse_boss_clash_suppression(boss)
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
    empowered: bool = False,
    helpers: Optional[List[FighterState]] = None,
    raid_damage: Optional[Dict[int, int]] = None,
    fighters: Optional[Dict[int, FighterState]] = None,
    support_avoided: Optional[Dict[int, int]] = None,
    support_help: Optional[Dict[int, int]] = None,
    helper_member_ids: Optional[Set[int]] = None,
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
    skipped_helpers = helper_member_ids if helper_member_ids is not None else raid_helper_member_ids(helpers)
    empower_target = (
        raid_pick_focus_target(targets, raid_damage, fighters, helper_member_ids=skipped_helpers)
        if empowered else None
    )
    help_bonus = 0
    empower_clash = raid_empower_clash_bonus(boss.raid_hard_mode)
    empower_mult = raid_empower_damage_multiplier(boss.raid_hard_mode)
    living_players = [f for f in (fighters or {}).values() if f.hp > 0 and not f.raid_boss_key] if fighters else targets
    if empowered and empower_target is not None:
        for helper in helpers or []:
            if helper.hp <= 0 or helper is empower_target:
                continue
            if getattr(helper.member, "id", None) == getattr(empower_target.member, "id", None):
                continue
            help_bonus += raid_helper_contribute(
                helper, boss, guild_id, notes, support_help=support_help, living_players=living_players,
            )
        notes.append(
            f"💢 **Empowered multi focus:** {empower_target.member.display_name} alone takes "
            f"+{empower_clash} clash / ×{empower_mult:g} damage."
            + (f" Clash Aid +{help_bonus}." if help_bonus else "")
        )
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
        is_empower = empowered and target is empower_target
        hit_scale = 0.78 * (empower_mult if is_empower else 1.0)
        unaided_player_roll = player_roll
        if is_empower:
            boss_roll += empower_clash
            player_roll += help_bonus
            if (
                help_bonus
                and boss_roll > unaided_player_roll
                and player_roll > boss_roll
            ):
                avoided = raid_estimate_hit_damage(
                    boss, target, boss_eff, guild_id, scale=hit_scale, fighters=fighters, raid_damage=raid_damage,
                )
                credit_support_avoided(support_avoided, helpers, avoided, exclude=target)
        if boss_roll > player_roll:
            boss_won_any = True
            apply_on_clash_win(boss, target, boss_card, "raid", notes)
            apply_on_clash_loss(target, notes)
            if raid_defense_dodge_success(target, boss, player_eff, boss_eff, guild_id, notes):
                dealt = 0
                ghost = 0
                lines.append(f"  ✨ {target.member.display_name}: {player_eff.name} **{player_roll} < {boss_roll}** — Evade avoided the hit.")
            else:
                dealt = raid_apply_hit(
                    boss, target, boss_eff, guild_id, notes, scale=hit_scale, fighters=fighters, raid_damage=raid_damage,
                )
                ghost = raid_agna_lost_clash_damage(target, boss, player_eff, guild_id, notes)
                tag = " [EMPOWERED]" if is_empower else ""
                lines.append(f"  💥 {target.member.display_name}: {player_eff.name} **{player_roll} < {boss_roll}**{tag} — took **{dealt:,}**" + (f", Hexagram counter **{ghost:,}**." if ghost else "."))
        elif player_roll > boss_roll:
            apply_on_clash_win(target, boss, player_card, "raid", notes)
            apply_rank_light_on_clash_win(target, notes)
            apply_on_clash_loss(boss, notes)
            raid_cleanse_boss_clash_suppression(boss)
            dealt = raid_apply_hit(
                target, boss, player_eff, guild_id, notes, scale=0.35, fighters=fighters, raid_damage=raid_damage,
            )
            if dealt:
                contributions[getattr(target.member, "id", -1)] = contributions.get(getattr(target.member, "id", -1), 0) + dealt
            raid_roland_clash_progress(boss, notes)
            lines.append(f"  ⚡ {target.member.display_name}: **{player_roll} > {boss_roll}** — countered for **{dealt:,}**.")
        else:
            apply_on_clash_win(target, boss, player_card, "raid", notes)
            apply_on_hit_effects(target, boss, player_eff, "raid", notes)
            raid_cleanse_boss_clash_suppression(boss)
            lines.append(f"  ⚖️ {target.member.display_name}: tied at **{boss_roll}**.")
        finish_clash_state(target)
    if boss_won_any:
        apply_rank_light_on_clash_win(boss, notes)
    finish_clash_state(boss)
    return lines, notes, contributions

def raid_rita_wildcard_attack(
    boss: FighterState,
    target: FighterState,
    guild_id: int,
    *,
    empowered: bool = False,
    helpers: Optional[List[FighterState]] = None,
    support_avoided: Optional[Dict[int, int]] = None,
    support_help: Optional[Dict[int, int]] = None,
    raid_damage: Optional[Dict[int, int]] = None,
    fighters: Optional[Dict[int, FighterState]] = None,
    helper_member_ids: Optional[Set[int]] = None,
) -> Tuple[str, List[str]]:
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
        return raid_boss_attack(
            boss, target, guild_id, empowered=empowered, helpers=helpers,
            support_avoided=support_avoided, support_help=support_help,
            raid_damage=raid_damage, fighters=fighters,
        )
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
    help_bonus = 0
    empower_clash = raid_empower_clash_bonus(boss.raid_hard_mode)
    empower_mult = raid_empower_damage_multiplier(boss.raid_hard_mode)
    living = [f for f in (fighters or {}).values() if f.hp > 0 and not f.raid_boss_key] if fighters else None
    skipped_helpers = helper_member_ids if helper_member_ids is not None else raid_helper_member_ids(helpers)
    target_id = getattr(target.member, "id", None)
    if empowered:
        for helper in helpers or []:
            if helper.hp <= 0 or helper is target:
                continue
            helper_id = getattr(helper.member, "id", None)
            if helper_id is not None and helper_id == target_id:
                continue
            if skipped_helpers and helper_id is not None and int(helper_id) not in skipped_helpers:
                continue
            help_bonus += raid_helper_contribute(
                helper, boss, guild_id, notes, support_help=support_help, living_players=living,
            )
    player_card = raid_choose_card(target, boss)
    player_eff = apply_card_on_use(target, boss, player_card, notes, "raid")
    boss.actions_taken += 1
    boss.previous_card_id = boss.last_card_id
    boss.last_card_id = borrowed.card_id
    boss_roll, player_roll = raid_clash_roll_pair(boss, boosted, target, player_eff, notes)
    if empowered:
        boss_roll += empower_clash
        notes.append(
            f"💢 **Empowered Attack:** +{empower_clash} clash and "
            f"+{int((empower_mult - 1) * 100)}% damage on this page."
        )
    unaided_player_roll = player_roll
    player_roll += help_bonus
    hit_scale = empower_mult if empowered else 1.0
    if (
        help_bonus
        and boss_roll > unaided_player_roll
        and player_roll > boss_roll
    ):
        avoided = raid_estimate_hit_damage(
            boss, target, boosted, guild_id, scale=hit_scale, fighters=fighters, raid_damage=raid_damage,
        )
        credit_support_avoided(support_avoided, helpers, avoided, exclude=target)
    if boss_roll > player_roll:
        apply_on_clash_win(boss, target, borrowed, "raid", notes)
        apply_rank_light_on_clash_win(boss, notes)
        apply_on_clash_loss(target, notes)
        dealt = raid_apply_hit(
            boss, target, boosted, guild_id, notes, scale=hit_scale, fighters=fighters, raid_damage=raid_damage,
        )
        line = f"🎲 Rita's borrowed **{borrowed.name}** {boss_roll} > {player_roll}: **{dealt:,}** damage to {target.member.display_name}."
    else:
        apply_on_clash_win(target, boss, player_card, "raid", notes)
        apply_rank_light_on_clash_win(target, notes)
        apply_on_clash_loss(boss, notes)
        raid_cleanse_boss_clash_suppression(boss)
        if player_roll > boss_roll:
            dealt = raid_apply_hit(
                target, boss, player_eff, guild_id, notes, scale=0.60, fighters=fighters, raid_damage=raid_damage,
            )
        else:
            dealt = 0
            apply_on_hit_effects(target, boss, player_eff, "raid", notes)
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
            clamp_light(boss)
            boss.protection = min(3, boss.protection + 1)
        return transition

    if boss.raid_phase >= 2 or spec.phase_two_ratio is None or boss.hp > boss.max_hp * spec.phase_two_ratio:
        return None
    trigger_ratio = boss.hp / max(1, boss.max_hp)
    boss.raid_phase = 2
    boss.raid_phase_started_round = round_number
    boss.light = boss.max_light
    clamp_light(boss)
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

    if any(has_trait(f, "Raid Captain") for f in living):
        for ally in living:
            ally.temporary_clash_bonus += 1
            if round_number % 4 == 0:
                ally.next_damage_bonus += 0.15
        lines.append("🎖️ **Command Aura:** Raid Captain granted +1 clash to the living party" + (" and +15% next-hit damage." if round_number % 4 == 0 else "."))
    callers = sum(1 for f in living if has_trait(f, "Zwei Formation Caller"))
    if callers:
        for ally in living:
            ally.next_block_bonus = min(0.35, ally.next_block_bonus + min(0.15, 0.05 * callers))
            if round_number % 4 == 0:
                ally.protection = min(3, ally.protection + 1)
        lines.append("🛡️ **Interlocking Guard:** the raid line gained shared Block" + (" and Protection." if round_number % 4 == 0 else "."))
    if any(has_trait(f, "Emergency Quartermaster") for f in living) and round_number % 3 == 0:
        for ally in living:
            restore_light(ally, 1)
        lines.append("🎒 **Shared Reserves:** every living raider restored 1 Light.")
    if any(has_trait(f, "Combat Relay") for f in living) and round_number % 3 == 0:
        for ally in living:
            ally.next_clash_bonus = min(6, ally.next_clash_bonus + 1)
            ally.next_damage_bonus += 0.10
        lines.append("🔁 **Pass It On:** every living raider gained +1 clash and +10% next-hit damage.")
    if any(has_trait(f, "Weaponized Optimism") for f in living) and round_number % 4 == 0:
        target = min(living, key=lambda f: f.hp / max(1, f.max_hp))
        restore_light(target, 1)
        lines.append(f"☀️ **It Will Be Fine:** restored 1 Light to {target.member.display_name}.")
    if any(has_trait(f, "Golden Retriever with a Knife") for f in living) and round_number % 4 == 0:
        target = min(living, key=lambda f: f.hp / max(1, f.max_hp))
        healed = heal_fighter(target, max(1, math.ceil(target.max_hp * 0.02)), [], "Pack Energy")
        if healed:
            lines.append(f"🐕 **Pack Energy:** shared a {healed:,} HP heal with {target.member.display_name}.")
    relay_sources = [f for f in living if has_trait(f, "R Corp Tactical Relay") and f.charge >= 11]
    commander_sources = [f for f in living if f.outfit.outfit_id == NIKOLAI_OUTFIT_ID and f.charge >= 11]
    if round_number % 3 == 0 and (relay_sources or commander_sources):
        shared = min(0.15, 0.05 * (len(relay_sources) + len(commander_sources)))
        for ally in living:
            ally.next_damage_bonus += shared
        lines.append(f"📡 **R Corp Tactical Relay:** charged command units granted the living party +{shared:.0%} next-hit damage.")




def raid_apply_end_round_support(fighters: Dict[int, FighterState], lines: List[str]) -> None:
    living = [f for f in fighters.values() if f.hp > 0]
    medics = [f for f in living if has_trait(f, "Field Medic with Poor Boundaries")]
    if medics and living:
        target = min(living, key=lambda f: f.hp / max(1, f.max_hp))
        amount = max(1, math.ceil(target.max_hp * min(0.10, 0.05 * len(medics))))
        healed = heal_fighter(target, amount, [], "Raid Triage")
        if healed:
            lines.append(f"🩺 **Triage Without Permission:** healed {target.member.display_name} for {healed:,} HP.")


def raid_apply_safe_round_regen(fighters: Dict[int, FighterState], lines: List[str]) -> None:
    """3 undamaged rounds charge the timer. Every undamaged round after that heals.

    Round 1–3 with no HP loss: no heal. Round 4, 5, 6… : 5% of healable HP each
    round until the fighter takes HP damage again. Taking damage resets the timer.
    """
    for fighter in fighters.values():
        if fighter.hp <= 0 or fighter.raid_boss_key:
            fighter.raid_safe_rounds = 0
            continue
        took_damage = fighter.hp < max(0, int(fighter.raid_round_start_hp))
        if took_damage:
            fighter.raid_safe_rounds = 0
            continue
        fighter.raid_safe_rounds += 1
        if fighter.raid_safe_rounds <= RAID_SAFE_ROUNDS_FOR_REGEN:
            continue
        reference_hp = max(
            1,
            int(fighter.healable_hp_cap or fighter.base_max_hp or fighter.max_hp),
        )
        amount = max(1, math.ceil(reference_hp * RAID_SAFE_REGEN_PERCENT))
        healed = heal_fighter(
            fighter,
            amount,
            [],
            f"Out of Combat ({fighter.raid_safe_rounds} safe round(s))",
        )
        if healed:
            lines.append(
                f"🌿 **Out of Combat:** {fighter.member.display_name} restored **{healed:,} HP** "
                f"({RAID_SAFE_REGEN_PERCENT:.0%} healable) after {fighter.raid_safe_rounds} undamaged round(s)."
            )


def raid_apply_death_rally(fighters: Dict[int, FighterState], alive_before: Set[int], lines: List[str]) -> None:
    dead_now = [uid for uid in alive_before if uid in fighters and fighters[uid].hp <= 0]
    if not dead_now:
        return
    living = [f for f in fighters.values() if f.hp > 0]
    if not any(has_trait(f, "Living Banner") for f in living):
        return
    for _ in dead_now:
        for ally in living:
            restore_light(ally, 2)
            ally.protection = min(3, ally.protection + 1)
            ally.next_damage_bonus += 0.20
    lines.append(f"🚩 **Rally the Survivors:** {len(dead_now)} ally death(s) restored 2 Light, 1 Protection and +20% next-hit damage per loss to every survivor.")


def raid_try_medicament_revives(
    fighters: Dict[int, FighterState],
    round_number: int,
    death_round: Dict[int, int],
    death_order: List[int],
    lines: List[str],
) -> List[RaidMedicamentRevive]:
    """Every 2 raid rounds, each living Medicament holder may revive one fallen raider."""
    revived: List[RaidMedicamentRevive] = []
    if round_number < RAID_MEDICAMENT_REVIVE_INTERVAL or round_number % RAID_MEDICAMENT_REVIVE_INTERVAL != 0:
        return revived
    holders = [
        fighter
        for fighter in fighters.values()
        if fighter.hp > 0
        and not fighter.raid_boss_key
        and has_trait(fighter, TRAIT_THE_MEDICAMENT)
        and getattr(fighter.member, "id", None) is not None
    ]
    holders.sort(key=lambda fighter: int(fighter.member.id))
    for holder in holders:
        dead = [
            fighter
            for fighter in fighters.values()
            if fighter.hp <= 0
            and not fighter.raid_boss_key
            and getattr(fighter.member, "id", None) is not None
        ]
        if not dead:
            break
        chance = min(
            1.0,
            RAID_MEDICAMENT_REVIVE_CHANCE
            + max(0, int(getattr(holder, "raid_medicament_fail_bonus", 0) or 0))
            * RAID_MEDICAMENT_REVIVE_FAIL_BONUS,
        )
        if random.random() >= chance:
            holder.raid_medicament_fail_bonus = max(0, int(getattr(holder, "raid_medicament_fail_bonus", 0) or 0)) + 1
            next_chance = min(
                1.0,
                RAID_MEDICAMENT_REVIVE_CHANCE + holder.raid_medicament_fail_bonus * RAID_MEDICAMENT_REVIVE_FAIL_BONUS,
            )
            lines.append(
                f"💊 **{TRAIT_THE_MEDICAMENT}:** {holder.member.display_name} failed to revive "
                f"(next chance **{next_chance:.0%}**)."
            )
            continue
        holder.raid_medicament_fail_bonus = 0
        target = random.choice(dead)
        reference_hp = max(
            1,
            int(target.healable_hp_cap or target.base_max_hp or target.max_hp),
        )
        restored = max(1, math.ceil(reference_hp * RAID_MEDICAMENT_REVIVE_HP_PERCENT))
        restored = min(restored, reference_hp)
        target.hp = restored
        target.raid_safe_rounds = 0
        uid = int(target.member.id)
        death_round.pop(uid, None)
        if uid in death_order:
            death_order.remove(uid)
        record_raid_medicament_heal(holder, target, restored)
        revived.append(
            RaidMedicamentRevive(
                holder_id=int(holder.member.id),
                target_id=uid,
                restored=restored,
            )
        )
        lines.append(
            f"💊 **{TRAIT_THE_MEDICAMENT}:** {holder.member.display_name} revived "
            f"{target.member.display_name} at **{restored:,} HP** "
            f"({RAID_MEDICAMENT_REVIVE_HP_PERCENT:.0%} healable)."
        )
    return revived


async def award_raid_rewards(
    definition: RaidDefinition,
    members: List[discord.Member],
    fighters: Dict[int, FighterState],
    victory: bool,
    raid_damage: Dict[int, int],
    *,
    hard_mode: bool = False,
    support_help: Optional[Dict[int, int]] = None,
    support_avoided: Optional[Dict[int, int]] = None,
    raid_dot_damage: Optional[Dict[int, int]] = None,
) -> List[str]:
    if not victory:
        return ["☠️ **Raid failed — no tickets, Unique Tickets, XP, or loot.**"]

    support_help = support_help or {}
    support_avoided = support_avoided or {}
    damage_ranking = sorted(
        members,
        key=lambda m: (-max(0, raid_damage.get(m.id, 0)), m.id),
    )
    damage_place = {member.id: place for place, member in enumerate(damage_ranking, 1)}
    support_ids = sorted(
        set(support_help) | set(support_avoided),
        key=lambda uid: (-support_avoided.get(uid, 0), -support_help.get(uid, 0), uid),
    )
    top_support_id = support_ids[0] if support_ids else None

    lines: List[str] = []
    total_damage = max(1, sum(max(0, raid_damage.get(m.id, 0)) for m in members))
    expected_share = 1.0 / max(1, len(members))
    for member in members:
        fighter = fighters.get(member.id)
        survived = fighter is not None and fighter.hp > 0
        dealt = max(0, raid_damage.get(member.id, 0))
        share = dealt / total_damage
        relative_impact = share / expected_share if expected_share > 0 else 1.0
        dot_dealt = max(0, int((raid_dot_damage or {}).get(member.id, 0) or 0))
        dot_text = f" ({dot_dealt:,})" if dot_dealt > 0 else ""
        xp_mult = max(0.70, min(1.35, 0.78 + 0.32 * relative_impact))
        ticket_mult = max(0.80, min(1.25, 0.86 + 0.22 * relative_impact))
        if hard_mode:
            xp_mult *= HARD_RAID_REWARD_MULTIPLIER
            ticket_mult *= HARD_RAID_REWARD_MULTIPLIER

        place_mult = 1.0
        place_notes: List[str] = []
        place = damage_place.get(member.id, 999)
        if 1 <= place <= len(RAID_DAMAGE_TOP_REWARD_MULT):
            place_mult = max(place_mult, float(RAID_DAMAGE_TOP_REWARD_MULT[place - 1]))
            place_notes.append(f"💥 DMG #{place} ×{RAID_DAMAGE_TOP_REWARD_MULT[place - 1]:g}")
        if top_support_id is not None and member.id == top_support_id:
            place_mult = max(place_mult, float(RAID_SUPPORT_TOP_REWARD_MULT))
            place_notes.append(f"🤝 Support #1 ×{RAID_SUPPORT_TOP_REWARD_MULT:g}")
        xp_mult *= place_mult
        ticket_mult *= place_mult

        pool_min, pool_max, unique_drop, mythic_drop = raid_ticket_drop(definition.key)
        rolled_pool = random.randint(pool_min, pool_max)
        ticket_scale = max(0.80, min(1.20, ticket_mult))
        if survived:
            base_pool, base_unique, base_mythic, base_xp = rolled_pool, unique_drop, mythic_drop, RAID_XP_WIN_SURVIVE
        else:
            base_pool = max(1, rolled_pool // 2)
            base_unique = max(1, unique_drop // 2) if unique_drop else 0
            base_mythic = mythic_drop // 2
            base_xp = RAID_XP_WIN_DEAD

        pool = max(1, round(base_pool * ticket_mult))
        unique = max(0, round(base_unique * ticket_scale))
        if unique_drop:
            unique = max(1, unique)
        mythic = max(0, round(base_mythic * ticket_scale))
        xp = max(500, round(base_xp * xp_mult / 100) * 100)
        if fighter is not None and has_trait(fighter, TRAIT_THE_MEDICAMENT):
            pool *= 2
            unique *= 2
            mythic *= 2
            xp *= 2
            place_notes.append("💊 Medicament ×2")
        balance = await add_reroll_credits(member, pool)
        unique_balance = await add_unique_tickets(member, unique)
        mythic_balance = await add_mythical_tickets(member, mythic) if mythic else 0
        xp_stats = await record_arena_xp_result(member, xp, "raid", "win")

        loot: List[str] = []
        for boss in definition.bosses:
            if hard_mode:
                loot.append("⚔️ " + await grant_inventory_gear(member, "weapon", boss.loot_weapon_id))
                loot.append("🧥 " + await grant_inventory_gear(member, "outfit", boss.loot_outfit_id))
            elif survived:
                if random.random() < RAID_LOOT_CHANCE:
                    loot.append("⚔️ " + await grant_inventory_gear(member, "weapon", boss.loot_weapon_id))
                if random.random() < RAID_LOOT_CHANCE:
                    loot.append("🧥 " + await grant_inventory_gear(member, "outfit", boss.loot_outfit_id))
        loot_text = "; ".join(loot) if loot else ("no equipment dropped" if survived else "no equipment eligibility")
        bonus_text = f" [{'; '.join(place_notes)}]" if place_notes else ""
        lines.append(
            f"{member.mention}: **{pool} Pool** (bal {balance}) + **{unique} Unique** (bal {unique_balance})"
            + (f" + **{mythic} Mythical** (bal {mythic_balance})" if mythic else "")
            + f" + **{xp:,} XP** (net {xp_stats['net_xp']:+,}{arena_rank_change_text(xp_stats)}) — **{share:.1%} tracked impact**{dot_text}, "
            f"{'survived' if survived else 'fell'}{bonus_text}; {loot_text}."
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

    raid_lock_ids = [m.id for m in members]
    if not await acquire_combat_locks(guild.id, raid_lock_ids):
        await channel.send("⚠️ Raid start aborted because a participant is already in combat.")
        active_raid = None
        return

    lobby.running = True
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
    for _, boss in bosses:
        raid_scale_boss_hp(boss, len(members), hard_mode=lobby.hard_mode)
    kaysey_support: Optional[FighterState] = build_kaysey_support(hard_mode=lobby.hard_mode) if definition.key == "distorted_kaysey" else None
    raid_damage: Dict[int, int] = {member.id: 0 for member in members}
    raid_dot_damage: Dict[int, int] = {member.id: 0 for member in members}
    support_help: Dict[int, int] = {}
    support_avoided: Dict[int, int] = {}
    damage_window: List[Dict[int, int]] = []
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
        round_number = 0
        while True:
            round_number += 1
            final_round_number = round_number
            living_players = [f for f in fighters.values() if f.hp > 0]
            living_bosses = [(spec, b) for spec, b in bosses if b.hp > 0]
            if not living_players or not living_bosses:
                victory = bool(living_players and not living_bosses)
                break
            round_lines: List[str] = []
            player_action_rows: List[Tuple[str, List[str], int]] = []
            boss_action_lines: List[str] = []
            status_damage_notes: List[str] = []
            empowered_focus_name: Optional[str] = None
            pending_kaysey_victory: Optional[Tuple[discord.Member, FighterState]] = None
            alive_before = {uid for uid, f in fighters.items() if f.hp > 0}
            round_damage: Dict[int, int] = {member.id: 0 for member in members}
            for fighter in fighters.values():
                fighter.raid_round_start_hp = fighter.hp
                fighter.raid_round_status_damage = {}
                fighter.raid_medicament_round_heals = []
                fighter.raid_lethal_hit_damage = 0
                fighter.raid_lethal_boss_key = ""
            for _, boss in bosses:
                boss.raid_round_status_damage = {}
            raid_sync_participant_status_hp([b for _, b in bosses], fighters)
            raid_collect_trickster_round_start(fighters, round_lines)
            helpers = raid_select_helpers(living_players)
            preview_focus = raid_pick_focus_target(
                living_players,
                raid_damage,
                fighters,
                helper_member_ids=raid_helper_member_ids(helpers),
                apply_trickster=True,
            )
            helpers = raid_helpers_excluding_target(helpers, preview_focus)
            helper_ids = {id(h) for h in helpers}
            helper_member_ids = raid_helper_member_ids(helpers)
            player_aid_used = [False]
            raid_apply_team_auras(fighters, round_number, round_lines, preserve_legacy_formation=(definition.key == "silver_chain"))

            # Player phase: helpers skip attacking; others hit the most wounded living boss.
            for player in living_players:
                if id(player) in helper_ids:
                    continue
                living_bosses = [(spec, b) for spec, b in bosses if b.hp > 0]
                if not living_bosses:
                    break
                spec, target = min(living_bosses, key=lambda sb: sb[1].hp / max(1, sb[1].max_hp))
                boss_hp_before = target.hp
                line, notes = raid_player_attack(
                    player,
                    target,
                    guild.id,
                    helpers=helpers,
                    player_aid_used=player_aid_used,
                    raid_damage=raid_damage,
                    fighters=fighters,
                    support_help=support_help,
                )
                dealt = max(0, boss_hp_before - target.hp)
                raid_damage[player.member.id] += dealt
                round_damage[player.member.id] = round_damage.get(player.member.id, 0) + dealt
                round_lines.append(line)
                player_action_rows.append((line, notes, dealt))
                if (
                    has_trait(player, TRAIT_THE_NIGHTMARE)
                    and dealt > RAID_NIGHTMARE_RAGE_DAMAGE
                ):
                    await send_raid_nightmare_cinematic(
                        channel, player.member, target, fighters, dealt=dealt,
                    )
                if target.hp <= 0 and not target.raid_finale_cinematic_done:
                    target.raid_finale_cinematic_done = True
                    try:
                        await send_raid_victory_cinematic(
                            channel, player.member, target, fighters,
                        )
                    except Exception as exc:
                        print(f"Raid victory cinematic failed: {type(exc).__name__}: {exc}")
                elif (
                    spec.key == "distorted_kaysey"
                    and target.raid_phase == 1
                    and target.kaysey_transition_pending
                    and not target.raid_finale_cinematic_done
                    and boss_hp_before > 10
                ):
                    target.raid_finale_cinematic_done = True
                    pending_kaysey_victory = (player.member, target)

            # Desperate Kaysey is the raid's allied support during the Distorted shell.
            # Her damage is deliberately not credited to any player for impact rewards.
            if definition.key == "distorted_kaysey" and kaysey_support is not None and kaysey_support.hp > 0:
                phase_one_targets = [
                    (spec, b)
                    for spec, b in bosses
                    if b.hp > 0 and b.raid_phase == 1 and not b.kaysey_transition_pending
                ]
                if phase_one_targets:
                    spec, target = phase_one_targets[0]
                    boss_hp_before = target.hp
                    support_line, support_notes = raid_player_attack(kaysey_support, target, guild.id)
                    support_dealt = max(0, boss_hp_before - target.hp)
                    round_lines.append("🤍 **Support:** " + support_line)
                    player_action_rows.append(("🤍 **Support:** " + support_line, support_notes, support_dealt))

            living_bosses = [
                (spec, boss)
                for spec, boss in bosses
                if boss.hp > 0
                and not (
                    spec.key == "distorted_kaysey"
                    and boss.raid_phase == 1
                    and boss.kaysey_transition_pending
                )
            ]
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

            # Boss phase: empower one attack; Clash Aid helpers contribute clash (no attack damage).
            # Focus follows the damage leaderboard, skipping anyone who spent this round on aid.
            empower_this = raid_empower_round(round_number)
            helper_member_ids = raid_helper_member_ids(helpers)
            for spec, boss in living_bosses:
                living_players = [f for f in fighters.values() if f.hp > 0]
                if not living_players:
                    break
                mass_ready = raid_force_mass_signature(boss, spec, round_number)
                prepare_character_special_pages(boss, random.choice(living_players))
                focus_kwargs = {
                    "raid_damage": raid_damage,
                    "fighters": fighters,
                    "support_avoided": support_avoided,
                    "support_help": support_help,
                    "helper_member_ids": helper_member_ids,
                }
                if spec.key == "rita" and boss.rita_and_over_pending:
                    if RITA_AND_OVER_ID not in boss.hand:
                        boss.hand.append(RITA_AND_OVER_ID)
                    lines, notes = raid_mass_attack(
                        boss, living_players, guild.id, RITA_AND_OVER_ID,
                        empowered=empower_this, helpers=helpers, **focus_kwargs,
                    )
                    round_lines.extend(lines)
                    boss_action_lines.extend(lines)
                    boss_action_lines.extend(notes)
                elif spec.key == "rita" and round_number % 3 == 0:
                    target = raid_pick_focus_target(
                        living_players, raid_damage, fighters, helper_member_ids=helper_member_ids,
                    )
                    boss_hp_before = boss.hp
                    if empower_this:
                        line, notes = raid_boss_attack(
                            boss, target, guild.id, empowered=True, helpers=helpers,
                            support_avoided=support_avoided, support_help=support_help,
                            raid_damage=raid_damage, fighters=fighters,
                        )
                    else:
                        line, notes = raid_rita_wildcard_attack(
                            boss, target, guild.id, helpers=helpers,
                            support_avoided=support_avoided, support_help=support_help,
                            raid_damage=raid_damage, fighters=fighters,
                            helper_member_ids=helper_member_ids,
                        )
                    counter = max(0, boss_hp_before - boss.hp)
                    raid_damage[target.member.id] += counter
                    round_damage[target.member.id] = round_damage.get(target.member.id, 0) + counter
                    round_lines.append(line)
                    boss_action_lines.append(line)
                    boss_action_lines.extend(notes)
                    empowered_focus_name = target.member.display_name
                elif spec.key == "rita":
                    target = raid_pick_focus_target(
                        living_players, raid_damage, fighters, helper_member_ids=helper_member_ids,
                    )
                    boss_hp_before = boss.hp
                    line, notes = raid_boss_attack(
                        boss, target, guild.id, empowered=empower_this, helpers=helpers,
                        support_avoided=support_avoided, support_help=support_help,
                        raid_damage=raid_damage, fighters=fighters,
                    )
                    counter = max(0, boss_hp_before - boss.hp)
                    raid_damage[target.member.id] += counter
                    round_damage[target.member.id] = round_damage.get(target.member.id, 0) + counter
                    round_lines.append(line)
                    boss_action_lines.append(line)
                    boss_action_lines.extend(notes)
                    empowered_focus_name = target.member.display_name
                elif spec.key == "distorted_kaysey" and (
                    boss.kaysey_will_succeed_pending or boss.kaysey_phase_three_pending
                ):
                    if "kaysey_i_will_succeed" not in boss.hand:
                        boss.hand.insert(0, "kaysey_i_will_succeed")
                    target = raid_pick_focus_target(
                        living_players, raid_damage, fighters, helper_member_ids=helper_member_ids,
                    )
                    lines, notes, counters = raid_boss_multi_target_attack(
                        boss,
                        [target],
                        guild.id,
                        card_id="kaysey_i_will_succeed",
                        label="I WILL SUCCEED",
                        empowered=empower_this,
                        helpers=helpers,
                        **focus_kwargs,
                    )
                    round_lines.extend(lines)
                    boss_action_lines.extend(lines)
                    boss_action_lines.extend(notes)
                    for uid, dealt in counters.items():
                        if uid in raid_damage:
                            raid_damage[uid] += dealt
                            round_damage[uid] = round_damage.get(uid, 0) + dealt
                    empowered_focus_name = target.member.display_name
                elif spec.key == "distorted_kaysey" and boss.raid_phase >= 2 and round_number % 6 == 0:
                    for pile in (boss.draw_pile, boss.discard_pile, boss.exhausted_pages, boss.pending_discards):
                        while "kaysey_godflame" in pile:
                            pile.remove("kaysey_godflame")
                    if "kaysey_godflame" not in boss.hand:
                        boss.hand.append("kaysey_godflame")
                    lines, notes = raid_mass_attack(
                        boss, living_players, guild.id, "kaysey_godflame",
                        empowered=empower_this, helpers=helpers, **focus_kwargs,
                    )
                    header = "🔥 **DESPERATE MASS ATTACK — GODFLAME**"
                    round_lines.append(header)
                    round_lines.extend(lines)
                    boss_action_lines.append(header)
                    boss_action_lines.extend(lines)
                    boss_action_lines.extend(notes)
                elif spec.key == "distorted_kaysey" and boss.raid_phase >= 2 and round_number % 4 == 0:
                    for pile in (boss.draw_pile, boss.discard_pile, boss.exhausted_pages, boss.pending_discards):
                        while "kaysey_day_x_desperate" in pile:
                            pile.remove("kaysey_day_x_desperate")
                    if "kaysey_day_x_desperate" not in boss.hand:
                        boss.hand.append("kaysey_day_x_desperate")
                    lines, notes = raid_mass_attack(
                        boss, living_players, guild.id, "kaysey_day_x_desperate",
                        empowered=empower_this, helpers=helpers, **focus_kwargs,
                    )
                    header = "🗓️ **DESPERATE MASS ATTACK — DAY X**"
                    round_lines.append(header)
                    round_lines.extend(lines)
                    boss_action_lines.append(header)
                    boss_action_lines.extend(lines)
                    boss_action_lines.extend(notes)
                elif spec.key == "black_silence":
                    phase_age = max(1, round_number - max(0, boss.raid_phase_started_round) + 1)
                    if boss.raid_phase == 2 and phase_age % 3 == 0:
                        if ROLAND_THORNY_TENTACLE_ID not in boss.hand:
                            boss.hand.append(ROLAND_THORNY_TENTACLE_ID)
                        lines, notes = raid_mass_attack(
                            boss, living_players, guild.id, ROLAND_THORNY_TENTACLE_ID,
                            empowered=empower_this, helpers=helpers, **focus_kwargs,
                        )
                        round_lines.extend(lines)
                        boss_action_lines.extend(lines)
                        boss_action_lines.extend(notes)
                    elif boss.raid_phase == 4 and boss.roland_scream_pending:
                        if ROLAND_SCREAM_ID not in boss.hand:
                            boss.hand.append(ROLAND_SCREAM_ID)
                        lines, notes = raid_mass_attack(
                            boss, living_players, guild.id, ROLAND_SCREAM_ID,
                            empowered=empower_this, helpers=helpers, **focus_kwargs,
                        )
                        boss.roland_scream_pending = False
                        round_lines.extend(lines)
                        boss_action_lines.extend(lines)
                        boss_action_lines.extend(notes)
                    elif boss.raid_phase == 4 and phase_age % 5 == 0:
                        if ROLAND_FURIOSO_MASS_ID not in boss.hand:
                            boss.hand.append(ROLAND_FURIOSO_MASS_ID)
                        lines, notes = raid_mass_attack(
                            boss, living_players, guild.id, ROLAND_FURIOSO_MASS_ID,
                            empowered=empower_this, helpers=helpers, **focus_kwargs,
                        )
                        round_lines.extend(lines)
                        boss_action_lines.extend(lines)
                        boss_action_lines.extend(notes)
                    else:
                        count = 4 if boss.raid_phase == 3 else 3
                        targets = raid_sample_focus_targets(
                            living_players, min(count, len(living_players)), raid_damage, fighters,
                            helper_member_ids=helper_member_ids,
                        )
                        lines, notes, counters = raid_boss_multi_target_attack(
                            boss, targets, guild.id, empowered=empower_this, helpers=helpers, **focus_kwargs,
                        )
                        round_lines.extend(lines)
                        boss_action_lines.extend(lines)
                        boss_action_lines.extend(notes)
                        for uid, dealt in counters.items():
                            if uid in raid_damage:
                                raid_damage[uid] += dealt
                                round_damage[uid] = round_damage.get(uid, 0) + dealt
                elif mass_ready:
                    lines, notes = raid_mass_attack(
                        boss, living_players, guild.id, spec.mass_signature_id,
                        empowered=empower_this, helpers=helpers, **focus_kwargs,
                    )
                    round_lines.extend(lines)
                    boss_action_lines.extend(lines)
                    boss_action_lines.extend(notes)
                else:
                    desired = 4 if spec.key == "distorted_kaysey" and boss.raid_phase >= 2 else 3
                    count = min(desired, len(living_players))
                    targets = raid_sample_focus_targets(
                        living_players, count, raid_damage, fighters,
                        helper_member_ids=helper_member_ids,
                    )
                    forced = GRANHIER_AZURE_FLAME_ID if spec.key == "granhier" and boss.granhier_enraged_azure else None
                    label = "ENRAGED AZURE FLAME" if forced else None
                    lines, notes, counters = raid_boss_multi_target_attack(
                        boss, targets, guild.id, card_id=forced, label=label,
                        empowered=empower_this, helpers=helpers, **focus_kwargs,
                    )
                    round_lines.extend(lines)
                    boss_action_lines.extend(lines)
                    boss_action_lines.extend(notes)
                    if targets:
                        empowered_focus_name = targets[0].member.display_name
                    for uid, dealt in counters.items():
                        if uid in raid_damage:
                            raid_damage[uid] += dealt
                            round_damage[uid] = round_damage.get(uid, 0) + dealt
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
            # Fairy wound damage already fired on offence pages during the round — tally it here.
            fairy_total = 0
            for _line, notes, _dealt in player_action_rows:
                for note in notes:
                    if "fairy opened the wound" in note.lower():
                        match = re.search(r"(\d[\d,]*)\s+damage", note, re.IGNORECASE)
                        if match:
                            fairy_total += int(match.group(1).replace(",", ""))
            for note in boss_action_lines:
                if "fairy opened the wound" in note.lower():
                    match = re.search(r"(\d[\d,]*)\s+damage", note, re.IGNORECASE)
                    if match:
                        fairy_total += int(match.group(1).replace(",", ""))

            dot_notes: List[str] = []
            burn_total = 0
            bleed_total = 0
            for fighter in [*fighters.values(), *[b for _, b in bosses]]:
                if fighter.hp <= 0:
                    continue
                before_hp = fighter.hp
                apply_burn_tick(fighter, "raid", dot_notes)
                if fighter.raid_boss_key and fighter.hp < before_hp:
                    burn_total += before_hp - fighter.hp
                before_hp = fighter.hp
                apply_bleed_tick(fighter, "raid", dot_notes)
                if fighter.raid_boss_key and fighter.hp < before_hp:
                    bleed_total += before_hp - fighter.hp
                before_hp = fighter.hp
                apply_fairy_tick(fighter, "raid", dot_notes)
                if fighter.raid_boss_key and fighter.hp < before_hp:
                    fairy_total += before_hp - fighter.hp
                if fighter.raid_boss_key:
                    decay_raid_boss_status_stacks(fighter, dot_notes, round_number)
                else:
                    if fighter.fairy > 0:
                        fighter.fairy = max(0, fighter.fairy - 1)
                        dot_notes.append(f"🧚 Fairy decayed by 1 at end of raid round → {fighter.fairy}.")
                    decay_chill_turn(fighter, dot_notes)
            harvest_pending_dot_credits(
                [b for _, b in bosses],
                raid_damage,
                raid_dot_damage,
                round_damage,
            )
            if burn_total:
                status_damage_notes.append(f"🔥 burn: **{burn_total:,}**")
            if bleed_total:
                status_damage_notes.append(f"🩸 bleed: **{bleed_total:,}**")
            if fairy_total:
                status_damage_notes.append(f"🧚 fairy: **{fairy_total:,}**")
            # Surface any other damaging DoT lines that named a boss.
            for note in dot_notes:
                lowered = note.lower()
                if any(key in lowered for key in ("burn", "bleed", "fairy")) and "dealt" in lowered:
                    if note not in status_damage_notes:
                        status_damage_notes.append(note)
            capture_raid_deaths(round_number)
            # The Medicament: every 2 raid rounds, living holders may revive one fallen raider.
            revived_this_round = raid_try_medicament_revives(
                fighters, round_number, death_round, death_order, round_lines,
            )
            raid_apply_end_round_support(fighters, round_lines)
            raid_apply_safe_round_regen(fighters, round_lines)
            damage_window.append(dict(round_damage))
            if len(damage_window) > RAID_FOCUS_DAMAGE_WINDOW_ROUNDS:
                damage_window[:] = damage_window[-RAID_FOCUS_DAMAGE_WINDOW_ROUNDS:]

            for fighter in [*fighters.values(), *[b for _, b in bosses]]:
                if fighter.hp > 0:
                    restore_light(fighter, fighter.light_regen)
                    draw_until_hand(fighter)
                    if luvria_build_active(fighter):
                        devour_negative_statuses(fighter, [])
                    if fighter.madness_turns > 0:
                        fighter.madness_turns -= 1
                        if fighter.madness_turns <= 0:
                            fighter.madness = 0

            living_boss_states = [b for _, b in bosses if b.hp > 0] or [b for _, b in bosses]
            all_boss_states = [b for _, b in bosses]
            status_round = raid_sum_status_damage(all_boss_states, "raid_round_status_damage")
            status_totals = raid_sum_status_damage(all_boss_states, "raid_total_status_damage")
            if pending_kaysey_victory is not None:
                kaysey_member, kaysey_boss = pending_kaysey_victory
                try:
                    await send_raid_victory_cinematic(
                        channel, kaysey_member, kaysey_boss, fighters,
                    )
                except Exception as exc:
                    print(f"Raid Kaysey victory cinematic failed: {type(exc).__name__}: {exc}")
            embed = format_raid_round_embed(
                round_number=round_number,
                player_rows=player_action_rows,
                boss_lines=boss_action_lines,
                raid_damage=raid_damage,
                members=members,
                fighters=fighters,
                bosses=living_boss_states,
                status_damage_lines=status_damage_notes or [n for n in dot_notes if "dealt" in n.lower()],
                focus_target_name=empowered_focus_name,
                aura_lines=[ln for ln in round_lines if ln.startswith(("🎖️", "🛡️", "🎒", "🔁", "☀️", "🐕", "📡", "🤝", "🌿", "💊", "🎭"))],
                status_damage=status_round,
                status_damage_totals=status_totals,
                raid_dot_damage=raid_dot_damage,
            )
            try:
                await channel.send(embed=embed)
            except Exception as exc:
                print(f"Raid round embed failed: {type(exc).__name__}: {exc}")
            if definition.key == "distorted_kaysey":
                for spec, boss in bosses:
                    try:
                        if spec.key == "distorted_kaysey" and boss.kaysey_transition_pending and boss.raid_phase == 1:
                            try:
                                await send_kaysey_what_cinematic(channel, members, fighters)
                            except Exception as exc:
                                print(f"Kaysey WHAT cinematic failed: {type(exc).__name__}: {exc}")
                            boss.kaysey_transition_pending = False
                            boss.raid_phase = 2
                            boss.raid_finale_cinematic_done = False
                            boss.member = RaidBossMember("Desperate Kaysey")
                            boss.weapon = WEAPONS_BY_ID[KAYSEY_WEAPON_ID]
                            boss.outfit = OUTFITS_BY_ID[KAYSEY_OUTFIT_ID]
                            boss.player["weapon_id"] = KAYSEY_WEAPON_ID
                            boss.player["outfit_id"] = KAYSEY_OUTFIT_ID
                            boss.max_hp = int(round(KAYSEY_DISTORTED_PHASE_TWO_HP * (HARD_RAID_HP_MULTIPLIER if lobby.hard_mode else 1.0)))
                            boss.base_max_hp = RANK_MAX_HP["S"]
                            boss.healable_hp_cap = boss.max_hp
                            boss.hp = boss.max_hp
                            raid_scale_boss_hp(boss, len(members), hard_mode=lobby.hard_mode)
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
                            boss.kaysey_phase_three_pending = False
                            boss.kaysey_phase_three_announce = False
                            rebuild_character_deck(boss, list(KAYSEY_RAID_DESPERATE_DECK), include_signature=False)
                            kaysey_support = None
                            transition = "🕰️ **Distorted Kaysey froze at 10 HP. Desperate Kaysey stepped forward… and turned on the raid. The first fight was only the shell. The real undistortion begins now.**"
                            art = RAID_ART_DIRECTORY / "desperate_kaysey.png"
                            if art.exists():
                                try:
                                    e = discord.Embed(title="⚔️ PHASE II — DESPERATE KAYSEY", description=transition + f"\n\n**HP: {boss.max_hp:,}**", colour=discord.Colour.dark_purple())
                                    f = discord.File(art, filename=art.name)
                                    e.set_image(url=f"attachment://{art.name}")
                                    await asyncio.wait_for(channel.send(embed=e, file=f), timeout=20.0)
                                except Exception as exc:
                                    print(f"Kaysey phase II art failed: {type(exc).__name__}: {exc}")
                            phase_theme = RAID_THEME_DIRECTORY / "kaysey_desperate_theme.mp3"
                            if phase_theme.exists():
                                try:
                                    await asyncio.wait_for(
                                        channel.send(
                                            "🎵 **Desperate Kaysey Theme — DK**\nYou have **3 seconds** to mute/stop the attachment before Phase II starts.",
                                            file=discord.File(phase_theme, filename=phase_theme.name),
                                        ),
                                        timeout=25.0,
                                    )
                                    await asyncio.sleep(3.0)
                                except Exception as exc:
                                    print(f"Kaysey phase II theme failed: {type(exc).__name__}: {exc}")
                        elif spec.key == "distorted_kaysey" and boss.kaysey_phase_three_announce:
                            boss.kaysey_phase_three_announce = False
                            art = RAID_ART_DIRECTORY / "desperate_kaysey.png"
                            description = (
                                "I Will Succeed refused the ending. Desperate Kaysey rebuilt herself "
                                f"at **{boss.max_hp:,} HP** — 25% above Phase II."
                            )
                            try:
                                if art.exists():
                                    e = discord.Embed(
                                        title="⚔️ PHASE III — I WILL SUCCEED",
                                        description=description,
                                        colour=discord.Colour.from_rgb(255, 64, 160),
                                    )
                                    f = discord.File(art, filename=art.name)
                                    e.set_image(url=f"attachment://{art.name}")
                                    await asyncio.wait_for(channel.send(embed=e, file=f), timeout=20.0)
                                else:
                                    await asyncio.wait_for(
                                        channel.send(f"⚔️ **PHASE III — I WILL SUCCEED**\n{description}"),
                                        timeout=15.0,
                                    )
                            except Exception as exc:
                                print(f"Kaysey phase III art failed: {type(exc).__name__}: {exc}")
                    except Exception as exc:
                        traceback.print_exc()
                        print(f"Kaysey phase transition failed: {type(exc).__name__}: {exc}")
            try:
                await send_raid_round_death_screens(
                    channel, members, death_order, death_round, round_number, fighters,
                    [b for _, b in bosses],
                )
            except Exception as exc:
                print(f"Raid death screens failed: {type(exc).__name__}: {exc}")
            try:
                await send_raid_medicament_revive_cinematics(
                    channel, members, revived_this_round, fighters,
                )
            except Exception as exc:
                print(f"Raid Medicament cinematic failed: {type(exc).__name__}: {exc}")
            still_fighting = (
                any(fighter.hp > 0 for fighter in fighters.values() if not fighter.raid_boss_key)
                and any(boss.hp > 0 for _, boss in bosses)
            )
            if still_fighting:
                try:
                    next_steal = raid_arm_trickster_for_next_round(fighters, raid_damage)
                    if next_steal is not None:
                        await send_raid_trickster_cinematic(
                            channel,
                            members,
                            [next_steal],
                            fighters,
                            [b for _, b in bosses],
                        )
                except Exception as exc:
                    print(f"Raid Trickster cinematic failed: {type(exc).__name__}: {exc}")
            await asyncio.sleep(RAID_ROUND_LOG_DELAY)

        survivors = sum(1 for f in fighters.values() if f.hp > 0)
        reward_lines = await award_raid_rewards(
            definition,
            members,
            fighters,
            victory,
            raid_damage,
            hard_mode=lobby.hard_mode,
            support_help=support_help,
            support_avoided=support_avoided,
            raid_dot_damage=raid_dot_damage,
        )
        result = discord.Embed(
            title="🏆 RAID CLEARED" if victory else "☠️ RAID FAILED",
            description=(
                ("The raid bosses were defeated." if victory else "The raid party was wiped out.")
                + f"\n**Survivors:** {survivors}/{len(fighters)}\n\n" + "\n".join(reward_lines)
            ),
            colour=discord.Colour.gold() if victory else discord.Colour.dark_red(),
        )
        end_status = format_raid_status_damage_block(
            raid_sum_status_damage([b for _, b in bosses], "raid_total_status_damage")
        )
        result.add_field(name="STATUSES DAMAGE (TOTAL)", value=truncate_embed_text(end_status, 1000), inline=False)
        await channel.send(embed=result)
        try:
            await publish_raid_roster(lobby, final=True, fighters=fighters, members=members)
        except (discord.HTTPException, OSError):
            pass

        if support_help or support_avoided:
            helper_rank = sorted(
                set(support_help) | set(support_avoided),
                key=lambda uid: (-support_avoided.get(uid, 0), -support_help.get(uid, 0), uid),
            )
            support_lines: List[str] = []
            for place, uid in enumerate(helper_rank, 1):
                member = guild.get_member(uid)
                name = member.display_name if member is not None else str(uid)
                help_total = support_help.get(uid, 0)
                avoided = support_avoided.get(uid, 0)
                parts = []
                if help_total:
                    parts.append(f"**+{help_total}** clash help spent")
                if avoided:
                    parts.append(f"**{avoided:,}** damage avoided")
                support_lines.append(f"**#{place} {name}** — " + "; ".join(parts))
            if not support_lines:
                support_lines = ["No Clash Aid pages were spent this raid."]
            support_embed = discord.Embed(
                title="🤝 Support Usefulness",
                description="\n".join(support_lines),
                colour=discord.Colour.teal(),
            )
            await channel.send(embed=support_embed)

        capture_raid_deaths(final_round_number or 0)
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
    except Exception as exc:
        traceback.print_exc()
        print(f"Raid encounter crashed: {type(exc).__name__}: {exc}")
        try:
            await channel.send(
                f"⚠️ Raid combat stopped because of an internal error (`{type(exc).__name__}`). "
                "The lobby is clear — summon again if you want to retry."
            )
        except Exception:
            pass
        victory = False
    finally:
        for member in members:
            active_battle_users.discard(battle_user_key(guild.id, member.id))
        await release_combat_locks(guild.id, raid_lock_ids)
        active_raid = None


async def begin_raid_after_lobby(lobby: RaidLobby) -> None:
    await asyncio.sleep(RAID_JOIN_SECONDS)
    if active_raid is not lobby:
        return
    await run_raid_encounter(lobby)


async def spawn_raid(
    channel: discord.abc.Messageable,
    definition: RaidDefinition,
    *,
    force_hard: Optional[bool] = None,
) -> Tuple[bool, str]:
    global active_raid
    guild = getattr(channel, "guild", None)
    if guild is None:
        return False, "Raid announcements require a guild text channel."
    if active_raid is not None:
        return False, "A raid lobby or raid battle is already active."
    if force_hard is True:
        hard_mode = True
    elif force_hard is False:
        hard_mode = False
    else:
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
            f"A full victory pays **{format_raid_ticket_drop(definition.key)}** to survivors and half tickets to fallen victors. "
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
    try:
        await publish_raid_roster(lobby)
    except (discord.HTTPException, OSError):
        pass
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
        await ctx.send("No raid is currently active. Random raids appear every 45–90 minutes. Summoners/admins: `!raid summon <boss>` or `!raid hard <boss>`.")
        return
    definition = RAID_DEFINITIONS[active_raid.definition_key]
    phase = "running" if active_raid.running else "recruiting"
    await ctx.send(f"🚨 **{definition.title}** is {phase}. Participants joined: **{len(active_raid.participant_ids)}**.")


@raid_group.command(name="summon", aliases=["spawn"])
@commands.guild_only()
async def raid_summon(ctx: commands.Context, *, raid_name: str) -> None:
    if not isinstance(ctx.author, discord.Member) or not can_summon_raid(ctx.author):
        await ctx.send("Only Dascat, a raid summoner, or a server administrator can summon raids manually.")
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


@raid_group.command(name="hard", aliases=["hardsummon", "summonhard"])
@commands.guild_only()
async def raid_hard_summon(ctx: commands.Context, *, raid_name: str) -> None:
    if not isinstance(ctx.author, discord.Member) or not can_summon_raid(ctx.author):
        await ctx.send("Only Dascat, a raid summoner, or a server administrator can summon raids manually.")
        return
    definition = raid_definition_from_name(raid_name)
    if definition is None:
        await ctx.send("Unknown raid. Use: `head`, `red mist`, `black silence`, `purple tear`, `binah`, `xiao`, `rita`, `granhier`, or `kaysey`.")
        return
    channel = bot.get_channel(RAID_ANNOUNCEMENT_CHANNEL_ID)
    if channel is None:
        await ctx.send(f"I could not find raid announcement channel `{RAID_ANNOUNCEMENT_CHANNEL_ID}`.")
        return
    success, message = await spawn_raid(channel, definition, force_hard=True)
    await ctx.send(("✅ Summoned HARD **" if success else "⚠️ ") + message + ("** in the raid channel." if success else ""))


async def grant_trait_copy_to_usernames(usernames: Sequence[str], trait_name: str) -> None:
    wanted = {str(name).strip().lower() for name in usernames if str(name).strip()}
    if not wanted or trait_name not in TRAITS_BY_NAME:
        return

    def _matches(member: discord.Member) -> bool:
        names = {
            (member.name or "").strip().lower(),
            (getattr(member, "global_name", None) or "").strip().lower(),
            (member.display_name or "").strip().lower(),
        }
        return not names.isdisjoint(wanted)

    async def _grant(member: discord.Member) -> None:
        async with database_lock:
            _ensure_player_locked(member)
            owned = _owned_trait_names_locked(member.guild.id, member.id)
            if trait_name in owned:
                return
            _add_trait_inventory_locked(member.guild.id, member.id, trait_name, 1)
            DB.commit()
        print(f"Granted {trait_name} to {member} ({member.id}) in {member.guild.name}")

    for guild in bot.guilds:
        matched = [member for member in guild.members if not member.bot and _matches(member)]
        if not matched:
            try:
                matched = [
                    member
                    async for member in guild.fetch_members(limit=None)
                    if not member.bot and _matches(member)
                ]
            except (discord.Forbidden, discord.HTTPException, OSError):
                continue
        for member in matched:
            await _grant(member)


@bot.event
async def on_ready() -> None:
    global raid_scheduler_task
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    async with database_lock:
        DB.execute("DELETE FROM combat_locks")
        _resync_all_ranks_from_xp_locked()
        DB.commit()
    await restore_pending_health_defeats()
    await grant_trait_copy_to_usernames(
        ("togata_my_beloved", "togata_my_belowed"),
        TRAIT_THE_TRICKSTER,
    )
    if raid_scheduler_task is None or raid_scheduler_task.done():
        raid_scheduler_task = asyncio.create_task(raid_scheduler_loop())


@bot.command(name="fixer", aliases=["profile", "sheet"])
@commands.guild_only()
async def fixer_profile(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member):
        return

    player = await get_player(ctx.author)
    dialogues = await get_player_dialogues(ctx.author)
    hp = int(player["hp"])
    max_hp = int(player["max_hp"])
    percent = health_percentage(hp, max_hp)
    knocked_out_until = player["knocked_out_until"]
    tier = str(player["trait_tier"] or "Common")
    weapon = weapon_for_player(player)
    outfit = outfit_for_player(player)
    battle_max_hp = max_hp + round(max_hp * outfit.max_hp_bonus_percent) + player_implant_hp_bonus(player)
    weapon_max_light_bonus, weapon_start_light_bonus, weapon_regen_bonus = weapon_light_bonuses(weapon.weapon_id)
    effective_max_light = RANK_MAX_LIGHT[str(player['rank'])] + weapon_max_light_bonus
    effective_start_light = min(
        effective_max_light,
        RANK_STARTING_LIGHT[str(player['rank'])] + weapon_start_light_bonus,
    )
    effective_light_regen = RANK_LIGHT_REGEN[str(player['rank'])] + weapon_regen_bonus
    arena = await get_arena_xp(ctx.author)
    net_xp = int(arena["net_xp"])
    next_rank, next_need = next_rank_threshold(net_xp)
    if next_rank is None or next_need is None:
        rank_progress = "max rank"
    else:
        rank_progress = f"{net_xp:,} / {next_need:,} XP to {next_rank}"

    description = (
        f"**Rank:** {player['rank']} Rank ({rank_progress})\n"
        f"**Base battle damage:** {RANK_DAMAGE[str(player['rank'])][0]:,}–{RANK_DAMAGE[str(player['rank'])][1]:,}\n"
        f"**Battle Light:** starts {effective_start_light}/{effective_max_light}, "
        f"regenerates +{effective_light_regen} each clash\n"
        f"**Clash-win Light:** +{RANK_WIN_LIGHT_BONUS[str(player['rank'])]} every "
        f"{RANK_WIN_LIGHT_INTERVAL[str(player['rank'])]} wins\n"
        f"**Persistent HP:** {hp:,}/{max_hp:,}\n"
        f"**Battle max HP with outfit:** {battle_max_hp:,}"
        + (" *(bonus reserve cannot be healed)*\n" if outfit.max_hp_bonus_percent and not outfit.bonus_hp_healable else "\n")
        + f"**Implants:** Arms Lv {implant_level(implant_xp_from_player(player, 'arms'))} "
        f"({implant_bonus_text('arms', implant_level(implant_xp_from_player(player, 'arms')))}) • "
        f"Body Lv {implant_level(implant_xp_from_player(player, 'body'))} "
        f"({implant_bonus_text('body', implant_level(implant_xp_from_player(player, 'body')))}) • "
        f"Legs Lv {implant_level(implant_xp_from_player(player, 'legs'))} "
        f"({implant_bonus_text('legs', implant_level(implant_xp_from_player(player, 'legs')))})\n"
        + f"**Health:** {percent:.1f}%\n"
        f"`{health_bar(percent)}`\n"
        f"**Condition:** {health_assessment(percent)}\n"
        f"**Pool Tickets:** {int(player.get('reroll_credits') or 0)} | "
        f"**Unique:** {int(player.get('unique_tickets') or 0)} | "
        f"**Mythical:** {int(player.get('mythical_tickets') or 0)}\n"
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
    any_slot_filled = False
    for label, key in (
        ("Mythic", "trait_mythic"),
        ("Legendary", "trait_legendary"),
        ("Flex", "trait_flex"),
    ):
        name = str(player.get(key) or "").strip()
        if not name:
            embed.add_field(name=f"{label} slot", value="—", inline=False)
            continue
        any_slot_filled = True
        trait = TRAITS_BY_NAME.get(name)
        if trait is None:
            embed.add_field(name=f"{label} slot", value=name, inline=False)
            continue
        embed.add_field(
            name=f"{label} slot",
            value=_clip_embed_text(
                f"**{trait.tier} — {trait.name}**\n{trait.description}\n"
                f"**{trait.passive_name}:** {trait.passive_description}"
            ),
            inline=False,
        )
    if not any_slot_filled and player.get("trait_name"):
        embed.add_field(
            name=f"{tier} Permanent Trait — {player['trait_name']}",
            value=_clip_embed_text(str(player["trait_description"] or "—")),
            inline=False,
        )
        embed.add_field(
            name=f"Passive — {player['passive_name']}",
            value=_clip_embed_text(str(player["passive_description"] or "—")),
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
    dialogue_lines = []
    for kind in DIALOGUE_KINDS:
        custom = list(dialogues.get(kind) or [])
        label = DIALOGUE_KIND_LABELS.get(kind, kind.title())
        if custom:
            preview = custom[0]
            if len(preview) > 70:
                preview = preview[:67] + "…"
            extra = f" +{len(custom) - 1} more" if len(custom) > 1 else ""
            dialogue_lines.append(f"**{label}:** {len(custom)} — {preview}{extra}")
        elif kind == "nightmare":
            dialogue_lines.append(f"**{label}:** none (no global pool)")
        else:
            dialogue_lines.append(f"**{label}:** global pool")
    embed.add_field(
        name="Prepared dialogues",
        value="\n".join(dialogue_lines) + "\nUse `!dialog` to edit.",
        inline=False,
    )
    embed.set_footer(
        text=(
            "Rank follows Arena XP: E 0 / D 1,000 / C 5,000 / B 25,000 / "
            "A 100,000 / S 250,000. Every message restores a random "
            "1%–2% of maximum HP. Use !deck, !cards and !spar to access the "
            "automatic combat system."
            f" | inst={os.getpid()}"
        )
    )

    custom_image = profile_image_path_for(ctx.author)
    if custom_image is not None:
        image = discord.File(custom_image, filename=custom_image.name)
        embed.set_image(url=f"attachment://{custom_image.name}")
        await ctx.send(embed=embed, file=image)
    elif HEALTH_IMAGE_FILE.exists():
        image = discord.File(HEALTH_IMAGE_FILE, filename="health_heart.png")
        embed.set_image(url="attachment://health_heart.png")
        await ctx.send(embed=embed, file=image)
    else:
        await ctx.send(embed=embed)


class DialogueAddModal(discord.ui.Modal, title="Add dialogue"):
    def __init__(self, studio: "DialogueStudioView", kind: str):
        super().__init__()
        self.studio = studio
        self.kind = kind
        self.line = discord.ui.TextInput(
            label="Line",
            placeholder="The line this Fixer will say…",
            style=discord.TextStyle.paragraph,
            max_length=MAX_DIALOGUE_LINE_LENGTH,
            required=True,
        )
        self.add_item(self.line)

    async def on_submit(self, interaction: discord.Interaction) -> None:
        ok, message = await add_player_dialogue_line(self.studio.owner, self.kind, str(self.line.value))
        await self.studio.reload()
        await interaction.response.edit_message(embed=self.studio.build_embed(), view=self.studio)
        if not ok:
            await interaction.followup.send(message, ephemeral=True)


class DialogueStudioView(discord.ui.View):
    def __init__(self, owner: discord.Member, dialogues: Dict[str, List[str]]):
        super().__init__(timeout=300)
        self.owner = owner
        self.dialogues = dialogues
        self.kind: Optional[str] = None
        self.message: Optional[discord.Message] = None
        self.refresh_components()

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner.id:
            await interaction.response.send_message("This dialogue list belongs to another player.", ephemeral=True)
            return False
        return True

    async def reload(self) -> None:
        self.dialogues = await get_player_dialogues(self.owner)
        self.refresh_components()

    def current_lines(self) -> List[str]:
        if self.kind is None:
            return []
        return list(self.dialogues.get(self.kind) or [])

    def build_embed(self) -> discord.Embed:
        if self.kind is None:
            rows = []
            for kind in DIALOGUE_KINDS:
                custom = list(self.dialogues.get(kind) or [])
                label = DIALOGUE_KIND_LABELS[kind]
                if custom:
                    rows.append(f"**{label}:** {len(custom)}/{MAX_PLAYER_DIALOGUE_LINES} custom")
                elif kind == "nightmare":
                    rows.append(f"**{label}:** empty — cinematic only, no global pool")
                else:
                    rows.append(f"**{label}:** empty — uses the global pool")
            return discord.Embed(
                title="Dialogue lists",
                description=(
                    "Your lines play first. If a list is empty, the global pool is used "
                    "(Nightmare has no global pool).\n\n" + "\n".join(rows)
                ),
                colour=discord.Colour.blurple(),
            )
        label = DIALOGUE_KIND_LABELS.get(self.kind, self.kind.title())
        lines = self.current_lines()
        if lines:
            body = "\n".join(f"**{index + 1}.** {line}" for index, line in enumerate(lines))
        elif self.kind == "nightmare":
            body = "Empty. Nightmare has no global fallback — add a line or the quote window is skipped."
        else:
            body = "Empty. The global pool will be used in raids."
        return discord.Embed(
            title=label,
            description=body[:4000],
            colour=discord.Colour.blurple(),
        ).set_footer(text=f"{len(lines)}/{MAX_PLAYER_DIALOGUE_LINES} custom lines")

    def refresh_components(self) -> None:
        self.clear_items()
        if self.kind is None:
            for kind in DIALOGUE_KINDS:
                button = discord.ui.Button(
                    label=DIALOGUE_KIND_LABELS[kind],
                    style=discord.ButtonStyle.primary,
                    custom_id=f"dlg_open_{kind}",
                )
                button.callback = self._make_open_callback(kind)
                self.add_item(button)
            return
        add_btn = discord.ui.Button(label="Add line", style=discord.ButtonStyle.success, custom_id="dlg_add")
        add_btn.callback = self._on_add
        self.add_item(add_btn)
        lines = self.current_lines()
        if lines:
            options = [
                discord.SelectOption(
                    label=f"{index + 1}. {line}"[:100],
                    value=str(index),
                )
                for index, line in enumerate(lines)
            ]
            select = discord.ui.Select(
                placeholder="Remove a line…",
                options=options,
                min_values=1,
                max_values=1,
                custom_id="dlg_remove",
            )
            select.callback = self._on_remove
            self.add_item(select)
        back = discord.ui.Button(label="Back", style=discord.ButtonStyle.secondary, custom_id="dlg_back")
        back.callback = self._on_back
        self.add_item(back)

    def _make_open_callback(self, kind: str):
        async def _open(interaction: discord.Interaction) -> None:
            self.kind = kind
            self.refresh_components()
            await interaction.response.edit_message(embed=self.build_embed(), view=self)
        return _open

    async def _on_add(self, interaction: discord.Interaction) -> None:
        if self.kind is None:
            await interaction.response.defer()
            return
        await interaction.response.send_modal(DialogueAddModal(self, self.kind))

    async def _on_remove(self, interaction: discord.Interaction) -> None:
        if self.kind is None:
            await interaction.response.defer()
            return
        data = interaction.data or {}
        values = data.get("values") if isinstance(data, dict) else None
        raw = (values or ["0"])[0]
        try:
            index = int(raw)
        except (TypeError, ValueError):
            index = 0
        await remove_player_dialogue_line(self.owner, self.kind, index)
        await self.reload()
        await interaction.response.edit_message(embed=self.build_embed(), view=self)

    async def _on_back(self, interaction: discord.Interaction) -> None:
        self.kind = None
        await self.reload()
        await interaction.response.edit_message(embed=self.build_embed(), view=self)


@bot.command(name="dialog", aliases=["dialogue", "dialogs", "dialogues"])
@commands.guild_only()
async def dialog_command(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    dialogues = await get_player_dialogues(ctx.author)
    view = DialogueStudioView(ctx.author, dialogues)
    message = await ctx.send(embed=view.build_embed(), view=view)
    view.message = message


@bot.command(name="pivo")
@commands.guild_only()
async def pivo_command(ctx: commands.Context) -> None:
    """Set a custom fixer portrait used by !fixer and clash thumbnails."""
    if not isinstance(ctx.author, discord.Member):
        return
    attachments = list(ctx.message.attachments)
    if len(attachments) != 1:
        await ctx.send("Attach **exactly one image** to `!pivo`.")
        return
    attachment = attachments[0]
    if attachment.size > PROFILE_IMAGE_MAX_BYTES:
        await ctx.send("That image is too large (max 8 MB).")
        return
    content_type = (attachment.content_type or "").lower()
    suffix = Path(attachment.filename or "").suffix.lower()
    ext_map = {
        "image/png": ".png",
        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/webp": ".webp",
        "image/gif": ".gif",
    }
    ext = ext_map.get(content_type) or suffix
    if ext not in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
        await ctx.send("Send a PNG, JPG, WEBP, or GIF image.")
        return
    PROFILE_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    stem = f"{ctx.guild.id}_{ctx.author.id}"
    for old in PROFILE_IMAGE_DIR.glob(f"{stem}.*"):
        try:
            old.unlink()
        except OSError:
            pass
    dest = PROFILE_IMAGE_DIR / f"{stem}{ext}"
    await attachment.save(dest)
    await ctx.send("Portrait saved. `!fixer` and clash thumbnails will use it.")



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


COMBAT_LOCK_STALE_SECONDS = 6 * 60 * 60


async def acquire_combat_locks(guild_id: int, user_ids: List[int]) -> bool:
    """Cross-process occupancy lock shared via SQLite."""
    unique_ids = list(dict.fromkeys(int(uid) for uid in user_ids))
    if not unique_ids:
        return True
    now = time.time()
    async with database_lock:
        DB.execute(
            "DELETE FROM combat_locks WHERE started_at < ?",
            (now - COMBAT_LOCK_STALE_SECONDS,),
        )
        try:
            for uid in unique_ids:
                DB.execute(
                    "INSERT INTO combat_locks(guild_id, user_id, started_at) VALUES(?,?,?)",
                    (int(guild_id), uid, now),
                )
            DB.commit()
            return True
        except sqlite3.IntegrityError:
            DB.rollback()
            return False


async def release_combat_locks(guild_id: int, user_ids: List[int]) -> None:
    unique_ids = list(dict.fromkeys(int(uid) for uid in user_ids))
    if not unique_ids:
        return
    async with database_lock:
        DB.executemany(
            "DELETE FROM combat_locks WHERE guild_id=? AND user_id=?",
            [(int(guild_id), uid) for uid in unique_ids],
        )
        DB.commit()


async def any_combat_locks_held(guild_id: int, user_ids: List[int]) -> bool:
    unique_ids = list(dict.fromkeys(int(uid) for uid in user_ids))
    if not unique_ids:
        return False
    async with database_lock:
        rows = DB.execute(
            f"SELECT 1 FROM combat_locks WHERE guild_id=? AND user_id IN ({','.join('?' * len(unique_ids))}) LIMIT 1",
            (int(guild_id), *unique_ids),
        ).fetchone()
        return rows is not None


def clear_battle_reservations(challenge: BattleChallenge) -> None:
    pending_battle_users.discard(
        battle_user_key(challenge.guild_id, challenge.challenger_id)
    )
    pending_battle_users.discard(
        battle_user_key(challenge.guild_id, challenge.target_id)
    )


def clear_team_battle_reservations(challenge: "TeamBattleChallenge") -> None:
    for user_id in (
        challenge.challenger_id,
        challenge.ally_id,
        challenge.enemy1_id,
        challenge.enemy2_id,
    ):
        pending_battle_users.discard(battle_user_key(challenge.guild_id, user_id))


def card_art_path(card: CombatCard) -> Path:
    """Resolve card art, allowing .jpg/.png/.webp when the listed extension is missing."""
    primary = CARD_ART_DIRECTORY / card.art_filename
    if primary.exists():
        return primary
    stem = Path(card.art_filename).stem
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        candidate = CARD_ART_DIRECTORY / f"{stem}{ext}"
        if candidate.exists():
            return candidate
    return primary


def build_card_art_embed(
    card: CombatCard,
    *,
    title: str,
    filename_prefix: str,
    colour: discord.Colour,
) -> Tuple[discord.Embed, Optional[discord.File]]:
    """Build one full card-art embed (deck / inspect). Clash UI uses the thumbnail helper."""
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


def build_clash_pages_composite(
    left_card: CombatCard,
    right_card: CombatCard,
    *,
    filename: str,
    thumb_height: int = 160,
) -> Optional[discord.File]:
    """One side-by-side rectangular preview for the Pages embed image."""
    try:
        from PIL import Image
    except ImportError:
        return None

    paths = [card_art_path(left_card), card_art_path(right_card)]
    if not all(path.exists() for path in paths):
        return None

    thumbs: List[Image.Image] = []
    for path in paths:
        image = Image.open(path).convert("RGBA")
        ratio = thumb_height / max(1, image.height)
        size = (max(1, int(image.width * ratio)), thumb_height)
        thumbs.append(image.resize(size, Image.Resampling.LANCZOS))

    gap = 12
    width = thumbs[0].width + thumbs[1].width + gap
    canvas = Image.new("RGBA", (width, thumb_height), (47, 49, 54, 255))
    canvas.paste(thumbs[0], (0, 0), thumbs[0])
    canvas.paste(thumbs[1], (thumbs[0].width + gap, 0), thumbs[1])

    buffer = io.BytesIO()
    canvas.convert("RGB").save(buffer, format="JPEG", quality=85)
    buffer.seek(0)
    return discord.File(buffer, filename=filename)


def build_clash_page_art_embed(
    card: CombatCard,
    *,
    filename_prefix: str,
    colour: discord.Colour,
) -> Tuple[discord.Embed, Optional[discord.File]]:
    """Follow-up rectangular card art when a Pages composite cannot be built."""
    embed = discord.Embed(title=card.name, colour=colour)
    art = card_art_path(card)
    if not art.exists():
        return embed, None
    safe_prefix = re.sub(r"[^a-zA-Z0-9_-]", "_", filename_prefix)
    attachment_name = f"{safe_prefix}_{art.name}"
    file = discord.File(art, filename=attachment_name)
    embed.set_image(url=f"attachment://{attachment_name}")
    return embed, file


def card_clash_status_line(card: CombatCard, fighter: FighterState) -> str:
    tags = []
    if card_has_tag(card, "offence"):
        tags.append("Offence")
    if card_has_tag(card, "defence"):
        tags.append("Defence")
    if card_has_tag(card, "slash"):
        tags.append("Slash")
    if card_has_tag(card, "pierce"):
        tags.append("Pierce")
    if card_has_tag(card, "ranged"):
        tags.append("Ranged")
    if card_has_tag(card, "power_lock"):
        tags.append("Power Null")
    if card_has_tag(card, "pure_evade"):
        tags.append("Pure Evade")
    tag_text = ", ".join(tags) if tags else card_build_label(card)
    return f"Power **{card.clash_bonus:+d}** | {tag_text}"


def build_clash_card_thumbnail_embed(
    card: CombatCard,
    fighter: FighterState,
    roll: int,
    *,
    filename_prefix: str,
    colour: discord.Colour,
) -> Tuple[discord.Embed, Optional[discord.File]]:
    """Compact clash card: name, roll, cost, tags, small thumbnail art (not full-bleed)."""
    embed = discord.Embed(
        title=card.name,
        description=truncate_embed_text(
            f"**{fighter.member.display_name}**\n"
            f"Roll **{roll}** | Cost {card.cost}\n"
            f"{card_clash_status_line(card, fighter)}\n"
            f"**{card.passive_name}**",
            1024,
        ),
        colour=colour,
    )
    art = card_art_path(card)
    if not art.exists():
        return embed, None
    safe_prefix = re.sub(r"[^a-zA-Z0-9_-]", "_", filename_prefix)
    attachment_name = f"{safe_prefix}_{art.name}"
    file = discord.File(art, filename=attachment_name)
    embed.set_thumbnail(url=f"attachment://{attachment_name}")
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
        anchored = int(fighter.anchored_fragile) if int(fighter.anchored_fragile_actions) > 0 else 0
        consumed = fighter.burn + fighter.bleed + max(0, fighter.fragile - anchored) + fighter.fairy
        if consumed <= 0:
            return 0
        fighter.burn = 0
        fighter.bleed = 0
        fighter.fragile = anchored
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
                restore_light(fighter, light_triggers)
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
        restore_light(fighter, 1)
        notes.append(f"🔄 **Switcheroo discarded:** drew {drawn} page(s) and restored {fighter.light - before} Light.")
    elif card_id == "life_insurance":
        heal_fighter(fighter, max(1, math.ceil(fighter.max_hp * 0.05)), notes, "Life Insurance payout", from_card=True)
        before = fighter.light
        restore_light(fighter, 2)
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
    tags: Set[str] = set()
    for name in equipped_trait_names(fighter.player):
        tags.update(mapping.get(name, set()))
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
    if has_trait(fighter, "Thumb Ammunition Clerk"):
        bonus += 1
    elif has_trait(fighter, "Capo Ammunition Doctrine"):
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
        notes.append(f"🔫 **{fighter.member.display_name} — {source}:** loaded {add_f} Fragile round(s) and {add_b} Burn round(s) — **{magazine_rounds(fighter)}/{MAX_BULLET_ROUNDS}** magazine ammo.")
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
            f"💃💥 **{fighter.member.display_name} — DANCING MAGAZINE DETONATED:** all **{banked_used}** stored round(s) fired at once on THIS page "
            f"(+{clash_boost} clash / +{round(damage_boost*100)}% page damage; banked bullet statuses resolve at 1.5x)."
        )
    if spent_f + spent_b:
        notes.append(f"💥 **{fighter.member.display_name} — {source}:** spent {spent_f + spent_b} round(s) ({spent_f} Fragile / {spent_b} Burn).")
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
        or any(has_trait(fighter, name) for name in {"WARP Battery Technician", "Cane Contract Engineer", "Triple-R Veteran", "R Corp Tactical Relay"})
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
    if has_trait(fighter, "Triple-R Veteran"):
        cap = max(cap, CHARGE_MAX_TRIPLE_R)
    return cap


def gain_charge(fighter: FighterState, amount: int, notes: List[str], source: str) -> int:
    if amount <= 0:
        return 0
    bonus = 1 if has_trait(fighter, "WARP Battery Technician") else 0
    if "lightning_bottle" in fighter.ego_gifts:
        bonus += 1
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
    if has_trait(fighter, "Cane Contract Engineer"):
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
    force_kaysey_succeed = (
        str(getattr(fighter, "raid_boss_key", "") or "") == "distorted_kaysey"
        and (
            bool(getattr(fighter, "kaysey_will_succeed_pending", False))
            or bool(getattr(fighter, "kaysey_phase_three_pending", False))
        )
    )
    if (not force_kaysey_succeed) and begin_frozen_action(fighter, SYSTEM_LOCKED_CARD.card_id):
        fighter.frozen_action_pending = True
        return SYSTEM_LOCKED_CARD
    if luvria_build_active(fighter):
        luvrias_nullify_debuffs(fighter, [])
    if (not force_kaysey_succeed) and fighter.dice_locked_turns > 0:
        # A true skipped action: no page leaves the hand and no Light is spent. The lock
        # is consumed when the virtual action resolves, keeping normal clash timing intact.
        fighter.actions_taken += 1
        fighter.previous_card_id = fighter.last_card_id
        fighter.last_card_id = SYSTEM_LOCKED_CARD.card_id
        fighter.distinct_card_chain = 0
        return SYSTEM_LOCKED_CARD
    prepare_character_special_pages(fighter, opponent)
    restore_light(fighter, fighter.light_regen)
    update_grey_mediocracy_state(fighter)
    draw_until_hand(fighter)
    if force_kaysey_succeed and "kaysey_i_will_succeed" not in fighter.hand:
        fighter.hand.insert(0, "kaysey_i_will_succeed")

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
        and not (card_id == "exploit_the_opening" and int(getattr(opponent, "fragile", 0) or 0) < 5)
        and fighter.card_cooldowns.get(card_id, 0) <= 0
        and not (card_id in {"castigation", "decapitation"} and not fighter.blade_unlocked)
        and charge_page_legal(fighter, CARDS_BY_ID[card_id])
    ]

    # No legal page: use a virtual recovery action, never an unrelated deck page.
    # Distorted Kaysey's I Will Succeed is forced even through freeze/lock/cooldown.
    if force_kaysey_succeed:
        if "kaysey_i_will_succeed" not in fighter.hand:
            fighter.hand.insert(0, "kaysey_i_will_succeed")
        affordable = ["kaysey_i_will_succeed"]
    if not affordable:
        before = fighter.light
        restore_light(fighter, 2)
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
    elif "exploit_the_opening" in affordable and int(getattr(opponent, "fragile", 0) or 0) >= 5:
        affordable = ["exploit_the_opening"]

    # If at least one different page is playable, do not immediately repeat the same
    # page. This is the hard guard against Paid in Advance / cheap-cycle spam. A repeat
    # remains legal when it is literally the only affordable option.
    non_repeats = [cid for cid in affordable if cid != fighter.last_card_id]
    if non_repeats:
        affordable = non_repeats

    health_ratio = fighter.hp / max(1, fighter.max_hp)
    opponent_ratio = opponent.hp / max(1, opponent.max_hp)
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
            if has_trait(fighter, "Liu Hothead") or "liu" in fighter.weapon.weapon_id or "liu" in fighter.outfit.outfit_id:
                score += 3.0
            if opponent.burn > 0:
                score += min(2.0, opponent.burn * 0.12)
        if card_has_tag(card, "bleed"):
            if fighter.weapon.weapon_id in {"hook_office_shiv", "stray_dog_gauntlets", "jikan_rusted_chain", "dong_hwan_cleaver", "sayo_katana"} or fighter.outfit.outfit_id in {"jikan_chain_coat", "dong_hwan_coat", "sayo_kurokumo_robe"}:
                score += 2.8
            if opponent.bleed > 0:
                score += min(2.2, opponent.bleed * 0.14)
        if card_has_tag(card, "discard") and (
            has_trait(fighter, "Thumb Bookkeeper")
            or fighter.weapon.weapon_id in {"molar_scrap_cleaver", "hanafuda_loaded_deck", "kalo_sottocapo_rifle", "irina_policy_case", "mikazuki_battleship"}
            or fighter.outfit.outfit_id in {"molar_office_jacket", "hanafuda_gambler_suit", "kalo_sottocapo_coat", "irina_executive_suit", "wokou_sonae_admiral"}
        ):
            score += 3.0
        if card_has_tag(card, "ranged") and fighter.weapon.weapon_id in {"kalo_sottocapo_rifle", "mikazuki_battleship"}:
            score += 2.7
        if card_has_tag(card, "evade") and (
            any(has_trait(fighter, n) for n in {"WARP Frequent Flyer", "Shi Association Overtime", "The Purple Tear"})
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
        if card.card_id == "ekstaz_von":
            score += 36.0 if int(getattr(opponent, "anchored_fragile_actions", 0) or 0) <= 0 else -8.0
        if card.card_id == "exploit_the_opening":
            score += 400.0 if int(getattr(opponent, "fragile", 0) or 0) >= 5 else -400.0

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
    bonus = 0
    if has_trait(fighter, "Strongest Grade 1"):
        bonus += 2
    elif has_trait(fighter, "Colour Candidate"):
        bonus += 1
    if has_trait(fighter, "Grade 9 Fixer on Probation"):
        if card.rank in {"E", "D"}:
            bonus += 2
        elif card.rank == "C":
            bonus += 1
    if has_trait(fighter, "The Red Mist") and card_has_tag(card, "offence"):
        bonus += 1
    if has_trait(fighter, "The Red Gaze") and opponent.hp > fighter.hp:
        bonus += 1
    if has_trait(fighter, "Seven Association Gossip") and fighter.actions_taken == 1:
        bonus += 3
    if has_trait(fighter, "Index Messenger") and fighter.actions_taken % 3 == 0:
        bonus += 2
    if has_trait(fighter, "Combat Relay") and fighter.actions_taken > 0 and fighter.actions_taken % 3 == 0 and fighter.distinct_card_chain >= 1:
        bonus += 1
    if has_trait(fighter, "Blue Reverberation"):
        bonus += min(2, fighter.distinct_card_chain // 2)
    if (
        has_trait(fighter, "Library Guest")
        and opponent.previous_card_id is not None
        and opponent.last_card_id == opponent.previous_card_id
    ):
        bonus += 2
    if has_trait(fighter, "The Perfect Prescript") and fighter.actions_taken == fighter.prescript_clash:
        bonus += 6
    if card_has_tag(card, "block") or card_has_tag(card, "evade"):
        bonus += fighter.endurance
    if card_has_tag(card, "slash") and fighter.next_slash_clash_bonus:
        bonus += fighter.next_slash_clash_bonus
    bonus += fighter.next_clash_bonus + fighter.temporary_clash_bonus
    bonus += int(fighter.rogue_clash_bonus) + int(fighter.card_mastery.get(card.card_id, 0))
    bonus += int(getattr(fighter, "implant_clash_bonus", 0) or 0)
    if fighter.grey_mediocracy:
        bonus += (1 if fighter.grey_shin else 0) + fighter.grey_mang_rings
    return bonus


def trait_dodge_bonus(fighter: FighterState, card: CombatCard, guild_id: int) -> float:
    bonus = 0.0
    if has_trait(fighter, "Selective Cowardice") and fighter.hp <= fighter.max_hp * 0.35:
        bonus += 0.10
    if has_trait(fighter, "Night Owl") and (fighter.actions_taken >= 8 or curfew_state_for(guild_id).phase == "active"):
        bonus += 0.05
    if has_trait(fighter, "WARP Frequent Flyer"):
        bonus += 0.07
    if has_trait(fighter, "Shi Association Overtime") and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 0.10
    if has_trait(fighter, "The Purple Tear") and card_has_tag(card, "evade"):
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
    bonus = 0.0
    if has_trait(fighter, "Backstreet Philosopher") and fighter.hp >= fighter.max_hp * 0.75:
        bonus += 0.05
    if has_trait(fighter, "Zwei Formation Caller"):
        bonus += 0.05
    if has_trait(fighter, "Zwei Doorstop") and card_has_tag(card, "block"):
        bonus += 0.08
    if has_trait(fighter, "E.G.O. Tourist") and fighter.hp <= fighter.max_hp * 0.50:
        bonus += 0.08
    if has_trait(fighter, "The Purple Tear") and card_has_tag(card, "block"):
        bonus += 0.08
    if has_trait(fighter, "Black Forest Omen") and fighter.actions_taken % 4 == 0:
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


def restore_light(
    fighter: FighterState,
    amount: int,
    notes: Optional[List[str]] = None,
    source: str = "Light",
) -> int:
    """Grant Light through the shared Chill-taxed gain path."""
    return grant_chill_light(fighter, amount, notes, source)


def raid_boss_dot_multiplier(fighter: FighterState) -> float:
    return 3.0 if fighter.raid_boss_key else 1.0


def complete_frozen_action(
    fighter: FighterState,
    notes: Optional[List[str]] = None,
) -> bool:
    if not fighter.frozen_action_pending:
        return False
    fighter.frozen_action_pending = False
    return finish_frozen_action(fighter, notes)


def protection_stack_dr_rate(fighter: FighterState) -> float:
    outfit_id = fighter.outfit.outfit_id
    if outfit_id == "udjat_desert_mantle":
        return 0.10
    if outfit_id == "zwei_patrol_coat":
        return 0.09
    return 0.08


def protection_damage_reduction(fighter: FighterState) -> float:
    stacks = max(0, int(fighter.protection))
    if stacks <= 0:
        return 0.0
    return min(0.30, protection_stack_dr_rate(fighter) * stacks)


def combat_block_percent(
    defender: FighterState,
    defending_card: CombatCard,
    attacker: FighterState,
) -> float:
    """Page + gear Block only. Protection is a separate DR after Block."""
    block = min(
        0.80,
        defending_card.block_percent
        + trait_block_bonus(defender, defending_card)
        + outfit_block_bonus(defender, attacker)
        + defender.next_block_bonus
        + defender.temporary_block_bonus,
    )
    if agna_build_active(defender):
        block = agna_convert_block_to_true_armour(defender, block)
    return block


def apply_incoming_hit_mitigation(
    defender: FighterState,
    block: float,
    *,
    fragile_stacks: int = 0,
    mutate: bool = True,
) -> Tuple[float, float]:
    """Cut Block with Fragile, then return Protection DR. Consumes one Protection stack."""
    if fragile_stacks > 0:
        block = max(0.0, block - 0.10 * fragile_stacks)
    prot_dr = protection_damage_reduction(defender)
    if mutate and defender.protection > 0:
        defender.protection -= 1
    return block, prot_dr


def mitigated_direct_damage(raw: int, block: float, prot_dr: float = 0.0) -> int:
    return max(1, round(raw * (1.0 - block) * (1.0 - prot_dr)))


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
    if has_trait(fighter, "Triple-R Veteran") and fighter.charge >= 11:
        bonus += 1
    if has_trait(fighter, "WARP Battery Technician") and card_has_tag(card, "charge_spend") and fighter.charge >= 8:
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
    multiplier = 1.0

    if has_trait(fighter, "Polite Menace") and not fighter.first_hit_done:
        multiplier *= 1.08
    elif (
        has_trait(fighter, "Polite Menace")
        and fighter.first_hit_done
        and fighter.previous_card_id is not None
        and card.card_id != fighter.previous_card_id
    ):
        multiplier *= 1.03
    if has_trait(fighter, "Professional Hater") and opponent.hp >= opponent.max_hp * 0.75:
        multiplier *= 1.08
    if has_trait(fighter, "Disaster Magnet") and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.10
    if has_trait(fighter, "The Red Mist"):
        if fighter.hp <= fighter.max_hp * 0.50:
            multiplier *= 1.20
        if fighter.hp <= fighter.max_hp * 0.20:
            multiplier *= 1.15
    if has_trait(fighter, "The Red Gaze") and opponent.hp > fighter.hp:
        multiplier *= 1.15
    if has_trait(fighter, "Shi Association Overtime") and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.15
    if has_trait(fighter, "Night Owl") and (curfew_state_for(guild_id).phase == "active" or fighter.actions_taken >= 8):
        multiplier *= 1.10
    if has_trait(fighter, "E.G.O. Tourist") and fighter.hp <= fighter.max_hp * 0.50:
        multiplier *= 1.10
    if has_trait(fighter, "The Black Silence"):
        multiplier *= 1.0 + (0.05 * min(5, fighter.distinct_card_chain))
    if has_trait(fighter, "Index Messenger") and fighter.actions_taken % 3 == 0:
        multiplier *= 1.10
    if (
        has_trait(fighter, "Index Messenger")
        and fighter.previous_card_id is not None
        and card.card_id != fighter.previous_card_id
    ):
        multiplier *= 1.05
    if has_trait(fighter, "Seven Association Gossip") and opponent.fragile > 0 and (
        card_has_tag(card, "fragile") or card_has_tag(card, "control") or card_has_tag(card, "pierce")
    ):
        multiplier *= 1.08
    if has_trait(fighter, "Thumb Ammunition Clerk") and card_has_tag(card, "ranged") and (
        getattr(fighter, "ammo_fragile", 0) + getattr(fighter, "ammo_burn", 0) > 0
    ):
        multiplier *= 1.05
    if has_trait(fighter, "Black Forest Omen") and fighter.actions_taken % 4 == 0:
        multiplier *= 1.20
    if (
        has_trait(fighter, "Angelica's Echo")
        and fighter.actions_taken % 3 == 0
        and fighter.distinct_card_chain >= 2
    ):
        multiplier *= 1.30
    if has_trait(fighter, "The Perfect Prescript") and fighter.actions_taken == fighter.prescript_clash:
        multiplier *= 1.30
    if has_trait(fighter, "The Purple Tear") and card_has_tag(card, "offence"):
        multiplier *= 1.12
    if has_trait(fighter, "Grade 9 Fixer on Probation") and card.rank in {"E", "D"}:
        multiplier *= 1.08
    if has_trait(fighter, "Combat Relay") and fighter.actions_taken > 0 and fighter.actions_taken % 3 == 0 and fighter.distinct_card_chain >= 1:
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
    elif wid == JACK_WEAPON_ID:
        multiplier *= 1.0 + min(0.30, 0.10 * (max(0, int(opponent.fragile)) // 3))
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

    if has_trait(fighter, "Emotional Support Weapon"):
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
    if has_trait(fighter, "Triple-R Veteran") and fighter.charge >= 20:
        multiplier *= 1.12
    if has_trait(fighter, "R Corp Tactical Relay") and fighter.charge >= 11:
        multiplier *= 1.08
    if fighter.weapon.weapon_id in R_CORP_WEAPON_IDS and fighter.charge >= 30:
        multiplier *= 1.10
    mastery_steps = legendary_gear_rank_steps(fighter, fighter.weapon.rank, fighter.weapon.rarity)
    if mastery_steps:
        multiplier *= 1.0 + 0.04 * mastery_steps
    return multiplier


def trait_incoming_multiplier(fighter: FighterState) -> float:
    multiplier = 1.0
    if has_trait(fighter, "Claw's Spare Syringe"):
        multiplier *= 0.93
    if has_trait(fighter, "Built Different (Incorrectly)"):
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
    if has_trait(fighter, "Triple-R Veteran") and fighter.charge >= 20:
        multiplier *= 0.94
    if fighter.nikolai_finishing_touch_mark:
        multiplier *= 1.25
    return multiplier


def healing_multiplier(fighter: FighterState) -> float:
    multiplier = 1.0
    if has_trait(fighter, "K Corp Warranty"):
        multiplier *= 1.35
    if has_trait(fighter, "Aggressively Helpful"):
        multiplier *= 1.15
    if has_trait(fighter, "Weaponized Optimism"):
        multiplier *= 1.20
    if has_trait(fighter, "Field Medic with Poor Boundaries"):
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
    if has_trait(fighter, "Zwei Doorstop"):
        multiplier *= 1.20
    if fighter.outfit.outfit_id == "workshop_plated_coat":
        multiplier *= 1.20
    if "crown_of_thorns" in fighter.ego_gifts:
        multiplier *= 1.20
    return multiplier


def burn_inflict_bonus(fighter: FighterState) -> int:
    bonus = 0
    if has_trait(fighter, "Liu Hothead"):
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


def burn_received_multiplier(fighter: FighterState, *, apply_raid_global: bool = True) -> float:
    if granhier_full_build(fighter):
        return 0.0
    if fighter.raid_boss_key and not apply_raid_global:
        return 1.0
    # Raid bosses receive the globally reduced DoT coefficient. Their giant HP pools
    # should not make Burn a mandatory raid-delete button.
    multiplier = RAID_BOSS_DOT_DAMAGE_MULTIPLIER if apply_raid_global and fighter.raid_boss_key else 1.0
    if fighter.outfit.outfit_id in {GRANHIER_OUTFIT_ID, REXINIU_OUTFIT_ID}:
        multiplier *= 0.50
    if fighter.outfit.outfit_id == "liu_combat_uniform":
        multiplier *= 0.70
    if fighter.outfit.outfit_id == "dawn_office_uniform":
        multiplier *= 0.85
    if fighter.outfit.outfit_id == "philip_ego_garb":
        multiplier *= 0.75
    if has_trait(fighter, "L Corp Survivor"):
        multiplier *= 0.75
    return multiplier


def bleed_received_multiplier(fighter: FighterState, *, apply_raid_global: bool = True) -> float:
    # Player Rita keeps her 75% Bleed resistance. Raid Rita instead uses the common
    # raid-boss DoT coefficient so the doubled raid HP is the durability gate rather
    # than stacking two unrelated resistance systems.
    if fighter.raid_boss_key and not apply_raid_global:
        return 1.0
    if rita_full_build(fighter) and not fighter.raid_boss_key:
        return 0.25
    if rita_full_build(fighter) and apply_raid_global:
        return RAID_BOSS_DOT_DAMAGE_MULTIPLIER if fighter.raid_boss_key else 0.25
    multiplier = RAID_BOSS_DOT_DAMAGE_MULTIPLIER if apply_raid_global and fighter.raid_boss_key else 1.0
    if rita_build_active(fighter) and not fighter.raid_boss_key:
        multiplier *= 0.50
    if fighter.outfit.outfit_id == "stray_dog_leathers":
        multiplier *= 0.80
    if fighter.outfit.outfit_id == "jikan_chain_coat":
        multiplier *= 0.65
    if fighter.weapon.weapon_id == "jikan_rusted_chain":
        multiplier *= 0.65
    if has_trait(fighter, "L Corp Survivor"):
        multiplier *= 0.75
    return multiplier


def recoil_multiplier(fighter: FighterState) -> float:
    return 0.50 if has_trait(fighter, "Licensed Floor Inspector") else 1.0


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
    if has_trait(fighter, "Deadpan Gremlin"):
        chance += 0.04
    if has_trait(fighter, "Colour Candidate"):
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
        if has_trait(fighter, "Unreasonable Loyalty"):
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
    bonus_per_card = 0.0
    if has_trait(fighter, "Thumb Bookkeeper"):
        bonus_per_card += 0.08
        before_bucket = (fighter.discards_this_battle - count) // 3
        after_bucket = fighter.discards_this_battle // 3
        triggers = max(0, after_bucket - before_bucket)
        if triggers:
            before = fighter.light
            restore_light(fighter, triggers)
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
            restore_light(fighter, light_triggers)
            notes.append(
                f"🎴 **Stacked Odds:** restored {fighter.light - before} Light after three discards."
            )
    if fighter.weapon.weapon_id == "irina_policy_case":
        bonus_per_card += 0.10
        fighter.irina_discard_counter += count
        triggers, fighter.irina_discard_counter = divmod(fighter.irina_discard_counter, 2)
        if triggers:
            before = fighter.light
            restore_light(fighter, triggers)
            notes.append(f"💼 **Premium Settlement:** restored {fighter.light - before} Light.")
    if fighter.weapon.weapon_id == "mikazuki_battleship":
        fighter.next_ranged_damage_bonus = min(0.30, fighter.next_ranged_damage_bonus + 0.06 * count)
        fighter.mikazuki_discard_counter += count
        triggers, fighter.mikazuki_discard_counter = divmod(fighter.mikazuki_discard_counter, 2)
        if triggers:
            before = fighter.light
            restore_light(fighter, triggers)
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
        restore_light(fighter, 1)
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
        restore_light(fighter, 2)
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
        has_trait(fighter, "Main Character Delusion")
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
        has_trait(fighter, "The Head's Typo")
        and not fighter.head_negation_used
    ):
        fighter.head_negation_used = True
        notes.append(
            f"🜲 {fighter.member.display_name}'s **Administrative Error** erased {source}."
        )
        return 0

    if direct and not self_inflicted:
        if not fighter.first_damage_taken:
            if has_trait(fighter, "Built Different (Incorrectly)"):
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

    if (
        proposed <= 0
        and fighter.raid_boss_key == "distorted_kaysey"
        and fighter.raid_phase == 2
        and not fighter.kaysey_will_succeed_used
    ):
        chance = 1.0 if fighter.raid_hard_mode else RAID_KAYSEY_PHASE_THREE_CHANCE
        if random.random() < chance:
            fighter.kaysey_will_succeed_used = True
            fighter.kaysey_will_succeed_pending = True
            fighter.kaysey_phase_three_pending = True
            saved_hp = max(1, math.ceil(fighter.max_hp * 0.05))
            actual = max(0, fighter.hp - saved_hp)
            fighter.hp = saved_hp
            notes.append(
                "🕰️ **I Will Succeed!:** Desperate Kaysey refused the ending at "
                f"**{saved_hp:,} HP** and will force the page next action."
            )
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

    if (
        proposed <= 0
        and kaysey_build_active(fighter)
        and fighter.kaysey_desperate
        and not fighter.kaysey_will_succeed_used
        and fighter.raid_boss_key != "distorted_kaysey"
    ):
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
        and has_trait(fighter, "R Corp Spare")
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
        and has_trait(fighter, "Washed-Up Grade 9 Fixer")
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
    if from_card and has_trait(fighter, "Golden Retriever with a Knife"):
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
    if has_trait(target, "The Head's Typo") and not target.head_negation_used:
        target.head_negation_used = True
        notes.append("🜲 **Administrative Error** erased the negative status.")
        return True
    if has_trait(target, "Prescript-Proof") and status_name == "fragile" and not target.status_guard_used:
        target.status_guard_used = True
        target.next_block_bonus += 0.15
        target.next_clash_bonus = min(4, target.next_clash_bonus + 1)
        notes.append("📜 **Interpretive Compliance:** Fragile was ignored; +15% Block and +1 clash next clash.")
        return True
    if (
        any(has_trait(target, name) for name in ("Suspiciously Calm", "Arbiter's Paperwork", "Distortion in Denial"))
        or target.outfit.outfit_id in {"arbiter_attire", ZENA_OUTFIT_ID}
    ) and not target.status_guard_used:
        target.status_guard_used = True
        if has_trait(target, "Distortion in Denial"):
            target.next_damage_bonus += 0.15
            notes.append("🫥 **Not Happening:** status negated; next attack gains 15% damage.")
        elif has_trait(target, "Arbiter's Paperwork"):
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



FRAGILE_STACK_CAP = 6
FAIRY_STACK_CAP = 12


def status_stack_cap(target: FighterState, status_name: str) -> int:
    """Return the stack cap for this fighter. Raid bosses get 2× except Chill."""
    name = str(status_name).strip().lower()
    if name == "chill":
        return CHILL_STACK_CAP
    if name == "fragile":
        base = FRAGILE_STACK_CAP
    elif name == "fairy":
        base = FAIRY_STACK_CAP
    else:
        base = MAX_STATUS_STACKS
    if target.raid_boss_key:
        return base * max(1, int(RAID_BOSS_STATUS_CAP_MULTIPLIER))
    return base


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
            restore_light(target, light_gain)
        notes.append(f"🜄 **Status Nullification:** {target.member.display_name} converted {converted} {status_name.title()} stack(s) into Concepts/Shield ({target.devoured_statuses}/40 Concepts)." + (f" Restored {target.light-before} Light." if target.light > before else ""))
        return 0
    if should_negate_status(target, status_name, notes):
        return 0

    if (
        has_trait(source, "Terminal Curiosity")
        and not source.terminal_curiosity_used
    ):
        source.terminal_curiosity_used = True
        amount += 1
        notes.append(f"🧪 **{source.member.display_name} — Experimental Method:** applied 1 extra status stack.")

    raid_boss_target = bool(target.raid_boss_key)

    if status_name == "burn":
        amount += burn_inflict_bonus(source)
        if raid_boss_target:
            amount = max(1, math.ceil(amount * RAID_BOSS_STATUS_STACK_MULTIPLIER))
        target.burn = min(status_stack_cap(target, "burn"), target.burn + amount)
        target.burn_tick_multiplier = max(
            target.burn_tick_multiplier,
            burn_source_multiplier(source),
        )
        remember_dot_applier(target, source, "burn", amount)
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
        new_bleed = min(status_stack_cap(target, "bleed"), target.bleed + amount)
        target.bleed = max(target.bleed, new_bleed)
        target.bleed_tick_multiplier = max(target.bleed_tick_multiplier, 1.0)
        remember_dot_applier(target, source, "bleed", amount)
    elif status_name == "fragile":
        if raid_boss_target:
            amount = max(1, math.ceil(amount * RAID_BOSS_STATUS_STACK_MULTIPLIER))
        target.fragile = min(status_stack_cap(target, "fragile"), target.fragile + amount)
    elif status_name == "chill":
        before_chill = max(0, int(target.chill))
        amount = apply_chill_status(
            source,
            target,
            amount,
            raid_stack_multiplier=(
                RAID_BOSS_STATUS_STACK_MULTIPLIER if raid_boss_target else 1.0
            ),
        )
    else:
        return 0

    if has_trait(target, "Socially Armoured"):
        reduced = 1
        if status_name == "burn":
            target.burn = max(0, target.burn - reduced)
        elif status_name == "bleed":
            target.bleed = max(0, target.bleed - reduced)
        elif status_name == "fragile":
            target.fragile = max(0, target.fragile - reduced)
        elif status_name == "chill":
            reduce_chill(target, reduced)
            if before_chill < CHILL_STACK_CAP and target.chill < CHILL_STACK_CAP:
                target.frozen_actions_queued = max(0, int(target.frozen_actions_queued) - 1)
        amount = max(0, amount - reduced)
        notes.append(f"🧱 **Thick Skin:** {target.member.display_name} reduced the status by 1 stack.")

    if amount > 0:
        notes.append(f"{label} inflicted **{amount} {status_name.title()}** on {target.member.display_name}.")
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
        if spent >= 4 and has_trait(fighter, "Capo Ammunition Doctrine"):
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
            notes.append(f"👊💥 **{fighter.member.display_name} — Discipline — Loaded Knuckles:** {consumed} consumed round(s) gave +{clash_up} clash and +{round(damage_up*100)}% signature damage before payload resolution.")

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
        restore_light(fighter, 3)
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
        restore_light(fighter, 2)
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
        restore_light(fighter, 5)
        notes.append(f"🎼 **Maestro — Crescendo:** 30 Elegance collapsed into 30 Desperation. Every base page became its Desperate form for the 30→0 sequence; +20% True Evade awakened; restored {fighter.light-before} Light.")
    elif card.card_id == "kaysey_i_will_succeed":
        fighter.kaysey_will_succeed_pending = False
        fighter.desperation = max(fighter.desperation, 12)
        fighter.next_damage_bonus += 0.15
        if (
            fighter.raid_boss_key == "distorted_kaysey"
            and getattr(fighter, "kaysey_phase_three_pending", False)
        ):
            notes.append(apply_kaysey_phase_three(fighter))
        else:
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
            notes.append(f"🦏 **{fighter.member.display_name} — Rhino Mark:** spent 1 Mark for +4 clash/+60% damage and primed +10% follow-up; {fighter.rhino_marks} remain.")
            if fighter.rhino_marks == 0:
                fighter.ballistic_rounds = min(1, fighter.ballistic_rounds + 1)
                notes.append(f"🟡 **{fighter.member.display_name} — Enhanced Ballistic Round loaded:** the next Dragging Force becomes a true burst execution.")
                if not fighter.rexiniu_shin:
                    fighter.rexiniu_shin = True
                    notes.append(f"✨ **{fighter.member.display_name} — Shin awakened:** defensive reinforcement is active for the rest of battle.")
                if not fighter.rexiniu_mang:
                    fighter.rexiniu_mang = True
                    notes.append(f"⭕ **{fighter.member.display_name} — Mang awakened:** critical/ranged reinforcement is active for the rest of battle.")
        elif fighter.ballistic_rounds > 0:
            fighter.ballistic_rounds -= 1
            effective = replace(effective, clash_bonus=effective.clash_bonus + 12, damage_multiplier=effective.damage_multiplier + 1.80, tags=tuple(dict.fromkeys((*effective.tags, "heavy_roll", "no_dodge", "ballistic_burst"))))
            notes.append(f"💣 **{fighter.member.display_name} — Enhanced Ballistic Dragging Force:** +12 clash/+180% damage, Heavy Roll and anti-Dodge; the Ballistic Round is consumed.")
        consumed = fighter.last_spent_fragile_rounds + fighter.last_spent_burn_rounds
        clash_up, damage_up = thumb_signature_ammo_bonus(card.card_id, consumed)
        if consumed > 0:
            effective = replace(effective, clash_bonus=effective.clash_bonus + clash_up, damage_multiplier=effective.damage_multiplier + damage_up)
            notes.append(f"🦏💥 **{fighter.member.display_name} — Dragging Force — Ammunition Drive:** {consumed} consumed round(s), including the full Dance bank, added +{clash_up} clash and +{round(damage_up*100)}% damage.")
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
        restore_light(fighter, 1)
        notes.append(
            f"💃 **{fighter.member.display_name} — Come, Let's Dance!:** consumed {consumed_f+consumed_b} magazine round(s), then doubled them into "
            f"**{stored_f+stored_b} Dancing rounds** ({stored_f} Fragile/{stored_b} Burn). "
            f"Stored reserve is now **{banked_dance_rounds(fighter)}** and can stack until the next ammo-consuming attack. "
            f"Drew {drawn} and restored {fighter.light-before} Light."
        )

    if fighter.outfit.outfit_id == BARAL_OUTFIT_ID and card.card_id in {"baral_serum_k", "baral_serum_r", "baral_serum_w"}:
        before = fighter.light
        restore_light(fighter, 1)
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
        restore_light(fighter, 4)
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
        restore_light(fighter, 2)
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
        restore_light(fighter, 3)
        drawn = draw_cards(fighter, 2)
        notes.append(f"🌅 **Hopefull Tomorrow:** restored {fighter.light-before} Light and drew {drawn} page(s).")
        apply_status(fighter, fighter, "burn", 2, notes, "🌅 Hopefull Tomorrow")
        apply_status(fighter, fighter, "bleed", 2, notes, "🌅 Hopefull Tomorrow")
        apply_status(fighter, fighter, "fragile", 1, notes, "🌅 Hopefull Tomorrow")
        apply_fairy_status(fighter, fighter, 2, notes, "🌅 **Hopefull Tomorrow:**")
    if fighter.outfit.outfit_id == BLACK_SILENCE_OUTFIT_ID and fighter.previous_card_id and fighter.previous_card_id != fighter.last_card_id:
        if fighter.distinct_card_chain > 0 and fighter.distinct_card_chain % 4 == 0:
            before = fighter.light
            restore_light(fighter, 1)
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
            restore_light(fighter, 1)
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
            restore_light(fighter, 1)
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
        restore_light(fighter, 4)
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
        restore_light(fighter, 4)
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
        restore_light(fighter, 2)
        drawn = draw_cards(fighter, 1)
        notes.append(f"📜 **Will of the City:** restored {fighter.light-before} Light and drew {drawn} page.")
    elif card.card_id == "sword_of_volition":
        remaining = fighter.light
        effective = replace(effective, clash_bonus=effective.clash_bonus + remaining, damage_multiplier=effective.damage_multiplier + 0.08 * remaining)
    elif card.card_id == "degraded_fairy":
        before = fighter.light
        restore_light(fighter, 1)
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
        restore_light(fighter, 2)
        notes.append(f"🟣 **Strike Down:** restored {fighter.light-before} Light.")
    elif card.card_id == "brace_up":
        if fighter.hand:
            discarded_id = random.choice(fighter.hand)
            discard_card_ids(fighter, [discarded_id], notes)
        drawn = draw_cards(fighter, 2)
        notes.append(f"☯️ **Brace Up:** recycled the hand and drew {drawn} page(s).")
    elif card.card_id == "forward_march":
        before = fighter.light
        restore_light(fighter, 1)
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
            restore_light(fighter, 2)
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
        restore_light(fighter, 3)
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
        restore_light(fighter, amount)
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
        restore_light(fighter, 1)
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
        restore_light(fighter, 1)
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
        restore_light(fighter, 2)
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
        restore_light(fighter, 1)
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
        restore_light(fighter, 1)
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
        restore_light(fighter, 2)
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
            restore_light(fighter, 2)
            notes.append(f"💡 **Crisis Cycle:** restored {fighter.light - before} Light.")
    elif card.card_id == "endless_battle" and fighter.hp <= fighter.max_hp * 0.25:
        effective = replace(card, clash_bonus=card.clash_bonus + 3, damage_multiplier=card.damage_multiplier + 0.25)
        notes.append("⚔️ **Last Reserve:** +3 clash power and +25% damage.")
    elif card.card_id == "reload":
        extra = 1 if fighter.weapon.weapon_id == "kalo_sottocapo_rifle" or fighter.outfit.outfit_id == "kalo_sottocapo_coat" else 0
        restore_exhausted_pages(fighter, 1 + extra, notes, "Reload")
        drawn = draw_cards(fighter, 1)
        before = fighter.light
        restore_light(fighter, 1)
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
        restore_light(fighter, 1)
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
            restore_light(fighter, 1)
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
            restore_light(fighter, 2)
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
        restore_light(fighter, 1)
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
        restore_light(fighter, 2)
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
        restore_light(fighter, discarded)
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
        restore_light(fighter, 2)
        notes.append(f"{AMMY_SHEUT_EYE} **Improved Sand Split:** restored {fighter.light - before} Light.")

    # A-rank build engines that trigger from page identity / deck diversity.
    if fighter.outfit.outfit_id == "liu_section1_uniform" and card_has_tag(card, "burn") and card.cost >= 4:
        gain_protection(fighter, 1, notes, "Combustion Drill")
    if fighter.weapon.weapon_id == "index_proselyte_blade" and fighter.singleton and len(fighter.unique_cards_used) >= 3 and not fighter.index_prescript_triggered:
        fighter.index_prescript_triggered = True
        before = fighter.light
        restore_light(fighter, 1)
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
        restore_light(fighter, 2)
        notes.append(
            f"💡 **Overbreathing:** refunded {fighter.light - before} Light after a {card.cost}-Light page."
        )

    # Luvria also nullifies non-stack combat debuffs (negative clash power and
    # attack penalties). Resolve them immediately so a newly applied debuff cannot
    # leak into the same clash before her immunity gets a chance to act.
    luvrias_nullify_debuffs(fighter, notes)
    luvrias_nullify_debuffs(opponent, notes)
    update_grey_mediocracy_state(fighter, notes)

    # V21 Lyozes chill / bloodfeast / madness / thorns pages.
    if card.card_id == "another_day":
        apply_status(fighter, opponent, "chill", 2, notes, "❄️ **Cold Delay:**")
        gain_protection(fighter, 1, notes, "Cold Delay")
        gain_shield(fighter, max(1, math.ceil(shield_reference_hp(fighter) * 0.05)), notes, "Cold Delay")
    elif card.card_id == "frostnova":
        apply_status(fighter, opponent, "chill", 5, notes, "❄️ **Wintermoon Nova:**")
    elif card.card_id == "bodyguard":
        # Chill applies on clash win in on-hit; on-use still grants light/draw support text.
        pass
    elif card.card_id == "deflection":
        gain_protection(fighter, 2, notes, "Spiked Guard")
        gain_shield(fighter, max(1, math.ceil(shield_reference_hp(fighter) * 0.08)), notes, "Spiked Guard")
        fighter.agna_thorns = min(6, fighter.agna_thorns + 2)
        notes.append(f"🌵 **{fighter.member.display_name}:** gained 2 Thorns → {fighter.agna_thorns}.")
    elif card.card_id == "bloodfeast":
        drawn = draw_cards(fighter, 1)
        before = fighter.light
        restore_light(fighter, 2)
        paid = inflict_fighter_damage(
            fighter,
            max(1, math.ceil(fighter.max_hp * 0.05)),
            mode,
            notes,
            "Bloodfeast",
            bypass_shield=True,
            self_inflicted=True,
            direct=True,
        )
        fighter.bloodfeast += max(0, paid)
        notes.append(
            f"🩸 **{fighter.member.display_name}:** Bloodfeast banked **{paid:,}** "
            f"(total {fighter.bloodfeast:,}); drew {drawn}; restored {fighter.light - before} Light."
        )
    elif card.card_id == "beautiful_madness":
        consumed = 0
        if fighter.next_damage_bonus > 0:
            consumed += 1
            fighter.next_damage_bonus = 0.0
        if fighter.next_clash_bonus > 0:
            consumed += 1
            fighter.next_clash_bonus = 0
        if fighter.temporary_damage_bonus > 0:
            consumed += 1
            fighter.temporary_damage_bonus = 0.0
        if fighter.protection > 0:
            consumed += 1
            fighter.protection = 0
        if fighter.shield > 0:
            consumed += 1
            fighter.shield = 0
        gained = min(6, max(1, consumed))
        fighter.madness = min(6, fighter.madness + gained)
        fighter.madness_turns = max(fighter.madness_turns, 2)
        notes.append(
            f"🌀 **{fighter.member.display_name}:** Beautiful Madness gained **{gained}** "
            f"(Madness {fighter.madness}/6 for {fighter.madness_turns} actions)."
        )
        if fighter.madness > 0:
            effective = replace(
                effective,
                clash_bonus=effective.clash_bonus + fighter.madness,
                damage_multiplier=effective.damage_multiplier + 0.10 * fighter.madness,
            )

    return effective


def percent_of_max_hp(
    target: FighterState,
    percent: float,
    *,
    notes: Optional[List[str]] = None,
    source: str = "percentage damage",
) -> int:
    """Convert a % of max-HP formula into flat damage. Raid bosses are fully immune."""
    if percent <= 0:
        return 0
    if getattr(target, "raid_boss_key", None):
        if notes is not None:
            notes.append(f"🛡️ **Raid Boss Immunity:** {source} nullified.")
        return 0
    return max(1, math.ceil(max(1, int(target.max_hp)) * percent))


def deal_percent_hp_damage(
    target: FighterState,
    percent: float,
    mode: str,
    notes: List[str],
    source: str,
    *,
    bypass_shield: bool = True,
    direct: bool = False,
) -> int:
    amount = percent_of_max_hp(target, percent, notes=notes, source=source)
    if amount <= 0:
        return 0
    return inflict_fighter_damage(
        target, amount, mode, notes, source, bypass_shield=bypass_shield, direct=direct,
    )


def status_damage_reference_hp(fighter: FighterState, status_name: Optional[str] = None) -> int:
    """HP pool used by Burn/Bleed/Fairy ticks and a few %-of-status-HP card effects.

    Players keep rank-scaled ``base_max_hp``. Raid bosses and roguelike enemies use
    **2 × the applier's max HP** for Burn/Bleed/Fairy ticks (stored on inflict).
    Other boss %-HP card effects still use the living party's status reference so
    they never scale off encounter millions.
    """
    name = str(status_name or "").strip().lower()
    if name in {"burn", "bleed", "fairy"} and uses_applier_dot_reference(fighter):
        return applier_dot_reference_hp(fighter, name)
    if getattr(fighter, "raid_boss_key", None):
        ref = int(getattr(fighter, "raid_status_hp_reference", 0) or 0)
        if ref > 0:
            return max(1, ref)
    return max(1, int(fighter.base_max_hp or RANK_MAX_HP.get(fighter.rank, 1)))


def burn_bleed_tick_amount(stacks: int) -> float:
    """Linear Burn/Bleed tick: 40 stacks deal 50,000 before personal resists."""
    count = max(0, int(stacks or 0))
    if count <= 0:
        return 0.0
    return BURN_BLEED_FULL_TICK_DAMAGE * count / max(1, int(BURN_BLEED_FULL_TICK_STACKS))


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
    """Bleed now ticks with Burn at end of action; this hook is kept as a no-op."""
    return


def apply_burn_tick(fighter: FighterState, mode: str, notes: List[str]) -> None:
    if fighter.burn <= 0:
        return
    if granhier_full_build(fighter):
        notes.append(f"🐉 **Dragon Furnace:** {fighter.burn} Burn is harmless fuel and does not decay.")
        return
    if (
        has_trait(fighter, "T Corp Late Fee")
        and not fighter.dot_guard_used
    ):
        fighter.dot_guard_used = True
        notes.append("⏱️ **Borrowed Moment:** ignored the first Burn tick.")
        fighter.burn = decay_status_stack(fighter.burn)
        return
    if uses_applier_dot_reference(fighter):
        raw = burn_bleed_tick_amount(fighter.burn)
    else:
        raw = (
            status_damage_reference_hp(fighter)
            * BURN_RANK_HP_PER_STACK
            * fighter.burn
        )
    tick = max(
        1,
        math.ceil(
            raw
            * fighter.burn_tick_multiplier
            * burn_received_multiplier(fighter, apply_raid_global=False)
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
    raid_credit_round_status_damage(fighter, "burn", actual)
    credit_dot_tick_to_appliers(fighter, "burn", actual)
    if has_trait(fighter, "L Corp Survivor"):
        fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.05)
        notes.append("🚨 **Containment Habit:** surviving Burn stored +5% Block next clash.")
    notes.append(
        f"🔥 **Burn {fighter.burn}** dealt {actual:,} damage to {fighter.member.display_name}."
    )
    if fighter.raid_boss_key:
        return
    fighter.burn = decay_status_stack(fighter.burn)
    if fighter.outfit.outfit_id == "wokou_sonae_admiral" and fighter.burn > 0:
        fighter.burn = max(0, fighter.burn - 1)


def apply_fairy_tick(fighter: FighterState, mode: str, notes: List[str]) -> int:
    """Burn-shaped Fairy HP tick for raid bosses and roguelike enemies only."""
    if fighter.fairy <= 0 or not uses_applier_dot_reference(fighter):
        return 0
    if (
        has_trait(fighter, "T Corp Late Fee")
        and not fighter.dot_guard_used
    ):
        fighter.dot_guard_used = True
        notes.append("⏱️ **Borrowed Moment:** ignored the first Fairy tick.")
        if not fighter.raid_boss_key:
            fighter.fairy = decay_status_stack(fighter.fairy)
        return 0
    received = RAID_BOSS_DOT_DAMAGE_MULTIPLIER if fighter.raid_boss_key else 1.0
    tick = max(
        1,
        math.ceil(
            status_damage_reference_hp(fighter, "fairy")
            * FAIRY_RANK_HP_PER_STACK
            * fighter.fairy
            * received
            * raid_boss_dot_multiplier(fighter)
        ),
    )
    actual = inflict_fighter_damage(
        fighter,
        tick,
        mode,
        notes,
        "Fairy",
        bypass_shield=True,
        direct=False,
    )
    raid_credit_round_status_damage(fighter, "fairy", actual)
    credit_dot_tick_to_appliers(fighter, "fairy", actual)
    notes.append(
        f"🧚 **Fairy {fighter.fairy}** dealt {actual:,} damage to {fighter.member.display_name}."
    )
    if not fighter.raid_boss_key:
        fighter.fairy = decay_status_stack(fighter.fairy)
    return max(0, int(actual))


def apply_on_clash_win(
    fighter: FighterState,
    opponent: FighterState,
    card: CombatCard,
    mode: str,
    notes: List[str],
) -> None:
    if (
        has_trait(fighter, "Backstreet Philosopher")
        and card_has_tag(card, "block")
        and not fighter.backstreet_block_light_used
    ):
        before = fighter.light
        restore_light(fighter, 1)
        fighter.backstreet_block_light_used = True
        if fighter.light > before:
            notes.append("📜 **Street Wisdom:** first Block-page clash win restored 1 Light.")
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
        restore_light(fighter, 2)
        notes.append(f"💡 **Preparation:** restored {fighter.light - before} Light.")
    elif card.card_id in {"light_attack", "evade"}:
        before = fighter.light
        was_low = fighter.light <= max(1, fighter.max_light // 2)
        restore_light(fighter, 1)
        if fighter.light > before:
            notes.append(f"💡 **{card.passive_name}:** restored 1 Light.")
        if card.card_id == "light_attack" and was_low:
            fighter.next_clash_bonus = min(4, fighter.next_clash_bonus + 1)
            notes.append("⚡ **Efficient Motion:** low Light granted +1 clash next clash.")
    elif card.card_id == "youre_too_slow":
        fighter.next_damage_bonus = min(1.5, fighter.next_damage_bonus + 0.20)
        notes.append("💨 **Outpaced:** next attack gains 20% damage.")
    elif card.card_id == "law_and_order":
        actual = deal_percent_hp_damage(opponent, 0.02, mode, notes, "Law and Order")
        if actual:
            notes.append(f"⚖️ **Law and Order:** dealt {actual:,} true damage.")
    elif card.card_id == "your_shield":
        gain_shield(
            fighter,
            max(1, math.ceil(fighter.max_hp * 0.04)),
            notes,
            "Your Shield",
        )
        true_damage = deal_percent_hp_damage(opponent, 0.01, mode, notes, "Your Shield counter")
        if true_damage:
            notes.append(f"🛡️ **Your Shield:** countered for {true_damage:,} true damage.")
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
        restore_light(fighter, 2)
        notes.append(f"⚔️ **Collision:** restored {fighter.light - before} Light.")
    elif card.card_id == "transpierce":
        actual = deal_percent_hp_damage(opponent, 0.03, mode, notes, "Transpierce")
        if actual:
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
        restore_light(fighter, 1)
        gain_protection(fighter, 1, notes, "Serpent Sword Technique")
        notes.append(f"🟣 **Serpent Sword Technique:** restored {fighter.light-before} Light on clash win.")
    elif card.card_id == "degraded_shockwave":
        before = fighter.light
        restore_light(fighter, 1)
        if fighter.light > before:
            notes.append("🧚 **Shockwave:** restored 1 Light on clash win.")
    elif card.card_id == "chi_wen":
        gain_shield(fighter, max(1, math.ceil(fighter.max_hp * 0.04)), notes, "Chī Wěn")
    elif card.card_id == "pu_lao":
        before = fighter.light
        restore_light(fighter, 2)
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
            restore_light(fighter, 1)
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
    if has_trait(fighter, "Chronic Overconfidence"):
        fighter.next_clash_bonus = min(2, fighter.next_clash_bonus + 1)
        notes.append("😤 **Second Attempt:** +1 clash power next clash.")
    if has_trait(fighter, "Licensed Floor Inspector"):
        fighter.clash_losses += 1
        fighter.next_block_bonus = min(0.25, fighter.next_block_bonus + 0.05)
        if fighter.clash_losses % 2 == 0:
            before = fighter.light
            restore_light(fighter, 1)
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
        restore_light(fighter, 1)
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
            restore_light(fighter, 1)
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
            restore_light(fighter, 2)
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
        restore_light(fighter, 1)
        notes.append(f"🐉 **Jīn Ní:** successful Dodge refunded {fighter.light-before} Light.")
    if fighter.last_card_id == "overspeed":
        fighter.next_clash_bonus += 3
        before = fighter.light
        restore_light(fighter, 1)
        notes.append(f"🐺 **Overspeed:** +3 clash next clash and restored {fighter.light-before} Light.")
    if fighter.last_card_id == "snake_prey":
        fighter.next_clash_bonus += 2
        fighter.next_damage_bonus += 0.20
        before = fighter.light
        restore_light(fighter, 2)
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
            restore_light(fighter, 1)
            if fighter.light > before:
                notes.append("💡 **Rupture Footwork:** two successful Dodges restored 1 Light.")
    if has_trait(fighter, "Selective Cowardice") and fighter.hp <= fighter.max_hp * 0.35:
        fighter.next_damage_bonus += 0.10
        notes.append("🏃 **Tactical Retreat:** successful Dodge stored +10% damage.")
    if has_trait(fighter, "WARP Frequent Flyer"):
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
        restore_light(fighter, 1)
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
            restore_light(target, light_gain)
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
    target.fairy = min(status_stack_cap(target, "fairy"), target.fairy + applied)
    remember_dot_applier(target, source, "fairy", applied)
    notes.append(f"{label} inflicted **{applied} Fairy** on {target.member.display_name} ({target.fairy}).")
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
        if loser.raid_boss_key:
            notes.append("🛡️ **Raid Boss Immunity:** You Die nullified.")
        else:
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
            restore_light(winner, light_refund)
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
        # 8% normal target HP. Raid bosses are immune to percentage HP damage.
        proportional = percent_of_max_hp(loser, 0.08, notes=notes, source="Godflame")
        actual = 0 if proportional <= 0 else inflict_fighter_damage(loser, proportional, mode, notes, "Godflame", bypass_shield=True, direct=False)
        sig = loser.weapon.unique_card_id
        if sig:
            loser.card_cooldowns[sig] = max(loser.card_cooldowns.get(sig, 0), 2)
        notes.append(f"🔥 **Godflame:** burned through Shield for {actual:,} proportional damage" + (f" and locked **{CARDS_BY_ID[sig].name}** for 2 actions." if sig in CARDS_BY_ID else "."))
    elif card.card_id == "kaysey_day_x_desperate":
        for status, amount in (("burn",5),("bleed",5),("fragile",2),("fairy",3)):
            apply_status(winner, loser, status, amount, notes, "🩸 **Desperate Day X:**")
    elif card.card_id == "kaysey_i_will_succeed":
        apply_status(winner, loser, "fragile", 2, notes, "🕰️ **I Will Succeed:**")
    elif card.card_id == "ekstaz_von":
        applied = apply_status(winner, loser, "fragile", 3, notes, "⚓ **Ekstaz Von:**")
        if applied:
            loser.anchored_fragile = max(int(loser.anchored_fragile), int(loser.fragile))
            loser.anchored_fragile_actions = max(int(loser.anchored_fragile_actions), 3)
            notes.append("⚓ **Anchored Weakness:** Fragile will not decay for 3 of the target's actions.")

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
            remember_dot_applier(loser, winner, "bleed", transferred)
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
        true_damage = percent_of_max_hp(loser, true_pct, notes=notes, source=label)
        actual_true = 0 if true_damage <= 0 else inflict_fighter_damage(loser, true_damage, mode, notes, label, bypass_shield=True, direct=False)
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
        true_damage = percent_of_max_hp(loser, 0.05, notes=notes, source="Hollow Point")
        actual_true = 0 if true_damage <= 0 else inflict_fighter_damage(loser, true_damage, mode, notes, "Hollow Point", bypass_shield=True, direct=False)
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
        true_damage = deal_percent_hp_damage(loser, 0.04, mode, notes, "Serum W")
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
        restore_light(winner, 1)
        notes.append(f"🔴 **{card.name}:** drew {drawn} page and restored {winner.light-before} Light.")
    elif card.card_id == "level_slash":
        already_bleeding = loser.bleed > 0
        apply_status(winner, loser, "bleed", 4, notes, "🩸 **Level Slash:**")
        before = winner.light
        restore_light(winner, 2)
        if already_bleeding:
            draw_cards(winner, 1)
        notes.append(f"💡 **Level Slash:** restored {winner.light-before} Light" + (" and drew 1 page." if already_bleeding else "."))
    elif card.card_id == "onrush" and loser.hp <= loser.max_hp * 0.25:
        before = winner.light
        restore_light(winner, 2)
        draw_cards(winner, 1)
        notes.append(f"🔴 **Onrush:** execution momentum restored {winner.light-before} Light and drew 1 page.")
    elif card.card_id == "great_split_vertical_red_mist":
        apply_status(winner, loser, "bleed", 5, notes, "🩸 **Great Split: Vertical:**")
        actual_true = deal_percent_hp_damage(loser, 0.03, mode, notes, "Vertical Split")
        if actual_true:
            notes.append(f"🔴 **Vertical Split:** dealt {actual_true:,} true damage (3% max HP).")
    elif card.card_id == "great_split_horizontal":
        apply_status(winner, loser, "bleed", 7, notes, "🩸 **Great Split: Horizontal:**")
        actual_true = deal_percent_hp_damage(loser, 0.05, mode, notes, "Horizontal Split")
        if actual_true:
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
            restore_light(winner, 2)
            notes.append(f"🟣 **Laceration:** restored {winner.light-before} Light against heavy Bleed.")
    elif card.card_id == "mirage_storm":
        apply_status(winner, loser, "bleed", 6, notes, "🟣 **Mirage Storm:**")
        apply_status(winner, loser, "fragile", 4, notes, "🟣 **Mirage Storm:**")
    elif card.card_id == "degraded_fairy":
        apply_fairy_status(winner, loser, 3, notes, "🧚 **Degraded Fairy:**")
    elif card.card_id == "degraded_pillar":
        apply_fairy_status(winner, loser, 5, notes, "🧚 **Degraded Pillar:**")
        actual_true = deal_percent_hp_damage(loser, 0.02, mode, notes, "Degraded Pillar")
        if actual_true:
            notes.append(f"🧚 **Pillar:** dealt {actual_true:,} true damage (2% max HP).")
    elif card.card_id == "degraded_shockwave":
        apply_fairy_status(winner, loser, 2, notes, "🧚 **Degraded Shockwave:**")
    elif card.card_id == "degraded_chain":
        before = loser.light
        loser.light = max(0, loser.light - 1)
        loser.next_clash_bonus -= 2
        own_before = winner.light
        restore_light(winner, 1)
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
        clamp_light(winner)
        notes.append("💡 **Distorted Blade:** restored all Light.")
    elif card.card_id in {"fiery_dragon_slash", "tao_tie", "chi_wen", "jin_ni", "ya_zi", "pu_lao", "bi_an", "raging_storm_love"}:
        burn_values = {"fiery_dragon_slash":5,"tao_tie":6,"chi_wen":4,"jin_ni":5,"ya_zi":7,"pu_lao":3,"bi_an":6,"raging_storm_love":10}
        amount = burn_values[card.card_id] + (2 if winner.xiao_ego and winner.outfit.outfit_id == "xiao_iron_lotus_ego" else 0)
        apply_status(winner, loser, "burn", amount, notes, "🐉 **Dragon Flame:**")
        if card.card_id == "tao_tie":
            heal_fighter(winner, max(1, math.ceil(winner.max_hp * 0.04)), notes, "Tāo Tiè", from_card=True)
            if loser.burn >= 8:
                before = winner.light
                restore_light(winner, 2)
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
        actual_true = deal_percent_hp_damage(loser, 0.02, mode, notes, "Mook Workshop")
        if actual_true:
            notes.append(f"🔇 **Mook Workshop:** decisive slash dealt {actual_true:,} true damage (2% max HP).")
    elif card.card_id == "black_silence_durandal":
        winner.next_clash_bonus += 2
        winner.next_damage_bonus += 0.20
        notes.append("🗡️ **Durandal:** +2 clash and +20% damage for the next attack.")
    elif card.card_id == "furioso":
        apply_status(winner, loser, "bleed", 6, notes, "🔇 **Furioso:**")
        apply_status(winner, loser, "fragile", 4, notes, "🔇 **Furioso:**")
        loser.next_clash_bonus -= 4
        actual_true = deal_percent_hp_damage(loser, 0.06, mode, notes, "Furioso")
        if actual_true:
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
        restore_light(winner, 1)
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
        restore_light(winner, 1)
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
            restore_light(winner, 1)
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
                notes.append(f"💣 **{winner.member.display_name} — Boris — Knuckle Magazine:** detonated {stored} consumed round(s) for {actual:,} bonus damage.")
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
            restore_light(winner, 2)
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
        has_trait(winner, "Angelica's Echo")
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

    if has_trait(winner, "White Night's Favourite"):
        if winner.successful_hits % 6 == 0:
            before = winner.light
            restore_light(winner, 1)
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
    complete_frozen_action(fighter)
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
    if fighter.fairy > 0 and not fighter.raid_boss_key and not getattr(fighter, "rogue_enemy", False):
        fighter.fairy = max(0, fighter.fairy - 1)
    if int(getattr(fighter, "anchored_fragile_actions", 0) or 0) > 0:
        fighter.anchored_fragile_actions = max(0, fighter.anchored_fragile_actions - 1)
        if fighter.anchored_fragile_actions <= 0:
            fighter.anchored_fragile = 0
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

    if fighter.charge_gained_this_action >= 4 and has_trait(fighter, "Cane Contract Engineer"):
        fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.05)
    if fighter.outfit.outfit_id == "martina_cane_suit" and fighter.charge_gained_this_action > 0:
        fighter.next_block_bonus = min(0.30, fighter.next_block_bonus + 0.05)
    if fighter.outfit.outfit_id == "boris_capo_coat" and fighter.light == 0:
        restore_light(fighter, 2)
    if fighter.outfit.outfit_id == "lowell_liu_coat" and fighter.actions_taken > 0 and fighter.actions_taken % 4 == 0:
        fighter.protection = min(3, fighter.protection + 1)
    if has_trait(fighter, "T Corp Late Fee") and fighter.actions_taken > 0 and fighter.actions_taken % 4 == 0:
        restore_light(fighter, 1)
        fighter.next_clash_bonus = min(3, fighter.next_clash_bonus + 1)
    if hana_build_active(fighter):
        fighter.hana_trigram_index = (fighter.hana_trigram_index + 1) % len(HANA_TRIGRAMS)
    if fighter.xiao_ego and fighter.outfit.outfit_id == "xiao_iron_lotus_ego" and fighter.clash_wins > 0 and fighter.clash_wins % 3 == 0:
        restore_light(fighter, 1)
    fighter.charge_gained_this_action = 0
    fighter.charge_spent_this_action = 0
    fighter.charge_spender_bonus_used = False
    tick_card_cooldowns(fighter, just_used_card_id)


def apply_rank_light_on_clash_win(fighter: FighterState, notes: List[str]) -> None:
    fighter.clash_wins += 1
    if fighter.clash_wins % fighter.win_light_interval != 0:
        return
    before = fighter.light
    restore_light(fighter, fighter.win_light_bonus, notes, "Rank momentum")
    restored = fighter.light - before
    if restored > 0:
        notes.append(
            f"💡 **Rank momentum:** {fighter.clash_wins} clash wins restored "
            f"{restored} Light ({fighter.light}/{chill_max_light(fighter)})."
        )
    update_grey_mediocracy_state(fighter, notes)


def clash_die_roll(fighter: FighterState, card: CombatCard) -> int:
    floor = 1
    if card_has_tag(card, "ultimate"):
        floor = max(floor, ULTIMATE_ROLL_FLOOR.get(fighter.rank, 6))
    if card_has_tag(card, "heavy_roll"):
        floor = max(floor, HEAVY_ROLL_FLOOR.get(fighter.rank, 8))
    if "eureka_lens" in fighter.ego_gifts:
        floor = min(20, floor + 1)
    die = random.randint(floor, 20)
    if die >= 20 and "eureka_lens" in fighter.ego_gifts and not fighter.eureka_natural_max_used:
        fighter.eureka_natural_max_used = True
        draw_cards(fighter, 1)
        restore_light(fighter, 1)
    return die


def compute_clash_roll(
    fighter: FighterState,
    card: CombatCard,
    opponent: FighterState,
    guild_id: int,
    *,
    special_roll: int = 0,
    power_nullified: bool = False,
    is_nullifier: bool = False,
    die_override: Optional[int] = None,
) -> int:
    """Shared clash total used by resolve_clash and 2v2 pairing previews."""
    die = clash_die_roll(fighter, card) if die_override is None else int(die_override)
    if power_nullified:
        return die + card.clash_bonus + RANK_CLASH_BONUS[fighter.rank] + (1 if is_nullifier else 0)
    return (
        die
        + card.clash_bonus
        + RANK_CLASH_BONUS[fighter.rank]
        + trait_clash_bonus(fighter, card, opponent)
        + weapon_clash_bonus(fighter, card, opponent)
        + special_roll
    )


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
            restore_light(fighter, 1)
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
    *,
    left_die: Optional[int] = None,
    right_die: Optional[int] = None,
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
        apply_fairy_wound(victim, used_card, mode, notes)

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
        left_roll = compute_clash_roll(
            left, left_effective, right, guild_id,
            special_roll=left_special_roll,
            power_nullified=True,
            is_nullifier=card_has_tag(left_effective, "power_lock"),
            die_override=left_die,
        )
        right_roll = compute_clash_roll(
            right, right_effective, left, guild_id,
            special_roll=right_special_roll,
            power_nullified=True,
            is_nullifier=card_has_tag(right_effective, "power_lock"),
            die_override=right_die,
        )
        notes.append("🜄 **Power Nullified:** trait, weapon, stored and temporary clash Power was ignored for both pages; each nullifying page receives +1 nullification edge.")
    else:
        left_roll = compute_clash_roll(
            left, left_effective, right, guild_id,
            special_roll=left_special_roll,
            die_override=left_die,
        )
        right_roll = compute_clash_roll(
            right, right_effective, left, guild_id,
            special_roll=right_special_roll,
            die_override=right_die,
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
        apply_bleed_tick(left, mode, notes)
        apply_bleed_tick(right, mode, notes)
        apply_fairy_tick(left, mode, notes)
        apply_fairy_tick(right, mode, notes)
        complete_frozen_action(left, notes)
        complete_frozen_action(right, notes)
        finish_clash_state(left)
        finish_clash_state(right)
        decay_chill_turn(left, notes)
        decay_chill_turn(right, notes)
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
            *partition_clash_notes(notes, left, right, left_card, right_card),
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
    raw_damage = 0
    damage_reason = ""

    if dodged:
        notes.append(
            f"💨 {loser.member.display_name} dodged the winning attack ({dodge_chance:.0%} chance)."
        )
        apply_on_successful_dodge(loser, winner, notes)
        damage_reason = "dodged"
    else:
        damage_rank = "S" if card_has_tag(winning_effective, "s_rank_damage") else winner.rank
        min_damage, max_damage = RANK_DAMAGE[damage_rank]
        base_damage = random.randint(min_damage, max_damage)
        multiplier = winning_effective.damage_multiplier
        multiplier *= special_damage
        multiplier *= trait_damage_multiplier(winner, loser, guild_id, winning_effective)
        multiplier *= weapon_damage_multiplier(winner, loser, winning_effective)
        multiplier *= implant_outgoing_damage_mult(winner)
        multiplier *= trait_incoming_multiplier(loser)
        if winner.madness > 0 and winner.madness_turns > 0:
            multiplier *= 1.0 + 0.10 * min(6, winner.madness)
            notes.append(
                f"🌀 **{winner.member.display_name}:** Madness {winner.madness} boosted damage."
            )
        multiplier *= 1.0 + winner.temporary_damage_bonus
        if winner.rogue_damage_bonus:
            multiplier *= 1.0 + winner.rogue_damage_bonus
        mastery_level = int(winner.card_mastery.get(winning_card.card_id, 0))
        if mastery_level:
            multiplier *= 1.0 + 0.05 * mastery_level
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
                f"🗑️ **{winner.member.display_name}:** Consumed **+{winner.discard_damage_bonus:.0%} discard damage**."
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
            and has_trait(winner, "Workshop Warranty Void")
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
            if int(getattr(loser, "anchored_fragile_actions", 0) or 0) > 0:
                notes.append(
                    f"⚓ Anchored Fragile held at {loser.fragile} "
                    f"({int(loser.anchored_fragile_actions)} action(s) remaining)."
                )
            else:
                loser.fragile = decay_status_stack(fragile_before)
                notes.append(
                    f"{STATUS_ICONS['fragile']} Fragile applied ×{fragile_damage_multiplier(fragile_before):.0%} "
                    f"after other damage modifiers (and cut Block by {10 * fragile_before}%) "
                    f"and decayed {fragile_before} → {loser.fragile}."
                )
        else:
            fragile_before = 0

        blocked_percent = combat_block_percent(loser, losing_effective, winner)
        if (not ranged_immune_hit) and loser.next_block_bonus > 0:
            loser.next_block_bonus = 0.0
        blocked_percent, prot_dr = apply_incoming_hit_mitigation(
            loser,
            blocked_percent,
            fragile_stacks=fragile_before,
            mutate=(not ranged_immune_hit),
        )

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
            raw_damage = apply_fragile_to_damage(raw_damage, fragile_before)
            reduced_damage = mitigated_direct_damage(raw_damage, blocked_percent, prot_dr)
            actual_damage = inflict_fighter_damage(
            loser,
            reduced_damage,
            mode,
            notes,
                winning_card.name,
            )
            damage_reason = (
                f"raw {raw_damage:,} × block {blocked_percent:.0%}"
                + (f" × prot {prot_dr:.0%}" if prot_dr > 0 else "")
                + f" → **{actual_damage:,}**"
            )
            if prot_dr > 0:
                notes.append(
                    f"{STATUS_ICONS['protection']} **{loser.member.display_name}:** Protection reduced remaining damage by {int(prot_dr * 100)}%."
                )
        if blocked_percent > 0 and actual_damage > 0:
            notes.append(f"🛡️ Defence reduced the hit by {blocked_percent:.0%}.")

        if actual_damage > 0:
            apply_on_hit_effects(winner, loser, winning_card, mode, notes)
            if winning_card.card_id == "bodyguard":
                apply_status(winner, loser, "chill", 2, notes, "❄️ **Guard the Line:**")
                before = winner.light
                restore_light(winner, 2)
                drawn = draw_cards(winner, 1)
                notes.append(
                    f"🛡️ **{winner.member.display_name}:** Bodyguard restored {winner.light - before} Light and drew {drawn}."
                )
            if winning_card.card_id == "rexiniu_dragging_force" and card_has_tag(winning_effective, "ballistic_burst"):
                burst = max(1, math.ceil(status_damage_reference_hp(loser) * 0.18))
                burst_actual = inflict_fighter_damage(loser, burst, mode, notes, "Enhanced Ballistic Round", bypass_shield=True, direct=False)
                apply_status(winner, loser, "burn", 9, notes, "💣 **Ballistic incendiary:**")
                apply_status(winner, loser, "fragile", 4, notes, "💣 **Ballistic rupture:**")
                notes.append(f"💣 **{winner.member.display_name} — Enhanced Ballistic burst:** dealt {burst_actual:,} bonus true damage.")
            if losing_card.card_id == "bi_xi":
                apply_status(loser, winner, "burn", 3, notes, "🐉 **Bì Xì Counter:**")
            if ammy_build_active(winner) and winning_card.card_id in AMMY_SEVEN_CARD_IDS:
                true_pct = 0.03 if winning_card.card_id == "fleche" else 0.02
                actual_true = deal_percent_hp_damage(loser, true_pct, mode, notes, f"Improved {winning_card.name}")
                if actual_true:
                    notes.append(f"{AMMY_SHEUT_EYE} **Seven Improvement:** dealt {actual_true:,} true damage ({true_pct:.0%} max HP).")
            if winning_card.card_id == "concept_of_nullification" and winner.nullification_consumed > 0:
                true_pct = min(0.07, 0.0045 * winner.nullification_consumed)
                actual_true = deal_percent_hp_damage(loser, true_pct, mode, notes, "Concept of Nullification")
                if actual_true:
                    notes.append(f"🜄 **Nullified Defence:** dealt {actual_true:,} bonus true damage ({true_pct:.1%} max HP).")
            if card_has_tag(winning_card, "ammy_analysis_counter"):
                actual_true = deal_percent_hp_damage(loser, 0.04, mode, notes, "Analysis Counterattack")
                if actual_true:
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
    apply_bleed_tick(left, mode, notes)
    apply_bleed_tick(right, mode, notes)
    apply_fairy_tick(left, mode, notes)
    apply_fairy_tick(right, mode, notes)
    complete_frozen_action(left, notes)
    complete_frozen_action(right, notes)
    finish_clash_state(left)
    finish_clash_state(right)
    decay_chill_turn(left, notes)
    decay_chill_turn(right, notes)

    left_notes, right_notes = partition_clash_notes(notes, left, right, left_card, right_card)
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
        left_notes,
        right_notes,
        left_clash_roll=left_roll,
        right_clash_roll=right_roll,
        raw_damage=raw_damage,
        damage_reason=damage_reason,
    )


def battle_has_ended(left: FighterState, right: FighterState, mode: str) -> bool:
    if mode == "battle":
        return (
            left.hp <= minimum_hp_for_mode(left, mode)
            or right.hp <= minimum_hp_for_mode(right, mode)
        )
    return left.hp <= 0 or right.hp <= 0


def fighter_status_line(
    fighter: FighterState,
    *,
    omit: Optional[Set[str]] = None,
    vitals: str = "full",
) -> str:
    skip = {str(key).strip().lower() for key in (omit or set())}
    status_parts = []
    if fighter.hexagrams:
        status_parts.append(f"{AGNA_HEXAGRAM_ICON} Hexagrams {fighter.hexagrams}/{AGNA_MAX_HEXAGRAMS} ({agna_true_armour_percent(fighter):.0%} True Armour)")
    if fighter.agna_thorns:
        status_parts.append(f"🌵 Thorns {fighter.agna_thorns}")
    if total_loaded_rounds(fighter):
        bank = banked_dance_rounds(fighter)
        status_parts.append(f"Ammo {total_loaded_rounds(fighter)} (Mag F{fighter.ammo_fragile}/B{fighter.ammo_burn}" + (f", Dance {bank}" if bank else "") + ")")
    if charge_build_active(fighter) or fighter.charge > 0:
        status_parts.append(f"{STATUS_ICONS['charge']} Charge {fighter.charge}/{charge_capacity(fighter)}")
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
        status_parts.append(f"{STATUS_ICONS['protection']} Protection {fighter.protection}")
    if fighter.endurance:
        status_parts.append(f"Endurance {fighter.endurance}")
    if fighter.burn and "burn" not in skip:
        status_parts.append(f"{STATUS_ICONS['burn']} Burn {fighter.burn}")
    if fighter.bleed and "bleed" not in skip:
        status_parts.append(f"{STATUS_ICONS['bleed']} Bleed {fighter.bleed}")
    if fighter.fragile and "fragile" not in skip:
        status_parts.append(f"{STATUS_ICONS['fragile']} Fragile {fighter.fragile}")
    if fighter.chill and "chill" not in skip:
        status_parts.append(f"{STATUS_ICONS['chill']} Chill {fighter.chill}/{CHILL_STACK_CAP}")
    if fighter.bloodfeast:
        status_parts.append(f"Bloodfeast {fighter.bloodfeast:,}")
    if fighter.madness:
        status_parts.append(f"Madness {fighter.madness} ({fighter.madness_turns}t)")
    if fighter.exhausted_pages:
        status_parts.append(f"Exhausted {len(fighter.exhausted_pages)}")
    if fighter.devoured_statuses:
        status_parts.append(f"Concepts {fighter.devoured_statuses}")
    if fighter.fairy and "fairy" not in skip:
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
        status_parts.append(f"Grey Light {fighter.light}/{chill_max_light(fighter)}")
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
    if vitals == "none":
        return "" if not status_parts else status_text
    if vitals == "light":
        light = f"💡 {fighter.light}/{fighter.max_light}"
        return light if not status_parts else f"{light} | {status_text}"
    return (
        f"❤️ {fighter.hp:,}/{fighter.max_hp:,}{reserve} | 💡 {fighter.light}/{fighter.max_light} | "
        f"{status_text}"
    )


def profile_image_path_for(member: object) -> Optional[Path]:
    guild_id = getattr(getattr(member, "guild", None), "id", None)
    user_id = getattr(member, "id", None)
    if guild_id is None or user_id is None:
        return None
    PROFILE_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    for ext in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
        path = PROFILE_IMAGE_DIR / f"{guild_id}_{user_id}{ext}"
        if path.exists():
            return path
    return None


def fighter_avatar_url(fighter: FighterState) -> Optional[str]:
    member = fighter.member
    avatar = getattr(member, "display_avatar", None) or getattr(member, "avatar", None)
    if avatar is not None:
        return str(avatar.url)
    return None


def fighter_avatar_attachment(
    fighter: FighterState,
    *,
    prefix: str,
) -> Tuple[Optional[discord.File], str]:
    """!pivo custom file if present, otherwise the Discord avatar URL."""
    path = profile_image_path_for(fighter.member)
    member_id = getattr(fighter.member, "id", "npc")
    if path is not None:
        filename = f"{prefix}_{member_id}{path.suffix.lower()}"
        return discord.File(path, filename=filename), f"attachment://{filename}"
    url = fighter_avatar_url(fighter)
    return None, url or ""


def fighter_gear_summary(fighter: FighterState) -> str:
    names = equipped_trait_names(getattr(fighter, "player", {}) or {})
    trait_text = " / ".join(names) if names else str((fighter.player or {}).get("trait_name") or "")
    return (
        f"**Armor:** {fighter.outfit.name}\n"
        f"**Weapon:** {fighter.weapon.name}\n"
        f"**Trait:** {trait_text}"
    )


def _fighter_positive_status_parts(fighter: FighterState) -> List[str]:
    parts: List[str] = []
    if fighter.hexagrams:
        parts.append(
            f"{AGNA_HEXAGRAM_ICON} Hexagrams {fighter.hexagrams}/{AGNA_MAX_HEXAGRAMS} "
            f"({agna_true_armour_percent(fighter):.0%} True Armour)"
        )
    if fighter.agna_thorns:
        parts.append(f"{STATUS_ICONS['thorns']} Thorns {fighter.agna_thorns}")
    if total_loaded_rounds(fighter):
        bank = banked_dance_rounds(fighter)
        parts.append(
            f"🔫 Ammo {total_loaded_rounds(fighter)} "
            f"(Mag F{fighter.ammo_fragile}/B{fighter.ammo_burn}"
            + (f", Dance {bank}" if bank else "")
            + ")"
        )
    if charge_build_active(fighter) or fighter.charge > 0:
        parts.append(f"{STATUS_ICONS['charge']} Charge {fighter.charge}/{charge_capacity(fighter)}")
    if kaysey_build_active(fighter):
        if fighter.kaysey_desperate:
            parts.append(f"💢 Desperation {fighter.desperation}")
        else:
            parts.append(f"✨ Elegance {fighter.elegance}/{KAYSEY_ELEGANCE_MAX}")
    if rexiniu_build_active(fighter):
        parts.append(f"🦏 Rhino Marks {fighter.rhino_marks} / Ballistic {fighter.ballistic_rounds}")
        if fighter.rexiniu_shin:
            parts.append("🌑 Shin")
        if fighter.rexiniu_mang:
            parts.append("🌕 Mang")
    if fighter.shield:
        parts.append(f"🛡️ Shield {fighter.shield:,}")
    if fighter.protection:
        parts.append(f"{STATUS_ICONS['protection']} Protection {fighter.protection}")
    if fighter.endurance:
        parts.append(f"🧱 Endurance {fighter.endurance}")
    if fighter.bloodfeast:
        parts.append(f"Bloodfeast {fighter.bloodfeast:,}")
    if fighter.devoured_statuses:
        parts.append(f"🜄 Concepts {fighter.devoured_statuses}")
    if fighter.red_mist_ego:
        parts.append("☁️ Red Mist E.G.O")
    if fighter.xiao_ego:
        parts.append("🌸 Iron Lotus E.G.O")
    if fighter.weapon.weapon_id == PURPLE_TEAR_WEAPON_ID:
        parts.append(f"🟣 Purple {fighter.purple_tear_stance.title()}")
    if fighter.blue_vibration:
        parts.append(f"🌀 Vibration {fighter.blue_vibration}")
    if fighter.grey_mediocracy:
        parts.append(f"⬜ Grey Light {fighter.light}/{chill_max_light(fighter)}")
        if fighter.grey_shin:
            parts.append("🌑 Grey Shin")
        if fighter.grey_mang_rings:
            parts.append(f"🌕 Grey Mang×{fighter.grey_mang_rings}")
    if hana_build_active(fighter):
        parts.append(f"☯️ Trigram {current_hana_trigram(fighter)}")
    if ammy_build_active(fighter):
        parts.append(f"{AMMY_SHEUT_EYE} Spirit {fighter.ammy_sheut_spirit}/{AMMY_MAX_SHEUT_SPIRIT}")
        parts.append(f"🔎 Analysis {fighter.ammy_analysis}/{AMMY_MAX_ANALYSIS}")
        if fighter.ammy_shin:
            parts.append("🌑 Shin")
        if fighter.ammy_mang_rings:
            parts.append(f"🌕 Mang×{fighter.ammy_mang_rings}")
    return parts


def _fighter_negative_status_parts(fighter: FighterState) -> List[str]:
    parts = standard_negative_status_parts(fighter)
    if fighter.fairy:
        parts.append(f"🧚 Fairy {fighter.fairy}")
    if fighter.madness:
        parts.append(f"🌀 Madness {fighter.madness} ({fighter.madness_turns}t)")
    if fighter.exhausted_pages:
        parts.append(f"🗃️ Exhausted {len(fighter.exhausted_pages)}")
    return parts


def fighter_status_positive(fighter: FighterState) -> str:
    parts = _fighter_positive_status_parts(fighter)
    return ", ".join(parts) if parts else "None"


def fighter_status_negative(fighter: FighterState) -> str:
    parts = _fighter_negative_status_parts(fighter)
    return ", ".join(parts) if parts else "None"


def build_fighter_panel(fighter: FighterState, card: CombatCard, roll: int) -> str:
    reserve = (
        f" (heal cap {fighter.healable_hp_cap:,})"
        if fighter.healable_hp_cap < fighter.max_hp else ""
    )
    return (
        f"**{fighter.member.display_name}**\n"
        f"❤️ {fighter.hp:,}/{fighter.max_hp:,}{reserve} | 💡 {fighter.light}/{chill_max_light(fighter)}\n"
        f"{fighter_gear_summary(fighter)}\n"
        f"**Clash roll:** {roll}\n"
        f"✅ **Buffs:** {fighter_status_positive(fighter)}\n"
        f"❌ **Debuffs:** {fighter_status_negative(fighter)}"
    )


def build_pages_field(card: CombatCard, fighter: FighterState, roll: int) -> str:
    return (
        f"Roll **{roll}** | Cost {card.cost}\n"
        f"{card_clash_status_line(card, fighter)}\n"
        f"**{card.passive_name}**"
    )


def build_clash_log_summary(
    outcome: ClashOutcome,
    left: FighterState,
    right: FighterState,
    left_roll: int,
    right_roll: int,
) -> str:
    if outcome.winner is None:
        return "**Draw** — both pages cancelled."
    if outcome.dodged:
        return (
            f"**{outcome.winner.member.display_name}** won ({left_roll} vs {right_roll}); "
            f"**{outcome.loser.member.display_name}** dodged."
        )
    return (
        f"**{outcome.winner.member.display_name}** won ({left_roll} vs {right_roll}) — "
        f"**{outcome.damage:,}** damage."
    )


def build_player_clash_log(
    fighter: FighterState,
    opponent: FighterState,
    card: CombatCard,
    roll: int,
    outcome: ClashOutcome,
    notes: List[str],
) -> str:
    lines = [f"`{card.name}` — roll **{roll}**"]
    if outcome.winner is None:
        lines.append("Both pages cancelled.")
    elif outcome.winner is fighter:
        if outcome.dodged:
            lines.append("**Won** the clash; opponent dodged.")
        else:
            lines.append(f"**Won** — dealt **{outcome.damage:,}** damage.")
            if outcome.raw_damage:
                extra = f"Raw {outcome.raw_damage:,} → final {outcome.damage:,}"
                if outcome.blocked_percent > 0:
                    extra += f" (-{outcome.blocked_percent:.0%} block)"
                lines.append(f"-# {extra}")
    elif outcome.loser is fighter:
        if outcome.dodged:
            lines.append("**Lost** the clash; **dodged** the hit.")
        else:
            lines.append(f"**Lost** — took **{outcome.damage:,}** damage.")
            if outcome.blocked_percent > 0:
                lines.append(f"-# Block reduced the hit by {outcome.blocked_percent:.0%}.")
    if notes:
        lines.append("")
        lines.extend(notes)
    return "\n".join(lines) or "—"


def build_clash_log(
    outcome: ClashOutcome,
    left: FighterState,
    right: FighterState,
    left_card: CombatCard,
    right_card: CombatCard,
) -> str:
    """Legacy single-column log (kept for callers that still want one block)."""
    left_roll = outcome.left_clash_roll or left_roll_display(outcome, left, left_card, right_card)
    right_roll = outcome.right_clash_roll or right_roll_display(outcome, right, left_card, right_card)
    header = build_clash_log_summary(outcome, left, right, left_roll, right_roll)
    left_log = build_player_clash_log(
        left, right, left_card, left_roll, outcome, list(outcome.left_notes or []),
    )
    right_log = build_player_clash_log(
        right, left, right_card, right_roll, outcome, list(outcome.right_notes or []),
    )
    return (
        f"{header}\n\n**{left.member.display_name}**\n{left_log}\n\n"
        f"**{right.member.display_name}**\n{right_log}"
    )


async def send_clash_embed(
    channel: discord.abc.Messageable,
    clash_number: int,
    left: FighterState,
    right: FighterState,
    left_card: CombatCard,
    right_card: CombatCard,
    outcome: ClashOutcome,
    *,
    title_prefix: str = "",
) -> discord.Message:
    left_roll = outcome.left_clash_roll or left_roll_display(outcome, left, left_card, right_card)
    right_roll = outcome.right_clash_roll or right_roll_display(outcome, right, left_card, right_card)
    title = f"{title_prefix}Clash {clash_number}".strip()
    if outcome.winner is None:
        colour = discord.Colour.dark_grey()
    elif outcome.dodged:
        colour = discord.Colour.blurple()
    else:
        colour = discord.Colour.red()

    panel_embed = discord.Embed(title=title, colour=colour)
    left_file, left_avatar = fighter_avatar_attachment(left, prefix=f"clash{clash_number}_left")
    right_file, right_avatar = fighter_avatar_attachment(right, prefix=f"clash{clash_number}_right")
    if left_avatar:
        panel_embed.set_author(name=left.member.display_name, icon_url=left_avatar)
    if right_avatar:
        panel_embed.set_thumbnail(url=right_avatar)
    panel_embed.add_field(
        name=left.member.display_name,
        value=truncate_embed_text(build_fighter_panel(left, left_card, left_roll), 1024),
        inline=True,
    )
    panel_embed.add_field(
        name=right.member.display_name,
        value=truncate_embed_text(build_fighter_panel(right, right_card, right_roll), 1024),
        inline=True,
    )

    pages_embed = discord.Embed(title="Pages", colour=colour)
    pages_embed.add_field(
        name=left_card.name,
        value=truncate_embed_text(build_pages_field(left_card, left, left_roll), 1024),
        inline=True,
    )
    pages_embed.add_field(
        name=right_card.name,
        value=truncate_embed_text(build_pages_field(right_card, right, right_roll), 1024),
        inline=True,
    )

    files = [file for file in (left_file, right_file) if file is not None]
    art_embeds: List[discord.Embed] = []
    pages_filename = f"clash_{clash_number}_pages.jpg"
    pages_file = build_clash_pages_composite(
        left_card,
        right_card,
        filename=pages_filename,
        thumb_height=160,
    )
    if pages_file is not None:
        pages_embed.set_image(url=f"attachment://{pages_filename}")
        files.append(pages_file)
    else:
        left_art_embed, left_art_file = build_clash_page_art_embed(
            left_card,
            filename_prefix=f"clash_{clash_number}_left",
            colour=colour,
        )
        right_art_embed, right_art_file = build_clash_page_art_embed(
            right_card,
            filename_prefix=f"clash_{clash_number}_right",
            colour=colour,
        )
        art_embeds.extend([left_art_embed, right_art_embed])
        files.extend(file for file in (left_art_file, right_art_file) if file is not None)

    log_embed = discord.Embed(
        title="Combat Log",
        description=truncate_embed_text(
            build_clash_log_summary(outcome, left, right, left_roll, right_roll),
            4000,
        ),
        colour=colour,
    )
    log_embed.add_field(
        name=left.member.display_name,
        value=truncate_embed_text(
            build_player_clash_log(
                left, right, left_card, left_roll, outcome, list(outcome.left_notes or []),
            ),
            1024,
        ),
        inline=True,
    )
    log_embed.add_field(
        name=right.member.display_name,
        value=truncate_embed_text(
            build_player_clash_log(
                right, left, right_card, right_roll, outcome, list(outcome.right_notes or []),
            ),
            1024,
        ),
        inline=True,
    )

    embeds = [panel_embed, pages_embed, *art_embeds, log_embed]
    await discover_combat_notes(left, right, left_card, right_card)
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
    try:
        npc_index = list(PVE_NPCS).index(spec.key)
    except ValueError:
        npc_index = abs(hash(spec.key)) % 10_000
    member = _PvEMember(spec.name, guild, -1000 - npc_index)
    weapon = WEAPONS_BY_ID[spec.weapon_id]
    outfit = OUTFITS_BY_ID[spec.outfit_id]
    player = {
        "rank": spec.rank, "weapon_id": spec.weapon_id, "outfit_id": spec.outfit_id,
        "trait_name": "", "passive_name": weapon.passive_name, "passive_description": weapon.passive_description,
        "hp": spec.max_hp, "max_hp": spec.max_hp,
    }
    draw = list(spec.deck)
    for sid in weapon_signature_ids(weapon):
        if sid not in draw:
            draw.append(sid)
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
    if f.outfit.outfit_id == JACK_OUTFIT_ID or f.weapon.weapon_id == JACK_WEAPON_ID:
        f.ammo_fragile = max(f.ammo_fragile, 2)
        f.ammo_burn = max(f.ammo_burn, 2)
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


async def build_fighter(
    member: discord.Member,
    mode: str,
    *,
    player: Optional[dict] = None,
    stored_deck: Optional[List[str]] = None,
) -> FighterState:
    player = dict(player) if player is not None else await get_player(member)
    stored_deck = list(stored_deck) if stored_deck is not None else await get_deck(member)
    deck = locked_deck_for_player(player, stored_deck)
    grey_active = str(player["rank"]) == "S" and len(deck) == len(FINN_GREY_DECK) and set(deck) == set(FINN_GREY_DECK)
    player["grey_mediocracy_active"] = grey_active
    base_max_hp = int(player["max_hp"])
    weapon = weapon_for_player(player)
    outfit = outfit_for_player(player)
    bonus_hp = max(0, round(base_max_hp * outfit.max_hp_bonus_percent))
    implant_hp = player_implant_hp_bonus(player)
    max_hp = base_max_hp + bonus_hp + implant_hp
    base_current_hp = base_max_hp if mode == "spar" else int(player["hp"])
    starting_hp = min(max_hp, base_current_hp + bonus_hp + implant_hp)
    healable_hp_cap = max_hp if outfit.bonus_hp_healable else base_max_hp + implant_hp
    if outfit.outfit_id == "yujin_exhausted_coat":
        # Canonical Extreme Fatigue: Yujin starts at 25% HP. The huge reserve max HP
        # remains visible for low-HP scaling, but healing cannot exceed the battle's
        # initial exhausted HP. This is battle-local; changing decks/gear never edits
        # the saved persistent HP by itself.
        starting_hp = max(1, math.ceil(base_max_hp * 0.25))
        healable_hp_cap = starting_hp
    draw_pile = deck[:]
    skip_signatures = {
        BLACK_SILENCE_WEAPON_ID, AGNA_WEAPON_ID, RITA_WEAPON_ID, KAYSEY_WEAPON_ID,
        "esther_proxy_blade", "hubert_proxy_gauntlets",
    }
    if weapon.weapon_id not in skip_signatures:
        for sid in weapon_signature_ids(weapon):
            if sid not in draw_pile:
                draw_pile.append(sid)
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
    apply_fighter_implants(fighter, player)
    fighter.grey_mediocracy = grey_active
    if grey_active:
        update_grey_mediocracy_state(fighter)
    if any(has_trait(fighter, name) for name in ("Unpaid Hana Intern", "Emergency Quartermaster")):
        restore_light(fighter, 1)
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
    if outfit.outfit_id == JACK_OUTFIT_ID or weapon.weapon_id == JACK_WEAPON_ID:
        fighter.ammo_fragile = max(fighter.ammo_fragile, 2)
        fighter.ammo_burn = max(fighter.ammo_burn, 2)
    if any(has_trait(fighter, name) for name in ("Thumb Ammunition Clerk", "Capo Ammunition Doctrine")):
        fighter.ammo_fragile += 1
        fighter.ammo_burn += 1
    if rexiniu_build_active(fighter):
        fighter.rhino_marks = 2
        fighter.ammo_fragile = max(fighter.ammo_fragile, 2)
        fighter.ammo_burn = max(fighter.ammo_burn, 2)
    if charge_build_active(fighter):
        fighter.charge = 2 if has_trait(fighter, "WARP Battery Technician") else 0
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
    fighter.raid_dialogues = await get_player_dialogues(member)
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
        if has_trait(left, "Unpaid Hana Intern"):
            left_reward += 1
        if has_trait(right, "Unpaid Hana Intern"):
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
            f"\n\n🏆 **Arena XP:** {left.member.mention} **+{left_delta}** (net {left_xp['net_xp']:+,}"
            f"{arena_rank_change_text(left_xp)}); "
            f"{right.member.mention} **+{right_delta}** (net {right_xp['net_xp']:+,}"
            f"{arena_rank_change_text(right_xp)})."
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
            f"(net {winner_xp['net_xp']:+,}{arena_rank_change_text(winner_xp)}); "
            f"{loser.member.mention} **{loser_delta:+,} XP** "
            f"(net {loser_xp['net_xp']:+,}{arena_rank_change_text(loser_xp)})."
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


def fighter_is_down(fighter: FighterState, mode: str) -> bool:
    return fighter.hp <= minimum_hp_for_mode(fighter, mode)


def team_living(fighters: List[FighterState], mode: str) -> List[FighterState]:
    return [f for f in fighters if not fighter_is_down(f, mode)]


def preferred_team_opponent(
    fighter: FighterState,
    enemies: List[FighterState],
) -> FighterState:
    living = enemies
    if not living:
        return enemies[0]
    return min(living, key=lambda e: (e.hp / max(1, e.max_hp), e.hp, e.member.id))


def expected_page_damage(
    attacker: FighterState,
    defender: FighterState,
    card: CombatCard,
    guild_id: int,
) -> float:
    """Relative damage score for 2v1 clash-priority pairing (pre-block/dodge)."""
    damage_rank = "S" if card_has_tag(card, "s_rank_damage") else attacker.rank
    min_damage, max_damage = RANK_DAMAGE[damage_rank]
    mid = (min_damage + max_damage) / 2.0
    multiplier = card.damage_multiplier
    multiplier *= trait_damage_multiplier(attacker, defender, guild_id, card)
    multiplier *= weapon_damage_multiplier(attacker, defender, card)
    multiplier *= implant_outgoing_damage_mult(attacker)
    multiplier *= trait_incoming_multiplier(defender)
    return mid * multiplier


def apply_free_page_hit(
    attacker: FighterState,
    defender: FighterState,
    attack_card: CombatCard,
    defend_card: CombatCard,
    mode: str,
    guild_id: int,
) -> Tuple[int, bool, float, List[str]]:
    """2v1 leftover page: no clash, but dodge/block/armour still apply."""
    notes: List[str] = []
    notes.append(
        f"🎯 **Free page** from {attacker.member.display_name}'s **{attack_card.name}** "
        f"(no clash — dodge and defence still apply)."
    )
    effective_attack = apply_card_on_use(attacker, defender, attack_card, notes, mode)
    apply_pre_clash_bleed(attacker, effective_attack, mode, notes)
    apply_fairy_wound(attacker, effective_attack, mode, notes)

    ranged_immune_hit = card_has_tag(effective_attack, "ranged") and ranged_page_immunity(defender)
    dodge_chance = min(
        0.80,
        defend_card.dodge_percent
        + trait_dodge_bonus(defender, defend_card, guild_id)
        + outfit_dodge_bonus(defender, attacker)
        + defender.temporary_dodge_bonus,
    )
    if card_has_tag(effective_attack, "evade_pierce_25"):
        dodge_chance = max(0.0, dodge_chance - 0.25)
    if card_has_tag(effective_attack, "no_dodge") or attack_card.card_id == "boundary_of_death":
        true_evade = kaysey_true_evade_chance(defender, dodge_chance)
        dodge_chance = true_evade
        if dodge_chance <= 0:
            notes.append("🎯 **Anti-Dodge:** this free page cannot be evaded.")
        else:
            notes.append(
                f"✨ **True Evade:** free page retains **{dodge_chance:.0%}** True Evade against anti-Dodge."
            )

    dodged = False if ranged_immune_hit else (random.random() < dodge_chance)
    blocked_percent = 0.0
    actual_damage = 0
    if dodged:
        notes.append(
            f"💨 {defender.member.display_name} dodged the free page ({dodge_chance:.0%} chance)."
        )
        apply_on_successful_dodge(defender, attacker, notes)
    else:
        damage_rank = "S" if card_has_tag(effective_attack, "s_rank_damage") else attacker.rank
        min_damage, max_damage = RANK_DAMAGE[damage_rank]
        base_damage = random.randint(min_damage, max_damage)
        multiplier = effective_attack.damage_multiplier
        multiplier *= trait_damage_multiplier(attacker, defender, guild_id, effective_attack)
        multiplier *= weapon_damage_multiplier(attacker, defender, effective_attack)
        multiplier *= implant_outgoing_damage_mult(attacker)
        multiplier *= trait_incoming_multiplier(defender)
        multiplier *= 1.0 + attacker.temporary_damage_bonus
        if (not ranged_immune_hit) and attacker.next_damage_bonus > 0:
            multiplier *= 1.0 + attacker.next_damage_bonus
            notes.append(
                f"⬆️ {attacker.member.display_name} consumed a +{attacker.next_damage_bonus:.0%} attack bonus."
            )
            attacker.next_damage_bonus = 0.0
        if (not ranged_immune_hit) and defender.fragile > 0:
            fragile_before = defender.fragile
            defender.fragile = decay_status_stack(fragile_before)
            notes.append(
                f"{STATUS_ICONS['fragile']} Fragile applied ×{fragile_damage_multiplier(fragile_before):.0%} "
                f"after other damage modifiers (and cut Block by {10 * fragile_before}%) "
                f"and decayed {fragile_before} → {defender.fragile}."
            )
        else:
            fragile_before = 0
        blocked_percent = combat_block_percent(defender, defend_card, attacker)
        if (not ranged_immune_hit) and defender.next_block_bonus > 0:
            defender.next_block_bonus = 0.0
        blocked_percent, prot_dr = apply_incoming_hit_mitigation(
            defender,
            blocked_percent,
            fragile_stacks=fragile_before,
            mutate=(not ranged_immune_hit),
        )
        raw = max(1, round(base_damage * multiplier))
        raw = apply_fragile_to_damage(raw, fragile_before)
        mitigated = mitigated_direct_damage(raw, blocked_percent, prot_dr)
        if ranged_immune_hit:
            notes.append("🎧 **Ranged Immunity:** the free ranged page dealt no direct damage.")
            actual_damage = 0
        else:
            actual_damage = inflict_fighter_damage(
                defender,
                mitigated,
                mode,
                notes,
                f"Free page — {attack_card.name}",
                direct=True,
            )
            notes.append(
                f"💥 Free page hit for **{actual_damage:,}** "
                f"(Block {blocked_percent:.0%}"
                + (f", Protection {prot_dr:.0%}" if prot_dr > 0 else "")
                + " from defending page + armour)."
            )
            apply_on_hit_effects(attacker, defender, attack_card, mode, notes)

    apply_burn_tick(attacker, mode, notes)
    apply_bleed_tick(attacker, mode, notes)
    apply_fairy_tick(attacker, mode, notes)
    finish_clash_state(attacker)
    decay_chill_turn(attacker, notes)
    return actual_damage, dodged, blocked_percent, notes


async def send_team_round_embed(
    channel: discord.abc.Messageable,
    round_number: int,
    lines: List[str],
    fighters: List[FighterState],
) -> discord.Message:
    embed = discord.Embed(
        title=f"2v2 Round {round_number}",
        description="\n\n".join(lines),
        colour=discord.Colour.dark_gold(),
    )
    for fighter in fighters:
        embed.add_field(
            name=fighter.member.display_name,
            value=fighter_status_line(fighter),
            inline=True,
        )
    return await channel.send(embed=embed)


async def finalize_team_battle(
    channel: discord.abc.Messageable,
    team_a: List[FighterState],
    team_b: List[FighterState],
    mode: str,
    clashes: int,
) -> discord.Message:
    a_hp = sum(max(0, f.hp) for f in team_a)
    b_hp = sum(max(0, f.hp) for f in team_b)
    a_down = all(fighter_is_down(f, mode) for f in team_a)
    b_down = all(fighter_is_down(f, mode) for f in team_b)

    if a_down and b_down:
        winners, losers = None, None
    elif a_down and not b_down:
        winners, losers = team_b, team_a
    elif b_down and not a_down:
        winners, losers = team_a, team_b
    elif a_hp == b_hp:
        winners, losers = None, None
    elif a_hp > b_hp:
        winners, losers = team_a, team_b
    else:
        winners, losers = team_b, team_a

    if winners is None and a_down and b_down:
        result_was_mutual_wipe = True
    else:
        result_was_mutual_wipe = False

    all_fighters = team_a + team_b
    reward_lines: List[str] = []
    if mode == "spar":
        for fighter in all_fighters:
            amount = random.randint(SPAR_REWARD_MIN, SPAR_REWARD_MAX)
            if has_trait(fighter, "Unpaid Hana Intern"):
                amount += 1
            balance = await add_reroll_credits(fighter.member, amount)
            reward_lines.append(
                f"🎟️ {fighter.member.mention} earned **{amount} Pool Ticket(s)** (balance: {balance})."
            )
    else:
        def persistent_result_hp(fighter: FighterState) -> int:
            if fighter.outfit.outfit_id == "yujin_exhausted_coat":
                battle_damage = max(0, fighter.battle_start_hp - max(0, fighter.hp))
                return max(0, fighter.persistent_hp_start - battle_damage)
            return fighter.hp

        for fighter in all_fighters:
            await set_player_hp(fighter.member, persistent_result_hp(fighter))
        if mode == "battle":
            for fighter in all_fighters:
                amount = random.randint(BATTLE_POOL_REWARD_MIN, BATTLE_POOL_REWARD_MAX)
                balance = await add_reroll_credits(fighter.member, amount)
                unique_text = ""
                if random.random() < BATTLE_UNIQUE_TICKET_CHANCE:
                    ubal = await add_unique_tickets(fighter.member, 1)
                    unique_text = f" + **1 Unique Ticket** (unique: {ubal})"
                reward_lines.append(
                    f"🎟️ {fighter.member.mention}: **{amount} Pool Tickets** (balance: {balance}){unique_text}"
                )
        else:
            for fighter in all_fighters:
                amount = random.randint(DEATHMATCH_POOL_REWARD_MIN, DEATHMATCH_POOL_REWARD_MAX)
                balance = await add_reroll_credits(fighter.member, amount)
                ubal = await add_unique_tickets(fighter.member, DEATHMATCH_UNIQUE_REWARD)
                reward_lines.append(
                    f"☠️ {fighter.member.mention}: **{amount} Pool Tickets** + **1 Unique Ticket** "
                    f"(balances: {balance}/{ubal})"
                )

    xp_lines: List[str] = []
    if winners is None:
        if mode == "spar":
            delta = SPAR_DRAW_XP
        elif mode == "battle":
            delta = BATTLE_DRAW_XP
        else:
            delta = 0
        for fighter in all_fighters:
            stats = await record_arena_xp_result(fighter.member, delta, mode, "draw")
            xp_lines.append(
                f"{fighter.member.mention} **+{delta}** (net {stats['net_xp']:+,}{arena_rank_change_text(stats)})"
            )
    else:
        if mode == "spar":
            win_delta, loss_delta = SPAR_WINNER_XP, SPAR_LOSER_XP
        elif mode == "battle":
            win_delta, loss_delta = BATTLE_WINNER_XP, BATTLE_LOSER_XP
        else:
            win_delta, loss_delta = DEATHMATCH_XP_TRANSFER, -DEATHMATCH_XP_TRANSFER
        for fighter in winners:
            stats = await record_arena_xp_result(fighter.member, win_delta, mode, "win")
            xp_lines.append(
                f"{fighter.member.mention} **{win_delta:+,} XP** (net {stats['net_xp']:+,}{arena_rank_change_text(stats)})"
            )
        for fighter in losers or []:
            stats = await record_arena_xp_result(fighter.member, loss_delta, mode, "loss")
            xp_lines.append(
                f"{fighter.member.mention} **{loss_delta:+,} XP** (net {stats['net_xp']:+,}{arena_rank_change_text(stats)})"
            )

    knockout_text = ""
    if mode == "deathmatch":
        for fighter in all_fighters:
            if fighter.hp > 0:
                continue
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
                reason="Defeated in a 2v2 deathmatch",
            )
            if success:
                knockout_text += (
                    f"\n☠️ {fighter.member.mention} reached **0 HP**, was muted for "
                    "**5 minutes**, and will recover only after the timer ends."
                )
            else:
                knockout_text += f"\n⚠️ Could not complete knockout: {error}"

    team_a_line = " / ".join(
        f"{f.member.display_name} {f.hp:,}/{f.max_hp:,}" for f in team_a
    )
    team_b_line = " / ".join(
        f"{f.member.display_name} {f.hp:,}/{f.max_hp:,}" for f in team_b
    )
    if winners is None:
        title = "2v2 battle ended in a draw"
        if result_was_mutual_wipe:
            result_line = "Both teams were wiped."
        else:
            result_line = "Both teams finished with equal combined HP."
        colour = discord.Colour.dark_grey()
    else:
        names = " & ".join(f.member.display_name for f in winners)
        title = f"{names} win"
        if mode == "battle":
            result_line = "The controlled 2v2 stopped when one team hit the 50% HP safety limit."
        elif mode == "spar":
            result_line = "The 2v2 spar used temporary HP; nobody's real HP was damaged."
        else:
            result_line = "One team was defeated in the 2v2 deathmatch."
        colour = discord.Colour.gold()

    embed = discord.Embed(
        title=title,
        description=(
            f"{result_line}\n\n"
            f"**Rounds:** {clashes}\n"
            f"**Team A:** {team_a_line}\n"
            f"**Team B:** {team_b_line}"
            f"{knockout_text}\n\n"
            + "\n".join(reward_lines)
            + "\n\n🏆 **Arena XP:** "
            + "; ".join(xp_lines)
        ),
        colour=colour,
    )
    embed.set_footer(
        text=f"This battle log will be cleared in {BATTLE_CLEANUP_DELAY} seconds."
    )
    return await channel.send(embed=embed)


async def run_team_battle(
    channel: discord.abc.Messageable,
    challenger: discord.Member,
    ally: discord.Member,
    enemy1: discord.Member,
    enemy2: discord.Member,
    mode: str,
    challenge_message: Optional[discord.Message] = None,
) -> None:
    team_a = [
        await build_fighter(challenger, mode),
        await build_fighter(ally, mode),
    ]
    team_b = [
        await build_fighter(enemy1, mode),
        await build_fighter(enemy2, mode),
    ]
    all_fighters = team_a + team_b
    battle_messages: List[discord.Message] = []
    if challenge_message is not None:
        battle_messages.append(challenge_message)

    mode_titles = {
        "spar": "Friendly Spar 2v2",
        "battle": "Controlled Battle 2v2",
        "deathmatch": "Deathmatch 2v2",
    }
    description = (
        f"**Team A:** {challenger.mention} & {ally.mention}\n"
        f"**Team B:** {enemy1.mention} & {enemy2.mention}\n\n"
        "Each round, every living fighter plays a page. Full 2v2 pairs **highest clash roll "
        "vs highest clash roll** across teams, then the remaining pair. "
        "If only one fighter remains on a team, they clash the enemy page with the **highest "
        "expected damage**; the other enemy page is a **free hit** (no clash, but dodge and "
        "defence from the defending page and armour still apply)."
    )
    if mode == "spar":
        description += "\nTemporary HP. Each participant earns 1–2 Pool Tickets."
    elif mode == "battle":
        description += "\nReal HP; fighters cannot fall below 50% max HP."
    else:
        description += "\nReal HP. Reaching 0 HP causes the normal five-minute defeat mute."

    start_embed = discord.Embed(
        title=mode_titles[mode],
        description=description,
        colour=discord.Colour.dark_red() if mode == "deathmatch" else discord.Colour.dark_gold(),
    )
    for label, roster in (("Team A", team_a), ("Team B", team_b)):
        start_embed.add_field(
            name=label,
            value="\n".join(
                f"**{f.member.display_name}** — {f.rank} | {f.hp:,}/{f.max_hp:,} HP\n"
                f"Weapon: {f.weapon.name} | Outfit: {f.outfit.name}"
                for f in roster
            ),
            inline=False,
        )
    start_embed.set_footer(
        text=f"The complete battle log will disappear {BATTLE_CLEANUP_DELAY} seconds after the result."
    )
    battle_messages.append(await channel.send(embed=start_embed))

    guild_id = challenger.guild.id
    rounds = 0
    while rounds < BATTLE_MAX_CLASHES:
        living_a = team_living(team_a, mode)
        living_b = team_living(team_b, mode)
        if not living_a or not living_b:
            break
        rounds += 1
        round_lines: List[str] = []

        # --- 1v1 leftover ---
        if len(living_a) == 1 and len(living_b) == 1:
            left, right = living_a[0], living_b[0]
            left_card = choose_combat_card(left, right)
            right_card = choose_combat_card(right, left)
            outcome = resolve_clash(left, right, left_card, right_card, mode, guild_id)
            if outcome.winner is None:
                summary = (
                    f"**{left.member.display_name}** `{left_card.name}` ({outcome.attacker_roll}) vs "
                    f"**{right.member.display_name}** `{right_card.name}` ({outcome.defender_roll}) — draw."
                )
            elif outcome.dodged:
                summary = (
                    f"**{outcome.winner.member.display_name}** won vs "
                    f"**{outcome.loser.member.display_name}**, but the attack was dodged."
                )
            else:
                summary = (
                    f"**{outcome.winner.member.display_name}** won vs "
                    f"**{outcome.loser.member.display_name}** for **{outcome.damage:,}** damage."
                )
            note_text = format_team_clash_notes(outcome, left, right, limit=8)
            round_lines.append(f"**1v1 pairing**\n{summary}\n{note_text}".strip())
            header = await send_team_round_embed(channel, rounds, round_lines, all_fighters)
            battle_messages.append(header)
            clash_msg = await send_clash_embed(
                channel, rounds, left, right, left_card, right_card, outcome
            )
            battle_messages.append(clash_msg)
            await asyncio.sleep(BATTLE_MESSAGE_DELAY)
            continue

        # --- full 2v2: pair by clash rolls ---
        if len(living_a) >= 2 and len(living_b) >= 2:
            entries_a = []
            entries_b = []
            for fighter in living_a:
                opp = preferred_team_opponent(fighter, living_b)
                card = choose_combat_card(fighter, opp)
                die = clash_die_roll(fighter, card)
                roll = compute_clash_roll(fighter, card, opp, guild_id, die_override=die)
                entries_a.append((fighter, card, die, roll, opp))
            for fighter in living_b:
                opp = preferred_team_opponent(fighter, living_a)
                card = choose_combat_card(fighter, opp)
                die = clash_die_roll(fighter, card)
                roll = compute_clash_roll(fighter, card, opp, guild_id, die_override=die)
                entries_b.append((fighter, card, die, roll, opp))
            entries_a.sort(key=lambda e: (-e[3], e[0].member.id))
            entries_b.sort(key=lambda e: (-e[3], e[0].member.id))
            pairs = [(entries_a[0], entries_b[0]), (entries_a[1], entries_b[1])]
            for idx, (ea, eb) in enumerate(pairs, start=1):
                fa, ca, da, ra, _ = ea
                fb, cb, db, rb, _ = eb
                outcome = resolve_clash(
                    fa, fb, ca, cb, mode, guild_id, left_die=da, right_die=db
                )
                label = "Strongest rolls" if idx == 1 else "Remaining pair"
                if outcome.winner is None:
                    body = (
                        f"**{fa.member.display_name}** `{ca.name}` (roll {ra}) vs "
                        f"**{fb.member.display_name}** `{cb.name}` (roll {rb}) — cancelled."
                    )
                elif outcome.dodged:
                    body = (
                        f"**{outcome.winner.member.display_name}** beat "
                        f"**{outcome.loser.member.display_name}** on rolls "
                        f"({ra} vs {rb}), but the hit was dodged."
                    )
                else:
                    body = (
                        f"**{outcome.winner.member.display_name}** beat "
                        f"**{outcome.loser.member.display_name}** "
                        f"(rolls {ra} vs {rb}) for **{outcome.damage:,}** damage."
                    )
                notes = format_team_clash_notes(outcome, fa, fb, limit=6)
                round_lines.append(f"**{label}**\n{body}\n{notes}".strip())
                clash_msg = await send_clash_embed(
                    channel, rounds, fa, fb, ca, cb, outcome
                )
                battle_messages.append(clash_msg)
            battle_messages.append(
                await send_team_round_embed(channel, rounds, round_lines, all_fighters)
            )
            await asyncio.sleep(BATTLE_MESSAGE_DELAY)
            continue

        # --- 2v1: clash vs highest expected damage; other page free-hits ---
        if len(living_a) == 1:
            singleton = living_a[0]
            attackers = living_b
        else:
            singleton = living_b[0]
            attackers = living_a

        singleton_focus = preferred_team_opponent(singleton, attackers)
        singleton_card = choose_combat_card(singleton, singleton_focus)
        attacker_plays = []
        for atk in attackers:
            card = choose_combat_card(atk, singleton)
            score = expected_page_damage(atk, singleton, card, guild_id)
            die = clash_die_roll(atk, card)
            roll = compute_clash_roll(atk, card, singleton, guild_id, die_override=die)
            attacker_plays.append((atk, card, score, die, roll))
        attacker_plays.sort(key=lambda e: (-e[2], -e[4], e[0].member.id))
        top_atk, top_card, top_score, top_die, top_roll = attacker_plays[0]
        free_atk, free_card, free_score, _, _ = attacker_plays[1]

        sing_die = clash_die_roll(singleton, singleton_card)
        sing_roll = compute_clash_roll(
            singleton, singleton_card, top_atk, guild_id, die_override=sing_die
        )
        outcome = resolve_clash(
            singleton,
            top_atk,
            singleton_card,
            top_card,
            mode,
            guild_id,
            left_die=sing_die,
            right_die=top_die,
        )
        if outcome.winner is None:
            clash_body = (
                f"Clash vs damage page **{top_card.name}** (score {top_score:.0f}) — cancelled "
                f"(rolls {sing_roll} vs {top_roll})."
            )
        elif outcome.dodged:
            clash_body = (
                f"**{outcome.winner.member.display_name}** won the damage-priority clash "
                f"vs **{top_card.name}**, but the attack was dodged."
            )
        else:
            clash_body = (
                f"**{outcome.winner.member.display_name}** won the damage-priority clash "
                f"vs **{top_card.name}** for **{outcome.damage:,}** damage."
            )
        round_lines.append(
            f"**2v1 damage-priority clash**\n{clash_body}\n"
            + format_team_clash_notes(outcome, singleton, top_atk, limit=6)
        )
        clash_msg = await send_clash_embed(
            channel, rounds, singleton, top_atk, singleton_card, top_card, outcome
        )
        battle_messages.append(clash_msg)

        if not fighter_is_down(singleton, mode):
            dmg, dodged, block_pct, free_notes = apply_free_page_hit(
                free_atk, singleton, free_card, singleton_card, mode, guild_id
            )
            if dodged:
                free_body = (
                    f"**{free_atk.member.display_name}**'s `{free_card.name}` free page was dodged."
                )
            else:
                free_body = (
                    f"**{free_atk.member.display_name}**'s `{free_card.name}` free page dealt "
                    f"**{dmg:,}** damage (Block {block_pct:.0%}; damage score {free_score:.0f})."
                )
            round_lines.append(
                f"**2v1 free page**\n{free_body}\n" + "\n".join(free_notes[:6])
            )
        else:
            # Singleton already down — still finish the free attacker's staged card.
            apply_card_on_use(free_atk, singleton, free_card, [], mode)
            finish_clash_state(free_atk)
            round_lines.append(
                f"**2v1 free page**\n`{free_card.name}` was unused because "
                f"{singleton.member.display_name} was already defeated."
            )

        battle_messages.append(
            await send_team_round_embed(channel, rounds, round_lines, all_fighters)
        )
        await asyncio.sleep(BATTLE_MESSAGE_DELAY)

    battle_messages.append(
        await finalize_team_battle(channel, team_a, team_b, mode, rounds)
    )
    asyncio.create_task(delete_battle_messages_later(battle_messages))


async def start_accepted_team_battle(
    interaction: discord.Interaction,
    challenge: TeamBattleChallenge,
) -> None:
    guild = interaction.guild
    if guild is None:
        clear_team_battle_reservations(challenge)
        return

    challenger = guild.get_member(challenge.challenger_id)
    ally = guild.get_member(challenge.ally_id)
    enemy1 = guild.get_member(challenge.enemy1_id)
    enemy2 = guild.get_member(challenge.enemy2_id)
    channel = guild.get_channel(challenge.channel_id) or interaction.channel
    clear_team_battle_reservations(challenge)

    if None in (challenger, ally, enemy1, enemy2) or channel is None:
        if interaction.channel is not None:
            await interaction.channel.send(
                "The 2v2 battle could not start because a participant or channel disappeared."
            )
        return

    members = (challenger, ally, enemy1, enemy2)
    if not await acquire_combat_locks(guild.id, [member.id for member in members]):
        await channel.send("One of those members already has an active battle.")
        return
    for member in members:
        active_battle_users.add(battle_user_key(guild.id, member.id))
    try:
        await run_team_battle(
            channel,
            challenger,
            ally,
            enemy1,
            enemy2,
            challenge.mode,
            challenge_message=interaction.message,
        )
    except Exception as exc:
        await channel.send(
            f"⚠️ The automatic 2v2 battle stopped because of an error: "
            f"`{type(exc).__name__}: {exc}`"
        )
        raise
    finally:
        for member in members:
            active_battle_users.discard(battle_user_key(guild.id, member.id))
        await release_combat_locks(guild.id, [member.id for member in members])


async def create_team_battle_challenge(
    ctx: commands.Context,
    ally: discord.Member,
    enemy1: discord.Member,
    enemy2: discord.Member,
    mode: str,
) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    participants = [ctx.author, ally, enemy1, enemy2]
    if any(m.bot for m in participants):
        await ctx.send("Bots cannot participate in this battle system.")
        return
    ids = [m.id for m in participants]
    if len(set(ids)) != 4:
        await ctx.send("A 2v2 fight needs four distinct members: you, one ally, and two enemies.")
        return

    keys = [battle_user_key(ctx.guild.id, m.id) for m in participants]
    if any(k in active_battle_users or k in pending_battle_users for k in keys):
        await ctx.send("One of those members already has an active or pending battle.")
        return
    if await any_combat_locks_held(ctx.guild.id, [m.id for m in participants]):
        await ctx.send("One of those members already has an active or pending battle.")
        return

    players = []
    for member in participants:
        player = await get_player(member)
        players.append((member, player))
        if player["knocked_out_until"] is not None:
            await ctx.send(
                "A defeated member cannot enter a battle until their recovery timer ends."
            )
            return
    if mode == "battle":
        for member, player in players:
            if int(player["hp"]) <= math.ceil(int(player["max_hp"]) * 0.50):
                await ctx.send(
                    f"{member.mention} must be above **50% HP** before starting a controlled 2v2 battle."
                )
                return

    challenge = TeamBattleChallenge(
        guild_id=ctx.guild.id,
        channel_id=ctx.channel.id,
        challenger_id=ctx.author.id,
        ally_id=ally.id,
        enemy1_id=enemy1.id,
        enemy2_id=enemy2.id,
        mode=mode,
        created_at=time.time(),
    )
    for key in keys:
        pending_battle_users.add(key)

    labels = {
        "spar": "a friendly 2v2 spar",
        "battle": "a controlled 2v2 battle to 50% HP",
        "deathmatch": "a 2v2 deathmatch",
    }
    view = TeamBattleChallengeView(challenge)
    message = await ctx.send(
        f"⚔️ {enemy1.mention} {enemy2.mention} — {ctx.author.mention} and {ally.mention} "
        f"challenged your team to **{labels[mode]}**.\n"
        f"**Any one enemy** may Accept. An enemy or the challenger may Decline. "
        f"Expires in {BATTLE_CHALLENGE_TIMEOUT} seconds.",
        view=view,
        allowed_mentions=discord.AllowedMentions(users=True),
    )
    view.message = message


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
            f"Traits: {' / '.join(equipped_trait_names(left.player)) or left.player['trait_name']}\n"
            f"Weapon: {left.weapon.name}\nOutfit: {left.outfit.name}"
        ),
    )
    start_embed.add_field(
        name=target.display_name,
        value=(
            f"{right.rank} Rank | {right.hp:,}/{right.max_hp:,} HP\n"
            f"Traits: {' / '.join(equipped_trait_names(right.player)) or right.player['trait_name']}\n"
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

    if not await acquire_combat_locks(guild.id, [challenger.id, target.id]):
        await channel.send("One of those members already has an active battle.")
        return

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
        active_battle_users.discard(battle_user_key(guild.id, challenger.id))
        active_battle_users.discard(battle_user_key(guild.id, target.id))
        await release_combat_locks(guild.id, [challenger.id, target.id])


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
        or await any_combat_locks_held(ctx.guild.id, [ctx.author.id, target.id])
    ):
        await ctx.send("One of those members already has an active or pending battle.")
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


@bot.command(name="spar2")
@commands.guild_only()
async def spar2(
    ctx: commands.Context,
    ally: discord.Member,
    enemy1: discord.Member,
    enemy2: discord.Member,
) -> None:
    await create_team_battle_challenge(ctx, ally, enemy1, enemy2, "spar")


@bot.command(name="battle2")
@commands.guild_only()
async def battle2(
    ctx: commands.Context,
    ally: discord.Member,
    enemy1: discord.Member,
    enemy2: discord.Member,
) -> None:
    await create_team_battle_challenge(ctx, ally, enemy1, enemy2, "battle")


@bot.command(name="deathmatch2", aliases=["deathbattle2"])
@commands.guild_only()
async def deathmatch2(
    ctx: commands.Context,
    ally: discord.Member,
    enemy1: discord.Member,
    enemy2: discord.Member,
) -> None:
    await create_team_battle_challenge(ctx, ally, enemy1, enemy2, "deathmatch")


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
            condition = " | 18 self-Bleed; alternates with Rush Forward"
        shown_unique = card_for_player_preview(unique_card, player)
        lines.append(
            f"`{len(deck)+1:02d}` **{unique_label}** — {shown_unique.cost} Light | Clash {shown_unique.clash_bonus:+d} | "
            f"DMG {shown_unique.damage_multiplier*100:.0f}% | Block {shown_unique.block_percent:.0%} | Evade {shown_unique.dodge_percent:.0%} | CD {card_cooldown_turns(shown_unique)}{condition}\n"
            f"↳ **{shown_unique.passive_name}:** {shown_unique.passive_description}"
        )
        art_entries.append(build_card_art_embed(unique_card, title=f"Weapon Signature — {unique_card.name}", filename_prefix=f"deck_{target.id}_weapon_signature", colour=discord.Colour.gold()))

    extra_shown = {weapon.unique_card_id} if unique_card else set()
    extra_shown.update({LUVRIA_HOPEFUL_TOMORROW_ID, GRANHIER_AZURE_FLAME_ID})
    extra_slot = len(deck) + (1 if unique_card else 0)
    for sid in weapon_signature_ids(weapon):
        if sid in extra_shown or sid not in CARDS_BY_ID:
            continue
        extra_shown.add(sid)
        extra_slot += 1
        extra_card = CARDS_BY_ID[sid]
        shown_extra = card_for_player_preview(extra_card, player)
        lines.append(
            f"`{extra_slot:02d}` **{shown_extra.name}** — {shown_extra.cost} Light | Clash {shown_extra.clash_bonus:+d} | "
            f"DMG {shown_extra.damage_multiplier*100:.0f}% | Block {shown_extra.block_percent:.0%} | Evade {shown_extra.dodge_percent:.0%} | CD {card_cooldown_turns(shown_extra)}\n"
            f"↳ **{shown_extra.passive_name}:** {shown_extra.passive_description}"
        )
        art_entries.append(build_card_art_embed(
            extra_card,
            title=f"Weapon Signature — {extra_card.name}",
            filename_prefix=f"deck_{target.id}_weapon_extra_{sid}",
            colour=discord.Colour.gold(),
        ))
        unique_card = unique_card or extra_card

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


async def build_gear_roll_embed(
    member: discord.Member,
    item_type: str,
    results,
    unique: bool,
    *,
    requested: Optional[int] = None,
    mythical: bool = False,
) -> discord.Embed:
    player = await get_player(member)
    rarity_order = {"Common": 0, "Rare": 1, "Very Rare": 2, "Legendary": 3, "Mythic": 4}
    best = max(results, key=lambda i: (rarity_order.get(i.rarity, 0), rank_index(i.rank)))
    lines = []
    for item in results:
        extra = ""
        unique_card_id = getattr(item, "unique_card_id", None)
        if unique_card_id and unique_card_id in CARDS_BY_ID:
            extra = f" • +{CARDS_BY_ID[unique_card_id].name}"
        lines.append(f"• **{item.rarity} — {item.name}** ({item.rank}){extra}")
    if mythical:
        ticket_name = "Mythical Tickets"
        ticket_value = int(player.get("mythical_tickets") or 0)
        title_prefix = "Mythical "
    elif unique:
        ticket_name = "Unique Tickets"
        ticket_value = int(player["unique_tickets"] or 0)
        title_prefix = "Unique "
    else:
        ticket_name = "Pool Tickets"
        ticket_value = int(player["reroll_credits"] or 0)
        title_prefix = ""
    notice = ""
    if requested is not None and len(results) < requested:
        if mythical:
            notice = (
                f"Rolled **{len(results)}** of {requested} "
                f"(no more unowned Mythic {item_type}s).\n\n"
            )
        else:
            notice = f"Rolled **{len(results)}** of {requested} (not enough tickets).\n\n"
    embed = discord.Embed(
        title=f"{title_prefix}{item_type.title()} Roll ×{len(results)}",
        description=(
            notice
            + "\n".join(lines)
            + f"\n\n⭐ Equipped best result: **{best.name}**\n🎟️ {ticket_name} left: **{ticket_value}**"
        ),
        colour=trait_colour(best.rarity),
    )
    embed.set_footer(text="All results are saved in !inventory.")
    return embed


async def build_trait_roll_embed(
    member: discord.Member,
    results: List[PersonalityTrait],
    unique: bool,
    *,
    requested: Optional[int] = None,
    mythical: bool = False,
) -> discord.Embed:
    player = await get_player(member)
    best = max(results, key=lambda t: list(TRAIT_TIER_WEIGHTS).index(t.tier))
    lines = [f"• **{t.tier} — {t.name}** — {t.passive_name}" for t in results]
    if mythical:
        ticket_name = "Mythical Tickets"
        ticket_value = int(player.get("mythical_tickets") or 0)
        title_prefix = "Mythical "
    elif unique:
        ticket_name = "Unique Tickets"
        ticket_value = int(player["unique_tickets"] or 0)
        title_prefix = "Unique "
    else:
        ticket_name = "Pool Tickets"
        ticket_value = int(player["reroll_credits"] or 0)
        title_prefix = ""
    notice = ""
    if requested is not None and len(results) < requested:
        if mythical:
            notice = (
                f"Rolled **{len(results)}** of {requested} "
                "(no more unowned Mythic traits).\n\n"
            )
        else:
            notice = f"Rolled **{len(results)}** of {requested} (not enough tickets).\n\n"
    embed = discord.Embed(
        title=f"{title_prefix}Trait Roll ×{len(results)}",
        description=(
            notice
            + "\n".join(lines)
            + f"\n\n⭐ Equipped best result: **{best.name}**\n🎟️ {ticket_name} left: **{ticket_value}**"
        ),
        colour=trait_colour(best.tier),
    )
    embed.set_footer(text="Every rolled trait is saved. Use !inventory / !traits to Equip or Read.")
    return embed


async def send_gear_roll_embed(ctx: commands.Context, item_type: str, results, unique: bool) -> None:
    embed = await build_gear_roll_embed(ctx.author, item_type, results, unique, requested=None)
    await ctx.send(embed=embed)


@bot.command(name="rerolltrait", aliases=["rerollpassive", "reroll", "rolltrait"])
@commands.guild_only()
async def rerolltrait_command(ctx: commands.Context, count: int = 1) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    requested = max(1, min(MAX_MULTI_ROLL, count))
    success, best_or_error, results = await roll_traits_for(ctx.author, count=requested, unique=False)
    if not success:
        await ctx.send(best_or_error)
        return
    await ctx.send(embed=await build_trait_roll_embed(ctx.author, results, False, requested=requested))


@bot.command(name="rollweapon", aliases=["weaponroll", "rollwep"])
@commands.guild_only()
async def rollweapon_command(ctx: commands.Context, count: int = 1) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    requested = max(1, min(MAX_MULTI_ROLL, count))
    success, error_or_best, results = await roll_gear_batch(ctx.author, "weapon", count=requested, unique=False)
    if not success:
        await ctx.send(error_or_best)
        return
    await ctx.send(embed=await build_gear_roll_embed(ctx.author, "weapon", results, False, requested=requested))


@bot.command(name="rolloutfit", aliases=["outfitroll", "rollarmor", "rollarmour"])
@commands.guild_only()
async def rolloutfit_command(ctx: commands.Context, count: int = 1) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    requested = max(1, min(MAX_MULTI_ROLL, count))
    success, error_or_best, results = await roll_gear_batch(ctx.author, "outfit", count=requested, unique=False)
    if not success:
        await ctx.send(error_or_best)
        return
    await ctx.send(embed=await build_gear_roll_embed(ctx.author, "outfit", results, False, requested=requested))


@bot.command(name="unique", aliases=["uniqueroll", "rollunique"])
@commands.guild_only()
async def unique_roll_command(ctx: commands.Context, category: str, count: int = 1) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    kind = category.lower().strip()
    requested = max(1, min(MAX_MULTI_ROLL, count))
    if kind in {"weapon", "wep"}:
        success, error_or_best, results = await roll_gear_batch(ctx.author, "weapon", requested, unique=True)
        if not success:
            await ctx.send(error_or_best)
            return
        await ctx.send(embed=await build_gear_roll_embed(ctx.author, "weapon", results, True, requested=requested))
    elif kind in {"outfit", "armor", "armour"}:
        success, error_or_best, results = await roll_gear_batch(ctx.author, "outfit", requested, unique=True)
        if not success:
            await ctx.send(error_or_best)
            return
        await ctx.send(embed=await build_gear_roll_embed(ctx.author, "outfit", results, True, requested=requested))
    elif kind in {"trait", "personality", "passive"}:
        success, best_or_error, results = await roll_traits_for(ctx.author, requested, unique=True)
        if not success:
            await ctx.send(best_or_error)
            return
        await ctx.send(embed=await build_trait_roll_embed(ctx.author, results, True, requested=requested))
    else:
        await ctx.send("Use `!unique weapon [1-10]`, `!unique outfit [1-10]`, or `!unique trait [1-10]`.")


class GachaView(discord.ui.View):
    """Ticket-spend roll panel opened by !gacha."""

    def __init__(self, owner: discord.Member, player: dict):
        super().__init__(timeout=180)
        self.owner = owner
        self.player = player
        self.message: Optional[discord.Message] = None
        self._busy = False

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner.id:
            await interaction.response.send_message(
                "This gacha panel belongs to another player. Use `!gacha` to open your own.",
                ephemeral=True,
            )
            return False
        return True

    def build_embed(self) -> discord.Embed:
        pool = int(self.player.get("reroll_credits") or 0)
        unique = int(self.player.get("unique_tickets") or 0)
        mythical = int(self.player.get("mythical_tickets") or 0)
        embed = discord.Embed(
            title=f"Gacha — {self.owner.display_name}",
            description=(
                "Spend tickets with the buttons below.\n"
                "×10 rolls use as many tickets as you have (up to 10) — they never fail for a short balance.\n"
                "Mythical Tickets only roll Mythic items you do not already own.\n\n"
                f"🎟️ **Pool Tickets:** {pool}\n"
                f"✨ **Unique Tickets:** {unique}\n"
                f"💠 **Mythical Tickets:** {mythical}"
            ),
            colour=discord.Colour.gold(),
        )
        embed.set_footer(text="Results stay in !inventory. Best roll is auto-equipped.")
        return embed

    async def _refresh_player(self) -> None:
        self.player = await get_player(self.owner)

    async def _replace_panel(self, channel: discord.abc.Messageable) -> None:
        await self._refresh_player()
        new_view = GachaView(self.owner, self.player)
        new_message = await channel.send(embed=new_view.build_embed(), view=new_view)
        new_view.message = new_message
        old = self.message
        self.stop()
        if old is not None:
            try:
                await old.delete()
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                pass

    async def _run_roll(
        self,
        interaction: discord.Interaction,
        *,
        kind: str,
        unique: bool,
        count: int,
        mythical: bool = False,
    ) -> None:
        if self._busy:
            await interaction.response.send_message("A roll is already in progress.", ephemeral=True)
            return
        self._busy = True
        await interaction.response.defer()
        if interaction.message is not None:
            self.message = interaction.message
        channel = interaction.channel
        if channel is None:
            self._busy = False
            return
        try:
            if kind == "trait":
                success, message, results = await roll_traits_for(
                    self.owner, count=count, unique=unique, mythical=mythical
                )
                if not success:
                    await interaction.followup.send(message, ephemeral=True)
                    await self._refresh_player()
                    try:
                        await interaction.message.edit(embed=self.build_embed(), view=self)  # type: ignore[union-attr]
                    except (discord.NotFound, discord.HTTPException, AttributeError):
                        pass
                    return
                embed = await build_trait_roll_embed(
                    self.owner, results, unique, requested=count, mythical=mythical
                )
            else:
                success, message, results = await roll_gear_batch(
                    self.owner, kind, count=count, unique=unique, mythical=mythical
                )
                if not success:
                    await interaction.followup.send(message, ephemeral=True)
                    await self._refresh_player()
                    try:
                        await interaction.message.edit(embed=self.build_embed(), view=self)  # type: ignore[union-attr]
                    except (discord.NotFound, discord.HTTPException, AttributeError):
                        pass
                    return
                embed = await build_gear_roll_embed(
                    self.owner, kind, results, unique, requested=count, mythical=mythical
                )
            await channel.send(embed=embed)
            await self._replace_panel(channel)
        finally:
            self._busy = False

    @discord.ui.button(label="Weapon ×10", emoji="⚔️", style=discord.ButtonStyle.primary, row=0)
    async def pool_weapon_10(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="weapon", unique=False, count=10)

    @discord.ui.button(label="Outfit ×10", emoji="🥼", style=discord.ButtonStyle.primary, row=0)
    async def pool_outfit_10(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="outfit", unique=False, count=10)

    @discord.ui.button(label="Trait ×10", emoji="🧬", style=discord.ButtonStyle.primary, row=0)
    async def pool_trait_10(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="trait", unique=False, count=10)

    @discord.ui.button(label="Unique Weapon", emoji="✨", style=discord.ButtonStyle.success, row=1)
    async def unique_weapon_1(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="weapon", unique=True, count=1)

    @discord.ui.button(label="Unique Outfit", emoji="✨", style=discord.ButtonStyle.success, row=1)
    async def unique_outfit_1(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="outfit", unique=True, count=1)

    @discord.ui.button(label="Unique Trait", emoji="✨", style=discord.ButtonStyle.success, row=1)
    async def unique_trait_1(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="trait", unique=True, count=1)

    @discord.ui.button(label="Unique Weapon ×10", emoji="💎", style=discord.ButtonStyle.danger, row=2)
    async def unique_weapon_10(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="weapon", unique=True, count=10)

    @discord.ui.button(label="Unique Outfit ×10", emoji="💎", style=discord.ButtonStyle.danger, row=2)
    async def unique_outfit_10(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="outfit", unique=True, count=10)

    @discord.ui.button(label="Unique Trait ×10", emoji="💎", style=discord.ButtonStyle.danger, row=2)
    async def unique_trait_10(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="trait", unique=True, count=10)

    @discord.ui.button(label="Mythical Weapon", emoji="💠", style=discord.ButtonStyle.secondary, row=3)
    async def mythical_weapon_1(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="weapon", unique=False, count=1, mythical=True)

    @discord.ui.button(label="Mythical Outfit", emoji="💠", style=discord.ButtonStyle.secondary, row=3)
    async def mythical_outfit_1(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="outfit", unique=False, count=1, mythical=True)

    @discord.ui.button(label="Mythical Trait", emoji="💠", style=discord.ButtonStyle.secondary, row=3)
    async def mythical_trait_1(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._run_roll(interaction, kind="trait", unique=False, count=1, mythical=True)

    async def on_timeout(self) -> None:
        for child in self.children:
            child.disabled = True
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


async def send_gacha_view(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    player = await get_player(ctx.author)
    view = GachaView(ctx.author, player)
    message = await ctx.send(embed=view.build_embed(), view=view)
    view.message = message


@bot.command(name="gacha", aliases=["rolls", "rollmenu", "summon"])
@commands.guild_only()
async def gacha_command(ctx: commands.Context) -> None:
    await send_gacha_view(ctx)


class NotesSectionSelect(discord.ui.Select):
    def __init__(self, owner_view: "InventoryView") -> None:
        self.owner_view = owner_view
        options = []
        for key in NOTE_CATEGORIES:
            owned = len(owner_view.discovered.get(key, set()))
            total = catalog_total(key)
            options.append(
                discord.SelectOption(
                    label=NOTE_CATEGORY_LABELS[key],
                    value=key,
                    emoji=NOTE_CATEGORY_ICONS[key],
                    description=f"{owned}/{total} discovered",
                    default=key == owner_view.notes_section,
                )
            )
        super().__init__(
            placeholder="Choose a notes section…",
            min_values=1,
            max_values=1,
            options=options,
            row=1,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        self.owner_view.notes_section = self.values[0]
        self.owner_view.page = 0
        self.owner_view.selected_key = None
        self.owner_view.refresh_components()
        await self.owner_view._present(interaction)


class NotesEntrySelect(discord.ui.Select):
    def __init__(self, owner_view: "InventoryView") -> None:
        self.owner_view = owner_view
        page_entries = owner_view.page_entries()
        options: List[discord.SelectOption] = []
        for entry, _quantity in page_entries:
            rarity = f"{entry.rarity} — " if entry.rarity else ""
            options.append(
                discord.SelectOption(
                    label=f"{rarity}{entry.title}"[:100],
                    value=entry.entry_id[:100],
                    description=str(entry.subtitle)[:100],
                    default=entry.entry_id == owner_view.selected_key,
                )
            )
        if not options:
            options = [
                discord.SelectOption(
                    label="No discovered entries",
                    value="none",
                    description="Find this in gacha or the roguelike first.",
                )
            ]
        super().__init__(
            placeholder="Choose a discovered entry…",
            min_values=1,
            max_values=1,
            options=options,
            disabled=not page_entries,
            row=2,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        selected = self.values[0]
        if selected == "none":
            await interaction.response.defer()
            return
        self.owner_view.selected_key = selected
        self.owner_view.refresh_components()
        await interaction.response.edit_message(
            embed=self.owner_view.build_embed(),
            view=self.owner_view,
        )
        await self.owner_view.send_preview(interaction)


class InventoryItemSelect(discord.ui.Select):
    """Page-scoped item picker for InventoryView."""

    def __init__(self, owner_view: "InventoryView") -> None:
        self.owner_view = owner_view
        page_entries = owner_view.page_entries()
        options: List[discord.SelectOption] = []
        for item, quantity in page_entries:
            key = owner_view.entry_key(item)
            equipped = owner_view.is_equipped_key(key)
            if owner_view.category == "traits":
                rarity = item.tier
                name = item.name
                description = f"×{quantity} • {item.passive_name}"[:100]
            else:
                rarity = item.rarity
                name = item.name
                description = f"{item.rank} Rank • ×{quantity}"[:100]
            label = f"{'[E] ' if equipped else ''}{rarity} — {name}"[:100]
            options.append(
                discord.SelectOption(
                    label=label,
                    value=key[:100],
                    description=description,
                    default=key == owner_view.selected_key,
                )
            )
        if not options:
            options = [
                discord.SelectOption(
                    label="No items on this page",
                    value="none",
                    description="Switch category or roll new gear.",
                )
            ]
        super().__init__(
            placeholder="Choose an item…",
            min_values=1,
            max_values=1,
            options=options,
            disabled=not page_entries,
            row=1,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        selected = self.values[0]
        if selected == "none":
            await interaction.response.defer()
            return
        self.owner_view.selected_key = selected
        self.owner_view.refresh_components()
        await interaction.response.edit_message(
            embed=self.owner_view.build_embed(),
            view=self.owner_view,
        )
        await self.owner_view.send_preview(interaction)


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
        discovered: Optional[Dict[str, Set[str]]] = None,
    ):
        super().__init__(timeout=180)
        self.owner = owner
        self.player = player
        self.category = category
        self.page = 0
        self.message: Optional[discord.Message] = None
        self.selected_key: Optional[str] = None
        self.implant_slot: str = "arms"
        self.notes_section: str = "weapon"
        self.discovered: Dict[str, Set[str]] = discovered or {category: set() for category in NOTE_CATEGORIES}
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
        self.entries = {"weapons": weapons, "outfits": outfits, "traits": traits, "tickets": [], "implants": [], "notes": []}
        self.ensure_selection()
        self.refresh_components()

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.owner.id:
            await interaction.response.send_message("This inventory belongs to another player.", ephemeral=True)
            return False
        return True

    def total_pages(self) -> int:
        if self.category in {"tickets", "implants"}:
            return 1
        if self.category == "notes":
            count = len(self.note_entries())
            return max(1, math.ceil(count / self.PAGE_SIZE) if count else 1)
        count = len(self.entries[self.category])
        return max(1, math.ceil(count / self.PAGE_SIZE) if count else 1)

    def note_entries(self) -> List[object]:
        owned = self.discovered.get(self.notes_section, set())
        return [entry for entry in catalog_entries(self.notes_section) if entry.entry_id in owned]

    def page_entries(self) -> List[Tuple[object, int]]:
        if self.category == "notes":
            start = self.page * self.PAGE_SIZE
            return [(entry, 1) for entry in self.note_entries()[start:start + self.PAGE_SIZE]]
        all_entries = self.entries[self.category]
        start = self.page * self.PAGE_SIZE
        return all_entries[start:start + self.PAGE_SIZE]

    def entry_key(self, item: object) -> str:
        if self.category == "notes":
            return str(getattr(item, "entry_id", ""))
        if self.category == "weapons":
            return str(item.weapon_id)
        if self.category == "outfits":
            return str(item.outfit_id)
        return str(item.name)

    def equipped_key_for_category(self) -> str:
        if self.category == "weapons":
            return str(player_value(self.player, "weapon_id", "office_baton") or "office_baton")
        if self.category == "outfits":
            return str(player_value(self.player, "outfit_id", "threadbare_office_suit") or "threadbare_office_suit")
        return str(player_value(self.player, "trait_name", "") or "")

    def is_equipped_key(self, key: Optional[str]) -> bool:
        if not key:
            return False
        if self.category == "traits":
            return key in equipped_trait_names(self.player)
        return key == self.equipped_key_for_category()

    def ensure_selection(self) -> None:
        if self.category in {"tickets", "implants"}:
            return
        pages = self.total_pages()
        self.page = max(0, min(self.page, pages - 1))
        page_keys = [self.entry_key(item) for item, _ in self.page_entries()]
        if self.selected_key in page_keys:
            return
        if self.category == "notes":
            self.selected_key = page_keys[0] if page_keys else None
            return
        equipped = self.equipped_key_for_category()
        if equipped in page_keys:
            self.selected_key = equipped
        elif page_keys:
            self.selected_key = page_keys[0]
        else:
            self.selected_key = None

    def selected_entry(self) -> Optional[Tuple[object, int]]:
        if not self.selected_key:
            return None
        for item, quantity in self.page_entries():
            if self.entry_key(item) == self.selected_key:
                return item, quantity
        if self.category == "notes":
            for entry in self.note_entries():
                if self.entry_key(entry) == self.selected_key:
                    return entry, 1
            return None
        for item, quantity in self.entries[self.category]:
            if self.entry_key(item) == self.selected_key:
                return item, quantity
        return None

    def refresh_components(self) -> None:
        self.ensure_selection()
        self.clear_items()

        weapons_btn = discord.ui.Button(
            label="Weapons",
            emoji="⚔️",
            style=discord.ButtonStyle.primary,
            disabled=self.category == "weapons",
            row=0,
        )
        weapons_btn.callback = self.switch_weapons
        self.add_item(weapons_btn)

        outfits_btn = discord.ui.Button(
            label="Outfits",
            emoji="🥼",
            style=discord.ButtonStyle.primary,
            disabled=self.category == "outfits",
            row=0,
        )
        outfits_btn.callback = self.switch_outfits
        self.add_item(outfits_btn)

        traits_btn = discord.ui.Button(
            label="Traits",
            emoji="🧬",
            style=discord.ButtonStyle.primary,
            disabled=self.category == "traits",
            row=0,
        )
        traits_btn.callback = self.switch_traits
        self.add_item(traits_btn)

        tickets_btn = discord.ui.Button(
            label="Tickets",
            emoji="🎟️",
            style=discord.ButtonStyle.primary,
            disabled=self.category == "tickets",
            row=0,
        )
        tickets_btn.callback = self.switch_tickets
        self.add_item(tickets_btn)

        implants_btn = discord.ui.Button(
            label="Implants",
            emoji="🦴",
            style=discord.ButtonStyle.primary,
            disabled=self.category == "implants",
            row=0,
        )
        implants_btn.callback = self.switch_implants
        self.add_item(implants_btn)

        if self.category == "tickets":
            forge_unique = discord.ui.Button(
                label=f"Forge 1 Unique ({POOL_TO_UNIQUE_RATE} Pool)",
                style=discord.ButtonStyle.success,
                row=1,
            )
            forge_unique.callback = self.forge_one_unique
            self.add_item(forge_unique)
            forge_all_pool = discord.ui.Button(
                label="Forge all Pool",
                style=discord.ButtonStyle.success,
                row=1,
            )
            forge_all_pool.callback = self.forge_all_pool
            self.add_item(forge_all_pool)
            forge_mythic = discord.ui.Button(
                label=f"Forge 1 Mythical ({UNIQUE_TO_MYTHICAL_RATE} Unique)",
                style=discord.ButtonStyle.danger,
                row=2,
            )
            forge_mythic.callback = self.forge_one_mythical
            self.add_item(forge_mythic)
            forge_all_unique = discord.ui.Button(
                label="Forge all Unique",
                style=discord.ButtonStyle.danger,
                row=2,
            )
            forge_all_unique.callback = self.forge_all_unique
            self.add_item(forge_all_unique)
            self._add_notes_button(row=3)
            return

        if self.category == "implants":
            if self.implant_slot not in IMPLANT_SLOTS:
                self.implant_slot = "arms"
            slot_labels = {"arms": "Arms", "body": "Body", "legs": "Legs"}
            for index, slot in enumerate(IMPLANT_SLOTS):
                slot_btn = discord.ui.Button(
                    label=slot_labels[slot],
                    style=(
                        discord.ButtonStyle.success
                        if slot == self.implant_slot
                        else discord.ButtonStyle.secondary
                    ),
                    row=1,
                )
                slot_btn.callback = self._make_implant_select_callback(slot)
                self.add_item(slot_btn)
            self._add_notes_button(row=1)
            feed_specs = (
                (2, "pool", 1, "Pool ×1"),
                (2, "pool", 10, "Pool ×10"),
                (2, "pool", 0, "All Pool"),
                (3, "unique", 1, "Unique ×1"),
                (3, "unique", 10, "Unique ×10"),
                (3, "unique", 0, "All Unique"),
                (4, "mythical", 1, "Mythic ×1"),
                (4, "mythical", 10, "Mythic ×10"),
                (4, "mythical", 0, "All Mythic"),
            )
            for row, kind, amount, label in feed_specs:
                feed_btn = discord.ui.Button(
                    label=label,
                    style=discord.ButtonStyle.primary if amount else discord.ButtonStyle.danger,
                    row=row,
                )
                feed_btn.callback = self._make_implant_feed_callback(kind, amount)
                self.add_item(feed_btn)
            return

        if self.category == "notes":
            self.add_item(NotesSectionSelect(self))
            self.add_item(NotesEntrySelect(self))
            pages = self.total_pages()
            prev_btn = discord.ui.Button(
                label="Previous",
                emoji="◀️",
                style=discord.ButtonStyle.secondary,
                disabled=self.page <= 0,
                row=3,
            )
            prev_btn.callback = self.prev_page
            self.add_item(prev_btn)
            next_btn = discord.ui.Button(
                label="Next",
                emoji="▶️",
                style=discord.ButtonStyle.secondary,
                disabled=self.page >= pages - 1,
                row=3,
            )
            next_btn.callback = self.next_page
            self.add_item(next_btn)
            read_btn = discord.ui.Button(
                label="Read",
                emoji="📖",
                style=discord.ButtonStyle.secondary,
                disabled=self.selected_key is None,
                row=3,
            )
            read_btn.callback = self.read_selected
            self.add_item(read_btn)
            return

        self.add_item(InventoryItemSelect(self))

        pages = self.total_pages()
        prev_btn = discord.ui.Button(
            label="Previous",
            emoji="◀️",
            style=discord.ButtonStyle.secondary,
            disabled=self.page <= 0,
            row=2,
        )
        prev_btn.callback = self.prev_page
        self.add_item(prev_btn)

        next_btn = discord.ui.Button(
            label="Next",
            emoji="▶️",
            style=discord.ButtonStyle.secondary,
            disabled=self.page >= pages - 1,
            row=2,
        )
        next_btn.callback = self.next_page
        self.add_item(next_btn)

        already_equipped = self.is_equipped_key(self.selected_key)
        equip_btn = discord.ui.Button(
            label="Equip",
            emoji="✅",
            style=discord.ButtonStyle.success,
            disabled=self.selected_key is None or already_equipped,
            row=2,
        )
        equip_btn.callback = self.equip_selected
        self.add_item(equip_btn)

        read_btn = discord.ui.Button(
            label="Read",
            emoji="📖",
            style=discord.ButtonStyle.secondary,
            disabled=self.selected_key is None,
            row=2,
        )
        read_btn.callback = self.read_selected
        self.add_item(read_btn)

        sell_btn = discord.ui.Button(
            label="Sell all copy",
            emoji="💰",
            style=discord.ButtonStyle.secondary,
            row=3,
        )
        sell_btn.callback = self.sell_duplicates
        self.add_item(sell_btn)
        self._add_notes_button(row=3)

    def _add_notes_button(self, row: int) -> None:
        notes_btn = discord.ui.Button(
            label="Fixer notes",
            emoji="📒",
            style=discord.ButtonStyle.secondary,
            disabled=self.category == "notes",
            row=row,
        )
        notes_btn.callback = self.switch_notes
        self.add_item(notes_btn)

    def build_embed(self, notice: Optional[str] = None) -> discord.Embed:
        self.ensure_selection()
        title_map = {"weapons": "Weapons", "outfits": "Outfits", "traits": "Traits", "tickets": "Tickets", "implants": "Implants"}
        icon_map = {"weapons": "⚔️", "outfits": "🥼", "traits": "🧬", "tickets": "🎟️", "implants": "🦴"}
        if self.category == "notes":
            owned = self.note_entries()
            total = catalog_total(self.notes_section)
            icon = NOTE_CATEGORY_ICONS.get(self.notes_section, "📒")
            label = NOTE_CATEGORY_LABELS.get(self.notes_section, "Notes")
            lines = [
                f"{icon} **{label}** — discovered **{len(owned)} / {total}**",
                "Entries unlock the first time you find them in gacha or the roguelike.",
                "",
            ]
            if not owned:
                lines.append("Nothing recorded here yet.")
            else:
                for entry, _ in self.page_entries():
                    marker = "➡️ " if entry.entry_id == self.selected_key else "• "
                    rarity = f"{entry.rarity} — " if entry.rarity else ""
                    lines.append(f"{marker}**{rarity}{entry.title}** — {entry.subtitle}")
            description = "\n".join(lines)
            if notice:
                description = f"{notice}\n\n{description}"
            embed = discord.Embed(
                title=f"📒 {self.owner.display_name}'s Fixer Notes",
                description=description,
                colour=discord.Colour.dark_grey(),
            )
            embed.set_footer(text=f"Page {self.page + 1}/{self.total_pages()} • Select an entry, then Read.")
            return embed
        if self.category == "implants":
            pool = int(self.player.get("reroll_credits") or 0)
            unique = int(self.player.get("unique_tickets") or 0)
            mythical = int(self.player.get("mythical_tickets") or 0)
            lines = [
                "Feed any ticket rarity into the selected implant. Arm nodes share one level, leg nodes share one level, and the body node is its own implant.",
                "",
                f"🎟️ Pool: **{pool}**  (1 XP each)  •  ✨ Unique: **{unique}**  ({IMPLANT_XP_PER_TICKET['unique']} XP)  •  💠 Mythical: **{mythical}**  ({IMPLANT_XP_PER_TICKET['mythical']:,} XP)",
                "",
            ]
            for slot in IMPLANT_SLOTS:
                level, into_level, need = implant_progress(implant_xp_from_player(self.player, slot))
                marker = "➡️ " if slot == self.implant_slot else "• "
                lines.append(
                    f"{marker}**{IMPLANT_SLOT_LABELS[slot]}** — **Lv {level}** "
                    f"({implant_bonus_text(slot, level)})  {into_level:,}/{need:,} XP"
                )
            description = "\n".join(lines)
            if notice:
                description = f"{notice}\n\n{description}"
            embed = discord.Embed(
                title=f"🦴 {self.owner.display_name}'s Inventory — Implants",
                description=description,
                colour=discord.Colour.teal(),
            )
            embed.set_footer(text="Infinite levels. Later levels grant bigger bonuses. Arms = damage, Body = max HP, Legs = clash.")
            return embed
        if self.category == "tickets":
            pool = int(self.player.get("reroll_credits") or 0)
            unique = int(self.player.get("unique_tickets") or 0)
            mythical = int(self.player.get("mythical_tickets") or 0)
            description = (
                f"🎟️ **Pool Tickets:** {pool}\n"
                f"✨ **Unique Tickets:** {unique}\n"
                f"💠 **Mythical Tickets:** {mythical}\n\n"
                f"Forge Unique: **{POOL_TO_UNIQUE_RATE}** Pool → 1 Unique\n"
                f"Forge Mythical: **{UNIQUE_TO_MYTHICAL_RATE}** Unique → 1 Mythical"
            )
            if notice:
                description = f"{notice}\n\n{description}"
            embed = discord.Embed(
                title=f"🎟️ {self.owner.display_name}'s Inventory — Tickets",
                description=description,
                colour=discord.Colour.gold(),
            )
            embed.set_footer(text="Forge tickets here. Sell duplicates from Weapons / Outfits / Traits.")
            return embed
        page_entries = self.page_entries()
        lines: List[str] = []
        equipped_key = self.equipped_key_for_category()
        if self.category == "weapons":
            for item, quantity in page_entries:
                marker = " **[EQUIPPED]**" if item.weapon_id == equipped_key else ""
                selected = "➡️ " if item.weapon_id == self.selected_key else "• "
                lines.append(f"{selected}**{item.rarity} — {item.name}** ×{quantity} — {item.rank} Rank{marker}")
        elif self.category == "outfits":
            for item, quantity in page_entries:
                marker = " **[EQUIPPED]**" if item.outfit_id == equipped_key else ""
                selected = "➡️ " if item.outfit_id == self.selected_key else "• "
                lines.append(f"{selected}**{item.rarity} — {item.name}** ×{quantity} — {item.rank} Rank{marker}")
        else:
            equipped_names = set(equipped_trait_names(self.player))
            for trait, quantity in page_entries:
                marker = " **[EQUIPPED]**" if trait.name in equipped_names else ""
                selected = "➡️ " if trait.name == self.selected_key else "• "
                lines.append(f"{selected}**{trait.tier} — {trait.name}** ×{quantity}{marker} — {trait.passive_name}")
        if not lines:
            lines = [f"No saved {title_map[self.category].lower()}."]
        description = "\n".join(lines)
        if self.category == "traits":
            mythic = str(self.player.get("trait_mythic") or "") or "—"
            legendary = str(self.player.get("trait_legendary") or "") or "—"
            flex = str(self.player.get("trait_flex") or "") or "—"
            description = (
                f"**Slots:** Mythic `{mythic}` | Legendary `{legendary}` | Flex `{flex}`\n\n"
                f"{description}"
            )
        if notice:
            description = f"{notice}\n\n{description}"
        embed = discord.Embed(
            title=f"{icon_map[self.category]} {self.owner.display_name}'s Inventory — {title_map[self.category]}",
            description=description,
            colour=discord.Colour.dark_gold(),
        )
        embed.set_footer(
            text=f"Page {self.page + 1}/{self.total_pages()} • Select an item, then Equip or Read."
        )
        return embed

    def detail_embed(self) -> Optional[discord.Embed]:
        entry = self.selected_entry()
        if entry is None:
            return None
        item, quantity = entry
        if self.category == "notes":
            text = note_detail_text(item.category, item.entry_id)
            if not text:
                return None
            icon = NOTE_CATEGORY_ICONS.get(item.category, "📒")
            return discord.Embed(
                title=f"{icon} {item.title}",
                description=text,
                colour=discord.Colour.dark_grey(),
            )
        if self.category == "weapons":
            text = (
                f"**{item.rarity} — {item.name}** ×{quantity}\n"
                f"Rank {item.rank} | Damage ×{item.damage_multiplier:.2f} | Clash {item.clash_bonus:+d}\n\n"
                f"**{item.passive_name}**\n{item.passive_description}"
            )
            if item.unique_card_id and item.unique_card_id in CARDS_BY_ID:
                text += f"\n\n**Sixth card:** {CARDS_BY_ID[item.unique_card_id].name}"
            if self.is_equipped_key(item.weapon_id):
                text += "\n\n**Currently equipped.**"
            return discord.Embed(
                title=f"Weapon — {item.name}",
                description=text,
                colour=discord.Colour.orange(),
            )
        if self.category == "outfits":
            text = (
                f"**{item.rarity} — {item.name}** ×{quantity}\n"
                f"Rank {item.rank} | Block +{item.block_percent:.0%} | Dodge +{item.dodge_percent:.0%}\n"
            )
            if item.max_hp_bonus_percent:
                text += (
                    f"Battle max HP +{item.max_hp_bonus_percent:.0%}"
                    + (" (unhealable reserve)\n" if not item.bonus_hp_healable else "\n")
                )
            text += f"\n**{item.passive_name}**\n{item.passive_description}"
            if self.is_equipped_key(item.outfit_id):
                text += "\n\n**Currently equipped.**"
            return discord.Embed(
                title=f"Outfit — {item.name}",
                description=text,
                colour=discord.Colour.blurple(),
            )
        text = (
            f"**{item.tier} — {item.name}** ×{quantity}\n"
            f"{item.description}\n\n"
            f"**{item.passive_name}**\n{item.passive_description}"
        )
        if self.is_equipped_key(item.name):
            text += "\n\n**Currently equipped.**"
        return discord.Embed(
            title=f"Trait — {item.name}",
            description=text,
            colour=trait_colour(item.tier),
        )

    async def send_preview(self, interaction: discord.Interaction) -> None:
        embed = self.detail_embed()
        if embed is None:
            return
        await interaction.followup.send(embed=embed, ephemeral=True)

    async def _present(self, interaction: discord.Interaction, notice: Optional[str] = None) -> None:
        embed = self.build_embed(notice)
        files: List[discord.File] = []
        if self.category == "implants":
            image = await compose_implant_skeleton_image(self.owner, self.player)
            if image is not None:
                embed.set_image(url=f"attachment://{IMPLANT_FILENAME}")
                files.append(image)
        await interaction.response.edit_message(embed=embed, view=self, attachments=files)

    async def _switch_category(self, interaction: discord.Interaction, category: str) -> None:
        self.category = category
        self.page = 0
        self.selected_key = None
        self.refresh_components()
        await self._present(interaction)

    async def switch_weapons(self, interaction: discord.Interaction) -> None:
        await self._switch_category(interaction, "weapons")

    async def switch_outfits(self, interaction: discord.Interaction) -> None:
        await self._switch_category(interaction, "outfits")

    async def switch_traits(self, interaction: discord.Interaction) -> None:
        await self._switch_category(interaction, "traits")

    async def switch_tickets(self, interaction: discord.Interaction) -> None:
        await self._switch_category(interaction, "tickets")

    async def switch_implants(self, interaction: discord.Interaction) -> None:
        await self._switch_category(interaction, "implants")

    async def switch_notes(self, interaction: discord.Interaction) -> None:
        self.discovered = await load_fixer_notes(self.owner)
        await self._switch_category(interaction, "notes")

    def _make_implant_select_callback(self, slot: str):
        async def _select(interaction: discord.Interaction) -> None:
            self.implant_slot = slot
            self.refresh_components()
            await self._present(interaction)
        return _select

    def _make_implant_feed_callback(self, ticket_kind: str, amount: int):
        async def _feed(interaction: discord.Interaction) -> None:
            success, message = await feed_implant_xp(
                self.owner, self.implant_slot, ticket_kind, amount,
            )
            prefix = "✅" if success else "⚠️"
            await self._refresh_after_economy(interaction, f"{prefix} {message}")
        return _feed

    async def _refresh_after_economy(self, interaction: discord.Interaction, notice: str) -> None:
        self.player = await get_player(self.owner)
        rows = await get_gear_inventory(self.owner)
        trait_rows = await get_trait_inventory(self.owner)
        rarity = RARITY_SORT_ORDER
        weapons = []
        outfits = []
        for row in rows:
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
        self.entries = {"weapons": weapons, "outfits": outfits, "traits": traits, "tickets": [], "implants": [], "notes": []}
        self.refresh_components()
        await self._present(interaction, notice)

    async def sell_duplicates(self, interaction: discord.Interaction) -> None:
        sold, tickets = await sell_all_duplicate_copies(self.owner)
        if sold <= 0:
            await self._refresh_after_economy(interaction, "No duplicate copies to sell.")
            return
        await self._refresh_after_economy(
            interaction,
            f"Sold **{sold}** duplicate copy/copies for **{tickets} Pool Tickets**.",
        )

    async def forge_one_unique(self, interaction: discord.Interaction) -> None:
        success, message = await forge_pool_to_unique(self.owner, all_available=False)
        prefix = "✅" if success else "⚠️"
        await self._refresh_after_economy(interaction, f"{prefix} {message}")

    async def forge_all_pool(self, interaction: discord.Interaction) -> None:
        success, message = await forge_pool_to_unique(self.owner, all_available=True)
        prefix = "✅" if success else "⚠️"
        await self._refresh_after_economy(interaction, f"{prefix} {message}")

    async def forge_one_mythical(self, interaction: discord.Interaction) -> None:
        success, message = await forge_unique_to_mythical(self.owner, all_available=False)
        prefix = "✅" if success else "⚠️"
        await self._refresh_after_economy(interaction, f"{prefix} {message}")

    async def forge_all_unique(self, interaction: discord.Interaction) -> None:
        success, message = await forge_unique_to_mythical(self.owner, all_available=True)
        prefix = "✅" if success else "⚠️"
        await self._refresh_after_economy(interaction, f"{prefix} {message}")

    async def prev_page(self, interaction: discord.Interaction) -> None:
        self.page = max(0, self.page - 1)
        self.selected_key = None
        self.refresh_components()
        await self._present(interaction)

    async def next_page(self, interaction: discord.Interaction) -> None:
        self.page = min(self.total_pages() - 1, self.page + 1)
        self.selected_key = None
        self.refresh_components()
        await self._present(interaction)

    async def equip_selected(self, interaction: discord.Interaction) -> None:
        entry = self.selected_entry()
        if entry is None:
            await interaction.response.send_message("Choose an item first.", ephemeral=True)
            return
        item, _ = entry
        if self.category == "weapons":
            success, message = await equip_inventory_item(self.owner, "weapon", item.weapon_id)
        elif self.category == "outfits":
            success, message = await equip_inventory_item(self.owner, "outfit", item.outfit_id)
        else:
            success, message = await equip_trait_from_inventory(self.owner, item.name)
        if success:
            self.player = await get_player(self.owner)
        self.refresh_components()
        prefix = "✅" if success else "⚠️"
        await self._present(interaction, f"{prefix} {message}")

    async def read_selected(self, interaction: discord.Interaction) -> None:
        embed = self.detail_embed()
        if embed is None:
            await interaction.response.send_message("Choose an item first.", ephemeral=True)
            return
        await interaction.response.send_message(embed=embed, ephemeral=True)

    async def on_timeout(self) -> None:
        for child in self.children:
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
    discovered = await load_fixer_notes(ctx.author) if category == "notes" else None
    view = InventoryView(ctx.author, player, rows, trait_rows, category=category, discovered=discovered)
    embed = view.build_embed()
    send_kwargs = {"embed": embed, "view": view}
    if category == "implants":
        image = await compose_implant_skeleton_image(ctx.author, player)
        if image is not None:
            embed.set_image(url=f"attachment://{IMPLANT_FILENAME}")
            send_kwargs["file"] = image
    message = await ctx.send(**send_kwargs)
    view.message = message


@bot.command(name="notes", aliases=["fixernotes", "codex", "journal"])
@commands.guild_only()
async def notes_command(ctx: commands.Context) -> None:
    await send_inventory_view(ctx, category="notes")


@bot.command(name="traits", aliases=["traitstorage", "traitinventory"])
@commands.guild_only()
async def traits_command(ctx: commands.Context) -> None:
    await send_inventory_view(ctx, category="traits")


@bot.command(name="implants", aliases=["implant", "augments"])
@commands.guild_only()
async def implants_command(ctx: commands.Context) -> None:
    await send_inventory_view(ctx, category="implants")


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
            lines.append(
                f"`{int(row['preset_slot']):02d}` **{row['name']}** — "
                f"{weapon.name if weapon else row['weapon_id']} / {outfit.name if outfit else row['outfit_id']} / "
                f"M:{row.get('trait_mythic') or '—'} · L:{row.get('trait_legendary') or '—'} · F:{row.get('trait_flex') or row['trait_name']}\n↳ "
                + ", ".join(cards)
            )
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

        if kind in {"mythical", "mythic", "mythicalticket", "mythicaltickets"}:
            amount = int(value.replace(",", ""))
            if amount <= 0:
                raise ValueError("Mythical Ticket amount must be positive.")
            balance = await add_mythical_tickets(target, amount)
            await ctx.send(f"💠 Gave {target.mention} **{amount} Mythical Ticket(s)**. New balance: **{balance}**.")
            return

        if kind in {"arenaxp", "battlexp", "xp"}:
            amount = int(value.replace(",", ""))
            if amount == 0:
                raise ValueError("Arena XP amount cannot be zero.")
            stats = await record_arena_xp_result(target, amount, "admin", "admin")
            await ctx.send(
                f"🏆 Adjusted {target.mention}'s Arena XP by **{amount:+,}**. "
                f"New net: **{int(stats['net_xp']):+,}**{arena_rank_change_text(stats)}."
            )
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
            await ctx.send(
                f"🗑️ {target.mention}: removed **{amount:,} Arena XP** "
                f"(net {int(stats['net_xp']):+,}{arena_rank_change_text(stats)})."
            )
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
    if not await acquire_combat_locks(ctx.guild.id, [ctx.author.id]):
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
        while user.hp>0 and npc.hp>0 and clashes<BATTLE_MAX_CLASHES:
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
            await send_clash_embed(ctx.channel, clashes, user, npc, uc, nc, outcome)
            if user.hp<=0 or npc.hp<=0:
                break
            await asyncio.sleep(BATTLE_MESSAGE_DELAY)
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
            xp_stats = await record_arena_xp_result(ctx.author,xp_reward,"pve","win")
            reward_bits = f"+{xp_reward:,} Arena XP, +{pool_reward} Pool"
            if unique_reward:
                reward_bits += f", +{unique_reward} Unique"
            clear_label = "FIRST CLEAR" if first_clear else "REPEAT CLEAR"
            await ctx.send(
                f"🏆 **{clear_label}: {spec.name}!** {reward_bits}"
                f"{arena_rank_change_text(xp_stats)}.\n"
                + (f"📚 Their five-page deck is now unlocked: `!pve equip {spec.key}`." if first_clear and spec.unlock_deck else "♻️ Repeat rewards are intentionally reduced.")
            )
        else:
            consolation=max(5,PVE_REPEAT_XP[spec.rank]//2)
            xp_stats = await record_arena_xp_result(ctx.author,consolation,"pve","loss")
            await ctx.send(
                f"💀 **Reception failed.** You gain **{consolation:,} Arena XP**"
                f"{arena_rank_change_text(xp_stats)}. "
                "The deck unlock requires a win."
            )
    finally:
        active_battle_users.discard(user_key)
        await release_combat_locks(ctx.guild.id, [ctx.author.id])


@pve_command.command(name="equip")
@commands.guild_only()
async def pve_equip_command(ctx: commands.Context, *, npc_name: str) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    norm=normalise_card_name(npc_name)
    key=PVE_ALIASES.get(norm,norm)
    ok,msg=await equip_pve_deck(ctx.author,key)
    await ctx.send(("✅ " if ok else "⚠️ ")+msg)


def weapon_signature_ids(weapon: WeaponItem) -> List[str]:
    skip_unique = {
        BLACK_SILENCE_WEAPON_ID, AGNA_WEAPON_ID, RITA_WEAPON_ID, KAYSEY_WEAPON_ID,
        "esther_proxy_blade", "hubert_proxy_gauntlets",
    }
    ids: List[str] = []
    if (
        weapon.unique_card_id
        and weapon.unique_card_id in CARDS_BY_ID
        and weapon.weapon_id not in skip_unique
    ):
        ids.append(weapon.unique_card_id)
    for extra in getattr(weapon, "extra_card_ids", ()) or ():
        if extra in CARDS_BY_ID and extra not in ids:
            ids.append(extra)
    if weapon.weapon_id == LUVRIA_WEAPON_ID and LUVRIA_HOPEFUL_TOMORROW_ID not in ids:
        ids.append(LUVRIA_HOPEFUL_TOMORROW_ID)
    if weapon.weapon_id == GRANHIER_WEAPON_ID and GRANHIER_AZURE_FLAME_ID not in ids:
        ids.append(GRANHIER_AZURE_FLAME_ID)
    return ids


async def equipped_ego_gift_id(member: discord.Member) -> str:
    async with database_lock:
        row = DB.execute(
            "SELECT gift_id FROM ego_gift_equipped WHERE guild_id=? AND user_id=?",
            (member.guild.id, member.id),
        ).fetchone()
        return str(row["gift_id"] or "") if row else ""


def rogue_hp_for_outfit(player: dict, outfit_id: str) -> int:
    outfit = OUTFITS_BY_ID.get(str(outfit_id) or "", OUTFITS_BY_ID["threadbare_office_suit"])
    base_hp = int(player["max_hp"])
    return base_hp + max(0, round(base_hp * outfit.max_hp_bonus_percent))


def _insert_rogue_member_locked(
    run_id: int,
    member: discord.Member,
    weapon_id: str,
    outfit_id: str,
    deck: List[str],
    max_hp: int,
) -> None:
    DB.execute(
        """INSERT INTO roguelike_members(
               run_id,user_id,deck_json,weapon_id,outfit_id,
               traits_json,gifts_json,current_hp,max_hp
           ) VALUES(?,?,?,?,?,?,?,?,?)""",
        (
            int(run_id),
            member.id,
            dumps_json(deck[:5]),
            str(weapon_id),
            str(outfit_id),
            dumps_json([]),
            dumps_json([]),
            int(max_hp),
            int(max_hp),
        ),
    )
    _discover_note_locked(member.guild.id, member.id, "weapon", str(weapon_id))
    _discover_note_locked(member.guild.id, member.id, "outfit", str(outfit_id))
    for card_id in deck[:5]:
        _discover_note_locked(member.guild.id, member.id, "card", str(card_id))


async def create_rogue_run(host: discord.Member, members: List[discord.Member], *, invited: bool) -> int:
    builds = []
    for member in members:
        player = await get_player(member)
        weapon_id, outfit_id, deck = roll_rogue_starter_loadout()
        builds.append((member, weapon_id, outfit_id, deck, rogue_hp_for_outfit(player, outfit_id)))
    async with database_lock:
        for member, _weapon_id, _outfit_id, _deck, _max_hp in builds:
            if rogue_run_locked(DB, host.guild.id, member.id) is not None:
                raise ValueError(f"{member.display_name} already has an active roguelike run.")
            key = battle_user_key(host.guild.id, member.id)
            if key in active_battle_users or key in pending_battle_users:
                raise ValueError(f"{member.display_name} is committed to another battle or raid.")
        now = time.time()
        cursor = DB.execute(
            "INSERT INTO roguelike_runs(guild_id,host_id,status,floor,created_at,updated_at) VALUES(?,?,?,?,?,?)",
            (host.guild.id, host.id, "invited" if invited else "active", 1, now, now),
        )
        run_id = int(cursor.lastrowid)
        for member, weapon_id, outfit_id, deck, max_hp in builds:
            _insert_rogue_member_locked(run_id, member, weapon_id, outfit_id, deck, max_hp)
        DB.commit()
        return run_id


async def add_rogue_member(run_id: int, member: discord.Member) -> None:
    player = await get_player(member)
    weapon_id, outfit_id, deck = roll_rogue_starter_loadout()
    max_hp = rogue_hp_for_outfit(player, outfit_id)
    async with database_lock:
        run = DB.execute("SELECT * FROM roguelike_runs WHERE run_id=?", (int(run_id),)).fetchone()
        if run is None or str(run["status"]) != "invited":
            raise ValueError("That invite is no longer open.")
        if rogue_run_locked(DB, member.guild.id, member.id) is not None:
            raise ValueError(f"{member.display_name} already has an active roguelike run.")
        key = battle_user_key(member.guild.id, member.id)
        if key in active_battle_users or key in pending_battle_users:
            raise ValueError(f"{member.display_name} is committed to another battle or raid.")
        existing = rogue_member_rows_locked(DB, int(run_id))
        if any(int(row["user_id"]) == member.id for row in existing):
            raise ValueError("You are already in this run.")
        if len(existing) >= 2:
            raise ValueError("This coop run is already full.")
        _insert_rogue_member_locked(int(run_id), member, weapon_id, outfit_id, deck, max_hp)
        DB.execute(
            "UPDATE roguelike_runs SET status='active',updated_at=? WHERE run_id=?",
            (time.time(), int(run_id)),
        )
        DB.commit()


async def load_rogue_run(run_id: int) -> Tuple[Optional[sqlite3.Row], List[sqlite3.Row]]:
    async with database_lock:
        run = DB.execute("SELECT * FROM roguelike_runs WHERE run_id=?", (int(run_id),)).fetchone()
        rows = rogue_member_rows_locked(DB, int(run_id)) if run is not None else []
        return run, rows


async def force_clear_rogue_run(guild_id: int, run_id: int, user_ids: Sequence[int]) -> None:
    """Wipe a stuck roguelike run and drop any leftover combat occupancy."""
    run_id = int(run_id)
    unique_ids = list(dict.fromkeys(int(uid) for uid in user_ids))
    active_rogue_encounters.discard(run_id)
    for uid in unique_ids:
        key = battle_user_key(int(guild_id), uid)
        active_battle_users.discard(key)
        pending_battle_users.discard(key)
    async with database_lock:
        delete_rogue_run_locked(DB, run_id)
        DB.commit()
    await release_combat_locks(int(guild_id), unique_ids)


def apply_rogue_gifts(fighter: FighterState) -> None:
    if "sanguine_goblet" in fighter.ego_gifts:
        fighter.bloodfeast = max(fighter.bloodfeast, math.ceil(fighter.max_hp * 0.05))
    if "crown_of_thorns" in fighter.ego_gifts:
        fighter.agna_thorns = max(fighter.agna_thorns, 2)
    if "lightning_bottle" in fighter.ego_gifts:
        fighter.charge = min(charge_capacity(fighter), fighter.charge + 6)


async def build_rogue_player(member: discord.Member, row: sqlite3.Row) -> FighterState:
    player = await get_player(member)
    overlay = dict(player)
    overlay["weapon_id"] = str(row["weapon_id"])
    overlay["outfit_id"] = str(row["outfit_id"])
    overlay["trait_mythic"] = ""
    overlay["trait_legendary"] = ""
    overlay["trait_flex"] = ""
    overlay["grey_mediocracy_active"] = False
    traits = [str(name) for name in loads_json(row["traits_json"], [])]
    for index, name in enumerate(traits[:3]):
        overlay[("trait_mythic", "trait_legendary", "trait_flex")[index]] = name
    deck = [cid for cid in loads_json(row["deck_json"], []) if cid in CARDS_BY_ID][:5]
    fighter = await build_fighter(member, "spar", player=overlay, stored_deck=deck)
    fighter.run_traits.update(str(name) for name in traits if name)
    fighter.max_hp = int(row["max_hp"])
    fighter.hp = min(fighter.max_hp, int(row["current_hp"]))
    fighter.healable_hp_cap = fighter.max_hp
    fighter.ego_gifts = {str(gift_id) for gift_id in loads_json(row["gifts_json"], []) if gift_id}
    async with database_lock:
        permanent_rows = DB.execute(
            "SELECT card_id,level FROM card_mastery WHERE guild_id=? AND user_id=?",
            (member.guild.id, member.id),
        ).fetchall()
    fighter.card_mastery.update({str(record["card_id"]): int(record["level"]) for record in permanent_rows})
    for card_id, level in loads_json(row["provisional_mastery_json"], {}).items():
        fighter.card_mastery[str(card_id)] = max(
            int(fighter.card_mastery.get(str(card_id), 0)),
            int(level),
        )
    apply_rogue_gifts(fighter)
    return fighter


def build_rogue_enemy(template: PvENPCSpec, guild: discord.Guild, rank: str, hp: int, tier: int) -> FighterState:
    enemy = build_pve_npc_fighter(template, guild)
    enemy.rank = rank
    enemy.player["rank"] = rank
    enemy.hp = hp
    enemy.max_hp = hp
    enemy.healable_hp_cap = hp
    enemy.rogue_enemy = True
    clash_bonus, damage_bonus = rogue_enemy_bonuses(tier)
    enemy.rogue_clash_bonus = clash_bonus
    enemy.rogue_damage_bonus = damage_bonus
    return enemy


def rogue_offer_line(offer: dict) -> str:
    category = str(offer.get("category") or "reward")
    name = str(offer.get("name") or offer.get("id") or "Unknown")
    entry_id = str(offer.get("id") or "")
    if category == "mastery":
        card = CARDS_BY_ID.get(entry_id)
        if card is not None:
            level = offer.get("level")
            mastery = f" • Mastery {level}" if level else ""
            return (
                f"Page: **{card.name}**{mastery} — {card.cost} Light | "
                f"Clash +{card.clash_bonus} | {card.passive_name}"
            )
    if category == "weapon":
        item = WEAPONS_BY_ID.get(entry_id)
        if item is not None:
            return f"Weapon: **{item.name}** — {item.rarity} {item.rank} | {item.passive_name}"
    if category == "outfit":
        item = OUTFITS_BY_ID.get(entry_id)
        if item is not None:
            return f"Outfit: **{item.name}** — {item.rarity} {item.rank} | {item.passive_name}"
    if category == "trait":
        item = TRAITS_BY_NAME.get(entry_id)
        if item is not None:
            return f"Trait: **{item.name}** — {item.tier} | {item.passive_name}"
    if category == "gift":
        gift = EGO_GIFTS.get(entry_id)
        if gift is not None:
            return f"E.G.O: **{gift.name}** — {gift.description}"
    return f"{category.title()}: {name}"


def rogue_deck_embed(
    row: sqlite3.Row,
    *,
    incoming: Optional[CombatCard] = None,
    title: str = "Run Deck",
) -> discord.Embed:
    deck = [str(cid) for cid in loads_json(row["deck_json"], [])]
    provisional = loads_json(row["provisional_mastery_json"], {})
    if not isinstance(provisional, dict):
        provisional = {}
    lines: List[str] = []
    for slot, card_id in enumerate(deck, start=1):
        card = CARDS_BY_ID.get(card_id)
        mastery = int(provisional.get(card_id, 0) or 0)
        extra = f" • Mastery {mastery}" if mastery else ""
        if card is None:
            lines.append(f"`{slot}` {card_id}")
            continue
        lines.append(
            f"`{slot}` **{card.name}**{extra} — {card.cost} Light | Clash +{card.clash_bonus} | "
            f"DMG {card.damage_multiplier:.0%}\n"
            f"↳ **{card.passive_name}:** {card.passive_description}"
        )
    description = "\n".join(lines) or "Empty run deck."
    if incoming is not None:
        description += (
            f"\n\n**Incoming page:** **{incoming.name}** — {incoming.rank} Rank | "
            f"{incoming.cost} Light | Clash +{incoming.clash_bonus} | DMG {incoming.damage_multiplier:.0%}\n"
            f"**{incoming.passive_name}:** {incoming.passive_description}\n\n"
            "Choose which slot this page replaces. The old page leaves this run deck."
        )
    embed = discord.Embed(title=title, description=description, colour=discord.Colour.dark_teal())
    embed.set_footer(text="This is the five-card deck used for this roguelike run.")
    return embed


def rogue_status_embed(run: sqlite3.Row, rows: Sequence[sqlite3.Row], guild: discord.Guild) -> discord.Embed:
    floor = int(run["floor"])
    pending_combat = int(run["combat_pending"] or 0)
    checkpoint = str(run["checkpoint_state"] or "")
    lines = []
    for row in rows:
        member = guild.get_member(int(row["user_id"]))
        name = member.display_name if member is not None else f"User {row['user_id']}"
        offers = pending_offers(row)
        weapon = WEAPONS_BY_ID.get(str(row["weapon_id"]))
        outfit = OUTFITS_BY_ID.get(str(row["outfit_id"]))
        deck = [str(cid) for cid in loads_json(row["deck_json"], [])]
        deck_lines = []
        provisional = loads_json(row["provisional_mastery_json"], {})
        for slot, cid in enumerate(deck, start=1):
            card = CARDS_BY_ID.get(cid)
            mastery = int(provisional.get(cid, 0) or 0) if isinstance(provisional, dict) else 0
            extra = f" M{mastery}" if mastery else ""
            if card is None:
                deck_lines.append(f"`{slot}` {cid}")
            else:
                deck_lines.append(f"`{slot}` **{card.name}**{extra} ({card.cost}L)")
        deck_text = "\n".join(deck_lines) or "empty"
        offer_text = "\n".join(
            f"{idx}. {rogue_offer_line(offer)}" for idx, offer in enumerate(offers, start=1)
        ) or "none"
        lines.append(
            f"**{name}** — HP {int(row['current_hp']):,}/{int(row['max_hp']):,}\n"
            f"Weapon: **{weapon.name if weapon else row['weapon_id']}** | "
            f"Outfit: **{outfit.name if outfit else row['outfit_id']}**\n"
            f"**Deck**\n{deck_text}\n"
            f"**Offers**\n{offer_text}"
        )
    suffix = " — restart will replay the saved pre-encounter snapshot" if pending_combat else ""
    checkpoint_line = "\nBoss checkpoint: Cash Out or Ascend." if checkpoint == "choice" else ""
    embed = discord.Embed(
        title=f"Roguelike Run #{int(run['run_id'])} — Floor {floor}{suffix}",
        description="\n\n".join(lines) + checkpoint_line,
        colour=discord.Colour.purple(),
    )
    if is_boss_floor(floor) and checkpoint != "choice":
        embed.set_footer(text="This floor is a boss checkpoint.")
    return embed


def make_rogue_run_view(run: sqlite3.Row, rows: Sequence[sqlite3.Row]) -> "RogueRunView":
    return RogueRunView(
        int(run["run_id"]),
        host_id=int(run["host_id"]),
        checkpoint=str(run["checkpoint_state"] or "") == "choice",
        any_offers=any(member_has_pending_offers(row) for row in rows),
    )


async def send_rogue_panel(
    destination: discord.abc.Messageable,
    run_id: int,
    *,
    content: Optional[str] = None,
) -> None:
    run, rows = await load_rogue_run(run_id)
    if run is None or str(run["status"]) != "active" or not rows:
        return
    guild = destination.guild if isinstance(destination, discord.abc.GuildChannel) else None
    if guild is None and hasattr(destination, "guild"):
        guild = destination.guild
    if guild is None:
        return
    await destination.send(
        content=content,
        embed=rogue_status_embed(run, rows, guild),
        view=make_rogue_run_view(run, rows),
    )


async def cash_out_rogue(member: discord.Member, run: sqlite3.Row) -> Tuple[bool, str]:
    if int(run["host_id"]) != member.id:
        return False, "Only the host can cash out."
    if str(run["checkpoint_state"] or "") != "choice":
        return False, "Cash Out is available only after a boss checkpoint."
    async with database_lock:
        rows = rogue_member_rows_locked(DB, int(run["run_id"]))
        if any(member_has_pending_offers(row) for row in rows):
            return False, "Every player must choose their pending reward first."
        try:
            for row in rows:
                guild_id = int(run["guild_id"])
                user_id = int(row["user_id"])
                for card_id, level in loads_json(row["provisional_mastery_json"], {}).items():
                    DB.execute(
                        """INSERT INTO card_mastery(guild_id,user_id,card_id,level)
                           VALUES(?,?,?,?)
                           ON CONFLICT(guild_id,user_id,card_id)
                           DO UPDATE SET level=MAX(level,excluded.level)""",
                        (guild_id, user_id, str(card_id), min(3, int(level))),
                    )
                    _discover_note_locked(guild_id, user_id, "card", str(card_id))
                for reward in loads_json(row["loot_json"], []):
                    category = str(reward.get("category") or "")
                    reward_id = str(reward.get("id") or "")
                    if not reward_id:
                        continue
                    if category == "trait":
                        DB.execute(
                            """INSERT INTO trait_inventory(
                                   guild_id,user_id,trait_name,quantity,obtained_at
                               ) VALUES(?,?,?,?,?)
                               ON CONFLICT(guild_id,user_id,trait_name)
                               DO UPDATE SET quantity=quantity+1""",
                            (guild_id, user_id, reward_id, 1, time.time()),
                        )
                        _discover_note_locked(guild_id, user_id, "trait", reward_id)
                    elif category == "gift":
                        DB.execute(
                            """INSERT INTO ego_gift_inventory(
                                   guild_id,user_id,gift_id,quantity
                               ) VALUES(?,?,?,1)
                               ON CONFLICT(guild_id,user_id,gift_id)
                               DO UPDATE SET quantity=quantity+1""",
                            (guild_id, user_id, reward_id),
                        )
                        _discover_note_locked(guild_id, user_id, "gift", reward_id)
                    elif category in {"weapon", "outfit"}:
                        _add_inventory_item_locked(guild_id, user_id, category, reward_id)
            delete_rogue_run_locked(DB, int(run["run_id"]))
            DB.commit()
        except Exception:
            DB.rollback()
            raise
    return True, "Both players' individual hauls were banked atomically."


async def choose_rogue_offer(
    member: discord.Member,
    run: sqlite3.Row,
    choice: int,
    replace_slot: Optional[int] = None,
) -> str:
    async with database_lock:
        row = DB.execute(
            "SELECT * FROM roguelike_members WHERE run_id=? AND user_id=?",
            (int(run["run_id"]), member.id),
        ).fetchone()
        if row is None:
            return "You are not in this run."
        offers = pending_offers(row)
        if choice < 1 or choice > len(offers):
            return "Choose one of the pending offer numbers."
        offer = offers[choice - 1]
        permanent_row = None
        if str(offer.get("category")) == "mastery":
            permanent_row = DB.execute(
                "SELECT level FROM card_mastery WHERE guild_id=? AND user_id=? AND card_id=?",
                (member.guild.id, member.id, str(offer.get("id") or "")),
            ).fetchone()
        permanent_level = int(permanent_row["level"]) if permanent_row else 0
        deck, provisional, loot, traits, gifts, error = apply_offer_to_member_state(
            row,
            offer,
            replace_slot=replace_slot,
            permanent_level=permanent_level,
        )
        if error == "replace_slot":
            return "replace_slot"
        weapon_id = str(row["weapon_id"])
        outfit_id = str(row["outfit_id"])
        current_hp = int(row["current_hp"])
        max_hp = int(row["max_hp"])
        category = str(offer.get("category") or "")
        offer_id = str(offer.get("id") or "")
        if category == "weapon" and offer_id in WEAPONS_BY_ID:
            weapon_id = offer_id
        elif category == "outfit" and offer_id in OUTFITS_BY_ID:
            item = OUTFITS_BY_ID[offer_id]
            player = dict(_ensure_player_locked(member))
            base = int(player["max_hp"])
            new_max = base + max(0, round(base * item.max_hp_bonus_percent))
            ratio = current_hp / max(1, max_hp)
            current_hp = min(new_max, max(1, round(new_max * ratio)))
            max_hp = new_max
            outfit_id = offer_id
        DB.execute(
            "UPDATE roguelike_members SET traits_json=? WHERE run_id=? AND user_id=?",
            (dumps_json(traits), int(run["run_id"]), member.id),
        )
        DB.execute(
            "UPDATE roguelike_members SET gifts_json=? WHERE run_id=? AND user_id=?",
            (dumps_json(gifts), int(run["run_id"]), member.id),
        )
        DB.execute(
            """UPDATE roguelike_members
               SET deck_json=?,provisional_mastery_json=?,loot_json=?,offers_json='[]',
                   weapon_id=?,outfit_id=?,current_hp=?,max_hp=?
               WHERE run_id=? AND user_id=?""",
            (
                dumps_json(deck),
                dumps_json(provisional),
                dumps_json(loot),
                weapon_id,
                outfit_id,
                current_hp,
                max_hp,
                int(run["run_id"]),
                member.id,
            ),
        )
        _discover_notes_locked(member.guild.id, member.id, offer_discoveries(offer))
        DB.commit()
    if str(offer.get("category")) in {"weapon", "outfit"}:
        return f"Selected **{offer.get('name', 'reward')}**. Equipped for this run; it remains unbanked until Cash Out."
    return f"Selected **{offer.get('name', 'reward')}**. It remains unbanked until Cash Out."


async def cash_rogue_offers_for_tickets(member: discord.Member, run: sqlite3.Row) -> str:
    async with database_lock:
        row = DB.execute(
            "SELECT * FROM roguelike_members WHERE run_id=? AND user_id=?",
            (int(run["run_id"]), member.id),
        ).fetchone()
        if row is None:
            return "You are not in this run."
        if not member_has_pending_offers(row):
            return "You have no pending floor rewards to convert."
        amount = roll_rogue_ticket_payout()
        DB.execute(
            "UPDATE roguelike_members SET offers_json='[]' WHERE run_id=? AND user_id=?",
            (int(run["run_id"]), member.id),
        )
        _ensure_player_locked(member)
        DB.execute(
            """
            UPDATE players
            SET reroll_credits = COALESCE(reroll_credits, 0) + ?
            WHERE guild_id = ? AND user_id = ?
            """,
            (amount, member.guild.id, member.id),
        )
        DB.commit()
        balance_row = DB.execute(
            "SELECT reroll_credits FROM players WHERE guild_id = ? AND user_id = ?",
            (member.guild.id, member.id),
        ).fetchone()
        balance = int(balance_row["reroll_credits"]) if balance_row else amount
    return (
        f"Skipped this floor's rewards for **{amount} Pool Tickets**. "
        f"You now have **{balance}**."
    )


async def equip_rogue_loadout(member: discord.Member, run: sqlite3.Row, category: str, item_id: str) -> str:
    if category not in {"weapon", "outfit"}:
        return "Choose a weapon or outfit from this run's haul."
    async with database_lock:
        row = DB.execute(
            "SELECT * FROM roguelike_members WHERE run_id=? AND user_id=?",
            (int(run["run_id"]), member.id),
        ).fetchone()
        if row is None:
            return "You are not in this run."
        item = WEAPONS_BY_ID.get(item_id) if category == "weapon" else OUTFITS_BY_ID.get(item_id)
        if item is None:
            return "Unknown gear item."
        owned = DB.execute(
            "SELECT 1 FROM gear_inventory WHERE guild_id=? AND user_id=? AND item_type=? AND item_id=?",
            (member.guild.id, member.id, category, item_id),
        ).fetchone()
        loot = loads_json(row["loot_json"], [])
        run_owned = any(str(reward.get("category")) == category and str(reward.get("id")) == item_id for reward in loot)
        if owned is None and not run_owned:
            return "That gear is not in permanent storage or this run's unbanked haul."
        old_max = int(row["max_hp"])
        old_hp = int(row["current_hp"])
        player = dict(_ensure_player_locked(member))
        if category == "outfit":
            base = int(player["max_hp"])
            new_max = base + max(0, round(base * item.max_hp_bonus_percent))
            ratio = old_hp / max(1, old_max)
            new_hp = min(new_max, max(1, round(new_max * ratio)))
            DB.execute(
                "UPDATE roguelike_members SET outfit_id=?,current_hp=?,max_hp=? WHERE run_id=? AND user_id=?",
                (item_id, new_hp, new_max, int(run["run_id"]), member.id),
            )
        else:
            DB.execute(
                "UPDATE roguelike_members SET weapon_id=? WHERE run_id=? AND user_id=?",
                (item_id, int(run["run_id"]), member.id),
            )
        DB.commit()
    return f"Equipped **{item.name}** for this run; HP percentage was preserved."


async def run_rogue_encounter(channel: discord.abc.Messageable, run_id: int) -> None:
    run, rows = await load_rogue_run(run_id)
    if run is None or str(run["status"]) != "active" or not rows:
        await channel.send("That roguelike run is no longer active.")
        return
    if any(member_has_pending_offers(row) for row in rows):
        await channel.send("Choose every pending reward first.")
        await send_rogue_panel(channel, run_id)
        return
    guild = channel.guild if isinstance(channel, discord.abc.GuildChannel) else getattr(channel, "guild", None)
    if guild is None:
        await channel.send("A run member is no longer available in this server.")
        return
    members: List[discord.Member] = []
    for row in rows:
        member = guild.get_member(int(row["user_id"]))
        members.append(member)
    if any(member is None for member in members):
        await channel.send("A run member is no longer available in this server.")
        return
    user_ids = [member.id for member in members]
    keys = [battle_user_key(guild.id, uid) for uid in user_ids]
    if any(key in active_battle_users or key in pending_battle_users for key in keys):
        await channel.send("A participant is already committed to another encounter.")
        return
    if not await acquire_combat_locks(guild.id, user_ids):
        await channel.send("A participant is already committed to another encounter.")
        return
    active_battle_users.update(keys)
    active_rogue_encounters.add(int(run_id))
    try:
        floor = int(run["floor"])
        tier = rogue_tier(floor)
        boss_floor = is_boss_floor(floor)
        party = [await build_rogue_player(member, row) for member, row in zip(members, rows)]
        combined_max = sum(fighter.max_hp for fighter in party)
        party_size = max(1, len(party))
        eligible = rogue_regular_templates(floor)
        saved_snapshot = loads_json(run["snapshot_json"], {}) if int(run["combat_pending"] or 0) else {}
        if not isinstance(saved_snapshot, dict):
            saved_snapshot = {}
        saved_key = str(saved_snapshot.get("template_key") or "")
        template: Optional[PvENPCSpec] = None
        if saved_key in ROGUE_BOSS_TEMPLATES:
            template = ROGUE_BOSS_TEMPLATES[saved_key]
        elif saved_key in PVE_NPCS and not PVE_NPCS[saved_key].training_dummy:
            template = PVE_NPCS[saved_key]
        elif boss_floor:
            async with database_lock:
                fresh_run = DB.execute("SELECT * FROM roguelike_runs WHERE run_id=?", (int(run_id),)).fetchone()
                template = choose_rogue_boss_locked(DB, fresh_run)
                DB.commit()
        else:
            template = random.choice(eligible) if eligible else None
        if template is None:
            await channel.send("Could not find a roguelike encounter.")
            return
        saved_hp = saved_snapshot.get("enemy_hp")
        enemy_hp = int(saved_hp) if saved_hp else rogue_enemy_hp(floor, combined_max, boss_floor, party_size)
        highest_rank = max(party, key=lambda fighter: rank_index(fighter.rank)).rank
        enemy = build_rogue_enemy(template, guild, highest_rank, enemy_hp, tier)
        snapshot = {
            "floor": floor,
            "template_key": template.key,
            "enemy_hp": enemy_hp,
            "boss_floor": boss_floor,
            "members": [{"user_id": int(row["user_id"]), "hp": int(row["current_hp"])} for row in rows],
        }
        async with database_lock:
            DB.execute(
                "UPDATE roguelike_runs SET combat_pending=1,snapshot_json=?,updated_at=? WHERE run_id=?",
                (dumps_json(snapshot), time.time(), int(run_id)),
            )
            DB.commit()
        label = "BOSS CHECKPOINT" if boss_floor else template.name
        await channel.send(
            f"⚔️ **Roguelike Floor {floor} — {label}**\n"
            f"Enemy HP: **{enemy_hp:,}** | Tier **{tier}**"
        )
        rounds = 0
        while enemy.hp > 0 and any(unit.hp > 0 for unit in party) and rounds < BATTLE_MAX_CLASHES:
            rounds += 1
            for fighter in party:
                if fighter.hp <= 0 or enemy.hp <= 0:
                    continue
                card = choose_combat_card(fighter, enemy)
                enemy_card = choose_combat_card(enemy, fighter)
                outcome = resolve_clash(fighter, enemy, card, enemy_card, "spar", guild.id)
                await send_clash_embed(
                    channel,
                    rounds,
                    fighter,
                    enemy,
                    card,
                    enemy_card,
                    outcome,
                    title_prefix=f"Floor {floor} ",
                )
                if fighter.hp <= 0 or enemy.hp <= 0:
                    break
                await asyncio.sleep(BATTLE_MESSAGE_DELAY)
        won = enemy.hp <= 0 and any(unit.hp > 0 for unit in party)
        async with database_lock:
            latest_run = DB.execute("SELECT * FROM roguelike_runs WHERE run_id=?", (int(run_id),)).fetchone()
            for fighter, row in zip(party, rows):
                hp = fighter.hp
                if won and hp <= 0:
                    hp = max(1, math.ceil(fighter.max_hp * 0.25))
                offers = generate_rogue_offers_locked(DB, latest_run, row) if won else []
                if offers:
                    _discover_notes_locked(
                        int(latest_run["guild_id"]),
                        int(row["user_id"]),
                        [pair for offer in offers for pair in offer_discoveries(offer)],
                    )
                DB.execute(
                    "UPDATE roguelike_members SET current_hp=?,defeated=?,offers_json=? WHERE run_id=? AND user_id=?",
                    (hp, 0 if won else 1, dumps_json(offers), int(run_id), int(row["user_id"])),
                )
            if won:
                checkpoint = "choice" if boss_floor else ""
                DB.execute(
                    "UPDATE roguelike_runs SET floor=floor+1,combat_pending=0,snapshot_json='{}',checkpoint_state=?,updated_at=? WHERE run_id=?",
                    (checkpoint, time.time(), int(run_id)),
                )
            else:
                delete_rogue_run_locked(DB, int(run_id))
            DB.commit()
        if won:
            suffix = " Host must then Cash Out or Ascend." if boss_floor else ""
            await channel.send(
                f"✅ **Floor {floor} cleared in {rounds} rounds.** "
                f"Pick one of three offers, or **Choose ticket** to skip them for "
                f"{ROGUE_TICKET_MIN}–{ROGUE_TICKET_MAX} Pool Tickets.{suffix}"
            )
            await send_rogue_panel(channel, run_id)
        else:
            await channel.send("💀 **The party fell.** All unbanked run rewards were destroyed.")
    finally:
        for key in keys:
            active_battle_users.discard(key)
        active_rogue_encounters.discard(int(run_id))
        await release_combat_locks(guild.id, user_ids)


class RogueInviteView(discord.ui.View):
    def __init__(self, run_id: int, host_id: int):
        super().__init__(timeout=180)
        self.run_id = run_id
        self.host_id = host_id
        self.message: Optional[discord.Message] = None
        self.resolved = False

    async def _close(self, interaction: discord.Interaction, content: str) -> None:
        self.resolved = True
        for item in self.children:
            if hasattr(item, "disabled"):
                item.disabled = True
        await interaction.response.edit_message(content=content, view=self, embed=None)
        self.stop()

    @discord.ui.button(label="Join", style=discord.ButtonStyle.success, emoji="🤝")
    async def join(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if self.resolved or not isinstance(interaction.user, discord.Member):
            return
        if interaction.user.id == self.host_id:
            await interaction.response.send_message("Wait for a partner to join.", ephemeral=True)
            return
        try:
            await add_rogue_member(self.run_id, interaction.user)
        except ValueError as exc:
            await interaction.response.send_message(str(exc), ephemeral=True)
            return
        self.resolved = True
        for item in self.children:
            if hasattr(item, "disabled"):
                item.disabled = True
        await interaction.response.edit_message(
            content=f"{interaction.user.mention} joined. The coop run is live.",
            view=self,
        )
        self.stop()
        await send_rogue_panel(interaction.channel, self.run_id)

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.danger)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if self.resolved:
            return
        if interaction.user.id != self.host_id:
            await interaction.response.send_message("Only the host can cancel this invite.", ephemeral=True)
            return
        async with database_lock:
            delete_rogue_run_locked(DB, self.run_id)
            DB.commit()
        await self._close(interaction, "Coop invite cancelled.")

    async def on_timeout(self) -> None:
        if self.resolved:
            return
        self.resolved = True
        async with database_lock:
            run = DB.execute("SELECT status FROM roguelike_runs WHERE run_id=?", (self.run_id,)).fetchone()
            if run is not None and str(run["status"]) == "invited":
                delete_rogue_run_locked(DB, self.run_id)
                DB.commit()
        if self.message is not None:
            try:
                await self.message.edit(content="The coop invite expired.", view=None)
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                pass


class RogueDeckPickView(discord.ui.View):
    def __init__(self, run_id: int, choice: int, deck: Sequence[str]):
        super().__init__(timeout=90)
        self.run_id = run_id
        self.choice = choice
        for slot in range(1, 6):
            card_id = deck[slot - 1] if slot <= len(deck) else ""
            card = CARDS_BY_ID.get(str(card_id))
            label = f"{slot}. {card.name if card else (card_id or 'Empty')}"[:80]
            button = discord.ui.Button(
                label=label,
                style=discord.ButtonStyle.primary,
                row=0 if slot <= 3 else 1,
            )
            button.callback = self._make_callback(slot)
            self.add_item(button)

    def _make_callback(self, slot: int):
        async def _callback(interaction: discord.Interaction) -> None:
            if not isinstance(interaction.user, discord.Member):
                return
            run, _rows = await load_rogue_run(self.run_id)
            if run is None:
                await interaction.response.send_message("That run is over.", ephemeral=True)
                return
            message = await choose_rogue_offer(interaction.user, run, self.choice, replace_slot=slot)
            if message == "replace_slot" or message.startswith("Choose"):
                await interaction.response.send_message(message, ephemeral=True)
                return
            for item in self.children:
                if hasattr(item, "disabled"):
                    item.disabled = True
            await interaction.response.edit_message(content=f"✅ {message}", embed=None, view=self)
            await send_rogue_panel(interaction.channel, self.run_id)
        return _callback


class RogueAbandonView(discord.ui.View):
    def __init__(self, run_id: int, host_id: int):
        super().__init__(timeout=30)
        self.run_id = run_id
        self.host_id = host_id

    @discord.ui.button(label="Confirm abandon", style=discord.ButtonStyle.danger)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if interaction.user.id != self.host_id:
            await interaction.response.send_message("Only the host can abandon the run.", ephemeral=True)
            return
        async with database_lock:
            delete_rogue_run_locked(DB, self.run_id)
            DB.commit()
        await interaction.response.edit_message(content="Run abandoned; all unbanked rewards were destroyed.", view=None)

    @discord.ui.button(label="Keep running", style=discord.ButtonStyle.secondary)
    async def keep(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await interaction.response.edit_message(content="The run continues.", view=None)


class RogueRunView(discord.ui.View):
    def __init__(self, run_id: int, *, host_id: int, checkpoint: bool, any_offers: bool):
        super().__init__(timeout=None)
        self.run_id = run_id
        self.host_id = host_id
        self.checkpoint = checkpoint
        self.any_offers = any_offers
        self.continue_run.disabled = bool(any_offers or checkpoint)
        self.offer_one.disabled = not any_offers
        self.offer_two.disabled = not any_offers
        self.offer_three.disabled = not any_offers
        self.choose_ticket.disabled = not any_offers
        self.cash_out.disabled = not checkpoint
        self.ascend.disabled = not checkpoint

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if not isinstance(interaction.user, discord.Member):
            return False
        run, rows = await load_rogue_run(self.run_id)
        if run is None or str(run["status"]) != "active":
            await interaction.response.send_message("That run is over.", ephemeral=True)
            return False
        if all(int(row["user_id"]) != interaction.user.id for row in rows):
            await interaction.response.send_message("You are not in this run.", ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Continue", style=discord.ButtonStyle.success, emoji="⚔️", row=0)
    async def continue_run(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if self.run_id in active_rogue_encounters:
            await interaction.response.send_message("This run is already fighting.", ephemeral=True)
            return
        run, rows = await load_rogue_run(self.run_id)
        if run is None:
            await interaction.response.send_message("That run is over.", ephemeral=True)
            return
        if any(member_has_pending_offers(row) for row in rows):
            await interaction.response.send_message("Choose every pending reward first.", ephemeral=True)
            return
        if str(run["checkpoint_state"] or "") == "choice":
            await interaction.response.send_message("Cash Out or Ascend before the next floor.", ephemeral=True)
            return
        await interaction.response.defer()
        await run_rogue_encounter(interaction.channel, self.run_id)

    @discord.ui.button(label="Status", style=discord.ButtonStyle.secondary, emoji="📋", row=0)
    async def status(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        run, rows = await load_rogue_run(self.run_id)
        if run is None:
            await interaction.response.send_message("That run is over.", ephemeral=True)
            return
        await interaction.response.send_message(embed=rogue_status_embed(run, rows, interaction.guild), ephemeral=True)

    @discord.ui.button(label="Deck", style=discord.ButtonStyle.secondary, emoji="🃏", row=0)
    async def deck(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        run, rows = await load_rogue_run(self.run_id)
        if run is None or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message("That run is over.", ephemeral=True)
            return
        row = next((item for item in rows if int(item["user_id"]) == interaction.user.id), None)
        if row is None:
            await interaction.response.send_message("You are not in this run.", ephemeral=True)
            return
        await interaction.response.send_message(
            embed=rogue_deck_embed(row, title=f"{interaction.user.display_name}'s Run Deck"),
            ephemeral=True,
        )

    @discord.ui.button(label="Offer 1", style=discord.ButtonStyle.primary, row=1)
    async def offer_one(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._pick_offer(interaction, 1)

    @discord.ui.button(label="Offer 2", style=discord.ButtonStyle.primary, row=1)
    async def offer_two(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._pick_offer(interaction, 2)

    @discord.ui.button(label="Offer 3", style=discord.ButtonStyle.primary, row=1)
    async def offer_three(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        await self._pick_offer(interaction, 3)

    @discord.ui.button(label="Choose ticket", style=discord.ButtonStyle.secondary, emoji="🎟️", row=1)
    async def choose_ticket(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        run, _rows = await load_rogue_run(self.run_id)
        if run is None or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message("That run is over.", ephemeral=True)
            return
        message = await cash_rogue_offers_for_tickets(interaction.user, run)
        await interaction.response.send_message(message, ephemeral=True)
        if message.startswith("Skipped"):
            await send_rogue_panel(interaction.channel, self.run_id)

    async def _pick_offer(self, interaction: discord.Interaction, choice: int) -> None:
        run, _rows = await load_rogue_run(self.run_id)
        if run is None or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message("That run is over.", ephemeral=True)
            return
        message = await choose_rogue_offer(interaction.user, run, choice)
        if message == "replace_slot":
            row = next((item for item in _rows if int(item["user_id"]) == interaction.user.id), None)
            if row is None:
                await interaction.response.send_message("You are not in this run.", ephemeral=True)
                return
            offers = pending_offers(row)
            incoming = None
            if 1 <= choice <= len(offers):
                incoming = CARDS_BY_ID.get(str(offers[choice - 1].get("id") or ""))
            deck = [str(cid) for cid in loads_json(row["deck_json"], [])]
            await interaction.response.send_message(
                embed=rogue_deck_embed(
                    row,
                    incoming=incoming,
                    title="Place this page in your run deck",
                ),
                view=RogueDeckPickView(self.run_id, choice, deck),
                ephemeral=True,
            )
            return
        await interaction.response.send_message(message, ephemeral=True)
        if message.startswith("Selected"):
            await send_rogue_panel(interaction.channel, self.run_id)

    @discord.ui.button(label="Loadout", style=discord.ButtonStyle.secondary, row=2)
    async def loadout(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        run, rows = await load_rogue_run(self.run_id)
        if run is None or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message("That run is over.", ephemeral=True)
            return
        row = next((item for item in rows if int(item["user_id"]) == interaction.user.id), None)
        if row is None:
            await interaction.response.send_message("You are not in this run.", ephemeral=True)
            return
        loot = loads_json(row["loot_json"], [])
        options = []
        for reward in loot:
            category = str(reward.get("category") or "")
            if category not in {"weapon", "outfit"}:
                continue
            item_id = str(reward.get("id") or "")
            name = str(reward.get("name") or item_id)
            options.append(discord.SelectOption(label=name[:100], value=f"{category}:{item_id}"[:100], description=category))
        if not options:
            await interaction.response.send_message(
                f"Run deck uses your current haul.\nWeapon: `{row['weapon_id']}`\nOutfit: `{row['outfit_id']}`\nNo unbanked weapons or outfits to swap yet.",
                ephemeral=True,
            )
            return

        view = discord.ui.View(timeout=60)
        select = discord.ui.Select(placeholder="Equip unbanked gear for this run", options=options[:25])

        async def _selected(select_interaction: discord.Interaction) -> None:
            category, item_id = str(select.values[0]).split(":", 1)
            latest, _ = await load_rogue_run(self.run_id)
            if latest is None or not isinstance(select_interaction.user, discord.Member):
                await select_interaction.response.send_message("That run is over.", ephemeral=True)
                return
            text = await equip_rogue_loadout(select_interaction.user, latest, category, item_id)
            await select_interaction.response.send_message(text, ephemeral=True)
            if text.startswith("Equipped"):
                await send_rogue_panel(select_interaction.channel, self.run_id)

        select.callback = _selected
        view.add_item(select)
        await interaction.response.send_message("Swap a weapon or outfit from this run's haul:", view=view, ephemeral=True)

    @discord.ui.button(label="Cash Out", style=discord.ButtonStyle.success, row=2)
    async def cash_out(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        run, _rows = await load_rogue_run(self.run_id)
        if run is None or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message("That run is over.", ephemeral=True)
            return
        ok, message = await cash_out_rogue(interaction.user, run)
        await interaction.response.send_message(("🏦 " if ok else "⚠️ ") + message)

    @discord.ui.button(label="Ascend", style=discord.ButtonStyle.primary, row=2)
    async def ascend(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        run, rows = await load_rogue_run(self.run_id)
        if run is None or not isinstance(interaction.user, discord.Member):
            await interaction.response.send_message("That run is over.", ephemeral=True)
            return
        if interaction.user.id != int(run["host_id"]) or str(run["checkpoint_state"] or "") != "choice":
            await interaction.response.send_message("Only the host may Ascend after a boss checkpoint.", ephemeral=True)
            return
        if any(member_has_pending_offers(row) for row in rows):
            await interaction.response.send_message("Every player must choose first.", ephemeral=True)
            return
        async with database_lock:
            DB.execute(
                "UPDATE roguelike_runs SET checkpoint_state='',updated_at=? WHERE run_id=?",
                (time.time(), self.run_id),
            )
            DB.commit()
        await interaction.response.send_message("Ascending. The entire haul stays unbanked and at risk.")
        await send_rogue_panel(interaction.channel, self.run_id)

    @discord.ui.button(label="Abandon", style=discord.ButtonStyle.danger, row=3)
    async def abandon(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        if interaction.user.id != self.host_id:
            await interaction.response.send_message("Only the host can abandon the run.", ephemeral=True)
            return
        await interaction.response.send_message(
            "This destroys all unbanked rewards.",
            view=RogueAbandonView(self.run_id, self.host_id),
            ephemeral=True,
        )


@bot.group(name="rogue", invoke_without_command=True)
@commands.guild_only()
async def rogue_group(ctx: commands.Context) -> None:
    await ctx.send("Use `!rogue restart` to force-clear a stuck roguelike run.")


@rogue_group.command(name="restart", aliases=["reset", "clear"])
@commands.guild_only()
async def rogue_restart_command(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member) or ctx.guild is None:
        return
    async with database_lock:
        run = rogue_run_locked(DB, ctx.guild.id, ctx.author.id)
        if run is None:
            run_id = None
            floor = 0
            user_ids: List[int] = []
        else:
            run_id = int(run["run_id"])
            floor = int(run["floor"])
            user_ids = [int(row["user_id"]) for row in rogue_member_rows_locked(DB, run_id)]
    if run_id is None:
        await ctx.send("You do not have an active roguelike run.")
        return
    await force_clear_rogue_run(ctx.guild.id, run_id, user_ids)
    await ctx.send(
        f"{ctx.author.mention} force-cleared the Floor {floor} roguelike run. "
        "Unbanked rewards were destroyed. Start a new one with `!solo` or `!coop`."
    )


@bot.command(name="solo")
@commands.guild_only()
async def solo_command(ctx: commands.Context) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    try:
        run_id = await create_rogue_run(ctx.author, [ctx.author], invited=False)
    except ValueError as exc:
        await ctx.send(str(exc))
        return
    await ctx.send(
        f"{ctx.author.mention} started a solo roguelike run with a random E-rank weapon, outfit, and deck."
    )
    await send_rogue_panel(ctx.channel, run_id)


@bot.command(name="coop")
@commands.guild_only()
async def coop_command(ctx: commands.Context, partner: Optional[discord.Member] = None) -> None:
    if not isinstance(ctx.author, discord.Member):
        return
    try:
        run_id = await create_rogue_run(ctx.author, [ctx.author], invited=True)
    except ValueError as exc:
        await ctx.send(str(exc))
        return
    view = RogueInviteView(run_id, ctx.author.id)
    ping = partner.mention if partner is not None and partner.id != ctx.author.id else "another fixer"
    message = await ctx.send(
        f"{ctx.author.mention} opened a coop roguelike invite. {ping} can press **Join**. "
        f"Each fixer starts with a random E-rank kit.",
        view=view,
    )
    view.message = message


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
            "`!fixer` — HP, rank, trait, passive, gear and prepared dialogues\n"
            "`!dialog` — custom raid death / victory / Medicament / Trickster / Nightmare / Your Shield lines\n"
            "`!deck` — view your five equipped cards and their art\n"
            "`!cards` — interactive card selection and deck builder\n"
            "`!card <name>` — inspect one card\n"
            "`!setcard <1-5> <name>` — text-based deck edit\n"
            "`!gear` — inspect equipped weapon and outfit\n"
            "`!inventory` — browse saved weapons/outfits/traits; Select an item, then Equip or Read\n"
            "`!notes` — Fixer notes: discovered weapons, outfits, traits, cards, E.G.O gifts and statuses\n"
            "`!preset save/load/list/delete` — 20 full build presets (weapon + outfit + trait + five saved pages)\n"
            "`!equipweapon <name>` / `!equipoutfit <name>` / `!equiptrait <name>` — equip saved build pieces by name"
        ),
        inline=False,
    )
    embed.add_field(
        name="Battles",
        value=(
            "`!spar @member` — temporary HP; tickets + 200/100 Arena XP for winner/loser\n"
            "`!battle @member` — stops at 50%; tickets + 500/250 Arena XP\n"
            "`!deathmatch @member` — fights to 0; 5–8 Pool + guaranteed Unique; transfers 2,000 Arena XP\n"
            "`!spar2 @ally @enemy1 @enemy2` / `!battle2` / `!deathmatch2` — 2v2; any one enemy Accepts; "
            "pairs highest clash rolls, and in 2v1 the leftover page free-hits with dodge/armour\n"
            "`!raid` — show the active raid/lobby; raid bosses use multi-target and Mass Attacks\n"
            "`!pve` / `!pve fight <name>` / `!pve equip <name>` — rank-gated NPC receptions, XP/tickets and deck unlocks\n"
            "`!solo` / `!coop` — start a roguelike run with a random E-rank kit; Continue, rewards, Choose ticket, Cash Out and Ascend are buttons\n"
            "`!rogue restart` — force-clear a stuck roguelike run after a bot restart\n"
            "`!arenaxp [@member]` / `!xpleaderboard` — personal Arena XP, rank progress and Top 10"
        ),
        inline=False,
    )
    embed.add_field(
        name="Tickets, Rolls and Storage",
        value=(
            "`!balance` — check Pool, Unique and Mythical Tickets\n"
            "`!gacha` — ticket roll panel (pool ×10 / unique / mythical ×1)\n"
            "`!pivo` — attach an image to set your fixer portrait\n"
            "`!rerolltrait [1-10]` — normal trait rolls; every result is stored\n"
            "`!rollweapon [1-10]` / `!rolloutfit [1-10]` — normal multi-rolls\n"
            "`!unique <weapon|outfit|trait> [1-10]` — spend Unique Tickets for Legendary/Mythic\n"
            "`!inventory` — Equip / Read / Sell copies / Tickets forge / Implants / Fixer notes\n"
            "`!notes` — open the Fixer notes codex\n"
            "`!traits` — open inventory on the Traits tab (Equip / Read)\n"
            "`!implants` — open implant skeleton and feed tickets for infinite levels\n"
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
            "`!raid summon <boss>` — summoner/admin immediate raid lobby in the raid channel\n"
            "`!raid hard <boss>` — same lobby, forced Hard Mode\n"
            "`!give @member <tickets|unique|mythical|arenaxp|weapon|outfit|trait|hp> <value>` — admin grant tool\n"
            "`!remove @member <tickets|unique|mythical|arenaxp|weapon|outfit|trait> <value>` — admin removal tool\n"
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
    player = await get_player(member)
    net_xp = int(stats["net_xp"])
    next_rank, next_need = next_rank_threshold(net_xp)
    if next_rank is None or next_need is None:
        progress = "max rank"
    else:
        progress = f"{net_xp:,} / {next_need:,} XP to {next_rank}"
    await ctx.send(
        f"🏆 **{member.display_name}'s Arena XP**\n"
        f"Rank: **{player['rank']}** ({progress})\n"
        f"Net: **{net_xp:+,} XP** | Earned: **{int(stats['xp_earned']):,}** | "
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
        rank = rank_from_arena_xp(int(row["net_xp"]))
        lines.append(
            f"**{index}. {name}** — **{rank}** • {int(row['net_xp']):+,} net XP "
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
            "Use `!fixer` to view your rank, HP, trait, passive and equipment. Rank is tied to Arena XP, not Discord roles: **E 0 / D 1,000 / C 5,000 / B 25,000 / A 100,000 / S 250,000**. Crossing a threshold immediately applies that rank's HP, Light and damage. Real HP and rank damage are deliberately decoupled: the current durability curve is 2.5× the old reference curve while normal attack damage still uses the old reference values. Every normal message heals 1–2% max HP.\n\n"
            "**2. Build, draw, discard and exhaust**\n"
            "Use `!cards` and equip five normal pages. At battle start the bot shuffles those pages, draws up to four into your hand, and automatically chooses an affordable page. Used melee pages enter the discard pile; when the draw pile empties, that pile is shuffled back. A discard effect removes pages from the current hand and can activate discard-build rewards. Ranged pages instead become **Exhausted** after use and cannot return naturally: `Reload` restores one random exhausted page, while `Bayonet Combat` restores several. Unique weapons add a sixth signature page outside the five normal slots.\n\n"
            "**2b. Page weights**\n"
            "Automatic combat uses tactical page weights again: cheap/setup pages have a higher baseline selection weight, while expensive finishers are naturally rarer until their conditions make them valuable. Your actual five-card draw/discard pile still matters, and duplicate cards naturally appear more often.\n\n"
            "**3. Light by rank**\n"
            "Higher grades have more maximum Light and stronger passive regeneration. Every clash restores the grade's normal Light amount before choosing a page, and winning several clashes restores an additional Light burst. Pages and gear can restore even more.\n\n"
            "**4. Trait, gear and inventory**\n"
            "Your permanent trait changes how a build works. `!rollweapon` and `!rolloutfit` can roll gear from any grade; every result is saved and equipped automatically. Use `!inventory` to open your bag: pick an item from the menu, then **Equip** or **Read**. Text commands `!equipweapon` / `!equipoutfit` / `!equiptrait` still work. Some Shi outfits add battle-only reserve HP: it raises starting/max battle HP, but once lost it cannot be healed. Hanafuda rewards discarding, Liu gear supports Burn, Kurokumo supports Bleed, and Dong-hwan is now a Dodge→Bleed pursuit deck. Kalo supports ranged reload loops. Luvria's **outfit** grants status nullification into Concepts/Shield; her staff upgrades that engine and supplies Concept of Nullification + Hopefull Tomorrow. Agna improves Hana pages into a Hexagram/True-Armour/Thorns deck and generates Hollow Point at 30 Hexagrams; her Evade is intentionally tiny and she cannot gain Guard Shield. Shields are temporary Guard HP based on the old rank durability curve rather than enlarged real HP; they have a strict cap and decay by 20% after every clash. Mythic/S-rank ultimate pages use a higher minimum clash die roll so a 9–10 Light finisher is less likely to lose to a random low roll.\n\n"
            "**5. Fight and status damage**\n"
            "Challenge someone with `!spar`, `!battle`, or `!deathmatch`. They must accept. The bot draws pages and resolves every clash automatically. "
            "For 2v2 use `!spar2`, `!battle2`, or `!deathmatch2` with `@ally @enemy1 @enemy2` — any one enemy Accepts. Full rounds pair highest clash rolls cross-team; in 2v1 the singleton clashes the most damaging enemy page and the other page free-hits (dodge/block/armour still apply). "
            "**In player fights Burn ticks from the target's normal max HP (1.125% per stack). Raid bosses and roguelike enemies keep the raid tick (50,000 at 40 stacks). Burn specialists increase stack application/direct Burn-page pressure instead of multiplying stored tick damage. Both bypass ordinary Block, outfit armour and Guard Shield; explicit status resistance and Agna's weapon-generated True Armour still work.**\n\n"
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
        f"🎟️ {ctx.author.mention}, you have **{int(player['reroll_credits'] or 0)} Pool Ticket(s)**, "
        f"🌟 **{int(player.get('unique_tickets') or 0)} Unique Ticket(s)**, and "
        f"💠 **{int(player.get('mythical_tickets') or 0)} Mythical Ticket(s)**. "
        f"🏆 Arena XP: **{int(arena['net_xp']):+,}**. Normal rolls can be done ×10; "
        "Unique Tickets guarantee Legendary-or-Mythic results. Mythical Tickets guarantee a new Mythic you do not already own."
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
        if ctx.command and ctx.command.name in {"spar2", "battle2", "deathmatch2"}:
            await ctx.send(f"Usage: `!{ctx.command.name} @ally @enemy1 @enemy2`")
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


def ensure_single_bot_instance() -> None:
    """Kill leftover curfew_bot.py processes, then take an exclusive lock file."""
    global INSTANCE_LOCK_HANDLE
    my_pid = os.getpid()
    try:
        subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                (
                    "Get-CimInstance Win32_Process -Filter \"Name = 'python.exe'\" | "
                    f"Where-Object {{ $_.CommandLine -match 'curfew_bot' -and $_.ProcessId -ne {my_pid} }} | "
                    "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
                ),
            ],
            timeout=15,
            check=False,
        )
    except Exception:
        pass
    lock_path = Path(__file__).resolve().parent / "curfew_bot.lock"
    lock_file = open(lock_path, "a+b")
    try:
        import msvcrt
        lock_file.seek(0, os.SEEK_END)
        if lock_file.tell() < 1:
            lock_file.write(b"0")
            lock_file.flush()
        lock_file.seek(0)
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError as exc:
        lock_file.close()
        raise RuntimeError(
            "Another curfew_bot instance is already running (lock file held)."
        ) from exc
    lock_file.seek(0)
    lock_file.truncate()
    lock_file.write(str(my_pid).encode("ascii"))
    lock_file.flush()
    INSTANCE_LOCK_HANDLE = lock_file


def main() -> None:
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_TOKEN is missing. Put it in your .env file.")
    ensure_single_bot_instance()
    bot.run(token)


if __name__ == "__main__":
    main()
