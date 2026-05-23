#!/usr/bin/env python3
"""Detailed Claude Pro usage display. Run: python show_usage.py"""
import io
import json
import os
import re
import sys
from datetime import datetime, timedelta

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
LOG_FILE     = os.path.join(SCRIPT_DIR, "usage_log.json")
WINDOW_HOURS = 5
MAX_MESSAGES = 45

try:
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        msgs = json.load(f).get("messages", [])
except (FileNotFoundError, json.JSONDecodeError):
    msgs = []

now    = datetime.now()
cutoff = now - timedelta(hours=WINDOW_HOURS)
recent = []
for ts in msgs:
    try:
        dt = datetime.fromisoformat(ts)
        if dt > cutoff:
            recent.append(dt)
    except ValueError:
        pass

used      = len(recent)
remaining = max(0, MAX_MESSAGES - used)
pct       = used / MAX_MESSAGES
pct_int   = int(pct * 100)
pct_left  = 100 - pct_int

# ANSI
if pct >= 0.85:   bar_col = "\033[91m"
elif pct >= 0.65: bar_col = "\033[93m"
else:             bar_col = "\033[92m"
bold, dim, rst = "\033[1m", "\033[2m", "\033[0m"

# Times
if recent:
    oldest   = min(recent)
    reset_at = oldest + timedelta(hours=WINDOW_HOURS)
    secs     = max(0, int((reset_at - now).total_seconds()))
    h, rem   = divmod(secs, 3600)
    m        = rem // 60
    reset_str     = f"in {h}h {m:02d}m  (at {reset_at.strftime('%H:%M')})"
    session_start = min(recent).strftime("%H:%M:%S")
    last_msg      = max(recent).strftime("%H:%M:%S")
else:
    reset_str, session_start, last_msg = "N/A", "N/A", "N/A"

# Box (inner = 46 chars)
W     = 52
INNER = 46
_ansi = re.compile(r"\033\[[0-9;]*m")

def row(text=""):
    vlen = len(_ansi.sub("", text))
    pad  = max(0, INNER - vlen)
    return f"║  {text}{' ' * pad}  ║"

sep = f"╠{'═' * (W - 2)}╣"

# Progress bar (30 visual chars)
BAR_W  = 30
filled = int(BAR_W * pct)
bar    = "█" * filled + "░" * (BAR_W - filled)

print()
print(f"╔{'═' * (W - 2)}╗")
print(f"║{'Claude Pro — Plan Usage Limits':^{W - 2}}║")
print(sep)
print(row())

# Percentage as headline
pct_display = f"{bar_col}{bold}{pct_int}%{rst} used  {dim}({pct_left}% remaining){rst}"
print(row(pct_display))
print(row())

# Bar
print(row(f"{bar_col}{bar}{rst}  {bold}{used}/{MAX_MESSAGES}{rst} msgs"))
print(row())
print(sep)
print(row(f"{'Used:':<14}{bold}{used}{rst} of {MAX_MESSAGES} messages"))
print(row(f"{'Remaining:':<14}{bold}{remaining}{rst} messages"))
print(row(f"{'Resets:':<14}{reset_str}"))
print(row())
print(row(f"{'Session start:':<16}{session_start}"))
print(row(f"{'Last message:':<16}{last_msg}"))
print(row(f"{'Window:':<16}rolling {WINDOW_HOURS}-hour"))
print(row())
print(f"╚{'═' * (W - 2)}╝")
print()

if not recent:
    print(f"{dim}  No messages tracked yet — start a Claude Code session to begin.{rst}\n")
