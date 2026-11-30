"""Pengujian keterlacakan angka Bagian 4 reports/tim.md terhadap data/gold/ dan log-keputusan.csv (Kartu #28)."""
from pathlib import Path
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TIM_MD = ROOT / "reports/tim.md"
PANEL_GOLD = ROOT / "data/gold/panel.parquet"
TABEL_NASIONAL = ROOT / "data/gold/tabel_nasional.parquet"
REKONSILIASI_GOLD = ROOT / "data/gold/rekonsiliasi.parquet"
LOG_KEPUTUSAN = ROOT / "log-keputusan.csv"


def _format_selisih(val: float) -> str:
    if val < 0:
        return f"−{abs(val):.3f}"
    return f"+{val:.3f}"


class TestLaporanRekonsiliasiTim(unittest.TestCase):
    def test_bagian_integrasi_dan_rekonsiliasi_tertelusur_ke_gold(self):
        isi = TIM_MD.read_text(encoding="utf-8")
        self.assertIn("## 4. Integrasi dan Rekonsiliasi", isi)
        self.assertNotIn("akan dikerjakan pada Sprint 2", isi)

        bagian_4 = isi.split("## 4. Integrasi dan Rekonsiliasi", 1)[1].split("## 5. Validasi", 1)[0]

        panel = pd.read_parquet(PANEL_GOLD)
        tn = pd.read_parquet(TABEL_NASIONAL)
        rekon = pd.read_parquet(REKONSILIASI_GOLD)
        lk = pd.read_csv(LOG_KEPUTUSAN)

        # Verifikasi angka panel Gold & log-keputusan
        total_sel = len(panel)
        sel_terisi = int((panel["status_data"] == "tersedia").sum())
        sel_kosong = total_sel - sel_terisi
        total_anom = int(panel["penanda_anomali"].isin(["outlier_asli", "patahan_diduga"]).sum())
        self.assertIn(f"{total_sel:,}".replace(",", ".") if total_sel >= 1000 else str(total_sel), bagian_4)
        self.assertIn(str(sel_terisi), bagian_4)
        self.assertIn(str(sel_kosong), bagian_4)
        self.assertIn(str(total_anom), bagian_4)
        for kode in ("K-017", "K-022", "K-023", "K-025"):
            self.assertIn(kode, lk["id"].tolist())
            self.assertIn(kode, bagian_4)

        # Verifikasi angka tabel nasional
        self.assertIn(str(len(tn)), bagian_4)
        asal_counts = tn["asal_angka"].value_counts().to_dict()
        self.assertIn(str(asal_counts["baris_indonesia"]), bagian_4)
        self.assertIn(str(asal_counts["pembanding"]), bagian_4)

        # Verifikasi ringkasan & 19 baris berpasangan rekonsiliasi.parquet
        berpasangan = rekon[rekon["selisih"].notna()].copy()
        tanpa_pasangan = rekon[rekon["selisih"].isna()]
        self.assertEqual(len(rekon), 80)
        self.assertEqual(len(berpasangan), 19)
        self.assertEqual(len(tanpa_pasangan), 61)
        self.assertIn(str(len(rekon)), bagian_4)
        self.assertIn(str(len(berpasangan)), bagian_4)
        self.assertIn(str(len(tanpa_pasangan)), bagian_4)

        median_selisih = berpasangan["selisih"].median()
        self.assertIn(f"+{median_selisih:.3f} pp", bagian_4)

        for _, baris in berpasangan.iterrows():
            sel_str = _format_selisih(float(baris["selisih"]))
            pola_baris = (
                f"| **{baris['pasangan_id']}** | {baris['periode']} | "
                f"{baris['nilai_utama']:.3f} | {baris['nilai_pembanding']:.3f} | "
                f"**{sel_str}** | `{baris['kategori_selisih']}` |"
            )
            self.assertIn(pola_baris, bagian_4)

        # Verifikasi kategori rekonsiliasi yang digunakan terjelaskan
        for kategori in ("metode berbeda", "belum terjelaskan", "cakupan berbeda", "tidak_beririsan"):
            self.assertIn(f"`{kategori}`", bagian_4)


if __name__ == "__main__":
    unittest.main()
