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

## Configure Gemini (optional)

In the backend PowerShell terminal, set `GEMINI_API_KEY` before starting
Uvicorn. For free quota where eligible, use a key from your [Google AI
Studio](https://aistudio.google.com/apikey) project on the free tier. The
Google project determines quota and billing; Daymark cannot force free
pricing for a paid project's key.

```powershell
# Prompts without echoing the key or putting it in your command history.
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new(
    '', (Read-Host 'Gemini API key' -AsSecureString)
).Password
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:create_app --factory --host 127.0.0.1 --port 8000
```

Do not put the key in frontend settings, files, or Git. To turn suggestions
off, stop Uvicorn, run `Remove-Item Env:GEMINI_API_KEY -ErrorAction
SilentlyContinue`, and restart it. All task and category controls remain
available. For an existing installation, run `alembic upgrade head` using
the interpreter and config in [Install and migrate](#install-and-migrate)
before restarting on this release.

## Check the application

```powershell
$taskTestTmp = '.build/task-test-' + [guid]::NewGuid().ToString('N')
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider backend/tests --basetemp $taskTestTmp
npm.cmd --prefix frontend run build
```

For a browser smoke check, migrate a fresh disposable database and start
both servers. To check the built client rather than the dev server, run
`npm.cmd exec -- vite preview` from the `frontend` directory after the build.

1. Create Work and Personal categories. Add four tasks: an open high-priority
   Work task, an open low-priority Work task, an open high-priority Personal
   task, and a high-priority Work task to complete.
2. Edit the first task's title and description, then rename Work to Project.
   Select Project, High, and Open together. Only the edited task should match.
   Complete it, switch to Completed, reopen it, and switch back to Open.
3. Delete Project. Its tasks should remain and show Uncategorized; select the
   Uncategorized filter to confirm. Clear the filters, dismiss the confirmation
   for deleting the Personal task once, then delete it.
4. Refresh, then restart only the backend against the same database and
   refresh again. Check the edited fields, reopened and completed statuses,
   surviving uncategorized tasks, remaining category and deleted task.
5. Narrow the browser to 390 px and check that the page stays within the
   viewport. Use Tab to reach the filters.

The API tests also open a newly migrated database and check persistence by
disposing and reopening the SQLite engine. Use a fresh pytest path for each
run so pytest does not have to remove a previously used directory.

The suggestion API tests use a deterministic fake Gemini transport, not a
key or external service. For an optional live smoke check, use a disposable
database, an eligible Gemini project, and a synthetic task. Open **Suggest
improvements**, verify the disclosure and optional description, then
generate a preview. Discard once and confirm nothing changed. Generate
again, apply explicitly, and refresh to confirm all four fields persisted.
Restart without a key and confirm normal editing, completion, filtering
and category management still work.

## Rebuild and review documentation

Use the separate interpreter and commands in [Project context](../PROJECT_CONTEXT.md#build-and-review).
