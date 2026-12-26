# Rules for AI assistants

This repository is an Obsidian vault and a Git repository. Several assistants may work in it. These rules keep the notes consistent and private.

## Start of every task

1. Read this file, `Home.md` and the project card in `Projects/` that relates to the task.
2. If the task continues earlier work, find its task ID and read the latest file in `Handoffs/<task-id>/`.
3. If you cannot read the current state, say so. Do not continue from memory or guesses.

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

- Do not commit directly to `main`. Propose changes on a branch or as a pull request.
- Run `python3 scripts/check_vault.py` and `python3 scripts/check_handoffs.py` before proposing a change.
- Publishing, sending messages, spending money and deleting data always need the owner's explicit approval.

## When you stop

Leave a handoff file in `Handoffs/<task-id>/` with the goal, what was done, what was verified, what is unknown and the single next step. See `docs/handoffs.md`. A handoff records work; it never grants permission.
