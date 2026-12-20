import pytest
from taskboard.errors import NotFoundError, ValidationError
def test_add_and_get_card(env):
    store, svc, board, cols = env
    c = svc.add_card(cols[0].id, "Fix bug", priority="high", due="2026-12-30", labels=["Backend, urgent"])
    assert c.priority == "high" and c.labels == ["backend", "urgent"] and store.get_card(c.id).title == "Fix bug"
def test_invalid_priority(env):
    store, svc, board, cols = env
    with pytest.raises(ValidationError): svc.add_card(cols[0].id, "x", priority="critical")
def test_invalid_due_date(env):
    store, svc, board, cols = env
    with pytest.raises(ValidationError): svc.add_card(cols[0].id, "x", due="30/12/2026")
def test_empty_title(env):
    store, svc, board, cols = env
    with pytest.raises(ValidationError): svc.add_card(cols[0].id, " ")
def test_move_card(env):
    store, svc, board, cols = env
    c = svc.add_card(cols[0].id, "move me"); moved = store.move_card(c.id, cols[2].id)
    assert moved.column_id == cols[2].id and store.list_cards(column_id=cols[0].id) == []
def test_move_to_missing_column(env):
    store, svc, board, cols = env
    c = svc.add_card(cols[0].id, "x")
    with pytest.raises(NotFoundError): store.move_card(c.id, 9999)
def test_edit_card(env):
    store, svc, board, cols = env
    c = svc.add_card(cols[0].id, "old"); e = svc.edit_card(c.id, title="new", priority="urgent", due="2027-01-01")
    assert (e.title, e.priority, e.due) == ("new", "urgent", "2027-01-01")
def test_edit_clear_due_with_none_keyword(env):
    store, svc, board, cols = env
    c = svc.add_card(cols[0].id, "x", due="2027-01-01"); assert svc.edit_card(c.id, due="none").due is None
def test_archive_hides_and_restore(env):
    store, svc, board, cols = env
    c = svc.add_card(cols[0].id, "x"); store.set_archived(c.id, True)
    assert store.list_cards(board_id=board.id) == [] and len(store.list_cards(board_id=board.id, include_archived=True)) == 1
    store.set_archived(c.id, False); assert len(store.list_cards(board_id=board.id)) == 1
def test_delete_card(env):
    store, svc, board, cols = env
    c = svc.add_card(cols[0].id, "x"); store.delete_card(c.id)
    with pytest.raises(NotFoundError): store.get_card(c.id)
def test_repeated_add_keeps_order(env):
    store, svc, board, cols = env
    for i in range(5): svc.add_card(cols[0].id, f"card {i}")
    assert [c.title for c in store.list_cards(column_id=cols[0].id)] == [f"card {i}" for i in range(5)]
def test_long_label_rejected(env):
    store, svc, board, cols = env
    with pytest.raises(ValidationError): svc.add_card(cols[0].id, "x", labels=["y"*31])
