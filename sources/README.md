# Training source files

The content layers every AI 101 and AI 201 deck is rehydrated from. The core agenda for each course is in `../101.md` and `../201.md`; this folder holds the slides and the platform detail that follow it. `check.py` checks the files.

| Folder | Holds |
|---|---|
| `_template/` | The shared content: `101.md` and `201.md` with every slide, prompt, exercise and talk track, written once for every platform. No platform or client names. Also blank `facts.md` and `client.md` files to copy. |
| `claude/`, `copilot/`, `chatgpt/`, `gemini/` | The platform layer for each course (`101.md`, `201.md`): platform-only slides and prompts, section title changes, and shared units to drop or hide. And `facts.md`: every platform word, menu path and limit, with its source and check date. |

**Rules**

- The core file sets the agenda. The shared content follows it section by section. A platform layer only adds to the shared content, under the same section headings.
- `facts.md` holds anything the vendor can change: names, menu paths, limits, plan availability. Course files refer to a fact as `{{facts.key}}`, never by retyping it. The live tool is the source of truth for facts.
- Values sit in the front matter, words in the body. Prompts are verbatim in fenced `prompt` blocks with an `id`.
- No client names or client material in this folder. Client material goes in a client example slot, filled per engagement from `client.md`.
- UK English, dd/mm/yyyy, figures not words, no em or en dashes.

**Checks.** `python check.py` (needs PyYAML) confirms the YAML parses, every `{{facts.*}}` key resolves for every platform, every prompt id referenced is defined, the shared content follows the core agenda, and no dashes or client names slipped in.

**Keeping facts current.** Release notes are read weekly, each change is confirmed on screen, and the fact is updated with its `checked` date, `source` and a change-log line. Sources and the loop are in `../docs/update-check.md`.

**History.** Records of what each delivered client deck taught are kept outside this pack. No build reads them.
