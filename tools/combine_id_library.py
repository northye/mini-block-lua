# -*- coding: utf-8 -*-
"""把 docs/id_library/ 下 13 个 ID JSON 合并为 docs/id_library.json"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(BASE, "docs", "id_library")
OUT = os.path.join(BASE, "docs", "id_library.json")

CATS = [
    ("itemid.json", "道具&方块"),
    ("actor.json", "生物"),
    ("buffid.json", "状态"),
    ("buff_customize.json", "自定义状态"),
    ("skin.json", "皮肤"),
    ("enchantid.json", "附魔"),
    ("action.json", "动作"),
    ("effectid.json", "特效"),
    ("horseskills.json", "坐骑技能"),
    ("modelid.json", "模型"),
    ("spellenhancementdef_map.json", "法术强化"),
    ("spellgenerationdef_map.json", "法术生成"),
    ("new.json", "新增道具"),
]

out_cats = []
total = 0
for f, cn in CATS:
    d = json.load(open(os.path.join(LIB, f), encoding="utf-8"))
    total += len(d)
    out_cats.append({"name": cn, "file": f, "count": len(d), "ids": d})

out = {"source": "https://www.sjy1218.com/idqianru", "categories": out_cats}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("WROTE", OUT)
print("categories:", len(out_cats), "total ids:", total)
for c in out_cats:
    print("  %-10s %6d" % (c["name"], c["count"]))
