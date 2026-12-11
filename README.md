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

## Where the course content is

The root `101.md` and `201.md` are short on purpose: they hold the agenda only (sections, order, outcomes and exercise minutes). The full course, every slide, prompt, exercise and talk track, is in the shared content:

| To read or change | Open |
|---|---|
| The AI 101 agenda | [`course/101.md`](course/101.md) (68 lines) |
| The AI 101 slides, prompts and exercises | [`course/sources/_template/101.md`](course/sources/_template/101.md) (745 lines) |
| The AI 201 agenda | [`course/201.md`](course/201.md) (70 lines) |
| The AI 201 slides, prompts and exercises | [`course/sources/_template/201.md`](course/sources/_template/201.md) (704 lines) |
| What changes on one platform | `course/sources/<platform>/101.md` and `201.md`, for example [`course/sources/claude/101.md`](course/sources/claude/101.md) |
| Feature names, menu paths and limits | `course/sources/<platform>/facts.md`, for example [`course/sources/claude/facts.md`](course/sources/claude/facts.md) |

Change the course in these files, never in a built deck: every deck is rebuilt from them.

## What is in this pack

| Path | What it holds |
|---|---|
| `101.md`, `201.md` | The core courses: agenda front to back, outcomes, what each section covers, exercise minutes. Every platform and client deck inherits them. |
| `sources/_template/` | The shared content: `101.md` (11,960 words, 39 prompts) and `201.md` (10,078 words, 58 prompts), with every slide, prompt, exercise, talk track and client example slot. Blank `facts.md` and `client.md` to copy. |
| `sources/<platform>/` | Claude, Copilot, ChatGPT and Gemini: the platform layer for each course (`101.md`, `201.md`) and `facts.md` (every fact the vendor can change, with source and check date). `sources/check.py` checks every layer. |
| `templates/` | The style guide in code: `build_deck.py`, the training look, the design system's logos and orbs, `embed_fonts.ps1`, and a test deck. See `templates/README.md`. |
| `examples/` | 4 AI 101 decks, one per platform, all for the 2 fictional companies in `sources/_exemplars/`: Sample Projects Group on Claude and on ChatGPT, Sample Co on Copilot and on Gemini. Each folder has the client file, the slide spec and a short README. No real client appears anywhere in this repository: `tools/lint_content.py` checks every tracked file against a private client register. |
| `docs/` | `rehydration.md` (how a deck is rebuilt from the layers), `decisions.md` (how the builder works and why), `update-check.md` (the weekly release-notes check) and `screenshots.md` (naming and capture rules). |

## Platform coverage

| Platform | Facts | Checked | 101 layer | 201 layer |
|---|---|---|---|---|
| Claude | 36 | 27 | 894 words | 643 words |
| Copilot | 41 | 13 | 2,049 words, 12 prompts | 703 words |
| ChatGPT | 26 | 20 | 755 words, 4 prompts | 519 words |
| Gemini | 22 | 16 | 672 words | 697 words, 1 prompt |


## Installing it

Trainers upload 1 file. They do not clone this repository.

1. Build the package: `python tools/build_skill.py`. It writes `dist/training-deck-builder-v<version>.zip`, with the whole course inside it at `course/`.
2. In claude.ai: **Customize > Skills > + > Create skill > Upload a skill**, and choose that zip.
3. To give it to someone else, use **Share** on the skill, or ask an owner to provision it for the organisation.

That is everything. The skill finds the course beside its own `SKILL.md`, so there is no clone, no repository access and no setup beyond Python with `python-pptx`, `PyYAML` and `lxml`.

`python tools/build_skill.py --lean` writes a 27KB package without the course, for anyone who already works from a clone. With that one, set `AIRE_COURSE` to the folder holding `101.md` or work inside the clone.

Updating a trainer means building a new package and uploading it as a new version. The `.claude-plugin/` manifests are left in place for the day an owner wants to sync this repository as a marketplace instead, which updates everyone on a push.

Decks are written to `engagements/<deck>/` in the trainer's own working folder, never inside the skill.

## Screenshots and release notes, for every trainer

Every trainer can run `screenshots` and `updates`, with or without access to this repository, and it works the same for all of them. What they capture or confirm goes to their own folder (`$AIRE_LOCAL`, default `~/.aire-training`), and every deck they build uses it straight away.

To give it to every trainer:

1. The trainer exports it: the skill offers `aire_local.py export`, which writes 1 zip. In a claude.ai chat that folder lasts only for the conversation, so the skill hands over the zip at the end.
2. The course owner folds it in: `python tools/absorb_local.py <zip>` (add `--dry-run` to see what would change). Newer screenshots, capture recipes and confirmed facts go into the course, with a change-log row for each fact.
3. Review the diff, commit, run `python tools/build_skill.py` and upload the new version.

A trainer's own copy steps aside by itself once a release carries the same or a newer confirmation.

## Building a deck

1. Copy `sources/_template/client.md` and fill it from the client's proposal, SOW, discovery call and pre-survey.
2. Write the slide spec from the layers, in the order `docs/rehydration.md` sets out: core agenda, shared content, platform layer, facts, client file. The examples show the result.
3. Build: `python course/templates/build_deck.py deck.json out.pptx`. The build lists every unchecked fact and missing screenshot.
4. Embed fonts (Windows with PowerPoint): `powershell -ExecutionPolicy Bypass -File course/templates/embed_fonts.ps1 out.pptx`.
5. Make the workbook pack with the workbook-generator skill. Give it the built .pptx and the `.copyables.json` written beside it, which holds every prompt in full. Slides show an excerpt of long prompts, and the generator never reads speaker notes, so without this file the workbook has no full prompts. Pass it to `wb_kit.py draft`, `lint` and `build` and to `check_pack.py` as `--copyables`.

The look blends the 2 newest delivered decks: dark slides, Alfabet, orange labels, cream slides for the platform tour and prompting, and the design system's logo and orbs.

## Open items

- **Facts to confirm on screen:** 9 Claude, 6 ChatGPT, 28 Copilot, 6 Gemini. The builder lists every unchecked fact a deck uses.
- **Running it from a skill.** The `/training-deck-builder` skill is a Claude Code skill, run in the Claude desktop app on a trainer's computer. Every step works there: building (`build_deck.py`), the deck check (`update_check.py --deck`), screenshot capture (Chrome, started in the background; the trainer presses F9 in the browser window), and font embedding (`embed_fonts.ps1`, needs PowerPoint on Windows). A claude.ai cloud skill could build decks and run the checks, but not capture screenshots (no signed-in browser) or embed fonts (no PowerPoint). The workbook-generator stays a claude.ai skill and takes the built deck and its `.copyables.json`.
- **4 commands in one skill** (`.claude/skills/training-deck-builder/`, built 07/12/2026). `/training-deck-builder <request>` builds a deck; `screenshots` takes them in Claude in Chrome in the trainer's signed-in Chrome, stops for the trainer at any sign-in page, falls back to `capture_screenshots.py` (Chrome or Edge) for pages Claude in Chrome cannot open, and files them in `templates/screenshots/`; `updates` checks release notes now, reads ChatGPT's in the built-in browser and helps confirm flagged facts; `workbook` makes the workbook. The build itself never opens a browser. Design: `docs/skill-brief.md`. In the AIRE skills-library format (Purpose to Anti-patterns, CHANGELOG, CREDITS, 6 test scenarios); `python tools/build_skill.py` checks the rules and writes `dist/training-deck-builder-v<version>.zip` for the library.
- **Screenshots:** 40 of 40 ids captured. In the examples, steps on screens a personal account cannot show (Claude Settings, Microsoft 365, business plans) are Do this / You should see compare slides until a business account captures them. A walkthrough slide shows a labelled empty frame until its id is captured, and the build prints `Screenshots: <n> missing`: the skill treats any gap as not ready and runs `screenshots` straight away. `templates/capture_screenshots.py` captures it on a signed-in trainer computer: guided the first time, automatic after that (`docs/screenshots.md`).
- **The skill:** built and tested on a new client (07/12/2026). It writes the slide spec from the layers (`reference/writing-the-spec.md`), checks it with `scripts/check_spec.py` before every build, and compares a rebuild with a committed spec with `scripts/compare_spec.py`. Acceptance tests 2 to 5 in `docs/skill-brief.md` are still to run.
- **Weekly update check:** the workflow is ready; it starts once the repository is on GitHub. ChatGPT is still read by hand (`docs/update-check.md`).
- **201 sections marked "(written from outline)"** in `sources/_template/201.md` are new text and need a trainer's read before first delivery.
- **More source decks:** the latest trainer decks, especially any Gemini deck and any ChatGPT or Gemini 201, would strengthen those platform layers.

## Fonts

The fonts are in `course/templates/fonts/`: Alfabet, Space Mono, Instrument Serif and Montserrat. Install them to edit or build decks; `embed_fonts.ps1` embeds them in every deck so it presents correctly anywhere. Alfabet is licensed to AIRE, so keep this repository private and the font files inside AIRE.

## Where this lives

A private GitHub repository is the source of truth. Every change, from a trainer or the weekly update check, is a pull request that the training lead reviews and merges. 2 workflows run on GitHub:

- **Checks** (`.github/workflows/checks.yml`), on every pull request: `sources/check.py` and `templates/test_build.py` must pass.
- **Weekly update check** (`.github/workflows/update-check.yml`), every Monday: flags release-note entries that touch a fact and opens a pull request (`docs/update-check.md`).

Built decks (.pptx) are not committed. Rebuild one from its `deck.json`, or download it from a release.

## House style

UK English, dd/mm/yyyy, figures not words, no em dashes, no exclamation points outside prompts, no emoji. The builder enforces the dash, exclamation and emoji rules.
