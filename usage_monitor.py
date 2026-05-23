#!/usr/bin/env python3
# Claude Pro usage monitor - for Windows Terminal vertical split pane.
# Launch: ! wt sp -V -s 0.25 python C:/Users/USER/.claude/usage_monitor.py
# Close:  Ctrl+C
import io
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

LOG_FILE     = str(Path.home() / ".claude" / "usage_log.json")
WINDOW_HOURS = 5
MAX_MESSAGES = 45
REFRESH_SECS = 5

# ANSI
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RST    = "\033[0m"
CLEAR  = "\033[2J\033[H"

_ansi = re.compile(r"\033\[[0-9;]*m")


def vlen(s):
    return len(_ansi.sub("", s))


def load_usage():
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

    used = len(recent)
    pct  = used / MAX_MESSAGES

    if recent:
        oldest   = min(recent)
        reset_at = oldest + timedelta(hours=WINDOW_HOURS)
        secs     = max(0, int((reset_at - now).total_seconds()))
        h, rem   = divmod(secs, 3600)
        m        = rem // 60
        reset_str  = f"{h}h {m:02d}m"
        reset_time = reset_at.strftime("%H:%M")
    else:
        reset_str, reset_time = "--", "--"

    return used, pct, reset_str, reset_time


def draw():
    used, pct, reset_str, reset_time = load_usage()
    remaining = max(0, MAX_MESSAGES - used)
    pct_int   = int(pct * 100)

    try:
        cols = os.get_terminal_size().columns
    except Exception:
        cols = 24

    W     = max(20, min(cols, 28))  # panel width (clamp 20-28)
    INNER = W - 2                   # inner content width

    color = RED if pct >= 0.85 else (YELLOW if pct >= 0.65 else GREEN)

    # ── row helpers ───────────────────────────────────────────────────────────
    def hr():
        return f"╠{'═' * INNER}╣"

    def row(text="", align="center"):
        visual = vlen(text)
        pad    = max(0, INNER - visual)
        if align == "center":
            lp = pad // 2
            rp = pad - lp
            return f"║{' ' * lp}{text}{' ' * rp}║"
        else:  # left
            return f"║{text}{' ' * pad}║"

    # ── progress bar ──────────────────────────────────────────────────────────
    BAR_W  = INNER - 2             # 1 space padding each side
    filled = int(BAR_W * pct)
    bar    = f" {color}{'█' * filled}{DIM}{'░' * (BAR_W - filled)}{RST} "

    # ── time ──────────────────────────────────────────────────────────────────
    now_str = datetime.now().strftime("%H:%M:%S")

    # ── build display ─────────────────────────────────────────────────────────
    lines = [
        f"╔{'═' * INNER}╗",
        row(f"{BOLD}Claude Pro{RST}"),
        row(f"{DIM}{now_str}{RST}"),
        hr(),
        row(f"{color}{BOLD}{pct_int}%{RST} used", align="center"),
        row(bar, align="left"),
        hr(),
        row(f"{color}{BOLD}{used} / {MAX_MESSAGES}{RST} msgs"),
        row(f"{DIM}{remaining} remaining{RST}"),
        hr(),
        row(f"{DIM}resets in{RST}"),
        row(f"{color}{BOLD}{reset_str}{RST}"),
        row(f"{DIM}at {reset_time}{RST}"),
        f"╚{'═' * INNER}╝",
        "",
        f"  {DIM}Ctrl+C to close{RST}",
    ]

    sys.stdout.write(CLEAR)
    for line in lines:
        sys.stdout.write(line + "\n")
    sys.stdout.flush()


def main():
    try:
        while True:
            draw()
            time.sleep(REFRESH_SECS)
    except KeyboardInterrupt:
        sys.stdout.write(CLEAR)
        sys.stdout.write("  Monitor closed.\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
