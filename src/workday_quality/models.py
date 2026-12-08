"""Data models used by the validation engine."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    """One validation finding associated with a file or CSV row."""

    rule_id: str
    severity: str
    row_number: int | None
    field: str | None
    message: str
    value: str | None = None
