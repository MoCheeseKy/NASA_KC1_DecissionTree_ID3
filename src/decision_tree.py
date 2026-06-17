# decision_tree.py
# Implementasi Decision Tree ID3 dari scratch.
# Mencakup: Entropy, Information Gain, Recursive Tree Building, Prediction.

import math


# Konstanta
LEAF_NODE  = "LEAF"   # Tipe node daun
SPLIT_NODE = "SPLIT"  # Tipe node percabangan


# Struktur Node
def make_leaf_node(label, sample_count):
    """
    Membuat node daun yang menyimpan prediksi label akhir.
    Returns:
        dict: Representasi node daun.
    """
    return {
        "type"         : LEAF_NODE,
        "label"        : label,
        "sample_count" : sample_count,
    }


def make_split_node(feature_index, feature_name, children, sample_count):
    """
    Membuat node percabangan yang menyimpan fitur split dan cabang-cabangnya.
    Returns:
        dict: Representasi node split.
    """
    return {
        "type"          : SPLIT_NODE,
        "feature_index" : feature_index,
        "feature_name"  : feature_name,
        "children"      : children,
        "sample_count"  : sample_count,
    }


### ----- Fungsi Entropy & Information Gain (Inti ID3) ----- ###

def compute_entropy(y):
    """
    Menghitung Shannon Entropy dari sekumpulan label.
    Returns:
        float: Nilai entropy (antara 0 dan log2(|kelas|)).
    """
    n = len(y)
    if n == 0:
        return 0.0

    # Hitung frekuensi setiap kelas
    counts = {}
    for label in y:
        counts[label] = counts.get(label, 0) + 1

    entropy = 0.0
    for count in counts.values():
        probability = count / n
        if probability > 0:
            entropy -= probability * math.log2(probability)

    return entropy


def compute_information_gain(y_parent, subsets_y):
    """
    Menghitung Information Gain dari sebuah split.
    Formula: IG(S, A) = H(S) - Σ (|S_v| / |S|) * H(S_v)
    Returns:
        float: Nilai Information Gain.
    """
    n_parent = len(y_parent)
    parent_entropy = compute_entropy(y_parent)

    # Hitung weighted entropy dari semua subset
    weighted_entropy = 0.0
    for subset_y in subsets_y:
        weight = len(subset_y) / n_parent
        weighted_entropy += weight * compute_entropy(subset_y)

    return parent_entropy - weighted_entropy


def find_best_split(X, y, feature_names):
    """
    Menemukan fitur terbaik untuk melakukan split berdasarkan Information Gain.
    Returns:
        tuple: (best_feature_index, best_feature_name, best_gain)
               Mengembalikan (-1, None, 0) jika tidak ada split yang berguna.
    """
    n_features = len(feature_names)
    best_gain         = -1.0
    best_feature_index = -1
    best_feature_name  = None

    for j in range(n_features):
        # Kelompokkan label berdasarkan nilai fitur ke-j
        value_to_labels = {}
        for i, row in enumerate(X):
            val = row[j]
            value_to_labels.setdefault(val, []).append(y[i])

        subsets_y = list(value_to_labels.values())

        # Hitung Information Gain untuk split ini
        gain = compute_information_gain(y, subsets_y)

        if gain > best_gain:
            best_gain          = gain
            best_feature_index = j
            best_feature_name  = feature_names[j]

    return best_feature_index, best_feature_name, best_gain


### ----- Recursive Tree Building ----- ###

def get_majority_label(y):
    """
    Mengembalikan label dengan frekuensi terbanyak.
    Digunakan untuk membuat leaf node saat kondisi stop terpenuhi.
    Returns:
        str: Label mayoritas.
    """
    counts = {}
    for label in y:
        counts[label] = counts.get(label, 0) + 1
    return max(counts, key=counts.get)


def build_tree(X, y, feature_names, max_depth=None, min_samples_split=2, depth=0):
    """
    Membangun Decision Tree secara rekursif menggunakan algoritma ID3.
    Kondisi berhenti (base case):
    1. Semua label sama → buat leaf.
    2. Tidak ada fitur tersisa → buat leaf dengan label mayoritas.
    3. Data kosong → buat leaf (tidak seharusnya terjadi).
    4. max_depth tercapai → buat leaf dengan label mayoritas.
    5. Jumlah sample < min_samples_split → buat leaf.
    6. Information gain terbaik = 0 → buat leaf.

    Returns:
        dict: Node (leaf atau split).
    """
    n_samples = len(y)

    # --- Base Case 1: Data kosong ---
    if n_samples == 0:
        return make_leaf_node(label="false", sample_count=0)

    # --- Base Case 2: Semua label sama ---
    unique_labels = set(y)
    if len(unique_labels) == 1:
        return make_leaf_node(label=y[0], sample_count=n_samples)

    # --- Base Case 3: Tidak ada fitur tersisa ---
    if len(feature_names) == 0:
        majority = get_majority_label(y)
        return make_leaf_node(label=majority, sample_count=n_samples)

    # --- Base Case 4: Kedalaman maksimum tercapai ---
    if max_depth is not None and depth >= max_depth:
        majority = get_majority_label(y)
        return make_leaf_node(label=majority, sample_count=n_samples)

    # --- Base Case 5: Terlalu sedikit sample ---
    if n_samples < min_samples_split:
        majority = get_majority_label(y)
        return make_leaf_node(label=majority, sample_count=n_samples)

    # --- Cari split terbaik ---
    best_idx, best_name, best_gain = find_best_split(X, y, feature_names)

    # --- Base Case 6: Gain = 0, tidak ada split yang bermanfaat ---
    if best_gain <= 0:
        majority = get_majority_label(y)
        return make_leaf_node(label=majority, sample_count=n_samples)

    # --- Split data berdasarkan fitur terbaik ---
    value_to_data = {}  # { nilai_fitur: (sub_X, sub_y) }
    for i, row in enumerate(X):
        val = row[best_idx]
        if val not in value_to_data:
            value_to_data[val] = ([], [])
        value_to_data[val][0].append(row)
        value_to_data[val][1].append(y[i])

    # --- Buat fitur dan data untuk level berikutnya ---
    # Hapus fitur yang sudah dipakai dari daftar
    remaining_feature_names = [
        name for j, name in enumerate(feature_names) if j != best_idx
    ]

    children = {}
    for val, (sub_X, sub_y) in value_to_data.items():
        # Hapus kolom fitur yang sudah dipakai dari sub_X
        sub_X_reduced = [
            [row[j] for j in range(len(row)) if j != best_idx]
            for row in sub_X
        ]

        children[val] = build_tree(
            sub_X_reduced,
            sub_y,
            remaining_feature_names,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            depth=depth + 1,
        )

    return make_split_node(
        feature_index=best_idx,
        feature_name=best_name,
        children=children,
        sample_count=n_samples,
    )


### ----- Prediction ----- ###

def predict_one(node, row, feature_names):
    """
    Memprediksi label untuk satu baris data.
    Returns:
        str: Label prediksi ('true' atau 'false').
    """
    # Jika ini leaf node, kembalikan labelnya
    if node["type"] == LEAF_NODE:
        return node["label"]

    # Ambil nilai fitur yang digunakan untuk split
    feature_name  = node["feature_name"]

    # Cari index fitur ini di feature_names saat ini
    if feature_name not in feature_names:
        # Fitur tidak ditemukan (tidak seharusnya terjadi jika data konsisten)
        return node.get("majority_label", "false")

    feature_idx = feature_names.index(feature_name)
    val = row[feature_idx]

    # Jika nilai tidak ada di cabang yang diketahui, fallback ke cabang terbanyak
    if val not in node["children"]:
        # Pilih cabang dengan sample terbanyak
        best_child = max(
            node["children"].values(),
            key=lambda child: child["sample_count"]
        )
        # Rekonstruksi feature_names tanpa fitur yang sudah dipakai
        remaining = [f for f in feature_names if f != feature_name]
        remaining_row = [v for i, v in enumerate(row) if i != feature_idx]
        return predict_one(best_child, remaining_row, remaining)

    # Perbarui daftar fitur dan data untuk level berikutnya
    remaining_features = [f for f in feature_names if f != feature_name]
    remaining_row      = [v for i, v in enumerate(row) if i != feature_idx]

    return predict_one(node["children"][val], remaining_row, remaining_features)


def predict(tree, X, feature_names):
    """
    Memprediksi label untuk seluruh dataset.
    Returns:
        list[str]: List prediksi label.
    """
    return [predict_one(tree, row, feature_names) for row in X]


### ----- Utilitas Pohon ----- ###

def count_nodes(node):
    """
    Menghitung total jumlah node dalam pohon.
    Returns:
        int: Total node.
    """
    if node["type"] == LEAF_NODE:
        return 1
    return 1 + sum(count_nodes(child) for child in node["children"].values())


def get_tree_depth(node):
    """
    Menghitung kedalaman maksimum pohon.
    Returns:
        int: Kedalaman maksimum.
    """
    if node["type"] == LEAF_NODE:
        return 0
    if not node["children"]:
        return 0
    return 1 + max(get_tree_depth(child) for child in node["children"].values())


def print_tree(node, feature_names=None, indent=0, max_display_depth=4):
    """
    Mencetak struktur pohon secara teks (untuk debugging).
    node (dict): Node yang akan dicetak.
    feature_names (list[str] | None): Nama fitur (tidak dipakai langsung,sudah ada di node).
    indent (int): Level indentasi saat ini.
    max_display_depth (int): Batas kedalaman tampilan.
    """
    prefix = "  " * indent

    if node["type"] == LEAF_NODE:
        print(f"{prefix}[LEAF] Prediksi: {node['label']} "
              f"(n={node['sample_count']})")
        return

    if indent >= max_display_depth:
        print(f"{prefix}[...] (pohon dipotong untuk tampilan)")
        return

    print(f"{prefix}[SPLIT] Fitur: '{node['feature_name']}' "
          f"(n={node['sample_count']})")

    for val, child in sorted(node["children"].items()):
        print(f"{prefix}  ├── Jika '{node['feature_name']}' = '{val}':")
        print_tree(child, indent=indent + 2,
                   max_display_depth=max_display_depth)