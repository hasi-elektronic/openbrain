#!/usr/bin/env python3
"""Validate handoff snapshots in Handoffs/.

Checks required fields, allowed status values, file naming (0001.json, ...),
revision numbering and the previous_revision_sha256 chain.

Read-only. Exit code 1 if any error is found.

Usage:
    python3 scripts/check_handoffs.py [--root PATH]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys

STATUSES = {"in_progress", "blocked", "ready_for_handoff", "completed", "cancelled"}
REQUIRED = (
    "schema_version", "task_id", "revision", "previous_revision_sha256", "updated_at",
    "author", "purpose", "status", "sources", "verified", "done", "unknown",
    "next_step", "controls",
)
TASK_ID = re.compile(r"^HO-\d{8}-[a-z0-9][a-z0-9-]*$")
FILE_NAME = re.compile(r"^(\d{4})\.json$")


def check_task(folder: pathlib.Path) -> list[str]:
    errors: list[str] = []
    files = sorted(p for p in folder.iterdir() if p.is_file())
    prev_bytes: bytes | None = None
    expected = 1
    for p in files:
        rel = f"Handoffs/{folder.name}/{p.name}"
        m = FILE_NAME.match(p.name)
        if not m:
            errors.append(f"{rel}: file name must look like 0001.json")
            continue
        if int(m.group(1)) != expected:
            errors.append(f"{rel}: expected revision file {expected:04d}.json")
        raw = p.read_bytes()
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            prev_bytes = raw
            expected += 1
            continue
        for k in REQUIRED:
            if k not in data:
                errors.append(f"{rel}: missing field '{k}'")
        if data.get("schema_version") != 1:
            errors.append(f"{rel}: schema_version must be 1")
        tid = data.get("task_id")
        if tid != folder.name:
            errors.append(f"{rel}: task_id '{tid}' does not match folder '{folder.name}'")
        if isinstance(tid, str) and not TASK_ID.match(tid):
            errors.append(f"{rel}: task_id '{tid}' must look like HO-YYYYMMDD-short-topic")
        if data.get("revision") != expected:
            errors.append(f"{rel}: revision must be {expected}")
        if data.get("status") not in STATUSES:
            errors.append(f"{rel}: status '{data.get('status')}' is not allowed")
        prev = data.get("previous_revision_sha256")
        if expected == 1:
            if prev is not None:
                errors.append(f"{rel}: revision 1 must have previous_revision_sha256 null")
        else:
            want = hashlib.sha256(prev_bytes or b"").hexdigest()
            if prev != want:
                errors.append(f"{rel}: previous_revision_sha256 does not match the previous file")
        ns = data.get("next_step")
        if not isinstance(ns, dict) or not ns.get("owner") or not ns.get("action"):
            errors.append(f"{rel}: next_step needs 'owner' and 'action'")
        prev_bytes = raw
        expected += 1
    return errors


def run(root: pathlib.Path) -> list[str]:
    base = root / "Handoffs"
    if not base.is_dir():
        return []
    errors: list[str] = []
    for folder in sorted(p for p in base.iterdir() if p.is_dir()):
        errors += check_task(folder)
    for p in sorted(base.iterdir()):
        if p.is_file() and p.name != ".gitkeep":
            errors.append(f"Handoffs/{p.name}: handoff files belong in Handoffs/<task-id>/")
    return errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent))
    args = ap.parse_args(argv)
    errors = run(pathlib.Path(args.root).resolve())
    for e in errors:
        print("ERROR  ", e)
    print(f"check_handoffs: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
