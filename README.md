# Sistem Peminjaman Buku Perpustakaan

Program konsol berbasis Python (OOP) untuk mengelola buku fisik, e-book, anggota, dan peminjaman.
Proyek Kelompok 5, mata kuliah Pemrograman Berorientasi Objek (ISP132), Universitas Jambi.

## Cara menjalankan
```
python server.py                   # menjalankan UI (tampilan) di browser
python main.py                     # menjalankan program versi konsol (menu Petugas / Anggota)
python -m unittest discover -v     # menjalankan unit test
```
Diuji dengan Python 3.12. Tidak ada library tambahan.

## Menjalankan UI lewat VS Code
1. Pasang Python 3 (minimal 3.8) dan ekstensi **Python** dari Microsoft di VS Code.
2. Buka folder proyek ini: **File → Open Folder…** lalu pilih folder proyek ini (folder yang berisi `main.py`, misalnya `PROJEK_AKHIR_PBO-main`).
3. Pilih salah satu cara:
   - Tekan **F5** (atau menu **Run and Debug**), pilih **"Jalankan UI (browser)"**, atau
   - Tekan **Ctrl+Shift+B** (task "Jalankan UI (browser)"), atau
   - Buka terminal VS Code (**Ctrl+`**) lalu ketik `python server.py`.
4. Browser terbuka otomatis di `http://127.0.0.1:8000`. Jika tidak, salin alamat dari terminal.
5. Hentikan server dengan **Ctrl+C** di terminal (atau tombol Stop di VS Code).

Jika port 8000 sedang dipakai, program otomatis memakai port berikutnya (8001, 8002, …).

### Isi UI
- **Masuk sebagai Petugas** (pakai ID petugas `P001` dan password `pbos3`): ringkasan, kelola buku (tambah buku fisik / e-book, ubah, hapus, cari, filter jenis),
  kelola anggota (daftar, ubah, hapus), riwayat akses e-book, riwayat peminjaman.
- **Masuk sebagai Anggota** (pakai ID anggota dan password `pbos3`): katalog buku, pinjam & kembalikan buku fisik,
  baca e-book, serta halaman "Pinjaman Saya".

UI hanya lapisan tampilan. Semua aturan tetap dijalankan kelas yang sama dengan versi konsol
(`Katalog`, `Petugas`, `Anggota`, `LayananPeminjaman`, dst.), jadi pesan sukses/gagal di UI
sama persis dengan di konsol. Riwayat transaksi peminjaman disimpan ke `data/peminjaman.json`. Data anggota (termasuk password dalam bentuk hash PBKDF2 + salt) disimpan ke `data/anggota.json`, sedangkan riwayat akses e-book disimpan ke `data/log_akses_ebook.json`. Ketiganya dipulihkan saat aplikasi dijalankan ulang. Data katalog buku masih dibuat dari data awal dan buku baru yang ditambahkan belum disimpan permanen.

## Struktur file
| File | Fungsi |
|---|---|
| main.py | Titik masuk, menu interaktif Petugas dan Anggota |
| server.py | Titik masuk UI: server lokal (pustaka bawaan Python) yang memakai kelas-kelas di bawah |
| web/ | Tampilan UI: index.html, style.css, app.js |
| .vscode/ | Konfigurasi Run (F5), task, dan unit test untuk VS Code |
| buku.py | Buku (abstract), BukuFisik, EBook |
| kontrak.py | Kontrak DapatDipinjam dan DapatDiakses |
| katalog.py | Koleksi buku dan tampilan daftar per jenis |
| anggota.py, daftar_anggota.py | Anggota (login `cek_login` dengan ID + password) dan koleksinya |
| petugas.py | Login petugas (`cek_login` dengan ID + password), tambah, ubah, hapus buku dan anggota |
| peminjaman.py | Catatan satu transaksi peminjaman |
| layanan_peminjaman.py | Aturan pinjam dan kembali |
| repositori.py | Abstraksi penyimpanan transaksi + implementasi memori |
| validasi.py, utilitas.py | Validasi input, password bawaan (`KATA_SANDI_DEFAULT`), dan format tanggal |
| tests/ | Unit test |
| docs/diagram/ | Class diagram dan flowchart (.dot dan .png) |
| Data/ | Untuk menyimpanan data dan memulihkan data |

## Data awal untuk demo
- ISBN `978-602-000-1` (buku fisik), `978-602-000-2` (e-book)
- ID petugas `P001` (Budi)
- ID anggota `F1E125002`, `F1E125010`
- Password untuk semua petugas dan anggota: `pbos3`
- ID dan password tidak membedakan huruf besar/kecil (`p001` / `PBOS3` juga bisa)
- Ganti password: tombol **Ganti password** di pojok kiri bawah UI (password lama, baru minimal 4 karakter,
  dan konfirmasi). Password baru hanya tersimpan di memori, jadi kembali ke `pbos3` saat server dijalankan ulang.
  (anggota baru yang didaftarkan petugas juga memakai password ini)


## Penyimpanan JSON (pengembangan M3)
- `data/peminjaman.json` menyimpan riwayat transaksi: ISBN, ID anggota, tanggal pinjam, dan tanggal kembali.
- `RepositoriPeminjamanJSON` menerapkan kontrak `RepositoriPeminjaman`, sehingga `LayananPeminjaman` tetap bergantung pada abstraksi.
- Pinjaman aktif dipulihkan saat aplikasi dimulai dan status buku fisik disetel kembali menjadi `Dipinjam`.
- Pengembalian langsung memperbarui file JSON.
- `data/anggota.json` menyimpan ID, nama, salt, dan hash password anggota; password asli tidak disimpan sebagai teks.
- `data/log_akses_ebook.json` menyimpan ISBN e-book, ID anggota, dan tanggal akses. Log dipulihkan setelah anggota dan katalog awal dimuat.
- Batasan saat ini: data buku (termasuk buku baru yang ditambahkan petugas) dan data petugas masih dimuat dari konfigurasi awal, belum disimpan permanen.
