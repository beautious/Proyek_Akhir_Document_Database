# PROYEK AKHIR DOCUMENT DATABASE
## Pengelolaan Data Customer Support Tickets Menggunakan MongoDB

## 1. Deskripsi Proyek

Proyek ini merupakan implementasi pengelolaan basis data dokumen (*Document Database*) menggunakan MongoDB dengan dataset **Customer IT Support - Multilingual Ticket Dataset**.

Tujuan proyek ini adalah mengolah dataset berbentuk CSV menjadi dokumen JSON, melakukan pemeriksaan kualitas dan privasi data, menyimpan data ke dalam MongoDB, serta menerapkan operasi CRUD, query, aggregation, dan indexing.

Database yang digunakan bernama `document_database`, dengan collection `tickets`.

## 2. Informasi Dataset

| Informasi | Keterangan |
|---|---|
| Nama Dataset | Customer IT Support - Multilingual Ticket Dataset |
| Pembuat | Tobias Bueck |
| Platform | Kaggle |
| Versi Dataset | Version 14 |
| Tanggal Akses | 14 Desember 2026 |
| Format Sumber | CSV |
| File Utama | `aa_dataset-tickets-multi-lang-5-2-50-version.csv` |
| Jumlah Data | 28.587 baris |
| Jumlah Kolom | 16 kolom |
| Lisensi | CC BY 4.0 |
| Karakteristik | Dataset sintetis |

**Sumber Dataset:**

https://www.kaggle.com/datasets/tobiasbueck/multilingual-customer-support-tickets

**Lisensi:**

https://creativecommons.org/licenses/by/4.0/

**Atribusi Dataset:**

Customer IT Support - Multilingual Ticket Dataset by Tobias Bueck, obtained from Kaggle, licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).

### 2.1 Langkah Pengunduhan Dataset

1. Membuka halaman dataset melalui tautan Kaggle yang telah dicantumkan.
2. Login ke akun Kaggle.
3. Mengunduh dataset melalui tombol Download pada 14 Desember 2026.
4. Mengekstrak file hasil unduhan.
5. Menempatkan file CSV utama ke dalam folder `dataset/raw/` pada direktori proyek.

Dataset berisi data tiket layanan pelanggan, seperti judul tiket, isi pesan, jawaban petugas, jenis tiket, antrean layanan, prioritas, bahasa, versi, dan tag.

Dataset bersifat sintetis sehingga tidak sepenuhnya merepresentasikan kondisi layanan pelanggan di dunia nyata.

## 3. Teknologi yang Digunakan

Teknologi dan perangkat yang digunakan dalam proyek ini meliputi:

- Python
- MongoDB Server 8.3.11
- MongoDB Compass
- MongoDB Shell (mongosh)
- Visual Studio Code
- Pandas 3.1.2
- PyMongo 4.20.3
- CSV
- JSON dan JSONL

## 4. Struktur Folder Proyek

Struktur folder proyek disusun sebagai berikut:

```text
Proyek_Akhir_Document_Database/
│
├── .venv/
│
├── dataset/
│   ├── processed/
│   │   └── tickets.jsonl
│   │
│   └── raw/
│       ├── aa_dataset-tickets-multi-lang-5-2-50-version.csv
│       ├── dataset-tickets-german_normalized_50_5_2.csv
│       ├── dataset-tickets-german_normalized.csv
│       ├── dataset-tickets-multi-lang-4-20k.csv
│       └── dataset-tickets-multi-lang3-4k.csv
│
├── documentation/
│   └── schema_design.md
│
├── reports/
│   ├── import_errors.log
│   └── quality/
│       ├── cross_dataset_duplicates.csv
│       ├── distribution.csv
│       ├── missing_per_column.csv
│       ├── privacy_check.csv
│       ├── privacy_inspection.csv
│       ├── privacy_review.csv
│       ├── schema_analysis.csv
│       ├── summary_quality.csv
│       └── transform_summary.csv
│
├── scripts/
│   ├── analyze_quality.py
│   ├── import_to_mongodb.py
│   ├── inspect_data.py
│   ├── inspect_details.py
│   ├── inspect_privacy.py
│   ├── inspect_schema.py
│   ├── test_connection.py
│   ├── transform_data.py
│   └── validate_jsonl.py
│
├── README.md
└── requirements.txt
```

## 5. Tahapan Pengolahan Data

### 5.1 Pemeriksaan Dataset

Dataset CSV diperiksa untuk mengetahui struktur data, tipe data setiap kolom, jumlah nilai unik, dan jumlah nilai kosong.

Pemeriksaan dilakukan menggunakan script:

```bash
python scripts/inspect_data.py
python scripts/inspect_details.py
python scripts/inspect_schema.py
```

Hasil pemeriksaan struktur data disimpan dalam:

`reports/quality/schema_analysis.csv`

### 5.2 Analisis Kualitas Data

Analisis kualitas data dilakukan untuk mengetahui kondisi dataset sebelum proses transformasi.

Pemeriksaan mencakup:

- Distribusi nilai pada setiap kolom.
- Nilai kosong pada setiap kolom.
- Duplikasi data.
- Karakteristik dan variasi data.
- Ringkasan kualitas dataset.

Script yang digunakan:

```bash
python scripts/analyze_quality.py
```

Hasil analisis disimpan dalam folder `reports/quality/`.

### 5.3 Pemeriksaan Privasi Data

Pemeriksaan privasi dilakukan untuk mengidentifikasi kandidat informasi pribadi, khususnya alamat email dan nomor telepon pada kolom teks bebas.

Kolom yang diperiksa:

- `subject`
- `body`
- `answer`

Kandidat informasi pribadi dicatat tanpa menampilkan isi teks aslinya. Proses penyamaran dilakukan saat transformasi data menggunakan pola *regular expression*.

Hasil pemeriksaan pada file utama menemukan 83 kandidat nomor telepon (82 pada `answer` dan 1 pada `body`) dan tidak ada kandidat email. Seluruh kandidat disamarkan, dan pemeriksaan ulang pada file JSONL menunjukkan 0 email dan 0 nomor telepon yang belum disamarkan.

Script yang digunakan:

```bash
python scripts/inspect_privacy.py
```

### 5.4 Transformasi Data CSV ke JSONL

Dataset CSV ditransformasikan menjadi format JSONL menggunakan `transform_data.py`.

Proses transformasi meliputi:

1. Membaca dataset CSV.
2. Mengubah nilai kosong menjadi `None`.
3. Membersihkan spasi pada nilai teks.
4. Menyamarkan kandidat email dan nomor telepon.
5. Menggabungkan delapan kolom tag menjadi satu array `tags`.
6. Mempertahankan tipe data numerik pada field `version`.
7. Menambahkan metadata sumber dan waktu transformasi.
8. Memeriksa jumlah dokumen dan keunikan `source_row_id`.

File hasil transformasi:

`dataset/processed/tickets.jsonl`

Laporan transformasi:

`reports/quality/transform_summary.csv`

Laporan pemeriksaan privasi:

`reports/quality/privacy_review.csv`

### 5.5 Validasi JSONL

File JSONL diperiksa untuk memastikan struktur dan tipe data dokumen sesuai dengan rancangan skema sebelum dimasukkan ke MongoDB.

Validasi mencakup:

- Format JSON setiap baris.
- Kelengkapan field wajib.
- Duplikasi `source_row_id`.
- Tipe data `tags`.
- Tipe data `import_metadata`.
- Tipe data `version`.

Script yang digunakan:

```bash
python scripts/validate_jsonl.py
```

Hasil validasi:

| Pemeriksaan | Jumlah Kesalahan |
|---|---:|
| JSON tidak valid | 0 |
| Kolom tidak lengkap | 0 |
| ID duplikat | 0 |
| Tags tidak valid | 0 |
| Metadata tidak valid | 0 |
| Version tidak valid | 0 |

Total dokumen yang berhasil divalidasi adalah **28.587 dokumen**.

Berdasarkan hasil tersebut, validasi JSONL dinyatakan berhasil.

### 5.6 Import ke MongoDB

Data JSONL dimasukkan ke MongoDB menggunakan script:

```bash
python scripts/test_connection.py
python scripts/import_to_mongodb.py
```

Database yang digunakan:

- Database: `document_database`
- Collection: `tickets`

Import dilakukan per batch (1.000 dokumen) menggunakan `ReplaceOne` dengan `upsert`, dan indeks unik pada `source_dataset` dan `source_row_id` digunakan untuk mencegah duplikasi.

Kesalahan selama import dicatat ke file `reports/import_errors.log` beserta nomor barisnya, dan proses tetap berlanjut ke baris berikutnya. Jenis kesalahan yang dicatat:

- `[JSON]`: baris bukan JSON yang valid.
- `[STRUKTUR]`: field wajib `source_dataset` atau `source_row_id` tidak ada.
- `[PENULISAN]`: dokumen ditolak MongoDB saat penulisan.

Hasil import menunjukkan bahwa proses berhasil tanpa kesalahan (28.587 dokumen baru, 0 gagal) dan collection berisi **28.587 dokumen**.

### 5.7 Pengujian Pencatatan Kesalahan

Pencatatan kesalahan diuji menggunakan file `dataset/processed/uji_error.jsonl` yang berisi tiga baris: satu baris valid, satu baris bukan JSON, dan satu baris tanpa `source_row_id`.

```text
{"source_dataset":"uji","source_row_id":1,"subject":"Baris valid"}
{ini bukan json valid
{"source_dataset":"uji","subject":"Tanpa source_row_id"}
```

File tersebut diimport menggunakan perintah:

```bash
python scripts/import_to_mongodb.py dataset/processed/uji_error.jsonl
```

Hasil pengujian:

- Baris dibaca: 3
- Dokumen baru: 1
- Gagal JSON: 1
- Gagal struktur: 1

Isi `reports/import_errors.log`:

```text
[JSON] baris 2: Expecting property name enclosed in double quotes (kolom 2)
[STRUKTUR] baris 3: field wajib tidak ada: source_row_id
```

Dokumen uji kemudian dihapus menggunakan `db.tickets.deleteMany({source_dataset: "uji"})`, dan import utama dijalankan kembali. File `uji_error.jsonl` hanya digunakan untuk pengujian dan tidak disimpan pada repository.

## 6. Rancangan Struktur Dokumen MongoDB

Setiap tiket disimpan sebagai satu dokumen pada collection `tickets`.

Struktur field dokumen:

| Field | Tipe Data | Keterangan |
|---|---|---|
| `_id` | ObjectId | Identitas unik otomatis MongoDB |
| `source_dataset` | String | Nama dataset sumber |
| `source_row_id` | Number | Nomor baris data sumber |
| `subject` | String / Null | Judul tiket |
| `body` | String / Null | Isi pesan tiket |
| `answer` | String / Null | Jawaban petugas |
| `type` | String / Null | Jenis tiket |
| `queue` | String / Null | Antrean layanan |
| `priority` | String / Null | Tingkat prioritas |
| `language` | String / Null | Bahasa tiket |
| `version` | Integer | Versi data |
| `tags` | Array<String> | Kumpulan tag tiket |
| `import_metadata` | Embedded Document | Metadata proses import |

### 6.1 Contoh Struktur Dokumen

Berikut merupakan ilustrasi struktur dokumen pada collection `tickets`:

```json
{
  "source_dataset": "aa_dataset-tickets-multi-lang-5-2-50-version.csv",
  "source_row_id": 1,
  "subject": "Contoh judul tiket",
  "body": "Contoh isi pesan tiket",
  "answer": "Contoh jawaban petugas",
  "type": "Incident",
  "queue": "Technical Support",
  "priority": "high",
  "language": "en",
  "version": 51,
  "tags": [
    "Security",
    "Outage",
    "Disruption"
  ],
  "import_metadata": {
    "source_format": "CSV",
    "imported_at": "timestamp",
    "import_status": "transformed"
  }
}
```

Contoh tersebut merupakan ilustrasi struktur dokumen, bukan salinan lengkap dari satu tiket tertentu. Nilai field `version` pada setiap dokumen mengikuti data sumber dan berbeda dengan versi dataset pada Kaggle (Version 14).

### 6.2 Keputusan Desain Dokumen

Proyek menggunakan pendekatan *embedded document* untuk field `import_metadata` dan array `tags`.

Alasannya:

- Metadata import memiliki hubungan langsung dengan satu tiket.
- Tag merupakan kumpulan nilai yang melekat pada satu tiket.
- Data dapat disimpan bersama dalam satu dokumen.
- Pengambilan data tiket tidak memerlukan penggabungan collection lain.

Tidak digunakan relasi reference antardokumen karena struktur data yang diimplementasikan tidak memerlukan hubungan antarcollection.

Konsekuensinya, nilai kategori seperti `queue` tersimpan berulang pada banyak dokumen. Hal ini dapat diterima karena jumlah nilainya sedikit dan datanya tidak sering berubah.

Dokumentasi struktur, keputusan desain, contoh dokumen, dan diagram model dapat dilihat pada `documentation/schema_design.md`.

Dokumentasi tersebut juga memuat lima contoh data tiket yang diperoleh dari collection MongoDB.

## 7. Implementasi Operasi MongoDB

Operasi yang diterapkan pada collection `tickets` meliputi:

### 7.1 Create

Menambahkan dokumen tiket baru menggunakan `insertOne()`.

### 7.2 Read

Mengambil dokumen menggunakan `find()`.

### 7.3 Update

Mengubah nilai field dokumen menggunakan `updateOne()` dan operator `$set`.

### 7.4 Delete

Menghapus dokumen menggunakan `deleteOne()`.

Pengujian CRUD dilakukan menggunakan dokumen percobaan dengan `source_dataset` bernilai `recovery_test` dan `source_row_id` bernilai `TEST001`.

Hasil pengujian menunjukkan operasi insert, pencarian, update, dan delete berhasil. Dokumen percobaan juga berhasil dihapus setelah pengujian selesai, sehingga jumlah dokumen kembali menjadi 28.587.

## 8. Rancangan Endpoint API

Pada proyek ini, implementasi dilakukan secara langsung menggunakan Python dan MongoDB Shell/Compass. Aplikasi web maupun REST API belum dibangun.

Oleh karena itu, endpoint berikut merupakan rancangan konseptual untuk menggambarkan bagaimana operasi database dapat diakses apabila sistem dikembangkan lebih lanjut.

| Method | Endpoint | Fungsi | Operasi MongoDB |
|---|---|---|---|
| GET | `/tickets` | Menampilkan data tiket | `find()` |
| GET | `/tickets/:id` | Menampilkan detail tiket berdasarkan ID | `findOne()` |
| POST | `/tickets` | Menambahkan dokumen tiket | `insertOne()` |
| PUT | `/tickets/:id` | Memperbarui data tiket | `updateOne()` |
| DELETE | `/tickets/:id` | Menghapus dokumen tiket | `deleteOne()` |
| GET | `/tickets/aggregation/priority` | Distribusi tiket berdasarkan prioritas | `aggregate()` |
| GET | `/tickets/aggregation/language` | Distribusi tiket berdasarkan bahasa | `aggregate()` |
| GET | `/tickets/aggregation/type` | Distribusi tiket berdasarkan jenis | `aggregate()` |
| GET | `/tickets/aggregation/queue` | Distribusi tiket berdasarkan antrean | `aggregate()` |

Rancangan endpoint tersebut disesuaikan dengan operasi CRUD dan aggregation yang telah diterapkan pada MongoDB. Endpoint belum diimplementasikan sebagai layanan API dan hanya digunakan sebagai gambaran pengembangan sistem pada tahap selanjutnya.

## 9. Implementasi Query dan Filter

Query dilakukan untuk mengambil dokumen berdasarkan kondisi tertentu.

Beberapa operator yang diterapkan, beserta jumlah dokumen hasilnya (dihitung menggunakan `countDocuments()`):

| Operator | Fungsi | Query | Hasil |
|---|---|---|---:|
| `$and` | Memenuhi seluruh kondisi | `priority: "high"` dan `language: "en"` | 6.346 |
| `$or` | Memenuhi salah satu kondisi | `priority: "high"` atau `language: "en"` | 21.170 |
| `$ne` | Nilai tidak sama dengan kondisi | `priority` tidak sama dengan `"low"` | 22.693 |
| `$in` | Nilai termasuk dalam daftar | `priority` termasuk `["high", "medium"]` | 22.693 |
| `$lte` | Nilai kurang dari atau sama dengan | `version` kurang dari atau sama dengan 51 | 869 |
| `$exists` | Memeriksa keberadaan field | `subject` ada | 28.587 |
| `$regex` | Pencarian berdasarkan pola teks | `subject` memuat "account" | 98 |
| `$not` | Membalik kondisi pencarian | `priority` bukan `"low"` | 22.693 |
| `$size` | Mencari array berdasarkan jumlah elemen | `tags` tepat 3 elemen | 2.922 |
| `$all` | Memastikan array memiliki seluruh nilai tertentu | `tags` memuat "Product" dan "Feature" | 1.703 |
| `$elemMatch` | Mencari elemen array berdasarkan kondisi | `tags` memiliki elemen "Security" | 7.038 |

Selain itu, projection digunakan untuk membatasi field yang ditampilkan agar hasil query lebih terarah.

## 10. Implementasi Aggregation

Aggregation digunakan untuk mengolah dan merangkum data berdasarkan kategori tertentu.

Empat analisis aggregation yang dilakukan adalah:

### 10.1 Distribusi Berdasarkan Prioritas

Mengelompokkan tiket berdasarkan nilai `priority`.

Hasil:

| Prioritas | Jumlah |
|---|---:|
| Medium | 11.515 |
| High | 11.178 |
| Low | 5.894 |
| **Total** | **28.587** |

### 10.2 Distribusi Berdasarkan Bahasa

Mengelompokkan tiket berdasarkan nilai `language`.

Hasil:

| Bahasa | Jumlah |
|---|---:|
| English (`en`) | 16.338 |
| German (`de`) | 12.249 |
| **Total** | **28.587** |

### 10.3 Distribusi Berdasarkan Jenis Tiket

Mengelompokkan tiket berdasarkan field `type`.

Hasil:

| Jenis Tiket | Jumlah |
|---|---:|
| Incident | 11.466 |
| Request | 8.187 |
| Problem | 6.012 |
| Change | 2.922 |
| **Total** | **28.587** |

### 10.4 Distribusi Berdasarkan Antrean Layanan

Mengelompokkan tiket berdasarkan field `queue`.

Hasil:

| Antrean Layanan | Jumlah |
|---|---:|
| Technical Support | 8.362 |
| Product Support | 5.252 |
| Customer Service | 4.268 |
| IT Support | 3.433 |
| Billing and Payments | 2.788 |
| Returns and Exchanges | 1.437 |
| Service Outages and Maintenance | 1.148 |
| Sales and Pre-Sales | 918 |
| Human Resources | 576 |
| General Inquiry | 405 |
| **Total** | **28.587** |

Berdasarkan hasil aggregation, Technical Support menjadi antrean layanan dengan jumlah tiket terbanyak, sedangkan General Inquiry memiliki jumlah tiket paling sedikit.

## 11. Implementasi Indexing dan Pengukuran Query

Index digunakan untuk membantu MongoDB menemukan dokumen tanpa harus memeriksa seluruh dokumen dalam collection.

Pengujian dilakukan dengan membandingkan tiga konfigurasi pada dua query. Setiap query diukur lima kali menggunakan `explain("executionStats")`, dan waktu eksekusi yang dilaporkan adalah median dari lima pengukuran.

Query yang digunakan:

- Query 1: `{priority: "high"}` (11.178 dokumen)
- Query 2: `{queue: "Technical Support", priority: "high"}` (4.900 dokumen)

Konfigurasi yang dibandingkan:

- A: tanpa index tambahan
- B: index `priority_1`
- C: index `queue_1_priority_1`

### 11.1 Sebelum Index

Query yang digunakan:

```javascript
db.tickets.find({
  priority: "high"
}).hint({ $natural: 1 }).explain("executionStats")
```

Hasil pengujian:

- Winning plan: `COLLSCAN`
- Dokumen ditemukan: 11.178
- Dokumen diperiksa: 28.587
- Waktu eksekusi (median): 37 ms

### 11.2 Pembuatan Index

Index dibuat menggunakan perintah:

```javascript
db.tickets.createIndex({
  priority: 1
})

db.tickets.createIndex({
  queue: 1,
  priority: 1
})
```

Index yang terbentuk bernama `priority_1` dan `queue_1_priority_1`.

### 11.3 Sesudah Index

Query 1 dengan index `priority_1`:

```javascript
db.tickets.find({
  priority: "high"
}).hint({ priority: 1 }).explain("executionStats")
```

Hasil pengujian:

- Winning plan: `IXSCAN` dan `FETCH`
- Nama index: `priority_1`
- Dokumen ditemukan: 11.178
- Dokumen diperiksa: 11.178
- Key diperiksa: 11.178
- Waktu eksekusi (median): 35 ms

Query 2 dengan index `queue_1_priority_1`:

```javascript
db.tickets.find({
  queue: "Technical Support",
  priority: "high"
}).hint({ queue: 1, priority: 1 }).explain("executionStats")
```

Hasil pengujian:

- Dokumen ditemukan: 4.900
- Dokumen diperiksa: 4.900
- Key diperiksa: 4.900
- Waktu eksekusi (median): 11 ms

### 11.4 Perbandingan Hasil

Query 1 (`priority: "high"`):

| Parameter | Tanpa Index | Index `priority_1` |
|---|---:|---:|
| Winning Plan | COLLSCAN | IXSCAN + FETCH |
| Dokumen Ditemukan | 11.178 | 11.178 |
| Dokumen Diperiksa | 28.587 | 11.178 |
| Key Diperiksa | 0 | 11.178 |
| Waktu Eksekusi (median) | 37 ms | 35 ms |

Query 2 (`queue: "Technical Support"` dan `priority: "high"`):

| Parameter | Tanpa Index | Index `priority_1` | Index `queue_1_priority_1` |
|---|---:|---:|---:|
| Dokumen Ditemukan | 4.900 | 4.900 | 4.900 |
| Dokumen Diperiksa | 28.587 | 11.178 | 4.900 |
| Key Diperiksa | 0 | 11.178 | 4.900 |
| Waktu Eksekusi (median) | 55 ms | 36 ms | 11 ms |

Berdasarkan pengujian, index `priority_1` mengubah proses pencarian dari `COLLSCAN` menjadi `IXSCAN` dan mengurangi jumlah dokumen yang diperiksa, tetapi waktu eksekusinya hampir sama (37 ms menjadi 35 ms) karena nilai `high` cocok dengan sekitar 39% dokumen.

Compound index `queue_1_priority_1` memberikan hasil terbaik pada query dua field. Waktu eksekusi turun dari 55 ms menjadi 11 ms, dan jumlah dokumen yang diperiksa sama dengan jumlah dokumen yang ditemukan (4.900).

Nilai waktu eksekusi dapat berubah bergantung pada kondisi perangkat, cache, dan beban sistem. Karena itu, jumlah key dan dokumen yang diperiksa dijadikan acuan utama selain waktu eksekusi.

## 12. Pengujian Nilai Kosong

Pemeriksaan nilai kosong dilakukan pada field `subject`, `answer`, dan `tags`.

Hasil pengujian:

| Pengujian | Query | Jumlah |
|---|---|---:|
| Nilai null | `{subject: null}` | 3.838 |
| String kosong | `{subject: ""}` | 0 |
| Field tidak tersedia | `{subject: {$exists: false}}` | 0 |
| Field `subject` ada | `{subject: {$exists: true}}` | 28.587 |
| Nilai null pada `answer` | `{answer: null}` | 7 |
| Array `tags` kosong | `{tags: {$size: 0}}` | 0 |
| `subject` null dan bahasa Jerman | `{subject: null, language: "de"}` | 1.231 |

Hasil tersebut menunjukkan bahwa terdapat 3.838 dokumen yang memenuhi pencarian `subject: null`, tidak ditemukan string kosong, dan seluruh dokumen memiliki field `subject`.

Operator `$exists: true` tidak menyaring nilai `null`, sehingga menghasilkan seluruh dokumen (28.587). Jumlah `subject` null (3.838) dan `answer` null (7) sama dengan hasil pemeriksaan pada file CSV.

## 13. Keamanan dan Privasi Data

Pengolahan data memperhatikan aspek privasi dengan melakukan pemeriksaan kandidat email dan nomor telepon pada kolom teks bebas.

Langkah yang dilakukan:

- Memeriksa pola email dan nomor telepon.
- Menyamarkan kandidat informasi pribadi saat transformasi (83 kandidat nomor telepon pada file utama, tanpa email).
- Tidak mencetak isi teks sensitif dalam laporan pemeriksaan.
- Menyimpan ringkasan temuan privasi tanpa menampilkan nilai aslinya.

Pemeriksaan berbasis pola tidak menjamin seluruh informasi pribadi berhasil terdeteksi. Oleh karena itu, hasil pemeriksaan tetap memiliki keterbatasan.

## 14. Keterbatasan Proyek

Beberapa keterbatasan dalam proyek ini adalah:

1. Dataset bersifat sintetis sehingga hasil analisis tidak dapat langsung digeneralisasikan ke kondisi layanan pelanggan nyata.
2. Pemeriksaan privasi menggunakan pola email dan nomor telepon sehingga belum tentu dapat mendeteksi seluruh bentuk informasi pribadi.
3. Pengukuran waktu query dilakukan lima kali pada satu komputer dan dapat berubah bergantung pada kondisi perangkat, cache, dan beban sistem.
4. Index tambahan dapat meningkatkan kebutuhan penyimpanan dan biaya saat proses penulisan data. Biaya tersebut tidak diukur pada proyek ini.
5. Proyek berfokus pada pengolahan dan pengelolaan dokumen MongoDB, bukan pembangunan sistem layanan pelanggan secara penuh.
6. Rancangan endpoint API masih bersifat konseptual dan belum diimplementasikan sebagai aplikasi.
7. Teks pada `body` dan `answer` belum dinormalkan, misalnya urutan `\n` tampil sebagai teks biasa dan sebagian teks terpotong dari sumbernya.
8. Proses pengolahan sempat diulang dari awal karena data hilang. Hasil akhir diverifikasi dengan jumlah dokumen (28.587) dan angka pemeriksaan kualitas yang sama dengan hasil pada file CSV.

## 15. Cara Menjalankan Proyek

### 15.1 Persiapan Lingkungan

Buat dan aktifkan virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install library yang diperlukan:

```powershell
pip install -r requirements.txt
```

Pastikan MongoDB sudah berjalan dan dapat diakses.

### 15.2 Menjalankan Script

**Pemeriksaan dataset:**

```powershell
python scripts/inspect_data.py
python scripts/inspect_details.py
python scripts/inspect_schema.py
```

**Analisis kualitas dan privasi:**

```powershell
python scripts/analyze_quality.py
python scripts/inspect_privacy.py
```

**Transformasi data:**

```powershell
python scripts/transform_data.py
```

**Validasi JSONL:**

```powershell
python scripts/validate_jsonl.py
```

**Pengujian koneksi dan import:**

```powershell
python scripts/test_connection.py
python scripts/import_to_mongodb.py
```

Hasil import dan kesalahan (jika ada) dicatat pada `reports/import_errors.log`. Script import juga dapat dijalankan dengan file lain, misalnya untuk pengujian pencatatan kesalahan:

```powershell
python scripts/import_to_mongodb.py dataset/processed/uji_error.jsonl
```

Setelah import selesai, database `document_database` dan collection `tickets` dapat diperiksa melalui MongoDB Shell atau MongoDB Compass.

## 16. Kesimpulan

Proyek ini berhasil menerapkan pengelolaan basis data dokumen menggunakan MongoDB dengan dataset tiket layanan pelanggan multibahasa.

Dataset CSV berhasil diperiksa, ditransformasikan ke format JSONL, divalidasi, dan diimpor ke collection `tickets` sebanyak 28.587 dokumen tanpa kegagalan, dengan pencatatan kesalahan yang terbukti bekerja pada file uji.

Implementasi juga mencakup operasi CRUD, query menggunakan berbagai operator MongoDB, aggregation untuk mengetahui distribusi data, pengujian nilai kosong, serta perbandingan performa query pada tiga konfigurasi index. Compound index `queue_1_priority_1` mempercepat query dua field dari 55 ms menjadi 11 ms, sedangkan index `priority_1` hampir tidak berpengaruh pada waktu query satu field.

Melalui proyek ini, dapat dipahami bagaimana struktur dokumen, embedded document, array, indexing, dan aggregation diterapkan untuk mengelola data menggunakan pendekatan Document Database.
