# -*- coding: utf-8 -*-
"""
合并 v2 接口数据 + 权限标注 + 事件 + 枚举 → docs/api_data.json（规范文件）
供 gen_blocks.py 生成积木。

数据源（全部来自 8848-009 AI 辅助开发文档 v1.2 + 官方Wiki）：
  - docs/api_v2.json        897 接口 / 47 模块（迷你世界API全集.txt）
  - docs/api_v2_perm.json   权限标注（接口库（接口权限情况）.lua）
  - docs/enums_v2.json      184 枚举 / 2534 常量（进阶指南/接口的枚举参考.md）
  - docs/api_data.json      事件（官方 Wiki，同源 3.0_api_1.54.txt）
"""
import json, os
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2 = os.path.join(BASE, "docs", "api_v2.json")
PERM = os.path.join(BASE, "docs", "api_v2_perm.json")
ENUMS = os.path.join(BASE, "docs", "enums_v2.json")
OLD = os.path.join(BASE, "docs", "api_data.json")   # 事件来源（旧规范文件，将被覆盖）
OUT = os.path.join(BASE, "docs", "api_data.json")   # 输出到规范文件

def main():
    v2 = json.load(open(V2, encoding="utf-8"))
    perm = json.load(open(PERM, encoding="utf-8"))
    enums_v2 = json.load(open(ENUMS, encoding="utf-8"))
    old = json.load(open(OLD, encoding="utf-8"))

    modules = {}
    order = []
    for mod_name in v2["order"]:
        m = v2["modules"][mod_name]
        funcs = []
        for fname, f in m["functions"].items():
            p = perm.get(fname, {})
            funcs.append({
                "name": fname,
                "module": mod_name,
                "moduleZh": m["zh"],
                "type": m["type"],
                "reach": f.get("reach", ""),
                "tag": f.get("tag", ""),
                "zh": f.get("zh", "") or fname,
                "desc": f.get("desc", ""),
                "params": f.get("params", []),
                "returns": f.get("returns", []),
                "example": f.get("example", ""),
                "perm": p.get("mark", "✅"),
            })
        modules[mod_name] = {"name": mod_name, "zh": m["zh"], "type": m["type"],
                             "count": m["count"], "functions": funcs}
        order.append(mod_name)

    # 枚举：用新 enums_v2.json（184 枚举 / 2534 常量）替换旧的 101 枚举
    enums = enums_v2

    out = {
        "source": "8848-009 AI辅助开发文档 v1.2 + 官方Wiki",
        "modules": modules,
        "moduleOrder": order,
        "moduleCount": len(modules),
        "functionCount": sum(len(m["functions"]) for m in modules.values()),
        "events": old["events"],
        "enums": enums,
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("WROTE", OUT)
    print("modules:", out["moduleCount"], "functions:", out["functionCount"])
    print("events:", len(out["events"]["events"]),
          "eventCategories:", len(out["events"].get("categories", {})),
          "enums:", len(enums), "enumConsts:", sum(len(v) for v in enums.values()))
    cnt = Counter()
    for m in modules.values():
        for f in m["functions"]:
            cnt[f["perm"]] += 1
    print("perm:", dict(cnt))

if __name__ == "__main__":
    main()
