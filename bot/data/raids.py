"""Raid definitions and aliases."""
from __future__ import annotations

from typing import Dict

from bot.config import KAYSEY_DISTORTED_PHASE_ONE_HP
from bot.data.identities import (
    BARAL_LOCKED_DECK,
    BARAL_OUTFIT_ID,
    BARAL_WEAPON_ID,
    BINAH_LOCKED_DECK,
    BINAH_WEAPON_ID,
    BLACK_SILENCE_LOCKED_DECK,
    BLACK_SILENCE_OUTFIT_ID,
    BLACK_SILENCE_WEAPON_ID,
    GRANHIER_LOCKED_DECK,
    GRANHIER_OUTFIT_ID,
    GRANHIER_WEAPON_ID,
    KAYSEY_DISTORTED_DECK,
    KAYSEY_DISTORTED_OUTFIT_ID,
    KAYSEY_DISTORTED_WEAPON_ID,
    KAYSEY_OUTFIT_ID,
    KAYSEY_WEAPON_ID,
    PURPLE_TEAR_OFFENSIVE_DECK,
    PURPLE_TEAR_WEAPON_ID,
    RED_MIST_LOCKED_DECK,
    RED_MIST_OUTFIT_ID,
    RED_MIST_WEAPON_ID,
    RITA_OUTFIT_ID,
    RITA_RAID_BLEED_DECK,
    RITA_WEAPON_ID,
    XIAO_BASE_DECK,
    XIAO_WEAPON_ID,
    ZENA_LOCKED_DECK,
    ZENA_OUTFIT_ID,
    ZENA_WEAPON_ID,
)
from bot.data.models import RaidBossSpec, RaidDefinition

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

# Victory ticket haul by raid difficulty: (pool_min, pool_max, unique, mythical).
# XP is unchanged. Kaysey's three-phase undistortion sits far above the rest.
RAID_TICKET_DROPS = {
    "purple_tear": (45, 60, 8, 0),
    "xiao": (55, 75, 10, 0),
    "granhier": (60, 85, 12, 0),
    "red_mist": (75, 100, 14, 1),
    "binah": (85, 115, 16, 1),
    "silver_chain": (95, 130, 18, 1),
    "black_silence": (110, 150, 22, 2),
    "head": (140, 190, 26, 3),
    "distorted_kaysey": (240, 340, 40, 6),
}


def raid_ticket_drop(definition_key: str) -> tuple:
    return RAID_TICKET_DROPS.get(
        str(definition_key),
        (25, 35, 5, 0),
    )


def format_raid_ticket_drop(definition_key: str) -> str:
    pool_min, pool_max, unique, mythical = raid_ticket_drop(definition_key)
    text = f"{pool_min}–{pool_max} Pool + {unique} Unique"
    if mythical:
        text += f" + {mythical} Mythical"
    return text
