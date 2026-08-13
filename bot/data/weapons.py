"""Weapons catalog and rollability sets."""
from __future__ import annotations

from bot.data.identities import (
    AGNA_HOLLOW_POINT_ID,
    AGNA_WEAPON_ID,
    AMAMIYA_DEV_WEAPON_ID,
    BARAL_WEAPON_ID,
    BINAH_WEAPON_ID,
    BLACK_SILENCE_WEAPON_ID,
    GRANHIER_DRAZKHLOR_ID,
    GRANHIER_WEAPON_ID,
    KAYSEY_DISTORTED_WEAPON_ID,
    KAYSEY_MAESTRO_ID,
    KAYSEY_WEAPON_ID,
    LUVRIA_WEAPON_ID,
    NIKOLAI_WEAPON_ID,
    PURPLE_TEAR_WEAPON_ID,
    RED_MIST_WEAPON_ID,
    REXINIU_WEAPON_ID,
    RITA_UP_ID,
    RITA_WEAPON_ID,
    XIAO_WEAPON_ID,
    ZENA_WEAPON_ID,
    ATARAXIA_WEAPON_ID,
    ELLA_WEAPON_ID,
    FALKA_WEAPON_ID,
    GUNHA_WEAPON_ID,
    JACK_WEAPON_ID,
)
from bot.data.models import WeaponItem

WEAPONS = (
    WeaponItem("office_baton", "Office-Issue Baton", "E", "Common", 1.03, 0, "First Assignment", "The first damaging hit in a battle deals 5% more damage."),
    WeaponItem("rusted_pipe", "Rusted Backstreet Pipe", "E", "Common", 1.06, -1, "Ugly Momentum", "Deals 8% more damage to targets below 40% HP."),
    WeaponItem("bent_kitchen_knife", "Bent Kitchen Knife", "E", "Common", 1.04, 0, "Improvised Edge", "Healing pages deal 8% more damage and restore 8% more HP."),
    WeaponItem("old_revolver", "Old Office Revolver", "E", "Rare", 1.07, 1, "Opening Shot", "The first attack each battle gains 20% damage and +1 clash power."),
    WeaponItem("backstreet_axe", "Backstreet Fire Axe", "E", "Very Rare", 1.10, 0, "Desperate Chop", "Below 50% HP, offensive pages deal 15% more damage."),
    WeaponItem("workshop_knife", "Cheap Workshop Knife", "E", "Rare", 1.04, 1, "Serrated Edge", "25% chance for offensive hits to inflict 1 Bleed."),
    WeaponItem("zwei_training_blade", "Zwei Training Blade", "D", "Common", 1.08, 1, "Guarded Form", "Block cards gain 5% additional block."),
    WeaponItem("workshop_spear", "Workshop Practice Spear", "D", "Common", 1.09, 1, "Measured Thrust", "Pierce pages deal 8% more damage."),
    WeaponItem("iron_brotherhood_fists", "Iron Brotherhood Fists", "D", "Rare", 1.11, 0, "Guard Breaker", "Pages with Block also deal 10% more damage."),
    WeaponItem("rats_shiv", "Rats' Lucky Shiv", "D", "Very Rare", 1.12, 1, "Dirty Cut", "Offensive hits have a 35% chance to inflict 1 Bleed."),
    WeaponItem("molar_scrap_cleaver", "Molar Scrap Cleaver", "D", "Rare", 1.11, 0, "Best Choice", "Whenever a card is discarded, the next attack gains 10% damage."),
    WeaponItem("stray_dog_gauntlets", "Stray Dog Gauntlets", "D", "Rare", 1.13, 0, "Solar Plexus", "Bleed cards deal 8% more direct damage."),
    WeaponItem("hook_office_shiv", "Hook Office Shiv", "C", "Common", 1.15, 1, "Open Wound", "Bleed inflicted by cards is increased by 1."),
    WeaponItem("dawn_office_longsword", "Dawn Office Longsword", "C", "Rare", 1.16, 2, "Dawn Kindling", "The first Burn page each battle inflicts 2 additional Burn."),
    WeaponItem("gaze_office_spear", "Gaze Office Spear", "C", "Rare", 1.14, 2, "Measured Reach", "Gain +1 clash power against damaged opponents."),
    WeaponItem("full_stop_rifle", "Full-Stop Office Rifle", "C", "Very Rare", 1.18, 2, "Concentrated Fire", "The first three offensive pages gain 15% damage."),
    WeaponItem("workshop_carbine", "Workshop Carbine", "C", "Very Rare", 1.18, 1, "Opening Volley", "The first two attacks each battle gain 15% damage."),
    WeaponItem("sayo_katana", "Sayo's Kurokumo Katana", "C", "Very Rare", 1.19, 2, "Dark Cloud", "Slash pages inflict 1 additional Bleed and deal 10% more damage to bleeding targets."),
    WeaponItem("oscar_wedge_spear", "Oscar's Wedge Spear", "C", "Very Rare", 1.20, 3, "Piercer", "Pierce pages gain 10% damage; drawing a page grants +1 clash power next clash."),
    WeaponItem("hanafuda_loaded_deck", "Hanafuda's Loaded Deck", "C", "Legendary", 1.21, 3, "Stacked Odds", "Every discarded page stores +8% damage. Every third discard restores 1 Light. Adds Sakura as a signature sixth page.", "sakura"),
    WeaponItem("salvador_stigma_blade", "Salvador's Stigma Blade", "C", "Legendary", 1.27, 3, "Veteran Stigma", "Burn pages inflict 1 extra Burn and deal 12% more damage. Adds Crack of the Dawn as a sixth card.", "crack_of_the_dawn"),
    WeaponItem("jikan_rusted_chain", "Jikan's Rusted Chain", "C", "Legendary", 1.25, 3, "Blood-Linked Chain", "Bleed pages deal 15% more damage. Self-inflicted Bleed damage is reduced by 35%. Adds Now Die as a sixth card.", "now_die"),
    WeaponItem("liu_flame_gauntlets", "Liu Flame Gauntlets", "B", "Rare", 1.19, 1, "Stigma Heat", "Burn cards inflict 1 additional Burn."),
    WeaponItem("shi_assassin_blade", "Shi Assassin Blade", "B", "Very Rare", 1.22, 2, "Overbreathing", "Below 50% HP, gain 10% damage and 5% dodge."),
    WeaponItem("w_charge_blade", "W Corp Charge Blade", "B", "Very Rare", 1.24, 3, "WARP Charge Circuit", "Charge capacity 10. Charge pages gain +6% damage; successful Dodge gains 1 Charge. Built to use the new global Charge resource rather than a one-off damage flag."),
    WeaponItem("yujin_sword", "Yujin's Sword and Eyes", "B", "Legendary", 1.30, 3, "Eye of Death / Boundary Access", "Pages costing 4+ Light gain +1 clash and +10% direct page damage. Adds Boundary of Death as a permanent sixth card; the Exhausted Shi coat supplies the separate low-HP engine.", "boundary_of_death"),
    WeaponItem("bamboo_kim_blade", "Bamboo-Hatted Kim's Blade", "B", "Legendary", 1.31, 5, "Swordplay of the Homeland", "Slash pages gain 15% damage and inflict 1 additional Bleed. Adds Yield My Flesh as a sixth page.", "yield_my_flesh"),
    WeaponItem("philip_waxen_pinion", "Philip's Waxen Pinion", "B", "Legendary", 1.28, 4, "Unstable E.G.O", "Burn pages inflict 2 additional Burn. Adds Blazing Strike as a sixth page.", "blazing_strike"),
    WeaponItem("mei_iron_gauntlets", "Mei's Iron-Mountain Gauntlets", "B", "Legendary", 1.27, 4, "Fervent Palm", "Burn pages deal 15% more direct damage and inflict 1 additional Burn. Adds Tiěshānkào.", "tieshankao"),
    WeaponItem("lowell_liu_sword", "Lowell's Liu Sword", "B", "Legendary", 1.29, 4, "Never Retreat", "Every third consecutively different page stores 1 Flame Momentum. The next Burn-tagged page consumes 1 Momentum for +25% page damage. Adds Forming Storm.", "forming_storm"),
    WeaponItem("dong_hwan_cleaver", "Dong-hwan's Grade 1 Cleaver", "B", "Legendary", 1.31, 5, "Scarlet Pursuit", "Bleed pages gain 12% damage. Every successful Dodge stores Pursuit; the next Bleed page consumes it for +2 clash and +20% damage per charge. Adds Disgorge Innards.", "disgorge_innards"),
    WeaponItem("boris_steel_knuckles", "Boris's Steel Knuckles", "B", "Legendary", 1.35, 6, "Blunt Mastery", "Block pages deal 25% more damage. Discipline consumes the entire magazine: +1 clash per 2 consumed rounds (max +6), +8% page damage per round (max +96%), then detonates 3% target rank-reference HP per round (max 30%) while releasing the Fragile/Burn ammunition payload. Dancing Magazine rounds also keep their universal Dance bonus.", "discipline"),
    WeaponItem("kalo_sottocapo_rifle", "Kalo's Sottocapo Rifle", "B", "Legendary", 1.34, 5, "Pierce Mastery", "Ranged pages deal 25% more damage; Reload and Bayonet Combat load extra Fragile/Burn rounds. Adds Kalo's exclusive Summary Judgment; Focus Fire and Suppressing Shot remain universal A-rank pages.", "summary_judgment"),
    WeaponItem("luvrias_mage_staff", "Strongest Mage's Staff", "S", "Mythic", 1.43, 6, "Arcane Reservoir", "Raises max Light and strengthens Concept conversion when paired with The Strongest Mage outfit. Every three converted status stacks restore 1 Light. Adds Concept of Nullification plus Hopefull Tomorrow; the staff by itself does NOT grant status immunity.", "concept_of_nullification"),
    # A-rank build-defining equipment.
    WeaponItem("index_proselyte_blade", "Index Proselyte Blade", "A", "Rare", 1.28, 4, "Grace of the Prescript", "Singleton pages gain 12% damage. Every third different page restores 1 Light, giving the early Index package a real economy engine."),
    WeaponItem("liu_section1_gauntlets", "Liu Section 1 Gauntlets", "A", "Rare", 1.26, 3, "Scorching Sequence", "Burn pages inflict 1 extra Burn after another Burn page was used consecutively."),
    WeaponItem("night_awl_stiletto", "Night Awl Stiletto", "A", "Very Rare", 1.29, 4, "Piercing Tempo", "Pierce pages deal 12% more damage and gain +1 clash against Fragile targets."),
    WeaponItem("udjat_jamadhar", "Udjat Jamadhar", "A", "Very Rare", 1.29, 4, "Haboob Edge", "Protection gained also stores +8% damage for the next hit. Adds The Udjat.", "the_udjat"),
    WeaponItem("chun_dragon_gauntlet", "Chun's Dragon Gauntlet", "A", "Very Rare", 1.31, 4, "Dragon Ember", "Burn pages inflict 1 extra Burn; expensive Burn pages gain 10% damage. Adds Flaming Dragon Fist.", "flaming_dragon_fist"),
    WeaponItem("miris_dragon_gauntlet", "Miris' Dragon Gauntlet", "A", "Legendary", 1.38, 6, "Coordinated Flame", "Burn pages inflict 2 extra Burn and deal 15% more damage against burning targets. Adds Flaming Dragon Fist.", "flaming_dragon_fist"),
    WeaponItem("bayard_breakthrough_spear", "Bayard's Breakthrough Spear", "A", "Legendary", 1.39, 6, "Offensive Position", "While self-inflicted Fragile is present, gain +2 clash and +18% damage. Adds Ready Position.", "ready_position"),
    WeaponItem("allen_stiletto", "Allen's Stiletto", "A", "Legendary", 1.36, 6, "Chink in One's Armour", "Pierce pages ignore 10% Block; against Fragile targets gain +15% damage. Adds Stiletto.", "stiletto"),
    WeaponItem("hubert_proxy_gauntlets", "Hubert's Proxy Gauntlets", "A", "Legendary", 1.39, 6, "Breaking Pressure", "Against defensive pages gain +1 clash (translation of defensive dice losing Power). Singleton attacks also ignore 12% Block. Decapitation is generated only after Blade Unlocked.", "decapitation"),
    WeaponItem("esther_proxy_blade", "Esther's Prescript Blade", "A", "Legendary", 1.39, 6, "Raging Torrent", "Every fourth unique page used draws 1 page. Castigation is generated only after Blade Unlocked and suppresses the opposing clash by 12.", "castigation"),
    WeaponItem("irina_policy_case", "Irina's Policy Case", "A", "Legendary", 1.34, 5, "Premium Settlement", "Each discard stores +10% damage; every second discard restores 1 Light. Adds Multi-party Compensation.", "multi_party_compensation"),
    WeaponItem("mikazuki_battleship", "The Mikazuki", "S", "Mythic", 1.40, 6, "Fleet Doctrine", "Ranged pages gain 12% damage. Discarding pages loads a steadier broadside: each discarded page stores +6% ranged damage (capped at +30%), and every second discard restores 1 Light. With Wokou Sonae Admiral's Outfit, discards also build guard. Raises max Light by 6, starting Light by 3 and regeneration by 1. Adds ALL HANDS ON DECK.", "all_hands_on_deck"),
    WeaponItem("ammy_golden_lining", "Golden Lining", "S", "Mythic", 1.40, 6, "Seven Analysis", "Opponent pages generate Analysis: +1 for a new page, +2 when they repeat one, up to 10. Every Analysis grants +2% critical chance. Adds the alternating Sheut Dual Stance page.", "ammy_stance"),
    WeaponItem(AGNA_WEAPON_ID, "Omnimorph Hexagrams", "S", "Mythic", 1.42, 4, "Thirty Hexagrams", "Locks Agna to her improved Hana arsenal. Every Hexagram converts 1% of ordinary defence into unpierceable True Armour, capped at 30%. At 15, lost clashes still deal one-third attack damage. At 30, the strengthened Hollow Point is generated and prioritised.", AGNA_HOLLOW_POINT_ID),
    WeaponItem(ZENA_WEAPON_ID, "Zena's Arbiter Arsenal", "S", "Mythic", 1.48, 7, "Arbiter of the Head", "Raid-exclusive. Locks the battle deck to Thin Line, Line, Thick Line, Bird Cage and Shockwave.", None),
    WeaponItem(BARAL_WEAPON_ID, "Baral's Claw Arm", "S", "Mythic", 1.45, 6, "Executioner of the Head", "Raid-exclusive. Locks the deck to Consume, Trail and Serum K/R/W plus Trisereum Cocktail. Serum W has a 5-action cooldown; Serum pages are intentionally lower-clash than other raid ultimates but gain sustain, status pressure and Heavy Roll floors.", None),
    WeaponItem(RITA_WEAPON_ID, "Silver Chain of King's Row", "S", "Mythic", 1.48, 7, "Capo dei Capi — Silver Chain", "Raid-exclusive. Does NOT lock the deck. Upgrades the three Rusted Chain pages (Want a Taste of this Chain?, Head-to-Head, Now Die) and all Thumb pages. Full set heals 1.5% max HP each completed action, resists 75% of Bleed damage and turns self-Bleed into momentum. Up... requires/consumes 18 self-Bleed; Rush Forward requires 12.", RITA_UP_ID),
    WeaponItem(GRANHIER_WEAPON_ID, "Granhier's Dragon Claw", "S", "Mythic", 1.47, 6, "Azure Dragon Furnace", "Raid-exclusive. The Dragon Claw upgrades B-rank Liu pages into controlled S-rank techniques. The full set is immune to Burn and converts it into persistent Azure Flame; fuel bonuses are capped instead of scaling explosively. Adds Drazk'hlor and Azure Flame.", GRANHIER_DRAZKHLOR_ID),
    WeaponItem("hana_judgement_blade", "Hana Judgement Blade", "A", "Rare", 1.24, 3, "Official Assessment", "Gain +1 clash power for every two rank tiers above the opponent."),
    WeaponItem("purple_tear_replica", "Purple Tear Replica", "A", "Very Rare", 1.23, 3, "Adaptive Stance", "Exact passive: +5% direct page damage, +3 percentage points Block and +3 percentage points Dodge on every clash."),
    WeaponItem("durandal", "Silencing Gloves", "S", "Mythic", 1.47, 7, "The Black Silence's Arsenal", "Locks the battle deck to all nine Workshop/Durandal pages. Raises max Light by 5, starting Light by 3 and regeneration by 1. After all nine pages are used, Furioso is generated and receives overwhelming selection priority.", "furioso"),
    WeaponItem("claw_execution_blade", "Claw Execution Blade", "S", "Legendary", 1.41, 4, "Serum-Coated Edge", "Below 35% enemy HP gain +1 clash and +15% damage; below 20% HP the damage bonus becomes +30%. A direct execution passive that now has an actual S-rank payoff instead of filler text."),
    WeaponItem("blue_reverb_scythe", "Blue Reverberation's Scythe", "S", "Legendary", 1.38, 6, "Resonance", "Each consecutively different page builds +1 Vibration (max 6). Preludio/Trails build an additional stack; Trails gains another stack on successful Dodge. Resonate consumes up to 5 for +1 clash/+8% page damage each. Adds Final Impromptu.", "final_impromptu"),
    WeaponItem("purple_tear_odachi", "The Purple Tear's Odachi", "S", "Mythic", 1.49, 8, "Four Stances", "Locks the user into alternating Offensive and Defensive five-page decks. Raises max Light by 5, starting Light by 3 and regeneration by 1; each stance swap restores 3 Light. Adds Mirage Storm as a high-priority signature page.", "mirage_storm"),
    WeaponItem("binah_pillar", "Binah's Degraded Pillar", "S", "Mythic", 1.49, 8, "Arbiter Arsenal", "Locks the deck to Binah's five Degraded singularity pages. Raises max Light by 4, starting Light by 2 and regeneration by 1. Pillar is a heavy-roll priority finisher; Fairy and Chain control enemy Light.", None),
    WeaponItem("xiao_iron_lotus_blade", "Xiao's Iron Lotus Blade", "S", "Mythic", 1.49, 8, "Nine Sons of the Dragon", "Xiao now uses an editable S-rank Burn deck. Raises max Light by 5, starting Light by 3 and regeneration by 1. Manifest E.G.O receives transformation priority; after use her E.G.O pages enter circulation without overwriting the saved custom deck.", None),
    WeaponItem("yan_distorted_blade", "Distorted Yan's Prescript Blade", "S", "Legendary", 1.42, 7, "Prescript Distortion", "Light/control pages gain 15% damage and Yan pages gain +1 clash. Adds Distorted Blade.", "distorted_blade"),
    WeaponItem("olivier_hana_gloves", "Olivier's Hana Gloves", "S", "Legendary", 1.38, 6, "Twelve Fixers / Four Trigrams", "Passively cycles Geon, Gon, Gam and Ri each clash. Adds True Trigram Formation.", "true_trigram_formation"),
    WeaponItem("harold_hana_spear", "Harold's Hana Spear", "S", "Very Rare", 1.34, 5, "Four Trigrams", "Passively cycles Geon, Gon, Gam and Ri each clash. Adds True Trigram Formation.", "true_trigram_formation"),
    WeaponItem("hana_section3_blade", "Hana Section 3 Blade", "S", "Rare", 1.31, 4, "Four Trigrams", "Passively cycles Geon, Gon, Gam and Ri each clash. Adds True Trigram Formation.", "true_trigram_formation"),
    WeaponItem("elena_blood_blade", "Elena's Blood-red Night Blade", "S", "Legendary", 1.39, 6, "Blood-red Night", "Healing from attacks is 25% stronger and Bleed pages deal +12% damage. Adds Bloodspreading.", "bloodspreading"),
    WeaponItem("tanya_wolf_gauntlets", "Tanya's Wolf Gauntlets", "S", "Legendary", 1.42, 6, "Guts", "Blunt/offensive pages gain +12% damage; below 50% HP gain +2 clash. Adds Pitch Black Pulverizer.", "pitch_black_pulverizer"),
    WeaponItem("mimicry", "Mimicry", "S", "Mythic", 1.51, 8, "The Red Mist", "Locks the five-card deck to Kali's exclusive pages. Raises max Light by 4, starting Light by 2 and regeneration by 1. Great Split: Vertical is a heavy-roll signature; Manifest E.G.O is generated after enough clashes and unlocks the high-priority Great Split: Horizontal.", "great_split_vertical_red_mist"),
)


# V20 Charge equipment identities.
# V20 Charge equipment identities.
WEAPONS = WEAPONS + (
    WeaponItem("rose_warp_blade", "Rosa's WARP Gloves", "B", "Legendary", 1.31, 5, "Quantum Routing", "Charge capacity 10 normally. At S rank the Legendary identity masters to 20 Charge and reserves all 20 for an empowered Rip Space. Charge generators of 3+ gain +1 Charge. Adds Rip Space.", "rip_space"),
    WeaponItem("sen_warp_spear", "Sen's WARP Spear", "B", "Very Rare", 1.25, 4, "Dimensional Sections", "Charge pages gain +8% damage. At 8+ Charge, Pierce pages gain +1 clash."),
    WeaponItem("lesti_warp_cleaver", "Lesti's WARP Cleaver", "B", "Very Rare", 1.25, 4, "Refraction", "Successful Dodge gains 1 Charge; Charge spenders gain +8% damage."),
    WeaponItem("nemo_cane_cannon", "Nemo's Patent Cannon", "A", "Legendary", 1.38, 6, "Energy Discharge", "Charge capacity 10 normally; at S rank capacity becomes 20 and auto-battle reserves 20 for the empowered Energy Beam. Emergency Resuscitation can still consume stored Charge as a lethal save. Adds Energy Beam.", "energy_beam"),
    WeaponItem("martina_cane_spear", "Martina's Contract Spear", "A", "Legendary", 1.38, 6, "Heavy-hearted Forte", "Charge capacity 10 normally; at S rank capacity becomes 20 and auto-battle reserves 20 for empowered Uncanny Strike. Clash wins with Charge pages gain +1 Charge. Adds Uncanny Strike.", "uncanny_strike"),
    WeaponItem("bada_cane_gauntlets", "Bada's Notary Gauntlets", "A", "Legendary", 1.39, 6, "Force Field", "Charge capacity 10 normally; at S rank capacity becomes 20 and auto-battle reserves 20 for empowered Devastating Thrash. Spending 4+ Charge gives 1 Protection and +5% next Block. Adds Devastating Thrash.", "devastating_thrash"),
    WeaponItem("myo_rabbit_blades", "Myo's Rabbit Blades", "S", "Legendary", 1.43, 7, "Rabbit Augmentation", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +1 clash on offensive pages and +8% damage. Adds Feral Knives.", "r_feral_knives"),
    WeaponItem("maxim_rhino_gauntlets", "Maxim's Rhino Gauntlets", "S", "Legendary", 1.43, 7, "Maximum Crash", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +6% Block; at 20 Charge gain +10% damage. Adds Ground Crash.", "r_ground_crash"),
    WeaponItem("rudolph_reindeer_blade", "Rudolph's Reindeer Blade", "S", "Legendary", 1.43, 7, "Reindeer Treatment", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +1 clash; losing a clash while above 11 Charge stores +10% next-hit damage. Adds Mind Crush.", "r_mind_crush"),
    WeaponItem(NIKOLAI_WEAPON_ID, "Nikolai's Command Saber", "S", "Mythic", 1.46, 7, "The Commander / Finishing Touch", "Rollable Mythic. Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +1 clash and +10% damage. Finishing Touch marks an enemy only after Nikolai lands 3 attacks on that same target; while marked, all direct page damage from any attacker is amplified by 25% against it. Adds Disposal.", "r_disposal"),
)

# V21 Lyozes normal-gacha Legendary identities. Rank controls when an item can
# roll; rarity controls odds and signature cooldowns.
WEAPONS = WEAPONS + (
    WeaponItem("finn_rookie_baton", "Finn's Rookie Baton", "E", "Common", 1.04, 0, "Rookie Courage", "The first damaging page each battle gains +5% damage."),
    WeaponItem(ELLA_WEAPON_ID, "Ella's Spear", "S", "Legendary", 1.43, 7, "Wintermoon", "Adds Frostnova. From action seven onward Chill applications gain +2 and direct page damage gains 25%.", "frostnova"),
    WeaponItem(JACK_WEAPON_ID, "Jack's Gloves", "A", "Legendary", 1.39, 6, "Preserved Weakness", "Adds I May Be Out of Spells… and Ekstaz Von. Gain +10% damage per 3 target Fragile, capped at +30%.", "out_of_spells", ("ekstaz_von",)),
    WeaponItem(ATARAXIA_WEAPON_ID, "Ataraxia's Claws", "A", "Legendary", 1.39, 6, "Bloodfeast Sovereign", "Adds Devour and strengthens the Bloodfiend Bleed/Bloodfeast engine.", "devour"),
    WeaponItem(FALKA_WEAPON_ID, "Falka's Exoskeleton", "A", "Legendary", 1.39, 6, "High-Capacity Circuit", "Charge capacity 30. Adds SHAC.", "shac"),
    WeaponItem(GUNHA_WEAPON_ID, "Gunha's Ducky Pen", "A", "Legendary", 1.38, 6, "Calculation", "Adds Breakthrough. Different consecutive pages raise natural minimum by 1, capped at 3; a repeated page resets Calculation.", "breakthrough"),
)


# V19 raid/Mythic equipment.
WEAPONS = WEAPONS + (
    WeaponItem(KAYSEY_WEAPON_ID, "White Towel", "S", "Mythic", 1.50, 8, "Crescendo", "Locks Kaysey's five-page identity deck. Hits/Evades build Elegance; at 30, Maestro is forced. Maestro starts the 30→0 Desperation sequence at 5 Desperation per action, grants +20% True Evade, and forces Envy only after the seven desperate steps. Kaysey mixes Bleed/Fragile pressure with strong Light recovery.", KAYSEY_MAESTRO_ID),
    WeaponItem(KAYSEY_DISTORTED_WEAPON_ID, "Distorted Memory Core", "S", "Mythic", 1.42, 6, "Broken Recollection", "Encounter-only Distorted Kaysey memory engine."),
    WeaponItem(REXINIU_WEAPON_ID, "Devastation Gunblade", "S", "Mythic", 1.43, 6, "North Capo Ballistics", "Starts with 2 Rhino Marks and extra ammunition. Dragging Force spends one Mark; spending the second loads a Ballistic Round and awakens Shin + Mang for the rest of battle. Shin grants defensive reinforcement, Mang improves critical/ranged pressure. Adds the exclusive Dragging Force page.", "rexiniu_dragging_force"),
)


WEAPONS = WEAPONS + (
    WeaponItem(AMAMIYA_DEV_WEAPON_ID, "Tenkohime Fox-Fang Claws [DEV]", "S", "Mythic", 1.00, 0, "Training Bite", "Developer-only training weapon. Not rollable or unlockable; used only by Amanmiya no Chihaya Tenkohime. Bite is forced every scene."),
)

WEAPONS_BY_ID = {item.weapon_id: item for item in WEAPONS}

RAID_ONLY_WEAPON_IDS = frozenset({
    RED_MIST_WEAPON_ID, BLACK_SILENCE_WEAPON_ID, PURPLE_TEAR_WEAPON_ID, BINAH_WEAPON_ID,
    XIAO_WEAPON_ID, ZENA_WEAPON_ID, BARAL_WEAPON_ID, RITA_WEAPON_ID, GRANHIER_WEAPON_ID, KAYSEY_WEAPON_ID, KAYSEY_DISTORTED_WEAPON_ID,
})
DEV_ONLY_WEAPON_IDS = frozenset({AMAMIYA_DEV_WEAPON_ID})
NON_ROLLABLE_WEAPON_IDS = RAID_ONLY_WEAPON_IDS | DEV_ONLY_WEAPON_IDS

# Extra Light capacity is part of the identity weapon, not the outfit.
# Values are: (extra max Light, extra starting Light, extra Light regenerated per clash).
WEAPON_LIGHT_BONUSES = {
    "mikazuki_battleship": (6, 3, 1),
    RED_MIST_WEAPON_ID: (4, 2, 1),
    PURPLE_TEAR_WEAPON_ID: (5, 3, 1),
    BINAH_WEAPON_ID: (4, 2, 1),
    XIAO_WEAPON_ID: (5, 3, 1),
    BLACK_SILENCE_WEAPON_ID: (5, 3, 1),
    AGNA_WEAPON_ID: (3, 2, 0),
    LUVRIA_WEAPON_ID: (4, 3, 0),
    ZENA_WEAPON_ID: (5, 3, 1),
    BARAL_WEAPON_ID: (5, 3, 1),
    RITA_WEAPON_ID: (5, 3, 1),
    GRANHIER_WEAPON_ID: (5, 3, 1),
    KAYSEY_WEAPON_ID: (6, 4, 2),
    NIKOLAI_WEAPON_ID: (2, 1, 0),
    ELLA_WEAPON_ID: (2, 1, 0),
}


def weapon_light_bonuses(weapon_id: str) -> tuple[int, int, int]:
    return WEAPON_LIGHT_BONUSES.get(weapon_id, (0, 0, 0))
