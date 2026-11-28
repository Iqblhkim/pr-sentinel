# Stack decision — PR Sentinel

**Decision: Python 3, standard library only. No framework, no
dependencies, no build step.**

## Why Python stdlib (not Node)

| Concern | Python stdlib | Node |
|---|---|---|
| Judge setup time (<15 min) | `python3` is preinstalled on most judges' machines; zero install step | Needs `node` + `npm install` (network, time, failure modes) |
| Dependencies | None — `unittest`, `json`, `urllib`, `subprocess` are built in | `package.json` + node_modules, even for a small agent |
| Test runner for the demo | `python3 -m unittest discover -v` works out of the box | Needs a test runner choice + install |
| GitHub API calls | `urllib.request` (stdlib) | `fetch` is built in, but auth/typing helpers usually pull deps |
| Trace format | `json` module, JSONL by hand | Same, but more boilerplate |
| Agent loop clarity (Autonomy 30%) | A plain loop the judges can read in one file | Same, but npm scaffolding hides it |

The deciding factor is the judge path: clone → `cp .env.example
.env` → `python3 sentinel.py ...` with nothing to install. Every
extra install step is a chance the judge's 15-minute run fails.

## Model

- **Primary: `deepseek-v4.1-flash-free` via 100milionseek**
  (OpenAI-compatible at `https://100milionseek.top/v1`, 100M tokens
  per day, free tier, no card). Called with a browser User-Agent
  (plain urllib is blocked by Cloudflare on that endpoint).
- **Fallback: mock mode.** If the model is unreachable or no key is
  set, the agent runs rule-based triage (hardcoded-secret scan,
  test runner, log parser) and says so in the trace. It never fakes
  a model answer.
- **Backup (optional, not required for judges):** AgentRouter
  gateway (OpenAI-compatible) — only if the primary is down during
  development. Judges never need it.
- **Cost per run:** mock mode $0; live mode a few thousand tokens
  per PR (measure exactly at kickoff and write the number into
  README.md). The judge pays nothing either way.

## What the agent is (and is not)

- A single small Python program with an explicit loop: read diff →
  run tests → score → comment → diagnose → trace. No agent
  framework (LangChain/CrewAI/etc.) — a framework would hide the
  decision flow the Autonomy rubric (30%) needs to see.
- The sandbox demo repo (`sandbox-demo/`, Python stdlib too) is the
  thing the agent reviews, so the whole stack is one language and
  one runtime for the judge.

## Risks and mitigations

- **Judge has no Python 3.11+:** README states the requirement
  up front; `python3 --version` is the first quickstart check.
  (Node would have the same class of problem, with more steps.)
- **100milionseek unstable (seen before: HTTP 524):** mock mode is
  the default and the demo video is recorded in live mode only if
  the model answers; otherwise the video uses mock mode and says so.
- **GitHub API rate limits on a tokenless judge run:** the agent
  reads PRs via the test token in `.env`; the demo repo is ours, so
  no judge credentials are ever requested.

## Open items for kickoff

- Exact entrypoint name (`sentinel.py` is the placeholder).
- Timeout seconds per test step (draft: 120s).
- Exact token count per live run (measure and record).
- Trap Pack cases → add a `trap-pack-results/` section to the README.
