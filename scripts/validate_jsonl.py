
from pathlib import Path
import json

# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "dataset" / "processed" / "tickets.jsonl"

REQUIRED_FIELDS = [
    "source_dataset",
    "source_row_id",
    "subject",
    "body",
    "answer",
    "type",
    "queue",
    "priority",
    "language",
    "version",
    "tags",
    "import_metadata"
]

# ==========================================
# 2. INISIALISASI VALIDASI
# ==========================================

print("=" * 65)
print("VALIDASI STRUKTUR DOKUMEN JSONL")
print("=" * 65)

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"File tidak ditemukan: {INPUT_FILE}")

total_documents = 0
invalid_json = 0
missing_fields = 0
duplicate_ids = 0
invalid_tags = 0
invalid_metadata = 0
invalid_version = 0

seen_ids = set()

# ==========================================
# 3. PROSES VALIDASI JSONL
# ==========================================

with open(INPUT_FILE, "r", encoding="utf-8") as file:

    for line_number, line in enumerate(file, start=1):

        if not line.strip():
            continue

        try:
            doc = json.loads(line)
            total_documents += 1

        except json.JSONDecodeError:
            invalid_json += 1
            print(f"JSON tidak valid pada baris {line_number}")
            continue

        # Memastikan dokumen berbentuk object/dictionary
        if not isinstance(doc, dict):
            missing_fields += 1
            continue

        # Pemeriksaan kolom wajib
        if not all(field in doc for field in REQUIRED_FIELDS):
            missing_fields += 1
            continue

        # Pemeriksaan ID duplikat
        row_id = doc["source_row_id"]

        if row_id in seen_ids:
            duplicate_ids += 1
        else:
            seen_ids.add(row_id)

        # Pemeriksaan tags
        if not isinstance(doc["tags"], list) or not all(
            isinstance(tag, str) for tag in doc["tags"]
        ):
            invalid_tags += 1

        # Pemeriksaan metadata
        if not isinstance(doc["import_metadata"], dict):
            invalid_metadata += 1

        # Pemeriksaan version harus integer
        # Boolean tidak dianggap sebagai integer yang valid
        if type(doc["version"]) is not int:
            invalid_version += 1

# ==========================================
# 4. HASIL VALIDASI
# ==========================================

print("\nHASIL VALIDASI")
print("-" * 65)

print(f"Total dokumen        : {total_documents}")
print(f"JSON tidak valid     : {invalid_json}")
print(f"Kolom tidak lengkap  : {missing_fields}")
print(f"ID duplikat          : {duplicate_ids}")
print(f"Tags tidak valid     : {invalid_tags}")
print(f"Metadata tidak valid : {invalid_metadata}")
print(f"Version tidak valid  : {invalid_version}")

print("\nSTATUS:")
print("-" * 65)

if all([
    total_documents > 0,
    invalid_json == 0,
    missing_fields == 0,
    duplicate_ids == 0,
    invalid_tags == 0,
    invalid_metadata == 0,
    invalid_version == 0
]):
    print("VALIDASI BERHASIL")
else:
    print("VALIDASI MEMERLUKAN PERBAIKAN")

print("=" * 65)
