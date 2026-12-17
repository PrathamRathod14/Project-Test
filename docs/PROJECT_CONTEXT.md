# Project context

Daymark is a local, single-user task manager and a practical evaluation of the
version-pinned documentation kit. The application has no performance results
or public deployment target. Its documentation site is published through
GitHub Pages. The [task manager record](topics/task-manager/task-manager.md)
separates approved scope, implementation and verified behavior.

## Read first

Follow the [task routes](../AGENTS.md#read-before-the-relevant-action) before the action they govern.

## Repository map

- `.docs-kit/`: initialize the shared-kit Git submodule at the project's reviewed revision.
- `frontend/`: React task workspace and Vite browser entrypoint.
- `backend/`: FastAPI service, Alembic migrations and API integration tests.
- [Windows development](development/windows.md): setup, launch and application checks.
- [Daymark guide](topics/task-manager/index.md): human-facing walkthrough that evolves with the application.
- [Project progress page](topics/project-progress/index.md): supervisor-friendly summary of delivered work and verification limits.
- [Project progress record](topics/project-progress/project-progress.md): canonical summary and links to detailed evidence.
- `docs/site/site.toml`: site identity, source repository/ref and navigation.
- `docs/topics/home/index.md`: rendered landing page and automatic site map.
- `docs/topics/guide/guide.md`: canonical starter architecture and adoption checklist.
- `docs/topics/guide/index.md`: human-facing visual authoring guide.
- `docs/open/OPEN.md`: unfinished-work routes.
- `docs/worklog.md`: append-only chronology.
- `.build/docs/`: ignored generated output, never source.

## Build and review

Run from the project root in Windows PowerShell. Use Python 3.12 or the later
version supported by the pinned kit. Keep this environment separate from the app.

```powershell
git submodule update --init --recursive
python -m venv .build/docs-env
.\.build\docs-env\Scripts\python.exe -m pip install -r .docs-kit/requirements.txt
$env:PYTHONUTF8 = '1'
.\.build\docs-env\Scripts\python.exe .docs-kit/docsite.py build --project .
.\.build\docs-env\Scripts\python.exe .docs-kit/docsite.py build --project . --check
.\.build\docs-env\Scripts\python.exe .docs-kit/docsite.py lint --project . --strict
```

For review before staging or committing new pages, add `--draft` to each
build, freshness and lint command. The draft includes untracked source;
it is not a publishable or committed-source build.
Keep UTF-8 mode enabled in the build terminal: the pinned kit reads UTF-8
assets using Python's default text encoding in some paths, and Windows'
legacy code page can fail to decode them.

For an iteration, append `--page guide` to build; this does not validate unrelated output. For browser review:

```powershell
.\.build\docs-env\Scripts\python.exe -m http.server 8321 --bind 127.0.0.1 --directory .build/docs
```

Before starting the preview, check the port with
`netstat -ano -p tcp | Select-String '127.0.0.1:8321.*LISTENING'`.
If it is already occupied and you cannot confirm the listener serves this
checkout, choose a free port and use it in both the command and URL.
Open `http://127.0.0.1:8321/html/task-manager.html` through the approved
browser surface. Review wide, narrow and paired reading; inspect keyboard
focus, reduced motion, no-JavaScript fallback and print. Consult the kit
README for shared-engine development checks; Node.js is needed only for
applicable JavaScript checks, not ordinary content builds.

## Public documentation site

The site is published at
`https://prathamrathod14.github.io/Project-Test/`. The
GitHub Actions workflow checks and publishes it on pushes to `main`; the
generated output under `.build/` remains ignored. This publishes documentation,
not the Daymark application.

## Project choices still required

The source links use the repository's configured origin and `main` ref;
locally committed changes do not appear in those links until pushed. No release
tag has been selected. The AI provider decision is recorded in
[Daymark](topics/task-manager/task-manager.md#milestone-3-provider-decision).

## Documentation index

[Documentation reading index](index.md) · [Starter topic record](topics/guide/guide.md) · [Open work](open/OPEN.md) · [Worklog](worklog.md).
