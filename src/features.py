"""Time-domain and frequency-domain (FFT) feature extraction for vibration windows."""

import numpy as np
from scipy.stats import kurtosis, skew

from src.data_utils import FS, compute_fft_spectrum

FEATURE_NAMES: list[str] = [
    "mean",
    "rms",
    "std",
    "kurtosis",
    "skewness",
    "peak_to_peak",
    "crest_factor",
    "fft_peak_freq",
    "fft_peak_mag",
    "spectral_energy",
    "spectral_centroid",
]

_EPS = 1e-12


def extract_window_features(window_1d: np.ndarray, fs: int = FS) -> np.ndarray:
    """Extract 11 statistical time-domain and FFT frequency-domain features from a 1D window."""
    w = np.asarray(window_1d, dtype=np.float64).ravel()

    mean_val = float(np.mean(w))
    rms_val = float(np.sqrt(np.mean(w ** 2)))
    std_val = float(np.std(w))
    ptp_val = float(np.ptp(w))
    peak_abs = float(np.max(np.abs(w)))
    crest_val = peak_abs / max(rms_val, _EPS)

    if std_val < _EPS:
        kurt_val = 0.0
        skew_val = 0.0
    else:
        kurt_val = float(kurtosis(w, fisher=True, bias=False))
        skew_val = float(skew(w, bias=False))

    freqs, mag = compute_fft_spectrum(w, fs=fs)
    peak_idx = int(np.argmax(mag))
    fft_peak_freq = float(freqs[peak_idx])
    fft_peak_mag = float(mag[peak_idx])
    spectral_energy = float(np.sum(mag ** 2))
    mag_sum = float(np.sum(mag))
    spectral_centroid = float(np.sum(freqs * mag) / max(mag_sum, _EPS))

    return np.array(
        [
            mean_val,
            rms_val,
            std_val,
            kurt_val,
            skew_val,
            ptp_val,
            crest_val,
            fft_peak_freq,
            fft_peak_mag,
            spectral_energy,
            spectral_centroid,
        ],
        dtype=np.float64,
    )


def extract_features_batch(X_windows: np.ndarray, fs: int = FS) -> np.ndarray:
    """Extract feature matrix of shape (N, 11) from windows of shape (N, window_size)."""
    if len(X_windows) == 0:
        return np.empty((0, len(FEATURE_NAMES)), dtype=np.float64)
    return np.vstack([extract_window_features(w, fs=fs) for w in X_windows])
