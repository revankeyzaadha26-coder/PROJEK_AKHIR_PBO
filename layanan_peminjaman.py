from kontrak import DapatDipinjam
from peminjaman import Peminjaman
from repositori import RepositoriPeminjaman


class LayananPeminjaman:
    """Aturan bisnis pinjam/kembali. Tidak mencetak apa pun; kegagalan = ValueError."""

    def __init__(self, repositori: RepositoriPeminjaman):
        self.__repositori = repositori  # dependency injection

    def pinjam(self, anggota, buku) -> Peminjaman:
        if not isinstance(buku, DapatDipinjam):
            raise ValueError(f"'{buku.judul}' adalah e-book dan tidak dipinjam. Gunakan akses e-book.")
        buku.pinjam()  # raise ValueError bila tidak tersedia
        transaksi = Peminjaman(anggota, buku)
        self.__repositori.tambah(transaksi)
        return transaksi

    def kembalikan(self, anggota, buku) -> Peminjaman:
        if not isinstance(buku, DapatDipinjam):
            raise ValueError(f"'{buku.judul}' adalah e-book dan tidak dipinjam.")
        transaksi = self.__repositori.cari_aktif(buku.isbn)
        if transaksi is None:
            raise ValueError(f"Pengembalian tidak valid: '{buku.judul}' tidak tercatat sedang dipinjam.")
        if transaksi.anggota.id_anggota != anggota.id_anggota:
            raise ValueError(f"Pengembalian ditolak: '{buku.judul}' dipinjam oleh "
                             f"{transaksi.anggota.nama}, bukan {anggota.nama}.")
        buku.kembalikan()
        transaksi.selesai()
        simpan = getattr(self.__repositori, 'simpan', None)
        if callable(simpan):
            simpan()
        return transaksi

    def sedang_dipinjam(self, isbn: str) -> bool:
        return self.__repositori.cari_aktif(isbn) is not None

    def jumlah_pinjaman(self, anggota) -> int:
        return sum(1 for p in self.__repositori.semua()
                   if p.aktif and p.anggota.id_anggota == anggota.id_anggota)

    def riwayat(self) -> list:
        return self.__repositori.semua()
