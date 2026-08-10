CURFEW BOT V19.1 — KAYSEY / THUMB / FRAGILE RAID HOTFIX
=======================================================

INSTALL
-------
1. Keep your existing .env and player_stats.sqlite3.
2. Replace your previous bot bundle with this folder's contents.
3. Do NOT overwrite your persistent database with anything from this ZIP; no database is included here.
4. Run curfew_bot.py normally.

This build is patched directly on top of V19.

CORE HOTFIXES
-------------

FRAGILE
- Fragile now increases incoming direct damage by +10% per current stack.
- After that damaging hit resolves, current Fragile is halved with integer division.
  Example: 5 Fragile -> +50% damage on that hit -> 2 Fragile remains.
- Implemented in both ordinary battle damage and raid damage.

THUMB / AMMUNITION
- Every page tagged Ranged now consumes ammunition, including ALL HANDS ON DECK.
- Current explicit ammunition costs:
  Le Regole 2; Shock Round 2; Suppressing Shot 2; Focus Fire 4;
  Summary Judgment 5; ALL HANDS ON DECK 6; Atelier Logic 1;
  Dragging Force 2; Come, Let's Dance! 6.
- Fragile Rounds and Burn Rounds now actually apply their status payload when a ranged hit lands.
- Multi-target ranged attacks keep the spent magazine payload for every target of that same action;
  the payload is cleared only when the action/clash finishes.
- Dry firing is still possible but heavily penalized.
- Reload/Bayonet/Thumb reload logic continues to manufacture status rounds.

KALO / BORIS
- Focus Fire moved to the general A-rank page pool; it is no longer Kalo-exclusive.
- Suppressing Shot added to the general A-rank page pool.
- Summary Judgment added as Kalo's exclusive signature page.
- Summary Judgment consumes 5 rounds, is a heavy anti-Dodge finisher, scales from rounds fired,
  applies Bleed + Fragile, and Kalo restores Light when it lands.
- Kalo's weapon signature now points to Summary Judgment.
- Boris's Steel Knuckles and Discipline were buffed.
- Boris can detonate all stored Thumb ammunition through Discipline for a rank-scaled burst and
  converted ammunition status payload.

RÈXĪNIÚ
- Weapon renamed to Devastation Gunblade.
- Dragging Force is now truly exclusive to that weapon.
- Rhino Mark / Ballistic Round logic remains intact.

KAYSEY — PLAYER IDENTITY
- White Towel + Perfect Body remain S-rank Mythic raid loot only.
- Distorted Kaysey's encounter-only Memory Core/Shell are also excluded from every roll pool.
- White Towel received a substantial offensive and Light-economy buff.
- Normal Kaysey successful hits build 8 Elegance; Captured Moment, Cut Off, Day X and Mook Workshop build 12.
- Successful Evades build 10 Elegance; Solve Minor Crisis builds 12.
- At exactly 30 Elegance, Maestro is forcibly selected as soon as it is legal. The AI does not merely prefer it.
- Kaysey is given enough Light to pay Maestro when the Crescendo condition is reached.
- Kaysey's normal and Desperate offensive special pages bypass ordinary Dodge.
- Solve Minor Crisis remains an Evade/setup page rather than an attack.
- Normal/desperate attacks refund Light; Solve Minor Crisis restores Light on use, and its normal successful Dodge restores more.
- Maestro restores 5 Light on transformation.
- Offline 30-clash stress test reached Maestro with 0 Catch Breath/rest actions.

DISTORTED KAYSEY RAID — ONE COMBINED ENCOUNTER
---------------------------------------------
PHASE I — Distorted Kaysey
- 1,250,000 base HP.
- Desperate Kaysey is present from the beginning as an allied support unit and attacks the Distorted shell.
- Support damage is not credited to any player for contribution rewards.
- Mili - To Your Oblivion is attached at the start, then the bot waits 3 seconds before continuing.
  Discord text-channel attachments cannot be forced to autoplay; the bot sends the audio and pauses.
- When lethal damage would kill the Distorted shell, ALL damage paths lock it at exactly 10 HP instead.

PHASE II — Desperate Kaysey
- The allied Desperate Kaysey steps forward, becomes the actual second-phase boss, and the shell disappears.
- 2,500,000 base HP (before HARD-mode multiplier).
- Her supplied Desperate Kaysey phase art is posted.
- DK.mp3 is attached, then the bot waits another 3 seconds.
- Desperate form is permanently locked for this boss phase rather than expiring after five actions.
- Uses the full Desperate arsenal plus Envy, Godflame and Day X — Desperate.
- Ordinary boss actions can threaten 4 raiders at once.
- Day X — Desperate becomes a scheduled Mass Attack.
- Godflame becomes a scheduled Mass Attack.
- This is still a single raid/lobby/reward result, not two separate raids.

KAYSEY POWER PASS
- Take Oath, Captured Moment, Mook Workshop, Cut Off, Day X and Maestro were all raised substantially.
- Desperate Take Oath, Captured Moment, Mook Workshop, Cut Off, Envy, Godflame, Day X and I Will Succeed! were raised substantially.
- Desperate Captured Moment still deals 50% attack damage after losing its clash.
- Desperate Mook Workshop can repeat up to three total hits.
- Desperate Solve Minor Crisis remains a pure-Evade counter page and raises True Evade.

BALANCE NUDGES
---------------
- Baral/Claw was reduced again: lower weapon baseline and reduced Serum W / Trisereum power.
- Red Mist was raised slightly: Mimicry is now 1.51x / +8 and her Great Split finishers gained modest roll/damage increases.
- These are intentionally smaller changes than the Kaysey repair.

COMMAND DISCOVERABILITY
-----------------------
- !commands lists the preset, raid and trade systems.
- !raid help / unknown-raid messages now include Kaysey.
- !raid summon kaysey is a valid alias for Distorted Kaysey.

NEW / RELEVANT ASSETS
---------------------
card_art/summary_judgment.jpg
card_art/suppressing_shot.jpg
raid_art/desperate_kaysey.png
raid_theme/kaysey_distorted_theme.mp3
raid_theme/kaysey_desperate_theme.mp3

SECURITY / DATA
---------------
- This bundle contains no .env.
- This bundle contains no player_stats.sqlite3.
- This bundle contains no __pycache__.
- Keep your existing persistent database and environment file.
