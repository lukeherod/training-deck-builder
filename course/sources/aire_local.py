"""Every trainer's own writable folder, read ahead of the course that ships with the skill.

The bundled course is read only: an upgrade replaces it, and most trainers have no access to
the repository. So every screenshot a trainer takes, every fact they confirm on screen and
every release-note report goes here, and the build, the capture script and the update check
read this folder first. Everyone works the same way, with or without the repository.

    AIRE_LOCAL    this folder (default: .aire-training in the home folder)
    AIRE_UPDATES  where release-note reports go (default: <AIRE_LOCAL>/updates). The weekly
                  GitHub workflow points it at course/updates, so its pull request carries them.

    screenshots/<id>/<yyyy-mm-dd>.png   captures, newest wins against the bundled library
    screenshots.yaml                    capture recipes learned on this computer
    facts/<platform>.yaml               facts confirmed on screen. One applies only while it is
                                        newer than the bundled fact, so a release that already
                                        carries the change takes over again on its own
    updates/<yyyy-mm-dd>.md             release-note reports
    pages/<page>.txt                    release-note pages read in the browser, kept for 2 days

    python aire_local.py status
    python aire_local.py confirm <platform> <key> [--value <text or JSON>] [--set <field> <text or JSON>]...
                                --source <url or "on screen"> [--note <text>]
        --set reaches a field inside the fact, such as --set by_plan.paid "GPT-6.2 (Plus, Pro, Business)".
        Give every field the screen shows, or a deck that reads the old one keeps it.
    python aire_local.py export [<zip path>]    everything here, to keep or send to the course owner
    python aire_local.py import <zip path>      bring back an export, newer files win
"""
import json
import os
import sys
import zipfile
from datetime import date, datetime
from pathlib import Path

import yaml


def write_lf(path, text):
    """Write text with LF line endings. Path.write_text(newline=) needs Python 3.10, and Macs ship 3.9."""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def root():
    return Path(os.environ.get("AIRE_LOCAL") or Path.home() / ".aire-training").expanduser()


def shots_dir():
    return root() / "screenshots"


def recipes_file():
    return root() / "screenshots.yaml"


def pages_dir():
    return root() / "pages"


def updates_dir():
    env = os.environ.get("AIRE_UPDATES")
    return Path(env).expanduser() if env else root() / "updates"


def facts_file(platform):
    return root() / "facts" / f"{platform}.yaml"


def parse_date(v):
    if not v:
        return None
    try:
        return datetime.strptime(str(v), "%d/%m/%Y").date()
    except ValueError:
        return None


def local_facts(platform):
    f = facts_file(platform)
    if not f.exists():
        return {}
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("facts") or {}


def deep_merge(base, over):
    """over laid on base; nested dicts merge field by field, anything else is replaced."""
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for k, v in over.items():
            out[k] = deep_merge(base.get(k), v) if k in base else v
        return out
    return over


def apply_facts(platform, facts):
    """The bundled facts with this computer's confirmed ones laid over them. A local fact wins
    while its `checked` date is the same as or newer than the bundled one's (on the same day the
    trainer's look is the later one), so it retires itself once a release carries a newer
    confirmation. Each fact that came from here carries local: True."""
    for key, mine in local_facts(platform).items():
        theirs = facts.get(key)
        if theirs is None:
            facts[key] = {**mine, "local": True}
            continue
        a, b = parse_date(mine.get("checked")), parse_date(theirs.get("checked"))
        if a and (b is None or a >= b):
            facts[key] = {**deep_merge(theirs, {k: v for k, v in mine.items() if k != "log"}), "local": True}
    return facts


def newest_shot(shot, *libraries):
    """The newest capture of an id across the libraries, by the date in its file name.
    On the same date the earlier library wins, so pass the trainer's own folder first."""
    best = None
    for rank, lib in enumerate(libraries):
        if lib is None:
            continue
        lib = Path(lib)
        files = sorted((lib / shot).glob("*.png")) if (lib / shot).is_dir() else []
        if (lib / f"{shot}.png").exists():
            files.append(lib / f"{shot}.png")
        for f in files:
            key = (f.stem, -rank)
            if best is None or key > best[0]:
                best = (key, f)
    return best[1] if best else None


def set_path(d, dotted, value):
    parts = dotted.split(".")
    for part in parts[:-1]:
        d = d.setdefault(part, {})
    d[parts[-1]] = value


def confirm(platform, key, value, source, note=None, today=None, fields=None):
    """Record a fact confirmed on screen, dated today. value replaces the fact's value (None
    leaves it); fields sets fields inside the fact by dotted path. Keeps a log of every change."""
    today = today or date.today()
    f = facts_file(platform)
    f.parent.mkdir(parents=True, exist_ok=True)
    book = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}) if f.exists() else {}
    facts = book.setdefault("facts", {}) or {}
    book["facts"] = facts
    entry = dict(facts.get(key) or {})
    if value is not None:
        entry["value"] = value
    for dotted, v in (fields or {}).items():
        set_path(entry, dotted, v)
    entry.update({"source": source, "checked": f"{today:%d/%m/%Y}"})
    if note:
        entry["note"] = note
    facts[key] = entry
    book.setdefault("log", []).append({"date": f"{today:%d/%m/%Y}", "fact": key, "source": source,
                                       "set": {**({"value": value} if value is not None else {}), **(fields or {})}})
    write_lf(f, yaml.safe_dump(book, sort_keys=False, allow_unicode=True))
    return f


def export(out=None):
    out = Path(out) if out else Path.cwd() / f"aire-training-local-{date.today():%Y-%m-%d}.zip"
    base = root()
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(base.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(base))
                n += 1
    return out, n


def import_zip(src):
    """Unpack an export into this folder. A file already here with the same name is kept when it is
    the same or newer; confirmed facts merge, the later `checked` date winning."""
    base = root()
    n = 0
    with zipfile.ZipFile(src) as z:
        for name in z.namelist():
            if name.endswith("/"):
                continue
            dest = base / name
            data = z.read(name)
            if name.startswith("facts/") and name.endswith(".yaml") and dest.exists():
                mine = yaml.safe_load(dest.read_text(encoding="utf-8")) or {}
                theirs = yaml.safe_load(data) or {}
                for key, fact in (theirs.get("facts") or {}).items():
                    cur = (mine.get("facts") or {}).get(key)
                    a, b = parse_date(fact.get("checked")), parse_date((cur or {}).get("checked"))
                    if cur is None or (a and (b is None or a > b)):
                        mine.setdefault("facts", {})[key] = fact
                mine["log"] = (mine.get("log") or []) + [e for e in (theirs.get("log") or []) if e not in (mine.get("log") or [])]
                write_lf(dest, yaml.safe_dump(mine, sort_keys=False, allow_unicode=True))
                n += 1
                continue
            if dest.exists():
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            n += 1
    return n


def status():
    base = root()
    shots = sorted(p for p in shots_dir().rglob("*.png")) if shots_dir().exists() else []
    facts = sorted((base / "facts").glob("*.yaml")) if (base / "facts").exists() else []
    reports = sorted(updates_dir().glob("*.md")) if updates_dir().exists() else []
    print(f"Local folder: {base}")
    print(f"  {len(shots)} screenshots")
    for p in shots:
        print(f"    {p.relative_to(shots_dir())}")
    for f in facts:
        keys = local_facts(f.stem)
        print(f"  {f.stem}: {len(keys)} confirmed facts: {', '.join(keys) or 'none'}")
    print(f"  {len(reports)} release-note reports in {updates_dir()}")


def main(argv):
    if not argv or argv[0] == "status":
        return status()
    if argv[0] == "confirm":
        if len(argv) < 3:
            sys.exit(__doc__)
        platform, key = argv[1], argv[2]
        opt = lambda n: argv[argv.index(n) + 1] if n in argv else None
        def parse(raw):
            try:
                return json.loads(raw)
            except ValueError:
                return raw
        fields = {argv[i + 1]: parse(argv[i + 2]) for i, a in enumerate(argv) if a == "--set"}
        raw, source = opt("--value"), opt("--source")
        if (raw is None and not fields) or not source:
            sys.exit("confirm needs --source, and --value or at least one --set")
        value = parse(raw) if raw is not None else None
        f = confirm(platform, key, value, source, opt("--note"), fields=fields)
        changed = ([f"value = {value!r}"] if value is not None else []) + [f"{k} = {v!r}" for k, v in fields.items()]
        return print(f"confirmed {platform} {key}: {'; '.join(changed)}. Saved in {f}")
    if argv[0] == "export":
        out, n = export(argv[1] if len(argv) > 1 else None)
        return print(f"wrote {out} ({n} files). Send it to the course owner, who adds it to the course for everyone.")
    if argv[0] == "import" and len(argv) > 1:
        return print(f"brought in {import_zip(argv[1])} files from {argv[1]} into {root()}")
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
