# 高企与研发税务助手（Hightech Tax Assistant）

[![Release](https://img.shields.io/github/v/release/zskm01/hightech-tax-assistant)](https://github.com/zskm01/hightech-tax-assistant/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

面向中国企业财务人员的 Codex Skill，用于研究高新技术企业认定、科技型中小企业评价和研发费用加计扣除问题。它强调权威来源核验、三套研发费用口径区分、案例争议分析、企业风险审查和本地知识沉淀。

> 当前稳定版本：`v2.1.0`。这是辅助研究工具，不是税务、法律或认证结论出具机构。

## 它能做什么

- 检索高企、科技型中小企业和研发费用加计扣除政策；
- 查找裁判、复议、处罚、资格复核及官方典型案例；
- 核验政策是否现行有效、适用于哪个年度；
- 分析研发人员混岗、委托研发、材料领用、辅助账等实际问题；
- 模拟税务检查问题并生成证据清单；
- 把风险转化为研发税务内控制度；
- 将案例和政策保存为 Markdown + JSON 本地知识库；
- 对案号、文号、URL 和内容指纹进行去重。

## 它不会做什么

- 不保证搜索结果完整、实时或必然正确；
- 不虚构案号、文号、法院、金额或政策状态；
- 不替代主管税务机关、科技主管部门、税务师或律师的正式意见；
- 不建议伪造、倒签或修改历史业务资料；
- 不自动绕过验证码、登录、付费墙或网站访问控制。

## v2.1 模块化更新

v2.1 将原来的单体 Skill 重构为“总控路由 + 7 个独立子 Skill + 共享契约”：

- `hightech-tax-policy`：政策状态、年度适用性和三套口径映射；
- `hightech-tax-cases`：全历史类案检索、材料分层和相似度评分；
- `hightech-tax-review`：企业事实、证据链、风险和 P0—P3 整改；
- `hightech-tax-inspection`：税务检查问询、追问和证据缺口；
- `hightech-tax-controls`：岗位、频率、复核、留痕和例外处理；
- `hightech-tax-monitor`：按用户时区执行 7 日→30 日权威增量监控；
- `hightech-tax-kb`：本地校验、去重、冲突拦截和日报归档。

总控继续兼容原来的 `hightech-tax-assistant` 调用方式。子模块可以独立触发和独立版本化；统一契约明确 `complete / partial / blocked / not_applicable` 状态，并隔离全历史类案范围与近期增量范围。

## 工作逻辑

```text
用户问题
  ↓
总控识别任务并选择最小模块集
  ├─ hightech-tax-policy
  ├─ hightech-tax-cases
  ├─ hightech-tax-review
  ├─ hightech-tax-inspection
  ├─ hightech-tax-controls
  ├─ hightech-tax-monitor
  └─ hightech-tax-kb
  ↓
官方来源核验
  ↓
分别判断三套口径
  ├─ 会计核算研发费用
  ├─ 高企/科技型中小企业研发费用
  └─ 企业所得税加计扣除研发费用
  ↓
分析事实、证据、法律适用和程序争议
  ↓
输出结论、风险、整改措施和资料清单
  ↓（仅在用户要求保存时）
本地 Markdown + JSON 知识库
```

## 零基础安装

### 方法一：从 Release 下载（最简单）

1. 打开仓库右侧的 **Releases**。
2. 下载最新版本的 ZIP 文件。
3. 解压后找到 `hightech-tax-assistant` 文件夹。
4. 把整个文件夹复制到 Codex 的 skills 目录。

Windows：

```text
C:\Users\你的用户名\.codex\skills\hightech-tax-assistant
```

macOS / Linux：

```text
~/.codex/skills/hightech-tax-assistant
```

正确结构应当是：

```text
.codex/skills/hightech-tax-assistant/
├── SKILL.md
├── agents/
├── assets/
├── references/
├── scripts/
└── skills/
    ├── hightech-tax-policy/
    ├── hightech-tax-cases/
    ├── hightech-tax-review/
    ├── hightech-tax-inspection/
    ├── hightech-tax-controls/
    ├── hightech-tax-monitor/
    └── hightech-tax-kb/
```

不要多套一层目录。完成后重新启动 Codex。

### 方法二：使用 Git

```powershell
git clone https://github.com/zskm01/hightech-tax-assistant.git
Copy-Item -Recurse .\hightech-tax-assistant\skill\hightech-tax-assistant "$env:USERPROFILE\.codex\skills\"
```

如果目标位置已经存在旧版本，请先复制一份备份，再决定是否覆盖。

## 第一次测试

在 Codex 中输入：

```text
使用 hightech-tax-assistant，分析研发人员同时参与生产、没有完整工时记录时的高企和加计扣除风险。
```

正常情况下，输出会包括政策依据、事实假设、分层案例或完整检索报告、相似度、风险等级、证据缺口和整改建议。

也可以直接调用子模块，例如：

```text
使用 hightech-tax-policy，核验财税〔2015〕119号对2025年度业务的适用性。
```

```text
使用 hightech-tax-monitor，生成今天的高企与研发加计扣除增量简报。
```

## 常用提问示例

```text
查找研发人员混岗导致研发费用被调整的案例。
```

```text
母公司受托为子公司开发技术，关联交易资料需要准备什么？
```

```text
财税〔2015〕119号目前是否有效，对2026年度业务如何适用？
```

```text
模拟一次高企复核，列出税务和科技部门可能追问的问题。
```

```text
保存这个案例到我的本地知识库。
```

## 本地知识库

知识库脚本位于：

```text
skill/hightech-tax-assistant/scripts/kb_manager.py
```

初始化：

```powershell
python .\skill\hightech-tax-assistant\scripts\kb_manager.py init --root "D:\Tax-Knowledge-Base"
```

写入前应先形成符合字段要求的 JSON。脚本支持：

- `validate --kind case|policy`：按记录类型检查必填字段；
- `add-case`：写入案例 Markdown 和 JSON；
- `add-policy`：写入政策 Markdown 和 JSON；
- `daily-brief --monitor-input`：接收结构化监控结果并生成指定日期的日报；
- 区分重复记录、重复内容和同一身份键的内容冲突；
- 案号、文号、规范化 URL 和内容指纹去重。

## Exa 与普通网页搜索有什么区别

| 对比项 | Exa | 普通网页搜索 |
|---|---|---|
| 核心匹配方式 | 更偏语义和“页面表达的意思” | 更偏关键词、热度、地域和通用排序 |
| 适合任务 | 找概念相近材料、技术资料、长尾案例线索 | 找明确标题、官网入口、新闻和日常信息 |
| 输入方式 | 适合描述“理想页面是什么” | 适合输入关键词组合 |
| 返回内容 | 可直接返回摘要、正文片段及页面内容 | 通常先返回链接和搜索摘要 |
| 在本 Skill 中的定位 | 扩大召回率、发现候选材料 | 定向查找并补充候选来源 |
| 能否替代官方原文 | 不能 | 也不能 |

简单理解：普通搜索更像“按关键词找网页”，Exa 更像“按意思找可能相关的网页”。财税研究中，Exa 适合找线索，但最终结论仍必须打开财政部、税务总局、科技部、法院等发布的原文核验。

### 可选：安装 Exa 搜索工具

需要 Node.js。安装 `mcporter` 并登记 Exa 官方 MCP：

```powershell
npm install -g mcporter
mcporter config add exa https://mcp.exa.ai/mcp --scope home
```

截至2026年7月，`mcporter 0.12.x` 的已保存远程 HTTP 服务快捷调用存在上游兼容问题。以下显式调用方式已经过验证：

```powershell
mcporter call --http-url https://mcp.exa.ai/mcp --name exa web_search_exa query="研发费用加计扣除案例" numResults:5
```

Exa 是可选增强能力；没有安装时，Skill 仍可使用 Codex 当前可用的网页搜索工具。

## 项目结构

```text
hightech-tax-assistant/
├── README.md
├── LICENSE
├── DISCLAIMER.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── CHANGELOG.md
└── skill/
    └── hightech-tax-assistant/
        ├── SKILL.md
        ├── agents/
        ├── assets/
        ├── references/
        ├── scripts/
        └── skills/
            ├── hightech-tax-policy/
            ├── hightech-tax-cases/
            ├── hightech-tax-review/
            ├── hightech-tax-inspection/
            ├── hightech-tax-controls/
            ├── hightech-tax-monitor/
            └── hightech-tax-kb/
```

## 权威来源原则

正式结论优先使用中国政府网、全国人大、国务院、财政部、国家税务总局、科技部、最高人民法院、人民法院案例库、裁判文书网以及作出文书的机关官网。律所、事务所和专业数据库原则上只作为检索线索。

## 隐私与数据安全

- 不要在公开 Issue、PR、搜索词或截图中提交企业名称、人员信息、客户信息、合同金额和商业秘密；
- 对外检索前应使用“企业A、项目P、客户X”等替代真实名称；
- 使用 Exa 或其他搜索服务时，搜索词会发送给相应服务提供方；
- 本地知识库由使用者自行选择保存位置并负责访问权限和备份。

## 开源与第三方内容声明

- 本项目源代码和原创 Skill 指令按 [MIT License](LICENSE) 开源；
- 政策、裁判文书、政府网页及第三方商标的权利归原权利人所有；
- 本项目只引用公开链接和必要摘要，不授予第三方内容的再许可；
- 本项目与财政部、国家税务总局、科技部、人民法院及任何政府机构不存在隶属、认可或合作关系；
- AI 生成内容可能存在遗漏或误判，使用者应核验原文并对实际申报决定负责；
- 完整法律与税务声明见 [DISCLAIMER.md](DISCLAIMER.md)。

## 参与贡献

欢迎提交政策更新、官方案例线索、检索策略改进和代码修复。请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 和 [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)。安全问题请按 [SECURITY.md](SECURITY.md) 私下报告，不要公开敏感细节。

## 许可证

MIT License。详见 [LICENSE](LICENSE)。
