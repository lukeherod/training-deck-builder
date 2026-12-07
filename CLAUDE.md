# AIRE training deck builder

Markdown course layers in, branded training decks out. Start with `README.md`, then `docs/decisions.md` (what was decided and why) and `docs/skill-brief.md` (the design of the `/training-deck-builder` skill, built in `.claude/skills/training-deck-builder/`).

## Where things stand

- The `/training-deck-builder` skill is built (07/12/2026) in the AIRE skills-library format. Change its files in `.claude/skills/training-deck-builder/`, bump the version in its front matter and `CHANGELOG.md`, rerun a test build, then `python tools/build_skill.py` to check the rules and write the zip for the library.
- No real client material in this repository: examples use the 2 fictional companies in `sources/_exemplars/`. Real engagements live in the AIRE Drive or `engagements/` (git ignores it). `python tools/lint_content.py` checks against the private client register in `reference/`.
- The screenshot library is `templates/screenshots/` (40 of 40 ids; example steps on business-only screens are compare slides until captured). A missing screenshot blocks a deck: the skill runs its `screenshots` command at once, asks the trainer to sign in or switch to the business account when blocked, and reports Not ready only for a screen that cannot be taken today. It takes them in Claude in Chrome, and hands Claude Settings and Customize pages (which Claude in Chrome cannot open) to `capture_screenshots.py`.
- The weekly release-note check opens pull requests on GitHub. Never merge them: the training lead reviews and merges.

## Rules

- **Never edit the training admin.** https://getaiready.now/admin/training and the client hubs at `/training/<slug>` are read only. No Add client, Edit, Delete, upload, form field or non-read API call. Changes there go live to clients straight away.
- **Never type a password or passphrase.** The person signs in themselves.
- **Make the decision.** Do not end findings with "needs Brett". Decide, record it in `docs/decisions.md` with what would change it, and move on. Do not change a decision Brett has already made.
- **Leave organisation skills alone.** proposal-generator, contract-generator and workbook-generator stay unchanged. Record any wording change as reference only.
- **Google Drive, Docs and Sheets go through Claude in Chrome**, not the built-in browser pane, whose Google sign-in expires. In Chrome the AIRE Drive is at `/drive/u/1/`; check the account label first.
- **Commits and pull requests carry no Claude attribution.** They go out under Luke's account only.
- **Do not rewrite the original decks** in Downloads or any deck open in PowerPoint.
- **House style:** UK English, dates as dd/mm/yyyy, figures, no em dashes, no emoji, no exclamation points.

## Gotchas

- Write files with LF line endings (`newline="\n"` in Python).
- In `facts.md` front matter, an unquoted note must not contain ": ". Run `python sources/check.py` after editing.
- Run `templates/embed_fonts.ps1` after every build: a rebuild drops the embedded fonts. Fonts copied to the user font folder are invisible to PowerPoint until registered, and PowerPoint then embeds nothing without warning. The script registers `templates/fonts/` and warns on 0 embedded.
- `capture_screenshots.py` blurs chat history and email addresses before every capture. A screenshot taken by hand must be blurred before `--add`.
