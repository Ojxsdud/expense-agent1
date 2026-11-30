"""Where expenses are saved.

Two options, same three methods (add / all / delete_last):
- CsvStorage:    a local file, expenses.csv. Good for testing on your computer.
- SheetsStorage: a Google Sheet. Use this once the app is online, because
                 Streamlit Cloud deletes local files whenever the app restarts.
"""
import csv
from pathlib import Path

FIELDS = ["date", "amount", "currency", "category", "description", "added_at"]


def _clean(row: dict) -> dict:
    """Make every row look the same, whatever storage it came from."""
    clean = {field: row.get(field, "") for field in FIELDS}
    try:
        clean["amount"] = float(clean["amount"])
    except (TypeError, ValueError):
        clean["amount"] = 0.0
    for field in FIELDS:
        if field != "amount":
            clean[field] = str(clean[field])
    return clean


class CsvStorage:
    def __init__(self, path: str = "expenses.csv"):
        self.path = Path(path)
        if not self.path.exists():
            with self.path.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(FIELDS)

    def add(self, row: dict) -> None:
        with self.path.open("a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writerow(_clean(row))

    def all(self) -> list[dict]:
        with self.path.open(newline="", encoding="utf-8") as f:
            return [_clean(r) for r in csv.DictReader(f)]

    def delete_last(self):
        rows = self.all()
        if not rows:
            return None
        last = rows.pop()
        with self.path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        return last


class SheetsStorage:
    def __init__(self, service_account_info: dict, sheet_id: str, tab: str = "Expenses"):
        import gspread  # only needed when you use Google Sheets

        client = gspread.service_account_from_dict(service_account_info)
        sheet = client.open_by_key(sheet_id)
        try:
            self.ws = sheet.worksheet(tab)
        except gspread.WorksheetNotFound:
            self.ws = sheet.add_worksheet(title=tab, rows=1000, cols=len(FIELDS))
        if not self.ws.row_values(1):  # empty sheet: add the header row
            self.ws.update(values=[FIELDS], range_name="A1")

    def add(self, row: dict) -> None:
        row = _clean(row)
        # RAW keeps dates as plain text (2026-11-30), which makes filtering reliable.
        self.ws.append_row([row[f] for f in FIELDS], value_input_option="RAW")

    def all(self) -> list[dict]:
        return [_clean(r) for r in self.ws.get_all_records()]

    def delete_last(self):
        values = self.ws.get_all_values()
        if len(values) <= 1:  # only the header row
            return None
        last = _clean(dict(zip(FIELDS, values[-1])))
        self.ws.delete_rows(len(values))
        return last
