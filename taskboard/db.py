from __future__ import annotations
import json, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from .errors import NotFoundError
from .models import Board, Card, Column

SCHEMA = """
CREATE TABLE IF NOT EXISTS boards(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, description TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS columns(id INTEGER PRIMARY KEY AUTOINCREMENT, board_id INTEGER NOT NULL REFERENCES boards(id) ON DELETE CASCADE, name TEXT NOT NULL, position INTEGER NOT NULL DEFAULT 0, UNIQUE(board_id, name));
CREATE TABLE IF NOT EXISTS cards(id INTEGER PRIMARY KEY AUTOINCREMENT, column_id INTEGER NOT NULL REFERENCES columns(id) ON DELETE CASCADE, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', priority TEXT NOT NULL DEFAULT 'medium', due TEXT, labels TEXT NOT NULL DEFAULT '[]', position INTEGER NOT NULL DEFAULT 0, archived INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL, action TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '');
"""
def now_iso() -> str: return datetime.now(timezone.utc).isoformat(timespec="seconds")
DEFAULT_COLUMNS = ("To Do", "In Progress", "Done")

class Store:
    def __init__(self, path: str | Path):
        self.path = Path(path); self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.path)); self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON"); self.conn.executescript(SCHEMA); self.conn.commit()
    def close(self): self.conn.close()
    def __enter__(self): return self
    def __exit__(self, *a): self.close()
    def _log(self, action, detail=""):
        self.conn.execute("INSERT INTO activity(ts,action,detail) VALUES(?,?,?)", (now_iso(), action, detail))
    # boards
    def create_board(self, name, description="", with_defaults=True):
        cur = self.conn.execute("INSERT INTO boards(name,description,created_at) VALUES(?,?,?)", (name, description, now_iso()))
        bid = cur.lastrowid
        if with_defaults:
            for i, cname in enumerate(DEFAULT_COLUMNS): self.conn.execute("INSERT INTO columns(board_id,name,position) VALUES(?,?,?)", (bid, cname, i))
        self._log("board.create", name); self.conn.commit(); return self.get_board(bid)
    def get_board(self, board_id):
        row = self.conn.execute("SELECT * FROM boards WHERE id=?", (board_id,)).fetchone()
        if row is None: raise NotFoundError(f"board {board_id} not found")
        return Board(row["id"], row["name"], row["description"], row["created_at"])
    def get_board_by_name(self, name):
        row = self.conn.execute("SELECT * FROM boards WHERE name=?", (name,)).fetchone()
        if row is None: raise NotFoundError(f"board named {name!r} not found")
        return Board(row["id"], row["name"], row["description"], row["created_at"])
    def list_boards(self):
        return [Board(r["id"], r["name"], r["description"], r["created_at"]) for r in self.conn.execute("SELECT * FROM boards ORDER BY id")]
    def delete_board(self, board_id):
        self.get_board(board_id); self.conn.execute("DELETE FROM boards WHERE id=?", (board_id,)); self._log("board.delete", str(board_id)); self.conn.commit()
    # columns
    def create_column(self, board_id, name):
        self.get_board(board_id)
        pos = self.conn.execute("SELECT COALESCE(MAX(position),-1)+1 AS p FROM columns WHERE board_id=?", (board_id,)).fetchone()["p"]
        cur = self.conn.execute("INSERT INTO columns(board_id,name,position) VALUES(?,?,?)", (board_id, name, pos))
        self._log("column.create", name); self.conn.commit(); return self.get_column(cur.lastrowid)
    def get_column(self, column_id):
        row = self.conn.execute("SELECT * FROM columns WHERE id=?", (column_id,)).fetchone()
        if row is None: raise NotFoundError(f"column {column_id} not found")
        return Column(row["id"], row["board_id"], row["name"], row["position"])
    def list_columns(self, board_id):
        self.get_board(board_id)
        return [Column(r["id"], r["board_id"], r["name"], r["position"]) for r in self.conn.execute("SELECT * FROM columns WHERE board_id=? ORDER BY position,id", (board_id,))]
    # cards
    def _row_to_card(self, r):
        return Card(r["id"], r["column_id"], r["title"], r["description"], r["priority"], r["due"], json.loads(r["labels"]), r["position"], bool(r["archived"]), r["created_at"], r["updated_at"])
    def create_card(self, column_id, title, description="", priority="medium", due=None, labels=None):
        self.get_column(column_id)
        pos = self.conn.execute("SELECT COALESCE(MAX(position),-1)+1 AS p FROM cards WHERE column_id=?", (column_id,)).fetchone()["p"]
        ts = now_iso()
        cur = self.conn.execute("INSERT INTO cards(column_id,title,description,priority,due,labels,position,archived,created_at,updated_at) VALUES(?,?,?,?,?,?,?,0,?,?)", (column_id, title, description, priority, due, json.dumps(labels or []), pos, ts, ts))
        self._log("card.create", title); self.conn.commit(); return self.get_card(cur.lastrowid)
    def get_card(self, card_id):
        row = self.conn.execute("SELECT * FROM cards WHERE id=?", (card_id,)).fetchone()
        if row is None: raise NotFoundError(f"card {card_id} not found")
        return self._row_to_card(row)
    def list_cards(self, column_id=None, board_id=None, include_archived=False):
        q = "SELECT c.* FROM cards c JOIN columns col ON col.id=c.column_id WHERE 1=1"; args=[]
        if column_id is not None: q += " AND c.column_id=?"; args.append(column_id)
        if board_id is not None: q += " AND col.board_id=?"; args.append(board_id)
        if not include_archived: q += " AND c.archived=0"
        q += " ORDER BY c.column_id, c.position, c.id"
        return [self._row_to_card(r) for r in self.conn.execute(q, args)]
    def update_card(self, card_id, **fields):
        card = self.get_card(card_id)
        allowed = {"title","description","priority","due","labels"}
        sets, args = [], []
        for k, v in fields.items():
            if k not in allowed or v is None and k != "due": continue
            sets.append(f"{k}=?"); args.append(json.dumps(v) if k=="labels" else v)
        if sets:
            sets.append("updated_at=?"); args.append(now_iso()); args.append(card_id)
            self.conn.execute(f"UPDATE cards SET {', '.join(sets)} WHERE id=?", args)
            self._log("card.update", str(card_id)); self.conn.commit()
        return self.get_card(card_id)
    def move_card(self, card_id, target_column_id):
        from .errors import ValidationError
        card = self.get_card(card_id); target = self.get_column(target_column_id); current = self.get_column(card.column_id)
        if target.board_id != current.board_id: raise ValidationError("cannot move a card to a column of another board")
        pos = self.conn.execute("SELECT COALESCE(MAX(position),-1)+1 AS p FROM cards WHERE column_id=?", (target_column_id,)).fetchone()["p"]
        self.conn.execute("UPDATE cards SET column_id=?, position=?, updated_at=? WHERE id=?", (target_column_id, pos, now_iso(), card_id))
        self._log("card.move", f"{card_id}->{target_column_id}"); self.conn.commit(); return self.get_card(card_id)
    def set_archived(self, card_id, archived):
        self.get_card(card_id)
        self.conn.execute("UPDATE cards SET archived=?, updated_at=? WHERE id=?", (1 if archived else 0, now_iso(), card_id))
        self._log("card.archive" if archived else "card.restore", str(card_id)); self.conn.commit(); return self.get_card(card_id)
    def delete_card(self, card_id):
        self.get_card(card_id); self.conn.execute("DELETE FROM cards WHERE id=?", (card_id,)); self._log("card.delete", str(card_id)); self.conn.commit()
    def activity(self, limit=50):
        from .errors import ValidationError
        if not isinstance(limit, int) or limit < 1: raise ValidationError("activity --limit must be a positive integer")
        return [(r["ts"], r["action"], r["detail"]) for r in self.conn.execute("SELECT * FROM activity ORDER BY id DESC LIMIT ?", (limit,))]
