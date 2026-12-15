import json
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# type = list：列表页，要先找链接再点进去
# type = page：单页，直接抓正文
SOURCES = [
    {"name": "软件学院", "url": "https://rjxy.hfut.edu.cn/ggxw/tzgg.htm", "type": "list"},
    {"name": "教务处", "url": "https://jwc.hfut.edu.cn/tzgg/cxcyl.htm", "type": "list"},
    {"name": "团委", "url": "http://tuanwei.hfut.edu.cn/736/list.htm", "type": "list"},
    {"name": "蓝桥杯官网", "url": "https://dasai.lanqiao.cn/pages/v7/dasai/competition/individual_competition.html", "type": "page"},
    {"name": "计挑赛官网", "url": "https://jsjds.blcu.edu.cn/", "type": "page"},
    {"name": "数模官网", "url": "https://www.mcm.edu.cn", "type": "page"},
]

GOOD = ["竞赛", "大赛", "比赛", "挑战杯", "选拔赛", "建模"]
BAD = ["公示", "结果", "获奖", "名单", "评审", "拟推荐"]

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def fetch(url):
    r = requests.get(url, headers=HEADERS, timeout=15)
    r.encoding = r.apparent_encoding
    return r.text


def get_body(html):
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "nav", "header", "footer", "title"]):
        tag.decompose()
    text = soup.get_text("\n", strip=True)
    lines = []
    for line in text.split("\n"):
        if len(line) > 15:
            lines.append(line)
    return "\n".join(lines)


def get_candidates(html, base_url):
    soup = BeautifulSoup(html, "lxml")
    result = []
    seen = set()

    for a in soup.find_all("a"):
        title = a.get_text(strip=True)
        href = a.get("href")

        if not title or not href:
            continue
        if len(title) < 10:
            continue
        if not any(k in title for k in GOOD):
            continue
        if any(k in title for k in BAD):
            continue

        full = urljoin(base_url, href)
        if full in seen:
            continue
        seen.add(full)
        result.append({"title": title, "url": full})

    return result


def main():
    items = []

    for src in SOURCES:
        print("=" * 50)
        print("抓取:", src["name"], "(", src["type"], ")")

        try:
            html = fetch(src["url"])
        except Exception as e:
            print("  失败:", e)
            continue

        if src["type"] == "page":
            body = get_body(html)[:3000]
            items.append({
                "title": src["name"],
                "url": src["url"],
                "source": src["name"],
                "body": body,
            })
            print("  单页，正文", len(body), "字")
        else:
            cands = get_candidates(html, src["url"])
            print("  候选", len(cands), "条")
            for c in cands:
                c["source"] = src["name"]
                items.append(c)
                print("   -", c["title"][:40])

        time.sleep(1)

    print()
    print("=" * 50)
    print("抓详情页，共", len(items), "条")
    print("=" * 50)

    for item in items:
        if "body" in item:
            continue
        try:
            html = fetch(item["url"])
            item["body"] = get_body(html)[:3000]
            print("  ok", len(item["body"]), "字 |", item["title"][:28])
        except Exception as e:
            item["body"] = ""
            print("  失败:", e)
        time.sleep(1)

    with open("raw_items.json", "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

    print()
    print("已保存 raw_items.json，共", len(items), "条")


if __name__ == "__main__":
    main()
