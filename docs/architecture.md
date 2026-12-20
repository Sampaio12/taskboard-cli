# Architecture

```
taskboard/
  models.py     validation (titles, priorities, due dates, labels) + dataclasses
  db.py         SQLite store: boards, columns, cards, activity log (foreign keys ON)
  service.py    business rules: duplicate-name handling, search, overdue, statistics
  exporters.py  JSON / CSV / Markdown export and JSON import
  cli.py        argparse CLI; clean errors (exit 2, no traceback for user errors)
```

Data flow: CLI -> Service (validation) -> Store (SQLite). Exports read through the
Store only. The database is a single file, so backup = copy the file.
