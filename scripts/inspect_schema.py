from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "dataset" / "raw"
REPORT_DIR = BASE_DIR / "reports" / "quality"

file_path = RAW_DIR / "aa_dataset-tickets-multi-lang-5-2-50-version.csv"

df = pd.read_csv(file_path, low_memory=False)

# Kolom yang berisi teks bebas.
# Nilainya tidak dicetak untuk menghindari paparan informasi pribadi.
sensitive_text_columns = ["body", "answer", "subject"]

results = []

print("=" * 65)
print("PEMERIKSAAN STRUKTUR DAN TIPE DATA")
print("=" * 65)

for column in df.columns:

    dtype = str(df[column].dtype)
    missing = int(df[column].isna().sum())
    unique = int(df[column].nunique())

    if column in sensitive_text_columns:
        category = "Teks bebas"
    elif column.startswith("tag_"):
        category = "Tag"
    else:
        category = "Kategorikal"

    results.append({
        "kolom": column,
        "tipe_data": dtype,
        "jumlah_unik": unique,
        "jumlah_kosong": missing,
        "kategori": category
    })

    print(f"\nKolom       : {column}")
    print(f"Tipe data   : {dtype}")
    print(f"Nilai unik  : {unique}")
    print(f"Nilai kosong: {missing}")
    print(f"Kategori    : {category}")

# Menyimpan hasil pemeriksaan.
schema = pd.DataFrame(results)

schema.to_csv(
    REPORT_DIR / "schema_analysis.csv",
    index=False
)

print("\n" + "=" * 65)
print("PEMERIKSAAN STRUKTUR SELESAI")
print("Laporan: reports/quality/schema_analysis.csv")
print("=" * 65)
