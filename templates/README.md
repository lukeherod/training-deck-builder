# Training deck master template

The master for every AIRE 101 and 201 deck. It is code, not a .pptx to copy: `build_deck.py` draws each slide to the same positions every time, so every deck comes out identical in look and only the words change.

**Look.** The default, `training`, blends the 2 newest delivered decks: from the newest delivered deck, ink ground, Alfabet Bold 28 pt headers and Alfabet Light body in #FFFEFB, Space Mono 12 pt orange (#DF6F2C) labels, Alfabet Light body, Alfabet Black on title and section slides with the module name in orange, and cream slides (`"tone": "cream"`, design system Cream #F9E7C0 with ink text, magenta labels, off-white cards and an ink takeaway bar, no orb) as the newest deck uses for the platform tour and prompting; from the classic deck, the Instrument Serif client line on the title slide and orbs on about 1 in 5 body slides. Section slides alternate the dome and the corner orb. `classic` keeps the older Arial and gold look; `design-system` keeps white body slides.

```
sources/<platform>/101.md + facts.md  ->  slide spec (JSON, internal)  ->  build_deck.py  ->  .pptx
```

The middle step is the future `/training-deck-builder` skill's job: Claude reads a module, resolves `{{facts.*}}`, picks a layout per point and writes the spec. The spec is a build file only; people edit the Markdown.

## Files

| File | What it is |
|---|---|
| `build_deck.py` | The builder. `python build_deck.py spec.json out.pptx`. Needs python-pptx. |
| `master.json`, `AIRE_Training_Master.pptx` | One example of every layout, with [placeholders]. The visual master. |
| `test/claude-101-module-3.json` | Test spec: Claude 101 Module 3, 10 slides. |
| `embed_fonts.ps1` | Re-saves built decks from PowerPoint with their fonts embedded: `powershell -ExecutionPolicy Bypass -File embed_fonts.ps1 deck.pptx`. Run it after every build; a rebuild writes the deck without them.. It registers the fonts in `fonts/` first and warns if a deck ends up with none embedded: copied fonts are invisible to PowerPoint until registered, and it then embeds nothing without saying so. |
| `test_build.py` | Self-check: the spec checks catch bad input, and both specs build. |
| `capture_screenshots.py` | Captures the screenshot library in a signed-in Chrome on a trainer's computer: records a trainer's clicks the first time, then replays them with no one at the keyboard (`--auto`). See `../docs/screenshots.md`. |
| `screenshots.yaml` | The capture recipes: where each platform starts and the clicks that reach each screenshot. Written by `capture_screenshots.py`, shared through the repository. |
| `test_capture.py` | Self-check for the capture script: records, replays and captures on a local page (needs Chrome and `pip install playwright`). |
| `assets/` | Primary logo (white and dark), dome and corner orbs: the design system's own files, unchanged. |
| `fonts/` | Alfabet Black, Bold, Regular and Light (the default look), and every face the classic look uses: Space Mono Regular and Bold, Instrument Serif (from the design system), Montserrat Regular (downloaded 18/11/2026 from the official repository, github.com/JulietaUla/Montserrat, SIL Open Font License in `Montserrat-OFL.txt`). Arial ships with Windows and macOS. |

## Layouts

The design system's 10 slide layouts, minus Chart, plus `prompt` and 4 layouts from the newest client decks (`statement`, `question`, `progress`, `compare`). Field details for all 14: `.claude/skills/training-deck-builder/reference/spec-format.md`.

| Layout | Use in a course | Fields |
|---|---|---|
| `title` | First slide | headline, sub, meta, client_logo (optional) |
| `section` | Module opener, break | label, headline, sub, footer |
| `content` | Default body slide: 2 to 4 cards. With no `style`, card rows take 4 designs in turn (`cards`, `list`, `feature`, `columns`); `bands` (3 cards) and `grid` (4 cards) on request | eyebrow, header, cards[{title, body, number}], style, takeaway |
| `prompt` | A copy-ready prompt from a ```` ```prompt ```` block, verbatim | eyebrow, header, label (`Prompt / <id>`), prompt, full_prompt (required when the prompt is an excerpt; goes in the speaker notes), takeaway |
| `steps` | A process, 3 to 6 steps | eyebrow, header, steps[{title, body, output}], takeaway |
| `table` | Agenda, comparison, "line to add" tables | eyebrow, header, columns, rows, widths, highlight |
| `timer` | On screen during an exercise | eyebrow, header, time, tasks (1 to 3) |
| `walkthrough` | One click of a how-to, on a screenshot | eyebrow, header, step, instruction, screenshot (an id), callout, note |
| `stat` | 2 to 4 sourced figures | eyebrow, header, dek, stats[{figure, label, risk}], takeaway, source (required) |
| `handout` | Challenge cards, design sheets | eyebrow, header, dek, fields[{label, body, risk}], format, takeaway |
| `statement` | A line to the room, a reset, a break | eyebrow, statement, sub |
| `question` | A question to the room, in a speech bubble | header (optional), question, sub |
| `progress` | Module recap on the "You are here" staircase | eyebrow, header, learnings (2 to 4) |
| `compare` | Before and after, with an arrow | eyebrow, header, left{label, title, body}, right{...}, takeaway |

Every slide also takes `footer` (left footer text), `notes` (speaker notes: talk track and facilitation) and `hidden`.

**Not built yet:** a native PowerPoint chart (`stat` with `"chart": "bars"` covers the session figures). `prompt` is not in the design system; it is the content layout with one full-width card. Kept as a training layout (`../docs/decisions.md`).

## What the builder enforces

- The same positions, sizes, colours and fonts on every slide; the design system's logo and orb files.
- The PowerPoint theme set to the design system's colour table, so anything a trainer adds starts on brand.
- The spec fails to build on: an em dash, an en dash or exclamation point (outside prompts), an emoji, an unresolved `{{facts.*}}`, text over its character limit (looked up by the list a field sits in, so step titles, timer tasks, stat labels and handout fields get their own limits), an excerpted prompt with no `full_prompt`, or a card or step count outside the layout's range.

## Notes

- **Look.** Training decks blend the newest delivered deck and the classic deck (`../docs/decisions.md`, 3). Mark Module 2 and Module 3 body slides `"tone": "cream"`, as the newest deck does; the 4 examples and `test/claude-101.json` do.
- **Fonts.** Alfabet (Black, Bold, Regular, Light), Space Mono and Instrument Serif are in `fonts/`. Alfabet is licensed to AIRE: keep this repository private and never share the font files outside AIRE. Decks are saved with them embedded (`embed_fonts.ps1`, Windows and PowerPoint), so they show correctly on machines without the fonts. PowerPoint embeds only the characters each deck uses, which is enough to present; anyone editing the text needs the fonts in `fonts/` installed. Arial is not embedded, as every machine has it.
- **Orbs on body slides.** In the default and `classic` looks: most body slides have none, and a random orb never lands on a slide with a takeaway bar. About 1 in 5 gets one, never closer than 3 slides apart, in either bottom corner, at a varying size and sink, using both the corner orb and the dome. The choice is seeded from the deck's first slide, so a rebuild gives the same deck. Force one per slide with `"orb": "corner-right"` (or `corner-left`, `dome-right`, `dome-left`), or none with `"orb": false`. The footer text and takeaway bar move clear of it. Left-corner orbs are the design system's files mirrored, as the classic deck does.
- **Screenshots.** Cropped panels from the library in `templates/screenshots/`, and a stale capture warns rather than blocks. `walkthrough` takes a screenshot id and looks for `screenshots/<id>.png`, or the newest file in `screenshots/<id>/` (a spec's `"screenshots"` folder overrides); the naming rule is in `../docs/screenshots.md`. With no file, it draws an empty frame named for the capture still needed, and the build prints every missing id.
- **Workbook.** Not part of this master. The workbook-generator skill takes the built .pptx and the `.copyables.json` the build writes beside it (every presented prompt, whole, with its slide). Pass that file as `--copyables`.
