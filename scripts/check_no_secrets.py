#!/usr/bin/env python3
"""Pre-commit secret scan for the PR Sentinel repo.

Scans staged files for credential-shaped strings and refuses the
commit if any are found. Stdlib only.

Install:  cp scripts/check_no_secrets.py .git/hooks/pre-commit
          chmod +x .git/hooks/pre-commit
(Or run it by hand:  python3 scripts/check_no_secrets.py)
"""

import re
import subprocess
import sys

PATTERNS = [
    # Known real formats (never commit one of these).
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    # Generic: a credential-named assignment whose quoted value is
    # long AND mixed-case AND contains a digit — i.e. shaped like a
    # real secret, not a short/labelled fake like "test-key".
    re.compile(r"""(?ix)(password|passwd|api[_-]?key|secret[_-]?access[_-]?key|secret|token|private[_-]?key)\s*[:=]\s*["'](?=[^"'\n]{20,})(?=[^"'\n]*[a-z])(?=[^"'\n]*[A-Z])(?=[^"'\n]*[0-9])[^"'\n]+["']"""),
]

# The demo fixture password is a labelled FAKE value; it is allowed.
ALLOWLIST = {"demo-admin-123"}


def main():
    proc = subprocess.run(["git", "diff", "--cached", "--name-only"],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        print("check_no_secrets: not a git repo, skipping")
        return 0
    bad = []
    for path in proc.stdout.splitlines():
        if not path or path.endswith((".png", ".jpg", ".mp4", ".typescript")):
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except OSError:
            continue
        for pattern in PATTERNS:
            for m in pattern.finditer(content):
                value = m.group(0)
                if any(a in value for a in ALLOWLIST):
                    continue
                bad.append((path, value[:60]))
    if bad:
        print("check_no_secrets: REFUSING COMMIT — credential-shaped "
              "strings found:")
        for path, value in bad:
            print(f"  {path}: {value}...")
        print("Remove the secret (use .env, never commit it) and retry.")
        return 1
    print("check_no_secrets: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
