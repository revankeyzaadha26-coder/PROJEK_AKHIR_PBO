def wajib_isi(nilai, nama_field: str) -> str:
    if not isinstance(nilai, str) or not nilai.strip():
        raise ValueError(f"{nama_field} tidak boleh kosong.")
    return nilai.strip()


# Password bawaan untuk petugas dan anggota.
KATA_SANDI_DEFAULT = "pbos3"
PANJANG_MIN_SANDI = 4


def sandi_baru_valid(nilai) -> str:
    """Validasi password baru: tidak kosong dan minimal PANJANG_MIN_SANDI karakter."""
    nilai = wajib_isi(nilai, "Password baru")
    if len(nilai) < PANJANG_MIN_SANDI:
        raise ValueError(f"Password baru minimal {PANJANG_MIN_SANDI} karakter.")
    return nilai
