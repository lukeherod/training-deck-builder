# AIRE training deck builder

Training content lives in Markdown, in layers. A weekly update check keeps the platform facts current. Every deck is rehydrated from the layers the same way, so a change to any layer flows into every deck built after it.

```
101.md / 201.md                 core agenda: sections, order, outcomes, coverage
  sources/_template/            shared slides, prompts and exercises, no platform or client names
    sources/<platform>/         platform-only slides and prompts, plus facts.md
      client.md                 the client's modules, timings and examples
        + templates/ (style guide) + screenshots and imagery
          -> slide spec (deck.json) -> build_deck.py -> .pptx + .copyables.json -> workbook-generator
```

## What is in this pack

| Path | What it holds |
|---|---|
| `101.md`, `201.md` | The core courses: agenda front to back, outcomes, what each section covers, exercise minutes. Every platform and client deck inherits them. |
| `sources/_template/` | The shared content: `101.md` (11,960 words, 39 prompts) and `201.md` (10,078 words, 58 prompts), with every slide, prompt, exercise, talk track and client example slot. Blank `facts.md` and `client.md` to copy. |
| `sources/<platform>/` | Claude, Copilot, ChatGPT and Gemini: the platform layer for each course (`101.md`, `201.md`) and `facts.md` (every fact the vendor can change, with source and check date). `sources/check.py` checks every layer. |
| `templates/` | The style guide in code: `build_deck.py`, the training look, the design system's logos and orbs, `embed_fonts.ps1`, and a test deck. See `templates/README.md`. |
| `examples/` | 4 AI 101 decks: Gadens on Copilot (134 slides), Blackash on Claude (136), Arc@UNSW on ChatGPT (122) and a fictional client on Gemini (126). Each folder has the client file, the slide spec, the deck and a short README. Client names appear only here. |
| `docs/` | `rehydration.md` (how a deck is rebuilt from the layers), `decisions.md` (how the builder works and why), `update-check.md` (the weekly release-notes check) and `screenshots.md` (naming and capture rules). |

## Platform coverage

| Platform | Facts | Checked | 101 layer | 201 layer |
|---|---|---|---|---|
| Claude | 36 | 27 | 894 words | 643 words |
| Copilot | 41 | 13 | 2,049 words, 12 prompts | 703 words |
| ChatGPT | 26 | 20 | 755 words, 4 prompts | 519 words |
| Gemini | 22 | 16 | 672 words | 697 words, 1 prompt |

## Building a deck

1. Copy `sources/_template/client.md` and fill it from the client's proposal, SOW, discovery call and pre-survey.
2. Write the slide spec from the layers, in the order `docs/rehydration.md` sets out: core agenda, shared content, platform layer, facts, client file. The examples show the result.
3. Build: `python templates/build_deck.py deck.json out.pptx`. The build lists every unchecked fact and missing screenshot.
4. Embed fonts (Windows with PowerPoint): `powershell -ExecutionPolicy Bypass -File templates/embed_fonts.ps1 out.pptx`.
5. Make the workbook pack with the workbook-generator skill. Give it the built .pptx and the `.copyables.json` written beside it, which holds every prompt in full. Slides show an excerpt of long prompts, and the generator never reads speaker notes, so without this file the workbook has no full prompts. Pass it to `wb_kit.py draft`, `lint` and `build` and to `check_pack.py` as `--copyables`.

The look blends the 2 newest delivered decks: dark slides, Alfabet, orange labels, cream slides for the platform tour and prompting, and the design system's logo and orbs.

## Open items

- **Facts to confirm on screen:** 9 Claude, 6 ChatGPT, 28 Copilot, 6 Gemini. The builder lists every unchecked fact a deck uses.
- **Running it from a skill.** The `/training-deck-builder` skill is a Claude Code skill, run in the Claude desktop app on a trainer's computer. Every step works there: building (`build_deck.py`), the deck check (`update_check.py --deck`), screenshot capture (Chrome, started in the background; the trainer presses F9 in the browser window), and font embedding (`embed_fonts.ps1`, needs PowerPoint on Windows). A claude.ai cloud skill could build decks and run the checks, but not capture screenshots (no signed-in browser) or embed fonts (no PowerPoint). The workbook-generator stays a claude.ai skill and takes the built deck and its `.copyables.json`.
- **4 commands in one skill.** `/training-deck-builder <request>` builds a deck; `screenshots` takes missing or stale screenshots with Claude in Chrome and files them in `templates/screenshots/`; `updates` checks release notes now and helps confirm flagged facts; `workbook` makes the workbook. The build itself never opens a browser. Until the skill is built, `.claude/skills/deck-screenshots/` runs the screenshots steps. Design: `docs/skill-brief.md`.
- **Screenshots:** none captured yet. Walkthrough slides show a labelled empty frame (18 to 23 per deck) until the library exists. `templates/capture_screenshots.py` captures it on a signed-in trainer computer: guided the first time, automatic after that (`docs/screenshots.md`).
- **The skill:** `/training-deck-builder` is not built. Writing the slide spec from the Markdown is a manual step per deck until it is.
- **Weekly update check:** the workflow is ready; it starts once the repository is on GitHub. ChatGPT is still read by hand (`docs/update-check.md`).
- **201 sections marked "(written from outline)"** in `sources/_template/201.md` are new text and need a trainer's read before first delivery.
- **More source decks:** the latest trainer decks, especially any Gemini deck and any ChatGPT or Gemini 201, would strengthen those platform layers.

## Fonts

The fonts are in `templates/fonts/`: Alfabet, Space Mono, Instrument Serif and Montserrat. Install them to edit or build decks; `embed_fonts.ps1` embeds them in every deck so it presents correctly anywhere. Alfabet is licensed to AIRE, so keep this repository private and the font files inside AIRE.

## Where this lives

A private GitHub repository is the source of truth. Every change, from a trainer or the weekly update check, is a pull request that the training lead reviews and merges. 2 workflows run on GitHub:

- **Checks** (`.github/workflows/checks.yml`), on every pull request: `sources/check.py` and `templates/test_build.py` must pass.
- **Weekly update check** (`.github/workflows/update-check.yml`), every Monday: flags release-note entries that touch a fact and opens a pull request (`docs/update-check.md`).

Built decks (.pptx) are not committed. Rebuild one from its `deck.json`, or download it from a release.

## House style

UK English, dd/mm/yyyy, figures not words, no em dashes, no exclamation points outside prompts, no emoji. The builder enforces the dash, exclamation and emoji rules.
