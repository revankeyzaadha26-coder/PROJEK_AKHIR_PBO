import json
import tempfile
import unittest
from pathlib import Path
from datetime import date

from buku import BukuFisik
from anggota import Anggota
from katalog import Katalog
from daftar_anggota import DaftarAnggota
from repositori import RepositoriPeminjamanJSON
from layanan_peminjaman import LayananPeminjaman


class TestRepositoriPeminjamanJSON(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "peminjaman.json"
        self.katalog = Katalog()
        self.buku = BukuFisik("Buku Uji", "Penulis", "ISBN-001")
        self.katalog.tambah(self.buku)
        self.anggota = Anggota("Anggota Uji", "A001")
        self.anggota_list = DaftarAnggota()
        self.anggota_list.tambah(self.anggota)

    def tearDown(self):
        self.temp.cleanup()

    def test_transaksi_aktif_dipulihkan_setelah_muat_ulang(self):
        repo = RepositoriPeminjamanJSON(self.katalog, self.anggota_list, self.path)
        layanan = LayananPeminjaman(repo)
        layanan.pinjam(self.anggota, self.buku)

        katalog_baru = Katalog()
        buku_baru = BukuFisik("Buku Uji", "Penulis", "ISBN-001")
        katalog_baru.tambah(buku_baru)
        anggota_baru = DaftarAnggota()
        anggota_baru.tambah(Anggota("Anggota Uji", "A001"))

        repo_baru = RepositoriPeminjamanJSON(katalog_baru, anggota_baru, self.path)
        self.assertTrue(repo_baru.cari_aktif("ISBN-001"))
        self.assertEqual(buku_baru.status, "Dipinjam")

    def test_pengembalian_tersimpan_ke_json(self):
        repo = RepositoriPeminjamanJSON(self.katalog, self.anggota_list, self.path)
        layanan = LayananPeminjaman(repo)
        layanan.pinjam(self.anggota, self.buku)
        layanan.kembalikan(self.anggota, self.buku)

        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(len(data["peminjaman"]), 1)
        self.assertIsNotNone(data["peminjaman"][0]["tanggal_kembali"])


if __name__ == "__main__":
    unittest.main()
