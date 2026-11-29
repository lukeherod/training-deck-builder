---
name: deck-screenshots
description: Captures missing or out-of-date training deck screenshots with Claude in Chrome, in the person's own signed-in Chrome, and files them in the screenshot library. Use when someone asks to take, update or refresh deck screenshots, or the deck check lists missing or stale screenshots. Not part of the main deck build.
---

# Deck screenshots with Claude in Chrome

Takes the screenshots the decks need in the person's own Chrome, with the accounts they are already signed in to, and files each one under its id with `templates/capture_screenshots.py --add`. Separate from the main deck build: the build never opens a browser, it only reads the library.

Use it when the person has Claude in Chrome and at least one platform login. Without either, the capture computer's run (`capture_screenshots.py`, see `docs/screenshots.md`) covers it, and builds use the newest screenshot in the library.

## Rules

- **Never sign in for the person.** At a sign-in, password, two-step or CAPTCHA page, stop and ask them to sign in in that tab, then carry on when they say so.
- **AIRE training accounts or neutral sample data only.** Before filing a screenshot, look at it. If it shows a client name, a real person's email, real chat history or a file name from client work, do not file it: say what showed, and ask the person to clear it or switch account.
- **Look, open and click only.** Opening menus, panels and settings pages is fine. Do not change a setting, connect an app, grant access, buy, upload a file or send anything outside the AI chat without asking first. Typing the slide's example prompt into the chat is fine when the instruction asks for it.
- **Blur history before every screenshot.** Sidebars list past chats and the account email. Before each screenshot, run `javascript_tool` to add a blur style to chat links (Claude `a[href^="/chat/"]`, `/project/`, `/artifact/`; ChatGPT `a[href^="/c/"]`, `/g/`, `/project`; Gemini `a[href^="/app/"]`; Copilot `a[href*="/chat/conversation/"]`) and to any text that contains an email address. A page load removes it, so run it again after each navigation.
- **One screenshot per id**, matching the slide's instruction and "should see" text. If the screen does not match (a renamed menu, a missing option), take no screenshot: report the id and what the screen shows instead, because the fact behind it may be out of date (`facts.md`). When the screen settles a fact, record it in that platform's `facts.md` (value, `checked` date, a note and a change log row) and rebuild to check the slide still fits.
- **Skip what needs more than looking.** Ids that need a paid plan the account lacks, a client's own files, or creating a project, notebook, workspace or agent are skipped and reported, unless the person says to go ahead. Claude in Chrome cannot open Claude's own Settings, Customize or Plugins pages: report those ids for a person to capture.

## Steps

1. **List what is needed.** From the repository root:
   ```
   python templates/capture_screenshots.py --list --json
   ```
   The library is `templates/screenshots/` in this repository, which every build reads. Take the ids with `status` "missing" or "stale", or the ids or platform the person named. Show the count per platform and which platforms they are signed in to before starting.
2. **Load Claude in Chrome** in one ToolSearch call (`tabs_context_mcp`, `tabs_create_mcp`, `navigate`, `computer`, `find`, `read_page`, `resize_window`, `tabs_close_mcp`). Open a new tab and set the window to 1440 x 900 with `resize_window`, so screenshots match the capture standard.
3. **Work platform by platform, ids in order.** Steps of one feature (`.../step-1`, `step-2`) follow on from each other: do them in order without reloading. For each id:
   1. For a `step-1`, open the id's `start` page.
   2. Follow `instruction`, using `find` or `read_page` to locate each control before clicking.
   3. Check the screen against `should_see`.
   4. Take the screenshot with `computer` action `screenshot`, `save_to_disk: true` and no `scale` (a scaled screenshot is saved scaled). The result names the saved image as its image source path. Look at it and check it against the rules above.
   5. File it: `python templates/capture_screenshots.py --add <id> <saved image path>`.
4. **Finish.** Close the tabs you opened. Report what was filed, what was skipped and why, and any screen that no longer matches its slide. Commit the new files in `templates/screenshots/` and push, so every trainer's copy gets them. Remind the person that a second person checks new screenshots before the next build (`docs/screenshots.md`).
