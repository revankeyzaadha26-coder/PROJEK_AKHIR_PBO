from validasi import wajib_isi
from kontrak import DapatDiakses
from utilitas import format_tanggal


class Anggota:
    def __init__(self, nama: str, id_anggota: str):
        self.__nama = wajib_isi(nama, "Nama")
        self.__id_anggota = wajib_isi(id_anggota, "ID anggota")

    @property
    def nama(self) -> str:
        return self.__nama

    @nama.setter
    def nama(self, nilai: str):
        self.__nama = wajib_isi(nilai, "Nama")

    @property
    def id_anggota(self) -> str:
        return self.__id_anggota

    def pinjam_buku(self, buku, layanan):
        transaksi = layanan.pinjam(self, buku)
        print(f"Sukses: {self.__nama} meminjam '{buku.judul}' pada "
              f"{format_tanggal(transaksi.tanggal_pinjam)}. Status buku: Dipinjam.")
        return transaksi

    def kembalikan_buku(self, buku, layanan):
        transaksi = layanan.kembalikan(self, buku)
        print(f"Sukses: {self.__nama} mengembalikan '{buku.judul}' pada "
              f"{format_tanggal(transaksi.tanggal_kembali)}. Status buku: Tersedia.")
        return transaksi

    def akses_ebook(self, buku):
        if not isinstance(buku, DapatDiakses):
            raise ValueError(f"'{buku.judul}' adalah buku fisik dan tidak diakses, silakan dipinjam.")
        file_pdf = buku.akses(self)
        print(f"Sukses: {self.__nama} membuka e-book '{buku.judul}' ({file_pdf}).")

    def __str__(self) -> str:
        return f"ID: {self.__id_anggota} | Nama: {self.__nama}"

from validasi import wajib_isi

class Anggota:
    def __init__(self, nama: str, id_anggota: str):
        self.__nama = wajib_isi(nama, "Nama")
        self.__id_anggota = wajib_isi(id_anggota, "ID anggota")

    @property
    def nama(self) -> str:
        return self.__nama

    @nama.setter
    def nama(self, nilai: str):
        self.__nama = wajib_isi(nilai, "Nama")

    @property
    def id_anggota(self) -> str:
        return self.__id_anggota

    def pinjam_buku(self, buku, peminjaman):
        peminjaman.proses_peminjaman(self, buku)

    def kembalikan_buku(self, buku, peminjaman):
        peminjaman.proses_pengembalian(self, buku)

    def akses_ebook(self, ebook):
        ebook.akses(self)
        print(f"Anggota {self.__nama} membuka e-book: {ebook.judul} ({ebook.file_pdf})")

    def __str__(self) -> str:
        return f"ID: {self.__id_anggota} | Nama: {self.__nama}"