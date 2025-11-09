# ============================================================
# File: feature_engineering.py
# Deskripsi:
#   Modul fitur teknikal dasar untuk ChartPatternAI:
#   - ATR(14), RSI(14)
#   - candle body ratio
#   - slope (regresi linear rolling, vektoris & sangat cepat)
#
# Catatan:
#   Implementasi slope dioptimalkan dengan rumus regresi linear
#   menggunakan cumulative sums (tanpa rolling.apply/polyfit),
#   sehingga skala jutaan bar tetap cepat.
# ============================================================

from __future__ import annotations
import logging
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# ------------------------------------------------------------
# Fitur: ATR
# ------------------------------------------------------------
def add_atr(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    logger.info(f"   ▶️ Menghitung ATR (window={window})...")
    high = df["high"]
    low = df["low"]
    close = df["close"]

    prev_close = close.shift(1)
    tr1 = (high - low).abs()
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    atr = tr.rolling(window=window, min_periods=window).mean()
    df["atr"] = atr.astype("float32")
    logger.info(f"   ✅ ATR selesai ditambahkan ({len(df):,} bar).")
    return df

# ------------------------------------------------------------
# Fitur: RSI
# ------------------------------------------------------------
def add_rsi(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    logger.info(f"   ▶️ Menghitung RSI (window={window})...")
    delta = df["close"].diff()

    gain = delta.clip(lower=0)
    loss = (-delta).clip(lower=0)

    # Wilder’s smoothing (EMA dengan alpha = 1/window)
    avg_gain = gain.ewm(alpha=1/window, adjust=False, min_periods=window).mean()
    avg_loss = loss.ewm(alpha=1/window, adjust=False, min_periods=window).mean()

    rs = avg_gain / (avg_loss.replace(0, np.nan))
    rsi = 100 - (100 / (1 + rs))
    df["rsi"] = rsi.astype("float32")
    logger.info(f"   ✅ RSI selesai ditambahkan.")
    return df

# ------------------------------------------------------------
# Fitur: Candle Body Ratio
# ------------------------------------------------------------
def add_candle_body_ratio(df: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"   ▶️ Menghitung candle body ratio...")
    body = (df["close"] - df["open"]).abs()
    rng = (df["high"] - df["low"]).replace(0, np.nan)
    ratio = (body / rng).clip(upper=10)  # guard overflow bila rng sangat kecil
    df["candle_body_ratio"] = ratio.astype("float32")
    logger.info(f"   ✅ Candle body ratio selesai ditambahkan.")
    return df

# ------------------------------------------------------------
# Fitur: Slope (Regresi Linear Rolling, Vektoris)
# ------------------------------------------------------------
def _rolling_linear_slope(y: pd.Series, window: int) -> pd.Series:
    """
    Hitung slope regresi linear pada jendela berjalan (rolling)
    untuk deret y, dengan x = 0..(n-1) tiap jendela.

    Rumus:
      slope = [ n*Σ(xy) - Σx*Σy ] / [ n*Σ(x²) - (Σx)² ],
    dengan Σx, Σx² konstan untuk window tetap.
    Σ(xy) dihitung cepat via cumsum terhadap t global:
      Σ(y * (j - s)) = Σ(y*j) - s*Σ(y),
    di mana s = start index jendela.

    Kompleksitas: O(N), tanpa loop Python per-window.
    """
    n = int(window)
    if n <= 1:
        return pd.Series(np.nan, index=y.index, dtype="float32")

    arr = y.to_numpy(dtype="float64", na_value=np.nan)
    idx = np.arange(len(arr), dtype="float64")

    # Ganti NaN dengan 0 untuk cumsum; track masker valid agar hasil window yang
    # mengandung NaN tetap NaN (min_periods=window)
    valid = ~np.isnan(arr)
    arr_z = np.where(valid, arr, 0.0)

    csum_y = np.cumsum(arr_z)
    csum_yj = np.cumsum(arr_z * idx)

    # rolling sums pakai perbedaan cumsum
    # sum over window [i-n+1, i]
    sum_y = csum_y[n-1:] - np.r_[0.0, csum_y[:-n]]
    sum_yj = csum_yj[n-1:] - np.r_[0.0, csum_yj[:-n]]

    # banyaknya nilai valid di window; jika < n → hasil NaN
    valid_int = valid.astype(np.int64)
    csum_v = np.cumsum(valid_int)
    cnt = csum_v[n-1:] - np.r_[0, csum_v[:-n]]
    full_win_mask = (cnt == n)

    # konstanta Σx, Σx² untuk x=0..(n-1)
    Sx = n * (n - 1) / 2.0
    Sx2 = n * (n - 1) * (2 * n - 1) / 6.0
    den = n * Sx2 - Sx * Sx

    # start index tiap window
    s = np.arange(len(arr) - n + 1, dtype="float64")

    # Σ(xy) per window = Σ(y*j) - s*Σ(y)
    sum_xy = sum_yj - s * sum_y

    slope = (n * sum_xy - Sx * sum_y) / den

    out = np.full(len(arr), np.nan, dtype="float64")
    out[n-1:] = np.where(full_win_mask, slope, np.nan)
    return pd.Series(out, index=y.index, dtype="float32")


def add_slope(df: pd.DataFrame, window: int = 20, price_col: str = "close") -> pd.DataFrame:
    logger.info(f"   ▶️ Menghitung slope (window={window})... (dipercepat)")
    df["slope"] = _rolling_linear_slope(df[price_col], window=window)
    logger.info(f"   ✅ Slope selesai ditambahkan.")
    return df

# ------------------------------------------------------------
# API utama
# ------------------------------------------------------------
def add_basic_features(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("🧠 Memulai perhitungan fitur teknikal...")
    df = add_atr(df, window=14)
    df = add_rsi(df, window=14)
    df = add_candle_body_ratio(df)
    df = add_slope(df, window=20, price_col="close")
    return df