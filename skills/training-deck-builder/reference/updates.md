# updates: check release notes now

Everyone runs this the same way, with or without the repository. The check only reads vendor pages, and every fact a trainer confirms is kept in their own folder, `<local>/facts/<platform>.yaml` (`<local>` is `$AIRE_LOCAL` or `~/.aire-training`), which every build on that computer reads ahead of the bundled facts. Never edit `<course>/sources/*/facts.md`: it is read only and an upgrade replaces it. The weekly GitHub workflow runs the same check every Monday for the course owner and opens a pull request.

## Steps

1. **Run the check.** From the repository root, with the certificate line from SKILL.md set:
   ```
   <python> <course>/sources/update_check.py --days 7
   ```
   Use `--days 30` when the person asks for a longer window. It lists each release-note entry that names a fact the decks use, with the facts and sections, and writes the report to `<local>/updates/<yyyy-mm-dd>.md`. Claude, Copilot and Gemini are fetched by the script. If it prints `INCOMPLETE`, those platforms were not checked: read their release notes with a web fetch or in the browser instead, and say which ones you read that way.
2. **ChatGPT by hand.** Its help centre refuses scripts. Open https://help.openai.com/en/articles/6825453-chatgpt-release-notes in the built-in browser (`preview_start` with the URL, then `get_page_text`). It needs no sign-in. Take the entries since the oldest `checked` date in the ChatGPT facts, match them against those facts, and replace the report's `## Chatgpt` section (in `<local>/updates/<yyyy-mm-dd>.md`) with the matches in the same format as the other platforms: date, entry, facts, effect on the course, source. List the entries that touch no fact in one line.
3. **Open pull requests (course owner only).** If `gh` is signed in with access to the repository, `gh pr list --search "update check"` and say which facts each one flags. Otherwise skip this step without comment: most trainers have no access, and the local results are complete without it.
4. **For each flagged fact:** say what changed and which decks use it (`grep -rl "facts.<key>" <course>/examples engagements 2>/dev/null`). To confirm it on screen, open the platform in the built-in browser. If a sign-in page shows, ask the person to sign in there themselves, then look and click only (the rules in `screenshots.md`). Retake the fact's screenshot with `screenshots` afterwards.
5. **Record the fact only when the screen confirms it**, in the trainer's own folder:
   ```
   <python> <course>/sources/aire_local.py confirm <platform> <key> --value "<what the screen shows>" --source "on screen, <plan>" --note "<what changed>"
   ```
   Give every field the screen shows. A fact with parts, such as `name.models` with its `by_plan` names, takes `--set by_plan.paid "<name>"` for each part, because a deck that reads an old part keeps showing it. Dated today. Every build on this computer uses it from now on. When nothing changed, confirm the current value anyway: it records that it was checked.
6. **Rebuild** each deck that uses a changed fact and report anything that no longer fits (a `Spec errors:` limit line). Run `screenshots` for any screenshot the change affects.
7. **Share it with everyone.** Say in one line that the trainer can run `<python> <course>/sources/aire_local.py export` and send the zip to the course owner, who folds it in with `python tools/absorb_local.py <zip>` and releases a new version.

## Never

- Never merge a pull request. The training lead reviews and merges.
- Never commit or push unless the person asks. When they do, commits carry no Claude attribution.
- Never update a fact from the release note alone. Release notes say what changed, not what the screen shows.
- Never write into `<course>`. Everything a trainer changes lives in `<local>`.

## Report

Entries found per platform, facts flagged, facts updated (old value, new value, how confirmed), facts left for a person to confirm, decks to rebuild.
