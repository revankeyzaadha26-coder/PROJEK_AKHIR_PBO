from datetime import date
from utilitas import format_tanggal


class Peminjaman:
    """Satu transaksi peminjaman buku fisik (sesuai class diagram)."""

    def __init__(self, anggota, buku, tanggal_pinjam: date = None):
        self.__anggota = anggota
        self.__buku = buku
        self.__tanggal_pinjam = tanggal_pinjam or date.today()
        self.__tanggal_kembali = None

    @property
    def anggota(self):
        return self.__anggota

    @property
    def buku(self):
        return self.__buku

    @property
    def tanggal_pinjam(self) -> date:
        return self.__tanggal_pinjam

    @property
    def tanggal_kembali(self):
        return self.__tanggal_kembali

    @property
    def aktif(self) -> bool:
        return self.__tanggal_kembali is None

    def selesai(self, tanggal: date = None):
        if not self.aktif:
            raise ValueError("Transaksi ini sudah selesai.")
        tanggal = tanggal or date.today()
        if tanggal < self.__tanggal_pinjam:
            raise ValueError("Tanggal kembali tidak boleh sebelum tanggal pinjam.")
        self.__tanggal_kembali = tanggal

    def __str__(self) -> str:
        kembali = format_tanggal(self.__tanggal_kembali) if self.__tanggal_kembali else "belum kembali"
        return (f"{self.__buku.judul} | {self.__anggota.nama} | "
                f"pinjam {format_tanggal(self.__tanggal_pinjam)} | kembali: {kembali}")
