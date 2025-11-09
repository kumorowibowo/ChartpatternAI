# ============================================================
# File: post_validator.py
# Deskripsi:
#   Modul untuk menganalisis kualitas data hasil pipeline.
#   Kini dilengkapi deteksi anomali otomatis.
#
# Fungsi Utama:
#   - Membaca semua file CSV hasil pipeline
#   - Menghitung statistik mean ATR, RSI, volume, dsb.
#   - Menandai file yang mengandung anomali data
#   - Menyimpan hasil ke data_quality_report.csv
#
# Dapat dijalankan langsung:
#   python -m data_pipeline.post_validator
# ============================================================

from pathlib import Path
import logging
import pandas as pd
import numpy as np
import glob
import os
import time

# === Konfigurasi ===
PAIR = "XAUUSD"  # ubah sesuai pair lain jika diperlukan
BASE_DIR = Path(fr"C:\ChartPatternAI\cleaned_data\{PAIR}")
OUTPUT_REPORT = BASE_DIR / "data_quality_report.csv"
LOG_PATH = Path("logs") / f"{PAIR}_post_validation.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

# ============================================================
#  Fungsi Analisis
# ============================================================

def analyze_file(path: Path) -> dict:
    """Analisis statistik dan deteksi anomali untuk satu file."""
    try:
        df = pd.read_csv(path)
        numeric_cols = [c for c in df.columns if df[c].dtype != "O"]

        # --- Statistik dasar ---
        stats = {
            "file": path.name,
            "rows": len(df),
            "start": df["timestamp"].min() if "timestamp" in df.columns else None,
            "end": df["timestamp"].max() if "timestamp" in df.columns else None,
            "open_min": df["open"].min(),
            "open_max": df["open"].max(),
            "volume_mean": df["volume"].mean(),
            "ATR_mean": df["atr_14"].mean() if "atr_14" in df.columns else np.nan,
            "RSI_mean": df["rsi_14"].mean() if "rsi_14" in df.columns else np.nan,
            "BodyRatio_mean": df["candle_body_ratio"].mean() if "candle_body_ratio" in df.columns else np.nan,
            "Slope_mean": df["slope_20"].mean() if "slope_20" in df.columns else np.nan,
            "NaN_count": int(df[numeric_cols].isna().sum().sum()),
        }

        # --- Deteksi anomali ---
        anomaly = []

        # ATR terlalu besar dibanding range harga
        price_range = stats["open_max"] - stats["open_min"]
        if price_range > 0 and stats["ATR_mean"] > price_range * 0.5:
            anomaly.append("ATR tinggi")

        # RSI ekstrem
        if stats["RSI_mean"] < 20 or stats["RSI_mean"] > 80:
            anomaly.append("RSI ekstrem")

        # Terlalu banyak NaN
        if stats["rows"] > 0 and stats["NaN_count"] > 0.01 * stats["rows"]:
            anomaly.append("Terlalu banyak NaN")

        stats["Anomaly_Flag"] = "⚠️ " + ", ".join(anomaly) if anomaly else "✅ Normal"
        return stats

    except Exception as e:
        logging.error(f"Gagal analisa file {path}: {e}")
        return {"file": path.name, "error": str(e)}


# ============================================================
#  Main Routine
# ============================================================

def main():
    start_time = time.time()
    logging.info(f"=== MULAI Analisis Kualitas Data untuk {PAIR} ===")

    if not BASE_DIR.exists():
        logging.error(f"Folder data {BASE_DIR} tidak ditemukan.")
        return

    files = glob.glob(str(BASE_DIR / "**" / "*.csv"), recursive=True)
    if not files:
        logging.warning("Tidak ditemukan file hasil cleaning.")
        return

    logging.info(f"Ditemukan {len(files)} file untuk dianalisis...")
    results = []

    for i, f in enumerate(files, start=1):
        stats = analyze_file(Path(f))
        results.append(stats)
        logging.info(f"[{i}/{len(files)}] ✅ {Path(f).name} dianalisis ({stats.get('Anomaly_Flag', 'N/A')})")

    df_report = pd.DataFrame(results)
    df_report = df_report.sort_values(by="file")
    df_report.to_csv(OUTPUT_REPORT, index=False)

    duration = time.time() - start_time
    logging.info(f"=== SELESAI Analisis Data untuk {PAIR} ===")
    logging.info(f"Total file: {len(results)} | Waktu eksekusi: {duration:.2f} detik")
    logging.info(f"Hasil tersimpan di: {OUTPUT_REPORT}")

if __name__ == "__main__":
    main()
