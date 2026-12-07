# Handoff reproduction — 2026-12-07

**Pass reproduced.** The one selected mocked API case passed on the same Daymark source revision and against the unchanged bar in the [qualification protocol](mock-suggestion-qualification.md#protocol-approved-2026-12-07). This is a separate attempt; [attempt 1](attempt-01.txt) remains the original evidence.

The project owner approved the bounded reproduction in the handoff chat. Codex accepted ownership of admission, execution, evidence review, cleanup, and reporting in that chat. The run used clean, detached Daymark revision `2f01e556882e3d06186d435565bf84055343e36b`, with kit gitlink `9d96e0cacb0f31d8ff50535a02da78dd60bf6af3`. The initialized kit in the main checkout matched that pin; the app test does not load the kit. The same existing Windows app environment supplied the interpreter. The [attempt 2 transcript](attempt-02.txt) records the exact node, runtime versions, output and cleanup, with checkout and environment paths redacted. A separate disposable checkout allowed the pinned revision to run without switching the user's branch. One serial invocation ran with a 180-second subprocess timeout within the agreed five-minute budget, including the reserved cleanup minute. No retry, dependency installation or code change was needed.

## Comparison

| Evidence | Original | Reproduction |
|---|---|---|
| Collected / passed | 1 / 1 | 1 / 1 |
| Exit | 0 | 0 |
| Warnings | One Starlette/AnyIO deprecation | Same warning |
| Pytest elapsed | 1.44 s | 2.08 s |
| Subprocess elapsed | 2.24 s | 3.66 s |

Inspection of the pinned test ties the observed pytest pass to these unchanged checks:

- Invalid consent, extra fields and wrong media type were rejected before any mocked provider call.
- Two previews returned the fixed response and left the saved task equal to its baseline. Both outbound task payloads matched exactly, with the description present only when opted in.
- Apply saved all four fields, preserved the rest, made no additional provider call, and the full expected task was read after SQLite reopen.

The elapsed times describe these invocations only. The detached checkout and subprocess supervision differed from the original setup; the evidence does not establish a cause for the timing difference or any performance effect. The transcript is a pytest test-level result, not a per-assertion capture. No browser, live provider, model quality, unexercised failure-path, or performance claim follows. The separate capability-map demonstration was not rerun.

Total after attempt 2: 2 attempts, 2 usable results, 0 lines of supporting code and 0 lines of tests; person's time not recorded.

**Cleanup and disposition:** The test process exited normally. The disposable SQLite database, pytest base, scratch run root, and detached worktree and its registration were removed and checked. No application or kit changes were made. No follow-up is required for the qualification; any Git landing is outside this handoff.
