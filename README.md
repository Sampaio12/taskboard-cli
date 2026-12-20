# TaskBoard CLI

![TaskBoard CLI demo](assets/banner.png)

**A local-first Kanban board that lives in your terminal.** Boards, columns and cards in a single SQLite file — no account, no server, no cloud, no dependencies. Install it, run one command, and your board works offline forever.

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen) ![Tests](https://img.shields.io/badge/tests-42%20passing-brightgreen)

## Why it exists

Trello-style tools are great until you need an account, a subscription, or an internet connection just to see your own task list. TaskBoard CLI gives individuals, freelancers and small teams the core of Kanban — boards, columns, cards, priorities, due dates, labels — in one file they own, scriptable from any shell, cron job or CI pipeline.

## Who it is for

- Developers who live in the terminal and want tasks next to their code
- Freelancers and small teams who need an offline, private board
- Anyone who wants a board that can be backed up by copying a single file

## Install

```bash
pip install .
taskboard --version   # taskboard 1.0.0
```

No dependencies: Python 3.10+ standard library and SQLite only. You can also run it without installing: `python -m taskboard ...` from the project folder.

## Quick start

```bash
taskboard --db work.db demo                 # create a demo board and print it
taskboard --db work.db board create "Sprint 12"
taskboard --db work.db card add 1 "Fix login bug" --priority high --due 2026-12-23 --label backend
taskboard --db work.db card list 1
taskboard --db work.db card move 4 3        # move card #4 to column #3
taskboard --db work.db overdue 1            # what is late?
taskboard --db work.db stats 1
taskboard --db work.db export 1 --format md --out board.md
```

## Real output (from `taskboard demo`)

```
Board #1 Website Relaunch
To Do:
  #1 (high) Write landing page copy due:2026-12-24 [content]
  #2 (medium) Pick colour palette [design]
In Progress:
  #3 (urgent) Build hero section [frontend]
Done:
  #4 (low) Reserve domain
Stats: 4 active cards, 25.0% in Done, 0 overdue
```

## Features

- **Boards & columns** — create boards (To Do / In Progress / Done by default), add custom columns, delete with cascade
- **Cards** — full CRUD, move between columns, archive/restore, delete
- **Priorities** — low / medium / high / urgent, validated
- **Due dates** — ISO dates, validated, with an `overdue` report
- **Labels** — normalised, deduplicated, searchable
- **Search** — across titles, descriptions and labels
- **Statistics** — per column, per priority, per label, completion %, overdue count
- **Export / import** — JSON, CSV and Markdown export; JSON import (round-trip safe)
- **Activity log** — every create/move/archive/delete is recorded
- **Clean errors** — user errors print `error: ...` and exit 2, never a traceback

## Commands

| Area | Commands |
|---|---|
| Boards | `board create/list/delete` |
| Columns | `column create/list` |
| Cards | `card add/list/move/edit/archive/restore/delete` |
| Insight | `search`, `stats`, `overdue`, `activity` |
| Data | `export` (json/csv/md), `import`, `demo` |

## Architecture

See [docs/architecture.md](docs/architecture.md). In short: `cli.py` → `service.py` (validation and business rules) → `db.py` (SQLite, foreign keys on). Backup = copy the `.db` file.

## Tests

42 automated tests, all passing — full matrix in [TESTES.md](TESTES.md).

```bash
pip install pytest
python -m pytest -q   # 34 passed
```

## Limitations (declared honestly)

- Single-user, single-file: no real-time collaboration or web UI
- Search is a substring scan (fine for personal boards, not for 100k cards)
- Completion % counts cards in a column literally named "Done"

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Zero-dependency rule: standard library only.

## License

MIT — © 2026 Marcelo Sampaio. See [LICENSE](LICENSE).

---

**Versão em português:** o TaskBoard CLI é um quadro Kanban 100% local no terminal — quadros, colunas e cartões num único arquivo SQLite, sem conta, sem nuvem e sem dependências. Instalação e uso completos acima; rode `taskboard demo` para ver funcionando em segundos.
