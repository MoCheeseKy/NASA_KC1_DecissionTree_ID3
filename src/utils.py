# utils.py
# Fungsi-fungsi pembantu yang digunakan di seluruh project.

import math

def count_values(data, column_index):
    """
    Menghitung frekuensi setiap nilai unik pada kolom tertentu.
    """
    counts = {}
    for row in data:
        value = row[column_index]
        counts[value] = counts.get(value, 0) + 1
    return counts

def get_column(data, column_index):
    """
    Mengambil seluruh nilai dari satu kolom.
    """
    return [row[column_index] for row in data]

def unique_values(data, column_index):
    """
    Mengambil nilai unik dari suatu kolom.
    """
    return set(get_column(data, column_index))

def transpose(data):
    """
    Transpose dataset (list of rows → list of columns).
    """
    if not data:
        return []
    num_cols = len(data[0])
    return [[row[i] for row in data] for i in range(num_cols)]

def print_separator(char="=", length=60):
    """Mencetak garis pemisah untuk output yang rapi."""
    print(char * length)

def print_header(title):
    """Mencetak header dengan format rapi."""
    print_separator()
    print(f"  {title}")
    print_separator()