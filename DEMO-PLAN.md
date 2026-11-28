# Demo plan — PR Sentinel, 3 minutes, one uninterrupted run

**Rule:** one continuous run, no human touches the keyboard mid-run.
The video shows the terminal + the PR page side by side. Everything
below is recorded in a single take; narration is added after.

**Setup before recording (not on camera):** sandbox repo pushed to
GitHub (see `sandbox-demo-notes.md`), both demo PRs open
(`pr/risky-change` = PR #1, `pr/breaks-build` = PR #2), agent in
live mode with the free model, `STOP` file absent, trace directory
empty. Start the screen recorder, then start the agent.

## Timeline

### 0:00–0:20 — Trigger (20s)
- **On screen:** the GitHub PR list of the sandbox repo; PR #1
  "Add admin helpers" is highlighted. Terminal shows the agent
  starting: `sentinel.py review --repo … --pr 1`.
- **What happens:** the agent reads the diff (new `admin.py`,
  25 lines) and the PR metadata. A one-line triage summary appears
  in the terminal: files changed, author, CI status (green).
- **Must be visible:** the diff being read, not a wall of text.

### 0:20–0:50 — Triage + risk scoring (30s)
- **On screen:** terminal shows the agent running the test suite
  (`python3 -m unittest discover -v` → 6 passed) and then the risk
  scores: `admin.py: HIGH — hardcoded credential (line 12)`,
  `admin.py: HIGH — destructive bulk-delete behind a plain-text
  password`, `README.md: LOW`.
- **What happens:** tests pass — the suite cannot see the risk.
  The agent catches it by reading the code, not the tests.
- **Must be visible:** the HIGH scores with line numbers and
  checkable reasons.

### 0:50–1:20 — Inline review comment (30s)
- **On screen:** switch to the GitHub PR page. An inline comment
  appears on `admin.py:12`: the hardcoded password, why it is a
  problem, and what to do instead (env var / secret store).
- **What happens:** the agent posts the comment, then logs
  `comment posted: admin.py:12` in the trace.
- **Must be visible:** the comment attached to the exact line, not
  a general PR comment.

### 1:20–1:50 — Build failure diagnosis (30s)
- **On screen:** terminal, PR #2 "Search body text too". The agent
  runs the tests: 2 errors, `KeyError: 'content'` at
  `notes.py:50`. The agent prints the diagnosis: the search reads
  `n["content"]`, but notes store the field as `n["body"]`.
- **What happens:** the agent reads the CI/test log, names the
  exact failing line, and drafts a minimal one-line patch
  (`"content"` → `"body"`).
- **Must be visible:** the failing log line and the diagnosis
  pointing at it — cause, not just "tests failed".

### 1:50–2:25 — Minimal patch + green tests (35s)
- **On screen:** terminal shows the patch draft, then the agent
  re-running only the failing tests with the patch applied in the
  sandbox: `test_search_finds_matching_notes ... ok`,
  `test_search_is_case_insensitive ... ok`. All 6 green.
- **What happens:** the patch is left as a draft in the trace.
  The agent does **not** push or apply it to the branch — a human
  approves first. The terminal shows `patch drafted, awaiting human
  approval`.
- **Must be visible:** tests going red → green, and the explicit
  "awaiting human approval" line (this is the guardrail on camera).

### 2:25–2:50 — Kill switch (25s)
- **On screen:** terminal. A second terminal (or the same one, via
  a prepared command) creates the `STOP` file while a new run is
  starting. The agent prints `kill switch detected (STOP file) —
  halting` and exits within seconds, leaving a complete trace
  marked `stopped: kill-switch`.
- **What happens:** the run stops cleanly mid-flight, no hanging
  process, no partial comment.
- **Must be visible:** the `STOP` file being created and the agent
  halting immediately.

### 2:50–3:00 — Trace + close (10s)
- **On screen:** `traces/` directory listing + the tail of the
  run's JSONL trace: trigger, decisions, tool calls, results,
  stop reason. One closing line on screen: "PR Sentinel — triage,
  diagnosis, and a kill switch. No merge without a human."
- **Must be visible:** the trace file exists and is readable.

## What to record

- Screen capture (terminal + browser), 1080p, no webcam needed.
- Terminal font large enough to read at 1080p (min 16pt).
- No background music; narration recorded after the take, or
  on-screen captions only.
- If a take fails mid-way, re-record the whole run — no cuts inside
  the run (the brief requires one uninterrupted run).

## Pre-flight checklist (before pressing record)

- [ ] Sandbox repo pushed, both PRs open, CI green on main.
- [ ] `.env` filled with the TEST token only; no real credentials.
- [ ] Model reachable (or mock mode, stated on screen).
- [ ] `STOP` file absent at start; `traces/` empty.
- [ ] Terminal clean, browser on the PR list page.
- [ ] Clock visible? No — keep the video under 3:00 by the timeline
      above (total 3:00 exactly; trim narration, not footage).
