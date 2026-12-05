# -*- coding: utf-8 -*-
"""
解析 迷你世界API全集.txt (来自 8848-009 的 AI 辅助开发文档 v1.2)
生成 docs/api_v2.json：47 模块、897 接口，含中文名/参数/返回/权限标注/可达范围。

数据来源: docs/api_extra/v1.2/迷你世界API全集.txt
"""
import io, os, re, json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "docs", "api_extra", "v1.2", "迷你世界API全集.txt")
OUT = os.path.join(BASE, "docs", "api_v2.json")

# 模块详细标题：  N. Name  —  中文  [类型]  (X 个接口)
hdr_re = re.compile(r"^\s*\d+\.\s+(\w+)\s+—\s+(.+?)\s+\[(\S+)\]\s+\((\d+)\s*个接口\)")
# 接口详细条目：  Module:Func  【W】... [可达: ...]
fn_re = re.compile(r"^\s{2}(\w+):(\w+)\s+【([WH])】.*?\[可达:\s*(.+?)\]")
# 接口总览行：  N  Func  中文名  【W/H】
ov_re = re.compile(r"^\s*\d+\s+(\w+)\s+(.+?)\s*(?:【([WH])】)?\s*$")
# 参数/返回条目：  name:  type  desc
pr_re = re.compile(r"^\s{6}(\w+):\s*(.+)$")
# 说明/头/用法（缩进 4 空格）
desc_re = re.compile(r"^\s{4}说明：(.*)$")
param_hdr_re = re.compile(r"^\s{4}参数：\s*$")
ret_hdr_re = re.compile(r"^\s{4}返回：\s*$")
use_re = re.compile(r"^\s{4}用法：(.+)$")
ret_single_re = re.compile(r"^\s{4}返回：\s*(.+)$")


def parse():
    if not os.path.exists(SRC):
        raise SystemExit("找不到 " + SRC)
    lines = io.open(SRC, encoding="utf-8", errors="replace").read().split("\n")

    modules = {}      # name -> {zh, type, count, functions:{}}
    order = []
    zh_map = {}       # (module, fname) -> zh   （来自接口总览）
    current = None
    in_overview = False

    cur = None
    cur_param = False
    cur_ret = False

    for ln in lines:
        s = ln.rstrip("\n")
        if not s.strip():
            continue
        # 模块详细标题
        m = hdr_re.match(s)
        if m:
            name, zh, mtype, cnt = m.groups()
            if name not in modules:
                order.append(name)
                modules[name] = {"name": name, "zh": zh.strip(), "type": mtype,
                                 "count": int(cnt), "functions": {}}
            current = name
            in_overview = False
            cur = None; cur_param = False; cur_ret = False
            continue
        # 接口总览表头
        if "接口名" in s and "中文名" in s and current:
            in_overview = True
            continue
        # 接口详细条目（需在总览分支之前，避免被总览 continue 跳过）
        m = fn_re.match(s)
        if m:
            mod, fname, tag, reach = m.groups()
            if mod in modules:
                current = mod
                cur = modules[mod]["functions"].get(fname)
                if cur is None:
                    zh = zh_map.get((mod, fname), "")
                    cur = {"name": fname, "module": mod, "tag": tag,
                           "reach": reach.strip(), "desc": "", "zh": zh,
                           "params": [], "returns": [], "example": ""}
                    modules[mod]["functions"][fname] = cur
                cur_param = False; cur_ret = False
            continue
        # 接口总览行（收集中文名 + 标签）
        if in_overview and current and cur is None:
            m = ov_re.match(s)
            if m and not SEP_RE.match(s):
                fname, zh, tag = m.group(1), m.group(2).strip(), m.group(3)
                if fname and fname not in ("序号",):
                    zh_map[(current, fname)] = zh
            continue
        if cur is None or current is None:
            continue
        # 说明
        m = desc_re.match(s)
        if m:
            cur["desc"] = m.group(1).strip(); continue
        # 参数头
        if param_hdr_re.match(s):
            cur_param = True; cur_ret = False; continue
        # 返回头
        if ret_hdr_re.match(s):
            cur_param = False; cur_ret = True; continue
        # 参数/返回条目
        m = pr_re.match(s)
        if m and (cur_param or cur_ret):
            name, rest = m.group(1), m.group(2).strip()
            parts = rest.split(None, 1)
            ptype = parts[0]
            pdesc = parts[1].strip() if len(parts) > 1 else ""
            item = {"name": name, "type": ptype, "desc": pdesc}
            if cur_param:
                cur["params"].append(item)
            else:
                cur["returns"].append(item)
            continue
        # 单行返回：返回：type desc
        if cur_ret and not cur["returns"]:
            m = ret_single_re.match(s)
            if m:
                val = m.group(1).strip()
                parts = val.split(None, 1)
                cur["returns"] = [{"name": "ret", "type": parts[0],
                                   "desc": parts[1].strip() if len(parts) > 1 else ""}]
                continue
        # 用法
        m = use_re.match(s)
        if m:
            cur["example"] = m.group(1).strip(); continue

    total = sum(len(m["functions"]) for m in modules.values())
    return {"source": SRC, "modules": modules, "order": order,
            "moduleCount": len(modules), "functionCount": total}


def main():
    data = parse()
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("WROTE", OUT)
    print("modules:", data["moduleCount"], "functions:", data["functionCount"])
    for name in data["order"][:5]:
        m = data["modules"][name]
        print("  %-14s %-10s %d/%d" % (name, m["zh"], len(m["functions"]), m["count"]))
    p = data["modules"].get("Player")
    if p:
        print("SAMPLE GetAimDir:", json.dumps(p["functions"].get("GetAimDir"), ensure_ascii=False)[:260])
        print("SAMPLE GetBlockAtlasInfo:", json.dumps(p["functions"].get("GetBlockAtlasInfo"), ensure_ascii=False)[:260])


SEP_RE = re.compile(r"^\s*─")


if __name__ == "__main__":
    main()
