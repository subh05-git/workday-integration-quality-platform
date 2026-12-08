# Development Quick Reference

## Open the project

Open the folder `workday-integration-quality-platform` in PyCharm. Use the Terminal tool window (`Alt+F12`) for the commands below.

## First-time setup (Windows PowerShell)

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

If PowerShell blocks virtual-environment activation, use the venv's Python directly instead:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Run the application

Validate the deliberately invalid sample and export findings:

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml --report-csv reports/benefits_validation_issues.csv
```

Open `reports/benefits_validation_issues.csv` in Excel. The application creates the `reports` folder automatically. The CSV includes the source filename, CSV line number, rule ID, severity, field, value, and message. The terminal summary also separates row-level errors from file-level errors such as missing required columns.

A validation report is written even when there are no issues; in that case, the file contains only the column headers. Reports use UTF-8 with a byte-order mark for spreadsheet compatibility.

For a clean run, use:

```powershell
python -m workday_quality.cli examples/input/benefits_elections_valid.csv --rules config/benefits_rules.yaml --report-csv reports/valid_file_issues.csv
```

The intentionally invalid sample returns exit code `1` because validation findings exist. This is expected; it is not an application crash. Exit code `0` means the file passed validation. Exit code `2` indicates an input, configuration, or report-writing error.

## Run automated checks

```powershell
python -m pytest
python -m ruff check .
```

## Git workflow

```powershell
git status
git diff
git add .
git diff --staged
git commit -m "feat: export validation findings to CSV reports"
git push origin main
```

## Useful Git commands

| Command | Purpose |
|---|---|
| `git status` | Show changed and untracked files |
| `git diff` | Review unstaged changes |
| `git diff --staged` | Review staged changes |
| `git log --oneline -5` | Show recent commits |
| `git pull --ff-only` | Safely fast-forward from the remote |
| `git remote -v` | Show configured remotes |

## Common fixes

- **`py` is not recognized:** Install Python from the official Python installer and enable the Python Launcher / PATH options, or select an installed interpreter in PyCharm.
- **`No module named workday_quality`:** Activate `.venv`, then run `python -m pip install -e ".[dev]"` from the repository root.
- **`No module named yaml`:** The project dependencies are not installed; run the editable-install command above.
- **PowerShell says scripts are disabled:** Do not change the machine-wide execution policy. Use `.venv\\Scripts\\python.exe` directly as shown above.
- **Git says there is nothing to commit:** Check `git status`; the files may already be committed.
- **Push is rejected because the remote contains work:** Run `git pull --ff-only origin main`, resolve any reported conflict before trying to push again.
- **The report is not visible in Git changes:** The `reports/` folder is intentionally ignored by Git; reports are generated output, not source code. The report remains on your computer and can be regenerated.

## Safe repository practices

- Never commit real worker, payroll, benefits, customer, or employer-confidential data.
- Never commit `.env` files, passwords, access tokens, or private keys.
- Review `git status` and `git diff` before every commit.
