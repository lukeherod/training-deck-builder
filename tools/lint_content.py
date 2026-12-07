"""Content lint: fails if tracked files name a past client, hold a Google Drive id, or use an em dash.

Usage:  python tools/lint_content.py [paths...]
        (no paths = every file git tracks, or every text file under the repo if git is not available)

The client register is read from $AIRE_CLIENT_REGISTER, else reference/client-register.txt.
It is never committed, so this check runs on the computer that has it, not on GitHub.
Exit code 0 = clean, 1 = findings, 2 = register missing.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT = {".md", ".py", ".json", ".yaml", ".yml", ".txt", ".ps1", ".toml", ".cfg", ".html"}
SKIP_DIRS = {"reference", ".git", "node_modules", "__pycache__"}
SKIP_FILES = {"tools/lint_content.py"}
DRIVE_ID = re.compile(r"\b1(?=[A-Za-z0-9_-]{0,31}[A-Z])[A-Za-z0-9_-]{32}\b")  # Drive ids mix case
EM_DASH = "—"


def load_register():
    path = Path(os.environ.get("AIRE_CLIENT_REGISTER", ROOT / "reference" / "client-register.txt"))
    if not path.exists():
        print(f"Client register not found: {path}. Set AIRE_CLIENT_REGISTER or add reference/client-register.txt.")
        sys.exit(2)
    rules = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        flags = re.IGNORECASE
        if line.startswith("case:"):
            line, flags = line[5:].strip(), 0
        rules.append((line, re.compile(r"(?<![\w@-])" + re.escape(line) + r"(?![\w@-])", flags)))
    return rules


def tracked_files():
    try:
        out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        files = [ROOT / f for f in out.splitlines()]
        if files:
            return files
    except (OSError, subprocess.CalledProcessError):
        pass
    return [p for p in ROOT.rglob("*") if p.is_file() and not (set(p.relative_to(ROOT).parts) & SKIP_DIRS)]


def pptx_text(path):
    """Every text run in a .pptx (slides, layouts, masters, notes), one line per
    part, so a client name in a deck, a layout or a speaker note is caught."""
    import zipfile
    out = []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if name.endswith(".xml") and name.startswith("ppt/"):
                runs = re.findall(rb"<a:t>([^<]*)</a:t>", z.read(name))
                if runs:
                    out.append(f"[{name}] " + " ".join(r.decode("utf-8", "replace") for r in runs))
    return "\n".join(out)


def main(args):
    rules = load_register()
    files = [Path(a).resolve() for a in args] if args else tracked_files()
    findings = 0
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        suffix = path.suffix.lower()
        if suffix not in TEXT | {".pptx"} or rel in SKIP_FILES or set(Path(rel).parts) & SKIP_DIRS:
            continue
        text = pptx_text(path) if suffix == ".pptx" else path.read_text(encoding="utf-8", errors="replace")
        for n, line in enumerate(text.splitlines(), 1):
            for name, rx in rules:
                if rx.search(line):
                    print(f"{rel}:{n}: client name '{name}'")
                    findings += 1
            if DRIVE_ID.search(line):
                print(f"{rel}:{n}: possible Google Drive id")
                findings += 1
            if EM_DASH in line and path.suffix.lower() == ".md":
                print(f"{rel}:{n}: em dash")
                findings += 1
    print(f"{findings} finding(s)" if findings else "clean")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
