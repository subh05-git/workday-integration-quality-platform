"""Configurable CSV validation rules."""

from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import yaml

from workday_quality.models import ValidationIssue
from workday_quality.readers import read_csv


class RuleConfigurationError(ValueError):
    """Raised when the YAML validation configuration is invalid."""


def load_rules(path: Path) -> dict[str, Any]:
    """Load and minimally validate a YAML rule configuration."""
    try:
        with path.open("r", encoding="utf-8") as rules_file:
            rules = yaml.safe_load(rules_file)
    except yaml.YAMLError as exc:
        raise RuleConfigurationError(f"Could not parse rules file '{path}': {exc}") from exc

    if not isinstance(rules, dict):
        raise RuleConfigurationError("The rules file must contain a YAML mapping at its root.")

    return rules


def validate_csv(input_path: Path, rules_path: Path) -> tuple[int, list[ValidationIssue]]:
    """Validate a CSV file using the supplied YAML rules.

    Returns the number of data rows and a list of validation issues.
    CSV line numbers include the header, so the first data row is line 2.
    """
    headers, rows = read_csv(input_path)
    rules = load_rules(rules_path)
    issues: list[ValidationIssue] = []
    header_set = set(headers)

    for column in rules.get("required_columns", []):
        if column not in header_set:
            issues.append(
                ValidationIssue(
                    rule_id="COL001",
                    severity="ERROR",
                    row_number=None,
                    field=column,
                    message=f"Required column '{column}' is missing from the CSV header.",
                )
            )

    date_format = rules.get("date_format", "%Y-%m-%d")
    unique_fields = rules.get("unique_by", [])
    seen_keys: dict[tuple[str, ...], int] = {}

    for line_number, row in rows:
        parsed_dates: dict[str, datetime] = {}

        for field in rules.get("required_fields", []):
            if field in header_set and not row.get(field, ""):
                issues.append(
                    ValidationIssue(
                        rule_id="REQ001",
                        severity="ERROR",
                        row_number=line_number,
                        field=field,
                        message=f"Required value '{field}' is blank.",
                        value=row.get(field, ""),
                    )
                )

        for field, specification in rules.get("allowed_values", {}).items():
            if field not in header_set:
                continue
            actual_value = row.get(field, "")
            if not actual_value:
                continue  # Required-field validation reports blanks separately.

            allowed_values = specification.get("values", [])
            if actual_value not in allowed_values:
                issues.append(
                    ValidationIssue(
                        rule_id=specification.get("rule_id", "VAL001"),
                        severity="ERROR",
                        row_number=line_number,
                        field=field,
                        message=(
                            f"'{actual_value}' is not an allowed value for {field}. "
                            f"Allowed values: {', '.join(allowed_values)}."
                        ),
                        value=actual_value,
                    )
                )

        for field in rules.get("date_fields", []):
            if field not in header_set or not row.get(field, ""):
                continue
            try:
                parsed_dates[field] = datetime.strptime(row[field], date_format)
            except ValueError:
                issues.append(
                    ValidationIssue(
                        rule_id="DATE001",
                        severity="ERROR",
                        row_number=line_number,
                        field=field,
                        message=f"'{row[field]}' is not a valid date in format {date_format}.",
                        value=row[field],
                    )
                )

        for relationship in rules.get("date_relationships", []):
            start_field = relationship["start_field"]
            end_field = relationship["end_field"]
            if start_field in parsed_dates and end_field in parsed_dates:
                if parsed_dates[end_field] < parsed_dates[start_field]:
                    issues.append(
                        ValidationIssue(
                            rule_id=relationship.get("rule_id", "DATERANGE001"),
                            severity="ERROR",
                            row_number=line_number,
                            field=end_field,
                            message=relationship.get(
                                "message", f"{end_field} must not precede {start_field}."
                            ),
                            value=row.get(end_field),
                        )
                    )

        for field in rules.get("non_negative_numeric_fields", []):
            if field not in header_set or not row.get(field, ""):
                continue
            try:
                numeric_value = Decimal(row[field])
                if not numeric_value.is_finite():
                    raise InvalidOperation
            except InvalidOperation:
                issues.append(
                    ValidationIssue(
                        rule_id="NUM001",
                        severity="ERROR",
                        row_number=line_number,
                        field=field,
                        message=f"'{row[field]}' is not a valid numeric value.",
                        value=row[field],
                    )
                )
                continue

            if numeric_value < 0:
                issues.append(
                    ValidationIssue(
                        rule_id="NUM002",
                        severity="ERROR",
                        row_number=line_number,
                        field=field,
                        message=f"{field} cannot be negative.",
                        value=row[field],
                    )
                )

        if unique_fields and all(field in header_set for field in unique_fields):
            key_values = tuple(row.get(field, "") for field in unique_fields)
            if all(key_values):
                if key_values in seen_keys:
                    issues.append(
                        ValidationIssue(
                            rule_id="DUP001",
                            severity="ERROR",
                            row_number=line_number,
                            field=", ".join(unique_fields),
                            message=(
                                "Duplicate business key; first occurrence is on CSV line "
                                f"{seen_keys[key_values]}."
                            ),
                            value=" | ".join(key_values),
                        )
                    )
                else:
                    seen_keys[key_values] = line_number

    return len(rows), issues
