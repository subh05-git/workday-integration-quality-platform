"""Export validation findings to portable CSV reports."""

import csv
from collections.abc import Iterable
from pathlib import Path

from workday_quality.models import ValidationIssue

REPORT_COLUMNS = (
    "input_file",
    "row_number",
    "rule_id",
    "severity",
    "field",
    "value",
    "message",
)


def write_issues_csv(
    issues: Iterable[ValidationIssue],
    output_path: Path,
    input_file: str | Path,
) -> Path:
    """Write validation issues to a CSV file and return its path.

    The report uses UTF-8 with a byte-order mark so spreadsheet applications
    such as Microsoft Excel can recognize UTF-8 text reliably. Parent folders
    are created automatically. A header-only report is written when there are
    no issues, which makes successful validations auditable too.
    """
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
