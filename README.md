# 20260511-jarvismacrecovery

## 用途
Jarvis（Hermes Agent）系統還原備份，2026-05-11 建立。

## 內容結構
```
system/        — AGENTS.md, SOUL.md（人格與系統規則）
config/        — config.yaml, channel_directory.json 等設定
memory/        — MEMORY.md, USER.md（長期記憶與用戶 profile）
skills/        — 所有自訂技能（SKILL.md）
scripts/       — drawml_flowchart.py、自訂腳本
sessions/      — （略，session dump 太大不收錄）
```

## 還原方式
1. 將各檔案還原到 `~/.hermes/` 對應位置
2. Skills 放回 `~/.hermes/skills/`
3. `config.yaml` 覆盖前先比对密钥区段
4. Memory 檔案放回 `~/.hermes/memories/`

## 重要約定
- 會議錄音→NotebookLM→Obsidian 兩階段流程（Skill ① 逐字稿，Skill ② 七欄結構化）
- drawml_flowchart.py：金質獎格式 Word 流程圖產生器
- 技能命名通用化，不綁定特定平台
- 重啟 Gateway：`hermes gateway restart`
