"""Capture the screenshot library in a signed-in browser.

    python templates/capture_screenshots.py --list         # every id the decks use: have, missing or stale
    python templates/capture_screenshots.py                # capture the missing and stale ids
    python templates/capture_screenshots.py --auto         # replay saved recipes only, no questions (scheduled runs)
    python templates/capture_screenshots.py --list --json  # the same list with instructions and start pages, for a skill
    python templates/capture_screenshots.py --add gemini/settings/step-1 shot.png   # file a screenshot taken any other way
    options: --platform gemini   --id gemini/settings/step-1   --all (recapture everything)   --library DIR   --browser msedge

Runs on a trainer's computer, in Chrome with a profile kept only for capture (~/.aire-capture), signed in
once per platform with an AIRE training account. GitHub cannot run it: the platforms need a real sign-in.

For each id it opens the platform and plays the id's recipe from screenshots.yaml. With no recipe, or when
the screen has changed and the recipe fails, a bar at the top of the window shows the slide's instruction:
click to that screen and press F9 to capture (F8 skips). The clicks are saved as the recipe, so the next
run is automatic. Everything happens in the browser window, so Claude can start it from a skill (in the
background) and nothing waits on a terminal. Close the window to stop.
Saves <library>/<id>/<yyyy-mm-dd>.png at 1440 x 900, 2x, light theme. Old captures are kept.
A second person checks each new capture before it is used (docs/screenshots.md).
Needs: pip install playwright pyyaml python-pptx (it uses the installed Chrome, no browser download)."""
import json, re, subprocess, sys
from datetime import date, datetime, timedelta
from pathlib import Path
import yaml

HERE = Path(__file__).parent
ROOT = HERE.parent
RECIPES = HERE / "screenshots.yaml"        # recipes that ship with the course (read only once installed)
BUNDLED = HERE / "screenshots"             # the library that ships with the course (read only once installed)
sys.path.insert(0, str(ROOT / "sources"))
import aire_local                          # everyone files new captures and recipes in their own folder
PROFILE = Path.home() / ".aire-capture"
STALE_DAYS = 90

# Records each click as a description Playwright can find again: aria-label, else role and name, else text.
# Kept in sessionStorage so it survives a page change on the same site.
RECORD_JS = """
document.addEventListener('keydown', e => {
  if (e.key === 'F9' || e.key === 'F8') { e.preventDefault(); sessionStorage.setItem('aireCmd', e.key === 'F9' ? 'capture' : 'skip'); }
}, true);
document.addEventListener('click', e => {
  if (e.target.closest('#aire-bar')) return;
  const el =e.target.closest('button,a,[role],input,textarea,select,summary,[aria-label]') || e.target;
  const label = (el.getAttribute('aria-label') || '').trim();
  const role = el.getAttribute('role') || ({BUTTON: 'button', A: 'link', SUMMARY: 'button'})[el.tagName] || '';
  const text = (el.innerText || el.value || '').trim().split('\\n')[0].slice(0, 80);
  const step = label ? {label} : role && text ? {role, name: text} : text ? {text} : null;
  if (!step) return;
  const all = JSON.parse(sessionStorage.getItem('aireClicks') || '[]');
  all.push(step);
  sessionStorage.setItem('aireClicks', JSON.stringify(all));
}, true);
"""


def ids_in_decks():
    """{id: {"instruction", "platform", "decks", "facts"}} from every deck.json in the repository."""
    sys.path.insert(0, str(HERE))
    import build_deck
    out = {}
    try: decks = subprocess.run(["git", "ls-files", "*deck.json"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    except OSError: decks = []
    for d in decks or [str(p.relative_to(ROOT)) for p in ROOT.glob("examples/*/deck.json")]:
        p = ROOT / d
        raw = json.loads(p.read_text(encoding="utf-8"))
        spec = json.loads(json.dumps(raw))
        build_deck.resolve(spec, p.parent)
        facts = {}
        if raw.get("facts"):
            fp = (p.parent / raw["facts"]).resolve()
            facts = aire_local.apply_facts(fp.parent.name, yaml.safe_load(fp.read_text(encoding="utf-8").split("---")[1])["facts"])
        for r, s in zip(raw["slides"], spec["slides"]):
            if not s.get("screenshot"): continue
            e = out.setdefault(s["screenshot"], {"instruction": s.get("instruction", ""), "note": s.get("note", ""),
                                                 "platform": s["screenshot"].split("/")[0], "decks": [], "facts": {}})
            e["decks"].append(p.parent.name)
            for ref in re.findall(r"\{\{facts\.([^}]+)\}\}", json.dumps(r)):
                parts = ref.split(".")
                key = next((".".join(parts[:i]) for i in range(len(parts), 0, -1) if ".".join(parts[:i]) in facts), None)
                if key: e["facts"][key] = facts[key].get("checked")
    return out


def status(shot, info, libraries, today):
    """have, missing, or stale (older than STALE_DAYS, or older than a fact on its slide was last confirmed).
    Reads every library, the trainer's own first, and goes by the newest capture."""
    newest = aire_local.newest_shot(shot, *libraries)
    if not newest: return "missing", None
    taken = datetime.strptime(newest.stem, "%Y-%m-%d").date()
    confirmed = [datetime.strptime(str(c), "%d/%m/%Y").date() for c in info["facts"].values() if c]
    if (today - taken).days > STALE_DAYS or any(c > taken for c in confirmed): return "stale", taken
    return "have", taken


def step_key(shot):  # gemini/skills/step-2 sorts after step-1 and before step-10
    m = re.match(r"(.*)/step-(\d+)$", shot)
    return (m[1], int(m[2])) if m else (shot, 0)


BAR_JS = """t => {
  let b = document.getElementById('aire-bar');
  if (!t) { if (b) b.remove(); return null; }
  if (!b) { b = document.createElement('div'); b.id = 'aire-bar'; document.documentElement.appendChild(b); }
  b.style.cssText = 'position:fixed;top:0;left:0;right:0;z-index:2147483647;padding:10px 16px;background:#332A7E;color:#fff;font:14px/1.4 Arial,sans-serif;pointer-events:none;white-space:pre-line';
  b.textContent = t;
  const c = sessionStorage.getItem('aireCmd'); sessionStorage.removeItem('aireCmd'); return c;
}"""


def wait_for_key(ctx, text, poll=0.4):
    """Show the instruction bar on the active tab until the trainer presses F9 (capture) or F8 (skip).
    Returns (command, page); command None when the window is closed."""
    while True:
        pages = [p for p in ctx.pages if not p.is_closed()]
        if not pages: return None, None
        page = pages[-1]
        try:
            cmd = page.evaluate(BAR_JS, text)
            if cmd:
                page.evaluate(BAR_JS, "")  # never in the capture
                return cmd, page
            page.wait_for_timeout(int(poll * 1000))
        except Exception:  # the page is changing; try again
            try: page.wait_for_timeout(int(poll * 1000))
            except Exception: pass


def recorded(page):
    try:
        steps = page.evaluate("JSON.parse(sessionStorage.getItem('aireClicks') || '[]')")
        page.evaluate("sessionStorage.removeItem('aireClicks')")
        return steps
    except Exception:
        return []


def replay(page, recipe, navigate=True):
    """Play a recipe; raises when a step cannot be found (the screen has changed)."""
    if navigate and recipe.get("url"):
        page.goto(recipe["url"], wait_until="domcontentloaded")
    for step in recipe.get("steps", []):
        if "label" in step: loc = page.get_by_label(step["label"], exact=True)
        elif "role" in step: loc = page.get_by_role(step["role"], name=step["name"], exact=True)
        elif "text" in step: loc = page.get_by_text(step["text"], exact=True)
        elif "press" in step: page.keyboard.press(step["press"]); continue
        else: raise ValueError(f"unknown step {step}")
        loc.first.click(timeout=10_000)
        page.wait_for_timeout(600)
    page.wait_for_timeout(int(recipe.get("wait", 1.5) * 1000))  # let animations settle


# Blurs past chats in each platform's sidebar and any text holding an email address, so a capture never
# shows real history or a person's address (docs/screenshots.md, rule 1). Runs right before every capture.
BLUR_JS = """
() => {
  const css = 'a[href^="/chat/"],a[href^="/project/"],a[href^="/artifact/"],a[href^="/c/"],a[href^="/g/"],'
    + 'a[href^="/project"],a[href^="/app/"],a[href*="/chat/conversation/"]{filter:blur(6px)!important}';
  if (!document.getElementById('aire-blur')) {
    const s = document.createElement('style'); s.id = 'aire-blur'; s.textContent = css; document.head.appendChild(s);
  }
  const email = /[\\w.+-]+@[\\w-]+\\.[\\w.]+/;
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n = 0;
  while (walk.nextNode()) {
    const el = walk.currentNode.parentElement;
    if (el && email.test(walk.currentNode.textContent) && !el.closest('#aire-bar')) { el.style.filter = 'blur(6px)'; n++; }
  }
  return n;
}
"""


def capture(page, library, shot, today):
    out = library / shot / f"{today:%Y-%m-%d}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    page.evaluate("document.getElementById('aire-bar')?.remove()")
    page.evaluate(BLUR_JS)
    page.screenshot(path=str(out))  # ponytail: whole window; add a crop selector to the recipe if a panel is needed
    return out


def run(todo, info, library, auto, today, browser="chrome"):
    from playwright.sync_api import sync_playwright
    bundled = yaml.safe_load(RECIPES.read_text(encoding="utf-8")) or {}
    mine_file = aire_local.recipes_file()
    book = (yaml.safe_load(mine_file.read_text(encoding="utf-8")) or {}) if mine_file.exists() else {}
    book["shots"] = book.get("shots") or {}
    starts = {**(bundled.get("platforms") or {}), **(book.get("platforms") or {})}
    recipes = {**(bundled.get("shots") or {}), **book["shots"]}  # a recipe learned here wins
    done, skipped = [], []
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            str(PROFILE), channel=browser, headless=False, viewport={"width": 1440, "height": 900},
            device_scale_factor=2, color_scheme="light", locale="en-AU")
        ctx.add_init_script(RECORD_JS)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        current, last = None, None
        for n, shot in enumerate(todo, 1):
            platform = info[shot]["platform"]
            if platform != current:
                current = platform
                page.goto(starts.get(platform, {}).get("start", "about:blank"), wait_until="domcontentloaded")
                if not auto:
                    cmd, page = wait_for_key(ctx, f"{platform.capitalize()}: sign in to the AIRE training account if asked, then press F9 to start. Close this window to stop.")
                    if not cmd: break
            follows = last and step_key(last)[0] == step_key(shot)[0] and step_key(shot)[1] == step_key(last)[1] + 1
            recipe = recipes.get(shot)
            try:
                if not recipe: raise LookupError("no recipe yet")
                replay(page, recipe, navigate=not follows)
            except Exception as e:
                if auto:
                    skipped.append(f"{shot}: {e}".splitlines()[0]); last = None; continue
                start_url = page.url if follows else starts.get(platform, {}).get("start", page.url)
                if not follows: page.goto(start_url, wait_until="domcontentloaded")
                recorded(page)
                failed = f" (the saved clicks no longer work)" if recipe else ""
                cmd, page = wait_for_key(ctx, f"{n} of {len(todo)}: {shot}{failed}\nDo: {info[shot]['instruction']}"
                                         + (f"   You should see: {info[shot]['note']}" if info[shot]["note"] else "")
                                         + "\nClick to that screen, then press F9 to capture.   F8 skips.")
                if not cmd: break
                if cmd == "skip": skipped.append(f"{shot}: skipped"); last = None; continue
                recipes[shot] = book["shots"][shot] = {"url": start_url, "steps": recorded(page)}
                mine_file.parent.mkdir(parents=True, exist_ok=True)
                mine_file.write_text(yaml.safe_dump(book, sort_keys=False, allow_unicode=True), encoding="utf-8")
            done.append(capture(page, library, shot, today))
            print(f"saved {done[-1].relative_to(library)}", flush=True)
            last = shot
        try: ctx.close()
        except Exception: pass
    print(f"\n{len(done)} captured, {len(skipped)} not captured.")
    for s in skipped: print(f"  not captured: {s}")
    if done: print("A second person checks each new capture against its slide before the next build (docs/screenshots.md).")
    return done, skipped


def main(argv):
    def opt(name, default=None):
        return argv[argv.index(name) + 1] if name in argv else default
    library = Path(opt("--library") or aire_local.shots_dir())  # where new captures go
    libraries = [library, BUNDLED]                              # where captures are read from, newest wins
    today = date.today()
    info = ids_in_decks()
    if "--add" in argv:  # a screenshot taken another way (Claude in Chrome, by hand), filed under its id and date
        shot, src = argv[argv.index("--add") + 1], Path(argv[argv.index("--add") + 2])
        if shot not in info: sys.exit(f"{shot} is not used by any deck; check the id with --list")
        from PIL import Image
        if sys.platform == "win32" and not str(src).startswith("\\\\?\\"):  # Claude's saved images can pass Windows' 260-character limit
            src = Path("\\\\?\\" + str(src.resolve()))
        out = library / shot / f"{today:%Y-%m-%d}.png"
        im = Image.open(src)
        if im.width < 1200:
            sys.exit(f"{src} is {im.width} px wide; the library needs 1200 or more. Take it at 1440 x 900, or use the capture window.")
        out.parent.mkdir(parents=True, exist_ok=True)
        im.convert("RGB").save(out)
        if opt("--highlight"):  # the part of the screen the step asks the reader to click: x0,y0,x1,y1 in this image
            box = [int(v) for v in opt("--highlight").split(",")]
            if len(box) != 4 or not (0 <= box[0] < box[2] <= im.width and 0 <= box[1] < box[3] <= im.height):
                sys.exit(f"--highlight must be x0,y0,x1,y1 inside the {im.width} x {im.height} image")
            book_file = (Path(opt("--library")).parent / "screenshots.yaml") if opt("--library") else aire_local.recipes_file()
            text = book_file.read_text(encoding="utf-8") if book_file.exists() else ""
            header = "".join(l for l in text.splitlines(keepends=True) if l.startswith("#"))
            book = yaml.safe_load(text) or {}
            book.setdefault("highlights", {})[shot] = {"taken": f"{today:%Y-%m-%d}", "box": box}
            book_file.parent.mkdir(parents=True, exist_ok=True)
            book_file.write_text(header + yaml.safe_dump(book, sort_keys=False, allow_unicode=True), encoding="utf-8")
            print(f"highlight {box} recorded in {book_file}")
        return print(f"saved {out}")
    if "--json" in argv:
        starts = (yaml.safe_load(RECIPES.read_text(encoding="utf-8")) or {}).get("platforms", {})
        if aire_local.recipes_file().exists():
            starts = {**starts, **((yaml.safe_load(aire_local.recipes_file().read_text(encoding="utf-8")) or {}).get("platforms") or {})}
        return print(json.dumps([{"id": s, "status": rows_s[0], "taken": f"{rows_s[1]:%d/%m/%Y}" if rows_s[1] else None,
                                  "platform": info[s]["platform"], "start": starts.get(info[s]["platform"], {}).get("start"),
                                  "instruction": info[s]["instruction"], "should_see": info[s]["note"],
                                  "decks": sorted(set(info[s]["decks"]))}
                                 for s in sorted(info, key=step_key) for rows_s in [status(s, info[s], libraries, today)]], indent=1))
    rows = {s: status(s, i, libraries, today) for s, i in info.items()}
    pick = [s for s in sorted(info, key=step_key)
            if (not opt("--platform") or info[s]["platform"] == opt("--platform"))
            and (not opt("--id") or s == opt("--id"))
            and ("--all" in argv or opt("--id") or rows[s][0] != "have")]
    if "--list" in argv:
        for s in sorted(info, key=step_key):
            st, taken = rows[s]
            print(f"{st:8} {s:45} {f'{taken:%d/%m/%Y}' if taken else '':10} {', '.join(sorted(set(info[s]['decks'])))}")
        counts = {k: sum(1 for v in rows.values() if v[0] == k) for k in ("have", "missing", "stale")}
        print(f"\n{len(info)} ids: {counts['have']} have, {counts['missing']} missing, {counts['stale']} stale")
        return
    if not pick: return print("Nothing to capture.")
    browser = opt("--browser", "chrome")  # chrome or msedge: the installed browser Playwright drives
    if browser not in ("chrome", "msedge"): sys.exit("--browser is chrome or msedge")
    run(pick, info, library, "--auto" in argv, today, browser)


if __name__ == "__main__":
    main(sys.argv[1:])
