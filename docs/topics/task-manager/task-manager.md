# Daymark task manager

## Scope and status

Daymark is a local, single-user task manager. The approved first release
includes create, view, edit, complete, reopen, delete, categories, combined
filters, and on-demand AI suggestions. Accounts, collaboration, recurring
tasks, notifications, autonomous AI actions and public deployment are out of scope.

Milestone 1, landed in `79d761e`, added task creation and list retrieval.
The form accepts a required title, optional description, and low, medium,
or high priority (medium by default). Tasks are listed newest first by ID.

Milestone 2 adds editing, completing, reopening and deleting tasks, and
creating, renaming and deleting categories. A task may be assigned a
category when created or edited, or left uncategorized. A category rename
keeps task assignments; deleting a category preserves all of its tasks
and clears their category. Deleting a task or category asks for
confirmation. The list combines category (including Uncategorized),
priority and status: a task must match every selected filter. Completing
or reopening a task immediately changes whether it matches the status
filter; deleting the selected category resets that filter to All categories.

The project owner approved this scope on 2026-12-06. AI is not implemented; see
[remaining work](../../open/OPEN.md).

## Architecture decisions

| Decision | Why |
|---|---|
| React and TypeScript with Vite | A small client can keep the form and list in local React state without a global state library. TypeScript checks the UI's task payload shape. |
| Relative /api requests with Vite's loopback proxy | The developer runs two processes, but the browser uses one origin. No cross-origin API allowance is needed for local development. |
| FastAPI with request and response models | Keep validation and database writes on the server, independent of the UI. Both the browser and integration checks use the same routes. |
| SQLAlchemy and SQLite | A single local database file is enough for the approved single-user scope and does not require another service. Connections enforce foreign keys. |
| Alembic from the first revision | A repeatable migration gives fresh users the same schema and leaves room for later upgrades without recreating their data. |
| Separate application and documentation environments | The documentation builder can run without importing application code or accessing its database. |

Opening or refreshing the app loads tasks and categories from SQLite through
the API. FastAPI validates changes and commits them before the browser
updates the list. A failed save keeps the input and offers to reload the
list before retrying. Filters run on the loaded list in React, so changing
a filter does not write to the database or require a new request.

| API | Contract |
|---|---|
| `GET /api/tasks`, `POST /api/tasks` | List tasks or create one; `category_id` is optional and nullable. |
| `PATCH /api/tasks/{task_id}` | Update supplied fields, including `completed`; omitted fields stay unchanged. Only `category_id` accepts null, which clears the category. |
| `DELETE /api/tasks/{task_id}` | Delete the task. |
| `GET /api/categories`, `POST /api/categories` | List categories or create one with a unique, trimmed name. |
| `PATCH /api/categories/{category_id}`, `DELETE /api/categories/{category_id}` | Rename the category or delete it without deleting its tasks. |

Unrecognized task or category IDs return 404, and duplicate category names
return 409. No new migration is needed: the original schema already has a
completion flag and a nullable category foreign key with `ON DELETE SET NULL`.

## Verification

Run the commands in [Windows development](../../development/windows.md).

### Milestone 1 (historical)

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

### Milestone 2

On 2026-12-06, the working tree based on `79d761e` passed three pytest
integration tests and the TypeScript/Vite production build on Windows
(Python 3.12.10, Node.js 24.15.0, npm 11.12.1). The API tests use Alembic
revision `0001` on temporary SQLite databases. They cover creation and list
order, validation, partial edits, complete/reopen, deletion, category
assignment and rename, duplicate names, and preservation of tasks after
category deletion and database reopen. The known Starlette/AnyIO warning
still appears. A same-path rerun hit Windows access denial when pytest
tried to remove its old temporary directory. A rerun with a fresh path
and cache disabled passed all three tests; the Windows guide uses that
command.

Playwright 1.62.1 / Chromium 151 ran the [browser smoke
procedure](../../development/windows.md#check-the-application) against
Vite preview and Uvicorn using a fresh disposable database. It passed
the task and category workflows, three-way filter intersection, deletion
confirmation and cancellation, uncategorized filtering, and persistence
across refresh and a Uvicorn restart. Tab reached the filters, the 390 px
viewport had no horizontal overflow, and Chromium logged no page errors.
No AI call or app performance measurement was run.

The landing review found that OpenAPI advertised null for task fields the
API rejected. The patch body now uses optional keys with only
`category_id` nullable. The API tests passed again with an assertion on
the advertised schema, and the production build and full browser smoke
procedure passed again with Playwright 1.64.1 / Chromium 156.

## Documentation kit evaluation

The project record owns architecture and evidence; the rendered guide links
to the locally built copies without requiring a push. The shared reader and
build-sheet components supplied navigation, chapter layouts and the task
save diagram without local engine or theme changes.

For Milestone 1, the draft built, passed freshness and strict lint with zero warnings, and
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

For Milestone 2, the full draft build, freshness check, strict lint (zero
warnings, including the KaTeX check), and reader content-preservation
check passed at kit pin `9d96e0c`. From the project root, follow
[Build and review](../../PROJECT_CONTEXT.md#build-and-review) in UTF-8 mode
with `--draft` on each command and run `docsite.py build --project .
--draft --check-reader` with the same interpreter.

Playwright 1.62.1 / Chromium 151 exercised the guide on loopback with the
shared reader. At 1600 px, single and all-chapter views rendered and the
paired view used equal columns, supported pinning, and preserved chapter
navigation and history. At 390 px, the single-chapter view stayed inside
the viewport. Keyboard focus was visible; reduced-motion mode reduced the
reader transition to zero; print and no-JavaScript views showed all chapter
headings and the save-path figure. By-eye review covered every chapter in
wide, paired and narrow layouts plus the whole page: the tables wrapped,
links remained readable, and the flow stacked in order in narrower columns.
The existing chapter and figure anchors remained valid. This browser review
used the draft site; no publication check was run.

The separate shared-kit regression suite was run from a scratch checkout
of the same pin. The native Windows attempt was stopped after failures;
the page-source module reproduced one of them in isolation: it calls
POSIX-only `os.geteuid()` during test discovery. This does not affect the
Windows consumer-site build or the browser review. The unmodified kit's
`bash tests/run_checks.sh` then passed under Ubuntu 24.04 WSL with
`DOCS_REQUIRE_BROWSER=1`, Python 3.12.3, Node.js 22.20.0, Playwright
1.62.1 and Chromium 151. Of 636 Python cases, 635 passed and the
unreadable-file test skipped because the run user was root. The kit's
JavaScript and browser suites passed, including its own site, reader
helpers and page-lock fixture. The starter and kit-site builds and lints
also passed.

## Next milestones

- Milestone 3: select the AI provider and model. Send only the selected
  task fields needed for an on-demand suggestion, with first-use disclosure.
  Preview structured suggestions without writes; explicitly applying one
  uses the task update route. Keep the provider key server-side and core
  task management usable without AI.
  Do not start this milestone without project-owner approval.
- Milestone 4: repeat fresh setup, validate the complete workflow and
  review how the kit helped or hindered reproducibility and documentation
  upkeep. Publication is not part of this assignment.
