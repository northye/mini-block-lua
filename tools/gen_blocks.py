# -*- coding: utf-8 -*-
"""
Generate Blockly block definitions, toolbox JSON from the parsed Mini World
API data (docs/api_data.json). Output: app/custom.js

v2: 中文标签 + 二级分类（事件/函数库 为父级，模块/事件类别为子级）
"""
import json, os, re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api_zh import (
    MODULE_ZH, translate_name, event_zh, param_zh, event_param_zh, module_zh,
)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "docs", "api_data.json")
OUT = os.path.join(BASE, "app", "custom.js")

# 模块 key -> Lua 类名（用于生成代码）
MODULE_CLASS = {
    "gameobject": "GameObject", "actor": "Actor", "player": "Player",
    "monster": "Monster", "block": "Block", "backpack": "Backpack",
    "customui": "CustomUI", "graphics": "Graphics", "area": "Area",
    "worldcontainer": "WorldContainer", "mod": "Mod", "timer": "Timer",
    "buff": "Buff", "chat": "Chat", "data": "Data", "array": "Array",
    "table": "Table", "map": "Map", "world": "World", "item": "Item",
    "timeline": "Timeline", "displayboard": "DisplayBoard",
}
# 跳过解析异常的伪模块（无描述、中文名，无法生成有效 Lua）
SKIP_MODULES = {"componentevent"}


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


def slug(s):
    return re.sub(r"[^A-Za-z0-9_]", "_", s)


def main():
    data = json.load(open(DATA, encoding="utf-8"))
    modules = data["modules"]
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
    for mod_key, mod in modules.items():
        if mod_key in SKIP_MODULES:
            continue
        cls = MODULE_CLASS.get(mod_key, mod_key.capitalize())
        mzh = module_zh(mod_key, cls)
        for fn in mod["functions"]:
            name = fn["name"]
            params = fn["params"]
            returns = fn["returns"]
            # 中文标签：模块·函数
            fzh = translate_name(name)
            zh = mzh + "·" + fzh
            # 参数中文标签
            params_zh = [{"name": p["name"], "type": p.get("type", ""),
                          "desc": p.get("desc", ""), "zh": param_zh(p["name"])}
                         for p in params]
            has_ret = any(r["name"] not in ("", "none", "nil") and
                          r["type"] not in ("", "void", "nil") for r in returns)
            ct = "mini_cmd_%s_%s" % (slug(cls), slug(name))
            blockDefs[ct] = {
                "kind": "cmd", "label": "%s.%s" % (cls, name), "zh": zh,
                "module": cls, "moduleZh": mzh, "func": name, "funcZh": fzh,
                "params": params_zh, "colour": 210, "desc": fn["desc"],
            }
            if has_ret:
                et = "mini_expr_%s_%s" % (slug(cls), slug(name))
                blockDefs[et] = {
                    "kind": "expr", "label": "%s.%s" % (cls, name), "zh": zh,
                    "module": cls, "moduleZh": mzh, "func": name, "funcZh": fzh,
                    "params": params_zh, "returns": returns,
                    "colour": 120, "desc": fn["desc"],
                }

    allEventParams = sorted(allEventParams)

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

    # ---------- 事件参数下拉（中文显示，英文值） ----------
    eventParamOptions = [[event_param_zh(p), p] for p in allEventParams]

    # ---------- 工具箱：二级分类 ----------
    def cat(name, colour, contents):
        return {"kind": "category", "name": name, "colour": colour, "contents": contents}

    def blocks(types):
        return [{"kind": "block", "type": t} for t in types]

    toolbox = []
    # 组件（启动/自定义函数）
    toolbox.append(cat("组件", "160", blocks(["mini_start", "mini_def", "mini_call"])))

    # 事件：父级 + 子级（按事件类别）
    ev_cats = data["events"]["categories"]  # {中文类别: [TriggerEvent.X,...]}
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
    toolbox.append(cat("变量", "330", blocks(["variables_get", "variables_set"])))

    # 函数库：父级 + 子级（按模块）
    func_subs = []
    for mod_key in modules:
        if mod_key in SKIP_MODULES:
            continue
        mod = modules.get(mod_key)
        if not mod or not mod["functions"]:
            continue
        cls = MODULE_CLASS.get(mod_key, mod_key.capitalize())
        mzh = module_zh(mod_key, cls)
        contents = blocks(["mini_cmd_%s_%s" % (slug(cls), slug(f["name"]))
                           for f in mod["functions"]])
        contents += blocks(["mini_expr_%s_%s" % (slug(cls), slug(f["name"]))
                            for f in mod["functions"]
                            if any(r["name"] not in ("", "none", "nil") and
                                   r["type"] not in ("", "void", "nil") for r in f["returns"])])
        func_subs.append(cat(mzh, "210", contents))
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
    out.append("  root.MiniBlockData = { BLOCKS: BLOCKS, TOOLBOX: TOOLBOX, eventParams: eventParams, enumData: enumData, eventsByType: eventsByType };")
    out.append("})(typeof window !== 'undefined' ? window : globalThis);")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", OUT)
    print("blocks:", len(blockDefs), "events:", len(events_by_type), "toolbox cats:", len(toolbox))


if __name__ == "__main__":
    main()
