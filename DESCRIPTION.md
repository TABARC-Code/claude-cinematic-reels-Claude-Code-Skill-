# Project description

## The short version

A Claude Code skill. The instructions in `SKILL.md` steer the work, and a set of small scripts do the parts that shouldn't be left to judgement.

## The approach

A reel is drawn, never screen recorded. `window.grab(t)` renders the exact frame for second `t` in a headless browser, using WebGL, and ffmpeg joins the frames to the sound. Two renders of the same reel come out the same, which makes "why did that word move?" an answerable question.

Each reel is a folder of plain files: `script.txt`, `words.js`, `settings.js`, `reel.js`. You can open any of them and change it.

## How the pieces fit

| Step | Script | Leaves behind |
|---|---|---|
| Check the words | `lint.py` | a list of complaints |
| Time the voice | `split.py` or `words.py` | `words.js` |
| Rough cut | `draft.py` | `reel.js` |
| Cut out photos | `cutout.py` | `img/` |
| Draw | `render.mjs` | `out/` frames and `info.json` |
| Sound | `mix.py` | the video |
| Last checks | `check.py`, `captions.py`, `post.py` | problems, subtitles |

## Design decisions

Anything that can be checked by a script is checked by one. Asking nicely in the instructions works until the day it doesn't.

The text on screen and the timed voice are cleaned by two pieces of code, one in Python and one in JavaScript. That's a risk, and it's why a test compares them on awkward cases, including a sample of numbers up to just over a million. Change one and change the other.

Fonts are downloaded and kept with the reel. A live link would mean the same project rendering differently on a bad network day.

A draft never overwrites an existing `reel.js` or real word timings unless you pass `--force` (and the timings are left alone even then).

## Changing it

    node tests/test.js
    bash tests/e2e.sh /tmp/reels     # renders all four shapes
    bash build.sh

Run `build.sh` after any edit inside `reel-maker`. One test compares the zip with the folder and will fail until you do.

## Awkward bits

The engine is packed into very long lines. Reformatting it would bury every real change in noise, so it stays ugly for now.

Direct Python packages are pinned. Their dependencies aren't, which means an install next year may not match one from today.

`lint.py` is blunt. It'll sometimes flag a perfectly good line, and you're allowed to disagree with it.
