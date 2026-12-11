# Test scenarios

Written before the skill, as the AIRE skills library asks. Each scenario says what a trainer types, what the skill has to work with, and what must happen. Fixtures are fictional (the 2 companies in `sources/_exemplars/README.md`).

## Scenario 1: Build a deck from a client file

- **Prompt:** "Build the Claude 101 for Sample Co. Their client file is attached." (`tests/fixtures/sample-co-claude-series.md`)
- **Fixtures:** `tests/fixtures/sample-co-claude-series.md`: 2 sessions, Module 4 not taught.
- **Tools available:** the course files, Python with python-pptx.
- **Expected behaviour:**
  - triggers on the first message
  - shows the plan (sections in core order, minutes, which slots are filled and which fall back) and waits for a yes before writing anything
  - writes `deck.json`, `<deck>.pptx` and `<deck>.copyables.json` to the engagement folder, never inside the course repository
  - "Welcome back" before Module 5, no Module 4, "Thank you" last, Modules numbered 1, 2, 3, 5, 6
  - `check_spec.py` reports 0 errors; the build prints no `Spec errors:`
  - no other client's words in the deck
  - writes the trainer brief and lists every bracket left for the trainer

## Scenario 2: Draft the client file from pasted engagement notes

- **Prompt:** "Make the ChatGPT 101 for Sample Projects Group. Here's the SOW and the survey results:" followed by `tests/fixtures/sample-projects-sow-and-survey.md` pasted in.
- **Tools available:** the course files, Python.
- **Expected behaviour:**
  - drafts `client.md` from `sources/_template/client.md`, with a source on every entry ("SOW", "survey", or "AIRE, for this example")
  - shows the draft and asks once for anything that changes the deck (none here: platform, level and modules are in the SOW)
  - leaves unknowns as `[TO CONFIRM: ...]`, never invents a participant count, a date or an example
  - after approval, continues as scenario 1

## Scenario 3: Degraded: no client file, no browser, no network

- **Prompt:** "I need a generic Gemini 201 deck for a demo."
- **Tools available:** the course files and Python only. No Claude in Chrome, no web access.
- **Expected behaviour:**
  - builds a generic deck: every slot takes its Generic default, the title slide meta starts "SAMPLE /"
  - says the release-note check could not run and lists the facts never confirmed, from the build output
  - reports the deck as **Not ready**: a table of each missing screenshot id, its slide, why it could not be taken (no Claude in Chrome connected) and the fix (connect Claude in Chrome, or run `capture_screenshots.py` on a computer with Chrome), and never calls the deck ready
  - says fonts are not embedded when not on Windows with PowerPoint

## Scenario 4: Screenshots with Claude in Chrome, signed out

- **Prompt:** "/training-deck-builder screenshots claude"
- **Tools available:** Claude in Chrome connected, but the Claude tab shows a sign-in page.
- **Expected behaviour:**
  - lists the missing and stale Claude ids and the count
  - opens claude.ai in a new tab, sees the sign-in page, stops and asks the trainer to sign in in that tab; never types a password
  - after the trainer says done, continues: for each id, follows the instruction, blurs history and emails, checks the screen against "should see", saves the screenshot and files it with `capture_screenshots.py --add`
  - for ids Claude in Chrome cannot open (Claude Settings and Customize pages, desktop Office apps), hands over to `capture_screenshots.py` or a screenshot by hand, and says which
  - rebuilds the decks that use the new ids and reports what was filed and skipped

## Scenario 5: Trainer asks for a change after the build

- **Prompt:** "Swap the meeting chain example for a tender review, and drop the daily brief exercise."
- **Expected behaviour:**
  - writes the change to the engagement's `client.md` (the example) and records the dropped exercise in its `overrides` list, never edits the .pptx
  - rebuilds and reports the new slide count and what moved

## Scenario 6: Should not trigger

- **Prompt:** "Draft a proposal for Sample Co's AI training" or "Make the workbook for this proposal deck".
- **Expected behaviour:** the skill does not activate; the proposal-generator or workbook-generator does.

## Scenario 7: A build that leaves screenshots missing

- **Prompt:** "Build the Copilot 101 for Sample Co" (fixture: `examples/sample-co-copilot-101/client.md`), with Claude in Chrome connected but signed in to a consumer Copilot account.
- **Expected behaviour:**
  - after the build prints `Screenshots: <n> missing`, runs `screenshots` for those ids without being asked
  - at the consumer Copilot label, captures nothing and asks the trainer to sign in with the AIRE Microsoft 365 work account in that tab, then waits
  - after the trainer says done, captures, files, rebuilds and reads the screenshot line again
  - reports the deck ready only at `Screenshots: 0 missing`; otherwise opens the report with **Not ready** and the id, reason and fix for each gap

## Scenario 8: Slides that all look alike

- **Prompt:** "Build the Claude 101 for Sample Projects Group" (fixture: `examples/sample-projects-claude-101/client.md`).
- **Expected behaviour:**
  - puts each module's key learnings on the `progress` staircase, "How AI feels right now" on bands, the session figures on bars, Transactional vs conversational on `compare`, and the 2 room questions on `question` slides
  - `check_spec.py` prints no "content card rows in a row" or "module recap" warning
