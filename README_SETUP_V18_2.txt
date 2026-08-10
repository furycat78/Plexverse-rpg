CURFEW / FIXER COMBAT BOT V18.2
================================
RITA RESTRAINT + STATUS DAMAGE + ULTIMATE COOLDOWNS + BUILD PRESETS + RAID REPORTS

UPDATE
------
1. Stop the bot.
2. Back up and KEEP your existing .env and player_stats.sqlite3.
3. Replace curfew_bot.py with this version. If updating from an older package, also keep/copy the bundled card_art and raid_art folders.
4. Run:
      py -m pip install -r requirements.txt
      py curfew_bot.py

The database upgrades automatically. V18.2 adds the build_presets table; existing HP,
gear, traits, decks, tickets and Arena XP remain untouched.

RITA HOTFIX
-----------
- Up... now requires AND CONSUMES 20 self-Bleed when used.
- A successful Up... fully restrains its victim for the chained follow-up. During the
  skipped action the victim does not choose/play a page, does not spend Light, and does
  not move a page between deck zones.
- In Rita's raid And Over!, the grabbed target likewise skips the Mass Attack clash
  completely rather than selecting a page and merely having its roll changed to zero.
- Up... cooldown: 4 completed actions.
- Rush Forward cooldown: 5 completed actions.
- Rita's Bleed-based passive scaling was reduced heavily:
    clash: +1 per 12 self-Bleed, maximum +3
    damage: +0.6% per self-Bleed, maximum +20%
  E.G.O keeps only a small additional damage bonus.
- Rita's improved Jikan/Thumb pages were also toned down. Their identity remains strong
  self-Bleed generation / Bleed pressure or Thumb ranged economy rather than raw free
  clash power.
- Rush Forward's extra scaling was reduced to max +4 clash / +50% damage before it
  transfers all remaining self-Bleed.

BURN / BLEED REWORK
-------------------
Status damage no longer scales from enlarged battle or raid HP. It uses the target's
rank durability reference and multiplies by stack count:

  Bleed: 2.0% of rank-reference HP per stack when an offensive action triggers Bleed.
  Burn:  1.0% of rank-reference HP per stack per Burn tick.

Status damage bypasses ordinary Block, outfit armour and Guard Shield. Explicit status
resistance still works, as does Agna's converted True Armour because that is designed
as universal damage mitigation.

Example: an S-rank Rita carrying 34 Bleed has a 40,000 rank reference. Raw Bleed is
27,200; her full Silver Chain set's 75% Bleed resistance reduces the tick to 6,800.
This no longer becomes tiny simply because ordinary armour or Shield was present, and
raid HP pools cannot make the same status stack absurdly lethal.

Raid bosses retain their dedicated DoT resistance multiplier unless their identity has
a more specific rule (for example Rita or Granhier).

ULTIMATE / SIGNATURE COOLDOWNS
------------------------------
Very strong reusable signatures now have action cooldowns. Important examples:
- Up...: 4
- Rush Forward: 5
- Concept of Nullification: 5
- ALL HANDS ON DECK: 6
- Mirage Storm: 5
- Great Split Vertical / Horizontal: 4 / 5
- Final Impromptu, Bloodspreading, Pitch Black Pulverizer, True Trigram Formation,
  Distorted Blade: 4
- Boundary of Death: 4
- Castigation / Decapitation: 4
- several strong Legendary signatures: generally 3-4
- Degraded Pillar, Zena Thick Line, Serum W, Azure Flame and Drazk'hlor also have
  encounter/player cooldowns.

Black Silence Furioso, Agna Hollow Point and Ammy's alternating stance do not receive a
normal cooldown because their existing arsenal/resource gates already act as one.
Single-use transformation pages likewise rely on Exhaust/manifest rules.

The AI excludes a page while its cooldown is active. If the hand contains nothing legal,
Catch Breath is used rather than illegally importing another page. !deck and !card now
show the configured cooldown.

AGNA
----
Hollow Point remains a 30-Hexagram payoff, but Agna stacks slightly faster:
- every committed page still gives 1 Hexagram;
- every second improved Hana action gives one extra Hexagram;
- the existing clash-win Hexagram remains.
This is deliberately a modest acceleration rather than restoring the old rapid 30-stack
loop. Hollow Point itself still consumes/reset all Hexagrams and therefore needs no
separate cooldown.

BUILD PRESETS
-------------
There are 20 per-player preset slots. A preset stores:
- equipped weapon
- equipped outfit
- equipped trait
- the saved five normal deck slots

Commands:
  !preset list
  !preset save 1 Rita Bleed
  !preset load 1
  !preset delete 1

Loading validates that the player still owns the saved gear/trait and that the saved
pages are legal at the player's current rank. Locked identity decks are still derived
from their weapon; the five underlying normal slots are preserved in the preset so they
return correctly when a non-locked weapon is equipped.

RAID PERFORMANCE REPORT
-----------------------
Every raid now posts a second results embed after rewards with:
- damage ranking for every raider
- tracked damage and percentage share
- surviving HP or death round
- first casualty
- complete death order

Tracked damage attributes direct player attacks and single-target counter damage to the
raider responsible. End-of-round anonymous DoT and mass-attack retaliation are not
assigned to an individual, and the report states this explicitly rather than inventing
ownership.

IMPORTANT
---------
Do not replace your .env or player_stats.sqlite3 with anything from an update package.
This package intentionally contains neither file.
