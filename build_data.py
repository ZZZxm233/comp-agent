import json

items = json.load(open("parsed.json", encoding="utf-8"))

comps = []

for it in items:
    info = it.get("info")
    if not info:
        continue
    # 不是学科竞赛的不要
    if not info.get("is_competition"):
        continue

    comp = {}
    comp["name"] = info.get("name")
    comp["category"] = "学科竞赛"
    comp["level"] = "校级"
    comp["reg_start"] = info.get("reg_start")
    comp["reg_end"] = info.get("reg_end")
    comp["url"] = it["url"]
    comp["team"] = info.get("team")
    comp["note"] = info.get("info")
    comps.append(comp)

# 同一个比赛可能出现好几次，按关键词归组，然后互相补全信息
KEYS = ["挑战杯", "计算机设计大赛", "蓝桥杯", "数学建模", "创新大赛"]

merged = {}

for c in comps:
    key = c["name"]
    for k in KEYS:
        if k in c["name"]:
            key = k
            break

    if key not in merged:
        merged[key] = c
    else:
        old = merged[key]
        for f in ["reg_start", "reg_end", "team", "note", "url"]:
            if not old.get(f) and c.get(f):
                old[f] = c[f]

comps = list(merged.values())

with open("competitions.json", "w", encoding="utf-8") as f:
    json.dump(comps, f, ensure_ascii=False, indent=2)

print("写入 competitions.json，共", len(comps), "条")
print()

for c in comps:
    print(c["name"][:40])
    print("   截止:", c["reg_end"], "| 组队:", (c["team"] or "")[:30])
