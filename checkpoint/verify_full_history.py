"""Reproduce the checkpoint's full-history totals and validation baseline."""
import csv
import math
import sys
from pathlib import Path

root = Path(sys.argv[1])
with (root / "calendar.csv").open(newline="", encoding="utf-8-sig") as stream:
    dates = {row["d"]: row["date"] for row in csv.DictReader(stream)}

series = {}
with (root / "sales_train_evaluation.csv").open(newline="", encoding="utf-8-sig") as stream:
    reader = csv.DictReader(stream)
    days = [key for key in reader.fieldnames if key.startswith("d_")]
    for row in reader:
        if row["cat_id"] == "FOODS" and row["store_id"] in ("CA_1", "TX_1"):
            key = row["store_id"], row["dept_id"]
            totals = series.setdefault(key, [0] * len(days))
            for i, day in enumerate(days):
                totals[i] += int(row[day])

start = next(i for i, day in enumerate(days) if dates[day] == "2016-03-28")
end = next(i for i, day in enumerate(days) if dates[day] == "2016-04-24") + 1
errors = [values[i - 7] - values[i] for values in series.values() for i in range(start, end)]
print(f"Daily totals: {len(series) * len(days):,}")
print(f"Units: {sum(map(sum, series.values())):,}")
print(f"Validation forecasts: {len(errors)}")
print(f"MAE: {sum(map(abs, errors)) / len(errors):.2f}")
print(f"RMSE: {math.sqrt(sum(e * e for e in errors) / len(errors)):.2f}")
