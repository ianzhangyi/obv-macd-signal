"""Price + tt1 + ts (trend signal) figure — shared by job and batch plot script."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _ensure_ts(df: pd.DataFrame, z_window: int) -> pd.DataFrame:
    out = df.copy()
    if "ts" not in out.columns:
        roll_mean = out["tt1"].rolling(z_window, min_periods=z_window).mean()
        roll_std = out["tt1"].rolling(z_window, min_periods=z_window).std(ddof=0).replace(0, np.nan)
        out["ts"] = (out["tt1"] - roll_mean) / roll_std
    return out


def save_signal_research_plot(
    df: pd.DataFrame,
    symbol: str,
    out_path: Path,
) -> None:
    """df: DatetimeIndex, columns Close, tt1, ts."""
    need = {"Close", "tt1", "ts"}
    miss = need - set(df.columns)
    if miss:
        raise ValueError(f"save_signal_research_plot missing columns: {sorted(miss)}")

    plot_df = df[list(need)].copy()
    plot_df = plot_df.sort_index()

    fig, (ax1, ax2, ax3) = plt.subplots(
        3, 1, figsize=(12, 9), sharex=True, height_ratios=[1.2, 1, 1]
    )

    ax1.plot(plot_df.index, plot_df["Close"], color="black", linewidth=1.1)
    ax1.set_title(f"{symbol} Price / tt1 / ts (trend signal)")
    ax1.set_ylabel("Close")
    ax1.grid(alpha=0.3)

    ax2.plot(plot_df.index, plot_df["tt1"], color="navy", linewidth=1.1, label="tt1")
    ax2.axhline(0, color="gray", linewidth=1)
    ax2.set_ylabel("tt1")
    ax2.grid(alpha=0.3)
    ax2.legend(loc="upper left")

    ax3.plot(plot_df.index, plot_df["ts"], color="darkorange", linewidth=1.1, label="ts (trend signal)")
    ax3.axhline(0, color="gray", linewidth=1)
    ax3.axhline(1, color="lightgray", linewidth=1, linestyle="--")
    ax3.axhline(-1, color="lightgray", linewidth=1, linestyle="--")
    ax3.axhline(2, color="lightgray", linewidth=1, linestyle=":")
    ax3.axhline(-2, color="lightgray", linewidth=1, linestyle=":")
    ax3.set_ylabel("ts")
    ax3.set_xlabel("Date")
    ax3.grid(alpha=0.3)
    ax3.legend(loc="upper left")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_price_signal_delta_plot(
    df: pd.DataFrame,
    symbol: str,
    out_path: Path,
) -> None:
    """Two subplots: Close (price); Δts = ts[t] − ts[t−1] (trend signal day-over-day change)."""
    need = {"Close", "ts"}
    miss = need - set(df.columns)
    if miss:
        raise ValueError(f"save_price_signal_delta_plot missing columns: {sorted(miss)}")

    plot_df = df[list(need)].copy().sort_index()
    dts = plot_df["ts"].diff()

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12, 7), sharex=True, gridspec_kw={"height_ratios": [1.25, 1]}
    )
    ax1.plot(plot_df.index, plot_df["Close"], color="black", linewidth=1.05)
    ax1.set_ylabel("Close")
    ax1.set_title(f"{symbol} — price & Δts (signal change)")
    ax1.grid(alpha=0.3)

    ax2.plot(plot_df.index, dts, color="darkorange", linewidth=1.0, label="Δts")
    ax2.axhline(0, color="gray", linewidth=1)
    ax2.set_ylabel("Δts (ts[t] − ts[t−1])")
    ax2.set_xlabel("Date")
    ax2.grid(alpha=0.3)
    ax2.legend(loc="upper left")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_signal_research_plot_from_csv(
    csv_path: Path,
    out_path: Path,
    *,
    z_window: int = 63,
) -> None:
    raw = pd.read_csv(csv_path)
    required = {"Date", "Close", "tt1"}
    miss = required - set(raw.columns)
    if miss:
        raise ValueError(f"{csv_path} missing columns: {sorted(miss)}")

    cols = ["Date", "Close", "tt1"]
    if "ts" in raw.columns:
        cols.append("ts")
    frame = raw[cols].copy()
    frame["Date"] = pd.to_datetime(frame["Date"])
    frame = frame.sort_values("Date").set_index("Date")
    frame = _ensure_ts(frame, z_window)

    symbol = csv_path.stem.split("_")[0].upper()
    save_signal_research_plot(frame, symbol, out_path)
