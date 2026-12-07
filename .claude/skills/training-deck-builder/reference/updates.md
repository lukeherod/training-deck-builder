# updates: check release notes now

The weekly GitHub workflow runs the same check every Monday and opens a pull request (`docs/update-check.md`). This command checks now, or works through that pull request.

## Steps

1. **Run the check.** From the repository root, with the certificate line from SKILL.md set:
   ```
   <python> sources/update_check.py --days 7
   ```
   Use `--days 30` when the person asks for a longer window. It lists each release-note entry that names a fact the decks use, with the facts and sections. Claude, Copilot and Gemini are fetched by the script.
2. **ChatGPT by hand.** Its help centre refuses scripts. Open https://help.openai.com/en/articles/6825453-chatgpt-release-notes in the built-in browser (`preview_start` with the URL, then `get_page_text`). It needs no sign-in. Take the entries since the oldest `checked` date in `sources/chatgpt/facts.md`, match them against its facts, and replace the report's `## Chatgpt` section (in `updates/<yyyy-mm-dd>.md`) with the matches in the same format as the other platforms: date, entry, facts, effect on the course, source. List the entries that touch no fact in one line.
3. **Open pull requests.** `gh pr list --search "update check"`. Say which facts each one flags. If `gh` is not signed in or has no access, say so and carry on with the local results.
4. **For each flagged fact:** say what changed and which decks use it (`grep -rl "facts.<key>" examples clients 2>/dev/null`). To confirm it on screen, open the platform in the built-in browser. If a sign-in page shows, ask the person to sign in there themselves, then look and click only (the rules in `screenshots.md`). Retake the fact's screenshot with `screenshots` afterwards.
5. **Update the fact only when the screen confirms it.** In `sources/<platform>/facts.md`: the `value`, `checked` (today, dd/mm/yyyy), the `source`, a note, and a change-log row. Then run `cd sources && <python> check.py` and fix anything it lists.
6. **Rebuild** each deck that uses a changed fact and report anything that no longer fits (a `Spec errors:` limit line). Offer `screenshots` for any screenshot the change affects.

## Never

- Never merge a pull request. The training lead reviews and merges.
- Never commit or push unless the person asks. When they do, commits carry no Claude attribution.
- Never update a fact from the release note alone. Release notes say what changed, not what the screen shows.

## Report

Entries found per platform, facts flagged, facts updated (old value, new value, how confirmed), facts left for a person to confirm, decks to rebuild.
