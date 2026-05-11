---
name: drawml-flowchart
description: 在 Word .docx 內以 DrawML 嵌入可編輯向量流程圖，適用於營造業品質計畫書。支援 9 種內建預設流程圖，含金質獎格式（無填色黑色）主題。
triggers:
  - 製作品質計畫書流程圖
  - 製作施工 SOP 流程圖
  - 品質管理附圖
  - 公共工程投標文件
---

# DrawML 流程圖產生器

## 用途
在 Word `.docx` 內以 Office Open XML DrawML 嵌入**可點擊編輯的向量流程圖**，不用截圖或 VBA。適用於營造業**品質計畫書**、施工標準作業程序（SOP）等文件。

## 檔案位置
```
/Users/handsome/我的雲端硬碟/資料交換/drawml_flowchart.py
```

## 依賴
```bash
pip install lxml python-docx
```

## 核心用法

### 1. 單張流程圖（直接寫入）
```python
import sys
sys.path.insert(0, '/Users/handsome/我的雲端硬碟/資料交換')

from drawml_flowchart import (
    add_flowchart_placeholder, finalize_flowcharts,
    preset_material_approval, preset_nc_work, preset_corrective, ...
)
from docx import Document

doc = Document()
doc.add_heading('品質計畫書')

# 在需要的位置加入流程圖
flow = preset_material_approval()
add_flowchart_placeholder(doc, 'flow1', flow)

doc.save('output.docx')
finalize_flowcharts('output.docx')  # 注入 DrawML，取代 placeholder
```

### 2. 三欄式施工作業流程圖
```python
from drawml_flowchart import add_three_col_flow

items = [
    {'flow': '材料進場', 'check': '檢驗出廠證明', 'doc': '材料檢驗紀錄', 'mark': '※'},
    {'flow': '、自主檢查', 'check': '停留點檢驗', 'doc': '', 'mark': '＊'},
    ...
]
add_three_col_flow(doc, '圖號 施工作業流程及檢驗圖', items)
```

## 內建預設流程圖（直接呼叫，無需參數）

| 函式 | 用途 |
|------|------|
| `preset_material_approval()` | 材料/設備選定送審流程圖（9 節點）|
| `preset_work_inspection()` | 施工檢驗流程圖（10 節點）|
| `preset_nc_material()` | 材料自主檢查不合格管制流程圖（8 節點）|
| `preset_nc_work()` | 施工自主檢查不合格管制流程圖（10 節點）|
| `preset_corrective()` | 矯正措施流程圖（8 節點）|
| `preset_incoming_doc()` | 收文傳送及歸檔流程圖（6 節點）|
| `preset_outgoing_doc()` | 發文傳送及歸檔流程圖（6 節點）|
| `preset_equipment_test()` | 設備功能運轉檢測程序流程圖（7 節點）|
| `preset_audit_flow()` | 品質稽核流程圖（8 節點）|

## 主題（配色）

| 主題名 | 說明 |
|--------|------|
| `quality_plan` | **金質獎格式**（無填色 + 黑色框線 + 黑色文字），全文黑/灰，適用公共工程投標 |
| `blue` | 彩色藍/橙/綠，一般簡報用 |
| `mono` | 灰階配色 |

## 注意事項
- `preset_*()` 函式不接受 `title` 參數，直接呼叫即可
- `add_flowchart_placeholder(doc, marker_id, flow_def)` 的 `flow_def` 接受 `preset_*()` 回傳的 dict
- `finalize_flowcharts()` 會自動將 docx 中的 `<<<DRAWML_FLOWCHART:marker_id>>>` 標記替換成 DrawML XML
- 產出的 `.docx` 用 Word 打開，流程圖形狀**可直接拖曳、編輯、改色**