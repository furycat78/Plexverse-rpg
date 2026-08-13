"""Infinite implant progression. Ticket XP follows the inventory forge rates."""
from __future__ import annotations

from typing import Dict, Tuple

from bot.config import POOL_TO_UNIQUE_RATE, UNIQUE_TO_MYTHICAL_RATE

IMPLANT_SLOTS = ("arms", "body", "legs")
IMPLANT_SLOT_LABELS = {
    "arms": "Arm Implants",
    "body": "Body Implant",
    "legs": "Leg Implants",
}
IMPLANT_SLOT_COLUMNS = {
    "arms": "implant_arms_xp",
    "body": "implant_body_xp",
    "legs": "implant_legs_xp",
}
IMPLANT_TICKET_COLUMNS = {
    "pool": "reroll_credits",
    "unique": "unique_tickets",
    "mythical": "mythical_tickets",
}
IMPLANT_TICKET_LABELS = {
    "pool": "Pool Ticket",
    "unique": "Unique Ticket",
    "mythical": "Mythical Ticket",
}

# 30 Pool → 1 Unique, 50 Unique → 1 Mythical.
IMPLANT_XP_PER_TICKET = {
    "pool": 1,
    "unique": int(POOL_TO_UNIQUE_RATE),
    "mythical": int(POOL_TO_UNIQUE_RATE) * int(UNIQUE_TO_MYTHICAL_RATE),
}

# Accelerating totals: each extra level is worth more than the last.
# damage/HP = linear*L + quad*L^2. Clash stays intentionally weak.
IMPLANT_ARM_DAMAGE_LINEAR = 0.007
IMPLANT_ARM_DAMAGE_QUAD = 0.0009
IMPLANT_BODY_HP_LINEAR = 0.009
IMPLANT_BODY_HP_QUAD = 0.0012
IMPLANT_LEG_CLASH_POWER = 1.18
IMPLANT_LEG_CLASH_DIVISOR = 9.5

IMPLANT_FILENAME = "implants_skeleton.png"


def implant_xp_to_next(level: int) -> int:
    """XP needed to go from `level` to `level + 1`. Grows forever."""
    rung = max(0, int(level)) + 1
    return max(50, int(round(48 * (rung ** 1.38) + 28)))


def implant_progress(total_xp: int) -> Tuple[int, int, int]:
    """Return (level, xp_into_current_level, xp_required_for_next)."""
    remaining = max(0, int(total_xp or 0))
    level = 0
    while level < 8000:
        need = implant_xp_to_next(level)
        if remaining < need:
            return level, remaining, need
        remaining -= need
        level += 1
    need = implant_xp_to_next(level)
    return level, remaining, need


def implant_level(total_xp: int) -> int:
    return implant_progress(total_xp)[0]


def implant_xp_from_player(player: Dict, slot: str) -> int:
    column = IMPLANT_SLOT_COLUMNS.get(slot)
    if not column:
        return 0
    return max(0, int(player.get(column) or 0))


def implant_arm_damage_bonus(level: int) -> float:
    n = max(0, int(level))
    return IMPLANT_ARM_DAMAGE_LINEAR * n + IMPLANT_ARM_DAMAGE_QUAD * n * n


def implant_body_hp_bonus(level: int) -> float:
    n = max(0, int(level))
    return IMPLANT_BODY_HP_LINEAR * n + IMPLANT_BODY_HP_QUAD * n * n


def implant_leg_clash_bonus(level: int) -> int:
    n = max(0, int(level))
    if n <= 0:
        return 0
    return max(0, int((n ** IMPLANT_LEG_CLASH_POWER) / IMPLANT_LEG_CLASH_DIVISOR))


def implant_bonus_text(slot: str, level: int) -> str:
    if slot == "arms":
        return f"+{implant_arm_damage_bonus(level):.1%} damage"
    if slot == "body":
        return f"+{implant_body_hp_bonus(level):.1%} max HP"
    return f"+{implant_leg_clash_bonus(level)} clash"
