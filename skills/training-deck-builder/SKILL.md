---
name: training-deck-builder
description: Builds AIRE AI 101 and 201 training decks (.pptx) on Claude, ChatGPT, Copilot or Gemini, and their screenshots, release-note checks and workbooks. Use for any client training deck.
metadata:
  version: 0.6.0
  category: DELIVERY
  owner: luke
dependencies:
  python: [python-pptx, pyyaml, lxml, pillow, certifi]
---

# AIRE training deck builder

## Purpose

Turns the course Markdown, the platform facts and one client's file into a branded .pptx deck, with its copyable prompts, a trainer brief and a check-before-delivery list. 3 helper commands keep the decks current: `screenshots`, `updates` and `workbook`. `help` explains all of them in plain words.

The course is the source of truth: the bundled copy, with the trainer's own confirmed facts and screenshots laid over it. Read the layers fresh every time, never from memory or an old deck. Client material never enters the repository: it lives in the engagement's Drive folder or in `engagements/<deck>/`, which git ignores.

Routing:

| The request | Do |
|---|---|
| A deck: "Claude 101 for <client>", "rebuild the deck", any other request with no command word | **Workflow**, below |
| `screenshots [platform or id]`, "take the missing screenshots" | `reference/screenshots.md` |
| `updates`, "check release notes", "has anything changed on Copilot" | `reference/updates.md` |
| `workbook <deck>`, "make the workbook" | `reference/workbook.md` |
| `help`, "what can you do", "how does this work", or the skill called with no request at all | `reference/help.md`: show its page exactly as written |

## Inputs

| Input | Where it comes from | Required |
|---|---|---|
| Platform and level (101 or 201) | The request or the SOW | Yes |
| Client file (`client.md`) | Engagement Drive folder or `engagements/<slug>/`. Drafted by this skill from the SOW, proposal and survey when there is none | No: no file gives a generic deck |
| SOW, proposal, pre-survey, discovery notes | Pasted, attached or in the engagement Drive folder | No |
| Course layers | `<course>`: bundled with the skill, read only | Yes |
| The trainer's own screenshots and confirmed facts | `<local>`, read ahead of `<course>` | No |
| Change requests after the build | The trainer, in chat | No |

## Connector check

Before starting, check what is available and say what will be skipped:

- **Python with python-pptx, PyYAML and lxml (required).** `<python>` below means `.venv/bin/python` when it exists, otherwise `python3`. Missing packages: `<python> -m pip install -r <course>/requirements.txt`. Without Python, stop: nothing can be built.
- **Course content (required, normally bundled).** `<course>` is the folder holding `101.md`, `201.md`, `sources/`, `templates/`, `examples/` and `docs/`. Find it in this order, and say which one you used:
  1. `$AIRE_COURSE`, if it is set.
  2. `course/` beside this SKILL.md. The packaged skill carries the whole course here, so this is the normal case and nothing needs cloning.
  3. `${CLAUDE_PLUGIN_ROOT}/course`, when the skill arrived inside a plugin.
  4. `course/` or the repository root in the folder the trainer is working in, for anyone working from a clone.

  If none of those has `101.md`, stop and say so: the course content is missing, and the trainer either sets `AIRE_COURSE` to the folder that holds it or reinstalls the skill from a package that includes it. Do not rebuild the course from memory and do not carry on with a partial one.
- **Working folder (required).** `<skill>` below is the folder holding this SKILL.md. Treat it and `<course>` as read only: an upgrade replaces them. Build into `engagements/<deck>/` under the folder the trainer is working in, never under `<skill>` or `<course>`.
- **Trainer's own folder (writable).** `<local>` is `$AIRE_LOCAL`, or `.aire-training` in the home folder. Every screenshot this trainer takes, every fact they confirm on screen and every release-note report goes here, and every build reads it ahead of `<course>`. That is how `screenshots` and `updates` work the same for everyone, with or without the repository. In a chat session that runs in the cloud rather than on the trainer's computer, `<local>` lasts only for that conversation: after a `screenshots` or `updates` run, export it (`<python> <course>/sources/aire_local.py export`) and send the trainer the zip to keep and pass to the course owner. If the trainer attaches an earlier export, bring it in first with `aire_local.py import <zip>`.
- **Web access (optional).** The build's release-note check and `updates` read vendor pages. On a Mac set `export SSL_CERT_FILE=$(<python> -c "import certifi;print(certifi.where())")` first, or every fetch fails with `CERTIFICATE_VERIFY_FAILED`.
- **Claude in Chrome (optional).** Takes screenshots in the trainer's own signed-in Chrome. Without it, `screenshots` uses `<course>/templates/capture_screenshots.py`. `updates` reads in it any release-notes page the script cannot reach, ChatGPT's included (`reference/updates.md`).
- **Google Drive (optional).** Reads `client.md` and engagement files from the Drive folder. Without it, ask the trainer to paste them.

Read `<course>/CLAUDE.md`. Its rules apply to every command.

## Workflow

Copy this checklist and tick it off as you go:

```
- [ ] 1. Intake: platform, level, modules, sessions, client file
- [ ] 2. Draft or read client.md, with a source on every entry
- [ ] 3. Plan gate: agenda shown, trainer said yes
- [ ] 4. Spec written and check_spec.py at 0 errors
- [ ] 5. Deck built, no Spec errors
- [ ] 6. Screenshots: the build prints "Screenshots: 0 missing"
- [ ] 7. Fonts embedded, or reported as not embedded
- [ ] 8. Trainer brief and report
```

### 1. Intake

From the request, the SOW and the client file: platform, level, modules, sessions and timings, plan, example slots. Ask once, in one message, for anything missing that changes the deck (platform, level, modules). Session date, trainers and participants can stay as brackets.

### 2. Client file

- **A `client.md` exists:** read it. Copy it to `engagements/<deck>/client.md` if it came from Drive.
- `<deck>` below is `<client slug>-<platform>-<level>`, for example `sample-projects-chatgpt-101`. The client slug is the `slug` in `client.md`.
- **No file, but engagement notes:** draft `engagements/<deck>/client.md` from `<course>/sources/_template/client.md`. Every entry carries its source ("SOW", "survey 12/02/2027", "discovery call"). A worked example written from a use the client named is marked "AIRE, from <source>". Never invent a fact: a count, a date, a figure, a system, a meeting or a result. Anything not in the notes stays `[TO CONFIRM: what]`, and a slot with no grounded use stays empty. Show the draft with its open questions and wait for the trainer's yes.
- **Nothing:** build a generic deck. Every slot takes its **Generic default**, labelled as a sample.
- Check the licences: the plan in `client.md` against the facts' availability rules. Name any unit the plan cannot run.

### 3. Plan gate

Show the agenda and wait for a yes before writing the spec:

- Sections in core order, each with its `deck_title`, label (`Module n / n exercises / n min`) and minutes.
- Which client example fills each slot, and which fall back to the Generic default or a `[Client example: ...]` marker.
- Units dropped, hidden or added by the platform layer, the plan and `overrides`.

### 4. Write the spec

Write `engagements/<deck>/deck.json` (generic decks: `engagements/generic-<platform>-<level>/deck.json`). Follow `reference/writing-the-spec.md` and the field rules in `reference/spec-format.md`. Then:

```
<python> <skill>/scripts/check_spec.py engagements/<deck>/deck.json engagements/<deck>/client.md <platform> <101|201>
```

Fix every ERROR. Read every warning and fix the ones that are mistakes.

### 5. Build

```
<python> <course>/templates/build_deck.py engagements/<deck>/deck.json engagements/<deck>/<deck>.pptx
```

`Spec errors:` lists each field over its limit or against house style: shorten that field and build again. The build writes `<deck>.copyables.json` beside the .pptx and prints the facts to confirm, the missing screenshots, a `Screenshots: <n> missing` line and the check-before-delivery list.

### 6. Screenshots

Every walkthrough slide carries its screenshot in the .pptx. A deck with a labelled gap is not ready. When the build prints `Screenshots: 0 missing`, go to step 7. Otherwise, straight away and without being asked:

1. Run `screenshots` for the missing ids (`reference/screenshots.md`): Claude in Chrome first, the capture script for the screens it cannot open.
2. At a sign-in page, an account picker or the wrong plan (a Free, Plus, Personal or consumer label), stop and tell the trainer exactly what to do: which window or tab, which platform, which AIRE training account. Wait for them to say it is done, then carry on. The same for a missing extension or a closed capture window: say how to fix it, wait, try again.
3. Rebuild (step 5) and read the line again. Repeat until it says 0 missing.
4. Stop short of 0 only when the trainer says a screen cannot be taken today (no business account for that platform, the feature is off on the tenant, a desktop app is not installed). Then the report opens with **Not ready: <n> screenshots missing** and a table of each id, its slide, why it could not be taken and the one step that fixes it.

### 7. Fonts

The build also writes `<deck>.pdf` beside the deck, with every AIRE font inside it (LibreOffice, in a profile of its own). The PDF is what goes to the client: it looks right on any computer. The build deletes a PDF that came out without Alfabet and says so. Without LibreOffice it says the PDF was not made: export one from PowerPoint on a computer with the AIRE fonts.

The .pptx itself carries no fonts. Present it only where the fonts in `<course>/templates/fonts/` are installed. On Windows with PowerPoint, `powershell -ExecutionPolicy Bypass -File <course>/templates/embed_fonts.ps1 <deck>.pptx` embeds the ones PowerPoint can (Alfabet's licence allows viewing and printing only).

### 8. Trainer brief and report

Write `engagements/<deck>/trainer-brief.md`: who is in the room (from the survey), the client examples and where they came from, the licence limits, the brackets left, the facts not confirmed. Then report as in **Output**.

### Changes after the build (Stage 2)

A change request ("swap the example", "drop the daily brief") goes into `client.md` (an example) or its `overrides` list (a unit dropped or hidden), never into the .pptx. Rebuild from step 4 and report what moved.

## Output

Files in `engagements/<deck>/`: the `.pptx`, the `.pdf` for the client, the `.copyables.json`, `deck.json`, `client.md` and `trainer-brief.md`.

**Keep the reply short.** Hand over the deck, not a report. Send the `.pptx` itself where the session can send files, otherwise give its path, and write no more than 3 lines:

1. What was built, with the slide count. Send the PDF with the deck, and say it is the copy for the client.
2. One line pointing at the brief, for example "Some details still need filling in, see `trainer-brief.md`."
3. One offer, and only where there is a real one: `updates` for flagged facts, or `workbook` for the deck.

Everything else belongs in `trainer-brief.md`, never in the reply: the check-before-delivery list, the facts not confirmed, the brackets left, the licence limits, and where each client example came from. The brief is the trainer's working document. The reply is a handover note.

The one exception is a blocker, which is never buried in a file. When the build reports a missing screenshot, open the reply with **Not ready: <n> screenshots missing** and the table from step 6.

## Quality gate

Before reporting the deck as ready:

- `check_spec.py` reports 0 errors and the build prints no `Spec errors:`.
- The build prints `Screenshots: 0 missing`. Anything else is reported as **Not ready**, never as done.
- No other client's name or example in the deck. `check_spec.py` reads the private client register (`AIRE_CLIENT_REGISTER` or `reference/client-register.txt`).
- Sections in core order, numbering kept when a module is skipped, "Thank you" last.
- Every client example traces to a source in `client.md`, or is marked as a sample.
- House style: UK English, dd/mm/yyyy, figures, no em dashes, no emoji, no exclamation points outside prompts.

## Confirmation and write-back

Confirm before each of these, one at a time:

- Saving `client.md`, the deck or the brief to the engagement Drive folder.
- Merging the weekly update pull request: never. The training lead reviews and merges.
- Committing or pushing: only when the trainer asks, with no Claude attribution.

Everything else stays local in `engagements/<deck>/`.

## Degraded mode

| Missing | What happens |
|---|---|
| Client file and notes | Generic deck, "SAMPLE /" in the title meta, every slot on its Generic default |
| Web access | Build runs; says the release-note check did not run and lists the facts never confirmed |
| Claude in Chrome | `screenshots` uses `capture_screenshots.py` |
| Google Drive | Asks the trainer to paste the client file or notes; saves locally only |
| Windows with PowerPoint | Fonts not embedded; says so in the report |
| A screenshot | Run `screenshots` at once; at a sign-in or wrong-account page, ask the trainer to fix it and retry. Only a screen the trainer says cannot be taken today stays a gap, and the deck is reported **Not ready** with the id, the reason and the fix |

## Anti-patterns

- Committing a client file, deck or screenshot of client data to the repository.
- Editing the .pptx by hand instead of `client.md` and a rebuild.
- Raising a limit in `build_deck.py` to make a deck fit.
- Reporting a deck as ready while the build prints any missing screenshot, or offering `screenshots` "for later" instead of running it.
- Giving up on a screenshot at a sign-in page without asking the trainer to sign in and trying again.
- Filling a slot with another client's example, or inventing one.
- Typing a password or signing in for the trainer. At a sign-in page, stop and ask them.
- Editing the training admin at getaiready.now, the organisation skills (proposal-generator, contract-generator, workbook-generator) or the original decks in Downloads.
