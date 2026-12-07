import unittest
from buku import Buku
from kontrak import DapatDipinjam
from anggota import Anggota
from layanan_peminjaman import LayananPeminjaman
from repositori import RepositoriPeminjaman


class BukuLangka(Buku, DapatDipinjam):
    """Tipe buku baru, ditulis di tes, tanpa mengubah LayananPeminjaman."""

    def __init__(self, judul, penulis, isbn):
        super().__init__(judul, penulis, isbn)
        self.dipinjam = False

    @property
    def jenis(self):
        return "Buku Langka"

    def tersedia(self):
        return not self.dipinjam

    def pinjam(self):
        if self.dipinjam:
            raise ValueError("sedang dipinjam")
        self.dipinjam = True

    def kembalikan(self):
        if not self.dipinjam:
            raise ValueError("tidak sedang dipinjam")
        self.dipinjam = False


class RepositoriPalsu(RepositoriPeminjaman):
    """Pengganti repositori memori, untuk membuktikan DIP."""

    def __init__(self):
        self.data = []

    def tambah(self, peminjaman):
        self.data.append(peminjaman)

    def cari_aktif(self, isbn):
        return next((p for p in self.data if p.aktif and p.buku.isbn == isbn), None)

    def semua(self):
        return list(self.data)


class TestSolid(unittest.TestCase):
    def test_T16_tipe_buku_baru_bisa_dipinjam_tanpa_ubah_layanan(self):
        layanan = LayananPeminjaman(RepositoriPalsu())
        buku = BukuLangka("Naskah Kuno", "Anonim", "333")
        a = Anggota("Afza", "F1")
        layanan.pinjam(a, buku)
        self.assertFalse(buku.tersedia())
        layanan.kembalikan(a, buku)
        self.assertTrue(buku.tersedia())

    def test_T17_layanan_bekerja_dengan_repositori_pengganti(self):
        repo = RepositoriPalsu()
        layanan = LayananPeminjaman(repo)
        layanan.pinjam(Anggota("Afza", "F1"), BukuLangka("X", "Y", "444"))
        self.assertEqual(len(repo.data), 1)
        self.assertEqual(len(layanan.riwayat()), 1)


if __name__ == "__main__":
    unittest.main()
