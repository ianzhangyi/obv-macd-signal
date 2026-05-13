# obv-macd-signal

Signal generation repo for OBV-MACD (`tt1`) on US stocks.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
```

## Generate signal CSV

```powershell
.\.venv\Scripts\python.exe run_obv_macd.py --symbol AAPL --period 1y --interval 1d --no-plot
```

Default run (omit `--no-plot`) writes **CSV plus two charts** for the same fetched date range—no separate research-plot pipeline required:

- `results/<SYMBOL>/<SYMBOL>_<interval>_<start>_<end>_obv_macd_plot.png` — price + VWMA + OBV turn markers; `b5`; `ts`
- `results/<SYMBOL>/<SYMBOL>_<interval>_<start>_<end>_obv_macd_data_signal_research_plot.png` — **Close + `tt1` + `ts`** (same layout as `generate_signal_research_plots.py`)
- `results/<SYMBOL>/<SYMBOL>_<interval>_<start>_<end>_price_signal_delta.png` — **two subplots**: Close and **Δts** (day-over-day change in trend signal)

Use `--no-research-plot` to skip the 3-panel Close/tt1/ts research chart (OBV-style chart and **price/Δts** two-panel figure are still saved). `generate_signal_research_plots.py` remains useful to batch-regenerate research plots from existing CSVs.

Output CSV format:
- columns: `Date,b5,tt1,ts,Open,High,Low,Close,Volume` — `ts` is the trend signal (rolling z-score of `tt1`, default window 63); downstream “signal” refers to `ts`.
- path: `results/<SYMBOL>/<SYMBOL>_<interval>_<start>_<end>_obv_macd_data.csv`
