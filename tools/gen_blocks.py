# -*- coding: utf-8 -*-
"""
Generate Blockly block definitions, toolbox JSON from the parsed Mini World
API data (docs/api_data_v2.json, 来自 8848-009 AI 辅助开发文档 v1.2).
Output: app/custom.js

v3: 47 模块 / 897 接口 + 权限标注 + 官方标注 + 中文标签
"""
import json, os, re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api_zh import (
    event_zh, param_zh, event_param_zh,
)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "docs", "api_data.json")   # 规范文件（8848-009 v1.2 + Wiki）
OUT = os.path.join(BASE, "app", "custom.js")

# 权限标注 -> 显示前缀 / 提示
PERM_META = {
    "✅": ("", "全员可用"),
    "🟢": ("", "全员可用"),
    "🟡": ("⚠️", "权限不足（普通地图调用可能失败）"),
    "🔴": ("🚫", "受限接口"),
    "☠️": ("🚫", "禁用接口（脚本调不到）"),
}
# 模块类型 -> 中文
TYPE_ZH = {"服务": "服务", "组件": "组件", "对象": "对象",
           "方块对象": "方块对象", "世界对象": "世界对象"}


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


def slug(s):
    return re.sub(r"[^A-Za-z0-9_]", "_", s)


def main():
    data = json.load(open(DATA, encoding="utf-8"))
    modules = data["modules"]
    order = data["moduleOrder"]
    events = data["events"]["events"]
    enums = data["enums"]

    blockDefs = {}
    events_by_type = {}
    allEventParams = set()

    for ev in events:
        t = "mini_event_" + slug(ev["name"].replace("TriggerEvent.", ""))
        events_by_type[t] = ev
        allEventParams.update([p["name"] for p in ev["params"]])

    # ---------- 模块命令/取值积木 ----------
    for mod_name in order:
        mod = modules[mod_name]
        cls = mod["name"]        # 模块名即 Lua 类名（Player, Block, ...）
        mzh = mod["zh"]          # 中文模块名
        mtype = mod["type"]
        for fn in mod["functions"]:
            name = fn["name"]
            params = fn["params"]
            returns = fn["returns"]
            fzh = fn.get("zh") or name
            zh = mzh + "·" + fzh
            # 参数中文标签
            params_zh = [{"name": p["name"], "type": p.get("type", ""),
                          "desc": p.get("desc", ""), "zh": param_zh(p["name"])}
                         for p in params]
            # 返回是否有值
            has_ret = any(r.get("name") not in ("", "none", "nil") and
                          r.get("type") not in ("", "void", "nil") for r in returns)
            # 权限/官方标注
            perm = fn.get("perm", "✅")
            pfx, pnote = PERM_META.get(perm, ("", ""))
            tag = fn.get("tag", "")
            tag_note = "官方文档" if tag == "W" else ("未收录（来自解析）" if tag == "H" else "")
            # 完整说明
            desc_parts = []
            if fn.get("desc"):
                desc_parts.append(fn["desc"])
            if tag_note:
                desc_parts.append("【" + tag_note + "】")
            if pnote and perm != "✅" and perm != "🟢":
                desc_parts.append(pnote)
            if fn.get("example"):
                desc_parts.append("用法: " + fn["example"])
            desc = "\n".join(desc_parts)

            base = {"module": cls, "moduleZh": mzh, "moduleType": mtype,
                    "func": name, "funcZh": fzh, "params": params_zh,
                    "desc": desc, "perm": perm}
            ct = "mini_cmd_%s_%s" % (slug(cls), slug(name))
            blockDefs[ct] = dict(base, kind="cmd",
                                 label="%s.%s" % (cls, name),
                                 zh=pfx + zh, colour=210)
            if has_ret:
                et = "mini_expr_%s_%s" % (slug(cls), slug(name))
                blockDefs[et] = dict(base, kind="expr",
                                     label="%s.%s" % (cls, name),
                                     zh=pfx + zh, returns=returns, colour=120)

    allEventParams = sorted(allEventParams)

    # ---------- 变量 API 积木（Data / Data.Array / Data.Table / Data.Map） ----------
    # varId 参数标记为变量选择（renderer 里用下拉选已创建变量，自动填 ID）
    varApi = data.get("varApi", {"functions": [], "subcats": []})
    varSubMeta = {}
    for sc in varApi.get("subcats", []):
        varSubMeta[sc["name"]] = sc
    var_block_types = []   # 每个变量函数积木类型，供 renderer 判断
    for fn in varApi.get("functions", []):
        name = fn["name"]
        luaMod = fn.get("luaModule", "Data")   # Data / Data.Array / ...
        fzh = fn.get("zh") or name
        subkey = fn.get("varSub", "Data")
        subzh = varSubMeta.get(subkey, {}).get("zh", subkey)
        zh = "变量·" + subzh + "·" + fzh
        # 参数：varId 特殊标记
        params_zh = []
        for p in fn.get("params", []):
            pp = {"name": p["name"], "type": p.get("type", ""), "desc": p.get("desc", "")}
            if p.get("varRef"):
                pp["varRef"] = True
            if p.get("playerRef"):
                pp["playerRef"] = True
            pp["zh"] = param_zh(p["name"])
            params_zh.append(pp)
        has_ret = any(r.get("name") not in ("", "none", "nil") and
                      r.get("type") not in ("", "void", "nil") for r in fn.get("returns", []))
        desc = fn.get("desc", "")
        if fn.get("example"):
            desc += "\n用法: " + fn["example"]
        base = {"module": "Variable", "luaModule": luaMod, "moduleZh": "变量",
                "moduleType": "变量", "func": name, "funcZh": fzh, "params": params_zh,
                "desc": desc, "perm": "✅", "isVar": True, "varSub": subkey}
        ct = "mini_var_%s_%s" % (slug(luaMod), slug(name))
        blockDefs[ct] = dict(base, kind="cmd",
                             label="%s:%s" % (luaMod, name),
                             zh=zh, colour=210)
        var_block_types.append(ct)
        if has_ret:
            et = "mini_var_expr_%s_%s" % (slug(luaMod), slug(name))
            blockDefs[et] = dict(base, kind="expr",
                                 label="%s:%s" % (luaMod, name),
                                 zh=zh, returns=fn.get("returns", []), colour=120)
            var_block_types.append(et)
    # 新建变量积木（点击弹出变量ID输入）
    blockDefs["mini_var_new"] = {"kind": "hat", "label": "新建变量", "zh": "新建变量",
                                 "params": [], "desc": "新建一个变量（填写变量ID和类型）",
                                 "colour": 330, "isVarNew": True}
    blockDefs["mini_var_id"] = {"kind": "value", "label": "变量ID", "zh": "变量ID",
                                "params": [], "desc": "选择已创建的变量ID", "colour": 330,
                                "isVarId": True}

    # ---------- 事件积木 ----------
    for t, ev in events_by_type.items():
        zh = event_zh(ev["desc"], ev["name"].replace("TriggerEvent.", ""))
        blockDefs[t] = {
            "kind": "event", "label": ev["name"], "zh": zh, "desc": ev["desc"],
            "category": ev.get("category", ""),
            "params": [p["name"] for p in ev["params"]],
        }
    # 特殊积木
    blockDefs["mini_event_param"] = {"kind": "value", "label": "事件参数", "zh": "事件参数", "params": [], "desc": "读取当前事件参数 (event.参数名)", "colour": 290}
    blockDefs["mini_enum"] = {"kind": "value", "label": "枚举", "zh": "枚举", "params": [], "desc": "选择枚举值", "colour": 30}
    blockDefs["mini_self"] = {"kind": "value", "label": "self(组件)", "zh": "当前组件", "params": [], "desc": "当前组件", "colour": 160}
    blockDefs["mini_pos"] = {"kind": "value", "label": "位置{x,y,z}", "zh": "位置坐标",
                             "params": [{"name": "x", "type": "number", "zh": "x"},
                                        {"name": "y", "type": "number", "zh": "y"},
                                        {"name": "z", "type": "number", "zh": "z"}],
                             "desc": "位置坐标表", "colour": 30}
    blockDefs["mini_start"] = {"kind": "event", "label": "OnStart", "zh": "当组件启动时", "desc": "组件启动时执行", "category": "组件", "params": [], "colour": 160}
    blockDefs["mini_def"] = {"kind": "hat", "label": "自定义函数", "zh": "定义函数", "params": [], "desc": "定义一个可调用的函数", "colour": 260}
    blockDefs["mini_call"] = {"kind": "cmd", "label": "调用函数", "zh": "调用函数", "params": [], "desc": "调用一个已定义的函数", "colour": 260}
    blockDefs["mini_local_var"] = {"kind": "hat", "label": "新建变量", "zh": "新建变量", "params": [], "desc": "新建一个局部变量（local a），点击输入变量名", "colour": 330, "isLocalVar": True}

    # ---------- 事件参数下拉（中文显示，英文值） ----------
    eventParamOptions = [[event_param_zh(p), p] for p in allEventParams]

    # ---------- 工具箱：二级分类 ----------
    def cat(name, colour, contents):
        return {"kind": "category", "name": name, "colour": colour, "contents": contents}

    def blocks(types):
        return [{"kind": "block", "type": t} for t in types]

    toolbox = []
    toolbox.append(cat("组件", "160", blocks(["mini_start", "mini_def", "mini_call"])))

    # 事件：父级 + 子级（按事件类别）
    ev_cats = data["events"]["categories"]
    event_subs = []
    for ecat, names in ev_cats.items():
        ts = ["mini_event_" + slug(n.replace("TriggerEvent.", "")) for n in names]
        event_subs.append(cat(ecat, "290", blocks(ts)))
    toolbox.append({"kind": "category", "name": "事件", "colour": "290",
                    "contents": event_subs})

    # 控制/逻辑/数学/文本/变量
    toolbox.append(cat("控制", "210", blocks(["controls_if", "controls_repeat_ext",
                                              "controls_whileUntil", "controls_for"])))
    toolbox.append(cat("逻辑", "210", blocks(["logic_compare", "logic_operation",
                                              "logic_negate", "logic_boolean", "logic_ternary"])))
    toolbox.append(cat("数学", "230", blocks(["math_number", "math_arithmetic",
                                              "math_single", "math_number_property",
                                              "math_round", "math_random_int",
                                              "math_constrain", "math_modulo"])))
    toolbox.append(cat("文本", "160", blocks(["text", "text_join", "text_length",
                                              "text_append", "text_change",
                                              "text_indexOf", "text_substring"])))
    toolbox.append(cat("变量", "330", blocks(["mini_local_var", "variables_get", "variables_set"])))

    # 迷你世界变量 API：父级 + 子级（普通/数组/二维表/KV表）
    var_subs = []
    for sc in varApi.get("subcats", []):
        subkey = sc["name"]
        contents = blocks(["mini_var_%s_%s" % (slug(subkey), slug(f["name"]))
                           for f in varApi.get("functions", [])
                           if f.get("varSub") == subkey])
        contents += blocks(["mini_var_expr_%s_%s" % (slug(subkey), slug(f["name"]))
                            for f in varApi.get("functions", [])
                            if f.get("varSub") == subkey and
                            any(r.get("name") not in ("", "none", "nil") and
                                r.get("type") not in ("", "void", "nil") for r in f.get("returns", []))])
        var_subs.append(cat(sc["zh"], "330", contents))
    toolbox.append({"kind": "category", "name": "迷你变量", "colour": "330",
                    "contents": [cat("新建变量", "330", blocks(["mini_var_new"]))] + var_subs})

    # 函数库：父级 + 子级（按模块）
    func_subs = []
    for mod_name in order:
        mod = modules[mod_name]
        if not mod["functions"]:
            continue
        cls = mod["name"]
        mzh = mod["zh"]
        tzh = TYPE_ZH.get(mod["type"], mod["type"])
        contents = blocks(["mini_cmd_%s_%s" % (slug(cls), slug(f["name"]))
                           for f in mod["functions"]])
        contents += blocks(["mini_expr_%s_%s" % (slug(cls), slug(f["name"]))
                            for f in mod["functions"]
                            if any(r.get("name") not in ("", "none", "nil") and
                                   r.get("type") not in ("", "void", "nil") for r in f["returns"])])
        # 子分类名：中文模块名（类型）
        func_subs.append(cat("%s·%s" % (mzh, tzh), "210", contents))
    toolbox.append({"kind": "category", "name": "函数库", "colour": "210",
                    "contents": func_subs})

    # 取值
    toolbox.append(cat("取值", "120", blocks(["mini_event_param", "mini_enum",
                                              "mini_pos", "mini_self"])))

    # ---------- Emit ----------
    out = []
    out.append("/* AUTO-GENERATED from docs/api_data.json. Do not edit by hand. */")
    out.append("(function (root) {")
    out.append("  'use strict';")
    out.append("  const eventParams = %s;" % js_str(eventParamOptions))
    out.append("  const enumData = %s;" % js_str(enums))
    out.append("  const eventsByType = %s;" % js_str({k: {"type": k, "def": v} for k, v in events_by_type.items()}))
    out.append("  const BLOCKS = %s;" % js_str({t: {"type": t, "def": d} for t, d in blockDefs.items()}))
    out.append("  const TOOLBOX = %s;" % js_str(toolbox))
    out.append("  const varApi = %s;" % js_str(varApi))
    out.append("  const varBlockTypes = %s;" % js_str(var_block_types))
    out.append("  root.MiniBlockData = { BLOCKS: BLOCKS, TOOLBOX: TOOLBOX, eventParams: eventParams, enumData: enumData, eventsByType: eventsByType, varApi: varApi, varBlockTypes: varBlockTypes };")
    out.append("})(typeof window !== 'undefined' ? window : globalThis);")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", OUT)
    print("blocks:", len(blockDefs), "events:", len(events_by_type), "toolbox cats:", len(toolbox))
    print("function blocks:", sum(1 for d in blockDefs.values() if d["kind"] in ("cmd", "expr")))


if __name__ == "__main__":
    main()
