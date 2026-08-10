CURFEW / FIXER COMBAT BOT V16
=============================

V16 keeps the V14 card-zone lifecycle fixes and the V15 Mythic/Black Silence rebalance,
then adds Agna, the Luvria rework, raid bosses, raid-only identity loot, mass attacks,
boss phases, inventory sorting and a team/raid trait rebalance.

IMPORTANT UPDATE STEPS
----------------------
1. Stop the bot with Ctrl+C.
2. BACK UP AND KEEP your existing:
     .env
     player_stats.sqlite3
3. Replace curfew_bot.py with the V16 file.
4. Copy/merge the supplied card_art and raid_art folders beside curfew_bot.py.
   Do not delete any older card art you already have; V16's card_art folder is additive.
5. The ZIP also contains the existing health/backstreets/Serum W media so the update can
   be dropped over the current bot folder without needing to recover those separately.
6. Install/update dependencies if needed:
     py -m pip install -r requirements.txt
7. Start:
     py curfew_bot.py

Do NOT replace your existing database with a fresh database. V16 upgrades behaviour in
code and keeps existing HP, rank, inventories, traits, decks, tickets and Arena XP.

SECURITY
--------
Do not distribute your .env. If a Discord bot token has ever been pasted/uploaded outside
your private machine, rotate it in the Discord Developer Portal and put the new token in
your local .env before restarting the bot.

AGNA - NEW MYTHIC S-RANK BLOCK IDENTITY
----------------------------------------
Weapon: Omnimorph Hexagrams
Outfit: The Norweigian Etiquette
Signature: Hollow Point

- Agna locks to an eight-page Hana-derived arsenal and upgrades those Hana pages in the
  same broad spirit that Ammy upgrades her selected pages, but Agna's identity is Block,
  Thorns and Hexagrams rather than Sheut/Analysis/Shield.
- Agna cycles Geon / Gon / Gam / Ri even though she is not a Hana Association member.
- Committing pages builds Hexagrams; improved Hana pages build them faster and clash wins
  with improved Hana pages add another stack.
- Hexagrams cap at 30.
- Every Hexagram gives exactly 1% True Block. True Block is outside ordinary Block and
  Shield, cannot be pierced, and reduces every incoming damage source including true
  damage and status damage. It hard-caps at 30%, so Agna cannot become invulnerable.
- At 15+ Hexagrams, Agna still deals one-third of her page's attack output when she loses
  a clash. This does not trigger the page's normal on-hit status package.
- Defensive improved Hana pages build Thorns. Thorns reflect part of direct damage when
  Agna is actually hit and are consumed over time.
- Agna's improved Hana pages spread Burn, Bleed, Fragile and Fairy across the arsenal.
- At exactly/full 30 Hexagrams, Hollow Point is generated into the hand and receives
  overwhelming auto-battle priority.
- Hollow Point is a 7-Light Heavy Roll execution: +26 clash, x3.60 damage, anti-Dodge,
  strong Block penetration, Burn/Bleed/Fragile/Fairy, clash suppression and 5% max-HP
  bonus true damage. Using it collapses the 30 Hexagrams back to 0.
- The complete Agna set starts with a small Hexagram/Thorns foothold so the build begins
  acting like a tank immediately instead of spending many turns doing nothing.

LUVRIA - CONCEPT OF NULLIFICATION REWORK
----------------------------------------
- The Strongest Mage set is now a stronger Mythic identity.
- Luvria is immune to the combat engine's negative statuses: Burn, Bleed, Fragile, Fairy,
  negative clash power and attack-damage penalties.
- Incoming status stacks are converted into Concepts + Guard Shield instead of being
  applied. Existing status stacks are devoured before clashes as a compatibility safety.
- Light drain and raw HP damage are resources/damage, not status ailments, so those are
  intentionally not nullified.
- Concept of Nullification is now 7 Light, +18 clash, x2.90 damage and Heavy Roll. It can
  consume up to 15 Concepts, gains +1 clash/+10% damage per consumed Concept, gains
  Block penetration/true damage from the reservoir, and becomes anti-Dodge at high charge.
- New second special page: Hopefull Tomorrow. It costs 0 Light, restores 3 Light, draws
  two pages, then intentionally attempts to inflict Burn/Bleed/Fragile/Fairy on Luvria.
  Her own nullification converts those attempted ailments into Concepts/Shield, feeding
  the ultimate instead of harming her.

BLACK SILENCE PATCH
-------------------
- The locked arsenal remains nine pages: Allas, Zelkova, Wheels, Crystal Atelier,
  Atelier Logic, Ranga, Old Boys, Mook Workshop and Durandal.
- Furioso still appears only after all nine are used once.
- !deck no longer tries to send more than Discord's 10-embed-per-message limit. The deck
  display is now batched, so Black Silence correctly displays the whole arsenal + Furioso.

INVENTORY SORTING
-----------------
!inventory / !inv / !bag now sort stored gear from highest rarity to lowest:
Mythic -> Legendary -> Very Rare -> Rare -> Common, then by rank and name.
Trait storage inside the inventory display is sorted by rarity as well.

ZENA + BARAL IDENTITY DECKS
---------------------------
Zena — Arbiter:
  Thin Line / Line / Thick Line / Bird Cage / Shockwave
  Shockwave is a scheduled Mass Attack in the Head raid.

Baral — Claw:
  Consume / Trail / Serum K / Serum R / Serum W / Trisereum Cocktail
  Trisereum Cocktail is a scheduled Mass Attack in the Head raid.

Their weapon/outfit sets are raid-only loot. If awarded, they can be equipped normally and
use their locked identity decks.

RAID SYSTEM
-----------
Announcement channel: 1534937285634687066
Automatic interval: random 45 to 90 minutes
Lobby duration: 5 minutes
Maximum combat length: 45 raid rounds

A random raid announcement appears in the configured channel. Players press Join Raid or
Leave Raid. After five minutes the joined party enters one shared encounter.

Death rules:
- Raid HP is battle-local and does not overwrite persistent HP.
- A raider who reaches 0 HP is dead for the rest of that raid and takes no more actions.
- There is no raid resurrection in V16.

Rewards:
- Every participant receives 25-35 Pool Tickets (about 30) + 5 Unique Tickets.
- If the raid is cleared, each SURVIVING participant makes an independent 50% weapon roll
  and 50% outfit roll for each boss in that raid.
- Dead participants still receive participation tickets but are not eligible for boss gear.
- The Head raid has two bosses, so a survivor can independently roll all four Zena/Baral
  equipment pieces.

Mass Attacks:
- Mass pages are party-wide mechanics, not ordinary repeated draw-pile pages.
- Every living player individually selects/uses a page and clashes against the same mass
  attack. Winning resists it; losing takes its hit.
- Zena and Baral stagger their mass attacks in the Head encounter rather than both opening
  with a party-wide nuke on the same round.

Boss phases:
- Red Mist: Phase I base arsenal -> at 55% HP, Manifest E.G.O Phase II; Light refills,
  the deck transforms, and Vertical/Horizontal become available.
- Xiao: Phase I base Liu/Iron Lotus pages -> at 55% HP, Iron Lotus E.G.O Phase II; Light
  refills, the E.G.O deck replaces the base deck and Raging Storm: Love is supplied.
- Black Silence: one long phase in V16. The raid structure leaves room for the planned
  future three-phase version.

Raid roster / tuned HP:
- Zena + Baral: 235,000 HP each
- Red Mist: 725,000 HP
- Black Silence: 800,000 HP
- Purple Tear: 643,000 HP
- Binah: 643,000 HP
- Xiao: 630,000 HP

The balancing target is a coordinated group activity: approximately eight strong A-rank
players or three strong S-rank players. Raid-only contribution scaling and party formation
bonuses exist only inside raids, so this tuning does not inflate ordinary 1v1 damage.

RAID-ONLY MYTHIC EQUIPMENT
--------------------------
These identity sets are removed from BOTH normal Pool Ticket rolls and Unique Ticket rolls:
- Mimicry + Red Mist Coat
- Silencing Gloves + Black Silence Suit
- Purple Tear Odachi + Purple Tear Coat
- Binah's Degraded Pillar + Arbiter Attire
- Xiao's Iron Lotus Blade + Iron Lotus E.G.O attire
- Zena's Arbiter Arsenal + Arbiter Attire
- Baral's Claw Arm + Execution Suit

Existing owners are not stripped. Admin grant commands can still grant them. New normal
acquisition is through the corresponding raid loot table.

ADMIN RAID COMMANDS
-------------------
!raid
  Show current raid status.

!raid summon head
!raid summon red mist
!raid summon black silence
!raid summon purple tear
!raid summon binah
!raid summon xiao
  Dascat/server-admin manual raid summon. The announcement is still posted in the fixed
  raid announcement channel and uses the same five-minute join lobby.

TRAIT REBALANCE / TEAM TRAITS
-----------------------------
Several weak traits were upgraded so they have a reason to exist in actual combat. Examples:
- Weaponized Optimism: stronger self-healing; raid support restores Light to the lowest-HP ally.
- Licensed Floor Inspector: stronger recoil/self-damage resistance plus loss-based defensive tempo.
- Emotional Support Weapon: stronger equipped-weapon scaling.
- Golden Retriever with a Knife: stronger healing cards plus periodic shared raid healing.
- Grade 9 Fixer on Probation: meaningful E/D page power/damage and a C-page bonus.
- T Corp Late Fee: status-tick protection plus periodic Light/clash tempo.

New future-2v2/raid-oriented traits:
- Emergency Quartermaster: Shared Reserves restores party Light every third raid round.
- Zwei Formation Caller: shared Block and periodic Protection.
- Field Medic with Poor Boundaries: heals the lowest-HP living ally at round end.
- Combat Relay: periodically shares clash and next-hit damage.
- Raid Captain: living-party clash aura and periodic offensive command bonus.
- Living Banner: if an ally dies, survivors gain Light, Protection and next-hit damage;
  it never resurrects the dead ally.

These team hooks are written as separate raid/team mechanics so they can be reused by a
future 2v2 implementation without rewriting the personality-trait system.
