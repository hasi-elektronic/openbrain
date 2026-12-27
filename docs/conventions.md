# Conventions

## Folders

| Folder | Purpose | Who writes |
| --- | --- | --- |
| `00 Inbox/` | Everything new. A draft status note uses `Status - YYYY-MM-DD.md` or `Status - YYYY-MM-DD-N.md`, and frontmatter `type: status` | Anyone, including assistants and the Web Clipper |
| `Notes/` | Filed notes, flat. A filed status note keeps the same file-name pattern and `type: status` | The curator |
| `Sources/` | Processed sources | The curator |
| `Daily/` | Daily notes | The owner or the curator |
| `Categories/` | Topic pages and Bases dashboards | The owner |
| `Projects/` | One card per project | The curator |
| `Templates/` | Note templates | The owner |
| `Archive/` | Retired notes | The owner |
| `Handoffs/` | JSON handoff snapshots | Assistants, through pull requests |
| `Private/` | Personal and confidential notes, git-ignored | The owner |

Do not add new top-level folders. Use `categories` for topics.

How to find the latest status note is defined in [`docs/startup.md`](startup.md).

## Frontmatter

Required: `title`, `date`, `categories`, `owner`.

Recommended: `type` (`note`, `source`, `decision`, `project`, `daily`, `status`), `status` for projects and decisions, `updated` when a note changes, `aliases` for alternative names. A status note must use `type: status`.

`categories` is a list of links to category pages:

```yaml
categories:
  - "[[Categories/Projects|Projects]]"
```

## Links

- Link the first mention of another note with `[[wikilinks]]`.
- Use a path when two notes share a name, for example `[[Projects/INDEX|Project map]]`.
- Add backlinks only by appending a line under `## Related`.

## Processing a source ("process this")

When the owner asks an assistant to process one item, that assistant is the curator for that item only:

1. Read the source. If it cannot be read, write "could not be read" in the inbox note and stop.
2. Write a source note in `Sources/` with a short summary. Every claim comes from the source. Mark opinions as opinion.
3. Link related notes from the source note.
4. Append backlinks to related notes under `## Related`. Touch at most about ten notes; list the rest as suggestions.
5. When three or more sources cover one topic, write or extend a topic note in `Notes/`.
6. Propose the change as a pull request.

## Weekly maintenance

Run `python3 scripts/vault_maintenance.py --report`. It writes one report note to `00 Inbox/` and changes nothing else. The report lists broken links, notes without incoming links, notes older than 180 days, inbox items older than seven days, and duplicate or near-duplicate titles and aliases.
