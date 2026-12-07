"""Compare a new deck.json with a reference one (acceptance test 1 in docs/skill-brief.md).

    python compare_spec.py <new deck.json> <reference deck.json>

Reports: section order, prompt ids, screenshot ids, slide count, and any prompt whose text differs.
Exit code 0 when sections, prompts and screenshots match and the slide count is within 2.
"""
import json, sys


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)["slides"]


def sections(slides):
    return [s.get("headline") for s in slides if s.get("layout") == "section"]


def prompts(slides):
    return {s.get("label"): s.get("full_prompt") or s.get("prompt") for s in slides if s.get("layout") == "prompt"}


def shots(slides):
    return [s.get("screenshot") for s in slides if s.get("screenshot")]


def main(new_path, ref_path):
    new, ref = load(new_path), load(ref_path)
    ok = True

    a, b = sections(new), sections(ref)
    print(f"sections: {'same' if a == b else 'DIFFERENT'} ({len(a)} vs {len(b)})")
    if a != b:
        ok = False
        print("  new:", a)
        print("  ref:", b)

    pa, pb = prompts(new), prompts(ref)
    missing, extra = sorted(set(pb) - set(pa)), sorted(set(pa) - set(pb))
    changed = sorted(k for k in set(pa) & set(pb) if (pa[k] or "").strip() != (pb[k] or "").strip())
    print(f"prompts: {len(pa)} vs {len(pb)}; missing {missing}; extra {extra}; text differs {changed}")
    if missing or extra:
        ok = False

    sa, sb = shots(new), shots(ref)
    print(f"screenshots: {'same order' if sa == sb else 'DIFFERENT'}; missing {sorted(set(sb) - set(sa))}; extra {sorted(set(sa) - set(sb))}")
    if set(sa) != set(sb):
        ok = False

    diff = len(new) - len(ref)
    print(f"slides: {len(new)} vs {len(ref)} ({diff:+d})")
    if abs(diff) > 2:
        ok = False

    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
