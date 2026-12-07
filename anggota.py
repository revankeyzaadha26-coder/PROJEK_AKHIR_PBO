from validasi import wajib_isi, sandi_baru_valid, KATA_SANDI_DEFAULT
import hashlib
import hmac
import os
from kontrak import DapatDiakses
from utilitas import format_tanggal


class Anggota:
    def __init__(self, nama: str, id_anggota: str, kata_sandi: str = KATA_SANDI_DEFAULT):
        self.__nama = wajib_isi(nama, "Nama")
        self.__id_anggota = wajib_isi(id_anggota, "ID anggota")
        sandi = wajib_isi(kata_sandi, "Password")
        self.__salt = os.urandom(16)
        self.__hash_sandi = self.__buat_hash(sandi, self.__salt)

    @property
    def nama(self) -> str:
        return self.__nama

    @nama.setter
    def nama(self, nilai: str):
        self.__nama = wajib_isi(nilai, "Nama")

    @property
    def id_anggota(self) -> str:
        return self.__id_anggota

    @staticmethod
    def __buat_hash(kata_sandi: str, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac("sha256", kata_sandi.strip().casefold().encode("utf-8"), salt, 200_000)

    def data_persisten(self) -> dict:
        """Data anggota untuk JSON; password tidak disimpan dalam teks asli."""
        return {"nama": self.__nama, "id_anggota": self.__id_anggota,
                "salt": self.__salt.hex(), "hash_sandi": self.__hash_sandi.hex()}

    @classmethod
    def dari_data_persisten(cls, data: dict):
        """Membangun anggota dari data JSON yang berisi hash password."""
        anggota = cls(data["nama"], data["id_anggota"], KATA_SANDI_DEFAULT)
        anggota.__salt = bytes.fromhex(data["salt"])
        anggota.__hash_sandi = bytes.fromhex(data["hash_sandi"])
        return anggota

    def cek_login(self, id_anggota: str, kata_sandi: str) -> bool:
        """True bila ID dan password yang dimasukkan cocok dengan anggota ini.
        Password disimpan private (tanpa getter), jadi hanya bisa dicek lewat method ini.
        Huruf besar/kecil tidak dibedakan, jadi "P001", "p001", "PBOS3", "PbOs3" tetap diterima."""
        if not isinstance(id_anggota, str) or not isinstance(kata_sandi, str):
            return False
        cocok_id = id_anggota.strip().casefold() == self.__id_anggota.casefold()
        hash_input = self.__buat_hash(kata_sandi, self.__salt)
        return cocok_id and hmac.compare_digest(hash_input, self.__hash_sandi)

    def ganti_kata_sandi(self, sandi_lama: str, sandi_baru: str):
        """Mengganti password. Gagal (ValueError) bila password lama salah,
        password baru tidak valid, atau sama dengan password lama."""
        if not isinstance(sandi_lama, str) or not hmac.compare_digest(
                self.__buat_hash(sandi_lama, self.__salt), self.__hash_sandi):
            raise ValueError("Password lama salah.")
        baru = sandi_baru_valid(sandi_baru)
        if hmac.compare_digest(self.__buat_hash(baru, self.__salt), self.__hash_sandi):
            raise ValueError("Password baru tidak boleh sama dengan password lama.")
        self.__salt = os.urandom(16)
        self.__hash_sandi = self.__buat_hash(baru, self.__salt)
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
