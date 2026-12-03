import numpy as np
import torch
from pathlib import Path

from src.data_utils import (
    CLASS_NAMES,
    load_raw_signals,
    chronological_split_and_window,
    fit_transform_scaler,
)
from src.features import FEATURE_NAMES, extract_features_batch
from src.cnn_model import CNN1D


def test_ir014_loads_exact_x175_key():
    signals = load_raw_signals(Path("data/raw"))
    assert len(signals) == 10
    assert set(signals.keys()) == set(CLASS_NAMES)
    assert signals["IR_014"].shape == (381890,)


def test_chronological_split_and_window_no_leakage():
    dummy = {
        c: np.arange(20480, dtype=np.float64) + idx * 100000
        for idx, c in enumerate(CLASS_NAMES)
    }
    X_tr, y_tr, X_va, y_va, X_te, y_te = chronological_split_and_window(
        dummy, window_size=2048
    )
    assert X_tr.shape[1:] == (2048,)
    assert X_va.shape[1:] == (2048,)
    assert X_te.shape[1:] == (2048,)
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


def test_bearing_predictor_test_sample():
    from src.inference import BearingPredictor

    predictor = BearingPredictor(Path("."))
    res = predictor.predict_test_sample(0, "1D-CNN")
    assert res["pred_label"] in CLASS_NAMES
    assert res["true_label"] in CLASS_NAMES
    assert 0.0 <= res["confidence"] <= 100.0
    assert len(res["probs"]) == 10
    assert np.isclose(sum(res["probs"].values()), 100.0, atol=1e-2)


def test_bearing_predictor_raw_mat_file():
    from src.inference import BearingPredictor

    predictor = BearingPredictor(Path("."))
    res = predictor.predict_mat_file(Path("data/raw/IR014_1_175.mat"), window_idx=0, model_name="XGBoost")
    assert res["pred_label"] in CLASS_NAMES
    assert len(res["signal"]) == 2048
    assert res["true_label"] == "IR_014 (Raw .mat)"


def test_gui_toggle_source_mode():
    import tkinter as tk
    from app_gui import BearingInferenceGUI
    from src.inference import BearingPredictor

    predictor = BearingPredictor(Path("."))
    root = tk.Tk()
    try:
        app = BearingInferenceGUI(root, predictor)
        app.source_mode.set("mat")
        app._toggle_source_mode()
        assert app.mat_frame.winfo_manager() == "pack"
        app.source_mode.set("test")
        app._toggle_source_mode()
        assert app.test_frame.winfo_manager() == "pack"
    finally:
        root.destroy()

