"""Shared dataclass models for game content catalogs."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass(frozen=True)
class PersonalityTrait:
    tier: str
    name: str
    description: str
    passive_name: str
    passive_description: str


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
    # Additional signatures are additive and optional so every pre-V21 catalog
    # entry and persisted weapon ID remains source-compatible.
    extra_card_ids: Tuple[str, ...] = ()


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
    loot_weapon_id: Optional[str] = None
    loot_outfit_id: Optional[str] = None
