"""Identity builds, locked decks, charge/ammo tables, and related IDs."""
from __future__ import annotations

AMMY_WEAPON_ID = "ammy_golden_lining"
AMMY_OUTFIT_ID = "ammy_sheut_attire"
AMMY_STANCE_CARD_ID = "ammy_stance"
AMMY_IMPROVED_CARD_IDS = frozenset({
    "moulinet", "fleche", "sand_split", "fursiyya", "jamadhar", "the_udjat"
})
AMMY_SEVEN_CARD_IDS = frozenset({"moulinet", "fleche"})
AMMY_MAX_SHEUT_SPIRIT = 5
AMMY_MAX_ANALYSIS = 10
AMMY_SHEUT_EYE = "𓂀"

# V13 character-build constants. Locked decks replace the five editable slots only
# while their matching signature equipment is equipped; stored user decks remain intact.
RED_MIST_WEAPON_ID = "mimicry"
RED_MIST_OUTFIT_ID = "red_mist_coat"
RED_MIST_LOCKED_DECK = ("upstanding_slash", "level_slash", "focus_spirit", "onrush", "spear")
PURPLE_TEAR_WEAPON_ID = "purple_tear_odachi"
PURPLE_TEAR_OFFENSIVE_DECK = ("duel", "great_serpent_impact", "strike_down", "venomous_fangs", "laceration")
PURPLE_TEAR_DEFENSIVE_DECK = ("parry", "serpentine_barrier", "identify_weakpoint", "snake_prey", "serpent_sword_technique")
BINAH_WEAPON_ID = "binah_pillar"
BINAH_LOCKED_DECK = ("degraded_fairy", "degraded_chain", "degraded_pillar", "degraded_shockwave", "degradation_lock")
XIAO_WEAPON_ID = "xiao_iron_lotus_blade"
XIAO_BASE_DECK = ("burning_flash", "violent_flame", "fiery_waltz", "fervid_emotions", "fiery_dragon_slash")
XIAO_EGO_DECK = ("tao_tie", "chi_wen", "jin_ni", "ya_zi", "pu_lao", "bi_xi", "bi_an", "fiery_dragon_slash")
HANA_TRIGRAMS = ("Geon", "Gon", "Gam", "Ri")

# V16 identity builds. Agna is a non-Hana Hexagram tank who nevertheless masters and
# improves Hana pages. Zena and Baral are raid-exclusive identity weapons/decks.
AGNA_WEAPON_ID = "agna_omnimorph_hexagrams"
AGNA_OUTFIT_ID = "agna_norweigian_etiquette"
AGNA_HOLLOW_POINT_ID = "hollow_point"
AGNA_MAX_HEXAGRAMS = 30
AGNA_RETALIATION_THRESHOLD = 15
AGNA_TRUE_ARMOUR_PER_HEXAGRAM = 0.01
AGNA_TRUE_ARMOUR_CAP = 0.30
AGNA_MAX_THORNS = 4
AGNA_LOCKED_DECK = (
    "brace_up", "forward_march", "confrontation", "godspeed",
    "celestial_spear", "augury_kick", "divinatory_impact", "double_edged_rencounter",
)
AGNA_HANA_CARD_IDS = frozenset({
    "brace_up", "forward_march", "confrontation", "godspeed", "celestial_spear",
    "augury_kick", "divinatory_impact", "double_edged_rencounter", "impugnatio_ultima",
    "true_trigram_formation", "geon_trigram", "gon_trigram", "gam_trigram", "ri_trigram",
})
AGNA_HEXAGRAM_ICON = "🔺"

LUVRIA_WEAPON_ID = "luvrias_mage_staff"
LUVRIA_OUTFIT_ID = "luvrias_strongest_mage"
LUVRIA_HOPEFUL_TOMORROW_ID = "hopefull_tomorrow"

ZENA_WEAPON_ID = "zena_arbiter_arsenal"
ZENA_OUTFIT_ID = "zena_arbiter_attire"
ZENA_LOCKED_DECK = ("zena_thin_line", "zena_line", "zena_thick_line", "zena_bird_cage", "zena_shockwave")
BARAL_WEAPON_ID = "baral_claw_arm"
BARAL_OUTFIT_ID = "baral_execution_suit"
BARAL_LOCKED_DECK = (
    "baral_consume", "baral_trail", "baral_serum_k", "baral_serum_r",
    "baral_serum_w", "baral_trisereum_cocktail",
)

# V18 raid identities — Silver Chain Rita and Granhier. Their raid loot is slightly
# above ordinary Mythic equipment, while the raid-only encounter rules carry the real
# boss difficulty. Rita upgrades Rusted Chain/Thumb pages; Granhier upgrades B-rank Liu.
RITA_WEAPON_ID = "rita_silver_chain"
RITA_OUTFIT_ID = "rita_silver_chain_ego"
RITA_UP_ID = "rita_up"
RITA_AND_OVER_ID = "rita_and_over"
RITA_RUSH_FORWARD_ID = "rita_rush_forward"
RITA_EGO_ID = "rita_manifest_ego"
# Rita never locks a player's editable deck. Her identity instead supports two coherent
# archetypes: the three actual Rusted Chain/Jikan pages, or a Thumb ranged package.
RITA_JIKAN_CARD_IDS = frozenset({
    "want_a_taste_of_this_chain", "head_to_head", "now_die",
})
RITA_THUMB_CARD_IDS = frozenset({"le_regole", "reload", "bayonet_combat", "shock_round", "suppressing_shot", "focus_fire"})
RITA_IMPROVED_CARD_IDS = frozenset((*RITA_JIKAN_CARD_IDS, *RITA_THUMB_CARD_IDS))
RITA_RAID_BLEED_DECK = (
    "want_a_taste_of_this_chain", "head_to_head", "now_die",
    "want_a_taste_of_this_chain", "head_to_head",
)
RITA_RAID_THUMB_DECK = ("le_regole", "reload", "bayonet_combat", "shock_round", "focus_fire")
RITA_UP_BLEED_REQUIREMENT = 18
RITA_UP_BLEED_COST = 18
RITA_RUSH_BLEED_REQUIREMENT = 12
RITA_SELF_BLEED_CAP = 40
RITA_EGO_TRIGGER_CLASH = 6
RITA_RAID_REGEN_PERCENT = 0.01  # Raid Rita intentionally remains 1%/round; player full-set recovery is 1.5% per completed action.

GRANHIER_WEAPON_ID = "granhier_dragon_claw"
GRANHIER_OUTFIT_ID = "granhier_azure_dragon"
GRANHIER_AZURE_FLAME_ID = "granhier_azure_flame"
GRANHIER_DRAZKHLOR_ID = "granhier_drazkhlor"

# V19 — Kaysey / Rèxīniú / Thumb ammunition / hard-raids.
KAYSEY_WEAPON_ID = "kaysey_white_towel"
KAYSEY_OUTFIT_ID = "kaysey_perfect_body"
KAYSEY_DISTORTED_WEAPON_ID = "distorted_kaysey_memory_core"
KAYSEY_DISTORTED_OUTFIT_ID = "distorted_kaysey_shell"
KAYSEY_MAESTRO_ID = "kaysey_maestro"
KAYSEY_ELEGANCE_MAX = 30
KAYSEY_DESPERATION_START = 30
KAYSEY_DESPERATION_DECAY = 5
KAYSEY_NORMAL_DECK = ("kaysey_take_oath", "kaysey_solve_minor_crisis", "kaysey_captured_moment", "kaysey_mook_workshop", "kaysey_cut_off")
KAYSEY_DESPERATE_DECK = ("kaysey_take_oath_desperate", "kaysey_solve_minor_crisis_desperate", "kaysey_captured_moment_desperate", "kaysey_mook_workshop_desperate", "kaysey_cut_off_desperate")
KAYSEY_DISTORTED_DECK = ("kaysey_memory_locket", "kaysey_postpunk_memory", "kaysey_static_recollection", "kaysey_false_refrain", "kaysey_memory_feedback")
KAYSEY_DISTORTED_CORE_DECK = ("kaysey_postpunk_memory", "kaysey_memory_collapse", "kaysey_static_recollection", "kaysey_false_refrain", "kaysey_memory_feedback")
KAYSEY_RAID_DESPERATE_DECK = (*KAYSEY_DESPERATE_DECK, "kaysey_godflame", "kaysey_day_x_desperate")
KAYSEY_DESPERATE_STAGE_PAGE = {30: "kaysey_take_oath_desperate", 25: "kaysey_solve_minor_crisis_desperate", 20: "kaysey_captured_moment_desperate", 15: "kaysey_mook_workshop_desperate", 10: "kaysey_cut_off_desperate", 5: "kaysey_godflame", 0: "kaysey_day_x_desperate"}

REXINIU_WEAPON_ID = "rexiniu_rhino_cannonblade"
REXINIU_OUTFIT_ID = "rexiniu_north_capo_coat"
REXINIU_CARD_IDS = frozenset({"rexiniu_big_things", "rexiniu_dragging_force"})
RANGED_BULLET_COSTS = {
    "le_regole": 2, "shock_round": 2, "suppressing_shot": 2, "focus_fire": 4, "summary_judgment": 5, "all_hands_on_deck": 6,
    "atelier_logic": 1, "rexiniu_dragging_force": 2,
    "out_of_spells": 2,
    # R Corp rabbit pages are ranged and therefore use the same physical ammunition layer.
    "r_concentrated_fire": 2, "r_pinpoint_shot": 3,
}

# V20.1 Charge system. W Corp/Cane Office normally cap at 10; mastered Legendary S-rank identities reach 20; all Triple-R equipment stores 30.
W_CORP_WEAPON_IDS = frozenset({"w_charge_blade", "rose_warp_blade", "sen_warp_spear", "lesti_warp_cleaver"})
W_CORP_OUTFIT_IDS = frozenset({"w_cleanup_suit", "rose_warp_suit", "sen_warp_suit", "lesti_warp_suit"})
CANE_WEAPON_IDS = frozenset({"nemo_cane_cannon", "martina_cane_spear", "bada_cane_gauntlets"})
CANE_OUTFIT_IDS = frozenset({"nemo_cane_suit", "martina_cane_suit", "bada_cane_suit"})
R_CORP_WEAPON_IDS = frozenset({"myo_rabbit_blades", "maxim_rhino_gauntlets", "rudolph_reindeer_blade", "nikolai_command_saber"})
R_CORP_OUTFIT_IDS = frozenset({"myo_rabbit_suit", "maxim_rhino_suit", "rudolph_reindeer_suit", "nikolai_commander_suit"})
NIKOLAI_WEAPON_ID = "nikolai_command_saber"
NIKOLAI_OUTFIT_ID = "nikolai_commander_suit"

CARD_CHARGE_GAINS = {
    "energy_cycle": 3, "rewind": 4, "dimensional_rift": 6, "overcharge": 10,
    "energy_shield": 3, "absorb_impact": 6, "golden_opportunity": 5,
    "r_quick_suppression": 5, "r_bulky_impact": 5, "r_graze_the_grass": 3, "r_concentration": 8,
}
CARD_CHARGE_COSTS = {
    "ripple": 3, "leap": 3, "energy_conversion": 4, "ready_up": 2, "devastating_thrash": 4,
    "uncanny_strike": 6, "energy_beam": 2,
    "high_voltage": 15, "shac": 30,
}
CARD_CHARGE_REQUIREMENTS = {
    "rip_space": 10, "r_feral_knives": 20, "r_mind_crush": 20, "r_ground_crash": 20, "r_disposal": 20,
    "high_voltage": 15, "shac": 30,
}
CHARGE_SIGNATURE_RESERVE = {
    "rose_warp_blade": ("rip_space", 10),
    "nemo_cane_cannon": ("energy_beam", 0),
    "martina_cane_spear": ("uncanny_strike", 0),
    "bada_cane_gauntlets": ("devastating_thrash", 0),
    "myo_rabbit_blades": ("r_feral_knives", 20),
    "maxim_rhino_gauntlets": ("r_ground_crash", 20),
    "rudolph_reindeer_blade": ("r_mind_crush", 20),
    "nikolai_command_saber": ("r_disposal", 20),
}

FINN_GREY_DECK = ("preparation", "youre_too_slow", "struggle", "charge_and_cover", "rampage")

AMAMIYA_DEV_WEAPON_ID = "amanmiya_tenkohime_fox_fangs"
AMAMIYA_DEV_OUTFIT_ID = "amanmiya_tenkohime_shrine_attire"
AMAMIYA_BITE_CARD_ID = "amanmiya_bite"
AMAMIYA_YOU_DIE_CARD_ID = "amanmiya_you_die"

GRANHIER_LOCKED_DECK = (
    "gale_kick", "frontal_assault", "sturdy_defence", "emotional_turbulence", "fiery_waltz",
)
GRANHIER_LIU_CARD_IDS = frozenset({"gale_kick", "frontal_assault", "sturdy_defence", "emotional_turbulence"})
GRANHIER_MAX_AZURE_FLAME = 30

# Black Silence is a special locked arsenal. V15 restores the complete nine-page
# Workshop/Durandal rotation; Furioso appears only after all nine were used once.
BLACK_SILENCE_WEAPON_ID = "durandal"  # legacy DB id kept so existing owners migrate cleanly
BLACK_SILENCE_OUTFIT_ID = "black_silence_suit"
BLACK_SILENCE_LOCKED_DECK = (
    "allas_workshop", "zelkova_workshop", "wheels_industry", "crystal_atelier",
    "atelier_logic", "ranga_workshop", "old_boys_workshop", "mook_workshop",
    "black_silence_durandal",
)
BLACK_SILENCE_REQUIRED_PAGES = frozenset(BLACK_SILENCE_LOCKED_DECK)
BLACK_SILENCE_FURIOSO_ID = "furioso"

# V21 Lyozes identities. These are normal-gacha Legendary items and deliberately
# do not participate in the locked-deck registry.
ELLA_WEAPON_ID = "ella_wintermoon_spear"
ELLA_OUTFIT_ID = "ella_wintermoon_armour"
JACK_WEAPON_ID = "jack_goodhope_gloves"
JACK_OUTFIT_ID = "jack_goodhope_armour"
ATARAXIA_WEAPON_ID = "ataraxia_claws"
ATARAXIA_OUTFIT_ID = "ataraxia_robes"
FALKA_WEAPON_ID = "falka_exoskeleton"
FALKA_OUTFIT_ID = "falka_mad_scientist_robes"
GUNHA_WEAPON_ID = "gunha_ducky_pen"
GUNHA_OUTFIT_ID = "gunha_lab_coat"

LYOZES_WEAPON_IDS = frozenset({
    ELLA_WEAPON_ID, JACK_WEAPON_ID, ATARAXIA_WEAPON_ID,
    FALKA_WEAPON_ID, GUNHA_WEAPON_ID,
})
LYOZES_OUTFIT_IDS = frozenset({
    ELLA_OUTFIT_ID, JACK_OUTFIT_ID, ATARAXIA_OUTFIT_ID,
    FALKA_OUTFIT_ID, GUNHA_OUTFIT_ID,
})

# V18.2.4 raid-only Black Silence phase decks. Player Roland keeps the normal nine-page
# arsenal; these are encounter states used only by the Black Silence raid.
ROLAND_PHASE2_DECK = ("roland_smoke_byproduct", "roland_gnaw", "roland_shredding_flesh", "roland_smoke_byproduct", "roland_gnaw")
ROLAND_PHASE3_DECK = ("roland_unstable_bond", "roland_cooperation", "roland_black_waltz", "roland_white_waltz", "roland_cooperation")
ROLAND_PHASE4_DECK = ("roland_memory_scars", "roland_memory_gaze", "roland_memory_curiosity", "roland_memory_kiss", "roland_memory_gaze")
ROLAND_THORNY_TENTACLE_ID = "roland_thorny_tentacle"
ROLAND_FURIOSO_MASS_ID = "roland_furioso_mass"
ROLAND_SCREAM_ID = "roland_scream"
ROLAND_MEMORY_STATES = ("Scars", "Blood", "Gaze", "Curiosity", "Kiss")
