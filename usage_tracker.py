#!/usr/bin/env python3
"""Stop hook: record each Claude turn to usage_log.json.
Display is handled by usage_monitor.py in the split pane."""
import json
import os
import sys
from datetime import datetime

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "usage_log.json")

try:
    sys.stdin.read()
except Exception:
    pass

try:
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
except (FileNotFoundError, json.JSONDecodeError):
    data = {"messages": []}

data["messages"].append(datetime.now().isoformat())

with open(LOG_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
