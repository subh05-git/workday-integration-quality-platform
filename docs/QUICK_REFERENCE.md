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

```powershell
python -m workday_quality.cli examples/input/benefits_elections.csv --rules config/benefits_rules.yaml
```

The `benefits_elections.csv` file intentionally contains invalid rows. Seeing findings and exit code 1 is expected. For a clean run, use:

```powershell
python -m workday_quality.cli examples/input/benefits_elections_valid.csv --rules config/benefits_rules.yaml
```

## Run automated checks

```powershell
python -m pytest
python -m ruff check .
```

## Git workflow

```powershell
git status
git add .
git commit -m "feat: add configurable CSV validation engine"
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

## Safe repository practices

- Never commit real worker, payroll, benefits, customer, or employer-confidential data.
- Never commit `.env` files, passwords, access tokens, or private keys.
- Review `git status` and `git diff` before every commit.
