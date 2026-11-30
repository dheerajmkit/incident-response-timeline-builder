#!/bin/sh
# Build the sample timeline with flags, then run the tests.
set -e
cd "$(dirname "$0")/.."
python3 run.py samples/events.jsonl --flags
python3 -m unittest discover -s tests -v
