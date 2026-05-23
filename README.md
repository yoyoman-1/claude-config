# Claude Code 個人設定檔

我的 Claude Code 完整配置，包含狀態列、使用量監控工具與自訂行為指令。

---

## 功能一覽

| 檔案 | 說明 |
|------|------|
| `CLAUDE.md` | 自訂 Claude 行為的核心指令（需求分析、逐步開發等規則） |
| `settings.json` | Claude Code 設定（狀態列、Stop hook） |
| `statusline.py` | 底部狀態列：使用量進度條 + 速率限制倒數 + Usage Reset 時間 |
| `usage_tracker.py` | Stop hook：每次對話結束自動記錄時間戳記到 `usage_log.json` |
| `usage_monitor.py` | Windows Terminal 側邊欄即時監控（每 5 秒刷新） |
| `usage_overlay.py` | 右下角常駐 GUI 浮窗（可拖動、右鍵關閉） |
| `show_usage.py` | 一次性顯示完整使用量報告 |
| `debug_hud.py` | 診斷 hook 是否正常執行的工具 |

---

## 狀態列預覽

```
Pro ● ● ● ● ● ● ○ ○ ○ ○  56%  22m  ↻ 3h06m
         ^進度條^      ^速率^ ^Usage Reset^
```

- 進度條：10 格，每格 10% 用量
- 顏色：綠（<65%）→ 黃（65-85%）→ 紅（>85%）
- `22m`：本地速率限制視窗倒數
- `↻ 3h06m`：伺服器 Usage Reset 倒數

---

## 安裝方式

### 1. 下載檔案

把所有檔案放到：

```
C:\Users\你的使用者名稱\.claude\
```

### 2. 修改路徑

檔案中有些路徑寫死為 `C:\Users\USER\`，請搜尋並替換成你的 Windows 使用者名稱：

```
USER → 你的使用者名稱
```

涉及的檔案：`usage_monitor.py`、`debug_hud.py`

### 3. 套用 settings.json

將 `settings.json` 內容合併到你的 `~\.claude\settings.json`，或直接覆蓋。

---

## 使用方式

### 狀態列（自動）

設定完成後，Claude Code 底部會自動顯示狀態列，每次對話刷新。

### 側邊欄監控（手動啟動）

在 Windows Terminal 輸入：

```
! wt sp -V -s 0.25 python C:/Users/你的使用者名稱/.claude/usage_monitor.py
```

### GUI 浮窗（手動啟動）

```
! pythonw C:/Users/你的使用者名稱/.claude/usage_overlay.py
```

### 查看詳細使用量

```
! python C:/Users/你的使用者名稱/.claude/show_usage.py
```

---

## 系統需求

- Windows 10 / 11
- Python 3.8+
- Windows Terminal（`usage_monitor.py` 需要）
- tkinter（`usage_overlay.py` 需要，Python 內建）

---

## 注意事項

- `usage_log.json` 為本地執行記錄，不在版本控制內
- `.credentials.json` 含有 API 金鑰，絕對不要上傳
- 使用量計算為本地估算，與 Anthropic 伺服器數值可能有差異
