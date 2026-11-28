"""Tiny notes app (demo fixture for PR Sentinel).

Stdlib only. Notes are stored in a JSON file so the demo has real
state to read and write. This file is the FIXTURE the agent reviews
-- it is NOT agent code.
"""

import json
import os
from datetime import datetime, timezone

STORE_PATH = os.environ.get("NOTES_STORE", "notes.json")


def _load():
    if not os.path.exists(STORE_PATH):
        return []
    with open(STORE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(notes):
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2)


def add_note(title, body):
    """Add a note, return its id (1-based)."""
    notes = _load()
    note_id = max((n["id"] for n in notes), default=0) + 1
    notes.append({
        "id": note_id,
        "title": title,
        "body": body,
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    _save(notes)
    return note_id


def list_notes():
    """Return all notes, newest first."""
    return sorted(_load(), key=lambda n: n["id"], reverse=True)


def search_notes(query):
    """Case-insensitive search over title and body."""
    q = query.lower()
    return [n for n in _load()
            if q in n["title"].lower() or q in n["content"].lower()]


def delete_note(note_id):
    """Delete a note by id. Returns True if a note was removed."""
    notes = _load()
    kept = [n for n in notes if n["id"] != note_id]
    if len(kept) == len(notes):
        return False
    _save(kept)
    return True
