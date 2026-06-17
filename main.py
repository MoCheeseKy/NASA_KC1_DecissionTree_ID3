# =============================================================================
# main.py
# Entry point program. Menjalankan eksperimen Software Defect Prediction
# menggunakan dataset NASA KC1 dan algoritma Decision Tree ID3.
#
# Eksperimen: Oversampling + berbagai nilai max_depth [3, 5, 8, 10, 12]
# =============================================================================

import os
import sys
import csv

# Tambahkan folder src ke Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

# pyrefly: ignore [missing-import]
from data_loader   import load_kc1
# pyrefly: ignore [missing-import]
from preprocessor  import (
    train_test_split,
    fit_outlier_caps, apply_outlier_caps,
    fit_bins, apply_discretization,
    oversample_minority,
)
# pyrefly: ignore [missing-import]
from decision_tree import build_tree, predict, get_tree_depth
# pyrefly: ignore [missing-import]
from evaluator     import evaluate


### Config:
DATASET_PATH    = os.path.join("data", "kc1.csv")
RESULTS_CSV     = os.path.join("res", "experiment_results.csv")
NUM_BINS        = 5    # Jumlah bin untuk Equal-Frequency Discretization
MIN_SAMPLES     = 5    # Minimal sample untuk node melakukan split
TEST_RATIO      = 0.2  # Proporsi data test (80% train, 20% test)
RANDOM_SEED     = 42   # Seed untuk reproducibility
# Daftar nilai max_depth yang akan dieksperimen
DEPTHS_TO_TEST  = [3, 5, 8, 10, 12]


# ---------------------------------------------------------------------------
# Context Manager: Suppress stdout (sembunyikan log internal)
# ---------------------------------------------------------------------------

class SuppressPrint:
    """Context manager untuk menyembunyikan output terminal sementara."""
    def __enter__(self):
        self._original_stdout = sys.stdout
        sys.stdout = open(os.devnull, "w")

    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stdout.close()
        sys.stdout = self._original_stdout


# ---------------------------------------------------------------------------
# Fungsi: Jalankan satu eksperimen untuk satu nilai depth
# ---------------------------------------------------------------------------

def run_single_depth(depth, X_train, y_train, X_test, y_test, feature_names):
    """
    Membangun pohon, memprediksi, dan mengevaluasi untuk satu nilai max_depth.

    Args:
        depth (int): Nilai max_depth yang diuji.
        X_train (list): Data training (sudah didiscrete dan dioversample).
        y_train (list): Label training.
        X_test  (list): Data test (sudah didiscrete).
        y_test  (list): Label test.
        feature_names (list): Nama-nama fitur.

    Returns:
        dict: Hasil metrik evaluasi beserta informasi depth aktual pohon.
    """
    # Bangun Decision Tree ID3
    tree = build_tree(
        X_train, y_train,
        feature_names,
        max_depth=depth,
        min_samples_split=MIN_SAMPLES,
    )

    # Prediksi pada test set
    y_pred = predict(tree, X_test, feature_names)

    # Hitung semua metrik evaluasi
    metrics = evaluate(y_test, y_pred, positive_class="true")

    # Simpan kedalaman aktual pohon (bisa lebih rendah dari depth yang diminta)
    metrics["actual_depth"] = get_tree_depth(tree)

    return metrics


# ---------------------------------------------------------------------------
# Fungsi: Simpan seluruh hasil eksperimen ke CSV
# ---------------------------------------------------------------------------

def save_results_to_csv(results, filepath):
    """
    Menyimpan seluruh hasil eksperimen ke file CSV menggunakan csv standard library.

    Args:
        results (list[dict]): List berisi dict hasil tiap eksperimen.
        filepath (str): Path file CSV output.
    """
    # Pastikan folder res/ ada
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    fieldnames = ["Phase", "Experiment", "Oversampling", "MaxDepth", "Actual_Depth", "Accuracy", "Precision", "Recall", "F1_Score"]

    with SuppressPrint():
        # Keep SuppressPrint if needed elsewhere, but not here
        pass

    try:
        with open(filepath, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()

            for r in results:
                writer.writerow({
                    "Phase"        : r["phase"],
                    "Experiment"   : r["experiment"],
                    "Oversampling" : r["oversampling"],
                    "MaxDepth"     : r["max_depth"],
                    "Actual_Depth" : r["actual_depth"],
                    "Accuracy"     : round(r["accuracy"],  4),
                    "Precision"    : round(r["precision"], 4),
                    "Recall"       : round(r["recall"],    4),
                    "F1_Score"     : round(r["f1_score"],  4),
                })
    except PermissionError:
        print(f"\n[ERROR] Tidak dapat menyimpan file '{filepath}'.")
        print("Bisa jadi file tersebut sedang dibuka di aplikasi lain (misalnya Excel).")
        print("Harap tutup file tersebut lalu coba jalankan kembali.")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Fungsi: Pilih model terbaik berdasarkan prioritas metrik
# ---------------------------------------------------------------------------

def select_best_model(results):
    """
    Memilih model terbaik HANYA dari Phase 2.
    Prioritas: (1) Recall tertinggi → (2) F1 tertinggi → (3) Accuracy tertinggi
    """
    best = None
    for r in results:
        if r["phase"] != 2:
            continue

        if best is None:
            best = r
            continue

        # Prioritas 1: Recall lebih tinggi
        if r["recall"] > best["recall"]:
            best = r
        elif r["recall"] == best["recall"]:
            # Prioritas 2: F1 Score lebih tinggi
            if r["f1_score"] > best["f1_score"]:
                best = r
            elif r["f1_score"] == best["f1_score"]:
                # Prioritas 3: Accuracy lebih tinggi
                if r["accuracy"] > best["accuracy"]:
                    best = r

    return best


# ---------------------------------------------------------------------------
# Program Utama
# ---------------------------------------------------------------------------

def main():
    # --- Validasi file dataset ---
    if not os.path.exists(DATASET_PATH):
        print(f"[ERROR] Dataset tidak ditemukan: {DATASET_PATH}")
        sys.exit(1)

    # --- Load dataset (log internal disembunyikan) ---
    with SuppressPrint():
        feature_names, X_raw, y = load_kc1(DATASET_PATH)

    # --- Preprocessing Pipeline ---
    # Semua step preprocessing menggunakan data training saja (no data leakage)
    with SuppressPrint():
        # [1] Stratified Train-Test Split
        X_train_raw, y_train_base, X_test_raw, y_test = train_test_split(
            X_raw, y, test_ratio=TEST_RATIO, random_seed=RANDOM_SEED
        )

        # [2] Outlier Capping (fit pada train, apply ke train & test)
        caps           = fit_outlier_caps(X_train_raw, feature_names, multiplier=1.5)
        X_train_capped = apply_outlier_caps(X_train_raw, feature_names, caps)
        X_test_capped  = apply_outlier_caps(X_test_raw,  feature_names, caps)

        # [3] Discretization (fit pada train, apply ke train & test)
        bin_edges    = fit_bins(X_train_capped, feature_names, num_bins=NUM_BINS)
        X_train_disc = apply_discretization(X_train_capped, feature_names, bin_edges)
        X_test_disc  = apply_discretization(X_test_capped,  feature_names, bin_edges)

        # [4] Oversampling kelas minoritas hanya pada training set
        X_train_balanced, y_train_balanced = oversample_minority(
            X_train_disc, y_train_base, target_class="true", random_seed=RANDOM_SEED
        )

    # --- Info Dataset ---
    print("\nDatasets:")
    print(f"  Samples  : {len(X_raw)}")
    print(f"  Features : {len(feature_names)}")

    # --- Info Eksperimen ---
    print("\nSummary:")
    print("  Phase 1 : Oversampling Validation")
    print("  Phase 2 : Depth Tuning")
    print(f"\n  Total Experiments : {2 + len(DEPTHS_TO_TEST)}")
    print(f"\n  Hasil eksperimen disimpan ke: {os.path.abspath(RESULTS_CSV)}")

    all_results = []

    # --- Phase 1: Model Validation ---

    # 1. Baseline Test
    with SuppressPrint():
        metrics_base = run_single_depth(
            None,
            X_train_disc, y_train_base,  # Tanpa oversampling
            X_test_disc, y_test,
            feature_names,
        )
    metrics_base.update({
        "phase": 1,
        "experiment": "Baseline",
        "oversampling": "No",
        "max_depth": "Unlimited"
    })
    all_results.append(metrics_base)

    # 2. Oversampling Test
    with SuppressPrint():
        metrics_os = run_single_depth(
            None,
            X_train_balanced, y_train_balanced,  
            X_test_disc, y_test,
            feature_names,
        )
    metrics_os.update({
        "phase": 1,
        "experiment": "Oversampling Only",
        "oversampling": "Yes",
        "max_depth": "Unlimited"
    })
    all_results.append(metrics_os)

    # --- Phase 2: Depth Tuning ---
    
    for depth in DEPTHS_TO_TEST:
        with SuppressPrint():
            metrics = run_single_depth(
                depth,
                X_train_balanced, y_train_balanced,
                X_test_disc, y_test,
                feature_names,
            )
        metrics.update({
            "phase": 2,
            "experiment": f"Oversampling + Depth {depth}",
            "oversampling": "Yes",
            "max_depth": depth
        })
        all_results.append(metrics)

    # --- Simpan Semua Hasil ke CSV ---
    save_results_to_csv(all_results, RESULTS_CSV)

    # --- Pilih Model Terbaik ---
    best = select_best_model(all_results)

    # --- Tampilkan Best Model ---
    print("\n-------------------------------------------------")
    print("  Best Model (Phase 2, prioritas: Recall > F1 > Accuracy)")
    print("-------------------------------------------------")
    print(f"  Experiment : {best['experiment']}")
    print(f"  MaxDepth   : {best['max_depth']} (aktual: {best['actual_depth']})")
    print(f"  Accuracy   : {best['accuracy']*100:.2f}%")
    print(f"  Precision  : {best['precision']*100:.2f}%")
    print(f"  Recall     : {best['recall']*100:.2f}%")
    print(f"  F1 Score   : {best['f1_score']*100:.2f}%")
    print("=================================================")


if __name__ == "__main__":
    main()