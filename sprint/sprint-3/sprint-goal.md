# Sprint 3 (30 November – 6 Desember 2026)

## Sprint Goal

Memfinalisasi keseluruhan dokumentasi proyek Capstone Kasus 13 (Pemuda NEET SDG 8.6.1 & Pekerja Anak SDG 8.7.1) agar repositori rapi sebagai portofolio tim, seluruh 6 bagian [reports/tim.md](../../reports/tim.md) sinkron dengan artefak `data/silver/`, `data/gold/`, dan `log-keputusan.csv`, setiap anggota aktif memiliki [reports/individu/\<nim\>.md](../../reports/individu/TEMPLATE.md) beserta baris `AI_LOG.md` yang lengkap, dan seluruh pipeline lolos uji reproduksi dari nol sebelum `6 Des 23.59 WIB`.

## Definition of Done Utama Sprint 3

- [x] **Repositori portofolio & `README.md` rapi (PR #43–#44 + penyelarasan perintah reproduksi):** Berkas eksplorasi/SQLite sementara dibersihkan dengan `.gitignore`, dan blok *Panduan Reproduksi* di `README.md` sama persis dengan `reports/tim.md` Bagian 5.
- [x] **Keenam bagian `reports/tim.md` lengkap dan terverifikasi (`Kartu #38`):** Bagian 1–6 mencakup validasi `20/20` aturan, durasi `python pipeline.py` terukur dari nol, perintah reproduksi, pembagian kerja Sprint 1–3, serta pencatatan jujur keterbatasan Tahap 7 (`src/skala/` arsip WDI 142 rilis & *benchmark* `pandas` vs `DuckDB` belum dikerjakan).
- [x] **Setiap anggota aktif memiliki `reports/individu/<nim>.md`:** Lengkap untuk `124450006`, `124450009`, `124450028`, dan `124450053` sesuai format `TEMPLATE.md` ($\le 1.200$ kata di luar tabel & kode).
- [x] **Semua anggota aktif tercatat jujur di `AI_LOG.md`:** Baris `124450006`, `124450009`, `124450028`, dan `124450053` terisi lengkap termasuk kolom *Apa yang diubah dari keluarannya*.
- [x] **Verifikasi bersih menyeluruh:** `python pipeline.py`, `python -m src.common.skema data/silver/silver.parquet`, dan `.venv\Scripts\python.exe -m unittest discover -s tests -v` (`20/20` test) lulus di `main`.
