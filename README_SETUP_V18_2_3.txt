CURFEW BOT V18.2.3 — BLEED + INDEX PRIORITY HOTFIX

Changes
=======
1. Bleed damage reduced from 1.75% to 0.75% of the fighter's normal max-HP reference per stack.
   - Ordinary Block, outfit armour and Guard Shield still do not reduce Burn/Bleed.
   - Explicit status resistance and Agna True Armour still work.
   - Raid bosses still use the normal S-rank HP reference, not their giant raid HP pool.

2. Index / Proxy AI cycling was heavily improved.
   - Singleton Index builds strongly prefer pages they have not used yet.
   - Esther/Hubert Proxy builds near-force Unlock I -> Unlock II -> Unlock III when available.
   - Until Blade Unlocked, unused pages get major priority so six unique pages are reached quickly.
   - Multislash / Will of the Prescript get extra hand-cycling priority when appropriate.
   - After Blade Unlocked, the normal tactical AI and Proxy signature priorities resume.

No database migration is required. Keep your existing .env and player_stats.sqlite3.
