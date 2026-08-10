CURFEW BOT V20.1 — BALANCE / PVE / IDENTITY HOTFIX
====================================================

This package is based on V20.0.2 Thumb Signature Hotfix and keeps the existing database schema/data compatible.

DEPLOYMENT
----------
1. Replace the existing curfew_bot.py with this package's curfew_bot.py.
2. MERGE the included card_art folder into your existing card_art folder. Do not delete your existing art folder; this package only adds the two Amanmiya training-dummy images.
3. Keep the existing player_stats.sqlite3 and all your current raid/card assets.
4. Restart the bot.

MAJOR BALANCE CHANGES
---------------------
• Blue Reverberation and Ammy identities are intrinsically immune to Ranged-page damage and Ranged on-hit payloads, including mixed-gear builds. The immunity also applies in raids.
• Blue Reverberation builds Vibration more reliably: consecutive different pages build it, Preludio/Trails add extra stacks, and Trails can add another stack on Dodge.
• Legendary/Mythic weapon signatures now receive real cooldowns automatically (Legendary baseline 3 completed actions, Mythic baseline 4), with explicit per-page overrides. Furioso, Hollow Point and Ammy's dual stance are no longer exempt from cooldown handling. Xi Niu/Rèxīniú Dragging Force is 4; Come, Let's Dance! is 3; Disposal is 5.
• Ordinary pages used by a Mythic identity get a narrow +1 clash edge. Signature/ultimate numbers stay individually tuned so a strong Legendary/mixed build can still clash Mythics out.
• Power Lock/Power Null pages now remove both sides' external clash Power and give the nullifying page +1 edge. Raid pair clashes use the same rule; hard-mode +3 Power is nullified, while the hard boss's safer die floor remains.

THUMB / AMMUNITION
------------------
• Come, Let's Dance! is a universal Thumb page rather than a Rèxīniú-only page. It banks up to 6 real rounds as doubled Dancing rounds and the next ammunition-spending page detonates the whole reserve on THAT page.
• Dancing Magazine: +1 clash per 3 banked rounds (max +8), +5% page damage per banked round (max +120%), with banked Fragile/Burn payload at 1.5x.
• Boris Discipline consumes the entire magazine and has exact ammo scaling: +1 clash per 2 rounds (max +6), +8% page damage per round (max +96%), then 3% target rank-reference HP per round (max 30%) plus ammunition status payload.
• Rapid Gashes is now a normal S-rank common-pool page with no Charge requirement. Clone prioritises it; extra copies grant +1 clash and +15% page damage each, up to 3 extra copies.

CHARGE / W CORP / CANE / R CORP
--------------------------------
• Rosa's WARP Blade display name is now Rosa's WARP Gloves (legacy internal ID retained for save compatibility).
• S-rank fighters using Rosa/Nemo/Martina/Bada Legendary Charge identities gain a 20-Charge mastery route. Their signatures reserve/require 20 and become much stronger anti-Evade finishers with explicit Block penetration.
• Rip Space: mastered +11 clash/+160% page damage, Heavy Roll, anti-Evade, 30-point Block penetration.
• Energy Beam: mastered +9 clash/+120% page damage, anti-Evade, 30-point Block penetration.
• Devastating Thrash: mastered +8 clash/+100% page damage, anti-Evade, 25-point Block penetration.
• Uncanny Strike: mastered +7 clash/+90% page damage, anti-Evade, 22-point Block penetration and 20-Charge impact scaling.
• All R Corp identity equipment now stores up to 30 Charge. At 30 Charge, R Corp weapons add +1 offensive clash and +10% direct page damage on top of their ordinary identity thresholds.

NIKOLAI / DISPOSAL
------------------
• Finishing Touch now marks a target only after Nikolai lands 3 attacks on that same target.
• The mark amplifies incoming direct page damage by 25% for the whole team, not only Nikolai.
• Disposal cooldown reduced to 5, ignores 35 percentage points of Block, deals x1.70 page damage at <=50% target HP, and adds 10% rank-reference true damage to Nikolai's marked target.

RITA
----
• Up... self-Bleed threshold/cost reduced to 18.
• Rush Forward threshold reduced to 24.
• Improved Rusted Chain self-Bleed generation increased: Want a Taste... +7, Head-to-Head +9, Now Die +13; improved Thumb pages add +4 self-Bleed.

FINN — GREY MEDIOCRACY
-----------------------
• If an S-rank player equips Finn's PvE deck, it ascends into the Legendary "Grey Mediocracy" identity.
• E/D pages in that deck are converted to S-rank combat versions with stronger clash/damage/defence.
• Light can overflow from the normal S-rank 10 up to 40. Grey gains +3 Light each scene and +2 every two clash wins.
• Crossing 10 stored Light awakens Shin (+1 clash). Reaching 15/22/30 Light forges up to 3 persistent Mang rings.
• Each Grey Mang ring gives +1 clash, +6% damage, +3% Block, +3% Dodge and +3% crit chance through the Grey engine.
• Preparation costs 30 stored Light and is heavily upgraded. You're Too Slow and Struggle have dedicated Grey versions.

AMMY
----
• Analysis Counterattack consumes 5 Analysis and forges one persistent Mang ring, up to 3.
• Each Ammy Mang ring grants +4% critical chance and +0.07 critical multiplier.
• Ammy's ultrasonic-ear Ranged immunity is intrinsic to the identity, not tied to keeping one specific gear slot.

PVE
---
• Added Thumb receptions: Kalo and Boris.
• Added Index receptions: Index Proselyte and Esther.
• Added training dummy: Amanmiya no Chihaya Tenkohime.
• Amanmiya uses Bite every scene. A secret internal event can replace Bite; it is intentionally not exposed in !cards/!pve text.
• Amanmiya's weapon/outfit are DEV-only, excluded from all normal and Unique Ticket gear rolls, and never awarded by the dummy.
• Full PvE rewards are paid only on the first victory. Repeat Arena XP is rank-scaled: S 500 / A 250 / B 100 / C 50 / D 25 / E 10. Repeat Pool tickets are reduced and repeat clears give no Unique Tickets.

HARD RAID BOSSES
----------------
• Hard bosses have 1.75x HP, +3 clash Power on raid rolls, and a minimum natural die of 7 on ordinary non-Heavy/non-Ultimate pages.
• Power Nullification can remove the +3 hard-mode Power, rewarding correctly built control/nullification decks rather than making hard bosses unconditional stat walls.

PASSIVE AUDIT FIXES
-------------------
• Hanafuda Best Choice now grants its +1 clash per discard (max +2) on the CURRENT action instead of accidentally queuing it for the wrong action.
• Lowell Never Retreat now actually tracks three consecutively different pages and stores Flame Momentum; the next Burn page consumes it for +25% page damage.
• Blue Scythe Resonance is implemented as written instead of being description-only.
• Liu Combat Uniform now really gives Burn-tagged pages +15% direct page damage while retaining 30% Burn damage reduction.
• Purple Tear Replica now has an exact, implemented passive: +5% direct page damage, +3 Block points and +3 Dodge points.
• Several vague gear/card descriptions were replaced with explicit percentages, thresholds and caps.

NOTES
-----
• Existing internal IDs are intentionally preserved where possible so old inventories do not break.
• The new Amanmiya images are supplied as card_art/amanmiya_bite.png and card_art/amanmiya_you_die.jpg.
