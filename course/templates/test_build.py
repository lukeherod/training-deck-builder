"""Smallest check that the builder and its spec checks still work: python test_build.py"""
import json, tempfile
from pathlib import Path
from pptx import Presentation
import build_deck as b

here = Path(__file__).parent
bad = {"slides": [{"layout": "content", "header": "Bad \u2014 header!", "cards": [{"title": "x"}, {"title": "{{facts.name.x}}"}]},
                  {"layout": "nope"}, {"layout": "content", "header": "x", "orb": "top"}]}
errs = b.check(bad)
assert any("em dash" in e for e in errs) and any("exclamation" in e for e in errs)
assert any("unresolved" in e for e in errs) and any("unknown layout" in e for e in errs), errs
assert any("orb must be" in e for e in errs), errs
# limits come from the list a field sits in, not only its own name
lim = {"slides": [
    {"layout": "steps", "header": "x", "steps": [{"title": "t" * 25, "body": "b" * 111}] * 3},
    {"layout": "timer", "header": "x", "time": "05:00", "tasks": ["t" * 61]},
    {"layout": "stat", "header": "x", "source": "s", "stats": [{"figure": "1", "label": "l" * 60}] * 2},
    {"layout": "handout", "header": "x", "fields": [{"label": "l", "body": "f" * 170}] * 3},
    {"layout": "content", "header": "1\u20135 cards", "cards": [{"title": "a"}, {"title": "b"}]},
    {"layout": "prompt", "header": "x", "prompt": "Ask 1\u20135 things!\n[... The full prompt is in your workbook.]"}]}
errs = b.check(lim)
for want in ("steps[0].title: 25 chars, limit 24", "steps[0].body: 111 chars, limit 110", "tasks[0]: 61 chars, limit 60",
             "en dash", "add full_prompt"):
    assert any(want in e for e in errs), (want, errs)
assert not any("stats" in e or "fields" in e or ("slide 6.prompt" in e) for e in errs), errs
lim["slides"][5]["full_prompt"] = "Ask 1\u20135 things!"
assert not any("full_prompt" in e for e in b.check(lim))
for spec in ["master.json", "test/claude-101-module-3.json"]:
    out = Path(tempfile.mkdtemp()) / "out.pptx"
    n = b.build(json.loads((here / spec).read_text(encoding="utf-8")), out)
    assert len(Presentation(out).slides) == n
# the notes point to the full prompt without repeating it (the workbook's leak check); a missing screenshot id is listed
out = Path(tempfile.mkdtemp()) / "out.pptx"
b.build({"slides": [{"layout": "prompt", "header": "x", "label": "Prompt / x", "prompt": "Short [...]", "full_prompt": "Whole text"},
                    {"layout": "walkthrough", "header": "x", "instruction": "Click", "screenshot": "test/nothing/step-1"}]}, out)
notes = Presentation(out).slides[0].notes_slide.notes_text_frame.text
assert "Whole text" not in notes and "in the workbook" in notes, notes
# the workbook-generator gets the whole prompt from the copyables file, not the notes
cps = json.loads(out.with_suffix(".copyables.json").read_text(encoding="utf-8"))
assert cps == [{"id": "x", "label": "x", "slide": 1, "page": "", "text": "Whole text"}], cps
# every deck lists the facts it uses that were never confirmed (offline part of the deck check)
import sys; sys.path.insert(0, str(here.parent / "sources")); import update_check
w = update_check.deck_check(here.parent / "examples/sample-gemini-101/deck.json", fetch_notes=False)
assert any("never confirmed" in x and "path.memory" in x for x in w), w
assert b.MISSING == ["test/nothing/step-1"], b.MISSING
# orbs: both looks put some on body slides, never 2 running, never under a takeaway, same on rebuild
spec = json.loads((here / "test/claude-101.json").read_text(encoding="utf-8"))
def orbs(look):
    out = Path(tempfile.mkdtemp()) / "out.pptx"
    b.build(dict(json.loads(json.dumps(spec)), look=look), out, here / "test")
    return [i for i, sl in enumerate(Presentation(out).slides, 1)
            if spec["slides"][i - 1]["layout"] not in ("title", "section") and any(sh.name == "Orb" for sh in sl.shapes)]
for look in ("training", "classic"):
    o = orbs(look)
    assert 0 < len(o) < len(spec["slides"]) / 3 and all(b2 - a > 1 for a, b2 in zip(o, o[1:])) and o == orbs(look), o
    assert not any(spec["slides"][i - 1].get("takeaway") for i in o), o
print("ok")
# cream tone: cream ground, no orb even when forced, dark wordmark, bad tone caught
cream = {"slides": [{"layout": "content", "header": "Cream", "tone": "cream", "orb": "dome-left",
                     "cards": [{"title": "a", "body": "b"}, {"title": "c", "body": "d"}], "takeaway": "t"}]}
out = Path(tempfile.mkdtemp()) / "cream.pptx"
b.build(cream, out)
sl = Presentation(out).slides[0]
assert str(sl.background.fill.fore_color.rgb) == b.CREAM and not any(sh.name == "Orb" for sh in sl.shapes)
assert any("tone must be" in e for e in b.check({"slides": [{"layout": "content", "header": "x", "tone": "pink", "cards": []}]}))
print("cream ok")
# plain card rows rotate through 4 designs; every style builds on both grounds; a bad style is caught
cards = lambda k: [{"title": f"Title {i}", "body": "A body line that wraps a little."} for i in range(k)]
rot = {"slides": [{"layout": "content", "header": f"R{i}", "cards": cards(3)} for i in range(5)]}
out = Path(tempfile.mkdtemp()) / "rot.pptx"
b.build(rot, out)
marks = [{sh.name for sh in sl.shapes} for sl in Presentation(out).slides]
assert "Card1" in marks[0] and "Row1Title" in marks[1] and "Feature" in marks[2] and "Col1Title" in marks[3] and "Card1" in marks[4], marks
for tone in (None, "cream"):
    for style, ks in (("cards", (2, 3, 4)), ("list", (2, 3, 4)), ("feature", (2, 3)), ("columns", (2, 3, 4)), ("bands", (3,)), ("grid", (4,))):
        for k in ks:
            s = {"layout": "content", "header": "x", "style": style, "cards": cards(k), "takeaway": "t"}
            if tone: s["tone"] = tone
            b.build({"slides": [s]}, Path(tempfile.mkdtemp()) / "s.pptx")
b.build({"slides": [{"layout": "content", "header": "x", "cards": cards(3)}] * 2 + [{"layout": "content", "header": "x", "cards": cards(4)}]}, out)
assert "Feature" not in {sh.name for sh in Presentation(out).slides[2].shapes}
assert any("style is" in e for e in b.check({"slides": [{"layout": "content", "header": "x", "style": "wavy", "cards": cards(2)}]}))
print("styles ok")
