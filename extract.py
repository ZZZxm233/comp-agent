import json
import time

from openai import OpenAI

# 从 key.txt 读 key
API_KEY = open("key.txt", encoding="utf-8").read().strip()

client = OpenAI(api_key=API_KEY, base_url="https://api.deepseek.com")

PROMPT = """从下面这段通知里提取比赛信息，输出一个 JSON。

字段：
name          比赛名称
is_competition 是不是学科竞赛（true / false）
reg_start     报名开始日期，格式 YYYY-MM-DD
reg_end       报名截止日期，格式 YYYY-MM-DD
contest_date  比赛时间
team          组队要求
link          报名或官网链接
info          其他重要信息，一句话

找不到的字段填 null。日期统一写成 YYYY-MM-DD。
只输出 JSON，不要解释。

通知正文：
"""

items = json.load(open("raw_items.json", encoding="utf-8"))

print("共", len(items), "条，开始抽取")
print()

for it in items:
    print("=" * 55)
    print("原始标题:", it["title"][:40])

    prompt = PROMPT + it["body"][:2500]

    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0,
        )
        data = json.loads(resp.choices[0].message.content)
        it["info"] = data

        print("名称:", data.get("name"))
        print("是竞赛:", data.get("is_competition"))
        print("报名开始:", data.get("reg_start"))
        print("报名截止:", data.get("reg_end"))
        print("比赛时间:", data.get("contest_date"))
        print("组队:", data.get("team"))
        print("链接:", data.get("link"))
        print("备注:", data.get("info"))
    except Exception as e:
        print("失败:", e)
        it["info"] = None

    print()
    time.sleep(1)

with open("parsed.json", "w", encoding="utf-8") as f:
    json.dump(items, f, ensure_ascii=False, indent=2)

print("已保存 parsed.json")
