# Project Roadmap

## Milestone 1 — CSV validation foundation

- [x] Define a `src/` package layout.
- [x] Read CSV input files.
- [x] Load configurable YAML validation rules.
- [x] Validate required columns and fields.
- [x] Validate allowed values, dates, numeric values, and duplicate business keys.
- [x] Add automated tests.

## Milestone 2 — Structured validation reports

- [x] Export validation findings to CSV.
- [x] Include source filename, CSV line number, rule ID, severity, field, value, and message.
- [x] Write Excel-friendly UTF-8 CSV files.
- [x] Generate header-only reports for files that pass validation.
- [x] Add CLI option for choosing the report output path.
- [x] Add tests for invalid input, valid input, special characters, and file-level errors.

## Planned milestones

- Milestone 3: Add stricter rule-configuration validation and a JSON report format.
- Milestone 4: Add XML parsing and configurable XML checks.
- Milestone 5: Reconcile source and target integration files.
- Milestone 6: Add a Streamlit dashboard for upload, validation, and report review.
- Milestone 7: Add CI with GitHub Actions, test coverage thresholds, and documentation.
