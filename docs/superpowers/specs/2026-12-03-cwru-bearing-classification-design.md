# Design Spec: Klasifikasi Kerusakan Bearing Motor (CWRU Predictive Maintenance)

**Tanggal:** 2026-12-03  
**Topik:** Proyek Akhir Mata Kuliah Kecerdasan Buatan (AI) — Klasifikasi Kondisi Bearing CWRU  

---

## 1. Tujuan & Konteks (Intent and Why)

Membangun proyek *Predictive Maintenance* berbasis Kecerdasan Buatan untuk mengklasifikasikan kondisi kesehatan *rolling element bearing* pada motor induksi menggunakan dataset **Case Western Reserve University (CWRU)** (`brjapon/cwru-bearing-datasets`). Proyek ini disusun secara sistematis, modular, bebas *data leakage*, dan siap dipresentasikan melalui 5 Jupyter Notebook berurutan (`01` hingga `05`).

### Goals
- Mengklasifikasikan **10 kelas kondisi bearing** (1 Normal + 9 kondisi kerusakan dengan 3 tipe × 3 tingkat keparahan: `0.007"`, `0.014"`, `0.021"`) dari sinyal vibrasi akselerometer mentah (48 kHz, Drive End `*_DE_time`).
- Membandingkan secara adil (*apples-to-apples*) pendekatan **Machine Learning Klasik (model sederhana + *feature engineering*)** di Notebook 03 melawan **Deep Learning (1D-CNN *end-to-end*)** di Notebook 04, lalu mengevaluasi semuanya di Notebook 05.
- Memastikan seluruh notebook dapat dieksekusi bersih dari atas ke bawah (*Run All*) tanpa error dan menghasilkan grafik resolusi tinggi (`.png`) untuk bahan slide presentasi.

### Non-Goals & Anti-Goals
- **Anti-Goal (Data Leakage):** Dilarang keras melakukan `train_test_split` acak pada potongan *window* yang berasal dari satu rekaman panjang. Pembagian Train/Val/Test **wajib** dilakukan secara kronologis per file rekaman sebelum *windowing* dan pengacakan (*shuffle*).
- **Anti-Goal (Test Set Contamination):** Set Test tidak boleh disentuh untuk *scaling fit*, *hyperparameter tuning*, *early stopping*, maupun pemilihan model.
- **Anti-Goal (Pre-computed Features):** Tidak menggunakan `feature_time_48k_2048_load_1.csv` atau `CWRU_48k_load_1_CNN_data.npz` sebagai sumber data utama karena tidak memungkinkan *chronological split* per rekaman dan menghilangkan proses *feature engineering* yang valid secara akademis.
- **Non-Goal:** Tidak membangun *web dashboard* atau API produksi; demo inferensi cukup berupa fungsi Python di akhir Notebook 05.

---

## 2. Constraints & Environment

- **OS & Python:** Windows, Python 3.14.3 (`py -3.14`).
- **Hardware:** CPU-only (`torch 2.13.0`, `CUDA: False`). Arsitektur 1D-CNN dan ukuran *batch*/*epoch* harus efisien dijalankan di CPU dalam hitungan menit.
- **Data Lokal:** 10 file mentah `.mat` sudah diunduh via `kagglehub` di `C:\Users\Zenbook Nur\.cache\kagglehub\datasets\brjapon\cwru-bearing-datasets\versions\1\raw\` dan akan disalin/dipindahkan ke folder proyek `data/raw/`.
- **Pemetaan Eksak 10 File `.mat` -> Kelas -> Key Array:**
  | File `.mat` | Label Kelas | Key Array (`*_DE_time`) | Panjang Sampel |
  |---|---|---|---|
  | `Time_Normal_1_098.mat` | `Normal` | `X098_DE_time` | 483.903 |
  | `B007_1_123.mat` | `Ball_007` | `X123_DE_time` | 487.384 |
  | `B014_1_190.mat` | `Ball_014` | `X190_DE_time` | 486.224 |
  | `B021_1_227.mat` | `Ball_021` | `X227_DE_time` | 486.804 |
  | `IR007_1_110.mat` | `IR_007` | `X110_DE_time` | 486.224 |
  | `IR014_1_175.mat` | `IR_014` | `X175_DE_time` | 381.890 |
  | `IR021_1_214.mat` | `IR_021` | `X214_DE_time` | 485.063 |
  | `OR007_6_1_136.mat` | `OR_007` | `X136_DE_time` | 486.804 |
  | `OR014_6_1_202.mat` | `OR_014` | `X202_DE_time` | 484.483 |
  | `OR021_6_1_239.mat` | `OR_021` | `X239_DE_time` | 489.125 |
- **Version Control:** Repository Git diinisialisasi secara lokal (`git init`) sebelum implementasi, disertai `.gitignore` agar artefak besar/cache tidak mengotori repo bila diperlukan (catatan: `data/raw/` dan `data/processed/` bisa di-track atau di-ignore sesuai ukuran; `.mat` total ~85 MB).
- **Quirk Dataset yang Teridentifikasi:** File `raw/IR014_1_175.mat` memuat dua rekaman (`X175_DE_time` berukuran `(381890, 1)` dan `X217_DE_time` berukuran `(489125, 1)`). *Loader* wajib memilih key `X175_DE_time` sesuai ID file `175`, bukan sembarang key `*_DE_time` pertama.

---

## 3. Approaches Considered

1. **Pendekatan 1 — Notebook Presentasi + Modul Ringan `src/` (Dipilih)**
   - **Cara kerja:** Kode yang dipakai berulang di beberapa notebook (pemetaan 10 kelas & *loader* `.mat`, fungsi ekstraksi fitur domain waktu & frekuensi, definisi arsitektur PyTorch `CNN1D`, serta utilitas evaluasi) diletakkan di `src/` (`src/data_utils.py`, `src/features.py`, `src/cnn_model.py`). Notebook `01`–`05` mengimpor modul ini sehingga fokus pada narasi, visualisasi, eksperimen, dan analisis.
   - **Trade-off:** Menghindari duplikasi kode antara Notebook 03/04 dan Notebook 05 (terutama definisi kelas `CNN1D` dan ekstraktor fitur saat demo inferensi), menjaga konsistensi, serta mempermudah *testing*.
2. **Pendekatan 2 — *Self-Contained* di Setiap Notebook (Ditolak)**
   - **Cara kerja:** Semua fungsi ditulis ulang di masing-masing notebook.
   - **Trade-off:** Rawan terjadi inkonsistensi definisi fitur atau arsitektur model antara notebook pelatihan (`03`/`04`) dan notebook inferensi (`05`), serta membuat notebook terlalu panjang saat dipresentasikan.

---

## 4. Arsitektur & Struktur Direktori

```text
Project CWRU Bearing Test/
├── .git/
├── .gitignore
├── README.md
├── requirements.txt
├── data/
│   ├── raw/                  # 10 file .mat mentah (Time_Normal_1_098.mat, B007.., IR007.., OR007..)
│   └── processed/            # dataset_split.npz (X_train, y_train, X_val, y_val, X_test, y_test, metadata)
├── models/                   # model terbaik (best_rf.joblib, best_xgb.joblib, best_1dcnn.pt, scaler.joblib)
├── reports/
│   └── figures/              # grafik .png resolusi tinggi (300 dpi) untuk slide presentasi
├── src/
│   ├── __init__.py
│   ├── data_utils.py         # mapping 10 kelas, loader .mat aman, konstanta Fs=48000
│   ├── features.py           # ekstraksi fitur domain waktu & FFT
│   └── cnn_model.py          # arsitektur PyTorch CNN1D
└── notebooks/
    ├── 01_eda_dan_inspeksi_data.ipynb
    ├── 02_preprocessing_dan_split.ipynb
    ├── 03_baseline_ml_klasik.ipynb
    ├── 04_deep_learning_1dcnn.ipynb
    └── 05_evaluasi_dan_demo_inferensi.ipynb
```

---

## 5. Desain Pipeline per Tahap

Setiap notebook wajib diawali sel Markdown terstruktur berisi: **Tujuan Tahap Ini**, **Input**, **Proses**, dan **Output**.

### Notebook 01: `01_eda_dan_inspeksi_data.ipynb`
- **Input:** 10 file `.mat` di `data/raw/`.
- **Proses:**
  - Memuat sinyal Drive End (`*_DE_time`) dengan pemetaan 10 kelas (`Normal`, `Ball_007`, `Ball_014`, `Ball_021`, `IR_007`, `IR_014`, `IR_021`, `OR_007`, `OR_014`, `OR_021`).
  - Menampilkan tabel ringkasan: nama file, kelas, panjang sampel, durasi (detik pada Fs = 48 kHz), dan statistik dasar.
  - Visualisasi perbandingan sinyal domain waktu (*time-domain*) dan spektrum frekuensi (*FFT magnitude*) antara **Normal** vs perwakilan tiap jenis kerusakan (**Ball**, **Inner Race**, **Outer Race**), disimpan ke `reports/figures/`.
  - Penjelasan eksplisit di sel Markdown mengenai **Input** (sinyal vibrasi 1D akselerometer) dan **Output** (10 kelas kondisi bearing).

### Notebook 02: `02_preprocessing_dan_split.ipynb`
- **Input:** 10 sinyal 1D mentah dari `data/raw/`.
- **Proses:**
  - **Chronological Split per Rekaman (Anti-Leakage):** Setiap rekaman dipotong berurutan menjadi 3 segmen kontigu terlebih dahulu: **70% awal (Train)**, **15% tengah (Validation)**, **15% akhir (Test)**.
  - **Sliding Window:** Setiap segmen dipotong menjadi *window* panjang tetap (misal `2048` sampel tanpa *overlap*, ~42,7 ms per *window*) secara terpisah di dalam masing-masing segmen agar tidak ada *window* yang melintasi batas Train/Val/Test.
  - **Normalisasi (Z-score / StandardScaler):** Fit parameter `mean` dan `std` **hanya pada data Train** (global atau per *channel* sinyal), lalu gunakan parameter tersebut untuk mentransformasi Train, Validation, dan Test.
  - Simpan array `X_train`, `y_train`, `X_val`, `y_val`, `X_test`, `y_test`, `class_names`, serta parameter `scaler` ke `data/processed/`.

### Notebook 03: `03_baseline_ml_klasik.ipynb` (Model Sederhana / ML Klasik)
- **Input:** `data/processed/dataset_split.npz`.
- **Proses:**
  - Ekstraksi fitur dari setiap *window* (Train, Val, Test):
    - *Domain Waktu:* Mean, RMS, Std, Kurtosis, Skewness, Peak-to-Peak, Crest Factor.
    - *Domain Frekuensi (FFT):* Frekuensi puncak (*dominant frequency*), magnitudo puncak FFT, total energi spektral, dan *spectral centroid*.
  - Latih model baseline ML Klasik: **Random Forest** dan **XGBoost** (serta opsional **Logistic Regression** sebagai pembanding linear paling sederhana).
  - Gunakan set **Validation** untuk *hyperparameter tuning* dan pemilihan model terbaik (set Test tidak disentuh).
  - Simpan model terbaik ke `models/`.

### Notebook 04: `04_deep_learning_1dcnn.ipynb` (Deep Learning 1D-CNN)
- **Input:** Sinyal 1D mentah hasil *windowing* & normalisasi dari `data/processed/dataset_split.npz` (tanpa ekstraksi fitur manual).
- **Proses:**
  - Cek ketersediaan GPU/CPU (`torch.cuda.is_available()`).
  - Bangun arsitektur `CNN1D` PyTorch (beberapa blok `Conv1d -> BatchNorm1d -> ReLU -> MaxPool1d`, diikuti `AdaptiveAvgPool1d` + `Linear` classifier) yang ringan dan cepat di CPU.
  - Latih dengan `CrossEntropyLoss` + `Adam`, pantau Training Loss/Acc vs Validation Loss/Acc per epoch.
  - Terapkan **Early Stopping** dan **Model Checkpoint** berdasarkan `val_loss` terbaik, simpan bobot terbaik ke `models/best_1dcnn.pt`.
  - Plot kurva Training vs Validation (Loss & Accuracy) dan simpan ke `reports/figures/`.

### Notebook 05: `05_evaluasi_dan_demo_inferensi.ipynb`
- **Input:** Model tersimpan di `models/` dan data uji `X_test, y_test` dari `data/processed/`.
- **Proses:**
  - Evaluasi akhir semua model (Random Forest, XGBoost, 1D-CNN) **hanya pada set Test**.
  - Tampilkan tabel perbandingan: **Accuracy**, **Macro F1-Score**, dan **rata-rata waktu inferensi per sampel (ms)**.
  - Plot **Confusion Matrix** untuk masing-masing model dan simpan ke `reports/figures/`.
  - Implementasikan fungsi `demo_inferensi(sample_idx, model_choice=...)` yang mengambil 1 sampel dari data Test, memprosesnya, menampilkan plot sinyal vibrasi (time + FFT), prediksi kelas kerusakan, tingkat *confidence* (%), dan perbandingan dengan label aslinya.

---

## 6. Diserahkan ke Builder (Left to the Builder)

- Detail jumlah filter, ukuran kernel, dan *dropout* pada `CNN1D` agar konvergen cepat di CPU.
- Grid *hyperparameter* spesifik untuk Random Forest dan XGBoost.
- Palet warna, ukuran figure, dan penamaan file `.png` di `reports/figures/`.
- Isi detail `.gitignore`, `requirements.txt`, dan `README.md`.
