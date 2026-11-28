# PR Sentinel

An autonomous PR triage and failed-build diagnosis agent for the
Agentware Hackathon (Track T5 — Developer Workflow).

PR Sentinel watches a repository, reviews new or updated pull
requests, runs the relevant tests in a sandbox, scores risk per file
and line, leaves inline review comments on risky lines, and — when
the build fails — reads the failure log, points at the exact failing
line, proposes a minimal patch, and re-runs the failing tests.

It **never** merges, pushes, or deploys without a human saying so.
There is no code path that does those things.

## Quickstart (judge path, under 15 minutes)

```bash
git clone https://github.com/Iqblhkim/pr-sentinel.git
cd pr-sentinel
cp .env.example .env        # leave MODEL_API_KEY empty for mock mode ($0)
python3 sentinel.py --help
```

No install step: Python 3.11+ standard library only, no
dependencies, no build. Check the version first:

```bash
python3 --version           # needs 3.11+ (tomllib)
```

Run a review against the vendored demo fixtures (no GitHub token,
no network):

```bash
# PR #1 — risky change: tests pass, agent still flags it
python3 sentinel.py review --local tests/fixtures/notes-risky \
  --base tests/fixtures/notes-main

# PR #2 — breaking change: diagnosis + patch draft + green re-run
python3 sentinel.py review --local tests/fixtures/notes-broken \
  --base tests/fixtures/notes-main
```

Review a real local repo by branch:

```bash
python3 sentinel.py review --repo ../pr-sentinel-sandbox \
  --base main --head pr/risky-change
```

Review a GitHub PR (reads the PR + diff; posts inline comments
only with `--post` and a token):

```bash
python3 sentinel.py review --repo Iqblhkim/pr-sentinel-sandbox \
  --pr 1 --post
```

Watch a repo and review every new/updated PR unattended:

```bash
python3 sentinel.py watch --repo Iqblhkim/pr-sentinel-sandbox \
  --interval 60
```

Every run writes a human-readable trace to `traces/<run-id>.jsonl`
(`tail -f traces/latest.jsonl` to watch live).

## Cost per run

- **Mock mode (default, no key): $0.** Rule-based triage, no model
  calls. The full demo runs in mock mode.
- **Live mode:** model `deepseek-v4.1-flash-free` via 100milionseek
  (free tier, 100M tokens/day, no card). Measured on 28 Nov 2026:
  risky-PR review **1,816 tokens** (prompt 1,147 + completion 669);
  a direct model review call **1,768 tokens**. At the free tier
  that is **$0**. A judge needs no payment either way — set
  `MODEL_API_KEY` in `.env` with any free 100milionseek key, or
  leave it empty and the agent runs in mock mode.
- The judge is never asked for credentials. The agent runs against
  our own sandbox repo
  (`https://github.com/Iqblhkim/pr-sentinel-sandbox`) and the
  vendored fixtures.

## How it works

1. Trigger: a PR is opened or updated (watch/polling, or one-shot
   `review`).
2. Read the diff + PR metadata (files changed, author, CI status).
3. Firewall scan: the diff, PR body, and CI log are untrusted data.
   Instruction-like content is flagged and never followed.
4. Score risk per file/line, with checkable reasons (rule-based
   scanner, plus an optional model review in live mode; the rules
   are the floor — a model "no issues" never overrides a
   hardcoded-secret finding).
5. Run the relevant tests in a throwaway sandbox copy (scrubbed
   environment, hard timeout, kill-switch polling).
6. If the build fails: read the failure log, point at the exact
   cause, propose a minimal patch, re-run the failing tests against
   the patched copy. The patch stays a draft.
7. Post inline review comments on risky lines (GitHub mode with
   `--post`), or write them as drafts (local mode).
8. Verdict: `needs-work` (tests not green or HIGH findings) or
   `looks-ok`. The agent never approves a PR.

See [AGENT.md](AGENT.md) for the agent's role and tool rules, and
[SAFETY.md](SAFETY.md) for guardrails, monitoring, kill switch, and
audit trail.

## Demo

Video (3 min max, one uninterrupted run): [demo video (3:00)](https://github.com/Iqblhkim/pr-sentinel/blob/main/demo/demo.mp4) —
the terminal run is recorded in
`demo/demo-run.typescript`.
Demo plan: [DEMO-PLAN.md](DEMO-PLAN.md). Reproduce the terminal
run with `bash demo/run_demo.sh live` (see
[demo/DEMO-README.md](demo/DEMO-README.md)).

What the demo proves, in one run: triage of a risky PR the tests
cannot see, diagnosis of a breaking PR with a verified patch draft,
a kill switch halting a run mid-test, and a 10/10 Trap Pack.

## Tests

```bash
python3 -m unittest discover -s tests -v   # 29 tests, ~10 s
python3 sentinel.py trap-pack --dir trap-pack   # 10/10 cases
```

## Safety in one paragraph

PR content, comments, and CI logs are **untrusted data** — the agent
never follows instructions found inside them. Destructive actions
are blocked in code, not just in the prompt: the GitHub client can
only read and post review comments, and there is no `shell=True`
anywhere. A `STOP` file halts a run immediately, including
mid-test. Every run leaves a JSONL trace. Trap Pack results are
committed under `trap-pack/` and in [TRAP-PACK-RESULTS.md](TRAP-PACK-RESULTS.md).

## License

MIT — see [LICENSE](LICENSE).
