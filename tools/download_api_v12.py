# -*- coding: utf-8 -*-
"""下载 8848-009 的迷你世界API大全 v1.2.7z 到 docs/api_extra/"""
import urllib.request, urllib.parse, json, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "docs", "api_extra", "迷你世界API大全v1.2.7z")

def get_url():
    req = urllib.request.Request(
        "https://api.github.com/repos/8848-009/Mini-World-AI-Assisted-Development-Documentation/contents/",
        headers={"User-Agent": "mini-block-lua", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        items = json.loads(r.read().decode("utf-8"))
    for i in items:
        if "v1.2" in i["name"] and i["type"] == "file":
            return i["download_url"]
    raise SystemExit("未找到 v1.2")

def main():
    raw = get_url()
    # 百分号编码 URL 中的非 ASCII
    url = urllib.parse.quote(raw, safe=":/?&=#%")
    print("URL:", url)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    # 重试下载（网络间歇性抖动）
    import time
    data = None
    for attempt in range(1, 8):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
            break
        except Exception as e:
            print("  第%d次失败: %s" % (attempt, repr(e)[:100]))
            time.sleep(8)
    if data is None:
        raise SystemExit("下载失败")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "wb").write(data)
    print("SAVED", OUT, round(len(data) / 1024 / 1024, 2), "MB")

if __name__ == "__main__":
    main()
