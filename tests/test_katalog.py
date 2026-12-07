import io
import unittest
from contextlib import redirect_stdout
from buku import BukuFisik, EBook
from katalog import Katalog


class TestKatalog(unittest.TestCase):
    def test_T13_isbn_ganda_ditolak(self):
        k = Katalog()
        k.tambah(BukuFisik("PBO", "Tim Dosen", "111"))
        with self.assertRaises(ValueError):
            k.tambah(EBook("Lain", "Penulis", "111", "x.pdf"))

    def test_T14_hapus_buku_yang_tidak_ada_ditolak(self):
        with self.assertRaises(ValueError):
            Katalog().hapus("999")

    def test_T15_tampilan_dikelompokkan_per_jenis(self):
        k = Katalog()
        k.tambah(BukuFisik("PBO", "Tim Dosen", "111"))
        k.tambah(EBook("ADS", "Pariyadi", "222", "ads.pdf"))
        out = io.StringIO()
        with redirect_stdout(out):
            k.tampilkan()
        teks = out.getvalue()
        self.assertIn("[Buku Fisik]", teks)
        self.assertIn("[E-Book]", teks)


if __name__ == "__main__":
    unittest.main()
