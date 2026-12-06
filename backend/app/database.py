import os
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL

DATABASE_PATH = Path(
    os.environ.get("TASKS_DB", Path(__file__).resolve().parents[2] / ".build" / "tasks.sqlite3")
).resolve()


def make_engine():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(URL.create("sqlite", database=str(DATABASE_PATH)))

    @event.listens_for(engine, "connect")
    def enforce_foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    return engine
