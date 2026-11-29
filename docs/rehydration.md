# Rehydrating a deck

A deck is never edited by hand and never kept as the master. It is rehydrated from its inputs: the Markdown layers, the facts, the client file, the style guide and the media library. Change an input, rebuild, and every deck that uses it comes out updated and consistent.

## The inputs

| # | Layer | File | Gives the deck |
|---|---|---|---|
| 1 | Core | `101.md` or `201.md` | The agenda: which sections, in what order, their titles, exercises and minutes |
| 2 | Shared content | `sources/_template/101.md` or `201.md` | Every slide, prompt, exercise and talk track, with `{{facts.*}}` keys and client example slots. Generic: no platform or client names |
| 3 | Platform | `sources/<platform>/101.md` or `201.md` | Platform-only slides and prompts, section title changes (`section_overrides`), and shared units to drop or hide (`units`) |
| 4 | Facts | `sources/<platform>/facts.md` | Every platform word, menu path and limit, with its source and check date, and whether a feature is available, in preview or absent |
| 5 | Client | `client.md` | Modules, sessions and timings from the SOW, the client's plan, and the client's own example for each slot |
| 6 | Style guide | `templates/build_deck.py` and the AIRE Design System | Layouts, fonts, colours, the `training` look, cream slides, logo and orbs |
| 7 | Media | Screenshot library and `client_logo` | Captures by id (`<platform>/<area>/step-<n>`, see `screenshots.md`) and the approved client logo |

## How they combine

1. **Agenda.** Take the sections from the core file. Keep the modules `client.md` lists, in core order. For a 1-day 201, keep the sections marked `one_day: true` at `one_day_minutes`.
2. **Slides.** For each section, take the shared units in order. Remove the platform's `units.drop`, mark its `units.hide` as hidden, and apply the facts' availability rules (a hand-off unit builds only where `name.hand_off.available` is true; `preview` builds it hidden).
3. **Platform material.** Add the platform layer's slides and prompts at the end of the matching section, before the key learnings slide. Apply its `section_overrides` (for example a different `deck_title`).
4. **Words.** Resolve every `{{facts.*}}` key from the platform's `facts.md`. A missing key stops the build. An unchecked fact is listed for the trainer to confirm on screen.
5. **Client.** Fill every client example slot from `client.md`. An empty slot takes its **Generic default** where the shared content gives one; otherwise it shows as "[Client example: ...]" for the trainer. Session details go on the title and introduction slides.
6. **Spec.** Write the result as a slide spec (`deck.json`): one entry per slide, with its layout, text, notes, screenshot id and tone. Module 2 and Module 3 body slides take `"tone": "cream"`.
7. **Build.** `python templates/build_deck.py deck.json deck.pptx` draws every slide from the style guide and inserts each screenshot by id. A missing or stale screenshot is listed, and the slide keeps a labelled frame.
8. **Finish.** `templates/embed_fonts.ps1 deck.pptx` embeds the fonts. The build also writes `deck.copyables.json`: every presented prompt, whole, with its slide number. The workbook-generator takes the deck and this file (`--copyables`), so each prompt sits beside its slide in the workbook with a copy button. In its draft, delete any `p-sNN` prompt block it lifts from a slide excerpt: the copyable with the full text is already there.

## Precedence

Later layers fill in earlier ones; they never rewrite them.

- The core sets the agenda. Only the platform layer may change a section title, and only through `section_overrides`.
- Shared content is the same for every platform and client. Platform differences go in the platform layer, never in the shared file.
- The client file chooses modules, timings and examples. It never changes slide text or prompts.
- The style guide and media change how a deck looks, never what it says.

## What triggers a rebuild

| Change | Rebuild |
|---|---|
| A fact (from the weekly update check) | Every upcoming deck on that platform that uses the fact |
| A new screenshot capture | Every upcoming deck that uses the screenshot id |
| Shared content or the core agenda | Every upcoming deck at that level |
| A platform layer | Every upcoming deck on that platform at that level |
| The client file | That client's deck |
| The style guide | Every upcoming deck |

## Today

Steps 1 to 6 are done by hand per deck: the examples in `examples/` show the result. The `/training-deck-builder` skill will automate them; its design, inputs and acceptance tests are in `skill-brief.md`. Steps 7 and 8 are automated.
