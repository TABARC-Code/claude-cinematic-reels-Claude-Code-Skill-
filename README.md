# Cinematic reels

A Claude Code skill that turns a few typed lines into a short video, with each word landing as it's spoken. Tall, wide, square, or portrait.

It's for people who'd like a good-looking reel without learning an editor.

## What it does

You give it an idea. It writes the lines, plans a scene for each one, finds photos, cuts them out, times your voice, and renders the video. It stops and asks before the expensive parts, so you aren't watching it build something you'd have binned at the plan stage.

It also does the dull bits:

- colour sets with a contrast check, or your own colours
- any Google Font, saved with the reel
- a script check for long lines, unsourced claims, and robotic phrasing
- subtitles as `captions.srt`, and a check on the post caption

## Requirements

- Python 3.10 to 3.13 (cut-outs, word timing, and sound)
- Node (drawing the frames)
- ffmpeg (joining pictures and sound)
- bash on macOS or Linux. On Windows use WSL, because the setup script expects that layout.

## Installation

Download or clone this repository, put the `reel-maker` folder in your project, and ask:

    Install the skill in the reel-maker folder and check what my computer still needs.

Or set it up by hand, from the repository root:

    bash reel-maker/scripts/setup.sh           # only looks and reports
    bash reel-maker/scripts/setup.sh install   # downloads the missing parts

Python packages and the browser library go in `~/.cache/reel-maker`.

## A first rough cut

No photos, no microphone. From the repository root:

    PY=~/.cache/reel-maker/venv/bin/python
    bash reel-maker/scripts/new_reel.sh my-reel

Type your lines into `my-reel/script.txt`, one per row, with `*stars*` round any word you want huge. Then:

    $PY reel-maker/scripts/draft.py my-reel
    node reel-maker/scripts/render.mjs my-reel info
    node reel-maker/scripts/render.mjs my-reel draft
    $PY reel-maker/scripts/mix.py my-reel draft

The video is `my-reel/out/draft.mp4`. It looks like a rough cut because it is one, but you'll find out your third line is weak before you've said it out loud.

## Making the real thing

Ask for it in plain words:

    Make me a reel about fresh coffee.

Photos come through an Unsplash connector and music through Epidemic Sound, if you have them. Without those, drop your own files in. Use music you have the rights to.

## What goes over the network

Your recording is timed on your own machine. The scripts download:

- photos from the links they're given
- the two cut-out and depth models from GitHub, several hundred megabytes, once
- fonts from Google Fonts, only if you ask for one (Google sees the font name)

If your setup only allows listed sites, these are the ones: `images.unsplash.com`, `audiocdn.epidemicsound.com`, `github.com`, `release-assets.githubusercontent.com`, `fonts.googleapis.com`, and `fonts.gstatic.com`.

## Known limitations

- Word timing is English only.
- Write years as words. "Twenty twenty six" and "two thousand and twenty six" are both fair, and it can't guess which you'll say.
- Text placed over photos isn't contrast checked.
- The source check confirms you wrote a link down. It can't tell whether the page says what you think it does, so open it.

## Uninstalling

Delete the `reel-maker` folder and `~/.cache/reel-maker`. The browser and cut-out models are cached separately, in `~/.cache/ms-playwright` and `~/.rembg`.

## Credits and licence

The engine, the cut-out pipeline, and the rules for making a reel look expensive come from reel-maker by claudeworkflows. This version is by TABARC-Code. MIT, see [LICENSE](LICENSE). The bundled fonts have [their own licence](reel-maker/engine/fonts/LICENSE.txt).
