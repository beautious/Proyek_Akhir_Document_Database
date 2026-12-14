# Rancangan Skema Dokumen MongoDB

## 1. Nama Collection
`tickets`

Collection ini digunakan untuk menyimpan data tiket layanan pelanggan yang berasal dari dataset `aa_dataset-tickets-multi-lang-5-2-50-version.csv`.

## 2. Struktur Dokumen

Setiap dokumen memiliki field berikut:

| Field | Tipe Data | Keterangan |
|---|---|---|
| `_id` | ObjectId | Identitas unik otomatis MongoDB |
| `source_dataset` | String | Nama dataset sumber |
| `source_row_id` | Number | Nomor baris data sumber |
| `subject` | String/Null | Judul tiket |
| `body` | String/Null | Isi pesan tiket |
| `answer` | String/Null | Jawaban tiket |
| `type` | String/Null | Jenis tiket |
| `queue` | String/Null | Kategori antrean |
| `priority` | String/Null | Tingkat prioritas |
| `language` | String/Null | Bahasa tiket |
| `version` | Integer | Versi data |
| `tags` | Array | Kumpulan tag tiket |
| `import_metadata` | Embedded Document | Informasi proses impor |

## 3. Keputusan Desain Dokumen

Model yang digunakan adalah embedded document. Informasi metadata impor disimpan langsung di dalam dokumen tiket melalui field `import_metadata`.

Kolom tag dari dataset sumber digabungkan menjadi satu array bernama `tags`. Pendekatan ini memudahkan pencarian tiket berdasarkan tag tanpa perlu membuat collection terpisah.

Tidak digunakan relasi reference antardokumen karena struktur data yang diimplementasikan tidak memerlukan hubungan antarcollection.

## 4. Identitas Dokumen

MongoDB menghasilkan `_id` secara otomatis sebagai identitas unik setiap dokumen.

Selain itu, digunakan kombinasi `source_dataset` dan `source_row_id` sebagai identitas data dari sumber. Kombinasi tersebut memiliki unique compound index untuk mencegah duplikasi identitas sumber.

## 5. Metadata Impor

Field `import_metadata` berisi:

- `source_format`: format dataset sumber.
- `imported_at`: waktu proses transformasi.
- `import_status`: status transformasi data.

## 6. Penanganan Nilai Kosong dan Privasi

Nilai kosong dibersihkan menjadi `None` sebelum disimpan ke JSONL. Kandidat alamat email dan nomor telepon pada field teks diperiksa dan disamarkan menggunakan pola regular expression.

Field teks bebas tidak dicetak dalam laporan pemeriksaan struktur untuk mengurangi paparan informasi pribadi.

## 7. Indeks

Indeks yang digunakan meliputi:

- `_id_`: indeks bawaan MongoDB.
- `source_dataset_1_source_row_id_1`: unique compound index.
- `priority_1`: indeks tambahan untuk mendukung pencarian berdasarkan prioritas tiket.

Pengujian `explain("executionStats")` dilakukan untuk membandingkan performa query sebelum dan sesudah penambahan indeks `priority`.

## 8. Contoh Dokumen

Berikut merupakan lima contoh dokumen yang diambil langsung dari collection `tickets` di MongoDB.

| No. | Source Row ID | Subject | Type | Queue | Priority | Language |
|---|---:|---|---|---|---|---|
| 1 | 1 | Wesentlicher Sicherheitsvorfall | Incident | Technical Support | high | de |
| 2 | 2 | Account Disruption | Incident | Technical Support | high | en |
| 3 | 3 | Query About Smart Home System Integration Features | Request | Returns and Exchanges | medium | en |
| 4 | 4 | Inquiry Regarding Invoice Details | Request | Billing and Payments | low | en |
| 5 | 5 | Question About Marketing Agency Software Compatibility | Problem | Sales and Pre-Sales | medium | en |

Kelima dokumen tersebut memiliki struktur field yang sama sesuai rancangan skema. Perbedaannya terletak pada isi tiket, jenis layanan, prioritas, bahasa, dan jumlah tag.

Setiap dokumen juga memiliki field `tags` berbentuk array dan `import_metadata` berbentuk embedded document.


## 9. Diagram Model Dokumen

Diagram berikut menggambarkan struktur dokumen pada collection
`tickets` di database `document_database`.

```mermaid
flowchart TD
    A["Database: document_database"]
    A --> B["Collection: tickets"]

    B --> C["_id: ObjectId"]
    B --> D["Field Utama"]
    B --> E["tags: Array"]
    B --> F["import_metadata: Embedded Document"]

    D --> G["source_dataset"]
    D --> H["source_row_id"]
    D --> I["subject, body, answer"]
    D --> J["type, queue, priority"]
    D --> K["language, version"]

    E --> L["Kumpulan tag tiket"]

    F --> M["source_format"]
    F --> N["imported_at"]
    F --> O["import_status"]
```
