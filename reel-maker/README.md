# reel-maker

The skill itself. Start with the [main README](../README.md) for setup.

- `SKILL.md` is the process it follows
- `reference.md` covers every option in `reel.js`
- `PROMPTS.md` has prompts for running one step at a time
- `guides/` holds short notes on fact checking, plain writing, and search

## Handy commands

Run from this folder, with `PY=~/.cache/reel-maker/venv/bin/python`.

    $PY scripts/palette.py suggest coffee shop
    $PY scripts/palette.py use my-reel "#FC75B4"
    $PY scripts/fonts.py use my-reel "Playfair Display" "DM Sans"
    $PY scripts/lint.py my-reel

One colour is enough; the rest gets worked out. Your lovely pale pink on cream will be politely refused as lettering.

If you have the `humanizer`, `social-seo`, and `content-research-and-sourcing` skills, this one uses them. If not, the guides stand in. The guides are summaries, so blame the summariser, not those skills' authors.
