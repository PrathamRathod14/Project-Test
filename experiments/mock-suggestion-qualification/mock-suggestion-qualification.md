# Mock suggestion qualification

## Protocol approved 2026-12-07

Qualification of Daymark's API and persistence boundaries, not an exploratory investigation.
Decision: can this revision meet the existing [AI suggestions contract](../../docs/topics/task-manager/task-manager.md#ai-suggestions) with a deterministic provider?
The recorded Milestone 3 checks motivate reuse but are not results for this revision.
Hypothesis: consent and field opt-in govern generation; only Apply persists the suggested changes.

Use the existing test fixture in [test_tasks.py](../../backend/tests/test_tasks.py), with one completed synthetic task (Draft, Private notes, medium priority, category Work), fresh Alembic-migrated SQLite, and the fixed SUGGESTION response via HTTPX MockTransport. The same saved task immediately before Generate is the no-change baseline; for Apply the reference is that task with only title, description, priority and next_steps replaced.

Pass with exact equality, no tolerance: reject invalid consent, extra fields or wrong media type with zero provider calls; two successful previews send only title and priority plus description when opted in, return the fixed response and leave stored task unchanged; explicit Apply saves all four fields, preserves all others, makes no additional provider call, and survives reopen. The single selected test must pass. Fail on a valid contract failure; inconclusive on invalid setup or incomplete evidence. No tuning or figures; use a result checklist.

Execution owner: Codex, including cleanup. Existing environments only, one serial local test process, one case, one retry only for diagnosed setup/execution trouble. Both demos: five minutes including one minute reserved for cleanup; stop on decisive evidence, at the budget, or when setup cannot yield valid evidence. No live calls, installs or application changes. Duration is operational, not a performance result. For source-line totals use added/changed line counts of supporting code and its tests separately (git diff --numstat); no qualification support files are added.

## Attempt 1 and final verdict

**Pass for the pinned revision and selected mocked API case.** On 2026-12-07,
pytest collected one case and passed it (exit 0; 1.44 s reported by pytest;
2.24 s process wall time). The tracked source matched the pins in the
[raw attempt transcript](attempt-01.txt), which also records the exact
command (with local paths replaced by placeholders), environment,
known Starlette/AnyIO deprecation warning and
cleanup. No rerun or settings change was needed. No CPU or memory
consumption was measured; no separate reservation was needed for this
single short local test.

- Consent, media type and extra-field rejection: pass; zero mocked calls before valid requests.
- Both outbound payloads matched the expected fields exactly; both previews returned the expected suggestion and kept the stored baseline unchanged.
- Apply saved the four fields and preserved the rest, including category and completion. There were exactly two mocked calls in total and the saved values matched after SQLite reopen.

Total after attempt 1: 1 attempt, 1 usable result, 0 lines of supporting code and 0 lines of tests; person's time not recorded.

To reproduce, use the exact test node and environment in the transcript
from the repository root, substituting a new, unused path under .build for
the pytest base directory. The pinned test and its fixture are the producing
code and inputs; the mock uses only a synthetic credential and never
contacts Gemini.

This does not qualify browser behavior, live provider behavior or quality,
failure paths not exercised by this case, or application performance. Rerun
the check if relevant source, fixture or runtime identity changes before
using this verdict as current evidence. No follow-up is required for this
bounded decision.

## Separate demonstration: generated importers

One disposable fixture run, with three checker calls, completed with exit 0.
The [raw generator and checker transcript](capability-map-demo.txt) shows
the positive check, deliberate stale rejection, and repaired positive check.
This is not a second Daymark qualification attempt.

Reproduction: in a fresh temporary Git repository, set tooling_roots to
["tools/"] and experiment_roots to ["experiments/"] in docs/site/site.toml.
Add a capability-map table at docs/CAPABILITY_MAP.md with the standard four
columns and one initially blank Imported by cell: need "Format a check
result", code link ../tools/format_result.py, state exists. Define
format_result(passed) in that module (return 'pass' if passed else 'fail').
Put the following single import in experiments/first/run.py:

    from tools.format_result import format_result

Stage these four files in the fixture, run the generator command in the
transcript, and call capability_map.check(fixture_root) using the existing
docs environment with the pinned kit's tooling directory on sys.path.
Repeat the check after staging a copy of the import at
experiments/second/run.py but before regenerating. Expect one stale error
and no warnings. Regenerate and check again; expect zero errors and zero
warnings. The checker groups callers by experiment directory in this setup.
The fixture was removed and neither the project's map nor the kit changed.

The retained transcripts redact the host name, account and checkout paths,
and unique temporary paths. Results, timings, source pins, runtime versions,
warnings, and cleanup outcomes are unchanged.

The test checks behavior; the kit makes the question, frozen decision bar,
evidence, source identity and scope reusable. The generated map separately
detects drift between a tooling inventory and actual Python imports.

## Handoff reproduction

The [separate reproduction record](reproduction.md) compares the original
result with attempt 2 and links its own retained transcript.
