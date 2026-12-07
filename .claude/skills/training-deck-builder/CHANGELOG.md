# Changelog

All notable changes to this skill. Format follows Keep a Changelog. Newest first.

## [0.2.0] - 2026-12-07

### Added
- 4 layouts from the newest client decks: `statement`, `question` (speech bubble), `progress` (the "You are here" staircase for module recaps) and `compare` (before and after with an arrow).
- Plain content slides rotate through 4 card designs (`cards`, `list`, `feature`, `columns`), so no 2 card rows in a row look the same.
- Options on existing layouts: content `bands` and `grid`, stat `bars`, prompt `spotlight`.
- `check_spec.py` warns on a module recap not on `progress` and on 4 or more rows forced to `cards` in a row. Variety rules in `reference/writing-the-spec.md`.
- Workflow step 6: missing screenshots block the deck. The skill runs `screenshots` at once, asks the trainer to sign in or switch account when a capture is blocked, retries, and reports **Not ready** with the id, reason and fix for any gap left.
- Scenarios 7 and 8.

### Changed
- Breaks are `statement` slides ("Short break.") instead of section slides.

## [0.1.0] - 2026-12-07

### Added
- Build workflow: intake, client file, plan gate, spec, `check_spec.py`, build, fonts, trainer brief.
- Drafts `client.md` from a SOW, proposal or survey, with a source on every entry and `[TO CONFIRM: ...]` for gaps.
- Stage 2 change requests go to `client.md` or its `overrides`, then a rebuild.
- `screenshots` command: Claude in Chrome first, with sign-in hand-off to the trainer; `capture_screenshots.py` (Chrome or Edge) for screens Claude in Chrome cannot open; files by hand for desktop apps.
- `updates` command: weekly release-note check, ChatGPT read in the browser, facts changed only when confirmed on screen.
- `workbook` command: hands the built deck to workbook-generator.
- `check_spec.py` reads the private client register, so no other client's name reaches a deck.
- 6 test scenarios and 2 fictional fixtures.
- Client file template: module minutes, breaks, overrides, a Session section for SOW and survey facts, an exemplar source and a YAML quoting note. Found by a full run of scenario 2.
