CURFEW / FIXER COMBAT BOT V17
=============================

V17 is a balance + raid-economy patch on top of the V16 raid framework.
It does NOT reset player data.

INSTALL / UPDATE
----------------
1. Stop the bot with Ctrl+C.
2. Back up and KEEP your existing:
     .env
     player_stats.sqlite3
3. Replace curfew_bot.py and merge/replace the supplied card_art + raid_art folders.
4. Keep your existing database. Do not copy an old database over it.
5. Run:
     py -m pip install -r requirements.txt
     py curfew_bot.py

IMPORTANT: this package deliberately contains no .env and no player_stats.sqlite3.

V17 BALANCE CHANGES
-------------------

1. AGNA — TRUE ARMOUR REWORK
Agna is still a Mythic S-rank defensive identity, but her V16 defence no longer stacks
into practical invulnerability.

Current full-set baseline:
  Omnimorph Hexagrams: 1.42 damage modifier, +4 weapon clash.
  Norweigian Etiquette: +42% Block, +2% Evade.
  Weapon Light bonus: +3 max Light, +2 starting Light, no extra regeneration.

Hana-page improvement:
  +2 page clash
  +18% page damage
  +12 percentage points Block
  Evade is heavily suppressed: only 25% of the page's original Evade, hard-capped at 8%.

Hexagrams:
  - 0 to 30 stacks.
  - Normal committed pages generate 1 Hexagram.
  - Winning with an Agna-improved Hana page grants 1 additional Hexagram.
  - Every two Hexagrams convert 1% of Agna's ordinary defence into True Armour.
  - True Armour therefore caps at 15% at 30 Hexagrams.
  - This is a CONVERSION, not an additional direct-damage layer. The matching amount is
    removed from ordinary pierceable Block before direct damage is resolved.
  - True Armour also works against Burn, Bleed, Fairy and other shield-bypassing damage.
  - At 15+ Hexagrams, Agna still deals one-third of her attack's damage after losing a clash.
  - At 30, Hollow Point is generated and heavily prioritised, then resets Hexagrams.

Other Agna safeguards:
  - She cannot gain Guard Shield from pages, traits or equipment effects.
  - Protection is capped at 1 while the Agna identity is active.
  - Thorns are capped at 4.
  - Ri grants only a tiny Agna Evade increase rather than the full Hana Evade stance.
  - Hollow Point was reduced from its V16 launch version: +21 clash, 300% damage scaling,
    lower status payload and 3% max-HP bonus true damage.

2. PLAYER MYTHIC POWER BAND
Normal rollable Mythic gear is intentionally kept in one general band:
  Mikazuki: 1.40 / +6 clash
  Golden Lining (Ammy): 1.40 / +6 clash
  Luvria Staff: 1.43 / +6 clash
  Agna: 1.42 / +4 clash

Raid-exclusive identity equipment remains slightly stronger by design, generally starting
around 1.47 damage / +7 clash and rising to Head equipment at 1.52–1.54 / +9.

Luvria's excessive raw V16 base stats were also normalised while keeping her unique
status-nullification engine: Staff 1.43/+6, outfit 38% Block/22% Evade, and a smaller
Light bonus (+4 max, +3 start, no extra regen).

3. OLDER LEGENDARY BUFF PASS
Older Legendary identities received a modest pass so they matter next to newer content
without being raised to Raid-Mythic strength.

Notable page buffs include:
  Sakura, Crack of the Dawn, Forming Storm, Tieshankao, Disgorge Innards,
  Yield My Flesh, To Claim Their Bones, Blazing Strike, Discipline, Focus Fire,
  Stiletto, Ready Position, Flaming Dragon Fist, Decapitation, Castigation,
  Multi-party Compensation, and Boundary of Death.

Boris:
  - Discipline is now +12 clash / 210% damage / 34% Block and inflicts 3 Bleed.
  - Boris' weapon has stronger Block-page scaling.
  - His coat reduces direct incoming damage by 10%.
  - If he ends a clash at 0 Light, the coat restores 2 Light.

Kalo:
  - Focus Fire is now +11 clash / 235% damage before discard scaling.
  - Each discarded 0-cost page adds +2 clash and +18% damage.
  - The Kalo set refunds 1 Light when Focus Fire is used.
  - Focus Fire inflicts 3 Fragile.
  - Kalo ranged-page damage bonus is 25%, and the coat's ranged trigger cycles faster.

Several older Legendary weapons/outfits also received small base-stat bumps. Elena and
other already-modern identities were intentionally not included in this broad old-content pass.

4. !DECK READABILITY
Every page shown by !deck now includes:
  - Light cost
  - Rank
  - Clash modifier
  - Damage Scale percentage
  - Block percentage
  - Evade percentage
  - Passive/effect name
  - Full effect description

Agna's !deck preview displays the improved Hana version rather than the unmodified base page.
The Black Silence multi-embed batching fix from V16 remains intact.

5. BURN / BLEED AND RAID RESISTANCE
Burn and Bleed always calculate percentage damage from the fighter's MAXIMUM battle HP.
That now includes the raid boss's real raid HP rather than the ordinary S-rank HP reference.

Raid bosses compensate with explicit resistance:
  - Burn/Bleed damage received: 35% of normal percentage-DoT effectiveness.
  - Incoming Burn/Bleed/Fragile/Fairy stack applications are reduced to 50% (rounded up).

Example for 740,000-HP Binah:
  1 Burn stack = 740,000 x 0.4% x 35% = 1,036 damage per tick.
  1 Bleed stack = 740,000 x 0.3% x 35% = 777 damage when triggered.

6. RAID REWARD / XP MATRIX
FAILED RAID:
  Died:      4 Pool Tickets + 1 Unique Ticket + 2,500 Arena XP
  Survived:  8 Pool Tickets + 2 Unique Tickets + 5,000 Arena XP

WON RAID:
  Died:      half normal ticket reward + 5,000 Arena XP, no equipment loot
             (with the current 5-Unique base this is 2 Unique Tickets)
  Survived:  full 25–35 Pool + 5 Unique + 10,000 Arena XP + normal loot coinflips

Only surviving victors remain eligible for raid-exclusive weapon/outfit drops.

7. RAID ANNOUNCEMENTS
Automatic and admin-summoned raids now announce in channel:
  1535671714015609024

The announcement pings role:
  1535671073625079858

The bot uses an explicit role-only AllowedMentions configuration for this ping.

8. BINAH RAID BUFF
Binah's raid HP increased from 643,000 to 740,000 and her raid damage scale is 1.08.
Degraded Shockwave is now a scheduled Mass Attack. When it triggers, every living raider
clashes against Shockwave independently through the existing raid mass-attack system.

DATA / COMPATIBILITY
--------------------
Existing player ranks, HP, traits, inventories, decks, tickets, equipment and Arena XP remain
in player_stats.sqlite3. V17 does not require a reset.

Raid-exclusive equipment remains excluded from ordinary and Unique gear rolls.
