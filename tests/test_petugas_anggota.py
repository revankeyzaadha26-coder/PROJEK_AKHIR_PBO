import unittest
from buku import BukuFisik, EBook
from anggota import Anggota
from katalog import Katalog
from daftar_anggota import DaftarAnggota
from petugas import Petugas
from repositori import RepositoriPeminjamanMemori
from layanan_peminjaman import LayananPeminjaman
from tests.helpers import diam


class TestPetugasAnggota(unittest.TestCase):
    def setUp(self):
        self.layanan = LayananPeminjaman(RepositoriPeminjamanMemori())
        self.katalog = Katalog()
        self.daftar = DaftarAnggota()
        self.petugas = Petugas("Budi", "P001")
        self.buku = BukuFisik("PBO", "Tim Dosen", "111")
        self.a = Anggota("Afza", "F1")
        self.katalog.tambah(self.buku)
        self.daftar.tambah(self.a)

    def test_T18_hapus_buku_yang_sedang_dipinjam_ditolak(self):
        diam(self.a.pinjam_buku, self.buku, self.layanan)
        with self.assertRaises(ValueError):
            diam(self.petugas.hapus_buku, self.katalog, self.layanan, "111")
        self.assertIsNotNone(self.katalog.cari("111"))

    def test_T19_hapus_anggota_dengan_pinjaman_aktif_ditolak(self):
        diam(self.a.pinjam_buku, self.buku, self.layanan)
        with self.assertRaises(ValueError):
            diam(self.petugas.hapus_anggota, self.daftar, self.layanan, "F1")
        self.assertIsNotNone(self.daftar.cari("F1"))

    def test_T20_akses_ebook_pada_buku_fisik_ditolak(self):
        with self.assertRaises(ValueError):
            diam(self.a.akses_ebook, self.buku)


if __name__ == "__main__":
    unittest.main()
