#!/usr/bin/env python3
"""
從 CDP 抓回來的 SCRIPT 內容中解析 PChome 商品資料
PChome 使用 Next.js self.__next_f.push([1, "..."]) 格式，裡面是雙重轉義的 JSON
"""
import re
import json

# 讀取 SCRIPT 內容（從 CDP evaluation 來的）
# 這裡我們直接用上次觀察到的格式

# 從 v5 输出来看，商品資料格式是：
# "name":"ASUS 華碩 V16 V3607VM-0041K210H 獨顯筆電...","price":49900,"salePrice":50900,...,"brandList":["ASUS","華碩"]

# 測試用正規抓出來
test_text = '''
"name":"ASUS 華碩 V16 V3607VM-0041K210H 獨顯筆電 (C5-210H/16G+8G/1TB SSD/RTX 5060/W11/16)特仕","price":49900,"salePrice":50900,"brandList":["ASUS","華碩"]
"name":"GIGABYTE 技嘉 AERO X16 1VH93TWC64AP 16吋AI獨顯筆電太空灰 (Ryzen AI 7 350/GeForce RTX 5060 8G/32G/1TB/W11P)","price":57900,"salePrice":57900,"brandList":["GIGABYTE","技嘉"]
"name":"MSI 微星 Cyborg 15 B2RWFKG-027TW-SP2 黑(Core 7 240H/32G/512G SSD/RTX5060 8G/W11/15.6)特仕筆電","price":54990,"salePrice":49900,"brandList":["MSI","微星"]
'''

# 用正規抓 name, salePrice, brandList
pattern = r'"(origin)?[Pp]roduct[Nn]ame":"([^"]+)".*?"salePrice":(\d+).*?"brandList":\["([^"]+)","([^"]+)"\]'
# 無效，因為 name 和 salePrice/brandList 之間隔很多欄位

# 更好的方式：把整個 "name":"..." 段取出，再分別抓 name, salePrice, brandList
# 先找每個商品的起點：,"id":"DH  結尾:}
product_blocks = re.findall(r'\{"id":"DH[A-Z0-9]+[^}]+\}', test_text)
print("找到", len(product_blocks), "個商品區塊")

for block in product_blocks:
    # 從區塊中抓各欄位
    name_m = re.search(r'"originProductName":"([^"]+)"', block)
    sale_m = re.search(r'"salePrice":(\d+)', block)
    brand_m = re.search(r'"brandList":\["([^"]+)","([^"]+)"\]', block)

    name = name_m.group(1) if name_m else ''
    price = int(sale_m.group(1)) if sale_m else 0
    brand = brand_m.group(1) if brand_m else ''

    print(f"  {name[:50]} | {price} | {brand}")

# 讀取實際 CDP 输出来的完整 script text
import sys

print("\n嘗試從 CDP 输出来解析...")
# 這裡需要把 CDP evaluation 返回的原始輸出寫入檔案再讀取