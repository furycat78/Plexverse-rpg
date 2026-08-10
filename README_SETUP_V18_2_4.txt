CURFEW BOT V18.2.4 — RAID SCALING / BURN / LEGENDARY HOTFIX
===============================================================

INSTALL
-------
1. Keep your existing .env and player_stats.sqlite3.
2. Replace the previous curfew_bot.py with this package's curfew_bot.py.
3. Keep the supplied card_art/, raid_art/, health/backstreets/Serum media beside it.
4. Install requirements if needed: pip install -r requirements.txt
5. Run the bot normally.

This package deliberately DOES NOT contain .env or player_stats.sqlite3.
No database reset is required for this hotfix.

CORE BALANCE CHANGES
--------------------

1) BURN = BLEED DAMAGE FORMULA
- Burn and Bleed now both deal 0.75% of the target's normal rank-scaled max-HP reference PER STACK.
- Inflated raid HP and reserve HP do not inflate the percentage reference.
- Burn/Bleed still bypass ordinary Block, outfit armour and Guard Shield.
- Explicit DoT resistance and Agna's True Armour remain valid counters.
- Burn no longer stores a source-intensity multiplier on the victim. A Liu Hothead + Miris weapon + Miris outfit cannot multiply all future Burn ticks.
- Burn specialists were NOT gutted: they keep extra stack application, direct Burn-page damage/clash bonuses, Light engines and other identity effects.
  Example: Miris' weapon still adds +2 Burn, his Burn pages retain direct damage bonuses, his outfit adds Burn on clash wins and restores Light every second Burn-page win.

At S rank (40,000 normal HP reference):
- 1 Burn/Bleed stack = 300 damage before resistance.
- 20 stacks = 6,000 damage before resistance.

2) LEGENDARY RANK MASTERY
Older Legendary builds now improve when piloted above the printed rank of their pages/equipment.
- Applicable C/B/A Legendary-supported pages gain, per rank step (maximum 3):
  +1 clash, +8% page damage, +2% Block if the page blocks, +1.5% Evade if it evades.
- Legendary weapons also gain modest rank mastery: approximately +1 clash per two rank steps and +4% weapon damage per step.
- Legendary outfits gain modest Block/Evade mastery with strict caps.
- S-rank pages and pages already using explicit S-rank damage are not double-scaled.
This is aimed at Boris/Kalo/older Legendary identities and similar builds that were falling behind at A/S rank.

3) DISTORTED YAN — SHADOW BUFF
- Distorted Yan's weapon is now 1.42 damage / +7 clash.
- Yan attire is now 40% Block / 30% Evade.
- Yan identity pages gain +1 clash from the weapon.
- Light/control pages gain +15% weapon damage.
- Repeated enemy pages still feed Prescript pressure; every third repeat now also stores +12% next-hit damage.

MYTHIC / RAID-LOOT NORMALIZATION
--------------------------------
Player-equipment power was pulled toward Rita's current raid-loot benchmark instead of letting Head/Dragon loot sit far above every other Mythic.

Rita benchmark weapon: 1.48 / +7.
- Zena: 1.48 / +7, outfit 42% Block / 24% Evade.
- Baral: 1.49 / +7, outfit 41% Block / 26% Evade.
- Granhier: 1.47 / +6, outfit 39% Block / 18% Evade.

ZENA / BARAL
- Reduced several extreme clash/damage values on their pages.
- Reduced Head raid outgoing scalar to keep multi-target actions survivable.
- Reduced their extra Light package from the previous oversized values.
- Baral's Consume raid healing was cut to 1.5% boss max HP per successful target instead of becoming absurd when one page threatens several raiders.

GRANHIER REWORK
- Dragon Claw, not the outfit alone, is what upgrades the weaker Liu pages.
- B-rank Liu improvement is now +3 clash / +30% damage with modest defence, rather than the old oversized increase.
- Azure Flame reservoir cap: 30.
- Burn/Azure passive power scaling is heavily capped: at most +2 passive clash and +20% passive damage from fuel.
- Drazk'hlor: reduced raw roll/damage, restores 2 Light, gives 5 self-Burn, and has much smaller fuel scaling.
- Azure Flame: reduced raw roll/damage and normal reservoir true damage to roughly 3–8% max HP.
- River-death punishment remains special: the FIRST successful enraged Azure Flame hit still burns 30% max HP once; later targets in that same multi-target action do not each take another 30% execution.
- Full Granhier set remains Burn-immune. Outfit without the Dragon Claw only halves incoming Burn instead of granting the full offensive engine.

RITA PLAYER REGEN ONLY
- Full player Rita set recovery: 2% -> 1.5% per completed action.
- Partial Rita identity recovery: 1% -> 0.75%.
- IMPORTANT: Rita's RAID remains 580,000 HP, 1% raid regeneration per round, and keeps its previous single-target/Up/Rush/And Over/friendly-fire encounter tuning.
- Rita raid also uses the legacy formation calculation so this hotfix does not secretly retune that fight through the new global formation system.
- Because global Burn changed from 1.00% to 0.75%, raid Rita receives a raid-only compatibility coefficient that preserves her previous effective Burn damage taken (the base formula changes, the encounter result does not).

RAID DIFFICULTY / PARTY SCALING
-------------------------------
Most non-Rita bosses now threaten 3 living raiders with a normal boss page instead of attacking only one person.
- The boss pays/uses the page once.
- Each threatened raider individually clashes against it.
- Mass Attacks still clash against every living raider.
- Roland phase III threatens up to 4 at once.
- Rita is explicitly excluded from this generic multi-target conversion.

Boss HP was raised for the current higher-level server population:
- Zena: 360,000
- Baral: 360,000
- Red Mist: 950,000
- Black Silence / Roland: 1,250,000
- Purple Tear: 850,000
- Binah: 980,000
- Xiao: 850,000
- Granhier: 800,000
- Rita: UNCHANGED at 580,000

Raid maximum duration is now 60 rounds.

FORMATION ATTRITION
-------------------
The generic raid formation buff now scales from the fraction of the original party that is still alive.
- Full party receives the full coordination bonus.
- Every death reduces the party-wide clash, damage and direct-hit reduction proportionally.
- Dead members do not keep formation bonuses.
- Existing raid-support traits (Raid Captain, Zwei Formation Caller, Emergency Quartermaster, Combat Relay, etc.) remain layered on top.
- Silver Chain/Rita raid deliberately keeps the previous formation formula for this hotfix.

BLACK SILENCE / ROLAND — FOUR TOP-LEVEL RAID PHASES
----------------------------------------------------
The player Black Silence equipment remains the normal nine-page Workshop arsenal. Only the RAID encounter receives these phases.

Phase I — Black Silence Arsenal
- Existing Workshop/Durandal rotation and Furioso identity.

Phase II — Suffocating Haze (75% HP)
- Smoke Byproduct / Gnaw / Shredding Flesh pool.
- Periodic Thorny Tentacle Mass Attack.
- Haze applies limited Fragile pressure to the party.

Phase III — Roland & Angelica (50% HP)
- Cooperation / Black Waltz / White Waltz / bond pages.
- Starts with 4 Soul Links; while links remain, Roland receives raid-damage reduction.
- Winning clashes severs links.
- Normal phase actions threaten up to four raiders.

Phase IV — Gone Angels (25% HP)
- 4 Memory Remnants protect Roland until the party wins enough clashes to break them.
- Cycles Scars / Blood / Gaze / Curiosity / Kiss-inspired memory states.
- Breaking all remnants primes Scream.
- Periodic Furioso becomes a Mass Attack.

Each phase change has a small heal rather than a full reset so burst damage cannot simply erase the intended encounter structure.

LUVRIA — STATUS IMMUNITY MOVED TO THE OUTFIT
---------------------------------------------
- The Strongest Mage outfit is now the item that grants Burn/Bleed/Fragile/Fairy nullification and converts statuses into Concepts/Shield.
- The staff ALONE no longer grants status immunity.
- Staff + outfit is the full engine: better conversion Shield, Light refunds, clash payoff and ambient Concept generation.
- Outfit-only status immunity still works, but conversion economy is intentionally much weaker, reducing mixed-gear cheese.
- Concept of Nullification remains the staff's signature payoff.

NOT CHANGED
-----------
- Rita raid HP/regeneration/phase thresholds/friendly-fire/Up-Rush-And Over tuning; its previous effective Burn intake is also preserved through a raid-only compatibility coefficient.
- Existing player database, inventories, presets, XP and tickets.
- V18.2.3 Index cycling/Unlock priority hotfix.
- V18.2.2 preset system and raid performance report.
