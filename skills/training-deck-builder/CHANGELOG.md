# Changelog

All notable changes to this skill. Format follows Keep a Changelog. Newest first.

## [0.6.0] - 2026-12-11

### Added
- Every build writes a PDF beside the deck with all 7 AIRE fonts inside, for the client. A PDF without Alfabet is deleted and reported. `--no-pdf` skips it.
- Screenshot highlights: `capture_screenshots.py --add <id> <file> --highlight x0,y0,x1,y1` records what the step asks the reader to click. The build dims the rest and outlines the box in AIRE Orange. A box only applies to the capture it was drawn on.

### Changed
- `updates` separates likely changes (a model, a menu path, a feature of more than one word, or a change word such as renamed, replaces or retires) from passing mentions, which share only an everyday word with the course and go on one line. Entries no newer than a fact's last check are dropped. On today's ChatGPT notes: 3 likely changes and 6 mentions, from 11 flags.
- Speaker notes point to a prompt's place in the workbook instead of repeating the full prompt, so the workbook generator's leak check passes.
- Course content: the Claude skills, plugins and Microsoft 365 paths moved to the Plugins page (confirmed on screen and on the help page, 11/12/2026); ChatGPT Work models are GPT-6.2 Astra and Sol. 6 Claude screenshots retaken on the Team plan.

### Fixed
- 18 older screenshots showed the trainer's name, and 6 of the ChatGPT ones the Free plan label: names and plan labels are blurred. The ChatGPT screenshots were taken on a Free account and still need retaking on ChatGPT Business.
- A trainer's confirmed note now adds to a fact's note instead of replacing it.

## [0.5.3] - 2026-12-11

### Added
- `updates` reads release notes in the trainer's Chrome when the script cannot reach them, with no admin setting needed. `update_check.py --use-page <url> <file>` takes the page text Claude in Chrome saves and runs it through the same matching; it is kept for 2 days, so builds that day use it too. `--pages` lists every source and whether it has been read; `--terms <platform>` gives the terms and the `since` date for reading a page by web fetch where Chrome cannot hand it over.
- Every package records its version and release date. Every build prints them, and warns once a copy is over 30 days old.

### Fixed
- Model changes were never flagged: the check looked for the course's whole sentence ("GPT-6 Sol on paid plans and ...") instead of the model names. It now matches names and families, so "GPT-6.2" flags `name.models`.
- Short month names ("Dec 10, 2026") were not read as dates.
- ChatGPT goes through the same matching as the other platforms instead of a separate manual step. Claude's release notes moved to claude.com/changelog.

## [0.5.2] - 2026-12-11

### Fixed
- Confirming a fact, `status` and `import` crashed on Python 3.9, which is what macOS ships. Files are now written in a way 3.9 supports.
- `spec-format.md` told the skill to reach the facts with `../../sources/<platform>/facts.md` from `engagements/`. That path only exists inside the course, so a trainer's first real deck could not find its facts. It now says to write the absolute path to `<course>/sources/<platform>/facts.md`.

## [0.5.1] - 2026-12-11

### Added
- `help` command (`reference/help.md`): one plain page of every command, what it does and what the trainer gets back. Shown for `help`, "what can you do", or the skill called with nothing after it.

## [0.5.0] - 2026-12-11

### Added
- Every trainer can run `screenshots` and `updates`, with or without the repository, and gets the same result. Their captures, confirmed facts and release-note reports go to their own folder (`$AIRE_LOCAL`, default `~/.aire-training`), which every build reads ahead of the bundled course. A newer capture wins by date; a confirmed fact wins only while it is newer than the bundled one, so a release that carries it takes over again on its own.
- `course/sources/aire_local.py`: `confirm` records a fact seen on screen, including parts such as `by_plan.paid`; `export` zips the folder to send to the course owner; `import` brings an export back, for chat sessions where the folder lasts only for the conversation; `status` lists what is there.
- `tools/absorb_local.py`: the course owner folds a trainer's export into the course: newer screenshots, capture recipes, and confirmed facts written into `facts.md` with a change-log row. Then `check.py` runs.

### Fixed
- The package now carries the house rules: `SKILL.md` reads `<course>/CLAUDE.md`, which was missing from v0.4.0.
- The capture script and the update check no longer write into the bundled course, which is read only once installed.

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
