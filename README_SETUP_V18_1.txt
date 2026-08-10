CURFEW / FIXER COMBAT BOT V18.1 — RITA + INDEX HOTFIX
======================================================

INSTALL / UPDATE
----------------
1. Stop the bot.
2. KEEP your existing .env and player_stats.sqlite3.
3. Replace curfew_bot.py and keep/copy the packaged card_art / raid_art folders beside it.
4. Run:
       py -m pip install -r requirements.txt
       py curfew_bot.py

This hotfix does not require a database reset.

RITA — SILVER CHAIN CORRECTION
------------------------------
Rita NO LONGER locks the player's five normal deck slots.

The Silver Chain identity now supports two separate build directions:

1. Rusted Chain / self-Bleed
   ONLY these three Jikan/Rusted Chain pages are Silver-Chain improved:
   - Want a Taste of this Chain?
   - Head-to-Head
   - Now Die

   Mangle, Overthrow, Slay and A Critical Moment are no longer treated as Rita's
   Rusted Chain improvement package.

   The improved Rusted Chain pages build much more self-Bleed:
   - Want a Taste of this Chain?: +5 bonus Rita self-Bleed before its original self-Bleed
   - Head-to-Head: +7 bonus Rita self-Bleed before its original self-Bleed
   - Now Die: +10 bonus Rita self-Bleed before its original 5 self-Bleed

   Rita has a private 40-stack self-Bleed fuel cap. Other normal Bleed builds keep
   the ordinary status cap. Rush Forward may transfer Rita's full carried Bleed.

2. Thumb
   Thumb pages remain Silver-Chain improved as a completely separate ranged/reload
   archetype. They receive stronger S-rank scaling, extra enemy Bleed and +3 Rita
   self-Bleed from Silver Chain recoil, but the game does NOT force Thumb cards into
   a mixed Rita deck.

Special requirements:
- Up... is generated/usable only at 20+ Rita self-Bleed.
- Rush Forward is generated/usable only at 30+ Rita self-Bleed.
- Up... still locks the victim's next clash and prepares And Over!.
- Rush Forward still transfers all carried self-Bleed to the victim and clears Rita.

Raid Rita is also no longer one fixed mixed deck. Each raid spawn randomly selects
one coherent archetype: Rusted Chain/Bleed or Thumb ranged.

INDEX / SINGLETON REWORK
------------------------
Singleton still means the five normal deck slots contain no duplicate pages.

Core page corrections:
- Multislash: 1 Light; draw 1; Singleton restores 2 Light.
- Unlock I: 0 Light, single-use, adds Unlock II.
- Unlock II: 0 Light, single-use, adds Unlock III.
- Unlock III: 0 Light, restores 1 Light and draws 1. It no longer incorrectly grants
  Blade Unlocked by itself.
- Somber Procuration: 2 Light; Singleton gives +4 clash power.
- Execute: 2 Light; Singleton gives +4 clash power. Removed the unrelated low-HP /
  Fragile behavior that had been merged into it.
- Binding Chains added: Singleton reduces the opposing clash by 1 immediately and,
  on clash win, reduces their next clash by 2.
- Will of the Prescript added: if Singleton, draw 3 pages.

LOCKED POTENTIAL / PROXY EXCLUSIVES
-----------------------------------
Esther/Hubert Proxy equipment now uses a six-unique-page Locked Potential rule.
Because this bot has only five editable normal slots instead of Ruina's larger deck,
Proxy Singleton builds receive the Unlock I sequence as an identity setup page when
needed. This lets the sixth unique page exist without lowering the canonical trigger.

After six unique pages:
- Blade Unlocked activates.
- +1 clash power remains active for the rest of the battle.
- Esther generates Castigation.
- Hubert generates Decapitation.

The exclusive pages no longer sit in the hand before they are legal.

CASTIGATION
-----------
Castigation is now 4 Light and only usable after Blade Unlocked.
During its clash it applies -12 opposing clash power, matching the defining source
mechanic much more closely.

On hit it rolls an internal natural value from 1–5 and converts the source game's
"7x natural roll" bonus-damage identity into rank-scaled bonus damage. Its counter
portion is represented by Block in this bot's one-roll combat model.

DECAPITATION
------------
Decapitation is now 4 Light, only usable after Blade Unlocked, and translated as a
heavy 13–25-style execution roll. On hit it applies 8 Bleed and Feeble-style next-
clash suppression.

RAGING TORRENT / HUBERT
-----------------------
- Esther's Raging Torrent now draws a page at every 4-unique-page milestone instead
  of being a one-time draw+Light trigger.
- Hubert's Breaking Pressure now receives an extra clash edge against defensive pages,
  in addition to his existing Block penetration translation.
- Index Proselyte Blade received a modest economy/stat buff.

V18 CONTENT RETAINED
--------------------
All V18 raid, inventory UI, Granhier, River, Rita E.G.O, mass-attack, reward and
existing battle-engine changes remain intact unless explicitly changed above.
