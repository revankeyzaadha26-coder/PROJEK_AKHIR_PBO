import unittest
from buku import Buku, BukuFisik, EBook
from anggota import Anggota


class TestBuku(unittest.TestCase):
    def test_T01_buku_fisik_baru_berstatus_tersedia(self):
        b = BukuFisik("PBO", "Tim Dosen", "111")
        self.assertEqual(b.status, "Tersedia")
        self.assertTrue(b.tersedia())

    def test_T02_data_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            BukuFisik("", "Tim Dosen", "111")
        with self.assertRaises(ValueError):
            BukuFisik("PBO", "   ", "111")
        with self.assertRaises(ValueError):
            EBook("PBO", "Tim Dosen", "", "a.pdf")

    def test_T03_buku_fisik_tidak_bisa_dipinjam_dua_kali(self):
        b = BukuFisik("PBO", "Tim Dosen", "111")
        b.pinjam()
        self.assertEqual(b.status, "Dipinjam")
        with self.assertRaises(ValueError):
            b.pinjam()

    def test_T04_buku_abstract_tidak_bisa_dibuat(self):
        with self.assertRaises(TypeError):
            Buku("PBO", "Tim Dosen", "111")

    def test_T05_ebook_selalu_tersedia_dan_diakses_banyak_anggota(self):
        e = EBook("ADS", "Pariyadi", "222", "ads.pdf")
        a1, a2 = Anggota("A", "1"), Anggota("B", "2")
        self.assertTrue(e.tersedia())
        self.assertEqual(e.akses(a1), "ads.pdf")
        self.assertEqual(e.akses(a2), "ads.pdf")
        self.assertEqual(len(e.log_akses), 2)

    def test_T06_log_akses_tidak_bisa_diubah_dari_luar(self):
        e = EBook("ADS", "Pariyadi", "222", "ads.pdf")
        e.akses(Anggota("A", "1"))
        e.log_akses.clear()
        self.assertEqual(len(e.log_akses), 1)


if __name__ == "__main__":
    unittest.main()
 
