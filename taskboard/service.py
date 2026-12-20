from __future__ import annotations
from datetime import date
from .db import Store
from .errors import ValidationError
from .models import normalize_labels, validate_due, validate_priority, validate_title

class Service:
    def __init__(self, store: Store): self.store = store
    def create_board(self, name, description=""):
        name = validate_title(name, "board name")
        try: return self.store.create_board(name, (description or "").strip())
        except Exception as exc:
            if "UNIQUE" in str(exc): raise ValidationError(f"a board named {name!r} already exists") from None
            raise
    def create_column(self, board_id, name):
        name = validate_title(name, "column name")
        try: return self.store.create_column(board_id, name)
        except Exception as exc:
            if "UNIQUE" in str(exc): raise ValidationError(f"column {name!r} already exists on this board") from None
            raise
    def add_card(self, column_id, title, description="", priority="medium", due=None, labels=None):
        return self.store.create_card(column_id, validate_title(title), (description or "").strip(), validate_priority(priority), validate_due(due), normalize_labels(labels))
    def edit_card(self, card_id, title=None, description=None, priority=None, due=None, labels=None):
        fields = {}
        if title is not None: fields["title"] = validate_title(title)
        if description is not None: fields["description"] = description.strip()
        if priority is not None: fields["priority"] = validate_priority(priority)
        if due is not None: fields["due"] = validate_due(due if due != "none" else None)
        if labels is not None: fields["labels"] = normalize_labels(labels)
        return self.store.update_card(card_id, **fields)
    def search(self, board_id, query):
        q = (query or "").strip().lower()
        if not q: raise ValidationError("search query must not be empty")
        return [c for c in self.store.list_cards(board_id=board_id, include_archived=True) if q in c.title.lower() or q in c.description.lower() or q in " ".join(c.labels)]
    def overdue(self, board_id, today=None):
        return [c for c in self.store.list_cards(board_id=board_id) if c.is_overdue(today)]
    def stats(self, board_id):
        board = self.store.get_board(board_id); cols = self.store.list_columns(board_id)
        cards = self.store.list_cards(board_id=board_id, include_archived=True)
        active = [c for c in cards if not c.archived]
        by_col = {col.name: len([c for c in active if c.column_id == col.id]) for col in cols}
        by_pri = {}
        for c in active: by_pri[c.priority] = by_pri.get(c.priority, 0) + 1
        labels = {}
        for c in active:
            for lab in c.labels: labels[lab] = labels.get(lab, 0) + 1
        done_ids = {col.id for col in cols if col.name.strip().lower() == "done"}
        done = len([c for c in active if c.column_id in done_ids])
        return {"board": board.name, "columns": by_col, "total_active": len(active), "archived": len(cards)-len(active), "done": done, "completion_pct": round(100*done/len(active),1) if active else 0.0, "overdue": len(self.overdue(board_id)), "by_priority": by_pri, "labels": labels}
