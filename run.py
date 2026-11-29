#!/usr/bin/env python3
"""Build a chronological incident timeline from JSONL log exports.

Usage:
    python3 run.py <events.jsonl> [more.jsonl ...] [--markdown]

Exit codes: 2 = usage error / unreadable file,
            1 = at least one event line could not be parsed,
            0 = clean run.
"""

import argparse
import sys

from ir.parsers import load_events
from ir.timeline import render_text, render_markdown
from ir.correlate import sessions, flag_sequences
from ir.report import summarize


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", nargs="+", help="JSONL event file(s)")
    parser.add_argument("--markdown", action="store_true",
                        help="emit the timeline as Markdown")
    parser.add_argument("--flags", action="store_true",
                        help="flag suspicious sequences after the timeline")
    args = parser.parse_args(argv)

    all_events = []
    errors = 0
    for path in args.events:
        try:
            events, bad = load_events(path)
        except OSError as exc:
            print(f"error: cannot read {path}: {exc}", file=sys.stderr)
            return 2
        all_events.extend(events)
        errors += bad

    if args.markdown:
        print(render_markdown(all_events))
    else:
        print(render_text(all_events))

    summary = summarize(all_events)
    print(f"\nsources: {summary['by_source']}")
    print(f"hosts: {summary['hosts']}  users: {summary['users']}")
    if args.flags:
        findings = flag_sequences(all_events)
        print(f"\nflags: {len(findings)}")
        for f in findings:
            print(f"[{f['severity']}] {f['check']} ({f['object']}): "
                  f"{f['message']}")
        found_sessions = sessions(all_events)
        print(f"sessions: {len(found_sessions)}")
        for s in found_sessions:
            print(f"  {s['user']}@{s['host']}: "
                  f"{s['start'].strftime('%H:%M')}-"
                  f"{s['end'].strftime('%H:%M')} UTC, {s['count']} event(s)")
    if errors:
        print(f"warning: {errors} line(s) could not be parsed",
              file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
