#!/usr/bin/env python3
"""Initialize and maintain a Markdown + JSON knowledge base."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


CASE_REQUIRED = {
    "id", "title", "category", "source_url", "source_grade",
    "verification_date", "facts", "disputes", "outcome",
}
POLICY_REQUIRED = {
    "id", "title", "document_no", "issuer", "source_url",
    "verification_date", "status", "applicable_years", "summary",
}
CATEGORIES = {"hightech-certification", "rd-super-deduction", "mixed"}
TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "spm"}


def canonical_url(value: str) -> str:
    parts = urlsplit(value.strip())
    query = urlencode(sorted((k, v) for k, v in parse_qsl(parts.query) if k.lower() not in TRACKING_PARAMS))
    path = re.sub(r"/+", "/", parts.path).rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, query, ""))


def canonical_payload(record: dict) -> str:
    ignored = {"created_at", "updated_at", "content_fingerprint"}
    clean = {k: v for k, v in record.items() if k not in ignored}
    if clean.get("source_url"):
        clean["source_url"] = canonical_url(str(clean["source_url"]))
    return json.dumps(clean, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def fingerprint(record: dict) -> str:
    return hashlib.sha256(canonical_payload(record).encode("utf-8")).hexdigest()


def scalar(value) -> str:
    if isinstance(value, list):
        return "\n".join(f"- {item}" for item in value)
    if isinstance(value, dict):
        return "\n".join(f"- {k}: {v}" for k, v in value.items())
    return str(value or "")


def safe_name(value: str) -> str:
    value = re.sub(r"[<>:\"/\\|?*\x00-\x1f]", "-", value).strip(" .")
    return re.sub(r"\s+", "-", value)[:100] or "record"


def ensure_root(root: Path) -> None:
    paths = [
        "cases/hightech-certification", "cases/rd-super-deduction", "cases/mixed",
        "policies", "issues", "daily-briefs", "source-snapshots", "indexes", ".kb",
    ]
    for item in paths:
        (root / item).mkdir(parents=True, exist_ok=True)
    fp_file = root / ".kb" / "fingerprints.json"
    if not fp_file.exists():
        fp_file.write_text("{}\n", encoding="utf-8")
    index = root / "indexes" / "records.jsonl"
    index.touch(exist_ok=True)


def validate(record: dict, kind: str) -> list[str]:
    required = CASE_REQUIRED if kind == "case" else POLICY_REQUIRED
    errors = [f"missing required field: {key}" for key in sorted(required - set(record))]
    for key in sorted(required & set(record)):
        if record[key] in (None, "", []):
            errors.append(f"empty required field: {key}")
    if kind == "case" and record.get("category") not in CATEGORIES:
        errors.append(f"invalid category: {record.get('category')}")
    url = str(record.get("source_url", ""))
    if url and not re.match(r"^https?://", url, re.I):
        errors.append("source_url must start with http:// or https://")
    checked = str(record.get("verification_date", ""))
    if checked:
        try:
            date.fromisoformat(checked)
        except ValueError:
            errors.append("verification_date must be YYYY-MM-DD")
    return errors


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError("input JSON must be an object")
    return value


def markdown_case(record: dict) -> str:
    return f'''---
id: "{record['id']}"
title: "{str(record['title']).replace('"', "'")}"
category: "{record['category']}"
source_grade: "{record['source_grade']}"
verification_date: "{record['verification_date']}"
source_url: "{record['source_url']}"
---

# {record['title']}

## 基本信息

- 案号/文号：{record.get('case_no', '')}
- 机关/法院：{record.get('authority', '')}
- 日期：{record.get('decision_date', '')}
- 程序阶段：{record.get('procedure_stage', '')}

## 关键事实

{scalar(record['facts'])}

## 双方主张

{scalar(record.get('arguments', ''))}

## 处理或裁判结果

{scalar(record['outcome'])}

## 核心博弈点

{scalar(record['disputes'])}

## 政策及有效性

{scalar(record.get('policies', ''))}

## 企业启示与整改建议

{scalar(record.get('recommendations', ''))}
'''


def markdown_policy(record: dict) -> str:
    return f'''---
id: "{record['id']}"
title: "{str(record['title']).replace('"', "'")}"
document_no: "{record['document_no']}"
issuer: "{record['issuer']}"
status: "{record['status']}"
verification_date: "{record['verification_date']}"
source_url: "{record['source_url']}"
---

# {record['title']}

## 适用年度

{scalar(record['applicable_years'])}

## 摘要

{scalar(record['summary'])}

## 后继或关联文件

{scalar(record.get('related_documents', ''))}

## 核验说明

{scalar(record.get('verification_notes', ''))}
'''


def add_record(root: Path, source: Path, kind: str) -> Path:
    ensure_root(root)
    record = load_json(source)
    errors = validate(record, kind)
    if errors:
        raise ValueError("; ".join(errors))
    record["source_url"] = canonical_url(str(record["source_url"]))
    fp = fingerprint(record)
    fp_file = root / ".kb" / "fingerprints.json"
    fingerprints = json.loads(fp_file.read_text(encoding="utf-8"))
    identity_keys = [record["id"], record["source_url"]]
    if kind == "case" and record.get("case_no"):
        identity_keys.append(str(record["case_no"]))
    if kind == "policy" and record.get("document_no"):
        identity_keys.append(str(record["document_no"]))
    for key in identity_keys + [fp]:
        if key in fingerprints:
            raise FileExistsError(f"duplicate record: {key} -> {fingerprints[key]}")
    stamp = datetime.now(timezone.utc).isoformat()
    record["created_at"] = record.get("created_at", stamp)
    record["updated_at"] = stamp
    record["content_fingerprint"] = fp
    folder = root / (f"cases/{record['category']}" if kind == "case" else "policies")
    basename = safe_name(f"{record['id']}-{record['title']}")
    json_path = folder / f"{basename}.json"
    md_path = folder / f"{basename}.md"
    if json_path.exists() or md_path.exists():
        raise FileExistsError(f"target already exists: {basename}")
    json_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md = markdown_case(record) if kind == "case" else markdown_policy(record)
    md_path.write_text(md, encoding="utf-8")
    relative = json_path.relative_to(root).as_posix()
    for key in identity_keys + [fp]:
        fingerprints[key] = relative
    fp_file.write_text(json.dumps(fingerprints, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (root / "indexes" / "records.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({
            "id": record["id"], "kind": kind, "title": record["title"],
            "path": relative, "source_url": record["source_url"],
            "verification_date": record["verification_date"], "fingerprint": fp,
        }, ensure_ascii=False) + "\n")
    return md_path


def make_daily_brief(root: Path, day: str) -> Path:
    ensure_root(root)
    date.fromisoformat(day)
    entries = []
    index = root / "indexes" / "records.jsonl"
    for line in index.read_text(encoding="utf-8").splitlines():
        if line.strip():
            item = json.loads(line)
            if item.get("verification_date") == day:
                entries.append(item)
    path = root / "daily-briefs" / f"{day}.md"
    if entries:
        lines = [f"# {day} 高企与研发税务日报", "", f"今日新增 {len(entries)} 条：", ""]
        lines.extend(f"- [{item['title']}](../{Path(item['path']).with_suffix('.md').as_posix()})（{item['kind']}）" for item in entries)
    else:
        lines = [f"# {day} 高企与研发税务日报", "", "今日未发现值得入库的新增权威案例或政策。"]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(description=__doc__)
    sub = top.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--root", type=Path, required=True)
    check = sub.add_parser("validate")
    check.add_argument("--input", type=Path, required=True)
    check.add_argument("--kind", choices=["case", "policy"], default="case")
    for command, kind in (("add-case", "case"), ("add-policy", "policy")):
        add = sub.add_parser(command)
        add.add_argument("--root", type=Path, required=True)
        add.add_argument("--input", type=Path, required=True)
        add.set_defaults(kind=kind)
    daily = sub.add_parser("daily-brief")
    daily.add_argument("--root", type=Path, required=True)
    daily.add_argument("--date", default=date.today().isoformat())
    return top


def main() -> int:
    args = parser().parse_args()
    try:
        if args.command == "init":
            ensure_root(args.root)
            print(args.root.resolve())
        elif args.command == "validate":
            errors = validate(load_json(args.input), args.kind)
            if errors:
                print("\n".join(errors), file=sys.stderr)
                return 1
            print("valid")
        elif args.command in {"add-case", "add-policy"}:
            print(add_record(args.root, args.input, args.kind).resolve())
        elif args.command == "daily-brief":
            print(make_daily_brief(args.root, args.date).resolve())
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
