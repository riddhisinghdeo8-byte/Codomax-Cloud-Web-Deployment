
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


from types import SimpleNamespace

import app.app as app_module


class FakeQuery:
    def __init__(self):
        self.inserted_data = None

    def select(self, *args, **kwargs):
        return self

    def eq(self, *args, **kwargs):
        return self

    def order(self, *args, **kwargs):
        return self

    def insert(self, data):
        self.inserted_data = data
        return self

    def execute(self):
        return SimpleNamespace(data=[])


class FakeSupabase:
    def __init__(self):
        self.query = FakeQuery()

    def table(self, table_name):
        assert table_name == "tasks"
        return self.query


def setup_test_client():
    app_module.app.config["TESTING"] = True
    app_module.app.config["SECRET_KEY"] = "test-secret-key"
    return app_module.app.test_client()


def test_health_endpoint():
    client = setup_test_client()

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json == {"status": "healthy"}


def test_auth_page_loads():
    client = setup_test_client()

    response = client.get("/auth")

    assert response.status_code == 200
    assert b"Create an Account" in response.data
    assert b"Login" in response.data


def test_home_requires_login():
    client = setup_test_client()

    response = client.get("/")

    assert response.status_code == 302
    assert "/auth" in response.location


def test_add_task():
    client = setup_test_client()
    fake_client = FakeSupabase()

    app_module.get_supabase = lambda access_token=None: fake_client

    with client.session_transaction() as session:
        session["access_token"] = "fake-access-token"
        session["user_id"] = "test-user-id"

    response = client.post("/", data={"task": "Learn CI/CD"})

    assert response.status_code == 302
    assert fake_client.query.inserted_data == {
        "task": "Learn CI/CD",
        "user_id": "test-user-id"
    }
