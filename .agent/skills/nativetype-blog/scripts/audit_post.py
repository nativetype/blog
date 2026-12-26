#!/usr/bin/env python3
"""Audit a Nativetype blog post for frontmatter, thumbnail sync, structure, and stop-slop compliance."""

import os
import re
import sys

REQUIRED_KEYS = ["title", "date", "last_modified_at", "excerpt", "categories", "published", "thumbnail"]
ALLOWED_CATEGORIES = {"scripts", "learning", "tech", "community"}
THUMB_PREFIX = "https://nativetype.com/blog/images/"

BANNED_PHRASES = [
    r"here's\b", r"not just", r"isn't just", r"more than just", r"not only",
    r"let's\b", r"in this (guide|post|article)", r"in conclusion", r"to summarize",
    r"leverage", r"utilize", r"seamless", r"robust", r"unlock", r"game.?changer",
    r"comprehensive", r"ultimate", r"whether you", r"i've seen", r"i remember",
    r"the truth is", r"the reality is", r"it turns out", r"make no mistake",
    r"let that sink in", r"deep dive", r"journey", r"empower", r"optimize",
    r"streamline", r"paradigm", r"holistic", r"synergy", r"at the end of the day",
    r"in today's", r"it's important to note", r"it's worth noting",
    r"note that", r"of course", r"needless to say", r"full stop", r"period\.",
    r"doesn't mean", r"stops being", r"starts being", r"not because", r"\bsecret\b",
]


def strip_quotes(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
        return val[1:-1]
    return val


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 audit_post.py <path-to-post.md>")
        return 2

    post_path = os.path.abspath(sys.argv[1])
    if not os.path.isfile(post_path):
        print(f"ERROR: File not found: {post_path}")
        return 2

    # Locate workspace root (directory containing the post, or fallback to cwd)
    workspace_root = os.path.dirname(post_path)

    with open(post_path, "r", encoding="utf-8") as f:
        text = f.read()

    parts = text.split("---", 2)
    if len(parts) < 3 or text.lstrip() != text or not text.startswith("---"):
        print("ERROR: Missing or malformed YAML frontmatter delimiters (---)")
        return 1

    fm, body = parts[1], parts[2]
    errors = 0
    warnings = 0

    print(f"=== AUDIT: {os.path.basename(post_path)} ===")

    # 1. Frontmatter keys & thumbnail convention
    print("\n[1] Frontmatter & Thumbnail")
    fm_vals = {}
    for k in REQUIRED_KEYS:
        m = re.search(rf"^{k}:\s*(.*)$", fm, re.M)
        if not m or not strip_quotes(m.group(1)):
            print(f"  ERROR: missing or empty '{k}'")
            errors += 1
        else:
            fm_vals[k] = m.group(1).strip()

    # Validate categories subset
    if "categories" in fm_vals:
        cats = re.findall(r"""['"]([^'"]+)['"]""", fm_vals["categories"])
        unknown = [c for c in cats if c not in ALLOWED_CATEGORIES]
        if unknown:
            print(f"  WARN: non-standard categories {unknown} (expected subset of {sorted(ALLOWED_CATEGORIES)})")
            warnings += 1

    # Validate thumbnail URL and file existence under images/
    if "thumbnail" in fm_vals:
        thumb_url = strip_quotes(fm_vals["thumbnail"])
        if not thumb_url.startswith(THUMB_PREFIX):
            print(f"  ERROR: thumbnail must start with '{THUMB_PREFIX}', got: {thumb_url}")
            errors += 1
        else:
            filename = thumb_url[len(THUMB_PREFIX):]
            if not filename or "/" in filename:
                print(f"  ERROR: invalid thumbnail filename in URL: {thumb_url}")
                errors += 1
            else:
                local_img = os.path.join(workspace_root, "images", filename)
                if os.path.isfile(local_img):
                    print(f"  OK: thumbnail matches images/{filename}")
                else:
                    print(f"  ERROR: thumbnail file missing at {local_img}")
                    errors += 1
                root_dup = os.path.join(workspace_root, filename)
                if os.path.isfile(root_dup):
                    print(f"  WARN: stray duplicate image found in root: {root_dup}")
                    warnings += 1

    # 2. Headings
    print("\n[2] Heading Hierarchy")
    prev_level = 1
    heading_errors = 0
    for line in body.splitlines():
        m = re.match(r"^(#+)\s+(.*)$", line)
        if m:
            lvl = len(m.group(1))
            if lvl == 1:
                print(f"  ERROR: H1 inside body: {m.group(2)}")
                errors += 1
                heading_errors += 1
            elif lvl > prev_level + 1:
                print(f"  ERROR: skipped heading level H{prev_level}->H{lvl}: {m.group(2)}")
                errors += 1
                heading_errors += 1
            prev_level = lvl
    if heading_errors == 0:
        print("  OK: valid H2/H3 hierarchy")

    # Prepare clean prose (strip URLs, HTML tags, markdown link targets)
    prose = re.sub(r"https?://\S+", "", body)
    prose = re.sub(r"<[^>]+>", "", prose)
    prose_clean = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", prose)

    # 3. Punctuation
    print("\n[3] Punctuation")
    for label, pat in [("em_dash", "—"), ("ellipsis", r"\.\.\.|…"), ("exclamation", "!")]:
        hits = re.findall(pat, body)
        if hits:
            print(f"  ERROR: {label} count={len(hits)}")
            errors += 1
    if not (re.search("—", body) or re.search(r"\.\.\.|…", body) or "!" in body):
        print("  OK: 0 em dashes, 0 ellipses, 0 exclamation marks")

    # 4. Banned phrases
    print("\n[4] Banned Phrases")
    banned_found = []
    for pat in BANNED_PHRASES:
        hits = re.findall(pat, prose_clean, re.I)
        if hits:
            banned_found.append((pat, hits))
    if banned_found:
        for pat, hits in banned_found:
            print(f"  ERROR: banned pattern [{pat}] -> {hits}")
            errors += 1
    else:
        print("  OK: 0 banned phrases")

    # 5. Adverbs & fillers
    print("\n[5] -ly Words & Fillers")
    ly_words = re.findall(r"\b[A-Za-z]+ly\b", prose_clean, re.I)
    fillers = re.findall(
        r"\b(really|just|very|actually|simply|basically|literally|honestly|genuinely|quite|rather|somewhat|perhaps|maybe)\b",
        prose_clean,
        re.I,
    )
    if ly_words:
        print(f"  ERROR: -ly words -> {ly_words}")
        errors += 1
    if fillers:
        print(f"  ERROR: fillers -> {fillers}")
        errors += 1
    if not ly_words and not fillers:
        print("  OK: 0 -ly words, 0 fillers")

    # 6. Lazy extremes
    print("\n[6] Lazy Extremes")
    extremes = re.findall(
        r"\b(every|always|never|everyone|everybody|nobody|everything|nothing)\b",
        prose_clean,
        re.I,
    )
    if extremes:
        print(f"  ERROR: lazy extremes -> {extremes}")
        errors += 1
    else:
        print("  OK: 0 lazy extremes")

    # 7. Wh- / So / Look starters (including bullets)
    print("\n[7] Sentence Starters (incl. bullets)")
    starters = []
    for ln in prose_clean.splitlines():
        s = re.sub(r"^\s*([-*]|\d+\.)\s+", "", ln).strip()
        if not s or s.startswith("#") or s.startswith("|"):
            continue
        for sent in re.split(r"(?<=[.!?])\s+", s):
            if re.match(r"^(What|When|Where|Which|Who|Why|How|So,|Look,)\b", sent):
                starters.append(sent[:90])
    if starters:
        for s in starters:
            print(f"  ERROR: starter -> {s}")
            errors += 1
    else:
        print("  OK: 0 Wh-/So,/Look, starters")

    # 8. Passive voice candidates
    print("\n[8] Passive Voice Candidates")
    passives = re.findall(
        r"\b(is|are|was|were|be|been|being)\s+([a-z]+ed|built|made|written|seen|shown|done|given|taken|placed|grouped|saved|designed|used|known|found|held|put|set)\b",
        prose_clean,
        re.I,
    )
    if passives:
        print(f"  ERROR: passive candidates -> {passives}")
        errors += 1
    else:
        print("  OK: 0 passive voice candidates")

    # 9. Binary contrasts
    print("\n[9] Binary Contrasts")
    bc = [
        m.group(0).strip()
        for m in re.finditer(r"[^.\n]*\b(isn't|aren't|not a |not the |not about )\b[^.\n]*", prose_clean, re.I)
    ]
    if bc:
        for item in bc:
            print(f"  WARN: review contrast -> {item}")
            warnings += 1
    else:
        print("  OK: 0 binary contrasts")

    # 10. URLs, word count, pronoun balance, long sentences/paragraphs
    print("\n[10] Readability & Links")
    urls = sorted(set(re.findall(r"https?://[^\s)\">]+", body)))
    print(f"  URLs ({len(urls)}):")
    for u in urls:
        print(f"    - {u}")

    you_ct = len(re.findall(r"\b(you|your|yours|yourself)\b", prose_clean, re.I))
    we_ct = len(re.findall(r"\b(i|me|my|mine|we|us|our|ours)\b", prose_clean, re.I))
    words = len(re.findall(r"\S+", prose_clean))
    print(f"  Words: {words} | you/your: {you_ct} | I/we/our (raw regex): {we_ct}")

    long_s = []
    for ln in prose_clean.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("|"):
            continue
        for sent in re.split(r"(?<=[.!?])\s+", s):
            if len(sent) > 150:
                long_s.append((len(sent), sent[:100]))
    if long_s:
        print(f"  WARN: {len(long_s)} sentence(s) >150 chars:")
        for n, preview in long_s:
            print(f"    ({n}c) {preview}...")
        warnings += len(long_s)

    long_p = [
        len(ln.split())
        for ln in prose_clean.splitlines()
        if ln.strip() and not ln.strip().startswith(("#", "|")) and len(ln.split()) > 65
    ]
    if long_p:
        print(f"  WARN: {len(long_p)} paragraph(s) >65 words: {long_p}")
        warnings += len(long_p)

    print(f"\n=== RESULT: {'PASS' if errors == 0 else 'FAIL'} (errors={errors}, warnings={warnings}) ===")
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
