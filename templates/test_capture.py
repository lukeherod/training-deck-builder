"""Needs Chrome and playwright: python test_capture.py. Records clicks on a local page, replay them as a recipe, capture: the capture script's moving parts."""
import sys, tempfile
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import capture_screenshots as c
from playwright.sync_api import sync_playwright
from PIL import Image

tmp = Path(tempfile.mkdtemp())
html = tmp / "app.html"
html.write_text("""<html><body>
<button aria-label="Settings and help" onclick="document.getElementById('menu').hidden=false">Gear</button>
<div id="menu" hidden><div role="menuitem" onclick="document.getElementById('panel').hidden=false">Saved info</div></div>
<div id="panel" hidden><h1>Your saved info</h1></div><p id="who">pat@example.com</p><a id="old" href="/chat/1">Old chat</a></body></html>""", encoding="utf-8")
with sync_playwright() as pw:
    ctx = pw.chromium.launch_persistent_context(str(tmp / "profile"), channel="chrome", headless=True,
                                                viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    ctx.add_init_script(c.RECORD_JS)
    page = ctx.new_page()
    page.goto(html.as_uri())
    page.click("button"); page.click("text=Saved info")            # a trainer clicking through
    steps = c.recorded(page)
    assert steps == [{"label": "Settings and help"}, {"role": "menuitem", "name": "Saved info"}], steps
    page.reload(); assert not page.is_visible("h1")
    c.replay(page, {"url": html.as_uri(), "steps": steps, "wait": 0.2})   # next run: no one at the keyboard
    assert page.is_visible("h1")
    page.evaluate(c.BAR_JS, "Do: open Saved info")               # guided: the bar shows, F9 captures
    assert page.is_visible("#aire-bar")
    page.keyboard.press("F9")
    cmd, page = c.wait_for_key(ctx, "Do: open Saved info")
    assert cmd == "capture" and not page.query_selector("#aire-bar"), cmd
    page.keyboard.press("F8")
    assert c.wait_for_key(ctx, "next")[0] == "skip"
    out = c.capture(page, tmp / "lib", "test/saved-info/step-1", date(2026, 11, 29))
    assert Image.open(out).size == (2880, 1800), Image.open(out).size
    assert "blur" in page.eval_on_selector("#who", "e => getComputedStyle(e).filter"), "email not blurred"
    assert "blur" in page.eval_on_selector("#old", "e => getComputedStyle(e).filter"), "chat link not blurred"
    try:
        c.replay(page, {"url": html.as_uri(), "steps": [{"label": "Renamed button"}]})
        raise SystemExit("a changed screen should fail the replay")
    except Exception as e:
        assert "Timeout" in type(e).__name__ or "Timeout" in str(e), e
    ctx.close()
assert c.status("test/saved-info/step-1", {"facts": {"x": "30/11/2026"}}, tmp / "lib", date(2026, 12, 1))[0] == "stale"
assert c.status("test/saved-info/step-1", {"facts": {"x": "01/11/2026"}}, tmp / "lib", date(2026, 12, 1))[0] == "have"
assert c.status("test/saved-info/step-1", {"facts": {}}, tmp / "lib", date(2027, 6, 1))[0] == "stale"
print("capture ok:", out.name)
