# Report materials (Sara)

| File | Purpose |
| --- | --- |
| `sara_report_sections.md` | Draft of Data Understanding, 5 Vs, Business Insights and Design Considerations for the final report |
| `contributions_and_ai_use.md` | Draft contributions and AI-use text for the final submission |
| `make_charts.py` | Regenerates the three charts from `handoff/forecast_test.csv` |
| `PRESENTATION_SCRIPT.md` | Who says what in the 10–12 minute recording, and the demo plan |
| `charts/` | Chart PNGs used in the report |
| `architecture_final.mmd`, `architecture_final.png` | Final architecture diagram (Mermaid source and render). Re-render: `npx @mermaid-js/mermaid-cli -i report/architecture_final.mmd -o report/architecture_final.png -b white -s 3` |

Regenerate charts from the repo root:

```bash
python report/make_charts.py
```

All figures come from the verified held-out test export (`handoff/forecast_test.csv`). Overall MAE/RMSE match `handoff/FORECAST_HANDOFF.md`; by-series, weekday and bias figures are derived directly from that CSV by `make_charts.py` and the analysis in the draft.
