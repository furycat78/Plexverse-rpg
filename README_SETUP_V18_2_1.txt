V18.2.1 RUNTIME HOTFIX
======================

Fixes startup NameError introduced in V18.2:
  NameError: name 'GRANHIER_AZURE_FLAME_ID' is not defined

Cause:
CARD_COOLDOWN_OVERRIDES was evaluated before the Granhier card ID constants were defined.
Python evaluates dictionary keys immediately at module import time, so the bot crashed before Discord could start.

Fix:
The four Granhier identity constants are now defined before CARD_COOLDOWN_OVERRIDES.
No combat values, cooldown values, raid balance, database schema, presets, or media were changed.

INSTALL:
Replace curfew_bot.py with this version. Keep your existing .env and player_stats.sqlite3.
