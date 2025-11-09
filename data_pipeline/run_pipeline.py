# ============================================================
# File: run_pipeline.py
# Deskripsi:
#   Entry point utama untuk menjalankan seluruh proses data preparation.
#
# Mode: Verbose Logging (menampilkan progress real-time)
#
# Alur Proses:
#   1. Load data mentah (XAUUSD_M1.csv)
#   2. Validasi integritas
#   3. Tambah fitur teknikal (ATR, RSI, candle ratio, slope)
#   4. Resampling ke TF lebih besar (M5, M15, H1)
#   5. Simpan hasil per tahun + progress log
# ============================================================

from pathlib import Path
import logging
from data_pipeline.data_loader import LoadConfig, read_csv_minute
from data_pipeline.validator import validate_ohlcv
from data_pipeline.resampler import resample_to_timeframes
from data_pipeline.feature_engineering import add_basic_features
from data_pipeline.utils_io import save_per_year, save_multi_timeframe

# === Konfigurasi Pair & Direktori ===
PAIR = "XAUUSD"
INPUT_CSV = fr"C:\ChartPatternAI\raw_data\{PAIR}_M1.csv"
OUTPUT_DIR = Path(fr"C:\ChartPatternAI\cleaned_data\{PAIR}")

# === Konfigurasi Logging ===
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(Path("logs") / f"{PAIR}_data_prep.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

def main():
    logging.info(f"=== START Data Preparation for {PAIR} ===")

    # 1️⃣ LOAD DATA
    df = read_csv_minute(LoadConfig(INPUT_CSV))
    logging.info(f"✔️ Data loaded: {len(df):,} bar dari {df.index.min()} s/d {df.index.max()}")

    # 2️⃣ VALIDASI
    report = validate_ohlcv(df)
    logging.info(f"✔️ Validation selesai — Missing bars: {report.missing_bars}, Duplicates: {report.duplicate_index}")

    # 3️⃣ FEATURE ENGINEERING
    logging.info("🧠 Menambahkan fitur teknikal (ATR, RSI, candle ratio, slope)...")
    df = add_basic_features(df)
    logging.info("✔️ Fitur teknikal selesai ditambahkan pada timeframe M1")

    # 4️⃣ SIMPAN PER TAHUN (MENIT)
    years = sorted(df.index.year.unique())
    total_years = len(years)
    logging.info(f"💾 Menyimpan data M1 per tahun ke direktori M1 ({total_years} file)...")

    # buat folder M1 di bawah OUTPUT_DIR
    m1_dir = OUTPUT_DIR / "M1"
    m1_dir.mkdir(parents=True, exist_ok=True)

    for i, year in enumerate(years, start=1):
        yearly = df[df.index.year == year]
        path = m1_dir / f"M1_{year}.csv"   # 🔧 simpan ke dalam folder M1
        yearly.to_csv(path)
        percent = (i / total_years) * 100
        logging.info(f"   - Saved {len(yearly):,} bar → {path.name}  ({percent:.1f}% selesai)")

    # 5️⃣ RESAMPLING KE TF LEBIH BESAR
    logging.info("🔁 Melakukan resampling ke timeframe lebih besar (M5, M15, H1)...")
    multi = resample_to_timeframes(df, timeframes=("5T", "15T", "1H"))
    multi["M1"] = df

    for tf, d in multi.items():
        logging.info(f"🧮 Menambahkan fitur teknikal ke timeframe {tf}...")
        multi[tf] = add_basic_features(d)

        # 🔧 lewati penulisan ulang M1 karena sudah disimpan sebelumnya
        if tf == "M1":
            logging.info("ℹ️ Timeframe M1 sudah disimpan, dilewati pada tahap resample.")
            continue

        tf_dir = OUTPUT_DIR / tf
        tf_dir.mkdir(parents=True, exist_ok=True)
        for year in sorted(d.index.year.unique()):
            file = tf_dir / f"{tf}_{year}.csv"
            d[d.index.year == year].to_csv(file)
        logging.info(f"✔️ Timeframe {tf} selesai disimpan.")


    logging.info(f"=== DONE Data Preparation for {PAIR} ===")

if __name__ == "__main__":
    main()
