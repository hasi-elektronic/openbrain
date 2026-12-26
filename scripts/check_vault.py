#!/usr/bin/env python3
"""Check the vault layout, frontmatter, links and privacy boundaries.

Read-only. Exit code 1 if any error is found.

Usage:
    python3 scripts/check_vault.py [--root PATH]
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys
import unicodedata

ALLOWED_TOP = {
    "00 Inbox", "Notes", "Sources", "Daily", "Categories", "Projects", "Templates",
    "Attachments", "assets", "Archive", "Handoffs", "Private", "docs", "scripts", "templates",
    "tests", ".github", ".git", ".obsidian",
}
NOTE_DIRS = ("00 Inbox", "Notes", "Sources", "Daily")
CHECKED_FM_DIRS = NOTE_DIRS + ("Categories", "Projects")
REQUIRED = ("title", "date", "categories", "owner")
SKIP_LINK_CHECK_DIRS = ("Archive", "Templates", "Private")

WIKILINK = re.compile(r"!?\[\[([^\]]+)\]\]")
MDLINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FENCE = re.compile(r"^\s*(```|~~~)")


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def frontmatter(text: str) -> dict | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    data: dict = {}
    key = None
    for line in lines[1:]:
        if line.strip() == "---":
            return data
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)$", line)
        if m:
            key = m.group(1)
            value = m.group(2).strip()
            data[key] = [] if value == "" else value.strip("\"'")
        elif key and line.strip().startswith("- "):
            if not isinstance(data.get(key), list):
                data[key] = []
            data[key].append(line.strip()[2:].strip().strip("\"'"))
    return None


def all_files(root: pathlib.Path) -> list[pathlib.Path]:
    out = []
    for p in root.rglob("*"):
        rel = p.relative_to(root)
        if rel.parts and rel.parts[0] in {".git", ".obsidian"}:
            continue
        if p.is_file():
            out.append(p)
    return out


def is_private(rel: pathlib.PurePath) -> bool:
    return bool(rel.parts) and rel.parts[0] == "Private"


class Index:
    def __init__(self, root: pathlib.Path, files: list[pathlib.Path]):
        self.paths: set[str] = set()
        self.by_name: dict[str, list[str]] = {}
        for f in files:
            rel = nfc(f.relative_to(root).as_posix())
            self.paths.add(rel)
            stem = nfc(f.stem) if f.suffix in {".md", ".base"} else nfc(f.name)
            self.by_name.setdefault(stem.lower(), []).append(rel)
            if f.suffix == ".md" and not rel.startswith("Private/"):
                fm = frontmatter(f.read_text(encoding="utf-8", errors="replace")) or {}
                aliases = fm.get("aliases", [])
                if isinstance(aliases, str):
                    aliases = [aliases]
                for a in aliases:
                    self.by_name.setdefault(nfc(a).lower(), []).append(rel)

    def resolve(self, target: str, source: pathlib.PurePath) -> str | None:
        t = nfc(target.split("|", 1)[0].split("#", 1)[0].strip())
        if not t:
            return "self"
        if "/" in t:
            for cand in (t, t + ".md", t + ".base"):
                if cand in self.paths:
                    return cand
            base = pathlib.PurePosixPath(source.parent.as_posix())
            joined = pathlib.PurePosixPath(base, t)
            parts: list[str] = []
            for part in joined.parts:
                if part == "..":
                    if parts:
                        parts.pop()
                elif part != ".":
                    parts.append(part)
            norm = "/".join(parts)
            for cand in (norm, norm + ".md", norm + ".base"):
                if cand in self.paths:
                    return cand
            return None
        name = t
        for ext in (".md", ".base"):
            if name.endswith(ext):
                name = name[: -len(ext)]
        hits = self.by_name.get(name.lower())
        return hits[0] if hits else None


def strip_code(text: str) -> str:
    out = []
    in_fence = False
    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        out.append(re.sub(r"`[^`\n]*`", "", line))
    return "\n".join(out)


def run(root: pathlib.Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    files = all_files(root)

    for entry in sorted(root.iterdir()):
        if entry.name.startswith("."):
            continue
        if entry.is_dir() and entry.name not in ALLOWED_TOP:
            errors.append(f"Unexpected top-level folder: {entry.name}/")
        if entry.name == "Private" and entry.is_symlink():
            errors.append("Private/ must not be a symlink")

    index = Index(root, files)

    for f in files:
        rel = f.relative_to(root)
        rels = rel.as_posix()
        if f.suffix != ".md" or is_private(rel):
            continue
        top = rel.parts[0] if len(rel.parts) > 1 else ""
        text = f.read_text(encoding="utf-8", errors="replace")

        if top in CHECKED_FM_DIRS or rels == "Home.md":
            fm = frontmatter(text)
            if fm is None:
                errors.append(f"{rels}: missing or unclosed frontmatter")
            else:
                for k in REQUIRED:
                    if k not in fm or fm[k] in ("", []):
                        errors.append(f"{rels}: frontmatter field '{k}' is missing or empty")
                d = fm.get("date")
                if isinstance(d, str) and d and not DATE.match(d):
                    errors.append(f"{rels}: date '{d}' is not YYYY-MM-DD")
                cats = fm.get("categories", [])
                if isinstance(cats, str):
                    cats = [cats]
                for c in cats:
                    if "Categories/" not in c:
                        warnings.append(f"{rels}: category '{c}' does not point into Categories/")

        if top in SKIP_LINK_CHECK_DIRS:
            continue
        body = strip_code(text)
        for m in WIKILINK.finditer(body):
            target = m.group(1)
            clean = target.split("|", 1)[0].strip()
            if clean.startswith("Private/") or "/Private/" in clean:
                errors.append(f"{rels}: link [[{clean}]] points into Private/")
                continue
            hit = index.resolve(target, rel)
            if hit is None:
                errors.append(f"{rels}: broken link [[{clean}]]")
            elif hit.startswith("Private/"):
                errors.append(f"{rels}: link [[{clean}]] points into Private/")
        for m in MDLINK.finditer(body):
            href = m.group(1)
            if re.match(r"^[a-z]+:", href) or href.startswith("#"):
                continue
            href = href.split("#", 1)[0]
            if "Private/" in href:
                errors.append(f"{rels}: link ({href}) points into Private/")
                continue
            if not (f.parent / href).exists() and not (root / href).exists():
                errors.append(f"{rels}: broken link ({href})")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    args = ap.parse_args(argv)
    errors, warnings = run(pathlib.Path(args.root).resolve())
    for w in warnings:
        print("WARNING", w)
    for e in errors:
        print("ERROR  ", e)
    print(f"check_vault: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
