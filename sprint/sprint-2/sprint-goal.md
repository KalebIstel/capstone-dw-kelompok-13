# Sprint 2 (23–29 November 2026)

## Sprint Goal

Setiap sel panel Gold Kasus 13 punya satu nilai yang tertelusur ke Silver (atau kategori sel kosong),
Silver dan Gold tersimpan di DuckDB dengan kunci yang menolak sel ganda, dan setiap selisih antara seri
utama dan pembanding nasional punya kategori dan penjelasan, sehingga Sprint 3 tinggal menguji revisi
pembanding dan menulis laporan.

## Definition of Done yang Dipakai

### Tiga Butir Definition of Done Utama Sprint 2
- [x] **Reshape ke panel Gold provinsi × periode × indikator (Tahap 4):** `data/gold/panel.parquet` terbentuk otomatis oleh `pipeline.py` lewat `src/gold/aturan_gold.py` (`646` sel: `588` terisi tertelusur 100% ke Silver + `58` sel kosong berstatus eksplisit `belum_terbentuk`/`masa_transisi`/`missing`, mewarisi `29` penanda anomali Sprint 1; keputusan `K-017`–`K-021`, PR #30 & #31).
- [x] **Silver dan Gold tersimpan di SQL beserta alasan pilihannya (Tahap 5):** DDL berkunci primer komposit di `src/gold/skema.sql` dan pemuat DuckDB di `src/gold/muat_sql.py` membentuk `data/gold/capstone.duckdb` otomatis dari `pipeline.py` (dikecualikan via `*.duckdb` di `.gitignore`) dengan jumlah baris 100% sama (`silver=1325`, `gold_panel=646`, `gold_tabel_nasional=76`, `gold_rekonsiliasi=80`); alasan pilihan DuckDB/SQLite vs PostgreSQL dan perbandingan dengan dokumen JSON mentah tertulis di `reports/tim.md` (*Data dan lineage*) serta `reports/basis-data.md` (Kartu #23, keputusan `K-024`).
- [x] **Tabel rekonsiliasi seri utama vs pembanding nasional, selisih dijelaskan (Tahap 6):** Tabel nasional Gold `data/gold/tabel_nasional.parquet` (`76` baris, 7 seri, `asal_angka` lengkap; PR #32, `K-022`–`K-023`) dan tabel rekonsiliasi `data/gold/rekonsiliasi.parquet` (`80` baris across `5` pasangan: `19` berpasangan dengan `selisih_median = +0.711` pp, `61` tanpa pasangan tetap tampil) terbentuk dari `pipeline.py` lewat `src/gold/rekonsiliasi.py` beserta kategori penjelasan dan laporan di `reports/rekonsiliasi.md` serta `reports/tim.md` (*Integrasi dan rekonsiliasi*, Kartu #24, `K-025`).

### Penjaminan Kualitas, Log Sprint, & Demo Sprint 2 (Kartu #25 & #26)
- [x] **Aturan validasi Gold & rekonsiliasi lolos otomatis:** `src/validasi/validasi_gold.py` lolos `20/20` aturan total (`16` Silver + `4` Gold) pada `reports/validasi.md` (PR #33), dan `18/18` unit test di `tests/` lulus.
- [x] **Log Sprint 2 semua anggota aktif terisi:** Tersedia lengkap pada `sprint/sprint-2/` untuk ke-4 anggota aktif (`124450006.md`, `124450009.md`, `124450028.md`, `124450053.md`).
- [x] **Metrik individu seluruh anggota aktif terbarui:** Berkas `results/<nim>/metrics.json` untuk `124450006`, `124450009`, `124450028`, dan `124450053` lengkap serta menyertakan metrik Sprint 1 dan Sprint 2.
- [x] **Kesiapan Demo Sprint 2 (paling lambat 29 Nov 2026):** Skenario Demo Sprint 2 dan blok perintah uji reproduksi tersusun di [reports/reproduksi_demo_sprint2.md](reports/reproduksi_demo_sprint2.md).
