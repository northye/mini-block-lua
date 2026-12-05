# -*- coding: utf-8 -*-
"""
解析 接口库（接口权限情况）.lua (DevApiCfg) 提取每个接口的权限标注。
输出 docs/api_v2_perm.json: {funcname: {desc, mark}}
mark: ☠️[ban] 禁用 / 🔴 受限 / 🟡 权限不足 / 🟢✅ 全员可用
"""
import io, os, re, json
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "docs", "api_extra", "v1.2", "接口库（接口权限情况）.lua")
OUT = os.path.join(BASE, "docs", "api_v2_perm.json")

# 函数条目：  "FuncName",  -- desc mark   (缩进不定)
fn_re = re.compile(r'^\s*"([A-Za-z_]\w*)",\s*--\s*(.*)$')
# 标注（按严重程度排序）
MARK_LEVELS = [("☠️", 3), ("🔴", 2), ("🟡", 1), ("✅", 0), ("🟢", 0)]

def extract_mark(comment):
    for sym, lvl in MARK_LEVELS:
        if sym in comment:
            return sym, lvl
    return "✅", 0

def parse():
    lines = io.open(SRC, encoding="utf-8", errors="replace").read().split("\n")
    perms = {}
    for ln in lines:
        s = ln.rstrip("\n")
        m = fn_re.match(s)
        if not m:
            continue
        fname, rest = m.group(1), m.group(2).strip()
        mark, lvl = extract_mark(rest)
        # 去掉标注符号与备注
        desc = re.sub(r"[☠️🔴🟡🟢✅]", "", rest)
        desc = re.sub(r"\[[^\]]*\]|\([^)]*\)", "", desc).strip()
        # 取更严格的标注
        old = perms.get(fname)
        if old is None or lvl > old["_lvl"]:
            perms[fname] = {"desc": desc, "mark": mark, "_lvl": lvl}
    return perms

def main():
    perms = parse()
    # 去掉内部 _lvl
    for v in perms.values():
        v.pop("_lvl", None)
    json.dump(perms, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("WROTE", OUT, "perm entries:", len(perms))
    print("mark distribution:", dict(Counter(p["mark"] for p in perms.values())))
    for k in ["DoPackBluePrint", "PrintDevLog", "GetObjType", "GetId", "SetValueAndBlock"]:
        if k in perms:
            print(" ", k, "->", json.dumps(perms[k], ensure_ascii=False))

if __name__ == "__main__":
    main()
