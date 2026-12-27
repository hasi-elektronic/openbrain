# Rules for AI assistants

This repository is an Obsidian vault and a Git repository. Several assistants may work in it. These rules keep the notes consistent and private.

## Start of every task

Read from the latest `main`, in this order. Use the files as they are on that `main` commit, not from memory, a local draft, or an unmerged branch, unless the owner asked you to continue work that already lives on that branch.

1. The rules: this file, `AGENTS.md`.
2. The starting page: `Home.md`.
3. The project card in `Projects/` that relates to the task, when the task is about a project.
4. The latest status note.
5. The highest-numbered handoff file for the relevant task.

Start your reply with the full commit SHA of the `main` you read.

If you cannot read a required file, say so. Do not continue from memory or guesses.

### Latest status note

A file is a status note only when all of these are true:

- It is a Markdown file directly in `Notes/` or directly in `00 Inbox/`. Files in any other folder, including `Private/`, are not status notes.
- Its file name is exactly `Status - YYYY-MM-DD.md`, or `Status - YYYY-MM-DD-N.md` when more than one status note exists for the same date. `N` is an integer of 2 or more, with no leading zero.
- Its frontmatter has `type: status`.
- Its frontmatter `date` is the same calendar date as in the file name.

Ordinary inbox notes, ideas and web clippings are not status notes. A file that uses the status file-name pattern without `type: status` is not a status note. A file with `type: status` whose name does not match the pattern is not a status note.

Assistants still write a new status note only to `00 Inbox/`. The curator later files it into `Notes/`. Read status notes in both places, so a status note that is already on `main` is current even before it is filed.

Only status notes on the `main` commit you read are authoritative. A status note that exists only on an unmerged branch is not current, unless the owner asked you to continue work that already lives on that branch.

To find the latest status note:

1. Collect every status note in `Notes/` and `00 Inbox/` on that `main` commit.
2. If the same file name exists in both folders and the bytes are identical, treat them as one note. Read the copy in `Notes/`.
3. If the same file name exists in both folders and the bytes differ, stop and report the conflict. Do not pick one by guesswork.
4. Keep the remaining notes with the newest date in the file name. Compare dates as calendar dates, not as free text.
5. If more than one note remains, the one with the highest `N` is latest. A name without `-N` counts as `N` = 1.
6. If two remaining notes would still tie, stop and report the tie. Do not pick one by guesswork.

If a file matches the status file-name pattern and has `type: status`, but its frontmatter `date` is missing or does not match the file name, stop and report that the status note cannot be read.

A link on `Home.md` is a convenience. The identification and selection rules above decide which note is latest. Do not use file modification time or frontmatter `updated`. You can run `python3 scripts/find_latest_status.py` to apply the same rules.

Each status note has an overall status, a `## Do not touch` section, and a list of work. Each work item names the owner, the current state, the source, untested or unknown items, and one next step.

Do not start work that the latest status note lists under `## Do not touch`.

A status note records the current state. It never grants permission to merge, publish, deploy, pay, send messages, spend money or delete data, and it never overrides the approval rules in this file. Private material stays in git-ignored `Private/` and does not belong in a status note.

### Highest-numbered handoff

If the task continues earlier work, find its task ID and open `Handoffs/<task-id>/`.

- Consider only files whose names are four digits plus `.json`, such as `0001.json`.
- The current handoff is the file with the highest number in numeric order. `0009.json` is older than `0010.json`. Do not use alphabetical order if it would disagree with numeric order.
- Read that file. Do not treat an older snapshot as the current state.

### Fresh vault

A fresh vault has no status note in `Notes/` or `00 Inbox/`, and no handoff folder for the current task.

- If `AGENTS.md` or `Home.md` cannot be read, say so and stop.
- If no status note exists, say that none was found. Continue only after `AGENTS.md` and `Home.md` were read. Treat `## Do not touch` as empty. Do not invent a status note.
- If the task is new and `Handoffs/<task-id>/` does not exist, say that no handoff exists yet and continue.
- If a related project card is required and cannot be read, say so and stop.
- If a status note exists but cannot be read, say so and stop.
- If a handoff folder exists but the highest-numbered file cannot be read, say so and stop.

### Other owners

Before you create a branch or a pull request, check open pull requests and branches. If another agent or person already owns the work, do not open a second branch or pull request for it. Report the existing branch or pull request and stop.

The full startup and handoff workflow is in `docs/startup.md`.

## Where to write

- Write new notes **only** to `00 Inbox/`.
- Only the curator files notes into `Notes/`, `Sources/` or `Daily/`. You are the curator for one item only when the owner explicitly asks you to process that item (see `docs/conventions.md`).
- Personal, customer or confidential material goes only to `Private/`. `Private/` is git-ignored.
- Do not create new top-level folders.
- Do not edit notes in `Archive/`, `Categories/` or `Templates/`.

## Note format

- Every note has frontmatter with at least `title`, `date`, `categories` and `owner`.
- `categories` is a list of links to pages in `Categories/`, for example `"[[Categories/Projects|Projects]]"`.
- Dates use `YYYY-MM-DD`.
- Link the first mention of another note with a `[[wikilink]]`.
- When you add a backlink to an existing note, only append a line under its `## Related` heading. Never rewrite or delete existing text.

## Privacy

- Never write passwords, tokens, API keys, recovery codes, bank details, tax IDs or session cookies. Refer to a password manager instead.
- Do not copy customer names, contact details or private conversations into the vault unless the owner asks and the note goes to `Private/`.
- A private repository is not permission to store sensitive data.

## Changes

- Never write directly to `main`. Use a separate branch and a pull request.
- Run `python3 scripts/check_vault.py` and `python3 scripts/check_handoffs.py` before proposing a change.
- Merging, publishing or deploying, payments, and external messages always need the repository owner's explicit approval.
- Spending money and deleting data also need the owner's explicit approval.

## When you stop

When work is finished or paused, record what was done, where it stopped, what was not tested, and the single next step.

Leave a handoff file in `Handoffs/<task-id>/` with the goal, what was done, what was verified, what is unknown and the single next step. See `docs/handoffs.md`. A handoff records work; it never grants permission.
