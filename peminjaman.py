from datetime import date
from buku import BukuFisik


class Peminjaman:
    """Menangani transaksi buku fisik."""

    def __init__(self):
        self.__transaksi_aktif = {}
        self.__riwayat_transaksi = []

    @property
    def riwayat_transaksi(self):
        return list(self.__riwayat_transaksi)

    def sedang_dipinjam(self, isbn: str) -> bool:
        """Memeriksa apakah buku masih dipinjam."""
        return isbn in self.__transaksi_aktif

    def jumlah_pinjaman(self, anggota) -> int:
        """Menghitung pinjaman aktif milik anggota."""
        return sum(
            1
            for transaksi in self.__transaksi_aktif.values()
            if transaksi["anggota"].id_anggota
            == anggota.id_anggota
        )

    def proses_peminjaman(self, anggota, buku):
        # E-book tidak boleh masuk transaksi peminjaman.
        if not isinstance(buku, BukuFisik):
            raise ValueError(
                "E-book tidak dapat dipinjam. "
                "Gunakan menu akses e-book."
            )

        print(
            f"Memeriksa ketersediaan buku "
            f"'{buku.judul}'..."
        )

        if not buku.tersedia():
            print(
                "Peminjaman ditolak: "
                "buku sedang tidak tersedia."
            )
            return False

        buku.pinjam()

        transaksi = {
            "jenis": "Peminjaman",
            "anggota": anggota,
            "buku": buku,
            "tanggal": date.today()
        }

        self.__transaksi_aktif[buku.isbn] = transaksi
        self.__riwayat_transaksi.append(transaksi)

        print(
            f"Sukses: '{buku.judul}' dipinjam "
            f"oleh {anggota.nama}."
        )

        print(
            f"Status buku berubah menjadi "
            f"'{buku.status}'."
        )

        return True

    def proses_pengembalian(self, anggota, buku):
        # E-book tidak memiliki transaksi pengembalian.
        if not isinstance(buku, BukuFisik):
            raise ValueError(
                "E-book tidak memiliki proses pengembalian."
            )

        print(
            f"Memeriksa status peminjaman buku "
            f"'{buku.judul}'..."
        )

        transaksi = self.__transaksi_aktif.get(buku.isbn)

        if transaksi is None:
            print(
                "Pengembalian tidak valid: buku tidak "
                "tercatat sedang dipinjam."
            )
            return False

        if (
            transaksi["anggota"].id_anggota
            != anggota.id_anggota
        ):
            print(
                "Pengembalian tidak valid: buku tercatat "
                "dipinjam anggota lain."
            )
            return False

        buku.kembalikan()

        del self.__transaksi_aktif[buku.isbn]

        self.__riwayat_transaksi.append({
            "jenis": "Pengembalian",
            "anggota": anggota,
            "buku": buku,
            "tanggal": date.today()
        })

        print(
            f"Sukses: '{buku.judul}' telah dikembalikan."
        )

        print(
            f"Status buku berubah menjadi "
            f"'{buku.status}'."
        )

        return True
