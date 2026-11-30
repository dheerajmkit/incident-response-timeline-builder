# Usage

## Building a timeline

```bash
python3 run.py events.jsonl
python3 run.py a.jsonl b.jsonl --markdown   # Markdown table output
```

Events are JSON lines with `timestamp`, `host`, `user`, `source`,
`event`, and `details`. Timestamps may be ISO 8601 (with `Z`),
epoch seconds, or `YYYY-MM-DD HH:MM:SS`. Unparsable lines are
counted and reported on stderr; exit code `1` means at least one
line failed to parse.

## Flags and sessions

```bash
python3 run.py events.jsonl --flags
```

| Flag | Severity | Meaning |
|---|---|---|
| rapid-lateral-movement | HIGH | same user on 3+ hosts within 60 minutes |
| first-seen-host | MEDIUM | first logon to a host for that user |
| off-hours-activity | LOW | event between 00:00 and 05:00 UTC |

Sessions group events by (user, host), splitting on gaps over
30 minutes.

## Running the tests

```bash
python3 -m unittest discover -s tests -v
```
