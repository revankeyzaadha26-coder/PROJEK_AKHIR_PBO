from datetime import date

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]

def format_tanggal(tgl: date) -> str:
    return f"{tgl.day} {BULAN[tgl.month - 1]} {tgl.year}"
