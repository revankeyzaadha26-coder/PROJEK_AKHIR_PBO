from validasi import wajib_isi, sandi_baru_valid, KATA_SANDI_DEFAULT
from kontrak import DapatDiakses
from utilitas import format_tanggal


class Anggota:
    def __init__(self, nama: str, id_anggota: str, kata_sandi: str = KATA_SANDI_DEFAULT):
        self.__nama = wajib_isi(nama, "Nama")
        self.__id_anggota = wajib_isi(id_anggota, "ID anggota")
        self.__kata_sandi = wajib_isi(kata_sandi, "Password")

    @property
    def nama(self) -> str:
        return self.__nama

    @nama.setter
    def nama(self, nilai: str):
        self.__nama = wajib_isi(nilai, "Nama")

    @property
    def id_anggota(self) -> str:
        return self.__id_anggota

    def cek_login(self, id_anggota: str, kata_sandi: str) -> bool:
        """True bila ID dan password yang dimasukkan cocok dengan anggota ini.
        Password disimpan private (tanpa getter), jadi hanya bisa dicek lewat method ini.
        Huruf besar/kecil tidak dibedakan, jadi "P001", "p001", "PBOS3", "PbOs3" tetap diterima."""
        return (isinstance(id_anggota, str) and isinstance(kata_sandi, str)
                and id_anggota.strip().casefold() == self.__id_anggota.casefold()
                and kata_sandi.strip().casefold() == self.__kata_sandi.casefold())

    def ganti_kata_sandi(self, sandi_lama: str, sandi_baru: str):
        """Mengganti password. Gagal (ValueError) bila password lama salah,
        password baru tidak valid, atau sama dengan password lama."""
        if not isinstance(sandi_lama, str) or sandi_lama.strip().casefold() != self.__kata_sandi.casefold():
            raise ValueError("Password lama salah.")
        baru = sandi_baru_valid(sandi_baru)
        if baru.casefold() == self.__kata_sandi.casefold():
            raise ValueError("Password baru tidak boleh sama dengan password lama.")
        self.__kata_sandi = baru
        print("Password berhasil diubah.")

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
