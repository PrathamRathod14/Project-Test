# Develop Daymark in Windows PowerShell

Run the commands below from the repository root. The tested toolchain is
Python 3.12.10 and Node.js 24.15.0 with npm 11.12.1. Use the
`npm.cmd` shim; no PowerShell script activation or execution-policy change is required.

## Install and migrate

```powershell
git submodule update --init --recursive
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-test.txt
npm.cmd --prefix frontend ci
.\.venv\Scripts\python.exe -m alembic -c backend/alembic.ini upgrade head
```

The migration creates `.build/tasks.sqlite3` by default. To use a disposable
database, set `$env:TASKS_DB` to an absolute path before running the migration
and the server in the same terminal. Use a fresh path for an empty database.
Never point a disposable smoke test at an existing user's database.

## Run locally

In the first PowerShell terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:create_app --factory --host 127.0.0.1 --port 8000
```

In a second terminal:

```powershell
npm.cmd --prefix frontend run dev
```

Open [Daymark on loopback](http://127.0.0.1:5173). Stop each process with
Ctrl+C. No AI credential is needed.

## Check the application

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests --basetemp .build/task-test-tmp
npm.cmd --prefix frontend run build
```

For the milestone smoke check, start both servers with a fresh database,
create a task with a title, description, and priority, and refresh. Stop
and restart only the backend against the same database, then refresh again
and check that all fields persist. The API test checks persistence by
disposing and reopening the SQLite engine; the smoke check additionally
covers the running process and browser.

## Rebuild and review documentation

Use the separate interpreter and commands in [Project context](../PROJECT_CONTEXT.md#build-and-review).
