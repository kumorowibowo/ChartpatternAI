# ============================================================
# File: utils_io.py
# Deskripsi:
#   Modul utilitas untuk penyimpanan (save) dan pemuatan (load)
#   data hasil preprocessing, serta helper I/O sederhana.
#
# Fitur:
#   - Menyimpan data per tahun
#   - Menyimpan data multi-timeframe (M1–Y1)
#   - Memuat data kembali untuk labeling / training
#
# Catatan:
#   Modul ini TIDAK mengonfigurasi logging global.
#   Konfigurasi logging dilakukan terpusat di run_pipeline.py.
# ============================================================

from __future__ import annotations
from pathlib import Path
import logging
import pandas as pd

DEFAULT_OUTPUT_DIR = Path("cleaned_data")
LOG = logging.getLogger(__name__)  # gunakan logger modul, tanpa basicConfig

def save_per_year(df: pd.DataFrame, out_dir: Path = DEFAULT_OUTPUT_DIR, prefix: str = "M1") -> None:
    """Simpan data per tahun untuk efisiensi dan kemudahan pemuatan."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for year, g in df.groupby(df.index.year):
        path = out_dir / f"{prefix}_{year}.csv"
        g.to_csv(path)
        LOG.info("Saved %s rows to %s", len(g), path)

def save_multi_timeframe(dfs: dict[str, pd.DataFrame], out_root: Path = DEFAULT_OUTPUT_DIR) -> None:
    """Simpan hasil resampling ke masing-masing folder timeframe."""
    for tf, d in dfs.items():
        save_per_year(d, out_root / tf, prefix=tf)

def load_prepared_data(timeframe: str = "M1", years: list[int] | None = None, root: Path = DEFAULT_OUTPUT_DIR) -> pd.DataFrame:
    """Muat data yang telah dibersihkan untuk digunakan kembali."""
    tf_dir = root if timeframe == "M1" else root / timeframe
    files = sorted(tf_dir.glob("*.csv"))
    if years:
        years = set(map(str, years))
        files = [f for f in files if any(y in f.name for y in years)]
    dfs = [pd.read_csv(f, parse_dates=[0], index_col=0) for f in files]
    df = pd.concat(dfs).sort_index() if dfs else pd.DataFrame()
    LOG.info("Loaded %s files for timeframe %s from %s", len(files), timeframe, tf_dir)
    return df
