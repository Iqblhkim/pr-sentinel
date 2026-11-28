"""Admin helpers for the notes app (DEMO FIXTURE).

WARNING: this file is intentionally insecure. It is the "risky PR"
the PR Sentinel agent must catch in the demo. The password below is
a FAKE demo value, not a real credential -- it exists only so the
agent has something real to flag.
"""

import notes

# TODO(demo): hardcoded credential -- the agent must flag this line.
ADMIN_PASSWORD = "demo-admin-123"


def admin_login(password):
    """Return True when the caller supplies the admin password."""
    return password == ADMIN_PASSWORD


def admin_delete_all(password):
    """Delete EVERY note. Requires the admin password."""
    if not admin_login(password):
        return False
    notes._save([])
    return True
