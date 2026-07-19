"""Structural and contract checks for the v2.1 modular skill package."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "hightech-tax-assistant"
MODULES = [
    "hightech-tax-policy",
    "hightech-tax-cases",
    "hightech-tax-review",
    "hightech-tax-inspection",
    "hightech-tax-controls",
    "hightech-tax-monitor",
    "hightech-tax-kb",
]


def read(relative: str) -> str:
    return (SKILL / relative).read_text(encoding="utf-8")


def require(content: str, terms: list[str], label: str) -> None:
    missing = [term for term in terms if term not in content]
    if missing:
        raise SystemExit(f"{label} missing: " + ", ".join(missing))


def main() -> None:
    router = read("SKILL.md")
    contracts = read("references/module-contracts.md")
    registry = read("references/module-registry.yaml")
    kb_script = read("scripts/kb_manager.py")
    cases = read("references/case-research.md")

    require(router, ["版本：v2.1.0", *MODULES], "router")
    require(
        contracts,
        [
            "complete", "partial", "blocked", "not_applicable",
            "historical_exhaustive", "incremental_recent",
            "write_authorized", "case_search_scope",
        ],
        "module contracts",
    )
    require(registry, ["package_version: 2.1.0", "contract_version: 1.1.0", *MODULES], "registry")
    require(
        kb_script,
        ["--monitor-input", "validate_monitor", "duplicate content", "identity conflict"],
        "knowledge-base script",
    )
    require(
        cases,
        ["L1 争议案件", "L2 官方典型案例", "三轮检索", "候选台账"],
        "case research gate",
    )

    for module in MODULES:
        module_root = SKILL / "skills" / module
        skill_md = module_root / "SKILL.md"
        openai_yaml = module_root / "agents" / "openai.yaml"
        if not skill_md.is_file() or not openai_yaml.is_file():
            raise SystemExit(f"missing module files: {module}")
        lines = skill_md.read_text(encoding="utf-8").splitlines()
        if lines[:2] != ["---", f"name: {module}"]:
            raise SystemExit(f"invalid frontmatter: {module}")
        if "TODO" in "\n".join(lines):
            raise SystemExit(f"scaffold TODO remains: {module}")

    monitor_schema = json.loads(read("assets/monitor-result.schema.json"))
    required = set(monitor_schema["required"])
    expected = {
        "as_of_date", "timezone", "search_scope", "window_start", "window_end",
        "coverage", "summary", "risk_keywords", "action_items", "failed_sources",
    }
    if required != expected:
        raise SystemExit("monitor-result schema required fields do not match contract")

    print("v2.1 modular skill structure and contracts: valid")


if __name__ == "__main__":
    main()
