from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "dataset" / "raw"
REPORT_DIR = BASE_DIR / "reports" / "quality"

main_file = RAW_DIR / "aa_dataset-tickets-multi-lang-5-2-50-version.csv"
compare_file = RAW_DIR / "dataset-tickets-multi-lang-4-20k.csv"

# ==========================================
# 1. MEMBACA DATASET
# ==========================================

df_main = pd.read_csv(main_file, low_memory=False)
df_compare = pd.read_csv(compare_file, low_memory=False)

print("=" * 65)
print("PEMERIKSAAN MENDALAM DATASET VERSI 14")
print("=" * 65)

# ==========================================
# 2. PEMERIKSAAN NILAI KOSONG PER KOLOM
# ==========================================

missing = pd.DataFrame({
    "kolom": df_main.columns,
    "jumlah_kosong": df_main.isna().sum().values,
    "persentase_kosong": (
        df_main.isna().mean().values * 100
    ).round(2)
})

missing = missing.sort_values(
    "persentase_kosong",
    ascending=False
)

print("\nNILAI KOSONG PER KOLOM:")
print(missing.to_string(index=False))

missing.to_csv(
    REPORT_DIR / "missing_per_column.csv",
    index=False
)

# ==========================================
# 3. MEMBANDINGKAN KOLOM ANTAR DATASET
# ==========================================

common_columns = sorted(
    set(df_main.columns) & set(df_compare.columns)
)

print("\nJUMLAH KOLOM YANG SAMA:", len(common_columns))
print("DAFTAR KOLOM:", common_columns)

# ==========================================
# 4. MEMERIKSA IRISAN DATA
# ==========================================


def normalize(df):
    return (
        df[common_columns]
        .fillna("<NULL>")
        .astype(str)
    )


main_data = normalize(df_main)
compare_data = normalize(df_compare)

main_keys = pd.util.hash_pandas_object(
    main_data, index=False
)

compare_keys = pd.util.hash_pandas_object(
    compare_data, index=False
)

main_set = set(main_keys)
compare_set = set(compare_keys)

intersection = main_set & compare_set

main_match = main_keys.isin(intersection).sum()
compare_match = compare_keys.isin(intersection).sum()

print("\nHASIL PERBANDINGAN:")
print("Jumlah kombinasi unik versi 14:", len(main_set))
print("Jumlah kombinasi unik versi 4-20k:", len(compare_set))
print("Kombinasi unik yang sama:", len(intersection))

print(
    "Baris versi 14 yang cocok:",
    int(main_match)
)

print(
    "Baris versi 4-20k yang cocok:",
    int(compare_match)
)

print(
    "Persentase versi 4-20k yang cocok:",
    round(compare_match / len(df_compare) * 100, 2),
    "%"
)

print("\nPEMERIKSAAN SELESAI")
