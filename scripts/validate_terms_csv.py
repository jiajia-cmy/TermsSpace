#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验术语主表 CSV 的字段完整性与格式。"""
from __future__ import annotations

import csv
import re
import sys
from datetime import datetime
from pathlib import Path

REQUIRED_COLUMNS = [
    "术语ID", "中文名", "英文名", "领域产品线", "术语类型",
    "定义", "使用规则", "来源", "负责人", "状态", "版本",
    "生效日期", "复审日期",
]
REQUIRED_VALUES = [
    "术语ID", "中文名", "英文名", "领域产品线", "术语类型",
    "定义", "使用规则", "来源", "负责人", "状态", "版本",
    "生效日期", "复审日期",
]
VALID_STATUS = {"候选", "待审核", "审核中", "已发布", "待复审", "已废弃", "已驳回"}
VALID_TYPES = {"产品名", "功能名", "技术缩略语", "通用术语"}
TERM_ID_RE = re.compile(r"^TERM-\d{4}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_valid_date(value: str) -> bool:
    if not DATE_RE.match(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return ["文件为空或缺少表头"]
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
        if missing_cols:
            errors.append(f"缺少必要列：{', '.join(missing_cols)}")

        seen_ids: set[str] = set()
        seen_names: set[tuple[str, str]] = set()
        rows = list(reader)
        for line_no, row in enumerate(rows, start=2):
            for col in REQUIRED_VALUES:
                if col in reader.fieldnames and not (row.get(col) or "").strip():
                    errors.append(f"第 {line_no} 行：必填字段「{col}」为空")
            term_id = (row.get("术语ID") or "").strip()
            if term_id:
                if not TERM_ID_RE.match(term_id):
                    errors.append(f"第 {line_no} 行：术语ID 格式应为 TERM-0001，实际为 {term_id}")
                if term_id in seen_ids:
                    errors.append(f"第 {line_no} 行：术语ID 重复 {term_id}")
                seen_ids.add(term_id)
            zh = (row.get("中文名") or "").strip()
            en = (row.get("英文名") or "").strip()
            if zh or en:
                key = (zh, en)
                if key in seen_names:
                    errors.append(f"第 {line_no} 行：中文名+英文名 重复 {zh}/{en}")
                seen_names.add(key)
            status = (row.get("状态") or "").strip()
            if status and status not in VALID_STATUS:
                errors.append(f"第 {line_no} 行：状态「{status}」不在允许值内 {sorted(VALID_STATUS)}")
            ttype = (row.get("术语类型") or "").strip()
            if ttype and ttype not in VALID_TYPES:
                errors.append(f"第 {line_no} 行：术语类型「{ttype}」不在允许值内 {sorted(VALID_TYPES)}")
            for col in ("生效日期", "复审日期"):
                value = (row.get(col) or "").strip()
                if value and not is_valid_date(value):
                    errors.append(f"第 {line_no} 行：{col} 不是合法日期 YYYY-MM-DD：{value}")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("用法：python scripts/validate_terms_csv.py <术语主表.csv>")
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"文件不存在：{path}")
        return 2
    errors = validate(path)
    if errors:
        print(f"校验失败，共 {len(errors)} 个问题：")
        for err in errors:
            print(f"- {err}")
        return 1
    print(f"校验通过：{path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())