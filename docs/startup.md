# Startup and handoff

This is the generic startup and handoff workflow for any assistant that works in this vault. The short contract is in [`AGENTS.md`](../AGENTS.md). This page spells out how to find the current state and what to do when a file is missing.

## Before work starts

Read from the latest `main`, in this order:

1. [`AGENTS.md`](../AGENTS.md) — the rules.
2. [`Home.md`](../Home.md) — the starting page.
3. The related project card in `Projects/`, when the task is about a project.
4. The latest status note in `Notes/`.
5. The highest-numbered handoff file for the relevant task, in `Handoffs/<task-id>/`.

Use the files as they are on that `main` commit. Do not start from memory, a local draft, or an unmerged branch, unless the owner asked you to continue work that already lives on that branch.

Start the reply with the full commit SHA of the `main` you read, for example:

```text
main: a27660f2ef2986f5c4ca1adaa7d426a9628c332c
```

If a required file cannot be read, say which file failed and stop. Do not continue by guessing.

## How to find the latest status note

Status notes are Markdown files in `Notes/`. The file name is the only locator:

- `Status - YYYY-MM-DD.md`
- `Status - YYYY-MM-DD-N.md` for a later note on the same date, where `N` is an integer of 2 or more and has no leading zero

Selection:

1. Ignore every file whose name does not match one of those two patterns.
2. Choose the newest `YYYY-MM-DD` in the remaining file names.
3. If several files share that date, choose the highest `N`. A name without `-N` counts as `N` = 1.
4. If two files would still tie, stop and report the tie.

Do not use file modification time, frontmatter `updated`, or a possibly stale link on `Home.md` to decide which note is latest. `Home.md` may link to the current example, but the file-name rule wins.

A status note contains:

- an overall status
- a `## Do not touch` section
- a list of work, and for each item: owner, current state, source, untested or unknown items, and one next step

Do not start work listed under `## Do not touch`.

A fictional example is [[Status - 2026-12-24]].

When you file a new status note, keep the previous notes. Do not rename or rewrite an older status note to make it look current. The newest file name is the current note.

Assistants still write new notes only to `00 Inbox/`, unless the owner asked that assistant to file that item. A proposed status note therefore starts as an inbox draft, with the same headings as the example.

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
| Two status notes tie under the file-name rule | Say so and stop. |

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
