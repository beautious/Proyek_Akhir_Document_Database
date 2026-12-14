from pathlib import Path
from pymongo import MongoClient, ReplaceOne
import json

# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "dataset" / "processed" / "tickets.jsonl"

MONGO_URI = "mongodb://localhost:27017/"

DATABASE_NAME = "document_database"
COLLECTION_NAME = "tickets"

BATCH_SIZE = 1000

# ==========================================
# 2. KONEKSI MONGODB
# ==========================================

print("=" * 65)
print("IMPORT DATASET JSONL KE MONGODB")
print("=" * 65)

if not INPUT_FILE.exists():
    raise FileNotFoundError(INPUT_FILE)

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

try:
    client.admin.command("ping")

    print("\nKoneksi MongoDB berhasil!")

    db = client[DATABASE_NAME]
    collection = db[COLLECTION_NAME]

    # Membuat indeks unik
    collection.create_index(
        [
            ("source_dataset", 1),
            ("source_row_id", 1)
        ],
        unique=True
    )

    # ======================================
    # 3. IMPORT DOKUMEN SECARA BERTAHAP
    # ======================================

    operations = []

    total_read = 0
    total_batches = 0
    total_inserted = 0
    total_updated = 0

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if not line.strip():
                continue

            document = json.loads(line)

            operation = ReplaceOne(
                {
                    "source_dataset": document["source_dataset"],
                    "source_row_id": document["source_row_id"]
                },
                document,
                upsert=True
            )

            operations.append(operation)
            total_read += 1

            if len(operations) >= BATCH_SIZE:

                result = collection.bulk_write(
                    operations,
                    ordered=False
                )

                total_inserted += result.upserted_count
                total_updated += result.modified_count

                total_batches += 1

                print(
                    f"Batch {total_batches} selesai | "
                    f"Dokumen dibaca: {total_read}"
                )

                operations.clear()

        # Memproses sisa dokumen
        if operations:

            result = collection.bulk_write(
                operations,
                ordered=False
            )

            total_inserted += result.upserted_count
            total_updated += result.modified_count

            total_batches += 1

            print(
                f"Batch {total_batches} selesai | "
                f"Dokumen dibaca: {total_read}"
            )

    # ======================================
    # 4. VERIFIKASI HASIL IMPORT
    # ======================================

    total_database = collection.count_documents({})

    source_name = "aa_dataset-tickets-multi-lang-5-2-50-version.csv"

    total_source = collection.count_documents({
        "source_dataset": source_name
    })

    sample = collection.find_one({
        "source_dataset": source_name
    })

    # ======================================
    # 5. MENAMPILKAN HASIL
    # ======================================

    print("\n" + "=" * 65)
    print("HASIL IMPORT MONGODB")
    print("=" * 65)

    print(f"Database          : {DATABASE_NAME}")
    print(f"Collection        : {COLLECTION_NAME}")
    print(f"Dokumen dibaca    : {total_read}")
    print(f"Dokumen baru      : {total_inserted}")
    print(f"Dokumen diperbarui: {total_updated}")
    print(f"Total dalam koleksi: {total_database}")
    print(f"Dokumen dataset   : {total_source}")

    print("\nCONTOH DOKUMEN:")
    print(json.dumps(
        sample,
        indent=4,
        ensure_ascii=False,
        default=str
    ) if sample else "Dokumen tidak ditemukan.")

    if total_source == total_read:
        print("\nIMPORT BERHASIL!")
    else:
        print("\nJUMLAH DOKUMEN BELUM SESUAI.")

    print("=" * 65)

finally:
    client.close()
