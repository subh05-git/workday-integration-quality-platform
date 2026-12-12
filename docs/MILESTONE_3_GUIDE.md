# Milestone 3 — Strict rule configuration and JSON reports

## Objective

This milestone makes YAML rule files fail early with useful configuration errors and adds a machine-readable JSON report alongside the existing CSV report.

## Run validation with JSON output

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml --report-json reports/benefits_validation_issues.json
```

Create both report formats in one run:

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml --report-csv reports/benefits_validation_issues.csv --report-json reports/benefits_validation_issues.json
```

A file with validation findings returns exit code `1`. This is expected. An input, YAML, or report-writing error returns `2`; a clean validation returns `0`.

## Test and lint

```powershell
python -m pytest -v
python -m ruff check .
```

## Configuration rules checked

- Only documented top-level keys are accepted.
- List-based settings must contain unique, non-empty strings.
- Fields used by rules must be declared in `required_columns`.
- Allowed-value definitions must contain a non-empty list of strings.
- Date relationships must reference fields in `date_fields`.
- Rule IDs must use uppercase letters, digits, `_` or `-`, starting with a letter.
- Date format must be a usable Python `datetime` format.

## JSON report shape

The JSON report contains `report_version`, `input_file`, `summary`, and `issues`. Summary values include total rows, valid rows, rows with errors, and total issues. A clean file has an empty `issues` array.

## Git commit

```powershell
git status
git diff
git add .
git diff --staged
git commit -m "feat: validate rule configuration and export JSON reports"
git push origin main
```

Generated reports under `reports/` are intentionally ignored by Git.
