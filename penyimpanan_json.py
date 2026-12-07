"""Penyimpanan permanen data anggota dan log akses e-book berbasis JSON."""
import json
from pathlib import Path
from datetime import date
from anggota import Anggota
from kontrak import DapatDiakses


class PenyimpananPerpustakaanJSON:
    def __init__(self, folder=None):
        dasar = Path(folder) if folder else Path(__file__).resolve().parent / "data"
        dasar.mkdir(parents=True, exist_ok=True)
        self.file_anggota = dasar / "anggota.json"
        self.file_log_akses = dasar / "log_akses_ebook.json"

    @staticmethod
    def _baca(path, kunci):
        if not path.exists():
            return []
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("versi") != 1 or not isinstance(data.get(kunci), list):
                raise ValueError(f"Format {path.name} tidak valid.")
            return data[kunci]
        except (json.JSONDecodeError, AttributeError) as exc:
            raise ValueError(f"File {path.name} rusak atau tidak valid: {exc}") from exc

    @staticmethod
    def _tulis(path, kunci, daftar):
        path.parent.mkdir(parents=True, exist_ok=True)
        sementara = path.with_suffix(path.suffix + ".tmp")
        sementara.write_text(json.dumps({"versi": 1, kunci: daftar}, ensure_ascii=False, indent=2), encoding="utf-8")
        sementara.replace(path)

    def muat_anggota(self, daftar_anggota):
        if not self.file_anggota.exists():
            return False
        for item in self._baca(self.file_anggota, "anggota"):
            daftar_anggota.tambah(Anggota.dari_data_persisten(item))
        return True

    def simpan_anggota(self, daftar_anggota):
        self._tulis(self.file_anggota, "anggota", [a.data_persisten() for a in daftar_anggota.semua()])

    def muat_log_akses(self, katalog, daftar_anggota):
        for item in self._baca(self.file_log_akses, "log_akses"):
            buku = katalog.cari(item["isbn"])
            anggota = daftar_anggota.cari(item["id_anggota"])
            if buku is None or anggota is None or not isinstance(buku, DapatDiakses):
                # Data yang merujuk objek yang sudah dihapus tidak dipulihkan.
                continue
            buku.pulihkan_log_akses(anggota, date.fromisoformat(item["tanggal"]))

    def simpan_log_akses(self, katalog):
        catatan = []
        for buku in katalog.semua():
            if isinstance(buku, DapatDiakses):
                for anggota, tanggal in buku.log_akses:
                    catatan.append({"isbn": buku.isbn, "id_anggota": anggota.id_anggota,
                                    "tanggal": tanggal.isoformat()})
        self._tulis(self.file_log_akses, "log_akses", catatan)
