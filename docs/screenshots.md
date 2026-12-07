# Screenshots

How screenshots are named, captured and kept current.

## Slides point to an id, never to a file

A walkthrough slide asks for a screenshot id such as `claude/skills/step-2`. The builder finds the current capture for that id. A recapture is a data change, not a content change: add the new capture and every deck that uses the id updates on its next build.

Each screenshot is tied to the platform fact it proves. When the weekly check (`update-check.md`) flags a fact as possibly stale, its screenshot is flagged too, and the new capture and the new fact value are approved together.

## Naming

| Thing | Pattern | Example |
|---|---|---|
| Screenshot id | `<platform>/<feature>`, lowercase kebab-case, no dates or versions | `claude/skills-list`, `copilot/word-draft-pane` |
| Walkthrough step | `<platform>/<feature>/step-<n>`, one per click | `claude/skills-upload/step-3` |
| Plan variant (only when the screen really differs) | `<platform>/<feature>@<plan>` | `chatgpt/connectors@enterprise` |
| Capture file | `<id>/<capture date>.png` | `claude/skills-list/2026-11-12.png` |

- **Use the same feature name across platforms** where the concept matches (`claude/projects`, `chatgpt/projects`), so a shared slide can ask for `<platform>/projects`.
- **Capture dates in file names use yyyy-mm-dd** so files sort in date order. Dates shown to people stay dd/mm/yyyy.
- **Old captures are kept, not overwritten**, so a delivered deck can be rebuilt as it was.

## Where they live

The library lives in the repository, in `templates/screenshots/`, under the naming rule above. The build, `capture_screenshots.py` and the skill's `screenshots` command use it by default, and a new capture is committed like any other change. To use another folder, point the spec's `screenshots` field at a folder. The builder uses `screenshots/<id>.png` or the newest file in `screenshots/<id>/`. A missing id is listed at build and the slide shows a labelled empty frame.

## Capturing

`templates/capture_screenshots.py` captures the library. It runs on a trainer's computer, not on GitHub: the platforms need a real sign-in, and it never handles a password.

1. **See what is needed.** `python templates/capture_screenshots.py --list` lists every id the decks use as have, missing or stale. A capture is stale when it is over 90 days old, or when a fact on its slide was confirmed after it was taken.
2. **First capture of an id.** Run `python templates/capture_screenshots.py`. It opens Chrome in a profile kept only for capture. Sign in once per platform with the AIRE training account. For each id a bar at the top of the window shows the slide's instruction; click to that screen and press F9 to capture (F8 skips, closing the window stops). Your clicks are saved to `templates/screenshots.yaml` as the id's recipe. Nothing waits on a terminal, so a skill can start the run in the background.
3. **Every capture after that is automatic.** The script replays each recipe and saves the new capture. `--auto` replays recipes only and asks nothing, so it can run on a schedule (for example weekly, in Windows Task Scheduler) on the capture computer.
4. **A changed screen heals itself.** When a recipe fails because a label or menu changed, `--auto` lists the id; the next interactive run asks you to click through again and saves the new recipe.
5. **Commit the recipes.** `screenshots.yaml` is shared, so every trainer's capture computer replays the same clicks.

**From the skill.** `/training-deck-builder screenshots` lists what is missing or stale and takes them in Claude in Chrome, in the trainer's own signed-in Chrome. At a sign-in page it stops and asks the trainer to sign in. Claude Settings and Customize pages are closed to Claude in Chrome, so those ids, and any run without the extension, go to this script in the background (`--browser msedge` for Edge). Screens the script cannot reach (the desktop Office apps, OneDrive) are taken by hand and filed with `capture_screenshots.py --add <id> <image>`. The script blurs past chats and email addresses before every capture. The main deck build never opens a browser; it reads whatever the library holds.

Captures are whole-window, 1440 x 900 at 2x, light theme. Check each one against the standard below before the next build.

## Capture standard

1. **AIRE accounts or neutral sample data only.** Never capture real client names, emails or file names. Blur anything that slips through.
2. **Fixed conditions:** browser window 1440 x 900 at 2x, light theme, English interface, no personal avatar.
3. **One action per capture**, matching the walkthrough layout. Two clicks means two step ids.
4. **Crop to the panel that matters**, with the click target in the middle third. Full screen only for the platform tour's home screen.
5. **A second person checks** each capture against the fact's value before it is used.

The orange callout around the click target is drawn by the design system's walkthrough style, not baked into the image, so a brand change needs no recaptures.

## Stale captures

A capture whose fact is flagged by the weekly check is stale. The deck still builds, with a warning listing every stale id for the trainer.
