import csv
import statistics
from pathlib import Path

FOLDER = Path(__file__).with_name("sandbox")


def analyse_csv(filename):
    """Summarise a CSV file found in the sandbox folder."""
    name = Path(filename).name
    matches = sorted(FOLDER.rglob(name)) if name.lower().endswith(".csv") else []
    if not matches:
        return f"No CSV file named {name} in the sandbox folder."
    with matches[0].open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        return "The file has no data rows."
    lines = [f"Rows: {len(rows)}"]
    for column in rows[0]:
        values = [row[column].strip() for row in rows if row[column]]
        try:
            numbers = [float(v) for v in values]
            lines.append(f"{column}: min {min(numbers):g}, max {max(numbers):g}, "
                         f"average {statistics.mean(numbers):.2f}")
        except ValueError:
            lines.append(f"{column}: {len(set(values))} different text values")
    return "\n".join(lines)
