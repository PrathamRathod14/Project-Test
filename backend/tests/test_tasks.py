from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import pytest

from backend.app import database
from backend.app.main import create_app


@pytest.fixture
def migrated_engine(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "tasks.sqlite3")
    command.upgrade(Config("backend/alembic.ini"), "head")
    engine = database.make_engine()
    yield engine
    engine.dispose()


def test_task_survives_reopening_database(migrated_engine):
    engine = migrated_engine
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


def test_task_lifecycle_and_partial_updates(migrated_engine):
    with TestClient(create_app(migrated_engine)) as client:
        schema = client.get("/openapi.json").json()["components"]["schemas"]["TaskUpdate"]
        assert not schema.get("required")
        for field in ("title", "description", "priority"):
            assert schema["properties"][field]["type"] == "string"
        assert schema["properties"]["completed"]["type"] == "boolean"
        assert {"type": "null"} in schema["properties"]["category_id"]["anyOf"]

        original = client.post("/api/tasks", json={"title": "Draft"}).json()
        newer = client.post("/api/tasks", json={"title": "Review"}).json()
        route = f"/api/tasks/{original['id']}"
        category = client.post("/api/categories", json={"name": "Work"}).json()
        edits = {"title": "Draft guide", "description": "First pass", "priority": "high", "category_id": category["id"]}
        updated = {**original, **edits}
        assert client.patch(route, json=edits).json() == updated
        assert client.patch(route, json={"completed": True}).json() == {**updated, "completed": True}
        assert client.patch(route, json={"completed": False}).json() == updated
        assert client.patch(route, json={"category_id": None}).json() == {**updated, "category_id": None}

        assert client.patch(route, json={"title": " "}).status_code == 422
        assert client.patch(route, json={"priority": None}).status_code == 422
        assert client.patch(route, json={"category_id": 999}).status_code == 404
        assert client.get("/api/tasks").json() == [newer, {**updated, "category_id": None}]
        assert client.delete(route).status_code == 204
        assert client.patch(route, json={"completed": True}).status_code == 404
        assert client.delete(route).status_code == 404
        assert client.get("/api/tasks").json() == [newer]


def test_category_deletion_preserves_tasks_after_database_reopen(migrated_engine):
    with TestClient(create_app(migrated_engine)) as client:
        assert client.post("/api/categories", json={"name": " "}).status_code == 422
        assert client.post("/api/tasks", json={"title": "Draft", "category_id": 999}).status_code == 404
        result = client.post("/api/categories", json={"name": "  Work  "})
        assert result.status_code == 201
        category = result.json()
        assert category["name"] == "Work"
        other = client.post("/api/categories", json={"name": "Personal"}).json()
        route = f"/api/categories/{category['id']}"
        task = client.post("/api/tasks", json={"title": "Draft", "category_id": category["id"]}).json()
        other_task = client.post("/api/tasks", json={"title": "Shop", "category_id": other["id"]}).json()
        assert client.post("/api/categories", json={"name": "Work"}).status_code == 409
        assert client.patch(route, json={"name": "Personal"}).status_code == 409
        assert client.patch(route, json={"name": "Project"}).json() == {**category, "name": "Project"}
        assert client.get("/api/categories").json() == [other, {**category, "name": "Project"}]
        assert client.get("/api/tasks").json() == [other_task, task]
        assert client.delete(route).status_code == 204
        assert client.delete(route).status_code == 404

    migrated_engine.dispose()
    reopened = database.make_engine()
    try:
        with TestClient(create_app(reopened)) as client:
            assert client.get("/api/categories").json() == [other]
            assert client.get("/api/tasks").json() == [other_task, {**task, "category_id": None}]
    finally:
        reopened.dispose()
