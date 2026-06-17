# preprocessor.py
# Pipeline preprocessing: outlier capping, discretization, train-test split,
# dan oversampling untuk menangani class imbalance.

import math
import random

# Jumlah bin untuk discretization (Equal-Frequency Binning)
DEFAULT_NUM_BINS = 5

### ----- Statistik dasar ----- ###

def compute_percentile(values, percentile):
    """
    Menghitung persentil dari list nilai numerik.

    Args:
        values (list[float]): Data numerik.
        percentile (float): Persentil yang diinginkan (0-100).

    Returns:
        float: Nilai persentil.
    """
    sorted_vals = sorted(values)
    n = len(sorted_vals)
    if n == 0:
        return 0.0

    # Posisi dalam sorted list
    index = (percentile / 100.0) * (n - 1)
    lower = int(index)
    upper = lower + 1
    fraction = index - lower

    if upper >= n:
        return sorted_vals[lower]

    # Interpolasi linear
    return sorted_vals[lower] * (1 - fraction) + sorted_vals[upper] * fraction


def compute_iqr_bounds(values, multiplier=1.5):
    """
    Menghitung batas bawah dan atas untuk outlier capping berbasis IQR.
    """
    q1 = compute_percentile(values, 25)
    q3 = compute_percentile(values, 75)
    iqr = q3 - q1

    lower_bound = q1 - multiplier * iqr
    upper_bound = q3 + multiplier * iqr

    return lower_bound, upper_bound


### ----- Outlier Capping ----- ###

def fit_outlier_caps(X, feature_names, multiplier=1.5):
    """
    Menghitung batas outlier untuk setiap fitur berdasarkan data training.
    Disimpan agar bisa diaplikasikan ke data test (tanpa data leakage).
    """
    n_features = len(feature_names)
    caps = {}

    for j in range(n_features):
        col_values = [X[i][j] for i in range(len(X))]
        lower, upper = compute_iqr_bounds(col_values, multiplier)
        caps[feature_names[j]] = (lower, upper)

    return caps


def apply_outlier_caps(X, feature_names, caps):
    """
    Menerapkan capping (clipping) pada data menggunakan batas yang sudah dihitung.
    """
    capped_X = []
    for row in X:
        capped_row = []
        for j, feature in enumerate(feature_names):
            lower, upper = caps[feature]
            val = max(lower, min(upper, row[j]))
            capped_row.append(val)
        capped_X.append(capped_row)
    return capped_X


### ----- Discretization — Equal-Frequency Binning ----- ###

def fit_bins(X, feature_names, num_bins=DEFAULT_NUM_BINS):
    """
    Menghitung batas bin untuk Equal-Frequency Binning berdasarkan data training.
    Equal-Frequency: setiap bin memiliki jumlah data yang (hampir) sama.
    Ini lebih robust untuk distribusi skewed dibanding Equal-Width.
    """
    n_features = len(feature_names)
    bin_edges = {}

    for j in range(n_features):
        col_values = [X[i][j] for i in range(len(X))]

        # Hitung batas bin berdasarkan persentil
        percentiles = [
            (k / num_bins) * 100
            for k in range(1, num_bins)  # Misal num_bins=5 → 20, 40, 60, 80
        ]
        edges = [compute_percentile(col_values, p) for p in percentiles]

        # Hapus duplicate edges (bisa terjadi jika banyak nilai sama)
        unique_edges = sorted(set(edges))

        bin_edges[feature_names[j]] = unique_edges

    return bin_edges


def discretize_value(value, edges):
    """
    Mengkonversi satu nilai numerik ke label bin kategorikal.
    """
    for i, edge in enumerate(edges):
        if value <= edge:
            return f"bin_{i}"
    return f"bin_{len(edges)}"  # Masuk ke bin terakhir


def apply_discretization(X, feature_names, bin_edges):
    """
    Menerapkan discretization pada seluruh dataset.
    """
    discretized = []
    for row in X:
        disc_row = []
        for j, feature in enumerate(feature_names):
            edges = bin_edges[feature]
            disc_row.append(discretize_value(row[j], edges))
        discretized.append(disc_row)
    return discretized


### ----- Train-Test Split ----- ###

def train_test_split(X, y, test_ratio=0.2, random_seed=42):
    """
    Membagi dataset menjadi training set dan test set secara stratified.
    Stratified: proporsi kelas dipertahankan di kedua split.

    Args:
        X (list[list]): Data fitur.
        y (list[str]): Label target.
        test_ratio (float): Proporsi data test (default 20%).
        random_seed (int): Seed untuk reproducibility.

    Returns:
        tuple: (X_train, y_train, X_test, y_test)
    """
    random.seed(random_seed)

    # Kelompokkan index berdasarkan kelas
    class_indices = {}
    for i, label in enumerate(y):
        class_indices.setdefault(label, []).append(i)

    train_indices = []
    test_indices = []

    for label, indices in class_indices.items():
        shuffled = indices[:]
        random.shuffle(shuffled)

        n_test = max(1, int(len(shuffled) * test_ratio))
        test_indices.extend(shuffled[:n_test])
        train_indices.extend(shuffled[n_test:])

    # Shuffle urutan akhir
    random.shuffle(train_indices)
    random.shuffle(test_indices)

    X_train = [X[i] for i in train_indices]
    y_train = [y[i] for i in train_indices]
    X_test  = [X[i] for i in test_indices]
    y_test  = [y[i] for i in test_indices]

    return X_train, y_train, X_test, y_test


### ----- Oversampling untuk Class Imbalance (Random Oversampling) ----- ###

def oversample_minority(X, y, target_class="true", random_seed=42):
    """
    Melakukan Random Oversampling pada kelas minoritas di training set.
    Kelas minoritas digandakan secara acak sampai seimbang dengan mayoritas.

    PENTING: Hanya diaplikasikan pada TRAINING set, bukan test set.

    Args:
        X (list[list]): Data training.
        y (list[str]): Label training.
        target_class (str): Label kelas minoritas yang akan di-oversample.
        random_seed (int): Seed untuk reproducibility.

    Returns:
        tuple: (X_resampled, y_resampled)
    """
    random.seed(random_seed)

    # Pisahkan berdasarkan kelas
    minority_X, minority_y = [], []
    majority_X, majority_y = [], []

    for xi, yi in zip(X, y):
        if yi == target_class:
            minority_X.append(xi)
            minority_y.append(yi)
        else:
            majority_X.append(xi)
            majority_y.append(yi)

    n_majority = len(majority_X)
    n_minority = len(minority_X)

    if n_minority == 0:
        print("  [WARNING] Kelas minoritas tidak ditemukan. Oversampling dilewati.")
        return X, y

    # Hitung berapa banyak sample yang perlu ditambahkan
    n_to_add = n_majority - n_minority

    # Duplikasi sample dari kelas minoritas secara acak
    oversampled_X = [
        minority_X[random.randint(0, n_minority - 1)]
        for _ in range(n_to_add)
    ]
    oversampled_y = [target_class] * n_to_add

    # Gabungkan kembali
    X_resampled = majority_X + minority_X + oversampled_X
    y_resampled = majority_y + minority_y + oversampled_y

    # Shuffle hasil akhir
    combined = list(zip(X_resampled, y_resampled))
    random.shuffle(combined)
    X_resampled, y_resampled = zip(*combined)

    return list(X_resampled), list(y_resampled)


### ----- Pipeline Preprocessing Lengkap ---- ###

def run_preprocessing_pipeline(X_raw, y, feature_names, num_bins=DEFAULT_NUM_BINS):
    """
    Menjalankan seluruh pipeline preprocessing:
    1. Train-test split (stratified)
    2. Outlier capping (fit pada train, apply ke train & test)
    3. Discretization (fit pada train, apply ke train & test)
    4. Oversampling pada training set

    Args:
        X_raw (list[list[float]]): Data fitur mentah.
        y (list[str]): Label target.
        feature_names (list[str]): Nama fitur.
        num_bins (int): Jumlah bin untuk discretization.

    Returns:
        dict: Berisi X_train, y_train, X_test, y_test, bin_edges, caps, feature_names.
    """
    print("\n  [1/4] Stratified Train-Test Split (80:20)...")
    X_train_raw, y_train, X_test_raw, y_test = train_test_split(
        X_raw, y, test_ratio=0.2, random_seed=42
    )
    print(f"        Training: {len(X_train_raw)}, Test: {len(X_test_raw)}")

    print("\n  [2/4] Outlier Capping (IQR 1.5x)...")
    caps = fit_outlier_caps(X_train_raw, feature_names)
    X_train_capped = apply_outlier_caps(X_train_raw, feature_names, caps)
    X_test_capped  = apply_outlier_caps(X_test_raw,  feature_names, caps)

    print("\n  [3/4] Discretization (Equal-Frequency Binning)...")
    bin_edges = fit_bins(X_train_capped, feature_names, num_bins=num_bins)
    X_train_disc = apply_discretization(X_train_capped, feature_names, bin_edges)
    X_test_disc  = apply_discretization(X_test_capped,  feature_names, bin_edges)

    print("\n  [4/4] Oversampling kelas minoritas pada Training Set...")
    before_count = sum(1 for yi in y_train if yi == "true")
    X_train_balanced, y_train_balanced = oversample_minority(
        X_train_disc, y_train, target_class="true"
    )
    after_count = sum(1 for yi in y_train_balanced if yi == "true")
    print(f"        Defect sebelum oversampling : {before_count}")
    print(f"        Defect setelah oversampling : {after_count}")

    return {
        "X_train"      : X_train_balanced,
        "y_train"      : y_train_balanced,
        "X_test"       : X_test_disc,
        "y_test"       : y_test,
        "bin_edges"    : bin_edges,
        "caps"         : caps,
        "feature_names": feature_names,
    }