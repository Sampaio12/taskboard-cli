# Test matrix — TaskBoard CLI 1.0.0

Environment: Python 3.12.3, pytest in an isolated venv, `pip install -e .`. Result: **42 automated tests, 42 PASSOU, 0 FALHOU/PENDENTE/BLOQUEADO** (the 42 pytest cases cover the scenarios below, including 8 regression tests added after the independent audit).

| ID | Scenario | Expected | Evidence | Status |
|---|---|---|---|---|
| T-01 | Board created with default columns To Do/In Progress/Done | columns in order | unit test | PASSOU |
| T-02 | Duplicate board name rejected | ValidationError | unit test | PASSOU |
| T-03 | Empty / over-long board name rejected | ValidationError | unit test | PASSOU |
| T-04 | Missing board raises NotFoundError | clean error | unit test | PASSOU |
| T-05 | Custom column appended at end; duplicate column rejected | position 3 / ValidationError | unit test | PASSOU |
| T-06 | Deleting a board cascades to columns and cards | board gone, card gone | unit test | PASSOU |
| T-07 | Add card with priority, due date and comma labels | labels normalised+sorted | unit test | PASSOU |
| T-08 | Invalid priority rejected | ValidationError | unit test | PASSOU |
| T-09 | Invalid due date format rejected | ValidationError | unit test | PASSOU |
| T-10 | Empty card title rejected | ValidationError | unit test | PASSOU |
| T-11 | Move card between columns; missing target column errors | card in target only | unit test | PASSOU |
| T-12 | Edit card fields; clear due date with 'none' | fields updated | unit test | PASSOU |
| T-13 | Archive hides card, restore brings it back | list counts change | unit test | PASSOU |
| T-14 | Delete card removes it | NotFoundError after | unit test | PASSOU |
| T-15 | Repeated adds keep insertion order | 5 cards in order | unit test | PASSOU |
| T-16 | Over-long label rejected | ValidationError | unit test | PASSOU |
| T-17 | Search by title, label and description (case-insensitive) | 1 hit each | unit test | PASSOU |
| T-18 | Empty search query rejected | ValidationError | unit test | PASSOU |
| T-19 | Overdue: past due flagged, future/no-due not flagged, archived excluded | only 'late' | unit test | PASSOU |
| T-20 | Statistics: totals, done %, by priority, labels | 50.0% for 1/2 done | unit test | PASSOU |
| T-21 | Statistics on empty board | 0 active, 0.0% | unit test | PASSOU |
| T-22 | Export JSON/CSV/Markdown with comma in title | CSV quoting intact | unit test | PASSOU |
| T-23 | JSON import round-trip into a new database | 1 card preserved | unit test | PASSOU |
| T-24 | Import of invalid JSON / wrong shape rejected | ValidationError | unit test | PASSOU |
| T-25 | CLI full flow: create board, add card, list, stats, export | exit 0, card in output | CLI test | PASSOU |
| T-26 | CLI demo prints board and stats | exit 0 | CLI test | PASSOU |
| T-27 | CLI user errors are clean: duplicate board and bad priority exit 2 with 'error:' and no traceback | exit 2 | CLI test | PASSOU |
| T-28 | Activity log records board.create | log line present | CLI test | PASSOU |
| T-29 | Installed entry point works | taskboard --version -> 1.0.0 | manual run in venv | PASSOU |
| T-30 | Real demo run captured for README/banner | output matches README | manual run | PASSOU |
| T-31 | Audit D1: import with bogus priority/due rejected before writing | ValidationError, no board created | regression test | PASSOU |
| T-32 | Audit D1: import with string labels / empty title rejected | ValidationError, no board created | regression test | PASSOU |
| T-33 | Audit D2: malformed import structure leaves no orphan board | ValidationError, board list empty | regression test | PASSOU |
| T-34 | Audit D2: import of missing file via CLI is a clean error | exit 2, 'error:' | regression test | PASSOU |
| T-35 | Audit D2: corrupt database file via CLI is a clean error | exit 2, 'error:' | regression test | PASSOU |
| T-36 | Audit D3: moving a card to another board's column is rejected | ValidationError | regression test | PASSOU |
| T-37 | Audit D4: column creation appears in the activity log | column.create recorded | regression test | PASSOU |
| T-38 | Audit D6: activity --limit must be positive | ValidationError for -5 | regression test | PASSOU |

## Independent audit (VOID ELITE)

First audit verdict: FAIL — 6 defects (2 High in import validation/error handling, 1 Medium cross-board move, 3 Low). All 6 were fixed, 8 regression tests were added (34 → 42 tests, 42/42 passing) and the auditor's exact repro cases were re-run clean (bad-priority import now exits 2 with `error:`, no board is created, missing import file exits 2).
