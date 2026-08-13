"""Shared combat-status definitions and core status mechanics.

This module deliberately has no dependency on ``curfew_bot``.  Any fighter-like
object with the documented attributes can use these helpers, which keeps normal
PvP, PvE, raids, and the roguelike on the same Chill/Light implementation.

Chill lifecycle:

1. ``apply_chill`` caps Chill at eight and clamps current Light immediately.
2. ``gain_light`` taxes every Light-gain event by ``floor(Chill / 4)``.
3. At eight stacks, ``begin_frozen_action`` spends no page or Light and marks the
   virtual action as dice-locked.
4. ``finish_frozen_action`` resets Chill only after that skipped action resolves.
5. ``decay_chill_turn`` removes 1 stack from non-raid-boss fighters at the end of
   each turn. Stacks at the freeze cap are left for the frozen action to thaw.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, List, Mapping, MutableSequence, Optional


@dataclass(frozen=True)
class StatusDefinition:
    key: str
    name: str
    icon: str
    positive: bool
    stack_cap: Optional[int] = None
    description: str = ""


CHILL_STACK_CAP = 8
FRAGILE_DAMAGE_PER_STACK = 0.10

STATUS_DEFINITIONS: Mapping[str, StatusDefinition] = {
    "fragile": StatusDefinition(
        "fragile",
        "Fragile",
        "<:fragile:1537040404774654012>",
        False,
        description="Increases incoming direct damage after other modifiers and weakens Block.",
    ),
    "protection": StatusDefinition(
        "protection",
        "Protection",
        "<:protection:1537040370066784346>",
        True,
        description="Reduces incoming direct damage.",
    ),
    "burn": StatusDefinition(
        "burn",
        "Burn",
        "<:burn:1537040432205144100>",
        False,
        description="Deals damage when its combat tick resolves, then decays.",
    ),
    "bleed": StatusDefinition(
        "bleed",
        "Bleed",
        "<:bleed:1537040466489516142>",
        False,
        description="Deals damage on its combat trigger, then decays.",
    ),
    "chill": StatusDefinition(
        "chill",
        "Chill",
        "<:chill:1537040512844959794>",
        False,
        CHILL_STACK_CAP,
        "Reduces maximum Light and Light gain; loses 1 stack each turn; eight stacks freeze one action.",
    ),
    "charge": StatusDefinition(
        "charge",
        "Charge",
        "<:charge:1537042133192675408>",
        True,
        description="A build resource spent by Charge pages.",
    ),
    "thorns": StatusDefinition(
        "thorns",
        "Thorns",
        "🌵",
        True,
        description="Reflects a portion of a hit and consumes one stack.",
    ),
}

STATUS_ICONS = {key: definition.icon for key, definition in STATUS_DEFINITIONS.items()}
STATUS_NAMES = {key: definition.name for key, definition in STATUS_DEFINITIONS.items()}


def effective_max_light(fighter: Any) -> int:
    """Return the fighter's current Light cap after Chill's floor-rounded tax."""
    chill = max(0, int(getattr(fighter, "chill", 0)))
    return max(0, int(getattr(fighter, "max_light", 0)) - chill // 2)


def clamp_light(fighter: Any) -> int:
    """Clamp current Light to the effective cap and return the resulting value."""
    fighter.light = max(
        0,
        min(int(getattr(fighter, "light", 0)), effective_max_light(fighter)),
    )
    return fighter.light


def gain_light(
    fighter: Any,
    amount: int,
    notes: Optional[MutableSequence[str]] = None,
    source: str = "Light",
) -> int:
    """Central Light-gain path used by regeneration, pages, and passives.

    Each individual gain event loses ``floor(Chill / 4)`` Light.  The result can
    never be negative and can never exceed the Chill-adjusted maximum.
    """
    requested = max(0, int(amount))
    chill_tax = min(requested, max(0, int(getattr(fighter, "chill", 0))) // 4)
    granted = requested - chill_tax
    before = int(getattr(fighter, "light", 0))
    fighter.light = min(effective_max_light(fighter), before + granted)
    actual = fighter.light - before
    if notes is not None and chill_tax:
        notes.append(
            f"{STATUS_ICONS['chill']} **Chill:** reduced {source} by "
            f"{chill_tax} Light."
        )
    return actual


def apply_chill(
    source: Any,
    target: Any,
    amount: int,
    *,
    ella_weapon_id: str = "ella_wintermoon_spear",
    raid_stack_multiplier: float = 1.0,
) -> int:
    """Apply Chill, including identity/gift bonuses and boss scaling.

    Returns the number of stacks that actually remained after the eight-stack
    cap. Crossing to eight queues exactly one frozen action.
    """
    amount = max(0, int(amount))
    if amount <= 0:
        return 0

    weapon = getattr(source, "weapon", None)
    if (
        getattr(weapon, "weapon_id", "") == ella_weapon_id
        and int(getattr(source, "actions_taken", 0)) >= 7
    ):
        amount += 2
    if "frozen_rime" in getattr(source, "ego_gifts", set()):
        amount += 1
    if getattr(target, "raid_boss_key", None):
        amount = max(1, math.ceil(amount * float(raid_stack_multiplier)))

    before = max(0, int(getattr(target, "chill", 0)))
    target.chill = min(CHILL_STACK_CAP, before + amount)
    applied = target.chill - before
    clamp_light(target)
    if target.chill >= CHILL_STACK_CAP and before < CHILL_STACK_CAP:
        target.frozen_actions_queued = int(
            getattr(target, "frozen_actions_queued", 0)
        ) + 1
    return applied


def reduce_chill(target: Any, amount: int) -> int:
    """Remove Chill stacks, clamp Light, and return the number removed."""
    before = max(0, int(getattr(target, "chill", 0)))
    target.chill = max(0, before - max(0, int(amount)))
    clamp_light(target)
    return before - target.chill


def decay_chill_turn(
    fighter: Any,
    notes: Optional[MutableSequence[str]] = None,
) -> int:
    """Remove 1 Chill from a player (or other non-raid-boss fighter) at turn end.

    Raid bosses use interval decay instead. Chill at the freeze cap is left
    alone so the queued frozen action can still thaw it to zero.
    """
    if getattr(fighter, "raid_boss_key", None):
        return 0
    if getattr(fighter, "frozen_action_pending", False):
        return 0
    before = max(0, int(getattr(fighter, "chill", 0)))
    if before <= 0 or before >= CHILL_STACK_CAP:
        return 0
    removed = reduce_chill(fighter, 1)
    if notes is not None and removed:
        member = getattr(fighter, "member", None)
        name = getattr(member, "display_name", None) or "fighter"
        notes.append(
            f"{STATUS_ICONS['chill']} Chill on {name} decayed {before} → {fighter.chill}."
        )
    return removed


def begin_frozen_action(fighter: Any, locked_card_id: str) -> bool:
    """Consume one queued freeze and prepare the zero-roll virtual action."""
    queued = int(getattr(fighter, "frozen_actions_queued", 0))
    if queued <= 0:
        return False
    fighter.frozen_actions_queued = queued - 1
    fighter.actions_taken = int(getattr(fighter, "actions_taken", 0)) + 1
    fighter.previous_card_id = getattr(fighter, "last_card_id", None)
    fighter.last_card_id = locked_card_id
    fighter.distinct_card_chain = 0
    fighter.dice_locked_turns = max(1, int(getattr(fighter, "dice_locked_turns", 0)))
    return True


def finish_frozen_action(
    fighter: Any,
    notes: Optional[MutableSequence[str]] = None,
) -> bool:
    """Thaw after the frozen virtual action has resolved.

    The base maximum Light becomes available again immediately. Current Light is
    not refilled; it simply remains legal under the restored cap.
    """
    if int(getattr(fighter, "chill", 0)) < CHILL_STACK_CAP:
        return False
    fighter.chill = 0
    clamp_light(fighter)
    if notes is not None:
        notes.append(
            f"{STATUS_ICONS['chill']} **Thawed:** Chill reset after the frozen action."
        )
    return True


def fragile_damage_multiplier(stacks: int) -> float:
    """Return the post-modifier Fragile amp: 5 stacks → 1.50."""
    stacks = max(0, int(stacks))
    if stacks <= 0:
        return 1.0
    return 1.0 + FRAGILE_DAMAGE_PER_STACK * stacks


def apply_fragile_to_damage(amount: int, stacks: int) -> int:
    """Apply Fragile after rank, weapon, card, and other offensive modifiers."""
    if amount <= 0:
        return amount
    multiplier = fragile_damage_multiplier(stacks)
    if multiplier <= 1.0:
        return int(amount)
    return max(1, round(int(amount) * multiplier))


def standard_negative_status_parts(fighter: Any) -> List[str]:
    """Render the central negative statuses for panels/logs."""
    parts: List[str] = []
    for key in ("burn", "bleed", "fragile"):
        value = int(getattr(fighter, key, 0))
        if value:
            parts.append(f"{STATUS_ICONS[key]} {STATUS_NAMES[key]} {value}")
    chill = int(getattr(fighter, "chill", 0))
    if chill:
        parts.append(
            f"{STATUS_ICONS['chill']} {STATUS_NAMES['chill']} "
            f"{chill}/{CHILL_STACK_CAP}"
        )
    return parts


__all__ = [
    "CHILL_STACK_CAP",
    "FRAGILE_DAMAGE_PER_STACK",
    "STATUS_DEFINITIONS",
    "STATUS_ICONS",
    "STATUS_NAMES",
    "StatusDefinition",
    "apply_chill",
    "apply_fragile_to_damage",
    "begin_frozen_action",
    "clamp_light",
    "decay_chill_turn",
    "effective_max_light",
    "finish_frozen_action",
    "fragile_damage_multiplier",
    "gain_light",
    "reduce_chill",
    "standard_negative_status_parts",
]
