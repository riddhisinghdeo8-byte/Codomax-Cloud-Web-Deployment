
import os
import sqlite3

# Use a separate database for testing
os.environ["DATABASE_PATH"] = os.path.join(
    os.path.dirname(__file__), "test_tasks.db"
)

import app.app as app_module


def setup_test_database(tmp_path, monkeypatch):
    database = tmp_path / "test_tasks.db"
    monkeypatch.setattr(app_module, "DATABASE", str(database))
    app_module.init_db()
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client(), database


def test_health_endpoint(tmp_path, monkeypatch):
    client, database = setup_test_database(tmp_path, monkeypatch)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json == {"status": "healthy"}


def test_home_page_loads(tmp_path, monkeypatch):
    client, database = setup_test_database(tmp_path, monkeypatch)

    response = client.get("/")

    assert response.status_code == 200
    assert b"Cloud Task Manager" in response.data


def test_add_task(tmp_path, monkeypatch):
    client, database = setup_test_database(tmp_path, monkeypatch)

    response = client.post("/", data={"task": "Learn CI/CD"})

    assert response.status_code == 302

    conn = sqlite3.connect(database)
    tasks = conn.execute("SELECT task FROM tasks").fetchall()
    conn.close()

    assert ("Learn CI/CD",) in tasks
