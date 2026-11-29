# Laporan Integrasi Komponen ke Cabang Utama (Sprint 2)

* **Penanggung Jawab:** Alfayya Rafif Abiyyi Rosyid Ridlo (NIM: `124450006`)
* **Peran:** Integrator Tim & Penanggung Jawab Ekstraksi/Lineage serta Tabel Nasional Gold
* **Kelompok:** 13 (Klaster C: Gender dan Ketenagakerjaan)
* **Kasus:** 13 — Pemuda NEET dan Pekerja Anak (SDG 8.6.1 & SDG 8.7.1)
* **Status Tugas Papan Tim:** Kartu #27 (*Merge ke main: python pipeline.py jalan sampai Gold, SQL, dan rekonsiliasi*)
* **Tanggal Pelaporan:** 29 November 2026

---

## 1. Ringkasan Eksekutif Integrasi Sprint 2

Sebagai Integrator Tim pada Sprint 2, tugas utama Kartu #27 adalah meninjau (*code review*) dan mengawal penggabungan (*merge*) seluruh cabang kerja anggota aktif melalui Pull Request ke cabang utama (`main`), lalu memverifikasi bahwa perintah tunggal reproduksi tim:

```bash
python pipeline.py
```

berjalan otomatis dari data mentah (`data/raw/`) hingga menghasilkan seluruh keluaran Sprint 2 secara tuntas dan lolos validasi:
1. **Lapis Silver (`data/silver/silver.parquet`):** `1.325` baris observasi lolos skema minimal dan `16/16` aturan Pandera.
2. **Lapis Gold Panel (`data/gold/panel.parquet`):** `646` sel (`588` sel terisi tertelusur `588/588` ke Silver + `58` sel kosong struktural, mewarisi `29` penanda anomali Sprint 1).
3. **Lapis Gold Tabel Nasional & Rekonsiliasi (`data/gold/tabel_nasional.parquet`, `data/gold/rekonsiliasi.parquet`):** `76` baris nasional (`30` periode $\times$ `7` seri) dan `80` baris rekonsiliasi across `5` pasangan (`19` berpasangan dengan `selisih_median = +0.711` pp, `61` tanpa pasangan tetap tampil).
4. **Basis Data SQL DuckDB (`data/gold/capstone.duckdb`):** `4` tabel berkunci primer (`silver=1325`, `gold_panel=646`, `gold_tabel_nasional=76`, `gold_rekonsiliasi=80`) termuat otomatis dari `pipeline.py` dengan kecocokan baris 100% terhadap Parquet.
5. **Validasi Otomatis & Pengujian Unit (`src/validasi/`, `tests/`):** `20/20` aturan validasi (`16` Silver + `4` Gold) lolos dan `18/18` unit test lulus (`OK`).

---

## 2. Matriks Konsolidasi & Review Pull Request Sprint 2 (PR #30 – #36)

Seluruh kontribusi Sprint 2 dari keempat anggota aktif (Ashila, Alfayya, Anggun, Kaleb) telah ditinjau dan terintegrasi pada cabang `main` (`680ab36`):

| No. PR | Pembuat / Cabang Asal | Komponen / Tahap | Deskripsi Capaian Integrasi | Status |
|:---:|:---|:---|:---|:---:|
| **#30** | Ashila (`124450028/kerja`) | Gold — Panel Provinsi (Tahap 4) | Implementasi aturan deterministik satu nilai per sel Gold dan pembentukan `data/gold/panel.parquet` (`646` sel) di `src/gold/aturan_gold.py`. | *Merged* |
| **#31** | Ashila (`124450028/kerja`) | Gold — Pengawalan & Lineage (Tahap 4) | Pengawalan satuan tunggal per indikator, verifikasi ketertelusuran `588/588` sel ke Silver, dan pembaruan `results/124450028/metrics.json`. | *Merged* |
| **#32** | Alfayya (`124450006/kerja`) | Gold — Tabel Nasional (Tahap 6) | Perubahan `src/gold/tabel_nasional.py` menjadi tabel Gold rapi `1` baris per `(periode, seri_kode)` (`76` baris, `asal_angka`, lineage) + `tests/test_tabel_nasional.py`. | *Merged* |
| **#33** | Anggun (`124450009/validasi-gold`) | Validasi Gold (Tahap 8) | Penambahan `src/validasi/validasi_gold.py` (`4` aturan Gold & rekonsiliasi), integrasi ke `src/validasi/__init__.py`, serta pembaruan `reports/validasi.md` (`20/20` aturan). | *Merged* |
| **#34** | Kaleb (`124450053/kerja`) | Penyimpanan SQL DuckDB (Tahap 5) | DDL berkunci primer di `src/gold/skema.sql`, loader `src/gold/muat_sql.py` (otomatis di `pipeline.py` dengan fallback `.venv`), `reports/basis-data.md`, serta `tests/test_sql_gold.py`. | *Merged* |
| **#35** | Kaleb (`124450053/kerja`) | Integrasi & Rekonsiliasi (Tahap 6) | Modul `src/gold/rekonsiliasi.py` (`5` pasangan, `80` baris, kategori selisih berbasis metadata raw), `reports/rekonsiliasi.md`, pembaruan `reports/tim.md`, dan `tests/test_rekonsiliasi.py`. | *Merged* |
| **#36** | Kaleb (`124450053/kerja`) | Dokumentasi & Demo Sprint 2 | Pembaruan `sprint/sprint-2/sprint-goal.md`, audit log & metrik seluruh anggota aktif, serta panduan Demo Sprint 2 di `reports/reproduksi_demo_sprint2.md`. | *Merged* |

### Audit Cabang Remote yang Belum Ter-Merge
Pemeriksaan `git branch -r --no-merged origin/main` hanya menampilkan satu cabang lama:
- **`origin/124450009/kerja` (`e7dbe7b`, 2026-11-19):** Merupakan cabang draf Sprint 1 awal (`src/silver/bangun.py`) yang telah digantikan oleh PR `#15`, `#18`, `#22`, `#23`, dan `#33` (`124450009/validasi-gold`). Cabang ini **tidak perlu di-merge** ke `main`.

*(Catatan integrasi dokumentasi: Pada [reports/basis-data.md](basis-data.md#L19) yang ditulis saat PR `#34` sebelum PR `#35` masuk, baris `gold_rekonsiliasi` masih mencatat `0 (siap-isi saat keluaran Tahap 6 hadir)`; pada hasil integrasi aktual setelah PR `#35`, tabel `gold_rekonsiliasi` pada `capstone.duckdb` telah terisi penuh sebanyak **80 baris**.)*

---

## 3. Audit Integritas Berkas Terlindungi

Sesuai aturan baku capstone data wrangling, berkas patokan starter dosen tidak boleh dimodifikasi oleh tim mahasiswa.

Hasil audit Git terhadap berkas patokan sejak commit inisial (`d7f6877`):
```bash
git diff d7f6877 HEAD -- src/common/ unduh_data.py
```
**Hasil:** Output kosong (**0 byte diff**).

| Berkas Patokan | Jalur Berkas | Status Audit | Keterangan |
|---|---|:---:|---|
| Pemeriksa Manifest | `src/common/manifest.py` | **ASLI (0 diff)** | Verifikasi SHA-256 `data/raw/MANIFEST.csv` tetap orisinal. |
| Penguji Skema Minimal | `src/common/skema.py` | **ASLI (0 diff)** | 11 kolom wajib dan kunci komposit lantai Silver tetap orisinal. |
| Pencatat Metrik | `src/common/hasil.py` | **ASLI (0 diff)** | Format `metrics.json` dan perhitungan `data_hash` tetap orisinal. |
| Skrip Pengunduh Data | `unduh_data.py` | **ASLI (0 diff)** | Skrip pengunduh data mentah tidak diubah. |

---

## 4. Bukti Eksekusi `python pipeline.py` & Skema Minimal Silver

### A. Log Eksekusi Pipeline Penuh
```text
$ python pipeline.py
data/raw: 16 berkas cocok dengan MANIFEST.csv
ekstraksi  selesai dalam 0.2 s
Silver tersimpan di data\silver\silver.parquet (1,325 baris)
silver     selesai dalam 0.1 s
Panel Gold tersimpan di data/gold/panel.parquet (646 sel) | Silver tidak terpilih -> snapshot: 605, sub-tahunan: 0, nasional/rincian non-panel: 132 | tertelusur Silver: 588/588 | penanda anomali: 23 outlier_asli, 6 patahan_diduga
Tabel nasional Gold tersimpan di data/gold/tabel_nasional.parquet (76 baris, 30 periode x 7 seri | asal_angka: 17 baris_indonesia, 59 pembanding | tertelusur Silver: 76/76) & CSV wide: reports/tabel_nasional_periode_seri.csv (30 periode x 13 kolom)
Tabel rekonsiliasi Gold tersimpan di data/gold/rekonsiliasi.parquet (80 baris, 5 pasangan | berpasangan: 19, tanpa pasangan: 61 | selisih_median: +0.711)
Basis data SQL (DuckDB) tersimpan di data\gold\capstone.duckdb (silver=1325, gold_panel=646, gold_tabel_nasional=76, gold_rekonsiliasi=80)
gold       selesai dalam 0.4 s
[VALIDASI SILVER] Lolos 16/16 aturan untuk 1325 baris.
  [LOLOS] Aturan Gold 1: Kunci panel unik -> 0 duplikat pada ['seri_kode', 'wilayah_kode', 'periode', 'rincian']
  [LOLOS] Aturan Gold 2: Satuan satu per indikator -> Setiap indikator memiliki tepat 1 satuan
  [LOLOS] Aturan Gold 3: Setiap sel Gold punya pasangan di Silver -> 588/588 sel terisi cocok dengan Silver
  [LOLOS] Aturan Gold 4: Setiap baris rekonsiliasi punya kategori -> 76/76 baris memiliki kategori lengkap (topik, peran_seri, asal_angka)
[VALIDASI GOLD] Lolos 4/4 aturan (panel: 646 sel, rekonsiliasi: 76 baris).
[VALIDASI TOTAL] Lolos 20/20 aturan (Silver + Gold).
validasi   selesai dalam 0.1 s
Periksa skema minimal: python -m src.common.skema data/silver/silver.parquet
```

### B. Pemeriksaan Skema Minimal Silver
```text
$ .venv\Scripts\python.exe -m src.common.skema data/silver/silver.parquet
LOLOS  1,325 baris, 7 seri, 39 wilayah, 8 berkas sumber
```

*(Catatan lingkungan eksekusi: `pipeline.py` menyuntikkan `.venv/Lib/site-packages` secara otomatis sehingga dapat dipanggil langsung dengan `python pipeline.py`, sedangkan pemanggilan skrip mandiri seperti `src.common.skema` atau `unittest` harus memakai interpreter `.venv\Scripts\python.exe` agar pustaka `pyarrow` dan `duckdb` berasal dari lingkungan virtual yang sama dengan `pandas`.)*

---

## 5. Bukti Audit Basis Data SQL DuckDB & Unit Test Tim

### A. Kesesuaian Jumlah Baris DuckDB (`data/gold/capstone.duckdb`) vs Parquet
| Tabel SQL DuckDB | Berkas Parquet Sumber | Baris SQL | Baris Parquet | Status |
|---|---|---:|---:|:---:|
| `silver` | `data/silver/silver.parquet` | 1.325 | 1.325 | Cocok 100% |
| `gold_panel` | `data/gold/panel.parquet` | 646 | 646 | Cocok 100% |
| `gold_tabel_nasional` | `data/gold/tabel_nasional.parquet` | 76 | 76 | Cocok 100% |
| `gold_rekonsiliasi` | `data/gold/rekonsiliasi.parquet` | 80 | 80 | Cocok 100% |

### B. Hasil Pengujian Otomatis (`tests/`)
Seluruh rangkaian unit test pada direktori `tests/` dieksekusi menggunakan `.venv\Scripts\python.exe -m unittest discover -s tests -v`:
- `tests/test_aturan_gold.py`: **7/7** lulus (`ok`)
- `tests/test_rekonsiliasi.py`: **3/3** lulus (`ok`)
- `tests/test_sql_gold.py`: **4/4** lulus (`ok`, termasuk uji penolakan duplikat `PRIMARY KEY` `duckdb.ConstraintException` dan `CHECK` constraint)
- `tests/test_tabel_nasional.py`: **4/4** lulus (`ok`)
- **Total:** **`Ran 18 tests in 1.256s` — `OK`**

---

## 6. Kesimpulan Kesiapan Sprint 2 (Kriteria Selesai Kartu #27)

- [x] **Pekerjaan Sprint 2 semua anggota ter-merge ke `main` lewat pull request yang di-review:** PR `#30`–`#36` seluruh anggota aktif tergabung bersih; cabang lawas `origin/124450009/kerja` teraudit sebagai sisa Sprint 1 yang telah digantikan.
- [x] **`python pipeline.py` di `main` lolos sampai validasi:** Seluruh tahapan (`ekstraksi` $\to$ `silver` $\to$ `gold` [`panel.parquet`, `tabel_nasional.parquet`, `rekonsiliasi.parquet`, `capstone.duckdb`] $\to$ `validasi` `20/20` aturan) berjalan tuntas dalam $\approx 0.8$ detik tanpa error dan tanpa mengubah berkas patokan dosen (`0 diff`), serta `18/18` unit test lulus.
