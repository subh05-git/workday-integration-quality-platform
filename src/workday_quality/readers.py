"""Input-file readers."""

import csv
from pathlib import Path


def read_csv(path: Path) -> tuple[list[str], list[tuple[int, dict[str, str]]]]:
    """Read a UTF-8 CSV and return headers plus (line number, row) pairs.

    UTF-8 with a BOM is accepted because some spreadsheet applications add one.
    Values and header names are stripped of leading/trailing whitespace.
    """
    with path.open("r", encoding="utf-8-sig", newline="") as input_file:
        reader = csv.DictReader(input_file)
        if reader.fieldnames is None:
            raise ValueError(f"The CSV file '{path}' is empty or has no header row.")

        headers = [header.strip() if header else "" for header in reader.fieldnames]
        if not any(headers):
            raise ValueError(f"The CSV file '{path}' does not contain usable column names.")

        rows: list[tuple[int, dict[str, str]]] = []
        for line_number, raw_row in enumerate(reader, start=2):
            row = {
                key.strip(): (value or "").strip()
                for key, value in raw_row.items()
                if key is not None and key.strip()
            }
            rows.append((line_number, row))

    return headers, rows
