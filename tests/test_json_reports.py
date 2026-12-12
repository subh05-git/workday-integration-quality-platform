"""Tests for JSON validation reports."""

import json
from pathlib import Path

from workday_quality.models import ValidationIssue
from workday_quality.reports import build_json_report, write_issues_json


def test_json_report_contains_summary_and_issue_details(tmp_path: Path) -> None:
    issues = [
        ValidationIssue("TIER001", "ERROR", 4, "Coverage_Tier", "Invalid tier", "INVALID"),
        ValidationIssue("REQ001", "ERROR", 5, "Worker_ID", "Worker ID is blank", ""),
    ]
    output = tmp_path / "nested" / "report.json"
    result = write_issues_json(issues, 9, output, "input/benefits.csv")
    data = json.loads(output.read_text(encoding="utf-8"))

    assert result == output
    assert data["report_version"] == "1.0"
    assert data["input_file"] == "benefits.csv"
    assert data["summary"] == {
        "total_rows": 9,
        "valid_rows": 7,
        "rows_with_errors": 2,
        "total_issues": 2,
    }
    assert data["issues"][0]["rule_id"] == "TIER001"
    assert data["issues"][0]["row_number"] == 4


def test_clean_json_report_has_empty_issues(tmp_path: Path) -> None:
    report = build_json_report([], 3, Path("clean.csv"))
    assert report["summary"] == {
        "total_rows": 3,
        "valid_rows": 3,
        "rows_with_errors": 0,
        "total_issues": 0,
    }
    assert report["issues"] == []


def test_file_level_error_means_zero_valid_rows() -> None:
    issues = [ValidationIssue("COL001", "ERROR", None, "Plan_Code", "Missing column")]
    report = build_json_report(issues, 3, "input.csv")
    assert report["summary"]["valid_rows"] == 0
