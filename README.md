# Klasifikasi Kerusakan Bearing Motor (CWRU Predictive Maintenance)

Proyek akhir mata kuliah **Kecerdasan Buatan (AI)** untuk mengklasifikasikan 10 kondisi kesehatan *rolling element bearing* menggunakan dataset sinyal vibrasi mentah **Case Western Reserve University (CWRU)** (`48 kHz`, Drive End `*_DE_time`, Load 1 HP).

## Struktur Direktori

```text
Project CWRU Bearing Test/
├── data/
│   ├── raw/                  # 10 file .mat mentah CWRU (Normal, Ball, Inner Race, Outer Race)
│   └── processed/            # dataset_split.npz hasil chronological split & StandardScaler
├── models/                   # Model terbaik (best_lr.joblib, best_rf.joblib, best_xgb.joblib, best_1dcnn.pt, scaler.joblib)
├── notebooks/                # 5 notebook berurutan siap presentasi
│   ├── 01_eda_dan_inspeksi_data.ipynb
│   ├── 02_preprocessing_dan_split.ipynb
│   ├── 03_baseline_ml_klasik.ipynb
│   ├── 04_deep_learning_1dcnn.ipynb
│   └── 05_evaluasi_dan_demo_inferensi.ipynb
├── reports/
│   └── figures/              # Grafik 300 DPI (.png) untuk slide presentasi
├── src/                      # Modul bersama (data_utils.py, features.py, cnn_model.py)
├── tests/                    # Unit test anti-leakage & pipeline (pytest)
├── requirements.txt
└── README.md
```

## Metodologi Anti-Data Leakage

1. **Chronological Split per Rekaman:** Setiap file `.mat` dibagi berurutan sebelum *windowing*: **70% awal (Train)**, **15% tengah (Validation)**, dan **15% akhir (Test)**. Tidak ada *window* yang melintasi batas split dan tidak dilakukan *random split* sebelum pemisahan rekaman.
2. **Sliding Window (`2048` sampel):** Pemotongan dilakukan terpisah di dalam tiap segmen (~42,67 ms per *window* pada 48 kHz).
3. **Normalisasi (`StandardScaler`):** Di-*fit* **hanya** pada data Training, lalu diterapkan ke Validation dan Test.
4. **Pemisahan Tuning & Evaluasi:** *Hyperparameter tuning* (Notebook 03) dan *Early Stopping* (Notebook 04) hanya menggunakan Validation Set. Test Set hanya disentuh sekali di Notebook 05.

## Ringkasan Hasil Evaluasi (Test Set — 342 Sampel)

| Model                         | Pendekatan                    |    Test Accuracy |   Macro F1-Score | Avg Inference (ms/sampel) |
| ----------------------------- | ----------------------------- | ---------------: | ---------------: | ------------------------: |
| **1D-CNN (PyTorch)**    | Deep Learning (End-to-End)    | **1.0000** | **1.0000** |          **0.2601** |
| **Logistic Regression** | ML Klasik (11 Fitur Time+FFT) |           0.9561 |           0.9558 |                    0.8751 |
| **Random Forest**       | ML Klasik (11 Fitur Time+FFT) |           0.9503 |           0.9495 |                    0.9804 |
| **XGBoost**             | ML Klasik (11 Fitur Time+FFT) |           0.9503 |           0.9489 |                    0.8858 |

## Cara Menjalankan Proyek

1. Instal dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan unit test untuk memverifikasi integritas loader & anti-leakage:
   ```bash
   pytest tests/ -v
   ```
3. Jalankan notebook secara berurutan (`01` hingga `05`) melalui Jupyter Lab/Notebook atau *Run All*:
   - `notebooks/01_eda_dan_inspeksi_data.ipynb`
   - `notebooks/02_preprocessing_dan_split.ipynb`
   - `notebooks/03_baseline_ml_klasik.ipynb`
   - `notebooks/04_deep_learning_1dcnn.ipynb`
   - `notebooks/05_evaluasi_dan_demo_inferensi.ipynb`
4. Jalankan aplikasi **Desktop GUI (Tkinter)** untuk demo & testing inferensi interaktif:
   ```bash
   python app_gui.py
   ```
   *(Mendukung pemilihan sampel dari Test Set maupun file `.mat` mentah, serta perbandingan langsung antar 4 model: 1D-CNN, XGBoost, Random Forest, dan Logistic Regression.)*
