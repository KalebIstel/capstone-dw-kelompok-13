"""Pengujian keterlacakan angka draf Bagian 4 reports/tim.md terhadap data/gold/ dan log-keputusan.csv (Kartu #28)."""
from pathlib import Path
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TIM_MD = ROOT / "reports/tim.md"
PANEL_GOLD = ROOT / "data/gold/panel.parquet"
TABEL_NASIONAL = ROOT / "data/gold/tabel_nasional.parquet"
LOG_KEPUTUSAN = ROOT / "log-keputusan.csv"


class TestLaporanRekonsiliasiTim(unittest.TestCase):
    def test_bagian_integrasi_dan_rekonsiliasi_tertelusur_ke_gold(self):
        isi = TIM_MD.read_text(encoding="utf-8")
        self.assertIn("## 4. Integrasi dan Rekonsiliasi", isi)
        self.assertNotIn("akan dikerjakan pada Sprint 2", isi)

        bagian_4 = isi.split("## 4. Integrasi dan Rekonsiliasi", 1)[1].split("## 5. Validasi", 1)[0]

        panel = pd.read_parquet(PANEL_GOLD)
        tn = pd.read_parquet(TABEL_NASIONAL)
        lk = pd.read_csv(LOG_KEPUTUSAN)

        # Verifikasi angka panel Gold & log-keputusan
        total_sel = len(panel)
        sel_terisi = int((panel["status_data"] == "tersedia").sum())
        sel_kosong = total_sel - sel_terisi
        total_anom = int(panel["penanda_anomali"].isin(["outlier_asli", "patahan_diduga"]).sum())
        self.assertIn(f"{total_sel:,}".replace(",", "."), bagian_4) if total_sel >= 1000 else self.assertIn(str(total_sel), bagian_4)
        self.assertIn(str(sel_terisi), bagian_4)
        self.assertIn(str(sel_kosong), bagian_4)
        self.assertIn(str(total_anom), bagian_4)
        self.assertIn("K-023", lk["id"].tolist())
        self.assertIn("K-023", bagian_4)

        # Verifikasi angka tabel nasional
        self.assertIn(str(len(tn)), bagian_4)
        asal_counts = tn["asal_angka"].value_counts().to_dict()
        self.assertIn(str(asal_counts["baris_indonesia"]), bagian_4)
        self.assertIn(str(asal_counts["pembanding"]), bagian_4)

        # Verifikasi selisih NEET 2015-2023 (P1/P2)
        wide = tn.pivot(index="periode", columns="seri_kode", values="nilai")
        neet = wide[["var1186", "SDG_0861_SEX_RT", "SL.UEM.NEET.ZS"]].dropna()
        diff_bps_ilo = neet["var1186"] - neet["SDG_0861_SEX_RT"]
        self.assertEqual(len(neet), 9)
        self.assertIn(f"+{diff_bps_ilo.mean():.3f}", bagian_4)
        self.assertIn(f"+{diff_bps_ilo.median():.3f}", bagian_4)
        self.assertIn(f"{diff_bps_ilo.min():.3f}", bagian_4)
        self.assertIn(f"+{diff_bps_ilo.max():.3f}", bagian_4)

        for periode, baris in neet.iterrows():
            selisih = baris["var1186"] - baris["SDG_0861_SEX_RT"]
            tanda = "+" if selisih > 0 else ""
            self.assertIn(f"| {periode} | {baris['var1186']:.2f} | {baris['SDG_0861_SEX_RT']:.3f} | {baris['SL.UEM.NEET.ZS']:.3f} | {tanda}{selisih:.3f} |", bagian_4)

        # Verifikasi selisih ILO vs WDI tahun 2000 (P3) & pekerja anak 2023 (P4)
        ilo_wdi = wide[["SDG_0861_SEX_RT", "SL.UEM.NEET.ZS"]].dropna()
        diff_2000 = ilo_wdi.loc["2000", "SDG_0861_SEX_RT"] - ilo_wdi.loc["2000", "SL.UEM.NEET.ZS"]
        self.assertIn(f"+{diff_2000:.3f}", bagian_4)

        pa_2023_diff = wide.loc["2023", "var2658"] - wide.loc["2023", "SDG_A871_SEX_AGE_RT"]
        self.assertIn(f"{pa_2023_diff:.3f}", bagian_4)

        # Verifikasi kelima kategori rekonsiliasi dijelaskan
        for kategori in ("definisi", "cakupan", "metode", "vintage", "belum terjelaskan"):
            self.assertIn(f"`{kategori}`", bagian_4)


if __name__ == "__main__":
    unittest.main()
