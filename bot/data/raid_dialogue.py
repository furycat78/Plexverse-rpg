"""English dialogue pools for raid death and The Medicament revive cinematics.

Tone is original grim Fixer / City speech inspired by Library of Ruina
presentation — not copied script from that game.
"""
from __future__ import annotations

import random
from collections import defaultdict, deque
from typing import Callable, Deque, Dict, List, Optional, Sequence

RAID_DEATH_LINES = (
    "So this is where the contract ends.",
    "Don't waste the light I left behind.",
    "Tell them I didn't flinch.",
    "The City always collects.",
    "I thought I had one more page left.",
    "Keep walking. I won't catch up.",
    "If this is a reception... I wasn't invited.",
    "My hands are empty. That's new.",
    "Don't look back. That's an order.",
    "I wanted a quieter ending.",
    "Remember my name. Forget the rest.",
    "It was never going to be fair.",
    "I ran out of miracles.",
    "Someone else can finish this.",
    "I wasn't ready. I went anyway.",
    "The smoke tastes like home now.",
    "Put me down as still standing.",
    "Sorry. I broke the formation.",
    "If you live, make it expensive.",
    "This is as far as I go.",
    "I heard the piano stop.",
    "No encore. Just this.",
    "I sold my fear a long time ago.",
    "Don't you dare drop the line.",
    "I wanted to see the next floor.",
    "It hurts less than I expected.",
    "Hold the front. I'm done holding it.",
    "Write it down: I tried.",
    "The invitation was always a trap.",
    "Leave the body. Take the will.",
    "I still had a plan. A bad one.",
    "Don't let them take the rest of you.",
    "I can hear the City laughing.",
    "One more clash. Just one more—",
    "Tell the Association I clocked out.",
    "I wasn't a hero. I was here.",
    "The lights went out first.",
    "Keep my page. Burn the rest.",
    "I knew this reception would close.",
    "Good night. Don't follow.",
    "I should've packed a better ending.",
    "The invoice came due.",
    "Don't spend my last Light on grief.",
    "I can still hear the clash. That's enough.",
    "Mark the time. I was still useful.",
    "The Nest never wanted us anyway.",
    "I broke first. Don't you.",
    "Save the speech. Save the squad.",
    "I always knew the City billed in blood.",
    "If I owed anyone, consider it paid.",
    "My hands stopped. Yours shouldn't.",
    "That was my last good idea.",
    "Don't bury me pretty. Bury me honest.",
    "I ran out of pages, not nerve.",
    "Tell them the Fixer finished the job.",
    "The music cut out before I did.",
    "I wanted one clean win. Close enough.",
    "Leave the coat. Take the lesson.",
    "I wasn't lost. I was spent.",
    "The Backstreets keep what they take.",
    "Don't let this be the story.",
    "I held as long as the line held me.",
    "No flowers. Just finish it.",
    "I heard my name wrong at the end.",
    "The color drained out of the room.",
    "I still had Light. I just ran out of time.",
    "If this is silence, it's overdue.",
    "I didn't miss. I arrived.",
    "Keep the formation tighter than I did.",
    "I sold tomorrow for one more clash.",
    "The City doesn't applaud. It files.",
    "I wanted to be feared. I'll settle for missed.",
    "Don't waste a revival on pride.",
    "I can taste iron and old paper.",
    "That was all the courage I bought.",
    "I wasn't brave. I was punctual.",
    "Put my blade down facing the boss.",
    "I left the door open. Close it.",
    "The last roll went the City's way.",
    "I always thought I'd talk more.",
    "Don't count me among the careful.",
    "I spent my luck on worse nights.",
    "If you win, say I helped.",
    "The floor took me first.",
    "I wanted a longer contract.",
    "No last request. Just don't freeze.",
    "I saw the red before I felt it.",
    "Tell the living I clocked in.",
    "I wasn't done being difficult.",
    "Keep my seat empty for one round.",
    "I ran toward it. That's the record.",
    "The Association can keep the medal.",
    "I wanted rain. I got this.",
    "Don't make a shrine. Make a hole in the boss.",
    "I still owe you a better fight.",
    "The lights were already leaving.",
    "I heard the page tear.",
    "That's my last honest sentence.",
    "I wasn't scared. I was finished.",
    "Carry the name. Drop the corpse.",
    "I thought the City blinked. It didn't.",
    "Save your breath for the next clash.",
    "I went out still looking forward.",
)

RAID_MEDICAMENT_LINES = (
    "You're still needed here.",
    "Stand up. The reception isn't over.",
    "I didn't patch you so you could lie down.",
    "Get up. We aren't finished.",
    "Breathe. Then swing.",
    "Your story doesn't end on this floor.",
    "I refuse to write you off.",
    "On your feet. That's an order.",
    "The City doesn't get you yet.",
    "I brought you back. Don't waste it.",
    "Open your eyes. We're still here.",
    "You don't get to rest until we do.",
    "Live. That's the whole prescription.",
    "I stitched the wound. You finish the fight.",
    "Not today. Not you.",
    "Wake up. They still need your name.",
    "I didn't come this far to lose you.",
    "Back in line. The clash is waiting.",
    "Stay with us. That's not a request.",
    "If you can hear me, stand.",
    "Your light isn't out. I won't allow it.",
    "Rise. We still have work.",
    "I pulled you out. Now pull your weight.",
    "Death can wait. We can't.",
    "You are not discarded.",
    "Hold on. I'm not done with you.",
    "The fight isn't finished. Neither are you.",
    "Come back. That's an order from the living.",
    "I won't let the City keep you.",
    "Open your eyes. We still need you.",
    "I didn't sign you off as lost.",
    "Get up. That's the treatment.",
    "Your pulse is an argument. Win it.",
    "I paid for this breath. Use it.",
    "Stand. The squad is watching.",
    "Don't make me do this twice.",
    "You still have a page left.",
    "I dragged you back. Stay dragged.",
    "Look at me. Then look at the boss.",
    "You're not allowed to end here.",
    "I kept the light in you. Spend it.",
    "Up. The City doesn't get a souvenir.",
    "I refused the paperwork. Live.",
    "Your name stays on the roster.",
    "Breathe like you mean the next clash.",
    "I didn't revive a corpse. I revived a Fixer.",
    "On your feet before I drop you again.",
    "The wound closed. The fight didn't.",
    "Stay loud. Stay useful.",
    "I bought you one more contract.",
    "Don't thank me. Hit something.",
    "You're late. Get in formation.",
    "I held the line in your chest. Hold it back.",
    "Wake up angry. Stay angry.",
    "I don't bury people I can still use.",
    "The prescription is violence. Fill it.",
    "You dropped. I didn't. Move.",
    "Live through this. That's an order.",
    "I put you back together. Don't come apart.",
    "Still breathing. Still ours.",
    "I stole you from the dark. Keep walking.",
    "Get up. I hate repeating myself.",
    "Your story just got a second clause.",
    "I didn't waste a miracle on a quitter.",
    "Stand where you fell. Then advance.",
    "I kept your name out of the report.",
    "Come back. We still have a boss to ruin.",
    "You're vertical again. Make it count.",
    "I pulled rank on death. Don't embarrass me.",
    "The City can wait its turn.",
)

RAID_VICTORY_LINES = (
    "AND NOW YOU DIE!",
    "THIS IS THE END!",
    "I'LL CARVE YOU OPEN!",
    "FALL. FALL NOW!",
    "YOU DON'T GET UP FROM THIS!",
    "I WIN. YOU BREAK!",
    "BLEED OUT AND SHUT UP!",
    "THAT'S YOUR LAST BREATH!",
    "I SAID DIE!",
    "THE CITY WON'T SAVE YOU!",
    "CRACK. SPLIT. DIE!",
    "I'LL FINISH YOU HERE!",
    "NO ESCAPE. NO NEXT PAGE!",
    "EAT THIS AND DISAPPEAR!",
    "YOUR HEART STOPS NOW!",
    "I WAS WAITING TO KILL YOU!",
    "DOWN. STAY DOWN!",
    "THIS HIT ENDS THE CONTRACT!",
    "SCREAM. THEN SILENCE!",
    "I'LL BREAK YOU IN HALF!",
    "LOOK AT ME WHILE YOU DIE!",
    "ONE STRIKE. YOU'RE DONE!",
    "THE RECEPTION IS OVER!",
    "I RIPPED YOUR FUTURE OUT!",
    "DROP. I'M NOT DONE WATCHING!",
    "YOU LOST THE SECOND I SWUNG!",
    "BURN. BREAK. VANISH!",
    "I DON'T MISS KILLING BLOWS!",
    "THAT WAS YOUR LAST LIGHT!",
    "FALL APART ALREADY!",
    "I'LL WRITE YOUR OBITUARY IN BLOOD!",
    "NOW. YOU. DIE!",
    "THE FLOOR TAKES YOU!",
    "I CUT THE ENDING OPEN!",
    "NO MERCY. NO ENCORE!",
    "CHOKE ON THIS PAGE!",
    "I WANTED THIS. DIE FOR IT!",
    "YOUR NAME STOPS HERE!",
    "I'LL CRUSH WHAT'S LEFT!",
    "THIS IS MY KILL!",
    "SHUT YOUR EYES. IT'S OVER!",
    "I HIT HARDER THAN THE CITY!",
    "BREAK LIKE GLASS!",
    "YOU'RE ALREADY A CORPSE!",
    "I'LL END YOU LOUD!",
    "THE LAST CLASH IS MINE!",
    "FALL AND DON'T GET CLEVER!",
    "I CAME HERE TO KILL A BOSS!",
    "THIS STRIKE OWNS YOU!",
    "DIE SCREAMING OR DIE QUIET!",
    "I'LL TEAR THE LIGHT OUT OF YOU!",
    "NO SECOND PHASE FOR YOU!",
    "I'M THE LAST THING YOU SEE!",
    "CRACK THE SKULL. CLOSE THE BOOK!",
    "YOU DIE ON MY TEMPO!",
    "I DON'T SHARE THE FINISH!",
    "TAKE IT. TAKE ALL OF IT!",
    "THE INVITATION WAS A GRAVE!",
    "I'LL STAMP YOU OUT!",
    "THIS IS HOW FIXERS WIN!",
)


RAID_SHIELD_LINES = (
    "NOT ON MY WATCH.",
    "Get behind me.",
    "I said no.",
    "Over my dead body.",
    "That one was mine.",
    "Keep your eyes on me.",
    "You don't get to fall here.",
    "Hold the line.",
    "Not today.",
    "Stand down.",
    "I take the hit. You take the next round.",
    "Wrong Fixer to drop.",
    "The City doesn't get you yet.",
    "Stay on your feet.",
    "I didn't escort you this far to watch you die.",
    "Move. I've got this.",
    "Fall in, not down.",
    "That's enough.",
    "Try me instead.",
    "You're still on the clock.",
    "I cover. You live.",
    "Don't you dare.",
    "The line holds.",
    "Not while I'm here.",
)


RAID_TRICKSTER_LINES = (
    "Hey. Eyes on me.",
    "Wrong Fixer. Try again.",
    "You were looking at them. Cute.",
    "Over here, big shot.",
    "Missed me. Hit me.",
    "I stole your favorite. Keep up.",
    "That aggro was never yours.",
    "Look alive. I borrowed your target.",
    "You blink, I take the stage.",
    "Come on. I'm the interesting one.",
    "They can wait. I can't.",
    "Catch me if the City lets you.",
    "Your focus just changed landlords.",
    "Don't be shy. I already am.",
    "That stare belongs to me now.",
    "Wrong name on the invitation.",
    "I picked your pocket. The pocket was aggro.",
    "Smile. You're looking at the problem.",
    "They were safe. I'm not. Lucky you.",
    "Turn around. The show moved.",
    "I don't share attention.",
    "You wanted a fight. You got a Trickster.",
    "Lose the script. Look at me.",
    "I took the hit list and signed my name.",
    "Bored of them already? Same.",
    "Your aim is honest. Your target isn't.",
    "I waved. You missed it. Again.",
    "The City taught me to steal first.",
    "Keep swinging. I'm cheaper than they are.",
    "That focus fee is mine.",
    "I just made you make a mistake.",
    "Don't look away. That's the joke.",
    "I cut in line. The line was death.",
    "You can hate me after you miss.",
    "Borrowed spotlight. No refunds.",
    "I put my face on your kill order.",
    "They were loud. I'm louder.",
    "Come closer. I already did.",
    "Your favorite raider just got expensive.",
    "I baited you. You're doing great.",
    "Wrong portrait. Mine's funnier.",
    "I don't dodge the gaze. I collect it.",
    "The boss looked left. I was right.",
    "Steal the scene. That's the job.",
    "You wanted blood. Pick a better color.",
    "I moved the target. You're welcome.",
    "Pay attention. I already billed you.",
    "That's not your prey anymore.",
    "I rang the bell. Guess who answers.",
    "Keep the crown. I'll take the stare.",
    "I made myself the problem.",
    "Your focus has a new owner.",
    "Don't be polite. Hit the Trickster.",
    "I swapped the nameplate.",
    "They can breathe. You can try me.",
    "I took the heat and left a receipt.",
    "Look at this face. That's the trap.",
    "I don't wait for my turn. I take yours.",
    "The City loves a scene. Watch this.",
    "Wrong Fixer, right disaster.",
)


def _cooldown_size(pool: Sequence[str], fraction: float, minimum: int) -> int:
    return max(minimum, min(len(pool) - 1, int(round(len(pool) * fraction))))


def _make_line_picker(
    pool: Sequence[str],
    *,
    speaker_cooldown: int,
    global_fraction: float,
) -> Callable[[Optional[int]], str]:
    lines = tuple(str(item).strip() for item in pool if str(item).strip())
    bag: List[str] = []
    global_recent: Deque[str] = deque(maxlen=_cooldown_size(lines, global_fraction, 10))
    speaker_recent: Dict[int, Deque[str]] = defaultdict(
        lambda: deque(maxlen=max(1, speaker_cooldown))
    )

    def _refill(blocked: set) -> None:
        fresh = list(lines)
        random.shuffle(fresh)
        if not blocked:
            bag[:] = fresh
            return
        head = [line for line in fresh if line not in blocked]
        tail = [line for line in fresh if line in blocked]
        bag[:] = head + tail

    def pick(speaker_id: Optional[int] = None) -> str:
        if not lines:
            return "…"
        blocked = set(global_recent)
        recent: Optional[Deque[str]] = None
        if speaker_id is not None:
            recent = speaker_recent[int(speaker_id)]
            blocked.update(recent)
        if not bag:
            _refill(blocked)

        chosen: Optional[str] = None
        for index, line in enumerate(bag):
            if line not in blocked:
                chosen = bag.pop(index)
                break
        if chosen is None:
            _refill(blocked)
            last = recent[-1] if recent else None
            for index, line in enumerate(bag):
                if line != last:
                    chosen = bag.pop(index)
                    break
            if chosen is None:
                chosen = bag.pop() if bag else random.choice(lines)

        global_recent.append(chosen)
        if recent is not None:
            recent.append(chosen)
        return chosen

    return pick


_pick_death = _make_line_picker(RAID_DEATH_LINES, speaker_cooldown=8, global_fraction=0.28)
_pick_medicament = _make_line_picker(RAID_MEDICAMENT_LINES, speaker_cooldown=6, global_fraction=0.30)
_pick_trickster = _make_line_picker(RAID_TRICKSTER_LINES, speaker_cooldown=6, global_fraction=0.30)
_pick_victory = _make_line_picker(RAID_VICTORY_LINES, speaker_cooldown=6, global_fraction=0.30)
_pick_shield = _make_line_picker(RAID_SHIELD_LINES, speaker_cooldown=6, global_fraction=0.30)

DIALOGUE_KINDS = ("death", "victory", "medicament", "trickster", "nightmare", "shield")
DIALOGUE_KIND_LABELS = {
    "death": "Death dialogues",
    "victory": "Victory dialogues",
    "medicament": "Medicament dialogue",
    "trickster": "Trickster dialogue",
    "nightmare": "Nightmare dialogue",
    "shield": "Your Shield",
}

_custom_recent: Dict[tuple, str] = {}


def pick_from_custom_lines(
    kind: str,
    lines: Sequence[str],
    speaker_id: Optional[int] = None,
) -> Optional[str]:
    cleaned = [str(item).strip() for item in lines if str(item).strip()]
    if not cleaned:
        return None
    if speaker_id is not None and len(cleaned) > 1:
        key = (str(kind), int(speaker_id))
        last = _custom_recent.get(key)
        choices = [line for line in cleaned if line != last] or cleaned
        chosen = random.choice(choices)
        _custom_recent[key] = chosen
        return chosen
    return random.choice(cleaned)


def pick_raid_death_line(speaker_id: Optional[int] = None) -> str:
    return _pick_death(speaker_id)


def pick_raid_medicament_line(speaker_id: Optional[int] = None) -> str:
    return _pick_medicament(speaker_id)


def pick_raid_trickster_line(speaker_id: Optional[int] = None) -> str:
    return _pick_trickster(speaker_id)


def pick_raid_victory_line(speaker_id: Optional[int] = None) -> str:
    return _pick_victory(speaker_id)


def pick_raid_shield_line(speaker_id: Optional[int] = None) -> str:
    return _pick_shield(speaker_id)


def pick_raid_kind_line(
    kind: str,
    speaker_id: Optional[int] = None,
    custom_lines: Optional[Sequence[str]] = None,
) -> Optional[str]:
    """Player list first. Empty list falls back to the global pool (Nightmare has none)."""
    custom = pick_from_custom_lines(kind, custom_lines or (), speaker_id)
    if custom:
        return custom
    name = str(kind or "").strip().lower()
    if name == "death":
        return pick_raid_death_line(speaker_id)
    if name == "medicament":
        return pick_raid_medicament_line(speaker_id)
    if name == "trickster":
        return pick_raid_trickster_line(speaker_id)
    if name == "victory":
        return pick_raid_victory_line(speaker_id)
    if name == "shield":
        return pick_raid_shield_line(speaker_id)
    return None
