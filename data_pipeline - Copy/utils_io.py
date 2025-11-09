# ============================================================
# File: utils_io.py
# Deskripsi:
#   Modul utilitas untuk penyimpanan (save) dan pemuatan (load)
#   data hasil preprocessing, serta konfigurasi logging global.
#
# Fitur:
#   - Menyimpan data per tahun
#   - Menyimpan data multi-timeframe (M1–Y1)
#   - Memuat data kembali untuk labeling / training
#
# Digunakan oleh:
#   run_pipeline.py, labeling pipeline, dan modul training
# ============================================================

from __future__ import annotations
import logging
from pathlib import Path
import pandas as pd

DEFAULT_OUTPUT_DIR = Path("cleaned_data")
LOG_DIR = Path("logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "data_prep.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

def save_per_year(df: pd.DataFrame, out_dir: Path = DEFAULT_OUTPUT_DIR, prefix="M1"):
    """Simpan data per tahun untuk efisiensi dan kemudahan pemuatan."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for year, g in df.groupby(df.index.year):
        path = out_dir / f"{prefix}_{year}.csv"
        g.to_csv(path)
        logging.info("Saved %s rows to %s", len(g), path)

def save_multi_timeframe(dfs: dict[str, pd.DataFrame], out_root: Path = DEFAULT_OUTPUT_DIR):
    """Simpan hasil resampling ke masing-masing folder timeframe."""
    for tf, d in dfs.items():
        save_per_year(d, out_root / tf, prefix=tf)

def load_prepared_data(timeframe="M1", years=None, root: Path = DEFAULT_OUTPUT_DIR) -> pd.DataFrame:
    """Muat data yang telah dibersihkan untuk digunakan kembali."""
    tf_dir = root if timeframe == "M1" else root / timeframe
    files = sorted(tf_dir.glob("*.csv"))
    if years:
        years = set(map(str, years))
        files = [f for f in files if any(y in f.name for y in years)]
    dfs = [pd.read_csv(f, parse_dates=[0], index_col=0) for f in files]
    return pd.concat(dfs).sort_index()
