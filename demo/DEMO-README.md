# Demo — PR Sentinel, one uninterrupted run

## What the video shows

One continuous terminal run (plus the GitHub PR pages side by side),
no human touches the keyboard mid-run:

| Time | What happens |
|------|--------------|
| 0:00–0:20 | Trigger: PR #1 "Add admin helpers" — agent reads the diff |
| 0:20–0:50 | Triage: tests pass 6/6, agent still flags `admin.py:12` (hardcoded credential) + the bulk-delete behind a plain-text password |
| 0:50–1:20 | Inline review comment drafted for `admin.py:12` (posted with `--post` + a token; drafted in the recorded run) |
| 1:20–1:50 | PR #2 "Search body text too": 2 errors, `KeyError: 'content'` at `notes.py:50`; agent names the exact cause |
| 1:50–2:25 | Minimal one-line patch drafted (`"content"` → `"body"`), failing tests re-run GREEN in a sandbox copy; patch stays a draft, awaiting human approval |
| 2:25–2:50 | Kill switch: `STOP` file created while tests run — agent halts in ~2 s, exit 130, complete trace |
| 2:50–3:00 | Trap Pack 10/10 + trace listing |

## Reproduce the terminal run

```bash
bash demo/run_demo.sh live   # or: bash demo/run_demo.sh mock
```

The terminal part takes ~40 seconds (the test suites are small).
The 3-minute video adds the PR-page walkthrough and narration on
top; the terminal footage itself is uncut.

Record it with:

```bash
script -c "bash demo/run_demo.sh live" demo/demo-run.typescript
```

A capture of the reference run is committed here as
`demo/demo-run.typescript`. Convert to video with `scriptreplay`
or re-record on camera; `ffmpeg` is available in this environment.

## Files

- `run_demo.sh` — the whole demo in one script, no input needed.
- `slow-fixture/` — notes app + a 15 s test, so the kill-switch
  demo has a running suite to halt mid-flight. Fixture, not agent
  code.
- `demo-run.typescript` — terminal capture of the reference run.
