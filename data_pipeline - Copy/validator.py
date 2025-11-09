# ============================================================
# File: validator.py
# Deskripsi:
#   Modul untuk melakukan validasi integritas data historis.
#   Mengecek duplikasi, missing bars, harga negatif, volume negatif,
#   dan spread nol (high == low).
#
#   Update: kompatibel dengan Pandas terbaru (freq 'T' diganti 'min')
#   Update: format laporan validasi dibuat lebih informatif & rapi.
# ============================================================

from __future__ import annotations
import logging
from dataclasses import dataclass
import pandas as pd

@dataclass
class ValidationReport:
    total_rows: int
    start: pd.Timestamp
    end: pd.Timestamp
    freq: str
    missing_bars: int
    duplicate_index: int
    negative_prices: int
    negative_volume: int
    zero_highlow_spread: int


def detect_missing_bars(df: pd.DataFrame, freq: str = "1min") -> int:
    """Hitung jumlah bar yang hilang berdasarkan frekuensi waktu (aman untuk semua versi Pandas)."""
    if "T" in freq:
        freq = freq.replace("T", "min")
    full_range = pd.date_range(df.index[0], df.index[-1], freq=freq)
    return int(len(full_range.difference(df.index)))


def validate_ohlcv(df: pd.DataFrame, freq: str = "1min", symbol: str = "XAUUSD") -> ValidationReport:
    """Validasi data OHLCV dan tampilkan laporan yang rapi di log."""
    dup = int(df.index.duplicated().sum())
    missing = detect_missing_bars(df, freq)
    neg_price = int(((df[["open", "high", "low", "close"]] <= 0).any(axis=1)).sum())
    neg_vol = int((df["volume"] < 0).sum())
    zero_spread = int((df["high"] - df["low"] == 0).sum())

    report = ValidationReport(
        total_rows=len(df),
        start=df.index.min(),
        end=df.index.max(),
        freq=freq,
        missing_bars=missing,
        duplicate_index=dup,
        negative_prices=neg_price,
        negative_volume=neg_vol,
        zero_highlow_spread=zero_spread,
    )

    # === Format output log lebih informatif ===
    logging.info("=== VALIDATION REPORT ===")
    logging.info(f"Symbol          : {symbol}")
    logging.info(f"Total Rows      : {report.total_rows:,}")
    logging.info(f"Time Range      : {report.start} → {report.end}")
    logging.info(f"Frequency       : {report.freq}")
    logging.info(f"Missing Bars    : {report.missing_bars:,}")
    logging.info(f"Duplicate Index : {report.duplicate_index:,}")
    logging.info(f"Negative Prices : {report.negative_prices:,}")
    logging.info(f"Negative Volume : {report.negative_volume:,}")
    logging.info(f"Zero High-Low   : {report.zero_highlow_spread:,}")
    logging.info("==========================")

    return report
