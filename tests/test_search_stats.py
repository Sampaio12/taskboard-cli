from datetime import date, timedelta
def test_search_by_title_label_description(env):
    store, svc, board, cols = env
    svc.add_card(cols[0].id, "Deploy API", description="ship it", labels=["ops"])
    svc.add_card(cols[0].id, "Write docs")
    assert len(svc.search(board.id, "deploy")) == 1
    assert len(svc.search(board.id, "OPS")) == 1
    assert len(svc.search(board.id, "ship")) == 1
    assert svc.search(board.id, "zzz") == []
def test_search_empty_query(env):
    store, svc, board, cols = env
    import pytest
    from taskboard.errors import ValidationError
    with pytest.raises(ValidationError): svc.search(board.id, "  ")
def test_overdue_detection(env):
    store, svc, board, cols = env
    yesterday = (date.today() - timedelta(days=1)).isoformat(); tomorrow = (date.today() + timedelta(days=1)).isoformat()
    svc.add_card(cols[0].id, "late", due=yesterday); svc.add_card(cols[0].id, "fine", due=tomorrow); svc.add_card(cols[0].id, "no due")
    assert [c.title for c in svc.overdue(board.id)] == ["late"]
def test_archived_not_overdue(env):
    store, svc, board, cols = env
    c = svc.add_card(cols[0].id, "old", due="2020-01-01"); store.set_archived(c.id, True)
    assert svc.overdue(board.id) == []
def test_stats(env):
    store, svc, board, cols = env
    svc.add_card(cols[0].id, "a", priority="high", labels=["x"]); svc.add_card(cols[2].id, "b")
    st = svc.stats(board.id)
    assert st["total_active"] == 2 and st["done"] == 1 and st["completion_pct"] == 50.0
    assert st["by_priority"] == {"high": 1, "medium": 1} and st["labels"] == {"x": 1}
def test_stats_empty_board(env):
    store, svc, board, cols = env
    st = svc.stats(board.id); assert st["total_active"] == 0 and st["completion_pct"] == 0.0
