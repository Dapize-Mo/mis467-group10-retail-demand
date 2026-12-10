# Contributions and AI use (draft for final submission)

## Contributions
- **Oladapo Olaniyan:** [confirm] Spark data preparation, forecasting model and validation, held-out test export, forecast handoff.
- **Alex Okano:** [confirm] Curated data in S3, Glue/Athena tables and SQL queries, DynamoDB forecast lookup and comparison.
- **Sara Khandelwal:** Joined Dec 4, 2026. Drafted the data understanding, 5 Vs, business insights and design considerations sections; produced the report charts (`report/make_charts.py`); assembled the final report. [add anything else you did]

## AI use statement (Sara's portion)
Claude (Anthropic) helped me draft the report sections above, write the chart script, and compute error breakdowns (by store/department, weekday and horizon) from `handoff/forecast_test.csv`. Key prompts: asking what my part of the project was, and asking Claude to draft the dataset, 5 Vs, design considerations, charts and business insights sections from the repository files and course project requirements. [Sara: describe how you checked it, for example re-running `report/make_charts.py`, confirming the figures against `FORECAST_HANDOFF.md`, and rewriting parts in your own words. Merge this with the team's existing AI Use Statement.]
