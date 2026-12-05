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
VARS = os.path.join(BASE, "docs", "api_vars.json")
OLD = os.path.join(BASE, "docs", "api_data.json")   # 事件来源（旧规范文件，将被覆盖）
OUT = os.path.join(BASE, "docs", "api_data.json")   # 输出到规范文件

def main():
    v2 = json.load(open(V2, encoding="utf-8"))
    perm = json.load(open(PERM, encoding="utf-8"))
    enums_v2 = json.load(open(ENUMS, encoding="utf-8"))
    vars_api = json.load(open(VARS, encoding="utf-8"))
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

    # 变量 API：从官方 Wiki 解析的 Data / Data.Array / Data.Table / Data.Map
    # 作为独立「变量」模块（含子分类），varId 参数标记为变量选择
    var_funcs = []
    var_subcats = []   # [{name, type}] 子分类元数据
    for vname in vars_api["order"]:
        vm = vars_api["modules"][vname]
        # 子分类 key：Data / Data.Array / Data.Table / Data.Map
        subkey = vname
        var_subcats.append({"name": subkey, "zh": vm["zh"]})
        for f in vm["functions"].values():
            params = []
            for p in f.get("params", []):
                pp = {"name": p["name"], "type": p.get("type", ""), "desc": p.get("desc", "")}
                # 变量 ID 参数标记（varId / varId1 / varId2）
                if p["name"].lower().startswith("varid"):
                    pp["varRef"] = True
                # playerId 参数标记（全局变量传 nil / 玩家传 GetHostUin）
                if p["name"].lower().startswith("playerid"):
                    pp["playerRef"] = True
                params.append(pp)
            var_funcs.append({
                "name": f["name"],
                "module": "Variable",            # 生成时用 Data / Data.Array / ...
                "luaModule": vname,              # 实际 Lua 模块名（Data / Data.Array）
                "moduleZh": "变量",
                "type": "变量",
                "reach": "服务",
                "tag": "W",
                "zh": f.get("zh") or f["name"],
                "desc": f.get("desc", ""),
                "params": params,
                "returns": f.get("returns", []),
                "example": f.get("example", ""),
                "perm": "✅",
                "isVar": True,
                "varSub": subkey,
            })

    out = {
        "source": "8848-009 AI辅助开发文档 v1.2 + 官方Wiki + 官方变量API",
        "modules": modules,
        "moduleOrder": order,
        "moduleCount": len(modules),
        "functionCount": sum(len(m["functions"]) for m in modules.values()),
        "events": old["events"],
        "enums": enums,
        "varApi": {"functions": var_funcs, "subcats": var_subcats},
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("WROTE", OUT)
    print("modules:", out["moduleCount"], "functions:", out["functionCount"])
    print("events:", len(out["events"]["events"]),
          "eventCategories:", len(out["events"].get("categories", {})),
          "enums:", len(enums), "enumConsts:", sum(len(v) for v in enums.values()))
    print("varApi functions:", len(var_funcs), "subcats:", len(var_subcats))
    cnt = Counter()
    for m in modules.values():
        for f in m["functions"]:
            cnt[f["perm"]] += 1
    print("perm:", dict(cnt))

if __name__ == "__main__":
    main()
