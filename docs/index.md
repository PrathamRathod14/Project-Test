# Documentation reading index

[Project context](PROJECT_CONTEXT.md) owns the repository map, build commands
and project choices. [Task routes](../AGENTS.md) name the guides to read before
each action.

## Current documentation

- [Daymark task manager](topics/task-manager/task-manager.md): scope, decisions, implementation status and checks.
- [Project progress](topics/project-progress/index.md): supervisor-friendly overview of delivered work and remaining limits.
- [Project progress record](topics/project-progress/project-progress.md): canonical summary and routes to detailed evidence.
- [Windows development](development/windows.md): install, migrate, run and verify the app.

- [Starter topic record](topics/guide/guide.md): architecture, ownership and adoption acceptance.
- [Visual guide source](topics/guide/index.md): the registered human-facing authoring example.
- [Home source](topics/home/index.md): the optional project-owned landing page.
- [Capability map](CAPABILITY_MAP.md): what the tooling does, where its code lives and who imports it.
- [Open work](open/OPEN.md): routes to unfinished owners.
- [Worklog](worklog.md): append-only chronology.

## Shared practices

Read the matching guide in the initialized `.docs-kit` submodule:

| Action | Shared guide |
|---|---|
| Code, performance or execution | `rules/engineering/code.md`, `performance.md`, `execution.md` |
| Delivery, handoffs or Git | `rules/engineering/delivery.md`, `handoffs.md`, `git.md` |
| Writing or changing a record | `rules/records.md` |
| Documentation placement, order of work and lifecycle | `rules/documentation.md` |
| A page for people: new on request, existing kept in step | Focused guides linked from `rules/writing.md` and `rules/maintenance.md` |
| Site authoring, checks, publication and reader changes | Focused guides linked from `rules/maintenance.md` |

Add named links here when project-owned development guidance, evidence or
session records are needed. Follow the shared canonical-home rules; create no
empty record collections or duplicate status boards.
