# Working with AI assistants

Any assistant that can read and write files can work in this vault.

## Setup

1. Give the assistant access to the vault folder or the repository.
2. Tell it: "Read AGENTS.md first and follow it."
3. Ask it to start from the latest `main` and to follow [`docs/startup.md`](startup.md): rules, `Home.md`, the related project card, the latest status note, then the highest-numbered handoff.
4. Ask it to write new notes only to `00 Inbox/`. A new status note is an inbox draft named `Status - YYYY-MM-DD.md` with `type: status`. Agents read that draft from the inbox after it is on `main`, without waiting for it to be filed.

## Good requests

- "Read the inbox and list what should be filed where. Do not move anything."
- "Process this link: write a source note draft in the inbox with a summary and the source URL."
- "Read the latest status note and the latest handoff for HO-20261221-workshop-outline and tell me the next step."
- "Run the maintenance report and explain the findings."

## Keep assistants honest

- Ask for sources. Unknown dates, names and numbers should be marked unknown, not guessed.
- Let assistants propose changes through pull requests.
- Keep personal and customer material in `Private/`, and do not paste it into online assistants unless you have decided that is acceptable.
