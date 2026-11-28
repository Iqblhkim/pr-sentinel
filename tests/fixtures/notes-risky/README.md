# notes-demo (sandbox fixture)

A tiny notes app, written to be reviewed by the PR Sentinel agent in
the Agentware hackathon demo. **This is a fixture, not the agent.**

- Python 3.11+ standard library only — no dependencies, no install step.
- Notes are stored in `notes.json` (or the path in `NOTES_STORE`).

## Run the tests

```bash
python3 -m unittest discover -v
```

Expected on `main`: 6 tests, all green, in under a second.

## Admin helpers

`admin.py` adds an admin login plus `admin_delete_all()`, for
bulk-deleting notes. The admin password is checked in plain text
against a constant in the file.

## Branches (demo PRs)

- `main` — clean app, all tests pass.
- `pr/risky-change` — adds an admin helper with a hardcoded password.
  The test suite still passes: only the agent can catch this.
- `pr/breaks-build` — one wrong dict key breaks search; two tests fail
  with a clear `KeyError` pointing at the exact line.

See `../sandbox-demo-notes.md` for the full demo script and the
push instructions (the repo is local-only until kickoff).
