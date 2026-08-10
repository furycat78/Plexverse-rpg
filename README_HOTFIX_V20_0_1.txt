V20.0.1 — COME, LET'S DANCE! AMMO BANK HOTFIX

Base: V20 Charge + PvE Update
Scope: Rèxīniú / Dancing Magazine only.

FIXED BEHAVIOR
1. Come, Let's Dance! now CONSUMES up to 6 actual magazine rounds.
2. Every consumed round is stored as TWO Dancing rounds of the same ammunition type.
   Example: consume 3 Fragile + 3 Burn -> store 6 Fragile + 6 Burn (12 total).
3. The Dancing reserve STACKS across repeated uses of Come, Let's Dance!.
4. The reserve is counted as real available ammo by the AI and ranged-card legality logic.
5. The NEXT page that consumes ammunition detonates the ENTIRE stored Dancing reserve at once.
   It is NOT limited by that page's normal bullet cost.
6. The stored reserve satisfies the ranged page's printed ammunition cost first. Normal magazine
   rounds are only used if the stored reserve was too small.
7. Banked Fragile/Burn rounds retain the 1.5x status-payload amplification.
8. A large Dancing detonation also grants a capped clash/damage burst to make the setup feel like
   an actual payoff instead of only a status dump.
9. Rèxīniú AI now understands the loop: build magazine -> Dance -> preserve the bank -> Dance again
   toward roughly 24 stored rounds -> fire an ammo page and dump the whole reserve.

INSTALL
Replace your V20 curfew_bot.py with the curfew_bot.py in this folder.
Keep your existing .env and player_stats.sqlite3.

TESTS
- Python py_compile: PASS
- Full-bank detonation test: 12/12 banked rounds consumed by a 2-round ranged page: PASS
- Bank satisfies printed ammo cost without wasting ordinary magazine: PASS
- Mixed bank + magazine remainder payment: PASS
- 1.5x banked Fragile/Burn payload accounting: PASS
- x2 storage and stacking code assertions: PASS
