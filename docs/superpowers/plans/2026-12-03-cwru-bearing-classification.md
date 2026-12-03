# CWRU Bearing Fault Classification Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a modular, leakage-free, presentation-ready 5-notebook AI pipeline comparing Classic ML models (Random Forest, XGBoost, Logistic Regression) against a PyTorch 1D-CNN for 10-class CWRU bearing fault classification.

**Architecture:** Shared core logic (`.mat` loader with exact ID key lookup, chronological anti-leakage splitter, time+FFT feature extractor, and PyTorch `CNN1D`) lives in `src/` with unit tests in `tests/`. Five sequential Jupyter notebooks (`01`–`05`) import `src/`, persist processed splits in `data/processed/`, trained models in `models/`, and 300-DPI `.png` figures in `reports/figures/`.

**Tech Stack:** Python 3.14.3, PyTorch 2.13.0 (CPU), scikit-learn 1.8.0, XGBoost, SciPy, NumPy, Pandas, Matplotlib, Seaborn, Joblib, Jupyter (`nbconvert`), Pytest.

**Spec:** `docs/superpowers/specs/2026-12-03-cwru-bearing-classification-design.md`

## Global Constraints

- **Python & Hardware:** Windows, Python 3.14.3 (`py -3.14`), CPU-only (`CUDA: False`).
- **10 Classes:** `Normal`, `Ball_007`, `Ball_014`, `Ball_021`, `IR_007`, `IR_014`, `IR_021`, `OR_007`, `OR_014`, `OR_021`.
- **Raw Data Source:** 10 `.mat` files copied from `C:\Users\Zenbook Nur\.cache\kagglehub\datasets\brjapon\cwru-bearing-datasets\versions\1\raw\` to `data/raw/`, using Drive End `*_DE_time` at `Fs = 48000` Hz.
- **Anti-Leakage Split:** Chronological per-recording split (70% Train / 15% Val / 15% Test) **before** sliding window (`window_size=2048`, non-overlapping); `StandardScaler` fit on Train only.
- **Test Set Isolation:** Never touch Test set for scaling, feature selection, hyperparameter tuning, or early stopping.
- **Notebook Standard:** Every notebook starts with a Markdown cell containing **Tujuan Tahap Ini**, **Input**, **Proses**, and **Output**, and must pass `Run All` cleanly.

## Review Focus

- `IR014_1_175.mat` contains both `X175_DE_time` and `X217_DE_time`; loader must select `X175_DE_time` matching file ID `175` (pinned by test in Task 2).
- Constant or zero-variance signal window must not produce `NaN`/`Inf` in `crest_factor`, `kurtosis`, or `skewness` (pinned by test in Task 2).
- Windowing across chronological split boundaries would leak Train samples into Val/Test; splitting must occur on the raw 1D signal before windowing (pinned by test in Task 2).
- `StandardScaler` must be fit on Train windows only and applied identically to Val and Test without altering shape `(N, window_size)` (pinned by test in Task 2).
- `demo_inferensi` in Notebook 05 must handle both feature-based ML models and raw-signal `CNN1D` consistently using the same saved `scaler.joblib` (verified by clean execution of Notebook 05 in Task 5).

---

### Task 1: Local Git Init, Directory Scaffolding, Dataset Copy & Dependencies

**Files:**
- Create: `.gitignore`
- Create: `requirements.txt`
- Create directories: `data/raw/`, `data/processed/`, `models/`, `reports/figures/`, `src/`, `notebooks/`, `tests/`

**Interfaces:**
- Produces: Local git repository, 10 raw `.mat` files in `data/raw/`, installed Python dependencies.

- [ ] **Step 1: Initialize local Git repository and create `.gitignore`**

Run: `git init` in workspace root, and write `.gitignore` ignoring `__pycache__/`, `.ipynb_checkpoints/`, `.pytest_cache/`, `*.pyc`, and large temporary artifacts (keeping `data/raw/`, `data/processed/`, `models/`, `reports/figures/` trackable or explicitly noted).

- [ ] **Step 2: Create directory structure and copy the 10 raw `.mat` files**

Copy all 10 `.mat` files from `C:\Users\Zenbook Nur\.cache\kagglehub\datasets\brjapon\cwru-bearing-datasets\versions\1\raw\` to `data/raw/` and verify count == 10.

- [ ] **Step 3: Create `requirements.txt` and install missing packages**

Write `requirements.txt` (`numpy`, `scipy`, `pandas`, `scikit-learn`, `xgboost`, `torch`, `matplotlib`, `seaborn`, `joblib`, `ipykernel`, `nbconvert`, `jupyter`, `pytest`) and install missing ones (`xgboost`, `seaborn`, `nbconvert`, `jupyter`, `pytest`) via `py -3.14 -m pip install`.

- [ ] **Step 4: Verify setup and commit**

Run: `py -3.14 -c "import torch, sklearn, xgboost, seaborn, scipy, nbconvert; print('OK')"` and `ls data/raw/*.mat | Measure-Object`
Expected: `OK` and `Count : 10`.
Commit: `git add .gitignore requirements.txt && git commit -m "chore: initialize repo, directory structure, and dependencies"`

---

### Task 2: Shared `src/` Modules & Unit Tests (TDD)

**Files:**
- Create: `src/__init__.py`
- Create: `src/data_utils.py`
- Create: `src/features.py`
- Create: `src/cnn_model.py`
- Test: `tests/test_pipeline.py`

**Interfaces:**
- Produces in `src/data_utils.py`:
  - `FS: int = 48000`
  - `CLASS_NAMES: list[str]` (10 classes in fixed order)
  - `FILE_MAPPING: dict[str, tuple[str, str]]` (`class_name -> (filename, mat_key)`)
  - `load_raw_signals(raw_dir: str | Path) -> dict[str, np.ndarray]`
  - `chronological_split_and_window(signals: dict[str, np.ndarray], window_size: int = 2048, train_ratio: float = 0.70, val_ratio: float = 0.15) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]`
  - `fit_transform_scaler(X_train: np.ndarray, X_val: np.ndarray, X_test: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, StandardScaler]`
  - `compute_fft_spectrum(signal_1d: np.ndarray, fs: int = 48000) -> tuple[np.ndarray, np.ndarray]`
- Produces in `src/features.py`:
  - `FEATURE_NAMES: list[str]`
  - `extract_window_features(window_1d: np.ndarray, fs: int = 48000) -> np.ndarray`
  - `extract_features_batch(X_windows: np.ndarray, fs: int = 48000) -> np.ndarray`
- Produces in `src/cnn_model.py`:
  - `class CNN1D(nn.Module)` with `__init__(self, num_classes: int = 10, dropout: float = 0.3)` and `forward(self, x: torch.Tensor) -> torch.Tensor` expecting `(B, 1, L)`.

- [ ] **Step 1: Write failing unit tests in `tests/test_pipeline.py`**

```python
import numpy as np
import torch
from pathlib import Path
from src.data_utils import (
    CLASS_NAMES, load_raw_signals, chronological_split_and_window, fit_transform_scaler
)
from src.features import FEATURE_NAMES, extract_features_batch
from src.cnn_model import CNN1D

def test_ir014_loads_exact_x175_key():
    signals = load_raw_signals(Path("data/raw"))
    assert len(signals) == 10
    assert set(signals.keys()) == set(CLASS_NAMES)
    assert signals["IR_014"].shape == (381890,)

def test_chronological_split_and_window_no_leakage():
    dummy = {c: np.arange(20480, dtype=np.float64) + idx * 100000 for idx, c in enumerate(CLASS_NAMES)}
    X_tr, y_tr, X_va, y_va, X_te, y_te = chronological_split_and_window(dummy, window_size=2048)
    assert X_tr.shape[1:] == (2048,) and X_va.shape[1:] == (2048,) and X_te.shape[1:] == (2048,)
    assert X_tr[y_tr == 0].max() < X_va[y_va == 0].min()
    assert X_va[y_va == 0].max() < X_te[y_te == 0].min()

def test_scaler_fit_only_on_train():
    X_tr = np.zeros((10, 2048), dtype=np.float64)
    X_tr[:, :1024] = 1.0
    X_va = np.full((5, 2048), 50.0)
    X_te = np.full((5, 2048), 100.0)
    X_tr_s, X_va_s, X_te_s, _ = fit_transform_scaler(X_tr, X_va, X_te)
    assert np.isclose(X_tr_s.mean(), 0.0, atol=1e-6)
    assert X_va_s.mean() > 10.0 and X_te_s.mean() > 20.0

def test_extract_features_handles_constant_signal():
    X = np.ones((3, 2048), dtype=np.float64)
    feats = extract_features_batch(X)
    assert feats.shape == (3, len(FEATURE_NAMES))
    assert np.all(np.isfinite(feats))

def test_cnn1d_forward_shape():
    model = CNN1D(num_classes=10)
    out = model(torch.randn(4, 1, 2048))
    assert out.shape == (4, 10)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `py -3.14 -m pytest tests/test_pipeline.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'src'`.

- [ ] **Step 3: Implement `src/__init__.py`, `src/data_utils.py`, `src/features.py`, `src/cnn_model.py`**

Implement each module cleanly with docstrings, type hints, zero-division guards (`np.maximum(..., 1e-12)`), and exact `FILE_MAPPING` from the spec.

- [ ] **Step 4: Run tests to verify all pass**

Run: `py -3.14 -m pytest tests/test_pipeline.py -v`
Expected: 5 passed.

- [ ] **Step 5: Commit**

`git add src/ tests/ && git commit -m "feat: add shared data, feature, and 1D-CNN modules with unit tests"`

---

### Task 3: Notebook 01 (EDA) & Notebook 02 (Preprocessing & Chronological Split)

**Files:**
- Create: `notebooks/01_eda_dan_inspeksi_data.ipynb`
- Create: `notebooks/02_preprocessing_dan_split.ipynb`
- Generated outputs: `reports/figures/eda_*.png`, `reports/figures/split_distribution.png`, `data/processed/dataset_split.npz`, `models/scaler.joblib`

**Interfaces:**
- Consumes: `src.data_utils` (`CLASS_NAMES`, `FS`, `load_raw_signals`, `chronological_split_and_window`, `fit_transform_scaler`, `compute_fft_spectrum`).
- Produces:
  - `data/processed/dataset_split.npz` with keys `X_train`, `y_train`, `X_val`, `y_val`, `X_test`, `y_test`, `class_names`.
  - `models/scaler.joblib` (`StandardScaler` fit on `X_train`).

- [ ] **Step 1: Create `notebooks/01_eda_dan_inspeksi_data.ipynb`**

Include opening Markdown cell (Tujuan, Input, Proses, Output), explicit Input/Output explanation cell, summary table of all 10 classes (sample length, duration, min/max/std/rms), time-domain & FFT comparison plots (Normal vs Ball_007 vs IR_007 vs OR_007) saved at 300 DPI to `reports/figures/eda_time_domain.png` and `reports/figures/eda_fft_spectrum.png`.

- [ ] **Step 2: Create `notebooks/02_preprocessing_dan_split.ipynb`**

Include opening Markdown cell, load raw signals, run `chronological_split_and_window(..., window_size=2048)`, verify zero overlap & print window counts per class per split, plot class distribution stacked bar chart (`reports/figures/split_distribution.png`), fit `StandardScaler` on Train only via `fit_transform_scaler`, save `data/processed/dataset_split.npz` and `models/scaler.joblib`.

- [ ] **Step 3: Execute Notebooks 01 & 02 via `nbconvert` and verify outputs**

Run:
`py -3.14 -m jupyter nbconvert --to notebook --execute --inplace notebooks/01_eda_dan_inspeksi_data.ipynb`
`py -3.14 -m jupyter nbconvert --to notebook --execute --inplace notebooks/02_preprocessing_dan_split.ipynb`
Expected: Both exit with code 0; `data/processed/dataset_split.npz` and `models/scaler.joblib` exist.

- [ ] **Step 4: Commit**

`git add notebooks/01_eda_dan_inspeksi_data.ipynb notebooks/02_preprocessing_dan_split.ipynb reports/figures/ && git commit -m "feat: add and execute EDA (01) and preprocessing/split (02) notebooks"`

---

### Task 4: Notebook 03 (ML Klasik) & Notebook 04 (Deep Learning 1D-CNN)

**Files:**
- Create: `notebooks/03_baseline_ml_klasik.ipynb`
- Create: `notebooks/04_deep_learning_1dcnn.ipynb`
- Generated outputs: `models/best_lr.joblib`, `models/best_rf.joblib`, `models/best_xgb.joblib`, `models/best_1dcnn.pt`, `reports/figures/ml_val_comparison.png`, `reports/figures/1dcnn_training_curves.png`

**Interfaces:**
- Consumes: `data/processed/dataset_split.npz`, `src.features.extract_features_batch`, `src.cnn_model.CNN1D`.
- Produces: Saved best models in `models/` for Notebook 05.

- [ ] **Step 1: Create `notebooks/03_baseline_ml_klasik.ipynb`**

Include opening Markdown cell, load `dataset_split.npz`, extract time+FFT features (`extract_features_batch`) for Train, Val, and Test (recording extraction time per sample for later comparison), train **Logistic Regression** (simple linear baseline), **Random Forest**, and **XGBoost**, tune hyperparameters using **Val set only**, plot Val accuracy/F1 comparison (`reports/figures/ml_val_comparison.png`), and save `models/best_lr.joblib`, `models/best_rf.joblib`, `models/best_xgb.joblib`.

- [ ] **Step 2: Create `notebooks/04_deep_learning_1dcnn.ipynb`**

Include opening Markdown cell, check GPU/CPU (`torch.cuda.is_available()`), build PyTorch `DataLoader` on normalized raw windows `(N, 1, 2048)` (shuffle Train only), train `CNN1D` with `CrossEntropyLoss` + `Adam` + `ReduceLROnPlateau` + Early Stopping & Model Checkpoint on `val_loss` -> `models/best_1dcnn.pt`, plot Train vs Val Loss & Accuracy (`reports/figures/1dcnn_training_curves.png`).

- [ ] **Step 3: Execute Notebooks 03 & 04 via `nbconvert` and verify saved models**

Run:
`py -3.14 -m jupyter nbconvert --to notebook --execute --inplace notebooks/03_baseline_ml_klasik.ipynb`
`py -3.14 -m jupyter nbconvert --to notebook --execute --inplace notebooks/04_deep_learning_1dcnn.ipynb`
Expected: Both exit with code 0; `best_lr.joblib`, `best_rf.joblib`, `best_xgb.joblib`, `best_1dcnn.pt` exist in `models/`.

- [ ] **Step 4: Commit**

`git add notebooks/03_baseline_ml_klasik.ipynb notebooks/04_deep_learning_1dcnn.ipynb reports/figures/ && git commit -m "feat: add and execute Classic ML (03) and 1D-CNN (04) training notebooks"`

---

### Task 5: Notebook 05 (Evaluasi Akhir & Demo Inferensi) & `README.md`

**Files:**
- Create: `notebooks/05_evaluasi_dan_demo_inferensi.ipynb`
- Create: `README.md`
- Generated outputs: `reports/figures/cm_*.png`, `reports/figures/model_comparison.png`, `reports/figures/demo_inference.png`

**Interfaces:**
- Consumes: `data/processed/dataset_split.npz`, `models/*`, `src.features`, `src.cnn_model`, `src.data_utils`.
- Produces: Final Test evaluation table, Confusion Matrices, `demo_inferensi(sample_idx, model_name)` function, and `README.md`.

- [ ] **Step 1: Create `notebooks/05_evaluasi_dan_demo_inferensi.ipynb`**

Include opening Markdown cell, load `X_test, y_test, class_names` and all 4 models (`Logistic Regression`, `Random Forest`, `XGBoost`, `1D-CNN`), evaluate strictly on Test set, compute Accuracy, Macro F1-Score, and average inference time per sample in ms (including feature extraction time for ML models), display comparison table + bar chart (`reports/figures/model_comparison.png`), plot Confusion Matrices (`reports/figures/cm_ml_models.png` / `cm_1dcnn.png`), and implement `demo_inferensi(sample_idx=0, model_name='1D-CNN')` showing time+FFT plot, predicted class, confidence (%), and true label.

- [ ] **Step 2: Execute Notebook 05 via `nbconvert` and verify outputs**

Run: `py -3.14 -m jupyter nbconvert --to notebook --execute --inplace notebooks/05_evaluasi_dan_demo_inferensi.ipynb`
Expected: Exits with code 0; all confusion matrices and comparison figures exist in `reports/figures/`.

- [ ] **Step 3: Write `README.md`**

Document project overview, directory structure, anti-leakage chronological split methodology, model comparison summary (from actual Notebook 05 output), and step-by-step instructions to run Notebooks 01–05.

- [ ] **Step 4: Final verification & commit**

Run `py -3.14 -m pytest tests/ -v` and `git status`.
Commit: `git add notebooks/05_evaluasi_dan_demo_inferensi.ipynb README.md reports/figures/ && git commit -m "feat: add final evaluation, inference demo notebook (05), and README"`
