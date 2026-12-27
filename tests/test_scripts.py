"""Tests for the vault scripts, using temporary fictional vaults."""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_handoffs  # noqa: E402
import check_vault  # noqa: E402
import find_latest_status  # noqa: E402
import vault_maintenance  # noqa: E402


def note(title: str, date: str = "2026-12-20", body: str = "", extra: str = "") -> str:
    return (
        "---\n"
        f'title: "{title}"\n'
        f"date: {date}\n"
        "categories:\n"
        '  - "[[Categories/Knowledge|Knowledge]]"\n'
        'owner: "Owner"\n'
        f"{extra}"
        "---\n\n"
        f"# {title}\n\n{body}\n"
    )


class VaultCase(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        for d in ("00 Inbox", "Notes", "Sources", "Categories", "Private"):
            (self.tmp / d).mkdir()
        (self.tmp / "Categories" / "Knowledge.md").write_text(note("Knowledge"), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write(self, rel: str, text: str):
        p = self.tmp / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")


class TestTemplateVault(unittest.TestCase):
    def test_template_passes_vault_check(self):
        errors, _ = check_vault.run(ROOT)
        self.assertEqual(errors, [])

    def test_template_passes_handoff_check(self):
        self.assertEqual(check_handoffs.run(ROOT), [])

    def test_template_latest_status_note(self):
        path, errors = find_latest_status.run(ROOT)
        self.assertEqual(errors, [])
        self.assertEqual(path, "Notes/Status - 2026-12-24.md")

    def test_clipper_template_is_valid_json(self):
        data = json.loads((ROOT / "templates" / "obsidian-clipper.json").read_text(encoding="utf-8"))
        self.assertEqual(data["path"], "00 Inbox")
        names = {p["name"] for p in data["properties"]}
        self.assertNotIn("owner", names)
        self.assertTrue({"title", "date", "categories"} <= names)


class TestCheckVault(VaultCase):
    def test_valid_note(self):
        self.write("Notes/Alpha.md", note("Alpha", body="See [[Knowledge]]."))
        errors, _ = check_vault.run(self.tmp)
        self.assertEqual(errors, [])

    def test_missing_frontmatter(self):
        self.write("Notes/NoFm.md", "# No frontmatter\n")
        errors, _ = check_vault.run(self.tmp)
        self.assertTrue(any("missing or unclosed frontmatter" in e for e in errors))

    def test_missing_owner(self):
        self.write("Notes/NoOwner.md", '---\ntitle: "NoOwner"\ndate: 2026-12-20\ncategories:\n  - "[[Categories/Knowledge|Knowledge]]"\n---\n')
        errors, _ = check_vault.run(self.tmp)
        self.assertTrue(any("'owner'" in e for e in errors))

    def test_bad_date(self):
        self.write("Notes/BadDate.md", note("BadDate", date="20.12.2026"))
        errors, _ = check_vault.run(self.tmp)
        self.assertTrue(any("YYYY-MM-DD" in e for e in errors))

    def test_broken_link(self):
        self.write("Notes/Broken.md", note("Broken", body="See [[Does Not Exist]]."))
        errors, _ = check_vault.run(self.tmp)
        self.assertTrue(any("broken link [[Does Not Exist]]" in e for e in errors))

    def test_link_in_code_is_ignored(self):
        self.write("Notes/Code.md", note("Code", body="Example: " + chr(96) + "[[Does Not Exist]]" + chr(96)))
        errors, _ = check_vault.run(self.tmp)
        self.assertEqual(errors, [])

    def test_alias_resolves(self):
        self.write("Notes/Alpha.md", note("Alpha", extra='aliases:\n  - "First note"\n'))
        self.write("Notes/Beta.md", note("Beta", body="See [[First note]]."))
        errors, _ = check_vault.run(self.tmp)
        self.assertEqual(errors, [])

    def test_private_link_flagged_and_private_not_read(self):
        self.write("Private/Secret plan.md", "no frontmatter here")
        self.write("Notes/Leak.md", note("Leak", body="See [[Private/Secret plan]]."))
        errors, _ = check_vault.run(self.tmp)
        self.assertTrue(any("points into Private/" in e for e in errors))
        self.assertFalse(any(e.startswith("Private/") for e in errors))

    def test_unexpected_top_folder(self):
        (self.tmp / "Random").mkdir()
        errors, _ = check_vault.run(self.tmp)
        self.assertTrue(any("Unexpected top-level folder: Random/" in e for e in errors))


class TestMaintenance(VaultCase):
    def test_duplicates_and_old_inbox(self):
        self.write("Notes/Meeting notes.md", note("Meeting notes"))
        self.write("Notes/Meeting Notes!.md", note("Meeting Notes!"))
        self.write("Notes/Weekly review.md", note("Weekly review", extra='aliases:\n  - "Meeting notes"\n'))
        self.write("00 Inbox/Old idea.md", note("Old idea", date="2026-12-01"))
        import datetime as dt
        report = vault_maintenance.build(self.tmp, dt.date(2026, 12, 26))
        dup_section = report.split("## Duplicate or near-duplicate titles and aliases", 1)[1]
        self.assertIn("Notes/Meeting notes.md", dup_section)
        self.assertIn("Notes/Weekly review.md", dup_section)
        inbox_section = report.split("## Inbox notes older than 7 days", 1)[1].split("##", 1)[0]
        self.assertIn("00 Inbox/Old idea.md", inbox_section)

    def test_private_is_not_reported(self):
        self.write("Private/Meeting notes.md", note("Meeting notes"))
        self.write("Notes/Meeting notes.md", note("Meeting notes"))
        import datetime as dt
        report = vault_maintenance.build(self.tmp, dt.date(2026, 12, 26))
        self.assertNotIn("Private/", report)

    def test_read_only_without_report_flag(self):
        before = sorted(p.relative_to(self.tmp).as_posix() for p in self.tmp.rglob("*"))
        subprocess.run([sys.executable, str(ROOT / "scripts" / "vault_maintenance.py"), "--root", str(self.tmp), "--today", "2026-12-26"], check=True, capture_output=True)
        after = sorted(p.relative_to(self.tmp).as_posix() for p in self.tmp.rglob("*"))
        self.assertEqual(before, after)

    def test_report_flag_writes_one_file(self):
        subprocess.run([sys.executable, str(ROOT / "scripts" / "vault_maintenance.py"), "--root", str(self.tmp), "--today", "2026-12-26", "--report"], check=True, capture_output=True)
        self.assertTrue((self.tmp / "00 Inbox" / "2026-12-26 Vault maintenance.md").exists())


def status_note(date: str, body: str = "Status body", extra: str = "type: status\n") -> str:
    title = f"Status - {date}"
    return note(title, date=date, body=body, extra=extra)


class TestFindLatestStatus(VaultCase):
    def test_inbox_status_is_readable_before_filing(self):
        self.write("Notes/Status - 2026-12-24.md", status_note("2026-12-24", body="Filed"))
        self.write("00 Inbox/Status - 2026-12-26.md", status_note("2026-12-26", body="Draft"))
        path, errors = find_latest_status.run(self.tmp)
        self.assertEqual(errors, [])
        self.assertEqual(path, "00 Inbox/Status - 2026-12-26.md")

    def test_ordinary_inbox_notes_and_clippings_are_ignored(self):
        self.write("Notes/Status - 2026-12-24.md", status_note("2026-12-24"))
        self.write("00 Inbox/2026-12-27 Idea - status meeting.md", note("Idea - status meeting", date="2026-12-27"))
        self.write(
            "00 Inbox/2026-12-27 Clipping - Status - 2026-12-27.md",
            note("Clipping - Status", date="2026-12-27", extra="type: source\n"),
        )
        self.write(
            "00 Inbox/Status - 2026-12-27.md",
            note("Status - 2026-12-27", date="2026-12-27", extra="type: note\n"),
        )
        path, errors = find_latest_status.run(self.tmp)
        self.assertEqual(errors, [])
        self.assertEqual(path, "Notes/Status - 2026-12-24.md")

    def test_same_day_higher_n_wins_across_folders(self):
        self.write("Notes/Status - 2026-12-24.md", status_note("2026-12-24"))
        self.write("00 Inbox/Status - 2026-12-24-2.md", status_note("2026-12-24", body="Second"))
        path, errors = find_latest_status.run(self.tmp)
        self.assertEqual(errors, [])
        self.assertEqual(path, "00 Inbox/Status - 2026-12-24-2.md")

    def test_identical_filed_copy_is_one_note(self):
        text = status_note("2026-12-24", body="Same")
        self.write("00 Inbox/Status - 2026-12-24.md", text)
        self.write("Notes/Status - 2026-12-24.md", text)
        path, errors = find_latest_status.run(self.tmp)
        self.assertEqual(errors, [])
        self.assertEqual(path, "Notes/Status - 2026-12-24.md")

    def test_conflicting_duplicate_stops(self):
        self.write("00 Inbox/Status - 2026-12-24.md", status_note("2026-12-24", body="Inbox copy"))
        self.write("Notes/Status - 2026-12-24.md", status_note("2026-12-24", body="Filed copy"))
        path, errors = find_latest_status.run(self.tmp)
        self.assertIsNone(path)
        self.assertTrue(any("different contents" in e for e in errors))

    def test_date_mismatch_stops(self):
        self.write(
            "00 Inbox/Status - 2026-12-24.md",
            status_note("2026-12-24").replace("date: 2026-12-24", "date: 2026-12-25"),
        )
        path, errors = find_latest_status.run(self.tmp)
        self.assertIsNone(path)
        self.assertTrue(any("does not match the file name" in e for e in errors))

    def test_private_status_is_ignored(self):
        self.write("Notes/Status - 2026-12-24.md", status_note("2026-12-24"))
        self.write("Private/Status - 2026-12-27.md", status_note("2026-12-27", body="Secret"))
        path, errors = find_latest_status.run(self.tmp)
        self.assertEqual(errors, [])
        self.assertEqual(path, "Notes/Status - 2026-12-24.md")

    def test_none_found(self):
        path, errors = find_latest_status.run(self.tmp)
        self.assertEqual(errors, [])
        self.assertIsNone(path)


class TestHandoffs(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.folder = self.tmp / "Handoffs" / "HO-20261221-demo"
        self.folder.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def snapshot(self, revision: int, prev: str | None, status: str = "in_progress") -> bytes:
        data = {
            "schema_version": 1,
            "task_id": "HO-20261221-demo",
            "revision": revision,
            "previous_revision_sha256": prev,
            "updated_at": "2026-12-21T10:00:00Z",
            "author": {"platform": "Demo", "agent": "Demo"},
            "purpose": "Demo",
            "status": status,
            "sources": [],
            "verified": [],
            "done": [],
            "unknown": [],
            "next_step": {"owner": "Owner", "action": "Review"},
            "controls": {"merge_requires_owner": True},
        }
        return (json.dumps(data, indent=2) + "\n").encode()

    def test_valid_chain(self):
        first = self.snapshot(1, None)
        (self.folder / "0001.json").write_bytes(first)
        (self.folder / "0002.json").write_bytes(self.snapshot(2, hashlib.sha256(first).hexdigest()))
        self.assertEqual(check_handoffs.run(self.tmp), [])

    def test_broken_chain(self):
        (self.folder / "0001.json").write_bytes(self.snapshot(1, None))
        (self.folder / "0002.json").write_bytes(self.snapshot(2, "0" * 64))
        errors = check_handoffs.run(self.tmp)
        self.assertTrue(any("previous_revision_sha256" in e for e in errors))

    def test_bad_status(self):
        (self.folder / "0001.json").write_bytes(self.snapshot(1, None, status="done"))
        errors = check_handoffs.run(self.tmp)
        self.assertTrue(any("status 'done'" in e for e in errors))

    def test_revision_gap(self):
        (self.folder / "0002.json").write_bytes(self.snapshot(2, None))
        errors = check_handoffs.run(self.tmp)
        self.assertTrue(any("expected revision file 0001.json" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
