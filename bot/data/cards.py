"""Combat cards / pages catalog."""
from __future__ import annotations

import re

from bot.data.identities import (
    AMAMIYA_BITE_CARD_ID,
    AMAMIYA_YOU_DIE_CARD_ID,
    GRANHIER_AZURE_FLAME_ID,
    GRANHIER_DRAZKHLOR_ID,
    RITA_AND_OVER_ID,
    RITA_EGO_ID,
    RITA_RUSH_FORWARD_ID,
    RITA_UP_ID,
    ROLAND_FURIOSO_MASS_ID,
    ROLAND_SCREAM_ID,
    ROLAND_THORNY_TENTACLE_ID,
)
from bot.data.models import CombatCard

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
    CombatCard("final_impromptu", "Final Impromptu", "S", 8, 15, 2.80, 0.25, 0.10, "Final Impromptu", "Argalia's signature finale. Purges negative statuses, consumes all Vibration for +1 clash and +10% damage per stack, and cannot be Dodged at 5 stacks.", "final_impromptu.jpg", ("resonance", "finisher", "ultimate"), True),

    # The Red Mist — all pages are locked to Mimicry's unique deck.
    CombatCard("upstanding_slash", "Upstanding Slash", "S", 2, 8, 1.70, 0.08, 0.00, "Momentum Through Violence", "On clash win draw 1 page. On hit restore 1 Light, letting Kali keep momentum without relying on a permanent cost mutation.", "upstanding_slash.jpg", ("offence", "slash", "draw", "red_mist"), True),
    CombatCard("spear", "Spear", "S", 2, 8, 1.70, 0.04, 0.00, "Piercing Momentum", "On clash win draw 1 page. On hit restore 1 Light, sustaining Kali's locked deck and aggressive tempo.", "spear.jpg", ("offence", "pierce", "draw", "red_mist"), True),
    CombatCard("level_slash", "Level Slash", "S", 2, 7, 1.65, 0.10, 0.00, "Level the Field", "On clash win restore 2 Light. On hit inflict 4 Bleed; if the target is already bleeding, draw 1 page.", "level_slash.jpg", ("offence", "slash", "bleed", "light", "red_mist"), True),
    CombatCard("focus_spirit", "Focus Spirit", "S", 3, 9, 1.40, 0.30, 0.00, "Focused Spirit", "Gain +3 clash on the next clash and +20% damage on the next attack. In E.G.O, also gain 1 Protection.", "focus_spirit.jpg", ("block", "setup", "red_mist"), True),
    CombatCard("onrush", "Onrush", "S", 4, 12, 2.30, 0.05, 0.00, "Onrush", "Heavy execution page. If the target ends the hit below 25% HP, restore 2 Light and draw 1 page.", "onrush.jpg", ("offence", "slash", "finisher", "heavy_roll", "red_mist"), True),
    CombatCard("manifest_ego_red_mist", "Manifest E.G.O", "S", 3, 10, 0.20, 0.55, 0.25, "Manifest E.G.O", "Generated after enough clashes. Single-use: heal 20% max HP, restore 4 Light, gain Protection, permanently awaken E.G.O, and unlock Great Split: Horizontal.", "manifest_ego.jpg", ("manifest", "healing", "block", "exhaust", "red_mist"), True),
    CombatCard("great_split_vertical_red_mist", "Great Split: Vertical", "S", 6, 15, 2.80, 0.00, 0.00, "Vertical Split", "Always available to the Red Mist. Heavy-roll Mythic Slash: bypasses Dodge, inflicts 5 Bleed, pierces 25 percentage points of Block and deals bonus true damage on hit.", "great_split_vertical.jpg", ("offence", "slash", "bleed", "finisher", "no_dodge", "ultimate", "heavy_roll", "red_mist"), True),
    CombatCard("great_split_horizontal", "Great Split: Horizontal", "S", 8, 15, 2.80, 0.00, 0.00, "Horizontal Split", "Unlocked only after Manifest E.G.O. Single-use heavy-roll Mythic mass strike; bypasses Dodge, inflicts 7 Bleed, pierces 30 percentage points of Block and deals bonus true damage on hit.", "great_split_horizontal.jpg", ("offence", "slash", "bleed", "finisher", "no_dodge", "ultimate", "heavy_roll", "exhaust", "red_mist"), True),

    # Purple Tear — two locked stances plus Mirage Storm.
    CombatCard("identify_weakpoint", "Identify Weakpoint", "S", 3, 8, 1.75, 0.25, 0.00, "Identify Weakpoint", "Ignores 18 percentage points of Block and marks the enemy with 2 Fragile on hit.", "identify_weakpoint.jpg", ("pierce", "fragile", "purple_tear"), False),
    CombatCard("parry", "Parry", "S", 2, 5, 0.45, 0.55, 0.35, "Counter Stance", "Extremely defensive. If it loses the clash, gain +3 clash next clash; if it Dodges, draw 1 page.", "parry.jpg", ("block", "evade", "purple_tear"), False),
    CombatCard("serpentine_barrier", "Serpentine Barrier", "S", 3, 6, 0.55, 0.60, 0.20, "Serpentine Barrier", "Gain 2 Protection on use. On clash win, gain a small Guard Shield.", "serpentine_barrier.jpg", ("block", "protection", "shield", "purple_tear"), False),
    CombatCard("duel", "Duel", "S", 4, 8, 1.85, 0.18, 0.00, "Duelist's Answer", "If the opponent used an offensive page, gain +2 clash and +20% damage.", "duel.jpg", ("offence", "purple_tear"), False),
    CombatCard("great_serpent_impact", "Great Serpent Impact", "S", 5, 16, 2.55, 0.12, 0.00, "Great Serpent Impact", "Heavy-roll stance finisher. On hit inflict 3 Fragile and reduce enemy clash by 2 next clash.", "great_serpent_impact.jpg", ("offence", "fragile", "finisher", "heavy_roll", "purple_tear"), False),
    CombatCard("strike_down", "Strike Down", "S", 3, 10, 1.80, 0.12, 0.00, "Strike Down", "Reliable pressure. Restore 2 Light on use; on hit, gain +15% damage next attack.", "strike_down.jpg", ("offence", "light", "purple_tear"), False),
    CombatCard("venomous_fangs", "Venomous Fangs", "S", 3, 7, 1.65, 0.05, 0.10, "Venomous Fangs", "On hit inflict 5 Bleed; against bleeding targets gain +15% damage.", "venomous_fangs.jpg", ("offence", "bleed", "evade", "purple_tear", "bloodfiend"), False),
    CombatCard("laceration", "Laceration", "S", 4, 10, 2.05, 0.05, 0.00, "Laceration", "On hit inflict 6 Bleed. At 8+ enemy Bleed, restore 1 Light.", "laceration.jpg", ("offence", "bleed", "finisher", "purple_tear", "bloodfiend"), False),
    CombatCard("snake_prey", "Snake Prey", "S", 2, 8, 1.30, 0.20, 0.38, "Snake Prey", "Successful Dodge restores 2 Light and grants +2 clash and +20% damage to the next attack.", "snake_prey.jpg", ("evade", "light", "setup", "purple_tear"), False),
    CombatCard("snake_hit", "Snake Hit", "S", 2, 8, 1.40, 0.18, 0.12, "Coiling Strike", "On clash win draw 1 page and gain +1 clash next clash.", "snake_hit.jpg", ("draw", "tempo", "purple_tear"), False),
    CombatCard("violent_blade", "Violent Blade", "S", 4, 11, 2.05, 0.10, 0.00, "Violent Blade", "Deals +25% damage if the previous Purple Tear page was defensive.", "violent_blade.jpg", ("slash", "finisher", "purple_tear"), False),
    CombatCard("serpent_sword_technique", "Serpent Sword Technique", "S", 3, 8, 1.70, 0.38, 0.20, "Serpent Sword Technique", "Balanced defensive technique. On clash win restore 1 Light and gain 1 Protection; on clash loss store +10% Dodge for the next clash.", "serpent_sword_technique.jpg", ("block", "evade", "light", "purple_tear"), False),
    CombatCard("mirage_storm", "Mirage Storm", "S", 7, 15, 2.80, 0.12, 0.12, "Mirage Storm", "Purple Tear's heavy-roll Mythic signature. Gains +20% damage after each stance switch (max +60%), bypasses Dodge, pierces Block, and inflicts Bleed + Fragile.", "mirage_storm.jpg", ("finisher", "ultimate", "heavy_roll", "no_dodge", "purple_tear"), True),

    # Binah — locked Arbiter deck.
    CombatCard("degraded_fairy", "Degraded Fairy", "S", 0, 8, 1.10, 0.05, 0.10, "Fairy", "Restore 1 Light. On hit inflict 3 Fairy; Fairy deals max-HP damage whenever its victim plays an offensive page, then decays.", "degraded_fairy.jpg", ("fairy", "light", "binah"), True),
    CombatCard("degraded_chain", "Degraded Chain", "S", 3, 11, 1.55, 0.22, 0.00, "Chain", "On hit drain 1 enemy Light, restore 1 of Binah's Light, and reduce enemy clash by 2 next clash.", "degraded_chain.jpg", ("control", "block", "light", "binah"), True),
    CombatCard("degraded_pillar", "Degraded Pillar", "S", 5, 10, 2.00, 0.10, 0.00, "Pillar", "Heavy-roll Arbiter finisher. Bypasses Dodge, inflicts 5 Fairy, pierces 30 percentage points of Block, and deals bonus true damage on hit.", "degraded_pillar.jpg", ("fairy", "finisher", "heavy_roll", "no_dodge", "binah"), True),
    CombatCard("degraded_shockwave", "Degraded Shockwave", "S", 4, 13, 1.65, 0.58, 0.00, "Shockwave", "Gain 3 Protection and a Guard Shield. On clash win inflict 2 Fairy and restore 1 Light. In Binah raids this is scheduled as a Mass Attack, so every living raider clashes against it.", "degraded_shockwave.jpg", ("block", "protection", "shield", "fairy", "light", "binah", "mass_attack"), True),
    CombatCard("degradation_lock", "Degradation Lock", "S", 4, 13, 1.75, 0.28, 0.00, "Lock", "Drain 2 enemy Light on hit and inflict -3 clash on their next clash.", "degradation_lock.jpg", ("control", "block", "binah"), True),

    # Distorted Yan — strong S control/Light pages. Distorted Blade is signature-only.
    CombatCard("will_of_the_city", "The Will of the City", "S", 2, 7, 1.20, 0.12, 0.00, "Will of the City", "Restore 2 Light and draw 1 page on use.", "will_of_the_city.jpg", ("light", "draw", "control")),
    CombatCard("sword_of_volition", "Sword of Volition", "S", 6, 12, 2.15, 0.10, 0.00, "Sword of Volition", "Gets +1 clash and +8% damage for every Light remaining after payment. On win restore 2 Light.", "sword_of_volition.jpg", ("light", "finisher", "control")),
    CombatCard("yan_lock", "Lock", "S", 5, 12, 1.85, 0.32, 0.00, "Prescript Lock", "On clash win drain 2 enemy Light and suppress 3 enemy clash power next clash.", "yan_lock.jpg", ("control", "block")),
    CombatCard("baleful_brand", "Baleful Brand", "S", 4, 9, 1.80, 0.12, 0.00, "Baleful Brand", "On hit inflict 3 Fragile and 3 Bleed; repeated enemy pages increase the Bleed by 2.", "baleful_brand.jpg", ("fragile", "bleed", "control")),
    CombatCard("distorted_blade", "Distorted Blade", "S", 8, 16, 2.65, 0.05, 0.00, "Distorted Blade", "Yan's signature ultimate. Bypasses Dodge, inflicts 4 Fragile and 4 Bleed, and restores all Light on clash win.", "distorted_blade.jpg", ("finisher", "ultimate", "no_dodge"), True),

    # Xiao — base page plus E.G.O-only Nine Sons pages.
    CombatCard("fiery_dragon_slash", "Fiery Dragon Slash", "S", 4, 9, 1.90, 0.15, 0.00, "Fiery Dragon Slash", "On hit inflict 5 Burn. Against 6+ Burn, gain +20% damage and 1 Protection.", "fiery_dragon_slash.jpg", ("burn", "offence", "xiao"), False),
    CombatCard("manifest_ego_xiao", "Manifest E.G.O — Iron Lotus", "S", 3, 5, 0.25, 0.50, 0.10, "Iron Lotus", "Generated after enough clashes or Burn pressure. Single-use: heal 15% max HP, restore 4 Light, and permanently unlock Xiao's E.G.O deck.", "raging_storm_love.jpg", ("manifest", "healing", "block", "exhaust", "xiao"), True),
    CombatCard("tao_tie", "Tāo Tiè", "S", 5, 12, 2.30, 0.20, 0.00, "Devouring Flame", "On hit inflict 6 Burn and heal 4% max HP. At 8+ enemy Burn restore 2 Light.", "tao_tie.jpg", ("burn", "healing", "light", "xiao"), True),
    CombatCard("chi_wen", "Chī Wěn", "S", 4, 9, 1.65, 0.42, 0.00, "Flame Guard", "Gain 2 Protection; on clash win inflict 4 Burn and gain a small Guard Shield.", "chi_wen.jpg", ("burn", "block", "protection", "shield", "xiao"), True),
    CombatCard("jin_ni", "Jīn Ní", "S", 4, 11, 1.85, 0.15, 0.15, "Blazing Pursuit", "On hit inflict 5 Burn. Successful Dodge makes the next Burn page cost 1 less via a Light refund.", "jin_ni.jpg", ("burn", "evade", "xiao"), True),
    CombatCard("ya_zi", "Yá Zì", "S", 5, 13, 2.20, 0.05, 0.00, "Wrathful Dragon", "Inflicts 7 Burn. Gains +1 clash for every 4 Burn on the target, up to +4.", "ya_zi.jpg", ("burn", "finisher", "xiao"), True),
    CombatCard("pu_lao", "Pú Láo", "S", 3, 7, 1.70, 0.30, 0.10, "Dragon's Cry", "Restore 2 Light on win and inflict 3 Burn. If enemy already burns, reduce their next clash by 2.", "pu_lao.jpg", ("burn", "control", "light", "xiao"), True),
    CombatCard("bi_xi", "Bì Xì", "S", 4, 8, 1.45, 0.55, 0.00, "Burden-Bearing Dragon", "Gain 3 Protection. If struck through this page, the attacker receives 3 Burn.", "bi_xi.jpg", ("block", "protection", "burn", "xiao"), True),
    CombatCard("bi_an", "Bì Àn", "S", 5, 8, 2.05, 0.45, 0.00, "Judgement of Flame", "On hit inflict 6 Burn and 2 Fragile; against 10+ Burn, deal +30% damage.", "bi_an.jpg", ("burn", "fragile", "finisher", "xiao"), True),
    CombatCard("raging_storm_love", "Raging Storm: Love", "S", 7, 15, 3.80, 0.08, 0.00, "Raging Storm: Love", "Xiao's heavy-roll E.G.O ultimate. Single-use, bypasses Dodge, inflicts 10 Burn, pierces Block, and scales +5% damage per 2 Burn already on the target (max +40%).", "raging_storm_love.jpg", ("burn", "finisher", "ultimate", "heavy_roll", "no_dodge", "exhaust", "xiao"), True),

    # Hana — normal S pages plus passive Trigrams and formation signature.
    CombatCard("brace_up", "Brace Up", "S", 0, 6, 1.10, 0.28, 0.00, "Brace Up", "Discard 1 page from hand and immediately draw 2 replacements; a strong Hana hand-cycling setup page.", "brace_up.jpg", ("block", "discard", "draw", "setup")),
    CombatCard("forward_march", "Forward March", "S", 0, 6, 1.15, 0.12, 0.08, "Forward March", "Restore 1 Light on use; clash win grants +1 clash next clash. Hana's zero-cost tempo page.", "forward_march.jpg", ("light", "tempo")),
    CombatCard("confrontation", "Confrontation", "S", 3, 8, 1.65, 0.25, 0.00, "Confrontation", "If opponent's page costs 4+, gain +2 clash and 1 Protection.", "confrontation.jpg", ("block", "protection", "offence")),
    CombatCard("godspeed", "Godspeed", "S", 3, 8, 1.55, 0.05, 0.35, "Godspeed", "Successful Dodge restores 1 Light and gives +2 clash next clash.", "godspeed.jpg", ("evade", "light")),
    CombatCard("celestial_spear", "Celestial Spear", "S", 4, 10, 2.05, 0.10, 0.00, "Celestial Spear", "Draw 1 page on use. Pierces 15 percentage points of Block and inflicts 2 Fragile on hit.", "celestial_spear.jpg", ("pierce", "fragile", "draw", "finisher")),
    CombatCard("augury_kick", "Augury Kick", "S", 3, 9, 1.70, 0.10, 0.12, "Augury Kick", "On hit reduce enemy clash by 2 next clash; if they are Fragile, draw 1 page.", "augury_kick.jpg", ("control", "draw")),
    CombatCard("divinatory_impact", "Divinatory Impact", "S", 4, 11, 1.90, 0.30, 0.00, "Divinatory Impact", "Gain 2 Protection on use. On win, next attack gains +20% damage.", "divinatory_impact.jpg", ("block", "protection", "setup")),
    CombatCard("double_edged_rencounter", "Double-edged Rencounter", "S", 4, 12, 2.00, 0.25, 0.00, "Rencounter", "On clash win gain +3 clash and +15% damage for the next attack.", "double_edged_rencounter.jpg", ("block", "setup", "offence")),
    CombatCard("impugnatio_ultima", "Impugnatio Ultima", "S", 6, 13, 2.35, 0.20, 0.00, "Impugnatio Ultima", "Discard the remaining hand; gain +1 clash and +12% damage per discarded page, then draw a fresh hand. The assault pierces 25 percentage points of enemy Evade.", "impugnatio_ultima.jpg", ("discard", "finisher", "evade_pierce_25")),
    CombatCard("true_trigram_formation", "True Trigram Formation", "S", 6, 14, 2.25, 0.35, 0.15, "True Trigram Formation", "Hana signature. Gains a different bonus from the currently active Trigram and then advances the cycle.", "true_trigram_formation.jpg", ("trigram", "finisher"), True),
    CombatCard("geon_trigram", "Geon of Four Trigrams", "S", 0, 0, 0.10, 0.00, 0.00, "Geon", "+2 clash and +20% damage for the current clash.", "geon_four_trigrams.jpg", ("trigram",), True),
    CombatCard("gon_trigram", "Gon of Four Trigrams", "S", 0, 0, 0.10, 0.00, 0.00, "Gon", "+20% Block and 1 Protection for the current clash.", "gon_four_trigrams.jpg", ("trigram",), True),
    CombatCard("gam_trigram", "Gam of Four Trigrams", "S", 0, 0, 0.10, 0.00, 0.00, "Gam", "Restore 1 Light and gain +1 clash for the current clash.", "gam_four_trigrams.jpg", ("trigram",), True),
    CombatCard("ri_trigram", "Ri of Four Trigrams", "S", 0, 0, 0.10, 0.00, 0.00, "Ri", "+20% Dodge and draw 1 page after a successful Dodge.", "ri_four_trigrams.jpg", ("trigram",), True),

    # Elena / Tanya — S pages; their mass/signature pages remain gear-locked.
    CombatCard("sanguine_nails", "Sanguine Nails", "S", 3, 9, 1.45, 0.10, 0.00, "Sanguine Nails", "On hit heal 5% max HP and inflict 2 Bleed.", "sanguine_nails.jpg", ("healing", "bleed", "bloodfiend", "offence")),
    CombatCard("inject", "Inject", "S", 3, 9, 1.30, 0.10, 0.30, "Inject", "Successful Dodge heals 3% max HP; on hit gain +2 clash next clash.", "inject.jpg", ("evade", "healing", "setup")),
    CombatCard("bloodspreading", "Bloodspreading", "S", 7, 15, 2.40, 0.10, 0.00, "Bloodspreading", "Elena's signature ultimate. On hit heal 12% max HP, inflict 5 Bleed, and bypass Dodge.", "bloodspreading.jpg", ("healing", "bleed", "bloodfiend", "ultimate", "no_dodge", "finisher", "signature_attack"), True),
    CombatCard("beatdown", "Beatdown", "S", 4, 15, 2.50, 0.20, 0.00, "Beatdown", "On clash win gain +1 clash and +15% damage next attack.", "beatdown.jpg", ("offence", "block")),
    CombatCard("lupine_onslaught", "Lupine Onslaught", "S", 3, 9, 1.75, 0.25, 0.10, "Lupine Onslaught", "Power-lock style page: ignores positive and negative temporary clash modifiers and gains 1 Protection on win.", "lupine_onslaught.jpg", ("block", "power_lock", "offence")),
    CombatCard("overspeed", "Overspeed", "S", 3, 7, 1.55, 0.05, 0.28, "Overspeed", "Successful Dodge grants +3 clash next clash and restores 1 Light.", "overspeed.jpg", ("evade", "light", "setup")),
    CombatCard("kicks_and_stomps", "Kicks and Stomps", "S", 3, 8, 1.80, 0.18, 0.00, "Kicks and Stomps", "On hit inflict 2 Fragile and gain +10% damage next attack.", "kicks_and_stomps.jpg", ("fragile", "offence")),
    CombatCard("pitch_black_pulverizer", "Pitch Black Pulverizer", "S", 7, 15, 2.75, 0.35, 0.00, "Pitch Black Pulverizer", "Tanya's signature crushing finisher. Bypasses Dodge, ignores 15 percentage points of Block, and inflicts 3 Fragile.", "pitch_black_pulverizer.jpg", ("finisher", "ultimate", "no_dodge", "block"), True),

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
        "to_claim_their_bones", "To Claim Their Bones", "B", 0, 15, 3.00, 0.00, 0.00,
        "Bones Claimed",
        "Generated by Yield My Flesh. A single-use execution that inflicts 5 Bleed.",
        "to_claim_their_bones.jpg", ("slash", "bleed", "finisher", "exhaust"), True,
    ),
    CombatCard(
        "blazing_strike", "Blazing Strike", "B", 8, 15, 2.80, 0.00, 0.00,
        "Waxen Cataclysm",
        "Single-use. A catastrophic E.G.O strike that inflicts 8 Burn and uses S-rank damage scaling.",
        "blazing_strike.jpg", ("burn", "finisher", "exhaust", "s_rank_damage"), True,
    ),
    CombatCard(
        "discipline", "Discipline", "B", 5, 15, 2.25, 0.36, 0.00,
        "Unalterable Force",
        "Ignores positive and negative clash-power modifiers. Boris consumes his entire loaded magazine, INCLUDING any Come, Let’s Dance! reserve, before the clash; every round increases Discipline’s clash/damage and the hit detonates the ammunition for a rank-scaled burst plus its Fragile/Burn payload. On hit also inflicts 3 Bleed and gains 2 Protection.",
        "discipline.jpg", ("blunt", "bleed", "protection", "power_lock"), True,
    ),
    CombatCard(
        "focus_fire", "Focus Fire", "A", 3, 8, 2.20, 0.00, 0.00,
        "All Ammunition",
        "A-rank common ranged finisher. Consumes up to 4 loaded rounds and releases their Fragile/Burn payload. Discard up to four 0-cost pages; gain +2 clash and +18% damage per discard. Exhausts after firing.",
        "focus_fire.jpg", ("ranged", "exhaust", "discard", "fragile", "finisher"), False,
    ),
    CombatCard(
        "suppressing_shot", "Suppressing Shot", "A", 2, 7, 1.75, 0.05, 0.00,
        "Suppressive Fire",
        "A-rank common ranged page. Consumes 2 loaded rounds. On hit inflicts 2 Fragile and suppresses the enemy by 2 clash power next action, in addition to the ammunition payload.",
        "suppressing_shot.jpg", ("ranged", "fragile", "control", "offence"), False,
    ),
    CombatCard(
        "summary_judgment", "Summary Judgment", "B", 6, 15, 2.85, 0.06, 0.00,
        "Capo dei Capi's Verdict",
        "Kalo's exclusive signature. Normally consumes up to 5 rounds, but a Come, Let’s Dance! reserve detonates in full. Every fired round—including banked rounds—raises clash and damage. Bypasses ordinary Dodge, releases all ammunition statuses, and on hit inflicts Bleed + Fragile.",
        "summary_judgment.jpg", ("ranged", "bleed", "fragile", "heavy_roll", "no_dodge", "finisher"), True,
    ),
    CombatCard(
        "all_hands_on_deck", "ALL HANDS ON DECK", "S", 10, 15, 2.80, 0.08, 0.00,
        "Broadside Declaration",
        "Mythic ranged broadside. Requires up to 6 loaded rounds, then discards the rest of the hand, gaining +1 clash and +10% damage per discarded page. Uses S-rank damage, releases ammunition payload, inflicts Burn, bypasses Dodge, and exhausts after firing.",
        "all_hands_on_deck.png", ("ranged", "exhaust", "discard", "burn", "finisher", "ultimate", "s_rank_damage", "no_dodge"), True,
    ),
    CombatCard(
        "concept_of_nullification", "Concept of Nullification", "S", 8, 15, 2.80, 0.32, 0.18,
        "Consumed Concepts",
        "Mythic ultimate with an elevated clash-roll floor. Uses S-rank damage. Consumes up to 15 Concepts: each grants +1 clash and +10% damage; stored Concepts also pierce Block and deal bonus true damage on hit. At 8+ Concepts, the page cannot be Dodged.",
        "concept_of_nullification.jpg", ("finisher", "ultimate", "heavy_roll", "s_rank_damage", "nullification"), True,
    ),

    # Weapon-exclusive sixth cards. They cannot be selected in the normal deck.
    # V16 — Agna / Luvria identity specials.
    CombatCard(
        "hollow_point", "Hollow Point", "S", 7, 20, 3.30, 0.20, 0.00,
        "Rupture of Unified Sigil",
        "Generated at 30 Hexagrams. Heavy-roll execution that cannot be Dodged, pierces Block, applies every major negative status, deals bonus true damage, and resets Hexagrams to 0 on use.",
        "hollow_point.png", ("finisher", "ultimate", "heavy_roll", "no_dodge", "hexagram", "offence"), True,
    ),
    CombatCard(
        "hopefull_tomorrow", "Hopefull Tomorrow", "S", 0, 5, 1.55, 0.32, 0.12,
        "A Tomorrow Worth Reaching",
        "Luvria special page. Costs 0 Light, restores 3 Light, draws 2 pages, and attempts to inflict Burn, Bleed, Fragile and Fairy on Luvria. Her nullification converts those statuses into Concepts and Guard Shield instead.",
        "hopefull_tomorrow.png", ("light", "draw", "block", "nullification", "luvrias_special"), True,
    ),

    CombatCard(
        "crack_of_the_dawn", "Crack of the Dawn", "C", 3, 12, 2.15, 0.42, 0.00,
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
        "greater_split_vertical", "Greater Split: Vertical", "S", 4, 11, 2.85, 0.00, 0.00,
        "Mimicry's Hunger",
        "A heavy-roll vertical cut. On hit, restores 8% max HP and inflicts 3 Bleed.",
        "greater_split_vertical.jpg", ("bleed", "healing", "finisher", "heavy_roll"), True,
    ),
    CombatCard(
        "ammy_stance", "Sheut Dual Stance", "S", 6, 10, 1.80, 0.45, 0.00,
        "The Sheut ⇄ Analysis Counterattack",
        "One weapon page with two alternating forms. The Sheut requires 3 Sheut Spirit and awakens Shin; Analysis Counterattack requires 5 Analysis and forges 1 Mang ring (max 3). After one form is used, the other form is shuffled back into the deck.",
        "the_sheut.png", ("stance", "setup", "block", "protection"), True,
    ),
)


# V15 — The Black Silence locked nine-page arsenal. These are not general pool pages.
COMBAT_CARDS = COMBAT_CARDS + (
    CombatCard("allas_workshop", "Allas Workshop", "S", 2, 8, 1.75, 0.08, 0.05,
        "Opening Thrust", "On hit suppress the enemy by 2 clash next clash. First use in a Furioso cycle is strongly prioritised.",
        "allas_workshop.jpg", ("pierce", "offence", "black_silence"), True),
    CombatCard("zelkova_workshop", "Zelkova Workshop", "S", 0, 6, 1.25, 0.08, 0.05,
        "Weapon Rotation", "0 Light. On use draw 1 page. Built to keep the workshop rotation moving without becoming a repeat-loop.",
        "zelkova_workshop.jpg", ("draw", "tempo", "black_silence"), True),
    CombatCard("wheels_industry", "Wheels Industry", "S", 4, 13, 2.30, 0.30, 0.00,
        "Heavy Industry", "Heavy-roll Blunt execution. On hit reduce the enemy's next clash by 3 and gain 1 Protection.",
        "wheels_industry.jpg", ("block", "finisher", "offence", "heavy_roll", "black_silence"), True),
    CombatCard("crystal_atelier", "Crystal Atelier", "S", 3, 10, 1.90, 0.12, 0.40,
        "Butterfly Counter", "High Dodge. A successful Dodge draws 1 page and grants +20% damage to the next attack.",
        "crystal_atelier.jpg", ("evade", "slash", "tempo", "black_silence"), True),
    CombatCard("atelier_logic", "Atelier Logic", "S", 2, 8, 1.78, 0.05, 0.05,
        "Logic Fire", "Reusable ranged page. Consumes 1 loaded round under the global ammunition system; on hit inflicts 2 Fragile plus the round payload. Unlike Thumb finisher pages it does not Exhaust.",
        "atelier_logic.jpg", ("ranged", "pierce", "offence", "black_silence"), True),
    CombatCard("ranga_workshop", "Ranga Workshop", "S", 0, 6, 1.42, 0.04, 0.20,
        "Silent Rush", "0 Light. On hit inflict 4 Bleed; against a bleeding target gain +1 clash next clash.",
        "ranga_workshop.jpg", ("bleed", "evade", "offence", "black_silence"), True),
    CombatCard("old_boys_workshop", "Old Boys Workshop", "S", 1, 7, 1.78, 0.5, 0.00,
        "Old Guard", "On use restore 3 Light and draw 1 page. On clash win gain 1 Protection and a Guard Shield.",
        "old_boys_workshop.jpg", ("block", "protection", "shield", "light", "draw", "black_silence"), True),
    CombatCard("mook_workshop", "Mook Workshop", "S", 2, 10, 2.10, 0.05, 0.00,
        "Decisive Slash", "On use restore 3 Light and draw 1 page. Heavy Slash pressure; on hit deals additional true damage.",
        "mook_workshop.jpg", ("slash", "light", "draw", "heavy_roll", "offence", "black_silence"), True),
    CombatCard("black_silence_durandal", "Durandal", "S", 2, 8, 1.88, 0.08, 0.00,
        "Old Friend", "On clash win gain +2 clash and +20% damage for the next attack.",
        "black_silence_durandal.jpg", ("slash", "offence", "tempo", "black_silence"), True),
    CombatCard("furioso", "Furioso", "S", 5, 20, 3.00, 0.12, 0.00,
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
    CombatCard("zena_thick_line", "Thick Line", "S", 5, 10, 2.00, 0.24, 0.00, "Execution Line", "Heavy-roll Arbiter execution. Cannot be Dodged, pierces heavy Block and inflicts 4 Fairy plus 2 Fragile.", "zena_thick_line.webp", ("raid", "heavy_roll", "no_dodge", "fairy", "fragile", "finisher"), True),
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
        RITA_UP_ID, "Up...", "S", 5, 13, 2.70, 0.08, 0.00,
        "The Chain Goes Up",
        "Requires at least 18 self-Bleed and consumes 18 on use. Heavy roll and cannot be Dodged. Using it switches the Silver Chain rotation to Rush Forward, so Up... cannot return until Rush Forward is used. On a successful hit the victim is fully restrained for the one-shot And Over! follow-up.",
        "rita_up.png", ("raid", "bleed", "heavy_roll", "no_dodge", "finisher", "rita"), True,
    ),
    CombatCard(
        RITA_AND_OVER_ID, "And Over!", "S", 0, 20, 3.00, 0.10, 0.00,
        "Over the Shoulder",
        "Generated after Up... connects. In raids this is a Mass Attack: every surviving raider clashes against the same slam, while the chained victim is unable to roll. Inflicts severe Bleed and Fragile.",
        "rita_and_over.png", ("raid", "mass_attack", "bleed", "fragile", "heavy_roll", "no_dodge", "rita"), True,
    ),
    CombatCard(
        RITA_RUSH_FORWARD_ID, "Rush Forward", "S", 6, 15, 2.55, 0.12, 0.08,
        "Blood-Linked Rush",
        "Requires at least 12 self-Bleed. Heavy rush that scales with Rita's self-Bleed. Using it switches the Silver Chain rotation back to Up.... On hit, all Bleed still carried by Rita is transferred to the victim, then Rita's Bleed is cleared.",
        "rita_rush_forward.png", ("raid", "bleed", "heavy_roll", "finisher", "rita"), True,
    ),
    CombatCard(
        RITA_EGO_ID, "Manifest E.G.O — Silver Chain", "S", 0, 10, 0.40, 0.35, 0.05,
        "Silver Chain of King's Row",
        "Single-use E.G.O manifestation. Restores 15% max HP, refills 4 Light and grants +2 clash/+20% next-hit damage. Any unfinished Up... grab/And Over! follow-up is cancelled on manifestation. Raid Rita manifests automatically below 50% HP instead.",
        "rita_ego.png", ("manifest", "healing", "setup", "rita", "exhaust"), True,
    ),
    CombatCard(
        GRANHIER_AZURE_FLAME_ID, "Azure Flame", "S", 6, 15, 2.40, 0.14, 0.00,
        "Flame Beyond Combustion",
        "Converts every self-Burn stack into persistent Azure Flame (cap 30); the reservoir does not decay. Heavy-roll strike gains capped pressure and deals 3–8% max-HP true damage from the reservoir. If River was killed, only the first successful Azure Flame hit burns away 30% max HP once.",
        "granhier_azure_flame.gif", ("raid", "burn", "heavy_roll", "ultimate", "granhier"), True,
    ),
    CombatCard(
        GRANHIER_DRAZKHLOR_ID, "Drazk'hlor", "S", 3, 10, 2.05, 0.24, 0.00,
        "Dragon's Furnace",
        "Feeds Granhier 5 self-Burn, restores 2 Light, then gains a capped +0–3 clash/+0–30% damage from Burn and Azure Flame. With the full set, Burn is harmless fuel and does not naturally decay.",
        "granhier_drazkhlor.jpg", ("raid", "burn", "light", "heavy_roll", "granhier"), True,
    ),
)

# V19 — Kaysey / Rèxīniú pages. Kaysey pages are locked by White Towel;
# Rèxīniú pages are S-rank pool pages whose full mechanics awaken with her weapon.
COMBAT_CARDS = COMBAT_CARDS + (
    CombatCard("kaysey_take_oath", "Take Oath", "S", 1, 7, 1.72, 0.18, 0.12, "Measured Promise", "Economical Crescendo strike. Bypasses ordinary Dodge, restores Light on hit, builds Elegance quickly and inflicts Bleed + Fragile.", "kaysey_take_oath.png", ("kaysey", "bleed", "offence", "no_dodge"), True),
    CombatCard("kaysey_solve_minor_crisis", "Solve Minor Crisis", "S", 0, 6, 1.20, 0.24, 0.32, "Composure", "Zero-Light high-Evade setup. Restores Light immediately; a successful Dodge grants a large Elegance burst, more Light and +1 clash next page. Its ordinary Evade was trimmed so Perfect Body, rather than one page, carries the identity.", "kaysey_solve_minor_crisis.png", ("kaysey", "evade", "light", "setup"), True),
    CombatCard("kaysey_captured_moment", "Captured Moment", "S", 2, 8, 1.85, 0.10, 0.13, "Perfect Timing", "Bypasses ordinary Dodge. On hit inflicts Bleed + Fragile, restores Light and rapidly builds Elegance; gains extra damage after a prior Evade.", "kaysey_captured_moment.png", ("kaysey", "fragile", "offence", "no_dodge"), True),
    CombatCard("kaysey_mook_workshop", "Mook Workshop", "S", 2, 10, 1.50, 0.27, 0.04, "Borrowed Workshop", "Reliable mixed Slash/guard page that bypasses ordinary Dodge. On hit restores Light, gains Elegance and inflicts Bleed + Fragile.", "kaysey_mook.png", ("kaysey", "slash", "bleed", "block", "no_dodge"), True),
    CombatCard("kaysey_cut_off", "Cut Off", "S", 3, 11, 1.78, 0.05, 0.07, "Sever the Thread", "Heavy anti-Dodge cut. On hit restores Light, inflicts Bleed + Fragile and suppresses the enemy's next clash while building Elegance.", "kaysey_cut_off.png", ("kaysey", "bleed", "control", "finisher", "no_dodge"), True),
    CombatCard("kaysey_day_x", "Day X", "S", 4, 12, 1.50, 0.10, 0.05, "The Appointed Day", "High-Elegance anti-Dodge special. Restores Light on hit and inflicts Burn, Bleed and Fragile. Cooldown prevents repeated use.", "kaysey_day_x.png", ("kaysey", "burn", "bleed", "fragile", "finisher", "ultimate", "no_dodge", "heavy_roll"), True),
    CombatCard("kaysey_maestro", "Maestro", "S", 4, 15, 3.00, 0.12, 0.08, "Crescendo", "Forced immediately at 30 Elegance. Heavy-roll anti-Dodge crescendo; consumes all Elegance, restores momentum and enters a seven-step Desperate sequence (30→0), followed by Envy as the finale.", "kaysey_maestro.png", ("kaysey", "ultimate", "heavy_roll", "finisher", "no_dodge"), True),

    CombatCard("kaysey_take_oath_desperate", "Take Oath — Desperate", "S", 1, 10, 2.00, 0.12, 0.10, "Blood Oath", "Anti-Dodge Desperate strike. Inflicts very high Bleed and Fragile while restoring Light.", "kaysey_take_oath_desperate.png", ("kaysey", "desperate", "bleed", "offence", "no_dodge"), True),
    CombatCard("kaysey_solve_minor_crisis_desperate", "Solve Minor Crisis — Desperate", "S", 0, 0, 3.00, 0.05, 0.65, "Impossible Step", "Zero-Light pure Evade page. Restores Light immediately, adds +20 percentage points True Evade, and a successful Dodge counterattacks for heavy damage.", "kaysey_solve_minor_crisis_desperate.png", ("kaysey", "desperate", "evade", "pure_evade", "counter", "light"), True),
    CombatCard("kaysey_captured_moment_desperate", "Captured Moment — Desperate", "S", 2, 12, 2.35, 0.05, 0.14, "Moment Refuses to End", "Bypasses ordinary Dodge. If it loses the clash, it still deals 50% attack damage. On hit inflicts heavy Bleed + Fragile and restores Light.", "kaysey_captured_moment_desperate.png", ("kaysey", "desperate", "fragile", "offence", "no_dodge"), True),
    CombatCard("kaysey_mook_workshop_desperate", "Mook Workshop — Desperate", "S", 2, 12, 2.05, 0.20, 0.04, "Relentless Workshop", "Anti-Dodge multi-hit. After the main hit it has a 50% chance to repeat, up to three total hits in the SAME action; repeats do not consume Desperation and apply Bleed + Fragile. Restores Light on hit.", "kaysey_mook_desperate.png", ("kaysey", "desperate", "fragile", "multi_hit", "no_dodge"), True),
    CombatCard("kaysey_cut_off_desperate", "Cut Off — Desperate", "S", 3, 14, 2.75, 0.00, 0.08, "Cut the Last Thread", "Heavy anti-Dodge Desperate execution. Inflicts Bleed, Fragile and -2 clash next action; restores Light on hit.", "kaysey_cut_off_desperate.png", ("kaysey", "desperate", "bleed", "fragile", "control", "finisher", "no_dodge", "heavy_roll"), True),
    CombatCard("kaysey_envy", "Envy", "S", 3, 9, 1.85, 0.18, 0.10, "Covet the Better Moment", "Desperate finale, not a starting page. After the 30→0 Desperation sequence, Envy is forced before Kaysey returns to normal. Anti-Dodge; copies visible enemy clash momentum and inflicts Fairy, Bleed and Fragile.", "kaysey_envy.png", ("kaysey", "desperate", "fairy", "fragile", "finisher", "no_dodge", "heavy_roll"), True),
    CombatCard("kaysey_godflame", "Godflame", "S", 5, 14, 2.30, 0.05, 0.00, "Flame Beyond the Page", "Desperate anti-Dodge ultimate. Bypasses Shield, deals capped proportional true damage, inflicts Burn, and locks the victim's weapon-signature page for two actions.", "kaysey_godflame.png", ("kaysey", "desperate", "burn", "ultimate", "heavy_roll", "no_dodge", "mass_attack"), True),
    CombatCard("kaysey_day_x_desperate", "Day X — Desperate", "S", 4, 15, 3.00, 0.08, 0.00, "Nothing After Today", "Heavy anti-Dodge Desperate Day X. Inflicts Burn, Bleed, Fragile and Fairy and restores Light on hit.", "kaysey_day_x_desperate.png", ("kaysey", "desperate", "burn", "bleed", "fragile", "fairy", "ultimate", "heavy_roll", "no_dodge", "mass_attack"), True),
    CombatCard("kaysey_i_will_succeed", "I Will Succeed!", "S", 0, 15, 2.80, 0.20, 0.10, "Refuse the Ending", "Forced on the action after Kaysey survives lethal damage in Desperate form. Costs no Light, bypasses ordinary Dodge and restores momentum.", "kaysey_i_will_succeed.png", ("kaysey", "desperate", "finisher", "heavy_roll", "no_dodge"), True),

    CombatCard("rexiniu_big_things", "Yeah, I Like Big Things", "S", 1, 7, 1.20, 0.24, 0.00, "Heavy Reload", "Draw 2 pages, reload ranged pages, and load extra Fragile/Burn rounds. Rèxīniú uses this to feed her cannonblade.", "rexiniu_big_things.png", ("reload", "draw", "light", "thumb", "rexiniu")),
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
    CombatCard("energy_cycle", "Energy Cycle", "B", 0, 5, 1.05, 0.08, 0.00, "Cycle the Battery", "Gain 3 Charge. On hit restore 1 Light. Cheap generator used to start W Corp rotations.", "energy_cycle.jpg", ("charge", "charge_gain", "light", "offence")),
    CombatCard("rewind", "Rewind", "B", 1, 6, 1.18, 0.18, 0.16, "Rewind Current", "Gain 4 Charge. On hit recover a small amount of HP. A flexible generator with defence.", "rewind.jpg", ("charge", "charge_gain", "healing", "evade", "block")),
    CombatCard("leap", "Leap", "B", 1, 6, 1.20, 0.04, 0.12, "Temporal Leap", "If 3 Charge is available, spend 3 to draw 2 pages and gain +1 clash next action. Otherwise functions as a light mobile attack.", "leap.jpg", ("charge", "charge_spend", "draw", "evade")),
    CombatCard("dimensional_rift", "Dimensional Rift", "B", 2, 7, 1.45, 0.08, 0.00, "Open the Rift", "Gain 6 Charge. Reliable mid-cost generator for Rip Space and expensive Charge pages.", "dimensional_rift.jpg", ("charge", "charge_gain", "offence")),
    CombatCard("ripple", "Ripple", "B", 3, 9, 1.65, 0.06, 0.18, "Charged Ripple", "Spend 3 Charge to gain +3 clash and +25% damage. On hit suppress the enemy by 2 clash next action.", "ripple.jpg", ("charge", "charge_spend", "control", "evade", "offence")),
    CombatCard("overcharge", "Overcharge", "B", 3, 10, 1.90, 0.18, 0.00, "Unsafe Overcharge", "Gain 10 Charge immediately. The next action suffers -2 clash from overload. Strong generator with a real tempo cost.", "overcharge.jpg", ("charge", "charge_gain", "heavy_roll", "offence")),
    CombatCard("rip_space", "Rip Space", "B", 2, 8, 2.20, 0.02, 0.02, "Rip Space", "Rosa-exclusive. Normally requires 10 Charge. If an S-rank fighter equips Rosa's Legendary WARP Gloves, capacity/reserve become 20: at 20 Charge Rip Space gains +11 clash/+160% page damage, Heavy Roll, anti-Evade, and 30-point Block penetration. Otherwise it spends all Charge for +8 clash/+110% page damage and 20-point Block penetration. Draw 2.", "rip_space.jpg", ("charge", "charge_spend", "finisher", "ultimate", "no_dodge"), True),

    # Cane Office — A rank Legendary identities.
    CombatCard("energy_shield", "Energy Shield", "A", 1, 6, 1.12, 0.48, 0.00, "Charge Barrier", "Gain 3 Charge. If the page loses its clash, gain 1 additional Charge. Strong defensive generator.", "energy_shield.jpg", ("charge", "charge_gain", "block")),
    CombatCard("energy_conversion", "Energy Conversion", "A", 1, 6, 1.28, 0.04, 0.00, "Convert Charge", "Spend 4 Charge to restore 3 Light. On hit draw 1 page. Auto-battle uses it when Light is actually needed.", "energy_conversion.jpg", ("charge", "charge_spend", "light", "draw", "offence")),
    CombatCard("absorb_impact", "Absorb Impact", "A", 2, 8, 1.55, 0.32, 0.00, "Impact Battery", "Gain 6 Charge. If the user blocks at least 25% of the incoming hit, also gains a small Guard Shield.", "absorb_impact.jpg", ("charge", "charge_gain", "block", "shield")),
    CombatCard("golden_opportunity", "A Golden Opportunity!", "A", 2, 8, 1.45, 0.12, 0.22, "Golden Opportunity", "Gain 5 Charge. A successful Dodge gains 2 more Charge and stores +10% damage for the next attack.", "golden_opportunity.jpg", ("charge", "charge_gain", "evade", "setup")),
    CombatCard("ready_up", "Ready Up!", "A", 2, 8, 1.40, 0.34, 0.10, "Ready the Office", "Spend 2 Charge to gain 1 Protection and a 5% Guard Shield. A compact defensive Charge sink.", "ready_up.jpg", ("charge", "charge_spend", "block", "protection", "shield", "support")),
    CombatCard("devastating_thrash", "Devastating Thrash", "A", 3, 10, 1.90, 0.10, 0.00, "Devastating Thrash", "Bada-exclusive. Normally spends 4 Charge for +2 clash/+30% damage and 2 Fragile. At S rank with Bada's Legendary identity, requires/spends 20 Charge for +8 clash/+100% page damage, anti-Evade and 25-point Block penetration. Cooldown 3.", "devastating_thrash.jpg", ("charge", "charge_spend", "fragile", "finisher"), True),
    CombatCard("uncanny_strike", "Uncanny Strike", "A", 2, 10, 1.78, 0.20, 0.00, "Uncanny Strike", "Martina-exclusive. Normally spends up to 6 Charge in 2-Charge bursts. At S rank with Martina's Legendary identity, requires/spends 20 Charge for +7 clash/+90% page damage, anti-Evade and 22-point Block penetration; its impact true-damage scaling uses all 20 spent Charge. Cooldown 3.", "uncanny_strike.jpg", ("charge", "charge_spend", "bleed", "finisher"), True),
    CombatCard("energy_beam", "Energy Beam", "A", 4, 15, 2.38, 0.04, 0.00, "Energy Beam", "Nemo-exclusive Heavy Roll. Normally spends 2 Charge for +2 clash/+20% page damage and -2 enemy clash. At S rank with Nemo's Legendary identity, requires/spends 20 Charge for +9 clash/+120% page damage, anti-Evade and 30-point Block penetration. Cooldown 4.", "energy_beam.jpg", ("charge", "charge_spend", "heavy_roll", "pierce", "finisher", "no_dodge"), True),

    # R Corp — S-rank Legendary pages. Ranged Rabbit pages also use global ammunition.
    CombatCard("r_graze_the_grass", "Graze the Grass", "S", 0, 6, 1.15, 0.20, 0.00, "Graze the Grass", "Restore 1 Light and gain 3 Charge. The basic Triple-R economy page.", "graze_the_grass.jpg", ("charge", "charge_gain", "light", "block")),
    CombatCard("r_quick_suppression", "Quick Suppression", "S", 2, 8, 1.72, 0.04, 0.17, "Quick Suppression", "Gain 5 Charge. On hit inflict 3 Bleed. Rabbit-compatible and cooldown 2 to prevent permanent spam.", "quick_suppression.jpg", ("charge", "charge_gain", "bleed", "evade", "offence")),
    CombatCard("r_bulky_impact", "Bulky Impact", "S", 2, 8, 1.68, 0.34, 0.00, "Bulky Impact", "Gain 5 Charge. At 11+ Charge, also gain a 5% Guard Shield.", "bulky_impact.jpg", ("charge", "charge_gain", "block", "shield")),
    CombatCard("r_concentration", "Concentration", "S", 3, 10, 1.88, 0.26, 0.00, "Concentration", "Gain 8 Charge and store +1 clash for the next action. Core 20-Charge setup.", "concentration.jpg", ("charge", "charge_gain", "block", "setup")),
    CombatCard("r_rapid_gashes", "Rapid Gashes", "S", 4, 12, 2.22, 0.18, 0.00, "Rapid Gashes", "Common S-rank page. No Charge requirement. For every additional Rapid Gashes copy across your live deck zones, this page gains +1 clash and +15% damage (max 3 extra copies). Clone prioritizes Rapid Gashes when available, enabling a dedicated copy-scaling build. On hit inflicts 3 Bleed.", "rapid_gashes.jpg", ("bleed", "offence", "clone_synergy")),
    CombatCard("r_clone", "Clone", "S", 1, 6, 0.95, 0.24, 0.00, "Clone", "Copy the highest-cost non-Clone page currently in hand into the draw pile, then draw 1 page. Exhausts after use.", "clone.jpg", ("charge", "draw", "setup", "exhaust")),
    CombatCard("r_concentrated_fire", "Concentrated Fire", "S", 2, 8, 1.82, 0.16, 0.00, "Concentrated Fire", "Ranged. Uses 2 ammunition. At 11+ Charge gains +1 clash and +10% damage.", "concentrated_fire.jpg", ("ranged", "charge", "offence")),
    CombatCard("r_pinpoint_shot", "Pinpoint Shot", "S", 3, 12, 2.28, 0.00, 0.00, "Pinpoint Shot", "Ranged Heavy Roll. Uses 3 ammunition; at 11+ Charge gains +2 clash and inflicts 3 Bleed. Cooldown 3.", "pinpoint_shot.jpg", ("ranged", "charge", "bleed", "heavy_roll", "finisher")),
    CombatCard("r_battle_command", "Battle Command", "S", 3, 10, 1.72, 0.28, 0.00, "Battle Command", "At 11+ Charge, grant +1 clash and +10% damage to the next action. Nikolai/R Corp relay passives handle squad-wide raid support separately.", "battle_command.jpg", ("charge", "block", "support")),
    CombatCard("r_feral_knives", "Feral Knives", "S", 6, 15, 2.50, 0.05, 0.00, "Feral Knives", "Myo-exclusive. Requires 20 Charge. Heavy anti-Dodge execution that spends 10 Charge, inflicts 7 Bleed and deals bonus true damage. Cooldown 5.", "feral_knives.jpg", ("charge", "charge_spend", "bleed", "heavy_roll", "ultimate", "no_dodge", "finisher"), True),
    CombatCard("r_mind_crush", "Mind Crush", "S", 6, 15, 2.50, 0.08, 0.00, "Mind Crush", "Rudolph-exclusive. Requires 20 Charge; spends 10 Charge for +4 clash and heavy true damage/control. Cooldown 5.", "mind_crush.jpg", ("charge", "charge_spend", "heavy_roll", "ultimate", "control", "no_dodge"), True),
    CombatCard("r_ground_crash", "Ground Crash", "S", 6, 15, 2.50, 0.12, 0.00, "Ground Crash", "Maxim-exclusive. Requires and spends 20 Charge for +10 clash, huge Heavy-Roll damage and Guard penetration. Cooldown 5.", "ground_crash.jpg", ("charge", "charge_spend", "heavy_roll", "ultimate", "finisher", "no_dodge"), True),
    CombatCard("r_disposal", "Disposal", "S", 5, 18, 3.05, 0.04, 0.00, "Disposal", "Nikolai-exclusive. Requires 20 Charge and does not consume it. At 50% enemy HP or lower the page deals ×1.70 damage. Nikolai marks a target only after landing 3 attacks on that same target; marked targets take +25% direct page damage from all attackers and Disposal adds 10% rank-reference true damage. Ignores 35 percentage points of Block. Cooldown 5.", "disposal.jpg", ("charge", "heavy_roll", "ultimate", "finisher", "no_dodge"), True),
)

# V21 Lyozes page set. Group Project is intentionally a quest and therefore is
# absent from this combat catalog.
COMBAT_CARDS = COMBAT_CARDS + (
    CombatCard("emergency_potion", "Emergency Potion", "D", 1, 0, 0.0, 0.10, 0.0, "Emergency Chemistry", "Draw 1 and restore 2 Light. At 35% HP or lower heal 8%; otherwise gain either +20% damage or 20% direct-damage reduction for two actions. Five uses per battle.", "emergency_potion.png", ("draw", "light", "healing", "utility", "non_damage")),
    CombatCard("deflection", "Deflection", "A", 3, 7, 0.60, 0.60, 0.0, "Spiked Guard", "Gain 2 Protection, an 8% Guard Shield, and 2 Thorns.", "deflection.png", ("block", "protection", "shield", "thorns")),
    CombatCard("ekstaz_von", "Ekstaz Von", "A", 0, 10, 0.0, 0.10, 0.0, "Anchored Weakness", "On clash win apply 3 anchored Fragile for three target actions.", "ekstaz_von.png", ("fragile", "control", "signature_attack", "non_damage"), True),
    CombatCard("out_of_spells", "I May Be Out of Spells…", "A", 5, 13, 2.45, 0.0, 0.0, "Contingency Fire", "Ranged Heavy Roll. Uses 2 ammunition, ignores 25 Block points, bypasses Evade, and gains +15% damage per target Fragile (max +75%).", "i_may_be_out_of_spells.png", ("ranged", "heavy_roll", "no_dodge", "finisher", "signature_attack"), True),
    CombatCard("exploit_the_opening", "Exploit the Opening", "A", 2, 7, 1.35, 0.10, 0.0, "Preserved Opening", "Singleton. Only played if the target has 5+ Fragile; then it is the next action. On hit apply 2 Fragile and pause its decay for the current and following target action.", "exploit_the_opening.png", ("fragile", "singleton", "offence")),
    CombatCard("another_day", "Can We Do It Another Day?", "A", 2, 7, 0.80, 0.42, 0.0, "Cold Delay", "Apply 2 Chill on use; gain 1 Protection and a 5% Guard Shield.", "can_we_do_it_another_day.png", ("chill", "block", "protection", "shield")),
    CombatCard("nap", "Nap", "A", 0, 0, 0.0, 0.0, 0.0, "Power Nap", "Restore 6 Light and draw 3. Offers no clash or defence.", "nap.png", ("light", "draw", "utility", "non_damage")),
    CombatCard("back_to_back", "Back to Back", "A", 3, 8, 1.25, 0.32, 0.0, "Adjacent Support", "Solo: gain +20% damage and +10 Block for two actions. With allies, both gain +20% damage for two actions and a 5% Shield.", "back_to_back.png", ("block", "support", "shield", "offence")),
    CombatCard("frostnova", "Frostnova", "S", 7, 15, 2.80, 0.10, 0.0, "Wintermoon Nova", "Legal from action seven. Heavy anti-Evade signature; applies 5 Chill. Cooldown 5.", "frostnova.png", ("chill", "heavy_roll", "no_dodge", "finisher", "signature_attack"), True),
    CombatCard("bodyguard", "Bodyguard", "A", 2, 7, 1.10, 0.36, 0.0, "Guard the Line", "On clash win apply 2 Chill, restore 2 Light, draw 1, and shield one living ally for 5% in multiplayer.", "bodyguard.png", ("chill", "block", "light", "draw", "support")),
    CombatCard("bloodfeast", "Bloodfeast", "A", 1, 6, 1.20, 0.10, 0.0, "Open the Feast", "Draw 1, restore 2 Light, take 5% max-HP true self-damage, and store the actual HP paid as Bloodfeast.", "bloodfeast.png", ("bloodfiend", "bleed", "draw", "light", "offence")),
    CombatCard("blood_vortex", "Blood Vortex", "A", 5, 12, 2.05, 0.08, 0.0, "Crimson Vortex", "Mass Attack applying 3 Bleed. At half Bloodfeast capacity gain +3 clash, +40% damage, and 3 additional Bleed.", "blood_vortex.png", ("bloodfiend", "bleed", "mass_attack", "offence")),
    CombatCard("devour", "Devour", "A", 6, 14, 2.50, 0.10, 0.0, "Shared Devouring", "Anti-Evade Mass Attack; heal 25% of aggregate damage. At half Bloodfeast capacity apply 4 extra Bleed and ignore 25 Block points.", "devour.png", ("bloodfiend", "bleed", "mass_attack", "no_dodge", "healing", "signature_attack"), True),
    CombatCard("punishment", "Punishment", "A", 0, 0, 0.0, 0.20, 0.0, "Blood Reaction", "At 30% HP or lower, if present in the live deck, automatically discard it and convert all stored Bloodfeast into HP before the normal action.", "punishment.png", ("bloodfiend", "reaction", "non_damage")),
    CombatCard("high_voltage", "High Voltage", "A", 4, 12, 2.30, 0.05, 0.0, "Dangerous Voltage", "Requires and spends 15 Charge. On hit inflict 3 Fragile, 6 Burn, and -3 clash next action.", "high_voltage.png", ("charge", "charge_spend", "fragile", "burn", "heavy_roll", "offence")),
    CombatCard("adjacent_fates", "Adjacent Fates", "A", 2, 0, 0.0, 1.0, 1.0, "Fates Cancelled", "Singleton. Both natural dice become zero and all clash damage is cancelled; each identity gains its native resource.", "adjacent_fates.png", ("singleton", "control", "non_damage", "fate_lock")),
    CombatCard("shac", "SHAC", "A", 7, 15, 2.65, 0.05, 0.0, "Superheated Accelerator Cannon", "Requires and spends 30 Charge. Heavy anti-Evade signature applying 12 Burn. Cooldown 5.", "shac.png", ("charge", "charge_spend", "burn", "heavy_roll", "no_dodge", "signature_attack"), True),
    CombatCard("beautiful_madness", "Beautiful Madness", "A", 3, 7, 1.15, 0.12, 0.15, "Buff Transmutation", "Consume positive combat buffs into up to 6 Madness. For two actions each point grants +1 clash and +10% damage.", "beautiful_madness.png", ("charge", "block", "evade", "setup", "offence")),
    CombatCard("calculated", "Calculated", "A", 0, 5, 0.85, 0.10, 0.0, "Calculated Bounds", "Restore 2 Light and give the next action +3 natural-die minimum. Rolling this page's natural maximum draws 3.", "calculated.png", ("light", "draw", "die_control", "offence")),
    CombatCard("discussion", "Discussion", "A", 2, 6, 1.10, 0.15, 0.10, "Productive Discussion", "Raise both natural-die maxima by 4 this clash. The winner gains +25% damage and +3 minimum for two actions.", "discussion.png", ("die_control", "block", "evade", "offence")),
    CombatCard("breakthrough", "Breakthrough", "A", 5, 13, 2.25, 0.05, 0.0, "Eureka Breakthrough", "Gunha Heavy anti-Evade signature. A natural maximum deals 200% additional damage (×3 total).", "breakthrough.png", ("heavy_roll", "no_dodge", "finisher", "die_control", "signature_attack"), True),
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
    "chill": "Chill",
    "bloodfiend": "Bloodfeast",
    "support": "Ally Support",
    "reaction": "Reaction",
    "die_control": "Natural Die",
    "non_damage": "Non-damaging",
    "signature_attack": "Signature Attack",
    "raid": "Raid",
    "rita": "Silver Chain",
    "granhier": "Azure Flame",
    "luvrias_special": "Luvria",
    "agna_improved": "Agna Improvement",
    "rest": "Recovery",
}


DEFAULT_E_DECK = (
    "prepared_mind",
    "set_fire",
    "i_can_cook_anything",
    "rampage",
    "preparation",
)
