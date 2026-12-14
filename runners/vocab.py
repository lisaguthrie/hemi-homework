#!/usr/bin/env python3
"""Shared vocabulary resources: one canonical word list per lesson.

resources/vocab/{series}/lesson-{N}.json holds every lesson word with its senses
(definition + example) and its inflected forms. Built worksheets stay
self-contained HTML, so the data is *copied into* each worksheet's
`activityConfig` block - but the copy always comes from here, never from
re-reading the scan.

A worksheet's activityConfig has two vocabulary arrays:
  words[]        the current lesson's word list (word bank + tap-for-definition)
  reviewWords[]  words from EARLIER lessons that the exercise reuses (tap-for-
                 definition only; never shown in the word bank)

Commands
  ingest <html...>        Save the `words` of built worksheets into resources/
                          (creates lesson files; reports drift if one exists).
  lookup <word...>        Show a word's entries from every lesson (--json to paste).
  scan <html>             List earlier-lesson words that appear in a worksheet but
                          are not yet defined in it (review-word candidates).
  add-review <html> <w..> Add earlier-lesson words to the worksheet's reviewWords
                          and formPairs so they get tap-for-definition.
  sync <html...>          Rewrite a worksheet's words/reviewWords from resources/
                          (use after correcting a definition in one place).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOCAB_ROOT = ROOT / "resources" / "vocab"
DEFAULT_SERIES = "wordly-wise-book6"

CFG_RE = re.compile(
    r'(<script[^>]*id="activityConfig"[^>]*>)(.*?)(</script>)', re.S
)
WORDS_CONST_RE = re.compile(
    r"\bconst\s+(?:WORDS|wordEntries|entries|WORD_ENTRIES)\s*=\s*\["
)
FILE_LESSON_RE = re.compile(r"lesson-(\d+)")
SUFFIXES = "(?:s|es|d|ed|ing|ly|ness|ity)?"

# Words that read as ordinary English in a sentence; a match is reported with a
# caution so a human/model decides whether it is really the vocabulary sense.
SKIP_SCAN_KEYS = {"words", "reviewWords", "formPairs", "meta", "bank"}


# --------------------------------------------------------------------------- io
def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_cfg(html: str):
    m = CFG_RE.search(html)
    if not m:
        return None
    return json.loads(m.group(2))


def dump_cfg(cfg) -> str:
    return "\n" + json.dumps(cfg, indent=1, ensure_ascii=False) + "\n"


def extract_legacy_words(html: str):
    """Older worksheets: `const WORDS=[...]` (or entries/wordEntries) as inline JSON."""
    for m in WORDS_CONST_RE.finditer(html):
        words = _parse_array(html, m.end() - 1)
        if not words or not all(isinstance(w, dict) and "word" in w for w in words):
            continue
        if all("senses" in w for w in words):
            return words
        converted = [_from_paragraphs(w) for w in words]
        if all(converted):
            return converted
    return None


FORMS_CONST_RE = re.compile(r"const\s+FORMS\s*=\s*\{")


def extract_legacy_forms(html: str) -> dict:
    """`const FORMS={abbreviate:["abbreviate",...],...}` (unquoted JS keys) -> dict."""
    m = FORMS_CONST_RE.search(html)
    if not m:
        return {}
    start = m.end() - 1
    depth, in_str, esc = 0, False, False
    for i in range(start, len(html)):
        c = html[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                text = re.sub(r'([{,]\s*)([A-Za-z_]\w*)\s*:', r'\1"\2":', html[start : i + 1])
                try:
                    return json.loads(text)
                except json.JSONDecodeError:
                    return {}
    return {}


POS_SHORT = {"noun": "n", "verb": "v", "adjective": "adj", "adverb": "adv"}


def _from_paragraphs(entry: dict):
    """Lesson 4-style entry: paragraphs[{label:'form · pos [· num]', definition, example}]."""
    senses = []
    for para in entry.get("paragraphs", []):
        if "definition" not in para or "example" not in para:
            return None  # lesson 3-style single `text` blob: cannot split reliably
        parts = [x.strip() for x in para["label"].split("·")]
        if len(parts) < 2 or parts[1] not in POS_SHORT:
            return None
        senses.append({
            "form": parts[0],
            "pos": POS_SHORT[parts[1]],
            "num": parts[2] if len(parts) > 2 else "",
            "definition": para["definition"],
            "example": para["example"],
        })
    return {"word": entry["word"], "senses": senses} if senses else None


def _parse_array(html: str, start: int):
    depth = 0
    in_str = False
    esc = False
    for i in range(start, len(html)):
        c = html[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(html[start : i + 1])
                except json.JSONDecodeError:
                    return None
    return None


def lesson_number(path: Path, cfg) -> int | None:
    m = FILE_LESSON_RE.search(path.name)
    if m:
        return int(m.group(1))
    if cfg:
        label = (cfg.get("meta", {}).get("wordListLabel") or "") + " " + (
            cfg.get("meta", {}).get("lessonLabel") or ""
        )
        m = re.search(r"(\d+)", label)
        if m:
            return int(m.group(1))
    return None


def lesson_file(series: str, lesson: int) -> Path:
    return VOCAB_ROOT / series / f"lesson-{lesson:02d}.json"


def load_lessons(series: str) -> dict[int, dict]:
    out = {}
    for p in sorted((VOCAB_ROOT / series).glob("lesson-*.json")):
        data = json.loads(read_text(p))
        out[int(data["lesson"])] = data
    return out


# ----------------------------------------------------------------- word helpers
def entry_forms(entry: dict, form_pairs: dict | None = None) -> list[str]:
    forms = [entry["word"]]
    forms += [s["form"] for s in entry.get("senses", []) if s.get("form")]
    forms += (form_pairs or {}).get(entry["word"], [])
    forms += entry.get("forms", [])
    seen, out = set(), []
    for f in forms:
        k = f.lower()
        if k not in seen:
            seen.add(k)
            out.append(f)
    return out


def clean_entry(entry: dict) -> dict:
    """Entry as stored in resources (no per-worksheet bookkeeping)."""
    e = {k: v for k, v in entry.items() if k not in ("review", "fromLesson", "forms")}
    return e


def forms_regex(forms: list[str]) -> re.Pattern:
    parts = sorted({re.escape(f) for f in forms}, key=len, reverse=True)
    return re.compile(r"\b(?:" + "|".join(parts) + r")" + SUFFIXES + r"\b", re.I)


def walk_strings(node, key=None):
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for x in node:
            yield from walk_strings(x)
    elif isinstance(node, dict):
        for k, v in node.items():
            if k in SKIP_SCAN_KEYS:
                continue
            yield from walk_strings(v)


def _array_end(text: str, start: int) -> int:
    """Index just past the `]` that closes the array opening at text[start]."""
    depth, in_str, esc = 0, False, False
    for i in range(start, len(text)):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return i + 1
    raise ValueError("unbalanced array")


def set_array(html: str, key: str, review: list, after: str = "words") -> str:
    """Write a top-level array into the activityConfig text without reformatting
    the rest of the block (keeps diffs small). Empty list removes the key."""
    m = CFG_RE.search(html)
    block = m.group(2)
    rendered = json.dumps(review, indent=1, ensure_ascii=False).replace("\n", "\n ")
    existing = re.search(r'(?m)^ "' + re.escape(key) + r'"\s*:\s*\[', block)
    if existing:
        a = existing.end() - 1
        b = _array_end(block, a)
        if review:
            block = block[:a] + rendered + block[b:]
        else:  # remove the whole key (and its leading comma/newline)
            start = block.rfind(",", 0, existing.start())
            block = block[:start] + block[b:]
    elif review:
        w = re.search(r'(?m)^ "' + re.escape(after) + r'"\s*:\s*\[', block)
        if not w:
            raise ValueError(f"no top-level {after}[] to anchor {key} after")
        end = _array_end(block, w.end() - 1)
        block = block[:end] + f',\n "{key}": ' + rendered + block[end:]
    return html[: m.start(2)] + block + html[m.end(2) :]


# --------------------------------------------------------------------- commands
def cmd_ingest(args) -> int:
    by_lesson: dict[int, list] = {}
    for f in args.files:
        path = Path(f)
        html = read_text(path)
        cfg = load_cfg(html)
        words = (cfg or {}).get("words") if cfg else None
        if words is None:
            words = extract_legacy_words(html)
        if not words:
            continue
        n = lesson_number(path, cfg)
        if n is None:
            print(f"skip {path.name}: cannot tell which lesson it is")
            continue
        label = re.search(r"\d+", (cfg or {}).get("meta", {}).get("lessonLabel") or "")
        formpairs = (cfg or {}).get("formPairs") or {}
        if label and int(label.group(0)) != n:
            legacy = extract_legacy_words(html)
            if not legacy:
                print(f"skip {path.name}: filename says lesson {n} but meta.lessonLabel says "
                      f"{cfg['meta']['lessonLabel']} and there is no inline WORDS to fall back on")
                continue
            print(f"note {path.name}: its activityConfig block is stale (says {cfg['meta']['lessonLabel']}); "
                  "using the inline `const WORDS` / `const FORMS` the page actually runs on")
            words, formpairs = legacy, extract_legacy_forms(html)
        by_lesson.setdefault(n, []).append((path, words, formpairs))

    for n, items in sorted(by_lesson.items()):
        items.sort(key=lambda t: t[0].name)  # filename starts with the date: last = newest
        merged: dict[str, dict] = {}
        pairs: dict[str, list] = {}
        drift = []
        odd = []
        newest = {w["word"] for w in items[-1][1]}
        for path, words, fp in items:
            for w in words:
                entry = clean_entry(w)
                key = entry["word"]
                if key not in newest:
                    odd.append((key, path.name))
                    continue  # the newest file defines which words the lesson has
                if key in merged and merged[key] != entry:
                    drift.append((key, path.name))
                merged[key] = entry  # newest wins
            for k, v in fp.items():
                if k not in newest:
                    continue
                have = pairs.setdefault(k, [])
                have += [x for x in v if x not in have]
        target = lesson_file(args.series, n)
        record = {
            "series": args.series,
            "lesson": n,
            "wordListLabel": f"Word List {n}",
            "words": list(merged.values()),
        }
        if pairs:
            record["formPairs"] = pairs
        if target.exists() and not args.force:
            old = json.loads(read_text(target))
            changed = [
                w["word"]
                for w in record["words"]
                if w not in old["words"]
            ]
            print(
                f"lesson {n}: {target.relative_to(ROOT)} already exists - "
                + (f"{len(changed)} word(s) differ in worksheets: {', '.join(changed)}" if changed else "worksheets match")
                + (" (use --force to overwrite, or `sync` to push resource -> worksheet)" if changed else "")
            )
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        msg = f"lesson {n}: wrote {target.relative_to(ROOT)} ({len(record['words'])} words from {len(items)} file(s))"
        if drift:
            uniq = sorted({d[0] for d in drift})
            msg += f"\n   ! definitions differed between parts for: {', '.join(uniq)} (newest kept)"
        print(msg)
    return 0


def find_entries(lessons: dict[int, dict], word: str, before: int | None = None):
    needle = word.lower()
    for n, data in sorted(lessons.items()):
        if before is not None and n >= before:
            continue
        fp = data.get("formPairs", {})
        for e in data["words"]:
            if needle in [f.lower() for f in entry_forms(e, fp)]:
                yield n, e, entry_forms(e, fp)


def cmd_lookup(args) -> int:
    lessons = load_lessons(args.series)
    rc = 0
    for w in args.words:
        hits = list(find_entries(lessons, w, args.before))
        if not hits:
            print(f"{w}: not found in resources/vocab/{args.series}")
            rc = 1
            continue
        for n, e, _ in hits:
            if args.json:
                print(json.dumps({**e, "review": True, "fromLesson": n}, ensure_ascii=False))
            else:
                print(f"{e['word']}  (Lesson {n})")
                for s in e["senses"]:
                    num = f" {s['num']}" if s.get("num") else ""
                    print(f"  {s['form']} [{s['pos']}{num}] {s['definition']}  e.g. {s['example']}")
    return rc


def scan_candidates(cfg: dict, current: int, lessons: dict[int, dict]):
    have = {w["word"] for w in cfg.get("words", [])} | {
        w["word"] for w in cfg.get("reviewWords", [])
    }
    texts = list(walk_strings(cfg))
    found = []
    for n, data in sorted(lessons.items()):
        if n >= current:
            continue
        fp = data.get("formPairs", {})
        for e in data["words"]:
            if e["word"] in have:
                continue
            rx = forms_regex(entry_forms(e, fp))
            hits = []
            for t in texts:
                for m in rx.finditer(t):
                    s = max(0, m.start() - 35)
                    hits.append((m.group(0), t[s : m.end() + 35].replace("\n", " ")))
            if hits:
                found.append((n, e, hits))
    return found


def cmd_scan(args) -> int:
    path = Path(args.html)
    html = read_text(path)
    cfg = load_cfg(html)
    if not cfg:
        print("no activityConfig block in this file")
        return 1
    current = args.lesson or lesson_number(path, cfg)
    lessons = load_lessons(args.series)
    found = scan_candidates(cfg, current, lessons)
    if not found:
        print(f"No earlier-lesson words (lessons < {current}) found outside words/reviewWords.")
        return 0
    print(f"Earlier-lesson words appearing in {path.name} (lesson {current}); review each in context:")
    for n, e, hits in found:
        surfaces = sorted({h[0] for h in hits}, key=str.lower)
        print(f"- {e['word']} (Lesson {n}) x{len(hits)}  [{', '.join(surfaces)}]")
        for _, ctx in hits[:3]:
            print(f"    ...{ctx}...")
    print("\nAdd the ones that are really the vocabulary word:\n"
          f"  python runners/vocab.py add-review \"{args.html}\" <word> [<word>...]")
    return 0


def cmd_add_review(args) -> int:
    path = Path(args.html)
    html = read_text(path)
    m = CFG_RE.search(html)
    cfg = json.loads(m.group(2)) if m else None
    if not cfg:
        print("no activityConfig block in this file")
        return 1
    current = args.lesson or lesson_number(path, cfg)
    lessons = load_lessons(args.series)
    texts = list(walk_strings(cfg))
    review = cfg.setdefault("reviewWords", [])
    have = {w["word"] for w in cfg.get("words", [])} | {w["word"] for w in review}
    rc = 0
    for w in args.words:
        hits = list(find_entries(lessons, w, current))
        if not hits:
            print(f"{w}: no earlier lesson has it")
            rc = 1
            continue
        n, e, forms = hits[-1]  # most recent lesson that defines it
        if e["word"] in have:
            print(f"{e['word']}: already in worksheet")
            continue
        rx = forms_regex(forms)
        surfaces = {m2.group(0) for t in texts for m2 in rx.finditer(t)}
        allforms = list(dict.fromkeys(forms + sorted(surfaces, key=str.lower)))
        review.append({**clean_entry(e), "review": True, "fromLesson": n, "forms": allforms})
        have.add(e["word"])
        print(f"{e['word']}: added from Lesson {n} (forms: {', '.join(allforms)})")
    new = set_array(html, "reviewWords", review)
    if new != html and not args.dry_run:
        path.write_text(new, encoding="utf-8")
    return rc


def cmd_sync(args) -> int:
    lessons = load_lessons(args.series)
    for f in args.files:
        path = Path(f)
        html = read_text(path)
        m = CFG_RE.search(html)
        cfg = json.loads(m.group(2)) if m else None
        if not cfg:
            print(f"{path.name}: no activityConfig block")
            continue
        n = lesson_number(path, cfg)
        data = lessons.get(n)
        new = html
        changes = []
        if data and "words" in cfg and cfg["words"] != data["words"]:
            new = set_array(new, "words", data["words"], after="meta")
            changes.append("words")
        if cfg.get("reviewWords"):
            new_review = []
            for old in cfg["reviewWords"]:
                hits = list(find_entries(lessons, old["word"], n))
                if hits:
                    ln, e, _ = hits[-1]
                    forms = list(dict.fromkeys(old.get("forms", []) + entry_forms(e)))
                    new_review.append({**clean_entry(e), "review": True, "fromLesson": ln, "forms": forms})
                else:
                    new_review.append(old)
            if new_review != cfg["reviewWords"]:
                new = set_array(new, "reviewWords", new_review)
                changes.append("reviewWords")
        if not changes:
            print(f"{path.name}: already in sync")
            continue
        if not args.dry_run:
            path.write_text(new, encoding="utf-8")
        print(f"{path.name}: updated {', '.join(changes)}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--series", default=DEFAULT_SERIES)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("ingest")
    p.add_argument("files", nargs="+")
    p.add_argument("--force", action="store_true", help="overwrite existing lesson files")
    p.set_defaults(fn=cmd_ingest)

    p = sub.add_parser("lookup")
    p.add_argument("words", nargs="+")
    p.add_argument("--before", type=int, help="only lessons before this one")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_lookup)

    p = sub.add_parser("scan")
    p.add_argument("html")
    p.add_argument("--lesson", type=int)
    p.set_defaults(fn=cmd_scan)

    p = sub.add_parser("add-review")
    p.add_argument("html")
    p.add_argument("words", nargs="+")
    p.add_argument("--lesson", type=int)
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=cmd_add_review)

    p = sub.add_parser("sync")
    p.add_argument("files", nargs="+")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=cmd_sync)

    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
