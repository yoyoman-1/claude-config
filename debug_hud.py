#!/usr/bin/env python3
"""Diagnose hook execution: write to file, stdout, stderr, and terminal title."""
import io, json, os, sys
from datetime import datetime
from pathlib import Path

LOG = str(Path.home() / ".claude" / "hook_debug.txt")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

now_str = datetime.now().strftime("%H:%M:%S")

# 1. Write to file — proves hook is running regardless of display
with open(LOG, "a", encoding="utf-8") as f:
    f.write(f"[{now_str}] Stop hook fired\n")

# 2. Get terminal size via stdin (fd0 = real TTY)
try:
    sz   = os.get_terminal_size(0)
    cols, rows = sz.columns, sz.lines
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"[{now_str}] terminal: {cols}x{rows}\n")
except Exception as e:
    cols, rows = 120, 30
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"[{now_str}] terminal size error: {e}\n")

# 3. stdout — does Claude Code display hook stdout at all?
print(f"\033[92m★ HOOK stdout {now_str} ★\033[0m")
sys.stdout.flush()

# 4. stderr
print(f"★ HOOK stderr {now_str} ★", file=sys.stderr)
sys.stderr.flush()

# 5. Terminal title via stdout escape sequence
sys.stdout.write(f"\033]0;Claude Pro HUD | {now_str}\007")
sys.stdout.flush()

# 6. ANSI cursor-position via stdout (write to bottom-right corner)
col = cols - 20
row = rows - 1
sys.stdout.write(f"\0337\033[{row};{col}H\033[44;97m★ CORNER {now_str} ★\033[0m\0338")
sys.stdout.flush()
