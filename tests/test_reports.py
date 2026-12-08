"""Tests for exporting validation findings."""

import csv
from pathlib import Path

from workday_quality.models import ValidationIssue
from workday_quality.reports import REPORT_COLUMNS, write_issues_csv


def test_write_issues_csv_creates_parent_and_preserves_special_characters(
    tmp_path: Path,
) -> None:
    output_path = tmp_path / "nested" / "reports" / "issues.csv"
    issue = ValidationIssue(
        rule_id="VAL001",
        severity="ERROR",
        row_number=4,
        field="Plan_Name",
        message='Unexpected value: "Core, Plus"',
        value="Core, Plus",
    )

    result = write_issues_csv([issue], output_path, "benefits_elections.csv")

    assert result == output_path
    assert output_path.exists()

    with output_path.open("r", encoding="utf-8-sig", newline="") as report_file:
        rows = list(csv.DictReader(report_file))

    assert len(rows) == 1
    assert rows[0] == {
        "input_file": "benefits_elections.csv",
        "row_number": "4",
        "rule_id": "VAL001",
        "severity": "ERROR",
        "field": "Plan_Name",
        "value": "Core, Plus",
        "message": 'Unexpected value: "Core, Plus"',
    }


def test_write_issues_csv_writes_header_when_there_are_no_issues(tmp_path: Path) -> None:
    output_path = tmp_path / "clean_report.csv"

    write_issues_csv([], output_path, Path("data") / "clean.csv")

    with output_path.open("r", encoding="utf-8-sig", newline="") as report_file:
        reader = csv.DictReader(report_file)
        rows = list(reader)

    assert reader.fieldnames == list(REPORT_COLUMNS)
    assert rows == []
