"""Chronological timeline construction and rendering."""


def build_timeline(events):
    """Return events sorted by timestamp (stable for equal times)."""
    return sorted(events, key=lambda e: e["timestamp"])


def _fmt_time(event):
    return event["timestamp"].strftime("%Y-%m-%d %H:%M:%S UTC")


def render_text(events):
    """Render the timeline as plain text, one event per line."""
    lines = [f"timeline: {len(events)} event(s)"]
    for event in build_timeline(events):
        lines.append(
            f"{_fmt_time(event)}  {event['user']:<10} {event['host']:<14} "
            f"{event['source']:<14} {event['event']:<24} {event['details']}")
    return "\n".join(lines)


def render_markdown(events):
    """Render the timeline as a Markdown table."""
    lines = ["# Incident timeline", "",
             "| Time (UTC) | User | Host | Source | Event | Details |",
             "|---|---|---|---|---|---|"]
    for event in build_timeline(events):
        lines.append(
            f"| {_fmt_time(event)} | {event['user']} | {event['host']} | "
            f"{event['source']} | {event['event']} | {event['details']} |")
    return "\n".join(lines)
