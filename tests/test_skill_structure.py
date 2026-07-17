"""Structural checks for the v1.1 research quality gate."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "hightech-tax-assistant"


def read(relative: str) -> str:
    return (SKILL / relative).read_text(encoding="utf-8")


def main() -> None:
    skill = read("SKILL.md")
    cases = read("references/case-research.md")
    workflow = read("references/workflows.md")
    framework = read("references/analysis-framework.md")
    risk = read("assets/risk-report-template.md")

    required_skill_terms = [
        "案例研究硬门槛", "references/case-research.md", "候选与排除理由",
        "三项置信度", "检索局限",
    ]
    required_case_terms = [
        "L1 争议案件", "L2 官方典型案例", "L3 官方政策示例",
        "L4 二手线索", "第一轮：完全一致事实", "第二轮：争议要素拆分",
        "第三轮：不利结果与程序", "候选台账", "无案例时的检索报告",
    ]
    required_workflow_terms = ["强制执行案例研究", "不足 3 个时展示"]
    required_confidence_terms = ["政策结论置信度", "案例支持强度", "事实完整度"]

    checks = [
        (skill, required_skill_terms),
        (cases, required_case_terms),
        (workflow, required_workflow_terms),
        (framework, required_confidence_terms),
        (risk, required_confidence_terms),
    ]
    missing = [term for content, terms in checks for term in terms if term not in content]
    if missing:
        raise SystemExit("missing v1.1 quality-gate terms: " + ", ".join(missing))

    first_lines = skill.splitlines()[:4]
    if first_lines[0] != "---" or first_lines[1] != "name: hightech-tax-assistant":
        raise SystemExit("invalid SKILL.md frontmatter")
    print("v1.1 skill structure: valid")


if __name__ == "__main__":
    main()
