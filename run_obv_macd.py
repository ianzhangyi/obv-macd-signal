from __future__ import annotations

import argparse

from obv_macd_signal import run_obv_macd_job


def _parse_args():
    p = argparse.ArgumentParser(description="OBV MACD: fetch, compute, export CSV + plot")
    p.add_argument("--symbol", "-s", required=True, help="Ticker, e.g. NFLX")
    p.add_argument("--start", help="Start date YYYY-MM-DD (omit with --period)")
    p.add_argument("--end", help="End date YYYY-MM-DD (optional; yfinance end is exclusive)")
    p.add_argument("--period", default=None, help="yfinance period if --start not set (default: 1y)")
    p.add_argument("--interval", "-i", default="1d", help="Bar size: 1d, 1wk, 1mo")
    p.add_argument("--vwma-n", type=int, default=20, help="VWMA length on price chart")
    p.add_argument("--no-plot", action="store_true", help="Only write CSV (no charts)")
    p.add_argument(
        "--no-research-plot",
        action="store_true",
        help="Skip Close/tt1/ts research chart (still saves OBV-style plot unless --no-plot)",
    )
    p.add_argument("--quiet", "-q", action="store_true", help="Do not print table")
    return p.parse_args()


def main():
    args = _parse_args()
    if args.start is None and args.period is None:
        args.period = "1y"

    result = run_obv_macd_job(
        args.symbol,
        start=args.start,
        end=args.end,
        period=args.period,
        interval=args.interval,
        vwma_n=args.vwma_n,
        save_plot=not args.no_plot,
        save_research_plot=not args.no_plot and not args.no_research_plot,
        print_table=not args.quiet,
    )
    print(f"\nSaved csv to  {result['csv_path']}")
    if result.get("plot_path"):
        print(f"Saved plot to {result['plot_path']}")
    if result.get("research_plot_path"):
        print(f"Saved research plot to {result['research_plot_path']}")
    if result.get("price_signal_delta_plot_path"):
        print(f"Saved price/delta-ts plot to {result['price_signal_delta_plot_path']}")


if __name__ == "__main__":
    main()
