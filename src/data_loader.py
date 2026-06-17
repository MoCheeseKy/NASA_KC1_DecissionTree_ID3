# =============================================================================
# data_loader.py
# Bertanggung jawab membaca dan memvalidasi dataset NASA KC1 dari file CSV.
# =============================================================================

import csv
import os

# Nama kolom target dalam dataset KC1
TARGET_COLUMN = "defects"

# Semua nama fitur yang diharapkan ada di KC1
EXPECTED_FEATURES = [

    # Jumlah total baris kode dalam suatu modul program
    "loc",

    # Tingkat kerumitan alur program (if, loop, switch, dll)
    "v(g)",

    # Kerumitan logika inti yang sulit disederhanakan
    "ev(g)",

    # Kerumitan desain atau struktur modul program
    "iv(g)",

    # Total panjang program berdasarkan operator dan operand
    "n",

    # Ukuran atau volume keseluruhan program
    "v",

    # Tingkat kesederhanaan program
    "l",

    # Tingkat kesulitan program untuk dipahami
    "d",

    # Perkiraan kemampuan yang dibutuhkan untuk membuat program
    "i",

    # Perkiraan usaha yang diperlukan untuk mengembangkan program
    "e",

    # Perkiraan jumlah bug yang mungkin muncul
    "b",

    # Perkiraan waktu yang dibutuhkan untuk membuat program
    "t",

    # Jumlah baris kode yang berisi logika program
    "lOCode",

    # Jumlah baris komentar pada kode
    "lOComment",

    # Jumlah baris kosong dalam kode
    "lOBlank",

    # Jumlah baris yang berisi kode dan komentar sekaligus
    "lOCodeAndComment",

    # Jumlah operator unik yang digunakan
    # contoh: +, -, if, while, dan lain-lain
    "uniq_Op",

    # Jumlah operand unik yang digunakan
    # contoh: variabel dan konstanta
    "uniq_Opnd",

    # Total seluruh operator yang digunakan dalam program
    "total_Op",

    # Total seluruh operand yang digunakan dalam program
    "total_Opnd",

    # Jumlah percabangan yang ada dalam program
    "branchCount"
]


def load_csv(filepath):
    """
    Membaca file CSV dan mengembalikan header dan data mentah.
    Returns:
        tuple: (header: list[str], data: list[list[str]])
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File tidak ditemukan: {filepath}")

    header = []
    data = []

    with open(filepath, newline="", encoding="utf-8") as csv_file:
        reader = csv.reader(csv_file)

        # Baca baris pertama sebagai header
        raw_header = next(reader, None)
        if raw_header is None:
            raise ValueError("File CSV kosong.")

        # Bersihkan nama kolom dari whitespace
        header = [col.strip().lower() for col in raw_header]

        # Baca semua baris data
        for line_num, row in enumerate(reader, start=2):
            if len(row) != len(header):
                # Lewati baris yang tidak sesuai panjangnya (baris rusak)
                print(f"  [WARNING] Baris {line_num} dilewati: "
                      f"jumlah kolom tidak sesuai ({len(row)} vs {len(header)}).")
                continue
            data.append([val.strip() for val in row])

    return header, data


def validate_columns(header):
    """
    Memvalidasi bahwa semua kolom yang diperlukan ada di dataset.
    Raises:
        ValueError: Jika kolom target atau fitur penting tidak ditemukan.
    """
    if TARGET_COLUMN not in header:
        raise ValueError(
            f"Kolom target '{TARGET_COLUMN}' tidak ditemukan.\n"
            f"Kolom yang tersedia: {header}"
        )

    missing = [f for f in EXPECTED_FEATURES if f not in header]
    if missing:
        print(f"  [WARNING] Fitur berikut tidak ditemukan di dataset: {missing}")


def parse_numeric(value):
    """
    Mengkonversi string ke float. Mengembalikan None jika gagal.
    Returns:
        float | None
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def parse_target(value):
    """
    Mengkonversi nilai target ('true'/'false') ke boolean string standar.
    Mengembalikan None jika nilai tidak dikenali.
    Returns:
        str | None: 'true', 'false', atau None.
    """
    normalized = value.strip().lower()
    if normalized in ("true", "1", "yes", "y"):
        return "true"
    if normalized in ("false", "0", "no", "n"):
        return "false"
    return None


def load_kc1(filepath):
    """
    Fungsi utama untuk memuat dataset KC1.
    Melakukan parsing, validasi, dan konversi tipe data.
    Returns:
        tuple:
            - feature_names (list[str]): Nama-nama kolom fitur.
            - X (list[list[float]]): Data fitur (numerik).
            - y (list[str]): Label target ('true' atau 'false').
    """
    print(f"  Membaca dataset dari: {filepath}")
    header, raw_data = load_csv(filepath)
    validate_columns(header)

    # Cari index kolom target
    target_index = header.index(TARGET_COLUMN)

    # Ambil nama-nama fitur (semua kolom kecuali target)
    feature_names = [col for i, col in enumerate(header) if i != target_index]

    X = []  # Matriks fitur
    y = []  # Vektor label

    skipped = 0
    for row in raw_data:
        # Parse nilai target
        target_val = parse_target(row[target_index])
        if target_val is None:
            skipped += 1
            continue

        # Parse nilai-nilai fitur
        features = []
        row_valid = True
        for i, val in enumerate(row):
            if i == target_index:
                continue
            numeric_val = parse_numeric(val)
            if numeric_val is None:
                # Baris dengan nilai fitur tidak valid dilewati
                skipped += 1
                row_valid = False
                break
            features.append(numeric_val)

        if row_valid:
            X.append(features)
            y.append(target_val)

    print(f"  Total baris dimuat   : {len(X)}")
    print(f"  Total baris dilewati : {skipped}")
    print(f"  Jumlah fitur         : {len(feature_names)}")

    return feature_names, X, y