# Workday Integration Quality Platform

A Python application for validating, analyzing, and reconciling synthetic Workday-style integration files.

The first release focuses on configurable CSV validation. XML validation, file reconciliation, richer reports, and a dashboard will be added in later milestones.

## Current capabilities

- Read CSV files using Python's standard-library CSV reader.
- Load validation rules from YAML instead of hardcoding business rules.
- Check required columns and values, allowed values, dates, numeric values, and duplicate business keys.
- Report row-level issues in the terminal.
- Export validation findings to an Excel-friendly CSV report, including header-level issues.
- Run automated tests with Pytest.

## Technology

- Python 3.11+
- PyYAML for configurable rules
- Pytest and pytest-cov for tests and coverage
- Ruff for linting

## Local setup (Windows / PyCharm)

Create and activate a virtual environment:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the project and development tools:

```powershell
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Run the deliberately invalid sample (validation findings are expected):

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml
```

To write findings to a CSV report (the output folder is created automatically):

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml --report-csv reports/benefits_validation_issues.csv
```

The report is written with UTF-8 encoding compatible with Excel. A clean input produces a header-only report.

Run the clean sample (expected to pass):

```powershell
python -m workday_quality.cli examples/input/benefits_elections_valid.csv --rules config/benefits_rules.yaml
```

Run tests and lint checks:

```powershell
python -m pytest
python -m ruff check .
```

The sample input deliberately contains invalid records. A non-zero exit code from the sample validation is expected when validation issues are found; the test suite should still pass.

## Data privacy

Only use synthetic or explicitly approved, non-confidential data in this public repository. Never commit employee personal information, payroll details, customer files, credentials, tokens, or employer-owned confidential data.
