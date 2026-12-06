# Daymark task manager

## Scope and status

Daymark is a local, single-user task manager. The approved first release
includes create, view, edit, complete, reopen, delete, categories, combined
filters, and on-demand AI suggestions. Accounts, collaboration, recurring
tasks, notifications, autonomous AI actions and public deployment are out of scope.

Milestone 1 implements task creation and list retrieval. The creation form
accepts a required title, optional description, and low, medium, or high
priority. Medium is the default. Inputs are validated by the API; list
retrieval orders newest task IDs first. The database schema includes
completion state and a nullable category reference, but there are no UI
or API operations for editing, deleting, completing, categorizing or
filtering tasks and no AI integration yet. See [remaining work](../../open/OPEN.md).

## Architecture decisions

| Decision | Why |
|---|---|
| React and TypeScript with Vite | A small client can keep the form and list in local React state without a global state library. TypeScript checks the UI's task payload shape. |
| Relative /api requests with Vite's loopback proxy | The developer runs two processes, but the browser uses one origin. No cross-origin API allowance is needed for local development. |
| FastAPI with request and response models | Keep validation and database writes on the server, independent of the UI. Both the browser and integration checks use the same routes. |
| SQLAlchemy and SQLite | A single local database file is enough for the approved single-user scope and does not require another service. Connections enforce foreign keys. |
| Alembic from the first revision | A repeatable migration gives fresh users the same schema and leaves room for later upgrades without recreating their data. |
| Separate application and documentation environments | The documentation builder can run without importing application code or accessing its database. |

The browser sends a create request; FastAPI validates it, saves it in a
transaction, and returns the persisted task. The UI only adds the returned
task after success. Opening or refreshing the app loads the list from
SQLite through the API. A failed save keeps the input and offers to
reload the list before retrying.

## Verification

Run the commands in [Windows development](../../development/windows.md).
The API integration check passed against an Alembic-migrated temporary
SQLite database. It covered an empty list, blank title and invalid
priority rejection, creation, and exact retrieval after reopening the
database. The run emitted an upstream Starlette/AnyIO deprecation warning.

The TypeScript and Vite production build passed. A browser check started with
an empty migrated SQLite file, entered a title, description and high priority,
and found all fields after refresh and again after restarting Uvicorn against
the same file. At a 390 px viewport, the page did not overflow horizontally
and Tab reached the title field. These checks cover only Milestone 1; there
was no AI call or performance measurement.

## Documentation kit evaluation

The project record owns architecture and evidence; the rendered guide links
to the locally built copies without requiring a push. The shared reader and
build-sheet components supplied navigation, chapter layouts and the task
save diagram without local engine or theme changes.

The draft built, passed freshness and strict lint with zero warnings, and
passed the reader content-preservation check. Screenshots of the guide in
wide all-chapter, wide paired and narrow single-chapter layouts showed the
save path in order and readable chapter text without page-wide mobile
overflow. Browser checks also found a visible keyboard focus outline,
three rendered chapters under print emulation and all three chapter
headings with JavaScript blocked. No committed-source or publication check
was run.

The main Windows friction was a decoding failure with the system code
page, resolved by setting `PYTHONUTF8=1` for the docs terminal. The
explicit draft build also mattered: a normal kit build excludes newly added
untracked sources. Neither workaround changes the kit pin.

## Next milestones

- Milestone 2: edit, complete, reopen and delete tasks; create, rename
  and delete categories; combine category, priority and status filters.
  Category deletion must preserve its tasks and clear their category.
- Milestone 3: select the AI provider and model. Send only the selected
  task fields needed for an on-demand suggestion, with first-use disclosure.
  Preview structured suggestions without writes; explicitly applying one
  uses the task update route. Keep the provider key server-side and core
  task management usable without AI.
- Milestone 4: repeat fresh setup, validate the complete workflow and
  review how the kit helped or hindered reproducibility and documentation
  upkeep. Publication is not part of this assignment.
