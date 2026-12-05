# Laporan Tim — Kelompok 13, Kasus 13 (Pemuda NEET dan Pekerja Anak)

Satu dokumen bersama, enam bagian. Angka ditarik ulang secara presisi dari `data/silver/silver.parquet`, `data/gold/`, dan `log-keputusan.csv` yang sudah di-*commit*.

---

## 1. Ringkasan
Kelompok 13 menangani **Kasus 13 (Klaster C: Gender dan Ketenagakerjaan)** yang mencakup 7 seri indikator: 2 seri utama BPS (`var1186` — Persentase Pemuda NEET usia 15–24 dan `var2658` — Persentase Pekerja Anak usia 5–17), 2 seri pembanding World Development Indicators / WDI (`SL.UEM.NEET.ZS` dan `SL.TLF.0714.ZS`), serta 3 seri pembanding ILOSTAT (`SDG_0861_SEX_RT`, `SDG_A871_SEX_AGE_RT`, dan `SDG_B871_SEX_AGE_RT`). 

Temuan utama terkait kualitas data menunjukkan bahwa data BPS memiliki konsistensi internal sempurna (selisih nilai $0.00$ antara berkas CSV datar dan JSON WebAPI pada seluruh 605 observasi), namun memiliki dinamika kelengkapan grid observasi pada provinsi pemekaran baru Papua (2024–2025) serta disparitas konseptual kelompok umur dan instrumen survei yang signifikan saat direkonsiliasi dengan seri global ILO dan Bank Dunia.

---

## 2. Data dan Lineage
- **Sumber Data:** Berkas mentah terdiri dari 16 berkas di `data/raw/` yang terverifikasi cocok 100% terhadap `MANIFEST.csv` melalui fungsi `src.common.manifest.periksa()`:
  - BPS: 4 berkas nilai (2 CSV, 2 WebAPI JSON) + 1 berkas `manifest_asal.json`. Total: 1.210 baris observasi riil di Silver.
  - WDI: 1 berkas data JSON (`data/kelompok-06-hal-01.json`) + 2 berkas metadata indikator. Dari 3.894 baris mentah, 132 baris terkait Kasus 13, dan 31 observasi riil non-null dimuat ke Silver.
  - ILOSTAT: 3 berkas data SDMX-CSV + 5 berkas struktur DSD JSON dan metadata dataflow. Total: 84 baris observasi riil di Silver.
- **Pembentukan Lineage:** Setiap baris pada `data/silver/silver.parquet` menyematkan dua kolom lineage wajib: `_berkas_raw` (jalur relatif berkas sumber terhadap `data/raw/`) dan `_sha256_raw` (sidik jari kriptografis heksadesimal 64 karakter dari `MANIFEST.csv`), menjamin auditabilitas penuh ke sumber primer.
- **Alasan Pilihan Basis Data (`DuckDB` & `SQLite`) vs Dokumen JSON Mentah:**
  - **Pilihan Engine (`DuckDB` untuk Silver + Gold terpadu; `SQLite` opsional di Silver):** Seluruh tabel Silver (`silver`, 1.325 baris) dan Gold (`gold_panel` 646 sel, `gold_tabel_nasional` 76 baris, `gold_rekonsiliasi` 80 baris) dimuat otomatis oleh `python pipeline.py` ke basis data analitis **DuckDB** (`data/gold/capstone.duckdb`, tidak di-commit sesuai aturan berkas besar via `*.duckdb` di `.gitignore`) dengan DDL dan kunci primer komposit di `src/gold/skema.sql`. **DuckDB** dipilih dibandingkan **PostgreSQL** karena bersifat *in-process serverless* tanpa konfigurasi *daemon*/port terpisah sehingga menjamin reproduksi satu perintah tim selalu selesai jauh di bawah 15 menit, sekaligus unggul dalam pemrosesan vektorisasi kolumnar (*OLAP*) dan integrasi langsung ke Parquet dibanding **SQLite** yang berorientasi baris (*row-oriented*), sementara skrip SQLite mandiri di lapis Silver (`src/silver/muat_sql.py`) tetap dipertahankan sebagai pelengkap *zero-dependency* bawaan pustaka standar Python (berkas `*.db` juga diabaikan di `.gitignore`).
  - **Perbandingan dengan Menyimpan Respons JSON Mentah sebagai Dokumen:** Pendekatan dokumen JSON mentah (*schema-on-read*) hanya cocok digunakan pada **lapis Bronze (`data/raw/`)** untuk menjaga keutuhan berkas sumber asli dari API/unduhan tanpa modifikasi. Sebaliknya, pada **lapis Silver dan Gold**, skema SQL relasional (*schema-on-write*) jauh lebih unggul karena menegakkan tipe kolom numerik/periode secara ketat, menjamin tidak ada sel ganda lewat penegakan `PRIMARY KEY` komposit dan batasan `CHECK`, menghemat ruang penyimpanan biner tanpa pengulangan nama atribut JSON per baris, serta mengeksekusi kueri agregasi lintas provinsi dan seri dalam hitungan milidetik (rincian lengkap DDL & perbandingan tersedia di [reports/basis-data.md](basis-data.md), keputusan `K-024`).

---

## 3. Masalah Data dan Penanganannya

### A. Tabel Rekapitulasi Masalah Data & Keputusan Pembersihan

| No | Kategori Masalah | Seri Terdampak | Baris / Kasus Terdampak | Rujukan Keputusan | Tindakan & Keputusan Pembersihan | Alternatif yang Ditolak | Dampak Terhadap Silver |
|:---:|:---|:---|:---:|:---:|:---|:---|:---:|
| 1 | **Format Wilayah & DOB Baru** | Semua seri BPS | 38 provinsi (termasuk 4 DOB Papua) | **K-001** | Standarisasi ke susunan 38 provinsi tahun 2025 (kode 2 digit BPS $\times 100$) dan 9999 untuk nasional. Empat provinsi baru Papua (`9200`, `9500`, `9600`, `9700`) diisi hanya pada tahun amatan yang tersedia (2024–2025) tanpa mengubah nilai historis provinsi induk. | Menggabungkan data DOB ke provinsi induk (`9100` dan `9400`) dengan pembobotan populasi, atau mengimputasi nilai historis 2015–2023. | Mempertahankan keaslian lineage riil BPS tanpa bias estimasi (0 baris diubah). |
| 2 | **Celah Panel (Missing Values)** | WDI (`SL.TLF.0714.ZS`, `SL.UEM.NEET.ZS`) | 101 baris pengamatan | **K-002** | Menyaring 101 baris amatan bernilai null (`NaN`) pada berkas mentah WDI sehingga hanya menyimpan 31 baris observasi riil non-null di Silver. | Mengimputasi nilai kosong (*forward-fill* / interpolasi) atau membiarkan nilai null masuk ke Silver. | Mengurangi 101 baris null dari berkas mentah WDI; Silver bersih dari nilai kosong. |
| 3 | **Format & Variasi Satuan** | Semua seri (7 seri) | 1.325 baris Silver | **K-003** | Menyeragamkan seluruh nilai satuan menjadi string tunggal `'persen'` pada lapis Silver berdasarkan metadata resmi BPS, WDI, dan ILOSTAT DSD. | Mempertahankan variasi string mentah seperti `'Persen'` (BPS), string kosong (WDI), atau `'PT'` (ILOSTAT). | Seluruh 1.325 baris Silver memiliki satuan seragam `'persen'`. |
| 4 | **Encoding Rincian Demografi** | BPS, WDI, ILOSTAT | 1.325 baris Silver | **K-004** | Membakukan kolom rincian: `'total'` untuk agregat nasional/provinsi tanpa disagregasi (BPS, WDI, ILO SEX_T), serta mengombinasikan kode dimensi demografi ILOSTAT (`'laki-laki'`, `'perempuan'`, `'15-17'`, `'laki-laki_15-17'`, `'perempuan_15-17'`). | Membuang rincian jenis kelamin dan kelompok umur pada ILOSTAT untuk memaksakan struktur tunggal sejak Silver. | Menyimpan rincian demografi apa adanya di Silver untuk seleksi analitis pada Gold. |
| 5 | **Deduplikasi Format Mentah** | BPS (`var1186`, `var2658`) | 1.210 baris (605 pasang kunci) | **K-005**, **K-009** | Menyimpan seluruh observasi dari berkas CSV datar (605 baris) dan JSON WebAPI (605 baris) di Silver dengan pembeda kolom `_berkas_raw`. Uji silang membuktikan selisih nilai $0.00$ pada seluruh 605 pasang kunci. | Memilih salah satu format secara sepihak dan membuang format lainnya sebelum masuk Silver. | 1.210 baris BPS disimpan di Silver; konsistensi antar-format terbukti $100\%$. |
| 6 | **Celah Observasi DOB Papua** | `var1186`, `var2658` | 38 sel kosong panel | **K-006** | Menetapkan status 4 DOB Papua: `belum_terbentuk` (<2022), `masa_transisi` (2022), dan `eligible` (mulai 2023). Ketiadaan data pada masa transisi tidak dihitung sebagai missing value galat survei. | Menghitung seluruh 38 provinsi sebagai eligible sejak 2015 sehingga memunculkan *false missingness*. | Mencegah salah tafsir kelengkapan panel pada evaluasi kualitas data. |
| 7 | **Outlier Riil vs Patahan Serentak** | `var1186`, `var2658` | 29 kandidat anomali | **K-007**, **K-008** | Mengklasifikasikan 29 kandidat anomali menjadi **23 outlier asli** dan **6 patahan diduga** (berdasarkan ambang pergerakan serentak $\ge 80\%$ wilayah searah). Seluruh nilai riil dipertahankan di Silver tanpa diubah (`nilai_diubah = tidak`). | Menghapus kandidat atau mengganti nilai ekstrem dengan median wilayah / imputasi. | Menjaga integritas data asli; 0 galat input numerik teridentifikasi. |
| 8 | **Patahan Metode ILO & Rekonsiliasi** | ILO `SDG_A871`, `SDG_B871` | 84 baris observasi | **K-010** | Menandai deret A871 sebagai patahan metode (2009 bersumber survei CLS, 2019 & 2023 bersumber Sakernas/LFS). Mencatat bahwa amatan 2009 A871 dan B871 bernilai identik karena kelompok 15–17 didefinisikan sama dari survei yang sama. | Menghapus salah satu seri sebagai duplikat, atau menganggap keduanya sebagai dua bukti independen. | Kedua seri dipertahankan sebagai seri terpisah sesuai kode DSD ILOSTAT. |
| 9 | **Koreksi Katalog & Kelompok Umur** | Semua seri pekerja anak | 4 seri pekerja anak | **K-011** | Mendokumentasikan perbedaan kelompok umur resmi: BPS 5–17 tahun (`var2658`), ILO 15–17 tahun (`SDG_A871`), dan WDI 7–14 tahun (`SL.TLF.0714.ZS`). Pasangan rekonsiliasi dikategorikan sebagai *perbedaan definisi/cakupan*. | Memaksakan perbandingan langsung tanpa koreksi catatan metadata kelompok umur. | Menghindari interpretasi keliru saat rekonsiliasi selisih angka antarsumber. |

---

### B. Rincian Temuan Kunci Profiling Data (Bahan Paparan Demo Sprint 1)

#### 1. Celah Panel dan Dinamika Wilayah Pemekaran Baru (DOB Papua)
Analisis kelengkapan matriks wilayah $\times$ periode (`reports/kelengkapan_panel_per_tahun.csv`) menunjukkan bahwa panel data Kasus 13 tidak berbentuk bujursangkar sempurna (*unbalanced panel*) akibat pemekaran wilayah administratif:
- **Seri NEET (`var1186`):**
  - Rentang 2015–2022: Terisi lengkap 34 provinsi (100% keterisian).
  - Tahun 2023: 38 provinsi berstatus eligible, 34 provinsi terisi, 4 DOB Papua belum terisi (89.47% keterisian).
  - Tahun 2024–2025: Terisi lengkap 38 provinsi (100% keterisian).
- **Seri Pekerja Anak (`var2658`):**
  - Rentang 2020–2022: Terisi lengkap 34 provinsi (100% keterisian).
  - Tahun 2023: 34 terisi dari 38 eligible (89.47% keterisian).
  - Tahun 2024: 36 terisi dari 38 eligible (94.74% keterisian; amatan Papua Barat Daya dan Papua Selatan belum tercakup).
  - Tahun 2025: 34 terisi dari 38 eligible (89.47% keterisian; amatan Kep. Riau, Papua Barat Daya, Papua Pegunungan, dan Papua Selatan tidak tersedia pada rilis BPS).
- **Celah Data WDI:** Berkas mentah WDI memuat 101 baris `null` pada indikator Indonesia karena WDI menyediakan slot tahunan 1960–2025 meskipun survei empiris pekerja anak dan NEET hanya dilakukan pada tahun-tahun tertentu. Penyaringan 101 baris kosong menghasilkan 31 baris observasi riil yang bersih di Silver.

#### 2. Analisis 29 Kandidat Anomali: Outlier Asli vs Patahan Struktural
Pemeriksaan anomali statistik menggunakan ambang gabungan $1.5 \times \text{IQR}$ dan $|Z\text{-score}| > 3$ mendeteksi **29 kandidat anomali** (14 pada `var1186` dan 15 pada `var2658`). Berdasarkan analisis pergerakan serentak wilayah (`reports/tahun_serentak.csv`) dengan ambang $\ge 80\%$ wilayah searah, kandidat dipilah menjadi:
1. **23 Outlier Asli (*Genuine Outliers*):**
   - Merupakan cerminan disparitas riil ketenagakerjaan daerah.
   - Provinsi Bali (`var1186` berkisar 5.33% s.d. 14.90%) dan DI Yogyakarta (9.78% s.d. 14.24%) secara konsisten berada jauh di bawah median nasional (22.25%) karena tingginya partisipasi sekolah dan serapan sektor pariwisata/jasa.
   - Provinsi Maluku (puncak 35.38% pada 2023) dan Sulawesi Utara (puncak 33.54% pada 2022) mencatat angka NEET tertinggi akibat terbatasnya serapan industri formal bagi pemuda lulusan sekolah menengah.
2. **6 Patahan Diduga (*Suspected Structural Breaks*):**
   - **Tahun 2020 (`var1186`):** Terjadi kenaikan serentak pada **88.24% wilayah**. Kandidat anomali Bali (naik dari 9.40% ke 14.90%) dan DIY (naik dari 9.78% ke 12.71%) bergerak searah dengan guncangan makro pandemi COVID-19 yang menutup sektor pariwisata.
   - **Tahun 2021 (`var1186`):** Terjadi penurunan serentak pada **82.35% wilayah**. Kandidat anomali DIY (turun dari 12.71% ke 9.89%) bergerak searah dengan fase pemulihan ekonomi pasca pembatasan sosial.
   - **Tahun 2024 (`var1186`):** Terjadi penurunan serentak pada **88.24% wilayah**, termasuk penurunan Bali ke 7.26%.
   - **Tahun 2024 (`var2658`):** Terjadi lonjakan pekerja anak serentak pada **81.25% wilayah**, ditandai kenaikan tajam di Nusa Tenggara Timur (dari 3.57% ke 5.18%) dan Sulawesi Tenggara (dari 2.83% ke 5.12%).
3. **Konfirmasi Galat Input:**
   - Hasil audit pada `reports/ringkasan_pemeriksaan_kualitas.csv` membuktikan **0 nilai negatif**, **0 nilai di atas 100**, **0 duplikat baris**, dan **0 nilai berkali lipat dari median wilayah**. Oleh karena itu, diputuskan tidak ada nilai yang diubah atau dihapus (`nilai_diubah = tidak`).

#### 3. Konsistensi Internal Multi-Format BPS (CSV vs WebAPI JSON)
BPS menyediakan data dalam dua kanal distribusi: berkas CSV unduhan statis dan respons JSON dari WebAPI. Uji silang pada 605 observasi BPS membuktikan:
- Seluruh 605 kombinasi kunci komposit `(seri_kode, wilayah_kode, periode)` berpasangan sempurna antara CSV dan JSON.
- Nilai numerik persentase identik hingga desimal terakhir ($\Delta = 0.000000$).
- Hal ini membuktikan bahwa pada snapshot per 17 Oktober 2026, belum ada revisi data antara kedua saluran distribusi BPS.

#### 4. Keterbandingan Metodologi & Definisi Seri Pembanding Global
Pemeriksaan metadata ILOSTAT DSD dan WDI mengonfirmasi batasan komparabilitas yang krusial untuk persiapan integrasi Tahap 6:
- **Indikator NEET (SDG 8.6.1):** Definisi BPS (`var1186`), ILO (`SDG_0861_SEX_RT`), dan WDI (`SL.UEM.NEET.ZS`) selaras pada kelompok umur **15–24 tahun**. Seri WDI dan total ILO terbukti bernilai identik 100% (contoh: tahun 2023 nasional tercatat 16.99% di kedua sumber global, dibandingkan 21.01% pada BPS), menunjukkan bahwa World Bank mengadopsi data terharmonisasi ILO.
- **Indikator Pekerja Anak (SDG 8.7.1):**
  - BPS (`var2658`): Mengukur persentase anak usia **5–17 tahun** yang bekerja (rentang 0.38% s.d. 6.32%).
  - ILO Definisi A (`SDG_A871_SEX_AGE_RT`): Secara konseptual mencakup 5–17 tahun, namun berkas amatan empiris Indonesia hanya memuat kelompok umur **15–17 tahun** (`AGE_CLDVERSION_Y15-17`) dengan amatan riil tahun 2023 sebesar 1.70% (laki-laki 2.10%, perempuan 1.30%).
  - WDI (`SL.TLF.0714.ZS`): Mengukur anak usia **7–14 tahun** pada periode 1996–2010 (rentang 3.70% s.d. 9.94%), sehingga memiliki irisan waktu 0 tahun dengan data BPS (2020–2025).

---


## 4. Integrasi dan Rekonsiliasi

Bagian ini disusun berdasarkan keluaran lapis Gold (`data/gold/panel.parquet`, `data/gold/tabel_nasional.parquet`, dan `data/gold/rekonsiliasi.parquet`) serta catatan keputusan (`log-keputusan.csv`). Seluruh angka yang tertera dapat ditarik ulang langsung dari berkas-berkas tersebut.

### 4.1 Ringkasan Arsitektur Integrasi Silver ke Gold

Proses integrasi Silver ke Gold dijalankan otomatis melalui `python pipeline.py` dan menghasilkan tiga keluaran utama (K-017 s.d. K-025):

1. **Panel Provinsi (`data/gold/panel.parquet`):** Dari 1.325 baris Silver, aturan Gold (`src/gold/aturan_gold.py`) secara deterministik menyisihkan:
   - **605 baris** duplikat format JSON WebAPI BPS (konsistensi nilai terbukti $\Delta = 0.000000$ pada 605 pasang; K-017, K-009),
   - **0 baris** sub-tahunan (seluruh 720 baris Silver sudah tahunan; K-018), dan
   - **132 baris** nasional (`wilayah_kode = 9999`) dan disagregasi non-panel (17 baris nasional BPS, 31 baris WDI, 84 baris ILOSTAT termasuk disagregasi gender; K-019).

   Sebanyak **588 observasi** provinsi ber-rincian `total` diperluas menjadi **grid penuh 646 sel** (`var1186`: 418 sel, `var2658`: 228 sel). Grid memuat **58 sel kosong eksplisit** (36 `belum_terbentuk`, 8 `masa_transisi`, 14 `missing`; K-020) dan mewarisi **29 penanda anomali Sprint 1** (23 `outlier_asli`, 6 `patahan_diduga`; K-007). Satuan diseragamkan ke `persen` tanpa mengubah nilai asli, dan ketertelusuran **588/588** sel terisi ke Silver diverifikasi (K-021).

2. **Tabel Nasional (`data/gold/tabel_nasional.parquet`):** Mengintegrasikan 7 seri Kasus 13 pada tingkat nasional (`wilayah_kode = 9999`) sebanyak **76 baris observasi** dalam **30 periode (1996–2025)**. Kolom `asal_angka` membedakan **17 baris `baris_indonesia`** (BPS `var1186` 2015–2025 dan `var2658` 2020–2025) dan **59 baris `pembanding`** (ILOSTAT dan WDI). Agregat provinsi tidak dibuat tanpa bobot populasi mikro Sakernas (K-023). Kedua definisi pekerja anak ILO (`SDG_A871_SEX_AGE_RT` dan `SDG_B871_SEX_AGE_RT`) dipertahankan sebagai seri terpisah (K-022).

   Nilai BPS Indonesia (`baris_indonesia`) yang dapat ditarik ulang dari `data/gold/tabel_nasional.parquet`:

   | Periode | `var1186` (NEET 15–24, %) | `var2658` (Pekerja Anak 5–17, %) |
   |:---:|---:|---:|
   | 2015 | 24.770 | — |
   | 2016 | 23.190 | — |
   | 2017 | 21.410 | — |
   | 2018 | 22.150 | — |
   | 2019 | 21.770 | — |
   | 2020 | 24.280 | 2.150 |
   | 2021 | 22.400 | 1.740 |
   | 2022 | 23.220 | 1.600 |
   | 2023 | 22.250 | 1.530 |
   | 2024 | 20.310 | 1.930 |
   | 2025 | 19.440 | 1.640 |

3. **Tabel Rekonsiliasi (`data/gold/rekonsiliasi.parquet`):** Dihasilkan oleh `src/gold/rekonsiliasi.py` via *full outer join* pada periode, sehingga **80 baris** mencakup 5 pasangan: **19 baris berpasangan** (memiliki irisan periode) dan **61 baris tanpa pasangan** (`selisih = NULL`, kategori `tidak_beririsan`). Dimuat ke tabel `gold_rekonsiliasi` di `data/gold/capstone.duckdb` dan didokumentasikan di `reports/rekonsiliasi.md` (K-025).

---

### 4.2 Matriks Pasangan yang Dibandingkan

| Kode | Pasangan yang Dibandingkan | Seri Utama | Seri Pembanding | Kelompok Umur | Irisan Tahun | Total Baris | Berpasangan | Tanpa Pasangan |
|:---:|---|---|---|:---:|:---:|---:|---:|---:|
| **P1** | NEET: BPS vs ILOSTAT | `var1186` | `SDG_0861_SEX_RT` | 15–24 vs 15–24 | 2015–2023 (9 tahun) | 26 | 9 | 17 |
| **P2** | NEET: BPS vs WDI | `var1186` | `SL.UEM.NEET.ZS` | 15–24 vs 15–24 | 2015–2023 (9 tahun) | 30 | 9 | 21 |
| **P3** | Pekerja Anak: BPS vs ILO Def. A | `var2658` | `SDG_A871_SEX_AGE_RT` | 5–17 vs 15–17 | 2023 (1 tahun) | 8 | 1 | 7 |
| **P4** | Pekerja Anak: BPS vs ILO Def. B | `var2658` | `SDG_B871_SEX_AGE_RT` | 5–17 vs 15–17 | Tidak ada (0 tahun) | 7 | 0 | 7 |
| **P5** | Pekerja Anak: BPS vs WDI | `var2658` | `SL.TLF.0714.ZS` | 5–17 vs 7–14 | Tidak ada (0 tahun) | 9 | 0 | 9 |
| | **Total** | | | | | **80** | **19** | **61** |

> [!NOTE] Sumber data pasangan: `_berkas_raw_utama` (BPS: `bps/2026-10-17/sdg8_neet.csv` atau `bps/2026-10-17/sdg8_8_7_1_v2658.csv`) dan `_berkas_raw_pembanding` (ILOSTAT: `ilostat/2026-10-20/data/DF_SDG_*.csv`; WDI: `wdi/2026-10-20/data/kelompok-06-hal-01.json`) tersimpan di setiap baris `rekonsiliasi.parquet` bersama `_sha256_raw` masing-masing untuk auditabilitas penuh.

---

### 4.3 Tabel Selisih Lengkap — 19 Baris Berpasangan

Seluruh angka berikut ditarik ulang langsung dari `data/gold/rekonsiliasi.parquet` (kolom `nilai_utama`, `nilai_pembanding`, `selisih`, `kategori_selisih`):

| ID | Periode | Nilai BPS (%) | Nilai Pembanding (%) | Selisih (pp) | Kategori Penjelasan |
|:---:|:---:|---:|---:|---:|:---|
| **P1** | 2015 | 24.770 | 22.919 | **+1.851** | `metode berbeda` |
| **P1** | 2016 | 23.190 | 22.479 | **+0.711** | `metode berbeda` |
| **P1** | 2017 | 21.410 | 21.449 | **−0.039** | `metode berbeda` |
| **P1** | 2018 | 22.150 | 21.738 | **+0.412** | `metode berbeda` |
| **P1** | 2019 | 21.770 | 20.547 | **+1.223** | `metode berbeda` |
| **P1** | 2020 | 24.280 | 21.800 | **+2.480** | `belum terjelaskan` |
| **P1** | 2021 | 22.400 | 22.455 | **−0.055** | `metode berbeda` |
| **P1** | 2022 | 23.220 | 22.336 | **+0.884** | `metode berbeda` |
| **P1** | 2023 | 22.250 | 21.569 | **+0.681** | `metode berbeda` |
| **P2** | 2015 | 24.770 | 22.919 | **+1.851** | `metode berbeda` |
| **P2** | 2016 | 23.190 | 22.479 | **+0.711** | `metode berbeda` |
| **P2** | 2017 | 21.410 | 21.449 | **−0.039** | `metode berbeda` |
| **P2** | 2018 | 22.150 | 21.738 | **+0.412** | `metode berbeda` |
| **P2** | 2019 | 21.770 | 20.547 | **+1.223** | `metode berbeda` |
| **P2** | 2020 | 24.280 | 21.800 | **+2.480** | `belum terjelaskan` |
| **P2** | 2021 | 22.400 | 22.455 | **−0.055** | `metode berbeda` |
| **P2** | 2022 | 23.220 | 22.336 | **+0.884** | `metode berbeda` |
| **P2** | 2023 | 22.250 | 21.569 | **+0.681** | `metode berbeda` |
| **P3** | 2023 | 1.530 | 1.567 | **−0.037** | `cakupan berbeda` |

**Statistik ringkasan (19 baris berpasangan):** Median selisih = **+0.711 pp** · Median selisih absolut = **0.711 pp** · Selisih terbesar = **+2.480 pp** (P1/P2, 2020) · Selisih terkecil = **−0.037 pp** (P3, 2023).

> [!NOTE] P2 (WDI) memiliki nilai identik dengan P1 (ILOSTAT) pada 2015–2023 karena World Bank mengadopsi data terharmonisasi ILO. P1 dan P2 bukan dua bukti independen pada periode tersebut (K-010).

---

### 4.4 Penjelasan Kategori Rekonsiliasi

#### 1. `metode berbeda` — P1 & P2, 2015–2019 dan 2021–2023 (16 baris)
Meskipun BPS (`var1186`) dan ILOSTAT (`SDG_0861_SEX_RT`) sama-sama menggunakan **Sakernas/LFS** dan kelompok umur **15–24 tahun**, ILOSTAT mengolah ulang mikrodata (*micro data processing*, tercatat di kolom `NOTE_SOURCE` berkas `DF_SDG_0861_SEX_RT.csv`) dengan definisi pelatihan dan referensi yang terharmonisasi berbeda dari tabulasi resmi BPS. Perbedaan tanggal pembaruan (BPS: `last_update 2026-02-24` vs snapshot ILO: `2026-10-20`) juga mencerminkan kemungkinan revisi seri berbeda waktu. Selisih pada periode ini (kisaran −0.055 s.d. +1.851 pp) konsisten dengan literatur harmonisasi ILO yang umumnya menghasilkan angka lebih rendah dari publikasi resmi negara.

#### 2. `belum terjelaskan` — P1 & P2, 2020 (2 baris)
Selisih ekstrem **+2.480 pp** (BPS: 24.28% vs ILO/WDI: 21.80%) pada 2020 menonjol dibandingkan pola 2015–2019 dan 2021–2023. Dugaan: penyesuaian instrumen wawancara telepon Sakernas atau reklasifikasi peserta pelatihan pada awal pandemi COVID-19 sebelum revisi seri dicatat. **Bukti yang dicari namun tidak ditemukan:** kolom `OBS_STATUS` dan `NOTE_INDICATOR` pada `DF_SDG_0861_SEX_RT.csv` bernilai kosong (`NaN`) untuk tahun 2020; metadata WDI (`sumber2_indikator.json`) merujuk ke ILOSTAT tanpa catatan tahunan 2020; dan berkas mentah BPS (`sdg8_neet.json`) tidak memuat rincian metodologi tahunan. Selisih ini tidak dihapus atau disesuaikan (K-025).

#### 3. `cakupan berbeda` — P3, 2023 (1 baris)
Meskipun DSD `SDG_A871_SEX_AGE_RT.json` mendefinisikan kerangka **5–17 tahun**, data aktual Indonesia di `DF_SDG_A871_SEX_AGE_RT.csv` hanya memuat kode dimensi `AGE_CLDVERSION_Y15-17` (**15–17 tahun**). BPS `var2658` mencakup **5–17 tahun**. Irisan 1 tahun (2023): BPS = **1.530%** vs ILO = **1.567%**, selisih **−0.037 pp**. Angka ILO yang sedikit lebih tinggi konsisten dengan kelompok umur yang lebih sempit (15–17 tahun cenderung mencatat prevalensi pekerja anak lebih tinggi per segmen kelompok umur tertentu dibanding anak 5–14 tahun yang umumnya kurang terekspos ekonomi formal di Indonesia).

#### 4. `tidak_beririsan` — P3 parsial, P4, P5 (61 baris)
Digunakan ketika kedua seri tidak memiliki periode pengamatan yang sama, sehingga selisih tidak dapat dihitung. Nilai `selisih = NULL` bukan berarti selisih nol:
- **P4** (`var2658` vs `SDG_B871_SEX_AGE_RT`): ILO hanya memiliki amatan 2009 (nilai 4.527%, survei CLS), sedangkan BPS memiliki data 2020–2025. DSD B871 memperluas definisi dengan memasukkan pekerjaan rumah tangga ≥ 21 jam/minggu.
- **P5** (`var2658` vs `SL.TLF.0714.ZS`): WDI (`Understanding Children's Work`, kelompok **7–14 tahun**) berhenti pada 2010 (amatan 2000, 2009, 2010; kisaran 3.70%–8.93%), terpisah jeda 10 tahun dari BPS yang mulai 2020. Kelompok umur pun berbeda (7–14 vs 5–17 tahun).

---

### 4.5 Kesiapan Integrasi dan Reproduksibilitas

Seluruh keluaran integrasi dan rekonsiliasi dapat direproduksi dengan satu perintah:

```bash
python pipeline.py
```

Log eksekusi terakhir yang diverifikasi (uji bersih `python pipeline.py` dari nol):
```
ekstraksi  selesai dalam 0.2 s
silver     selesai dalam 0.1 s
Panel Gold tersimpan di data/gold/panel.parquet (646 sel) | tertelusur Silver: 588/588 | penanda anomali: 23 outlier_asli, 6 patahan_diduga
Tabel nasional Gold tersimpan di data/gold/tabel_nasional.parquet (76 baris, 30 periode x 7 seri | asal_angka: 17 baris_indonesia, 59 pembanding | tertelusur Silver: 76/76)
Tabel rekonsiliasi Gold tersimpan di data/gold/rekonsiliasi.parquet & reports/tabel_rekonsiliasi.csv (80 baris, 5 pasangan | berpasangan: 19, tanpa pasangan: 61 | selisih_median: +0.711)
Basis data SQL (DuckDB) tersimpan di data/gold/capstone.duckdb (silver=1325, gold_panel=646, gold_tabel_nasional=76, gold_rekonsiliasi=80)
gold       selesai dalam 1.8 s
[VALIDASI TOTAL] Lolos 20/20 aturan (Silver + Gold).
validasi   selesai dalam 0.2 s
```

Validasi otomatis (`src/validasi/`) memastikan:
- **Aturan Gold 1:** Kunci panel unik — 0 duplikat pada `['seri_kode', 'wilayah_kode', 'periode', 'rincian']`.
- **Aturan Gold 2:** Satuan satu per indikator — setiap indikator memiliki tepat 1 satuan (`persen`).
- **Aturan Gold 3:** Setiap sel Gold punya pasangan di Silver — **588/588** sel terisi cocok.
- **Aturan Gold 4:** Setiap baris rekonsiliasi punya kategori — **76/76** baris memiliki `topik`, `peran_seri`, dan `asal_angka` lengkap.

*(Catatan cakupan: analisis skala arsip 142 rilis WDI melalui `--arsip-wdi` belum sempat diimplementasikan pada Sprint 3 dan dicatat pada bagian keterbatasan di bawah.)*

---

## 5. Validasi dan Reproduksibilitas

### A. Aturan Validasi Otomatis dan Hasilnya
- **Validasi Silver (`src/validasi/validasi_silver.py`, Pandera):** **16/16 aturan LOLOS** untuk seluruh `1.325` baris `data/silver/silver.parquet` — mencakup kelengkapan & tipe 11 kolom wajib, kesesuaian himpunan `sumber`/`seri_kode`/`rincian`/`satuan` (`persen`), rentang rasio `0 <= nilai <= 100`, regex periode 4 digit (`^\d{4}$`), validitas kode wilayah (38 provinsi + `9999`), keunikan kunci komposit 6 atribut `(sumber, seri_kode, wilayah_kode, periode, rincian, _berkas_raw)`, serta format SHA-256 64 karakter heksadesimal.
- **Validasi Gold & Rekonsiliasi (`src/validasi/validasi_gold.py`):** **4/4 aturan LOLOS** — keunikan kunci panel pada `646` sel (`0` duplikat), konsistensi satuan tunggal (`persen`) per indikator, keterlacakan `588/588` sel panel Gold terisi terhadap Silver, dan kelengkapan kategori pada `76/76` baris `data/gold/tabel_nasional.parquet`. Total aturan otomatis di `reports/validasi.md`: **20/20 aturan LOLOS**.
- **Pemeriksa Skema Starter (`src/common/skema.py`):** Keluaran `python -m src.common.skema data/silver/silver.parquet` menghasilkan **`LOLOS  1,325 baris, 7 seri, 39 wilayah, 8 berkas sumber`**.
- **Suite Uji Otomatis (`tests/`):** `.venv\Scripts\python.exe -m unittest discover -s tests -v` lulus **`20/20` unit test** (`test_aturan_gold.py`, `test_tabel_nasional.py`, `test_sql_gold.py`, `test_rekonsiliasi.py`, dan `test_laporan_rekonsiliasi.py`).

### B. Waktu Eksekusi `python pipeline.py` dari Nol
Dari uji reproduksi bersih setelah menghapus artefak turunan (`silver.parquet`, `data/gold/*.parquet`, `capstone.duckdb`) dengan seluruh 16 berkas mentah terverifikasi `MANIFEST.csv`:
- **Rincian waktu pemrosesan tahap internal (`pipeline.py`):** `ekstraksi` `0.2 s` $\to$ `silver` `0.1 s` $\to$ `gold` (`panel.parquet`, `tabel_nasional.parquet`, `rekonsiliasi.parquet`, `capstone.duckdb`) `1.8 s` $\to$ `validasi` (`20/20` aturan) `0.2 s` (**total durasi pipeline `~2.3 s`**).
- **Waktu *wall-clock* penuh dari nol** (termasuk *cold-start* interpreter Python dan impor pustaka `pandas`, `pyarrow`, `duckdb`, `pandera` di Windows AMD64): **`15.3 s`**, jauh di bawah batas toleransi 15 menit.

### C. Perintah Reproduksi (Sama dengan `README.md`)
```bash
git clone https://github.com/KalebIstel/capstone-dw-kelompok-13.git && cd capstone-dw-kelompok-13
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python unduh_data.py --kasus 13
python pipeline.py
python -m src.common.skema data/silver/silver.parquet
```

### D. Keterbatasan yang Tersisa
1. **Tahap 7 (Arsip WDI 142 Rilis & Perbandingan `pandas` vs `DuckDB`) belum dikerjakan:** Direktori `src/skala/` dan eksekusi `python unduh_data.py --arsip-wdi` untuk melacak revisi seri pembanding WDI lintas 142 rilis serta *benchmark* skala `pandas` vs `DuckDB` belum diimplementasikan di repositori hingga akhir Sprint 3.
2. **Penyebab Lonjakan Selisih NEET Tahun 2020 (`+2.480` pp) Masih `belum terjelaskan`:** Kolom `OBS_STATUS` dan `NOTE_INDICATOR` pada `DF_SDG_0861_SEX_RT.csv` kosong pada 2020 dan metadata `sdg8_neet.json` BPS hanya mencantumkan `"Sumber: Sakernas, BPS"`, sehingga dugaan penyesuaian wawancara telepon/pelatihan Sakernas awal pandemi belum dapat dikonfirmasi tanpa dokumen metodologi BPS eksternal.
3. **Keterbatasan Cakupan & Irisan Pekerja Anak (`SDG 8.7.1`) dan Bobot Mikro Sakernas:** Seri WDI `SL.TLF.0714.ZS` (umur 7–14) berhenti di `2010` dan ILO `SDG_B871_SEX_AGE_RT` hanya tersedia pada `2009`, sehingga terdapat `0` tahun tumpang tindih dengan BPS `var2658` (`2020–2025`); selain itu, ketiadaan penimbang populasi mikro Sakernas membuat agregat nasional tidak boleh dihitung dari rata-rata provinsi tanpa bobot (`K-023`).

---

## 6. Pembagian Kerja Tim (Sprint 1–3)

Tim Kelompok 13 beranggotakan 4 mahasiswa aktif (1 anggota awal, **Siti Sarifah Sumamah**, mengambil cuti akademik sejak awal semester sehingga komponen *Transformasi dan Panel* dikerjakan kolaboratif).

| Anggota Tim | NIM | Komponen Utama | Tugas Sampingan | Kontribusi Utama (Sprint 1–3) & Tanggung Jawab Laporan |
|---|:---:|---|---|---|
| **Alfayya Rafif Abiyyi Rosyid Ridlo** | `124450006` | Ekstraksi dan Lineage (Tahap 1) | Integrator Tim | Modul ekstraksi multiformat Ber-Lineage (`src/ekstraksi/`), kategorisasi 29 anomali (`K-007`–`K-010`), tabel nasional Gold `76` baris (`src/gold/tabel_nasional.py`, `K-022`–`K-023`), audit integrasi PR (`reports/integrasi_sprint1.md`, `reports/integrasi_sprint2.md`), Bagian 2 `reports/tim.md`, dan [reports/individu/124450006.md](individu/124450006.md). |
| **Anggun Nita** | `124450009` | Validasi dan Dokumentasi (Tahap 8) | Reproduksi & Demo | Metadata kelompok umur (`src/silver/metadata.py`, `K-011`), kamus data & studi jejak lineage (`docs/data-dictionary.md`), validasi otomatis `16` Silver + `4` Gold = `20/20` aturan (`src/validasi/`, `reports/validasi.md`), naskah reproduksi Demo Sprint 1 (`reports/reproduksi_demo_sprint1.md`), pembersihan repo & portofolio `README.md`, Bagian 5 `reports/tim.md`, dan [reports/individu/124450009.md](individu/124450009.md). |
| **Ashila Islamisahfa Vanisha** | `124450028` | Profil dan Pembersihan Data (Tahap 2–3) + Aturan Panel Gold (Tahap 4) | Analis Utama | Profiling kelengkapan grid 38 provinsi & 4 DOB Papua (`K-006`–`K-010`), evaluasi 29 kandidat anomali & patahan metode ILO, aturan deterministik satu nilai per sel Gold & panel `646` sel (`src/gold/aturan_gold.py`, `K-017`–`K-021`), perluasan Bagian 4 `reports/tim.md`, dan [reports/individu/124450028.md](individu/124450028.md). |
| **Kaleb Filbert Istel** | `124450053` | Integrasi, Penyimpanan SQL, & Rekonsiliasi (Tahap 5–6) + Kolaborasi Silver/Gold | Koordinator Tim & Penjaga Data | Standarisasi Silver `1.325` baris (`src/silver/transformasi.py`, `K-001`–`K-005`), DDL & pemuat SQLite (`src/silver/muat_sql.py`) dan DuckDB 4 tabel berkunci primer (`src/gold/skema.sql`, `src/gold/muat_sql.py`, `reports/basis-data.md`, `K-024`), tabel rekonsiliasi `5` pasangan `80` baris (`src/gold/rekonsiliasi.py`, `reports/rekonsiliasi.md`, `K-025`), koordinasi Sprint Goal & Demo Sprint 2, sinkronisasi `tests/test_laporan_rekonsiliasi.py`, finalisasi `reports/tim.md` (Bagian 1, 5, 6), dan [reports/individu/124450053.md](individu/124450053.md). |
