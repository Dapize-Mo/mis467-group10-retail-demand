"""Regenerate the report charts from the verified held-out test forecasts.

Usage (from the repo root):
    python report/make_charts.py

Input : handoff/forecast_test.csv  (168 verified held-out forecasts)
Output: report/charts/chart1_error_by_series.png
        report/charts/chart2_weekday_demand.png
        report/charts/chart3_error_by_horizon.png
Requires: pandas, numpy, matplotlib
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "report" / "charts"
OUT.mkdir(parents=True, exist_ok=True)

d = pd.read_csv(ROOT / "handoff" / "forecast_test.csv", parse_dates=["target_date"])
d["base_err"] = (d.actual_units - d.baseline_units).abs()
d["model_err"] = (d.actual_units - d.model_units).abs()

GREY, BLUE = "#9aa5b1", "#1f6feb"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

# Chart 1: MAE by store/department
g = d.groupby(["store_id", "dept_id"])[["base_err", "model_err"]].mean()
labels = [f"{s}\n{p}" for s, p in g.index]
x, w = np.arange(len(g)), 0.38
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(x - w / 2, g.base_err, w, label="Prior-week baseline", color=GREY)
ax.bar(x + w / 2, g.model_err, w, label="Spark MLlib", color=BLUE)
for i, (b, m) in enumerate(zip(g.base_err, g.model_err)):
    ax.text(i - w / 2, b + 3, f"{b:.0f}", ha="center", fontsize=9)
    ax.text(i + w / 2, m + 3, f"{m:.0f}", ha="center", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(labels)
ax.set_ylabel("Mean absolute error (units/day)")
ax.set_title("Held-out test: forecast error by store and department")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(OUT / "chart1_error_by_series.png", dpi=200); plt.close(fig)

# Chart 2: average daily units by weekday (all six series combined)
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
tot = d.groupby("target_date").actual_units.sum()
tot.index = tot.index.day_name()
by_day = tot.groupby(level=0).mean().reindex(order)
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar([o[:3] for o in order], by_day,
       color=[BLUE if o in ("Saturday", "Sunday") else GREY for o in order])
for i, v in enumerate(by_day):
    ax.text(i, v + 40, f"{v:,.0f}", ha="center", fontsize=9)
ax.set_ylabel("Units sold per day (all 6 series)")
ax.set_title("Weekend demand is highest (Apr 25 - May 22, 2016)")
fig.tight_layout(); fig.savefig(OUT / "chart2_weekday_demand.png", dpi=200); plt.close(fig)

# Chart 3: MAE by forecast horizon
h = d.groupby("horizon_day")[["base_err", "model_err"]].mean()
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(h.index, h.base_err, marker="o", color=GREY, label="Prior-week baseline")
ax.plot(h.index, h.model_err, marker="o", color=BLUE, label="Spark MLlib")
ax.set_xlabel("Forecast horizon (days ahead)")
ax.set_ylabel("Mean absolute error (units/day)")
ax.set_title("Held-out test: error by forecast horizon")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(OUT / "chart3_error_by_horizon.png", dpi=200); plt.close(fig)

print("MAE baseline/model:", round(d.base_err.mean(), 2), round(d.model_err.mean(), 2))
print("Charts written to", OUT)
