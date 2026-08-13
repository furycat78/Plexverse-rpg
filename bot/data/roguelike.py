"""Roguelike persistence, rewards, and encounter helpers.

Combat UI and Discord commands live in curfew_bot.py. This module is the
reconstructed source for the V21 roguelike catalog/schema (from
roguelike.cpython-314.pyc). It does not register ``!rogue`` commands.
"""
from __future__ import annotations

import json
import math
import random
import sqlite3
import time
from typing import Any, Dict, List, Optional, Set, Tuple

from bot.data.balance import GEAR_RARITY_WEIGHTS, RANK_ORDER
from bot.data.cards import COMBAT_CARDS
from bot.data.identities import (
    ATARAXIA_OUTFIT_ID,
    ATARAXIA_WEAPON_ID,
    ELLA_OUTFIT_ID,
    ELLA_WEAPON_ID,
    FALKA_OUTFIT_ID,
    FALKA_WEAPON_ID,
    GUNHA_OUTFIT_ID,
    GUNHA_WEAPON_ID,
    JACK_OUTFIT_ID,
    JACK_WEAPON_ID,
)
from bot.data.lyozes import EGO_GIFTS
from bot.data.models import PvENPCSpec
from bot.data.outfits import DEV_ONLY_OUTFIT_IDS, NON_ROLLABLE_OUTFIT_IDS, OUTFITS
from bot.data.pve import PVE_NPCS
from bot.data.raids import RAID_DEFINITIONS
from bot.data.traits import PERSONALITY_TRAITS
from bot.data.weapons import DEV_ONLY_WEAPON_IDS, NON_ROLLABLE_WEAPON_IDS, WEAPONS

ROGUE_SCHEMA_VERSION = 21
MASTERY_CAP = 3
OFFER_COUNT = 3
OFFER_CATEGORIES = ("mastery", "weapon", "outfit", "trait", "gift")
OFFER_WEIGHTS = (40, 18, 18, 16, 8)
ROGUE_STARTER_RANK = "E"
ROGUE_STARTER_DECK_SIZE = 5
ROGUE_TICKET_MIN = 5
ROGUE_TICKET_MAX = 20
# Clash/damage bonuses stay off for the first two tiers (floors 1–6).
ROGUE_BONUS_START_TIER = 3
# Distortion/raid kits only appear as bosses from floor 15 (tier 5).
ROGUE_RAID_BOSS_MIN_TIER = 5

ROGUE_SCHEMA_SQL = """
        CREATE TABLE IF NOT EXISTS card_mastery (
            guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            card_id TEXT NOT NULL, level INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (guild_id, user_id, card_id)
        );
        CREATE TABLE IF NOT EXISTS ego_gift_inventory (
            guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            gift_id TEXT NOT NULL, quantity INTEGER NOT NULL DEFAULT 1,
            PRIMARY KEY (guild_id, user_id, gift_id)
        );
        CREATE TABLE IF NOT EXISTS ego_gift_equipped (
            guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
            gift_id TEXT NOT NULL DEFAULT '',
            PRIMARY KEY (guild_id, user_id)
        );
        CREATE TABLE IF NOT EXISTS roguelike_runs (
            run_id INTEGER PRIMARY KEY AUTOINCREMENT,
            guild_id INTEGER NOT NULL,
            host_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            floor INTEGER NOT NULL DEFAULT 1,
            boss_cycle_json TEXT NOT NULL DEFAULT '[]',
            combat_pending INTEGER NOT NULL DEFAULT 0,
            snapshot_json TEXT NOT NULL DEFAULT '{}',
            checkpoint_state TEXT NOT NULL DEFAULT '',
            created_at REAL NOT NULL,
            updated_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS roguelike_members (
            run_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            deck_json TEXT NOT NULL,
            weapon_id TEXT NOT NULL,
            outfit_id TEXT NOT NULL,
            traits_json TEXT NOT NULL DEFAULT '[]',
            gifts_json TEXT NOT NULL DEFAULT '[]',
            current_hp INTEGER NOT NULL,
            max_hp INTEGER NOT NULL,
            offers_json TEXT NOT NULL DEFAULT '[]',
            provisional_mastery_json TEXT NOT NULL DEFAULT '{}',
            loot_json TEXT NOT NULL DEFAULT '[]',
            defeated INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (run_id, user_id),
            FOREIGN KEY (run_id) REFERENCES roguelike_runs(run_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_rogue_member_user
            ON roguelike_members(user_id);
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version INTEGER PRIMARY KEY,
            applied_at REAL NOT NULL
        );
        """


def install_rogue_schema(connection: sqlite3.Connection) -> None:
    """Install the versioned roguelike/mastery/gift persistence schema."""
    connection.executescript(ROGUE_SCHEMA_SQL)
    connection.execute(
        "INSERT OR IGNORE INTO schema_migrations(version,applied_at) VALUES(?,?)",
        (ROGUE_SCHEMA_VERSION, time.time()),
    )


def loads_json(value: Any, fallback: Any) -> Any:
    if not value:
        return fallback
    if not isinstance(value, str):
        return value
    try:
        parsed = json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return fallback
    return parsed if parsed is not None else fallback


def dumps_json(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"))


def rogue_tier(floor: int) -> int:
    return max(1, math.ceil(max(1, int(floor)) / 3))


def is_boss_floor(floor: int) -> bool:
    return max(1, int(floor)) % 3 == 0


def rogue_max_enemy_rank(floor: int, *, boss: bool = False) -> str:
    """Street-level kits on early floors; S-rank kits only after several checkpoints.

    Regular floors: E at tier 1, D at 2, … S at 6+.
    Boss floors sit one rank above the regular cap, still capped at S.
    """
    idx = (rogue_tier(floor) - 1) + (1 if boss else 0)
    return RANK_ORDER[min(max(0, idx), len(RANK_ORDER) - 1)]


def rogue_enemy_bonuses(tier: int) -> Tuple[int, float]:
    """Clash steps and damage bonus. Zero on floors 1–6 so E kits can clear the opening."""
    tier = max(1, int(tier))
    if tier < ROGUE_BONUS_START_TIER:
        return 0, 0.0
    steps = tier - 1
    return steps, 0.1 * steps


def _rogue_pve_specs_up_to(rank: str, *, exact: bool = False) -> List[PvENPCSpec]:
    cap = _rank_index(rank)
    specs: List[PvENPCSpec] = []
    for spec in PVE_NPCS.values():
        if spec.training_dummy:
            continue
        idx = _rank_index(spec.rank)
        if exact and idx != cap:
            continue
        if not exact and idx > cap:
            continue
        specs.append(spec)
    return specs


def rogue_regular_templates(floor: int) -> List[PvENPCSpec]:
    pool = _rogue_pve_specs_up_to(rogue_max_enemy_rank(floor, boss=False))
    return pool or _rogue_pve_specs_up_to("E")


def rogue_boss_candidates(floor: int) -> List[PvENPCSpec]:
    rank = rogue_max_enemy_rank(floor, boss=True)
    pool = _rogue_pve_specs_up_to(rank, exact=True) or _rogue_pve_specs_up_to(rank)
    if rogue_tier(floor) >= ROGUE_RAID_BOSS_MIN_TIER:
        seen = {spec.key for spec in pool}
        for spec in ROGUE_BOSS_TEMPLATES.values():
            if spec.key not in seen:
                pool.append(spec)
                seen.add(spec.key)
    return pool or list(ROGUE_BOSS_TEMPLATES.values())


def rogue_enemy_hp(
    floor: int,
    combined_party_max_hp: int,
    boss_floor: Optional[bool] = None,
    party_size: int = 1,
) -> int:
    """Player-scale endless-run HP: modest floor/tier growth, not a raid pool.

    Anchors to *average* party max HP so coop does not double the curve. Boss
    floors get a bump, then slow per-tier growth. The first two tiers sit below
    the late-game anchors so an E starter kit can actually clear the opening.
    """
    floor = max(1, int(floor))
    tier = max(1, math.ceil(floor / 3))
    if boss_floor is None:
        is_boss = floor % 3 == 0
    else:
        is_boss = bool(boss_floor)
    members = max(1, int(party_size))
    anchor = max(1, int(round(max(1, int(combined_party_max_hp)) / members)))
    base = 1.20 if is_boss else 0.75
    growth = 0.08 if is_boss else 0.06
    coop = 1.0 + 0.20 * (members - 1)
    if tier <= 1:
        early = 0.65
    elif tier == 2:
        early = 0.85
    else:
        early = 1.0
    return max(1, round(base * anchor * (1.0 + growth * (tier - 1)) * coop * early))


def rogue_boss_templates() -> Dict[str, PvENPCSpec]:
    bosses: Dict[str, PvENPCSpec] = {}
    for definition in RAID_DEFINITIONS.values():
        for boss in definition.bosses:
            bosses.setdefault(
                boss.key,
                PvENPCSpec(
                    boss.key,
                    boss.name,
                    "S",
                    boss.weapon_id,
                    boss.outfit_id,
                    tuple(boss.deck),
                    int(boss.max_hp),
                    0,
                    0,
                    0,
                    unlock_deck=False,
                ),
            )
    custom: Tuple[Tuple[str, str, str, str, str, Tuple[str, ...]], ...] = (
        (
            "ella_wintermoon",
            "Ella Wintermoon",
            ELLA_WEAPON_ID,
            ELLA_OUTFIT_ID,
            "S",
            ("another_day", "bodyguard", "back_to_back", "calculated", "discussion"),
        ),
        (
            "jack_goodhope",
            "Jack Goodhope",
            JACK_WEAPON_ID,
            JACK_OUTFIT_ID,
            "A",
            ("exploit_the_opening", "deflection", "discussion", "calculated", "emergency_potion"),
        ),
        (
            "ataraxia",
            "Ataraxia",
            ATARAXIA_WEAPON_ID,
            ATARAXIA_OUTFIT_ID,
            "A",
            ("bloodfeast", "blood_vortex", "punishment", "deflection", "adjacent_fates"),
        ),
        (
            "falka_cockburn",
            "Falka Cockburn",
            FALKA_WEAPON_ID,
            FALKA_OUTFIT_ID,
            "A",
            ("high_voltage", "beautiful_madness", "calculated", "discussion", "adjacent_fates"),
        ),
        (
            "gunha_cockburn",
            "Gunha Cockburn",
            GUNHA_WEAPON_ID,
            GUNHA_OUTFIT_ID,
            "A",
            ("calculated", "discussion", "exploit_the_opening", "deflection", "emergency_potion"),
        ),
    )
    for key, name, weapon_id, outfit_id, rank, deck in custom:
        bosses[key] = PvENPCSpec(
            key, name, rank, weapon_id, outfit_id, deck, 1, 0, 0, 0, unlock_deck=False,
        )
    return bosses


ROGUE_BOSS_TEMPLATES = rogue_boss_templates()


def _rank_index(rank: str) -> int:
    try:
        return RANK_ORDER.index(rank)
    except ValueError:
        return 0


def _gear_weight(item: Any, tier: int) -> float:
    rarity_w = max(0.01, float(GEAR_RARITY_WEIGHTS.get(getattr(item, "rarity", ""), 1)))
    return max(0.01, rarity_w * (1.0 + 0.1 * max(1, int(tier)) + _rank_index(getattr(item, "rank", "E"))))


def _card_has_tag(card: Any, tag: str) -> bool:
    return tag in getattr(card, "tags", ())


def _is_rogue_starter_card(card: Any) -> bool:
    if getattr(card, "rank", "") != ROGUE_STARTER_RANK:
        return False
    if getattr(card, "weapon_only", False):
        return False
    card_id = str(getattr(card, "card_id", "") or "")
    if not card_id or card_id.startswith("system_"):
        return False
    tags = getattr(card, "tags", ()) or ()
    if any(tag in tags for tag in ("ultimate", "raid", "training", "secret")):
        return False
    return True


def rogue_starter_weapons() -> List[Any]:
    return [
        item
        for item in WEAPONS
        if getattr(item, "rank", "") == ROGUE_STARTER_RANK
        and item.weapon_id not in NON_ROLLABLE_WEAPON_IDS
        and item.weapon_id not in DEV_ONLY_WEAPON_IDS
    ]


def rogue_starter_outfits() -> List[Any]:
    return [
        item
        for item in OUTFITS
        if getattr(item, "rank", "") == ROGUE_STARTER_RANK
        and item.outfit_id not in NON_ROLLABLE_OUTFIT_IDS
        and item.outfit_id not in DEV_ONLY_OUTFIT_IDS
    ]


def rogue_starter_cards() -> List[Any]:
    return [card for card in COMBAT_CARDS if _is_rogue_starter_card(card)]


def roll_rogue_starter_loadout() -> Tuple[str, str, List[str]]:
    """Fresh E-rank weapon, outfit, and five-page deck for a new run."""
    weapons = rogue_starter_weapons() or list(WEAPONS)
    outfits = rogue_starter_outfits() or list(OUTFITS)
    cards = rogue_starter_cards()
    weapon = random.choice(weapons)
    outfit = random.choice(outfits)
    if len(cards) >= ROGUE_STARTER_DECK_SIZE:
        deck = [card.card_id for card in random.sample(cards, ROGUE_STARTER_DECK_SIZE)]
    elif cards:
        deck = [card.card_id for card in cards]
        while len(deck) < ROGUE_STARTER_DECK_SIZE:
            deck.append(random.choice(cards).card_id)
    else:
        deck = [card.card_id for card in COMBAT_CARDS[:ROGUE_STARTER_DECK_SIZE]]
    return weapon.weapon_id, outfit.outfit_id, deck[:ROGUE_STARTER_DECK_SIZE]


def roll_rogue_ticket_payout() -> int:
    return random.randint(ROGUE_TICKET_MIN, ROGUE_TICKET_MAX)


def offer_key(offer: Dict[str, Any]) -> str:
    return f"{offer.get('category', '')}:{offer.get('id', '')}"


def format_offer(offer: Dict[str, Any]) -> str:
    category = str(offer.get("category") or "reward")
    name = str(offer.get("name") or offer.get("id") or "Unknown")
    return f"{category.title()}: {name}"


def pending_offers(row: sqlite3.Row) -> List[Dict[str, Any]]:
    offers = loads_json(row["offers_json"] if row else "[]", [])
    return offers if isinstance(offers, list) else []


def member_has_pending_offers(row: sqlite3.Row) -> bool:
    return bool(pending_offers(row))


def rogue_run_locked(connection: sqlite3.Connection, guild_id: int, user_id: int) -> Optional[sqlite3.Row]:
    return connection.execute(
        """
        SELECT r.* FROM roguelike_runs r
           JOIN roguelike_members m ON m.run_id=r.run_id
           WHERE r.guild_id=? AND m.user_id=?
             AND r.status IN ('invited','active')
           ORDER BY r.run_id DESC LIMIT 1
        """,
        (int(guild_id), int(user_id)),
    ).fetchone()


def rogue_member_rows_locked(connection: sqlite3.Connection, run_id: int) -> List[sqlite3.Row]:
    return list(
        connection.execute(
            "SELECT * FROM roguelike_members WHERE run_id=? ORDER BY user_id",
            (int(run_id),),
        ).fetchall()
    )


def delete_rogue_run_locked(connection: sqlite3.Connection, run_id: int) -> None:
    connection.execute("DELETE FROM roguelike_members WHERE run_id=?", (int(run_id),))
    connection.execute("DELETE FROM roguelike_runs WHERE run_id=?", (int(run_id),))


def choose_rogue_boss_locked(connection: sqlite3.Connection, run: sqlite3.Row) -> PvENPCSpec:
    used = loads_json(run["boss_cycle_json"], [])
    if not isinstance(used, list):
        used = []
    used_keys = {str(key) for key in used}
    candidates = rogue_boss_candidates(int(run["floor"]))
    available = [spec for spec in candidates if spec.key not in used_keys]
    if not available:
        available = list(candidates)
    template = random.choice(available)
    used.append(template.key)
    connection.execute(
        "UPDATE roguelike_runs SET boss_cycle_json=?,updated_at=? WHERE run_id=?",
        (dumps_json(used), time.time(), int(run["run_id"])),
    )
    return template


def rogue_reward_offer(
    connection: sqlite3.Connection,
    row: sqlite3.Row,
    tier: int,
    used: Set[str],
    guild_id: int,
) -> Optional[Dict[str, Any]]:
    category = random.choices(OFFER_CATEGORIES, weights=OFFER_WEIGHTS, k=1)[0]
    provisional = loads_json(row["provisional_mastery_json"], {})
    if not isinstance(provisional, dict):
        provisional = {}
    permanent_rows = connection.execute(
        "SELECT card_id,level FROM card_mastery WHERE guild_id=? AND user_id=?",
        (int(guild_id), int(row["user_id"])),
    ).fetchall()
    permanent = {str(record["card_id"]): int(record["level"]) for record in permanent_rows}

    offer: Optional[Dict[str, Any]] = None
    if category == "mastery":
        candidates = [
            card
            for card in COMBAT_CARDS
            if (not card.weapon_only)
            and (not _card_has_tag(card, "ultimate"))
            and max(int(permanent.get(card.card_id, 0)), int(provisional.get(card.card_id, 0) or 0)) < MASTERY_CAP
        ]
        if candidates:
            item = random.choice(candidates)
            level = max(int(permanent.get(item.card_id, 0)), int(provisional.get(item.card_id, 0) or 0)) + 1
            offer = {
                "category": "mastery",
                "id": item.card_id,
                "name": f"{item.name} - Mastery {level}",
                "level": level,
            }
    elif category == "weapon":
        candidates = [
            item
            for item in WEAPONS
            if item.weapon_id not in NON_ROLLABLE_WEAPON_IDS
            and item.weapon_id not in DEV_ONLY_WEAPON_IDS
        ]
        if candidates:
            weights = [_gear_weight(item, tier) for item in candidates]
            item = random.choices(candidates, weights=weights, k=1)[0]
            offer = {"category": "weapon", "id": item.weapon_id, "name": item.name}
    elif category == "outfit":
        candidates = [
            item
            for item in OUTFITS
            if item.outfit_id not in NON_ROLLABLE_OUTFIT_IDS
            and item.outfit_id not in DEV_ONLY_OUTFIT_IDS
        ]
        if candidates:
            weights = [_gear_weight(item, tier) for item in candidates]
            item = random.choices(candidates, weights=weights, k=1)[0]
            offer = {"category": "outfit", "id": item.outfit_id, "name": item.name}
    elif category == "trait":
        owned = set(loads_json(row["traits_json"], []))
        candidates = [item for item in PERSONALITY_TRAITS if item.name not in owned]
        if not candidates:
            candidates = list(PERSONALITY_TRAITS)
        item = random.choice(candidates)
        offer = {"category": "trait", "id": item.name, "name": item.name}
    else:
        owned = set(loads_json(row["gifts_json"], []))
        candidates = [item for item in EGO_GIFTS.values() if item.gift_id not in owned]
        if not candidates:
            candidates = list(EGO_GIFTS.values())
        item = random.choice(candidates)
        offer = {"category": "gift", "id": item.gift_id, "name": item.name}

    if offer is None or offer_key(offer) in used:
        return None
    return offer


def generate_rogue_offers_locked(
    connection: sqlite3.Connection,
    run: sqlite3.Row,
    row: sqlite3.Row,
) -> List[Dict[str, Any]]:
    tier = rogue_tier(int(run["floor"]))
    guild_id = int(run["guild_id"])
    offers: List[Dict[str, Any]] = []
    used: Set[str] = set()
    for _ in range(24):
        if len(offers) >= OFFER_COUNT:
            break
        offer = rogue_reward_offer(connection, row, tier, used, guild_id)
        if offer is None:
            continue
        offers.append(offer)
        used.add(offer_key(offer))
    return offers


def apply_offer_to_member_state(
    row: sqlite3.Row,
    offer: Dict[str, Any],
    *,
    replace_slot: Optional[int] = None,
    permanent_level: int = 0,
) -> Tuple[List[str], Dict[str, int], List[Dict[str, Any]], List[str], List[str], Optional[str]]:
    """Return updated (deck, provisional, loot, traits, gifts, error)."""
    deck = [str(cid) for cid in loads_json(row["deck_json"], [])][:5]
    provisional = {
        str(card_id): int(level)
        for card_id, level in loads_json(row["provisional_mastery_json"], {}).items()
    }
    loot = list(loads_json(row["loot_json"], []))
    traits = [str(name) for name in loads_json(row["traits_json"], [])]
    gifts = [str(gift_id) for gift_id in loads_json(row["gifts_json"], [])]
    category = str(offer.get("category") or "")
    offer_id = str(offer.get("id") or "")

    if category == "mastery":
        if offer_id not in deck:
            if replace_slot is None or replace_slot < 1 or replace_slot > 5:
                return deck, provisional, loot, traits, gifts, "replace_slot"
            deck[replace_slot - 1] = offer_id
        old = max(permanent_level, int(provisional.get(offer_id, 0)))
        provisional[offer_id] = min(MASTERY_CAP, old + 1)
    elif category == "trait":
        if offer_id not in traits:
            traits.append(offer_id)
        loot.append(offer)
    elif category == "gift":
        if offer_id not in gifts:
            gifts.append(offer_id)
        loot.append(offer)
    else:
        loot.append(offer)
    return deck, provisional, loot, traits, gifts, None


__all__ = (
    "MASTERY_CAP",
    "OFFER_COUNT",
    "ROGUE_BONUS_START_TIER",
    "ROGUE_BOSS_TEMPLATES",
    "ROGUE_RAID_BOSS_MIN_TIER",
    "ROGUE_SCHEMA_VERSION",
    "ROGUE_STARTER_DECK_SIZE",
    "ROGUE_STARTER_RANK",
    "ROGUE_TICKET_MAX",
    "ROGUE_TICKET_MIN",
    "apply_offer_to_member_state",
    "choose_rogue_boss_locked",
    "delete_rogue_run_locked",
    "dumps_json",
    "format_offer",
    "generate_rogue_offers_locked",
    "install_rogue_schema",
    "is_boss_floor",
    "loads_json",
    "member_has_pending_offers",
    "pending_offers",
    "rogue_boss_candidates",
    "rogue_boss_templates",
    "rogue_enemy_bonuses",
    "rogue_enemy_hp",
    "rogue_max_enemy_rank",
    "rogue_member_rows_locked",
    "rogue_regular_templates",
    "rogue_reward_offer",
    "rogue_run_locked",
    "rogue_tier",
    "roll_rogue_starter_loadout",
    "roll_rogue_ticket_payout",
)
