"""Antarmuka web (UI) untuk Sistem Peminjaman Buku Perpustakaan.

Cara menjalankan:
    python server.py
Browser akan terbuka otomatis di http://127.0.0.1:8000

File ini TIDAK mengubah logika program. Semua aturan (pinjam, kembali, akses e-book,
tambah/ubah/hapus buku dan anggota) tetap dijalankan oleh kelas yang sudah ada:
Katalog, DaftarAnggota, Petugas, Anggota, LayananPeminjaman, dan RepositoriPeminjamanMemori.
UI hanya menerima input, memanggil kelas-kelas tersebut, lalu menampilkan hasilnya.

Hanya memakai pustaka bawaan Python (http.server, json), tanpa library tambahan.
"""
import io
import json
import os
import sys
import threading
import webbrowser
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from buku import BukuFisik, EBook
from anggota import Anggota
from daftar_anggota import DaftarAnggota
from petugas import Petugas
from repositori import RepositoriPeminjamanJSON
from layanan_peminjaman import LayananPeminjaman
from kontrak import DapatDiakses, DapatDipinjam
from katalog import Katalog
from utilitas import format_tanggal
from penyimpanan_json import PenyimpananPerpustakaanJSON

FOLDER_WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
TIPE_FILE = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
}


class Perpustakaan:
    """Menyatukan objek-objek program, sama seperti fungsi main() pada main.py."""

    def __init__(self):
        self.katalog = Katalog()
        self.daftar_anggota = DaftarAnggota()
        self.petugas = Petugas("Budi", "P001")
        self.penyimpanan = PenyimpananPerpustakaanJSON()
        self.katalog.tambah(BukuFisik("Pemrograman Berorientasi Objek", "Tim Dosen", "978-602-000-1"))
        self.katalog.tambah(EBook("Analisis dan Desain Sistem", "Pariyadi", "978-602-000-2", "analisis_desain.pdf"))
        if not self.penyimpanan.muat_anggota(self.daftar_anggota):
            self.daftar_anggota.tambah(Anggota("Afza Qurratu Nazifa", "F1E125002"))
            self.daftar_anggota.tambah(Anggota("Lintang Retno Putri", "F1E125010"))
            self.penyimpanan.simpan_anggota(self.daftar_anggota)
        self.penyimpanan.muat_log_akses(self.katalog, self.daftar_anggota)
        repositori = RepositoriPeminjamanJSON(self.katalog, self.daftar_anggota)
        self.layanan = LayananPeminjaman(repositori)
        self.kunci = threading.Lock()

    # ---------- bantuan ----------
    @staticmethod
    def jalankan(fungsi, *args):
        """Menjalankan method kelas asli dan menangkap pesan print()-nya untuk ditampilkan di UI."""
        tampungan = io.StringIO()
        with redirect_stdout(tampungan):
            hasil = fungsi(*args)
        return hasil, tampungan.getvalue().strip()

    def cari_anggota(self, id_anggota):
        anggota = self.daftar_anggota.cari((id_anggota or "").strip())
        if anggota is None:
            raise ValueError("ID anggota tidak terdaftar.")
        return anggota

    def cari_buku(self, isbn):
        buku = self.katalog.cari((isbn or "").strip())
        if buku is None:
            raise ValueError("Buku tidak ditemukan.")
        return buku

    def peminjam_aktif(self, isbn):
        for p in self.layanan.riwayat():
            if p.aktif and p.buku.isbn == isbn:
                return p
        return None

    # ---------- data untuk ditampilkan ----------
    def data_buku(self, buku):
        data = {
            "isbn": buku.isbn,
            "judul": buku.judul,
            "penulis": buku.penulis,
            "jenis": buku.jenis,
            "tersedia": buku.tersedia(),
            "dapat_dipinjam": isinstance(buku, DapatDipinjam),
            "dapat_diakses": isinstance(buku, DapatDiakses),
            "teks": str(buku),
        }
        if isinstance(buku, BukuFisik):
            data["status"] = buku.status
            transaksi = self.peminjam_aktif(buku.isbn)
            if transaksi:
                data["peminjam"] = {"id": transaksi.anggota.id_anggota, "nama": transaksi.anggota.nama,
                                    "sejak": format_tanggal(transaksi.tanggal_pinjam)}
        if isinstance(buku, EBook):
            data["file_pdf"] = buku.file_pdf
        if isinstance(buku, DapatDiakses):
            data["jumlah_akses"] = len(buku.log_akses)
        return data

    def keadaan(self):
        riwayat = self.layanan.riwayat()
        return {
            "petugas": {"nama": self.petugas.nama, "id": self.petugas.id_petugas},
            "buku": [self.data_buku(b) for b in self.katalog.semua()],
            "anggota": [{"id": a.id_anggota, "nama": a.nama,
                         "pinjaman_aktif": self.layanan.jumlah_pinjaman(a)}
                        for a in self.daftar_anggota.semua()],
            "riwayat": [{
                "no": i,
                "judul": p.buku.judul,
                "isbn": p.buku.isbn,
                "anggota": p.anggota.nama,
                "id_anggota": p.anggota.id_anggota,
                "tanggal_pinjam": format_tanggal(p.tanggal_pinjam),
                "tanggal_kembali": format_tanggal(p.tanggal_kembali) if p.tanggal_kembali else None,
                "aktif": p.aktif,
                "teks": str(p),
            } for i, p in enumerate(riwayat, 1)],
        }

    def log_akses(self, isbn):
        buku = self.cari_buku(isbn)
        if not isinstance(buku, DapatDiakses):
            raise ValueError("E-book dengan ISBN tersebut tidak ditemukan.")
        return {"judul": buku.judul,
                "log": [{"nama": a.nama, "id": a.id_anggota, "tanggal": format_tanggal(t)}
                        for a, t in buku.log_akses]}

    # ---------- aksi (sama dengan menu konsol) ----------
    def aksi(self, nama, d):
        g = lambda k: d.get(k, "") if isinstance(d.get(k, ""), str) else ""
        if nama == "login-petugas":
            if not self.petugas.cek_login(g("id"), g("kata_sandi")):
                raise ValueError("ID atau password petugas salah.")
            return {"petugas": {"id": self.petugas.id_petugas, "nama": self.petugas.nama}}, \
                f"Selamat datang, Petugas {self.petugas.nama}."
        if nama == "login-anggota":
            a = self.daftar_anggota.cari_login(g("id"), g("kata_sandi"))
            if a is None:
                raise ValueError("ID atau password anggota salah.")
            return {"anggota": {"id": a.id_anggota, "nama": a.nama}}, f"Selamat datang, {a.nama}."
        if nama == "ganti-sandi":
            if g("sandi_baru") != g("konfirmasi"):
                raise ValueError("Konfirmasi password baru tidak sama.")
            pengguna = self.petugas if g("peran") == "petugas" else self.daftar_anggota.cari(g("id").strip())
            if pengguna is None:
                raise ValueError("Pengguna tidak ditemukan.")
            hasil = self.jalankan(pengguna.ganti_kata_sandi, g("sandi_lama"), g("sandi_baru"))
            if g("peran") != "petugas":
                self.penyimpanan.simpan_anggota(self.daftar_anggota)
            return hasil
        # --- Petugas: buku ---
        if nama == "tambah-buku":
            if g("jenis") == "ebook":
                buku = EBook(g("judul"), g("penulis"), g("isbn"), g("file_pdf"))
            else:
                buku = BukuFisik(g("judul"), g("penulis"), g("isbn"))
            return self.jalankan(self.petugas.kelola_buku, self.katalog, buku)
        if nama == "ubah-buku":
            return self.jalankan(self.petugas.ubah_buku, self.katalog, g("isbn"),
                                 g("judul").strip(), g("penulis").strip())
        if nama == "hapus-buku":
            return self.jalankan(self.petugas.hapus_buku, self.katalog, self.layanan, g("isbn"))
        # --- Petugas: anggota ---
        if nama == "tambah-anggota":
            hasil = self.jalankan(self.petugas.kelola_anggota, self.daftar_anggota,
                                  Anggota(g("nama"), g("id")))
            self.penyimpanan.simpan_anggota(self.daftar_anggota)
            return hasil
        if nama == "ubah-anggota":
            hasil = self.jalankan(self.petugas.ubah_anggota, self.daftar_anggota, g("id"), g("nama"))
            self.penyimpanan.simpan_anggota(self.daftar_anggota)
            return hasil
        if nama == "hapus-anggota":
            hasil = self.jalankan(self.petugas.hapus_anggota, self.daftar_anggota, self.layanan, g("id"))
            self.penyimpanan.simpan_anggota(self.daftar_anggota)
            return hasil
        # --- Anggota ---
        if nama in ("pinjam", "kembalikan", "akses"):
            anggota = self.cari_anggota(g("id_anggota"))
            buku = self.cari_buku(g("isbn"))
            if nama == "pinjam":
                return self.jalankan(anggota.pinjam_buku, buku, self.layanan)
            if nama == "kembalikan":
                return self.jalankan(anggota.kembalikan_buku, buku, self.layanan)
            _, pesan = self.jalankan(anggota.akses_ebook, buku)
            self.penyimpanan.simpan_log_akses(self.katalog)
            return {"file_pdf": buku.file_pdf, "judul": buku.judul}, pesan
        raise LookupError("Aksi tidak dikenal.")


perpus = Perpustakaan()


class Penangan(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # biar terminal tidak penuh log
        pass

    def kirim_json(self, kode, data):
        isi = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(kode)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(isi)

    def kirim_file(self, jalur):
        if jalur in ("", "/"):
            jalur = "/index.html"
        lengkap = os.path.normpath(os.path.join(FOLDER_WEB, jalur.lstrip("/")))
        if not lengkap.startswith(FOLDER_WEB) or not os.path.isfile(lengkap):
            self.send_error(404, "File tidak ditemukan")
            return
        with open(lengkap, "rb") as f:
            isi = f.read()
        self.send_response(200)
        self.send_header("Content-Type", TIPE_FILE.get(os.path.splitext(lengkap)[1], "application/octet-stream"))
        self.send_header("Content-Length", str(len(isi)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(isi)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/keadaan":
            with perpus.kunci:
                self.kirim_json(200, perpus.keadaan())
        elif url.path == "/api/log-akses":
            isbn = parse_qs(url.query).get("isbn", [""])[0]
            try:
                with perpus.kunci:
                    self.kirim_json(200, perpus.log_akses(isbn))
            except ValueError as e:
                self.kirim_json(400, {"galat": str(e)})
        else:
            self.kirim_file(url.path)

    def do_POST(self):
        url = urlparse(self.path)
        if not url.path.startswith("/api/"):
            self.send_error(404)
            return
        try:
            panjang = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(panjang) or b"{}")
            if not isinstance(data, dict):
                raise ValueError("Data tidak valid.")
        except (ValueError, json.JSONDecodeError):
            self.kirim_json(400, {"galat": "Data tidak valid."})
            return
        try:
            with perpus.kunci:
                hasil, pesan = perpus.aksi(url.path[len("/api/"):], data)
                balasan = {"pesan": pesan, "keadaan": perpus.keadaan()}
                if isinstance(hasil, dict):
                    balasan.update(hasil)
            self.kirim_json(200, balasan)
        except ValueError as e:  # aturan bisnis gagal -> sama dengan "Gagal: ..." di konsol
            self.kirim_json(400, {"galat": str(e)})
        except LookupError as e:
            self.kirim_json(404, {"galat": str(e)})


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = None
    for p in range(port, port + 20):  # cari port kosong bila 8000 sedang dipakai
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Penangan)
            port = p
            break
        except OSError:
            continue
    if server is None:
        print("Tidak menemukan port kosong.")
        sys.exit(1)

    alamat = f"http://127.0.0.1:{port}"
    print("=== SISTEM PEMINJAMAN BUKU PERPUSTAKAAN (UI) ===")
    print(f"Buka di browser: {alamat}")
    print("Tekan Ctrl+C di terminal untuk berhenti.")
    if "--tanpa-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(alamat)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan. Terima kasih.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
