#!/usr/bin/env python3
"""Find the latest status note in Notes/ and 00 Inbox/.

A status note is a Markdown file directly in one of those two folders whose
name is Status - YYYY-MM-DD.md or Status - YYYY-MM-DD-N.md, whose frontmatter
has type: status, and whose frontmatter date matches the file name.

Read-only. Never reads Private/. Exit code 1 if status notes conflict, tie,
or cannot be read. Prints the vault-relative path of the latest note, or
"none" if no status note exists.

Usage:
    python3 scripts/find_latest_status.py [--root PATH]
"""
from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_vault import frontmatter  # noqa: E402

STATUS_DIRS = ("Notes", "00 Inbox")
STATUS_NAME = re.compile(
    r"^Status - (?P<date>\d{4}-\d{2}-\d{2})(?:-(?P<n>[1-9]\d*))?\.md$"
)


def parse_name(name: str) -> tuple[dt.date, int] | None:
    match = STATUS_NAME.match(name)
    if not match:
        return None
    try:
        date = dt.date.fromisoformat(match.group("date"))
    except ValueError:
        return None
    suffix = match.group("n")
    if suffix is None:
        return date, 1
    number = int(suffix)
    if number < 2:
        return None
    return date, number


def is_within(path: pathlib.Path, folder: pathlib.Path) -> bool:
    try:
        path.resolve().relative_to(folder.resolve())
        return True
    except ValueError:
        return False


def read_status_candidate(
    path: pathlib.Path, folder: pathlib.Path
) -> tuple[str, bytes, dict] | str | None:
    """Return (kind, bytes, frontmatter), an error string, or None to ignore."""
    if not path.is_file() or path.suffix != ".md":
        return None
    parsed = parse_name(path.name)
    if parsed is None:
        return None
    if path.is_symlink() and not is_within(path, folder):
        return f"{folder.name}/{path.name}: status note path escapes {folder.name}/"
    try:
        raw = path.read_bytes()
        text = raw.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return f"{folder.name}/{path.name}: status note cannot be read ({exc})"
    fm = frontmatter(text)
    if not fm or fm.get("type") != "status":
        return None
    date_value = fm.get("date")
    if not isinstance(date_value, str) or date_value != parsed[0].isoformat():
        return (
            f"{folder.name}/{path.name}: status note date is missing or does not "
            "match the file name"
        )
    return "status", raw, fm


def collect(root: pathlib.Path) -> tuple[dict[str, dict], list[str]]:
    found: dict[str, dict] = {}
    errors: list[str] = []
    for dirname in STATUS_DIRS:
        folder = root / dirname
        if not folder.is_dir():
            continue
        for path in sorted(folder.iterdir()):
            if path.name.startswith("."):
                continue
            result = read_status_candidate(path, folder)
            if result is None:
                continue
            if isinstance(result, str):
                errors.append(result)
                continue
            _, raw, _ = result
            parsed = parse_name(path.name)
            assert parsed is not None
            rel = f"{dirname}/{path.name}"
            entry = found.setdefault(
                path.name,
                {"date": parsed[0], "n": parsed[1], "copies": []},
            )
            entry["copies"].append({"path": rel, "bytes": raw, "dir": dirname})
    return found, errors


def choose(found: dict[str, dict]) -> tuple[str | None, list[str]]:
    errors: list[str] = []
    remaining: list[dict] = []
    for name, entry in found.items():
        copies = entry["copies"]
        if len(copies) == 1:
            remaining.append(
                {
                    "path": copies[0]["path"],
                    "date": entry["date"],
                    "n": entry["n"],
                    "name": name,
                }
            )
            continue
        payloads = {copy["bytes"] for copy in copies}
        if len(payloads) != 1:
            paths = ", ".join(sorted(copy["path"] for copy in copies))
            errors.append(
                f"status note '{name}' exists in more than one place with different contents: {paths}"
            )
            continue
        preferred = next(
            (copy for copy in copies if copy["dir"] == "Notes"),
            copies[0],
        )
        remaining.append(
            {
                "path": preferred["path"],
                "date": entry["date"],
                "n": entry["n"],
                "name": name,
            }
        )
    if errors:
        return None, errors
    if not remaining:
        return None, []
    newest = max(item["date"] for item in remaining)
    same_day = [item for item in remaining if item["date"] == newest]
    highest = max(item["n"] for item in same_day)
    winners = [item for item in same_day if item["n"] == highest]
    if len(winners) != 1:
        paths = ", ".join(sorted(item["path"] for item in winners))
        return None, [f"status notes tie for latest: {paths}"]
    return winners[0]["path"], []


def run(root: pathlib.Path) -> tuple[str | None, list[str]]:
    found, errors = collect(root)
    if errors:
        return None, errors
    return choose(found)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    args = ap.parse_args(argv)
    path, errors = run(pathlib.Path(args.root).resolve())
    for error in errors:
        print("ERROR  ", error)
    if errors:
        print(f"find_latest_status: {len(errors)} error(s)")
        return 1
    print(path if path else "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
