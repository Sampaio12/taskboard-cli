import json
from taskboard.cli import main
from taskboard.exporters import export_csv, export_json, export_markdown, import_json
def test_export_json_csv_md(env):
    store, svc, board, cols = env
    svc.add_card(cols[0].id, "Alpha, with comma", description="d", labels=["a"])
    data = json.loads(export_json(store, board.id)); assert data["board"]["name"] == "Project" and data["columns"][0]["cards"][0]["title"].startswith("Alpha")
    csv_text = export_csv(store, board.id); assert "Alpha, with comma" in csv_text and csv_text.splitlines()[0].startswith("card_id,column")
    md = export_markdown(store, board.id); assert "# Project" in md and "## To Do (1)" in md
def test_import_roundtrip(env, tmp_path):
    store, svc, board, cols = env
    svc.add_card(cols[1].id, "carry over", priority="urgent")
    text = export_json(store, board.id)
    from taskboard.db import Store
    other = Store(tmp_path/"o.db"); new_board, n = import_json(other, text)
    assert n == 1 and other.list_cards(board_id=new_board.id)[0].title == "carry over"; other.close()
def test_import_invalid_json(env):
    store, svc, board, cols = env
    import pytest
    from taskboard.errors import ValidationError
    with pytest.raises(ValidationError): import_json(store, "{not json")
    with pytest.raises(ValidationError): import_json(store, '{"x": 1}')
def test_cli_full_flow(tmp_path, capsys):
    db = str(tmp_path/"cli.db")
    assert main(["--db", db, "board", "create", "Sprint"]) == 0
    assert main(["--db", db, "card", "add", "1", "First task", "--priority", "high"]) == 0
    assert main(["--db", db, "card", "list", "1"]) == 0
    out = capsys.readouterr().out; assert "First task" in out
    assert main(["--db", db, "stats", "1"]) == 0
    assert main(["--db", db, "export", "1", "--format", "md"]) == 0
def test_cli_demo(tmp_path, capsys):
    assert main(["--db", str(tmp_path/"d.db"), "demo"]) == 0
    out = capsys.readouterr().out; assert "Website Relaunch" in out and "Stats:" in out
def test_cli_errors_are_clean(tmp_path, capsys):
    db = str(tmp_path/"e.db")
    assert main(["--db", db, "board", "create", "B"]) == 0
    assert main(["--db", db, "board", "create", "B"]) == 2
    assert main(["--db", db, "card", "add", "1", "x", "--priority", "nope"]) == 2
    assert "error:" in capsys.readouterr().err
def test_cli_activity(tmp_path, capsys):
    db = str(tmp_path/"a.db"); assert main(["--db", db, "demo"]) == 0; capsys.readouterr()
    assert main(["--db", db, "activity"]) == 0; assert "board.create" in capsys.readouterr().out


# Regression tests for the independent audit (D1-D6)
import pytest
from taskboard.errors import ValidationError
def test_import_rejects_bad_priority_and_due(tmp_path):
    from taskboard.db import Store
    st = Store(tmp_path/"x.db")
    bad = '{"board":{"name":"Bad"},"columns":[{"name":"C","cards":[{"title":"T","priority":"BOGUS","due":"not-a-date"}]}]}'
    with pytest.raises(ValidationError): import_json(st, bad)
    assert st.list_boards() == []; st.close()
def test_import_rejects_string_labels_and_empty_title(tmp_path):
    from taskboard.db import Store
    st = Store(tmp_path/"x.db")
    with pytest.raises(ValidationError): import_json(st, '{"board":{"name":"B"},"columns":[{"name":"C","cards":[{"title":"T","labels":"backend"}]}]}')
    with pytest.raises(ValidationError): import_json(st, '{"board":{"name":"B"},"columns":[{"name":"C","cards":[{"title":""}]}]}')
    assert st.list_boards() == []; st.close()
def test_import_malformed_structure_no_orphan_board(tmp_path):
    from taskboard.db import Store
    st = Store(tmp_path/"x.db")
    with pytest.raises(ValidationError): import_json(st, '{"board":{"name":"Y"},"columns":"notalist"}')
    with pytest.raises(ValidationError): import_json(st, '{"board":{"name":"Y"},"columns":[{"name":"C","cards":"oops"}]}')
    assert st.list_boards() == []; st.close()
def test_move_cross_board_rejected(env):
    store, svc, board, cols = env
    other = svc.create_board("Other"); ocols = store.list_columns(other.id)
    c = svc.add_card(cols[0].id, "x")
    with pytest.raises(ValidationError): store.move_card(c.id, ocols[0].id)
def test_column_create_is_logged(env):
    store, svc, board, cols = env
    svc.create_column(board.id, "Extra")
    assert any(a == "column.create" for _, a, _ in store.activity())
def test_activity_limit_validated(env):
    store, svc, board, cols = env
    with pytest.raises(ValidationError): store.activity(-5)
def test_cli_import_missing_file_is_clean(tmp_path, capsys):
    assert main(["--db", str(tmp_path/"m.db"), "import", str(tmp_path/"nope.json")]) == 2
    assert "error:" in capsys.readouterr().err
def test_cli_corrupt_db_is_clean(tmp_path, capsys):
    bad = tmp_path/"bad.db"; bad.write_text("not a database")
    assert main(["--db", str(bad), "board", "list"]) == 2
    assert "error:" in capsys.readouterr().err
