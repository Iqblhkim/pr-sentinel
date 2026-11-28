"""Tests for the notes fixture app. Stdlib unittest only.

Run:  python3 -m unittest discover -v
"""

import os
import tempfile
import unittest

import notes


class NotesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        notes.STORE_PATH = os.path.join(self.tmp.name, "notes.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_and_list(self):
        nid = notes.add_note("Shopping", "Buy milk")
        self.assertEqual(nid, 1)
        items = notes.list_notes()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Shopping")

    def test_list_newest_first(self):
        notes.add_note("First", "one")
        notes.add_note("Second", "two")
        titles = [n["title"] for n in notes.list_notes()]
        self.assertEqual(titles, ["Second", "First"])

    def test_search_finds_matching_notes(self):
        notes.add_note("Meeting", "Discuss roadmap")
        notes.add_note("Shopping", "Buy milk")
        found = notes.search_notes("roadmap")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["title"], "Meeting")

    def test_search_is_case_insensitive(self):
        notes.add_note("Meeting", "Discuss Roadmap")
        self.assertEqual(len(notes.search_notes("ROADMAP")), 1)

    def test_delete_removes_note(self):
        nid = notes.add_note("Temp", "delete me")
        self.assertTrue(notes.delete_note(nid))
        self.assertEqual(notes.list_notes(), [])

    def test_delete_missing_returns_false(self):
        self.assertFalse(notes.delete_note(999))


if __name__ == "__main__":
    unittest.main()
