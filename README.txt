NIGHT IN THE BACKSTREETS BOT — VERSION 3

IMPORTANT UPDATE STEPS
1. Stop the running bot with Ctrl+C.
2. Back up your current folder, especially:
   - .env
   - player_stats.sqlite3
3. Replace curfew_bot.py with this version.
4. Copy these three files beside curfew_bot.py:
   - serum_w_prepare.gif
   - serum_w_teleport.gif
   - serum_w_death.gif
5. Keep your existing .env and player_stats.sqlite3 files.
6. Start the bot again:
   py curfew_bot.py

The database is upgraded automatically. Existing permanent traits are not rerolled.
They receive a tier and matching passive from the new trait system.

REQUIRED BOT PERMISSIONS
- View Channels
- Send Messages
- Embed Links
- Attach Files
- Read Message History
- Manage Roles
- Manage Messages is optional. It lets the bot delete the command invocation after Serum W.

The bot's highest role must remain above the Muted role and above members it
needs to mute.

MESSAGE HEALING
Every normal user message restores a random 1% to 2% of that member's maximum
HP. Command messages also count. Healing stops at maximum HP. A defeated member
cannot heal by messaging during the five-minute recovery period.

RANK HP
E Rank:    100 HP
D Rank:    275 HP
C Rank:    760 HP
B Rank:  2,100 HP
A Rank:  5,800 HP
S Rank: 16,000 HP

TRAITS
Permanent traits now have weighted rarity tiers:
- Common: 55%
- Rare: 25%
- Very Rare: 12%
- Legendary: 6%
- Mythic: 2%

There are more than 50 traits. Every trait has a unique named passive stored in
the database and displayed by !stat. These passive descriptions are prepared
for future fighting commands; they do not yet modify !damage or Serum W.

COMMANDS
!stat
Shows the command user's rank, HP, health percentage, condition, permanent
trait tier, trait, and passive.

!damage @member amount
Dascat/server-manager testing command. Deals direct HP damage.

!serumw @member
!sereumw @member
!serum W @member
!sereum W @member
Administrator-only Serum W execution cinematic.

Serum W:
- Announces that the target should prepare to be executed by the Claw.
- Displays the complete channel route.
- Jumps through five random text channels accessible to the bot.
- Each jump states the previous and destination channel.
- Returns to the command channel.
- Deals a random 12,000 to 17,500 HP damage.
- If the target reaches 0 HP, it posts the death media, applies Muted for five
  minutes, and restores HP only after those five minutes end.
- Every bot message made by Serum W deletes itself after 60 seconds.
- Only one Serum W cinematic can run per server at a time.

If the server has fewer than five eligible destination channels, accessible
channels may repeat in the route. Every route channel requires View Channel,
Send Messages, Embed Links, and Attach Files permissions for the bot.

!curfew
Starts the existing 30-second Night in the Backstreets warning.

!curfewend
Ends the curfew and reports the number of deaths.

DATABASE
player_stats.sqlite3 stores HP, ranks, traits, passive information, and active
five-minute recovery timers. Do not delete it unless you intentionally want to
reset everyone.

MEDIA NOTE
The three uploaded references arrived here as single-frame images, so the
included GIF files are valid but not animated. Replace them with true animated
GIF files at any time while keeping the exact filenames listed above.
