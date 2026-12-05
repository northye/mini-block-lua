# -*- coding: utf-8 -*-
"""
解析 进阶指南/接口的枚举参考.md -> docs/enums_v2.json
200 枚举 / 2534 常量，含中文说明。值格式: EnumName.ConstName
"""
import io, os, re, json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "docs", "api_extra", "v1.2", "进阶指南", "接口的枚举参考.md")
OUT = os.path.join(BASE, "docs", "enums_v2.json")

# ### EnumName（中文名） {#anchor}
hdr_re = re.compile(r"^###\s+([A-Za-z_]\w*)\s*(?:（(.+?)）)?\s*\{#([^}]+)\}\s*$")
# 常量表行: | `Const` | `value` | 🔵 中文 |
const_re = re.compile(r"^\s*\|\s*`([^`]+)`\s*\|\s*`([^`]+)`\s*\|\s*(.*?)\s*\|\s*$")


def parse():
    if not os.path.exists(SRC):
        raise SystemExit("找不到 " + SRC)
    lines = io.open(SRC, encoding="utf-8", errors="replace").read().split("\n")
    enums = {}
    order = []
    cur = None
    for ln in lines:
        s = ln.rstrip("\n")
        m = hdr_re.match(s)
        if m:
            name, zh, anchor = m.group(1), m.group(2) or "", m.group(3)
            if name not in enums:
                order.append(name)
                enums[name] = {"name": name, "zh": zh.strip(), "anchor": anchor,
                               "constants": []}
            cur = enums[name]
            continue
        if cur is None:
            continue
        m = const_re.match(s)
        if m:
            cname, cval, cdesc = m.group(1), m.group(2), m.group(3)
            # 去中文分级前缀（🟢🔵🟡—）
            desc = re.sub(r"^[🟢🔵🟡]\s*", "", cdesc).strip()
            desc = re.sub(r"^—\s*", "", desc).strip()
            cur["constants"].append({"name": cname, "value": cval, "desc": desc})
    # 清理空枚举
    enums = {k: v for k, v in enums.items() if v["constants"]}
    order = [k for k in order if k in enums]
    return {"source": SRC, "enums": enums, "order": order,
            "enumCount": len(enums),
            "constantCount": sum(len(e["constants"]) for e in enums.values())}


def main():
    data = parse()
    # 输出格式：{枚举名: [{value: "EnumName.Const", desc: 中文}]}
    out = {}
    for name in data["order"]:
        e = data["enums"][name]
        out[name] = [{"value": "%s.%s" % (name, c["name"]), "desc": c["desc"]}
                     for c in e["constants"]]
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("WROTE", OUT)
    print("enums:", len(out), "constants:", sum(len(v) for v in out.values()))
    # 抽样
    for k in list(out.keys())[:6]:
        print(" ", k, "->", len(out[k]), "项:", out[k][0] if out[k] else "")


if __name__ == "__main__":
    main()
