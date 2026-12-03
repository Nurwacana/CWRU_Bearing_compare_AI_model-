"""Utilities for loading raw CWRU .mat signals, chronological splitting, scaling, and FFT."""

from pathlib import Path
import numpy as np
import scipy.io as sio
from sklearn.preprocessing import StandardScaler

FS: int = 48000

CLASS_NAMES: list[str] = [
    "Normal",
    "Ball_007",
    "Ball_014",
    "Ball_021",
    "IR_007",
    "IR_014",
    "IR_021",
    "OR_007",
    "OR_014",
    "OR_021",
]

FILE_MAPPING: dict[str, tuple[str, str]] = {
    "Normal": ("Time_Normal_1_098.mat", "X098_DE_time"),
    "Ball_007": ("B007_1_123.mat", "X123_DE_time"),
    "Ball_014": ("B014_1_190.mat", "X190_DE_time"),
    "Ball_021": ("B021_1_227.mat", "X227_DE_time"),
    "IR_007": ("IR007_1_110.mat", "X110_DE_time"),
    "IR_014": ("IR014_1_175.mat", "X175_DE_time"),
    "IR_021": ("IR021_1_214.mat", "X214_DE_time"),
    "OR_007": ("OR007_6_1_136.mat", "X136_DE_time"),
    "OR_014": ("OR014_6_1_202.mat", "X202_DE_time"),
    "OR_021": ("OR021_6_1_239.mat", "X239_DE_time"),
}


def load_raw_signals(raw_dir: str | Path) -> dict[str, np.ndarray]:
    """Load Drive End 1D vibration signals for all 10 CWRU classes using exact mat keys."""
    raw_path = Path(raw_dir)
    signals: dict[str, np.ndarray] = {}
    for class_name in CLASS_NAMES:
        filename, mat_key = FILE_MAPPING[class_name]
        mat_data = sio.loadmat(raw_path / filename)
        if mat_key not in mat_data:
            raise KeyError(f"Expected key '{mat_key}' not found in {filename}")
        signals[class_name] = np.asarray(mat_data[mat_key], dtype=np.float64).ravel()
    return signals


def _window_segment(segment: np.ndarray, window_size: int) -> np.ndarray:
    """Slice a contiguous 1D signal segment into non-overlapping windows."""
    n_windows = len(segment) // window_size
    if n_windows == 0:
        return np.empty((0, window_size), dtype=np.float64)
    trimmed = segment[: n_windows * window_size]
    return trimmed.reshape(n_windows, window_size)


def chronological_split_and_window(
    signals: dict[str, np.ndarray],
    window_size: int = 2048,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Split each recording chronologically (Train/Val/Test) before windowing to prevent leakage."""
    X_train_list, y_train_list = [], []
    X_val_list, y_val_list = [], []
    X_test_list, y_test_list = [], []

    for label_idx, class_name in enumerate(CLASS_NAMES):
        sig = signals[class_name]
        n_total = len(sig)
        train_end = int(n_total * train_ratio)
        val_end = int(n_total * (train_ratio + val_ratio))

        train_w = _window_segment(sig[:train_end], window_size)
        val_w = _window_segment(sig[train_end:val_end], window_size)
        test_w = _window_segment(sig[val_end:], window_size)

        X_train_list.append(train_w)
        y_train_list.append(np.full(len(train_w), label_idx, dtype=np.int64))
        X_val_list.append(val_w)
        y_val_list.append(np.full(len(val_w), label_idx, dtype=np.int64))
        X_test_list.append(test_w)
        y_test_list.append(np.full(len(test_w), label_idx, dtype=np.int64))

    return (
        np.vstack(X_train_list),
        np.concatenate(y_train_list),
        np.vstack(X_val_list),
        np.concatenate(y_val_list),
        np.vstack(X_test_list),
        np.concatenate(y_test_list),
    )


def fit_transform_scaler(
    X_train: np.ndarray,
    X_val: np.ndarray,
    X_test: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, StandardScaler]:
    """Fit StandardScaler strictly on flattened training samples and transform all splits."""
    scaler = StandardScaler()
    scaler.fit(X_train.reshape(-1, 1))
    X_train_s = scaler.transform(X_train.reshape(-1, 1)).reshape(X_train.shape)
    X_val_s = scaler.transform(X_val.reshape(-1, 1)).reshape(X_val.shape)
    X_test_s = scaler.transform(X_test.reshape(-1, 1)).reshape(X_test.shape)
    return X_train_s, X_val_s, X_test_s, scaler


def compute_fft_spectrum(
    signal_1d: np.ndarray,
    fs: int = FS,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute single-sided FFT frequency axis and normalized magnitude spectrum."""
    n = len(signal_1d)
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    fft_vals = np.abs(np.fft.rfft(signal_1d - np.mean(signal_1d))) * (2.0 / n)
    return freqs, fft_vals
