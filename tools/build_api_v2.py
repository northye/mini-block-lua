# -*- coding: utf-8 -*-
"""
合并 v2 接口数据 + 权限标注 + 事件 + 枚举 → docs/api_data_v2.json
供 gen_blocks.py 生成积木。
"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2 = os.path.join(BASE, "docs", "api_v2.json")
PERM = os.path.join(BASE, "docs", "api_v2_perm.json")
OLD = os.path.join(BASE, "docs", "api_data.json")
OUT = os.path.join(BASE, "docs", "api_data_v2.json")

# 模块 key -> 中文名（用于分类；v2 模块名即 Lua 类名）
# 特殊：一些 v2 模块名与旧数据不同，这里保留 v2 自带 zh。

def main():
    v2 = json.load(open(V2, encoding="utf-8"))
    perm = json.load(open(PERM, encoding="utf-8"))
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

    out = {
        "source": "8848-009 AI辅助开发文档 v1.2 + 官方Wiki",
        "modules": modules,
        "moduleOrder": order,
        "moduleCount": len(modules),
        "functionCount": sum(len(m["functions"]) for m in modules.values()),
        "events": old["events"],
        "enums": old["enums"],
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("WROTE", OUT)
    print("modules:", out["moduleCount"], "functions:", out["functionCount"])
    print("events:", len(out["events"]["events"]), "enums:", len(out["enums"]))
    # 权限分布
    from collections import Counter
    cnt = Counter()
    for m in modules.values():
        for f in m["functions"]:
            cnt[f["perm"]] += 1
    print("perm:", dict(cnt))

if __name__ == "__main__":
    main()
