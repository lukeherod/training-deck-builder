"""Check a deck.json against the layers before building. Run from the repository root.

    python check_spec.py <deck.json> <client.md or "generic"> <platform> <level: 101 or 201>

Errors (exit 1):
  - another client's name in any slide (a leftover from an example used as a pattern)
  - a section slide out of core order, or a module client.md lists with no section slide
  - a prompt id that no source layer defines
Warnings (exit 0):
  - a prompt whose text differs from its source block (fine only for a filled [client line: ...])
  - a screenshot id that no layer or example uses
  - a "[Client example: ...]" marker still in the spec (the trainer must fill it)
  - slides that all look alike: a module recap not on the progress layout, or
    4 or more shown content slides forced to style cards in a row (reference/writing-the-spec.md, Variety)
"""
import glob, json, os, re, sys
from pathlib import Path

import yaml


def front(path):
    text = Path(path).read_text(encoding="utf-8")
    return yaml.safe_load(text.split("---")[1]), text


def prompt_blocks(text):
    return {m[1]: m[2].strip() for m in re.finditer(r"^```prompt id=(\S+)[^\n]*\n(.*?)^```", text, re.M | re.S)}


def main(deck_path, client_path, platform, level):
    slides = json.loads(Path(deck_path).read_text(encoding="utf-8"))["slides"]
    blob = [json.dumps(s, ensure_ascii=False) for s in slides]
    errs, warns = [], []

    # 1. Other clients' names
    this_client = ""
    modules = None
    if client_path != "generic":
        meta, _ = front(client_path)
        this_client = str(meta.get("client", ""))
        modules = meta.get("modules")
    # Other clients: every name in the private client register (AIRE_CLIENT_REGISTER or
    # reference/client-register.txt, never committed) and every example client's full name.
    own = this_client.split("(")[0].strip().lower()
    names = []
    reg = Path(os.environ.get("AIRE_CLIENT_REGISTER", "reference/client-register.txt"))
    if reg.exists():
        for raw in reg.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            case = line.startswith("case:")
            names.append((line[5:].strip() if case else line, case, str(reg)))
    else:
        warns.append(f"client register not found ({reg}): only the example clients were checked")
    for p in glob.glob("examples/*/client.md"):
        name = str(front(p)[0].get("client", "")).split("(")[0].strip()
        if name:
            names.append((name, False, p))
    for name, case, src in names:
        if not name or name.lower() == own or (own and name.lower() in own):
            continue
        rx = re.compile(r"(?<![\w@-])" + re.escape(name) + r"(?![\w@-])", 0 if case else re.IGNORECASE)
        hits = [i + 1 for i, b in enumerate(blob) if rx.search(b)]
        if hits:
            errs.append(f"other client '{name}' (from {src}) on slides {hits}")

    # 2. Section order
    core, _ = front(f"{level}.md")
    order = [s["id"] for s in core["sections"]]
    titles = {s["id"]: s["deck_title"] for s in core["sections"]}
    layer, layer_text = front(f"sources/{platform}/{level}.md")
    for sid, o in (layer.get("section_overrides") or {}).items():
        if o.get("deck_title"):
            titles[sid] = o["deck_title"]
    resolved = {sid: t.replace("{{facts.name.platform}}", platform.capitalize()) for sid, t in titles.items()}
    heads = [s.get("headline", "") for s in slides if s.get("layout") == "section"]
    norm = lambda t: t.replace("{{facts.name.platform}}", platform.capitalize()).lower()
    seen = []
    for h in heads:
        sid = next((k for k, t in resolved.items() if t.lower() == norm(h)), None)
        if sid:
            seen.append(sid)
        elif h not in ("Thank you", "Short break", "Welcome back"):
            errs.append(f"section slide '{h}' is not a core section: section slides are the core deck_titles, 'Short break', 'Welcome back' (a series) and the closing 'Thank you'")
    if "Thank you" not in heads:
        warns.append("no closing 'Thank you' section slide (the shared content ends with one)")
    if seen != sorted(seen, key=order.index):
        errs.append(f"sections out of core order: {seen}")
    if modules:
        want = [m for m in modules if m != "intro"]
        missing = [m for m in want if m not in seen]
        if missing:
            errs.append(f"modules in client.md with no section slide: {missing} (section headlines found: {heads})")

    # 3. Prompts
    sources = {}
    for p in [f"sources/_template/{level}.md", f"sources/{platform}/{level}.md"]:
        sources.update(prompt_blocks(Path(p).read_text(encoding="utf-8")))
    for i, s in enumerate(slides, 1):
        if s.get("layout") != "prompt":
            continue
        pid = (s.get("label") or "").removeprefix("Prompt / ").strip()
        if pid not in sources:
            errs.append(f"slide {i}: prompt id '{pid}' is not in sources/_template/{level}.md or sources/{platform}/{level}.md")
            continue
        text = (s.get("full_prompt") or s.get("prompt") or "").strip()
        if text != sources[pid] and "[client line" in sources[pid]:
            continue
        if text != sources[pid]:
            warns.append(f"slide {i}: prompt '{pid}' differs from its source block")

    # 3b. Prompt coverage: every non-Template B prompt in a taught section
    shared = Path(f"sources/_template/{level}.md").read_text(encoding="utf-8")
    template_b = set()
    for para in re.findall(r"\*\*Template B note\.\*\*[^\n]*", shared):
        template_b |= set(re.findall(r"`([a-z0-9-]+)`", para))
    parts = re.split(r"^## ", shared, flags=re.M)[1:]
    taught = set(modules) if modules else set(order)
    used = {(s.get("label") or "").removeprefix("Prompt / ").strip() for s in slides if s.get("layout") == "prompt"}
    used |= {pid for b in blob for pid in re.findall(r"`([a-z0-9-]+)`", b)}
    for sid, part in zip(order, parts):
        if sid not in taught:
            continue
        for pid in re.findall(r"^```prompt id=(\S+)", part, re.M):
            if pid not in template_b and pid not in used and pid not in json.dumps(slides):
                warns.append(f"prompt '{pid}' ({sid}) is in the shared content but on no slide: add its prompt slide, hidden if it is series-only")

    # 4. Screenshot ids
    known = set(re.findall(r"`([a-z]+/[a-z0-9-]+(?:/step-\d+)?)`", Path(f"sources/{platform}/{level}.md").read_text(encoding="utf-8")))
    for p in glob.glob("examples/*/deck.json"):
        known |= {s.get("screenshot") for s in json.loads(Path(p).read_text(encoding="utf-8"))["slides"] if s.get("screenshot")}
    for i, s in enumerate(slides, 1):
        sid = s.get("screenshot")
        if sid and sid not in known:
            warns.append(f"slide {i}: screenshot id '{sid}' is not in the catalogue: use the catalogue id if one covers this screen, otherwise keep it")
        if sid and not sid.startswith(platform + "/"):
            errs.append(f"slide {i}: screenshot '{sid}' is for another platform")

    # 5. Open client slots
    open_slots = [i + 1 for i, b in enumerate(blob) if "[Client example" in b]
    if open_slots:
        warns.append(f"[Client example: ...] still on slides {open_slots}: list them for the trainer")

    # 6. Variety: the newest decks rarely run the same card row twice in a row
    for i, s in enumerate(slides, 1):
        if s.get("layout") == "content" and "Key learnings" in s.get("eyebrow", ""):
            warns.append(f"slide {i}: a module recap goes on the progress layout (the 'You are here' staircase)")
    run = []
    for i, s in enumerate(slides + [{}], 1):
        if s.get("hidden"): continue
        if s.get("layout") == "content" and s.get("style") == "cards": run.append(i); continue  # plain rows rotate on their own
        if len(run) >= 4:
            warns.append(f"slides {run[0]} to {run[-1]}: {len(run)} 'cards' rows in a row; drop the style so they rotate, or use compare, question or statement")
        run = []

    for e in errs:
        print("ERROR  ", e)
    for w in warns:
        print("warning", w)
    print(f"{len(slides)} slides, {len(errs)} errors, {len(warns)} warnings")
    return 1 if errs else 0


def course_root():
    """The folder holding 101.md, 201.md and sources/. Works from the repository or from the
    plugin, where the course sits at ${CLAUDE_PLUGIN_ROOT}/course and the trainer's working
    folder is somewhere else entirely."""
    env = os.environ.get("AIRE_COURSE")
    if env and (Path(env) / "101.md").exists():
        return Path(env)
    plugin = os.environ.get("CLAUDE_PLUGIN_ROOT")
    if plugin and (Path(plugin) / "course" / "101.md").exists():
        return Path(plugin) / "course"
    if (Path.cwd() / "101.md").exists() and (Path.cwd() / "sources").is_dir():
        return Path.cwd()
    for d in Path(__file__).resolve().parents:
        if (d / "101.md").exists() and (d / "sources").is_dir():
            return d
        if (d / "course" / "101.md").exists():
            return d / "course"
    return Path.cwd()


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    args = list(sys.argv[1:])
    args[0], args[1] = str(Path(args[0]).resolve()), str(Path(args[1]).resolve())  # before the chdir
    root = course_root()
    if not (root / "101.md").exists():
        sys.exit(f"could not find the course content (101.md, sources/). Looked from {root}. "
                 "Set AIRE_COURSE to the folder that holds it.")
    os.chdir(root)  # every course path below is relative to the course root
    sys.exit(main(*args))
