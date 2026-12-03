"""Check the Group 10 forecast export before reporting its metrics."""

import argparse
import csv
from datetime import date, timedelta
from itertools import product
import math

STORES = ("CA_1", "TX_1")
DEPARTMENTS = ("FOODS_1", "FOODS_2", "FOODS_3")
FIRST_ISSUE = {"validation": date(2016, 3, 27), "test": date(2016, 4, 24)}
COLUMNS = (
    "store_id", "dept_id", "forecast_date", "target_date", "horizon_day",
    "actual_units", "baseline_units", "model_units",
)


def verify(stream, split):
    first_issue = FIRST_ISSUE[split]
    issue_dates = [first_issue + timedelta(weeks=i) for i in range(4)]
    expected = set(product(STORES, DEPARTMENTS, issue_dates, range(1, 8)))
    reader = csv.DictReader(stream)
    if not set(COLUMNS).issubset(reader.fieldnames or []):
        raise ValueError("The CSV is missing required forecast evaluation columns.")
    seen = set()
    baseline_errors = []
    model_errors = []
    for line, row in enumerate(reader, start=2):
        issue = date.fromisoformat(row["forecast_date"])
        target = date.fromisoformat(row["target_date"])
        horizon = int(row["horizon_day"])
        key = row["store_id"], row["dept_id"], issue, horizon
        if key not in expected or key in seen:
            raise ValueError(f"Line {line}: unexpected or duplicate forecast key {key}.")
        if target != issue + timedelta(days=horizon):
            raise ValueError(f"Line {line}: target date does not match the horizon.")
        actual, baseline, model = (float(row[name]) for name in COLUMNS[-3:])
        if not all(math.isfinite(value) for value in (actual, baseline, model)):
            raise ValueError(f"Line {line}: non-finite actual or forecast.")
        if actual < 0 or baseline < 0:
            raise ValueError(f"Line {line}: negative actual or prior-week units.")
        seen.add(key)
        baseline_errors.append(baseline - actual)
        model_errors.append(model - actual)
    if missing := expected - seen:
        raise ValueError(f"Missing {len(missing)} forecasts. First missing key: {min(missing)}.")
    return baseline_errors, model_errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    parser.add_argument("--split", choices=FIRST_ISSUE, required=True)
    args = parser.parse_args()
    try:
        with open(args.csv_path, encoding="utf-8-sig", newline="") as stream:
            baseline, model = verify(stream, args.split)
    except (OSError, TypeError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.split}: {len(baseline)} paired forecasts")
    for label, errors in (("Prior-week baseline", baseline), ("Spark MLlib", model)):
        mae = math.fsum(abs(error) for error in errors) / len(errors)
        rmse = math.sqrt(math.fsum(error ** 2 for error in errors) / len(errors))
        print(f"{label}: MAE {mae:.2f} units, RMSE {rmse:.2f} units")


if __name__ == "__main__":
    main()
