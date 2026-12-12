"""Export validation findings to portable CSV and JSON reports."""

import csv
import json
from collections.abc import Iterable
from pathlib import Path

from workday_quality.models import ValidationIssue

REPORT_COLUMNS = ("input_file", "row_number", "rule_id", "severity", "field", "value", "message")


def write_issues_csv(
    issues: Iterable[ValidationIssue], output_path: Path, input_file: str | Path
) -> Path:
    """Write validation issues to an Excel-friendly CSV report."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    source_name = Path(input_file).name
    with output_path.open("w", encoding="utf-8-sig", newline="") as report_file:
        writer = csv.DictWriter(report_file, fieldnames=REPORT_COLUMNS)
        writer.writeheader()
        for issue in issues:
            writer.writerow(
                {
                    "input_file": source_name,
                    "row_number": issue.row_number if issue.row_number is not None else "",
                    "rule_id": issue.rule_id,
                    "severity": issue.severity,
                    "field": issue.field or "",
                    "value": issue.value or "",
                    "message": issue.message,
                }
            )
    return output_path


def build_json_report(
    issues: Iterable[ValidationIssue], total_rows: int, input_file: str | Path
) -> dict:
    """Build a JSON-serializable report with summary counts and findings."""
    issue_list = list(issues)
    invalid_rows = {
        issue.row_number
        for issue in issue_list
        if issue.severity == "ERROR" and issue.row_number is not None
    }
    file_errors = sum(
        1 for issue in issue_list if issue.severity == "ERROR" and issue.row_number is None
    )
    valid_rows = 0 if file_errors else total_rows - len(invalid_rows)
    return {
        "report_version": "1.0",
        "input_file": Path(input_file).name,
        "summary": {
            "total_rows": total_rows,
            "valid_rows": valid_rows,
            "rows_with_errors": len(invalid_rows),
            "total_issues": len(issue_list),
        },
        "issues": [
            {
                "rule_id": issue.rule_id,
                "severity": issue.severity,
                "row_number": issue.row_number,
                "field": issue.field,
                "value": issue.value,
                "message": issue.message,
            }
            for issue in issue_list
        ],
    }


def write_issues_json(
    issues: Iterable[ValidationIssue], total_rows: int, output_path: Path, input_file: str | Path
) -> Path:
    """Write a UTF-8 JSON validation report and return its path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    report = build_json_report(issues, total_rows, input_file)
    with output_path.open("w", encoding="utf-8") as report_file:
        json.dump(report, report_file, indent=2, ensure_ascii=False)
        report_file.write("\n")
    return output_path
