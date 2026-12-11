"""Weekly update check: read each vendor's release notes, keep entries from the last N days,
and flag those that name a feature or menu item in the platform's facts.md.

    python sources/update_check.py            # last 7 days
    python sources/update_check.py --days 30
    python sources/update_check.py --deck examples/sample-gemini-101/deck.json [more deck.json ...]

Weekly mode writes updates/<yyyy-mm-dd>.md only when something is flagged, so the scheduled workflow
opens a pull request only when there is something to review.
Deck mode checks only the facts one deck uses: release notes since those facts were last confirmed
(up to 90 days back), and facts never confirmed or not confirmed for 90 days. build_deck.py runs it
on every build, and the Checks workflow runs it on every deck.json in the repo.
It never edits facts.md: a person confirms each change on screen and edits the fact in a pull request
(docs/update-check.md). ChatGPT's help centre refuses scripts; read it in a browser (the report says so)."""
import functools, json, os, re, sys, html, urllib.request, xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aire_local  # facts confirmed on this computer count, and reports go to the trainer's own folder

ROOT = Path(__file__).resolve().parent.parent
PAGES = {   # platform: [(kind, url)]
    'claude': [('page', 'https://support.claude.com/en/articles/12138966-release-notes.md')],
    'copilot': [('page', 'https://learn.microsoft.com/en-us/microsoft-365-copilot/release-notes')],
    'gemini': [('page', 'https://gemini.google/release-notes/'),
               ('atom', 'https://workspaceupdates.googleblog.com/feeds/posts/default')],
}
BROWSER_ONLY = {'chatgpt': 'https://help.openai.com/en/articles/6825453-chatgpt-release-notes'}
CHANGE_WORDS = ['renamed', 'now called', 'formerly', 'moved to', 'retire', 'deprecat', 'replac']
STOP = {'settings', 'profile', 'more', 'home', 'new chat', 'chat', 'search', 'tools', 'files', 'apps', 'help',
        # app names: every Microsoft and Google entry names one, so they flag everything
        'word', 'excel', 'powerpoint', 'outlook', 'teams', 'onenote', 'sharepoint', 'onedrive', 'gmail', 'docs', 'sheets', 'slides', 'google drive'}
M = 'January|February|March|April|May|June|July|August|September|October|November|December'
DATE = re.compile(rf'^\W*(?:Week of\s+)?(?:({M})\s+(\d{{1,2}}),?\s+(20\d\d)|(\d{{1,2}})\s+({M}),?\s+(20\d\d)|(20\d\d)[.-](\d\d)[.-](\d\d))\b', re.M)
ITEM = re.compile(r'\n(?=[^\n]{5,200}\[(?:Windows|Web|Mac|iOS|Android|Linux)[^\]]*\]\s*\n)')  # Copilot: one item per "Title [Web]" line


@functools.lru_cache(maxsize=None)  # one read per page per run, however many decks
def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'AIRE-training-update-check'})
    return urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'replace')


def page_entries(raw):
    if '<html' in raw[:2000].lower():
        raw = re.sub(r'(?is)<(script|style|nav|footer|header).*?</\1>', ' ', raw)
        raw = re.sub(r'(?i)<(h\d|p|li|br|div|tr)[^>]*>', '\n', raw)
        raw = html.unescape(re.sub(r'<[^>]+>', ' ', raw))
    text = re.sub(r'[ \t]+', ' ', raw)
    ms = list(DATE.finditer(text))
    for a, b in zip(ms, ms[1:] + [None]):
        m = a.groups()
        d = (datetime.strptime(f'{m[0]} {m[1]} {m[2]}', '%B %d %Y').date() if m[0] else
             datetime.strptime(f'{m[4]} {m[3]} {m[5]}', '%B %d %Y').date() if m[3] else date(int(m[6]), int(m[7]), int(m[8])))
        body = text[a.end(): b.start() if b else len(text)]
        for item in ITEM.split(body):
            yield d, re.sub(r'\s+', ' ', item).strip()


def atom_entries(raw):
    ns = {'a': 'http://www.w3.org/2005/Atom'}
    for e in ET.fromstring(raw).findall('a:entry', ns):
        d = date.fromisoformat(e.findtext('a:published', '', ns)[:10])
        body = html.unescape(re.sub(r'<[^>]+>', ' ', e.findtext('a:content', '', ns)))
        yield d, re.sub(r'\s+', ' ', e.findtext('a:title', '', ns) + '. ' + body).strip()


def terms(platform):
    """Every feature name and menu item the course teaches on this platform, mapped to its fact keys."""
    facts = yaml.safe_load((ROOT / 'sources' / platform / 'facts.md').read_text(encoding='utf-8').split('---')[1])['facts']
    facts = aire_local.apply_facts(platform, facts)
    out = {}
    def walk(v, key):
        if isinstance(v, str):
            for part in re.split(r'\s*>\s*', v):
                if len(part) >= 4 and part.lower() not in STOP and not part.startswith('http'):
                    out.setdefault(part.lower(), set()).add(key)
        elif isinstance(v, list):
            for x in v: walk(x, key)
        elif isinstance(v, dict):
            for x in v.values(): walk(x, key)
    for key, f in facts.items():
        if key.split('.')[0] in ('name', 'path', 'setting') and key != 'name.platform':  # the product name matches every entry
            walk(f.get('value'), key)
    return out, facts


def flagged_entries(platform, since, words):
    """Release-note entries since a date that name one of the given terms: (date, text, fact keys, change words, url),
    or (None, error, ...) for a page that could not be read."""
    seen = set()
    for kind, url in PAGES.get(platform, []):
        try:  # parsing is inside the try: a malformed feed must report like an unreachable page, not crash the run
            raw = fetch(url)
            entries = list(atom_entries(raw) if kind == 'atom' else page_entries(raw))
        except Exception as e:
            yield None, f'Could not read {url}: {e}. Read it in a browser.', [], [], url; continue
        for d, text in entries:
            if d < since or text[:80] in seen or text.startswith('Updates released between'): continue
            seen.add(text[:80])
            keys = sorted({k for w, ks in words.items() if re.search(r'\b' + re.escape(w) + r'\b', text, re.I) for k in ks})
            if keys:
                yield d, text, keys, [w for w in CHANGE_WORDS if w in text.lower()], url


def deck_check(deck_path, today=None, fetch_notes=True):
    """Is anything this deck teaches possibly out of date? Returns the warning lines (empty = nothing found)."""
    today = today or date.today()
    deck_path = Path(deck_path)
    spec = json.loads(deck_path.read_text(encoding='utf-8'))
    if not spec.get('facts'): return []
    platform = (deck_path.parent / spec['facts']).resolve().parent.name
    words, facts = terms(platform)
    used = set()
    for ref in re.findall(r'\{\{facts\.([^}]+)\}\}', json.dumps(spec)):  # same longest-key match as build_deck.resolve
        parts = ref.split('.')
        used.update(['.'.join(parts[:i]) for i in range(len(parts), 0, -1) if '.'.join(parts[:i]) in facts][:1])
    out, checked, never = [], {}, []
    for k in sorted(used):
        c = facts[k].get('checked')
        if not c: never.append(k); continue
        checked[k] = datetime.strptime(str(c), '%d/%m/%Y').date()
        if (today - checked[k]).days > 90: out.append(f'fact `{k}` was last confirmed {checked[k]:%d/%m/%Y}, over 90 days ago')
    if never: out.append(f'{len(never)} facts never confirmed on screen or a help page: {", ".join(never)}')
    since = max(today - timedelta(days=90), min(checked.values(), default=today - timedelta(days=30)))
    if fetch_notes and platform in BROWSER_ONLY:
        out.append(f'{platform} release notes since {since:%d/%m/%Y} need reading in a browser: {BROWSER_ONLY[platform]}')
    elif fetch_notes:
        mine = {w: ks & used for w, ks in words.items() if ks & used}
        for d, text, keys, change, url in flagged_entries(platform, since, mine):
            if d is None: out.append(text); continue
            # a note older than a fact's last check was already reviewed for that fact
            keys = [k for k in keys if k not in checked or d > checked[k]]
            if keys:
                out.append(f'release note {d:%d/%m/%Y}{" (" + ", ".join(change) + ")" if change else ""} may change '
                           f'{", ".join(f"`{k}`" for k in keys)}: {text[:200]} ({url})')
    return out


def deck_main(paths):
    gh = os.environ.get('GITHUB_ACTIONS') == 'true'
    for p in paths:
        warnings = deck_check(p)
        print(f'{p}: {"up to date" if not warnings else f"{len(warnings)} to check before delivery"}')
        if gh and warnings:  # one annotation per deck: GitHub shows only 10 per step
            print(f'::warning file={p},title={len(warnings)} to check before delivery::' + '%0A'.join(f'- {w}' for w in warnings))
        for w in warnings:
            print(f'  check: {w}')


def main():
    if '--deck' in sys.argv: return deck_main(sys.argv[sys.argv.index('--deck') + 1:])
    days = int(sys.argv[sys.argv.index('--days') + 1]) if '--days' in sys.argv else 7
    since = date.today() - timedelta(days=days)
    lines, flagged, unread = [], 0, []
    for platform in PAGES:
        words, facts = terms(platform)
        lines.append(f'\n## {platform.capitalize()}\n')
        for d, text, keys, change, url in flagged_entries(platform, since, words):
            if d is None: unread.append((platform, text)); lines.append(f'- {text}'); continue
            flagged += 1
            used = sorted({u for k in keys for u in (facts[k].get('used_in') or [])})
            lines.append(f'- **{d:%d/%m/%Y}**{" (" + ", ".join(change) + ")" if change else ""}: {text[:400]}\n'
                         f'  - Facts: {", ".join(f"`{k}`" for k in keys)}\n  - Used in: {", ".join(used) or "none"}\n  - Source: {url}')
        if len(lines) and lines[-1].startswith('\n## '):
            lines.append('Nothing that touches the course.')
    for platform, url in BROWSER_ONLY.items():
        lines.append(f'\n## {platform.capitalize()}\n\nRead {url} in a browser: the site refuses scripts.')
    print(f'{flagged} flagged since {since:%d/%m/%Y}')
    total = sum(len(v) for v in PAGES.values())
    if unread:
        print(f'INCOMPLETE: {len(unread)} of {total} release-note pages could not be read. '
              'The platforms below were not checked at all, so this run is not a clean result.')
        for platform, text in unread:
            print(f'  unread {platform}: {text}')
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            print(f'::warning title={len(unread)} release-note pages could not be read::'
                  + '%0A'.join(f'- {p}: {t}' for p, t in unread))
    if flagged or unread:
        warning = (f'\n> **Incomplete check.** {len(unread)} of {total} release-note pages could not be read, '
                   'so the platforms listed as unread below were not checked. Re-run once the pages are reachable.\n'
                   if unread else '')
        out = aire_local.updates_dir() / f'{date.today():%Y-%m-%d}.md'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f'# Update check, {date.today():%d/%m/%Y}\n' + warning
                       + f'\nRelease-note entries since {since:%d/%m/%Y} that name a feature or menu item the course teaches. '
                       'For each: confirm on screen, then edit the fact in this pull request (value, `source`, `checked`, change-log line) '
                       'or note that nothing changed.\n' + '\n'.join(lines) + '\n', encoding='utf-8')
        print('wrote', out)


if __name__ == '__main__':
    main()
