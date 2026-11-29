# Skill brief: /training-deck-builder

The design for the main skill, final and ready to build (29/11/2026). Everything it calls already exists and is tested; the skill itself is not written yet.

## Purpose

One command, from a client's training request to a deck a trainer can deliver: "Claude 101 for <client>, 2 sessions" gives a built .pptx with fonts, its prompts file for the workbook, and a short list of what to check before delivery.

## Where it runs

A **Claude Code skill**, run in the Claude desktop app on a trainer's Windows computer with this repository checked out. Font embedding needs PowerPoint on Windows. The skill never opens a browser: screenshots come from the library, and missing ones are listed for the separate `deck-screenshots` skill or the capture computer (`docs/screenshots.md`).

Draft trigger description:

> Builds an AIRE training deck (AI 101 or 201, on Claude, ChatGPT, Copilot or Gemini) from the course Markdown, the platform facts and the client's file, then hands it to the workbook-generator. Use when someone asks for a training deck, a 101 or 201 for a client, or to rebuild a deck after content, facts or screenshots change.

## Inputs

| Input | Where | Required |
|---|---|---|
| Platform and level | The request | Yes |
| `client.md` | The engagement's folder in the AIRE Drive. Start from `sources/_template/client.md` | Yes; without it, a generic deck with exemplar examples labelled as samples |
| Screenshot library | The shared library folder (`--library`, see `docs/screenshots.md`) | No; missing ids keep a labelled frame |
| Client logo | The engagement's folder | No |

## Workflow

1. **Intake.** Read the request and `client.md`: platform, level, modules, sessions and timings, plan or licence, example slots. Ask once for anything missing.
2. **Plan gate.** Show the agenda (sections in core order, minutes, which client examples fill which slots, which slots fall back), then wait for a yes.
3. **Write the spec.** Combine the layers exactly as `docs/rehydration.md` steps 1 to 6 set out, into `deck.json` in the engagement's working folder. This is the only new logic in the skill. Rules: core order, platform `units.drop`/`units.hide`, availability rules from facts, platform material before each section's key learnings slide, `{{facts.*}}` keys left in the spec (the builder resolves them), `full_prompt` on every excerpted prompt, `screenshot` ids from the layers, never a client name outside the client's own slots.
4. **Build.** `python templates/build_deck.py deck.json <deck>.pptx`. It prints the facts to confirm, missing screenshots and the check-before-delivery list, and writes `<deck>.copyables.json`.
5. **Fonts.** `powershell -ExecutionPolicy Bypass -File templates/embed_fonts.ps1 <deck>.pptx`.
6. **Report.** Slide count, the check-before-delivery list, missing screenshots (offer the `deck-screenshots` skill), unconfirmed facts.
7. **Workbook hand-off.** Give the person the .pptx and `.copyables.json` for the workbook-generator (`--copyables`), and say to delete any `p-sNN` duplicate prompt it lifts from a slide excerpt.

## Not in the skill

- Screenshots: `deck-screenshots` skill (Claude in Chrome) or `templates/capture_screenshots.py` (capture computer).
- Release notes: the weekly GitHub workflow opens pull requests; every build and every push also checks each deck (`docs/update-check.md`).
- The workbook: the workbook-generator skill, unchanged.

## Acceptance tests

Before the skill is used for a client:

1. Rebuild each of the 4 examples from its `client.md` and compare with its committed `deck.json`: same sections in the same order, same prompts (`.copyables.json` identical), same screenshot ids, slide count within 2.
2. Build a generic deck (no `client.md`) for each platform and level: 8 decks, all building, every slot either filled from an exemplar or marked.
3. Build the first 201 deck and have a trainer review it, including the sections marked "(written from outline)".
4. `python sources/check.py`, `templates/test_build.py` and `templates/test_capture.py` pass, and the workbook-generator's lint passes on every built deck with its `.copyables.json`.

## Tested so far (29/11/2026)

- The 4 example decks build. With the screenshot library, captured screenshots replace their frames.
- The default screenshot library holds 37 of the 82 ids the decks use (29/11/2026): 7 Claude, 9 ChatGPT, 11 Gemini, 10 Copilot (some ids share one screenshot). The other 45 need a paid ChatGPT plan, settings pages Claude in Chrome cannot open, a client's own files (in-app ids), or creating a project, notebook, workspace or agent in the account. About 25 MB per full set, so size is no concern.
- Capturing confirmed 4 Gemini facts on screen (3 changed: Settings is now labelled Settings, Deep Research moved under More tools, and the models are now 4 Hydrogen, 4 Neon and 4 Carbon), found Gemini's instructions and saved info missing on a Workspace account, and found Copilot's Agents list differs from the slide. Each platform's `facts.md` records it.
- The 201 content includes the Drive material up to 29/11/2026, including the Stand Forestry Copilot 101-201 and the WV Tech planning decisions (`research/latest-decks.md`). Its modules marked "(written from outline)" still need the trainer review in acceptance test 3.
- The workbook-generator's draft and lint pass on all 4 with their `.copyables.json`.
- The deck check runs on every build and in the Checks workflow; the weekly update check opens pull requests on GitHub.
