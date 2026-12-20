from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date
from .errors import ValidationError

PRIORITIES = ("low", "medium", "high", "urgent")

def validate_priority(value: str) -> str:
    v = (value or "medium").strip().lower()
    if v not in PRIORITIES:
        raise ValidationError(f"invalid priority {value!r}; choose one of {', '.join(PRIORITIES)}")
    return v

def validate_title(value: str, field_name: str = "title") -> str:
    v = (value or "").strip()
    if not v:
        raise ValidationError(f"{field_name} must not be empty")
    if len(v) > 200:
        raise ValidationError(f"{field_name} must be at most 200 characters")
    return v

def validate_due(value: str | None) -> str | None:
    if value in (None, ""):
        return None
    try:
        parsed = date.fromisoformat(str(value).strip())
    except ValueError:
        raise ValidationError(f"invalid due date {value!r}; use YYYY-MM-DD") from None
    return parsed.isoformat()

def normalize_labels(labels) -> list[str]:
    out = []
    for raw in labels or []:
        for part in str(raw).split(","):
            lab = part.strip().lower()
            if lab and lab not in out:
                if len(lab) > 30: raise ValidationError(f"label {lab!r} is longer than 30 characters")
                out.append(lab)
    return sorted(out)

@dataclass
class Board:
    id: int; name: str; description: str = ""; created_at: str = ""

@dataclass
class Column:
    id: int; board_id: int; name: str; position: int = 0

@dataclass
class Card:
    id: int; column_id: int; title: str; description: str = ""
    priority: str = "medium"; due: str | None = None
    labels: list[str] = field(default_factory=list)
    position: int = 0; archived: bool = False
    created_at: str = ""; updated_at: str = ""
    def is_overdue(self, today: date | None = None) -> bool:
        if not self.due or self.archived: return False
        return date.fromisoformat(self.due) < (today or date.today())
