<p align="center"><img src="assets/openbrain-banner.png" alt="OpenBrain — Plain-text Obsidian second brain for AI agents" width="100%" /></p>

# OpenBrain

**A GitHub repository that is the shared brain for every AI model, with Obsidian as the local visual workspace on top of it.**

GitHub is the single source of truth. ChatGPT, Claude, Gemini, Grok and local models all read from the same repository and propose their updates there. Every change keeps its full version history, arrives as a pull request, and passes automated checks before it can reach `main`. Obsidian opens that exact same plain-Markdown Git repository on your computer: it is the fast local interface for reading, writing, following graph links and opening Bases dashboards.

Capture anything in one inbox. Let one curator file it. Keep decisions, projects and sources linked. Hand work from one AI session (or one assistant) to the next with a small, checkable handoff file. Nothing reaches the main branch without review.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![Obsidian](https://img.shields.io/badge/Obsidian-vault-7c3aed)
![Python](https://img.shields.io/badge/scripts-Python%203%20stdlib-3776ab)
![No plugins required](https://img.shields.io/badge/community%20plugins-none%20required-2ea44f)

Maintained by [HASI Elektronic](https://hasi-elektronic.de).

> Türkçe: Asıl ortak beyin GitHub'dır: bütün yapay zekâ modelleri aynı depoyu okur ve değişiklikleri pull request ile önerir. Obsidian, aynı Git deposunun üstünde senin görsel çalışma ekranındır. Her şey önce gelen kutusuna düşer, tek bir küratör notları yerleştirir, kararlar ve projeler bağlantılı kalır. Ayrıntılar aşağıda İngilizcedir.
>
> Deutsch: Das gemeinsame Gehirn ist GitHub: Alle KI-Modelle lesen dasselbe Repository und schlagen Änderungen per Pull Request vor. Obsidian ist die lokale visuelle Oberfläche auf genau diesem Git-Repository. Alles landet zuerst im Eingang, eine kuratierende Person ordnet die Notizen ein, Entscheidungen und Projekte bleiben verknüpft.

---

## GitHub is the brain, Obsidian is the interface

Two layers, one repository:

| | GitHub — the brain | Obsidian — the interface |
| --- | --- | --- |
| Role | Single source of truth for people and every AI model | Fast local workspace for the human |
| Who uses it | You, and ChatGPT, Claude, Gemini, Grok and local models, which read from it and propose updates to it | You, to read, write, browse the graph and open Bases dashboards |
| What it adds | Full version history, pull request review before `main`, automated Python vault and handoff checks, secret scanning, and one shared state that keeps all models in sync | Comfortable editing of the same plain-Markdown files, backlinks, graph view and Bases views |
| Where the truth lives | On `main`, after review | Nowhere separate: Obsidian shows the files that Git tracks |

Obsidian does not hold a second copy of your knowledge. It opens the working copy of the Git repository, so what is on `main` in GitHub is what counts. When an assistant wants to change something, it opens a pull request; the checks run; you review and merge. The next assistant, whichever model it is, then reads the merged result.

## Why this template

Most second-brain setups fail in one of two ways: folders multiply until nobody knows where a note lives, or AI assistants write everywhere and quietly overwrite each other. This template fixes both with a few rules that are easy to follow and easy to check:

- **One inbox.** People, the Web Clipper and AI assistants write new notes only to `00 Inbox/`.
- **One curator.** Only the vault owner (or an assistant the owner names for one item) moves notes into `Notes/`, `Sources/` or `Daily/`.
- **Categories, not folders.** A note's topic lives in its `categories` property, so `Notes/` stays flat and a note can belong to several topics.
- **Links carry the graph.** The first mention of another note becomes a `[[wikilink]]`. Backlinks are only ever appended, never rewritten.
- **Private stays private.** Personal, customer and confidential notes go to `Private/`, which is git-ignored and never committed.
- **Handoffs instead of memory.** Every piece of work can leave a small JSON handoff: what was asked, what was verified, what is unknown, and the single next step.
- **Review before main.** Changes arrive as pull requests. Checks run automatically. A human decides what gets merged.

## Two assistants, one local-model choice

This example is fictional. GitHub holds the shared files; Obsidian is the viewing interface. You can read the flow here, then open the linked files in the GitHub browser.

**Before.** Assistant A leaves a sourced research note on three local models:

- Lumen-3B: 8 GB RAM, offline weekly summaries, slower on long notes
- Nimbus-7B: 16 GB RAM, stronger multi-note summaries, needs more memory
- Quill-1B: 4 GB RAM, fastest, weaker when several notes must be compared

Source: `https://example.com/local-model-notes-2026`

Handoff next step: Assistant B reads that note from this repository and writes a decision recommendation.

**After.** Assistant B recommends: start with Lumen-3B for offline weekly summaries; use Nimbus-7B only on a machine with 16 GB RAM; keep Quill-1B as a fallback for short notes.

Detailed files: [research note](<00 Inbox/2026-12-28 Research - three local AI models.md>), [handoff 0001](Handoffs/HO-20261228-local-model-choice/0001.json), [handoff 0002](Handoffs/HO-20261228-local-model-choice/0002.json), [decision recommendation](<00 Inbox/2026-12-28 Decision draft - local model recommendation.md>).

Copy this starter instruction into your assistant:

```
Read AGENTS.md first and follow it. Read Home.md next. Write new notes only to 00 Inbox/. If the work continues an earlier task, read the latest handoff for that task ID. Never write secrets, and never put personal material outside Private/. Leave a handoff when you stop, and propose changes as a pull request. Do not merge.
```

## How it works

```mermaid
flowchart LR
    A["You"] --> I["00 Inbox"]
    W["Obsidian Web Clipper"] --> I
    AI["AI assistants<br/>ChatGPT, Claude, Gemini, Grok, local models"] --> I
    I --> C{"Curator<br/>you or a named assistant"}
    C --> N["Notes<br/>flat, linked by categories"]
    C --> S["Sources<br/>clipped and processed material"]
    C --> D["Daily"]
    N --- K["Categories<br/>topic pages + Bases views"]
    S --- N
    P["Projects<br/>one card per project"] --- N
    AI -. "reads and writes" .-> H["Handoffs<br/>JSON snapshots per task"]
    X["Private<br/>git-ignored, never committed"]
    N --> PR["Pull request<br/>review + vault and handoff checks + secret scan"]
    H --> PR
    PR --> G[("GitHub main<br/>single source of truth")]
    G -. "same files" .-> O["Obsidian<br/>local visual interface"]
    A -. "reads and writes" .-> O
    AI -. "read the shared brain" .-> G
```

GitHub `main` is the centre: every change passes through a pull request and the checks before it lands there, and both Obsidian and every AI assistant work from that same state.

## Folder tour

```
.
├── Home.md                  Start page with links to the dashboards
├── AGENTS.md                Rules every AI assistant reads first
├── CLAUDE.md                Pointer to AGENTS.md for Claude-style tools
├── 00 Inbox/                Everything new lands here first
├── Notes/                   Filed notes, flat, topics via categories
├── Sources/                 Processed sources (articles, PDFs, videos)
├── Daily/                   Daily notes
├── Categories/              Topic pages and Bases dashboards (.base)
├── Projects/                One card per project + project map
├── Templates/               Note templates for Obsidian's core Templates plugin
├── Attachments/             Images and files
├── Archive/                 Retired notes, kept for history
├── Handoffs/                JSON handoff snapshots, one folder per task
├── Private/                 Personal and confidential notes (git-ignored)
├── docs/                    Conventions, intake protocol, handoff protocol, clipper guide
├── scripts/                 Read-only checks (Python standard library only)
├── templates/               Web Clipper template and handoff template (JSON)
├── tests/                   Tests for the scripts, with a fictional demo vault
└── .github/workflows/       CI: vault checks, handoff checks, tests, secret scan
```

## Quick start

1. **Get the files.** Click **Use this template** on GitHub, or clone the repository:
   ```bash
   git clone https://github.com/hasi-elektronic/openbrain.git my-openbrain
   cd my-openbrain
   ```
2. **Open it in Obsidian.** Choose *Open folder as vault* and pick the folder. The demo notes show a working vault right away.
3. **Turn on two core plugins.** In *Settings → Core plugins*, enable **Templates** and **Bases**. Both ship with Obsidian; no community plugins are needed.
4. **Point Templates at `Templates/`.** Then insert a template into any new note.
5. **Optional: add the Web Clipper.** Import [`templates/obsidian-clipper.json`](templates/obsidian-clipper.json) in the Obsidian Web Clipper extension. Clipped pages land in `00 Inbox/`. See [docs/web-clipper.md](docs/web-clipper.md).
6. **Optional: connect an AI assistant.** Ask it to read [`AGENTS.md`](AGENTS.md) before it writes anything. See [docs/ai-assistants.md](docs/ai-assistants.md).
7. **Make it yours.** Replace the demo notes, rename the project cards, and keep the rules.

Run the checks locally at any time:

```bash
python3 scripts/check_vault.py        # layout, frontmatter, broken links, private links
python3 scripts/vault_maintenance.py  # weekly report: stale notes, old inbox items, duplicates
python3 scripts/check_handoffs.py     # handoff files follow the schema and the revision chain
python3 -m unittest discover -s tests # tests for all three scripts
```

All scripts use only the Python standard library (Python 3.9 or newer) and never change your notes. The only file a script writes is the maintenance report, and only when you ask for it with `--report`.

## Features

| Feature | What you get |
| --- | --- |
| Inbox-first capture | One place for everything new, from you, the clipper or an assistant |
| Flat notes with categories | No folder maze; one note can sit in several topics |
| Bases dashboards | Projects board, open decisions and inbox age, built with Obsidian's core Bases plugin |
| Source processing | A six-step routine that turns a link or PDF into a sourced note with backlinks |
| Duplicate finder | Read-only report of identical or near-identical titles and aliases |
| AI handoffs | JSON snapshots that let the next session continue without guessing |
| Privacy by default | `Private/` is git-ignored; checks flag links that point into it |
| CI checks | Layout, frontmatter, links, handoffs, tests and a secret scan on every pull request |
| Works offline | Plain Markdown and JSON files in a Git repository you control |

## Working with AI assistants

The vault is plain Markdown, so any assistant that can read files can use it: ChatGPT, Claude, Gemini, Grok, or a local model. `AGENTS.md` gives them the same short contract:

1. Read `AGENTS.md`, `Home.md` and the relevant project card first.
2. If the work continues an earlier task, read the latest handoff for that task ID.
3. Write new notes only to `00 Inbox/`.
4. Never write secrets, and never put personal or customer material outside `Private/`.
5. Leave a handoff when stopping, and propose changes through a pull request.

This keeps several assistants in sync without giving any of them permission to rewrite your knowledge.

## Privacy

- `Private/` is listed in `.gitignore`. Files there stay on your disk and are never committed.
- Never store passwords, tokens, API keys, recovery codes or bank details in the vault, not even in `Private/`. Use a password manager.
- Before you push, run the checks and look at `git status`. The CI secret scan helps, but it does not replace a human look.

## License

The template, scripts and demo notes are released under the [MIT License](LICENSE). Use it, change it and share it, including commercially.

## Credits

Built by HASI Elektronic from the conventions of our own working second brain. The demo notes are fictional.
