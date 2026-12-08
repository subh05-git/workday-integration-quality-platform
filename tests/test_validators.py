"""Tests for the CSV validation engine."""

import csv
from pathlib import Path

from workday_quality.validators import validate_csv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RULES_FILE = PROJECT_ROOT / "config" / "benefits_rules.yaml"
SAMPLE_FILE = PROJECT_ROOT / "examples" / "input" / "benefits_elections.csv"


def test_sample_file_reports_expected_validation_rules() -> None:
    total_rows, issues = validate_csv(SAMPLE_FILE, RULES_FILE)

    rule_ids = {issue.rule_id for issue in issues}

    assert total_rows == 9
    assert (
        {"TIER001", "REQ001", "DATE001", "DATERANGE001", "NUM002", "FREQ001", "DUP001"}
        <= rule_ids
    )


def test_valid_csv_has_no_issues(tmp_path: Path) -> None:
    input_file = tmp_path / "valid_benefits.csv"
    headers = [
        "Worker_ID",
        "Plan_Code",
        "Plan_Name",
        "Coverage_Tier",
        "Start_Date",
        "End_Date",
        "Employee_Cost",
        "Employer_Cost",
        "Pay_Frequency",
    ]
    row = [
        "W20001",
        "MEDICAL",
        "Core Medical",
        "EE",
        "2026-01-01",
        "2026-12-31",
        "45.00",
        "150.00",
        "Biweekly",
    ]

    with input_file.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.writer(output_file)
        writer.writerow(headers)
        writer.writerow(row)

    total_rows, issues = validate_csv(input_file, RULES_FILE)

    assert total_rows == 1
    assert issues == []


def test_missing_required_column_is_reported(tmp_path: Path) -> None:
    input_file = tmp_path / "missing_column.csv"
    input_file.write_text(
        "Worker_ID,Plan_Code\nW30001,MEDICAL\n",
        encoding="utf-8",
    )

    total_rows, issues = validate_csv(input_file, RULES_FILE)

    assert total_rows == 1
    assert any(issue.rule_id == "COL001" and issue.field == "Plan_Name" for issue in issues)
