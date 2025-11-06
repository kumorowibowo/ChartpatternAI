# 🧠 ChartPatternAI

### Project Overview
**ChartPatternAI** adalah sistem AI yang belajar mengenali **chart pattern** dan **candlestick pattern** secara otomatis dari data historis M1 (20 tahun),  
untuk kemudian **mendeteksi, mensimulasikan, dan mengeksekusi trading real-time** melalui integrasi dengan **EA MT5**.

---

## 🧭 1. Training Framework

| Tahap | Deskripsi |
|--------|-----------|
| Tahun 1 | Model belajar mengenali chart & candlestick pattern (tanpa trading) |
| Tahun 2–4 | Model melakukan simulasi trading otomatis (entry, SL, TP) |
| Tahun 5 | Model diuji out-of-sample (evaluasi performa akhir) |

> Bila Win Rate (WR) < 65% selama simulasi → sistem **melakukan retry otomatis** satu kali.  
> Jika tetap gagal → training dihentikan, pattern definition perlu direvisi.

---

## 🗂️ 2. Struktur Folder Proyek

ChartPatternAI/
├── config/ # Semua konfigurasi model, rule, dan EA
├── data_pipeline/ # Persiapan data & feature engineering
├── labeling/ # Labeling heuristik chart pattern
├── models/ # Model ML/DL untuk deteksi pola
├── simulation/ # Mesin simulasi & evaluasi WR
├── evaluation/ # Testing & laporan akhir
├── realtime/ # Inference live & konektor EA MT5
├── monitoring/ # Dashboard live trade & retrain trigger
├── runs/ # Semua hasil eksekusi 4y–1y block
├── notebooks/ # Explorasi & demo interaktif
├── tests/ # Unit testing
└── main.py # Orchestrator pipeline Utama


---

## 🧩 3. Milestone & Deliverables

| No | Milestone | Tujuan | Output Selesai |
|----|------------|---------|----------------|
| 0 | **Brainstorming & Desain Sistem** | Menentukan arsitektur, folder, dan metode 4y–1y | Struktur proyek & milestone plan |
| 1 | **Data Preparation** | Load & cleaning CSV, feature engineering | `cleaned_data/` siap pakai |
| 2 | **Pattern Labeling & Definition** | Heuristik untuk pattern utama | `year1_patterns.csv`, visualisasi pattern |
| 3 | **Model Training (Pattern Detection)** | Melatih model CNN/Transformer | `detector.ckpt`, `metrics.json` |
| 4 | **Simulation & Evaluation** | Simulasi tahun 2–4, WR≥65% | `sim_trades_Y*.csv`, `retry_log.jsonl` |
| 5 | **Testing & Reporting** | Uji tahun 5 & laporan akhir | `summary_metrics.json` |
| 6 | **Realtime Engine & EA Connector** | Integrasi model ke EA MT5 | EA live trading aktif |
| 7 | **Monitoring & Maintenance** | Dashboard & retrain trigger | Dashboard aktif, retrain otomatis |

---

## 🧠 4. Model Utama

### 🟦 Chart Pattern Model
- Input: window 100–500 bar (OHLVC + fitur teknikal)
- Output: jenis pola, arah (bullish/bearish), key points
- Arsitektur: CNN + Transformer (1D)
- Mode: detection (interval time)

### 🟩 Candlestick Pattern Model (terpisah)
- Input: 5–15 bar
- Output: pola candle (hammer, engulfing, dll.)
- Tujuan: menambah confidence signal, **tidak wajib untuk validasi pattern**

---

## ⚙️ 5. Simulasi dan Evaluasi

**Simulasi Rules:**
- Entry: breakout/retest sesuai definisi pattern  
- SL: level struktural + buffer ATR  
- TP: target measured-move  
- Risk/Reward: 1:2 default  

**Evaluasi:**
- WR ≥ 65% = lanjut ke test  
- WR < 65% → Retry (maks. 1 kali)
- WR < 65% setelah retry → hentikan training & revisi definisi pattern

---

## 🧾 6. Log Output Standar

| File | Fungsi |
|------|---------|
| `year1_patterns.csv` | Deteksi pattern selama tahun pertama |
| `sim_trades_Y*.csv` | Log simulasi per tahun (Y2–Y4) |
| `retry_log.jsonl` | Riwayat retry bila WR < 65% |
| `test_trades_Y5.csv` | Log hasil test tahun ke-5 |
| `summary_metrics.json` | Ringkasan performa blok 5 tahun |

---

## 🔌 7. Integrasi Realtime (EA MT5)

EA akan:
1. Terhubung ke modul `realtime/` via socket/API.  
2. Mengambil sinyal Buy/Sell dari model.  
3. Eksekusi order otomatis (lengkap dengan SL & TP).  
4. Semua log disimpan dan dikirim ke `monitoring/`.

---

## 📊 8. Monitoring & Retrain System

- Dashboard menampilkan trade live, WR, DD, dan status model.  
- Jika performa < ambang batas → sistem otomatis memicu **retrain pipeline**.  

---

## 🏁 9. Status Progress Milestone

| Milestone  			| Status |
|-------------------------------|--------|
| 0 – Brainstorming & Struktur 	|  ✅	 |
| 1 – Data Preparation 		|  ⏳	 |
| 2 – Pattern Labeling 		|  ⏳	 |
| 3 – Model Training		|  ⏳	 | 
| 4 – Simulation 		|  ⏳ 	 |
| 5 – Testing & Reporting 	|  ⏳ 	 |
| 6 – Realtime EA 		|  ⏳ 	 |
| 7 – Monitoring 		|  ⏳ 	 |

---

### 📌 Catatan
- Semua modul dan pipeline dirancang agar **independen** (bisa diuji/unit-test sendiri).  
- Model dan rule disimpan di `config/` agar dapat diubah tanpa menyentuh kode inti.  
- Integrasi MT5 dilakukan hanya di **Milestone 6**, setelah sistem AI stabil.

---

**Project Owner:** *[Kumoro SW]*  
**AI & System Design:** GPT-5 (OpenAI)  
**Project Name:** ChartPatternAI  
**Version:** 1.0 – Initial Design (Milestone 0 Completed)
