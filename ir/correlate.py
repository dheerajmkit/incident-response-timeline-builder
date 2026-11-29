"""Session correlation and suspicious-sequence flags."""

import datetime

SESSION_GAP = datetime.timedelta(minutes=30)
LATERAL_WINDOW = datetime.timedelta(minutes=60)
OFF_HOURS = range(0, 5)  # 00:00-04:59 UTC


def sessions(events, gap=SESSION_GAP):
    """Group events into (user, host) sessions split on long gaps."""
    ordered = sorted(events, key=lambda e: e["timestamp"])
    result = []
    current = None
    for event in ordered:
        key = (event["user"], event["host"])
        if current is None or current["key"] != key \
                or event["timestamp"] - current["end"] > gap:
            current = {"key": key, "user": event["user"],
                       "host": event["host"], "start": event["timestamp"],
                       "end": event["timestamp"], "count": 0, "events": []}
            result.append(current)
        current["end"] = event["timestamp"]
        current["count"] += 1
        current["events"].append(event)
    return result


def flag_sequences(events):
    """Flag suspicious patterns in a chronological timeline."""
    ordered = sorted(events, key=lambda e: e["timestamp"])
    findings = []
    seen_pairs = set()
    seen_hosts_by_user = {}
    for event in ordered:
        hour = event["timestamp"].hour
        if hour in OFF_HOURS:
            findings.append({
                "check": "off-hours-activity", "severity": "LOW",
                "object": f"{event['user']}@{event['host']}",
                "message": f"{event['event']} at "
                           f"{event['timestamp'].strftime('%H:%M')} UTC",
            })
        pair = (event["user"], event["host"])
        if event["event"] == "auth.logon.success" \
                and pair not in seen_pairs:
            seen_pairs.add(pair)
            prior_hosts = seen_hosts_by_user.get(event["user"], set())
            if prior_hosts:
                findings.append({
                    "check": "first-seen-host", "severity": "MEDIUM",
                    "object": f"{event['user']}@{event['host']}",
                    "message": f"first logon to {event['host']} for "
                               f"{event['user']}",
                })
            prior_hosts.add(event["host"])
            seen_hosts_by_user[event["user"]] = prior_hosts

    logons = [e for e in ordered if e["event"] == "auth.logon.success"]
    by_user = {}
    for event in logons:
        by_user.setdefault(event["user"], []).append(event)
    for user, user_logons in by_user.items():
        for i, start in enumerate(user_logons):
            window = [e for e in user_logons[i:]
                      if e["timestamp"] - start["timestamp"]
                      <= LATERAL_WINDOW]
            hosts = {e["host"] for e in window}
            if len(hosts) >= 3:
                findings.append({
                    "check": "rapid-lateral-movement", "severity": "HIGH",
                    "object": user,
                    "message": f"{user} logged on to {len(hosts)} hosts "
                               f"within 60 minutes",
                })
                break
    return findings
