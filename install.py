#!/usr/bin/env python3
"""
claude-config 一鍵安裝腳本
用法：python install.py
"""
import json
import shutil
import sys
from pathlib import Path

CLAUDE_DIR  = Path.home() / ".claude"
SCRIPT_DIR  = Path(__file__).parent

SCRIPTS = [
    "statusline.py",
    "usage_tracker.py",
    "usage_monitor.py",
    "usage_overlay.py",
    "show_usage.py",
    "debug_hud.py",
]

SETTINGS_PATCH = {
    "statusLine": {
        "type": "command",
        "command": f"python \"{CLAUDE_DIR / 'statusline.py'}\""
    },
    "hooks": {
        "Stop": [
            {
                "hooks": [
                    {
                        "type": "command",
                        "command": f"python \"{CLAUDE_DIR / 'usage_tracker.py'}\"",
                        "timeout": 10
                    }
                ]
            }
        ]
    }
}


def confirm(msg):
    ans = input(f"{msg} [y/N] ").strip().lower()
    return ans == "y"


def install():
    print("=" * 50)
    print("  claude-config 安裝程式")
    print("=" * 50)
    print(f"\n安裝目標：{CLAUDE_DIR}\n")

    if not CLAUDE_DIR.exists():
        print(f"找不到 {CLAUDE_DIR}，請確認 Claude Code 已安裝。")
        sys.exit(1)

    # 複製腳本
    print("📄 複製腳本檔案...")
    for fname in SCRIPTS:
        src = SCRIPT_DIR / fname
        dst = CLAUDE_DIR / fname
        if not src.exists():
            print(f"  ⚠  找不到 {fname}，略過")
            continue
        if dst.exists() and not confirm(f"  {fname} 已存在，覆蓋？"):
            print(f"  ✗  略過 {fname}")
            continue
        shutil.copy2(src, dst)
        print(f"  ✓  {fname}")

    # 複製 CLAUDE.md
    claude_md_src = SCRIPT_DIR / "CLAUDE.md"
    claude_md_dst = CLAUDE_DIR / "CLAUDE.md"
    if claude_md_src.exists():
        print("\n📄 複製 CLAUDE.md...")
        if not claude_md_dst.exists() or confirm("  CLAUDE.md 已存在，覆蓋？"):
            shutil.copy2(claude_md_src, claude_md_dst)
            print("  ✓  CLAUDE.md")

    # 更新 settings.json
    print("\n⚙️  更新 settings.json...")
    settings_path = CLAUDE_DIR / "settings.json"
    try:
        with open(settings_path, "r", encoding="utf-8") as f:
            settings = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        settings = {}

    settings["statusLine"] = SETTINGS_PATCH["statusLine"]
    settings["hooks"]      = SETTINGS_PATCH["hooks"]

    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
    print("  ✓  settings.json 已更新")

    print("\n" + "=" * 50)
    print("  安裝完成！請重新啟動 Claude Code。")
    print("=" * 50)


if __name__ == "__main__":
    install()
