#!/usr/bin/env bash
# Install a packaged skill the way a trainer gets it and exercise every command.
#   tools/test_package.sh <python> <skill zip from tools/build_skill.py>
# Exits non-zero when any check fails.
PY="$1"; ZIP="$2"
T=$(mktemp -d); export HOME=$T/home; mkdir -p $HOME $T/install $T/work; mkdir -p $T/install/training-deck-builder
unset AIRE_LOCAL AIRE_COURSE CLAUDE_PLUGIN_ROOT AIRE_UPDATES; export PYTHONDONTWRITEBYTECODE=1
(cd $T/install && unzip -q "$ZIP"); [ -f $T/install/SKILL.md ] && { mv $T/install/* $T/install/training-deck-builder/ 2>/dev/null; }; chmod -R a-w $T/install
SK=$T/install/training-deck-builder; C=$SK/course; touch $T/start; sleep 1
cd $T/work
pass=0; fail=0
ok()  { echo "  PASS  $1"; pass=$((pass+1)); }
bad() { echo "  FAIL  $1"; [ -n "$2" ] && echo "$2" | sed 's/^/          /' | head -6; fail=$((fail+1)); }
check() { if eval "$2" >/dev/null 2>&1; then ok "$1"; else bad "$1" "$(eval "$2" 2>&1 | tail -4)"; fi; }

echo "== Package"
check "SKILL.md at the top"                 "test -f $SK/SKILL.md"
check "name and description valid"          "$PY -c \"import yaml,re;m=yaml.safe_load(open('$SK/SKILL.md').read().split('---')[1]);assert m['name']=='training-deck-builder' and len(m['description'])<200\""
check "house rules packaged"                "test -f $C/CLAUDE.md"
check "course present"                      "test -f $C/101.md -a -f $C/201.md -a -d $C/sources -a -f $C/requirements.txt"
check "40 screenshots"                      "test \$(find $C/templates/screenshots \( -name '*.png' -o -name '*.jpg' \) | wc -l) -eq 40"
check "fonts present"                       "test \$(ls $C/templates/fonts | wc -l) -ge 4"
check "help page present and routed"        "test -f $SK/reference/help.md && grep -q 'reference/help.md' $SK/SKILL.md"
missing=$($PY - "$SK" <<'PY'
import re, sys
from pathlib import Path
sk = Path(sys.argv[1]); out = []
for f in [sk/'SKILL.md', *sorted((sk/'reference').glob('*.md'))]:
    for m in re.finditer(r'`(?:<(course|skill)>/)?((?:reference|scripts|sources|templates|examples|docs)/[A-Za-z0-9_./-]+)`', f.read_text()):
        kind, rel = m.group(1), m.group(2)
        if '<' in rel or rel.endswith('/') or rel.endswith('client-register.txt'): continue  # private, optional by design
        base = sk/'course' if (kind == 'course' or rel.split('/')[0] in ('sources','templates','examples','docs')) else sk
        if not (base/rel).exists(): out.append(f'{f.name}: {rel}')
print('\n'.join(sorted(set(out))))
PY
)
[ -z "$missing" ] && ok "every file the skill names exists" || bad "every file the skill names exists" "$missing"

echo "== Build every platform"
for d in sample-projects-claude-101:claude sample-projects-chatgpt-101:chatgpt sample-co-copilot-101:copilot sample-gemini-101:gemini; do
  ex=${d%%:*}; p=${d##*:}
  out=$($PY $SK/scripts/check_spec.py $C/examples/$ex/deck.json $C/examples/$ex/client.md $p 101 2>&1 | tail -1)
  echo "$out" | grep -q " 0 errors" && ok "$p spec check ($out)" || bad "$p spec check" "$out"
  out=$($PY $C/templates/build_deck.py $C/examples/$ex/deck.json $T/work/$ex.pptx 2>&1)
  echo "$out" | grep -q "Screenshots: 0 missing" && echo "$out" | grep -q "slides" && ok "$p build ($(echo "$out" | grep -o '[0-9]* slides'))" || bad "$p build" "$(echo "$out" | tail -4)"
done

echo "== A deck the trainer writes in engagements/"
mkdir -p engagements/demo-chatgpt-101
cp $C/examples/sample-projects-chatgpt-101/client.md engagements/demo-chatgpt-101/
FACTS=$($PY -c "print(open('$SK/reference/spec-format.md').read())" | grep -o 'From `engagements[^.]*\.' | head -1)
$PY - "$C" <<'PY'
import json, sys
from pathlib import Path
c = Path(sys.argv[1]); spec = json.loads((c/'examples/sample-projects-chatgpt-101/deck.json').read_text())
spec['facts'] = str(c/'sources/chatgpt/facts.md')   # what the skill must write for an installed course
Path('engagements/demo-chatgpt-101/deck.json').write_text(json.dumps(spec, indent=1))
PY
out=$($PY $SK/scripts/check_spec.py engagements/demo-chatgpt-101/deck.json engagements/demo-chatgpt-101/client.md chatgpt 101 2>&1 | tail -1)
echo "$out" | grep -q " 0 errors" && ok "spec check from the working folder" || bad "spec check from the working folder" "$out"
out=$($PY $C/templates/build_deck.py engagements/demo-chatgpt-101/deck.json engagements/demo-chatgpt-101/demo.pptx 2>&1)
echo "$out" | grep -q "Screenshots: 0 missing" && ok "build from the working folder" || bad "build from the working folder" "$(echo "$out" | tail -3)"
grep -q "absolute path" $SK/reference/spec-format.md && ok "spec-format tells the skill how to reach the facts" || bad "spec-format tells the skill how to reach the facts" "says: $FACTS"

echo "== screenshots"
$PY -c "from PIL import Image; Image.new('RGB',(1440,900),(30,120,200)).save('$T/good.png'); Image.new('RGB',(800,500)).save('$T/small.png')"
out=$($PY $C/templates/capture_screenshots.py --list 2>&1 | tail -1); echo "$out" | grep -q "40 have" && ok "list ($out)" || bad "list" "$out"
! $PY $C/templates/capture_screenshots.py --add chatgpt/home/step-1 $T/small.png >/dev/null 2>&1 && ok "narrow image refused" || bad "narrow image refused"
! $PY $C/templates/capture_screenshots.py --add chatgpt/nope/step-1 $T/good.png >/dev/null 2>&1 && ok "unknown id refused" || bad "unknown id refused"
check "capture filed in the trainer's folder" "$PY $C/templates/capture_screenshots.py --add chatgpt/home/step-1 $T/good.png && test -f $HOME/.aire-training/screenshots/chatgpt/home/step-1/\$(date +%Y-%m-%d).png"
$PY $C/templates/build_deck.py engagements/demo-chatgpt-101/deck.json engagements/demo-chatgpt-101/demo.pptx >/dev/null 2>&1
check "the new capture is in the built deck" "$PY -c \"
import zipfile,io;from PIL import Image
z=zipfile.ZipFile('engagements/demo-chatgpt-101/demo.pptx')
assert any(Image.open(io.BytesIO(z.read(n))).convert('RGB').getpixel((10,10))==(30,120,200) for n in z.namelist() if n.startswith('ppt/media/'))\""

echo "== updates"
out=$($PY $C/sources/update_check.py --days 7 2>&1)
if echo "$out" | grep -q "^0 flagged" && ! echo "$out" | grep -q INCOMPLETE; then ok "weekly check: nothing changed, no report needed"
elif ls $HOME/.aire-training/updates/*.md >/dev/null 2>&1; then ok "weekly check writes to the trainer's folder"
else bad "weekly check writes to the trainer's folder" "$(echo "$out"|tail -3)"; fi
out=$($PY $C/sources/update_check.py --deck engagements/demo-chatgpt-101/deck.json 2>&1 | head -1); echo "$out" | grep -q "demo-chatgpt-101" && ok "deck check" || bad "deck check" "$out"
check "confirm a fact and its parts" "$PY $C/sources/aire_local.py confirm chatgpt name.models --value 'TEST summary' --set by_plan.paid 'TEST paid name' --source 'on screen, test'"
$PY $C/templates/build_deck.py engagements/demo-chatgpt-101/deck.json engagements/demo-chatgpt-101/demo.pptx >/dev/null 2>&1
check "the confirmed fact is in the built deck" "$PY -c \"
import zipfile;z=zipfile.ZipFile('engagements/demo-chatgpt-101/demo.pptx')
assert any(b'TEST paid name' in z.read(n) for n in z.namelist() if n.startswith('ppt/slides/'))\""
check "status"  "$PY $C/sources/aire_local.py status | grep -q 'confirmed facts'"
check "export"  "$PY $C/sources/aire_local.py export $T/export.zip && test -s $T/export.zip"
check "import into a new session" "HOME=$T/home2 $PY $C/sources/aire_local.py import $T/export.zip && test -f $T/home2/.aire-training/facts/chatgpt.yaml"

echo "== Release notes read in the browser"
check "package records its version"      "test -f $C/RELEASE.yaml"
$PY $C/templates/build_deck.py $C/examples/sample-projects-claude-101/deck.json $T/rel.pptx > $T/rel.log 2>&1
check "every build says which version built it" "grep -q 'Course v' $T/rel.log"
TODAY=$($PY -c "import datetime;print(datetime.date.today().strftime('%B %-d, %Y'))")
printf '[{"type":"text","text":"[navigate] Navigated to x"},{"type":"text","text":"[get_page_text] Title: ChatGPT release notes\\nURL: x\\nSource element: <article>\\n---\\n%s\\nGPT-6.2, now in the chat tab\\nWe are rolling out GPT-6.2 for Business.\\n"}]' "$TODAY" > $T/page.json
check "a page saved by Chrome is taken in" "$PY $C/sources/update_check.py --use-page https://help.openai.com/en/articles/6825453-chatgpt-release-notes $T/page.json | grep -q 'kept 1 dated'"
check "pages list shows it as read"         "$PY $C/sources/update_check.py --pages | grep -A3 chatgpt | grep -q '\"read_in_browser\": \"[0-9]'"
$PY $C/sources/update_check.py --days 3 > $T/wk.log 2>&1
check "a model change flags the model fact" "grep -q 'name.models' $HOME/.aire-training/updates/*.md"
check "term list for a web fetch"           "$PY $C/sources/update_check.py --terms claude | grep -q since"

echo "== Safety"
check "nothing written into the installed skill" "test \$(find $SK -newer $T/start -type f | wc -l) -eq 0"
mkdir -p $T/bare && cp -r $SK/scripts $T/bare/ && chmod -R u+w $T/bare
out=$(cd /tmp && $PY $T/bare/scripts/check_spec.py $C/examples/sample-projects-claude-101/deck.json $C/examples/sample-projects-claude-101/client.md claude 101 2>&1 | tail -1)
echo "$out" | grep -q "could not find the course" && ok "missing course gives a plain message" || bad "missing course gives a plain message" "$out"

echo "== $pass passed, $fail failed ($($PY --version 2>&1))"
chmod -R u+w $T; rm -rf $T
[ $fail -eq 0 ]
