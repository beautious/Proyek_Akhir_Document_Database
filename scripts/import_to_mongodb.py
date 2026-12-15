from pathlib import Path
from datetime import datetime
import json
import sys

from pymongo import MongoClient, ReplaceOne
from pymongo.errors import BulkWriteError, PyMongoError

# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

# File input dapat diganti lewat argumen, misalnya untuk menguji pencatatan
# kesalahan:  python scripts/import_to_mongodb.py
# dataset/processed/uji_error.jsonl
if len(sys.argv) > 1:
    INPUT_FILE = Path(sys.argv[1]).resolve()
else:
    INPUT_FILE = BASE_DIR / "dataset" / "processed" / "tickets.jsonl"

REPORT_DIR = BASE_DIR / "reports"
LOG_FILE = REPORT_DIR / "import_errors.log"

MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "document_database"
COLLECTION_NAME = "tickets"

BATCH_SIZE = 1000

# Field minimal yang harus ada agar dokumen dapat diimpor
REQUIRED_FIELDS = ["source_dataset", "source_row_id"]

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. FUNGSI PENCATATAN KESALAHAN
# ==========================================

log_file = open(LOG_FILE, "w", encoding="utf-8")


def write_log(message):
    """Menulis satu baris ke file log."""
    log_file.write(message + "\n")


write_log("LOG KESALAHAN IMPOR MONGODB")
write_log(f"Waktu proses : {datetime.now().isoformat(timespec='seconds')}")
write_log(f"File input   : {INPUT_FILE}")
write_log(f"Database     : {DATABASE_NAME}.{COLLECTION_NAME}")
write_log("-" * 65)

# ==========================================
# 3. PERSIAPAN
# ==========================================

print("=" * 65)
print("IMPORT DATASET JSONL KE MONGODB")
print("=" * 65)

if not INPUT_FILE.exists():
    write_log(f"FATAL: file tidak ditemukan: {INPUT_FILE}")
    log_file.close()
    raise FileNotFoundError(INPUT_FILE)

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

total_lines = 0          # baris tidak kosong pada file
total_read = 0           # dokumen valid yang masuk antrean impor
total_inserted = 0       # dokumen baru
total_updated = 0        # dokumen lama yang berubah
total_unchanged = 0      # dokumen lama yang sama persis
error_json = 0           # baris bukan JSON valid
error_invalid = 0        # JSON valid tetapi field wajib tidak lengkap
error_write = 0          # ditolak MongoDB saat penulisan
total_batches = 0
datasets_seen = set()


def flush_batch(collection, operations, line_numbers):
    """Menulis satu batch dan mencatat kesalahan penulisan ke log."""
    global total_inserted, total_updated, total_unchanged
    global error_write, total_batches

    try:
        result = collection.bulk_write(operations, ordered=False)
        inserted = result.upserted_count
        modified = result.modified_count
        matched = result.matched_count

    except BulkWriteError as error:
        details = error.details
        inserted = details.get("nUpserted", 0)
        modified = details.get("nModified", 0)
        matched = details.get("nMatched", 0)

        for item in details.get("writeErrors", []):
            error_write += 1
            line_no = line_numbers[item["index"]]
            write_log(
                f"[PENULISAN] baris {line_no}: "
                f"kode {item.get('code')} - {item.get('errmsg')}"
            )

    total_inserted += inserted
    total_updated += modified
    total_unchanged += max(matched - modified, 0)
    total_batches += 1

    print(
        f"Batch {total_batches} selesai | "
        f"Dokumen dibaca: {total_read:,} | "
        f"Gagal: {error_json + error_invalid + error_write}"
    )


# ==========================================
# 4. PROSES IMPOR
# ==========================================

try:
    client.admin.command("ping")
    print("\nKoneksi MongoDB berhasil!")

    collection = client[DATABASE_NAME][COLLECTION_NAME]

    # Indeks unik untuk identitas data sumber
    collection.create_index(
        [("source_dataset", 1), ("source_row_id", 1)],
        unique=True
    )

    operations = []
    line_numbers = []

    with open(INPUT_FILE, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            total_lines += 1

            # a. Pemeriksaan format JSON
            try:
                document = json.loads(line)
            except json.JSONDecodeError as error:
                error_json += 1
                write_log(
                    f"[JSON] baris {line_number}: {error.msg} "
                    f"(kolom {error.colno})"
                )
                continue

            # b. Pemeriksaan struktur dokumen
            if not isinstance(document, dict):
                error_invalid += 1
                write_log(
                    f"[STRUKTUR] baris {line_number}: "
                    "dokumen bukan object JSON"
                )
                continue

            missing = [
                field for field in REQUIRED_FIELDS
                if document.get(field) is None
            ]

            if missing:
                error_invalid += 1
                write_log(
                    f"[STRUKTUR] baris {line_number}: "
                    f"field wajib tidak ada: {', '.join(missing)}"
                )
                continue

            # c. Masukkan ke antrean impor
            datasets_seen.add(document["source_dataset"])

            operations.append(
                ReplaceOne(
                    {
                        "source_dataset": document["source_dataset"],
                        "source_row_id": document["source_row_id"]
                    },
                    document,
                    upsert=True
                )
            )
            line_numbers.append(line_number)
            total_read += 1

            if len(operations) >= BATCH_SIZE:
                flush_batch(collection, operations, line_numbers)
                operations.clear()
                line_numbers.clear()

        # Sisa dokumen
        if operations:
            flush_batch(collection, operations, line_numbers)

    # ======================================
    # 5. VERIFIKASI
    # ======================================

    total_database = collection.count_documents({})

    total_source = collection.count_documents({
        "source_dataset": {"$in": list(datasets_seen)}
    })

    total_failed = error_json + error_invalid + error_write
    expected = total_lines - total_failed

    write_log("-" * 65)
    write_log(f"Baris dibaca        : {total_lines}")
    write_log(f"Berhasil diproses   : {total_read - error_write}")
    write_log(f"Gagal (JSON)        : {error_json}")
    write_log(f"Gagal (struktur)    : {error_invalid}")
    write_log(f"Gagal (penulisan)   : {error_write}")

    if total_failed == 0:
        write_log("Tidak ada kesalahan.")

    # ======================================
    # 6. HASIL
    # ======================================

    print("\n" + "=" * 65)
    print("HASIL IMPORT MONGODB")
    print("=" * 65)

    print(f"Database              : {DATABASE_NAME}")
    print(f"Collection            : {COLLECTION_NAME}")
    print(f"Baris dibaca          : {total_lines:,}")
    print(f"Dokumen baru          : {total_inserted:,}")
    print(f"Dokumen diperbarui    : {total_updated:,}")
    print(f"Dokumen tidak berubah : {total_unchanged:,}")
    print(f"Gagal - JSON          : {error_json:,}")
    print(f"Gagal - struktur      : {error_invalid:,}")
    print(f"Gagal - penulisan     : {error_write:,}")
    print(f"Total gagal           : {total_failed:,}")
    print(f"Total dalam koleksi   : {total_database:,}")
    print(f"Dokumen dataset ini   : {total_source:,}")
    print(f"\nLog kesalahan         : {LOG_FILE}")

    if total_failed == 0 and total_source == expected:
        print("\nIMPORT BERHASIL!")
    elif total_failed > 0:
        print("\nIMPORT SELESAI DENGAN KESALAHAN. Periksa file log.")
    else:
        print("\nJUMLAH DOKUMEN BELUM SESUAI.")

    print("=" * 65)

except PyMongoError as error:
    write_log(f"[KONEKSI/DATABASE] {error}")
    print("\nKESALAHAN MONGODB:", error)
    raise

finally:
    log_file.close()
    client.close()
