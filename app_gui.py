"""Desktop GUI (Tkinter + Matplotlib) for CWRU Bearing Fault Classification Inference."""

import random
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_utils import FS
from src.inference import MODEL_NAMES, BearingPredictor


class BearingInferenceGUI:
    """Native desktop application for testing ML & 1D-CNN bearing fault inference."""

    def __init__(self, root: tk.Tk, predictor: BearingPredictor) -> None:
        self.root = root
        self.predictor = predictor
        self.root.title("CWRU Bearing Fault Diagnosis — Inference Testing GUI")
        self.root.geometry("1280x800")
        self.root.minsize(1080, 680)

        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")

        self.source_mode = tk.StringVar(value="test")
        self.class_filter = tk.StringVar(value="Semua Kelas")
        self.sample_idx = tk.IntVar(value=0)
        self.mat_path = tk.StringVar(value="")
        self.mat_window_idx = tk.IntVar(value=0)
        self.model_name = tk.StringVar(value=MODEL_NAMES[0])

        self.pred_var = tk.StringVar(value="-")
        self.true_var = tk.StringVar(value="-")
        self.conf_var = tk.StringVar(value="-")
        self.time_var = tk.StringVar(value="-")
        self.status_var = tk.StringVar(value="-")

        self._build_layout()
        self.run_inference()

    def _build_layout(self) -> None:
        main_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- Left Sidebar ---
        sidebar = ttk.Frame(main_pane, width=330, padding=10)
        main_pane.add(sidebar, weight=0)

        ttk.Label(
            sidebar,
            text="Predictive Maintenance\nBearing Fault Classifier",
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor=tk.W, pady=(0, 12))

        # Source selection
        src_frame = ttk.LabelFrame(sidebar, text="1. Sumber Data Input", padding=10)
        src_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Radiobutton(
            src_frame,
            text="Test Set (dataset_split.npz)",
            variable=self.source_mode,
            value="test",
            command=self._toggle_source_mode,
        ).pack(anchor=tk.W)
        ttk.Radiobutton(
            src_frame,
            text="File .mat Mentah (Custom)",
            variable=self.source_mode,
            value="mat",
            command=self._toggle_source_mode,
        ).pack(anchor=tk.W, pady=(4, 0))

        # Test Set controls
        self.test_frame = ttk.LabelFrame(sidebar, text="2. Pilih Sampel Test", padding=10)
        self.test_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(self.test_frame, text="Filter Kelas Asli:").pack(anchor=tk.W)
        cls_combo = ttk.Combobox(
            self.test_frame,
            textvariable=self.class_filter,
            values=["Semua Kelas"] + self.predictor.class_names,
            state="readonly",
        )
        cls_combo.pack(fill=tk.X, pady=(2, 8))
        cls_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_filter_change())

        ttk.Label(
            self.test_frame,
            text=f"Sample Index (0 - {len(self.predictor.X_test) - 1}):",
        ).pack(anchor=tk.W)
        idx_row = ttk.Frame(self.test_frame)
        idx_row.pack(fill=tk.X, pady=(2, 6))
        self.idx_spin = ttk.Spinbox(
            idx_row,
            from_=0,
            to=len(self.predictor.X_test) - 1,
            textvariable=self.sample_idx,
            width=10,
        )
        self.idx_spin.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(idx_row, text="Acak Sampel", command=self._pick_random_sample).pack(
            side=tk.LEFT, padx=(6, 0)
        )

        # Raw .mat controls
        self.mat_frame = ttk.LabelFrame(sidebar, text="2. Pilih File .mat Mentah", padding=10)
        ttk.Button(self.mat_frame, text="Browse File .mat...", command=self._browse_mat).pack(
            fill=tk.X
        )
        ttk.Label(self.mat_frame, textvariable=self.mat_path, wraplength=280, foreground="#555").pack(
            anchor=tk.W, pady=(4, 6)
        )
        ttk.Label(self.mat_frame, text="Window Index (2048 sampel/win):").pack(anchor=tk.W)
        self.mat_spin = ttk.Spinbox(
            self.mat_frame, from_=0, to=200, textvariable=self.mat_window_idx, width=10
        )
        self.mat_spin.pack(fill=tk.X, pady=(2, 0))

        # Model selection
        model_frame = ttk.LabelFrame(sidebar, text="3. Pilih Model", padding=10)
        model_frame.pack(fill=tk.X, pady=(0, 10))
        model_combo = ttk.Combobox(
            model_frame,
            textvariable=self.model_name,
            values=MODEL_NAMES,
            state="readonly",
        )
        model_combo.pack(fill=tk.X)
        model_combo.bind("<<ComboboxSelected>>", lambda _e: self.run_inference())

        ttk.Button(
            sidebar,
            text="Jalankan Inferensi",
            command=self.run_inference,
        ).pack(fill=tk.X, pady=(0, 12), ipady=6)

        # Results card
        res_frame = ttk.LabelFrame(sidebar, text="Hasil Prediksi", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True)

        self.pred_label_widget = ttk.Label(
            res_frame, textvariable=self.pred_var, font=("Segoe UI", 16, "bold")
        )
        self.pred_label_widget.pack(anchor=tk.W, pady=(0, 6))

        for title, var in [
            ("Label Asli:", self.true_var),
            ("Confidence:", self.conf_var),
            ("Status:", self.status_var),
            ("Waktu Inferensi:", self.time_var),
        ]:
            row = ttk.Frame(res_frame)
            row.pack(fill=tk.X, pady=2)
            ttk.Label(row, text=title, width=15, font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
            ttk.Label(row, textvariable=var, font=("Segoe UI", 10)).pack(side=tk.LEFT)

        # --- Right Plot Area ---
        plot_frame = ttk.Frame(main_pane, padding=5)
        main_pane.add(plot_frame, weight=1)

        self.fig = Figure(figsize=(9, 7), dpi=100)
        self.ax_time = self.fig.add_subplot(3, 1, 1)
        self.ax_fft = self.fig.add_subplot(3, 1, 2)
        self.ax_prob = self.fig.add_subplot(3, 1, 3)

        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _toggle_source_mode(self) -> None:
        if self.source_mode.get() == "test":
            self.mat_frame.pack_forget()
            self.test_frame.pack(fill=tk.X, pady=(0, 10), before=self.root.nametowidget(self.test_frame.winfo_parent()).winfo_children()[3])
        else:
            self.test_frame.pack_forget()
            self.mat_frame.pack(fill=tk.X, pady=(0, 10), before=self.root.nametowidget(self.mat_frame.winfo_parent()).winfo_children()[3])

    def _on_filter_change(self) -> None:
        indices = self.predictor.get_test_indices_by_class(self.class_filter.get())
        if indices:
            self.sample_idx.set(indices[0])
            self.run_inference()

    def _pick_random_sample(self) -> None:
        indices = self.predictor.get_test_indices_by_class(self.class_filter.get())
        if indices:
            self.sample_idx.set(random.choice(indices))
            self.run_inference()

    def _browse_mat(self) -> None:
        initial_dir = PROJECT_ROOT / "data" / "raw"
        path = filedialog.askopenfilename(
            title="Pilih File .mat CWRU",
            initialdir=str(initial_dir if initial_dir.exists() else PROJECT_ROOT),
            filetypes=[("MATLAB files", "*.mat"), ("All files", "*.*")],
        )
        if path:
            self.mat_path.set(path)
            try:
                n_win = self.predictor.get_mat_window_count(path)
                self.mat_spin.configure(to=max(0, n_win - 1))
                self.mat_window_idx.set(0)
                self.run_inference()
            except Exception as exc:
                messagebox.showerror("Error File .mat", str(exc))

    def run_inference(self) -> None:
        """Run inference on current selection and refresh summary card and plots."""
        try:
            model_name = self.model_name.get()
            if self.source_mode.get() == "test":
                res = self.predictor.predict_test_sample(int(self.sample_idx.get()), model_name)
            else:
                path_str = self.mat_path.get().strip()
                if not path_str:
                    return
                res = self.predictor.predict_mat_file(
                    path_str, window_idx=int(self.mat_window_idx.get()), model_name=model_name
                )
        except Exception as exc:
            messagebox.showerror("Error Inferensi", str(exc))
            return

        self.pred_var.set(res["pred_label"])
        self.true_var.set(res["true_label"])
        self.conf_var.set(f"{res['confidence']:.2f}%")
        self.time_var.set(f"{res['inference_ms']:.3f} ms")

        if res["is_correct"] is True:
            self.status_var.set("BENAR")
            self.pred_label_widget.configure(foreground="#1b7f37")
        elif res["is_correct"] is False:
            self.status_var.set("SALAH")
            self.pred_label_widget.configure(foreground="#c92a2a")
        else:
            self.status_var.set("Custom .mat")
            self.pred_label_widget.configure(foreground="#1864ab")

        self._update_plots(res)

    def _update_plots(self, res: dict) -> None:
        sig = res["signal"]
        t_ms = np.arange(len(sig)) / FS * 1000.0
        freqs = res["freqs"]
        mag = res["fft_mag"]
        mask = freqs <= 10000

        self.ax_time.clear()
        self.ax_time.plot(t_ms, sig, linewidth=0.9, color="#1f77b4")
        self.ax_time.set_title(
            f"Sinyal Vibrasi Domain Waktu — {res['sample_label']} ({res['model_name']})",
            fontsize=11,
            fontweight="bold",
        )
        self.ax_time.set_xlabel("Waktu (ms)")
        self.ax_time.set_ylabel("Z-score")
        self.ax_time.grid(True, alpha=0.3)

        self.ax_fft.clear()
        self.ax_fft.plot(freqs[mask] / 1000.0, mag[mask], linewidth=1.0, color="#d62728")
        self.ax_fft.set_title("Spektrum Frekuensi (FFT, 0 - 10 kHz)", fontsize=11, fontweight="bold")
        self.ax_fft.set_xlabel("Frekuensi (kHz)")
        self.ax_fft.set_ylabel("Magnitudo")
        self.ax_fft.grid(True, alpha=0.3)

        self.ax_prob.clear()
        classes = list(res["probs"].keys())
        probs = list(res["probs"].values())
        colors = ["#2ca02c" if c == res["pred_label"] else "#adb5bd" for c in classes]
        y_pos = np.arange(len(classes))
        self.ax_prob.barh(y_pos, probs, color=colors)
        self.ax_prob.set_yticks(y_pos)
        self.ax_prob.set_yticklabels(classes, fontsize=9)
        self.ax_prob.invert_yaxis()
        self.ax_prob.set_xlim(0, 105)
        self.ax_prob.set_xlabel("Probabilitas (%)")
        self.ax_prob.set_title("Distribusi Probabilitas 10 Kelas", fontsize=11, fontweight="bold")
        self.ax_prob.grid(True, axis="x", alpha=0.3)

        self.fig.tight_layout(pad=1.5)
        self.canvas.draw()


def main() -> None:
    predictor = BearingPredictor(PROJECT_ROOT)
    root = tk.Tk()
    app = BearingInferenceGUI(root, predictor)
    if "--smoke-test" in sys.argv:
        root.update_idletasks()
        root.destroy()
        print("GUI smoke test passed.")
        return
    root.mainloop()


if __name__ == "__main__":
    main()
