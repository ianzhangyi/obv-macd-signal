from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pandas as pd

from obv_macd_signal.research_plot import save_signal_research_plot_from_csv


TARGET_DAYS = 365 * 3
ZSCORE_WINDOW = 63


@dataclass
class Candidate:
    path: Path
    symbol: str
    start: datetime
    end: datetime
    span_days: int


def parse_candidate(path: Path) -> Candidate | None:
    # Expected: SYMBOL_1d_YYYYMMDD_YYYYMMDD_obv_macd_data.csv
    parts = path.stem.split("_")
    if len(parts) < 5:
        return None
    symbol = parts[0].upper()
    try:
        start = datetime.strptime(parts[2], "%Y%m%d")
        end = datetime.strptime(parts[3], "%Y%m%d")
    except Exception:
        return None
    span_days = (end - start).days
    return Candidate(path=path, symbol=symbol, start=start, end=end, span_days=span_days)


def pick_three_year_file(paths: list[Path]) -> Candidate | None:
    cands = [c for p in paths if (c := parse_candidate(p)) is not None]
    if not cands:
        return None
    # Prefer closest to 3y, then latest end date.
    cands.sort(key=lambda c: (abs(c.span_days - TARGET_DAYS), -int(c.end.timestamp())))
    return cands[0]


def build_plot(csv_path: Path, out_path: Path, z_window: int = ZSCORE_WINDOW) -> None:
    save_signal_research_plot_from_csv(csv_path, out_path, z_window=z_window)


def main() -> None:
    root = Path(__file__).resolve().parent
    results_root = root / "results"
    if not results_root.exists():
        raise FileNotFoundError(f"results folder not found: {results_root}")

    total = 0
    generated = 0
    for symbol_dir in sorted(p for p in results_root.iterdir() if p.is_dir()):
        csv_files = sorted(symbol_dir.glob("*_obv_macd_data.csv"))
        if not csv_files:
            continue
        total += 1
        chosen = pick_three_year_file(csv_files)
        if chosen is None:
            continue
        out_name = f"{chosen.path.stem}_signal_research_plot.png"
        out_path = symbol_dir / out_name
        build_plot(chosen.path, out_path)
        generated += 1
        print(f"[OK] {symbol_dir.name}: {chosen.path.name} -> {out_name}")

    print(f"\nDone. generated={generated}, symbols_seen={total}")


if __name__ == "__main__":
    main()
