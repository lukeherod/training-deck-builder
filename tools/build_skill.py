"""Check the /training-deck-builder skill against the AIRE skills-library rules, then zip it for the library.

    python tools/build_skill.py            # check, then write dist/training-deck-builder-v<version>.zip
    python tools/build_skill.py --check    # check only

Rules checked: name matches the folder; description in the third person and under 200 characters;
metadata version, category and owner; version matches the newest CHANGELOG entry; the required sections
in order; CHANGELOG.md, CREDITS.md, tests/scenarios.md (3 or more, with a degraded and a should-not-trigger
scenario) and tests/fixtures/; SKILL.md under 500 lines; reference/ one level deep, with a Contents list
over 100 lines; no em dashes; no name from the private client register (when it is present).
Exit code 0 = ready, 1 = problems."""
import os
import re
import sys
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "training-deck-builder"
SECTIONS = ["Purpose", "Inputs", "Connector check", "Workflow", "Output", "Quality gate",
            "Confirmation and write-back", "Degraded mode", "Anti-patterns"]


def check():
    problems = []
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return ["SKILL.md has no front matter"], None
    meta = yaml.safe_load(m.group(1))
    if meta.get("name") != SKILL.name:
        problems.append(f"name '{meta.get('name')}' is not the folder name '{SKILL.name}'")
    desc = str(meta.get("description", ""))
    if len(desc) >= 200:
        problems.append(f"description is {len(desc)} characters; keep it under 200")
    if re.match(r"(I|You|We)\b", desc):
        problems.append("description must be in the third person")
    md = meta.get("metadata") or {}
    for key in ("version", "category", "owner"):
        if not md.get(key):
            problems.append(f"metadata.{key} missing")
    version = str(md.get("version", ""))
    heads = re.findall(r"^## (.+)$", text, re.M)
    found = [h for h in heads if h in SECTIONS]
    if found != SECTIONS:
        problems.append(f"sections out of order or missing: have {found}")
    if text.count("\n") >= 500:
        problems.append("SKILL.md is 500 lines or more")
    for name in ("CHANGELOG.md", "CREDITS.md", "tests/scenarios.md"):
        if not (SKILL / name).exists():
            problems.append(f"{name} missing")
    if not any((SKILL / "tests" / "fixtures").glob("*")):
        problems.append("tests/fixtures/ is empty")
    log = (SKILL / "CHANGELOG.md").read_text(encoding="utf-8") if (SKILL / "CHANGELOG.md").exists() else ""
    newest = re.search(r"^## \[([^\]]+)\]", log, re.M)
    if not newest or newest.group(1) != version:
        problems.append(f"CHANGELOG newest entry {newest.group(1) if newest else None} does not match version {version}")
    scen = (SKILL / "tests" / "scenarios.md").read_text(encoding="utf-8") if (SKILL / "tests" / "scenarios.md").exists() else ""
    titles = re.findall(r"^## Scenario \d+: (.+)$", scen, re.M)
    if len(titles) < 3:
        problems.append(f"{len(titles)} scenarios; need 3 or more")
    if not any("degraded" in t.lower() or "missing" in t.lower() for t in titles):
        problems.append("no degraded or missing-connector scenario")
    if not any("not trigger" in t.lower() for t in titles):
        problems.append("no should-not-trigger scenario")
    ref = SKILL / "reference"
    for p in ref.rglob("*"):
        if p.is_file() and p.parent != ref:
            problems.append(f"{p.relative_to(SKILL)} is more than one level deep")
    for p in ref.glob("*.md"):
        body = p.read_text(encoding="utf-8")
        if body.count("\n") > 100 and "## Contents" not in body:
            problems.append(f"{p.relative_to(SKILL)} is over 100 lines with no Contents list")
    register = Path(os.environ.get("AIRE_CLIENT_REGISTER", ROOT / "reference" / "client-register.txt"))
    names = []
    if register.exists():
        for raw in register.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line and not line.startswith("#"):
                case = line.startswith("case:")
                names.append(re.compile(r"(?<![\w@-])" + re.escape(line[5:].strip() if case else line) + r"(?![\w@-])",
                                        0 if case else re.I))
    for p in SKILL.rglob("*"):
        if not p.is_file() or p.suffix not in {".md", ".py", ".json", ".yaml", ".txt"}:
            continue
        body = p.read_text(encoding="utf-8")
        if "—" in body:
            problems.append(f"{p.relative_to(SKILL)} has an em dash")
        for rx in names:
            if rx.search(body):
                problems.append(f"{p.relative_to(SKILL)} names a client from the register")
    return problems, version


def main(argv):
    problems, version = check()
    for p in problems:
        print("PROBLEM", p)
    if problems:
        sys.exit(1)
    print(f"{SKILL.name} {version}: meets the skills-library rules")
    if "--check" in argv:
        return
    lean = "--lean" in argv  # --lean leaves the course out: the trainer then needs a clone or AIRE_COURSE
    out = ROOT / "dist" / f"{SKILL.name}-v{version}{'-lean' if lean else ''}.zip"
    out.parent.mkdir(exist_ok=True)
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(SKILL.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts:
                z.write(p, Path(SKILL.name) / p.relative_to(SKILL)); n += 1
        if not lean:  # the whole course rides inside the skill, at course/ beside SKILL.md
            course = ROOT / "course"
            for p in sorted(course.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts and "updates" not in p.relative_to(course).parts:
                    z.write(p, Path(SKILL.name) / "course" / p.relative_to(course)); n += 1
            z.write(ROOT / "CLAUDE.md", Path(SKILL.name) / "course" / "CLAUDE.md"); n += 1  # the house rules SKILL.md reads
            from datetime import date as _d
            z.writestr(str(Path(SKILL.name) / "course" / "RELEASE.yaml"),  # read by every build: how old this copy is
                       f"version: '{version}'\nreleased: '{_d.today():%d/%m/%Y}'\n"); n += 1
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB, {n} files"
          f"{', course left out' if lean else ', course included'})")


if __name__ == "__main__":
    main(sys.argv[1:])
