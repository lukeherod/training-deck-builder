# updates: check release notes now

Everyone runs this the same way, with or without the repository. The check only reads vendor pages, and every fact a trainer confirms is kept in their own folder, `<local>/facts/<platform>.yaml` (`<local>` is `$AIRE_LOCAL` or `~/.aire-training`), which every build on that computer reads ahead of the bundled facts. Never edit `<course>/sources/*/facts.md`: it is read only and an upgrade replaces it. The weekly GitHub workflow runs the same check every Monday for the course owner and opens a pull request.

## Steps

1. **Run the check** over the window since the facts were last confirmed. `<python> <course>/sources/update_check.py --terms <platform>` gives each platform's `since` date; use the oldest:
   ```
   <python> <course>/sources/update_check.py --days <days back to that date>
   ```
   With the certificate line from SKILL.md set on a Mac. It matches every release-note entry against the features and menu items the course teaches, writes the report to `<local>/updates/<yyyy-mm-dd>.md`, and prints `INCOMPLETE` with each page it could not read. A page read earlier in the browser counts for 2 days (`--pages` lists them).
2. **Read every page it could not, in this order, then run step 1 again.** Say which way each platform was read.
   1. **Claude in Chrome, first.** Load its tools, open the page in a new tab and call `get_page_text`. When the result is saved to a file, hand it to the check: `<python> <course>/sources/update_check.py --use-page <source url> <file>`. It prints the date range it kept; when that does not reach back to the `since` date, scroll or expand the page and read it again. This works for the ChatGPT release notes and the Gemini app release notes. Close the tab after.
   2. **A web fetch, where Chrome cannot hand the page over.** `get_page_text` takes only the first entry on the Claude changelog (claude.com/changelog), Microsoft Learn and the Google Workspace updates blog. Fetch those pages instead, giving the platform's `terms` from `--terms`: ask for every entry since the `since` date that names a term, or renames, retires, moves or replaces a feature, menu, setting or model, and follow "View more" or the next page until the dates pass `since`. Add the matches to that platform's section of the report in the same format, marked "(read by web fetch)".
   3. **Neither works:** that platform stays unchecked. Say so in the report and the reply; never describe the check as clean.
   Never run JavaScript on claude.ai or claude.com, and never sign in for the trainer.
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
