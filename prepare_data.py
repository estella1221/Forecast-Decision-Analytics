"""Prepare exact reporting and integration data from the frozen forecasting run."""
import csv, json, hashlib
from pathlib import Path
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'forecasting'
DATA=ROOT/'data'
DATA.mkdir(exist_ok=True)
def run():
    b=pd.read_csv(SOURCE/'outputs/monthly_forecast_snapshots.csv')
    f=pd.read_csv(SOURCE/'outputs/next_forecast.csv')
    a=pd.read_csv(SOURCE/'data/grocery_sales.csv')
    meta=json.loads((SOURCE/'outputs/run_summary.json').read_text())
    assert not b.duplicated(['origin','target','model']).any()
    assert len(b)==342 and len(a)==418 and len(f)==3
    b['ForecastKey']=b.apply(lambda r:f"USGROCERY_{r.origin[:7]}_{r.target[:7]}_{r.model.lower().replace(' ','-')}",axis=1)
    b['ErrorUSDMillions']=b.forecast-b.actual
    b['AbsErrorUSDMillions']=b.ErrorUSDMillions.abs()
    b['SquaredError']=b.ErrorUSDMillions**2
    b['ForecastVersion']=b.origin.str[:7]
    b['Unit']='USD Millions'
    b.to_csv(DATA/'Backtest.csv',index=False)
    a.to_csv(DATA/'Actuals.csv',index=False)
    f.to_csv(DATA/'FutureForecast.csv',index=False)
    # Operational review table holds ONLY the validation-selected model.
    sel=b[(b.model==meta['selected_model'])&(b.split=='holdout')]
    rows=[]
    for r in sel.itertuples():
        rows.append(dict(Title=r.ForecastKey,TargetMonth=r.target[:7],ForecastVersion=r.ForecastVersion,
            Model=r.model,OriginalRevenueUSDMillions=round(r.forecast,6),ActualRevenueUSDMillions=r.actual,
            Horizon=r.horizon,RecordType='Historical replay',Unit='USD Millions'))
    for r in f.itertuples():
        rows.append(dict(Title=f"USGROCERY_{r.forecast_version}_{r.target[:7]}_{r.model.lower().replace(' ','-')}",
            TargetMonth=r.target[:7],ForecastVersion=r.forecast_version,Model=r.model,
            OriginalRevenueUSDMillions=round(r.forecast,6),ActualRevenueUSDMillions=None,
            Horizon=r.horizon,RecordType='Forward forecast',Unit='USD Millions'))
    review=pd.DataFrame(rows)
    assert not review.Title.duplicated().any()
    review.to_csv(DATA/'RevenueForecasts.csv',index=False)
    # Separate scenario, not actual approval history: fixed +5% on historical replay only.
    scenarios=review.query("RecordType=='Historical replay'").copy()
    scenarios['AdjustedRevenueUSDMillions']=scenarios.OriginalRevenueUSDMillions*1.05
    scenarios['Scenario']='Synthetic +5% (not real approvals)'
    scenarios.to_csv(DATA/'AdjustmentScenario.csv',index=False)
    payload=dict(backtest=b.to_dict('records'),actuals=a.to_dict('records'),future=f.to_dict('records'),
        review=json.loads(review.to_json(orient='records')),scenario=scenarios.to_dict('records'),meta=meta)
    (DATA/'dashboard-data.json').write_text(json.dumps(payload,separators=(',',':'),allow_nan=False))
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(DATA.glob('*.csv')) if p.name != 'WorkflowDemo.csv'}
    (DATA/'manifest.json').write_text(json.dumps(manifest,indent=2))
    return payload
if __name__=='__main__':
    data=run();print(f"{len(data['backtest'])} scored forecast rows; {len(data['review'])} review records; {len(data['scenario'])} scenario rows")
