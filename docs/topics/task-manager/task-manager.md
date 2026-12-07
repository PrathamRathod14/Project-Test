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

The project owner approved this scope on 2026-12-06. Milestone 2 landed in
`2546b96`. Milestone 3 adds optional Gemini suggestions; see
[AI suggestions](#ai-suggestions) and [remaining work](../../open/OPEN.md).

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
| `PATCH /api/tasks/{task_id}` | Update supplied fields, including `completed` and `next_steps`; omitted fields stay unchanged. Only `category_id` accepts null, which clears the category. |
| `DELETE /api/tasks/{task_id}` | Delete the task. |
| `GET /api/categories`, `POST /api/categories` | List categories or create one with a unique, trimmed name. |
| `PATCH /api/categories/{category_id}`, `DELETE /api/categories/{category_id}` | Rename the category or delete it without deleting its tasks. |
| `GET /api/suggestions/availability` | Report whether the server has a Gemini key; never disclose the key or call Google. |
| `POST /api/suggestions` | Require `application/json` and explicit confirmation. Accept only title, priority, and optional description as task data. Return a validated suggestion without touching SQLite. |

Unrecognized task or category IDs return 404, and duplicate category names
return 409. Milestone 2 reused the original completion flag and category
foreign key with `ON DELETE SET NULL`. Milestone 3's migration `0002` adds
`next_steps` as a JSON list defaulting to empty, including for existing rows.

## AI suggestions

When the server is configured, a saved task offers **Suggest improvements**.
The disclosure names Google Gemini and states that title and priority will be
sent. **Include description** is off by default; the description is sent only
when selected. **Generate suggestion** sends the request; opening or canceling
the disclosure does not. No identifier, category, completion status, or
existing checklist is sent. The [provider decision](#milestone-3-provider-decision)
explains the model and free tier; [Windows development](../../development/windows.md)
owns setup.

The preview shows the suggested title, description, priority, and checklist
without changing the task. **Discard** leaves it unchanged. **Apply suggestion**
replaces all four fields in one task update, including the description even
when the original was not shared. It keeps category and completion status.
Saved next steps are displayed with the task; they do not have separate
completion tracking. Removing a key hides the suggestion action on restart
without affecting tasks, categories, or stored checklists.

The suggestion route requires explicit JSON, which keeps ordinary cross-origin
browser form submissions from spending the server's Gemini quota. FastAPI
calls Gemini without tools or a fallback provider and checks the structured
result before returning it: nonblank title and description, a
valid priority, and one to six nonblank steps. Length limits are 160, 4,000,
and 240 characters for a title, description, and each step, respectively.
Timeout, quota, denied access, incomplete output and schema errors return
safe messages; provider response bodies and credentials are not forwarded.

## Request boundaries used in the visual walkthrough

- **Load:** React requests tasks and categories through the same-origin
  `/api` path. In local development and preview, Vite forwards that path
  to FastAPI. FastAPI reads SQLite through SQLAlchemy; Gemini is not involved.
- **Create:** React sends `POST /api/tasks`. FastAPI validates the payload,
  adds the task and commits it before returning the saved representation.
  React adds the returned task to the list. Refresh loads it again from
  SQLite; restarting FastAPI against the same database does not erase it.
- **Generate:** React sends `POST /api/suggestions` only after confirmation.
  FastAPI sends the permitted fields to Gemini, validates the response and
  returns a preview. This route does not write SQLite.
- **Apply:** React sends `PATCH /api/tasks/{task_id}` with the previewed
  fields. FastAPI commits the update to SQLite and returns the saved task;
  applying does not call Gemini again. Discard does not save anything.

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

### Milestone 3

On 2026-12-06, the Milestone 3 working tree based on `2546b96` passed
17 pytest cases on Windows with Python 3.12.10 and pytest 8.4.1. Use the
[application check commands](../../development/windows.md#check-the-application).
The known Starlette/AnyIO deprecation warning remains. The ordinary task
and category integration checks still passed. New coverage includes an
upgrade and downgrade with a populated database, no network request when the
key, JSON media type, or confirmation is missing, the exact outbound fields
with and without the description, quota and denial, timeouts, refused or truncated output,
schema validation, unchanged storage before Apply, and all four saved
fields after reopening SQLite. Gemini HTTP was faked with HTTPX
`MockTransport`; no credential or billable request was used.

The TypeScript/Vite production build passed (Node.js 24.15.0, npm 11.12.1,
Vite 7.3.8). Playwright 1.62.1 / Chromium 151 loaded Vite preview and
Uvicorn with an Alembic-migrated disposable database and no key. The
no-key app created a category and a task, and maintained completion
and filtering. With only suggestion endpoints intercepted, the browser
confirmed that opening and closing the disclosure sent nothing, the
description was opt-in, preview and discard left the task unchanged, a
quota error left editing available, and explicit Apply saved all four
fields through the real PATCH route. The checklist remained visible
after a reload against the real no-key endpoint. The 390 px app view did
not overflow and Chromium logged no page errors.

Simulated AI verification passed. Live Gemini connectivity remains
unverified: no authenticated request was run because no key was configured.
Account quota, billing eligibility, live provider behavior, and model
quality are unverified. No performance effect was measured.

The [mocked suggestion qualification](../../../experiments/mock-suggestion-qualification/mock-suggestion-qualification.md) passed the focused consent, preview, and persistence check at revision
`2f01e55`. The record retains the evidence and separately documents how the
capability-map checker caught a stale importer row in a disposable fixture.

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

For Milestone 3, at the same kit pin `9d96e0c`, the full draft build,
freshness check, strict lint (zero warnings, with three KaTeX formulas
compiled), and reader preservation checks passed on Windows in UTF-8 mode.
Use [Build and review](../../PROJECT_CONTEXT.md#build-and-review) with
`--draft` and also run `docsite.py build --project . --draft --check-reader`.
The shared engine was unchanged; its WSL suite result above is historical,
not a Milestone 3 rerun.

Playwright 1.62.1 / Chromium 151 reviewed the locally served draft guide:
all four chapters and the save-path figure remained reachable, with equal
paired columns and a pinned AI chapter at 1600 px, keyboard focus visible,
and zero reader transition under reduced motion. At 390 px no chapter made
the viewport overflow. Print and no-JavaScript views retained all four
headings and the figure. By-eye review covered the wide AI chapter,
its paired views with the save-path and restart chapters, the full guide,
and whole narrow chapters. The AI steps, tables, links and save flow
remained readable. This browser review used the draft; no publication
check was run.

### Interactive architecture walkthrough

The [Daymark guide](index.md) uses the kit's native panel switcher for local
versus optional AI architecture, create versus reload, Generate versus Apply,
and read/preview/save request paths. Three chapter faces also extract to a
local deck with `docsite.py slides --project . --select task-manager --out
daymark-architecture`. The deck is generated output, not a second source.

At kit pin `9d96e0c`, Chromium checked the panels at desktop and phone
widths: keyboard switching, direct links, print panel restoration and
no-JavaScript reading. The shared reader checks exercised paired pinning and
history; a desktop pass exercised in-page presentation and the extracted
deck. These were documentation checks, not a rerun of the application tests
or a live Gemini check. No publication was tested.

## Next milestones

- Milestone 3: an authenticated smoke check for the [Gemini integration](#ai-suggestions)
  remains optional when an eligible key is available.
- Milestone 4: repeat fresh setup, validate the complete workflow and
  review how the kit helped or hindered reproducibility and documentation
  upkeep. Start only with project-owner approval. Publication is out of scope.

### Milestone 3 provider decision

On 2026-12-06, the project owner approved Google Gemini Flash-Lite, using a
currently available stable model with structured output and the free tier if
available. Use [`gemini-3.5-flash-lite`](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite),
the newer stable successor to the initially shortlisted 3.1 model. Google
lists [no shutdown date](https://aistudio.google.com/docs/deprecations) for it
and offers free standard text input and output on eligible projects. Paid
standard rates are $0.30 input and $2.50 output per 1M tokens; the project
attached to the key determines tier, quota, and billing, not the application.
Google's [data-use terms](https://aistudio.google.com/docs/terms) vary by region
and billing status. This decision uses the provider's published catalog,
not an authenticated probe of the owner's quota or account.

The owner's accepted output is a title, description, priority, and checklist
of next steps. The implemented behavior and data boundary are described in
[AI suggestions](#ai-suggestions). Server credentials stay in
`GEMINI_API_KEY`; no fallback provider is configured.

#### Historical provider comparison

On 2026-12-06, the project owner requested a provider comparison and asked
that live integration wait for their selection. The shortlist uses official provider
documentation, not live calls or a model-quality benchmark.

| Candidate | USD per 1M input / output tokens | Estimated USD per 1,000 suggestions | Integration and trade-offs |
|---|---:|---:|---|
| [OpenAI GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) (`gpt-6-luna`) | $0.10 / $0.50 | $0.15 | Low: Responses API with structured output and no reasoning for this short rewrite. No free API tier for this model. Use `store: false` to disable response storage; [standard abuse-monitoring retention](https://developers.openai.com/api/docs/guides/your-data#data-retention-controls-for-abuse-monitoring) still applies. |
| [Anthropic Claude Haiku 5.5](https://platform.claude.com/docs/en/models/haiku-5-5/overview) (`claude-haiku-5-5`) | $0.10 / $0.50 | $0.15 | Low: Messages API with [structured output](https://platform.claude.com/docs/en/build-with-claude/structured-outputs). Handle refusal and token-limit stop reasons; the short-prompt rates shown match Luna. [Anthropic's API retention policy](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data) applies. |
| [Google Gemini 3.1 Flash-Lite](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite) (`gemini-3.1-flash-lite`) | $0.25 / $1.50 paid | $0.43 | Low to moderate: `generateContent` with a supported JSON Schema subset; handle blocked or missing candidates and confirm billing setup. Google offers a limited free tier, but [data-use terms](https://aistudio.google.com/docs/terms) vary by region and billing status. Prefer the [paid tier](https://ai.google.dev/gemini-api/docs/pricing) for real task text. |

Cost illustration: 1,000 independent suggestions at 500 billed input and 200
billed output tokens each use 0.5M input and 0.2M output tokens. Multiply each
total by the standard uncached short-prompt rate and round to the nearest
cent. The figures exclude retries, taxes and optional services; they are
arithmetic from list prices, not measured usage or a spending cap.

The initial recommendation was **OpenAI GPT-6 Luna** for the focused rewrite and direct
structured-output API. Its strongest drawback is that it still sends selected
task text to a remote service, and disabling response storage is not zero
retention. Claude is an equally priced alternative, especially if the owner
already uses Anthropic. No Daymark-specific quality or latency comparison
has established a winner. The project owner selected Gemini instead and
expanded the initial title-and-description proposal to include priority
and next steps. No code, provider call, or app check was part of the shortlist.
