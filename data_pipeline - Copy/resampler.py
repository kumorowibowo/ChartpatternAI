# ============================================================
# File: resampler.py
# Deskripsi:
#   Modul untuk melakukan resampling data OHLCV dari timeframe kecil (M1)
#   ke timeframe lebih besar (M5, M15, H1, D1, dst.)
#   dengan agregasi standar (open=first, high=max, low=min, close=last).
#
# Standar timeframe mengikuti notasi MT5:
#   M1, M5, M15, M30, H1, H4, D1, W1, MN1, Y1
#
# Digunakan oleh:
#   run_pipeline.py
# ============================================================

from __future__ import annotations
import logging
import pandas as pd

TIMEFRAME_MAP = {
    "1T": "M1",
    "5T": "M5",
    "15T": "M15",
    "30T": "M30",
    "1H": "H1",
    "4H": "H4",
    "1D": "D1",
    "1W": "W1",
    "1M": "MN1",
    "1Y": "Y1",
}

AGG_MAP = {
    "open": "first",
    "high": "max",
    "low": "min",
    "close": "last",
    "volume": "sum",
}

def resample_to_timeframes(df: pd.DataFrame, timeframes=("5T", "15T", "1H")) -> dict[str, pd.DataFrame]:
    """Resample data ke beberapa timeframe (sesuai MT5 standard)."""
    out = {}
    for tf in timeframes:
        label = TIMEFRAME_MAP.get(tf, tf)
        logging.info(f"Resampling ke timeframe: {label}")
        out[label] = df.resample(tf).agg(AGG_MAP).dropna(how="any")
    return out
