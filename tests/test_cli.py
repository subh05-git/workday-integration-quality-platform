"""Integration tests for the command-line interface."""

import csv
import json
from pathlib import Path

from workday_quality.cli import main

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RULES_FILE = PROJECT_ROOT / "config" / "benefits_rules.yaml"
INVALID_SAMPLE = PROJECT_ROOT / "examples" / "input" / "benefits_elections.csv"
VALID_SAMPLE = PROJECT_ROOT / "examples" / "input" / "benefits_elections_valid.csv"


def test_cli_writes_report_for_invalid_input(tmp_path: Path, capsys) -> None:
    report_path = tmp_path / "reports" / "invalid_issues.csv"
    exit_code = main([
        str(INVALID_SAMPLE), "--rules", str(RULES_FILE), "--report-csv", str(report_path)
    ])
    captured = capsys.readouterr()
    assert exit_code == 1
    assert report_path.exists()
    assert f"CSV report:       {report_path}" in captured.out
    with report_path.open("r", encoding="utf-8-sig", newline="") as report_file:
        rows = list(csv.DictReader(report_file))
    assert rows
    assert all(row["input_file"] == INVALID_SAMPLE.name for row in rows)
    assert all(row["rule_id"] for row in rows)


def test_cli_writes_header_only_report_for_valid_input(tmp_path: Path) -> None:
    report_path = tmp_path / "clean_report.csv"
    exit_code = main([
        str(VALID_SAMPLE), "--rules", str(RULES_FILE), "--report-csv", str(report_path)
    ])
    assert exit_code == 0
    with report_path.open("r", encoding="utf-8-sig", newline="") as report_file:
        reader = csv.DictReader(report_file)
        assert reader.fieldnames == [
            "input_file", "row_number", "rule_id", "severity", "field", "value", "message"
        ]
        assert list(reader) == []


def test_cli_does_not_count_rows_as_valid_when_required_columns_are_missing(
    tmp_path: Path, capsys
) -> None:
    input_file = tmp_path / "missing_columns.csv"
    input_file.write_text("Worker_ID,Plan_Code\nW40001,MEDICAL\n", encoding="utf-8")
    exit_code = main([str(input_file), "--rules", str(RULES_FILE)])
    captured = capsys.readouterr()
    assert exit_code == 1
    assert "Valid rows:       0" in captured.out
    assert "File-level errors:" in captured.out


def test_cli_writes_json_report_for_invalid_input(tmp_path: Path, capsys) -> None:
    report_path = tmp_path / "reports" / "invalid_issues.json"
    exit_code = main([
        str(INVALID_SAMPLE), "--rules", str(RULES_FILE), "--report-json", str(report_path)
    ])
    captured = capsys.readouterr()
    assert exit_code == 1
    assert report_path.exists()
    assert f"JSON report:      {report_path}" in captured.out
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["summary"]["total_rows"] == 9
    assert report["summary"]["rows_with_errors"] == 7
    assert report["issues"]


def test_cli_writes_empty_json_issues_for_valid_input(tmp_path: Path) -> None:
    report_path = tmp_path / "clean.json"
    exit_code = main([
        str(VALID_SAMPLE), "--rules", str(RULES_FILE), "--report-json", str(report_path)
    ])
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert report["summary"]["valid_rows"] == 2
    assert report["issues"] == []
