#!/usr/bin/env python3
"""
每日備份脚本 - 每日 23:30 自動執行
產生 Jarvis 工作紀錄備份並上傳至 Google Drive「每日備份」資料夾
"""
import json
import os
import sys
from datetime import datetime, timezone, timedelta

HOME = os.path.expanduser("~")
BACKUP_DIR = f"{HOME}/.hermes/backup"
SCRIPT_DIR = f"{HOME}/.hermes/scripts"
SESSION_DIR = f"{HOME}/.hermes/sessions"
GDRIVE_FOLDER_ID = "1wbUZCUsN-UtznebWy1Jz0N1VbVC_R--n"  # 每日備份 資料夾

TZ = timezone(timedelta(hours=8))  # GMT+8
today = datetime.now(TZ)
date_str = today.strftime("%Y%m%d")
weekday_names = ["一", "二", "三", "四", "五", "六", "日"]
weekday = weekday_names[today.weekday()]
timestamp = today.strftime("%Y-%m-%d %H:%M")

# ─────────────────────────────────────────────
# 讀取各項資料
# ─────────────────────────────────────────────

def read_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return None

def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

# SOUL.md（系統合併後的 memory）
soul_content = read_file(f"{HOME}/.hermes/SOUL.md")

# 讀取所有 session 檔（取最近 7 天）
sessions = []
if os.path.exists(SESSION_DIR):
    for fname in sorted(os.listdir(SESSION_DIR)):
        if not fname.endswith(".json"):
            continue
        # 跳脫 sessions.json（索引檔）
        try:
            data = load_json(f"{SESSION_DIR}/{fname}")
            if not data:
                continue
            # 取出 updated_at 或 started_at
            updated = data.get("updated_at", 0)
            session_date = datetime.fromtimestamp(updated, tz=TZ) if updated else None
            sessions.append({
                "filename": fname,
                "data": data,
                "date": session_date,
            })
        except Exception:
            continue

# 只留近 7 天
cutoff = today.timestamp() - 7 * 86400
recent_sessions = [s for s in sessions if s["date"] and s["date"].timestamp() > cutoff]
recent_sessions.sort(key=lambda s: s["date"].timestamp(), reverse=True)

# ─────────────────────────────────────────────
# 整理對話摘要（每個 session 取標題 + 摘要）
# ─────────────────────────────────────────────

def truncate(s, max_len=200):
    s = s.strip()
    if len(s) <= max_len:
        return s
    return s[:max_len] + "..."

session_summaries = []
for s in recent_sessions[:10]:  # 最多 10 筆
    d = s["data"]
    title = d.get("title", "（無標題）")
    messages = d.get("messages", [])
    # 取前三筆 user 訊息當預覽
    previews = []
    for m in messages:
        if m.get("role") == "user":
            content = m.get("content", "")
            if isinstance(content, list):
                content = " ".join(c.get("text","") for c in content if c.get("type")=="text")
            if content:
                previews.append(truncate(content, 80))
            if len(previews) >= 3:
                break
    session_summaries.append({
        "filename": s["filename"],
        "title": title,
        "date": s["date"].strftime("%Y-%m-%d %H:%M") if s["date"] else "未知",
        "message_count": len(messages),
        "previews": previews,
    })

# ─────────────────────────────────────────────
# 讀取上次備份（如有）比對差異
# ─────────────────────────────────────────────

def get_latest_backup():
    """取得最近一次本地備份檔案"""
    if not os.path.exists(BACKUP_DIR):
        return None
    pattern = "Jarvis工作紀錄備份_YYYYMMDD.md"
    candidates = [f for f in os.listdir(BACKUP_DIR) if f.startswith("Jarvis工作紀錄備份_") and f.endswith(".md")]
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0]

last_backup = get_latest_backup()

# ─────────────────────────────────────────────
# 產生 Markdown 備份檔
# ─────────────────────────────────────────────

lines = []
lines.append(f"# Jarvis 工作紀錄備份")
lines.append(f"> 自動備份時間：{timestamp}（GMT+8）")
lines.append(f"> 備份編號：{date_str}（星期{weekday}）")
lines.append(f"> 最近一次本地備份：{last_backup or '（無）'}")
lines.append("")
lines.append("---")
lines.append("")
lines.append("## 一、系統合併記憶（SOUL.md）")
lines.append("")
if soul_content:
    # 過濾多餘空行
    soul_clean = "\n".join(line for line in soul_content.splitlines() if line.strip())
    lines.append(soul_clean)
else:
    lines.append("（讀取失敗）")
lines.append("")
lines.append("---")
lines.append("")
lines.append(f"## 二、近 7 天對話紀錄（共 {len(recent_sessions)} 筆）")
lines.append("")
lines.append(f"擷取最近 10 筆 session 的標題與前三則 user 訊息预览：")
lines.append("")

for i, sess in enumerate(session_summaries, 1):
    lines.append(f"### {i}. {sess['title']}")
    lines.append(f"- 檔案：{sess['filename']}")
    lines.append(f"- 時間：{sess['date']}｜訊息數：{sess['message_count']} 則")
    for j, p in enumerate(sess["previews"], 1):
        lines.append(f"  {j}. {p}")
    lines.append("")

lines.append("---")
lines.append("")
lines.append("## 三、系統現況")
lines.append("")
lines.append(f"- 備份產生時間：{timestamp}")
lines.append(f"- 累計 session 檔案數：{len(sessions)}")
lines.append(f"- 近 7 天 session 數：{len(recent_sessions)}")
lines.append(f"- 本地備份資料夾：{BACKUP_DIR}")
lines.append(f"- Google Drive 目的地：每日備份（{GDRIVE_FOLDER_ID}）")
lines.append("")
lines.append("---")
lines.append("")
lines.append(f"*本檔案由 Hermes Agent 自動產生｜{timestamp}*")

content = "\n".join(lines)

# ─────────────────────────────────────────────
# 寫入本地檔案
# ─────────────────────────────────────────────

os.makedirs(BACKUP_DIR, exist_ok=True)
filename = f"Jarvis工作紀錄備份_{date_str}.md"
local_path = f"{BACKUP_DIR}/{filename}"
with open(local_path, "w", encoding="utf-8") as f:
    f.write(content)
print(f"[備份] 本地已存：{local_path}")

# ─────────────────────────────────────────────
# 上傳至 Google Drive 每日備份資料夾（不重複上傳）
# ─────────────────────────────────────────────

import subprocess

# 先檢查當天是否已上傳
check_cmd = [
    "gog", "drive", "ls",
    "--plain"
]
result = subprocess.run(check_cmd, capture_output=True, text=True, timeout=15)
already_uploaded = filename in result.stdout

if already_uploaded:
    print(f"[備份] 今日（{date_str}）已上傳過，略過 Google Drive 上傳")
else:
    # 上傳（gog drive upload <localPath> --parent <folderId>）
    upload_cmd = [
        "gog", "drive", "upload",
        local_path,
        "--parent", GDRIVE_FOLDER_ID,
        "--plain"
    ]
    up_result = subprocess.run(upload_cmd, capture_output=True, text=True, timeout=30)
    if up_result.returncode == 0:
        print(f"[備份] 已上傳至 Google Drive 每日備份資料夾")
    else:
        print(f"[錯誤] 上傳失敗：{up_result.stderr[:200]}")

print("[備份] 完成！")