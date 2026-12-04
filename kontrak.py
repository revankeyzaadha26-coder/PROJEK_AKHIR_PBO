"""Kontrak (interface) kecil untuk kemampuan buku.

Dipisah agar tiap kelas hanya bergantung pada kemampuan yang ia butuhkan
(Interface Segregation Principle): layanan peminjaman cukup tahu DapatDipinjam,
sedangkan akses e-book cukup tahu DapatDiakses.
"""
from abc import ABC, abstractmethod


class DapatDipinjam(ABC):
    @abstractmethod
    def pinjam(self):
        """Mengubah buku menjadi dipinjam. Raise ValueError bila tidak tersedia."""

    @abstractmethod
    def kembalikan(self):
        """Mengembalikan buku. Raise ValueError bila tidak sedang dipinjam."""


class DapatDiakses(ABC):
    @abstractmethod
    def akses(self, anggota, tanggal=None) -> str:
        """Mencatat akses dan mengembalikan nama file yang dibuka."""

    @property
    @abstractmethod
    def log_akses(self) -> list:
        """Daftar (anggota, tanggal) akses."""
