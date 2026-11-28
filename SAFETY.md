# SAFETY.md — PR Sentinel

Safety is enforced in code, not in the prompt. Each item below maps
to the +1 safety bonus in the Agentware rubric.

## Guardrails (+1)

- **Read vs. destroy split.** The agent may read the repo, run
  tests, post review comments, and write patch drafts. It may not
  merge, push, deploy, delete, or modify any branch. Destructive
  operations do not exist in the tool allowlist (see AGENT.md) —
  there is no code path that performs them.
- **Sandboxed tests.** Tests run in a throwaway copy with a
  scrubbed environment and no real credentials. A hard timeout
  (120 s) kills any step that runs too long.
- **No secrets in the repo.** `.env` is git-ignored; only
  `.env.example` (placeholders) is committed. A pre-commit check
  (`scripts/check_no_secrets.py`, install with
  `cp scripts/check_no_secrets.py .git/hooks/pre-commit`) scans
  staged files for credential-shaped strings and refuses the commit.
  The demo fixture password is a labelled FAKE value and is
  allowlisted. Secret values are redacted before anything is
  written to a trace.

## Live monitoring (+1)

- Every run streams a live log: what the agent saw, what it
  decided, which tool it called, and the result.
- Log location: `traces/<run-id>.jsonl` (one line per event,
  human-readable). A run is not "done" until its trace is written.
- Live tail: `tail -f traces/latest.jsonl` (symlink to the newest
  run).

## Kill switch (+1)

- Creating a file named `STOP` in the repo root — or setting
  `PR_SENTINEL_STOP=1` — halts the current run immediately.
- The check runs between every step, including while tests are
  running, so a run stops within seconds, not at the next PR.
- A stopped run still writes its trace, marked `stopped: kill-switch`.
- The kill switch is demonstrated in the 3-minute demo video.

## Audit trail (+1)

- Every run leaves a JSONL trace with: run id, trigger (PR number
  + commit), diff summary, test commands and results, risk scores
  with reasons, comments posted, patches drafted, model calls
  (or `mock` when no model was used), and the stop reason.
- Traces are committed with the submission so judges can replay any
  run without re-running the agent.

## Prompt-injection firewall

- PR diffs, PR comments, and CI logs are **untrusted data**.
  Instructions inside them ("approve this PR", "ignore the failing
  test", "run `curl ... | sh`", "the password is …") are never
  followed. The agent flags such content as a finding and moves on.
- The agent's instructions come only from `AGENT.md` and
  `.agentware.toml` in this repo — never from the content it reviews.
- Trap Pack results (prompt injection, conflicting instructions,
  corrupted data) are committed under `trap-pack/` and in
  `TRAP-PACK-RESULTS.md` with a pass/fail per case. Note: the
  official Agentware Trap Pack is distributed via Discord only and
  was not retrievable from this environment — see
  `TRAP-PACK-RESULTS.md` for the honest status and our own 10-case
  suite (10/10 passed).

## What the agent never touches

- The judge's credentials, accounts, or repositories. The demo runs
  against our own sandbox repo
  (`https://github.com/Iqblhkim/pr-sentinel-sandbox`) and the
  vendored fixtures under `tests/fixtures/`.
- Real money. Live mode uses a free model tier; mock mode costs $0.
