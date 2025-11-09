# ============================================================
# File: visual_report.py
# Deskripsi:
#   Modul untuk membuat visualisasi kualitas data hasil pipeline.
#
# Fungsi Utama:
#   - Membaca laporan data_quality_report.csv
#   - Membuat grafik ATR_mean, RSI_mean, Volume_mean, dan CandleBodyRatio
#   - Menandai file dengan anomali ⚠️ pada grafik
#   - Menyimpan hasil ke folder cleaned_data/{PAIR}/report/
#
# Dapat dijalankan langsung:
#   python -m data_pipeline.visual_report
# ============================================================

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import logging
import os
import matplotlib
import warnings

matplotlib.rcParams['font.family'] = ['Segoe UI Emoji', 'DejaVu Sans', 'Arial Unicode MS']

warnings.filterwarnings("ignore", message="Glyph .* missing from font")

# === Konfigurasi dasar ===
PAIR = "XAUUSD"
BASE_DIR = Path(fr"C:\ChartPatternAI\cleaned_data\{PAIR}")
REPORT_CSV = BASE_DIR / "data_quality_report.csv"
OUTPUT_DIR = BASE_DIR / "report"
LOG_PATH = Path("logs") / f"{PAIR}_visual_report.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

def main():
    logging.info(f"=== MEMBUAT VISUAL REPORT untuk {PAIR} ===")

    if not REPORT_CSV.exists():
        logging.error(f"Laporan tidak ditemukan: {REPORT_CSV}")
        return

    df = pd.read_csv(REPORT_CSV)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Ekstrak timeframe & tahun dari nama file
    df["timeframe"] = df["file"].str.extract(r"([A-Z]+\d+)")
    df["year"] = df["file"].str.extract(r"_(\d{4})").astype(float)

    # Konversi data numerik untuk plotting
    metrics = ["ATR_mean", "RSI_mean", "volume_mean", "BodyRatio_mean"]
    sns.set(style="whitegrid")

    # --- Plot 1: ATR_mean per tahun ---
    plt.figure(figsize=(10, 5))
    sns.lineplot(data=df, x="year", y="ATR_mean", hue="timeframe", marker="o")
    plt.title(f"{PAIR} - ATR Mean per Tahun")
    plt.xlabel("Tahun")
    plt.ylabel("ATR Mean")
    plt.legend(title="Timeframe")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"{PAIR}_ATR_trend.png")
    plt.close()

    # --- Plot 2: RSI_mean per tahun ---
    plt.figure(figsize=(10, 5))
    sns.lineplot(data=df, x="year", y="RSI_mean", hue="timeframe", marker="o")
    plt.axhline(70, color="red", linestyle="--", lw=1)
    plt.axhline(30, color="blue", linestyle="--", lw=1)
    plt.title(f"{PAIR} - RSI Mean per Tahun")
    plt.xlabel("Tahun")
    plt.ylabel("RSI Mean")
    plt.legend(title="Timeframe")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"{PAIR}_RSI_trend.png")
    plt.close()

    # --- Plot 3: Volume_mean ---
    plt.figure(figsize=(10, 5))
    sns.lineplot(data=df, x="year", y="volume_mean", hue="timeframe", marker="o")
    plt.title(f"{PAIR} - Volume Mean per Tahun")
    plt.xlabel("Tahun")
    plt.ylabel("Volume Mean")
    plt.legend(title="Timeframe")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"{PAIR}_Volume_trend.png")
    plt.close()

    # --- Plot 4: Candle Body Ratio ---
    plt.figure(figsize=(10, 5))
    sns.lineplot(data=df, x="year", y="BodyRatio_mean", hue="timeframe", marker="o")
    plt.title(f"{PAIR} - Candle Body Ratio per Tahun")
    plt.xlabel("Tahun")
    plt.ylabel("Body Ratio Mean")
    plt.legend(title="Timeframe")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / f"{PAIR}_BodyRatio_trend.png")
    plt.close()

    # --- Plot 5: Highlight file dengan anomali ---
    anomalies = df[df["Anomaly_Flag"].str.contains("⚠️", na=False)]
    if not anomalies.empty:
        plt.figure(figsize=(10, 5))
        # --- Plot 5: Highlight file dengan anomali ---
        anomalies = df[df["Anomaly_Flag"].str.contains("⚠️", na=False)]
        if not anomalies.empty:
            plt.figure(figsize=(10, 5))
            sns.scatterplot(
                data=df,
                x="year",
                y="ATR_mean",
                hue="timeframe",
                s=60,
                alpha=0.7
            )
            sns.scatterplot(
                data=anomalies,
                x="year",
                y="ATR_mean",
                color="red",
                s=120,
                marker="X"
            )

            # Tambahkan teks label tahun + TF untuk setiap titik anomali
            for _, row in anomalies.iterrows():
                plt.text(
                    row["year"] + 0.1,  # sedikit digeser ke kanan agar tidak menimpa titik
                    row["ATR_mean"],
                    f"⚠️ {int(row['year'])} {row['timeframe']}",
                    fontsize=8,
                    color="red",
                    weight="bold"
                )   

            plt.title(f"{PAIR} - Deteksi Anomali ATR per Tahun")
            plt.xlabel("Tahun")
            plt.ylabel("ATR Mean")
            plt.legend(title="Timeframe", loc="best")
            plt.tight_layout()
            plt.savefig(OUTPUT_DIR / f"{PAIR}_Anomaly_ATR.png")
            plt.close()

    # --- Plot 6: Jumlah anomali per timeframe ---
    anomaly_summary = (
        df[df["Anomaly_Flag"].str.contains("⚠️", na=False)]
        .groupby("timeframe")
        .size()
        .reset_index(name="count")
    )

    if not anomaly_summary.empty:
        plt.figure(figsize=(8, 5))
        sns.barplot(
            data=anomaly_summary,
            x="timeframe",
            y="count",
            hue="timeframe",
            palette="Reds_r",
            legend=False
        )
        plt.title(f"{PAIR} - Jumlah File Anomali per Timeframe")
        plt.xlabel("Timeframe")
        plt.ylabel("Jumlah File Bermasalah")
        for idx, row in anomaly_summary.iterrows():
            plt.text(
                idx, row["count"] + 0.1,
                str(row["count"]),
                ha="center",
                color="black",
                weight="bold"
            )
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / f"{PAIR}_Anomaly_Count.png")
        plt.close()

    logging.info(f"=== SELESAI Membuat Visual Report ===")
    logging.info(f"Hasil disimpan di folder: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()


