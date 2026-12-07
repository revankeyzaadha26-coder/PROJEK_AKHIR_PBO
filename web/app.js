// =====================================================================
//  UI Sistem Peminjaman Buku Perpustakaan
//  Semua aturan bisnis dijalankan oleh kelas Python (lihat server.py).
//  File ini hanya menampilkan data dan mengirim aksi ke server.
// =====================================================================

const $ = (s, el = document) => el.querySelector(s);
const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const app = {
  keadaan: { buku: [], anggota: [], riwayat: [], petugas: {} },
  sesi: null,            // { peran: "petugas" } atau { peran: "anggota", id, nama }
  halaman: null,
  jejak: [],             // halaman-halaman sebelumnya, untuk tombol Kembali
  cari: "",
  filterJenis: "semua",
};

// ---------------- Komunikasi dengan server ----------------
async function ambilKeadaan() {
  const r = await fetch("/api/keadaan");
  app.keadaan = await r.json();
}

async function kirim(aksi, data) {
  try {
    const r = await fetch("/api/" + aksi, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const hasil = await r.json();
    if (!r.ok) return { ok: false, galat: hasil.galat || "Terjadi kesalahan." };
    if (hasil.keadaan) app.keadaan = hasil.keadaan;
    return { ok: true, ...hasil };
  } catch (e) {
    return { ok: false, galat: "Tidak bisa terhubung ke server. Pastikan server.py masih berjalan." };
  }
}

// ---------------- Toast & modal ----------------
function toast(pesan, galat = false) {
  const el = document.createElement("div");
  el.className = "toast" + (galat ? " galat" : "");
  el.textContent = (galat ? "Gagal: " : "") + pesan;
  $("#toast").appendChild(el);
  setTimeout(() => el.remove(), galat ? 5500 : 4000);
}

function bukaModal(judul, html, siap) {
  $("#modal-judul").textContent = judul;
  $("#modal-isi").innerHTML = html;
  $("#modal").hidden = false;
  const pertama = $("#modal-isi input:not([readonly]), #modal-isi select, #modal-isi .tombol.utama, #modal-isi .tombol.bahaya-penuh");
  if (pertama) setTimeout(() => pertama.focus(), 30);
  if (siap) siap($("#modal-isi"));
}
function tutupModal() { $("#modal").hidden = true; $("#modal-isi").innerHTML = ""; }

// Form generik dalam modal: tiap field {nama, label, nilai, petunjuk, readonly, wajib}
function modalForm({ judul, field, tombol, aksi, data = {}, sukses }) {
  const isi = `
    <form id="form-modal" autocomplete="off" novalidate>
      <div id="galat-form"></div>
      ${field.map((f) => `
        <div class="form-baris">
          <label for="f-${f.nama}">${esc(f.label)}</label>
          <input id="f-${f.nama}" name="${f.nama}" type="${f.tipe || "text"}" value="${esc(f.nilai || "")}" ${f.readonly ? "readonly" : ""} placeholder="${esc(f.placeholder || "")}">
          ${f.petunjuk ? `<div class="petunjuk">${esc(f.petunjuk)}</div>` : ""}
        </div>`).join("")}
      <div class="modal-aksi">
        <button type="button" class="tombol" data-tutup>Batal</button>
        <button type="submit" class="tombol utama">${esc(tombol)}</button>
      </div>
    </form>`;
  bukaModal(judul, isi, (el) => {
    $("#form-modal", el).addEventListener("submit", async (e) => {
      e.preventDefault();
      const fd = Object.fromEntries(new FormData(e.target).entries());
      const hasil = await kirim(aksi, { ...data, ...fd });
      if (!hasil.ok) {
        $("#galat-form").innerHTML = `<div class="pesan-galat">${esc(hasil.galat)}</div>`;
        return;
      }
      tutupModal();
      toast(hasil.pesan || "Berhasil.");
      if (sukses) sukses(hasil);
      render();
    });
  });
}

function modalKonfirmasi({ judul, pesan, tombol, aksi, data }) {
  bukaModal(judul, `
    <div id="galat-form"></div>
    <p style="margin:0">${pesan}</p>
    <div class="modal-aksi">
      <button class="tombol" data-tutup>Batal</button>
      <button class="tombol bahaya-penuh" id="btn-ya">${esc(tombol)}</button>
    </div>`, (el) => {
    $("#btn-ya", el).addEventListener("click", async () => {
      const hasil = await kirim(aksi, data);
      if (!hasil.ok) { $("#galat-form").innerHTML = `<div class="pesan-galat">${esc(hasil.galat)}</div>`; return; }
      tutupModal(); toast(hasil.pesan || "Berhasil."); render();
    });
  });
}

// ---------------- Komponen kecil ----------------
function labelStatus(b) {
  if (b.jenis === "E-Book") return `<span class="label-status s-ebook">Selalu tersedia</span>`;
  return b.tersedia
    ? `<span class="label-status s-tersedia">Tersedia</span>`
    : `<span class="label-status s-dipinjam">Dipinjam</span>`;
}

function alatCari(placeholder, denganJenis = true) {
  const jenis = [...new Set(app.keadaan.buku.map((b) => b.jenis))];
  return `
    <div class="alat">
      <input type="search" id="cari" placeholder="${esc(placeholder)}" value="${esc(app.cari)}">
      ${denganJenis ? `<select id="filter-jenis">
        <option value="semua">Semua jenis</option>
        ${jenis.map((j) => `<option ${app.filterJenis === j ? "selected" : ""}>${esc(j)}</option>`).join("")}
      </select>` : ""}
    </div>`;
}

function cocok(teks) {
  const q = app.cari.trim().toLowerCase();
  return !q || teks.toLowerCase().includes(q);
}

function bukuTersaring() {
  return app.keadaan.buku.filter((b) =>
    (app.filterJenis === "semua" || b.jenis === app.filterJenis) &&
    cocok(`${b.judul} ${b.penulis} ${b.isbn}`));
}

// =====================================================================
//  HALAMAN PETUGAS
// =====================================================================
const halamanPetugas = {
  ringkasan: {
    label: "Ringkasan", eyebrow: "Menu Petugas",
    judul: () => `Halo, ${app.keadaan.petugas.nama || "Petugas"}`,
    aksi: () => "",
    isi() {
      const { buku, anggota, riwayat } = app.keadaan;
      const fisik = buku.filter((b) => b.jenis === "Buku Fisik");
      const dipinjam = fisik.filter((b) => !b.tersedia).length;
      const ebook = buku.filter((b) => b.jenis === "E-Book");
      const totalAkses = ebook.reduce((s, b) => s + (b.jumlah_akses || 0), 0);
      const aktif = riwayat.filter((r) => r.aktif);
      return `
        <div class="statistik">
          <div class="stat"><div class="angka">${buku.length}</div><div class="label">Judul di katalog</div></div>
          <div class="stat"><div class="angka">${dipinjam}<span class="kecil"> / ${fisik.length}</span></div><div class="label">Buku fisik sedang dipinjam</div></div>
          <div class="stat"><div class="angka">${anggota.length}</div><div class="label">Anggota terdaftar</div></div>
          <div class="stat"><div class="angka">${totalAkses}</div><div class="label">Total akses e-book</div></div>
        </div>
        <div class="panel">
          <div class="panel-kepala"><h2>Peminjaman aktif</h2>
            <button class="tombol kecil" data-ke="riwayat">Lihat semua riwayat →</button></div>
          ${aktif.length ? `<div class="tabel-wadah"><table>
            <thead><tr><th>Buku</th><th>Peminjam</th><th>Tanggal pinjam</th></tr></thead>
            <tbody>${aktif.map((r) => `<tr>
              <td class="judul-buku"><strong>${esc(r.judul)}</strong><span class="mono">${esc(r.isbn)}</span></td>
              <td>${esc(r.anggota)} <span class="mono">${esc(r.id_anggota)}</span></td>
              <td>${esc(r.tanggal_pinjam)}</td></tr>`).join("")}</tbody></table></div>`
          : `<div class="kosong">Tidak ada buku yang sedang dipinjam.</div>`}
        </div>`;
    },
  },

  buku: {
    label: "Daftar Buku", eyebrow: "Menu Petugas", judul: () => "Kelola Buku",
    lencana: () => app.keadaan.buku.length,
    aksi: () => `
      <button class="tombol" data-aksi="tambah-ebook">+ Tambah e-book</button>
      <button class="tombol utama" data-aksi="tambah-fisik">+ Tambah buku fisik</button>`,
    isi() {
      const daftar = bukuTersaring();
      return `<div class="panel">
        <div class="panel-kepala"><h2>Katalog</h2>${alatCari("Cari judul, penulis, atau ISBN…")}</div>
        ${daftar.length ? `<div class="tabel-wadah"><table>
          <thead><tr><th>Judul &amp; penulis</th><th>ISBN</th><th>Jenis</th><th>Status</th><th></th></tr></thead>
          <tbody>${daftar.map((b) => `<tr>
            <td class="judul-buku"><strong>${esc(b.judul)}</strong><span>${esc(b.penulis)}</span></td>
            <td class="mono">${esc(b.isbn)}</td>
            <td><span class="jenis">${esc(b.jenis)}</span>${b.file_pdf ? `<span class="ket-peminjam">${esc(b.file_pdf)} · diakses ${b.jumlah_akses}x</span>` : ""}</td>
            <td>${labelStatus(b)}${b.peminjam ? `<span class="ket-peminjam">oleh ${esc(b.peminjam.nama)} sejak ${esc(b.peminjam.sejak)}</span>` : ""}</td>
            <td><div class="aksi-baris">
              ${b.jenis === "E-Book" ? `<button class="tombol kecil" data-aksi="log-akses" data-isbn="${esc(b.isbn)}">Log akses</button>` : ""}
              <button class="tombol kecil" data-aksi="ubah-buku" data-isbn="${esc(b.isbn)}">Ubah</button>
              <button class="tombol kecil bahaya" data-aksi="hapus-buku" data-isbn="${esc(b.isbn)}">Hapus</button>
            </div></td></tr>`).join("")}</tbody></table></div>`
        : `<div class="kosong">${app.keadaan.buku.length ? "Tidak ada buku yang cocok dengan pencarian." : "(kosong)"}</div>`}
      </div>`;
    },
  },

  anggota: {
    label: "Daftar Anggota", eyebrow: "Menu Petugas", judul: () => "Kelola Anggota",
    lencana: () => app.keadaan.anggota.length,
    aksi: () => `<button class="tombol utama" data-aksi="tambah-anggota">+ Daftarkan anggota baru</button>`,
    isi() {
      const daftar = app.keadaan.anggota.filter((a) => cocok(`${a.id} ${a.nama}`));
      return `<div class="panel">
        <div class="panel-kepala"><h2>Anggota</h2>${alatCari("Cari ID atau nama…", false)}</div>
        ${daftar.length ? `<div class="tabel-wadah"><table>
          <thead><tr><th>No</th><th>ID anggota</th><th>Nama</th><th>Pinjaman aktif</th><th></th></tr></thead>
          <tbody>${daftar.map((a, i) => `<tr>
            <td class="mono">${i + 1}</td>
            <td class="mono">${esc(a.id)}</td>
            <td><strong>${esc(a.nama)}</strong></td>
            <td>${a.pinjaman_aktif ? `<span class="label-status s-dipinjam">${a.pinjaman_aktif} buku</span>` : `<span class="kecil">–</span>`}</td>
            <td><div class="aksi-baris">
              <button class="tombol kecil" data-aksi="ubah-anggota" data-id="${esc(a.id)}">Ubah</button>
              <button class="tombol kecil bahaya" data-aksi="hapus-anggota" data-id="${esc(a.id)}">Hapus</button>
            </div></td></tr>`).join("")}</tbody></table></div>`
        : `<div class="kosong">${app.keadaan.anggota.length ? "Tidak ada anggota yang cocok." : "(kosong)"}</div>`}
      </div>`;
    },
  },

  ebook: {
    label: "Riwayat Akses E-Book", eyebrow: "Menu Petugas", judul: () => "Riwayat Akses E-Book",
    aksi: () => "",
    isi() {
      const ebook = app.keadaan.buku.filter((b) => b.dapat_diakses);
      return `<div class="panel">
        <div class="panel-kepala"><h2>E-book</h2></div>
        ${ebook.length ? `<div class="tabel-wadah"><table>
          <thead><tr><th>Judul</th><th>ISBN</th><th>File</th><th>Jumlah akses</th><th></th></tr></thead>
          <tbody>${ebook.map((b) => `<tr>
            <td class="judul-buku"><strong>${esc(b.judul)}</strong><span>${esc(b.penulis)}</span></td>
            <td class="mono">${esc(b.isbn)}</td>
            <td class="mono">${esc(b.file_pdf)}</td>
            <td>${b.jumlah_akses}x</td>
            <td><button class="tombol kecil" data-aksi="log-akses" data-isbn="${esc(b.isbn)}">Lihat riwayat</button></td>
          </tr>`).join("")}</tbody></table></div>`
        : `<div class="kosong">Belum ada e-book di katalog.</div>`}
      </div>`;
    },
  },

  riwayat: {
    label: "Riwayat Peminjaman", eyebrow: "Menu Petugas", judul: () => "Riwayat Peminjaman",
    lencana: () => app.keadaan.riwayat.length,
    aksi: () => "",
    isi() { return tabelRiwayat(app.keadaan.riwayat, true); },
  },
};

function tabelRiwayat(daftar, tampilAnggota) {
  return `<div class="panel">
    <div class="panel-kepala"><h2>Transaksi</h2></div>
    ${daftar.length ? `<div class="tabel-wadah"><table>
      <thead><tr><th>No</th><th>Buku</th>${tampilAnggota ? "<th>Anggota</th>" : ""}<th>Tanggal pinjam</th><th>Tanggal kembali</th><th>Status</th></tr></thead>
      <tbody>${daftar.map((r) => `<tr>
        <td class="mono">${r.no}</td>
        <td class="judul-buku"><strong>${esc(r.judul)}</strong><span class="mono">${esc(r.isbn)}</span></td>
        ${tampilAnggota ? `<td>${esc(r.anggota)}<span class="ket-peminjam mono">${esc(r.id_anggota)}</span></td>` : ""}
        <td>${esc(r.tanggal_pinjam)}</td>
        <td>${r.tanggal_kembali ? esc(r.tanggal_kembali) : `<span class="kecil">belum kembali</span>`}</td>
        <td>${r.aktif ? `<span class="label-status s-dipinjam">Dipinjam</span>` : `<span class="label-status s-selesai">Selesai</span>`}</td>
      </tr>`).join("")}</tbody></table></div>`
    : `<div class="kosong">(belum ada transaksi)</div>`}
  </div>`;
}

// =====================================================================
//  HALAMAN ANGGOTA
// =====================================================================
const halamanAnggota = {
  katalog: {
    label: "Daftar Buku", eyebrow: () => `Menu Anggota · ${app.sesi.id}`, judul: () => "Katalog Buku",
    lencana: () => app.keadaan.buku.length,
    aksi: () => "",
    isi() {
      const daftar = bukuTersaring();
      return `<div class="panel">
        <div class="panel-kepala"><h2>Pilih buku</h2>${alatCari("Cari judul, penulis, atau ISBN…")}</div>
        ${daftar.length ? `<div class="grid-buku">${daftar.map(kartuBuku).join("")}</div>`
        : `<div class="kosong">${app.keadaan.buku.length ? "Tidak ada buku yang cocok." : "(kosong)"}</div>`}
      </div>`;
    },
  },
  pinjaman: {
    label: "Pinjaman Saya", eyebrow: () => `Menu Anggota · ${app.sesi.id}`, judul: () => "Pinjaman Saya",
    lencana: () => app.keadaan.riwayat.filter((r) => r.aktif && r.id_anggota === app.sesi.id).length,
    aksi: () => "",
    isi() {
      const milik = app.keadaan.riwayat.filter((r) => r.id_anggota === app.sesi.id);
      const aktif = milik.filter((r) => r.aktif);
      return `
        <div class="panel">
          <div class="panel-kepala"><h2>Sedang dipinjam</h2></div>
          ${aktif.length ? `<div class="tabel-wadah"><table>
            <thead><tr><th>Buku</th><th>Tanggal pinjam</th><th></th></tr></thead>
            <tbody>${aktif.map((r) => `<tr>
              <td class="judul-buku"><strong>${esc(r.judul)}</strong><span class="mono">${esc(r.isbn)}</span></td>
              <td>${esc(r.tanggal_pinjam)}</td>
              <td><button class="tombol kecil utama" data-aksi="kembalikan" data-isbn="${esc(r.isbn)}">Kembalikan</button></td>
            </tr>`).join("")}</tbody></table></div>`
          : `<div class="kosong">Anda tidak sedang meminjam buku.</div>`}
        </div>
        ${tabelRiwayat(milik, false).replace("<h2>Transaksi</h2>", "<h2>Riwayat saya</h2>")}`;
    },
  },
};

function kartuBuku(b) {
  const milikSaya = b.peminjam && b.peminjam.id === app.sesi.id;
  let tombol;
  if (b.dapat_diakses) {
    tombol = `<button class="tombol kecil utama" data-aksi="akses" data-isbn="${esc(b.isbn)}">Baca e-book</button>`;
  } else if (b.tersedia) {
    tombol = `<button class="tombol kecil utama" data-aksi="pinjam" data-isbn="${esc(b.isbn)}">Pinjam</button>`;
  } else if (milikSaya) {
    tombol = `<button class="tombol kecil" data-aksi="kembalikan" data-isbn="${esc(b.isbn)}">Kembalikan</button>`;
  } else {
    tombol = `<button class="tombol kecil" data-aksi="pinjam" data-isbn="${esc(b.isbn)}" title="Sedang dipinjam anggota lain">Pinjam</button>`;
  }
  return `<article class="kartu-buku">
    <div class="sampul ${b.dapat_diakses ? "ebook" : "fisik"}">
      <span class="jenis-sampul">${esc(b.jenis)}</span>
      <h3>${esc(b.judul)}</h3>
    </div>
    <div class="badan">
      <div class="meta">${esc(b.penulis)}<br><span class="mono">${esc(b.isbn)}</span></div>
      <div class="bawah">
        <span>${labelStatus(b)}${milikSaya ? `<span class="ket-peminjam">dipinjam oleh Anda</span>` : ""}</span>
        ${tombol}
      </div>
    </div>
  </article>`;
}

// =====================================================================
//  AKSI TOMBOL
// =====================================================================
const aksiTombol = {
  "tambah-fisik": () => modalForm({
    judul: "Tambah buku fisik", tombol: "Simpan", aksi: "tambah-buku", data: { jenis: "fisik" },
    field: [
      { nama: "judul", label: "Judul" },
      { nama: "penulis", label: "Penulis" },
      { nama: "isbn", label: "ISBN", placeholder: "contoh: 978-602-000-3" },
    ],
  }),
  "tambah-ebook": () => modalForm({
    judul: "Tambah e-book", tombol: "Simpan", aksi: "tambah-buku", data: { jenis: "ebook" },
    field: [
      { nama: "judul", label: "Judul" },
      { nama: "penulis", label: "Penulis" },
      { nama: "isbn", label: "ISBN", placeholder: "contoh: 978-602-000-4" },
      { nama: "file_pdf", label: "Nama file PDF", placeholder: "contoh: buku.pdf" },
    ],
  }),
  "ubah-buku": ({ isbn }) => {
    const b = app.keadaan.buku.find((x) => x.isbn === isbn);
    modalForm({
      judul: "Ubah data buku", tombol: "Simpan perubahan", aksi: "ubah-buku",
      field: [
        { nama: "isbn", label: "ISBN", nilai: b.isbn, readonly: true, petunjuk: "ISBN tidak dapat diubah." },
        { nama: "judul", label: "Judul baru", nilai: b.judul, petunjuk: "Kosongkan jika tidak diubah." },
        { nama: "penulis", label: "Penulis baru", nilai: b.penulis, petunjuk: "Kosongkan jika tidak diubah." },
      ],
    });
  },
  "hapus-buku": ({ isbn }) => {
    const b = app.keadaan.buku.find((x) => x.isbn === isbn);
    modalKonfirmasi({ judul: "Hapus buku?", tombol: "Hapus buku", aksi: "hapus-buku", data: { isbn },
      pesan: `Buku <strong>${esc(b.judul)}</strong> (${esc(b.isbn)}) akan dihapus dari katalog.` });
  },
  "log-akses": async ({ isbn }) => {
    const r = await fetch("/api/log-akses?isbn=" + encodeURIComponent(isbn));
    const d = await r.json();
    if (!r.ok) return toast(d.galat, true);
    bukaModal(`Riwayat akses`, `
      <p class="kecil" style="margin-top:0">E-book <strong>${esc(d.judul)}</strong></p>
      ${d.log.length ? `<ul class="daftar-log">${d.log.map((l) => `
        <li><span><strong>${esc(l.nama)}</strong> <span class="mono">${esc(l.id)}</span></span><span class="kecil">${esc(l.tanggal)}</span></li>`).join("")}</ul>`
      : `<div class="kosong">(belum ada yang mengakses)</div>`}
      <div class="modal-aksi"><button class="tombol" data-tutup>Tutup</button></div>`);
  },
  "tambah-anggota": () => modalForm({
    judul: "Daftarkan anggota baru", tombol: "Daftarkan", aksi: "tambah-anggota",
    field: [
      { nama: "id", label: "ID anggota", placeholder: "contoh: F1E125020" },
      { nama: "nama", label: "Nama" },
    ],
  }),
  "ubah-anggota": ({ id }) => {
    const a = app.keadaan.anggota.find((x) => x.id === id);
    modalForm({
      judul: "Ubah data anggota", tombol: "Simpan perubahan", aksi: "ubah-anggota",
      field: [
        { nama: "id", label: "ID anggota", nilai: a.id, readonly: true },
        { nama: "nama", label: "Nama baru", nilai: a.nama },
      ],
    });
  },
  "hapus-anggota": ({ id }) => {
    const a = app.keadaan.anggota.find((x) => x.id === id);
    modalKonfirmasi({ judul: "Hapus anggota?", tombol: "Hapus anggota", aksi: "hapus-anggota", data: { id },
      pesan: `Anggota <strong>${esc(a.nama)}</strong> (${esc(a.id)}) akan dihapus.` });
  },
  pinjam: async ({ isbn }) => {
    const h = await kirim("pinjam", { id_anggota: app.sesi.id, isbn });
    h.ok ? toast(h.pesan) : toast(h.galat, true);
    render();
  },
  kembalikan: async ({ isbn }) => {
    const h = await kirim("kembalikan", { id_anggota: app.sesi.id, isbn });
    h.ok ? toast(h.pesan) : toast(h.galat, true);
    render();
  },
  akses: async ({ isbn }) => {
    const h = await kirim("akses", { id_anggota: app.sesi.id, isbn });
    if (!h.ok) return toast(h.galat, true);
    render();
    bukaModal("Membuka e-book", `
      <div class="pdf-pratinjau">
        <div class="pdf-ikon">PDF</div>
        <h3 style="font-size:18px">${esc(h.judul)}</h3>
        <p class="mono" style="margin:6px 0 0">${esc(h.file_pdf)}</p>
      </div>
      <p class="kecil">${esc(h.pesan)} Akses ini tercatat di riwayat akses e-book.</p>
      <div class="modal-aksi"><button class="tombol utama" data-tutup>Selesai</button></div>`);
  },
};

// =====================================================================
//  RENDER
// =====================================================================
function daftarHalaman() { return app.sesi.peran === "petugas" ? halamanPetugas : halamanAnggota; }

function render() {
  if (!app.sesi) return;
  const hal = daftarHalaman();
  const h = hal[app.halaman];

  $("#menu").innerHTML = Object.entries(hal).map(([k, v]) => `
    <button class="${k === app.halaman ? "aktif" : ""}" data-ke="${k}">
      ${esc(v.label)}${v.lencana ? `<span class="lencana">${v.lencana()}</span>` : ""}
    </button>`).join("");

  const sebelumnya = app.jejak.length ? hal[app.jejak[app.jejak.length - 1]] : null;
  const tujuan = sebelumnya ? `Kembali ke ${sebelumnya.label}` : "Kembali ke halaman masuk";
  $("#btn-kembali").title = tujuan;                     // muncul saat kursor diarahkan ke ikon
  $("#btn-kembali").setAttribute("aria-label", tujuan); // dibacakan pembaca layar
  $("#eyebrow-halaman").textContent = typeof h.eyebrow === "function" ? h.eyebrow() : h.eyebrow;
  $("#judul-halaman").textContent = h.judul();
  $("#aksi-kepala").innerHTML = h.aksi();

  // simpan posisi kursor pencarian supaya mengetik tidak terganggu
  const aktif = document.activeElement && document.activeElement.id === "cari";
  const posisi = aktif ? document.activeElement.selectionStart : null;
  $("#isi-halaman").innerHTML = h.isi();
  if (aktif && $("#cari")) { $("#cari").focus(); $("#cari").setSelectionRange(posisi, posisi); }
}

function pindahHalaman(k) {
  if (k === app.halaman) return;
  app.jejak.push(app.halaman);
  app.halaman = k; app.cari = ""; app.filterJenis = "semua";
  render();
  window.scrollTo(0, 0);
}

function masuk(sesi) {
  app.sesi = sesi;
  app.halaman = sesi.peran === "petugas" ? "ringkasan" : "katalog";
  app.jejak = [];
  app.cari = ""; app.filterJenis = "semua";
  const nama = sesi.peran === "petugas" ? app.keadaan.petugas.nama : sesi.nama;
  $("#nama-pengguna").textContent = nama;
  $("#peran-pengguna").textContent = sesi.peran === "petugas" ? `Petugas · ${app.keadaan.petugas.id}` : `Anggota · ${sesi.id}`;
  $("#avatar").textContent = (nama || "?").trim().charAt(0).toUpperCase();
  $("#layar-masuk").hidden = true;
  $("#layar-aplikasi").hidden = false;
  render();
}

// Tombol Kembali: ke halaman sebelumnya; bila tidak ada lagi, kembali ke halaman masuk.
function kembali() {
  if (!$("#modal").hidden) return tutupModal();
  if (app.jejak.length === 0) return keluar();
  app.halaman = app.jejak.pop();
  app.cari = ""; app.filterJenis = "semua";
  render();
  window.scrollTo(0, 0);
}

async function keluar() {
  app.jejak = [];
  app.sesi = null;
  await ambilKeadaan();
  $("#input-id-anggota").value = "";
  $("#input-id-petugas").value = "";
  $("#input-sandi-anggota").value = "";
  $("#input-sandi-petugas").value = "";
  $("#layar-aplikasi").hidden = true;
  $("#layar-masuk").hidden = false;
}


// =====================================================================
//  EVENT
// =====================================================================
document.addEventListener("click", (e) => {
  const t = e.target.closest("[data-ke],[data-aksi],[data-tutup]");
  if (!t) return;
  if (t.dataset.ke) return pindahHalaman(t.dataset.ke);
  if (t.hasAttribute("data-tutup")) return tutupModal();
  if (t.dataset.aksi && aksiTombol[t.dataset.aksi]) aksiTombol[t.dataset.aksi](t.dataset);
});

document.addEventListener("input", (e) => {
  if (e.target.id === "cari") { app.cari = e.target.value; render(); }
});
document.addEventListener("change", (e) => {
  if (e.target.id === "filter-jenis") { app.filterJenis = e.target.value; render(); }
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("#modal").hidden) tutupModal(); });
$("#modal").addEventListener("click", (e) => { if (e.target.id === "modal") tutupModal(); });
$("#modal-tutup").addEventListener("click", tutupModal);

$("#form-masuk-petugas").addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = $("#input-id-petugas").value.trim();
  const kata_sandi = $("#input-sandi-petugas").value;
  if (!id || !kata_sandi) return toast("ID dan password tidak boleh kosong.", true);
  const h = await kirim("login-petugas", { id, kata_sandi });
  $("#input-sandi-petugas").value = "";
  if (!h.ok) return toast(h.galat, true);
  masuk({ peran: "petugas" });
});
$("#btn-keluar").addEventListener("click", keluar);
$("#btn-ganti-sandi").addEventListener("click", () => {
  if (!app.sesi) return;
  modalForm({
    judul: "Ganti password", tombol: "Simpan password", aksi: "ganti-sandi",
    data: { peran: app.sesi.peran, id: app.sesi.id || "" },
    field: [
      { nama: "sandi_lama", label: "Password lama", tipe: "password" },
      { nama: "sandi_baru", label: "Password baru", tipe: "password", petunjuk: "Minimal 4 karakter." },
      { nama: "konfirmasi", label: "Ulangi password baru", tipe: "password" },
    ],
  });
});
$("#btn-kembali").addEventListener("click", kembali);
$("#form-masuk-anggota").addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = $("#input-id-anggota").value.trim();
  const kata_sandi = $("#input-sandi-anggota").value;
  if (!id || !kata_sandi) return toast("ID dan password tidak boleh kosong.", true);
  const h = await kirim("login-anggota", { id, kata_sandi });
  $("#input-sandi-anggota").value = "";
  if (!h.ok) return toast(h.galat, true);
  masuk({ peran: "anggota", id: h.anggota.id, nama: h.anggota.nama });
});

(async function mulai() {
  await ambilKeadaan();
})();
