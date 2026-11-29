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

Bagian ini disusun langsung dari keluaran lapis Gold (`data/gold/panel.parquet` dan `data/gold/tabel_nasional.parquet`) serta catatan keputusan (`log-keputusan.csv` `K-001`–`K-023`) sebagai bahan utama paparan **Demo Sprint 2**.

### 4.1 Ringkasan Arsitektur Integrasi Silver $\to$ Gold
1. **Seleksi Deterministik ke Panel Provinsi (`data/gold/panel.parquet`):** Dari **1.325** baris Silver, aturan Gold (`src/gold/aturan_gold.py`) menyisihkan **605** baris duplikat JSON WebAPI BPS (`K-017`), **0** baris sub-tahunan (`K-018`), serta **132** baris nasional dan disagregasi (`17` BPS nasional, `31` WDI, `84` ILOSTAT — termasuk `56` disagregasi gender) ke luar panel provinsi (`K-019`). Sebanyak **588** observasi provinsi ber-rincian `total` diperluas menjadi grid penuh **646 sel** (`418` sel `var1186` 2015–2025 + `228` sel `var2658` 2020–2025) dengan **58** sel kosong eksplisit (`36 belum_terbentuk`, `8 masa_transisi`, `14 missing`; `K-006`, `K-020`), **29** penanda anomali Sprint 1 terbawa utuh (`23 outlier_asli`, `6 patahan_diduga`; `K-007`, `K-020`), serta satuan seragam `persen` tanpa normalisasi destruktif (`K-021`).
2. **Tabel Nasional Integrasi (`data/gold/tabel_nasional.parquet`):** Menyandingkan seluruh **7 seri** Kasus 13 pada tingkat nasional (`wilayah_kode = 9999`) sebanyak **76 baris observasi teramati** across **30 periode** (`1996`–`2025`) dengan rincian agregat nasional (`total` atau `15-17`, `K-022`). Kolom `asal_angka` membedakan **17** baris `baris_indonesia` (`11` `var1186` + `6` `var2658`) dari **59** baris `pembanding` (`24` `SDG_0861_SEX_RT`, `28` `SL.UEM.NEET.ZS`, `3` `SDG_A871_SEX_AGE_RT`, `1` `SDG_B871_SEX_AGE_RT`, `3` `SL.TLF.0714.ZS`), sekaligus menolak agregat provinsi tanpa bobot populasi mikro Sakernas (`K-023`). Kedua definisi pekerja anak ILO (`SDG_A871_SEX_AGE_RT` dan `SDG_B871_SEX_AGE_RT`) dipertahankan sebagai seri terpisah (`K-010`, `K-019`).

### 4.2 Matriks Pasangan yang Dibandingkan & Besar Selisih

| Kode | Pasangan yang Dibandingkan | Seri Utama (BPS) | Seri Pembanding | Kelompok Umur | Irisan Tahun | Besar Selisih (`Utama - Pembanding`, pp) | Kategori Penjelasan |
|:---:|---|---|---|:---:|:---:|---|---|
| **P1** | NEET: BPS vs ILOSTAT | `var1186` (`total`) | `SDG_0861_SEX_RT` (`total`) | `15-24` vs `15-24` | **9 tahun** (`2015`–`2023`) | Rata-rata **`+0.905`**, median **`+0.711`**, rentang **`-0.055`** (`2021`) s.d. **`+2.480`** (`2020`) | **`metode`** |
| **P2** | NEET: BPS vs WDI | `var1186` (`total`) | `SL.UEM.NEET.ZS` (`total`) | `15-24` vs `15-24` | **9 tahun** (`2015`–`2023`) | Rata-rata **`+0.905`**, median **`+0.711`**, rentang **`-0.055`** (`2021`) s.d. **`+2.480`** (`2020`) | **`metode`** *(bukan bukti independen dari P1)* |
| **P3** | Antar-Pembanding NEET: ILOSTAT vs WDI | — | `SDG_0861_SEX_RT` vs `SL.UEM.NEET.ZS` | `15-24` vs `15-24` | **24 tahun** (`2000`–`2023`) | **`0.000`** pada 23 tahun (`2001`–`2023`); **`+0.001`** pada tahun **`2000`** (`29.376%` vs `29.375%`) | **`metode`** / pembulatan rilis *(uji `vintage` di Sprint 3)* |
| **P4** | Pekerja Anak: BPS vs ILOSTAT Def A | `var2658` (`total`) | `SDG_A871_SEX_AGE_RT` (`15-17`) | `5-17` vs `15-17` | **1 tahun** (`2023`) | **`-0.037`** (`1.530%` vs `1.567%`) | **`cakupan`** (umur) + **`metode`** (CLS vs LFS) |
| **P5** | Pekerja Anak: BPS vs ILOSTAT Def B | `var2658` (`total`) | `SDG_B871_SEX_AGE_RT` (`15-17`) | `5-17` vs `15-17` | **0 tahun** (BPS `2020`–`2025`; ILO B hanya `2009`: `4.527%`) | *N/A* (tidak beririsan) | **`definisi`** (pekerjaan domestik) + **`cakupan`** |
| **P6** | Pekerja Anak: BPS vs WDI | `var2658` (`total`) | `SL.TLF.0714.ZS` (`total`) | `5-17` vs `7-14` | **0 tahun** (BPS `2020`–`2025`; WDI `2000, 2009, 2010`) | *N/A* (tidak beririsan) | **`cakupan`** (umur `7-14` vs `5-17`) + jeda 10 tahun |

### 4.3 Tabel Detail Nilai & Selisih Tahunan Periode Beririsan

#### A. Rekonsiliasi Tahunan Pemuda NEET (`2015`–`2023`, 9 Tahun Irisan)
| Tahun | BPS `var1186` (%) | ILO `SDG_0861_SEX_RT` (%) | WDI `SL.UEM.NEET.ZS` (%) | Selisih BPS − ILO (pp) | Selisih BPS − WDI (pp) | Selisih ILO − WDI (pp) |
|:---:|---:|---:|---:|---:|---:|---:|
| 2015 | 24.77 | 22.919 | 22.919 | +1.851 | +1.851 | 0.000 |
| 2016 | 23.19 | 22.479 | 22.479 | +0.711 | +0.711 | 0.000 |
| 2017 | 21.41 | 21.449 | 21.449 | -0.039 | -0.039 | 0.000 |
| 2018 | 22.15 | 21.738 | 21.738 | +0.412 | +0.412 | 0.000 |
| 2019 | 21.77 | 20.547 | 20.547 | +1.223 | +1.223 | 0.000 |
| 2020 | 24.28 | 21.800 | 21.800 | +2.480 | +2.480 | 0.000 |
| 2021 | 22.40 | 22.455 | 22.455 | -0.055 | -0.055 | 0.000 |
| 2022 | 23.22 | 22.336 | 22.336 | +0.884 | +0.884 | 0.000 |
| 2023 | 22.25 | 21.569 | 21.569 | +0.681 | +0.681 | 0.000 |
| **Ringkasan** | **21.41–24.77** | **20.547–22.919** | **20.547–22.919** | **Rata-rata +0.905 / Med +0.711** | **Rata-rata +0.905 / Med +0.711** | **0.000** (`2000`: `+0.001`) |

#### B. Titik Amatan Seri Pekerja Anak di `data/gold/tabel_nasional.parquet`
| Tahun | BPS `var2658` (`5-17`, %) | ILO Def A `SDG_A871` (`15-17`, %) | ILO Def B `SDG_B871` (`15-17`, %) | WDI `SL.TLF.0714.ZS` (`7-14`, %) | Catatan Rekonsiliasi |
|:---:|---:|---:|---:|---:|---|
| 2000 | — | — | — | 8.934 | Hanya WDI (usia 7–14) |
| 2009 | — | 4.527 | 4.527 | 6.600 | A871 dan B871 identik (survei CLS yang sama, `K-010`) |
| 2010 | — | — | — | 3.700 | Tahun terakhir seri WDI pekerja anak |
| 2019 | — | 2.584 | — | — | A871 beralih dari CLS ke LFS (`K-010`) |
| 2020–2022 | 2.15 / 1.74 / 1.60 | — | — | — | Hanya BPS nasional (`var2658` seri pendek 2020–2025) |
| **2023** | **1.53** | **1.567** | — | — | **Irisan tunggal P4:** selisih **`-0.037`** pp (usia 5–17 vs 15–17) |
| 2024–2025 | 1.93 / 1.64 | — | — | — | Hanya BPS nasional (`baris_indonesia`) |

### 4.4 Penjelasan Setiap Kategori Rekonsiliasi

1. **`definisi` (Perbedaan Konsep Indikator):**
   Muncul pada **P5** (`var2658` vs `SDG_B871_SEX_AGE_RT`). Berbeda dengan indikator aktivitas ekonomi standar (`var2658` dan `SDG_A871`), Definisi B ILOSTAT memperhitungkan *hazardous unpaid household services* (pekerjaan rumah tangga ekstrem) dalam definisi pekerja anak (`K-011`). Meski pada `2009` nilai `SDG_A871` dan `SDG_B871` sama-sama `4.527%` karena pengukuran umur `15-17` dari survei CLS yang sama (`K-010`), secara konseptual keduanya tidak sebanding dengan seri BPS maupun dianggap dua bukti terpisah.
2. **`cakupan` (Perbedaan Kelompok Umur atau Wilayah):**
   Muncul pada **P4**, **P5**, dan **P6** (pekerja anak) serta pada level spasial seluruh pembanding global. BPS (`var2658`) mengukur anak usia **5–17 tahun**, WDI (`SL.TLF.0714.ZS`) mengukur usia **7–14 tahun**, sedangkan berkas amatan Indonesia pada ILOSTAT (`SDG_A871` dan `SDG_B871`) hanya memuat usia **15–17 tahun** (`K-011`). Oleh sebab itu, selisih kecil `-0.037` pp pada irisan tunggal `2023` (P4) bersifat koinsidensi statistik karena penyebut populasinya berbeda. Di sisi wilayah, pembanding ILOSTAT dan WDI hanya tersedia pada tingkat nasional (`wilayah_kode = 9999`), sehingga rekonsiliasi hanya dilakukan terhadap `baris_indonesia` BPS (`K-019`, `K-023`).
3. **`metode` (Perbedaan Instrumen Survei, Bobot, atau Harmonisasi Model):**
   Menjelaskan selisih pada **P1** dan **P2** (NEET `2015`–`2023`). Seluruh sumber mengukur kelompok umur yang sama (`15-24` tahun), namun angka BPS cenderung lebih tinggi (rata-rata `+0.905` pp; 7 dari 9 tahun positif) akibat perbedaan perlakuan definisi keaktifan pelatihan jangka pendek, penyesuaian bobot survei, serta model harmonisasi ILOSTAT. Puncak selisih terjadi pada **`2020` (`+2.480` pp)** bertepatan dengan guncangan pandemi COVID-19 yang juga terdeteksi sebagai tahun serentak di panel provinsi (`88.24%` provinsi naik, `K-007`). Kategori ini juga menjelaskan peralihan instrumen survei `SDG_A871` dari CLS (`2009`: `4.527%`) ke LFS/Sakernas (`2019`: `2.584%`, `2023`: `1.567%`, `K-010`), serta perbedaan pembulatan 3 desimal tahun `2000` pada **P3** (`+0.001` pp).
4. **`vintage` (Perbedaan Rilis atau Waktu Unduhan Data):**
   Pada paket data saat ini (snapshot `2026-10-17` untuk BPS dan `2026-10-20` untuk ILOSTAT/WDI), uji silang BPS CSV vs JSON menunjukkan selisih `0.000` (`K-009`, `K-017`), dan 23 dari 24 tahun irisan `SDG_0861_SEX_RT` vs `SL.UEM.NEET.ZS` (`2001`–`2023`) bernilai identik. Pemeriksaan apakah beda `0.001` pp di tahun `2000` dan potensi revisi angka historis antar-rilis berasal dari perbedaan *vintage* akan diuji tuntas melalui arsip 142 rilis WDI pada **Tahap 7 (Sprint 3)**.
5. **`belum terjelaskan` (Selisih Residu):**
   Tercatat **0 pasangan** berstatus `belum terjelaskan` pada Sprint 2 karena seluruh pasangan beririsan (P1–P4) dan pasangan tanpa irisan (P5–P6) telah memiliki penjelasan terverifikasi berdasarkan metadata DSD, judul tabel BPS, dan bukti observasi di `data/gold/` serta `log-keputusan.csv`.

### 4.5 Kesiapan Bahan Paparan Demo Sprint 2
Seluruh keluaran tahap 4–6 telah terverifikasi otomatis oleh `python pipeline.py` (`20/20` aturan validasi lolos di `reports/validasi.md`): panel provinsi `646` sel berketertelusuran penuh (`588/588` sel terisi cocok ke Silver) siap dianalisis bersama tabel nasional `76` baris dengan tetap memisahkan seri pekerja anak berdasarkan definisi dan cakupan umurnya.

---

## 5. Validasi dan Reproduksibilitas
- **Skema Validasi Otomatis:** Diuji melalui pustaka Pandera (`src/validasi/validasi_silver.py`) dengan 16 aturan ketat yang mencakup validasi tipe kolom, kelengkapan 11 atribut, batasan rasio persentase ($0 \le \text{nilai} \le 100$), regex periode tahun `^\d{4}$`, konsistensi satuan tunggal, dan kecocokan hash SHA-256 terhadap `MANIFEST.csv`. Hasil validasi: **16/16 aturan LOLOS** (`reports/validasi.md`).
- **Waktu Eksekusi Satu Perintah:** Perintah `python pipeline.py` menyelesaikan seluruh tahapan (ekstraksi 16 berkas mentah $\to$ transformasi Silver 1.325 baris $\to$ pembentukan tabel nasional Gold $\to$ validasi dasar Pandera) dalam waktu $\approx 0.6$ detik pada mesin pengembang lokal.

---

## 6. Pembagian Kerja Tim

| Anggota Tim | NIM | Komponen Utama | Tugas Sampingan | Kontribusi Utama Sprint 1 & Tanggung Jawab Laporan |
|---|:---:|---|---|---|
| **Alfayya Rafif Abiyyi Rosyid Ridlo** | 124450006 | Ekstraksi dan Lineage (Tahap 1) | Integrator Tim | Menulis Bagian 2 (*Data dan lineage*) & mengawal penggabungan 24 PR serta alur reproduksi pipeline (`reports/integrasi_sprint1.md`). |
| **Anggun Nita** | 124450009 | Validasi dan Dokumentasi (Tahap 8) | Reproduksi & Demo | Menulis Bagian 5 (*Validasi dan reproduksibilitas*), mengembangkan 16 aturan Pandera (`reports/validasi.md`), dan memimpin rekaman Demo Sprint 1. |
| **Ashila Islamisahfa Vanisha** | 124450028 | Profil dan Pembersihan Data (Tahap 2–3) | Analis Utama | Menulis Bagian 3 (*Masalah data dan penanganannya*), menganalisis 29 anomali, kelengkapan grid panel DOB Papua, dan materi presentasi demo. |
| **Kaleb Filbert Istel** | 124450053 | Integrasi, Penyimpanan, & Skala (Tahap 5–7) | Koordinator Tim & Data Keeper | Menulis Bagian 1 (*Ringkasan*), Bagian 4 (*Integrasi dan rekonsiliasi*), merancang skema SQL Silver (`silver.db`), dan tabel nasional Gold (`tabel_nasional.parquet`). |
