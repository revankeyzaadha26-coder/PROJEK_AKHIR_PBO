import tempfile
import unittest
from pathlib import Path
from datetime import date
from anggota import Anggota
from buku import EBook
from daftar_anggota import DaftarAnggota
from katalog import Katalog
from penyimpanan_json import PenyimpananPerpustakaanJSON

class TestPenyimpananAnggotaDanAkses(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = PenyimpananPerpustakaanJSON(self.tmp.name)
        self.daftar = DaftarAnggota()
        self.katalog = Katalog()
        self.anggota = Anggota("Anggota Baru", "A003", "sandi123")
        self.daftar.tambah(self.anggota)
        self.ebook = EBook("E-Book Uji", "Penulis", "E003", "uji.pdf")
        self.katalog.tambah(self.ebook)

    def tearDown(self):
        self.tmp.cleanup()

    def test_anggota_baru_dan_password_bertahan_setelah_restart(self):
        self.store.simpan_anggota(self.daftar)
        daftar_baru = DaftarAnggota()
        self.store.muat_anggota(daftar_baru)
        hasil = daftar_baru.cari_login("A003", "SANDI123")
        self.assertIsNotNone(hasil)
        self.assertEqual(hasil.nama, "Anggota Baru")
        self.assertIsNone(daftar_baru.cari_login("A003", "salah"))
        teks = self.store.file_anggota.read_text(encoding="utf-8")
        self.assertNotIn("sandi123", teks)

    def test_log_akses_ebook_bertahan_setelah_restart(self):
        self.ebook.akses(self.anggota, date(2026, 12, 7))
        self.store.simpan_anggota(self.daftar)
        self.store.simpan_log_akses(self.katalog)
        daftar_baru = DaftarAnggota()
        self.store.muat_anggota(daftar_baru)
        katalog_baru = Katalog()
        ebook_baru = EBook("E-Book Uji", "Penulis", "E003", "uji.pdf")
        katalog_baru.tambah(ebook_baru)
        self.store.muat_log_akses(katalog_baru, daftar_baru)
        self.assertEqual(len(ebook_baru.log_akses), 1)
        self.assertEqual(ebook_baru.log_akses[0][0].id_anggota, "A003")
        self.assertEqual(ebook_baru.log_akses[0][1], date(2026, 12, 7))

if __name__ == "__main__":
    unittest.main()
