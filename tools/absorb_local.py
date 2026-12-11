"""Fold a trainer's local folder into the course, so the next release gives it to everyone.

    python tools/absorb_local.py                       # this computer's folder (AIRE_LOCAL or ~/.aire-training)
    python tools/absorb_local.py <folder or zip>       # what a trainer sent with `aire_local.py export`
    python tools/absorb_local.py <...> --dry-run       # say what would change, change nothing

Screenshots go into course/templates/screenshots/ when they are newer than what is there.
Capture recipes go into course/templates/screenshots.yaml. Each confirmed fact goes into its
platform's facts.md (value, source, checked, note) with a change-log row, but only when it is
newer than the fact already there. Then course/sources/check.py runs. Review the diff, commit,
run tools/build_skill.py and upload the new package.
"""
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
COURSE = ROOT / "course"
sys.path.insert(0, str(COURSE / "sources"))
import aire_local  # noqa: E402


def write_lf(path, text):
    """Write text with LF line endings. Path.write_text(newline=) needs Python 3.10, and Macs ship 3.9."""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)

KEEP = ("local", "log")  # bookkeeping in the trainer's file, never written into facts.md


def field_lines(name, value):
    """One fact field as facts.md writes it: scalars and lists on one line, groups as a block."""
    if isinstance(value, dict):
        dumped = yaml.safe_dump({name: value}, default_flow_style=False, allow_unicode=True, width=10000, sort_keys=False)
    else:
        one = yaml.safe_dump(value, default_flow_style=True, allow_unicode=True, width=10000).strip()
        dumped = f"{name}: " + (one[:-3].strip() if one.endswith("...") else one)
    return ["    " + line for line in dumped.rstrip("\n").split("\n")]


def set_fact(text, key, new):
    """Rewrite one fact's fields inside a facts.md front matter, keeping every other line."""
    lines = text.split("\n")
    try:
        i = lines.index(f"  {key}:")
    except ValueError:
        return None
    j = i + 1
    while j < len(lines) and (lines[j].startswith("    ") or lines[j].strip() == ""):
        j += 1
    block = lines[i + 1:j]
    spans, cur = {}, None  # field name -> [start, end) within block
    for n, line in enumerate(block):
        m = re.match(r"^    (\w+):", line)
        if m:
            cur = m[1]
            spans[cur] = [n, n + 1]
        elif cur and (line.startswith("      ") or line.strip() == ""):
            spans[cur][1] = n + 1
    while block and block[-1].strip() == "":
        block.pop()
    for name in new:
        rendered = field_lines(name, new[name])
        if name in spans:
            a, b = spans[name]
            block[a:b] = rendered
            shift = len(rendered) - (b - a)
            for other in spans:
                if spans[other][0] > a:
                    spans[other][0] += shift
                    spans[other][1] += shift
        else:
            block += rendered
    orig = lines[i + 1:j]
    blanks = len(orig) - len("\n".join(orig).rstrip().split("\n")) if "\n".join(orig).strip() else len(orig)
    return "\n".join(lines[:i + 1] + block + [""] * blanks + lines[j:])


def add_log_row(text, row):
    marker = "## Change log"
    if marker not in text:
        return text.rstrip("\n") + f"\n\n{marker}\n\n| Date | Fact | Change | Source |\n|---|---|---|---|\n{row}\n"
    return text.rstrip("\n") + f"\n{row}\n"


def main(argv):
    dry = "--dry-run" in argv
    args = [a for a in argv if a != "--dry-run"]
    tmp = None
    if args and args[0].endswith(".zip"):
        tmp = Path(tempfile.mkdtemp())
        with zipfile.ZipFile(args[0]) as z:
            z.extractall(tmp)
        src = tmp
    else:
        src = Path(args[0]).expanduser() if args else aire_local.root()
    if not src.exists():
        sys.exit(f"nothing to fold in: {src} does not exist")
    changed = []

    shots = src / "screenshots"
    for f in sorted(shots.rglob("*.png")) if shots.exists() else []:
        shot = str(f.parent.relative_to(shots))
        current = aire_local.newest_shot(shot, COURSE / "templates" / "screenshots")
        if current and current.stem >= f.stem:
            continue
        dest = COURSE / "templates" / "screenshots" / shot / f.name
        changed.append(f"screenshot {shot} {f.stem}")
        if not dry:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)

    mine = src / "screenshots.yaml"
    if mine.exists():
        mine_book = yaml.safe_load(mine.read_text(encoding="utf-8")) or {}
        theirs = mine_book.get("shots") or {}
        marks = mine_book.get("highlights") or {}
        target = COURSE / "templates" / "screenshots.yaml"
        text = target.read_text(encoding="utf-8")
        header = "".join(l for l in text.splitlines(keepends=True) if l.startswith("#"))
        book = yaml.safe_load(text) or {}
        book["shots"] = {**(book.get("shots") or {}), **theirs}
        book["highlights"] = {**(book.get("highlights") or {}), **marks}
        if marks:
            changed.append(f"{len(marks)} screenshot highlights")
        if theirs or marks:
            changed.append(f"{len(theirs)} capture recipes")
            if not dry:
                write_lf(target, header + yaml.safe_dump(book, sort_keys=False, allow_unicode=True))

    for ff in sorted((src / "facts").glob("*.yaml")) if (src / "facts").exists() else []:
        platform = ff.stem
        path = COURSE / "sources" / platform / "facts.md"
        if not path.exists():
            changed.append(f"SKIPPED {platform}: no course/sources/{platform}/facts.md")
            continue
        text = path.read_text(encoding="utf-8")
        bundled = yaml.safe_load(text.split("---")[1])["facts"]
        for key, fact in ((yaml.safe_load(ff.read_text(encoding="utf-8")) or {}).get("facts") or {}).items():
            a, b = aire_local.parse_date(fact.get("checked")), aire_local.parse_date((bundled.get(key) or {}).get("checked"))
            if not a or (b and a < b):
                continue
            merged = aire_local.deep_merge(bundled.get(key) or {}, {k: v for k, v in fact.items() if k not in KEEP})
            before = (bundled.get(key) or {}).get("note")
            if fact.get("note") and before and before not in fact["note"]:
                merged["note"] = f"{before} {fact['note']}"  # a trainer's note adds to what the fact already says
            new_text = set_fact(text, key, {k: merged[k] for k in fact if k not in KEEP})
            if new_text is None:
                changed.append(f"SKIPPED {platform} {key}: not in facts.md, add it by hand")
                continue
            what = ", ".join(k for k in fact if k not in KEEP + ("source", "checked", "note")) or "checked"
            text = add_log_row(new_text, f"| {fact['checked']} | {key} | Confirmed on screen by a trainer ({what}) | {fact.get('source', '')} |")
            changed.append(f"fact {platform} {key} ({what})")
        if not dry:
            write_lf(path, text)

    for c in changed:
        print(("would fold in " if dry else "folded in ") + c)
    if not changed:
        print("Nothing newer than the course.")
    if changed and not dry:
        r = subprocess.run([sys.executable, "check.py"], cwd=COURSE / "sources", capture_output=True, text=True)
        print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip())
        print("Review the diff, commit, then python tools/build_skill.py and upload the new package.")
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main(sys.argv[1:])
