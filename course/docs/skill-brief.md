# Skill brief: /training-deck-builder

The design for the main skill (29/11/2026). Built 07/12/2026 in `.claude/skills/training-deck-builder/`. Changed in the build: screenshots use Claude in Chrome first, with `capture_screenshots.py` for pages it cannot open; client files and built decks go to `engagements/<slug>/` or the Drive folder, never the repository; the skill can draft `client.md` from the SOW and survey, and writes a trainer brief.

## Purpose

One skill for everything a training deck needs, through 4 commands:

| Command | Does |
|---|---|
| `/training-deck-builder <request>` | From a client's training request to a deck a trainer can deliver: "Claude 101 for <client>, 2 sessions" gives a built .pptx with fonts, its prompts file for the workbook, and a short list of what to check before delivery. |
| `/training-deck-builder screenshots [platform or id]` | Takes missing or stale screenshots with Claude in Chrome and files them in the library. |
| `/training-deck-builder updates` | Checks the release notes now, lists the facts they may change, and helps confirm them on screen and update `facts.md`. |
| `/training-deck-builder workbook <deck>` | Makes the workbook for a built deck with the workbook-generator. |

A request with no command word is a build. The build ends by offering the other 3 when they apply.

## Where it runs

A **Claude Code skill**, run in the Claude desktop app on a trainer's Windows computer with this repository checked out. Font embedding needs PowerPoint on Windows. The build never opens a browser: screenshots come from the library, and missing ones are listed for the `screenshots` command. Only `screenshots`, and `updates` when a fact needs a look on screen, use Claude in Chrome. Each command works on its own, so a trainer without Claude in Chrome can still build.

Draft trigger description:

> Builds AIRE training decks (AI 101 or 201, on Claude, ChatGPT, Copilot or Gemini) from the course Markdown, the platform facts and the client's file, and keeps them current: takes the deck screenshots with Claude in Chrome, checks release notes for changed features, and makes the workbook. Use when someone asks for a training deck, a 101 or 201 for a client, to rebuild a deck, to update or take deck screenshots, to check release notes or platform updates, or to make a deck's workbook.

## Inputs

| Input | Where | Required |
|---|---|---|
| Platform and level | The request | Yes |
| `client.md` | The engagement's folder in the AIRE Drive. Start from `sources/_template/client.md` | Yes; without it, a generic deck with exemplar examples labelled as samples |
| Screenshot library | `templates/screenshots/` in this repository, read by default (`docs/screenshots.md`) | Comes with the repository; missing ids keep a labelled frame |
| Client logo | The engagement's folder | No |

## Workflow

1. **Intake.** Read the request and `client.md`: platform, level, modules, sessions and timings, plan or licence, example slots. Ask once for anything missing.
2. **Plan gate.** Show the agenda (sections in core order, minutes, which client examples fill which slots, which slots fall back), then wait for a yes.
3. **Write the spec.** Combine the layers exactly as `docs/rehydration.md` steps 1 to 6 set out, into `deck.json` in the engagement's working folder. This is the only new logic in the skill. Rules: core order, platform `units.drop`/`units.hide`, availability rules from facts, platform material before each section's key learnings slide, `{{facts.*}}` keys left in the spec (the builder resolves them), `full_prompt` on every excerpted prompt, `screenshot` ids from the layers, never a client name outside the client's own slots.
4. **Build.** `python templates/build_deck.py deck.json <deck>.pptx`. It prints the facts to confirm, missing screenshots and the check-before-delivery list, and writes `<deck>.copyables.json`.
5. **Fonts.** `powershell -ExecutionPolicy Bypass -File templates/embed_fonts.ps1 <deck>.pptx`.
6. **Report.** Slide count, the check-before-delivery list, missing screenshots, unconfirmed facts. Offer `screenshots` for missing ones, `updates` for flagged facts, and `workbook` for the deck.

## Screenshots: `/training-deck-builder screenshots`

The steps of `.claude/skills/deck-screenshots/SKILL.md`, moved into the skill as `reference/screenshots.md` when it is built (that file is tested; the separate skill then goes).

1. List what is needed: `python templates/capture_screenshots.py --list --json` (ids missing or stale, or the platform or ids named).
2. In Claude in Chrome, for each id: open its start page, follow its instruction, blur chat history and emails, check the screen against "should see", take the screenshot, file it with `--add <id> <image>`.
3. Skip and report: ids that need a plan the account lacks, a client's files, or creating something in the account; screens that no longer match their slide (the fact may be out of date, so record it in `facts.md`).
4. Commit the new files in `templates/screenshots/` and push. A second person checks them before the next build.

Without Claude in Chrome: `templates/capture_screenshots.py` on a capture computer records each id once and replays it weekly (`docs/screenshots.md`).

## Release notes: `/training-deck-builder updates`

The weekly GitHub workflow already runs the same check every Monday and opens a pull request (`docs/update-check.md`). This command is for checking now, or working through that pull request.

1. Run `python sources/update_check.py` (all platforms, or the one named). It lists each release-note entry that names a fact the decks use. ChatGPT's notes are read in Claude in Chrome, because its site blocks scripts.
2. List open pull requests from the weekly check (`gh pr list`), and say which facts each one flags.
3. For each flagged fact: say what changed and which decks use it, look at the screen in Claude in Chrome where the person has a login, then update `facts.md` (value, `checked` date, note, change log row) on the pull request's branch.
4. Rebuild the decks that use a changed fact and report anything that no longer fits (for example a slide line over its limit). Take any screenshot it affects with `screenshots`.
5. Never merge. The training lead reviews and merges.

## Workbook: `/training-deck-builder workbook <deck>`

1. Find `<deck>.pptx` and `<deck>.copyables.json` (build first if either is missing).
2. Run the workbook-generator skill on the deck with `--copyables <deck>.copyables.json`. It is an organisation skill and stays unchanged.
3. In its draft, delete any `p-sNN` prompt it lifts from a slide excerpt: the copyable with the full text is already there. Run its lint and report the result.

## Acceptance tests

Before the skill is used for a client:

1. Rebuild each of the 4 examples from its `client.md` and compare with its committed `deck.json`: same sections in the same order, same prompts (`.copyables.json` identical), same screenshot ids, slide count within 2.
2. Build a generic deck (no `client.md`) for each platform and level: 8 decks, all building, every slot either filled from an exemplar or marked.
3. Build the first 201 deck and have a trainer review it, including the sections marked "(written from outline)".
4. `python sources/check.py`, `templates/test_build.py` and `templates/test_capture.py` pass, and the workbook-generator's lint passes on every built deck with its `.copyables.json`.
5. `screenshots` files one new screenshot for a missing id and the next build uses it; `updates` lists the same flagged facts as the last weekly pull request; `workbook` makes a workbook that passes lint.

## Tested so far (29/11/2026)

- The 4 example decks build. With the screenshot library, captured screenshots replace their frames.
- The screenshot library, in the repository at `templates/screenshots/`, holds all 40 ids the example decks use (07/12/2026). Steps on screens the demonstration accounts could not show are "Do this / You should see" compare slides in the examples. Those screens need a paid ChatGPT plan, settings pages Claude in Chrome cannot open, a client's own files (in-app ids), or creating a project, notebook, workspace or agent in the account. About 25 MB per full set, so size is no concern.
- Capturing confirmed 4 Gemini facts on screen (3 changed: Settings is now labelled Settings, Deep Research moved under More tools, and the models are now 4 Hydrogen, 4 Neon and 4 Carbon), found Gemini's instructions and saved info missing on a Workspace account, and found Copilot's Agents list differs from the slide. Each platform's `facts.md` records it.
- The 201 content includes the Drive material up to 29/11/2026, including a Copilot 101-201 and a set of planning decisions from 2 delivered engagements. Its modules marked "(written from outline)" still need the trainer review in acceptance test 3.
- The workbook-generator's draft and lint pass on all 4 with their `.copyables.json`.
- The deck check runs on every build and in the Checks workflow; the weekly update check opens pull requests on GitHub.
