from pymongo import MongoClient

try:
    client = MongoClient(
        "mongodb://localhost:27017/",
        serverSelectionTimeoutMS=5000
    )

    client.admin.command("ping")

    print("Koneksi MongoDB berhasil!")
    print("MongoDB siap digunakan.")

except Exception as e:
    print("Koneksi MongoDB gagal!")
    print("Penyebab:", e)

finally:
    if "client" in locals():
        client.close()
