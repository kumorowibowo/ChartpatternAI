# ============================================================
# File: data_loader.py
# Deskripsi:
#   Modul untuk memuat (load) data historis mentah dari file CSV
#   dan menyiapkannya menjadi DataFrame dengan kolom standar:
#   ['timestamp', 'open', 'high', 'low', 'close', 'volume']
#
# Fitur:
#   - Deteksi otomatis format Date + Timestamp (seperti XAUUSD_M1.csv)
#   - Normalisasi huruf kolom
#   - Konversi tipe numerik dan waktu
#   - Sorting & deduplikasi data
#
# Digunakan oleh:
#   run_pipeline.py (langkah pertama dalam data preparation)
# ============================================================

from __future__ import annotations
import logging
from dataclasses import dataclass
from typing import Optional
import pandas as pd

REQUIRED_COLUMNS = ["timestamp", "open", "high", "low", "close", "volume"]

@dataclass
class LoadConfig:
    filepath_or_buffer: str
    tz: Optional[str] = "UTC"
    parse_dates: bool = True
    downcast: bool = True


def _coerce_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Mengonversi kolom numerik agar efisien (float32)."""
    num_cols = [c for c in df.columns if c not in ["timestamp", "Date", "Timestamp"]]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce", downcast="float")
    return df


def _combine_date_time(df: pd.DataFrame) -> pd.DataFrame:
    """Gabungkan kolom Date dan Timestamp menjadi satu kolom timestamp."""
    if "Date" in df.columns and "Timestamp" in df.columns:
        try:
            df["timestamp"] = pd.to_datetime(df["Date"].astype(str) + " " + df["Timestamp"])
            df = df.drop(columns=["Date", "Timestamp"])
            logging.info("✅ Kolom Date + Timestamp digabung menjadi timestamp.")
        except Exception as e:
            raise ValueError(f"Gagal menggabungkan Date dan Timestamp: {e}")
    return df


def _ensure_columns(df: pd.DataFrame) -> None:
    """Pastikan kolom OHLCV lengkap dan sesuai standar."""
    df.columns = [c.lower() for c in df.columns]
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def _set_index(df: pd.DataFrame, tz: Optional[str]) -> pd.DataFrame:
    """Ubah kolom timestamp menjadi index bertipe datetime."""
    if not pd.api.types.is_datetime64_any_dtype(df["timestamp"]):
        df["timestamp"] = pd.to_datetime(df["timestamp"], utc=(tz == "UTC"))
    if tz and tz != "UTC":
        df["timestamp"] = df["timestamp"].dt.tz_convert(tz)
    df = df.sort_values("timestamp").drop_duplicates("timestamp")
    return df.set_index("timestamp", drop=True)


def read_csv_minute(config: LoadConfig) -> pd.DataFrame:
    """
    Membaca file CSV mentah dan mengembalikan DataFrame siap diproses.

    Format yang didukung:
    - Format standar: timestamp, open, high, low, close, volume
    - Format MT5 (Date + Timestamp terpisah)

    Returns
    -------
    pd.DataFrame : Data historis dengan index datetime (menit)
    """
    logging.info("Reading CSV: %s", config.filepath_or_buffer)
    df = pd.read_csv(config.filepath_or_buffer)

    df = _combine_date_time(df)
    df.columns = [c.lower() for c in df.columns]

    if config.downcast:
        df = _coerce_dtypes(df)
    _ensure_columns(df)

    if config.parse_dates:
        df = _set_index(df, tz=config.tz)

    df = df.dropna(subset=["open", "high", "low", "close"]).copy()

    logging.info("Loaded %d rows from %s", len(df), config.filepath_or_buffer)
    return df
