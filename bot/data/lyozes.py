"""V21 Lyozes quests, E.G.O gifts, and public identity metadata."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class QuestSpec:
    quest_id: str
    name: str
    description: str
    target: int
    art_filename: str = ""


@dataclass(frozen=True)
class EgoGiftSpec:
    gift_id: str
    name: str
    description: str


QUESTS: Dict[str, QuestSpec] = {
    "group_project": QuestSpec("group_project", "Group Project", "Spend 50 cumulative Charge; then gain +2 natural maximum and +15% direct damage for the encounter.", 50, "group_project.png"),
    "red_ledger": QuestSpec("red_ledger", "Red Ledger", "Inflict 40 cumulative Bleed; then future Bleed gains +1 and its damage heals you for 10%.", 40),
    "controlled_combustion": QuestSpec("controlled_combustion", "Controlled Combustion", "Inflict 40 cumulative Burn; then future Burn gains +1 and Burn pages deal +15% direct damage.", 40),
    "untouchable": QuestSpec("untouchable", "Untouchable", "Complete six successful Dodges; then gain +2 natural maximum and +10 Dodge points.", 6),
}

QUESTS_BY_NORMALISED_NAME = {
    "".join(ch for ch in spec.name.lower() if ch.isalnum()): spec
    for spec in QUESTS.values()
}

EGO_GIFTS: Dict[str, EgoGiftSpec] = {
    "frozen_rime": EgoGiftSpec("frozen_rime", "Frozen Rime", "Chill applications gain +1."),
    "crown_of_thorns": EgoGiftSpec("crown_of_thorns", "Crown of Thorns", "Start each encounter with 2 Thorns; Shield gains are 20% stronger."),
    "sanguine_goblet": EgoGiftSpec("sanguine_goblet", "Sanguine Goblet", "Bloodfeast capacity gains 12% max HP and starts 5% full."),
    "lightning_bottle": EgoGiftSpec("lightning_bottle", "Lightning in a Bottle", "Start each encounter with 6 Charge; Charge gains +1."),
    "eureka_lens": EgoGiftSpec("eureka_lens", "Eureka Lens", "Natural minimum +1; first natural maximum each encounter draws 1 and restores 1 Light."),
}

EGO_GIFTS_BY_NORMALISED_NAME = {
    "".join(ch for ch in spec.name.lower() if ch.isalnum()): spec
    for spec in EGO_GIFTS.values()
}

LYOZES_IDENTITIES = {
    "ella": ("ella_wintermoon_spear", "ella_wintermoon_armour", "S"),
    "jack": ("jack_goodhope_gloves", "jack_goodhope_armour", "A"),
    "ataraxia": ("ataraxia_claws", "ataraxia_robes", "A"),
    "falka": ("falka_exoskeleton", "falka_mad_scientist_robes", "A"),
    "gunha": ("gunha_ducky_pen", "gunha_lab_coat", "A"),
}
