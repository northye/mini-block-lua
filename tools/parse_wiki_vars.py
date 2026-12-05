# -*- coding: utf-8 -*-
"""
解析官方 Wiki（3.0_api_1.54.txt）中的变量数据管理接口：
  Data（普通变量）、Data.Array（数组）、Data.Table（二维表）、Data.Map（KV表）
输出 docs/api_vars.json

格式（官方 Wiki）：
  普通变量数据管理接口 Data
  具体函数名及描述如下:
  序号\t函数名\t函数描述
  1\tSetValue(...)\t设置变量值
  ...
  SetValue                       <- 函数定义开始
  参数及类型：
  varId:string变量ID
  playerId:number玩家ID(全局变量传nil)
  value:any设置的值
  返回值及类型：
  bool:boolean是否设置成功
  该方法的其他说明：# ...
  具体使用案例如下：
  lua
  ...
"""
import io, os, re, json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "docs", "api_extra", "v1.2", "api30", "迷你世界3.0_api_1.54.txt")
OUT = os.path.join(BASE, "docs", "api_vars.json")

# 模块标题（正文出现，形如: 普通变量数据管理接口 Data / 数组变量数据管理接口 Array）
MODULE_RE = re.compile(r"^(\S+变量数据管理接口)\s+(Data(?:\.[A-Za-z]+)?|Array|Table|Map)\s*$")
# 模块名映射: Array -> Data.Array, Table -> Data.Table, Map -> Data.Map
MODULE_ALIAS = {"Array": "Data.Array", "Table": "Data.Table", "Map": "Data.Map"}
# 序号行: 1\tSetValue(...)\t描述
FN_RE = re.compile(r"^\d+\t([A-Za-z_]\w*)\(\.\.\.\)\t(.+)$")
# 参数/返回行: name:type描述（type 与描述紧贴）
PR_RE = re.compile(r"^([A-Za-z_]\w*):(.+)$")
# Lua 类型关键词（用于拆分紧贴的 type 和 desc）
TYPE_KEYS = ("userdata", "boolean", "number", "string", "table", "function", "any", "object", "integer", "array", "nil")


def parse():
    if not os.path.exists(SRC):
        raise SystemExit("找不到 " + SRC)
    lines = io.open(SRC, encoding="utf-8", errors="replace").read().split("\n")

    modules = {}
    order = []
    cur_mod = None       # 当前模块名（Data / Data.Array / ...）
    cur_fn = None        # 当前函数 dict
    cur_param = False
    cur_ret = False
    in_section = False   # 在「序号表之后、函数定义区」

    for i, ln in enumerate(lines):
        s = ln.rstrip("\n")
        st = s.strip()

        # 模块标题（正文；跳过导航的重复标题——导航行后无序号表）
        m = MODULE_RE.match(st)
        if m:
            modname = m.group(2)
            modname = MODULE_ALIAS.get(modname, modname)
            # 检查下一行是否是「具体函数名及描述如下:」来确定正文标题
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if "具体函数名及描述如下" in nxt:
                if modname not in modules:
                    order.append(modname)
                    modules[modname] = {"name": modname, "zh": m.group(1), "functions": {}}
                cur_mod = modname
                cur_fn = None
                cur_param = cur_ret = False
                in_section = True
            continue

        if cur_mod is None or not in_section:
            continue

        # 遇到非变量模块的新页面标题（导航标题后的正文标题），结束变量区
        # 导航标题形如: 全局函数 / 枚举库 / 状态模块管理接口 Buff 等，后接正文标题
        if st in ("全局函数", "内置枚举库", "枚举库") or st.endswith(("接口 Buff", "接口 Chat", "接口 Block")):
            in_section = False
            cur_fn = None
            cur_param = cur_ret = False
            continue

        # 序号表行：函数名 + 描述
        m = FN_RE.match(st)
        if m:
            fname, fdesc = m.group(1), m.group(2).strip()
            if fname not in modules[cur_mod]["functions"]:
                modules[cur_mod]["functions"][fname] = {
                    "name": fname, "desc": fdesc, "params": [], "returns": [], "example": "",
                    "note": "", "zh": fdesc}
            continue

        # 函数定义开始：独立函数名行（在序号表之后，紧接着是「参数及类型：」）
        if not st.startswith(("参数及类型", "返回值及类型", "该方法", "该方法的其他", "具体使用案例如下", "lua", "Last updated")):
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if st and st.startswith("参数及类型") is False and "参数及类型：" in nxt and re.match(r"^[A-Za-z_]\w*$", st):
                fname = st
                if fname in modules[cur_mod]["functions"]:
                    cur_fn = modules[cur_mod]["functions"][fname]
                else:
                    cur_fn = {"name": fname, "desc": "", "params": [], "returns": [], "example": "", "note": "", "zh": fname}
                    modules[cur_mod]["functions"][fname] = cur_fn
                cur_param = cur_ret = False
                continue

        if cur_fn is None:
            continue

        # 参数头
        if st == "参数及类型：":
            cur_param = True; cur_ret = False; continue
        # 返回头
        if st == "返回值及类型：":
            cur_param = False; cur_ret = True; continue
        # 说明（两种前缀）
        if st.startswith("该方法的其他说明：") or st.startswith("该方法的主要作用："):
            cur_fn["note"] = st.split("：", 1)[-1].strip()
            cur_param = cur_ret = False
            continue
        # 用法
        if st.startswith("具体使用案例如下："):
            cur_param = cur_ret = False
            continue
        # 参数/返回条目
        m = PR_RE.match(st)
        if m and (cur_param or cur_ret):
            name, rest = m.group(1), m.group(2).strip()
            # 拆分类型和描述（type 是已知 Lua 类型关键词，可能紧贴描述）
            ptype, pdesc = rest, ""
            for tk in TYPE_KEYS:
                if rest == tk or rest.startswith(tk):
                    # type 后紧跟描述（如 "string变量ID"）或空格分隔
                    tail = rest[len(tk):]
                    ptype = tk
                    pdesc = tail.lstrip()
                    break
            item = {"name": name, "type": ptype, "desc": pdesc}
            if cur_param:
                cur_fn["params"].append(item)
            else:
                cur_fn["returns"].append(item)
            continue

    return {"source": SRC, "modules": modules, "order": order}


def main():
    data = parse()
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("WROTE", OUT)
    for name in data["order"]:
        m = data["modules"][name]
        print("  %-14s %-20s %d函数" % (name, m["zh"], len(m["functions"])))
    # 抽样
    for mn in data["order"]:
        m = data["modules"][mn]
        fn = next(iter(m["functions"].values()))
        print("  SAMPLE %s:%s -> %s" % (mn, fn["name"], json.dumps(fn, ensure_ascii=False)[:180]))


if __name__ == "__main__":
    main()
