from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import json
import re

# ==========================================
# 1. KONFIGURASI DIREKTORI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "dataset" / "raw"
PROCESSED_DIR = BASE_DIR / "dataset" / "processed"
REPORT_DIR = BASE_DIR / "reports" / "quality"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

SOURCE_FILE = (
    RAW_DIR /
    "aa_dataset-tickets-multi-lang-5-2-50-version.csv"
)

OUTPUT_FILE = PROCESSED_DIR / "tickets.jsonl"

SUMMARY_FILE = REPORT_DIR / "transform_summary.csv"
PRIVACY_FILE = REPORT_DIR / "privacy_review.csv"

SOURCE_NAME = SOURCE_FILE.name

# ==========================================
# 2. POLA PEMERIKSAAN PRIVASI
# ==========================================

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

PHONE_PATTERN = re.compile(
    r"(?<!\w)\+?\d[\d\s().-]{7,}\d(?!\w)"
)

# ==========================================
# 3. FUNGSI PENANGANAN DATA
# ==========================================


def clean_value(value):
    """Mengubah nilai kosong menjadi None."""

    if pd.isna(value):
        return None

    value = str(value).strip()

    if value == "":
        return None

    return value


def sanitize_text(value, row_id, column, privacy_records):
    """
    Menyamarkan kandidat email dan nomor telepon.
    Isi asli tidak ditampilkan dalam laporan.
    """

    value = clean_value(value)

    if value is None:
        return None

    email_matches = EMAIL_PATTERN.findall(value)
    phone_matches = PHONE_PATTERN.findall(value)

    if email_matches:
        privacy_records.append({
            "source_row_id": row_id,
            "kolom": column,
            "jenis": "email",
            "jumlah_kandidat": len(email_matches)
        })

        value = EMAIL_PATTERN.sub("[EMAIL_REDACTED]", value)

    if phone_matches:
        privacy_records.append({
            "source_row_id": row_id,
            "kolom": column,
            "jenis": "nomor_telepon",
            "jumlah_kandidat": len(phone_matches)
        })

        value = PHONE_PATTERN.sub("[PHONE_REDACTED]", value)

    return value


# ==========================================
# 4. MEMBACA DATASET SUMBER
# ==========================================

print("=" * 65)
print("TRANSFORMASI DATASET CSV KE JSONL")
print("=" * 65)

if not SOURCE_FILE.exists():
    raise FileNotFoundError(
        f"Dataset tidak ditemukan: {SOURCE_FILE}"
    )

df = pd.read_csv(
    SOURCE_FILE,
    encoding="utf-8",
    low_memory=False
)

print(f"\nDataset sumber : {SOURCE_NAME}")
print(f"Jumlah baris   : {len(df)}")
print(f"Jumlah kolom   : {len(df.columns)}")

# Memastikan kolom sumber tersedia.
required_columns = [
    "subject", "body", "answer",
    "type", "queue", "priority",
    "language", "version"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Kolom wajib tidak ditemukan: {missing_columns}"
    )

tag_columns = [
    f"tag_{i}" for i in range(1, 9)
]

available_tags = [
    col for col in tag_columns
    if col in df.columns
]

if not available_tags:
    raise ValueError("Kolom tag tidak ditemukan.")

# ==========================================
# 5. TRANSFORMASI MENJADI DOKUMEN JSON
# ==========================================

privacy_records = []
documents = []

import_time = datetime.now(
    timezone.utc
).isoformat()

for index, row in df.iterrows():

    # Nomor baris sumber dimulai dari 1.
    row_id = index + 1

    # Mengumpulkan tag yang tersedia.
    tags = []

    for col in available_tags:
        tag = clean_value(row[col])

        if tag is not None:
            tags.append(tag)

    # Membuat dokumen tiket.
    document = {}

    # Informasi sumber.
    document["source_dataset"] = SOURCE_NAME
    document["source_row_id"] = row_id

    # Informasi tiket.
    document["subject"] = sanitize_text(
        row["subject"], row_id, "subject",
        privacy_records
    )

    document["body"] = sanitize_text(
        row["body"], row_id, "body",
        privacy_records
    )

    document["answer"] = sanitize_text(
        row["answer"], row_id, "answer",
        privacy_records
    )

    # Kategori tiket.
    document["type"] = clean_value(row["type"])
    document["queue"] = clean_value(row["queue"])
    document["priority"] = clean_value(row["priority"])
    document["language"] = clean_value(row["language"])

    # Mempertahankan tipe angka.
    document["version"] = int(row["version"])

    # Transformasi delapan kolom tag menjadi array.
    document["tags"] = tags

    # Metadata impor.
    document["import_metadata"] = {
        "source_format": "CSV",
        "imported_at": import_time,
        "import_status": "transformed"
    }

    documents.append(document)

# ==========================================
# 6. VALIDASI HASIL TRANSFORMASI
# ==========================================

assert len(documents) == len(df), (
    "Jumlah dokumen tidak sesuai dengan jumlah baris sumber."
)

assert len({
    doc["source_row_id"] for doc in documents
}) == len(documents), (
    "Ditemukan source_row_id yang tidak unik."
)

for doc in documents:

    assert doc["body"] is not None
    assert doc["source_dataset"] == SOURCE_NAME
    assert isinstance(doc["tags"], list)
    assert isinstance(doc["version"], int)

# ==========================================
# 7. MENYIMPAN JSONL
# ==========================================

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as file:

    for document in documents:

        file.write(
            json.dumps(
                document,
                ensure_ascii=False
            ) + "\n"
        )

# ==========================================
# 8. MENYIMPAN LAPORAN TRANSFORMASI
# ==========================================

summary = pd.DataFrame([{
    "dataset": SOURCE_NAME,
    "jumlah_baris_sumber": len(df),
    "jumlah_dokumen": len(documents),
    "jumlah_gagal": 0,
    "jumlah_tag": len(available_tags),
    "format_output": "JSONL"
}])

summary.to_csv(
    SUMMARY_FILE,
    index=False
)

# ==========================================
# 9. MENYIMPAN LAPORAN PRIVASI
# ==========================================

privacy_df = pd.DataFrame(
    privacy_records,
    columns=[
        "source_row_id",
        "kolom",
        "jenis",
        "jumlah_kandidat"
    ]
)

privacy_df.to_csv(
    PRIVACY_FILE,
    index=False
)

# ==========================================
# 10. MENAMPILKAN HASIL
# ==========================================

print("\n" + "=" * 65)
print("HASIL TRANSFORMASI")
print("=" * 65)

print(f"Baris sumber       : {len(df)}")
print(f"Dokumen berhasil   : {len(documents)}")
print("Dokumen gagal      : 0")
print(f"Kandidat privasi   : {len(privacy_records)}")

print("\nFILE OUTPUT:")
print(f"JSONL       : {OUTPUT_FILE}")
print(f"Summary     : {SUMMARY_FILE}")
print(f"Privacy     : {PRIVACY_FILE}")

print("\nTRANSFORMASI SELESAI")
print("=" * 65)
