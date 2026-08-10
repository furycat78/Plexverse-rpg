CURFEW RPG BOT — V19.2 HOTFIX
================================
Base: V19.1 Kaysey / Thumb Hotfix

INSTALL
-------
1. Keep your existing .env and player_stats.sqlite3.
2. Replace the previous bot folder/files with this package.
3. Do NOT copy an old database over a newer live database.
4. Run requirements installation as before, then start curfew_bot.py.

MAJOR FIX — RAID BOSS ROLLS
----------------------------
Large 8–12 player raids could stack temporary/next-clash suppression on a boss between
player actions. A boss could enter its own scene carrying absurd values such as -30 or
-40 clash power. V19.2 changes raid control rules:

- Raid bosses cannot carry negative next_clash_bonus or temporary_clash_bonus.
- Raid bosses cannot be dice-locked by player crowd control.
- Positive boss self-buffs still function.
- next_clash_bonus is consumed after one raid roll just like normal combat.
- Boss clash suppression is sanitized after EVERY player raid action, including a
  player action that loses the guard check but applied an on-use debuff.

This prevents party size itself from deleting boss rolls. Burn/Bleed/Fragile/Fairy and
normal damage/status strategies still work; this protection is specifically against
permanent crowd-stacked roll deletion.

KAYSEY PLAYER IDENTITY
----------------------
- Desperation now consumes exactly 5 per completed Desperate action.
- Player sequence is deterministic:
    30 Take Oath — Desperate
    25 Solve Minor Crisis — Desperate
    20 Captured Moment — Desperate
    15 Mook Workshop — Desperate
    10 Cut Off — Desperate
     5 Godflame
     0 Day X — Desperate
  Then Envy is forced as the finale. Only after Envy resolves does Kaysey return normal.
- Envy is no longer a starting Desperate page.
- Desperate form grants +20 percentage points of True Evade.
- Perfect Body / page Evade values were trimmed slightly so the build remains evasive
  without one page doing all of the work. True Evade remains capped at 70%.
- Captured Moment — Desperate and Mook Workshop — Desperate are guaranteed spots in
  the player sequence and receive strong under-use priority on raid/support AI.
- Mook Workshop repeat hits happen inside the SAME action and consume no additional
  Desperation.
- Kaysey is now explicitly a Bleed + Fragile pressure identity. Normal and Desperate
  core attacks apply meaningful combinations of both statuses.
- Kaysey's Light economy/forced Maestro behavior from V19.1 remains intact.

STATUS AUDIT
------------
Core offensive statuses were traced through application and resolution:
- Burn: applies, bypasses ordinary armour/Shield when ticking, then halves.
- Bleed: applies, bypasses ordinary armour/Shield when ticking, then halves.
- Fragile: +10% damage taken per stack, then halves after a damaging hit.
- Fairy: FIXED generic application. Some pages called apply_status(..., "fairy"), but
  apply_status previously only handled Burn/Bleed/Fragile, causing those Fairy calls to
  silently do nothing. Generic Fairy now routes through apply_fairy_status().

MYTHIC RAID BALANCE
-------------------
- Purple Tear receives a modest restoration buff:
    Odachi 1.49x damage / +8 weapon clash.
    Mirage Storm +20 clash / 2.95x damage.
- Baral / Claw card clash modifiers were deliberately reduced while preserving Heavy
  Roll floors, status pressure and damage identity:
    Consume +9
    Trail +8
    Serum K +9
    Serum R +10
    Serum W +11
    Trisereum Cocktail +9
- Serum W now has a 5-action cooldown to stop constant signature spam.
- Baral's suit now has real mechanics: 8% direct-hit reduction, +25% Serum K healing,
  and 1 Light restored when a Serum is used.
- Zena's outfit now actually erases the first negative status each battle and gains
  +1 clash / +10% damage against targets carrying Fairy.
- Claw Execution Blade's S-rank Legendary passive was rewritten and implemented:
  below 35% target HP +1 clash/+15% damage; below 20% the damage bonus becomes +30%.
- Yujin's Legendary weapon no longer only says "adds Boundary": 4+ Light pages gain
  +1 clash and +10% direct page damage, alongside Boundary of Death access.

RÈXĪNIÚ PASSIVE REWORK
----------------------
Devastation Gunblade now owns the Rhino awakening instead of relying on vague flavour:
- Starts with 2 Rhino Marks.
- Dragging Force spends one Rhino Mark.
- Spending the second Mark loads the Ballistic Round AND awakens Shin + Mang.
- Shin/Mang remain active for the battle.
- Without the coat: Shin gives +4% Block/4% direct reduction; Mang gives +5% crit and
  +10% ranged damage.
- With Rèxīniú's North Capo coat: Shin is amplified to +8% Block/8% direct reduction;
  Mang to +8% crit/+15% ranged damage.
- The coat retains 0 ordinary Evade and 50% Burn resistance.

PASSIVE AUDIT
-------------
Every Legendary/Mythic weapon and outfit in the current registry has a non-empty named
passive and description. The audit specifically corrected passives that had devolved
into one-line "locks deck" / "50% resistance" filler without corresponding identity
mechanics where practical. Encounter-only distortion shell/core items remain explicitly
marked as encounter-only and are not normal roll-pool equipment.

DATABASE / SAVE COMPATIBILITY
-----------------------------
No destructive database migration is required. Existing inventory, XP, presets, trades,
raid data and equipped items remain compatible.

SECURITY
--------
This package intentionally contains no .env and no player_stats.sqlite3.
