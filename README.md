# Pemuda NEET dan Pekerja Anak di Indonesia (Kasus 13 — Klaster C: Gender dan Ketenagakerjaan)

Repositori proyek akhir **Capstone Data Wrangling** Program Studi Sains Data, Institut Teknologi Sumatera (ITERA). Proyek ini membangun *pipeline* rekayasa data (*end-to-end data engineering pipeline*) yang dapat direproduksi sepenuhnya—mulai dari ekstraksi berkas mentah multi-format, penyeragaman skema, pembentukan tabel panel analitis, penyimpanan basis data relasional, hingga rekonsiliasi lintas sumber untuk mengevaluasi indikator **SDG 8.6.1 (Pemuda NEET)** dan **SDG 8.7.1 (Pekerja Anak)** di Indonesia lintas 38 provinsi dan perbandingan global.

---

## Pertanyaan Analisis

1. Bagaimana kelengkapan panel data tingkat provinsi pada 38 provinsi (susunan 2025) setelah terbentuknya 4 Daerah Otonomi Baru (DOB) di Papua pada periode 2022–2025?
2. Sejauh mana nilai ekstrem tingkat provinsi mencerminkan disparitas ketenagakerjaan daerah yang riil dibandingkan patahan struktural serentak (seperti guncangan pandemi COVID-19 tahun 2020)?
3. Seberapa konsisten angka resmi BPS antar-kanal distribusi (CSV statis vs WebAPI JSON), dan mengapa terdapat selisih antara angka nasional BPS dengan seri pembanding global dari ILOSTAT dan World Bank (WDI)?

---

## Sumber Data

Seluruh 16 berkas mentah pada lapis Bronze (`data/raw/`) diunduh dari *snapshot* 17–20 Oktober 2026 dan diverifikasi integritasnya 100% menggunakan *checksum* SHA-256 terhadap `data/raw/MANIFEST.csv`:

| Sumber | Seri / Kode Indikator | Cakupan & Periode | Jumlah Observasi Silver |
|---|---|---|---:|
| **BPS** (Utama) | `var1186` — Persentase Pemuda NEET (usia 15–24 tahun) | Nasional & 38 Provinsi (2015–2025, CSV & WebAPI JSON) | 772 baris |
| **BPS** (Utama) | `var2658` — Persentase Pekerja Anak (usia 5–17 tahun) | Nasional & 38 Provinsi (2020–2025, CSV & WebAPI JSON) | 438 baris |
| **ILOSTAT** (Pembanding) | `SDG_0861_SEX_RT` — *Youth NEET rate* (usia 15–24 tahun) | Nasional, total & jenis kelamin (2006–2023) | 69 baris |
| **ILOSTAT** (Pembanding) | `SDG_A871_SEX_AGE_RT` & `SDG_B871_SEX_AGE_RT` — *Child labour* (Definisi A & B) | Nasional, usia 15–17 tahun (2009, 2019, 2023) | 15 baris |
| **World Bank / WDI** (Pembanding) | `SL.UEM.NEET.ZS` (NEET 15–24) & `SL.TLF.0714.ZS` (Pekerja Anak 7–14) | Nasional (1996–2023, *non-null*) | 31 baris |

---

## Arsitektur & Alur Pemrosesan

```text
Data Mentah (Bronze - 16 berkas SHA-256)
        |
        v
Ekstraksi & Penyematan Lineage
        |
        v
Silver Layer (1.325 baris)
        |
        v
Transformasi & Integrasi Gold
        |
        v
Panel Provinsi (646 sel) & Tabel Nasional (76 baris)
        |
        v
Penyimpanan SQL (DuckDB & SQLite)
        |
        v
Rekonsiliasi Lintas Sumber (BPS vs ILOSTAT & WDI)
        |
        v
Validasi Skema Pandera (20 Aturan) & Laporan
```

**1. Bronze — Ekstraksi & Lineage Data**
Data mentah multi-format (CSV, WebAPI JSON BPS, WDI JSON, dan SDMX-CSV ILOSTAT) dibaca tanpa mengubah berkas sumber asli. Setiap baris disematkan metadata asal berkas (`_berkas_raw`) dan *checksum* SHA-256 (`_sha256_raw`) yang diverifikasi terhadap `MANIFEST.csv`.

**2. Silver — Pembersihan & Standardisasi**
Data diseragamkan ke dalam skema tunggal (`silver.parquet` dan `silver.db`) mencakup standarisasi 38 provinsi susunan 2025, penyeragaman satuan ke persen, *encoding* kategori demografi, penyaringan 101 baris kosong WDI, serta pelabelan 29 penanda anomali menggunakan metode IQR dan Z-score.

**3. Gold — Transformasi & Pembentukan Panel**
Data Silver diintegrasikan menjadi panel provinsi bergrid penuh (`panel.parquet`, 646 sel untuk 38 provinsi lintas periode) dan tabel seri nasional terpadu (`tabel_nasional.parquet`, 76 baris dari 7 seri indikator periode 1996–2025).

**4. Penyimpanan SQL**
Basis data analitis dibangun ulang secara otomatis ke dalam mesin kueri **DuckDB** (`data/gold/capstone.duckdb`) dan **SQLite** (`data/silver/silver.db`) untuk mendukung pemeriksaan relasional dan reproduksibilitas kueri.

**5. Rekonsiliasi & Validasi Otomatis**
Seri utama BPS dibandingkan dengan pembanding ILOSTAT dan WDI melalui *full outer join* (5 pasangan indikator, 80 baris) untuk mengevaluasi selisih definisi dan cakupan usia, lalu divalidasi secara otomatis menggunakan 20 aturan skema Pandera (16 Silver dan 4 Gold).

---

## Ringkasan Hasil Pipeline

| Komponen | Hasil Eksekusi |
|---|---|
| Berkas mentah (`data/raw/`) | 16 berkas (100% terverifikasi SHA-256) |
| Observasi Lapis Silver | 1.325 baris (setelah menyaring 101 baris *null* WDI) |
| Cakupan Wilayah | 39 entitas (38 provinsi susunan 2025 + Nasional) |
| Sel Panel Provinsi (`panel.parquet`) | 646 sel (38 provinsi × periode tahunan) |
| Integrasi Nasional (`tabel_nasional.parquet`) | 76 baris (7 seri indikator, 1996–2025) |
| Rekonsiliasi Lintas Sumber | 80 baris (5 pasangan pembanding BPS vs ILOSTAT/WDI) |
| Penanda Anomali Terdeteksi | 29 observasi (metode IQR & Z-score) |
| Status Validasi Otomatis | **LOLOS** (20 aturan Pandera: 16 Silver + 4 Gold) |

---

## Temuan Utama & Catatan Kualitas Data

* **Dinamika Wilayah Pemekaran (DOB):** Empat provinsi baru di Papua (Papua Selatan, Papua Tengah, Papua Pegunungan, dan Papua Barat Daya) mulai memiliki observasi terpisah sejak 2022–2025. Sel pada tahun-tahun sebelumnya dipertahankan sebagai nilai kosong (*structural missing*) tanpa imputasi buatan agar menjaga integritas historis data.
* **Anomali Statistik vs Guncangan Struktural:** Dari 29 penanda anomali yang terdeteksi secara statistik, lonjakan serentak Pemuda NEET (`var1186`) pada tahun 2020 merefleksikan guncangan makroekonomi akibat pandemi COVID-19 terhadap penyerapan tenaga kerja muda, bukan kesalahan pencatatan.
* **Konsistensi Multi-Format & Selisih Metodologi Global:** Data unduhan BPS format CSV statis dan WebAPI JSON terbukti konsisten setelah penyeragaman tipe data. Adapun perbedaan angka antara BPS, ILOSTAT, dan World Bank pada indikator pekerja anak disebabkan oleh perbedaan batasan kelompok usia (BPS mencakup usia 5–17 tahun, WDI usia 7–14 tahun, sedangkan seri SDMX ILOSTAT yang dibandingkan berfokus pada usia 15–17 tahun) serta perbedaan definisi batas jam kerja/pekerjaan berbahaya.

---

## Struktur Repositori

```text
capstone-dw-kelompok-13/
├── data/
│   ├── raw/                  # 16 berkas mentah (Bronze) & MANIFEST.csv
│   ├── silver/               # silver.parquet & silver.db (SQLite)
│   └── gold/                 # panel.parquet, tabel_nasional.parquet, rekonsiliasi.parquet, capstone.duckdb
├── docs/                     # Kamus data (data-dictionary) dan metadata seri indikator
├── reports/
│   ├── rekonsiliasi.md       # Laporan perbandingan kuantitatif BPS, ILOSTAT, dan WDI
│   ├── validasi.md           # Ringkasan hasil uji skema Pandera
│   └── tim.md                # Laporan analisis utama tim
├── src/
│   ├── common/               # Utilitas bersama & pemeriksa skema
│   ├── ekstraksi/            # Pembacaan multiformat & pencatatan lineage SHA-256
│   ├── silver/               # Pembersihan, normalisasi 38 provinsi, & deteksi anomali
│   ├── gold/                 # Pembentukan panel, tabel nasional, rekonsiliasi, & muat SQL
│   └── validasi/             # 20 aturan validasi kualitas data (Pandera)
├── pipeline.py               # Skrip orkestrasi utama (Bronze → Silver → Gold → SQL → Validasi)
├── requirements.txt          # Daftar pustaka Python (pandas, duckdb, pandera, dll.)
└── README.md
```

---

## Anggota Kelompok

| Nama | NIM | Komponen Utama | Peran Sampingan |
|---|---|---|---|
| **Kaleb Filbert Istel** | 124450053 | Integrasi, penyimpanan SQL, rekonsiliasi, & kolaborasi Silver/Gold | Koordinator |
| **Ashila Islamisahfa Vanisha** | 124450028 | Profil data, pembersihan Silver, deteksi anomali, & aturan panel Gold | Analis |
| **Alfayya Rafif Abiyyi Rosyid Ridlo** | 124450006 | Ekstraksi data multiformat, *lineage* SHA-256, & tabel nasional Gold | Integrator |
| **Anggun Nita** | 124450009 | Validasi skema (Pandera & Gold) serta dokumentasi laporan | Reproduksi & Demo |

*(Catatan: Siti Sarifah Sumamah mengambil cuti akademik sehingga komponen Transformasi & Panel dikerjakan kolaboratif oleh anggota aktif.)*

---

## Dokumentasi

* [Laporan Utama Tim](reports/tim.md)
* [Laporan Rekonsiliasi Lintas Sumber](reports/rekonsiliasi.md)
* [Laporan Pilihan Basis Data SQL](reports/basis-data.md)
* [Laporan Validasi Skema](reports/validasi.md)
* [Kamus Data & Metadata](docs/data-dictionary.md)
* [Catatan Pemakaian AI (`AI_LOG.md`)](AI_LOG.md)
* Laporan Perorangan: [124450006](reports/individu/124450006.md) · [124450009](reports/individu/124450009.md) · [124450028](reports/individu/124450028.md) · [124450053](reports/individu/124450053.md)

---

## Panduan Reproduksi

Pastikan **Git** dan **Python 3.10+** sudah terpasang di perangkat Anda, lalu jalankan perintah berikut dari nol di terminal:

```bash
git clone https://github.com/KalebIstel/capstone-dw-kelompok-13.git && cd capstone-dw-kelompok-13
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 13
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

*(Opsional: jalankan `.venv\Scripts\python.exe -m unittest discover -s tests -v` di Windows atau `python -m unittest discover -s tests -v` untuk memverifikasi seluruh 20 unit test, serta `python src/silver/muat_sql.py` bila ingin membangun berkas SQLite terpisah `data/silver/silver.db`.)*

Pastikan keluaran menunjukkan status **LOLOS** (`1,325` baris Silver, `20/20` aturan validasi Silver + Gold) dan seluruh berkas analitis di `data/gold/` (`panel.parquet`, `tabel_nasional.parquet`, `rekonsiliasi.parquet`), basis data `data/gold/capstone.duckdb`, serta laporan pada `reports/` telah terbentuk.

---

## Lisensi

Proyek ini disusun untuk keperluan akademik dan portofolio analisis data. Silakan merujuk berkas `LICENSE` pada repositori ini untuk informasi penggunaan lebih lanjut.