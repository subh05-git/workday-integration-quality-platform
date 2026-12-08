"""Command-line interface for the validation platform."""

import argparse
import sys
from pathlib import Path

from workday_quality.validators import RuleConfigurationError, validate_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="workday-quality",
        description="Validate a Workday-style CSV file using YAML business rules.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=Path("examples/input/benefits_elections.csv"),
        help="Path to the CSV input file.",
    )
    parser.add_argument(
        "--rules",
        type=Path,
        default=Path("config/benefits_rules.yaml"),
        help="Path to the YAML validation rules.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        total_rows, issues = validate_csv(args.input, args.rules)
    except (OSError, ValueError, RuleConfigurationError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    invalid_row_numbers = {issue.row_number for issue in issues if issue.row_number is not None}
    valid_rows = total_rows - len(invalid_row_numbers)

    print("\nWorkday Integration Quality Platform")
    print("=" * 38)
    print(f"Input file:     {args.input}")
    print(f"Rows checked:   {total_rows}")
    print(f"Valid rows:     {valid_rows}")
    print(f"Rows with errors: {len(invalid_row_numbers)}")
    print(f"Issues found:   {len(issues)}")

    if issues:
        print("\nValidation findings")
        print("-" * 38)
        for issue in issues:
            location = f"line {issue.row_number}" if issue.row_number else "file header"
            field = f" [{issue.field}]" if issue.field else ""
            print(f"{issue.severity} {issue.rule_id} {location}{field}: {issue.message}")
        return 1

    print("\nPASS: No validation issues found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
