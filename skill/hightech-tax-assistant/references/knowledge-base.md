# 本地知识库

## 默认结构

```text
knowledge-base/
├── cases/hightech-certification/
├── cases/rd-super-deduction/
├── cases/mixed/
├── policies/
├── issues/
├── daily-briefs/
├── source-snapshots/
├── indexes/
└── .kb/
```

每条案例同时保存 `.md` 和 `.json`。原始网页快照仅在用户要求且版权、网站条款和访问条件允许时保存。

## 脚本

使用技能目录下的 `scripts/kb_manager.py`：

```text
python scripts/kb_manager.py init --root <知识库目录>
python scripts/kb_manager.py validate --input <record.json>
python scripts/kb_manager.py add-case --root <知识库目录> --input <record.json>
python scripts/kb_manager.py add-policy --root <知识库目录> --input <record.json>
python scripts/kb_manager.py daily-brief --root <知识库目录> --date YYYY-MM-DD
```

案例必填字段：`id`、`title`、`category`、`source_url`、`source_grade`、`verification_date`、`facts`、`disputes`、`outcome`。`category` 只能是 `hightech-certification`、`rd-super-deduction`、`mixed`。

政策必填字段：`id`、`title`、`document_no`、`issuer`、`source_url`、`verification_date`、`status`、`applicable_years`、`summary`。

脚本生成的 `indexes/records.jsonl` 是机器索引，`.kb/fingerprints.json` 用于去重。不要手工编辑指纹文件。

## ID 规则

- 有案号：以案号规范化后加短哈希，例如 `case-2025-xing-123-a1b2c3d4`。
- 无案号但有官方唯一 URL：`case-YYYY-短标题-短哈希`。
- 政策：`policy-文号规范化-短哈希`。

不得用同一个 ID 覆盖不同内容。更新既有记录时保留 `updated_at` 和来源变化说明。
