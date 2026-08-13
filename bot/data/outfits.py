"""Outfits catalog and rollability sets."""
from __future__ import annotations

from bot.data.identities import (
    AGNA_OUTFIT_ID,
    AMAMIYA_DEV_OUTFIT_ID,
    BARAL_OUTFIT_ID,
    BLACK_SILENCE_OUTFIT_ID,
    GRANHIER_OUTFIT_ID,
    KAYSEY_DISTORTED_OUTFIT_ID,
    KAYSEY_OUTFIT_ID,
    NIKOLAI_OUTFIT_ID,
    RED_MIST_OUTFIT_ID,
    REXINIU_OUTFIT_ID,
    RITA_OUTFIT_ID,
    ZENA_OUTFIT_ID,
    ATARAXIA_OUTFIT_ID,
    ELLA_OUTFIT_ID,
    FALKA_OUTFIT_ID,
    GUNHA_OUTFIT_ID,
    JACK_OUTFIT_ID,
)
from bot.data.models import OutfitItem

OUTFITS = (
    OutfitItem("threadbare_office_suit", "Threadbare Office Suit", "E", "Common", 0.10, 0.06, "Office Habit", "The first clash each battle gains +1 power."),
    OutfitItem("patched_backstreet_coat", "Patched Backstreet Coat", "E", "Common", 0.14, 0.04, "Hidden Padding", "Start battle with a 2% Guard Shield."),
    OutfitItem("rats_hoodie", "Rats' Oversized Hoodie", "E", "Common", 0.08, 0.12, "Cornered Rat", "Below 50% HP, gain another 6% dodge."),
    OutfitItem("office_vest", "Second-Hand Office Vest", "E", "Rare", 0.16, 0.08, "Spare Plates", "Start battle with a 3% Guard Shield."),
    OutfitItem("street_acrobat_coat", "Street Acrobat Coat", "E", "Very Rare", 0.08, 0.20, "Landing Practice", "A successful dodge restores 1 Light and grants +1 clash next clash."),
    OutfitItem("runner_clothes", "Backstreet Runner Clothes", "E", "Rare", 0.06, 0.14, "Keep Moving", "After a successful dodge, restore 1 Light."),
    OutfitItem("zwei_trainee_uniform", "Zwei Trainee Uniform", "D", "Common", 0.18, 0.08, "Hold the Line", "Gaining Protection also grants a 2% Guard Shield."),
    OutfitItem("iron_brotherhood_plate", "Iron Brotherhood Plate", "D", "Common", 0.24, 0.05, "Heavy Frame", "Incoming direct damage is reduced by 5%."),
    OutfitItem("yun_office_coat", "Yun Office Coat", "D", "Rare", 0.16, 0.14, "Cheap Insurance", "The first hit received each battle is reduced by 20%."),
    OutfitItem("molar_gambler_jacket", "Molar Gambler Jacket", "D", "Very Rare", 0.14, 0.20, "Loaded Sleeve", "The first discard each clash draws 1 replacement page."),
    OutfitItem("zwei_patrol_coat", "Zwei Patrol Coat", "D", "Very Rare", 0.28, 0.10, "Patrol Formation", "Protection stacks reduce 12% damage each instead of 10%."),
    OutfitItem("molar_office_jacket", "Molar Office Jacket", "D", "Rare", 0.12, 0.16, "Margin", "Discarding the last card in hand restores 1 Light."),
    OutfitItem("stray_dog_leathers", "Stray Dog Leathers", "D", "Rare", 0.20, 0.08, "Tough Hide", "Bleed damage received is reduced by 20%."),
    OutfitItem("hook_fixers_harness", "Hook Fixer's Harness", "C", "Common", 0.18, 0.18, "Predatory Footwork", "Gain 5% dodge against bleeding targets."),
    OutfitItem("dawn_office_uniform", "Dawn Office Uniform", "C", "Rare", 0.24, 0.14, "Ember Discipline", "Burn tick damage uses the standard per-stack formula; Burn received is reduced by 15%."),
    OutfitItem("workshop_plated_coat", "Workshop-Plated Coat", "C", "Rare", 0.25, 0.08, "Layered Plates", "Shield gained is increased by 20%."),
    OutfitItem("full_stop_tactical_coat", "Full-Stop Tactical Coat", "C", "Very Rare", 0.22, 0.20, "Prepared Position", "The first two hits received each battle are reduced by 12%."),
    OutfitItem("gaze_tactical_suit", "Gaze Tactical Suit", "C", "Very Rare", 0.20, 0.20, "Read the Motion", "After losing a clash, gain +1 clash power next clash."),
    OutfitItem("sayo_kurokumo_robe", "Sayo's Kurokumo Robe", "C", "Very Rare", 0.22, 0.24, "Dark-Cloud Flow", "Slash and Bleed pages gain 5% dodge; Bleed inflicted is increased by 1 while above 50% HP."),
    OutfitItem("hanafuda_gambler_suit", "Hanafuda's Gambler Suit", "C", "Legendary", 0.24, 0.28, "Best Choice / Margin", "Best Choice: each discard stores +6% damage and gives +1 clash this same action per discarded page (max +2). Margin: if the hand empties, queue a fresh hand after the clash and restore 2 Light."),
    OutfitItem("salvador_veteran_coat", "Salvador's Dawn Office Coat", "C", "Legendary", 0.30, 0.16, "Veteran of the Dawn", "Burn pages keep normal per-stack tick damage. Against burning targets, gain +1 clash power; Salvador still increases Burn mainly by adding stacks."),
    OutfitItem("jikan_chain_coat", "Jikan's Rusted Chain Coat", "C", "Legendary", 0.26, 0.18, "Pain Is Momentum", "Self-inflicted Bleed damage is reduced by 35%. While bleeding, gain +1 clash power and 10% Bleed-page damage."),
    OutfitItem("liu_combat_uniform", "Liu Combat Uniform", "B", "Rare", 0.30, 0.18, "Fireproof Weave", "Burn damage received is reduced by 30%; Burn-tagged pages deal 15% more direct page damage. Stored Burn ticks keep the global per-stack formula."),
    OutfitItem("shi_section_coat", "Shi Section Coat", "B", "Very Rare", 0.22, 0.30, "Desperate Focus", "Gain 25% battle-only max HP that cannot be healed. Below 50% HP, gain another 7% dodge.", 0.25, False),
    OutfitItem("w_corp_insulated_suit", "W Corp Insulated Suit", "B", "Very Rare", 0.28, 0.22, "Dimensional Buffer", "The first successful hit received each battle is reduced by 25%."),
    OutfitItem("bamboo_kim_robe", "Bamboo-Hatted Kim's Robe", "B", "Legendary", 0.30, 0.30, "Unrelenting / Swordplay", "Slash pages gain +2 clash power. Once per battle, a lethal direct hit leaves the wearer at 1 HP."),
    OutfitItem("philip_ego_garb", "Philip's Unstable E.G.O Garb", "B", "Legendary", 0.32, 0.24, "Feather Shield / Searing Sword", "Take 25% less Burn damage. When directly hit, inflict 1 Burn on the attacker; Burn pages inflict 1 extra Burn."),
    OutfitItem("mei_liu_uniform", "Mei's Liu Section 2 Uniform", "B", "Legendary", 0.34, 0.24, "Remain Vigilant in Peace", "Start with 1 Protection. Burn tick damage uses the standard per-stack formula; at full Light gain +1 clash power."),
    OutfitItem("lowell_liu_coat", "Lowell's Liu Section 2 Coat", "B", "Legendary", 0.36, 0.22, "Firm as a Great Mountain", "Start with 2 Protection. Every fourth clash grants 1 Protection and makes the next Burn page inflict 2 extra Burn."),
    OutfitItem("dong_hwan_coat", "Dong-hwan's Grade 1 Coat", "B", "Legendary", 0.24, 0.38, "Rupture Footwork", "Dedicated evade/Bleed style. Gain +8% Dodge against bleeding targets. Successful Dodges inflict 2 Bleed, store Pursuit, and every second successful Dodge restores 1 Light."),
    OutfitItem("boris_capo_coat", "Boris's Capo Coat", "B", "Legendary", 0.42, 0.17, "Grit / Respiration", "Reduce direct damage by 10%. If Light reaches 0, restore 2 Light at the next clash."),
    OutfitItem("kalo_sottocapo_coat", "Kalo's Sottocapo Coat", "B", "Legendary", 0.37, 0.28, "Stay Calm / Ammunition Command", "Reload effects restore one extra ranged page. Every second ranged hit inflicts 2 Bleed; Kalo's Summary Judgment restores 2 Light after firing and his Focus Fire still restores 1."),
    OutfitItem("luvrias_strongest_mage", "The Strongest Mage", "S", "Mythic", 0.38, 0.22, "Absolute Status Nullification", "The outfit grants immunity to Burn, Bleed, Fragile and Fairy. Attempted negative statuses become Concepts with a modest Guard Shield. The staff upgrades the conversion economy; outfit-only builds do not receive Arcane Reservoir Light refunds."),
    # A-rank build-defining outfits.
    OutfitItem("index_proselyte_mantle", "Index Proselyte Mantle", "A", "Rare", 0.30, 0.24, "Prescript Rhythm", "If the five-card deck is Singleton, gain +1 clash power every third clash and draw 1 extra page at battle start."),
    OutfitItem("liu_section1_uniform", "Liu Section 1 Uniform", "A", "Rare", 0.32, 0.24, "Combustion Drill", "Burn tick damage uses the standard per-stack formula; using a 4+ Light Burn page grants 1 Protection."),
    OutfitItem("mirae_insurer_suit", "Mirae Insurer Suit", "A", "Very Rare", 0.30, 0.28, "Insurance Benefits", "After losing a clash, restore 1 Light. Discarding a page grants 5% Block next clash."),
    OutfitItem("udjat_desert_mantle", "Udjat Desert Mantle", "A", "Very Rare", 0.38, 0.24, "Hawk's Eye / Haboob", "Protection stacks reduce 13% damage each. On clash loss, gain 1 Protection for the next hit."),
    OutfitItem("chun_liu_uniform", "Chun's Liu Section 1 Uniform", "A", "Very Rare", 0.33, 0.28, "Intensifying Flame", "Burn pages keep normal per-stack tick damage. At 6+ Burn on the enemy, gain +1 clash power; Chun retains stack/direct-damage synergy."),
    OutfitItem("miris_liu_uniform", "Miris' Liu Section 1 Uniform", "A", "Legendary", 0.36, 0.28, "Fervent Command", "Burn pages keep normal per-stack tick damage. Clash wins with Burn pages add 1 extra Burn and restore 1 Light every second win; against 6+ Burn, gain +1 clash."),
    OutfitItem("bayard_office_coat", "Bayard's Office Coat", "A", "Legendary", 0.34, 0.26, "Readied Position", "While suffering Fragile, gain +2 clash power and +20% damage. Clash wins remove 1 self Fragile and grant 1 Protection."),
    OutfitItem("allen_night_awl_coat", "Allen's Night Awl Coat", "A", "Legendary", 0.28, 0.36, "Mercy / Stiletto", "Against Fragile targets, gain +2 clash power and 12% damage. Successful dodges inflict 1 Fragile and prime +12% next-hit damage."),
    OutfitItem("hubert_proxy_coat", "Hubert's Proxy Coat", "A", "Legendary", 0.37, 0.24, "Locked Potential", "After using six unique pages in a Singleton deck, enter Blade Unlocked and gain permanent +1 clash power. This unlocks Decapitation."),
    OutfitItem("esther_proxy_coat", "Esther's Proxy Coat", "A", "Legendary", 0.35, 0.30, "Locked Potential / Raging Torrent", "After six unique pages in a Singleton deck, enter Blade Unlocked (+1 clash). Every fourth unique page used draws 1 page; Castigation becomes available after unlocking."),
    OutfitItem("irina_executive_suit", "Irina's Mirae Executive Suit", "A", "Legendary", 0.32, 0.30, "Policy Form / Insurance Benefits", "Losing a clash restores 1 Light. Every third discard removes 1 Burn or Bleed from self and draws 1 page."),
    OutfitItem("wokou_sonae_admiral", "Wokou Sonae Admiral's Outfit", "S", "Mythic", 0.40, 0.34, "Abyssal Vanguard", "A sustained ranged/discard stance instead of a glass cannon. Winning a clash grants +25% damage to that hit, +1 clash next clash, and ranged wins create a 3% Guard Shield. Losing only causes 2 self-Burn; every second loss restores 1 Light. Burn decays twice as fast. With The Mikazuki, each discarded page also stores +3% Block next clash."),
    OutfitItem("ammy_sheut_attire", "Sheut Founder's Attire", "S", "Mythic", 0.42, 0.22, "Improvement / Sheut Spirit", "Ammy identity is immune to Ranged-page damage and on-hit payloads through ultrasonic ears, even in mixed gear. Udjat and Seven pages are rebuilt at S-rank power. Losing a clash grants 1 𓂀 Sheut Spirit (max 5); each stack adds 4% Block and 5% reduction against true/shield-bypassing damage. Analysis Counterattack forges 1 Mang ring per use, max 3."),
    OutfitItem(AGNA_OUTFIT_ID, "The Norweigian Etiquette", "S", "Mythic", 0.42, 0.02, "Norwegian Etiquette", "Extremely Block-heavy armour with almost no Evade. The outfit alone does not grant Hexagrams, improved Hana pages, Thorns or Hollow Point; those mechanics require Omnimorph Hexagrams as the equipped weapon."),
    OutfitItem(ZENA_OUTFIT_ID, "Zena's Arbiter Attire", "S", "Mythic", 0.42, 0.24, "The Head's Authority", "Raid-exclusive. The first negative status each battle is erased. While the enemy has Fairy, gain +1 clash and 10% damage. The outfit is control-oriented rather than raw damage armour."),
    OutfitItem(BARAL_OUTFIT_ID, "Baral's Execution Suit", "S", "Mythic", 0.41, 0.26, "Claw Reinforcement", "Raid-exclusive. Direct hits are reduced by 8%. Serum K healing is 25% stronger; using any Serum restores 1 Light once per action. The suit rewards rotating serums instead of repeatedly fishing Serum W."),
    OutfitItem(RITA_OUTFIT_ID, "Rita's Silver Chain E.G.O", "S", "Mythic", 0.40, 0.20, "Silver Chain Body", "Raid-exclusive. Bleed damage is reduced and self-Bleed becomes offensive momentum; the full Rita set reaches 75% Bleed resistance and 1.5% max-HP passive recovery each completed action."),
    OutfitItem(GRANHIER_OUTFIT_ID, "Granhier's Azure Dragon Form", "S", "Mythic", 0.39, 0.18, "Dragon Beyond Flame", "Raid-exclusive. Strong Burn resistance and dragon pressure; with Granhier's Claw, Burn becomes harmless non-decaying fuel and can be crystallised into Azure Flame."),
    OutfitItem("hana_officer_uniform", "Hana Officer Uniform", "A", "Rare", 0.34, 0.22, "Rank Authority", "Gain 5% damage and block against lower-rank opponents."),
    OutfitItem("k_corp_regenerator_coat", "K Corp Regenerator Coat", "A", "Very Rare", 0.30, 0.20, "Ampule Feed", "All healing received is increased by 30%."),
    OutfitItem("yujin_exhausted_coat", "Yujin's Exhausted Coat", "B", "Legendary", 0.26, 0.34, "Kizuna / Overbreathing", "Gain 50% battle-only max HP that cannot be healed. Below 50% HP, gain +2 clash, +20% damage and +8% dodge. After using a 4+ Light page, refund 2 Light.", 0.50, False),
    OutfitItem("red_mist_coat", "Red Mist's Coat", "S", "Mythic", 0.42, 0.30, "The Strongest / Retaliate", "The Red Mist gains +2 clash and +15% damage below 50% HP. After Manifest E.G.O, gain another +2 clash, +20% damage, and 10% healing effectiveness."),
    OutfitItem("arbiter_attire", "Arbiter Attire", "S", "Mythic", 0.42, 0.28, "Incomplete Arbiter", "Locks Binah to her five Degraded pages. The first negative status is ignored; Fairy and control pages gain enhanced S-rank pressure."),
    OutfitItem("blue_reverb_attire", "Blue Reverberation's Attire", "S", "Legendary", 0.36, 0.36, "Blue Reverberation", "Blue Reverberation identity is immune to Ranged-page damage and on-hit payloads, even in mixed gear. Each consecutively different page builds 1 Vibration (max 6); every third different page also restores 1 Light."),
    OutfitItem("purple_tear_coat", "Purple Tear's Coat", "S", "Mythic", 0.42, 0.42, "Stance Switching", "Offensive stance gains +2 clash/+15% damage; Defensive stance gains +12% Block/+10% Dodge. Stance swaps every four clashes and the Odachi restores Light on each swap."),
    OutfitItem("xiao_iron_lotus_ego", "Xiao's Iron Lotus E.G.O", "S", "Mythic", 0.40, 0.30, "Fervor / Pu Lao", "After E.G.O manifests, Burn pages inflict +2 Burn, gain +15% damage against burning targets, and every third Burn-page win restores 1 Light."),
    OutfitItem("yan_distorted_attire", "Distorted Yan's Attire", "S", "Legendary", 0.40, 0.30, "Prescript's Will", "Whenever the opponent repeats a page, gain +1 clash next clash; every second repeat restores 1 Light and every third stores +12% next-hit damage."),
    OutfitItem("olivier_hana_suit", "Olivier's Hana Suit", "S", "Legendary", 0.42, 0.30, "Four Trigrams", "Cycles a Trigram each clash. Formation pages gain stronger Trigram effects; Geon/Gon/Gam/Ri each support a different combat plan."),
    OutfitItem("harold_hana_suit", "Harold's Hana Suit", "S", "Very Rare", 0.40, 0.28, "Four Trigrams", "Cycles a Trigram each clash and strengthens Hana pages matching the current formation."),
    OutfitItem("hana_section3_suit", "Hana Section 3 Suit", "S", "Rare", 0.37, 0.26, "Four Trigrams", "Cycles Geon, Gon, Gam and Ri passively during battle."),
    OutfitItem("elena_bloodred_dress", "Elena's Blood-red Night Attire", "S", "Legendary", 0.34, 0.34, "Bloodfiend Regeneration", "Successful damaging hits heal 2% max HP; healing pages are 20% stronger. At 8+ enemy Bleed gain +2 clash."),
    OutfitItem("tanya_lheure_du_loup", "Tanya's L'heure du Loup Attire", "S", "Legendary", 0.40, 0.30, "Guts / Overspeed", "Below 50% HP gain +2 clash, +20% damage and +8% Dodge. Losing a clash grants +1 clash next clash rather than a defensive collapse."),
    OutfitItem("black_silence_suit", "Black Silence Suit", "S", "Mythic", 0.34, 0.38, "Perception Blocking Mask", "Different-page chains gain tempo; every fourth consecutive different page restores 1 Light and stores +25% damage. Furioso gains an additional 10% damage with the full set."),
)


OUTFITS = OUTFITS + (
    OutfitItem("w_cleanup_suit", "W Corp Cleanup Suit", "B", "Rare", 0.26, 0.16, "WARP Stabilizer", "Charge capacity 10. At 6+ Charge gain +4% Block and +4% Dodge."),
    OutfitItem("rose_warp_suit", "Rosa's W Corp Suit", "B", "Legendary", 0.30, 0.19, "Refraction Harness", "At 8+ Charge gain +5% Dodge and reduce direct damage by 4%."),
    OutfitItem("sen_warp_suit", "Sen's W Corp Suit", "B", "Very Rare", 0.29, 0.16, "Section Stabilizer", "At 8+ Charge gain +5% Block."),
    OutfitItem("lesti_warp_suit", "Lesti's W Corp Suit", "B", "Very Rare", 0.25, 0.20, "Quick Refraction", "Successful Dodge gains 1 Charge, once per action."),
    OutfitItem("nemo_cane_suit", "Nemo's Cane Office Suit", "A", "Legendary", 0.38, 0.10, "Emergency Resuscitation Protocol", "At lethal damage, once per battle spend all Charge; each Charge restores 1.5% max HP, minimum 8%. At 6+ Charge gain +5% Block."),
    OutfitItem("martina_cane_suit", "Martina's Cane Office Suit", "A", "Legendary", 0.34, 0.14, "Charged Shield", "If Charge was gained this action, store +5% Block for the next clash. At 6+ Charge gain +4% direct-damage reduction."),
    OutfitItem("bada_cane_suit", "Bada's Cane Office Suit", "A", "Legendary", 0.36, 0.10, "Force Field", "Spending Charge grants a 2% Guard Shield per Charge spent, up to 12% per action."),
    OutfitItem("myo_rabbit_suit", "Myo's Rabbit Team Suit", "S", "Legendary", 0.34, 0.20, "Rabbit Procedure", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +5% Dodge and +5% critical chance."),
    OutfitItem("maxim_rhino_suit", "Maxim's Rhino Team Suit", "S", "Legendary", 0.44, 0.02, "Rhino Procedure", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +8% Block and 5% direct-damage reduction."),
    OutfitItem("rudolph_reindeer_suit", "Rudolph's Reindeer Team Suit", "S", "Legendary", 0.38, 0.12, "Reindeer Procedure", "Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge gain +1 clash after losing a clash and +5% damage."),
    OutfitItem(NIKOLAI_OUTFIT_ID, "Nikolai's Commander Suit", "S", "Mythic", 0.40, 0.14, "The Commander", "Rollable Mythic. Triple-R Charge capacity 30. At 30 Charge, offensive pages gain an additional +1 clash/+10% direct page damage. At 11+ Charge, Nikolai gains +1 clash/+8% damage; in raids every living ally gains +5% next-hit damage each third round while she remains charged. Finishing Touch requires 3 landed attacks on one target."),
)

OUTFITS = OUTFITS + (
    OutfitItem("finn_yun_office_uniform", "Finn's Yun Office Uniform", "E", "Common", 0.14, 0.10, "First Assignment", "The first direct hit received each battle is reduced by 8%."),
    OutfitItem(ELLA_OUTFIT_ID, "Ella's Armour", "S", "Legendary", 0.42, 0.18, "Defensive Opening", "Actions one through six gain +12 Block points and deal 20% less outgoing damage."),
    OutfitItem(JACK_OUTFIT_ID, "Jack's Armour", "A", "Legendary", 0.36, 0.24, "Prepared Arsenal", "Starts each battle with four ammunition and preserves anchored Fragile."),
    OutfitItem(ATARAXIA_OUTFIT_ID, "Ataraxia's Robes", "A", "Legendary", 0.32, 0.32, "Shared Feast", "Once per owner action, healing also restores the lowest-HP living ally for 25% and grants that ally +10% next-hit damage."),
    OutfitItem(FALKA_OUTFIT_ID, "Falka's Mad Scientist Robes", "A", "Legendary", 0.30, 0.25, "Volatile Bounds", "Natural minimum -3 and maximum +4. Natural dice above 12 grant +3% damage per point, capped at +36%."),
    OutfitItem(GUNHA_OUTFIT_ID, "Gunha's Lab Coat", "A", "Legendary", 0.34, 0.28, "Sane Scientist", "Natural minimum +2 and maximum -1. Natural maxima grant Eureka; at five, the die range becomes maximum-2 through maximum."),
)


OUTFITS = OUTFITS + (
    OutfitItem(KAYSEY_OUTFIT_ID, "Perfect Body", "S", "Mythic", 0.40, 0.40, "Impossible Crescendo", "With White Towel, half of total Evade becomes True Evade that remains valid against anti-Dodge pages. Desperate form adds +20 percentage points True Evade; Solve Minor Crisis — Desperate can temporarily push it higher, still capped at 70%."),
    OutfitItem(KAYSEY_DISTORTED_OUTFIT_ID, "Distorted Kaysey Shell", "S", "Mythic", 0.44, 0.18, "Memory Husk", "Encounter-only distortion shell built for a long group fight."),
    OutfitItem(REXINIU_OUTFIT_ID, "Rèxīniú North Capo 3rd Division Coat", "S", "Mythic", 0.42, 0.00, "Rhino Doctrine — Shin / Mang", "0% ordinary Evade and 50% Burn resistance. When Devastation Gunblade awakens Shin/Mang, the coat amplifies Shin to +8% Block / 8% direct-damage reduction and Mang to +8% critical chance / +15% ranged damage. Without the coat, the awakened weapon still grants smaller Shin/Mang bonuses."),
)


OUTFITS = OUTFITS + (
    OutfitItem(AMAMIYA_DEV_OUTFIT_ID, "Tenkohime Shrine Attire [DEV]", "S", "Mythic", 0.20, 0.10, "Fox Training Shell", "Developer-only cute fox shrine attire for the Amanmiya training dummy. It has no hidden player reward and cannot appear in gear rolls."),
)


OUTFITS_BY_ID = {item.outfit_id: item for item in OUTFITS}

RAID_ONLY_OUTFIT_IDS = frozenset({
    RED_MIST_OUTFIT_ID, BLACK_SILENCE_OUTFIT_ID, "purple_tear_coat", "arbiter_attire",
    "xiao_iron_lotus_ego", ZENA_OUTFIT_ID, BARAL_OUTFIT_ID, RITA_OUTFIT_ID, GRANHIER_OUTFIT_ID, KAYSEY_OUTFIT_ID, KAYSEY_DISTORTED_OUTFIT_ID,
})
DEV_ONLY_OUTFIT_IDS = frozenset({AMAMIYA_DEV_OUTFIT_ID})
NON_ROLLABLE_OUTFIT_IDS = RAID_ONLY_OUTFIT_IDS | DEV_ONLY_OUTFIT_IDS
