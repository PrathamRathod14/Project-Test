+++
title = "Daymark: manage and filter local tasks"
toc = []
components = ["toc", "nav", "filelinks"]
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

## Preview AI suggestions before saving

<p class="bs-lead">Get a clearer title, description, priority, and checklist for one saved task. The task changes only when you apply the suggestion.</p>

1. On a saved task, choose **Suggest improvements**. Review what will be sent to Google Gemini: the task’s title and priority, and its description only if you select **Include description**. The app does not send its category, completion status, existing checklist, or any other task.
2. Choose **Generate suggestion**. The result is a preview, not a save. If Gemini cannot return a valid result, you can still manage the task yourself.
3. Choose **Discard** to keep the task as it is, or **Apply suggestion** to replace the four previewed fields. Applying replaces the description even if you didn’t share the original. The task keeps its category and status; its saved next steps appear beneath it.

Without a Gemini key, the suggestion action is hidden. You can still manage tasks and categories, and previously saved next steps remain visible. See [optional setup](docs.development.windows.md.html#configure-gemini-optional) and [what Daymark sends](docs.topics.task-manager.task-manager.md.html#ai-suggestions).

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

In [Figure 1](#fig-daymark-flow), only FastAPI writes to the database. The browser updates the list after FastAPI saves the change. If the browser cannot confirm a form save, it keeps your input and offers to reload the list before you try again.

A local SQLite file avoids operating a separate database service. Task status, categories, and saved next steps stay in that file. Filters only change which tasks the browser displays; they do not save anything. For an AI suggestion, **Apply suggestion** follows the same save path as a manual edit.

<h2 id="creation-and-listing-are-implemented-ai-is-planned">Task changes survive a restart</h2>

<p class="bs-lead">Checks in the browser and at the API confirmed task and category changes against a local database.</p>

| Check | What it confirmed |
|---|---|
| **API** | Task validation, edits, status changes, and category management. Removing a category left its tasks intact after reopening the database. |
| **Browser** | Category, priority, and status filters narrowed the list together. Edits, status changes, and task and category deletions were still reflected after refresh and a backend restart. |

Simulated AI checks passed; live Gemini connectivity has not been verified. See the [verification record](docs.topics.task-manager.task-manager.md.html#milestone-3) for what was tested.
