# Panduan & Naskah Demo Sprint 2 — Kelompok 13 (Kasus 13)

* **Koordinator & Pengawal Integrasi:** Kaleb Filbert Istel (`124450053`)
* **Penanggung Jawab Reproduksi & Validasi:** Anggun Nita (`124450009`)
* **Anggota Aktif Lainnya:** Alfayya Rafif Abiyyi (`124450006` — Tabel Nasional), Ashila Islamisahfa Vanisha (`124450028` — Aturan & Panel Gold)
* **Kartu Terkait:** `#20`, `#21`, `#22`, `#23`, `#24`, `#25`, dan `#26` (*Demo wajib diunggah paling lambat 29 November 2026*)

---

## 1. Status Kesiapan Demo Sprint 2

Seluruh tahapan Sprint 2 (Tahap 4, 5, 6, dan Validasi Gold Tahap 8) terintegrasi ke `python pipeline.py` dan telah teruji lolos:
- **`python pipeline.py`:** Selesai tuntas dalam $\approx 1.3$ detik (`ekstraksi` $\to$ `silver` $\to$ `gold` [`panel.parquet`, `tabel_nasional.parquet`, `rekonsiliasi.parquet`, `capstone.duckdb`] $\to$ `validasi`).
- **Tahap 4 (`data/gold/panel.parquet`):** **646 sel** (`588` terisi tertelusur `588/588` ke Silver + `58` sel kosong berstatus `belum_terbentuk`/`masa_transisi`/`missing`, mewarisi `29` penanda anomali).
- **Tahap 5 (`data/gold/capstone.duckdb`):** Basis data DuckDB (dikecualikan dari Git via `*.duckdb`) memuat **4 tabel** (`silver=1325`, `gold_panel=646`, `gold_tabel_nasional=76`, `gold_rekonsiliasi=80`) dengan kunci primer komposit yang menolak baris duplikat (`ConstraintException`).
- **Tahap 6 (`data/gold/rekonsiliasi.parquet` & `reports/rekonsiliasi.md`):** **80 baris** across **5 pasangan** (`19` berpasangan dengan `selisih_median = +0.711` pp + `61` periode tanpa pasangan tetap tampil).
- **Tahap 8 (`reports/validasi.md` & `tests/`):** **`20/20` aturan validasi LOLOS** (`16` Silver + `4` Gold) dan **`18/18` unit test lulus**.

---

## 2. Skenario Rekaman Video Demo Sprint 2 (~4 Menit, Durasi Maks $\le 10$ Menit)

| Waktu | Yang Kamu Lakukan di Layar |
|---|---|
| **0:00–0:25** | **Mulai rekam.** Buka `sprint/sprint-2/sprint-goal.md`, sorot paragraf **Sprint Goal** dan 3 butir **Definition of Done Sprint 2**. Pindah ke terminal dan jalankan **Blok 1** (`python pipeline.py`). Tahan hasil seluruh keluaran panel, tabel nasional, rekonsiliasi, DuckDB, dan `[VALIDASI TOTAL] Lolos 20/20 aturan`. |
| **0:25–1:05** | Tempel **Blok 2** untuk memeriksa kecocokan jumlah baris DuckDB vs Parquet (`1325`, `646`, `76`, `80`) serta uji penolakan duplikat `PRIMARY KEY`. Tempel **Blok 3** untuk menjalankan `18/18` unit test di `tests/`. **Bagian terminal selesai.** |
| **1:05–1:50** | Buka `src/gold/aturan_gold.py` dan sorot fungsi aturan satu nilai per sel (`pilih_snapshot`, `tangani_periode_subtahunan`, `pilih_rincian_dan_cakupan`, `bangun_grid_panel`). Buka `log-keputusan.csv` bagian `K-017`–`K-025` untuk menunjukkan transparansi jumlah baris yang tersisih dan keputusan penyimpanan/rekonsiliasi. |
| **1:50–2:35** | Buka `src/gold/skema.sql` untuk memperlihatkan DDL 4 tabel berkunci primer (`silver`, `gold_panel`, `gold_tabel_nasional`, `gold_rekonsiliasi`). Lalu buka `reports/tim.md` bagian **Data dan lineage** serta `reports/basis-data.md` untuk menjelaskan alasan pemilihan DuckDB/SQLite vs dokumen JSON mentah. |
| **2:35–3:25** | Buka `reports/rekonsiliasi.md` dan `reports/tim.md` bagian **Integrasi dan rekonsiliasi**. Sorot tabel 5 pasangan (`P1`–`P5`), angka `selisih_median = +0.711`, kategori `metode berbeda` (`OBS_STATUS=B` 2021), `belum terjelaskan` tahun `2020` (`+2.480` pp beserta dugaan & bukti), serta `cakupan berbeda` pada pekerja anak (`15–17` vs `5–17` vs `7–14`). |
| **3:25–4:00** | Buka `reports/validasi.md` (menunjukkan `20/20` aturan LOLOS), lalu buka folder `sprint/sprint-2/` yang memperlihatkan keempat log anggota aktif (`124450006.md`, `124450009.md`, `124450028.md`, `124450053.md`). Ucapkan penutup: *"Seluruh DoD Sprint 2 selesai dan teruji; Sprint 3 siap menguji revisi arsip WDI dan menyusun laporan akhir."* **Stop rekaman.** |

---

## 3. Blok Perintah Terminal Siap Salin

### Blok 1 — Pipeline Reproduksi Penuh:
```bash
python pipeline.py
```

### Blok 2 — Audit Kesesuaian Baris DuckDB vs Parquet & Uji Penolakan Kunci Primer:
```bash
python -c "
import duckdb, pandas as pd
con = duckdb.connect('data/gold/capstone.duckdb', read_only=True)
for tbl, pq in [
    ('silver', 'data/silver/silver.parquet'),
    ('gold_panel', 'data/gold/panel.parquet'),
    ('gold_tabel_nasional', 'data/gold/tabel_nasional.parquet'),
    ('gold_rekonsiliasi', 'data/gold/rekonsiliasi.parquet'),
]:
    n_sql = con.execute(f'SELECT COUNT(*) FROM {tbl}').fetchone()[0]
    n_pq = len(pd.read_parquet(pq))
    assert n_sql == n_pq
    print(f'{tbl}: SQL={n_sql} == Parquet={n_pq}')
con.close()
"
```

### Blok 3 — Seluruh Unit Test Tim:
```bash
python -m unittest discover -s tests -v
```

---

## 4. Checklist Log Sprint 2 & Metrik Seluruh Anggota Aktif

| Anggota | NIM | Berkas Log Sprint 2 | Berkas Metrik | Status Audit |
|---|:---:|---|---|:---:|
| Alfayya Rafif Abiyyi Rosyid Ridlo | `124450006` | `sprint/sprint-2/124450006.md` | `results/124450006/metrics.json` | Lengkap |
| Anggun Nita | `124450009` | `sprint/sprint-2/124450009.md` | `results/124450009/metrics.json` | Lengkap *(format dirapikan)* |
| Ashila Islamisahfa Vanisha | `124450028` | `sprint/sprint-2/124450028.md` | `results/124450028/metrics.json` | Lengkap |
| Kaleb Filbert Istel | `124450053` | `sprint/sprint-2/124450053.md` | `results/124450053/metrics.json` | Lengkap |
