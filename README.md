# Sistem Peminjaman Buku Perpustakaan

Program konsol berbasis Python (OOP) untuk mengelola buku fisik, e-book, anggota, dan peminjaman.
Proyek Kelompok 5, mata kuliah Pemrograman Berorientasi Objek (ISP132), Universitas Jambi.

## Cara menjalankan
```
python main.py                     # menjalankan program (menu Petugas / Anggota)
python -m unittest discover -v     # menjalankan 20 unit test
```
Diuji dengan Python 3.12. Tidak ada library tambahan.

## Struktur file
| File | Fungsi |
|---|---|
| main.py | Titik masuk, menu interaktif Petugas dan Anggota |
| buku.py | Buku (abstract), BukuFisik, EBook |
| kontrak.py | Kontrak DapatDipinjam dan DapatDiakses |
| katalog.py | Koleksi buku dan tampilan daftar per jenis |
| anggota.py, daftar_anggota.py | Anggota dan koleksinya |
| petugas.py | Tambah, ubah, hapus buku dan anggota |
| peminjaman.py | Catatan satu transaksi peminjaman |
| layanan_peminjaman.py | Aturan pinjam dan kembali |
| repositori.py | Abstraksi penyimpanan transaksi + implementasi memori |
| validasi.py, utilitas.py | Validasi input dan format tanggal |
| tests/ | Unit test |
| docs/diagram/ | Class diagram dan flowchart (.dot dan .png) |

## Data awal untuk demo
- ISBN `978-602-000-1` (buku fisik), `978-602-000-2` (e-book)
- ID anggota `F1E125002`, `F1E125010`
