+++
title = "Daymark: manage and filter local tasks"
toc = []
components = ["toc", "nav", "filelinks", "panel-switcher"]
page_css = ["build-sheet.css"]
+++

## Capture a task without an account

<p class="bs-lead">Keep a local task list, group related tasks, and narrow the list to what you want to see.</p>

Give a task a title, add context if you need it, and choose Low, Medium, or High priority. Medium is the default. Assign a category in the task form, or leave the task **Uncategorized**. The most recently added tasks appear first.

| Control | What changes |
|---|---|
| **Edit** → **Save changes** | Update the task’s title, description, priority, or category. |
| **Complete** or **Reopen** | Move the task between **Open** and **Completed**. |
| **Add category** or **Rename** | Organize tasks. Renaming a category keeps its task assignments. |
| **Delete** a category | Confirm to remove the category and keep its tasks as **Uncategorized**. |
| **Delete** a task | Confirm to remove the task itself. |

Use the **Status**, **Priority**, and **Category** filters together. For example, with **Open**, **High**, and a category selected, a task appears only if it matches all three. If you complete a task while filtering for **Open**, it leaves that view but is still saved. Use **Uncategorized** to find tasks whose category was deleted.

To try it, follow the [PowerShell setup](docs.development.windows.md.html#install-and-migrate), then [start both services](docs.development.windows.md.html#run-locally). No AI key is required. The [scope record](docs.topics.task-manager.task-manager.md.html#scope-and-status) lists what the current interface supports.

<!-- slide -->
<p class="slide-eyebrow">Suggestion lifecycle</p>
<p class="slide-title">Generate previews. Apply saves.</p>
<figure class="slide-main">
  <svg class="inline-fig" viewBox="0 0 760 214" role="img" aria-label="React: Confirm generation, then FastAPI: Validate preview, then Gemini: Generate suggestion; React: Apply suggestion, then FastAPI: Commit update, then SQLite: Store revised task" style="width:100%;height:100%;max-height:100%">
    <rect x="8" y="8" width="224" height="82" rx="12" fill="#173538"/>
    <text x="23" y="41" fill="#f3f5f8" font-size="26" font-weight="700">React</text>
    <text x="23" y="69" fill="#d2dae4" font-size="28">Confirm</text>
    <path d="M239 49h20m-7-7 7 7-7 7" fill="none" stroke="#aab9ce" stroke-width="2"/>
    <rect x="268" y="8" width="224" height="82" rx="12" fill="#2b2340"/>
    <text x="283" y="41" fill="#f3f5f8" font-size="26" font-weight="700">FastAPI</text>
    <text x="283" y="69" fill="#d2dae4" font-size="28">Validate</text>
    <path d="M499 49h20m-7-7 7 7-7 7" fill="none" stroke="#aab9ce" stroke-width="2"/>
    <rect x="528" y="8" width="224" height="82" rx="12" fill="#3d2c24"/>
    <text x="543" y="41" fill="#f3f5f8" font-size="26" font-weight="700">Gemini</text>
    <text x="543" y="69" fill="#d2dae4" font-size="28">Suggest</text>
    <rect x="8" y="107" width="224" height="82" rx="12" fill="#173538"/>
    <text x="23" y="140" fill="#f3f5f8" font-size="26" font-weight="700">React</text>
    <text x="23" y="168" fill="#d2dae4" font-size="28">Apply</text>
    <path d="M239 148h20m-7-7 7 7-7 7" fill="none" stroke="#aab9ce" stroke-width="2"/>
    <rect x="268" y="107" width="224" height="82" rx="12" fill="#2b2340"/>
    <text x="283" y="140" fill="#f3f5f8" font-size="26" font-weight="700">FastAPI</text>
    <text x="283" y="168" fill="#d2dae4" font-size="28">Commit</text>
    <path d="M499 148h20m-7-7 7 7-7 7" fill="none" stroke="#aab9ce" stroke-width="2"/>
    <rect x="528" y="107" width="224" height="82" rx="12" fill="#3d2c24"/>
    <text x="543" y="140" fill="#f3f5f8" font-size="26" font-weight="700">SQLite</text>
    <text x="543" y="168" fill="#d2dae4" font-size="28">Store update</text>
  </svg>
</figure>
<p class="slide-scope">Generate does not write SQLite · Apply does not call Gemini</p>
<!-- /slide -->

## Preview AI suggestions before saving

<p class="bs-lead">Get a clearer title, description, priority, and checklist for one saved task. The task changes only when you apply the suggestion.</p>

1. On a saved task, choose **Suggest improvements**. Review what will be sent to Google Gemini: the task’s title and priority, and its description only if you select **Include description**. The app does not send its category, completion status, existing checklist, or any other task.
2. Choose **Generate suggestion**. The result is a preview, not a save. If Gemini cannot return a valid result, you can still manage the task yourself.
3. Choose **Discard** to keep the task as it is, or **Apply suggestion** to replace the four previewed fields. Applying replaces the description even if you didn’t share the original. The task keeps its category and status; its saved next steps appear beneath it.

Without a Gemini key, the suggestion action is hidden. You can still manage tasks and categories, and previously saved next steps remain visible. See [optional setup](docs.development.windows.md.html#configure-gemini-optional) and [what Daymark sends](docs.topics.task-manager.task-manager.md.html#ai-suggestions).

Compare [Figure A1](#fig-daymark-ai) to see the moment a preview becomes a saved edit.

<figure id="fig-daymark-ai">
<div class="panel-switcher" data-panel-switcher data-panel-default="generate">
  <div class="panel-switcher-controls" role="group" aria-label="Generate and Apply follow different routes">
    <button type="button" data-panel-choice="generate" aria-pressed="false" aria-controls="fig-daymark-ai-generate">Generate preview</button>
    <button type="button" data-panel-choice="apply" aria-pressed="false" aria-controls="fig-daymark-ai-apply">Apply suggestion</button>
  </div>
  <div id="fig-daymark-ai-generate" data-panel="generate">
    <h3>Generate preview</h3>
<div class="bs-flow" role="group" aria-label="Path in reading order">
  <div class="bs-node bs-teal"><b>React</b><small>Confirms selected fields</small></div>
  <div class="bs-arrow"><span>POST</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Validates the preview</small></div>
  <div class="bs-arrow"><span>Request</span></div>
  <div class="bs-node bs-orange"><b>Gemini</b><small>Generates a suggestion</small></div>
</div>
    <p><code>POST /api/suggestions</code> returns the validated preview to React. FastAPI sends only title, priority, and the description if selected. SQLite is not involved.</p>
  </div>
  <div id="fig-daymark-ai-apply" data-panel="apply">
    <h3>Apply suggestion</h3>
<div class="bs-flow" role="group" aria-label="Path in reading order">
  <div class="bs-node bs-teal"><b>React</b><small>Applies previewed fields</small></div>
  <div class="bs-arrow"><span>PATCH</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Commits the update</small></div>
  <div class="bs-arrow"><span>Write</span></div>
  <div class="bs-node bs-orange"><b>SQLite</b><small>Stores the revised task</small></div>
</div>
    <p><code>PATCH /api/tasks/{task_id}</code> saves the previewed title, description, priority, and next steps. It does not call Gemini again.</p>
  </div>
</div>
<figcaption><strong>Figure A1.</strong> Generate and Apply follow different routes. Arrows trace requests or writes; responses return to the caller. Source: <a href="docs.topics.task-manager.task-manager.md.html#request-boundaries-used-in-the-visual-walkthrough">Daymark request boundaries</a>.</figcaption>
</figure>

<!-- slide -->
<p class="slide-eyebrow">Task persistence</p>
<p class="slide-title">The database commit comes before the list update.</p>
<figure class="slide-main">
  <svg class="inline-fig" viewBox="0 0 760 120" role="img" aria-label="React: Submit task, then FastAPI: Validate and commit, then SQLite: Store the task" style="width:100%;height:100%;max-height:100%">
    <rect x="8" y="8" width="224" height="82" rx="12" fill="#173538"/>
    <text x="23" y="41" fill="#f3f5f8" font-size="26" font-weight="700">React</text>
    <text x="23" y="69" fill="#d2dae4" font-size="28">Submit task</text>
    <path d="M239 49h20m-7-7 7 7-7 7" fill="none" stroke="#aab9ce" stroke-width="2"/>
    <rect x="268" y="8" width="224" height="82" rx="12" fill="#2b2340"/>
    <text x="283" y="41" fill="#f3f5f8" font-size="26" font-weight="700">FastAPI</text>
    <text x="283" y="69" fill="#d2dae4" font-size="28">Commit</text>
    <path d="M499 49h20m-7-7 7 7-7 7" fill="none" stroke="#aab9ce" stroke-width="2"/>
    <rect x="528" y="8" width="224" height="82" rx="12" fill="#3d2c24"/>
    <text x="543" y="41" fill="#f3f5f8" font-size="26" font-weight="700">SQLite</text>
    <text x="543" y="69" fill="#d2dae4" font-size="28">Store the task</text>
  </svg>
</figure>
<p class="slide-scope">React adds the saved response · Reload reads the same database</p>
<!-- /slide -->

## A task reaches the list after it is saved

<p class="bs-lead">The browser collects the input; the API owns validation and writes; the database keeps the result.</p>

<figure id="fig-daymark-flow">
<div class="panel-switcher" data-panel-switcher data-panel-default="create">
  <div class="panel-switcher-controls" role="group" aria-label="Create writes to disk; reload reads it back">
    <button type="button" data-panel-choice="create" aria-pressed="false" aria-controls="fig-daymark-flow-create">Create a task</button>
    <button type="button" data-panel-choice="reload" aria-pressed="false" aria-controls="fig-daymark-flow-reload">Reload saved tasks</button>
  </div>
  <div id="fig-daymark-flow-create" data-panel="create">
    <h3>Create a task</h3>
<div class="bs-flow" role="group" aria-label="Path in reading order">
  <div class="bs-node bs-teal"><b>React</b><small>Submits the task form</small></div>
  <div class="bs-arrow"><span>POST</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Validates and commits</small></div>
  <div class="bs-arrow"><span>Insert</span></div>
  <div class="bs-node bs-orange"><b>SQLite</b><small>Stores the new task</small></div>
</div>
    <p><code>POST /api/tasks</code> returns the saved task after the commit. React adds that returned task to the list.</p>
  </div>
  <div id="fig-daymark-flow-reload" data-panel="reload">
    <h3>Reload saved tasks</h3>
<div class="bs-flow" role="group" aria-label="Path in reading order">
  <div class="bs-node bs-teal"><b>React</b><small>Loads tasks and categories</small></div>
  <div class="bs-arrow"><span>GET</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Reads via SQLAlchemy</small></div>
  <div class="bs-arrow"><span>Read</span></div>
  <div class="bs-node bs-orange"><b>SQLite</b><small>Returns saved rows</small></div>
</div>
    <p><code>GET /api/tasks</code> loads the saved rows again. Restarting FastAPI against the same SQLite file does not erase the task.</p>
  </div>
</div>
<figcaption><strong>Figure 1.</strong> Create writes to disk; reload reads it back. Arrows trace the operation from the browser to the data store. Source: <a href="docs.topics.task-manager.task-manager.md.html#request-boundaries-used-in-the-visual-walkthrough">Daymark request boundaries</a>.</figcaption>
</figure>

In [Figure 1](#fig-daymark-flow), only FastAPI writes to the database. The browser updates the list after FastAPI saves the change. If the browser cannot confirm a form save, it keeps your input and offers to reload the list before you try again.

A local SQLite file avoids operating a separate database service. Task status, categories, and saved next steps stay in that file. Filters only change which tasks the browser displays; they do not save anything. For an AI suggestion, **Apply suggestion** follows the same save path as a manual edit.

<h2 id="creation-and-listing-are-implemented-ai-is-planned">Task changes survive a restart</h2>

<p class="bs-lead">Checks in the browser and at the API confirmed task and category changes against a local database.</p>

| Check | What it confirmed |
|---|---|
| **API** | Task validation, edits, status changes, and category management. Removing a category left its tasks intact after reopening the database. |
| **Browser** | Category, priority, and status filters narrowed the list together. Edits, status changes, and task and category deletions were still reflected after refresh and a backend restart. |

Simulated AI checks passed; live Gemini connectivity has not been verified. See the [verification record](docs.topics.task-manager.task-manager.md.html#milestone-3) for what was tested.

<!-- slide -->
<p class="slide-eyebrow">System architecture</p>
<p class="slide-title">Daymark keeps tasks local.</p>
<figure class="slide-main">
  <svg class="inline-fig" viewBox="0 0 760 120" role="img" aria-label="React: Interface and filters, then FastAPI: Validate and route, then SQLite: Local task data" style="width:100%;height:100%;max-height:100%">
    <rect x="8" y="8" width="224" height="82" rx="12" fill="#173538"/>
    <text x="23" y="41" fill="#f3f5f8" font-size="26" font-weight="700">React</text>
    <text x="23" y="69" fill="#d2dae4" font-size="28">Filter tasks</text>
    <path d="M239 49h20m-7-7 7 7-7 7" fill="none" stroke="#aab9ce" stroke-width="2"/>
    <rect x="268" y="8" width="224" height="82" rx="12" fill="#2b2340"/>
    <text x="283" y="41" fill="#f3f5f8" font-size="26" font-weight="700">FastAPI</text>
    <text x="283" y="69" fill="#d2dae4" font-size="28">Route</text>
    <path d="M499 49h20m-7-7 7 7-7 7" fill="none" stroke="#aab9ce" stroke-width="2"/>
    <rect x="528" y="8" width="224" height="82" rx="12" fill="#3d2c24"/>
    <text x="543" y="41" fill="#f3f5f8" font-size="26" font-weight="700">SQLite</text>
    <text x="543" y="69" fill="#d2dae4" font-size="28">Local task data</text>
  </svg>
</figure>
<p class="slide-scope">Gemini is optional · Only FastAPI reaches the provider</p>
<!-- /slide -->

## Daymark keeps tasks local

<p class="bs-lead">The browser manages the workspace, FastAPI owns validation and storage access, and Gemini is only involved when a suggestion is generated.</p>

[Figure 2](#fig-daymark-architecture) separates the core task system from the optional provider. Switch between them and notice that FastAPI is the boundary in both paths.

<figure id="fig-daymark-architecture">
<div class="panel-switcher" data-panel-switcher data-panel-default="local">
  <div class="panel-switcher-controls" role="group" aria-label="Daymark’s local core and optional provider">
    <button type="button" data-panel-choice="local" aria-pressed="false" aria-controls="fig-daymark-architecture-local">Local task system</button>
    <button type="button" data-panel-choice="provider" aria-pressed="false" aria-controls="fig-daymark-architecture-provider">Optional AI path</button>
  </div>
  <div id="fig-daymark-architecture-local" data-panel="local">
    <h3>Local task system</h3>
<div class="bs-flow" role="group" aria-label="Path in reading order">
  <div class="bs-node bs-teal"><b>React</b><small>Forms, lists and filters</small></div>
  <div class="bs-arrow"><span>HTTP</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Validation and task routes</small></div>
  <div class="bs-arrow"><span>Read / write</span></div>
  <div class="bs-node bs-orange"><b>SQLite</b><small>Local task and category data</small></div>
</div>
    <p>React owns the interface and filters, FastAPI owns validation and database access, and SQLite keeps the data in a local file.</p>
  </div>
  <div id="fig-daymark-architecture-provider" data-panel="provider">
    <h3>Optional AI path</h3>
<div class="bs-flow" role="group" aria-label="Path in reading order">
  <div class="bs-node bs-teal"><b>React</b><small>Disclosure and preview</small></div>
  <div class="bs-arrow"><span>HTTP</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Owns the provider credential</small></div>
  <div class="bs-arrow"><span>HTTPS</span></div>
  <div class="bs-node bs-orange"><b>Gemini</b><small>Optional remote provider</small></div>
</div>
    <p>FastAPI alone contacts Gemini. With no configured key, ordinary task and category operations still work.</p>
  </div>
</div>
<figcaption><strong>Figure 2.</strong> Daymark’s local core and optional provider. Boxes name components; arrows identify the connecting operation. Source: <a href="docs.topics.task-manager.task-manager.md.html#request-boundaries-used-in-the-visual-walkthrough">Daymark request boundaries</a>.</figcaption>
</figure>

## Each operation has a different communication path

<p class="bs-lead">A browser action may read SQLite, call Gemini, or write SQLite. It does not need all three.</p>

Use [Figure 3](#fig-daymark-communication) to trace the list, preview, and save requests. Compare the last box in each view to see whether the path reaches local storage or the remote provider. Filtering the loaded list is different: it stays in React and sends no request.

<figure id="fig-daymark-communication">
<div class="panel-switcher" data-panel-switcher data-panel-default="read">
  <div class="panel-switcher-controls" role="group" aria-label="Communication by operation">
    <button type="button" data-panel-choice="read" aria-pressed="false" aria-controls="fig-daymark-communication-read">Load the task list</button>
    <button type="button" data-panel-choice="suggest" aria-pressed="false" aria-controls="fig-daymark-communication-suggest">Request a preview</button>
    <button type="button" data-panel-choice="persist" aria-pressed="false" aria-controls="fig-daymark-communication-persist">Save the preview</button>
  </div>
  <div id="fig-daymark-communication-read" data-panel="read">
    <h3>Load the task list</h3>
<div class="bs-flow" role="group" aria-label="Path in reading order">
  <div class="bs-node bs-teal"><b>React</b><small>Loads tasks and categories</small></div>
  <div class="bs-arrow"><span>GET</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Reads via SQLAlchemy</small></div>
  <div class="bs-arrow"><span>Read</span></div>
  <div class="bs-node bs-orange"><b>SQLite</b><small>Returns saved rows</small></div>
</div>
    <p>Vite forwards the browser’s same-origin <code>/api</code> requests to FastAPI in local development and preview. FastAPI reads SQLite through SQLAlchemy; Gemini is not involved.</p>
  </div>
  <div id="fig-daymark-communication-suggest" data-panel="suggest">
    <h3>Request a preview</h3>
<div class="bs-flow" role="group" aria-label="Path in reading order">
  <div class="bs-node bs-teal"><b>React</b><small>Confirms selected fields</small></div>
  <div class="bs-arrow"><span>POST</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Validates the preview</small></div>
  <div class="bs-arrow"><span>Request</span></div>
  <div class="bs-node bs-orange"><b>Gemini</b><small>Generates a suggestion</small></div>
</div>
    <p>Vite forwards the browser request to FastAPI as usual. The server alone calls Gemini; the response comes back through FastAPI and does not change SQLite.</p>
  </div>
  <div id="fig-daymark-communication-persist" data-panel="persist">
    <h3>Save the preview</h3>
<div class="bs-flow" role="group" aria-label="Path in reading order">
  <div class="bs-node bs-teal"><b>React</b><small>Applies previewed fields</small></div>
  <div class="bs-arrow"><span>PATCH</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Commits the update</small></div>
  <div class="bs-arrow"><span>Write</span></div>
  <div class="bs-node bs-orange"><b>SQLite</b><small>Stores the revised task</small></div>
</div>
    <p>The browser sends the explicit task update through the same local proxy. FastAPI writes SQLite and returns the saved task; there is no provider request.</p>
  </div>
</div>
<figcaption><strong>Figure 3.</strong> Communication by operation. Arrows show outbound calls or data access; responses return along the same route. Source: <a href="docs.topics.task-manager.task-manager.md.html#request-boundaries-used-in-the-visual-walkthrough">Daymark request boundaries</a>.</figcaption>
</figure>
