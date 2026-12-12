"""Configurable CSV validation rules with strict YAML configuration checks."""

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

import yaml

from workday_quality.models import ValidationIssue
from workday_quality.readers import read_csv


class RuleConfigurationError(ValueError):
    """Raised when the YAML validation configuration is invalid."""


_ALLOWED_KEYS = {
    "required_columns",
    "required_fields",
    "allowed_values",
    "date_format",
    "date_fields",
    "date_relationships",
    "non_negative_numeric_fields",
    "unique_by",
}
_RULE_ID_PATTERN = re.compile(r"^[A-Z][A-Z0-9_-]{2,31}$")


def _string_list(rules: dict[str, Any], key: str, *, required: bool = False) -> list[str]:
    value = rules.get(key)
    if value is None and not required:
        return []
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item.strip() for item in value
    ):
        raise RuleConfigurationError(f"'{key}' must be a list of non-empty strings.")
    if len(value) != len(set(value)):
        raise RuleConfigurationError(f"'{key}' must not contain duplicate entries.")
    return value


def _validate_rule_id(rule_id: Any, location: str) -> None:
    if not isinstance(rule_id, str) or not _RULE_ID_PATTERN.fullmatch(rule_id):
        raise RuleConfigurationError(
            f"{location} must be 3-32 characters, start with an uppercase letter, "
            "and contain only uppercase letters, numbers, underscores, or hyphens."
        )


def _validate_rules_structure(rules: Any) -> dict[str, Any]:
    if not isinstance(rules, dict):
        raise RuleConfigurationError("The rules file must contain a YAML mapping at its root.")

    unknown_keys = sorted(set(rules) - _ALLOWED_KEYS)
    if unknown_keys:
        raise RuleConfigurationError(
            f"Unsupported configuration key(s): {', '.join(unknown_keys)}."
        )

    required_columns = _string_list(rules, "required_columns", required=True)
    required_fields = _string_list(rules, "required_fields")
    date_fields = _string_list(rules, "date_fields")
    numeric_fields = _string_list(rules, "non_negative_numeric_fields")
    unique_fields = _string_list(rules, "unique_by")

    if not required_columns:
        raise RuleConfigurationError("'required_columns' must contain at least one column name.")

    declared = set(required_columns)
    for key, fields in (
        ("required_fields", required_fields),
        ("date_fields", date_fields),
        ("non_negative_numeric_fields", numeric_fields),
        ("unique_by", unique_fields),
    ):
        unknown_fields = sorted(set(fields) - declared)
        if unknown_fields:
            raise RuleConfigurationError(
                f"'{key}' references column(s) not declared in 'required_columns': "
                f"{', '.join(unknown_fields)}."
            )

    date_format = rules.get("date_format", "%Y-%m-%d")
    if not isinstance(date_format, str) or not date_format:
        raise RuleConfigurationError("'date_format' must be a non-empty string.")
    try:
        datetime.strptime(datetime(2000, 1, 31).strftime(date_format), date_format)
    except ValueError as exc:
        raise RuleConfigurationError(
            f"'date_format' is not a usable Python date format: {exc}"
        ) from exc

    allowed_values = rules.get("allowed_values", {})
    if not isinstance(allowed_values, dict):
        raise RuleConfigurationError(
            "'allowed_values' must be a mapping of column names to rule definitions."
        )
    for field, specification in allowed_values.items():
        if field not in declared:
            raise RuleConfigurationError(
                    f"'allowed_values' references '{field}', "
                    "which is not declared in 'required_columns'."
                )
        if not isinstance(specification, dict):
            raise RuleConfigurationError(
                f"Allowed-values definition for '{field}' must be a mapping."
            )
        extra = set(specification) - {"rule_id", "values"}
        if extra:
            raise RuleConfigurationError(
                       f"Allowed-values definition for '{field}' has unsupported key(s): "
                    f"{', '.join(sorted(extra))}."
            )
        values = specification.get("values")
        if (
            not isinstance(values, list)
            or not values
            or any(not isinstance(v, str) or not v for v in values)
        ):
            raise RuleConfigurationError(
                f"Allowed-values 'values' for '{field}' must be a non-empty list of strings."
            )
        if len(values) != len(set(values)):
            raise RuleConfigurationError(
                f"Allowed-values 'values' for '{field}' must not contain duplicates."
            )
        if "rule_id" in specification:
            _validate_rule_id(specification["rule_id"], f"Rule ID for '{field}'")

    relationships = rules.get("date_relationships", [])
    if not isinstance(relationships, list):
        raise RuleConfigurationError("'date_relationships' must be a list of mappings.")
    for index, relationship in enumerate(relationships):
        location = f"'date_relationships' item {index + 1}"
        if not isinstance(relationship, dict):
            raise RuleConfigurationError(f"{location} must be a mapping.")
        extra = set(relationship) - {"start_field", "end_field", "rule_id", "message"}
        if extra:
            raise RuleConfigurationError(
                f"{location} has unsupported key(s): {', '.join(sorted(extra))}."
            )
        start = relationship.get("start_field")
        end = relationship.get("end_field")
        if start not in date_fields or end not in date_fields:
            raise RuleConfigurationError(
                f"{location} start_field and end_field must both appear in 'date_fields'."
            )
        if "rule_id" in relationship:
            _validate_rule_id(relationship["rule_id"], f"Rule ID in {location}")
        if "message" in relationship and not isinstance(relationship["message"], str):
            raise RuleConfigurationError(f"{location} 'message' must be a string.")

    return rules


def load_rules(path: Path) -> dict[str, Any]:
    """Load YAML rules and validate their complete supported structure."""
    try:
        with path.open("r", encoding="utf-8") as rules_file:
            rules = yaml.safe_load(rules_file)
    except yaml.YAMLError as exc:
        raise RuleConfigurationError(f"Could not parse rules file '{path}': {exc}") from exc
    return _validate_rules_structure(rules)


def validate_csv(input_path: Path, rules_path: Path) -> tuple[int, list[ValidationIssue]]:
    """Validate a CSV file using the supplied YAML rules."""
    headers, rows = read_csv(input_path)
    rules = load_rules(rules_path)
    issues: list[ValidationIssue] = []
    header_set = set(headers)

    for column in rules.get("required_columns", []):
        if column not in header_set:
            issues.append(
                ValidationIssue(
                    "COL001",
                    "ERROR",
                    None,
                    column,
                    f"Required column '{column}' is missing from the CSV header.",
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
                        "REQ001",
                        "ERROR",
                        line_number,
                        field,
                        f"Required value '{field}' is blank.",
                        row.get(field, ""),
                    )
                )

        for field, specification in rules.get("allowed_values", {}).items():
            if field not in header_set:
                continue
            actual_value = row.get(field, "")
            if actual_value and actual_value not in specification["values"]:
                allowed = ", ".join(specification["values"])
                issues.append(
                    ValidationIssue(
                        specification.get("rule_id", "VAL001"),
                        "ERROR",
                        line_number,
                        field,
                        (
                            f"'{actual_value}' is not an allowed value for {field}. "
                            f"Allowed values: {allowed}."
                        ),
                        actual_value,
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
                        "DATE001",
                        "ERROR",
                        line_number,
                        field,
                        f"'{row[field]}' is not a valid date in format {date_format}.",
                        row[field],
                    )
                )

        for relationship in rules.get("date_relationships", []):
            start, end = relationship["start_field"], relationship["end_field"]
            if (
                start in parsed_dates
                and end in parsed_dates
                and parsed_dates[end] < parsed_dates[start]
            ):
                issues.append(
                    ValidationIssue(
                        relationship.get("rule_id", "DATERANGE001"),
                        "ERROR",
                        line_number,
                        end,
                        relationship.get("message", f"{end} must not precede {start}."),
                        row.get(end),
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
                        "NUM001",
                        "ERROR",
                        line_number,
                        field,
                        f"'{row[field]}' is not a valid numeric value.",
                        row[field],
                    )
                )
                continue
            if numeric_value < 0:
                issues.append(
                    ValidationIssue(
                        "NUM002",
                        "ERROR",
                        line_number,
                        field,
                        f"{field} cannot be negative.",
                        row[field],
                    )
                )

        if unique_fields and all(field in header_set for field in unique_fields):
            key_values = tuple(row.get(field, "") for field in unique_fields)
            if all(key_values):
                if key_values in seen_keys:
                    issues.append(
                        ValidationIssue(
                            "DUP001",
                            "ERROR",
                            line_number,
                            ", ".join(unique_fields),
                            "Duplicate business key; first occurrence is on CSV line "
                            f"{seen_keys[key_values]}.",
                            " | ".join(key_values),
                        )
                    )
                else:
                    seen_keys[key_values] = line_number

    return len(rows), issues
