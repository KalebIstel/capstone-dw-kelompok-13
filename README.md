# Pemuda NEET dan Pekerja Anak di Indonesia (Kasus 13 — Klaster C: Gender dan Ketenagakerjaan)

Repositori proyek akhir **Capstone Data Wrangling** Program Studi Sains Data, Institut Teknologi Sumatera (ITERA). Proyek ini membangun *pipeline* rekayasa data yang dapat direproduksi sepenuhnya dari berkas mentah hingga tabel analitis siap pakai dan basis data relasional untuk mengevaluasi indikator **SDG 8.6.1 (Pemuda NEET)** dan **SDG 8.7.1 (Pekerja Anak)** di Indonesia lintas 38 provinsi dan perbandingan global.

---

## Pertanyaan yang Dijawab

1. **Kelengkapan & Dinamika Wilayah Pemekaran (DOB):** Bagaimana kelengkapan panel data tingkat provinsi pada 38 provinsi (susunan 2025) setelah terbentuknya 4 Daerah Otonomi Baru (DOB) di Papua pada 2022–2025?
2. **Anomali Statistik vs Guncangan Struktural:** Sejauh mana nilai ekstrem tingkat provinsi mencerminkan disparitas ketenagakerjaan daerah yang riil dibandingkan patahan struktural serentak (seperti guncangan pandemi COVID-19 tahun 2020)?
3. **Konsistensi Multi-Format & Rekonsiliasi Global:** Seberapa konsisten angka resmi BPS antar-kanal distribusi (CSV statis vs WebAPI JSON), dan mengapa terdapat selisih antara angka nasional BPS dengan seri pembanding global dari ILOSTAT dan World Bank (WDI)?

---

## Sumber Data

Seluruh 16 berkas mentah pada lapis Bronze (`data/raw/`) diunduh dari snapshot 17–20 Oktober 2026 dan diverifikasi integritasnya 100% menggunakan checksum SHA-256 terhadap `data/raw/MANIFEST.csv`:

| Sumber | Seri / Kode Indikator | Cakupan & Periode | Jumlah Observasi Silver |
|---|---|---|---:|
| **BPS** (Utama) | `var1186` — Persentase Pemuda NEET (usia 15–24 tahun) | Nasional & 38 Provinsi (2015–2025, CSV & WebAPI JSON) | 772 baris |
| **BPS** (Utama) | `var2658` — Persentase Pekerja Anak (usia 5–17 tahun) | Nasional & 38 Provinsi (2020–2025, CSV & WebAPI JSON) | 438 baris |
| **ILOSTAT** (Pembanding) | `SDG_0861_SEX_RT` — Youth NEET rate (usia 15–24 tahun) | Nasional, total & jenis kelamin (2006–2023) | 69 baris |
| **ILOSTAT** (Pembanding) | `SDG_A871_SEX_AGE_RT` & `SDG_B871_SEX_AGE_RT` — Child labour (Definisi A & B) | Nasional, usia 15–17 tahun (2009, 2019, 2023) | 15 baris |
| **World Bank / WDI** (Pembanding) | `SL.UEM.NEET.ZS` (NEET 15–24) & `SL.TLF.0714.ZS` (Pekerja Anak 7–14) | Nasional (1996–2023, non-null) | 31 baris |

---

## Alur Pemrosesan (Bronze → Silver → Gold → SQL → Rekonsiliasi)

```text
[Lapis Bronze: data/raw/ (16 berkas terverifikasi SHA-256)]
       │
       ▼  1. Ekstraksi & Lineage (src/ekstraksi/)
          Pembacaan CSV, WebAPI JSON BPS, WDI JSON, dan SDMX-CSV ILOSTAT + penyematan _berkas_raw & _sha256_raw
       │
       ▼  2. Pembersihan & Penyeragaman (src/silver/)
          Standarisasi 38 provinsi (2025), penyeragaman satuan ('persen'), encoding demografi,
          penyaringan 101 baris null WDI, serta pelabelan 29 anomali (IQR & Z-score)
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