CURFEW / FIXER COMBAT BOT V15
==============================

WHAT V15 DOES
-------------
V15 keeps the V14 combat-zone / discard lifecycle cleanup and focuses on the locked
S-rank identity builds and signature pages.

Main changes:
- Black Silence now has the complete 9-page arsenal:
  Allas Workshop, Zelkova Workshop, Wheels Industry, Crystal Atelier, Atelier Logic,
  Ranga Workshop, Old Boys Workshop, Mook Workshop, Durandal.
- Furioso is generated only after all 9 arsenal pages have been used in the current
  cycle. Once affordable, it receives overwhelming automatic-selection priority.
- Added the supplied Mook Workshop art as card_art/mook_workshop.jpg.
- Locked Mythic identity weapons were brought onto a common top-tier power curve:
  Red Mist, Purple Tear, Binah, Xiao and Black Silence now receive stronger weapon
  stats and dedicated Light capacity/starting-Light/regeneration bonuses.
- Purple Tear is promoted to Mythic and receives a real Light engine: higher Light
  capacity/start/regeneration, +3 Light on stance swap, Strike Down Light recovery,
  Snake Prey Dodge recovery, Serpent Sword Technique recovery and stronger Laceration
  recovery. Mirage Storm is forced into the rebuilt stance hand and strongly selected.
- Signature/unique weapon pages receive decisive AI priority once they are in hand and
  affordable. Generated E.G.O / finisher pages receive even higher priority.
- Added a Heavy Roll class for huge single-roll pages. At S rank these pages roll the
  d20 from 15-20 before their printed clash modifier. Wheels Industry, Mook Workshop,
  Red Mist's Great Splits, Mirage Storm, Degraded Pillar, Raging Storm: Love and other
  intended giant-roll pages use it.
- Repaired missing special-page effects across Purple Tear and Xiao, plus strengthened
  Binah/Red Mist/Black Silence payoff logic.
- Red Mist Manifest E.G.O now puts Great Split: Horizontal directly into hand; Xiao's
  Manifest E.G.O puts Raging Storm: Love directly into hand.
- Red Mist's Great Split: Vertical and Purple Tear's Mirage Storm are made immediately
  available as their weapon signature slot instead of being left buried in the pile.

IMPORTANT UPDATE STEPS
----------------------
1. Stop the running bot with Ctrl+C.
2. Back up your current folder, especially:
   - .env
   - player_stats.sqlite3
   - curfew_bot.py
   - card_art/
3. Replace your old curfew_bot.py with the curfew_bot.py from this package.
4. Copy card_art/mook_workshop.jpg from this package into your EXISTING card_art folder.
   Do not delete the other card art.
5. KEEP your existing player_stats.sqlite3. V15 does not require a database reset.
6. KEEP your existing .env, but see the SECURITY NOTE below.
7. If needed:
      py -m pip install -r requirements.txt
8. Start:
      py curfew_bot.py

SECURITY NOTE
-------------
The .env file uploaded for this repair contained a live-looking Discord bot token in
plaintext. Treat that token as exposed: regenerate/rotate the bot token in the Discord
Developer Portal, then replace DISCORD_TOKEN in your local .env before running V15.
This update package intentionally contains NO .env and NO player database.

LOCKED BUILD LIGHT (S RANK)
---------------------------
Base S rank remains 10 max / 7 starting / +3 per clash.
Identity weapon bonuses are added on top:
- Red Mist:     +4 max, +2 starting, +1 regen
- Purple Tear:  +5 max, +3 starting, +1 regen
- Binah:        +4 max, +2 starting, +1 regen
- Xiao:         +5 max, +3 starting, +1 regen
- Black Silence:+5 max, +3 starting, +1 regen

This makes Purple Tear / Xiao / Black Silence 15 max, 10 starting and +4 per clash at
S rank, before page-specific Light recovery and clash-win Light.

BLACK SILENCE
-------------
Mook Workshop:
- 2 Light
- very high Slash clash value
- Heavy Roll
- restores 3 Light on use
- draws 1 page
- bonus true damage on hit

Wheels Industry is now an actual giant-roll finisher rather than a merely above-average
S page. Old Boys and Mook provide the Light/draw needed to complete the 9-page rotation.
Furioso is cheaper, much stronger, Heavy Roll, cannot be Dodged, pierces Block, applies
Bleed + Fragile, deals bonus true damage and resets the arsenal cycle after use.

PURPLE TEAR
-----------
- Odachi + Coat are Mythic-tier.
- +3 Light whenever the stance swaps every 4 actions.
- Mirage Storm is placed directly in the hand after a stance rebuild and receives very
  high selection priority when affordable.
- Strike Down restores Light on use.
- Snake Prey restores Light after a successful Dodge.
- Serpent Sword Technique restores Light + Protection on clash win and stores Dodge on
  clash loss.
- Parry draws on a successful Dodge.
- Serpentine Barrier actually grants its Guard Shield on clash win.
- Mirage Storm now actually applies its described Bleed and Fragile.

RED MIST / BINAH / XIAO
-----------------------
- Red Mist: Great Split: Vertical / Horizontal are Heavy Roll pages with stronger clash,
  Block penetration and true-damage payoff. Manifest and Horizontal are immediately
  prioritised when they unlock.
- Binah: Degraded Pillar is a Heavy Roll priority finisher with stronger Block piercing,
  Fairy and bonus true damage. Chain and Shockwave now help Light economy.
- Xiao: Manifest E.G.O is immediately selected once available. Raging Storm: Love is put
  directly in hand after manifestation and is a Heavy Roll priority ultimate. Missing
  effects for Fiery Dragon Slash, Tao Tie, Chi Wen, Jin Ni, Pu Lao, Bi Xi and Bi An were
  connected to the combat resolver.

AUTOMATIC TESTS RUN BEFORE PACKAGING
------------------------------------
- Python compilation: PASS
- AST/card registry audit: PASS
  * 189 combat cards
  * no duplicate card IDs
  * no missing card references in locked deck constants
- Black Silence 9-page + Mook registration/art: PASS
- S-rank Heavy Roll floor (15+) for tested giant pages: PASS
- Furioso generation + immediate affordable selection: PASS
- Purple Tear stance Light recovery + Mirage selection: PASS
- Red Mist Manifest -> Horizontal selection flow: PASS
- Xiao Manifest -> Raging Storm: Love selection flow: PASS
- Binah Degraded Pillar priority: PASS
- Offline locked-build smoke tournament: 600 matches, 0 combat exceptions
- In those smoke matches every Black Silence arsenal page, Mook included, was used and
  Furioso fired; none of Red Mist / Purple Tear / Binah / Xiao / Black Silence required
  the emergency Catch Breath action due to Light starvation.

NOT INCLUDED
------------
- .env
- player_stats.sqlite3
- your existing card_art files other than the new Mook Workshop art
