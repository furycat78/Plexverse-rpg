V20.0.2 — Thumb Signature Ammunition Hotfix

Changes
- Dragging Force now detonates the entire Come, Let's Dance! reserve when one exists.
- Discipline, Summary Judgment, and Dragging Force gain clash + damage from the ACTUAL number of rounds consumed, including every banked Dancing round.
- Discipline now consumes Boris's full magazine before the clash, including the Dance bank, so its ammunition can affect the attack rather than only exploding after the roll.
- Discipline releases Fragile/Burn bullet payload on hit; banked Dance rounds retain the 1.5x status payload multiplier.
- Summary Judgment's scaling uses actual fired rounds and supports oversized Dance-bank detonations.
- Dragging Force's scaling stacks with Rhino Mark / Enhanced Ballistic Round behavior.
- Impugnatio Ultima pierces 25 percentage points of enemy Evade.

Balance caps on ammo scaling prevent an infinitely stacked Dance bank from creating unbounded clash modifiers while keeping the BOOM payoff large.

No database migration. Replace the Python file on top of V20/V20.0.1 and retain the existing asset folder, .env, and player_stats.sqlite3.
