"""The machine-writing habits that a script can catch. guides/plain-voice.md covers the ones that need judgement."""
import re
TELLS = [
    (r'[—–]| -- ', 'a dash used to join two thoughts'),
    (r"\bnot (just|only|merely)\b|\bit[’']?s not\b.*\bit[’']?s\b", 'the "not this, but that" shape'),
    (r"\b(let[’']?s|let us) (dive|delve|explore|break)|\bhere[’']?s (the thing|what you need)|\bwithout further ado\b|\bread that again\b|\blet that sink in\b", 'announcing the point instead of saying it'),
    (r'\b(delve|tapestry|testament|pivotal|crucial|vibrant|seamless|elevate|unlock|game[- ]?changer|landscape of)\b', 'a stock AI word'),
]
def tells(text): return [why for pattern, why in TELLS if re.search(pattern, text, re.I)]
