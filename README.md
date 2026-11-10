# 参赛助手

自动抓取学校竞赛通知 → 识别报名截止日期 → 网页展示 + 问答。

---

## 一、怎么启动（三步）

### 第 1 步：确认装了 Python

打开 PowerShell，输入：

```powershell
python --version
```

显示 `Python 3.12.x` 就行。没有的话去 python.org 装，**安装时勾选 Add to PATH**。

### 第 2 步：装依赖

```powershell
pip install streamlit openai requests beautifulsoup4 lxml
```

### 第 3 步：启动

```powershell
cd D:\deepseek学习区\comp-agent
python -m streamlit run app.py
```

浏览器自动打开 `http://localhost:8501`，这就是界面。

**关掉网站**：在终端按 `Ctrl+C`。

---

## 二、界面上有什么

| 区域 | 内容 |
|---|---|
| **还能报名** | 按剩余天数排序，7 天内截止标红 |
| **已截止** | 灰显，沉底 |
| **时间待定** | 通知里没写日期的 |
| **问一问** | 输入问题，模型根据上面的数据回答 |

示例问题：
- 「我大一，有什么能报的？」
- 「蓝桥杯什么时候截止？」
- 「有什么不用组队的？」

---

## 三、数据从哪来

```
fetch.py     → 抓 4 个网站，拿到通知正文
extract.py   → 模型从正文里抽日期、组队要求
build_data.py → 合并重复、过滤非竞赛，生成 competitions.json
app.py       → 读 json，显示
```

**跑一次全流程**：

```powershell
python fetch.py
python extract.py
python build_data.py
```

然后刷新网页。

---

## 四、目录结构

```
comp-agent/
├── app.py                 界面（你要看的就是这个）
├── competitions.json      数据（界面读这个）
├── fetch.py               抓网页
├── extract.py             调模型抽取
├── build_data.py          合并去重
├── raw_items.json         抓下来的原始正文
├── parsed.json            抽取后的结果
└── competitions.sample.json  最开始的 5 条样例（备份）
```

---

## 五、支持的数据源

| 源 | 状态 |
|---|---|
| 软件学院通知公告 | ✅ |
| 教务处创新创业 | ✅ |
| 团委通知公告 | ✅ |
| 蓝桥杯官网（报名页） | ✅ |
| 计挑赛官网 | ⚠️ 只有新闻 |
| 数模官网 | ⚠️ 只有介绍 |
| 赛氪 / NECCS / CCPC | ❌ JS 渲染，抓不到 |

---

## 六、已知限制

1. **只抓第一页** —— 列表按时间倒序，第一页就是最新的，够用
2. **部分官网抓不到** —— JS 渲染的、正文在 PDF 里的
3. **需要手动跑三个脚本** —— 还没串成一条命令
4. **API key 写在代码里** —— 本地自用可以，别传到 GitHub
5. **只能本地访问** —— 没有部署到服务器，别人访问不了

---

## 七、如果要给别人用

现在只有「本地启动」这一种方式。真要让别人访问，需要：

| 方案 | 说明 |
|---|---|
| 部署到服务器 | 阿里云/腾讯云学生机，几十块一个月 |
| 打包成 exe | PyInstaller，双击就能跑，但仍然只能本机 |
| 保持不变 | 答辩时用自己电脑演示，够用 |

**答辩阶段建议第三种**：现场演示，不折腾部署。
