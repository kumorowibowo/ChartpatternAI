# ============================================================
# File: resampler.py
# Deskripsi:
#   Modul untuk melakukan resampling data OHLCV dari timeframe kecil (M1)
#   ke timeframe lebih besar (M5, M15, H1, D1, dst.)
#   dengan agregasi standar (open=first, high=max, low=min, close=last).
#   (Bebas FutureWarning: 'T'/'H' → 'min'/'h')
# ============================================================

from __future__ import annotations
import logging
import pandas as pd

logger = logging.getLogger(__name__)

AGG_MAP = {
    "open": "first",
    "high": "max",
    "low": "min",
    "close": "last",
    "volume": "sum",
}

def resample_to_timeframes(df: pd.DataFrame, timeframes=("5T", "15T", "1H")) -> dict[str, pd.DataFrame]:
    """
    Resample data ke beberapa timeframe standar MetaTrader (M5, M15, H1, dst.)
    Output label tetap M5/M15/H1 seperti versi lama.
    Input ('5T','15T','1H') otomatis dinormalisasi ke ('5min','15min','1h')
    agar bebas FutureWarning di pandas>=2.2.
    """
    out: dict[str, pd.DataFrame] = {}
    for tf in timeframes:
        tf_fixed = (
            str(tf).replace("T", "min")
                   .replace("H", "h")
                   .replace("D", "d")
        )
        label = tf_fixed.upper().replace("MIN", "M").replace("H", "H")
        logger.info(f"Resampling ke timeframe: {label}")
        out[label] = df.resample(tf_fixed).agg(AGG_MAP).dropna(how="any")
    return out