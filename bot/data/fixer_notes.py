"""Fixer Notes: per-player discovery codex for gear, pages, gifts, and statuses."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from bot.data.cards import CARDS_BY_ID, COMBAT_CARDS, SYSTEM_LOCKED_CARD, SYSTEM_REST_CARD
from bot.data.identities import AMAMIYA_BITE_CARD_ID, AMAMIYA_YOU_DIE_CARD_ID
from bot.data.lyozes import EGO_GIFTS
from bot.data.models import CombatCard, OutfitItem, PersonalityTrait, WeaponItem
from bot.data.outfits import DEV_ONLY_OUTFIT_IDS, OUTFITS, OUTFITS_BY_ID
from bot.data.status_effects import STATUS_DEFINITIONS
from bot.data.traits import PERSONALITY_TRAITS, TRAITS_BY_NAME
from bot.data.weapons import DEV_ONLY_WEAPON_IDS, WEAPONS, WEAPONS_BY_ID

NOTE_CATEGORIES = ("weapon", "outfit", "trait", "card", "gift", "status")
NOTE_CATEGORY_LABELS = {
    "weapon": "Weapons",
    "outfit": "Outfits",
    "trait": "Traits",
    "card": "Cards",
    "gift": "E.G.O Gifts",
    "status": "Statuses",
}
NOTE_CATEGORY_ICONS = {
    "weapon": "⚔️",
    "outfit": "🥼",
    "trait": "🧬",
    "card": "🃏",
    "gift": "🎁",
    "status": "✴️",
}

HIDDEN_CARD_IDS = frozenset(
    {
        SYSTEM_REST_CARD.card_id,
        SYSTEM_LOCKED_CARD.card_id,
        AMAMIYA_BITE_CARD_ID,
        AMAMIYA_YOU_DIE_CARD_ID,
    }
)

NOTE_STATUSES: Dict[str, Tuple[str, str, str]] = {
    "burn": ("Burn", "<:burn:1537040432205144100>", "Deals damage when its combat tick resolves, then decays."),
    "bleed": ("Bleed", "<:bleed:1537040466489516142>", "Deals damage on its combat trigger, then decays."),
    "fragile": ("Fragile", "<:fragile:1537040404774654012>", "Increases incoming direct damage after other modifiers and weakens Block."),
    "protection": ("Protection", "<:protection:1537040370066784346>", "Reduces incoming direct damage."),
    "chill": ("Chill", "<:chill:1537040512844959794>", "Reduces maximum Light and Light gain; loses 1 stack each turn; eight stacks freeze one action."),
    "charge": ("Charge", "<:charge:1537042133192675408>", "A build resource spent by Charge pages."),
    "thorns": ("Thorns", "🌵", "Reflects a portion of a hit and consumes one stack."),
    "fairy": ("Fairy", "🧚", "Deals max-HP damage when the victim plays an offensive page, then decays."),
    "hexagram": ("Hexagram", "🔯", "Hana Association resource. Enough stacks convert into Hollow Point and related pages."),
    "bloodfeast": ("Bloodfeast", "🩸", "Stored blood resource. Capacity scales with max HP and fuels Bloodfeast pages."),
    "madness": ("Madness", "🌀", "Distortion pressure that grows during certain encounters and pages."),
    "shield": ("Guard Shield", "🛡️", "Temporary Guard HP that absorbs incoming damage before real HP."),
}
for _key, _definition in STATUS_DEFINITIONS.items():
    if _key not in NOTE_STATUSES:
        NOTE_STATUSES[_key] = (_definition.name, _definition.icon, _definition.description or "")

GIFT_STATUS_KEYS = {
    "frozen_rime": ("chill",),
    "crown_of_thorns": ("thorns", "shield"),
    "sanguine_goblet": ("bloodfeast",),
    "lightning_bottle": ("charge",),
}

STATUS_FIGHTER_ATTRS = {
    "burn": "burn",
    "bleed": "bleed",
    "fragile": "fragile",
    "protection": "protection",
    "chill": "chill",
    "charge": "charge",
    "thorns": "agna_thorns",
    "fairy": "fairy",
    "hexagram": "hexagrams",
    "bloodfeast": "bloodfeast",
    "madness": "madness",
    "shield": "shield",
}

FIXER_NOTES_SCHEMA_SQL = """
        CREATE TABLE IF NOT EXISTS fixer_notes (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            entry_id TEXT NOT NULL,
            discovered_at REAL NOT NULL,
            PRIMARY KEY (guild_id, user_id, category, entry_id)
        );
        CREATE INDEX IF NOT EXISTS idx_fixer_notes_owner
            ON fixer_notes(guild_id, user_id, category);
"""


@dataclass(frozen=True)
class NoteEntry:
    category: str
    entry_id: str
    title: str
    subtitle: str
    rarity: str = ""


def install_fixer_notes_schema(connection) -> None:
    connection.executescript(FIXER_NOTES_SCHEMA_SQL)


def _haystack(*parts: object) -> str:
    return " ".join(str(part or "") for part in parts).lower()


def statuses_mentioned(*parts: object) -> Tuple[str, ...]:
    text = _haystack(*parts)
    found: List[str] = []
    for key, (name, _icon, _desc) in NOTE_STATUSES.items():
        if key in text or name.lower() in text:
            found.append(key)
    return tuple(dict.fromkeys(found))


def related_discoveries(category: str, entry_id: str) -> List[Tuple[str, str]]:
    extras: List[Tuple[str, str]] = []
    if category == "weapon":
        item = WEAPONS_BY_ID.get(entry_id)
        if item is None:
            return extras
        if item.unique_card_id:
            extras.append(("card", item.unique_card_id))
        for card_id in item.extra_card_ids:
            extras.append(("card", str(card_id)))
        for status in statuses_mentioned(item.passive_name, item.passive_description, item.name):
            extras.append(("status", status))
    elif category == "outfit":
        item = OUTFITS_BY_ID.get(entry_id)
        if item is None:
            return extras
        for status in statuses_mentioned(item.passive_name, item.passive_description, item.name):
            extras.append(("status", status))
    elif category == "trait":
        item = TRAITS_BY_NAME.get(entry_id)
        if item is None:
            return extras
        for status in statuses_mentioned(item.passive_name, item.passive_description, item.description, item.name):
            extras.append(("status", status))
    elif category == "card":
        card = CARDS_BY_ID.get(entry_id)
        if card is None:
            return extras
        for tag in card.tags:
            if tag in NOTE_STATUSES:
                extras.append(("status", tag))
        for status in statuses_mentioned(card.passive_name, card.passive_description, card.name, " ".join(card.tags)):
            extras.append(("status", status))
    elif category == "gift":
        gift = EGO_GIFTS.get(entry_id)
        if gift is None:
            return extras
        for status in GIFT_STATUS_KEYS.get(entry_id, ()):
            extras.append(("status", status))
        for status in statuses_mentioned(gift.name, gift.description):
            extras.append(("status", status))
    return extras


def note_entry_known(category: str, entry_id: str) -> bool:
    if category == "weapon":
        return entry_id in WEAPONS_BY_ID and entry_id not in DEV_ONLY_WEAPON_IDS
    if category == "outfit":
        return entry_id in OUTFITS_BY_ID and entry_id not in DEV_ONLY_OUTFIT_IDS
    if category == "trait":
        return entry_id in TRAITS_BY_NAME
    if category == "card":
        return entry_id in CARDS_BY_ID and entry_id not in HIDDEN_CARD_IDS
    if category == "gift":
        return entry_id in EGO_GIFTS
    if category == "status":
        return entry_id in NOTE_STATUSES
    return False


def catalog_entries(category: str) -> List[NoteEntry]:
    entries: List[NoteEntry] = []
    if category == "weapon":
        for item in WEAPONS:
            if item.weapon_id in DEV_ONLY_WEAPON_IDS:
                continue
            entries.append(_weapon_entry(item))
    elif category == "outfit":
        for item in OUTFITS:
            if item.outfit_id in DEV_ONLY_OUTFIT_IDS:
                continue
            entries.append(_outfit_entry(item))
    elif category == "trait":
        for item in PERSONALITY_TRAITS:
            entries.append(_trait_entry(item))
    elif category == "card":
        for card in COMBAT_CARDS:
            if card.card_id in HIDDEN_CARD_IDS:
                continue
            entries.append(_card_entry(card))
    elif category == "gift":
        for gift in EGO_GIFTS.values():
            entries.append(
                NoteEntry("gift", gift.gift_id, gift.name, gift.description[:80], "E.G.O")
            )
    elif category == "status":
        for key, (name, icon, description) in NOTE_STATUSES.items():
            entries.append(NoteEntry("status", key, name, f"{icon} {description}"[:80]))
    rarity_rank = {"Mythic": 4, "Legendary": 3, "Very Rare": 2, "Rare": 1, "Common": 0, "E.G.O": 3}
    rank_order = {"S": 5, "A": 4, "B": 3, "C": 2, "D": 1, "E": 0}
    entries.sort(
        key=lambda entry: (
            -rarity_rank.get(entry.rarity, -1),
            -rank_order.get(entry.subtitle.split()[0] if entry.subtitle else "", -1),
            entry.title.lower(),
        )
    )
    return entries


def catalog_total(category: str) -> int:
    return len(catalog_entries(category))


def _weapon_entry(item: WeaponItem) -> NoteEntry:
    extra = f" | +{CARDS_BY_ID[item.unique_card_id].name}" if item.unique_card_id and item.unique_card_id in CARDS_BY_ID else ""
    return NoteEntry(
        "weapon",
        item.weapon_id,
        item.name,
        f"{item.rank} Rank • DMG ×{item.damage_multiplier:.2f} • Clash {item.clash_bonus:+d}{extra}",
        item.rarity,
    )


def _outfit_entry(item: OutfitItem) -> NoteEntry:
    hp = f" • HP +{item.max_hp_bonus_percent:.0%}" if item.max_hp_bonus_percent else ""
    return NoteEntry(
        "outfit",
        item.outfit_id,
        item.name,
        f"{item.rank} Rank • Block +{item.block_percent:.0%} • Dodge +{item.dodge_percent:.0%}{hp}",
        item.rarity,
    )


def _trait_entry(item: PersonalityTrait) -> NoteEntry:
    return NoteEntry("trait", item.name, item.name, item.passive_name, item.tier)


def _card_entry(card: CombatCard) -> NoteEntry:
    locked = " • Signature" if card.weapon_only else ""
    return NoteEntry(
        "card",
        card.card_id,
        card.name,
        f"{card.rank} Rank • {card.cost} Light • Clash +{card.clash_bonus}{locked}",
        card.rank,
    )


def note_entry_for(category: str, entry_id: str) -> Optional[NoteEntry]:
    if category == "weapon":
        item = WEAPONS_BY_ID.get(entry_id)
        return _weapon_entry(item) if item else None
    if category == "outfit":
        item = OUTFITS_BY_ID.get(entry_id)
        return _outfit_entry(item) if item else None
    if category == "trait":
        item = TRAITS_BY_NAME.get(entry_id)
        return _trait_entry(item) if item else None
    if category == "card":
        card = CARDS_BY_ID.get(entry_id)
        return _card_entry(card) if card and card.card_id not in HIDDEN_CARD_IDS else None
    if category == "gift":
        gift = EGO_GIFTS.get(entry_id)
        if gift is None:
            return None
        return NoteEntry("gift", gift.gift_id, gift.name, gift.description[:80], "E.G.O")
    if category == "status":
        spec = NOTE_STATUSES.get(entry_id)
        if spec is None:
            return None
        name, icon, description = spec
        return NoteEntry("status", entry_id, name, f"{icon} {description}"[:80])
    return None


def note_detail_text(category: str, entry_id: str) -> Optional[str]:
    if category == "weapon":
        item = WEAPONS_BY_ID.get(entry_id)
        if item is None:
            return None
        text = (
            f"**{item.rarity} — {item.name}**\n"
            f"Rank {item.rank} | Damage ×{item.damage_multiplier:.2f} | Clash {item.clash_bonus:+d}\n\n"
            f"**{item.passive_name}**\n{item.passive_description}"
        )
        if item.unique_card_id and item.unique_card_id in CARDS_BY_ID:
            text += f"\n\n**Signature page:** {CARDS_BY_ID[item.unique_card_id].name}"
        if item.extra_card_ids:
            extras = [CARDS_BY_ID[cid].name for cid in item.extra_card_ids if cid in CARDS_BY_ID]
            if extras:
                text += f"\n**Extra pages:** {', '.join(extras)}"
        return text
    if category == "outfit":
        item = OUTFITS_BY_ID.get(entry_id)
        if item is None:
            return None
        hp = ""
        if item.max_hp_bonus_percent:
            hp = (
                f"Battle max HP +{item.max_hp_bonus_percent:.0%}"
                + (" (unhealable reserve)\n" if not item.bonus_hp_healable else "\n")
            )
        return (
            f"**{item.rarity} — {item.name}**\n"
            f"Rank {item.rank} | Block +{item.block_percent:.0%} | Dodge +{item.dodge_percent:.0%}\n"
            f"{hp}\n"
            f"**{item.passive_name}**\n{item.passive_description}"
        )
    if category == "trait":
        item = TRAITS_BY_NAME.get(entry_id)
        if item is None:
            return None
        return (
            f"**{item.tier} — {item.name}**\n"
            f"{item.description}\n\n"
            f"**{item.passive_name}**\n{item.passive_description}"
        )
    if category == "card":
        card = CARDS_BY_ID.get(entry_id)
        if card is None:
            return None
        locked = "\n**Signature page** — equipped with its weapon, not the five-card deck." if card.weapon_only else ""
        return (
            f"**{card.name}** — {card.rank} Rank{locked}\n"
            f"Cost {card.cost} Light | Clash +{card.clash_bonus} | Damage {card.damage_multiplier:.0%}\n"
            f"Block {card.block_percent:.0%} | Dodge {card.dodge_percent:.0%}\n\n"
            f"**{card.passive_name}**\n{card.passive_description}"
        )
    if category == "gift":
        gift = EGO_GIFTS.get(entry_id)
        if gift is None:
            return None
        return f"**{gift.name}**\n{gift.description}"
    if category == "status":
        spec = NOTE_STATUSES.get(entry_id)
        if spec is None:
            return None
        name, icon, description = spec
        return f"{icon} **{name}**\n{description}"
    return None


def fighter_status_keys(fighter: object) -> Tuple[str, ...]:
    found: List[str] = []
    for key, attr in STATUS_FIGHTER_ATTRS.items():
        if int(getattr(fighter, attr, 0) or 0) > 0:
            found.append(key)
    return tuple(found)


def card_status_keys(card: Optional[CombatCard]) -> Tuple[str, ...]:
    if card is None:
        return ()
    keys = [tag for tag in card.tags if tag in NOTE_STATUSES]
    keys.extend(statuses_mentioned(card.passive_name, card.passive_description, card.name))
    return tuple(dict.fromkeys(keys))


def offer_discoveries(offer: dict) -> List[Tuple[str, str]]:
    category = str(offer.get("category") or "")
    entry_id = str(offer.get("id") or "")
    if category == "mastery":
        category = "card"
    if category == "gift":
        return [("gift", entry_id)]
    if category in NOTE_CATEGORIES:
        return [(category, entry_id)]
    return []
