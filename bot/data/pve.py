"""PvE NPC catalog."""
from __future__ import annotations

from typing import Dict

from bot.data.identities import (
    AMAMIYA_BITE_CARD_ID,
    AMAMIYA_DEV_OUTFIT_ID,
    AMAMIYA_DEV_WEAPON_ID,
    FINN_GREY_DECK,
)
from bot.data.models import PvENPCSpec

PVE_NPCS: Dict[str, PvENPCSpec] = {
    "amanmiya_training": PvENPCSpec("amanmiya_training", "Amanmiya no Chihaya Tenkohime — Training Dummy", "E", AMAMIYA_DEV_WEAPON_ID, AMAMIYA_DEV_OUTFIT_ID, (AMAMIYA_BITE_CARD_ID,), 100_000, 0, 0, 0, False, True),
    "finn": PvENPCSpec("finn", "Finn — Yun Office Rookie", "E", "finn_rookie_baton", "finn_yun_office_uniform", FINN_GREY_DECK, 300, 450, 12, loot_weapon_id="finn_rookie_baton", loot_outfit_id="finn_yun_office_uniform"),
    "olga": PvENPCSpec("olga", "Olga — Molar Office", "D", "molar_scrap_cleaver", "molar_office_jacket", ("daring_decision", "wait_up", "loosen_up", "scratch_that", "brawl"), 850, 850, 18),
    "sayo": PvENPCSpec("sayo", "Sayo — Kurokumo Clan", "C", "sayo_katana", "sayo_kurokumo_robe", ("sharpened_blade", "clean_up", "head_to_head", "mangle", "to_overcome_crisis"), 2_100, 1_450, 24, 1),
    "rose": PvENPCSpec("rose", "Rosa — W Corp Cleanup Captain", "B", "rose_warp_blade", "rose_warp_suit", ("energy_cycle", "dimensional_rift", "rewind", "ripple", "leap"), 6_000, 2_500, 36, 2),
    "kalo": PvENPCSpec("kalo", "Kalo — Thumb Sottocapo", "B", "kalo_sottocapo_rifle", "kalo_sottocapo_coat", ("reload", "le_regole", "shock_round", "bayonet_combat", "focus_fire"), 8_500, 3_100, 40, 2),
    "boris": PvENPCSpec("boris", "Boris — Thumb Capo", "B", "boris_steel_knuckles", "boris_capo_coat", ("reload", "le_regole", "shock_round", "bayonet_combat", "tieshankao"), 10_500, 3_300, 40, 2),
    "nemo": PvENPCSpec("nemo", "Nemo — Cane Office", "A", "nemo_cane_cannon", "nemo_cane_suit", ("energy_shield", "energy_conversion", "absorb_impact", "golden_opportunity", "ready_up"), 16_000, 4_200, 48, 3),
    "proselyte": PvENPCSpec("proselyte", "Index Proselyte", "A", "index_proselyte_blade", "index_proselyte_mantle", ("multislash", "somber_procuration", "execute", "binding_chains", "will_of_the_prescript"), 20_000, 4_600, 48, 3),
    "esther": PvENPCSpec("esther", "Esther — Index Proxy", "A", "esther_proxy_blade", "esther_proxy_coat", ("multislash", "somber_procuration", "execute", "binding_chains", "will_of_the_prescript"), 28_000, 5_200, 54, 3),
    "myo": PvENPCSpec("myo", "Myo — Rabbit Team Captain", "S", "myo_rabbit_blades", "myo_rabbit_suit", ("r_graze_the_grass", "r_quick_suppression", "r_concentration", "r_bulky_impact", "r_rapid_gashes"), 46_000, 7_500, 72, 5),
}
# Ordinary first clears use the NPC's own loadout as explicit guaranteed loot.
PVE_NPCS = {
    key: (spec if spec.training_dummy else PvENPCSpec(
        spec.key, spec.name, spec.rank, spec.weapon_id, spec.outfit_id, spec.deck,
        spec.max_hp, spec.xp_reward, spec.pool_tickets, spec.unique_tickets,
        spec.unlock_deck, spec.training_dummy,
        spec.loot_weapon_id or spec.weapon_id,
        spec.loot_outfit_id or spec.outfit_id,
    ))
    for key, spec in PVE_NPCS.items()
}

PVE_ALIASES = {"rose":"rose","rosa":"rose","nemo":"nemo","myo":"myo","finn":"finn","olga":"olga","sayo":"sayo","warp":"rose","cane":"nemo","rabbit":"myo","kalo":"kalo","boris":"boris","thumb":"kalo","proselyte":"proselyte","index":"proselyte","esther":"esther","amanmiya":"amanmiya_training","amamiya":"amanmiya_training","dummy":"amanmiya_training","training":"amanmiya_training"}
