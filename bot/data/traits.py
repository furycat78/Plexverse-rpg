"""Personality traits catalog."""
from __future__ import annotations

import random

from bot.data.models import PersonalityTrait

TRAIT_TIER_WEIGHTS = {
    "Common": 55,
    "Rare": 25,
    "Very Rare": 12,
    "Legendary": 6,
    "Mythic": 2,
}

PERSONALITY_TRAITS = (
    # Common — small, dependable build hooks.
    PersonalityTrait(
        "Common", "Chronic Overconfidence",
        "Treats every terrible idea as a tactical opportunity.",
        "Second Attempt",
        "After losing a clash, gain +1 clash power on the next clash.",
    ),
    PersonalityTrait(
        "Common", "Polite Menace",
        "Says please before becoming someone else's problem.",
        "Courtesy Strike",
        "The first damaging hit deals 8% more damage. Afterwards, pages not repeated from the previous clash gain 3% damage.",
    ),
    PersonalityTrait(
        "Common", "Professional Hater",
        "Can identify a flaw in anything within three seconds.",
        "Constructive Criticism",
        "Deal 8% more damage while the opponent is above 75% HP.",
    ),
    PersonalityTrait(
        "Common", "Weaponized Optimism",
        "Believes things will work out, usually through violence.",
        "It Will Be Fine",
        "All self-healing is 20% stronger. In raids, every 4th round also restores 1 Light to the lowest-HP living ally.",
    ),
    PersonalityTrait(
        "Common", "Backstreet Philosopher",
        "Gives profound advice at the least appropriate moment.",
        "Street Wisdom",
        "Gain 5% Block above 75% HP. The first Block-page clash win restores 1 Light.",
    ),
    PersonalityTrait(
        "Common", "Selective Cowardice",
        "Fearless until the threat becomes personally inconvenient.",
        "Tactical Retreat",
        "Gain 10% Dodge below 35% HP. Successful Dodge also stores +10% damage for the next attack.",
    ),
    PersonalityTrait(
        "Common", "Terminal Curiosity",
        "Will press the button marked DO NOT PRESS.",
        "Experimental Method",
        "The first status hit applies +1 stack. Afterwards Burn/Bleed/Fragile pages gain a small auto-battle preference so status decks actually pursue their engine.",
    ),
    PersonalityTrait(
        "Common", "Suspiciously Calm",
        "Looks relaxed even while the building is collapsing.",
        "Steady Nerves",
        "Ignore the first Burn, Bleed, Fragile, or other negative status applied each battle.",
    ),
    PersonalityTrait(
        "Common", "Disaster Magnet",
        "Trouble does not find them; it schedules appointments.",
        "Hazard Pay",
        "Deal 10% more damage while below 50% HP.",
    ),
    PersonalityTrait(
        "Common", "Deadpan Gremlin",
        "Commits nonsense with a completely serious expression.",
        "Untelegraphed Nonsense",
        "Gain 4% critical-hit chance.",
    ),
    PersonalityTrait(
        "Common", "Unreasonable Loyalty",
        "Will follow a friend into danger while complaining loudly.",
        "No One Gets Left",
        "Whenever you gain Protection, also gain a 2% Guard Shield.",
    ),
    PersonalityTrait(
        "Common", "Main Character Delusion",
        "Interprets every setback as character development.",
        "Character Arc",
        "The first time you fall below 30% HP, your next attack gains 25% damage.",
    ),
    PersonalityTrait(
        "Common", "Licensed Floor Inspector",
        "Has extensive involuntary experience with the pavement.",
        "Familiar Landing",
        "Recoil and self-inflicted card damage are reduced by 50%. After losing a clash, gain 5% Block next clash; every second loss also restores 1 Light.",
    ),
    PersonalityTrait(
        "Common", "Emotional Support Weapon",
        "Feels noticeably calmer while holding something dangerous.",
        "Comfort Grip",
        "Your equipped weapon's damage modifier is 8% stronger and weapon-exclusive pages gain a small auto-battle preference.",
    ),
    PersonalityTrait(
        "Common", "Golden Retriever with a Knife",
        "Friendly, enthusiastic, and a mild public-safety concern.",
        "Pack Energy",
        "Healing pages restore an additional 3% max HP. In raids, every 4th round shares a 2% max-HP heal with the lowest-HP ally.",
    ),
    PersonalityTrait(
        "Common", "Built Different (Incorrectly)",
        "Functions mostly through confidence and questionable anatomy.",
        "Structural Anomaly",
        "The first direct hit each battle is reduced by 20%; later direct hits are reduced by 3%.",
    ),
    PersonalityTrait(
        "Common", "Night Owl",
        "Becomes more awake precisely when everyone should be indoors.",
        "Backstreets Hours",
        "After the 8th clash, gain 10% damage and 5% Dodge. During an active curfew, the bonus is active immediately.",
    ),
    PersonalityTrait(
        "Common", "Unpaid Hana Intern",
        "Judges everyone's rank despite receiving no salary.",
        "Administrative Exposure",
        "Start battles with +1 Light, and friendly spars award 1 additional Pool Ticket.",
    ),
    PersonalityTrait(
        "Common", "Socially Armoured",
        "Cannot be embarrassed because shame fails to penetrate.",
        "Thick Skin",
        "Incoming Burn, Bleed, and Fragile applications are reduced by 1 stack.",
    ),
    PersonalityTrait(
        "Common", "Aggressively Helpful",
        "Will solve your problem whether you consent or not.",
        "Forceful Assistance",
        "All HP recovery is 15% stronger.",
    ),

    # Rare — clear archetype engines.
    PersonalityTrait(
        "Rare", "Grade 9 Fixer on Probation",
        "Technically employed, spiritually already fired.",
        "Entry-Level Fundamentals",
        "E- and D-rank cards gain +2 clash power and 8% damage; C-rank cards gain +1 clash power.",
    ),
    PersonalityTrait(
        "Rare", "Workshop Warranty Void",
        "Every augmentation works, but none of them are legally explainable.",
        "Unsafe Overclock",
        "Every fourth attack deals 25% more damage, but causes 3% max-HP recoil.",
    ),
    PersonalityTrait(
        "Rare", "Seven Association Gossip",
        "Knows the enemy's weakness and everyone they dated.",
        "Information Leak",
        "Gain +3 clash on the first clash. Fragile/control/Pierce pages are preferred and deal 8% more damage against a Fragile enemy.",
    ),
    PersonalityTrait(
        "Rare", "Zwei Doorstop",
        "Defence so dependable that people hang coats on it.",
        "Hold the Line",
        "Block cards gain 8% block and all Shield gained is increased by 20%.",
    ),
    PersonalityTrait(
        "Rare", "K Corp Warranty",
        "If damaged, simply insist it was covered by the policy.",
        "Regeneration Clause",
        "All HP recovery is 35% stronger.",
    ),
    PersonalityTrait(
        "Rare", "WARP Frequent Flyer",
        "Has arrived before leaving and regrets both experiences.",
        "Spatial Lag",
        "Gain 7% dodge. After a successful dodge, the next attack gains 20% damage.",
    ),
    PersonalityTrait(
        "Rare", "R Corp Spare",
        "Nobody remembers which batch this one came from.",
        "Replaceable Asset",
        "Once per battle, lethal damage instead leaves you at 15% HP.",
    ),
    PersonalityTrait(
        "Rare", "Index Messenger",
        "Delivers instructions with terrifying punctuality.",
        "Prescribed Action",
        "Singleton/Prescript pages are preferred by auto-battle. Every third page gains +2 clash and 10% damage; using a new page instead of repeating the last also gains +5% damage.",
    ),
    PersonalityTrait(
        "Rare", "Thumb Bookkeeper",
        "Can calculate interest while loading a firearm.",
        "Balanced Accounts",
        "Each discarded page stores +8% damage. Every third discard also restores 1 Light, making this a dedicated discard-engine trait.",
    ),
    PersonalityTrait(
        "Rare", "Shi Association Overtime",
        "Has not slept since the contract was signed.",
        "Last Assignment",
        "Below 50% HP, gain 15% damage and 10% dodge.",
    ),
    PersonalityTrait(
        "Rare", "Liu Hothead",
        "The argument was over before the fire started.",
        "Rising Heat",
        "Burn pages inflict 1 extra Burn. Against a burning target, Burn-page AI priority rises; stored Burn itself always uses the standard global tick formula.",
    ),
    PersonalityTrait(
        "Rare", "T Corp Late Fee",
        "Every second around them feels contractually expensive.",
        "Borrowed Moment",
        "Ignore the first Burn or Bleed damage tick each battle. Every fourth action also restores 1 Light and grants +1 clash next clash.",
    ),

    # Very Rare — powerful specialisations.
    PersonalityTrait(
        "Very Rare", "E.G.O. Tourist",
        "Saw the manifestation, bought a shirt, learned nothing.",
        "Borrowed Resolve",
        "Below 50% HP, gain 10% damage and 8% block.",
    ),
    PersonalityTrait(
        "Very Rare", "Distortion in Denial",
        "The horns are a fashion choice and the screaming is unrelated.",
        "Not Happening",
        "The first negative status is negated and converted into 15% damage for the next attack.",
    ),
    PersonalityTrait(
        "Very Rare", "Colour Candidate",
        "Strong enough to be noticed and unlucky enough to be evaluated.",
        "Chromatic Pressure",
        "Gain +1 clash power and 5% critical-hit chance.",
    ),
    PersonalityTrait(
        "Very Rare", "Arbiter's Paperwork",
        "Survived a form that was not meant to have survivors.",
        "Administrative Immunity",
        "Erase the first negative status applied each battle and store +20% damage for the next attack.",
    ),
    PersonalityTrait(
        "Very Rare", "Claw's Spare Syringe",
        "Nobody knows what is inside; everyone agrees it is moving.",
        "Serum Residue",
        "Incoming direct damage is reduced by 7%.",
    ),
    PersonalityTrait(
        "Very Rare", "L Corp Survivor",
        "Still hears the warning sirens in quiet rooms.",
        "Containment Habit",
        "Burn and Bleed damage received is reduced by 25%. When a status tick is taken, gain +5% Block for the next clash.",
    ),
    PersonalityTrait(
        "Very Rare", "Library Guest",
        "Returned the book late and somehow returned at all.",
        "Page Memory",
        "If the opponent repeats the same card, gain +2 clash power against it.",
    ),
    PersonalityTrait(
        "Very Rare", "Prescript-Proof",
        "The paper said die. They filed an appeal.",
        "Interpretive Compliance",
        "Ignore the first Fragile application, then gain +15% Block and +1 clash power next clash.",
    ),

    # Raid / team traits — these also form the basis for the future 2v2 support layer.
    PersonalityTrait(
        "Rare", "Emergency Quartermaster",
        "Carries enough spare supplies to make logistics everyone's problem.",
        "Shared Reserves",
        "In raids, every 3rd round restores 1 Light to every living ally. Outside raids, start with +1 Light.",
    ),
    PersonalityTrait(
        "Rare", "Zwei Formation Caller",
        "Cannot see a group of people without arranging them into a defensive line.",
        "Interlocking Guard",
        "In raids, living allies gain +5% Block each round; every 4th round they also gain 1 Protection. The owner gains +5% Block in normal combat.",
    ),
    PersonalityTrait(
        "Very Rare", "Field Medic with Poor Boundaries",
        "Treats 'I am fine' as a request for immediate medical intervention.",
        "Triage Without Permission",
        "At the end of each raid round, heal the lowest-HP living ally for 5% max HP. Healing received by the owner is 15% stronger.",
    ),
    PersonalityTrait(
        "Very Rare", "Combat Relay",
        "Turns individual momentum into a team-wide scheduling problem.",
        "Pass It On",
        "In raids, every 3rd round grants all living allies +1 clash and +10% damage for their next attack. In normal combat, every third different page gains +1 clash.",
    ),
    # Legendary — build-defining passives.
    PersonalityTrait(
        "Legendary", "The Black Silence",
        "The room becomes quiet for all the wrong reasons.",
        "Silent Arsenal",
        "Different consecutive pages gain escalating damage. Black Silence workshop pages are strongly cycled; completing the arsenal makes Furioso the priority finisher.",
    ),
    PersonalityTrait(
        "Legendary", "Blue Reverberation",
        "Every disaster sounds better with an audience.",
        "Resonant Tempo",
        "Consecutive different cards grant +1 clash power per two cards, up to +2.",
    ),
    PersonalityTrait(
        "Legendary", "The Purple Tear",
        "Treats dimensions as suggestions rather than boundaries.",
        "Stance Migration",
        "Offensive cards gain 12% damage, Block cards gain 8% block, and Evade cards gain 7% dodge.",
    ),
    PersonalityTrait(
        "Legendary", "The Red Gaze",
        "A stare that makes self-preservation feel like a reasonable hobby.",
        "Predator's Focus",
        "While the opponent has more HP than you, gain 15% damage and +1 clash power.",
    ),
    PersonalityTrait(
        "Legendary", "Strongest Grade 1",
        "One promotion away from becoming a citywide insurance problem.",
        "Almost a Colour",
        "All clash rolls gain +2 power.",
    ),
    PersonalityTrait(
        "Legendary", "Black Forest Omen",
        "Three shadows follow them, and only one belongs to their body.",
        "Judgement Cycle",
        "Every fourth card gains 20% damage and 10% block.",
    ),
    PersonalityTrait(
        "Legendary", "Angelica's Echo",
        "A familiar rhythm remains after everything else is gone.",
        "Memory of Gloves",
        "Every third consecutive different card deals 30% more damage and heals 3% max HP on hit.",
    ),

    PersonalityTrait(
        "Legendary", "Raid Captain",
        "Somehow everyone starts listening once the enormous health bar appears.",
        "Command Aura",
        "While alive in a raid, all allies gain +1 clash power. Every 4th round, all living allies also gain +15% next-hit damage.",
    ),
    # Mythic — rare enough to be deliberately dramatic.
    PersonalityTrait(
        "Mythic", "Washed-Up Grade 9 Fixer",
        "Claims the glory days were real. The impossible scars support the story.",
        "One Last Contract",
        "Once per battle, lethal damage leaves you at 1 HP and doubles the next hit.",
    ),
    PersonalityTrait(
        "Mythic", "The Red Mist",
        "Violence stops being an action and becomes weather.",
        "Manifested Legend",
        "Below 50% HP gain 20% damage; below 20% gain another 15%. Offensive cards gain +1 clash power.",
    ),
    PersonalityTrait(
        "Mythic", "The Head's Typo",
        "Officially should not exist, which has never stopped them.",
        "Administrative Error",
        "Once per battle, erase the first damaging or negative-status effect that reaches you.",
    ),
    PersonalityTrait(
        "Mythic", "White Night's Favourite",
        "The halo is probably decorative. Probably.",
        "Twelfth Toll",
        "Every 6th landed hit restores 1 Light. On the 12th hit, also restore 20% max HP and gain 1 Protection.",
    ),
    PersonalityTrait(
        "Mythic", "The Perfect Prescript",
        "Every step appears accidental until the outcome becomes unavoidable.",
        "Already Written",
        "One secretly chosen clash each battle gains +6 clash power and 30% damage.",
    ),
    PersonalityTrait(
        "Mythic", "Living Banner",
        "The raid line does not collapse while someone is still holding it together.",
        "Rally the Survivors",
        "In raids, whenever an ally dies, every surviving ally restores 2 Light, gains 1 Protection and stores +20% next-hit damage. Does not revive dead allies.",
    ),
    PersonalityTrait(
        "Mythic", "Your Shield",
        "Someone has to take the hits so the rest of the line can pretend they are brave.",
        "Raid Escort",
        "Raid-unique (one active): you always join Clash Aid as a helper and never attack that round. Your Clash Aid contributions gain +10 personal clash help. When a boss attack would kill an ally, 60% chance to interrupt: a fake death window plays first, then you speak, POWER GUARD reflects the full incoming hit (including overkill) ×3 onto the boss, and the saved Fixer says Thanks. Each miss raises the next chance by 25% until it is guaranteed; a successful save resets it to 60%.",
    ),
    PersonalityTrait(
        "Mythic", "The Nightmare",
        "The boss learns your name first, then your damage, then regret.",
        "Apex Predator",
        "Raid-unique (one active): deal ×4 damage to bosses while you are the damage leader, otherwise ×2. Focus Fire escalation against you grows by +30 clash per win instead of +20.",
    ),
    PersonalityTrait(
        "Mythic", "The Medicament",
        "Turns violence into triage with unsettling efficiency.",
        "Life Transfusion",
        "Raid-unique (one active): damage you would deal to a raid boss instead heals the living ally with the lowest absolute HP (you if alone). The boss takes no HP from that hit. Every 2 raid rounds, each living holder has a 5% chance to revive one random fallen raider at 25% healable HP; each failed revive raises that chance by 3% until a revive succeeds. Raid clear rewards (Pool / Unique / XP) are doubled.",
    ),
    PersonalityTrait(
        "Mythic", "The Trickster",
        "Steals the spotlight, then dares the boss to do something about it.",
        "Borrowed Aggro",
        "Raid-unique (one active): at the end of each raid round, 25% chance to intercept the next round's boss focus onto yourself. Each failed intercept raises the chance by 15%. While any living raid boss is below 30% HP, the base chance permanently becomes 40%. The raider you intercepted focus from must attack that round with +10 clash, and takes ×2 damage on their next boss hit (applied after Fragile).",
    ),
)

# V19 Thumb/team traits.
PERSONALITY_TRAITS = PERSONALITY_TRAITS + (
    PersonalityTrait("Rare", "Thumb Ammunition Clerk", "Counts cartridges faster than people.", "Magazine Discipline", "Start combat with extra Fragile/Burn rounds. Reload pages load one extra alternating round; ranged pages gain +5% damage while any ammo remains."),
    PersonalityTrait("Very Rare", "Capo Ammunition Doctrine", "Every magazine has a purpose and every purpose has a magazine.", "Ordered Volley", "Thumb reload pages load additional rounds. Spending 4+ rounds on one attack grants +1 clash and +12% direct damage."),
    PersonalityTrait("Rare", "WARP Battery Technician", "Has learned which warning lights can safely be ignored.", "Charge Routing", "Start with 2 Charge. Pages that gain Charge gain +1 more. At 8+ Charge, Charge-spending attacks gain +1 clash."),
    PersonalityTrait("Very Rare", "Cane Contract Engineer", "Turns contractual liability into stored electrical potential.", "Reciprocal Current", "Whenever you spend Charge, gain a 3% Guard Shield per Charge spent (max 15% per action). Gaining 4+ Charge stores +5% Block for the next clash."),
    PersonalityTrait("Legendary", "Triple-R Veteran", "Knows exactly how long a cloned body can survive at full output.", "Overclocked Battery", "Charge capacity becomes at least 20. At 11+ Charge gain +1 clash; at 20 Charge gain +12% damage and 6% direct-damage reduction until Charge is spent."),
    PersonalityTrait("Legendary", "R Corp Tactical Relay", "Treats personal Charge as a squad-level resource.", "Shared Targeting", "At 11+ Charge, gain +8% damage. In raids, every third round while above 11 Charge gives living allies +5% next-hit damage."),
)

TRAITS_BY_NAME = {trait.name: trait for trait in PERSONALITY_TRAITS}
TRAITS_BY_TIER = {
    tier: tuple(trait for trait in PERSONALITY_TRAITS if trait.tier == tier)
    for tier in TRAIT_TIER_WEIGHTS
}


def choose_personality_trait() -> PersonalityTrait:
    tiers = tuple(TRAIT_TIER_WEIGHTS)
    weights = tuple(TRAIT_TIER_WEIGHTS[tier] for tier in tiers)
    tier = random.choices(tiers, weights=weights, k=1)[0]
    return random.choice(TRAITS_BY_TIER[tier])
