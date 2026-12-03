import unittest
from buku import BukuFisik, EBook
from anggota import Anggota
from repositori import RepositoriPeminjamanMemori
from layanan_peminjaman import LayananPeminjaman


class TestLayananPeminjaman(unittest.TestCase):
    def setUp(self):
        self.layanan = LayananPeminjaman(RepositoriPeminjamanMemori())
        self.buku = BukuFisik("PBO", "Tim Dosen", "111")
        self.ebook = EBook("ADS", "Pariyadi", "222", "ads.pdf")
        self.a = Anggota("Afza", "F1")
        self.b = Anggota("Lintang", "F2")

    def test_T07_peminjaman_sukses_mengubah_status_dan_tercatat(self):
        t = self.layanan.pinjam(self.a, self.buku)
        self.assertEqual(self.buku.status, "Dipinjam")
        self.assertTrue(t.aktif)
        self.assertTrue(self.layanan.sedang_dipinjam("111"))

    def test_T08_meminjam_buku_yang_sedang_dipinjam_ditolak(self):
        self.layanan.pinjam(self.a, self.buku)
        with self.assertRaises(ValueError):
            self.layanan.pinjam(self.b, self.buku)

    def test_T09_ebook_tidak_bisa_dipinjam(self):
        with self.assertRaises(ValueError):
            self.layanan.pinjam(self.a, self.ebook)

    def test_T10_pengembalian_sukses_mengisi_tanggal_kembali(self):
        self.layanan.pinjam(self.a, self.buku)
        t = self.layanan.kembalikan(self.a, self.buku)
        self.assertEqual(self.buku.status, "Tersedia")
        self.assertIsNotNone(t.tanggal_kembali)
        self.assertFalse(self.layanan.sedang_dipinjam("111"))

    def test_T11_mengembalikan_buku_yang_tidak_dipinjam_ditolak(self):
        with self.assertRaises(ValueError):
            self.layanan.kembalikan(self.a, self.buku)

    def test_T12_pengembalian_oleh_anggota_lain_ditolak(self):
        self.layanan.pinjam(self.a, self.buku)
        with self.assertRaises(ValueError):
            self.layanan.kembalikan(self.b, self.buku)
        self.assertEqual(self.buku.status, "Dipinjam")


if __name__ == "__main__":
    unittest.main()
