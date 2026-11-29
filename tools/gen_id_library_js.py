# -*- coding: utf-8 -*-
"""从 docs/id_library.json 生成 app/id_library.js（渲染进程可直接 require/加载）"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "docs", "id_library.json")
OUT = os.path.join(BASE, "app", "id_library.js")

data = json.load(open(SRC, encoding="utf-8"))
# 去掉 count，避免冗余；保留 name/ids
cats = [{"name": c["name"], "ids": c["ids"]} for c in data["categories"]]

lines = []
lines.append("/* AUTO-GENERATED from docs/id_library.json. Do not edit by hand. */")
lines.append("(function (root) {")
lines.append("  'use strict';")
lines.append("  root.MiniIDLibrary = " + json.dumps(
    {"source": data["source"], "categories": cats}, ensure_ascii=False) + ";")
lines.append("})(typeof window !== 'undefined' ? window : globalThis);")
open(OUT, "w", encoding="utf-8").write("\n".join(lines))
print("wrote", OUT)
