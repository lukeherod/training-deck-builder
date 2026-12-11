# The slide spec (deck.json)

What `templates/build_deck.py` reads. The examples in `examples/*/deck.json` are the reference: when unsure how a unit becomes a slide, find the same unit there and copy its shape.

## Top level

```json
{
  "source": "sources/_template/101.md (updated dd/mm/yyyy) with sources/<platform>/101.md, sources/<platform>/facts.md and <client.md path>.",
  "facts": "<absolute path to <course>/sources/<platform>/facts.md>",
  "slides": [ ... ]
}
```

- `facts` is the absolute path to `<course>/sources/<platform>/facts.md`, written out in full, for example `/Users/sam/.claude/skills/training-deck-builder/course/sources/chatgpt/facts.md`. The deck sits in the trainer's working folder and the course sits inside the installed skill, so a relative path does not reach it. (A relative path is read from the folder deck.json sits in; the bundled examples use `../../sources/<platform>/facts.md` because they sit inside the course.)
- Optional: `"look"` (`training` is the default; leave it out), `"screenshots"` (another library folder; leave it out to use the bundled library and the trainer's own captures).

## Every slide

| Field | Use |
|---|---|
| `layout` | One of the 14 below. Which to pick: `writing-the-spec.md`, Variety. |
| `footer` | `Introduction`, `Module <n> / <module title>`, `Module <n> / <n> min` on activity slides, `Wrap-up`. |
| `notes` | Talk track and trainer notes. Not checked for length. Put **Talk track:** lines from the source here. |
| `tone` | `"cream"` on Module 2 and Module 3 body slides. Leave it out everywhere else. Never on title or section slides. |
| `hidden` | `true` for units the platform layer hides, `preview` hand-off units, and series-only slides. |

## Layouts

| Layout | Required fields | Limits (characters) |
|---|---|---|
| `title` | `headline` ("AI Upskilling for <Client>"), `sub` ("<Platform> AI 101 Foundations"), `meta` ("dd/mm/yyyy / <sector or location> / <duration>") | headline 60, sub 90 |
| `section` | `label` ("Module 1 / 2 exercises / 15 min"), `headline` (the section's `deck_title`, verbatim), `sub` (one line) | label 40, headline 60, sub 90 |
| `content` | `eyebrow`, `header`, `cards` (2 to 4 of `{title, body}`, optional `number`), `takeaway` | eyebrow 48, header 60, card title 40, card body 160, takeaway 110 |
| `stat` | `eyebrow`, `header`, `stats` (`{figure, label, risk?}`), `takeaway`, `source` | stat label 70 |
| `table` | `eyebrow`, `header`, `columns`, `widths` (relative column widths, as in the examples), `rows`; optional `highlight` | |
| `steps` | `eyebrow`, `header`, `steps` (3 to 5 of `{title, body}`), `takeaway` | step title 24, step body 110 |
| `prompt` | `eyebrow`, `header`, `label` ("Prompt / <id>", exactly), `prompt`, `takeaway`; `full_prompt` when `prompt` is an excerpt | prompt 900 and must fit at 12 pt |
| `walkthrough` | `eyebrow` ("<Feature> / Step n of m", or "<Feature>" for a lone screenshot), `header`, `step`, `instruction`, `screenshot` (id), `note` (what they should see) | instruction 70 |
| `timer` | `eyebrow` ("Activity / <n> min"), `header`, `time` ("10:00"), `tasks` (3 strings) | task 60 |
| `handout` | `eyebrow`, `header`, `dek`, `format`, `fields` (`{label, body, risk?}`) | field body 180 |
| `statement` | `statement` (one or 2 short sentences), optional `eyebrow`, `sub` (orange line under it) | statement 90, sub 90 |
| `question` | `question`; optional `eyebrow` and `header` (left out: the bubble alone), `sub` | question 110 |
| `progress` | `eyebrow` ("Module <n> / Key learnings"), `header` ("Well done. Next up: <next module>"), `learnings` (2 to 4 of `{title, body}`). The stairs come from the shown "Module" section slides; `current` overrides which one is lit | learning title 40, body 80 |
| `compare` | `eyebrow`, `header`, `left` and `right` (`{label, title, body}`; right is the way to work), `takeaway` | panel title 40, body 230 |

Options on existing layouts: `content` with no `"style"` takes the next of 4 card designs in turn (`cards`, `list` numbered rows, `feature` first card large in orange, 2 or 3 cards only, `columns` open columns with big numbers), so plain card rows never repeat one look; set `"style"` to one of those 4 to fix it. `content` `"style": "bands"` (exactly 3 cards: orange, cream and ink blocks) or `"style": "grid"` (exactly 4 cards, 2 by 2); `stat` `"chart": "bars"` (one bar per figure, the largest in orange); `prompt` `"spotlight": true` (one white card, large type, prompts of 300 characters or less).

## Prompts

- Copy prompt text from the source's ```` ```prompt id=<id> ```` block verbatim, with its `{{facts.*}}` keys. Never reword a prompt.
- Over 900 characters, or too tall for one slide: show the opening lines (about 400 characters; each blank line costs as much as a full line), end with `[... The full prompt is in your workbook.]`, and put the whole text in `full_prompt`. The build fails if an excerpt has no `full_prompt`.
- A `[client line: ...]` slot is filled from client.md without brackets. Participant inputs such as `[INSERT PROMPT]` stay as written.
- The client's own worked prompt uses the id `rcro-client`.

## Fact keys

Leave every `{{facts.key}}` in the spec. The builder resolves them from `facts.md` and fails on a key that does not exist. Use `.one` for the singular form ("a skill"). Copy source text as it is written: where the source has a fact key, the spec has the key; where a platform layer types a name (such as model names), the spec types it too. Text you write yourself uses fact keys for platform words.

## House style the build enforces

No em dashes, no en dashes outside prompts, no exclamation points outside prompts, no emoji, no unresolved `{{` after resolution, every limit above. A failed check prints `Spec errors:` with the slide and field: fix the field and build again.
