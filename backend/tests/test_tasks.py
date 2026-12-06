from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from backend.app import database
from backend.app.main import create_app


def test_task_survives_reopening_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "tasks.sqlite3")
    command.upgrade(Config("backend/alembic.ini"), "head")
    engine = database.make_engine()
    with TestClient(create_app(engine)) as client:
        assert client.get("/api/tasks").json() == []
        assert client.post("/api/tasks", json={"title": "   "}).status_code == 422
        assert client.post("/api/tasks", json={"title": "Draft", "priority": "urgent"}).status_code == 422
        response = client.post("/api/tasks", json={"title": "  Draft guide  ", "priority": "high"})
        assert response.status_code == 201
        created = response.json()
        assert created["title"] == "Draft guide"
        assert not created["completed"]
    engine.dispose()

    reopened = database.make_engine()
    with TestClient(create_app(reopened)) as client:
        assert client.get("/api/tasks").json() == [created]
    reopened.dispose()
