# Workday Integration Quality Platform

A Python application for validating, analyzing, and reconciling synthetic Workday-style integration files.

## Current capabilities

- Read CSV input files using Python's standard-library CSV reader.
- Load YAML validation rules and validate their structure before processing data.
- Check required columns and values, allowed values, dates, numeric values, and duplicate business keys.
- Export findings to Excel-friendly CSV and machine-readable JSON reports.
- Generate summary counts and structured issue details in JSON.
- Run automated tests with Pytest.

## Technology

- Python 3.11+
- PyYAML for configurable rules
- Pytest and pytest-cov for tests and coverage
- Ruff for linting

## Local setup (Windows / PyCharm)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Run validation

CSV and JSON reports can be generated together:

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml --report-csv reports/benefits_validation_issues.csv --report-json reports/benefits_validation_issues.json
```

JSON only:

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml --report-json reports/benefits_validation_issues.json
```

Run the clean sample:

```powershell
python -m workday_quality.cli examples/input/benefits_elections_valid.csv --rules config/benefits_rules.yaml --report-json reports/valid_file_issues.json
```

A clean input returns exit code `0`; validation findings return `1`; input, configuration, or report-writing errors return `2`. A non-zero validation exit code is expected for the deliberately invalid sample.

## Automated checks

```powershell
python -m pytest -v
python -m ruff check .
```

## Data privacy

Only use synthetic or explicitly approved, non-confidential data in this public repository. Never commit employee personal information, payroll details, customer files, credentials, tokens, or employer-owned confidential data.

See `docs/MILESTONE_3_GUIDE.md` for milestone-specific instructions.
