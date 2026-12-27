# Contributing

Thanks for helping improve this template.

## Ground rules

- Keep it simple. Plain Markdown, JSON and the Python standard library only. No community plugins required.
- Keep it private by default. Nothing may encourage storing secrets or committing `Private/`.
- Demo content must stay fictional. Do not add real names, companies, addresses, e-mail addresses or phone numbers.
- Write documentation in plain English.
- Assistants follow the startup and handoff workflow in `AGENTS.md` and `docs/startup.md`.

## How to propose a change

1. Fork the repository and create a branch.
2. Make your change. If you change a script, add or update a test in `tests/`.
3. Run the checks:
   ```bash
   python3 scripts/check_vault.py
   python3 scripts/vault_maintenance.py
   python3 scripts/check_handoffs.py
   python3 -m unittest discover -s tests
   ```
4. Open a pull request and describe what changed and why.

## Reporting a problem

Open an issue with the steps to reproduce it. Do not paste private notes, credentials or personal data into issues.
