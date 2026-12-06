+++
title = "Daymark: from task form to local storage"
toc = []
components = ["toc", "nav", "filelinks"]
page_css = ["build-sheet.css"]
+++

## Capture a task without an account

<p class="bs-lead">Daymark is a local task manager. The first milestone lets you add tasks and see them in a list.</p>

Give a task a title, add context if you need it, and select Low, Medium or High priority. Medium is the default. The list shows the most recently added tasks first.

To try it, follow the [PowerShell setup](docs.development.windows.md.html#install-and-migrate), then [start both services](docs.development.windows.md.html#run-locally). No AI key is required. The [scope record](docs.topics.task-manager.task-manager.md.html#scope-and-status) lists what the current interface supports.

## A task reaches the list after it is saved

<p class="bs-lead">The browser collects the input; the API owns validation and writes; the database keeps the result.</p>

<figure id="fig-daymark-flow">
  <div class="bs-flow" role="group" aria-label="Task save path, in reading order">
    <div class="bs-node"><b>React</b><small>Collect the task</small></div>
    <div class="bs-arrow"><span>Request</span></div>
    <div class="bs-node"><b>FastAPI</b><small>Validate the input</small></div>
    <div class="bs-arrow"><span>Commit</span></div>
    <div class="bs-node"><b>SQLite</b><small>Store it locally</small></div>
  </div>
  <figcaption><strong>Figure 1.</strong> Task save path. Boxes name components; arrows show calls or writes in order. This source-authored diagram follows the <a href="docs.topics.task-manager.task-manager.md.html#architecture-decisions">architecture record</a>.</figcaption>
</figure>

In [Figure 1](#fig-daymark-flow), only FastAPI writes to the database. The browser adds the returned task to the list after the save succeeds. If the browser cannot confirm the save, the form keeps your input and offers to reload the list before you try again.

A local SQLite file avoids operating a separate database service. An Alembic migration creates the schema before the app starts, so future upgrades can change that schema without starting over.

## Creation and listing are implemented; AI is planned

| Status | What it covers |
|---|---|
| **Implemented** | Task creation and listing with title, description and priority. |
| **Verified by the API check** | An empty list, rejection of a blank title and invalid priority, and exact retrieval after reopening a migrated database. |
| **Verified in the browser** | A task's title, description and priority persisted through a reload and backend restart. |
| **Planned** | Editing, deleting, completing and reopening tasks; managing categories and filters; requesting and applying AI suggestions. The AI provider is undecided. |

See the [verification record](docs.topics.task-manager.task-manager.md.html#verification) for the checks actually run and what they establish. The database already has fields for categories and completion, but those fields do not make those features available in the app.
