# FinSage 推广素材（冷启动）

> 一句话定位：**给 AI Agent 装上「A 股眼睛」的开源 MCP Server**。
> 差异化 = A 股 + 免费数据源（akshare）+ 可插拔 LLM。大多数金融 AI 工具盯着美股，A 股场景明显供给不足。

---

## 1. GitHub Release Note（v0.1.0）

**FinSage v0.1.0 —— AI 金融分析 MCP Server for A股**

FinSage 把大语言模型的理解力与 A 股数据桥接起来：你（或你的 AI Agent）用中文提问，它先让 LLM 解析意图，再拉取行情/财务，最后合成可读的分析结论。

四个开箱即用的能力：
- 🔍 **个股分析** `analyze` —— 自然语言解析指标（如「毛利率和ROE」）
- 🎯 **条件选股** `screen` —— 按语义筛选并排序
- 📄 **公司简报** `report` —— 概览 + 核心财务 + 风险点
- ⚖️ **多标的对比** `compare` —— 横向对比关键指标 + 结论

两种形态共享同一套编排：
- **MCP Server**：直接接入 Claude Desktop / Cursor / 各类 Agent 框架
- **REST API**：`FastAPI` 独立部署，自带 `/docs`

默认 `mock` 模式**零依赖离线可跑**，填入 key 即接真实 A 股（akshare）与任意 OpenAI 兼容 LLM（含 DeepSeek）。配套 Docker / GitHub Actions CI。

🔗 Live Demo：https://a7c068bdc039499baa6defa9a85d7cce.gz3.agentos-app.net

---

## 2. V2EX（技术社区，重「是什么 + 怎么玩」）

**标题**：做了一个给 AI Agent 查 A 股的开源 MCP Server（FinSage）

最近在折腾 Agent + 工具调用，发现一个明显的供给缺口：海外金融 AI 工具一大把，但**专注 A 股**的 MCP Server 几乎没有。于是搓了个 FinSage：

- 自然语言 → A股数据 → LLM 结构化洞察，四个能力（分析 / 选股 / 简报 / 对比）
- 既是 MCP Server（Claude/Cursor 直接接），也是 REST API
- 默认 mock 离线可跑，填 key 接真实 akshare + 任意 OpenAI 兼容模型
- 自带交互演示页，打开就能玩

仓库：https://github.com/MikeWang1994/finsage
Demo：https://a7c068bdc039499baa6defa9a85d7cce.gz3.agentos-app.net

想听听大家意见：A股场景里，Agent 最该补哪种能力？（情绪面？技术指标？）

---

## 3. 掘金（开发者，重「技术实现 + 差异化」）

**标题**：从 0 写一个 A 股金融分析 MCP Server：自然语言驱动的四项能力

2026 年 Agent / MCP 是明显的流量入口。但市面上金融类 MCP 几乎全盯美股，A 股场景是空白。本文介绍我开源的 **FinSage** 的设计：

1. **双层可插拔**：数据层（mock / akshare）、LLM 层（mock / OpenAI 兼容）
2. **MCP + REST 同源**：FastMCP 包装 `analyze / screen / report / compare` 为 tools，同一套编排也暴露成 FastAPI 端点
3. **零门槛体验**：默认 mock 离线可跑可测，CI 全绿

核心代码极简，适合作为「如何给 Agent 接金融数据」的参考实现。欢迎 star / 提 issue。

GitHub：https://github.com/MikeWang1994/finsage

---

## 4. 即刻（生活方式/产品向，重「痛点 + 钩子」）

做了个开源小工具 **FinSage** —— 一句话让 AI 帮你分析 A 股。

不用懂接口，直接说人话：「分析贵州茅台的毛利率和ROE」「对比茅台和五粮液」，它就调数据、出结论。做成 MCP 之后，等于给你的 AI 助手装了双能看 A 股的眼睛，Claude、Cursor 都能接。

最关键是：**现在就能玩**，默认演示数据离线跑，不填任何 key。

👉 体验：https://a7c068bdc039499baa6defa9a85d7cce.gz3.agentos-app.net
👉 源码：https://github.com/MikeWang1994/finsage

做独立开发者，蹭巨大 IP 不如解决真实空白——A股 + AI 这块，真的缺好用的开源工具。

---

## 发布节奏建议（冷启动）

1. **先 GitHub Release**：打 `v0.1.0` tag，正文用上面 Release Note
2. **同日三平台**：V2EX（求讨论）+ 掘金（求技术认同）+ 即刻（求传播）
3. **24h 内**：在回复里补一张演示页截图 / 动图，提升点击
4. **后续**：根据反馈优先补「新闻情绪」或「技术指标」，作为 v0.2 卖点再发一轮
