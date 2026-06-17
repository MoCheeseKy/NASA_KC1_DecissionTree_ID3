# evaluator.py
# Menghitung semua metrik evaluasi untuk klasifikasi biner.
# Dirancang khusus untuk skenario Software Defect Prediction.

### ----- Confusion Matrix ----- ###

def build_confusion_matrix(y_true, y_pred, positive_class="true"):
    """
    Membangun confusion matrix biner.
    Return dict berisi TP, TN, FP, FN.
    """
    tp = tn = fp = fn = 0

    for true_label, pred_label in zip(y_true, y_pred):
        actual_positive = (true_label == positive_class)
        pred_positive   = (pred_label == positive_class)

        if actual_positive and pred_positive:
            tp += 1   # Defect → diprediksi Defect (benar)
        elif not actual_positive and not pred_positive:
            tn += 1   # Non-defect → diprediksi Non-defect (benar)
        elif not actual_positive and pred_positive:
            fp += 1   # Non-defect → diprediksi Defect (false alarm)
        else:
            fn += 1   # Defect → diprediksi Non-defect (missed defect!)

    return {"TP": tp, "TN": tn, "FP": fp, "FN": fn}


def compute_accuracy(cm):
    """
    Akurasi: proporsi prediksi yang benar dari seluruh prediksi.
    Accuracy = (TP + TN) / (TP + TN + FP + FN)
    Returns: float: Nilai akurasi (0–1).
    """
    total = cm["TP"] + cm["TN"] + cm["FP"] + cm["FN"]
    if total == 0:
        return 0.0
    return (cm["TP"] + cm["TN"]) / total


def compute_precision(cm):
    """
    Precision: dari semua yang diprediksi defect, berapa yang benar?
    Precision = TP / (TP + FP)
    Tinggi → sedikit false alarm.
    Returns: float: Nilai precision (0–1).
    """
    denominator = cm["TP"] + cm["FP"]
    if denominator == 0:
        return 0.0
    return cm["TP"] / denominator


def compute_recall(cm):
    """
    Recall (Probability of Detection / PD):
    Dari semua modul yang benar-benar defect, berapa yang berhasil ditangkap?
    Recall = TP / (TP + FN)

    Ini adalah metrik TERPENTING dalam Software Defect Prediction.
    FN = defect yang terlewat = risiko tinggi di produksi.
    Returns: float: Nilai recall (0–1).
    """
    denominator = cm["TP"] + cm["FN"]
    if denominator == 0:
        return 0.0
    return cm["TP"] / denominator


def compute_f1_score(cm):
    """
    F1-Score: harmonic mean dari Precision dan Recall.
    F1 = 2 * (Precision * Recall) / (Precision + Recall)
    Digunakan ketika class imbalance tinggi.
    Returns: float: Nilai F1-score (0–1).
    """
    precision = compute_precision(cm)
    recall    = compute_recall(cm)
    denominator = precision + recall

    if denominator == 0:
        return 0.0
    return 2 * (precision * recall) / denominator


def compute_false_positive_rate(cm):
    """
    False Positive Rate (PF / Probability of False Alarm):
    Dari semua yang non-defect, berapa yang salah diprediksi defect?
    PF = FP / (FP + TN)
    Rendah → sedikit false alarm.
    Returns: float: Nilai FPR (0–1).
    """
    denominator = cm["FP"] + cm["TN"]
    if denominator == 0:
        return 0.0
    return cm["FP"] / denominator


def evaluate(y_true, y_pred, positive_class="true"):
    """
    Menghitung seluruh metrik evaluasi sekaligus.
    Returns: dict Semua metrik evaluasi.
    """
    cm = build_confusion_matrix(y_true, y_pred, positive_class)

    return {
        "confusion_matrix" : cm,
        "accuracy"         : compute_accuracy(cm),
        "precision"        : compute_precision(cm),
        "recall"           : compute_recall(cm),
        "f1_score"         : compute_f1_score(cm),
        "false_positive_rate": compute_false_positive_rate(cm),
    }


def print_evaluation_report(metrics, title="HASIL EVALUASI"):
    """
    Mencetak laporan evaluasi lengkap dengan format yang rapi.
    """
    separator = "=" * 55
    cm = metrics["confusion_matrix"]

    print(f"\n{separator}")
    print(f"  {title}")
    print(separator)

    print("\n  CONFUSION MATRIX:")
    print(f"  + {'-'*18} + {'-'*10} + {'-'*10} +")
    print(f"  | {'':18} | {'Pred: defect':^10} | {'Pred: clean':^10} |")
    print(f"  + {'-'*18} + {'-'*10} + {'-'*10} +")
    print(f"  | {'Actual: defect':18} | {cm['TP']:^10} | {cm['FN']:^10} |")
    print(f"  | {'Actual: clean':18} | {cm['FP']:^10} | {cm['TN']:^10} |")
    print(f"  + {'-'*18} + {'-'*10} + {'-'*10} +")

    print("\n  METRIK EVALUASI:")
    print(f"  {'Accuracy':<30}: {metrics['accuracy']:.4f}  "
          f"({metrics['accuracy']*100:.2f}%)")
    print(f"  {'Precision':<30}: {metrics['precision']:.4f}")
    print(f"  {'Recall (PD / Sensitivity)':<30}: {metrics['recall']:.4f}")
    print(f"  {'F1-Score':<30}: {metrics['f1_score']:.4f}")
    print(f"  {'False Positive Rate (PF)':<30}: "
          f"{metrics['false_positive_rate']:.4f}")

    print(f"\n  INTERPRETASI:")
    tp, fp, fn, tn = cm["TP"], cm["FP"], cm["FN"], cm["TN"]
    total_defect   = tp + fn
    total_clean    = fp + tn
    total          = tp + fp + fn + tn

    print(f"  - Total modul uji                     : {total}")
    print(f"  - Modul defect sebenarnya             : {total_defect}")
    print(f"  - Modul clean sebenarnya              : {total_clean}")
    print(f"  - Defect berhasil ditangkap (TP)      : {tp} dari {total_defect}")
    print(f"  - Defect terlewat (FN)                : {fn} "
          f"<- {fn} modul defect lolos ke produksi!")
    print(f"  - False alarm (FP)                    : {fp}")
    print(separator)