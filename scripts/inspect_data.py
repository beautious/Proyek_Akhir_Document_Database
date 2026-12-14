from pathlib import Path
import pandas as pd

# Lokasi folder proyek
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "dataset" / "raw"

# Mengambil semua file CSV
csv_files = sorted(RAW_DIR.glob("*.csv"))

print("=" * 70)
print("LAPORAN EKSPLORASI DATASET")
print("=" * 70)

if not csv_files:
    print("Tidak ada file CSV ditemukan!")
    raise SystemExit

for file_path in csv_files:
    print("\n" + "=" * 70)
    print(f"NAMA FILE: {file_path.name}")
    print("=" * 70)

    try:
        # Membaca CSV dengan deteksi encoding
        df = None
        encoding_used = None

        for encoding in ["utf-8", "utf-8-sig", "cp1252", "latin1"]:
            try:
                df = pd.read_csv(
                    file_path,
                    encoding=encoding,
                    low_memory=False
                )
                encoding_used = encoding
                break
            except UnicodeDecodeError:
                continue

        if df is None:
            print("Gagal membaca: masalah encoding.")
            continue

        # Informasi dasar
        print(f"Encoding       : {encoding_used}")
        print(f"Jumlah baris   : {len(df):,}")
        print(f"Jumlah kolom   : {len(df.columns)}")
        print(f"Duplikasi baris: {df.duplicated().sum():,}")

        print("\nDAFTAR KOLOM DAN TIPE DATA:")
        for column in df.columns:
            print(f"- {column}: {df[column].dtype}")

        print("\nJUMLAH NILAI KOSONG:")
        missing = df.isnull().sum()

        for column, total in missing.items():
            print(f"- {column}: {total:,}")

        print("\nCONTOH 3 BARIS DATA:")
        print(df.head(3).to_string(index=False))

    except Exception as error:
        print(f"Gagal memeriksa file: {error}")

print("\n" + "=" * 70)
print("PEMERIKSAAN SELESAI")
print("=" * 70)
