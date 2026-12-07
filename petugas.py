from validasi import wajib_isi, sandi_baru_valid, KATA_SANDI_DEFAULT


class Petugas:
    def __init__(self, nama: str, id_petugas: str, kata_sandi: str = KATA_SANDI_DEFAULT):
        self.__nama = wajib_isi(nama, "Nama petugas")
        self.__id_petugas = wajib_isi(id_petugas, "ID petugas")
        self.__kata_sandi = wajib_isi(kata_sandi, "Password")

    @property
    def nama(self) -> str:
        return self.__nama

    @property
    def id_petugas(self) -> str:
        return self.__id_petugas

    # ----- Login -----
    def cek_login(self, id_petugas: str, kata_sandi: str) -> bool:
        """True bila ID dan password yang dimasukkan cocok dengan petugas ini.
        Password disimpan private (tanpa getter), jadi hanya bisa dicek lewat method ini.
        Huruf besar/kecil tidak dibedakan, jadi "P001", "p001", "PBOS3", "PbOs3" tetap diterima."""
        return (isinstance(id_petugas, str) and isinstance(kata_sandi, str)
                and id_petugas.strip().casefold() == self.__id_petugas.casefold()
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

    # ----- Buku -----
    def kelola_buku(self, katalog, buku_baru):
        katalog.tambah(buku_baru)
        print(f"Petugas {self.__nama} menambahkan buku baru: {buku_baru.judul} ({buku_baru.jenis})")

    def ubah_buku(self, katalog, isbn: str, judul: str = None, penulis: str = None):
        buku = katalog.cari(isbn)
        if buku is None:
            raise ValueError(f"Buku dengan ISBN {isbn} tidak ditemukan.")
        if judul:
            buku.judul = judul
        if penulis:
            buku.penulis = penulis
        print(f"Petugas {self.__nama} mengubah data buku: {buku}")

    def hapus_buku(self, katalog, layanan, isbn: str):
        if layanan.sedang_dipinjam(isbn):
            raise ValueError("Buku sedang dipinjam, tidak bisa dihapus.")
        buku = katalog.hapus(isbn)
        print(f"Petugas {self.__nama} menghapus buku: {buku.judul}")

    # ----- Anggota -----
    def kelola_anggota(self, daftar_anggota, anggota_baru):
        daftar_anggota.tambah(anggota_baru)
        print(f"Petugas {self.__nama} mendaftarkan anggota baru: {anggota_baru.nama}")

    def ubah_anggota(self, daftar_anggota, id_anggota: str, nama_baru: str):
        anggota = daftar_anggota.cari(id_anggota)
        if anggota is None:
            raise ValueError(f"Anggota dengan ID {id_anggota} tidak ditemukan.")
        anggota.nama = nama_baru
        print(f"Petugas {self.__nama} mengubah data anggota: {anggota}")

    def hapus_anggota(self, daftar_anggota, layanan, id_anggota: str):
        anggota = daftar_anggota.cari(id_anggota)
        if anggota is None:
            raise ValueError(f"Anggota dengan ID {id_anggota} tidak ditemukan.")
        if layanan.jumlah_pinjaman(anggota) > 0:
            raise ValueError("Anggota masih memiliki pinjaman aktif, tidak bisa dihapus.")
        daftar_anggota.hapus(id_anggota)
        print(f"Petugas {self.__nama} menghapus anggota: {anggota.nama}")
