---
name: hightech-tax-kb
description: 管理高企认定与研发费用加计扣除的本地 Markdown/JSON 知识库。用于用户明确要求保存、入库、归档、去重、校验案例或政策记录、初始化知识库、生成每日简报时，执行字段验证、ID/案号/文号/URL/内容指纹去重、安全写入和冲突报告。未明确授权写文件时不得调用本模块落盘。
---

# 研发税务知识库

模块版本：1.1.0

本模块只处理已完成研究成果的本地结构化归档，不负责补做政策或案例核验。

## 写入前门槛

读取：

- `../../references/module-contracts.md`
- `../../references/knowledge-base.md`
- `../../references/taxonomy.yaml`
- `../../assets/case-record.schema.json`
- 保存监控日报时读取 `../../assets/monitor-result.schema.json`
- 需要案例卡片时读取 `../../assets/case-note-template.md`

仅在 `write_authorized: true` 时继续。确认目标根目录是用户指定或明确同意的本地目录；未指定时标记 `blocked` 并只追问目标目录，不自行选择默认位置。不把企业敏感信息写到外部位置。

## 工具

使用 `../../scripts/kb_manager.py`：

```text
python ../../scripts/kb_manager.py init --root <知识库目录>
python ../../scripts/kb_manager.py validate --kind case --input <case-record.json>
python ../../scripts/kb_manager.py validate --kind policy --input <policy-record.json>
python ../../scripts/kb_manager.py add-case --root <知识库目录> --input <record.json>
python ../../scripts/kb_manager.py add-policy --root <知识库目录> --input <record.json>
python ../../scripts/kb_manager.py daily-brief --root <知识库目录> --date YYYY-MM-DD [--monitor-input <monitor-result.json>]
```

从当前子 skill 目录执行上述相对路径；从其他目录执行时使用脚本绝对路径。

## 工作流

1. 确认记录来自已核验模块，保留来源链接、核验日期、发现模式和适用政策期间。
2. 将内容映射为案例或政策 JSON；未知字段留空并在说明中披露，不猜测。
3. 先运行 `validate`，修复字段错误后再写入。
4. 初始化目标知识库，再运行 `add-case` 或 `add-policy`。
5. 检查 ID、案号/文号、规范化 URL 和内容指纹去重结果。
6. 若相同 ID 对应不同内容，停止覆盖并输出冲突报告。
7. 每日监控有用户写入授权时，先写合格新增项，再校验监控交接 JSON，并通过 `--monitor-input` 生成包含实际窗口、覆盖度和失败来源的日报。

## 验收门槛

- 用户明确授权写入，且目标目录清晰。
- 必填字段、枚举和 URL 验证通过。
- 去重与冲突检查完成。
- 同一案例 `.md` 与 `.json` 内容一致，索引已更新。
- 报告实际写入、跳过和冲突的记录；不声称未执行的命令已完成。

## 输出

返回 `validation_status`、目标目录、写入文件、重复项、冲突项和可恢复说明。脚本失败时保留原始输入，不用手工覆盖绕过校验。
