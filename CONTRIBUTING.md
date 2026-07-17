# 参与贡献

感谢你帮助改进本项目。即使不会编程，也可以提交官方政策链接、公开案例线索、错别字和使用体验。

## 提交 Issue

提交前请先搜索是否已有相同问题。描述以下内容：

1. 你想完成什么；
2. 实际发生了什么；
3. 使用的 Codex、操作系统和 Skill 版本；
4. 可公开的复现步骤；
5. 官方来源链接及核验日期。

不要提交企业名称、合同、人员、客户、金额、账号、Cookie、Token 或其他敏感信息。

## 提交代码或指令修改

1. Fork 本仓库；
2. 从 `main` 创建独立分支；
3. 只修改与本次问题有关的文件；
4. 运行验证流程；
5. 提交 Pull Request，说明原因、影响和测试结果。

```powershell
python .\skill\hightech-tax-assistant\scripts\kb_manager.py --help
python -m py_compile .\skill\hightech-tax-assistant\scripts\kb_manager.py
python .\tests\test_skill_structure.py
```

## 财税内容要求

- 优先引用财政部、税务总局、科技部、法院等官方原文；
- 标注文号、发布日期、适用年度、状态和核验日期；
- 不得虚构案号、文号、法院、金额或政策结论；
- 专业文章只能作为线索，应尽力回溯原始材料；
- 案例事实、政策原文和贡献者观点必须分开表述；
- 不提交无权再发布的付费数据库全文或受版权保护材料。

提交贡献即表示你有权提交相关内容，并同意贡献按本项目 MIT License 发布。
