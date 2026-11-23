"""Weekly update check: read each vendor's release notes, keep entries from the last N days,
and flag those that name a feature or menu item in the platform's facts.md.

    python sources/update_check.py            # last 7 days
    python sources/update_check.py --days 30

Writes updates/<yyyy-mm-dd>.md only when something is flagged, so the scheduled workflow opens a
pull request only when there is something to review. It never edits facts.md: a person confirms each
change on screen and edits the fact in the same pull request (docs/update-check.md).
ChatGPT's help centre refuses scripts; read it in a browser (the report says so)."""
import re, sys, html, urllib.request, xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from pathlib import Path
import yaml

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


def main():
    days = int(sys.argv[sys.argv.index('--days') + 1]) if '--days' in sys.argv else 7
    since = date.today() - timedelta(days=days)
    lines, flagged = [], 0
    for platform, sources in PAGES.items():
        words, facts = terms(platform)
        lines.append(f'\n## {platform.capitalize()}\n')
        seen = set()
        for kind, url in sources:
            try:
                raw = fetch(url)
            except Exception as e:
                lines.append(f'- Could not read {url}: {e}. Read it in a browser.'); continue
            for d, text in (atom_entries(raw) if kind == 'atom' else page_entries(raw)):
                if d < since or text[:80] in seen or text.startswith('Updates released between'): continue
                seen.add(text[:80])
                keys = sorted({k for w, ks in words.items() if re.search(r'\b' + re.escape(w) + r'\b', text, re.I) for k in ks})
                change = [w for w in CHANGE_WORDS if w in text.lower()]
                if keys:
                    flagged += 1
                    used = sorted({u for k in keys for u in (facts[k].get('used_in') or [])})
                    lines.append(f'- **{d:%d/%m/%Y}**{" (" + ", ".join(change) + ")" if change else ""}: {text[:400]}\n'
                                 f'  - Facts: {", ".join(f"`{k}`" for k in keys)}\n  - Used in: {", ".join(used) or "none"}\n  - Source: {url}')
        if len(lines) and lines[-1].startswith('\n## '):
            lines.append('Nothing that touches the course.')
    for platform, url in BROWSER_ONLY.items():
        lines.append(f'\n## {platform.capitalize()}\n\nRead {url} in a browser: the site refuses scripts.')
    print(f'{flagged} flagged since {since:%d/%m/%Y}')
    if flagged:
        out = ROOT / 'updates' / f'{date.today():%Y-%m-%d}.md'
        out.parent.mkdir(exist_ok=True)
        out.write_text(f'# Update check, {date.today():%d/%m/%Y}\n\nRelease-note entries since {since:%d/%m/%Y} that name a feature or menu item the course teaches. '
                       'For each: confirm on screen, then edit the fact in this pull request (value, `source`, `checked`, change-log line) '
                       'or note that nothing changed.\n' + '\n'.join(lines) + '\n', encoding='utf-8')
        print('wrote', out.relative_to(ROOT))


if __name__ == '__main__':
    main()
