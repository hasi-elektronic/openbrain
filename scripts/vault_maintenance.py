#!/usr/bin/env python3
"""Weekly vault maintenance report.

Read-only by default: prints the report. With --report, writes one report note
to "00 Inbox/YYYY-MM-DD Vault maintenance.md". Never edits other notes.
Private/ is never read.

Checks:
  - broken links (outside Archive/ and Templates/)
  - notes without incoming links and without categories (Notes/, Sources/)
  - notes older than 180 days (Notes/, Sources/)
  - inbox notes older than 7 days
  - duplicate or near-duplicate titles and aliases (Notes/, Sources/)

Usage:
    python3 scripts/vault_maintenance.py [--root PATH] [--today YYYY-MM-DD] [--report]
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import pathlib
import re
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_vault import Index, WIKILINK, all_files, frontmatter, nfc, strip_code  # noqa: E402

STALE_DAYS = 180
INBOX_DAYS = 7
SIMILAR = 0.85
LINK_DIRS_SKIP = ("Archive", "Templates", "Private")


def fold(s: str) -> str:
    s = nfc(s).casefold()
    s = s.replace("ı", "i")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_date(value) -> dt.date | None:
    if not isinstance(value, str):
        return None
    try:
        return dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def collect(root: pathlib.Path):
    notes = {}
    for f in all_files(root):
        rel = f.relative_to(root)
        if f.suffix != ".md" or (rel.parts and rel.parts[0] == "Private"):
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        notes[rel.as_posix()] = (text, frontmatter(text) or {})
    return notes


def build(root: pathlib.Path, today: dt.date) -> str:
    notes = collect(root)
    files = [f for f in all_files(root)]
    index = Index(root, files)

    incoming: dict[str, int] = {p: 0 for p in notes}
    broken: list[str] = []
    for rels, (text, _) in notes.items():
        top = rels.split("/", 1)[0] if "/" in rels else ""
        if top in LINK_DIRS_SKIP:
            continue
        for m in WIKILINK.finditer(strip_code(text)):
            hit = index.resolve(m.group(1), pathlib.PurePath(rels))
            clean = m.group(1).split("|", 1)[0].strip()
            if hit is None:
                broken.append(f"{rels} -> [[{clean}]]")
            elif hit in incoming and hit != rels:
                incoming[hit] += 1

    orphans, stale, old_inbox = [], [], []
    for rels, (_, fm) in sorted(notes.items()):
        top = rels.split("/", 1)[0] if "/" in rels else ""
        if top in ("Notes", "Sources"):
            cats = fm.get("categories") or []
            if incoming.get(rels, 0) == 0 and not cats:
                orphans.append(rels)
            d = parse_date(fm.get("updated")) or parse_date(fm.get("date"))
            if d and (today - d).days > STALE_DAYS:
                stale.append(f"{rels} ({d.isoformat()}, {(today - d).days} days)")
        if top == "00 Inbox":
            d = parse_date(fm.get("date"))
            if d and (today - d).days > INBOX_DAYS:
                old_inbox.append(f"{rels} ({d.isoformat()}, {(today - d).days} days)")

    names: list[tuple[str, str]] = []
    for rels, (_, fm) in sorted(notes.items()):
        top = rels.split("/", 1)[0] if "/" in rels else ""
        if top not in ("Notes", "Sources"):
            continue
        names.append((fold(pathlib.PurePath(rels).stem), rels))
        aliases = fm.get("aliases") or []
        if isinstance(aliases, str):
            aliases = [aliases]
        for a in aliases:
            names.append((fold(a), rels))
    dups: list[str] = []
    seen: set[tuple[str, str]] = set()
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, pa = names[i]
            b, pb = names[j]
            if pa == pb or not a or not b:
                continue
            ratio = 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()
            if ratio >= SIMILAR:
                key = tuple(sorted((pa, pb)))
                if key not in seen:
                    seen.add(key)
                    kind = "same" if ratio == 1.0 else f"similar {ratio:.2f}"
                    dups.append(f"{key[0]} <-> {key[1]} ({kind})")

    def section(title: str, items: list[str]) -> list[str]:
        out = [f"## {title}", ""]
        out += [f"- {x}" for x in items] if items else ["- none"]
        out.append("")
        return out

    lines = [
        "---",
        'title: "Vault maintenance"',
        f"date: {today.isoformat()}",
        "type: report",
        "categories:",
        '  - "[[Categories/Knowledge|Knowledge]]"',
        'owner: "Owner"',
        "tags: [maintenance, report]",
        "---",
        "",
        f"# Vault maintenance {today.isoformat()}",
        "",
        "Generated by scripts/vault_maintenance.py. Suggestions only; no note was changed.",
        "",
    ]
    lines += section("Broken links", sorted(broken))
    lines += section("Notes without incoming links and without categories", orphans)
    lines += section(f"Notes older than {STALE_DAYS} days", stale)
    lines += section(f"Inbox notes older than {INBOX_DAYS} days", old_inbox)
    lines += section("Duplicate or near-duplicate titles and aliases", sorted(dups))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    ap.add_argument("--today", default=None, help="Override today's date (YYYY-MM-DD)")
    ap.add_argument("--report", action="store_true", help="Write the report into 00 Inbox/")
    args = ap.parse_args(argv)
    root = pathlib.Path(args.root).resolve()
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    report = build(root, today)
    print(report)
    if args.report:
        out = root / "00 Inbox" / f"{today.isoformat()} Vault maintenance.md"
        out.write_text(report + "\n", encoding="utf-8")
        print(f"\nWrote {out.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
