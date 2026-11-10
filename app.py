import json
from datetime import date

import streamlit as st
from openai import OpenAI

# 从 key.txt 读 key（这个文件不会被传到网上）
try:
    API_KEY = open("key.txt", encoding="utf-8").read().strip()
except FileNotFoundError:
    API_KEY = ""

st.title("参赛助手")

f = open("competitions.json", encoding="utf-8")
comps = json.load(f)
f.close()

today = date.today()


# 算天数
def days_left(c):
    end = c.get("reg_end")
    if not end:
        return None
    return (date.fromisoformat(end) - today).days


open_list = []
past_list = []
unknown_list = []

for c in comps:
    d = days_left(c)
    if d is None:
        unknown_list.append(c)
    elif d < 0:
        past_list.append(c)
    else:
        open_list.append(c)

open_list.sort(key=days_left)
past_list.sort(key=days_left, reverse=True)

st.subheader("还能报名")

for c in open_list:
    d = days_left(c)
    text = c["name"] + "  还剩 " + str(d) + " 天"
    if d <= 7:
        st.error(text)
    else:
        st.success(text)

st.subheader("已截止")

for c in past_list:
    d = days_left(c)
    st.write(c["name"] + "  已截止 " + str(-d) + " 天")

st.subheader("时间待定")

for c in unknown_list:
    st.write(c["name"])


# ===== 问答 =====
st.divider()
st.subheader("问一问")

q = st.text_input("你想问什么？", placeholder="比如：我大一，有什么能报的？")

if q:
    if not API_KEY:
        st.write("没找到 key.txt。在这个文件夹里新建一个 key.txt，把 API key 写进去。")
        st.stop()

    # 把所有比赛拼成一段文字
    info = ""
    for c in comps:
        d = days_left(c)
        if d is None:
            state = "时间待定"
        elif d < 0:
            state = "已截止"
        else:
            state = "还能报名，还剩 " + str(d) + " 天"

        info = info + "比赛：" + str(c["name"]) + "\n"
        info = info + "  状态：" + state + "\n"
        info = info + "  截止：" + str(c["reg_end"]) + "\n"
        info = info + "  组队：" + str(c["team"]) + "\n"
        info = info + "  备注：" + str(c["note"]) + "\n\n"

    prompt = "今天是 " + str(today) + "。\n"
    prompt = prompt + "只能根据下面的比赛信息回答，没有的信息就说不知道。\n\n"
    prompt = prompt + info
    prompt = prompt + "\n问题：" + q

    client = OpenAI(api_key=API_KEY, base_url="https://api.deepseek.com")

    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
        )
        st.write(resp.choices[0].message.content)
    except Exception as e:
        st.write("出错了：" + str(e))
