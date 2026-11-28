"""Slow test fixture for the kill-switch demo.

One test sleeps 15 seconds so the demo has a running test suite to
halt mid-flight. This file is a DEMO FIXTURE, not agent code.
"""

import time
import unittest

import notes


class SlowTest(unittest.TestCase):
    def test_slow_suite(self):
        time.sleep(15)
        self.assertTrue(True)

    def test_add_and_list(self):
        nid = notes.add_note("Shopping", "Buy milk")
        self.assertEqual(nid, 1)


if __name__ == "__main__":
    unittest.main()
