# Report materials (Sara)

| File | Purpose |
| --- | --- |
| `sara_report_sections.md` | Draft of Data Understanding, 5 Vs, Business Insights and Design Considerations for the final report |
| `contributions_and_ai_use.md` | Draft contributions and AI-use text for the final submission |
| `make_charts.py` | Regenerates the three charts from `handoff/forecast_test.csv` |
| `charts/` | Chart PNGs used in the report |

Regenerate charts from the repo root:

```bash
python report/make_charts.py
```

All figures come from the verified held-out test export (`handoff/forecast_test.csv`). Overall MAE/RMSE match `handoff/FORECAST_HANDOFF.md`; by-series, weekday and bias figures are derived directly from that CSV by `make_charts.py` and the analysis in the draft.
