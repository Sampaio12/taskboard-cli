import pytest
from taskboard.db import Store
from taskboard.service import Service
@pytest.fixture()
def env(tmp_path):
    store = Store(tmp_path/"t.db"); svc = Service(store)
    board = svc.create_board("Project", "desc"); cols = store.list_columns(board.id)
    yield store, svc, board, cols
    store.close()
