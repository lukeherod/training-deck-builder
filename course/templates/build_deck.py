"""Build an AIRE training deck (.pptx) from a JSON slide spec.

Positions follow the AIRE Design System MASTER slide specs (inches, points).
The default look, "training", blends the 2 newest decks:
the newest deck (Alfabet, orange Space Mono labels, module names in orange) and the classic deck
(Instrument Serif client line on the title slide, orbs on about 1 in 5 body
slides, section orbs alternating dome and corner). "classic" keeps the older look
(Arial, gold labels, Montserrat key lines, orbs on about 1 in 5 body slides);
"design-system" keeps the design system's white body slides. Logos and orbs
are the design system's own files in assets/; nothing is drawn or approximated.

    python build_deck.py spec.json out.pptx

Spec: {"look": "training", "screenshots": "<folder>", "slides": [{"layout": "title", ...fields}, ...]}.
Screenshot ids resolve to <folder>/<id>.png or the newest .png in <folder>/<id>/
(default folder: templates/screenshots); every missing id is printed at build.
Needs python-pptx. Fonts not on the presenting machine are substituted by
PowerPoint silently: install fonts/ first.
"""
import json, random, re, sys
from pathlib import Path
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt, Emu

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "sources"))
import aire_local  # the trainer's own screenshots and confirmed facts, read ahead of the bundled course
ASSETS = HERE / "assets"

# Design system tokens (tokens.css, Nov 2026)
INK, WHITE = "1A1715", "FFFFFF"
INDIGO, MAGENTA, ORANGE, CREAM = "332A7E", "9F2959", "DF6F2C", "F9E7C0"
GRAY50, GRAY100, GRAY200, GRAY600, GRAY700 = "F0EDE8", "E8E5E1", "C9C7C3", "6B6966", "5C5957"
INK800 = "262320"                    # dark-mode surface-raised
MONO = "Space Mono"

# Colours and fonts per look. Classic values read from the reference deck's own
# text styles in Google Slides on 16/11/2026. Text is white, not the deck's
# gold card titles; only the small labels stay gold.
LOOKS = {
    # The default blends the 2 newest decks. From the newest deck: Alfabet titles and Alfabet Light body on ink, Space
    # Mono labels in orange, module names in orange. From the classic deck: the
    # Instrument Serif client line on the title slide, and orbs on about 1 in 5 body
    # slides; section slides alternate the dome and the corner orb.
    "training": dict(
        bg=INK, dark_body=True, head=("Alfabet", 28, True, "FFFEFB"),
        display="Alfabet Black", display_bold=False, serif="Instrument Serif", key_font="Alfabet",
        body_font="Alfabet Light", text="FFFEFB", muted="D9D2CB", label=ORANGE, label_track=0.16,
        title="FFFEFB", card_fill=INK800, card_line="3A3734", shadow=False,
        footer="A9A6A3", figure="FFFEFB", risk=CREAM, marker=(ORANGE, INK),
        frame=INK800, theme_font="Alfabet", orb_rate=0.22, section_orb="mix",
        section_title=ORANGE),
    "classic": dict(
        bg=INK, dark_body=True, head=("Arial", 28, True, "EEEEEE"),
        display="Arial", display_bold=True, serif="Instrument Serif", key_font="Montserrat",
        body_font="Arial", text="FFFFFF", muted="D9D6D2", label="FEDC59", label_track=0.08,
        title="FFFFFF", card_fill=INK800, card_line="3A3734", shadow=False,
        footer="A9A6A3", figure="FFFFFF", risk=ORANGE, marker=("FFDE59", INK),
        frame=INK800, theme_font="Arial", orb_rate=0.22),
    "design-system": dict(
        bg=WHITE, dark_body=False, head=("Alfabet", 34, True, INK),
        display="Alfabet Black", display_bold=False, serif=None, key_font="Alfabet",
        body_font="Alfabet", text=INK, muted=GRAY700, label=INDIGO, label_track=0.16,
        title=INK, card_fill=WHITE, card_line=GRAY100, shadow=True,
        footer=GRAY600, figure=INDIGO, risk=MAGENTA, marker=(INDIGO, WHITE),
        frame=GRAY50, theme_font="Alfabet", orb_rate=0),
}
DEFAULT_LOOK = "training"
L = LOOKS[DEFAULT_LOOK]

# Cream body slides, as the newest deck uses for the platform tour and the prompting
# cards: spec "tone": "cream" on any body slide. Background is the design
# system's Cream (#F9E7C0, measured on the newest deck); ink text, magenta
# labels, off-white cards, the dark wordmark, an ink takeaway bar, no orb.
CREAM_TONE = dict(cream=True, bg=CREAM, head=None, text=INK, muted=GRAY700, label=MAGENTA,
                  title=INK, card_fill="FFFBF2", card_line="E6D3AC", footer=GRAY600,
                  figure=INK, risk=MAGENTA, marker=(MAGENTA, WHITE), frame="FFFBF2")
SHOTS = HERE / "screenshots"         # screenshot library root; spec "screenshots" overrides
MISSING = []                         # screenshot ids not found in the library, printed at build

# Body-slide orbs, as in the classic deck: most body slides have none; about 1 in
# 5 carries one, in either bottom corner, at varying sizes, using both orb files.
# file, height/width, share of the width that shows and share of the height
# above the glow (both read from the transparent PNGs), size range in inches
# (corner: height; dome: width), most it may sink off the bottom (share of height).
ORBS = {"corner": ("AIRE_Slide_Orb_Corner.png", 713 / 532, 0.70, 0.25, (1.5, 2.6), 0.2),
        "dome": ("AIRE_Slide_Orb_Dome.png", 1051 / 1609, 0.66, 0.79, (6.5, 9.0), 0.03)}
ORB_CHOICES = [f"{k}-{side}" for k in ORBS for side in ("right", "left")]
ORB = None                           # (side, inches in from that edge, top of the glow) on the current slide
RNG = None                           # per-deck random.Random, so a rebuild gives the same deck
LAST_ORB = 0                         # slide number of the last body orb
SECTIONS = 0                         # section slides so far, so the mixed look alternates orbs
PLAIN = 0                            # content slides with no style so far, for the rotation

W, H, M = 13.333, 7.5, 0.75          # canvas and side margin, inches
TAKEAWAY_TOP = 5.55

# Character limits, so text fits the box at its spec size. First guesses;
# tighten after the first real decks.
LIMITS = {"headline": 60, "header": 60, "eyebrow": 48, "sub": 90, "takeaway": 110,
          "card_title": 40, "card_body": 160, "step_title": 24, "step_body": 110,
          "task": 60, "instruction": 70, "prompt": 900, "field_body": 180,
          "stat_label": 70, "label": 40, "statement": 90, "question": 110, "learning": 80,
          "panel_title": 40, "panel_body": 230}


# ---------- primitives ----------
def rgb(h): return RGBColor.from_string(h)

def lines(value, width_in, size):
    """Estimated wrapped line count. ponytail: average glyph width of 0.52 em
    suits Arial and Alfabet; measure with real font metrics if it proves loose."""
    per_line = max(1, int(width_in * 72 / (size * 0.52)))
    return sum(max(1, -(-len(l) // per_line)) for l in str(value).splitlines())

def _spc(run, em, pt):
    run._r.get_or_add_rPr().set("spc", str(int(round(em * pt * 100))))

def text(slide, x, y, w, h, value, font=None, size=12, color=None, bold=False,
         mono=False, track=None, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         line=None, name=None):
    """A text box with zero insets. Lines split on \\n become paragraphs."""
    font, color = font or L["body_font"], color or L["text"]
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name: tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if mono:
        font, value = MONO, value.upper()
        track = L["label_track"] if track is None else track
    for i, para in enumerate(str(value).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line: p.line_spacing = line
        r = p.add_run()
        r.text = para
        f = r.font
        f.name, f.size, f.bold, f.color.rgb = font, Pt(size), bold, rgb(color)
        if track is not None: _spc(r, track, size)
    return tb

def box(slide, x, y, w, h, fill=None, line=None, line_w=1, radius=None, shadow=False,
        name=None, oval=False):
    shape = MSO_SHAPE.OVAL if oval else MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name: s.name = name
    if radius and not oval:  # radius in px at 96 dpi
        s.adjustments[0] = min(0.5, (radius / 96) / min(w, h))
    if fill: s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else: s.fill.background()
    if line: s.line.color.rgb = rgb(line); s.line.width = Pt(line_w * 0.75)
    else: s.line.fill.background()
    spPr = s._element.spPr
    # remove the theme's default shadow, then add shadow-card if asked
    for e in spPr.findall(qn("a:effectLst")): spPr.remove(e)
    eff = etree.SubElement(spPr, qn("a:effectLst"))
    if shadow:  # shadow-card: 0 4px 16px rgba(26,23,21,.06)
        sh = etree.SubElement(eff, qn("a:outerShdw"), blurRad=str(Emu(Inches(16 / 96))),
                              dist=str(Emu(Inches(4 / 96))), dir="5400000", algn="t", rotWithShape="0")
        c = etree.SubElement(sh, qn("a:srgbClr"), val=INK)
        etree.SubElement(c, qn("a:alpha"), val="6000")
    s.text_frame.text = ""
    return s

def picture(slide, path, x=None, y=None, w=None, h=None, right=None, bottom=None, name=None):
    pic = slide.shapes.add_picture(str(path), 0, 0,
                                   Inches(w) if w else None, Inches(h) if h else None)
    pic.left = Inches(W) - pic.width - Inches(right) if right is not None else Inches(x)
    pic.top = Inches(H) - pic.height - Inches(bottom) if bottom is not None else Inches(y)
    if name: pic.name = name
    return pic

def ground(slide, color):
    bg = slide.background.fill
    bg.solid(); bg.fore_color.rgb = rgb(color)


# ---------- shared slide furniture ----------
def logo_small(slide, dark_ground):
    f = "AIRE_Logo_Primary_White.png" if dark_ground else "AIRE_Logo_Primary_Dark.png"
    picture(slide, ASSETS / f, h=0.25, right=M, y=0.5, name="Logo")

def footer(slide, left, number, dark_ground=None):
    c = CREAM if dark_ground and not L["dark_body"] else L["footer"]
    y = H - 0.39 - 0.16
    left_x, right = M, M
    if ORB and not dark_ground:  # keep footer text off the body orb
        if ORB[0] == "left": left_x = max(M, ORB[1] + 0.2)
        else: right = max(M, ORB[1] + 0.2)
    text(slide, left_x, y, 6, 0.16, left or "", size=8.5, color=c, mono=True, name="FooterLabel")
    text(slide, W - right - 1, y, 1, 0.16, f"{number:02d}", size=8.5, color=c, mono=True,
         align=PP_ALIGN.RIGHT, name="SlideNumber")

def body_orb(slide, s, n):
    """Spec "orb": false for none, one of ORB_CHOICES to force one; left out,
    the deck RNG decides (at least 2 slides between orbs)."""
    global ORB, LAST_ORB
    ORB, want = None, s.get("orb")
    if L.get("cream"): return  # the design system keeps orbs off light slides
    if want is None:  # a random orb never lands on a slide with a takeaway bar
        if not L["orb_rate"] or s.get("takeaway") or n - LAST_ORB < 3 or RNG.random() >= L["orb_rate"]: return
        want = RNG.choice(ORB_CHOICES)
    if not want: return
    kind, side = want.split("-")
    f, ratio, shows, clear, (lo, hi), sinks = ORBS[kind]
    size = RNG.uniform(lo, hi)
    w, h = (size / ratio, size) if kind == "corner" else (size, size * ratio)
    sink = RNG.uniform(0, sinks) * h  # let it bleed off the bottom by a varying amount
    pic = picture(slide, ASSETS / f, x=0 if side == "left" else W - w, y=H - h + sink, w=w, h=h, name="Orb")
    if side == "left":  # mirror so the glow sits in the left corner, as classic-deck slides 11, 34 and 37
        pic._element.spPr.find(qn("a:xfrm")).set("flipH", "1")
    ORB, LAST_ORB = (side, w * shows, H - h + sink + h * clear), n

def body_head(slide, s, n):
    ground(slide, L["bg"])
    body_orb(slide, s, n)
    logo_small(slide, L["dark_body"] and not L.get("cream"))
    text(slide, M, 0.62, 9.5, 0.2, s.get("eyebrow", ""), size=10.5 if not L["dark_body"] else 12,
         color=L["label"], mono=True, name="Eyebrow")
    font, size, bold, color = L["head"]
    text(slide, M, 0.98, W - 2 * M - 1, 0.6, s["header"], font=font, size=size, bold=bold,
         color=color, track=-0.02 if not L["dark_body"] else None, line=1.1, name="Header")

def takeaway(slide, value, top=TAKEAWAY_TOP):
    if not value: return
    x, w = M, W - 2 * M
    if ORB and ORB[2] < top + 0.66:  # stop short of the orb, if it reaches this high
        cut = max(0, ORB[1] - M + 0.25)
        w -= cut
        if ORB[0] == "left": x += cut
    box(slide, x, top, w, 0.66, fill=INK if L.get("cream") else CREAM, radius=4, name="Takeaway")
    text(slide, x + 0.25, top, w - 0.5, 0.66, value, font=L["key_font"], size=14.5,
         color=CREAM if L.get("cream") else INK, anchor=MSO_ANCHOR.MIDDLE, name="TakeawayText")

def card(slide, x, y, w, h, name="Card"):
    return box(slide, x, y, w, h, fill=L["card_fill"], line=L["card_line"], radius=8,
               shadow=L["shadow"], name=name)


# ---------- layouts ----------
def title(slide, s, n):
    ground(slide, INK)
    picture(slide, ASSETS / "AIRE_Slide_Orb_Dome.png", w=7.15, h=4.67, right=0, bottom=0, name="Orb")
    picture(slide, ASSETS / "AIRE_Logo_Primary_White.png", x=M, y=0.5, h=0.85, name="Logo")
    if s.get("client_logo"):
        picture(slide, s["client_logo"], x=M, y=1.6, h=0.4, name="ClientLogo")
    if L["serif"]:  # the classic deck: serif client line over a bold gold course line, both 34 pt
        text(slide, M, 2.35, 9, 1.1, s["headline"], font=L["serif"], size=34, color="EEEEEE",
             line=1.0, anchor=MSO_ANCHOR.BOTTOM, name="Headline")
        text(slide, M, 3.55, 9, 1.2, s.get("sub", ""), font=L["display"], size=34, bold=True,
             color=L["title"], line=1.05, name="Sub")
    else:
        text(slide, M, 2.85, 9, 1.6, s["headline"], font=L["display"], size=54, color=WHITE,
             track=-0.025, line=1.0, name="Headline")
        text(slide, M, 4.95, 9, 0.5, s.get("sub", ""), size=28, color=CREAM, name="Sub")
    text(slide, M, 5.9, 9, 0.2, s.get("meta", ""), size=9.5, color=CREAM, mono=True, name="Meta")

def section(slide, s, n):
    ground(slide, INK)
    global SECTIONS
    SECTIONS += 1
    dome = L.get("section_orb") == "dome" or (L.get("section_orb") == "mix" and SECTIONS % 2)
    if dome:  # the newest deck: the bottom arc on module title slides
        picture(slide, ASSETS / "AIRE_Slide_Orb_Dome.png", w=7.15, h=4.67, right=0, bottom=0, name="Orb")
    else:  # the classic deck: the corner orb
        picture(slide, ASSETS / "AIRE_Slide_Orb_Corner.png", w=3.73, h=5.0, right=0, bottom=0, name="Orb")
    logo_small(slide, True)
    if L["dark_body"]:  # the classic deck: "Module 1" over the module name in capitals; newest deck: name in orange
        orange = L.get("section_title")
        text(slide, M, 1.9, 7.6, 0.2, s.get("label", ""), size=12, color=L["label"], mono=True, name="Label")
        text(slide, M, 2.3, 7.6, 1.4, s["headline"] if orange else s["headline"].upper(), font=L["display"],
             size=40, bold=L["display_bold"], color=orange or L["title"], line=1.05, name="Headline")
        text(slide, M, 3.85, 7.2, 0.8, s.get("sub", ""), size=18.66, color="EEEEEE", line=1.3, name="Sub")
    else:
        text(slide, M, 1.9, 7.6, 0.2, s.get("label", ""), size=10.5, color=ORANGE, mono=True, name="Label")
        text(slide, M, 2.3, 7.6, 1.2, s["headline"], font=L["display"], size=44, color=WHITE,
             track=-0.025, line=1.05, name="Headline")
        text(slide, M, 3.6, 7.2, 0.8, s.get("sub", ""), size=20, color=CREAM, line=1.3, name="Sub")
    footer(slide, s.get("footer"), n, dark_ground=True)

def content(slide, s, n):
    body_head(slide, s, n)
    cards = s["cards"]
    assert 2 <= len(cards) <= 4, "content: 2 to 4 cards"
    gap, top, h = 0.25, 2.12, 2.85 if s.get("takeaway") else 3.9
    global PLAIN
    style = s.get("style")
    if not style:  # a plain card row takes the next look in turn, so a deck never runs on one design
        style = ROTATION[PLAIN % len(ROTATION)]; PLAIN += 1
        if style == "feature" and len(cards) > 3:  # 3 stacked cards beside the feature are too cramped: take the next
            style = ROTATION[PLAIN % len(ROTATION)]; PLAIN += 1
    if style != "cards":
        if style == "bands": assert len(cards) == 3, "content style bands: 3 cards"
        if style == "grid": assert len(cards) == 4, "content style grid: 4 cards"
        STYLES[style](slide, s, cards, top, h)
        takeaway(slide, s.get("takeaway")); footer(slide, s.get("footer"), n)
        return
    w = (W - 2 * M - gap * (len(cards) - 1)) / len(cards)
    # push every body below the longest wrapped title, so bodies line up across the row
    extra = 0.3 * (max(lines(c["title"], w - 0.44, 18) for c in cards) - 1)
    for i, c in enumerate(cards):
        x = M + i * (w + gap)
        card(slide, x, top, w, h, name=f"Card{i+1}")
        text(slide, x + 0.22, top + 0.22, w - 0.44, 0.2, c.get("number", f"{i+1:02d}"),
             size=9.5, color=L["label"], mono=True, name=f"Card{i+1}Number")
        text(slide, x + 0.22, top + 0.55, w - 0.44, 0.6 + extra, c["title"], size=18, line=1.2,
             color=L["title"], name=f"Card{i+1}Title")
        text(slide, x + 0.22, top + 1.2 + extra, w - 0.44, h - 1.4 - extra, c.get("body", ""), size=13,
             color=L["muted"], line=1.4, name=f"Card{i+1}Body")
    takeaway(slide, s.get("takeaway"))
    footer(slide, s.get("footer"), n)

def prompt(slide, s, n):
    """Training addition (not one of the 10 design-system layouts): the content
    layout with one full-width card holding a copy-ready prompt."""
    if s.get("spotlight"): return spotlight(slide, s, n)
    body_head(slide, s, n)
    top = 2.12
    h = (TAKEAWAY_TOP - 0.25 - top) if s.get("takeaway") else (H - 0.85 - top)
    card(slide, M, top, W - 2 * M, h, name="PromptCard")
    text(slide, M + 0.3, top + 0.25, 8, 0.2, s.get("label", "Copy this prompt"),
         size=9.5, color=L["label"], mono=True, name="PromptLabel")
    tw, th = W - 2 * M - 0.6, h - 0.8
    for size in (16, 14, 13, 12):  # largest size that fits; 12 pt is the floor for a room
        if lines(s["prompt"], tw, size) * size * 1.35 / 72 <= th - 0.15: break
    else:
        sys.exit(f"prompt {s.get('label')}: too long for one slide at 12 pt; shorten the excerpt")
    text(slide, M + 0.3, top + 0.6, tw, th, s["prompt"], size=size,
         line=1.35, name="PromptText")
    takeaway(slide, s.get("takeaway"))
    footer(slide, s.get("footer"), n)

def steps(slide, s, n):
    body_head(slide, s, n)
    st = s["steps"]
    assert 3 <= len(st) <= 6, "steps: 3 to 6 steps"
    w = (W - 2 * M) / len(st)
    ln = slide.shapes.add_connector(1, Inches(M), Inches(2.19), Inches(W - M), Inches(2.19))
    ln.line.color.rgb = rgb(L["card_line"] if L["dark_body"] else GRAY200)
    ln.line.width = Pt(0.75); ln.name = "Hairline"
    for i, x0 in enumerate(st):
        x = M + i * w
        box(slide, x, 2.04, 0.31, 0.31, fill=ORANGE, oval=True, name=f"Step{i+1}Marker")
        text(slide, x, 2.04, 0.31, 0.31, f"{i+1}", font=MONO, size=8.5, bold=True, color=INK,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, name=f"Step{i+1}Num")
        text(slide, x, 2.58, w - 0.25, 0.3, x0["title"], size=15, bold=True, color=L["title"],
             name=f"Step{i+1}Title")
        text(slide, x, 2.98, w - 0.25, 1.1, x0.get("body", ""), size=12, color=L["muted"],
             line=1.3, name=f"Step{i+1}Body")
        if x0.get("output"):
            text(slide, x, 4.3, w - 0.25, 0.16, "Output", size=8, color=L["label"], mono=True)
            text(slide, x, 4.52, w - 0.25, 0.5, x0["output"], size=12, bold=True)
    takeaway(slide, s.get("takeaway"))
    footer(slide, s.get("footer"), n)

def table(slide, s, n):
    body_head(slide, s, n)
    rows, cols = s["rows"], s["columns"]
    assert len(rows) <= 12, "table: 12 rows at most"
    hi = set(s.get("highlight", []))
    top, rh = 2.0, 0.36
    gf = slide.shapes.add_table(len(rows) + 1, len(cols), Inches(M), Inches(top),
                                Inches(W - 2 * M), Inches(rh * (len(rows) + 1)))
    gf.name = "Table"
    tbl = gf.table
    # "No Style, No Grid", so nothing comes from PowerPoint's default styles
    gf._element.graphic.graphicData.tbl.tblPr.find(qn("a:tableStyleId")).text = \
        "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    tbl.first_row = True; tbl.horz_banding = False
    widths = s.get("widths")
    if widths:
        tot = sum(widths)
        for i, c in enumerate(tbl.columns): c.width = Inches((W - 2 * M) * widths[i] / tot)
    head_fill, head_text = (INK800, CREAM if L.get("cream") else L["label"]) if L["dark_body"] else (INK, WHITE)
    for r in range(len(rows) + 1):
        tbl.rows[r].height = Inches(rh)
        for c in range(len(cols)):
            cell = tbl.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.12)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            v = cols[c] if r == 0 else str(rows[r - 1][c])
            tf = cell.text_frame; tf.text = ""
            run = tf.paragraphs[0].add_run()
            if r == 0:
                run.text = v.upper(); f = run.font
                f.name, f.size, f.color.rgb = MONO, Pt(9), rgb(head_text); _spc(run, L["label_track"], 9)
                cell.fill.solid(); cell.fill.fore_color.rgb = rgb(head_fill)
            else:
                highlighted = r - 1 in hi
                run.text = v; f = run.font
                f.name, f.size = L["body_font"], Pt(12)
                f.color.rgb = rgb(INK if highlighted else L["text"])
                if re.fullmatch(r"[\d.,%$]+", v.strip() or "x"):
                    tf.paragraphs[0].alignment = PP_ALIGN.RIGHT
                if highlighted: cell.fill.solid(); cell.fill.fore_color.rgb = rgb(CREAM)
                else: cell.fill.background()
                tcPr = cell._tc.get_or_add_tcPr()
                b = etree.Element(qn("a:lnB"), w=str(Emu(Pt(0.75))))
                sf = etree.SubElement(b, qn("a:solidFill"))
                etree.SubElement(sf, qn("a:srgbClr"), val=L["card_line"])
                tcPr.insert(0, b)  # line elements precede fills in the schema
    footer(slide, s.get("footer"), n)

def timer(slide, s, n):
    body_head(slide, s, n)
    panel = INK800 if L["dark_body"] else INK
    box(slide, M, 2.07, 5.4, 3.6, fill=panel, line=L["card_line"] if L["dark_body"] else None,
        radius=8, name="Countdown")
    text(slide, M + 0.35, 2.4, 4, 0.2, "Countdown", size=10, color=L["label"] if L["dark_body"] and not L.get("cream") else ORANGE,
         mono=True)
    text(slide, M, 3.0, 5.4, 1.6, s["time"], font=L["display"], size=88, bold=L["display_bold"],
         color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, name="Time")
    tasks = s["tasks"]
    assert 1 <= len(tasks) <= 3, "timer: 1 to 3 tasks"
    gap = 0.25; h = (3.6 - gap * 2) / 3
    for i, t in enumerate(tasks):
        y = 2.07 + i * (h + gap)
        card(slide, 6.4, y, 6.18, h, name=f"Task{i+1}")
        text(slide, 6.65, y, 0.5, h, f"{i+1}", font=L["display"], size=20, bold=L["display_bold"],
             color=L["title"] if L["dark_body"] else INDIGO, anchor=MSO_ANCHOR.MIDDLE)
        text(slide, 7.2, y, 5.2, h, t, size=17, anchor=MSO_ANCHOR.MIDDLE, name=f"Task{i+1}Text")
    footer(slide, s.get("footer"), n)

def screenshot(shot):
    """A screenshot id (copilot/settings/step-1) to a file: <root>/<id>.png, or the
    newest .png in <root>/<id>/ (files named by capture date sort last). A plain
    file path also works. None, and the id noted in MISSING, when there is no file."""
    p = Path(shot)
    if p.suffix and p.exists(): return p
    found = aire_local.newest_shot(shot, aire_local.shots_dir(), SHOTS)  # a trainer's newer capture wins
    if found:
        mark = highlights().get(shot) or {}
        if str(mark.get("taken")) == found.stem and mark.get("box"):  # a box only fits the capture it was drawn on
            return highlight_shot(found, mark["box"])
        return found
    MISSING.append(shot)
    return None

_HIGHLIGHTS = None


def highlights():
    """{id: {"taken": "yyyy-mm-dd", "box": [x0, y0, x1, y1]}}: what each screenshot asks the reader to click,
    from the course's screenshots.yaml with the trainer's own laid over it."""
    global _HIGHLIGHTS
    if _HIGHLIGHTS is None:
        import yaml
        _HIGHLIGHTS = {}
        for f in (HERE / "screenshots.yaml", aire_local.recipes_file()):
            if f.exists():
                _HIGHLIGHTS.update((yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("highlights") or {})
    return _HIGHLIGHTS


def highlight_shot(path, box):
    """The screenshot dimmed, with the box at full brightness and an AIRE Orange outline. Written to a
    temporary file: the library keeps the plain capture."""
    import tempfile
    from PIL import Image, ImageDraw, ImageEnhance
    im = Image.open(path).convert("RGB")
    w, h = im.size
    pad = max(6, w // 220)
    x0, y0, x1, y1 = max(0, box[0] - pad), max(0, box[1] - pad), min(w, box[2] + pad), min(h, box[3] + pad)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((x0, y0, x1, y1), radius=pad * 2, fill=255)
    out = Image.composite(im, ImageEnhance.Brightness(im).enhance(0.42), mask)
    ImageDraw.Draw(out).rounded_rectangle((x0, y0, x1, y1), radius=pad * 2, outline=(0xDF, 0x6F, 0x2C), width=max(3, w // 420))
    tmp = Path(tempfile.mkdtemp(prefix="aire-shot-")) / f"{Path(path).stem}.png"
    out.save(tmp)
    return tmp


def walkthrough(slide, s, n):
    body_head(slide, s, n)
    mfill, mtext = L["marker"]
    box(slide, M, 1.9, 0.36, 0.36, fill=mfill, oval=True, name="StepMarker")
    text(slide, M, 1.9, 0.36, 0.36, str(s.get("step", 1)), font=MONO, size=11, bold=True,
         color=mtext, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, M + 0.55, 1.9, 11, 0.36, s["instruction"], size=18,
         anchor=MSO_ANCHOR.MIDDLE, name="Instruction")
    sx, sy, sw, sh = M, 2.6, 7.3, 3.95
    shot = s.get("screenshot")
    path = screenshot(shot) if shot else None
    if path:
        pic = slide.shapes.add_picture(str(path), Inches(sx), Inches(sy))
        k = min(Inches(sw) / pic.width, Inches(sh) / pic.height)
        pic.width, pic.height = int(pic.width * k), int(pic.height * k)
        pic.line.color.rgb = rgb(L["card_line"]); pic.line.width = Pt(0.75); pic.name = "Screenshot"
        sw, sh = pic.width / 914400, pic.height / 914400
    else:  # empty frame named for the screenshot still to capture
        box(slide, sx, sy, sw, sh, fill=L["frame"], line=L["card_line"], radius=4, name="Screenshot")
        text(slide, sx, sy, sw, sh, f"Screenshot: {shot or 'to capture'}", size=9,
             color=L["footer"], mono=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if s.get("callout"):  # fractions of the screenshot: [x, y, w, h]
        fx, fy, fw, fh = s["callout"]
        box(slide, sx + fx * sw, sy + fy * sh, fw * sw, fh * sh, line=ORANGE, line_w=2,
            radius=4, name="Callout")
    if s.get("note"):
        card(slide, 8.4, sy, W - M - 8.4, 1.6, name="SideNote")
        text(slide, 8.65, sy + 0.22, 3.6, 0.2, "You should see", size=9.5, color=L["label"], mono=True)
        text(slide, 8.65, sy + 0.55, W - M - 8.9, 0.95, s["note"], size=12.5, color=L["muted"], line=1.35)
    footer(slide, s.get("footer"), n)

def stat(slide, s, n):
    body_head(slide, s, n)
    if s.get("dek"):
        text(slide, M, 2.0, W - 2 * M, 0.5, s["dek"], size=22,
             color=L["title"] if L["dark_body"] else INDIGO, name="Dek")
    st = s["stats"]
    assert 2 <= len(st) <= 4, "stat: 2 to 4 figures"
    if s.get("chart") == "bars":
        bars(slide, s, 2.75 if s.get("dek") else 2.2)
        takeaway(slide, s.get("takeaway"))
        text(slide, M, 6.3, W - 2 * M, 0.2, s["source"], font=MONO, size=7.8, color=L["footer"], name="Source")
        footer(slide, s.get("footer"), n)
        return
    gap = 0.16; w = (W - 2 * M - gap * (len(st) - 1)) / len(st)
    for i, f in enumerate(st):
        x = M + i * (w + gap)
        card(slide, x, 2.8, w, 2.33, name=f"Stat{i+1}")
        text(slide, x + 0.25, 3.0, w - 0.5, 1.0, f["figure"], size=56, bold=True,
             color=L["risk"] if f.get("risk") else L["figure"], name=f"Stat{i+1}Figure")
        text(slide, x + 0.25, 4.15, w - 0.5, 0.8, f["label"], size=12.5, color=L["muted"],
             name=f"Stat{i+1}Label")
    takeaway(slide, s.get("takeaway"))
    text(slide, M, 6.3, W - 2 * M, 0.2, s["source"], font=MONO, size=7.8, color=L["footer"], name="Source")
    footer(slide, s.get("footer"), n)

def handout(slide, s, n):
    body_head(slide, s, n)
    text(slide, M, 1.79, W - 2 * M, 0.4, s.get("dek", ""), size=18,
         color=L["title"] if L["dark_body"] else INDIGO, name="Dek")
    fields = s["fields"]
    assert 3 <= len(fields) <= 6, "handout: 3 to 6 fields"
    assert sum(1 for f in fields if f.get("risk")) <= 1, "handout: one risk field at most"
    gap, w, top = 0.25, 3.78, 2.76
    rows = (len(fields) + 2) // 3
    bottom = TAKEAWAY_TOP - gap if s.get("takeaway") else H - 0.8
    h = (bottom - top - gap * (rows - 1)) / rows
    for i, f in enumerate(fields):
        x = M + (i % 3) * (w + gap); y = top + (i // 3) * (h + gap)
        card(slide, x, y, w, h, name=f"Field{i+1}")
        text(slide, x + 0.22, y + 0.2, w - 0.44, 0.2, f["label"], size=9.5,
             color=L["risk"] if f.get("risk") else L["label"], mono=True)
        text(slide, x + 0.22, y + 0.5, w - 0.44, h - 0.6, f.get("body", ""), size=12.5, line=1.3,
             name=f"Field{i+1}Body")
    takeaway(slide, s.get("takeaway"))
    footer(slide, s.get("footer") or f"Handout / {s.get('format', 'A5 card')}", n)

# ---------- variety layouts ----------
# From the newest client decks (Nov 2026): a statement
# slide, a speech-bubble question, a "You are here" staircase for module recaps,
# a before-and-after comparison with an arrow, coloured bands, a 2 by 2 grid,
# a bar chart and a spotlight prompt. Shapes and type only; no drawn logos.
MODULES = []                         # (module headline) per shown "Module" section, for progress slides

def fit(value, w, h, sizes, line=1.1):
    """Largest size in sizes at which value fits w by h inches."""
    for size in sizes:
        if lines(value, w, size) * size * line * 1.2 / 72 <= h: return size
    return sizes[-1]

def statement(slide, s, n):
    """One big line on an ink ground: a moment, a break, a reset."""
    ground(slide, INK)
    if s.get("orb") is not False:
        picture(slide, ASSETS / "AIRE_Slide_Orb_Corner.png", w=3.73, h=5.0, right=0, bottom=0, name="Orb")
    logo_small(slide, True)
    if s.get("eyebrow"):
        text(slide, M, 1.9, 8, 0.2, s["eyebrow"], size=12, color=L["label"], mono=True, name="Eyebrow")
    size = fit(s["statement"], 8.6, 2.4, (48, 44, 40, 36))
    text(slide, M, 2.3, 8.6, 2.4, s["statement"], font=L["display"], size=size, bold=L["display_bold"],
         color="FFFEFB", line=1.05, anchor=MSO_ANCHOR.BOTTOM, name="Statement")
    if s.get("sub"):
        text(slide, M, 4.95, 8.2, 0.8, s["sub"], font=L["key_font"], size=22, color=ORANGE,
             line=1.2, name="Sub")
    footer(slide, s.get("footer"), n, dark_ground=True)

def question(slide, s, n):
    """An orange speech bubble asking the room one question."""
    if s.get("header"): body_head(slide, {**s, "orb": s.get("orb", False)}, n); top = 2.1
    else: ground(slide, L["bg"]); logo_small(slide, L["dark_body"] and not L.get("cream")); top = 1.4
    bw, bh = 6.2, 3.3
    x = (W - bw) / 2
    b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT, Inches(x), Inches(top), Inches(bw), Inches(bh))
    b.name = "Bubble"
    b.adjustments[0], b.adjustments[1], b.adjustments[2] = -0.32, 0.72, 0.3  # tail down and left
    b.fill.solid(); b.fill.fore_color.rgb = rgb(ORANGE); b.line.fill.background()
    spPr = b._element.spPr
    for e in spPr.findall(qn("a:effectLst")): spPr.remove(e)
    etree.SubElement(spPr, qn("a:effectLst"))
    size = fit(s["question"], bw - 1.0, bh - 0.8, (30, 28, 26, 24, 22))
    text(slide, x + 0.5, top + 0.4, bw - 1.0, bh - 0.8, s["question"], font=L["key_font"], size=size,
         bold=True, color="FFFEFB", align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line=1.1, name="Question")
    if s.get("sub"):
        text(slide, M, top + bh + 0.75, W - 2 * M, 0.4, s["sub"], size=14, color=L["muted"],
             align=PP_ALIGN.CENTER, name="Sub")
    footer(slide, s.get("footer"), n)

def progress(slide, s, n):
    """Module recap: a staircase of the course's modules with "You are here" on
    this one, and the key learnings beside it. The stairs come from the deck's
    shown "Module" section slides; "current" (1-based) defaults to the last one before this slide."""
    body_head(slide, {**s, "orb": s.get("orb", False)}, n)
    mods, cur = s.get("_modules") or MODULES, s.get("current") or s.get("_current") or 1
    k = len(mods)
    assert 2 <= k <= 8, "progress: the deck needs 2 to 8 Module section slides"
    x0, base, sw = M, 6.25, 7.6 / k
    lo, hi = 0.95, 3.35
    todo_fill, todo_line = (CREAM, None) if L["dark_body"] and not L.get("cream") else (L["card_fill"], L["card_line"])
    for i, name in enumerate(mods):
        h = lo + (hi - lo) * i / (k - 1)
        x, y = x0 + i * sw, base - h
        done = i < cur
        box(slide, x, y, sw, h, fill=ORANGE if done else todo_fill, line=None if done else todo_line,
            name=f"Stair{i+1}")
        text(slide, x + 0.1, y + 0.1, sw - 0.2, h - 0.2, name, size=10 if k > 5 else 11, color=INK,
             line=1.1, name=f"Stair{i+1}Name")
        text(slide, x, base + 0.08, sw, 0.16, f"Module {i+1}", size=7.5, color=L["footer"], mono=True,
             align=PP_ALIGN.CENTER)
    cx = x0 + (cur - 1) * sw
    # the "You are here" marker sits above the current stair
    ytop = base - (lo + (hi - lo) * (cur - 1) / (k - 1))
    text(slide, cx, ytop - 0.62, sw + 0.4, 0.2, "You are here", size=8.5, color=L["label"], mono=True, name="YouAreHere")
    tri = slide.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(cx + 0.12), Inches(ytop - 0.32),
                                 Inches(0.2), Inches(0.16))
    tri.rotation = 180; tri.fill.solid(); tri.fill.fore_color.rgb = rgb(ORANGE); tri.line.fill.background()
    tri.name = "Marker"
    rx, rw = 8.85, W - M - 8.85
    text(slide, rx, 2.1, rw, 0.2, "What you can do now", size=9.5, color=L["label"], mono=True)
    ls = s["learnings"]  # strings, or {title, body}
    assert 2 <= len(ls) <= 4, "progress: 2 to 4 learnings"
    gap = 0.16; lh = (base - 2.45 - gap * (len(ls) - 1)) / len(ls)
    for i, t in enumerate(ls):
        y = 2.45 + i * (lh + gap)
        card(slide, rx, y, rw, lh, name=f"Learning{i+1}")
        if isinstance(t, dict):
            text(slide, rx + 0.2, y + 0.12, rw - 0.4, 0.3, t["title"], size=13, bold=True, color=L["title"],
                 name=f"Learning{i+1}Title")
            size = min(fit(x.get("body", ""), rw - 0.6, lh - 0.5, (10.5, 9.5, 9), line=1.2)
                       for x in ls if isinstance(x, dict))  # one size for every card
            text(slide, rx + 0.2, y + 0.42, rw - 0.4, lh - 0.5, t.get("body", ""), size=size,
                 color=L["muted"], line=1.2, name=f"Learning{i+1}Body")
        else:
            text(slide, rx + 0.2, y, rw - 0.4, lh, t, size=13, color=L["title"], line=1.25,
                 anchor=MSO_ANCHOR.MIDDLE, name=f"Learning{i+1}Text")
    footer(slide, s.get("footer"), n)

def compare(slide, s, n):
    """Before and after: two panels and an orange arrow; the right one is the way to work."""
    body_head(slide, s, n)
    gap = 1.0
    pw = (W - 2 * M - gap) / 2
    top = 2.12
    h = (TAKEAWAY_TOP - 0.25 - top) if s.get("takeaway") else (H - 0.9 - top)
    bs = 17 if all(len(s[k].get("body", "")) <= 110 for k in ("left", "right")) else 13.5  # short text reads larger
    need = max(0.62 + 0.42 * lines(s[k]["title"], pw - 0.6, 22) + 0.2
               + lines(s[k].get("body", ""), pw - 0.6, bs) * bs * 1.4 * 1.2 / 72 + 0.45 for k in ("left", "right"))
    room = h
    h = min(h, max(2.6, need))  # short panels hug their text instead of filling the slide
    if not s.get("takeaway"): top += (room - h) / 2.5  # and sit near the middle of the space
    for side, x in (("left", M), ("right", M + pw + gap)):
        p = s[side]
        lit = side == "right"
        fill, line_c = ("FFFFFF", None) if lit else (L["card_fill"], L["card_line"])
        tcol, bcol = (INK, GRAY700) if lit else (L["title"], L["muted"])
        if lit and L.get("cream"):  # on cream the way to work is the ink panel
            fill, tcol, bcol = INK, "FFFEFB", "D9D2CB"
        box(slide, x, top, pw, h, fill=fill, line=line_c, radius=8, shadow=L["shadow"], name=f"{side.title()}Panel")
        text(slide, x + 0.3, top + 0.28, pw - 0.6, 0.2, p.get("label", ""), size=9.5,
             color=(ORANGE if L.get("cream") else MAGENTA) if lit else L["label"], mono=True)
        text(slide, x + 0.3, top + 0.62, pw - 0.6, 0.9, p["title"], font=L["key_font"], size=22,
             bold=True, color=tcol, line=1.1, name=f"{side.title()}Title")
        ty = top + 0.62 + 0.42 * lines(p["title"], pw - 0.6, 22) + 0.2
        text(slide, x + 0.3, ty, pw - 0.6, top + h - ty - 0.2, p.get("body", ""), size=bs,
             color=bcol, line=1.4, name=f"{side.title()}Body")
    a = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(M + pw + 0.3), Inches(top + h / 2 - 0.45),
                               Inches(0.42), Inches(0.9))
    a.fill.solid(); a.fill.fore_color.rgb = rgb(ORANGE); a.line.fill.background(); a.name = "Arrow"
    takeaway(slide, s.get("takeaway"))
    footer(slide, s.get("footer"), n)

def bands(slide, s, cards, top, h):
    """content style "bands": 3 solid colour blocks, the way the newest decks show a mood or a scale."""
    fills = [(ORANGE, INK), (CREAM, INK), (INK800 if not L.get("cream") else INK, "FFFEFB")]
    gap = 0.2; w = (W - 2 * M - gap * (len(cards) - 1)) / len(cards)
    for i, c in enumerate(cards):
        x = M + i * (w + gap)
        f, t = fills[i % 3]
        box(slide, x, top, w, h, fill=f, line=L["card_line"] if f == INK800 else None, name=f"Band{i+1}")
        size = fit(c["title"].upper(), w - 0.5, 0.9, (26, 22, 20, 18))
        text(slide, x + 0.25, top + 0.3, w - 0.5, 0.9, c["title"].upper(), font=L["display"], size=size,
             bold=L["display_bold"], color=t, line=1.0, name=f"Band{i+1}Title")
        size = fit(c.get("body", ""), w - 0.5, h - 1.5, (17, 15, 14, 13), line=1.2)
        text(slide, x + 0.25, top + 1.3, w - 0.5, h - 1.5, c.get("body", ""), font=L["serif"] or L["body_font"],
             size=size, color=t, line=1.2, name=f"Band{i+1}Body")

def grid(slide, s, cards, top, h):
    """content style "grid": 4 cards, 2 by 2, number and title beside the body."""
    gap = 0.22; w = (W - 2 * M - gap) / 2; ch = (h - gap) / 2
    for i, c in enumerate(cards):
        x, y = M + (i % 2) * (w + gap), top + (i // 2) * (ch + gap)
        card(slide, x, y, w, ch, name=f"Card{i+1}")
        text(slide, x + 0.25, y + 0.22, 0.6, 0.2, c.get("number", f"{i+1:02d}"), size=9.5,
             color=L["label"], mono=True, name=f"Card{i+1}Number")
        text(slide, x + 0.25, y + 0.5, 2.0, ch - 0.7, c["title"], size=17, color=L["title"], line=1.15,
             name=f"Card{i+1}Title")
        size = fit(c.get("body", ""), w - 2.7, ch - 0.7, (12.5, 11.5, 11), line=1.35)
        text(slide, x + 2.45, y + 0.53, w - 2.7, ch - 0.7, c.get("body", ""), size=size,
             color=L["muted"], line=1.35, name=f"Card{i+1}Body")

def rows(slide, s, cards, top, h):
    """content style "list": numbered rows, a big orange number, the title, then the body, ruled apart."""
    k = len(cards); rh = h / k
    for i, c in enumerate(cards):
        y = top + i * rh
        box(slide, M, y, W - 2 * M, 0.012, fill=ORANGE if i == 0 else L["card_line"], name=f"Rule{i+1}")
        num, col = c.get("number", f"{i+1:02d}"), ORANGE if not L.get("cream") else MAGENTA
        if len(num) <= 3:
            text(slide, M, y, 1.0, rh, num, font=L["display"], size=30 if rh > 0.8 else 24,
                 bold=L["display_bold"], color=col, anchor=MSO_ANCHOR.MIDDLE, name=f"Row{i+1}Number")
        else:  # a word for a number ("SAMPLE") takes the small label instead
            text(slide, M, y, 1.05, rh, num, size=9, color=col, mono=True, track=0.08,
                 anchor=MSO_ANCHOR.MIDDLE, name=f"Row{i+1}Number")
        size = fit(c["title"], 3.7 * 0.85, rh - 0.12, (19, 17, 15, 14), line=1.15)
        text(slide, M + 1.15, y, 3.7, rh, c["title"], font=L["key_font"], size=size, bold=True,
             color=L["title"], line=1.15, anchor=MSO_ANCHOR.MIDDLE, name=f"Row{i+1}Title")
        bx = M + 5.1
        size = fit(c.get("body", ""), W - M - bx, rh - 0.12, (14, 13, 12, 11), line=1.3)
        text(slide, bx, y, W - M - bx, rh, c.get("body", ""), size=size, color=L["muted"], line=1.3,
             anchor=MSO_ANCHOR.MIDDLE, name=f"Row{i+1}Body")

def feature(slide, s, cards, top, h):
    """content style "feature": the first card large in orange, the rest stacked beside it."""
    fw, gap = 4.7, 0.25
    box(slide, M, top, fw, h, fill=ORANGE, radius=8, name="Feature")
    c = cards[0]
    text(slide, M + 0.35, top + 0.35, fw - 0.7, 0.2, c.get("number", "01"), size=10, color=INK, mono=True,
         name="FeatureNumber")
    size = fit(c["title"], fw - 0.7, 1.3, (30, 26, 22, 20), line=1.05)
    tl = lines(c["title"], fw - 0.7, size)
    text(slide, M + 0.35, top + 0.7, fw - 0.7, 1.3, c["title"], font=L["display"], size=size,
         bold=L["display_bold"], color=INK, line=1.05, name="FeatureTitle")
    by = top + 0.8 + tl * size * 1.05 * 1.2 / 72 + 0.15
    size = fit(c.get("body", ""), fw - 0.7, top + h - by - 0.3, (16, 15, 14, 13, 12), line=1.3)
    text(slide, M + 0.35, by, fw - 0.7, top + h - by - 0.3, c.get("body", ""), size=size, color=INK,
         line=1.3, name="FeatureBody")
    rest = cards[1:]; rx = M + fw + gap; rw = W - M - rx
    ch = (h - gap * (len(rest) - 1)) / len(rest)
    for i, c in enumerate(rest):
        y = top + i * (ch + gap)
        card(slide, rx, y, rw, ch, name=f"Card{i+2}")
        text(slide, rx + 0.3, y + 0.2, 0.6, 0.2, c.get("number", f"{i+2:02d}"), size=9.5, color=L["label"],
             mono=True, name=f"Card{i+2}Number")
        tw = 2.3
        size = fit(c["title"], tw * 0.85, ch - 0.5, (18, 16, 15, 14), line=1.15)
        text(slide, rx + 0.3, y + 0.45, tw, ch - 0.6, c["title"], font=L["key_font"], size=size, bold=True,
             color=L["title"], line=1.15, name=f"Card{i+2}Title")
        bw = rw - tw - 0.9
        size = fit(c.get("body", ""), bw, ch - 0.4, (14, 13, 12, 11), line=1.3)
        text(slide, rx + tw + 0.6, y, bw, ch, c.get("body", ""), size=size, color=L["muted"], line=1.3,
             anchor=MSO_ANCHOR.MIDDLE, name=f"Card{i+2}Body")

def columns(slide, s, cards, top, h):
    """content style "columns": open columns under an orange rule, a big number on each, no boxes."""
    gap = 0.45; w = (W - 2 * M - gap * (len(cards) - 1)) / len(cards)
    ts = min(fit(c["title"], w * 0.85, 0.85, (20, 18, 16), line=1.15) for c in cards)  # bold runs wide: measure narrower
    tl = max(lines(c["title"], w * 0.85, ts) for c in cards)
    for i, c in enumerate(cards):
        x = M + i * (w + gap)
        box(slide, x, top + 0.05, w, 0.05, fill=ORANGE if not L.get("cream") else MAGENTA, name=f"Col{i+1}Rule")
        num = c.get("number", f"{i+1:02d}")
        text(slide, x, top + 0.3, w, 0.8, num, font=L["display"], size=44 if len(num) <= 4 else 26,
             bold=L["display_bold"], color=L["title"], line=1.0, name=f"Col{i+1}Number")
        text(slide, x, top + 1.25, w, 0.85, c["title"], font=L["key_font"], size=ts, bold=True,
             color=L["title"], line=1.15, name=f"Col{i+1}Title")
        by = top + 1.3 + tl * ts * 1.15 * 1.2 / 72 + 0.15  # every body starts on one line, under the longest title
        size = fit(c.get("body", ""), w, top + h - by, (14, 13, 12, 11), line=1.4)
        text(slide, x, by, w, top + h - by, c.get("body", ""), size=size, color=L["muted"], line=1.4,
             name=f"Col{i+1}Body")

STYLES = dict(bands=bands, grid=grid, list=rows, feature=feature, columns=columns)
ROTATION = ("cards", "list", "feature", "columns")  # plain content slides cycle through these

def bars(slide, s, top):
    """stat chart "bars": one horizontal bar per figure, longest in orange."""
    st = s["stats"]
    vals = [float(re.sub(r"[^\d.]", "", f["figure"]) or 0) for f in st]
    big = max(vals) or 1
    lw, bx = 4.4, M + 4.7
    bw = W - M - bx - 1.3
    bottom = TAKEAWAY_TOP - 0.3 if s.get("takeaway") else 6.0
    rh = min(0.62, (bottom - top - 0.2 * (len(st) - 1)) / len(st))
    for i, (f, v) in enumerate(zip(st, vals)):
        y = top + i * (rh + 0.2)
        text(slide, M, y, lw, rh, f["label"], size=13, color=L["text"], anchor=MSO_ANCHOR.MIDDLE, line=1.15,
             name=f"Bar{i+1}Label")
        w = max(0.12, bw * v / big)
        box(slide, bx, y, w, rh, fill=ORANGE if v == big else (CREAM if not L.get("cream") else INK),
            name=f"Bar{i+1}")
        text(slide, bx + w + 0.15, y, 1.2, rh, f["figure"], font=L["display"], size=24,
             bold=L["display_bold"], color=L["risk"] if f.get("risk") else L["figure"],
             anchor=MSO_ANCHOR.MIDDLE, name=f"Bar{i+1}Figure")

def spotlight(slide, s, n):
    """prompt with "spotlight": true: a short prompt large on one white card."""
    body_head(slide, {**s, "orb": s.get("orb", False)}, n)
    top = 2.2
    bottom = TAKEAWAY_TOP - 0.3 if s.get("takeaway") else H - 1.0
    cw = 9.4; x = (W - cw) / 2
    box(slide, x, top, cw, bottom - top, fill="FFFFFF", radius=8, shadow=L["shadow"], name="PromptCard")
    text(slide, x + 0.5, top + 0.3, cw - 1, 0.2, s.get("label", "Copy this prompt"), size=9.5,
         color=MAGENTA, mono=True, align=PP_ALIGN.CENTER, name="PromptLabel")
    size = fit(s["prompt"], cw - 1.2, bottom - top - 1.0, (22, 20, 18, 16), line=1.3)
    text(slide, x + 0.6, top + 0.7, cw - 1.2, bottom - top - 1.0, s["prompt"], font=L["key_font"], size=size,
         color=INK, line=1.3, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, name="PromptText")
    takeaway(slide, s.get("takeaway"))
    footer(slide, s.get("footer"), n)

LAYOUTS = dict(title=title, section=section, content=content, prompt=prompt, steps=steps,
               table=table, timer=timer, walkthrough=walkthrough, stat=stat, handout=handout,
               statement=statement, question=question, progress=progress, compare=compare)


# ---------- facts ----------
def resolve(spec, base=Path(".")):
    """Swap every {{facts.key}} in the spec for its value from the platform's
    facts.md (spec "facts": path, relative to the spec). Menu paths join with
    " > ", other lists with commas and "and". Returns the unchecked facts used."""
    if not spec.get("facts"): return []
    import yaml
    facts_path = (base / spec["facts"]).resolve()
    F = yaml.safe_load(facts_path.read_text(encoding="utf-8").split("---")[1])["facts"]
    F = aire_local.apply_facts(facts_path.parent.name, F)  # facts confirmed on this computer, while newer
    unchecked = set()
    def value(ref):
        parts = ref.split(".")
        for i in range(len(parts), 0, -1):
            key = ".".join(parts[:i])
            if key in F: break
        else: raise KeyError(f"no fact {ref}")
        fact = F[key]
        if not fact.get("checked"): unchecked.add(key)
        v = fact["value"]
        for sub in parts[i:]: v = v[sub] if isinstance(v, dict) and sub in v else fact[sub]
        if isinstance(v, list):
            v = " > ".join(map(str, v)) if key.startswith("path.") else                 (", ".join(map(str, v[:-1])) + " and " + str(v[-1]) if len(v) > 1 else str(v[0]))
        if isinstance(v, dict): raise KeyError(f"{ref} is a group; name one of {list(v)}")
        return str(v)
    def walk(v):
        if isinstance(v, dict): return {k: walk(x) for k, x in v.items()}
        if isinstance(v, list): return [walk(x) for x in v]
        if isinstance(v, str): return re.sub(r"\{\{facts\.([^}]+)\}\}", lambda m: value(m.group(1)), v)
        return v
    spec["slides"] = walk(spec["slides"])
    return sorted(unchecked)


# ---------- checks ----------
# Limits for fields inside a list, by (list, field); None is a plain string item.
LIST_LIMITS = {("steps", "title"): "step_title", ("steps", "body"): "step_body",
               ("stats", "label"): "stat_label", ("fields", "body"): "field_body",
               ("tasks", None): "task", ("cards", "title"): "card_title", ("cards", "body"): "card_body",
               ("learnings", None): "learning", ("learnings", "title"): "card_title", ("learnings", "body"): "learning", ("left", "title"): "panel_title", ("left", "body"): "panel_body",
               ("right", "title"): "panel_title", ("right", "body"): "panel_body"}
PROMPT_KEYS = ("prompt", "full_prompt")   # verbatim prompt text: exclamation points and en dashes allowed

def check(spec):
    """Fail on anything the design system or house style forbids."""
    errs = []
    if spec.get("look", DEFAULT_LOOK) not in LOOKS: errs.append(f"unknown look {spec['look']}")
    def walk(v, path):
        if isinstance(v, dict):
            for k, x in v.items(): walk(x, f"{path}.{k}")
        elif isinstance(v, list):
            for i, x in enumerate(v): walk(x, f"{path}[{i}]")
        elif isinstance(v, str):
            key = path.rsplit(".", 1)[-1].split("[")[0]
            if "\u2014" in v: errs.append(f"{path}: em dash")
            if "\u2013" in v and key not in PROMPT_KEYS: errs.append(f"{path}: en dash, use to")
            if "!" in v and key not in PROMPT_KEYS: errs.append(f"{path}: exclamation point")
            if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", v): errs.append(f"{path}: emoji")
            if "{{" in v: errs.append(f"{path}: unresolved {v[v.index('{{'):][:40]}")
            m = re.search(r"\.(\w+)\[\d+\](?:\.(\w+))?$", path)
            lim = LIMITS.get(LIST_LIMITS.get((m[1], m[2]), m[2]) if m else key)
            side = re.search(r"\.(left|right)\.(title|body)$", path)
            if side: lim = LIMITS[LIST_LIMITS[(side[1], side[2])]]
            if lim and len(v) > lim: errs.append(f"{path}: {len(v)} chars, limit {lim}")
    for i, s in enumerate(spec["slides"], 1):
        if s.get("layout") not in LAYOUTS: errs.append(f"slide {i}: unknown layout {s.get('layout')}")
        if s.get("tone") not in (None, "cream"): errs.append(f"slide {i}: tone must be \"cream\" or left out")
        if s.get("orb") not in (None, False, *ORB_CHOICES): errs.append(f"slide {i}: orb must be false or one of {ORB_CHOICES}")
        if s.get("style") not in (None, "cards", "list", "feature", "columns", "bands", "grid") or (s.get("style") and s.get("layout") != "content"):
            errs.append(f"slide {i}: style is cards, list, feature, columns, bands or grid, on content slides only")
        if s.get("chart") not in (None, "bars"): errs.append(f"slide {i}: chart must be \"bars\" or left out")
        if s.get("spotlight") and len(s.get("prompt", "")) > 300:
            errs.append(f"slide {i}: spotlight prompts are 300 characters at most; drop spotlight")
        if s.get("layout") == "prompt" and "[..." in s.get("prompt", "") and not s.get("full_prompt"):
            errs.append(f"slide {i}: prompt is an excerpt; add full_prompt so the workbook gets the whole text")
        walk({k: v for k, v in s.items() if k != "notes"}, f"slide {i}")
    return errs


def build(spec, out, base=Path(".")):
    global L, RNG, LAST_ORB, SHOTS, SECTIONS, PLAIN
    for key in resolve(spec, base):
        print(f"  check before use: fact {key} has not been confirmed on screen or a help page")
    errs = check(spec)
    if errs: sys.exit("Spec errors:\n  " + "\n  ".join(errs))
    L = LOOKS[spec.get("look", DEFAULT_LOOK)]
    SHOTS = base / spec["screenshots"] if spec.get("screenshots") else HERE / "screenshots"
    MISSING.clear()
    RNG, LAST_ORB, SECTIONS = random.Random(json.dumps(spec["slides"][0], sort_keys=True)), 0, 0  # same deck, same orbs
    PLAIN = 0
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    set_theme(prs)
    blank = prs.slide_layouts[6]
    MODULES.clear(); cur = 0
    for s in spec["slides"]:
        if s.get("layout") == "section" and not s.get("hidden") and s.get("label", "").startswith("Module"):
            MODULES.append(s["headline"])
    for s in spec["slides"]:
        if s.get("layout") == "section" and not s.get("hidden") and s.get("label", "").startswith("Module"): cur += 1
        if s.get("layout") == "progress": s["_current"] = max(cur, 1)
    for n, s in enumerate(spec["slides"], 1):
        slide = prs.slides.add_slide(blank)
        base = L
        if s.get("tone") == "cream" and s["layout"] not in ("title", "section"):
            L = {**base, **CREAM_TONE, "head": base["head"][:3] + (INK,)}
        try: LAYOUTS[s["layout"]](slide, s, n)
        finally: L = base
        notes = s.get("notes", "")
        if s.get("full_prompt"):  # point to it, never repeat it: the workbook's leak check refuses any notes text on its pages
            notes = (notes + "\n\n" if notes else "") + (f"Full prompt: in the workbook under \"{s.get('label', '')}\", "
                                                       "and in the deck's .copyables.json.")
        if notes: slide.notes_slide.notes_text_frame.text = notes
        if s.get("hidden"): slide._element.set("show", "0")
    for shot in MISSING: print(f"  missing screenshot: {shot}")
    gaps = len(set(MISSING))  # a deck with a gap is not ready: the skill runs screenshots until this reads 0
    print(f"  Screenshots: {gaps} missing" + (" (not ready: take them with the screenshots command)" if gaps else ""))
    cp = prs.core_properties  # company metadata, not the person who ran the build
    cp.author = cp.last_modified_by = "AIRE"
    cp.comments = ""
    prs.save(out)
    write_copyables(spec, out)
    return len(spec["slides"])


def write_copyables(spec, out):
    """Every presented prompt, whole, with its slide: the workbook-generator's --copyables input.
    Slides show an excerpt of long prompts and the generator never reads speaker notes."""
    cps = [{"id": re.sub(r"[^a-z0-9]+", "-", (s.get("label") or f"slide-{n}").split("/")[-1].lower()).strip("-"),
            "label": s.get("header") or s.get("label", ""), "slide": n, "page": "",
            "text": s.get("full_prompt") or s["prompt"]}
           for n, s in enumerate(spec["slides"], 1) if s.get("layout") == "prompt" and not s.get("hidden")]
    seen = {}
    for c in cps:  # ids must be unique in the workbook
        seen[c["id"]] = seen.get(c["id"], 0) + 1
        if seen[c["id"]] > 1: c["id"] += f"-{seen[c['id']]}"
    Path(out).with_suffix(".copyables.json").write_text(json.dumps(cps, indent=1), encoding="utf-8")


def set_theme(prs):
    """Theme colours from the design system's PowerPoint theme table, so new
    shapes, tables and charts start on brand, not in Office blue. On the dark
    look the master's colour map is flipped, so new text starts light on ink."""
    master = prs.slide_masters[0]
    theme = master.part.part_related_by(RT.THEME)
    root = etree.fromstring(theme.blob)
    a = "http://schemas.openxmlformats.org/drawingml/2006/main"
    cs = root.find(f".//{{{a}}}clrScheme")
    slots = dict(dk1=INK, lt1=WHITE, dk2=INDIGO, lt2="F5F3EF", accent1=INDIGO, accent2=MAGENTA,
                 accent3=ORANGE, accent4="5F1733", accent5="7B7A78", accent6=CREAM,
                 hlink=INDIGO, folHlink=INDIGO)
    if L["dark_body"]: slots.update(accent1=L["label"], hlink=L["label"], folHlink=L["label"])
    cs.set("name", "AIRE")
    for k, v in slots.items():
        el = cs.find(f"{{{a}}}{k}")
        for c in list(el): el.remove(c)
        etree.SubElement(el, f"{{{a}}}srgbClr", val=v)
    for tag in ("majorFont", "minorFont"):
        root.find(f".//{{{a}}}{tag}/{{{a}}}latin").set("typeface", L["theme_font"])
    theme._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    if L["dark_body"]:
        master._element.find(qn("p:clrMap")).attrib.update({"bg1": "dk1", "tx1": "lt1", "bg2": "dk2", "tx2": "lt2"})


def make_pdf(pptx):
    """Write <deck>.pdf beside the deck with every AIRE font embedded, so it looks right on any computer.
    Uses LibreOffice with the course fonts, in a profile of its own so nothing on the computer changes.
    Returns the PDF path, or a reason it was not made. A PDF that came out without Alfabet is deleted:
    a client must never get substitute fonts."""
    import os, shutil, subprocess, tempfile
    soffice = (shutil.which("soffice") or shutil.which("libreoffice")
               or next((p for p in ["/Applications/LibreOffice.app/Contents/MacOS/soffice",
                                    r"C:\Program Files\LibreOffice\program\soffice.exe"] if Path(p).exists()), None))
    if not soffice:
        return None, "LibreOffice is not installed: export it from PowerPoint (File > Export > PDF) on a computer with the AIRE fonts"
    pptx = Path(pptx).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp) / "home"
        (home / ".fonts").mkdir(parents=True)
        for f in (HERE / "fonts").glob("*.[ot]tf"):
            shutil.copy(f, home / ".fonts" / f.name)
        env = {**os.environ, "HOME": str(home)}
        subprocess.run(["fc-cache", "-f"], env=env, capture_output=True) if shutil.which("fc-cache") else None
        r = subprocess.run([soffice, "--headless", f"-env:UserInstallation=file://{Path(tmp, 'profile').as_posix()}",
                            "--convert-to", "pdf", "--outdir", str(pptx.parent), str(pptx)],
                           env=env, capture_output=True, text=True, timeout=600)
    pdf = pptx.with_suffix(".pdf")
    if not pdf.exists():
        return None, f"LibreOffice did not write a PDF ({(r.stderr or r.stdout).strip()[:160]})"
    if b"Alfabet" not in pdf.read_bytes():
        pdf.unlink()
        return None, "the PDF came out without the Alfabet font, so it was deleted: export it from PowerPoint on a computer with the AIRE fonts"
    return pdf, None


if __name__ == "__main__":
    spec_path, out = sys.argv[1], sys.argv[2]
    n = build(json.loads(Path(spec_path).read_text(encoding="utf-8")), out, Path(spec_path).parent)
    print(f"{out}: {n} slides")
    if "--no-pdf" not in sys.argv:
        pdf, why = make_pdf(out)
        print(f"  PDF: {pdf}" if pdf else f"  PDF not made: {why}")
    release = HERE.parent / "RELEASE.yaml"  # written into every package by tools/build_skill.py
    if release.exists():
        import yaml
        from datetime import date, datetime
        r = yaml.safe_load(release.read_text(encoding="utf-8")) or {}
        age = (date.today() - datetime.strptime(str(r.get("released")), "%d/%m/%Y").date()).days
        print(f"  Course v{r.get('version')}, released {r.get('released')} ({age} days ago)")
        if age > 30:
            print(f"  check: this copy of the course is {age} days old. Ask the course owner for the latest version, "
                  "and run updates before the deck goes to a client")
    sys.path.insert(0, str(HERE.parent / "sources"))  # every build checks its facts against the latest release notes
    import update_check
    update_check.deck_main([spec_path])
