from pathlib import Path
from collections import defaultdict
import pandas as pd
import re

# ==================================================
# 1. PENGATURAN LOKASI
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "dataset" / "raw"
REPORT_DIR = BASE_DIR / "reports" / "quality"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

CSV_FILES = sorted(RAW_DIR.glob("*.csv"))

# Kolom yang akan dianalisis distribusinya
CATEGORY_COLUMNS = [
    "language",
    "priority",
    "type",
    "queue",
    "business_type"
]

# Pola indikasi informasi pribadi
PII_PATTERNS = {
    "Email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "Nomor telepon": r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)"
}

# Menyimpan hasil analisis
summary_results = []
duplicate_results = []
distribution_results = []
privacy_results = []

# Untuk membandingkan baris antarfile
dataset_data = {}


# ==================================================
# 2. MEMBACA DATASET
# ==================================================

def read_csv(file_path):
    encodings = ["utf-8", "utf-8-sig", "cp1252", "latin1"]

    for encoding in encodings:
        try:
            df = pd.read_csv(
                file_path,
                encoding=encoding,
                low_memory=False
            )
            return df, encoding
        except UnicodeDecodeError:
            continue

    raise ValueError("Encoding CSV tidak dapat dibaca.")


# ==================================================
# 3. ANALISIS SETIAP DATASET
# ==================================================

print("=" * 70)
print("ANALISIS KUALITAS DATASET")
print("=" * 70)

if not CSV_FILES:
    raise SystemExit("Tidak ada file CSV di dataset/raw.")

for file_path in CSV_FILES:

    print("\n" + "=" * 70)
    print("DATASET:", file_path.name)
    print("=" * 70)

    try:
        df, encoding = read_csv(file_path)

        dataset_data[file_path.name] = df

        rows, columns = df.shape
        duplicates = int(df.duplicated().sum())
        missing_cells = int(df.isna().sum().sum())

        print("Jumlah baris       :", f"{rows:,}")
        print("Jumlah kolom       :", columns)
        print("Encoding           :", encoding)
        print("Duplikasi internal :", f"{duplicates:,}")
        print("Total nilai kosong :", f"{missing_cells:,}")

        summary_results.append({
            "dataset": file_path.name,
            "jumlah_baris": rows,
            "jumlah_kolom": columns,
            "encoding": encoding,
            "duplikasi_internal": duplicates,
            "total_nilai_kosong": missing_cells
        })

        # ------------------------------------------
        # 3A. DISTRIBUSI KATEGORI
        # ------------------------------------------

        print("\nDISTRIBUSI KATEGORI:")

        for column in CATEGORY_COLUMNS:

            if column not in df.columns:
                continue

            counts = (
                df[column]
                .fillna("(Kosong)")
                .astype(str)
                .value_counts()
            )

            print(f"\n{column.upper()}:")

            for value, total in counts.head(15).items():
                print(f"  {value}: {total:,}")

                distribution_results.append({
                    "dataset": file_path.name,
                    "kolom": column,
                    "kategori": value,
                    "jumlah": int(total)
                })

        # ------------------------------------------
        # 3B. PEMERIKSAAN INDIKASI PRIVASI
        # ------------------------------------------

        print("\nPEMERIKSAAN INDIKASI PRIVASI:")

        text_columns = df.select_dtypes(
            include=["object", "string"]
        ).columns

        for column in text_columns:

            values = df[column].dropna().astype(str)
            email_count = 0
            phone_count = 0

            for value in values:
                email_count += len(
                    re.findall(PII_PATTERNS["Email"], value)
                )

                phone_count += len(
                    re.findall(PII_PATTERNS["Nomor telepon"], value)
                )

            if email_count > 0 or phone_count > 0:
                print(
                    f"  {column}: "
                    f"indikasi email={email_count}, "
                    f"indikasi telepon={phone_count}"
                )

            privacy_results.append({
                "dataset": file_path.name,
                "kolom": column,
                "indikasi_email": email_count,
                "indikasi_telepon": phone_count
            })

    except Exception as error:
        print("GAGAL:", error)


# ==================================================
# 4. PEMERIKSAAN DUPLIKASI ANTARFILE
# ==================================================

print("\n" + "=" * 70)
print("PEMERIKSAAN DUPLIKASI ANTARFILE")
print("=" * 70)

file_names = list(dataset_data.keys())

for i in range(len(file_names)):
    for j in range(i + 1, len(file_names)):

        file_a = file_names[i]
        file_b = file_names[j]

        df_a = dataset_data[file_a]
        df_b = dataset_data[file_b]

        common_columns = sorted(
            set(df_a.columns) & set(df_b.columns)
        )

        if not common_columns:
            continue

        # Membandingkan berdasarkan kolom yang sama
        data_a = df_a[common_columns].copy()
        data_b = df_b[common_columns].copy()

        data_a = data_a.fillna("<NULL>").astype(str)
        data_b = data_b.fillna("<NULL>").astype(str)

        hash_a = set(
            pd.util.hash_pandas_object(
                data_a, index=False
            )
        )

        hash_b = set(
            pd.util.hash_pandas_object(
                data_b, index=False
            )
        )

        overlap = len(hash_a & hash_b)

        print(f"\n{file_a}")
        print(f"VS {file_b}")
        print("Kolom yang dibandingkan:", len(common_columns))
        print("Jumlah kandidat baris sama:", f"{overlap:,}")

        duplicate_results.append({
            "dataset_1": file_a,
            "dataset_2": file_b,
            "jumlah_kolom_dibandingkan": len(common_columns),
            "kandidat_baris_sama": overlap
        })


# ==================================================
# 5. MENYIMPAN LAPORAN
# ==================================================

pd.DataFrame(summary_results).to_csv(
    REPORT_DIR / "summary_quality.csv",
    index=False
)

pd.DataFrame(distribution_results).to_csv(
    REPORT_DIR / "distribution.csv",
    index=False
)

pd.DataFrame(privacy_results).to_csv(
    REPORT_DIR / "privacy_check.csv",
    index=False
)

pd.DataFrame(duplicate_results).to_csv(
    REPORT_DIR / "cross_dataset_duplicates.csv",
    index=False
)

print("\n" + "=" * 70)
print("ANALISIS KUALITAS SELESAI")
print("=" * 70)

print("Laporan tersimpan di:", REPORT_DIR)
print("1. summary_quality.csv")
print("2. distribution.csv")
print("3. privacy_check.csv")
print("4. cross_dataset_duplicates.csv")
