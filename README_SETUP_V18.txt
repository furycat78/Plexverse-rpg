CURFEW / FIXER COMBAT BOT V18
SILVER CHAIN RITA + AZURE DRAGON GRANHIER
========================================

INSTALL / UPDATE
----------------
1. Stop the running bot with Ctrl+C.
2. Back up and KEEP your existing:
      .env
      player_stats.sqlite3
3. Replace curfew_bot.py with the V18 file.
4. Replace/copy the V18 card_art and raid_art folders beside curfew_bot.py.
5. Keep the supplied media files beside curfew_bot.py.
6. Install requirements if needed:
      py -m pip install -r requirements.txt
7. Start:
      py curfew_bot.py

Do NOT replace or delete player_stats.sqlite3. V18 uses the existing database and does not intentionally reset player HP, ranks, inventories, decks, traits, tickets or Arena XP.

V18 SUMMARY
-----------
V18 keeps the V14 staged card-zone lifecycle, V15 Black Silence arsenal fixes, V16 raid framework and V17 balance/reward changes. It adds two new raid-exclusive identities, repairs large-inventory handling and battle gear display, and includes several combat/Discord-limit bug fixes found during the audit.

RITA — THE SILVER CHAIN OF KING'S ROW
--------------------------------------
Raid command aliases:
  !raid summon rita
  !raid summon silver chain
  !raid summon kings row

Raid baseline:
- 580,000 HP.
- Tuned as a compact strike-team raid. A representative three-S-rank offline party won 78/100 seeded simulations; successful runs had a median 39 rounds.
- Raid Rita regenerates 1% max HP once per RAID ROUND. The originally requested 2% on raid-scale HP was too strong because the enormous boss HP pool made the encounter stall. The player loot identity still receives its stronger 2% recovery after its own completed clash when the full set is equipped.
- Takes 75% less Bleed damage with the full set.
- Self-Bleed increases clash and damage, so feeding her Bleed can make her considerably more dangerous.
- Rusted Chain/Jikan and Thumb pages are upgraded into S-rank interpretations. Jikan pages create extra self-Bleed and enemy Bleed; Thumb pages gain S-rank scaling and additional Bleed pressure.

Special pages:
- Up... — high Heavy Roll, bypasses Dodge. On a successful hit, the victim's next clash roll is locked to 0 and And Over! is prepared.
- And Over! — automatic follow-up Mass Attack. Every living raider individually clashes against it; the person Rita grabbed with Up... cannot escape the slam. Hits apply heavy Bleed and Fragile.
- Rush Forward — scales its roll and damage with Rita's self-Bleed, then transfers all remaining self-Bleed to the victim on hit.
- Manifest E.G.O — the normal playable identity can manifest after enough actions. In the RAID, Rita instead enters E.G.O when she first falls to 50% HP and immediately heals 15% max HP.

Raid-only E.G.O rules:
- The phase transition sends raid_art/rita_ego.png.
- On the first E.G.O round and every third round after it, every living raider is forced to attack a random OTHER living raider. Formation damage reduction does not protect against this compulsion.
- Every third raid round Rita borrows a random S-rank page from outside her own arsenal and overclocks its clash, damage and defensive modifiers.
- Large parties therefore gain action economy but also create more friendly-fire opportunities after E.G.O.

Rita raid loot:
- Silver Chain of King's Row
- Rita's Silver Chain E.G.O
These are RAID ONLY and are excluded from normal/Unique Ticket gear rolls.

GRANHIER — AZURE DRAGON
------------------------
Raid command aliases:
  !raid summon granhier
  !raid summon azure dragon

Raid baseline:
- 570,000 HP.
- Representative three-S-rank offline party won 51/100 seeded simulations; successful runs had a median 35 rounds. It is intentionally harsher than Rita if River dies.
- Full Granhier is immune to Burn damage. Her self-Burn does not decay while it remains Burn fuel.
- Burn + Azure Flame increase her clash and damage.
- Normal B-rank Liu pages in her identity are upgraded into S-rank dragon interpretations.

Special pages:
- Drazk'hlor — Heavy Roll. Adds 6 self-Burn, restores 3 Light and becomes stronger from the total furnace resource.
- Azure Flame — converts all current self-Burn into persistent Azure Flame. Azure Flame itself does not decay. The page gains roll/damage from the reservoir and deals bonus percentage true damage on hit.

River event:
- Beginning on round 2, each round has a 24% chance for River to appear. If she somehow has not appeared by round 7, the encounter forces the event so the mechanic cannot silently disappear from the raid.
- River has 1,500 HP and shouts STOP!.
- One random living raider's real selected attack strikes River directly. The page is genuinely used, so its Light/card-zone consequences still matter.
- If River survives, she escapes.
- If River dies, Granhier becomes enraged, receives immediate offensive momentum and her NEXT boss action is forced Azure Flame.
- An enraged Azure Flame that lands burns away 30% of the target's max HP as a one-time percentage hit. It is not a Burn DoT tick.

Granhier raid loot:
- Granhier's Dragon Claw
- Granhier's Azure Dragon Form
These are RAID ONLY and are excluded from normal/Unique Ticket gear rolls.

MASS ATTACK RULE
----------------
Mass Attack still means party-wide interaction, not “pick one player and call it AoE”. Each living raider chooses/uses their own page and individually clashes against the same boss Mass Attack. This applies to existing raid mass pages and Rita's And Over!.

INVENTORY REWORK
----------------
!inventory, !inv and !bag now open one interactive inventory view instead of building one giant embed.

Tabs/buttons:
- Weapons
- Outfits
- Traits
- Previous / Next

Each category shows 12 entries per page and is sorted:
  Mythic -> Legendary -> Very Rare -> Rare -> Common
then by rank/name where applicable.

!traits now opens the same UI directly on the Traits tab. Only the owner can operate that inventory view.

OTHER FIXES / AUDIT RESULTS
---------------------------
1. NORMAL BATTLE GEAR DISPLAY
   Battle start embeds now read the FighterState weapon/outfit directly. They no longer display “Gear: Empty” when valid equipment is equipped.

2. RAID SIGNATURE DUPLICATION
   build_raid_boss() no longer inserts a weapon signature twice when the signature is already present in the predetermined boss deck.

3. RITA REGENERATION / PARTY-SIZE BUG
   Raid Rita no longer heals once for every defensive clash. With three attackers that would have turned a nominal 2% passive into 6–8%+ recovery per round. Raid recovery is now exactly once per raid round.

4. !DECK
   !deck includes Light cost, clash modifier, damage scale, Block, Evade and the complete passive/effect description for every displayed page. Long locked decks and art are split into Discord-safe batches.

5. !TUTORIAL DISCORD LIMIT
   The tutorial had grown beyond Discord's 4,096-character embed-description limit. V18 automatically splits it into legal pages instead of letting !tutorial fail.

6. RAID HELP
   !raid help/error text includes Rita and Granhier aliases.

7. DECK / LOOT VALIDATION
   All raid deck IDs, mass pages, unique weapon pages, loot weapon/outfit IDs and raid-only pool exclusions were programmatically audited in a temporary database environment.

ART INCLUDED
------------
card_art/rita_up.png
card_art/rita_and_over.png
card_art/rita_rush_forward.png
card_art/rita_ego.png
card_art/granhier_azure_flame.gif
card_art/granhier_drazkhlor.jpg
raid_art/silver_chain.webp
raid_art/rita_ego.png
raid_art/granhier.jpg

The V17/V16 raid/card assets are retained as well.

SECURITY / DATA NOTE
--------------------
This package intentionally contains NO .env and NO player_stats.sqlite3. Keep your local files. Never share the live Discord token stored in your .env.
