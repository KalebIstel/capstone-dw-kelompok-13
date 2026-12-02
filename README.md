# Pemuda NEET dan Pekerja Anak di Indonesia (Kasus 13 — Klaster C: Gender dan Ketenagakerjaan)

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Database](https://img.shields.io/badge/SQL-DuckDB%20%7C%20SQLite-yellow?logo=duckdb&logoColor=black)](https://duckdb.org/)
[![Validation](https://img.shields.io/badge/Data%20Validation-Pandera%20(20%20Rules)-brightgreen)](https://pandera.readthedocs.io/)
[![Status](https://img.shields.io/badge/Pipeline%20Status-LOLOS-success)](#ringkasan-hasil-pipeline)

Repositori proyek akhir **Capstone Data Wrangling** Program Studi Sains Data, Institut Teknologi Sumatera (ITERA). Proyek ini membangun *pipeline* rekayasa data (*end-to-end data engineering pipeline*) yang dapat direproduksi sepenuhnya—mulai dari ekstraksi berkas mentah multi-format, penyeragaman skema, pembentukan tabel panel analitis, penyimpanan basis data relasional, hingga rekonsiliasi lintas sumber untuk mengevaluasi indikator **SDG 8.6.1 (Pemuda NEET)** dan **SDG 8.7.1 (Pekerja Anak)** di Indonesia lintas 38 provinsi dan perbandingan global.

---

## Pertanyaan Analisis

1. **Kelengkapan & Dinamika Wilayah Pemekaran (DOB):** Bagaimana kelengkapan panel data tingkat provinsi pada 38 provinsi (susunan 2025) setelah terbentuknya 4 Daerah Otonomi Baru (DOB) di Papua pada periode 2022–2025?
2. **Anomali Statistik vs Guncangan Struktural:** Sejauh mana nilai ekstrem tingkat provinsi mencerminkan disparitas ketenagakerjaan daerah yang riil dibandingkan patahan struktural serentak (seperti guncangan pandemi COVID-19 tahun 2020)?
3. **Konsistensi Multi-Format & Rekonsiliasi Global:** Seberapa konsisten angka resmi BPS antar-kanal distribusi (CSV statis vs WebAPI JSON), dan mengapa terdapat selisih antara angka nasional BPS dengan seri pembanding global dari ILOSTAT dan World Bank (WDI)?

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

Pengolahan data menerapkan arsitektur **Medallion (Bronze → Silver → Gold)** yang dilengkapi pencatatan *data lineage*, validasi skema otomatis, serta pemuatan ke mesin kueri SQL:

```text
[Lapis Bronze: data/raw/ (16 berkas terverifikasi SHA-256)]
       │
       ▼  1. Ekstraksi & Lineage (src/ekstraksi/)
          Pembacaan CSV, WebAPI JSON BPS, WDI JSON, dan SDMX-CSV ILOSTAT
          + penyematan metadata _berkas_raw & _sha256_raw
       │
       ▼  2. Pembersihan & Penyeragaman (src/silver/)
          Standarisasi 38 provinsi (susunan 2025), penyeragaman satuan ('persen'),
          encoding demografi, penyaringan 101 baris null WDI, & pelabelan 29 anomali (IQR & Z-score)
       │
       ▼  [Lapis Silver: data/silver/silver.parquet (1.325 baris) & data/silver/silver.db (SQLite)]
       │
       ▼  3. Transformasi & Integrasi Gold (src/gold/aturan_gold.py & tabel_nasional.py)
          • Panel Provinsi (data/gold/panel.parquet): Grid penuh 646 sel (38 provinsi × periode)
          • Tabel Nasional (data/gold/tabel_nasional.parquet): 76 baris integrasi 7 seri (1996–2025)
       │
       ▼  4. Rekonsiliasi Lintas Sumber (src/gold/rekonsiliasi.py)
          Full outer join antara seri utama BPS dengan pembanding ILOSTAT & WDI (5 pasangan, 80 baris)
          → data/gold/rekonsiliasi.parquet & reports/rekonsiliasi.md
       │
       ▼  5. Penyimpanan SQL & Validasi Otomatis (src/gold/muat_sql.py & src/validasi/)
          Pemuatan ke DuckDB (data/gold/capstone.duckdb) + 20 aturan validasi Pandera (16 Silver + 4 Gold)
       │
       ▼
[Keluaran Akhir: Tabel Analitis Gold, Database DuckDB/SQLite, & Laporan Validasi]
```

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
│   ├── ekstraksi/            # Pembacaan multiformat & pencatatan lineage SHA-256
│   ├── silver/               # Pembersihan, normalisasi 38 provinsi, & deteksi anomali
│   ├── gold/                 # Pembentukan panel, tabel nasional, rekonsiliasi, & muat SQL
│   └── validasi/             # 20 aturan validasi kualitas data (Pandera)
├── pipeline.py               # Skrip orkestrasi utama (Bronze → Silver → Gold → SQL → Validasi)
├── requirements.txt          # Daftar pustaka Python (pandas, duckdb, pandera, dll.)
└── README.md
```

---

## Tim Pengembang

| Nama | NIM | Komponen Utama | Peran Sampingan |
|---|---|---|---|
| **Kaleb Filbert Istel** | `124450053` | Integrasi, transformasi Gold, penyimpanan SQL, & rekonsiliasi | Koordinator |
| **Ashila Islamisahfa Vanisha** | `124450028` | Profil data, pembersihan Silver, & deteksi anomali | Analis |
| **Alfabiyi** | `124450006` | Ekstraksi data multiformat & *lineage* SHA-256 | Integrator |
| **Anggun Nita** | `124450009` | Validasi skema (Pandera) dan dokumentasi laporan | Reprodukser |

---

## Panduan Reproduksi

Pastikan **Git** dan **Python 3.10+** sudah terpasang di perangkat Anda, lalu ikuti langkah berikut untuk membangun ulang seluruh *pipeline* secara lokal:

1. **Clone repositori**
   ```bash
   git clone [https://github.com/KalebIstel/capstone-dw-kelompok-13.git](https://github.com/KalebIstel/capstone-dw-kelompok-13.git)
   cd capstone-dw-kelompok-13
   ```

2. **Buat dan aktifkan *virtual environment***
   ```bash
   python -m venv .venv
   ```
   * **Windows (PowerShell):**
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   * **macOS / Linux:**
     ```bash
     source .venv/bin/activate
     ```

3. **Instal dependensi**
   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan *pipeline* pengolahan data**
   ```bash
   python pipeline.py
   ```

5. **Verifikasi keluaran**
   Setelah eksekusi selesai, pastikan berkas analitis di `data/gold/` (`panel.parquet`, `tabel_nasional.parquet`, `rekonsiliasi.parquet`), basis data `data/gold/capstone.duckdb` serta `data/silver/silver.db`, dan laporan pada direktori `reports/` telah terbentuk dengan status validasi **LOLOS**.

---

## Lisensi

Proyek ini disusun untuk keperluan akademik dan portofolio analisis data. Silakan merujuk berkas `LICENSE` pada repositori ini untuk informasi penggunaan lebih lanjut.
````[cite: 3]