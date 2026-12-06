import json

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
import httpx
import pytest
from sqlalchemy import text

from backend.app import database, suggestions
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


SUGGESTION = {
    "title": "Draft the project guide",
    "description": "Write an outline and confirm the intended audience.",
    "priority": "high",
    "next_steps": ["List the guide topics", "Share the outline for review"],
}
REQUEST = {"title": "Draft", "priority": "medium", "confirmed": True}


def gemini_candidate(answer, finish_reason="STOP"):
    return {"candidates": [{
        "finishReason": finish_reason,
        "content": {"parts": [{"text": json.dumps(answer)}]},
    }]}


@pytest.fixture
def gemini(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic-test-key")

    def install(handler):
        requests = []

        def capture(request):
            requests.append(request)
            return handler(request)

        def post(url, *, timeout, **kwargs):
            with httpx.Client(transport=httpx.MockTransport(capture), timeout=timeout) as client:
                return client.post(url, **kwargs)

        monkeypatch.setattr(suggestions.httpx, "post", post)
        return requests

    return install


def test_core_workflows_without_gemini_key(migrated_engine, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    def unexpected_call(*args, **kwargs):
        pytest.fail("No Gemini request should be sent without credentials")

    monkeypatch.setattr(suggestions.httpx, "post", unexpected_call)
    with TestClient(create_app(migrated_engine)) as client:
        assert client.get("/api/suggestions/availability").json() == {"enabled": False}
        assert client.post("/api/suggestions", json=REQUEST).status_code == 503
        category = client.post("/api/categories", json={"name": "Work"}).json()
        task = client.post("/api/tasks", json={"title": "No key", "category_id": category["id"]}).json()
        assert task["next_steps"] == []
        assert client.patch(f"/api/tasks/{task['id']}", json={"completed": True}).json()["completed"]
        assert client.delete(f"/api/categories/{category['id']}").status_code == 204
        assert client.get("/api/tasks").json()[0]["category_id"] is None


def test_suggestion_confirmation_allowlist_preview_and_apply(migrated_engine, gemini):
    requests = gemini(lambda _: httpx.Response(200, json=gemini_candidate(SUGGESTION)))
    with TestClient(create_app(migrated_engine)) as client:
        category = client.post("/api/categories", json={"name": "Work"}).json()
        task = client.post("/api/tasks", json={
            "title": "Draft", "description": "Private notes", "category_id": category["id"],
        }).json()
        route = f"/api/tasks/{task['id']}"
        task = client.patch(route, json={"completed": True}).json()
        assert client.get("/api/suggestions/availability").json() == {"enabled": True}
        for invalid in (
            {**REQUEST, "confirmed": False},
            {**REQUEST, "confirmed": "true"},
            {**REQUEST, "category_id": category["id"]},
        ):
            assert client.post("/api/suggestions", json=invalid).status_code == 422
        assert client.post("/api/suggestions", content=json.dumps(REQUEST)).status_code == 415
        assert not requests

        for fields, expected in (
            (REQUEST, {"title": "Draft", "priority": "medium"}),
            ({**REQUEST, "description": task["description"]},
             {"title": "Draft", "priority": "medium", "description": "Private notes"}),
        ):
            preview = client.post("/api/suggestions", json=fields)
            assert preview.status_code == 200
            assert preview.json() == SUGGESTION
            request = requests[-1]
            assert str(request.url) == (
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
            )
            assert request.headers["x-goog-api-key"] == "synthetic-test-key"
            body = json.loads(request.content)
            assert json.loads(body["contents"][0]["parts"][0]["text"]) == expected
            assert body["generationConfig"]["responseMimeType"] == "application/json"
            assert set(body["generationConfig"]["responseJsonSchema"]["required"]) == set(SUGGESTION)
            assert "tools" not in body
            assert client.get("/api/tasks").json() == [task]

        assert client.patch(route, json={"next_steps": None}).status_code == 422
        assert client.patch(route, json={"next_steps": ["  "]}).status_code == 422
        applied = client.patch(route, json=preview.json())
        assert applied.json() == {**task, **SUGGESTION}
        assert len(requests) == 2

    migrated_engine.dispose()
    reopened = database.make_engine()
    try:
        with TestClient(create_app(reopened)) as client:
            assert client.get("/api/tasks").json() == [{**task, **SUGGESTION}]
    finally:
        reopened.dispose()


@pytest.mark.parametrize(("provider_status", "body", "expected_status", "message"), [
    (429, {}, 503, "quota"),
    (403, {}, 503, "denied access"),
    (500, {}, 502, "could not provide"),
    (200, {"promptFeedback": {"blockReason": "SAFETY"}}, 502, "complete suggestion"),
    (200, gemini_candidate(SUGGESTION, "MAX_TOKENS"), 502, "complete suggestion"),
    (200, gemini_candidate({**SUGGESTION, "priority": "urgent"}), 502, "invalid suggestion"),
    (200, gemini_candidate({**SUGGESTION, "next_steps": []}), 502, "invalid suggestion"),
    (200, gemini_candidate({**SUGGESTION, "next_steps": ["a" * 241]}), 502, "invalid suggestion"),
    (200, gemini_candidate({**SUGGESTION, "category_id": 1}), 502, "invalid suggestion"),
    (200, "not a JSON envelope", 502, "invalid suggestion"),
])
def test_provider_errors_do_not_affect_task_management(
    migrated_engine, gemini, provider_status, body, expected_status, message,
):
    def respond(_):
        if isinstance(body, str):
            return httpx.Response(provider_status, content=body)
        return httpx.Response(provider_status, json={**body, "diagnostic": "private provider diagnostic"})

    requests = gemini(respond)
    with TestClient(create_app(migrated_engine)) as client:
        response = client.post("/api/suggestions", json=REQUEST)
        assert response.status_code == expected_status
        assert message in response.json()["detail"]
        assert "private provider diagnostic" not in response.text
        assert client.post("/api/tasks", json={"title": "Still works"}).status_code == 201
        assert len(requests) == 1


def test_gemini_timeout(migrated_engine, gemini):
    def time_out(request):
        raise httpx.ReadTimeout("private timeout detail", request=request)

    requests = gemini(time_out)
    with TestClient(create_app(migrated_engine)) as client:
        result = client.post("/api/suggestions", json=REQUEST)
        assert result.status_code == 504
        assert "too long" in result.json()["detail"]
        assert "private timeout detail" not in result.text
        assert client.get("/api/tasks").json() == []
        assert len(requests) == 1


def test_migration_preserves_existing_tasks_across_upgrade_and_downgrade(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "existing.sqlite3")
    config = Config("backend/alembic.ini")
    command.upgrade(config, "0001")
    engine = database.make_engine()
    try:
        with engine.begin() as connection:
            connection.execute(text(
                "INSERT INTO tasks (title, description, priority, completed) VALUES ('Old', 'Keep', 'low', 1)"
            ))
        command.upgrade(config, "head")
        with TestClient(create_app(engine)) as client:
            assert client.get("/api/tasks").json() == [{
                "id": 1, "title": "Old", "description": "Keep", "priority": "low",
                "category_id": None, "completed": True, "next_steps": [],
            }]
            assert client.patch("/api/tasks/1", json={"next_steps": ["New step"]}).status_code == 200
        command.downgrade(config, "0001")
        with engine.connect() as connection:
            row = connection.execute(text("SELECT * FROM tasks")).mappings().one()
            assert dict(row) == {
                "id": 1, "title": "Old", "description": "Keep", "priority": "low",
                "category_id": None, "completed": 1,
            }
    finally:
        engine.dispose()
