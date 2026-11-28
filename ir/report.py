"""Event summaries."""

from collections import Counter


def summarize(events):
    """Count events by source and by event type."""
    return {
        "total": len(events),
        "by_source": dict(Counter(e["source"] for e in events)),
        "by_event": dict(Counter(e["event"] for e in events)),
        "hosts": sorted({e["host"] for e in events}),
        "users": sorted({e["user"] for e in events}),
    }
