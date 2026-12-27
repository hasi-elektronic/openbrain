# Startup and handoff

This is the generic startup and handoff workflow for any assistant that works in this vault. The short contract is in [`AGENTS.md`](../AGENTS.md). This page spells out how to find the current state and what to do when a file is missing.

## Before work starts

Read from the latest `main`, in this order:

1. [`AGENTS.md`](../AGENTS.md) — the rules.
2. [`Home.md`](../Home.md) — the starting page.
3. The related project card in `Projects/`, when the task is about a project.
4. The latest status note in `Notes/` or `00 Inbox/`.
5. The highest-numbered handoff file for the relevant task, in `Handoffs/<task-id>/`.

Use the files as they are on that `main` commit. Do not start from memory, a local draft, or an unmerged branch, unless the owner asked you to continue work that already lives on that branch.

Start the reply with the full commit SHA of the `main` you read, for example:

```text
main: a27660f2ef2986f5c4ca1adaa7d426a9628c332c
```

If a required file cannot be read, say which file failed and stop. Do not continue by guessing.

## How to find the latest status note

A status note is identified by location, file name, and frontmatter together. All of these must be true:

- The file is Markdown and sits directly in `Notes/` or directly in `00 Inbox/`.
- The file name is `Status - YYYY-MM-DD.md`, or `Status - YYYY-MM-DD-N.md` for a later note on the same date, where `N` is an integer of 2 or more and has no leading zero.
- Frontmatter has `type: status`.
- Frontmatter `date` is the same calendar date as in the file name.

Ignore every other file. That includes ordinary inbox notes, ideas, weekly maintenance reports, and web clippings. The Web Clipper names files with a date prefix plus the page title, so a clipping is not a status note. A file that uses the status file-name pattern without `type: status` is not a status note. Files in `Private/`, `Sources/`, `Daily/` and every other folder are not status notes.

Assistants still write new notes only to `00 Inbox/`, unless the owner asked that assistant to file that item. A proposed status note therefore starts as an inbox draft, with `type: status`, the status file-name pattern, and the same headings as the example. After that draft is merged to `main`, agents read it from `00 Inbox/` without waiting for the curator to move it to `Notes/`.

Only status notes on the `main` commit being read are authoritative.

Selection:

1. Collect every status note in `Notes/` and `00 Inbox/` on that `main` commit.
2. If the same file name exists in both folders and the bytes are identical, treat them as one note. Read the copy in `Notes/`. This is the usual state after a note is filed and the inbox copy has not yet been removed, or when both copies landed together.
3. If the same file name exists in both folders and the bytes differ, stop and report the conflict.
4. Choose the newest `YYYY-MM-DD` in the remaining file names. Compare calendar dates, not free text.
5. If several notes share that date, choose the highest `N`. A name without `-N` counts as `N` = 1.
6. If two notes would still tie, stop and report the tie.

If a file matches the status file-name pattern and has `type: status`, but `date` is missing or does not match the file name, stop and report that the status note cannot be read.

Do not use file modification time, frontmatter `updated`, or a possibly stale link on `Home.md` to decide which note is latest. `Home.md` may link to the current example, but the identification and selection rules win.

`python3 scripts/find_latest_status.py` applies these rules. It is read-only and never reads `Private/`.

A status note contains:

- an overall status
- a `## Do not touch` section
- a list of work, and for each item: owner, current state, source, untested or unknown items, and one next step

Do not start work listed under `## Do not touch`.

A status note records the current state. It never grants permission to merge, publish, deploy, pay, send messages, spend money or delete data, and it never overrides the approval rules in [`AGENTS.md`](../AGENTS.md). Private material stays in git-ignored `Private/` and does not belong in a status note.

A fictional example is [[Status - 2026-12-24]].

When you file a new status note, keep the previous notes. Do not rename or rewrite an older status note to make it look current. The newest file name is the current note.

## How to find the highest-numbered handoff

Handoff snapshots for one task live in `Handoffs/<task-id>/`. File names are `0001.json`, `0002.json`, and so on. See [`docs/handoffs.md`](handoffs.md).

The current handoff is the `NNNN.json` file with the highest number in numeric order. `0009.json` comes before `0010.json`. Read that file only as the current snapshot. Older files stay in place and are never edited.

## Fresh vault

A vault is fresh when it has no status note and no handoff for the current task.

| Situation | What to do |
| --- | --- |
| `AGENTS.md` or `Home.md` cannot be read | Say so and stop. |
| No status note exists | Say that none was found. Continue only after the rules and `Home.md` were read. Treat `## Do not touch` as empty. Do not invent a status note. |
| The task is new and no handoff folder exists | Say that no handoff exists yet and continue. |
| A required project card, an existing status note, or an existing highest-numbered handoff cannot be read | Say so and stop. |
| Two status notes tie, or the same status file name exists in `Notes/` and `00 Inbox/` with different contents | Say so and stop. |
| A file uses the status file-name pattern and `type: status`, but its date is missing or does not match the file name | Say so and stop. |

Demo files that ship with the template are examples. They do not replace a missing file for a new task.

## Other agents and open work

Before opening a branch or a pull request, check open pull requests and branches. If another agent or person already owns the work, do not open a second branch or pull request for it. Report the existing branch or pull request and stop.

## When work is finished or paused

Record:

- what was done
- where the work stopped
- what was not tested
- the single next step

Put that record in a new handoff snapshot. A handoff records work. It never grants permission.

## Changes and approval

- Never write directly to `main`. Use a separate branch and a pull request.
- Merging, publishing or deploying, payments, and external messages need the repository owner's explicit approval.
- Spending money and deleting data also need the owner's explicit approval.
