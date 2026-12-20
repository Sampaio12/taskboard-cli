from __future__ import annotations
import argparse, sqlite3, sys
from pathlib import Path
from . import __version__
from .db import Store
from .errors import TaskBoardError
from .exporters import export_csv, export_json, export_markdown, import_json
from .service import Service

def build_parser():
    p = argparse.ArgumentParser(prog="taskboard", description="Local-first Kanban board in your terminal (SQLite, zero dependencies).")
    p.add_argument("--version", action="version", version=f"taskboard {__version__}")
    p.add_argument("--db", default="taskboard.db", help="database file (default: taskboard.db)")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("board"); bs = b.add_subparsers(dest="board_cmd", required=True)
    c = bs.add_parser("create"); c.add_argument("name"); c.add_argument("--description", default="")
    bs.add_parser("list")
    d = bs.add_parser("delete"); d.add_argument("board_id", type=int)
    col = sub.add_parser("column"); cs = col.add_subparsers(dest="column_cmd", required=True)
    cc = cs.add_parser("create"); cc.add_argument("board_id", type=int); cc.add_argument("name")
    cl = cs.add_parser("list"); cl.add_argument("board_id", type=int)
    card = sub.add_parser("card"); ks = card.add_subparsers(dest="card_cmd", required=True)
    a = ks.add_parser("add"); a.add_argument("column_id", type=int); a.add_argument("title"); a.add_argument("--description", default=""); a.add_argument("--priority", default="medium"); a.add_argument("--due"); a.add_argument("--label", action="append", dest="labels")
    l = ks.add_parser("list"); l.add_argument("board_id", type=int); l.add_argument("--all", action="store_true")
    m = ks.add_parser("move"); m.add_argument("card_id", type=int); m.add_argument("column_id", type=int)
    e = ks.add_parser("edit"); e.add_argument("card_id", type=int); e.add_argument("--title"); e.add_argument("--description"); e.add_argument("--priority"); e.add_argument("--due"); e.add_argument("--label", action="append", dest="labels")
    for name in ("archive","restore","delete"):
        x = ks.add_parser(name); x.add_argument("card_id", type=int)
    s = sub.add_parser("search"); s.add_argument("board_id", type=int); s.add_argument("query")
    st = sub.add_parser("stats"); st.add_argument("board_id", type=int)
    o = sub.add_parser("overdue"); o.add_argument("board_id", type=int)
    ex = sub.add_parser("export"); ex.add_argument("board_id", type=int); ex.add_argument("--format", choices=["json","csv","md"], default="json"); ex.add_argument("--out")
    im = sub.add_parser("import"); im.add_argument("file")
    sub.add_parser("demo")
    ac = sub.add_parser("activity"); ac.add_argument("--limit", type=int, default=20)
    return p

def _card_line(c):
    due = f" due:{c.due}" if c.due else ""; labs = f" [{', '.join(c.labels)}]" if c.labels else ""; arch = " [archived]" if c.archived else ""
    return f"  #{c.id} ({c.priority}) {c.title}{due}{labs}{arch}"

def run_demo(svc, store):
    board = svc.create_board("Website Relaunch", "Demo board created by `taskboard demo`")
    cols = store.list_columns(board.id)
    svc.add_card(cols[0].id, "Write landing page copy", priority="high", due="2026-12-24", labels=["content"])
    svc.add_card(cols[0].id, "Pick colour palette", labels=["design"])
    doing = svc.add_card(cols[1].id, "Build hero section", priority="urgent", labels=["frontend"])
    svc.add_card(cols[2].id, "Reserve domain", priority="low")
    print(f"Board #{board.id} {board.name}")
    for col in cols:
        print(f"{col.name}:")
        for c in store.list_cards(column_id=col.id): print(_card_line(c))
    st = svc.stats(board.id); print(f"Stats: {st['total_active']} active cards, {st['completion_pct']}% in Done, {st['overdue']} overdue")
    return 0

def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        with Store(args.db) as store:
            svc = Service(store)
            if args.cmd == "demo": return run_demo(svc, store)
            if args.cmd == "activity":
                for ts, act, det in store.activity(args.limit): print(f"{ts}  {act}  {det}")
                return 0
            if args.cmd == "import":
                board, n = import_json(store, Path(args.file).read_text(encoding="utf-8")); print(f"Imported board #{board.id} {board.name} with {n} cards"); return 0
            if args.cmd == "board":
                if args.board_cmd == "create":
                    b = svc.create_board(args.name, args.description); print(f"Created board #{b.id}: {b.name} (columns: To Do, In Progress, Done)"); return 0
                if args.board_cmd == "list":
                    boards = store.list_boards(); print("No boards yet." if not boards else "\n".join(f"#{b.id} {b.name}" + (f" — {b.description}" if b.description else "") for b in boards)); return 0
                if args.board_cmd == "delete": store.delete_board(args.board_id); print(f"Deleted board #{args.board_id}"); return 0
            if args.cmd == "column":
                if args.column_cmd == "create":
                    c = svc.create_column(args.board_id, args.name); print(f"Created column #{c.id}: {c.name}"); return 0
                for c in store.list_columns(args.board_id): print(f"#{c.id} {c.name}")
                return 0
            if args.cmd == "card":
                if args.card_cmd == "add":
                    c = svc.add_card(args.column_id, args.title, args.description, args.priority, args.due, args.labels); print(f"Created card #{c.id}: {c.title}"); return 0
                if args.card_cmd == "list":
                    cols = store.list_columns(args.board_id)
                    if not store.list_cards(board_id=args.board_id, include_archived=args.all): print("No cards on this board.")
                    for col in cols:
                        print(f"{col.name}:")
                        for c in store.list_cards(column_id=col.id, include_archived=args.all): print(_card_line(c))
                    return 0
                if args.card_cmd == "move":
                    c = store.move_card(args.card_id, args.column_id); print(f"Moved card #{c.id} to column #{c.column_id}"); return 0
                if args.card_cmd == "edit":
                    c = svc.edit_card(args.card_id, title=args.title, description=args.description, priority=args.priority, due=args.due, labels=args.labels); print(f"Updated card #{c.id}: {c.title}"); return 0
                if args.card_cmd == "archive": store.set_archived(args.card_id, True); print(f"Archived card #{args.card_id}"); return 0
                if args.card_cmd == "restore": store.set_archived(args.card_id, False); print(f"Restored card #{args.card_id}"); return 0
                if args.card_cmd == "delete": store.delete_card(args.card_id); print(f"Deleted card #{args.card_id}"); return 0
            if args.cmd == "search":
                hits = svc.search(args.board_id, args.query); print(f"{len(hits)} match(es) for {args.query!r}:"); [print(_card_line(c)) for c in hits]; return 0
            if args.cmd == "stats":
                st = svc.stats(args.board_id); print(f"Board: {st['board']}"); print(f"Active: {st['total_active']}  Archived: {st['archived']}  Done: {st['done']} ({st['completion_pct']}%)  Overdue: {st['overdue']}")
                for k, v in st["columns"].items(): print(f"  {k}: {v}")
                print(f"By priority: {st['by_priority']}"); print(f"Labels: {st['labels']}"); return 0
            if args.cmd == "overdue":
                hits = svc.overdue(args.board_id); print(f"{len(hits)} overdue card(s):"); [print(_card_line(c)) for c in hits]; return 0
            if args.cmd == "export":
                text = {"json": export_json, "csv": export_csv, "md": export_markdown}[args.format](store, args.board_id)
                if args.out: Path(args.out).write_text(text, encoding="utf-8"); print(f"Wrote {args.out} ({len(text)} chars)")
                else: print(text)
                return 0
    except TaskBoardError as exc:
        print(f"error: {exc}", file=sys.stderr); return 2
    except FileNotFoundError as exc:
        print(f"error: file not found: {exc.filename or exc}", file=sys.stderr); return 2
    except (OSError, sqlite3.DatabaseError) as exc:
        print(f"error: {exc}", file=sys.stderr); return 2
    except Exception as exc:
        if "UNIQUE" in str(exc): print(f"error: duplicate name: {exc}", file=sys.stderr); return 2
        raise
    return 0
if __name__ == "__main__": raise SystemExit(main())
