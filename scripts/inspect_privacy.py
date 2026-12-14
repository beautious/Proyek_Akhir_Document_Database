from pathlib import Path
import json
import re
import pandas as pd

# ==========================================
# 1. KONFIGURASI DIREKTORI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "dataset" / "processed" / "tickets.jsonl"
REPORT_DIR = BASE_DIR / "reports" / "quality"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = REPORT_DIR / "privacy_inspection.csv"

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
# 3. MEMBACA DATA JSONL
# ==========================================

print("=" * 65)
print("PEMERIKSAAN PRIVASI DATA JSONL")
print("=" * 65)

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"File tidak ditemukan: {INPUT_FILE}"
    )

documents = []

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            documents.append(json.loads(line))

print(f"\nJumlah dokumen: {len(documents)}")

# ==========================================
# 4. MEMERIKSA HASIL PENYAMARAN
# ==========================================

total_email_redacted = 0
total_phone_redacted = 0

remaining_email = 0
remaining_phone = 0

inspection_records = []

text_columns = ["subject", "body", "answer"]

for doc in documents:

    row_id = doc.get("source_row_id")

    for column in text_columns:

        value = doc.get(column)

        if not isinstance(value, str):
            continue

        email_count = value.count("[EMAIL_REDACTED]")
        phone_count = value.count("[PHONE_REDACTED]")

        total_email_redacted += email_count
        total_phone_redacted += phone_count

        remaining_email += len(
            EMAIL_PATTERN.findall(value)
        )

        remaining_phone += len(
            PHONE_PATTERN.findall(value)
        )

        if email_count > 0 or phone_count > 0:
            inspection_records.append({
                "source_row_id": row_id,
                "kolom": column,
                "email_disamarkan": email_count,
                "telepon_disamarkan": phone_count
            })

# ==========================================
# 5. MENYIMPAN LAPORAN
# ==========================================

report = pd.DataFrame(
    inspection_records,
    columns=[
        "source_row_id",
        "kolom",
        "email_disamarkan",
        "telepon_disamarkan"
    ]
)

report.to_csv(
    OUTPUT_FILE,
    index=False
)

# ==========================================
# 6. MENAMPILKAN HASIL
# ==========================================

print("\n" + "=" * 65)
print("HASIL PEMERIKSAAN PRIVASI")
print("=" * 65)

print(f"Email disamarkan       : {total_email_redacted}")
print(f"Telepon disamarkan     : {total_phone_redacted}")

print(f"Email belum disamarkan : {remaining_email}")
print(f"Telepon belum disamarkan: {remaining_phone}")

print("\nLAPORAN:")
print(OUTPUT_FILE)

print("\nPEMERIKSAAN PRIVASI SELESAI")
print("=" * 65)
