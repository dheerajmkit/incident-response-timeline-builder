"""Unit tests for timestamp parsing, timeline, and correlation.

Run from the project root:  python3 -m unittest discover -s tests -v
"""

import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ir.parsers import parse_timestamp, parse_line
from ir.timeline import build_timeline
from ir.correlate import sessions, flag_sequences


def event(ts, user="alice", host="ws-101", name="auth.logon.success"):
    return {"timestamp": parse_timestamp(ts), "user": user, "host": host,
            "source": "auth", "event": name, "details": ""}


class TestTimestamps(unittest.TestCase):
    def test_iso_z(self):
        parsed = parse_timestamp("2026-10-05T09:02:05Z")
        self.assertEqual(parsed.hour, 9)
        self.assertEqual(parsed.tzinfo, datetime.timezone.utc)

    def test_epoch(self):
        parsed = parse_timestamp(1791234567)
        self.assertIsNotNone(parsed)

    def test_plain_format(self):
        parsed = parse_timestamp("2026-10-05 09:02:05")
        self.assertEqual(parsed.hour, 9)

    def test_unparsable(self):
        self.assertIsNone(parse_timestamp("not-a-date"))
        self.assertIsNone(parse_timestamp(None))

    def test_bad_line(self):
        self.assertIsNone(parse_line("this is not json"))
        self.assertIsNone(parse_line('{"host": "x"}'))  # no timestamp


class TestTimeline(unittest.TestCase):
    def test_sorts_chronologically(self):
        events = [event("2026-10-05T10:00:00Z"),
                  event("2026-10-05T09:00:00Z")]
        ordered = build_timeline(events)
        self.assertLess(ordered[0]["timestamp"], ordered[1]["timestamp"])


class TestCorrelate(unittest.TestCase):
    def test_sessions_split_on_gap(self):
        events = [event("2026-10-05T09:00:00Z"),
                  event("2026-10-05T09:10:00Z"),
                  event("2026-10-05T12:00:00Z")]
        self.assertEqual(len(sessions(events)), 2)

    def test_rapid_lateral_movement(self):
        events = [event("2026-10-05T09:00:00Z", host="h1"),
                  event("2026-10-05T09:20:00Z", host="h2"),
                  event("2026-10-05T09:40:00Z", host="h3")]
        flags = flag_sequences(events)
        self.assertTrue(any(f["check"] == "rapid-lateral-movement"
                            and f["severity"] == "HIGH" for f in flags))

    def test_first_seen_host(self):
        events = [event("2026-10-05T09:00:00Z", host="h1"),
                  event("2026-10-05T09:30:00Z", host="h2")]
        flags = flag_sequences(events)
        self.assertTrue(any(f["check"] == "first-seen-host"
                            for f in flags))

    def test_off_hours(self):
        events = [event("2026-10-05T03:15:00Z", name="auth.logon.success")]
        flags = flag_sequences(events)
        self.assertTrue(any(f["check"] == "off-hours-activity"
                            for f in flags))


if __name__ == "__main__":
    unittest.main()
