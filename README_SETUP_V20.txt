CURFEW BOT V20 — CHARGE / PVE UPDATE
=====================================

INSTALL / UPDATE
----------------
1. Keep your existing .env and player_stats.sqlite3.
2. Replace the old curfew_bot.py and asset folders with this V20 bundle.
3. Install requirements if needed: pip install -r requirements.txt
4. Run the bot normally.

This bundle deliberately does NOT include .env, player_stats.sqlite3, or __pycache__.
The database migration is automatic. V20 creates the new pve_unlocks table if it does not exist.

V20 SUMMARY
-----------
CHARGE RESOURCE
- W Corp and Cane Office use a 10-Charge capacity.
- R Corp and Nikolai use a 20-Charge capacity.
- Charge generators, spenders, and signature reserves are recognized by the combat AI.
- The AI avoids wasting Charge on minor spenders when a high-impact signature is nearly ready.
- Special/signature pages have per-page cooldowns; Serum W keeps its long cooldown.

W CORP — B RANK
- Rose: B-rank Legendary identity. Rip Space is her signature.
- Sen/Lesti: B-rank W Corp identities.
- W Corp cards include Energy Cycle, Rewind, Leap, Dimensional Rift, Ripple, Overcharge, and Rip Space.

CANE OFFICE — A RANK LEGENDARY
- Nemo: Energy Beam signature.
- Martina: Uncanny Strike signature.
- Bada: Devastating Thrash signature.
- Shared pages include Energy Shield, Energy Conversion, Absorb Impact, A Golden Opportunity!, and Ready Up!.

R CORP
- Myo, Maxim, Rudolph: S-rank Legendary identities.
- Nikolai: S-rank Mythic and remains rollable.
- R Corp supports 20 Charge and uses Graze the Grass, Concentration, Quick Suppression, Clone, Rapid Gashes, Battle Command, Concentrated Fire, Pinpoint Shot, etc.
- Signatures: Feral Knives (Myo), Ground Crash (Maxim), Mind Crush (Rudolph), Disposal (Nikolai).

NIKOLAI
- Nikolai is NOT raid-only and is intentionally available from the normal Mythic roll pool.
- Disposal is reserved by AI at high Charge rather than wasting the resource on minor pages.
- Commander / Mark-inspired behavior is adapted to the bot's simplified combat and raid systems.

REXINIU / THUMB AMMO
- Come, Let's Dance! is now an ammunition bank/setup page.
- Banked rounds count as loaded ammunition to AI and all ammo-consuming pages.
- The next ammo attack consumes the bank, gains an attack amplifier, and banked Burn/Fragile rounds receive 1.5x status payload.
- Rhino Marks are stronger. The Ballistic Dragging Force hit is a major burst finisher.

KAYSEY
- Normal-form page rolls were reduced toward ordinary Mythic levels.
- Elegance generation was slightly slowed.
- Desperate-form behavior from V19.2 remains intact.

STATUS DECAY
- Burn, Bleed, and Fragile decay more slowly using division by 1.5 after their appropriate trigger/tick.
- Fairy decays by exactly 1 at end of turn/clash rather than disappearing too quickly.

CHARGE TRAITS
- WARP Battery Technician
- Cane Contract Engineer
- Triple-R Veteran
- R Corp Tactical Relay
These have actual Charge/resource/team mechanics, not description-only filler.

PVE SYSTEM
----------
Commands:
  !pve
  !pve fight <npc>
  !pve equip <npc>

Current progression NPCs:
  E — Finn
  D — Olga
  C — Sayo
  B — Rose
  A — Nemo
  S — Myo

Winning PvE grants XP + tickets and permanently unlocks that NPC's five-page deck in pve_unlocks.
!pve equip <npc> equips the unlocked five-card deck if your rank is high enough and your weapon does not force a locked deck.
Losing still gives a small XP floor so an attempt is not completely wasted.

SOURCE-GAME ADAPTATION
----------------------
The W Corp, Cane Office, R Corp, and Nikolai page behavior was checked against the Library of Ruina data represented by the Tiphereth Database, then translated into this bot's one-page-per-clash, Light, status, block/evade, ammo, and cooldown systems. Exact source dice are not copied blindly when they would break the bot's existing balance model.

DATA SAFETY
-----------
- Existing inventories, XP, ranks, decks, presets, raid records, and trades remain in your existing database.
- Do not overwrite your player_stats.sqlite3 with a blank file.
- Do not distribute your .env or Discord token.
