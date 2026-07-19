# 模块交付契约

## 输入上下文

模块开始时创建或复用同一份上下文；未知字段保留为空，不猜测：

| 字段 | 规则 |
|---|---|
| `as_of_date` | 本次核验日期，格式 `YYYY-MM-DD` |
| `target_years` | 用户事项所属年度；与网页发布日期分开 |
| `regimes` | `accounting`、`hightech`、`sme-tech`、`rd-super-deduction` 中一个或多个 |
| `jurisdiction` | 国家及相关省市；未知时写“待确认” |
| `industry` | 行业及可能的限制性业务 |
| `expense_categories` | 人员、材料、折旧、无形资产、委托研发、其他费用等 |
| `procedure_stage` | 规划、申报、复核、检查、处罚、复议、诉讼等 |
| `facts` | 已确认事实与来源 |
| `user_assertions` | 用户陈述但未核验的事项 |
| `assumptions` | 为继续初筛作出的可撤销假设 |
| `evidence_inventory` | 已有资料、缺失资料和相互矛盾处 |
| `search_scope` | 仅表示本模块亲自执行的案例/增量检索；未执行这两类检索时为 `null`，否则只允许 `historical_exhaustive` 或 `incremental_recent` |
| `write_authorized` | 只有用户明确要求保存/归档时才为 `true` |

任何对外检索只使用脱敏后的上下文。不要把本地真实名称写入搜索式、外部表单或第三方服务。

## 模块状态

- `complete`：达到本模块全部验收门槛。
- `partial`：完成有效工作但存在来源不可访问、事实缺口或候选不足；必须列出缺口及影响。
- `blocked`：缺少会实质改变任务方向的必要输入，且无法安全作出假设；只提出最少的补充问题。
- `not_applicable`：路由后确认该模块与本次请求无关。

## 输出信封

每个模块交付以下字段：

```yaml
module: hightech-tax-...
module_version: x.y.z
status: complete|partial|blocked|not_applicable
scope:
  as_of_date: YYYY-MM-DD
  target_years: []
  regimes: []
  search_scope: null
assumptions: []
findings: []
citations: []
confidence: {}
open_items: []
limitations: []
recommended_next_modules: []
```

自然语言答复不必显示 YAML，但必须保留等价信息。跨模块传递时只传事实、已核验来源、明确假设和结构化结论；不传未经标记的推测。

## 置信度字段

- 政策模块输出 `policy_confidence`。
- 案例模块输出 `case_support_strength`。
- 企业审查输出 `fact_completeness` 与 `risk_level`。
- 检查、内控、监控和知识库模块输出自身的 `coverage` 或 `validation_status`。

不得合并成单一综合分数。

## 范围隔离

1. 监控模块每次显式设置 `incremental_recent`，最近 7 日无合格新增时才扩展至 30 日。
2. 案例模块每次显式设置 `historical_exhaustive`，覆盖相关制度可检索历史，并披露访问限制。
3. 切换模块时重新赋值 `search_scope`，禁止沿用上一模块的值。企业审查复用案例结果时，自身 `search_scope` 为 `null`，另在输入来源中保留 `case_search_scope: historical_exhaustive`。
4. `search_scope` 只描述案例全历史检索或资讯增量检索，不描述普通网页核验。政策、企业审查、检查、内控和知识库模块即使打开网页核验，自身该字段仍为 `null`。

## 写入控制

只有 `write_authorized: true` 才调用知识库脚本或生成本地档案。写入前必须验证必填字段、来源链接和去重结果；发生 ID 冲突时停止覆盖并报告冲突。

## 不可访问状态

- 已完成本地研究或部分权威来源核验，仅有个别来源、平台或字段不可访问：标记 `partial`。
- 用户明确要求经联网核验的政策/案例结论，但所有必要外部来源均无法访问，模块没有形成可验证研究成果：标记 `blocked`。
- 不能因为工具不可用把“未执行”写成“未发现”。
