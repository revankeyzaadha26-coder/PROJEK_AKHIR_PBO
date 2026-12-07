"""Abstraksi penyimpanan transaksi (Dependency Inversion Principle).

LayananPeminjaman hanya bergantung pada RepositoriPeminjaman. Implementasi
memori dipakai sekarang; implementasi JSON/database bisa ditambah tanpa
mengubah LayananPeminjaman.
"""
from abc import ABC, abstractmethod


class RepositoriPeminjaman(ABC):
    @abstractmethod
    def tambah(self, peminjaman):
        pass

    @abstractmethod
    def cari_aktif(self, isbn: str):
        """Transaksi aktif untuk ISBN tersebut, atau None."""

    @abstractmethod
    def semua(self) -> list:
        pass


class RepositoriPeminjamanMemori(RepositoriPeminjaman):
    def __init__(self):
        self.__daftar = []

    def tambah(self, peminjaman):
        self.__daftar.append(peminjaman)

    def cari_aktif(self, isbn: str):
        for p in self.__daftar:
            if p.aktif and p.buku.isbn == isbn:
                return p
        return None

    def semua(self) -> list:
        return list(self.__daftar)


class RepositoriPeminjamanJSON(RepositoriPeminjaman):
    """Repositori transaksi berbasis JSON.

    Data buku dan anggota tetap dikelola oleh Katalog/DaftarAnggota.
    File JSON menyimpan riwayat transaksi dengan referensi ISBN dan ID anggota.
    """

    def __init__(self, katalog, daftar_anggota, lokasi=None):
        import json
        from pathlib import Path

        self._json = json
        self._katalog = katalog
        self._daftar_anggota = daftar_anggota
        self._lokasi = Path(lokasi) if lokasi else Path(__file__).resolve().parent / "data" / "peminjaman.json"
        self._lokasi.parent.mkdir(parents=True, exist_ok=True)
        self.__daftar = []
        self._muat()

    def _muat(self):
        from datetime import date
        from peminjaman import Peminjaman

        if not self._lokasi.exists():
            self._simpan_file()
            return

        try:
            data = self._json.loads(self._lokasi.read_text(encoding="utf-8"))
            if data.get("versi") != 1 or not isinstance(data.get("peminjaman"), list):
                raise ValueError("Format file JSON peminjaman tidak dikenali.")

            for item in data["peminjaman"]:
                buku = self._katalog.cari(item["isbn"])
                anggota = self._daftar_anggota.cari(item["id_anggota"])
                if buku is None or anggota is None:
                    raise ValueError(
                        "Data transaksi merujuk buku atau anggota yang tidak ditemukan: "
                        f"{item.get('isbn')} / {item.get('id_anggota')}."
                    )

                tanggal_pinjam = date.fromisoformat(item["tanggal_pinjam"])
                transaksi = Peminjaman(anggota, buku, tanggal_pinjam)
                tanggal_kembali = item.get("tanggal_kembali")

                if tanggal_kembali:
                    transaksi.selesai(date.fromisoformat(tanggal_kembali))
                else:
                    # Pulihkan status buku fisik berdasarkan pinjaman aktif.
                    buku.pinjam()

                self.__daftar.append(transaksi)
        except (KeyError, TypeError, self._json.JSONDecodeError) as exc:
            raise ValueError(f"File JSON peminjaman rusak atau tidak valid: {exc}") from exc

    def _simpan_file(self):
        data = {
            "versi": 1,
            "peminjaman": [
                {
                    "isbn": p.buku.isbn,
                    "id_anggota": p.anggota.id_anggota,
                    "tanggal_pinjam": p.tanggal_pinjam.isoformat(),
                    "tanggal_kembali": (
                        p.tanggal_kembali.isoformat() if p.tanggal_kembali else None
                    ),
                }
                for p in self.__daftar
            ],
        }
        sementara = self._lokasi.with_suffix(self._lokasi.suffix + ".tmp")
        sementara.write_text(
            self._json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        sementara.replace(self._lokasi)

    def tambah(self, peminjaman):
        self.__daftar.append(peminjaman)
        self._simpan_file()

    def cari_aktif(self, isbn: str):
        for p in self.__daftar:
            if p.aktif and p.buku.isbn == isbn:
                return p
        return None

    def semua(self) -> list:
        return list(self.__daftar)

    def simpan(self):
        """Persist perubahan status transaksi, misalnya setelah pengembalian."""
        self._simpan_file()
