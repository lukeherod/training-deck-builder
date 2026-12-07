# Writing the spec

How the layers become `deck.json`. `docs/rehydration.md` is the rule; this is the working method. Field shapes and limits are in `spec-format.md`.

## Read, in this order

1. `101.md` or `201.md`: the sections, their `deck_title`, exercises and minutes.
2. `sources/_template/<level>.md`: its "How to write and build from this file" list, then every section.
3. `sources/<platform>/<level>.md`: `section_overrides`, `units.drop`, `units.hide`, and the platform bullets.
4. `sources/<platform>/facts.md`: only the `available` values of `name.hand_off` and any fact a unit's availability depends on. Leave every other fact as its key.
5. The client's `client.md`.
6. **The pattern deck:** `examples/<client>-<platform>-<level>/deck.json` for the same platform and level. No example at that level (every 201 today): the same platform's 101 example. Use it for slide shapes only: which layout a kind of unit takes, how cards split a bullet, how walkthroughs step. Its client content belongs to another client and never enters this deck.
7. The screenshot catalogue: `<python> templates/capture_screenshots.py --list --json`, filtered to the platform.

## The deck, in order

1. **Title slide.** `headline` "AI Upskilling for <Client>", `sub` "{{facts.name.platform}} AI <level> Foundations", `meta` "<date or [Session date]> / <sector or location> / <duration>". Notes: format, and the logo status.
2. **Each section the client is taught, in core order** (client.md `modules`; a generic deck takes every section):
   1. A `section` slide: `label` "Module <n> / <n> exercise(s) / <n> min", counting only the core's `exercises` for that section, and the minutes from client.md `minutes` (none there: the sum of the core's exercise minutes for that section) (`Wrap-up / ...` for the wrap-up; the Introduction has no section slide), `headline` the `deck_title` (after `section_overrides`), `sub` one line. `<n>` is the core module number, also when the client skips a module (Modules 1, 2, 3, 5, 6 stay numbered so).
   2. **Every shared unit, in source order.** One bullet is one slide. A **Talk track:** bullet goes in the `notes` of the slide before it. A ```` ```prompt ```` block is one `prompt` slide. A unit with screenshot ids becomes one `walkthrough` slide per id, and its body text goes in the first walkthrough's `notes` (no extra content slide). A walkthrough's eyebrow is "<Feature> / Step n of m"; a lone screenshot is "<Feature>" alone. A unit for a feature the platform's facts say does not exist (for example ChatGPT inside Word): one `content` slide saying what to use instead, and its screenshot ids are left out, since that screen can never be taken. An exercise becomes a `timer` slide with the exercise's minutes. A table becomes a `table` slide.
   3. **Units that change by condition:**
      - **(if hand-off)**: build where `name.hand_off.available` is true; `preview`: build with `"hidden": true` and the note "Preview; show only to the enabled group"; false: leave out.
      - **Series only** units (used when the course runs as a series): with `sessions: 1`, build them with `"hidden": true`; in a series, build them shown.
      - `units.drop`: leave out. `units.hide`: build with `"hidden": true`.
      - **Template B notes** and their prompts: leave out (decision 4).
   4. **Platform bullets for that section.** A bullet that says to add a line to a shared slide or checklist ("add it to the tour", "add a line") goes into that slide as a card or a line, not a slide of its own. Every other platform bullet becomes its own slide at the end of the section, before the key learnings slide. The pattern deck places some of these mid-section; follow this rule, not the pattern deck.
   5. Module 2 and Module 3 body slides take `"tone": "cream"`.
3. **Breaks and sessions.** A break client.md names: a `statement` slide "Short break." where it says, `sub` "Next: <the next unit's header>". A series: a `section` slide "Welcome back" at the start of each later session.
4. **Closing.** A `section` slide "Thank you", `label` "AIRE / {{facts.name.platform}} AI <level>", `sub` "AI Upskilling for <Client>.".

## Variety

The newest client decks rarely show the same card row twice in a row. Pick the layout by what the unit does, not by habit:

| The unit | Layout |
|---|---|
| A feeling, a mood or a scale of 3 (How AI feels right now; Training, sources, inference) | `content` with `"style": "bands"` |
| A before and after, or old way and new way (Transactional vs conversational; always on vs on demand) | `compare` |
| 4 short parallel points, bodies of 120 characters or less (Before you start; 4 ways it goes bad) | `content` with `"style": "grid"` |
| Survey or session figures | `stat` with `"chart": "bars"` |
| A line to say to the room, a reset or a break (A reminder before we start; Short break.) | `statement` |
| A question to the room before the slide that answers it | `question`, inserted before that slide, with the hands-up instruction in `notes` |
| A module's key learnings | `progress`: the "You are here" staircase, `learnings` from the key learnings bullets |
| A prompt of 160 characters or less | `prompt` with `"spotlight": true` |

Every deck carries 2 `question` slides as the examples do: "Who has personalised the settings in their AI tools?" before Module 1's first body slide, and "Have you ever had an AI chat lose track of the subject?" before the long-conversations slide. `check_spec.py` warns on a key learnings slide not on `progress` and on 4 or more slides in a row forced to `"style": "cards"`. Plain content slides rotate through 4 card designs on their own, so leave `style` out unless a slide needs bands or grid. Break a run with one of the layouts above, never by moving text into notes.

## Client content

- Fill each **Client example slot** from the client.md bullet with the same label, in its section. Keep the client's wording; trim to the field limit.
- An empty slot takes the shared content's **Generic default**. No Generic default: put `[Client example: <what the slot asks for>]` on the slide.
- A generic deck (no client.md): every slot takes its Generic default, and the title slide `meta` starts "SAMPLE /".
- A fictional client (`sources.exemplar` set in client.md): the client name keeps "(fictional)" on the title and closing slides, and the `meta` starts "SAMPLE /".
- **Generic worked prompts** written "for a client with no examples of its own": keep them, after the client's own worked example, as the example decks do. They give the room a second worked prompt.
- Session details (date, trainers, participants, location) go on the title and introduction slides. Unknown ones stay as brackets, such as `[Session date]` and `[Trainer names]`.
- The client's name appears only on the title slide, the introduction, the client example slots and the closing slide.

## Screenshot ids

Use the catalogue id for every screen it already covers, even where a layer names the screen differently. The Claude layer's `claude/sharepoint/step-1` to `step-4` are catalogued as `claude/m365-connector/step-1` and `claude/sharepoint-shortcut/step-2` to `step-4`. A screen no catalogue id covers keeps the id the layer gives it (the shared content's `<platform>/hand-off/step-1` becomes `claude/hand-off/step-1`), on its own walkthrough slide: the slide shows a labelled frame until the screenshot is taken, and the id joins the catalogue once the deck.json is committed. Never move a screenshot id into notes to clear a warning.

## Write it with a script

Write a short Python script in the scratchpad that builds the slide list and saves it with `json.dump(spec, f, ensure_ascii=False, indent=1)` and `newline="\n"`. Copy prompt text into it by reading the source file and extracting the ```` ```prompt id=<id> ```` block, never by retyping it. Rerun the script after each fix.

## Then

Run `scripts/check_spec.py` and fix every ERROR. For each warning: a prompt "on no slide" gets its slide (hidden if series-only); a screenshot id "not in the catalogue" gets the catalogue id when one covers that screen, and otherwise stays; "differs from its source block" is fixed unless the difference is a filled `[client line: ...]`. Then build (SKILL.md step 4).
