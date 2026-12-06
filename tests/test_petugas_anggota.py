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


class TestLogin(unittest.TestCase):
    def test_T21_login_petugas_benar(self):
        self.assertTrue(Petugas("Budi", "P001").cek_login("P001", "pbos3"))

    def test_T22_login_petugas_password_salah_ditolak(self):
        p = Petugas("Budi", "P001")
        self.assertFalse(p.cek_login("P001", "salah"))
        self.assertFalse(p.cek_login("P999", "pbos3"))

    def test_T23_login_anggota_benar_dan_salah(self):
        a = Anggota("Afza", "F1")
        self.assertTrue(a.cek_login("F1", "pbos3"))
        self.assertFalse(a.cek_login("F1", ""))
        self.assertFalse(a.cek_login("F2", "pbos3"))

    def test_T25_login_tidak_membedakan_huruf_besar_kecil(self):
        p = Petugas("Budi", "P001")
        self.assertTrue(p.cek_login("p001", "PBOS3"))
        self.assertTrue(p.cek_login("P001", "PbOs3"))
        daftar = DaftarAnggota()
        daftar.tambah(Anggota("Afza", "F1E125002"))
        self.assertEqual(daftar.cari_login("f1e125002", "Pbos3").nama, "Afza")
        self.assertIsNone(daftar.cari_login("f1e125002", "pbos"))

    def test_T24_password_private_tidak_bisa_dibaca(self):
        a = Anggota("Afza", "F1")
        self.assertFalse(hasattr(a, "kata_sandi"))
        self.assertFalse(hasattr(a, "__kata_sandi"))


class TestGantiPassword(unittest.TestCase):
    def test_T26_ganti_password_petugas_berhasil(self):
        p = Petugas("Budi", "P001")
        p.ganti_kata_sandi("pbos3", "rahasia9")
        self.assertFalse(p.cek_login("P001", "pbos3"))
        self.assertTrue(p.cek_login("P001", "RAHASIA9"))

    def test_T27_ganti_password_anggota_berhasil(self):
        a = Anggota("Afza", "F1")
        a.ganti_kata_sandi("PBOS3", "baru123")
        self.assertFalse(a.cek_login("F1", "pbos3"))
        self.assertTrue(a.cek_login("F1", "baru123"))

    def test_T28_password_lama_salah_ditolak(self):
        a = Anggota("Afza", "F1")
        with self.assertRaises(ValueError):
            a.ganti_kata_sandi("salah", "baru123")
        self.assertTrue(a.cek_login("F1", "pbos3"))  # tidak berubah

    def test_T29_password_baru_tidak_valid_ditolak(self):
        p = Petugas("Budi", "P001")
        for baru in ("", "   ", "abc", "PBOS3"):  # kosong, spasi, <4 karakter, sama dengan lama
            with self.assertRaises(ValueError):
                p.ganti_kata_sandi("pbos3", baru)
        self.assertTrue(p.cek_login("P001", "pbos3"))


if __name__ == "__main__":
    unittest.main()
