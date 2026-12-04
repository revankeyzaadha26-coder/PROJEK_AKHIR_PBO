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
