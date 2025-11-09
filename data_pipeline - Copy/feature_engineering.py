# ============================================================
# File: feature_engineering.py
# Deskripsi:
#   Modul untuk menambahkan fitur teknikal dasar ke data OHLCV.
#
# Fitur yang ditambahkan:
#   - ATR (Average True Range)
#   - RSI (Relative Strength Index)
#   - Candle Body Ratio
#   - Slope (kemiringan tren harga)
#
# Versi ini menampilkan progress log di setiap langkah fitur.
# ============================================================

from __future__ import annotations
import logging
import numpy as np
import pandas as pd
from ta.volatility import AverageTrueRange
from ta.momentum import RSIIndicator


def add_atr(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    logging.info(f"   ▶️ Menghitung ATR (window={window})...")
    atr = AverageTrueRange(df["high"], df["low"], df["close"], window)
    df[f"atr_{window}"] = atr.average_true_range()
    logging.info(f"   ✅ ATR selesai ditambahkan ({len(df):,} bar).")
    return df


def add_rsi(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    logging.info(f"   ▶️ Menghitung RSI (window={window})...")
    rsi = RSIIndicator(df["close"], window)
    df[f"rsi_{window}"] = rsi.rsi()
    logging.info("   ✅ RSI selesai ditambahkan.")
    return df


def add_candle_body_ratio(df: pd.DataFrame) -> pd.DataFrame:
    logging.info("   ▶️ Menghitung candle body ratio...")
    body = (df["close"] - df["open"]).abs()
    rng = (df["high"] - df["low"]).abs().replace(0, np.nan)
    df["candle_body_ratio"] = body / rng
    logging.info("   ✅ Candle body ratio selesai ditambahkan.")
    return df


def add_slope(df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
    logging.info(f"   ▶️ Menghitung slope (window={window})... (proses ini agak lama)")
    x = np.arange(len(df))

    def slope(i):
        if i < window - 1:
            return np.nan
        xx = x[i - window + 1:i + 1]
        yy = df["close"].iloc[i - window + 1:i + 1]
        a = np.polyfit(xx, yy, 1)[0]
        std = np.std(yy)
        return a / std if std > 0 else np.nan

    df[f"slope_{window}"] = [slope(i) for i in range(len(df))]
    logging.info("   ✅ Slope selesai ditambahkan.")
    return df


def add_basic_features(df: pd.DataFrame) -> pd.DataFrame:
    """Tambahkan seluruh fitur teknikal dasar ke DataFrame dengan progress log."""
    logging.info("🧠 Memulai perhitungan fitur teknikal...")
    df = add_atr(df)
    df = add_rsi(df)
    df = add_candle_body_ratio(df)
    df = add_slope(df)
    logging.info("🎯 Semua fitur teknikal berhasil ditambahkan.")
    return df
