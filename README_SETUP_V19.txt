CURFEW BOT V19 — KAYSEY / THUMB AMMUNITION / HARD RAID / TRADING UPDATE
=======================================================================

INSTALL
-------
1. Keep your existing .env and player_stats.sqlite3.
2. Replace your current curfew_bot.py with the V19 curfew_bot.py.
3. Copy/replace the card_art and raid_art folders from this package.
4. Install requirements.txt if needed, then launch the bot normally.

This package intentionally DOES NOT contain .env or player_stats.sqlite3.
No destructive database reset is required. V19 reuses the existing schema and creates any missing supporting tables automatically.

DISTORTED KAYSEY RAID
---------------------
New raid key / admin aliases: kaysey, distorted kaysey, distortion kaysey.

The supplied HP wording contained both 1,250,000 and 750,000. V19 uses both:
• PHASE I — Distorted Kaysey shell: 1,250,000 HP.
• A lethal hit cannot kill the shell. It locks at 10 HP and stops the normal shell progression.
• The bot announces that Desperate Kaysey steps forward because the group is trying to undistort Kaysey.
• PHASE II — Distortion Core: 750,000 HP.
• Desperate Kaysey appears as an allied NPC support unit during the core fight. Her damage is not credited to players for contribution rewards.

Distorted Kaysey uses a memory-themed raid-only arsenal: Memory Locket, Memory of the Postpunk World, Static Recollection, False Refrain, Memory Feedback and the phase-II Memory Collapse Mass Attack.

The supplied Distorted Kaysey art is used as the raid intro. The supplied Desperate Kaysey art is used on the phase transition.

KAYSEY PLAYER IDENTITY
----------------------
Weapon: White Towel — S / Mythic
Outfit: Perfect Body — S / Mythic
This is a locked identity deck tied to White Towel.

Crescendo / Elegance:
• Successful normal-form hits build Elegance.
• Successful Evades build additional Elegance.
• Elegance caps at 30.
• At 30, Maestro becomes extremely high priority.
• Maestro consumes Elegance and enters Desperate form with 30 Desperation.
• Desperation decays by 6 per action, giving approximately five Desperate actions before the normal deck returns.

True Evade:
• With White Towel + Perfect Body, half of Kaysey's total Evade becomes True Evade.
• True Evade remains valid against no-Dodge / anti-Evade attacks.
• Example: an 80% ordinary Evade profile retains 40% True Evade against an anti-Dodge attack.
• Solve Minor Crisis — Desperate adds another 20 percentage points of True Evade and counterattacks after a successful dodge.
• The True Evade rule works in normal combat and raid boss attacks.

Normal locked pages:
Take Oath / Solve Minor Crisis / Captured Moment / Mook Workshop / Cut Off
Special normal pages: Day X and Maestro.

Desperate pages:
Take Oath — Desperate: large Bleed pressure.
Solve Minor Crisis — Desperate: pure Evade/no normal clash damage; True Evade bonus; hard counterattack on dodge.
Captured Moment — Desperate: still deals 50% attack output after losing a clash, including raid clashes.
Mook Workshop — Desperate: lower first-hit damage; 50% repeat chance, up to three total strikes; Fragile pressure.
Cut Off — Desperate: heavy Bleed/Fragile/control.
Envy: steals visible clash momentum and applies mixed status pressure.
Godflame: anti-Dodge; bypasses Shield; capped proportional true damage; Burn; puts the victim's personal weapon-signature page on two-action cooldown.
Day X — Desperate: mixed Burn/Bleed/Fragile/Fairy pressure.
I Will Succeed!: once per battle in lethal raid/deathmatch conditions, Desperate Kaysey refuses lethal damage, returns at 5% HP, and forces I Will Succeed! next action.

There was no separate Captured Moment — Desperate image supplied, so V19 intentionally reuses the normal Captured Moment art for that page.

GLOBAL THUMB / AMMUNITION REWORK
--------------------------------
All ranged pages now interact with ammunition. This includes non-Thumb ranged identities such as Atelier Logic and ALL HANDS ON DECK.

Two ammunition types exist:
• Fragile Rounds — apply Fragile when spent on a successful ranged hit.
• Burn Rounds — apply Burn when spent on a successful ranged hit.

Default ranged cost is 1 round unless explicitly overridden.
Current important costs:
• Le Regole — 2
• Shock Round — 2
• Focus Fire — 4
• ALL HANDS ON DECK — 6
• Atelier Logic — 1
• Dragging Force — 2
• Come, Let's Dance! — 6

If a ranged page fires dry it loses major clash/damage output. A partial magazine also incurs a smaller penalty.
Reload / Bayonet Combat now load ammunition in addition to cycling ranged pages.
Thumb AI strongly prefers reload/economy pages while low on ammunition, then spends its magazine on ranged finishers.

Focus Fire is no longer Kalo-exclusive and can be put into legal normal decks by other characters of sufficient rank.

New ammunition traits:
• Thumb Ammunition Clerk — extra starting/reload ammo.
• Capo Ammunition Doctrine — heavier reloads; spending 4+ rounds gives +1 clash and +12% direct damage.
• Thumb Bookkeeper now also converts discard flow into ammunition.

Boris:
Boris's Steel Knuckles can store ammunition. Discipline detonates every stored Fragile/Burn round at once for a large rank-scaled burst, then releases the ammunition's status payload.

RÈXĪNIÚ — NORTH CAPO 3RD DIVISION
---------------------------------
Rèxīniú is S rank / Mythic.
Weapon: Rèxīniú's Rhino Cannonblade
Outfit: Rèxīniú North Capo 3rd Division Coat
• Outfit has exactly 0% Evade.
• Receives 50% less Burn damage.
• Starts with 2 Rhino Marks and extra ammunition.

Pages:
Yeah, I Like Big Things — heavy reload/draw page; cycles ranged pages and loads Fragile/Burn rounds.
Dragging Force — ranged Burn attack. While Rhino Marks remain, each use consumes one for +3 clash/+20% damage. Reaching 0 Marks loads one Ballistic Round. A Ballistic Dragging Force gains +8 clash/+85% damage, Heavy Roll and anti-Dodge, then consumes the Ballistic Round.
Come, Let's Dance! — ranged six-round spender. Spent bullet status payload is multiplied to 1.5x and the number of spent rounds primes the next page with clash/damage.

Rèxīniú's AI deliberately prioritises consuming Rhino Marks quickly so the Ballistic Round comes online instead of sitting on Marks forever.

BURN / BLEED
------------
Burn and Bleed both use the same base formula:
0.75% of the target's normal RANK DURABILITY REFERENCE per stack.
They do not use inflated raid HP as their damage reference.
They bypass ordinary Block, outfit armour and Guard Shield. Explicit status resistance and Agna True Armour can still reduce them.

After a Burn or Bleed tick, the stored stack count is HALVED (rounded up) instead of simply dropping by one.
Examples: 20 -> 10, 5 -> 3.

Raid bosses:
• Receive only 40% of normal incoming status-stack application.
• Receive only 20% of normal Burn/Bleed tick damage.
This prevents large raid HP pools from making DoT mandatory or instantly lethal.
Player Rita still keeps her 75% Bleed resistance; raid Rita uses the common raid DoT coefficient.

HARD RAIDS
----------
Every naturally/admin-spawned raid has a 30% chance to become HARD.
Hard mode:
• Boss HP x1.75.
• Contribution-scaled XP/ticket rewards receive an additional +20% multiplier.
• On a successful clear, BOTH raid equipment drops are guaranteed to every participant for every boss in that raid, including fallen participants.

RAID CONTRIBUTION REWARDS
-------------------------
XP and Pool/Unique ticket rewards now scale with tracked player impact instead of every participant receiving exactly the same amount.
There is still a substantial floor:
• XP multiplier floor: 70% of the outcome baseline.
• Ticket multiplier floor: 80% of the outcome baseline.
High contributors can rise above baseline, but contribution scaling is capped so one DPS cannot consume the whole reward budget.
Survival/win/loss baselines from the previous raid reward model are still respected.

RITA RAID
---------
Rita's raid HP is doubled from 580,000 to 1,160,000.
Her separate player identity is not given additional raid-only damage scaling.

XIAO
----
Player Xiao is no longer deck-locked.
Her former base Liu/Xiao pages are promoted/tuned as selectable S-rank pages.
Manifest E.G.O keeps the player's saved custom deck and adds Xiao's E.G.O pages into circulation instead of replacing the saved deck.

AGNA
----
Each Hexagram now converts 1% of ordinary defence into unpierceable True Armour, up to 30% at 30 Hexagrams.
This remains conversion rather than a second fully independent ordinary Block layer.
Hollow Point is strengthened: 23 printed clash, 3.35 damage scale, 20% Block and heavier Burn/Bleed/Fragile/Fairy pressure. Its bonus true damage is 5% against normal targets but capped against raid bosses to prevent max-HP abuse.

RAID S-RANK REBALANCE
---------------------
A modest roll-focused nerf was applied to the raid identities that had drifted far above Rita's current band:
• Red Mist: Mimicry 1.49x / +7; Vertical 18 / 3.00x; Horizontal 20 / 3.15x.
• Purple Tear: Mirage Storm 18 / 2.80x.
• Baral: Consume/Trail/Serum R/Serum W/Trisereum rolls and multipliers reduced; Trisereum is now 21 / 2.90x.
The goal is normalization, not making them weaker than ordinary Mythics.

PLAYER TRADING
--------------
New commands:
• !trade give @user weapon <name>
• !trade give @user outfit <name>
• !trade give @user trait <name>
• !trade request @user <kind> <name>
• !trade swap @user <offer kind> <offer name> | <wanted kind> <wanted name>

Request/swap trades use Accept/Decline buttons and re-check ownership at acceptance time. Transfers are database-atomic. If a player trades away the last copy of an equipped item, the bot equips a safe fallback instead of leaving a broken loadout.

ART
---
All Kaysey/Rèxīniú art supplied with the update is included under card_art/ and raid_art/ with normalized filenames. No font or secret files are included.
