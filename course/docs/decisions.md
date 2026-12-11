# Decisions

How the training deck builder works, and why. Each row says what would change the decision. Last updated 29/11/2026.

## Accounts, ownership and format

| # | Question | Decision | Why | Revisit if |
|---|---|---|---|---|
| 1 | Accounts for checking facts on screen | **No new accounts.** On-screen checks use AIRE's own Claude Team and Google Workspace accounts. ChatGPT and Copilot facts are checked against the vendor help pages and release notes, then confirmed on screen by the trainer in the client's own tenant during session setup. A fact found wrong there is fixed in `facts.md` the same day. | The help pages cover 20 of 26 ChatGPT facts. Copilot differs by tenant, so the client's tenant is the screen that matters. No spend needed. | A wrong ChatGPT or Copilot fact reaches a live session twice in a quarter. |
| 2 | Where the files live and who approves changes | **A private GitHub repository** is the source of truth for the content, the builder and the fonts. Every change is a pull request; the training lead reviews and merges. The `/training-deck-builder` skill reads the latest content from the repository rather than keeping its own copy. Screenshots live in the AIRE Drive under the naming rule in `screenshots.md`. Built decks are not committed: they are rebuilt from their spec or attached to a release. | The weekly update check changes facts every week. A repository gives each change a diff, an approval and a way back, and a deck can record the commit it was built from. A copy bundled inside the skill would need republishing after every update. | The repository stops being the place trainers and the update check work from. |
| 3 | Look of training decks | **A blend of the 2 newest delivered decks.** From the newest: ink ground, Alfabet titles and body, Space Mono labels in orange, module names in orange title case, no gold or Montserrat. From the classic deck: the Instrument Serif client line on the title slide, and orbs on about 1 in 5 body slides without a takeaway bar, in either bottom corner, at varying sizes. Section slides alternate the dome and the corner orb. Module 2 (platform tour) and Module 3 (prompting) use cream slides. Body text is Alfabet Light. The builder's default look, `training`, does all of this; `classic` stays available. | The newest deck uses the design system's own fonts and colours, so it sets the base. The classic orbs and serif title add variety. | A newer delivered deck changes the look. |
| 4 | Workbook template A or B | Template A (Restrict, Write, Check, Think; Hub, Workspace, System), with B's Truth Protocol and 14-question interview available as options. | A is the house version and the newest decks teach it. | Trainers report B works better in the room. |
| 5 | Which Truth Protocol | B's paragraph is the house version ("Use only the information I provide..."). A 5-line version stays as the Copilot short form. | Used in 4 workbooks across Claude and Copilot. | Trainers pick another wording. |
| 6 | Does the 101 include skills? | **Yes.** Module 6, "Reusable instructions and personal agents", has participants build and save one skill (an agent on Copilot), after Module 5 sets up a saved workspace for a real workstream. | Every current 101 deck teaches a reusable instruction set: skills on Claude, ChatGPT and Gemini, agents on Copilot. | Not applicable. |

The service catalogue in the proposal-generator skill is not changed by this decision. If it is updated later, AI 101 module 7, "Role-specific use cases", becomes "Projects and skills", and role-specific use cases move into the client examples on every module.

## Content

| Question | Decision |
|---|---|
| Standard deck format | The classic module structure with timed activity slides. |
| The Gemini deck with the old brand | Retired. Gemini 101 is built from the shared templates. |
| One shared course across platforms, or one per platform? | One shared course, with each platform's words from its `facts.md`. |
| How the content is layered | 4 layers, each inherited by the next: the core agenda (`101.md`, `201.md` at the root), the shared content (`sources/_template/`), the platform layer (`sources/<platform>/`) and the client file. Decks are rehydrated from them with the style guide and media (`rehydration.md`). |
| Client material in the course files | None. The core, shared and platform layers name no client. Client examples live only in `client.md`. Records of delivered client decks are kept outside this pack, for reference only. |
| The `prompt` layout, which is not in the design system | Kept as a training layout: the content layout with one full-width card. |
| Chart layout | Not built. The Module 3 long-conversations slide runs as a content slide with no chart until a test is named with its source and date. |

## Screenshots

| Question | Decision |
|---|---|
| Full-screen or cropped captures? | Cropped panels. Full screen only for the platform tour's home screen. |
| Where the image library lives | In the repository, `templates/screenshots/`, under the naming rule (changed 29/11/2026). The build, the capture script and the skill's `screenshots` command all use it by default, so every trainer's copy has the screenshots. A full set is about 25 MB, small enough for Git. |
| yyyy-mm-dd in capture file names | Yes. Files sort by date; dates shown to people stay dd/mm/yyyy. |
| Stale screenshot: block the build or warn? | Warn. The deck still builds and the warning lists every stale id for the trainer. |
| Missing screenshot | The builder looks for `templates/screenshots/<id>.png` or the newest file in `templates/screenshots/<id>/` (or the spec's `screenshots` folder), prints every missing id at build, and leaves a labelled empty frame. |

## How the skill runs

| Question | Decision |
|---|---|
| Who runs it | Every trainer, as an AIRE organisation skill like proposal-generator. The training lead maintains it. |
| How the deck is built | The skill runs `build_deck.py` itself. A `build_training_deck` connector tool, like `build_proposal_deck`, comes later only if trainers cannot run it. |
| Same template as proposals, or separate? | Separate training template (`templates/`). |
| Where module choice, timings and client examples come from | The client's accepted proposal and SOW for modules and timings; the discovery call record and pre-survey for examples. Any slot still empty shows as "[Client example: ...]" for the trainer. |
| Workbook | The workbook-generator takes the built deck as it is, plus the `<deck>.copyables.json` the build writes (`--copyables`): every presented prompt, whole. A prompt shown as an excerpt carries its whole text in `full_prompt`, and the build fails without it. |
| Weekly update check | A GitHub Actions workflow runs every Monday, flags release-note entries that name a fact, and opens a pull request. ChatGPT is read in a browser. A person confirms each change on screen and edits the facts in that pull request; the training lead merges. |
| Every build checks the deck | Each build, and every push in the Checks workflow, lists the facts the deck uses that changed in release notes, were never confirmed, or are over 90 days old. It warns; it never blocks. |
| Who captures screenshots | Never the deck build. `capture_screenshots.py`, in the trainer's own Chrome with a capture-only profile (record once, replay weekly), started by the skill's `screenshots` command or by hand. Claude in Chrome first, in the trainer's own signed-in Chrome; the trainer signs in when asked. `capture_screenshots.py` (Chrome or Edge, record once, replay weekly) takes the pages Claude in Chrome cannot open and runs without the extension. Both file into the same library by id (changed 07/12/2026). Would change if Claude in Chrome opens Claude Settings pages, or its captures fall under 1200 px wide. |
| One skill or several | One `/training-deck-builder` skill with 4 commands: build (the default), `screenshots`, `updates` and `workbook` (29/11/2026). Only `screenshots` (Chrome, through `capture_screenshots.py`) and `updates` (the built-in browser, for ChatGPT) open a browser, so anyone can build without one. The workbook-generator stays its own organisation skill and is called, not changed. |
| Where client material lives | Never in the repository (agreed 21/11/2026, Brett's PRD). Examples use the 2 fictional companies in `sources/_exemplars/`. Real client files, specs and decks live in the engagement's Drive folder or `engagements/<slug>/`, which git ignores. `tools/lint_content.py` and `check_spec.py` read the private client register (07/12/2026). |
| Client-name check on GitHub | Runs on the trainer's computer only: in every build, in `check_spec.py` and before every commit (`tools/lint_content.py`). Taken out of the GitHub Checks workflow on 07/12/2026, because the register is never uploaded and the repository is going private. Would change when other people edit the repository: add the register as a `CLIENT_REGISTER` repository secret and put the step back. |
| Fonts in the repository | Kept in `templates/fonts/` so every build and embed works offline (07/12/2026). Would change if the font licence rules out a shared repository. |
| Locale | UK English, per the AIRE house style, although the skills library template says Australian English (07/12/2026). |
| Shipping the skill | Built to the AIRE skills-library format. `tools/build_skill.py` checks the rules and writes the zip. Upload to the library is the training lead's step, not the skill's (07/12/2026). |
| Slide variety | The newest client decks (Nov 2026) vary the slide shape far more than the builder did. Added `statement`, `question`, `progress` and `compare`, plus content `bands` and `grid`, stat `bars` and prompt `spotlight`, all from design-system shapes and type (07/12/2026). Plain card rows rotate through 4 designs (`cards`, `list`, `feature`, `columns`) so no 2 in a row look alike; `check_spec.py` warns only on 4 rows forced to `cards`. Line illustrations and logo grids are left out: the design system has no files for them, and nothing is drawn. Would change if the design system adds illustration assets. |
| Missing screenshots | A deck with a missing screenshot is not ready (07/12/2026). The skill runs `screenshots` at once, asks the trainer to sign in or switch to the business account when blocked, and reports Not ready, with the id, reason and fix, only for a screen the trainer says cannot be taken today. Two Copilot screens (Settings > Personalisation) came from AIRE's own recent client deck, checked for client data and blurred outside the dialog. |

## 11/12/2026: speaker notes point to the full prompt instead of repeating it

**Decision.** A prompt slide's notes say where the full prompt is (the workbook, under its label, and the deck's `.copyables.json`). They no longer carry the prompt text.

**Why.** The workbook generator refuses any speaker-note text on its pages, which is right for a client-facing pack, and the full prompt appears there as a copy button. Repeating it in the notes made every pack fail its leak check. Trainers present with the workbook beside the deck, so the prompt is one click away.

**What would change it.** The workbook generator exempting copyable prompts from its leak check.

## 11/12/2026: the client gets the PDF

**Decision.** Every build writes a PDF with the AIRE fonts inside, and that is the copy for clients. The .pptx is for presenting on a computer with the fonts installed.

**Why.** A .pptx carries no fonts, and Alfabet's licence allows embedding for viewing and printing only, so a client opening the .pptx sees substitute fonts. The PDF keeps every font and the layout.

**What would change it.** A client needing to edit the deck, which the font licence does not allow anyway.

