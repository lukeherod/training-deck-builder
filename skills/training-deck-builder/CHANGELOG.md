# Changelog

All notable changes to this skill. Format follows Keep a Changelog. Newest first.

## [0.4.0] - 2026-12-11

### Changed
- Installed as a skill, not a plugin. The packaged skill carries the whole course at `course/` beside `SKILL.md`, so a trainer uploads 1 file and builds straight away, with no clone and no repository access.
- The Connector check finds the course in a set order (`$AIRE_COURSE`, `course/` beside the skill, `${CLAUDE_PLUGIN_ROOT}/course`, then the working folder) and says which one it used. If none holds `101.md` it stops and says the course is missing, rather than carrying on with a partial one.
- `tools/build_skill.py` writes the course into the zip. `--lean` leaves it out for anyone working from a clone.

## [0.3.0] - 2026-12-11

### Changed
- Shipped as a plugin from the AIRE marketplace repository instead of an uploaded skill, so a push to the default branch updates every trainer.
- The whole course travels with the plugin at `${CLAUDE_PLUGIN_ROOT}/course`: layers, facts, templates, fonts and the 40 screenshots. No clone and no repository access. The Connector check's repository step is replaced by a working-folder step, because the plugin folder is managed by the sync and must not be written to.
- Builds go to `engagements/<deck>/` under the trainer's working folder, never inside the plugin.

## [0.2.1] - 2026-12-11

### Fixed
- `updates` reported a false all-clear. `sources/update_check.py` counted only flagged entries, so a run where every vendor page failed printed `0 flagged` and wrote no report. It now prints `INCOMPLETE: <n> of <m> release-note pages could not be read`, lists each one, writes the report with that warning at the top, and raises a GitHub annotation in the weekly workflow.
- A malformed release-note feed crashed the whole run, because parsing sat outside the error handling. A feed that cannot be parsed is now reported like an unreachable page, and the other platforms still get checked.

### Added
- Connector check: the repository setup a trainer needs when the skill is installed from the skills library, and a `git pull` before each build.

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
