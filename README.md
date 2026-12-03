# Motor Bearing Fault Classification (CWRU Predictive Maintenance)

Final project for the **Artificial Intelligence (AI)** course to classify 10 rolling element bearing health conditions using raw vibration signals from the **Case Western Reserve University (CWRU)** dataset (`48 kHz`, Drive End `*_DE_time`, 1 HP load).

## Directory Structure

```text
Project CWRU Bearing Test/
├── data/
│   ├── raw/                  # 10 raw CWRU .mat files (Normal, Ball, Inner Race, Outer Race)
│   └── processed/            # dataset_split.npz after chronological split & StandardScaler
├── docs/
│   └── references/           # Open-access reference papers & bibliography index
├── models/                   # Best trained models (best_lr.joblib, best_rf.joblib, best_xgb.joblib, best_1dcnn.pt, scaler.joblib)
├── notebooks/                # 5 sequential, presentation-ready Jupyter notebooks
│   ├── 01_eda_dan_inspeksi_data.ipynb
│   ├── 02_preprocessing_dan_split.ipynb
│   ├── 03_baseline_ml_klasik.ipynb
│   ├── 04_deep_learning_1dcnn.ipynb
│   └── 05_evaluasi_dan_demo_inferensi.ipynb
├── PPT/                      # Final presentation deck (Presentasi_CWRU_Bearing_AI.pptx)
├── reports/
│   └── figures/              # 300 DPI figures (.png) for presentation slides
├── scripts/                  # Presentation generator script (generate_ppt.py)
├── src/                      # Shared modules (data_utils.py, features.py, cnn_model.py, inference.py)
├── tests/                    # Anti-leakage & pipeline unit tests (pytest)
├── app_gui.py                # Native desktop GUI (Tkinter + Matplotlib) for inference testing
├── LICENSE                   # MIT License
├── requirements.txt
└── README.md
```

## Anti-Data Leakage Methodology

1. **Chronological Split per Recording:** Each `.mat` recording is split sequentially *before* windowing: **first 70% (Train)**, **middle 15% (Validation)**, and **last 15% (Test)**. No window crosses a split boundary, and no random split is applied prior to recording segmentation.
2. **Sliding Window (`2048` samples):** Non-overlapping segmentation is performed independently within each split (~42.67 ms per window at 48 kHz).
3. **Normalization (`StandardScaler`):** Fit **strictly** on Training data (`X_train`), then applied to Validation and Test sets.
4. **Strict Evaluation Separation:** Hyperparameter tuning (Notebook 03) and Early Stopping (Notebook 04) use the Validation set only. The Test set is touched once in Notebook 05.

## Evaluation Summary (Test Set — 342 Samples)

| Model | Approach | Test Accuracy | Macro F1-Score | Avg Inference (ms/sample) |
|---|---|---:|---:|---:|
| **1D-CNN (PyTorch)** | Deep Learning (End-to-End) | **1.0000** | **1.0000** | **0.2601** |
| **Logistic Regression** | Classic ML (11 Time+FFT Features) | 0.9561 | 0.9558 | 0.8751 |
| **Random Forest** | Classic ML (11 Time+FFT Features) | 0.9503 | 0.9495 | 0.9804 |
| **XGBoost** | Classic ML (11 Time+FFT Features) | 0.9503 | 0.9489 | 0.8858 |

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run unit tests to verify the `.mat` loader, anti-leakage split, feature extractor, 1D-CNN, and GUI predictor:
   ```bash
   pytest tests/ -v
   ```
3. Run the notebooks sequentially (`01` to `05`) in Jupyter Lab/Notebook (*Run All*):
   - `notebooks/01_eda_dan_inspeksi_data.ipynb`
   - `notebooks/02_preprocessing_dan_split.ipynb`
   - `notebooks/03_baseline_ml_klasik.ipynb`
   - `notebooks/04_deep_learning_1dcnn.ipynb`
   - `notebooks/05_evaluasi_dan_demo_inferensi.ipynb`
4. Launch the **Desktop GUI (Tkinter)** for interactive inference testing:
   ```bash
   python app_gui.py
   ```
   *(Supports selecting samples from the Test Set or custom raw `.mat` files, and comparing all 4 models: 1D-CNN, XGBoost, Random Forest, and Logistic Regression.)*

## License

This project is licensed under the [MIT License](LICENSE).
