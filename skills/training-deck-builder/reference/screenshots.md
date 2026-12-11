# screenshots: take missing or stale screenshots

## Contents

- Rules
- Route A: Claude in Chrome (first choice)
- Route B: the capture script (no extension, or screens Claude in Chrome cannot open)
- Route C: by hand
- Finish

Everyone takes screenshots the same way, with or without the repository. A new capture is filed in the trainer's own folder, `<local>/screenshots/<id>/<yyyy-mm-dd>.png`, where `<local>` is `$AIRE_LOCAL` or `~/.aire-training`. Every build on that computer reads it ahead of the library in `<course>/templates/screenshots/`, newest date wins, so the trainer's decks use it straight away. The bundled library is read only: never write into `<course>`. `<course>/templates/capture_screenshots.py --list --json` gives, for each id, its status across both, the page, the instruction and what the screen should show.

## Rules

- **Never sign in for the trainer, never type a password.** At a sign-in page, stop, tell them which tab and which account (the AIRE training account for that platform), and wait until they say it is done.
- **AIRE training accounts or neutral sample data only.** Look at every new capture before filing it. A client name, a real person's email, real chat history or a client file name: delete the file and say what showed.
- **Blur before every capture.** Past chats, email addresses and the trainer's own name (the greeting, such as "Back at it, <name>", and the account button) are blurred: by the page script in Route A step 4 where it can run, or in the saved image with Pillow where it cannot (claude.ai and claude.com refuse page scripts). Also cover browser-extension icons that sit over the page, such as Grammarly. Pinned or recent chat titles are history: blur them.
- **Highlight what to click.** Every capture records the box around the part of the screen its instruction asks the reader to click or look at, in the saved image's pixels: `--highlight x0,y0,x1,y1` with `--add`. The build dims the rest of the screenshot and outlines the box in AIRE Orange. A box belongs to its capture: a retaken screenshot needs its own.
- **Look, open and click only.** Never send a message, save a setting, upload or delete. Close any dialog you opened.
- **A screen that no longer matches its slide** (renamed menu, missing option): skip it, report the id and what the screen shows. The fact behind it may be out of date (`facts.md`).

## Route A: Claude in Chrome (first choice)

Uses the trainer's own Chrome, where they are already signed in.

1. **List what is needed.** `<python> <course>/templates/capture_screenshots.py --list --json`. Take the ids marked `missing` or `stale`, or the platform or ids the trainer named. Tell them the count per platform. Set aside the ids Route A cannot reach: Claude Settings and Customize pages (Claude in Chrome does not open claude.ai settings), `in-apps` ids (desktop Office apps) and `sharepoint-shortcut` ids (OneDrive and File Explorer). They go to Route B or C.
2. **Connect.** Load the Claude in Chrome tools in one ToolSearch call (tabs_context_mcp, tabs_create_mcp, navigate, computer, find, read_page, javascript_tool, resize_window, tabs_close_mcp). Call `tabs_context_mcp`. Not connected: tell the trainer to open Chrome, click the Claude icon in the toolbar and sign in with their AIRE account (install it from the Chrome Web Store if missing), then try once more. Still not connected: use Route B.
3. **Open the platform** in a new tab (`tabs_create_mcp`, then `navigate` to the platform's start page in the `--list --json` output) and `resize_window` to 1440 x 900. Take a screenshot to see the page. A sign-in page, an account picker or a consent screen: stop and ask the trainer to sign in in that tab with the training account, then continue when they say so. The wrong account or plan showing (check the label in the corner): stop and ask them to switch. The decks teach the business plans: ChatGPT Business, Microsoft 365 Copilot (a work account, not consumer Copilot), Claude Team or Enterprise, Gemini in Google Workspace. A Free, Plus or Personal label means the screens differ, so capture nothing on it.
4. **For each id:** follow its "instruction" with `find` and `computer` clicks until the screen matches "should see". Then run this with `javascript_tool` to blur history and emails:
   ```js
   (() => {
     const sel = 'a[href^="/chat/"],a[href^="/c/"],a[href^="/g/"],a[href^="/project/"],a[href^="/project"],a[href^="/artifact/"],a[href^="/app/"]';
     document.querySelectorAll(sel).forEach(a => a.style.filter = 'blur(6px)');
     const email = /[\w.+-]+@[\w-]+\.[\w.-]+/;
     const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
     while (walk.nextNode()) { const n = walk.currentNode;
       if (email.test(n.textContent) && n.parentElement) n.parentElement.style.filter = 'blur(6px)'; }
     return 'blurred';
   })()
   ```
   Take the screenshot with `computer` action `screenshot` and `save_to_disk: true`. Look at it. If it passes the rules, file it:
   ```
   <python> <course>/templates/capture_screenshots.py --add <id> <saved screenshot path> --highlight <x0,y0,x1,y1>
   ```
   The script refuses an image under 1200 px wide: then use Route B for that id.
5. **Close the tabs you opened** when the platform is done.

## Route B: the capture script

For ids Route A cannot reach, or when Claude in Chrome is not connected. `<course>/templates/capture_screenshots.py` opens the installed Chrome (`--browser msedge` for Edge) in its own window with a capture-only profile (`~/.aire-capture`). It needs Playwright (`<python> -m pip install playwright`), no browser download.

1. Start it in the background so this conversation stays free: `<python> <course>/templates/capture_screenshots.py --platform <platform>` (or `--id <id>`).
2. Tell the trainer, in this order:
   1. A separate Chrome window has opened, with a purple bar across the top.
   2. Sign in there if asked (once per platform; the sign-in is kept), then press F9.
   3. For each screenshot the bar shows what to do and what to see. Click to that screen, F9 to capture, F8 to skip.
   4. Close the window to stop early.
3. Its clicks are saved as recipes in `<local>/screenshots.yaml`; later runs on this computer replay them with no one at the keyboard (`--auto`).
4. When it finishes, read its `saved` lines and `not captured` list, and open each new PNG with Read to check it.

## Route C: by hand

Desktop Office apps, OneDrive and File Explorer. Ask the trainer to take the screen (Cmd+Shift+4 or Windows+Shift+S), blur any history or email, and give the file path. Look at it, then `--add <id> <path>`.

## Finish

1. Rebuild the decks that use the new ids (SKILL.md, Workflow step 5) and render one changed slide to show the screenshot in place. Called from a deck build: read the `Screenshots: <n> missing` line and go round again for what is left (SKILL.md, Workflow step 6).
2. Nothing is skipped quietly. A blocked id (sign-in, wrong plan, extension not connected, capture window closed) goes back to the trainer with the one step that unblocks it, then you try again. Report what was filed, by which route, and for each id still missing: why, and the fix. Any screen that no longer matches its slide is reported too.
3. **Share them with everyone.** The new captures already serve this trainer's decks. To give them to every trainer, run `<python> <course>/sources/aire_local.py export` and ask the trainer to send the zip it writes to the course owner. The course owner folds it in with `python tools/absorb_local.py <zip>`, checks each capture against its slide, commits and releases a new version. Say this in one line; do not ask the trainer to do anything else.
