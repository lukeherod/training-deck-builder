# Shared content

The slides for AIRE's AI 101 and AI 201, written once for every platform. Each file follows its core agenda (`../../101.md`, `../../201.md`) section by section. No platform name and no client name appears here: platform words come from `facts.md`, platform-only slides from the platform layer, and client examples from `client.md`.

| File | What it is | Size |
|---|---|---|
| `101.md` | AI 101 Foundations: Introduction, 6 modules, Wrapping up. Every slide, prompt, exercise, talk track and client example slot. | 11,960 words, 39 prompts, 22 client slots |
| `201.md` | AI 201 Applied AI, 2 days or 1. | 10,078 words, 58 prompts, 15 client slots |
| `facts.md` | Blank facts file for a new platform. | |
| `client.md` | Blank client file, one per engagement: session details, modules and timings from the proposal and SOW, and the client's own example for each slot. | |

**How the layers fit.** The core file sets the agenda. This folder gives the slides. The platform layer (`../<platform>/101.md` or `201.md`) adds platform-only slides and prompts under the same section headings, changes a section title where needed, and lists shared units to drop or hide. `facts.md` fills every `{{facts.key}}`. `client.md` fills every **Client example slot**. See `../../docs/rehydration.md`.

**Client example slots.** Each slot says what the client supplies. Where a slot carries a **Generic default**, the deck uses it when the client file leaves the slot empty. Otherwise the slide shows "[Client example: ...]" for the trainer.

**Fact keys.** `101.md` uses 20 keys and `201.md` uses 16, listed under `required_facts`. Where a sentence needs one of something, a key's `one` field gives it ("a skill", "an agent"). `name.hand_off.available` and `name.agent.available` say whether a platform has the feature (true, preview or false). `python check.py` in `sources/` lists any key a platform lacks.

**To review first.** `201.md` modules marked **(written from outline)**: Day 1 Modules 1 to 5, the Day 2 opening, and Day 2 Modules 1 and 2. Their slide text is new and needs a trainer's read before first delivery.

**Writing rules.** UK English, dd/mm/yyyy, figures not words (prompts too), no em or en dashes, no exclamation points outside prompts, no emoji. One bullet per slide with a bold headline. Prompts verbatim in fenced `prompt` blocks with an `id`; never change an id. Screenshots by id (`<platform>/<area>/step-<n>`). Never add a client's name or material: write a slot instead.
