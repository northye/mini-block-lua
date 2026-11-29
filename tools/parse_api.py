# -*- coding: utf-8 -*-
"""
Parse Mini World UGC 3.0 API wiki pages into a structured JSON.
Extracts module functions (name, params, returns, description) and
trigger events (name, description, params).
"""
import os, re, json, sys
from html.parser import HTMLParser

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
OUT = os.path.join(BASE, "docs", "api_data.json")

def strip_tags(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&quot;", '"').replace("&#39;", "'").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&nbsp;", " ")
    s = s.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "").replace("\ufeff", "")
    return s.strip()

class Node:
    def __init__(self, tag="", attrs=None, parent=None):
        self.tag = tag
        self.attrs = attrs or {}
        self.parent = parent
        self.children = []
        self.text = ""
    def get_text(self):
        out = [self.text]
        for c in self.children:
            out.append(c.get_text())
        return "".join(out)

class TreeParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]
    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), self.stack[-1])
        self.stack[-1].children.append(node)
        self.stack.append(node)
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break
    def handle_data(self, data):
        self.stack[-1].text += data

def find(node, tag, id_=None, recursive=True):
    res = []
    for c in node.children:
        if c.tag == tag and (id_ is None or c.attrs.get("id") == id_):
            res.append(c)
        if recursive:
            res.extend(find(c, tag, id_, recursive))
    return res

def first_text(node):
    return node.get_text().strip() if node else ""

def parse_function(h2):
    """Parse a function block starting at an h2."""
    name = first_text(h2)
    # strip permalink text
    name = re.sub(r"¶|#", "", name).strip()
    name = strip_tags(name).strip()
    # get sibling list items
    fn = {"name": name, "params": [], "returns": [], "desc": "", "example": ""}
    # walk following siblings
    parent = h2.parent
    idx = parent.children.index(h2)
    siblings = parent.children[idx+1:]
    for sib in siblings:
        if sib.tag == "h2":
            break
        if sib.tag == "ul":
            for li in sib.children:
                if li.tag != "li":
                    continue
                txt = first_text(li)
                if txt.startswith("参数及类型"):
                    # nested ul with params
                    for nli in find(li, "li", recursive=True):
                        t = first_text(nli)
                        m = re.match(r"^([\w\.]+):\s*(.*)$", t)
                        if m and "：" not in t[:3]:
                            pname = m.group(1)
                            rest = m.group(2)
                            # type is in <strong><code>
                            code = find(nli, "code", recursive=True)
                            ptype = ""
                            if code:
                                ptype = first_text(code[0])
                            else:
                                ptype = rest.split(" ")[0] if rest else ""
                            pdesc = rest[len(ptype):].strip() if rest else ""
                            pdesc = re.sub(r"^[^\w\u4e00-\u9fff]*", "", pdesc)
                            # remove leading colon/spaces
                            pdesc = pdesc.lstrip(": ")
                            fn["params"].append({"name": pname, "type": ptype, "desc": pdesc})
                elif txt.startswith("返回值及类型"):
                    for nli in find(li, "li", recursive=True):
                        t = first_text(nli)
                        m = re.match(r"^([\w\.]+):\s*(.*)$", t)
                        if m and "：" not in t[:3]:
                            pname = m.group(1)
                            rest = m.group(2)
                            code = find(nli, "code", recursive=True)
                            ptype = first_text(code[0]) if code else (rest.split(" ")[0] if rest else "")
                            pdesc = rest[len(ptype):].strip() if rest else ""
                            pdesc = re.sub(r"^[^\w\u4e00-\u9fff]*", "", pdesc).lstrip(": ")
                            fn["returns"].append({"name": pname, "type": ptype, "desc": pdesc})
                elif txt.startswith("该方法的其他说明"):
                    fn["desc"] = txt.replace("该方法的其他说明：", "").strip()
                elif txt.startswith("该接口的说明"):
                    fn["desc"] = txt.replace("该接口的说明：", "").strip()
                elif txt.startswith("具体使用案例如下"):
                    pass
        elif sib.tag == "div" and "language-" in " ".join(sib.attrs.keys()) or (sib.tag == "div" and any("language-" in k for k in sib.attrs.values())):
            # code block
            code = find(sib, "code", recursive=True)
            if code:
                fn["example"] = code[0].get_text().strip()
    # normalize name: remove "(...)" if present in heading
    fn["name"] = re.sub(r"\(.*\)$", "", fn["name"]).strip()
    return fn

def parse_module(html):
    """Parse a module page -> dict of functions."""
    p = TreeParser()
    p.feed(html)
    root = p.root
    # find h1 for module title
    h1s = find(root, "h1")
    title = first_text(h1s[0]) if h1s else ""
    # find main content container (h2 ids are function names)
    h2s = find(root, "h2")
    funcs = []
    for h2 in h2s:
        # functions have an id and are like Name <a>
        fid = h2.attrs.get("id")
        if not fid:
            continue
        if fid in ("lua_type",):
            continue
        fn = parse_function(h2)
        if fn["name"]:
            funcs.append(fn)
    return {"module": title, "functions": funcs}

def parse_triggerevent(html):
    """Parse trigger event page -> events grouped by category."""
    p = TreeParser()
    p.feed(html)
    root = p.root
    h2s = find(root, "h2")
    result = {"module": "触发器事件管理", "events": [], "categories": {}}
    cur_cat = ""
    # First pass: identify category h2 headings (short text like 游戏/玩家/方块/界面/...)
    cat_set = set()
    for h2 in h2s:
        txt = re.sub(r"¶|#|\u200b", "", first_text(h2)).strip()
        tid = h2.attrs.get("id","")
        if tid and "triggerevent" not in tid and len(txt) < 20 and txt:
            cat_set.add(txt)
    # Build ordered list of h2/h3 in document order
    def collect(node):
        out = []
        for c in node.children:
            if c.tag in ("h2", "h3"):
                out.append((c, c.tag))
            out.extend(collect(c))
        return out
    # Find the main content root: the parent of the first event h3
    h3s = find(root, "h3")
    ev_h3s = [h for h in h3s if "triggerevent" in h.attrs.get("id","")]
    if not ev_h3s:
        return result
    content_root = ev_h3s[0]
    while content_root.parent and content_root.parent.tag != "root":
        content_root = content_root.parent
    seq = collect(content_root)
    # sort by document position (walk already in order)
    for node, kind in seq:
        if kind == "h2":
            txt = re.sub(r"¶|#|\u200b", "", first_text(node)).strip()
            if len(txt) < 20:
                cur_cat = txt
        elif kind == "h3":
            tid = node.attrs.get("id","")
            if "triggerevent" not in tid:
                continue
            evt = {"name": "", "desc": "", "params": [], "category": cur_cat}
            parent = node.parent
            idx = parent.children.index(node)
            for sib in parent.children[idx+1:]:
                if sib.tag in ("h2","h3"):
                    break
                if sib.tag == "ul":
                    for li in sib.children:
                        if li.tag != "li": continue
                        t = first_text(li)
                        if t.startswith("事件名"):
                            m = re.search(r"TriggerEvent\.\w+", t)
                            if m: evt["name"] = m.group(0)
                        elif t.startswith("事件描述"):
                            evt["desc"] = t.replace("事件描述：","").strip()
                        elif t.startswith("事件传参"):
                            for nli in find(li, "li", recursive=True):
                                tt = first_text(nli)
                                if not tt or tt.startswith("事件"): continue
                                evt["params"].append({"name": tt, "desc": ""})
                            # parse nested table(s) inside this li
                            for tbl in find(li, "table", recursive=True):
                                for tr in find(tbl, "tr", recursive=True):
                                    tds = find(tr, "td", recursive=False)
                                    if len(tds) >= 1:
                                        pname = first_text(tds[0])
                                        pdesc = first_text(tds[1]) if len(tds) >= 2 else ""
                                        if pname and pname != "参数名":
                                            evt["params"].append({"name": pname, "desc": pdesc})
                elif sib.tag == "table":
                    # params table: rows of <td>
                    for tr in find(sib, "tr", recursive=True):
                        tds = find(tr, "td", recursive=False)
                        if len(tds) >= 1:
                            pname = first_text(tds[0])
                            pdesc = first_text(tds[1]) if len(tds) >= 2 else ""
                            if pname and pname != "参数名":
                                evt["params"].append({"name": pname, "desc": pdesc})
            if evt["name"]:
                result["events"].append(evt)
                if cur_cat not in result["categories"]:
                    result["categories"][cur_cat] = []
                result["categories"][cur_cat].append(evt["name"])
    return result

def parse_enums(html):
    """Parse global.html enums -> {enumName: [{value, desc}]}."""
    p = TreeParser()
    p.feed(html)
    root = p.root
    enums = {}
    h2s = find(root, "h2")
    for h2 in h2s:
        name = re.sub(r"¶|#|\u200b", "", first_text(h2)).strip()
        if not name or name == "lua_type":
            continue
        parent = h2.parent
        idx = parent.children.index(h2)
        # find first table sibling
        vals = []
        for sib in parent.children[idx+1:]:
            if sib.tag == "h2":
                break
            if sib.tag == "table":
                for tr in find(sib, "tr", recursive=True):
                    tds = find(tr, "td", recursive=False)
                    if len(tds) >= 1:
                        v = first_text(tds[0]).strip()
                        d = first_text(tds[1]).strip() if len(tds) >= 2 else ""
                        if v and v != "名称" and v != "数据名称":
                            vals.append({"value": v, "desc": d})
                break
        if vals:
            enums[name] = vals
    return enums

def main():
    pages = [
        "gameobject","actor","player","monster","block","backpack","customui","graphics",
        "area","worldcontainer","mod","timer","buff","chat","data","array","table","map",
        "world","item","timeline","displayboard",
    ]
    data = {"modules": {}, "events": {}, "enums": {}}
    for pg in pages:
        path = os.path.join(DOCS, pg + ".html")
        if not os.path.exists(path):
            continue
        html = open(path, encoding="utf-8").read()
        try:
            mod = parse_module(html)
            data["modules"][pg] = mod
            print("module", pg, "->", len(mod["functions"]), "funcs")
        except Exception as e:
            print("ERR module", pg, e)
    # triggerevent
    path = os.path.join(DOCS, "triggerevent.html")
    if os.path.exists(path):
        html = open(path, encoding="utf-8").read()
        ev = parse_triggerevent(html)
        data["events"] = ev
        print("events ->", len(ev["events"]))
    # componentevent (component functions)
    path = os.path.join(DOCS, "componentevent.html")
    if os.path.exists(path):
        html = open(path, encoding="utf-8").read()
        try:
            mod = parse_module(html)
            data["modules"]["componentevent"] = mod
            print("module componentevent ->", len(mod["functions"]))
        except Exception as e:
            print("ERR componentevent", e)
    # enums
    path = os.path.join(DOCS, "global.html")
    if os.path.exists(path):
        html = open(path, encoding="utf-8").read()
        try:
            enums = parse_enums(html)
            data["enums"] = enums
            print("enums ->", len(enums))
        except Exception as e:
            print("ERR enums", e)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("saved", OUT)

if __name__ == "__main__":
    main()
