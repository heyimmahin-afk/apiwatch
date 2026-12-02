from apiwatch.storage import (
    add_endpoint, connect, get_endpoint, get_endpoints, get_history,
    remove_endpoint, save_check,
)


def test_add_list_remove_endpoint(tmp_path):
    db = connect(tmp_path / "test.db")
    add_endpoint(db, "local", "http://localhost:8000/health")
    assert get_endpoint(db, "local")["url"] == "http://localhost:8000/health"
    assert len(get_endpoints(db)) == 1
    assert remove_endpoint(db, "local") is True
    assert get_endpoints(db) == []
    db.close()


def test_history_persists_check(tmp_path):
    db = connect(tmp_path / "test.db")
    add_endpoint(db, "local", "http://localhost:8000")
    endpoint = get_endpoint(db, "local")
    save_check(db, endpoint["id"], True, 200, 12.5, None)
    rows = get_history(db, "local")
    assert len(rows) == 1
    assert rows[0]["success"] == 1
    assert rows[0]["status_code"] == 200
    db.close()
