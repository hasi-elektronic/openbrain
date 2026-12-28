# Handoffs

A handoff is a small JSON snapshot that lets the next session, or the next assistant, continue a task without guessing.

## Rules

- One folder per task: `Handoffs/<task-id>/`.
- Task IDs look like `HO-YYYYMMDD-short-topic`.
- Each snapshot is a new file: `0001.json`, `0002.json`, and so on. Never edit an old snapshot.
- The current snapshot is the file with the highest number in numeric order. `0009.json` is older than `0010.json`.
- `revision` starts at 1 and increases by 1.
- From revision 2 on, `previous_revision_sha256` is the SHA-256 of the previous file's bytes.
- `status` is one of: `in_progress`, `blocked`, `ready_for_handoff`, `completed`, `cancelled`.
- `next_step` names one owner and one concrete action.

## Template

See [`templates/handoff-v1.json`](../templates/handoff-v1.json).

## Check

```bash
python3 scripts/check_handoffs.py
```

When work is finished or paused, the new snapshot records what was done, where the work stopped, what was not tested, and the single next step.

A handoff records work. It never grants permission to publish, send, spend or delete.

Startup, including how to find this file, is described in [`docs/startup.md`](startup.md).
