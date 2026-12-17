+++
title = "Project progress so far"
toc = []
components = ["nav", "filelinks"]
page_css = ["build-sheet.css"]
+++

## Daymark now handles the core task lifecycle

<p class="bs-lead">The project has delivered a usable local task manager and documented how it works.</p>

<div class="bs-flow" role="img" aria-label="React sends task changes to FastAPI, which validates and stores them in SQLite.">
  <div class="bs-node bs-teal"><b>React</b><small>Forms, lists, and filters</small></div>
  <div class="bs-arrow"><span>HTTP</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Validates and saves</small></div>
  <div class="bs-arrow"><span>Read / write</span></div>
  <div class="bs-node bs-orange"><b>SQLite</b><small>Local task data</small></div>
</div>

Tasks can be created, edited, completed, reopened, and deleted. Categories
organize the list, and status, priority, and category filters can be combined.
Removing a category preserves its tasks as Uncategorized.

The React and TypeScript interface sends changes to the API; FastAPI persists
them in SQLite, and Alembic migrations manage the database schema. See the
[Daymark guide](task-manager.html) for the application walkthrough and the
[implementation record](docs.topics.task-manager.task-manager.md.html#scope-and-status)
for exact behavior and decisions.

## AI suggestions are optional and require review

<p class="bs-lead">A suggestion is only saved after an explicit Apply action.</p>

<div class="bs-flow" role="img" aria-label="React sends confirmed fields through FastAPI to Gemini to generate a suggestion preview.">
  <div class="bs-node bs-teal"><b>React</b><small>Confirm and review</small></div>
  <div class="bs-arrow"><span>POST</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Validate the result</small></div>
  <div class="bs-arrow"><span>Call</span></div>
  <div class="bs-node bs-orange"><b>Gemini</b><small>Optional suggestion</small></div>
</div>

With a Gemini key configured, Daymark can suggest a title, description,
priority, and next-step checklist. The app shows the result as a preview;
discarding it leaves the task unchanged. Applying it saves the reviewed fields.
Without a key, ordinary task and category workflows remain available.

<div class="bs-flow" role="img" aria-label="Applying a reviewed suggestion sends the update from React through FastAPI to SQLite.">
  <div class="bs-node bs-teal"><b>React</b><small>Apply reviewed fields</small></div>
  <div class="bs-arrow"><span>PATCH</span></div>
  <div class="bs-node bs-violet"><b>FastAPI</b><small>Save the update</small></div>
  <div class="bs-arrow"><span>Write</span></div>
  <div class="bs-node bs-orange"><b>SQLite</b><small>Save the task update</small></div>
</div>

Automated checks use a mock provider. Live Gemini connectivity and model
quality have not been tested. The
[AI behavior record](docs.topics.task-manager.task-manager.md.html#ai-suggestions)
explains the data sent and the save boundary.

## The documentation kit now supports a public project site

<p class="bs-lead">Project records, visual explanations, and site checks use a pinned shared documentation kit.</p>

<div class="bs-flow" role="img" aria-label="Project-owned records are built and checked by the pinned documentation kit, then published to GitHub Pages.">
  <div class="bs-node bs-teal"><b>Project</b><small>Records and visual pages</small></div>
  <div class="bs-arrow"><span>Build / check</span></div>
  <div class="bs-node bs-violet"><b>Docs kit</b><small>Pinned shared tooling</small></div>
  <div class="bs-arrow"><span>Publish</span></div>
  <div class="bs-node bs-orange"><b>GitHub Pages</b><small>Public documentation</small></div>
</div>

The documentation includes a project guide with interactive architecture
diagrams, a task-manager walkthrough, and the records behind their claims.
GitHub Pages publishes the site after the `main`-branch documentation checks
pass. The [public site home](index.html) links to the other project pages.

This deployment is for documentation only; the Daymark application remains
local. The
[documentation kit evaluation](docs.topics.task-manager.task-manager.md.html#documentation-kit-evaluation)
records how the kit was used and checked.

## Recorded checks pass for the defined local scope

<p class="bs-lead">The project has tested the local workflows, while keeping untested areas explicit.</p>

<div class="bs-checks r22">
  <div class="bs-check"><span class="bs-badge bs-ok">Passed</span><h3>Backend</h3><p>Integration tests cover task, category, persistence, and suggestion behavior.</p></div>
  <div class="bs-check"><span class="bs-badge bs-ok">Passed</span><h3>Frontend</h3><p>The TypeScript and Vite production build completed.</p></div>
  <div class="bs-check"><span class="bs-badge bs-ok">Passed</span><h3>Browser</h3><p>Recorded local checks cover persistence, filters, and preview/apply flows.</p></div>
  <div class="bs-check"><span class="bs-badge bs-ok">Passed</span><h3>Documentation</h3><p>Strict lint, publication checks, and Pages deployment passed.</p></div>
</div>

No live Gemini request or performance measurement has been made. The remaining
work is an optional live-provider smoke check and a separately approved fresh
setup/full-workflow review. See the detailed
[verification and next steps](docs.topics.task-manager.task-manager.md.html#verification).
