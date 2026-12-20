from __future__ import annotations
import csv, io, json
from .db import Store

def board_to_dict(store: Store, board_id: int) -> dict:
    board = store.get_board(board_id); cols = []
    for col in store.list_columns(board_id):
        cards = [ {"id": c.id, "title": c.title, "description": c.description, "priority": c.priority, "due": c.due, "labels": c.labels, "archived": c.archived} for c in store.list_cards(column_id=col.id, include_archived=True) ]
        cols.append({"id": col.id, "name": col.name, "position": col.position, "cards": cards})
    return {"board": {"id": board.id, "name": board.name, "description": board.description, "created_at": board.created_at}, "columns": cols}
def export_json(store, board_id) -> str: return json.dumps(board_to_dict(store, board_id), indent=2, ensure_ascii=False)
def export_csv(store, board_id) -> str:
    out = io.StringIO(); wcsv = csv.writer(out); wcsv.writerow(["card_id","column","title","description","priority","due","labels","archived"])
    cols = {c.id: c.name for c in store.list_columns(board_id)}
    for card in store.list_cards(board_id=board_id, include_archived=True):
        wcsv.writerow([card.id, cols.get(card.column_id,""), card.title, card.description, card.priority, card.due or "", ";".join(card.labels), "yes" if card.archived else "no"])
    return out.getvalue()
def export_markdown(store, board_id) -> str:
    data = board_to_dict(store, board_id); lines = [f"# {data['board']['name']}", ""]
    if data["board"]["description"]: lines += [data["board"]["description"], ""]
    for col in data["columns"]:
        lines += [f"## {col['name']} ({len(col['cards'])})", ""]
        for c in col["cards"]:
            due = f" — due {c['due']}" if c["due"] else ""; labs = f" [{', '.join(c['labels'])}]" if c["labels"] else ""
            arch = " (archived)" if c["archived"] else ""
            lines.append(f"- **#{c['id']} {c['title']}** ({c['priority']}){due}{labs}{arch}")
            if c["description"]: lines.append(f"  {c['description']}")
        lines.append("")
    return "\n".join(lines)
def import_json(store: Store, text: str):
    from .errors import ValidationError
    from .models import normalize_labels, validate_due, validate_priority, validate_title
    try: data = json.loads(text)
    except json.JSONDecodeError as exc: raise ValidationError(f"invalid JSON: {exc.msg}") from None
    if not isinstance(data, dict) or "board" not in data or "columns" not in data: raise ValidationError("import file must contain 'board' and 'columns'")
    if not isinstance(data["board"], dict): raise ValidationError("'board' must be an object")
    if not isinstance(data["columns"], list): raise ValidationError("'columns' must be a list")
    # Validate EVERYTHING before writing anything, so a bad file never poisons the database.
    name = validate_title(str(data["board"].get("name") or ""), "board name")
    description = str(data["board"].get("description", "") or "")
    parsed = []
    for col in data["columns"]:
        if not isinstance(col, dict): raise ValidationError("each column must be an object")
        col_name = validate_title(str(col.get("name") or ""), "column name")
        raw_cards = col.get("cards", [])
        if not isinstance(raw_cards, list): raise ValidationError(f"'cards' of column {col_name!r} must be a list")
        cards = []
        for c in raw_cards:
            if not isinstance(c, dict): raise ValidationError("each card must be an object")
            labels = c.get("labels", [])
            if not isinstance(labels, list): raise ValidationError("card 'labels' must be a list of strings")
            cards.append({"title": validate_title(str(c.get("title") or "")), "description": str(c.get("description", "") or ""), "priority": validate_priority(str(c.get("priority", "medium"))), "due": validate_due(c.get("due")), "labels": normalize_labels(labels), "archived": bool(c.get("archived", False))})
        parsed.append((col_name, cards))
    existing = {b.name for b in store.list_boards()}
    if name in existing: raise ValidationError(f"a board named {name!r} already exists")
    board = None
    try:
        board = store.create_board(name, description, with_defaults=False)
        count = 0
        for col_name, cards in parsed:
            column = store.create_column(board.id, col_name)
            for c in cards:
                card = store.create_card(column.id, c["title"], c["description"], c["priority"], c["due"], c["labels"])
                if c["archived"]: store.set_archived(card.id, True)
                count += 1
    except Exception:
        if board is not None:
            try: store.delete_board(board.id)
            except Exception: pass
        raise
    return board, count
