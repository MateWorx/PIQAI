import re

# Stock phrases and rhyme pairs that read as generic AI-generated lyrics.
# This is a fast local pre-filter; the LLM critique pass catches subtler cases
# (vague abstraction, filler lines, mismatched imagery) this list can't.
BANNED_PHRASES = [
    r"fire (and|in my) (desire|veins|soul)",
    r"desire.{0,20}fire",
    r"stars? align(ing)?",
    r"chasing (the )?light",
    r"shadows? fade",
    r"heart(s)? on fire",
    r"dance in the rain",
    r"break(ing)? (these|the) chains",
    r"rise like a phoenix",
    r"whispers? in the wind",
    r"diamonds? in the sky",
    r"lost and found",
    r"tears? like rain",
    r"burning desire",
    r"paint the sky",
    r"shine so bright",
    r"take (my|your) hand and",
    r"we('re| are) unstoppable",
    r"like a shooting star",
    r"lost in your eyes",
    r"set (me |you )?free tonight",
    r"unbreakable bond",
    r"heart of gold",
    r"world (is |on )?fire",
    r"night(s)? (are |come )?alive",
    r"electric.{0,15}skin",
    r"gravity (can'?t|couldn'?t) hold",
    r"time stand(s)? still",
    r"written in the stars",
    r"echoes? (of|in) my mind",
    r"puzzle pieces?",
    r"broken but beautiful",
    r"chase (the|my) dreams?",
    r"higher and higher",
    r"lightning in a bottle",
    r"can'?t (turn|look) back now",
    r"feel(ing)? alive tonight",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in BANNED_PHRASES]


def scan_for_cliches(lyrics: str) -> list[dict]:
    """Return a list of {line_number, line, matched} for every cliché hit."""
    hits = []
    for i, line in enumerate(lyrics.splitlines(), start=1):
        for pattern in _COMPILED:
            match = pattern.search(line)
            if match:
                hits.append({"line_number": i, "line": line.strip(), "matched": match.group(0)})
    return hits
