#!/usr/bin/env python3
"""Claude Pro usage HUD — floating overlay, bottom-right corner.
Run with:  pythonw usage_overlay.py  (no console window)
Close:     click the × button, or right-click anywhere on the widget.
Move:      click-and-drag."""
import json
import os
import tkinter as tk
from datetime import datetime, timedelta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE   = os.path.join(SCRIPT_DIR, "usage_log.json")
WINDOW_HOURS = 5
MAX_MESSAGES = 45

# ── palette ──────────────────────────────────────────────────────────────────
BG      = "#0d1117"
BORDER  = "#30363d"
FG      = "#e6edf3"
DIM     = "#6e7681"
GREEN   = "#3fb950"
YELLOW  = "#d29922"
RED     = "#f85149"
BAR_BG  = "#21262d"
FONT    = "Consolas"


class UsageOverlay:
    W = 230
    H = 92

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Claude Usage")
        self.root.overrideredirect(True)          # no OS title bar
        self.root.wm_attributes("-topmost", True) # always on top
        self.root.attributes("-alpha", 0.92)
        self.root.configure(bg=BORDER)

        # Position: bottom-right, 15 px from edge, 55 px above taskbar
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{self.W}x{self.H}+{sw - self.W - 15}+{sh - self.H - 55}")

        self._drag_ox = self._drag_oy = 0
        self._build_ui()
        self._bind()
        self.refresh()
        self.root.mainloop()

    # ── UI construction ──────────────────────────────────────────────────────
    def _build_ui(self):
        # 1-px border effect via outer BG
        f = tk.Frame(self.root, bg=BG, padx=11, pady=8)
        f.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        self._frame = f

        # Row 1: title + close button
        top = tk.Frame(f, bg=BG)
        top.pack(fill=tk.X)
        tk.Label(top, text="Claude Pro", fg=DIM, bg=BG,
                 font=(FONT, 9)).pack(side=tk.LEFT)
        close_btn = tk.Label(top, text="×", fg=DIM, bg=BG,
                             font=(FONT, 11), cursor="hand2")
        close_btn.pack(side=tk.RIGHT)
        close_btn.bind("<Button-1>", lambda e: self.root.destroy())

        # Row 2: progress bar (canvas)
        self.canvas = tk.Canvas(f, height=8, bg=BG, highlightthickness=0)
        self.canvas.pack(fill=tk.X, pady=(5, 4))

        # Row 3: used/remaining  (colored)
        self.stats_lbl = tk.Label(f, text="", fg=FG, bg=BG,
                                  font=(FONT, 9), anchor="w")
        self.stats_lbl.pack(fill=tk.X)

        # Row 4: reset time  (dim)
        self.reset_lbl = tk.Label(f, text="", fg=DIM, bg=BG,
                                  font=(FONT, 8), anchor="w")
        self.reset_lbl.pack(fill=tk.X)

    # ── data & display ───────────────────────────────────────────────────────
    def refresh(self):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as fh:
                msgs = json.load(fh).get("messages", [])
        except (FileNotFoundError, json.JSONDecodeError):
            msgs = []

        now          = datetime.now()
        window_start = now - timedelta(hours=WINDOW_HOURS)
        recent = []
        for ts in msgs:
            try:
                dt = datetime.fromisoformat(ts)
                if dt > window_start:
                    recent.append(dt)
            except ValueError:
                pass

        used      = len(recent)
        remaining = max(0, MAX_MESSAGES - used)
        pct       = used / MAX_MESSAGES

        color = RED if pct >= 0.85 else (YELLOW if pct >= 0.65 else GREEN)

        # Reset time
        if recent:
            oldest   = min(recent)
            reset_at = oldest + timedelta(hours=WINDOW_HOURS)
            secs     = max(0, int((reset_at - now).total_seconds()))
            h, rem   = divmod(secs, 3600)
            m        = rem // 60
            reset_str = f"resets in {h}h {m:02d}m  (at {reset_at.strftime('%H:%M')})"
        else:
            reset_str = "no usage yet"

        # Update widgets
        self.stats_lbl.config(
            text=f"{used}/{MAX_MESSAGES} msgs  ·  {remaining} remaining",
            fg=color
        )
        self.reset_lbl.config(text=reset_str)
        self._draw_bar(pct, color)

        self.root.after(5000, self.refresh)   # re-check every 5 s

    def _draw_bar(self, pct, color):
        c = self.canvas
        c.delete("all")
        c.update_idletasks()
        w = c.winfo_width() or (self.W - 24)
        h = 8
        # background track
        c.create_rectangle(0, 0, w, h, fill=BAR_BG, outline="")
        # filled segment
        fw = int(w * pct)
        if fw > 0:
            c.create_rectangle(0, 0, fw, h, fill=color, outline="")

    # ── drag to reposition ───────────────────────────────────────────────────
    def _bind(self):
        widgets = [self.root, self._frame, self.canvas,
                   self.stats_lbl, self.reset_lbl]
        for w in widgets:
            w.bind("<Button-1>",   self._drag_start)
            w.bind("<B1-Motion>",  self._drag_move)
        # right-click anywhere to close
        self.root.bind("<Button-3>", lambda e: self.root.destroy())

    def _drag_start(self, e):
        self._drag_ox = e.x_root - self.root.winfo_x()
        self._drag_oy = e.y_root - self.root.winfo_y()

    def _drag_move(self, e):
        self.root.geometry(f"+{e.x_root - self._drag_ox}+{e.y_root - self._drag_oy}")


if __name__ == "__main__":
    UsageOverlay()
