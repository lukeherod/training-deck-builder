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
PAGES = {   # platform: [(kind, url)]. A page the script cannot reach is read in the trainer's browser instead.
    'claude': [('page', 'https://claude.com/changelog')],   # support.claude.com's release notes redirect here
    'chatgpt': [('page', 'https://help.openai.com/en/articles/6825453-chatgpt-release-notes')],  # refuses scripts
    'copilot': [('page', 'https://learn.microsoft.com/en-us/microsoft-365-copilot/release-notes')],
    'gemini': [('page', 'https://gemini.google/release-notes/'),
               ('atom', 'https://workspaceupdates.googleblog.com/feeds/posts/default')],
}
OPEN_IN_BROWSER = {  # the page a person reads, where it differs from what the script fetches
    'https://workspaceupdates.googleblog.com/feeds/posts/default': 'https://workspaceupdates.googleblog.com/',
}
BROWSER_ONLY = {}  # every platform now runs through the same matching, whether the script or the browser read the page
FRESH_DAYS = 2      # a page read in the browser counts for this long
CHANGE_WORDS = ['renamed', 'now called', 'formerly', 'moved to', 'moves to', 'retire', 'deprecat', 'replac',
                'no longer', 'removed', 'leaves the', 'new home for', 'instead of']
STOP = {'settings', 'profile', 'more', 'home', 'new chat', 'chat', 'search', 'tools', 'files', 'apps', 'help',
        # app names: every Microsoft and Google entry names one, so they flag everything
        'word', 'excel', 'powerpoint', 'outlook', 'teams', 'onenote', 'sharepoint', 'onedrive', 'gmail', 'docs', 'sheets', 'slides', 'google drive'}
M = 'January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec'
DATE = re.compile(rf'^\W*(?:Week of\s+)?(?:(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,?\s+)?(?:({M})\s+(\d{{1,2}}),?\s+(20\d\d)|(\d{{1,2}})\s+({M}),?\s+(20\d\d)|(20\d\d)[.-](\d\d)[.-](\d\d))\b', re.M)
MODEL = r'\b(?:[A-Z][A-Za-z]*-\d+(?:\.\d+)?(?: [A-Z][a-z]+)?|(?:Opus|Sonnet|Haiku|Gemini|Fable|Mythos) \d+(?:\.\d+)?)'
ITEM = re.compile(r'\n(?=[^\n]{5,200}\[(?:Windows|Web|Mac|iOS|Android|Linux)[^\]]*\]\s*\n)')  # Copilot: one item per "Title [Web]" line


def page_cache(url):
    return aire_local.pages_dir() / (re.sub(r'[^a-z0-9]+', '-', url.lower()).strip('-')[:120] + '.txt')


def cached(url):
    """Text of a page read in the browser within FRESH_DAYS, or None."""
    f = page_cache(url)
    if f.exists() and (datetime.now() - datetime.fromtimestamp(f.stat().st_mtime)).days < FRESH_DAYS:
        return f.read_text(encoding='utf-8')
    return None


@functools.lru_cache(maxsize=None)  # one read per page per run, however many decks
def fetch(url):
    text = cached(url)
    if text is not None:
        return text
    req = urllib.request.Request(url, headers={'User-Agent': 'AIRE-training-update-check'})
    return urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'replace')


def use_page(url, path):
    """Keep the text of a page read in the browser, for the check and every build in the next FRESH_DAYS.
    Takes plain text, or the JSON a browser tool saves ([{"type": "text", "text": ...}])."""
    raw = Path(path).read_text(encoding='utf-8')
    try:
        data = json.loads(raw)
        parts = [x.get('text', '') for x in data] if isinstance(data, list) else [data.get('text', raw)]
        # a batch of browser steps saves one part per step: keep the page text, drop "[navigate] ..." and the like
        parts = [re.sub(r'\A\[get_page_text\]\s*', '', t) for t in parts if not re.match(r'\[(?!get_page_text)[a-z_:]+\]', t)]
        raw = '\n'.join(parts)
    except ValueError:
        pass
    raw = re.sub(r'(?m)^(?:Title|URL|Source element):[^\n]*\n(?=(?:(?:URL|Source element):[^\n]*\n)*---\n)', '', raw)
    raw = re.sub(r'(?m)^(?:URL|Source element):[^\n]*\n', '', raw)
    raw = re.sub(r'(?m)^---\n', '', raw, count=1)
    dates = [d for d, _ in page_entries(raw)]
    if not dates:
        sys.exit(f'{path}: no dated entries found. Check it is the release-notes page for {url}.')
    out = page_cache(url)
    out.parent.mkdir(parents=True, exist_ok=True)
    aire_local.write_lf(out, raw)
    return out, min(dates), max(dates), len(dates)


def month_date(month, day, year):
    return datetime.strptime(f'{month[:3]} {day} {year}', '%b %d %Y').date()


def page_entries(raw):
    if '<html' in raw[:2000].lower():
        raw = re.sub(r'(?is)<(script|style|nav|footer|header).*?</\1>', ' ', raw)
        raw = re.sub(r'(?i)<(h\d|p|li|br|div|tr)[^>]*>', '\n', raw)
        raw = html.unescape(re.sub(r'<[^>]+>', ' ', raw))
    text = re.sub(r'[ \t]+', ' ', raw)
    ms = list(DATE.finditer(text))
    for a, b in zip(ms, ms[1:] + [None]):
        m = a.groups()
        d = (month_date(m[0], m[1], m[2]) if m[0] else
             month_date(m[4], m[3], m[5]) if m[3] else date(int(m[6]), int(m[7]), int(m[8])))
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
            if 'model' in key:  # release notes name a new version ("GPT-6.2 Astra"), never the course's whole sentence
                text = json.dumps([f.get('value'), f.get('by_plan')])
                for name in set(re.findall(MODEL, text)):
                    out.setdefault(name.lower(), set()).add(key)                     # GPT-6 Sol, Opus 5
                    stem = re.match(r'\D*\d+', name).group(0)                         # GPT-6 or Gemini 4: matches GPT-6.2 too
                    out.setdefault(stem.lower(), set()).add(key)
    return out, facts


def likely_change(hits, change):
    """True when an entry probably changes what the course says: it uses a change word (renamed, retires,
    replaces...), or names a model, a menu path or a feature of more than one word. An entry that only shares
    an everyday word with the course ("work", "space", "plugins") is a mention, listed but not flagged."""
    return bool(change) or any(' ' in w or any(c.isdigit() for c in w) for w in hits)


def flagged_entries(platform, since, words):
    """Release-note entries since a date that name one of the given terms: (date, text, fact keys, change words, url),
    or (None, error, ...) for a page that could not be read."""
    seen = set()
    for kind, url in PAGES.get(platform, []):
        try:  # parsing is inside the try: a malformed feed must report like an unreachable page, not crash the run
            raw = fetch(url)
            is_feed = raw.lstrip()[:200].startswith('<?xml') or '<feed' in raw[:500]
            entries = list(atom_entries(raw) if is_feed else page_entries(raw))
        except Exception as e:
            yield None, (f'Could not read {url}: {str(e)[:120]}. Open {OPEN_IN_BROWSER.get(url, url)} in the browser '
                         f'and pass its text with --use-page {url} <file>.'), [], [], url, True; continue
        if not entries:
            yield None, f'{url}: the page held no dated entries. Open {OPEN_IN_BROWSER.get(url, url)} and check it loaded.', [], [], url, True; continue
        if cached(url) is not None and min(d for d, _ in entries) > since:
            yield None, (f'{url}: the text read in the browser only goes back to {min(d for d, _ in entries):%d/%m/%Y}, '
                         f'so entries from {since:%d/%m/%Y} to then were not checked. Expand or scroll the page and read it again.'), [], [], url, True
        for d, text in entries:
            if d < since or text[:80] in seen or text.startswith('Updates released between'): continue
            seen.add(text[:80])
            hits = {w: ks for w, ks in words.items() if re.search(r'\b' + re.escape(w) + r'\b', text, re.I)}
            keys = sorted({k for ks in hits.values() for k in ks})
            if keys:
                change = [w for w in CHANGE_WORDS if w in text.lower()]
                yield d, text, keys, change, url, likely_change(hits, change)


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
        for d, text, keys, change, url, likely in flagged_entries(platform, since, mine):
            if d is None: out.append(text); continue
            if not likely: continue  # a passing mention is not worth a check line on every build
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
    if '--pages' in sys.argv:  # what to read in the browser: every source, and whether a fresh copy is already kept
        rows = [{'platform': p, 'source': u, 'open': OPEN_IN_BROWSER.get(u, u),
                 'read_in_browser': (f'{datetime.fromtimestamp(page_cache(u).stat().st_mtime):%d/%m/%Y %H:%M}'
                                     if cached(u) is not None else None)}
                for p, srcs in PAGES.items() for _, u in srcs]
        return print(json.dumps(rows, indent=1))
    if '--terms' in sys.argv:  # the features and menu items the course teaches, for reading a page some other way
        platform = sys.argv[sys.argv.index('--terms') + 1]
        words, facts = terms(platform)
        checked = [aire_local.parse_date(f.get('checked')) for f in facts.values()]
        since = min((c for c in checked if c), default=date.today() - timedelta(days=30))
        return print(json.dumps({'platform': platform, 'since': f'{since:%d/%m/%Y}',
                                 'sources': [OPEN_IN_BROWSER.get(u, u) for _, u in PAGES.get(platform, [])],
                                 'terms': sorted(words)}, indent=1))
    if '--use-page' in sys.argv:
        i = sys.argv.index('--use-page')
        out, first, last, n = use_page(sys.argv[i + 1], sys.argv[i + 2])
        return print(f'kept {n} dated entries, {first:%d/%m/%Y} to {last:%d/%m/%Y}, for {sys.argv[i + 1]} ({out})')
    days = int(sys.argv[sys.argv.index('--days') + 1]) if '--days' in sys.argv else 7
    since = date.today() - timedelta(days=days)
    lines, flagged, unread, mentioned = [], 0, [], 0
    for platform in PAGES:
        words, facts = terms(platform)
        lines.append(f'\n## {platform.capitalize()}\n')
        mentions = []
        for d, text, keys, change, url, likely in flagged_entries(platform, since, words):
            if d is None: unread.append((platform, text)); lines.append(f'- {text}'); continue
            # a note no newer than a fact's last check was already reviewed for that fact
            keys = [k for k in keys if not (aire_local.parse_date(facts[k].get('checked')) or date.min) >= d]
            if not keys: continue
            if not likely:
                mentions.append(f'{d:%d/%m} {text[:60].rstrip()}'); mentioned += 1; continue
            flagged += 1
            used = sorted({u for k in keys for u in (facts[k].get('used_in') or [])})
            lines.append(f'- **{d:%d/%m/%Y}**{" (" + ", ".join(change) + ")" if change else ""}: {text[:400]}\n'
                         f'  - Facts: {", ".join(f"`{k}`" for k in keys)}\n  - Used in: {", ".join(used) or "none"}\n  - Source: {url}')
        if mentions:
            lines.append('- Also mentioned, probably no change unless the screen differs: ' + '; '.join(mentions) + '.')
        if len(lines) and lines[-1].startswith('\n## '):
            lines.append('Nothing that touches the course.')
    for platform, url in BROWSER_ONLY.items():
        lines.append(f'\n## {platform.capitalize()}\n\nRead {url} in a browser: the site refuses scripts.')
    print(f'{flagged} likely changes since {since:%d/%m/%Y}' + (f', and {mentioned} passing mentions' if mentioned else ''))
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
                       + f'\nRelease-note entries since {since:%d/%m/%Y} that probably change what the course says: they name a model, a menu path or a feature, or say something was renamed, moved, replaced or retired. Passing mentions are listed in one line per platform. '
                       'For each: confirm on screen, then edit the fact in this pull request (value, `source`, `checked`, change-log line) '
                       'or note that nothing changed.\n' + '\n'.join(lines) + '\n', encoding='utf-8')
        print('wrote', out)


if __name__ == '__main__':
    main()
