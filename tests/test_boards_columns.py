import pytest
from taskboard.errors import NotFoundError, ValidationError
def test_board_created_with_default_columns(env):
    store, svc, board, cols = env
    assert [c.name for c in cols] == ["To Do", "In Progress", "Done"]
def test_board_list_and_get(env):
    store, svc, board, cols = env
    assert store.get_board_by_name("Project").id == board.id
    assert len(store.list_boards()) == 1
def test_duplicate_board_name_rejected(env):
    store, svc, board, cols = env
    with pytest.raises(ValidationError): svc.create_board("Project")
def test_empty_board_name_rejected(env):
    store, svc, board, cols = env
    with pytest.raises(ValidationError): svc.create_board("   ")
def test_long_board_name_rejected(env):
    store, svc, board, cols = env
    with pytest.raises(ValidationError): svc.create_board("x"*201)
def test_missing_board_raises(env):
    store, svc, board, cols = env
    with pytest.raises(NotFoundError): store.get_board(9999)
def test_create_and_list_column(env):
    store, svc, board, cols = env
    col = svc.create_column(board.id, "Review"); assert col.position == 3
    assert [c.name for c in store.list_columns(board.id)][-1] == "Review"
def test_duplicate_column_rejected(env):
    store, svc, board, cols = env
    with pytest.raises(ValidationError): svc.create_column(board.id, "To Do")
def test_delete_board_cascades(env):
    store, svc, board, cols = env
    svc.add_card(cols[0].id, "t"); store.delete_board(board.id)
    assert store.list_boards() == []
    with pytest.raises(NotFoundError): store.get_card(1)
