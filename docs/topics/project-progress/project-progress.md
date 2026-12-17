# Project progress

## Purpose and current state

Daymark combines a local, single-user task manager with an evaluation of the
version-pinned documentation kit. The application and its verified scope are
owned by the [Daymark task manager record](../task-manager/task-manager.md).
This summary links to that record and the project's verification history.

The documentation site is public on GitHub Pages. The Daymark application
itself remains local and is not deployed.

## Delivered application work

The task manager supports creating, viewing, editing, completing, reopening,
and deleting tasks. Tasks can be organized into categories and filtered by
status, priority, and category together. Removing a category keeps its tasks
and marks them Uncategorized.

The frontend is built with React and TypeScript. A FastAPI backend validates
requests and reads or writes task data in a local SQLite database. Alembic
migrations create and evolve the database schema.

## Optional AI suggestions

When configured with a Gemini key, Daymark can suggest a task title,
description, priority, and next-step checklist. The person reviews a preview
before deciding to discard it or explicitly apply it. The core task manager
works without an AI key.

AI suggestion checks use a mock provider. No authenticated live Gemini request
or model-quality evaluation has been run.

## Documentation kit and public site

The project uses the pinned documentation kit for its written records, rendered
pages, shared reader, and site checks. Project-owned pages explain Daymark and
the system architecture with interactive diagrams.

GitHub Pages publishes the documentation bundle after the `main`-branch
workflow passes its documentation check. The site's
[Home source](../home/index.md) defines the landing page and navigation.

## Verification and remaining work

Recorded checks include backend integration tests, the frontend production
build, and local browser workflows for persistence, categories, combined
filters, and the optional suggestion preview/apply flow. Documentation builds,
strict lint, publication checks, and the Pages deployment workflow have also
passed. The detailed [verification record](../task-manager/task-manager.md#verification)
states the scope and environment for each milestone.

Live Gemini connectivity and application performance have not been measured.
The remaining work is an optional live Gemini smoke check and a separately
approved fresh-setup and full-workflow review; see
[next milestones](../task-manager/task-manager.md#next-milestones).
