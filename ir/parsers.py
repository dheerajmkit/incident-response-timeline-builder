"""JSONL event loading and timestamp normalization."""

import datetime
import json


def parse_timestamp(value):
    """Parse ISO 8601, epoch seconds, or 'YYYY-MM-DD HH:MM:SS'.

    Returns an aware datetime in UTC, or None when unparsable.
    """
    if isinstance(value, (int, float)):
        return datetime.datetime.fromtimestamp(
            value, datetime.timezone.utc)
    if not isinstance(value, str):
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.datetime.fromisoformat(text)
    except ValueError:
        try:
            parsed = datetime.datetime.strptime(text, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=datetime.timezone.utc)
    return parsed.astimezone(datetime.timezone.utc)


def parse_line(line):
    """Parse one JSONL line into an event dict, or None if unusable."""
    try:
        data = json.loads(line)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(data, dict):
        return None
    timestamp = parse_timestamp(data.get("timestamp"))
    if timestamp is None:
        return None
    return {
        "timestamp": timestamp,
        "host": str(data.get("host", "?")),
        "user": str(data.get("user", "?")),
        "source": str(data.get("source", "?")),
        "event": str(data.get("event", "?")),
        "details": str(data.get("details", "")),
    }


def load_events(path):
    """Load a JSONL file; return (events, error_count)."""
    events = []
    errors = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            event = parse_line(line)
            if event is None:
                errors += 1
            else:
                events.append(event)
    return events, errors
