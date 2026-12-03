"""Reusable inference engine for CWRU Bearing Fault Classification GUI and scripts."""

import time
from pathlib import Path
import joblib
import numpy as np
import scipy.io as sio
import torch

from src.cnn_model import CNN1D
from src.data_utils import CLASS_NAMES, FILE_MAPPING, FS, compute_fft_spectrum
from src.features import extract_features_batch

MODEL_NAMES: list[str] = [
    "1D-CNN",
    "XGBoost",
    "Random Forest",
    "Logistic Regression",
]


class BearingPredictor:
    """Loads trained ML/DL models, scaler, and Test set for single-window inference."""

    def __init__(self, project_root: str | Path = ".") -> None:
        self.root = Path(project_root)
        data = np.load(self.root / "data" / "processed" / "dataset_split.npz")
        self.X_test: np.ndarray = data["X_test"]
        self.y_test: np.ndarray = data["y_test"]
        self.class_names: list[str] = list(data["class_names"])
        self.window_size: int = int(self.X_test.shape[1])

        models_dir = self.root / "models"
        self.scaler = joblib.load(models_dir / "scaler.joblib")
        self.ml_models = {
            "Logistic Regression": joblib.load(models_dir / "best_lr.joblib"),
            "Random Forest": joblib.load(models_dir / "best_rf.joblib"),
            "XGBoost": joblib.load(models_dir / "best_xgb.joblib"),
        }

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.cnn_model = CNN1D(num_classes=len(self.class_names)).to(self.device)
        self.cnn_model.load_state_dict(
            torch.load(models_dir / "best_1dcnn.pt", map_location=self.device, weights_only=True)
        )
        self.cnn_model.eval()

        self._filename_to_info = {
            fname: (cls_name, key) for cls_name, (fname, key) in FILE_MAPPING.items()
        }

    def get_test_indices_by_class(self, class_filter: str = "Semua Kelas") -> list[int]:
        """Return Test sample indices matching class_filter (or all indices)."""
        if class_filter == "Semua Kelas" or class_filter not in self.class_names:
            return list(range(len(self.X_test)))
        cls_idx = self.class_names.index(class_filter)
        return [int(i) for i in np.where(self.y_test == cls_idx)[0]]

    def _predict_scaled_window(
        self,
        scaled_signal: np.ndarray,
        model_name: str,
        true_label: str,
        sample_label: str,
    ) -> dict:
        """Run inference on an already Z-score scaled 1D window and return structured results."""
        t0 = time.perf_counter()
        if model_name == "1D-CNN":
            x_t = torch.tensor(scaled_signal, dtype=torch.float32).view(1, 1, -1).to(self.device)
            with torch.no_grad():
                probs_arr = torch.softmax(self.cnn_model(x_t), dim=1).cpu().numpy()[0]
        elif model_name in self.ml_models:
            feats = extract_features_batch(scaled_signal[np.newaxis, :], fs=FS)
            probs_arr = self.ml_models[model_name].predict_proba(feats)[0]
        else:
            raise ValueError(f"Model tidak dikenal: {model_name}")
        inference_ms = (time.perf_counter() - t0) * 1000.0

        pred_idx = int(np.argmax(probs_arr))
        pred_label = self.class_names[pred_idx]
        confidence = float(probs_arr[pred_idx] * 100.0)
        freqs, fft_mag = compute_fft_spectrum(scaled_signal, fs=FS)

        return {
            "sample_label": sample_label,
            "model_name": model_name,
            "signal": scaled_signal,
            "freqs": freqs,
            "fft_mag": fft_mag,
            "true_label": true_label,
            "pred_label": pred_label,
            "confidence": confidence,
            "is_correct": pred_label == true_label if true_label in self.class_names else None,
            "probs": {cls: float(probs_arr[i] * 100.0) for i, cls in enumerate(self.class_names)},
            "inference_ms": inference_ms,
        }

    def predict_test_sample(self, sample_idx: int, model_name: str = "1D-CNN") -> dict:
        """Predict a single sample from the unseen Test set."""
        if not (0 <= sample_idx < len(self.X_test)):
            raise IndexError(f"sample_idx harus di antara 0 dan {len(self.X_test) - 1}")
        sig = np.asarray(self.X_test[sample_idx], dtype=np.float64)
        true_label = self.class_names[int(self.y_test[sample_idx])]
        return self._predict_scaled_window(
            sig, model_name=model_name, true_label=true_label, sample_label=f"Test #{sample_idx}"
        )

    def get_mat_window_count(self, mat_path: str | Path) -> int:
        """Return number of non-overlapping 2048-sample windows available in a .mat file."""
        sig, _ = self._load_mat_1d(Path(mat_path))
        return max(1, len(sig) // self.window_size)

    def _load_mat_1d(self, path: Path) -> tuple[np.ndarray, str]:
        """Load 1D Drive End array and inferred label from a .mat file."""
        mat_data = sio.loadmat(path)
        if path.name in self._filename_to_info:
            cls_name, key = self._filename_to_info[path.name]
            true_label = f"{cls_name} (Raw .mat)"
        else:
            de_keys = [k for k in mat_data.keys() if k.endswith("_DE_time")]
            if not de_keys:
                de_keys = [
                    k for k in mat_data.keys()
                    if not k.startswith("__") and isinstance(mat_data[k], np.ndarray) and mat_data[k].size >= self.window_size
                ]
            if not de_keys:
                raise KeyError(f"Tidak ditemukan sinyal vibrasi yang valid di {path.name}")
            key = sorted(de_keys)[0]
            true_label = f"{path.stem} (Raw .mat)"
        return np.asarray(mat_data[key], dtype=np.float64).ravel(), true_label

    def predict_mat_file(
        self,
        mat_path: str | Path,
        window_idx: int = 0,
        model_name: str = "1D-CNN",
    ) -> dict:
        """Load a raw .mat file, slice a 2048-sample window, scale with Train scaler, and predict."""
        path = Path(mat_path)
        raw_sig, true_label = self._load_mat_1d(path)
        max_windows = len(raw_sig) // self.window_size
        if not (0 <= window_idx < max_windows):
            raise IndexError(f"window_idx harus di antara 0 dan {max_windows - 1}")

        start = window_idx * self.window_size
        raw_window = raw_sig[start : start + self.window_size]
        scaled_window = self.scaler.transform(raw_window.reshape(-1, 1)).ravel()
        return self._predict_scaled_window(
            scaled_window,
            model_name=model_name,
            true_label=true_label,
            sample_label=f"{path.name} [Win #{window_idx}]",
        )
