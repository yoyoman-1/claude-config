# Claude Code 個人設定檔

[![GitHub stars](https://img.shields.io/github/stars/yoyoman-1/claude-config?style=social)](https://github.com/yoyoman-1/claude-config/stargazers)

我的 Claude Code 完整配置，包含狀態列、使用量監控工具與自訂行為指令。

> 如果這個專案對你有幫助，歡迎點右上角的 ⭐ Star 支持！

---

## 一鍵安裝

```bash
git clone https://github.com/yoyoman-1/claude-config.git
cd claude-config
python install.py
```

安裝完成後重新啟動 Claude Code 即可生效。

---

## 功能一覽

| 檔案 | 說明 |
|------|------|
| `install.py` | 一鍵安裝腳本，自動複製檔案並更新設定 |
| `CLAUDE.md` | 自訂 Claude 行為的核心指令（需求分析、逐步開發等規則） |
| `settings.template.json` | 安全版設定檔範本 |
| `statusline.py` | 底部狀態列：使用量進度條 + 速率限制倒數 + Usage Reset 時間 + 記憶用量 |
| `usage_tracker.py` | Stop hook：每次對話結束自動記錄時間戳記 |
| `usage_monitor.py` | Windows Terminal 側邊欄即時監控（每 5 秒刷新） |
| `usage_overlay.py` | 右下角常駐 GUI 浮窗（可拖動、右鍵關閉） |
| `show_usage.py` | 一次性顯示完整使用量報告 |
| `debug_hud.py` | 診斷 hook 是否正常執行的工具 |

---

## 狀態列預覽

```
Pro ● ● ● ● ● ● ○ ○ ○ ○  56%  22m  ↻ 3h06m  🧠 9/200
         ^進度條^      ^速率^ ^Usage Reset^ ^記憶用量^
```

- 進度條：10 格，每格 10% 用量
- 顏色：綠（<65%）→ 黃（65-85%）→ 紅（>85%）
- `22m`：本地速率限制視窗倒數
- `↻ 3h06m`：伺服器 Usage Reset 倒數
- `🧠 9/200`：MEMORY.md 目前行數 / 上限，方便掌握記憶用量

---

## 使用方式

### 側邊欄監控（手動啟動）

在 Windows Terminal 輸入：

```
! wt sp -V -s 0.25 python ~/.claude/usage_monitor.py
```

### GUI 浮窗（手動啟動）

```
! pythonw ~/.claude/usage_overlay.py
```

### 查看詳細使用量

```
! python ~/.claude/show_usage.py
```

---

## 系統需求

- Windows 10 / 11
- Python 3.8+
- Claude Code
- Windows Terminal（`usage_monitor.py` 需要）
- tkinter（`usage_overlay.py` 需要，Python 內建）

---

## 注意事項

- `usage_log.json` 為本地執行記錄，不在版本控制內
- `.credentials.json` 含有 API 金鑰，絕對不要上傳
- 使用量計算為本地估算，與 Anthropic 伺服器數值可能有差異
