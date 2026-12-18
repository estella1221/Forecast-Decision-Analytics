# Forecast Decision Analytics

Independent portfolio project | Forecasting analytics · Python · Power Query · DAX · SharePoint integration design

Interactive reporting over the frozen results of a six-model monthly grocery sales forecasting experiment. The dashboard supports decision analysis and reproducibility, not live business operation.

**Dashboard:** [Open the standalone HTML file](index.html) (download and open in your browser, or serve the repository through GitHub Pages when configured).

## Portfolio evidence

| Metric | Value |
|---|---:|
| Historical observations | 418 |
| Forecasting models | 6 |
| Out-of-sample prediction records | 342 |
| Forecast origins | 19 |
| Forecast horizons | 1–3 months |
| Model-generated review records | 15 |

### Dashboard features
- Filter validation/holdout results by model, forecast horizon and issue version.
- Compare MAE, RMSE, WAPE, signed bias and actual versus predicted revenue.
- Compare model accuracy and one-, two-, three-month horizon performance.
- Review three forward-forecast snapshots and a synthetic +5% adjustment sensitivity experiment.
- Inspect forecast versions and exportable data. The dashboard is a standalone HTML page with embedded frozen data; approvals are not streamed live.

### Key findings

| Model | Validation WAPE | Holdout WAPE |
|---|---:|---:|
| Naive | 4.35% | 3.07% |
| Seasonal naive | 3.80% | 1.31% |
| Holt-Winters | 1.20% | 1.40% |
| SARIMA | 1.77% | 1.09% |
| Gradient boosting | 1.21% | 1.01% |
| XGBoost | 1.45% | 1.04% |

Holt-Winters was selected on validation performance, while gradient boosting achieved the lowest holdout WAPE. The small holdout is not proof of model superiority. A uniform hypothetical +5% adjustment increased the selected model's holdout WAPE from 1.40% to 5.77%; this is not measured impact of real business decisions. Empirical interval coverage was 58.3%, indicating undercoverage.

## Architecture

```mermaid
flowchart LR
  A[Public FRED grocery sales] --> B[Python forecasting]
  B --> C[Frozen forecast snapshots]
  C --> D[Interactive analytics]
  C --> E[SharePoint revenue import]
  E -. planned .-> F[Revenue-specific Power Apps and approval flow]
  C -. prepared .-> G[Power Query and DAX]
```

## Run and reproduce

1. Download or clone this repository. Open `index.html` locally (no server or external dependencies required).
2. Run `python -m unittest discover -s tests -v` (Python 3.9+; no extra packages needed) to verify the frozen inputs and local review engine.
3. Run `python bi/build_dashboard.py` to rebuild the standalone dashboard from the frozen JSON.
4. To regenerate reporting tables from the included forecasting snapshots, install `requirements.txt` and run `python prepare_data.py`, then rebuild the dashboard. Exact CSV digests may depend on library versions; check the regenerated manifest and reconcile metrics.
5. To retrain the models from scratch, use the linked original forecasting project.

## Implementation assets

| Path | Purpose |
|---|---|
| [index.html](index.html) | Standalone interactive dashboard, fully embedded data |
| [bi/dashboard-template.html](bi/dashboard-template.html) | Dashboard source template |
| [bi/BUILD_POWER_BI.md](bi/BUILD_POWER_BI.md) | Power BI report configuration guide |
| [bi/Measures.dax](bi/Measures.dax) | Prepared DAX measures |
| [bi/PowerQuery.m](bi/PowerQuery.m) | Prepared Power Query M queries |
| [data/](data/) | Backtests, actuals, future snapshots, revenue review records and synthetic scenario |
| [prepare_data.py](prepare_data.py) | Reporting data transformations |
| [research/LITERATURE_REVIEW.md](research/LITERATURE_REVIEW.md) | Focused forecasting research review |
| [workflow/](workflow/) | Local workflow simulator and Microsoft deployment design |
| [tests/results.txt](tests/results.txt) | Recorded automated integration test results |

## Implementation status and limitations

- Interactive HTML dashboard: implemented; not a native Power BI report.
- Power BI: M/DAX assets and report instructions prepared, not executed in Power BI because service access was restricted. No .pbix file or service publication is claimed.
- SharePoint: 15 revenue snapshots manually imported into a separate authorized list; no live refresh or app connection. Future actuals were represented as zero placeholders by the import, so filter by record type and treat them as missing, not observed zero revenue.
- Power Apps: original inventory prototype uses synthetic units; the revenue-specific app extension remains planned.
- Power Automate: deployment design, not live. Local approval decisions are simulated only.
- Data: U.S. Census Bureau FRED series MRTSSM4451USN, monthly nominal national sales (USD millions), Jan 1992–Oct 2026. Sales are a proxy for demand, not unit quantities. See [source notes](forecasting/data/SOURCE.md). No confidential business data or live partner deployment.

## Related repositories
- [Retail Demand Forecasting](https://github.com/estella1221/Retail-Demand-Forecasting) — statistical and machine-learning forecasting, experimental design, research report.
- [Forecast Review & Approval System](https://github.com/estella1221/Forecast-Review-Approval-System) — SharePoint schemas, Power Apps prototype documentation and local approval simulator.
