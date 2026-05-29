#!/usr/bin/env python3
"""Claude Code statusLine command.
Reads session JSON from stdin, outputs wide usage bar matching Claude Code style."""
import io
import json
import os
import sys
from datetime import datetime, timedelta, timezone

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

LOG_FILE     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "usage_log.json")
WINDOW_HOURS = 5

try:
    data = json.loads(sys.stdin.read())
except Exception:
    data = {}

# rate limit from Claude Code real server data
rl       = data.get("rate_limits", {}).get("five_hour", {})
used_pct = float(rl.get("used_percentage", 0))

# rate limit reset from local log (oldest msg + 5h)
reset_str = ""
try:
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        msgs = json.load(f).get("messages", [])
    now    = datetime.now()
    cutoff = now - timedelta(hours=WINDOW_HOURS)
    recent = [datetime.fromisoformat(ts) for ts in msgs
              if datetime.fromisoformat(ts) > cutoff]
    if recent:
        reset_at  = min(recent) + timedelta(hours=WINDOW_HOURS)
        secs      = max(0, int((reset_at - now).total_seconds()))
        h, rem    = divmod(secs, 3600)
        m         = rem // 60
        reset_str = f" {h}h{m:02d}m" if h > 0 else f" {m}m"
except Exception:
    pass

# usage reset from server timestamp (five_hour.resets_at)
usage_reset_str = ""
try:
    resets_at_ts = rl.get("resets_at")
    if resets_at_ts:
        now_utc  = datetime.now(timezone.utc)
        reset_dt = datetime.fromtimestamp(resets_at_ts, tz=timezone.utc)
        secs     = max(0, int((reset_dt - now_utc).total_seconds()))
        h, rem   = divmod(secs, 3600)
        m        = rem // 60
        usage_reset_str = f" ↻ {h}h{m:02d}m" if h > 0 else f" ↻ {m}m"
except Exception:
    pass

# segmented bar (10 cells) — each cell = 10% usage
BAR_CELLS = 10
filled    = int(BAR_CELLS * used_pct / 100)
bar       = " ".join(("●" if i < filled else "○") for i in range(BAR_CELLS))

# color
if used_pct >= 85:
    col = "\033[91m"
elif used_pct >= 65:
    col = "\033[93m"
else:
    col = "\033[92m"
rst = "\033[0m"

# MEMORY.md line count — search across all project dirs (cross-platform, any username)
memory_str = ""
try:
    import glob
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = glob.glob(os.path.join(base_dir, "projects", "*", "memory", "MEMORY.md"))
    if candidates:
        with open(candidates[0], "r", encoding="utf-8") as f:
            lines = sum(1 for _ in f)
        memory_str = f" 🧠 {lines}/200"
except Exception:
    pass

pct_str = f"{used_pct:.0f}%"
print(f"{col}Pro {bar} {pct_str}{reset_str}{usage_reset_str}{rst}{memory_str}", end="")
