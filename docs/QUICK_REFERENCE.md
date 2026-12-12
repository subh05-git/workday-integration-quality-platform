# Development Quick Reference

## Open the project

Open `workday-integration-quality-platform` in PyCharm. Use the Terminal tool window (`Alt+F12`).

## First-time setup (Windows PowerShell)

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

If PowerShell blocks activation, use `.venv\Scripts\python.exe` directly.

## Run validation and reports

CSV only:

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml --report-csv reports/benefits_validation_issues.csv
```

JSON only:

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml --report-json reports/benefits_validation_issues.json
```

CSV and JSON together:

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml --report-csv reports/benefits_validation_issues.csv --report-json reports/benefits_validation_issues.json
```

A clean input returns exit code `0`; validation findings return `1`; input/configuration/report errors return `2`. These are application outcomes, not necessarily crashes.

## Run automated checks

```powershell
python -m pytest -v
python -m ruff check .
```

## Git workflow

```powershell
git status
git diff
git add .
git diff --staged
git commit -m "feat: validate rule configuration and export JSON reports"
git push origin main
git status
```

## Useful Git commands

| Command | Purpose |
|---|---|
| `git status` | Show changed and untracked files |
| `git diff` | Review unstaged changes |
| `git diff --staged` | Review staged changes |
| `git log --oneline -5` | Show recent commits |
| `git pull --ff-only` | Safely fast-forward from remote |
| `git remote -v` | Show configured remotes |

## Common fixes

- **`No module named workday_quality`:** From the repository root, run `python -m pip install -e ".[dev]"` using the project virtual environment.
- **`No module named yaml`:** Install project dependencies with `python -m pip install -e ".[dev]"`.
- **Unsupported configuration key:** Check spelling against the documented keys in `config/benefits_rules.yaml`; unknown keys are rejected intentionally.
- **Field not declared:** Add the field to `required_columns` if it is a valid CSV column used by a rule.
- **JSON report not visible in Git changes:** `reports/` is intentionally ignored; generated output is not source code.
- **Push rejected:** Run `git pull --ff-only origin main` and inspect any error before pushing again.

## Safe repository practices

Use synthetic data only. Never commit worker personal information, payroll data, customer files, credentials, access tokens, or employer-confidential data. Review `git status` and `git diff` before every commit.
