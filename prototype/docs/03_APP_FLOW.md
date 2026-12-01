# 03 — App Flow Document

**Produk:** KehatiCarbon GeoMRV · **Versi:** 1.0 (1 Des 2026) · **Turunan dari:** `01_PRD.md`, `02_TRD.md`
**Isi:** peta situs, navigasi, alur per peran, mesin status, perilaku layar (kosong/memuat/galat), dan jalur demo juri.

---

## 1. Peta situs

```
/login                         Masuk (akun demo per peran)
/                              → redirect ke /siting
(main)
├─ Di mana membor?
│  ├─ /siting                  ★ HERO · Smart Siting
│  │    └─ /siting/runs/[id]   hasil run yang bisa dibagikan (URL)
│  └─ /baseline                Peta Karbon & gerbang validasi
├─ Apa dampaknya?
│  ├─ /ledger                  Buku Karbon Sumur
│  │    └─ /ledger/[wellId]    detail sumur
│  └─ /economics               Simulasi Ekonomi
├─ Apakah kita patuh?
│  ├─ /watch                   Footprint Watch (alert & insiden)
│  └─ /restoration             Restorasi MRV & kesiapan offset
│       └─ /restoration/[siteId]
├─ Bisakah dipercaya?
│  ├─ /retro                   Retrospektif Fase 0
│  └─ /trust                   Cek Data
└─ /tasks                      Tugas saya / semua
```

**Navigasi desktop:** sidebar kiri 248 px yang bisa dilipat, dikelompokkan dengan empat pertanyaan di atas (pola grup caliber). Bagian bawah sidebar berisi akun + pengalih peran, toggle ID/EN, dan chip AOI aktif.
**Header:** judul halaman (pertanyaan), pemilih AOI (`bjn` / `blr`), dan chip "Data demo" yang membuka penjelasan label.
**HP (< 768 px):** bottom nav 4 tab: **Siting** (mode lihat + setujui), **Tugas**, **Watch**, **Lainnya**. Di HP, peta tetap tampil dan slider ada di sheet bawah.

## 2. Status global dan URL

- AOI aktif disimpan di search param `?aoi=bjn` dan cookie `kc_aoi`. Semua halaman membacanya.
- Run siting memiliki URL `/siting/runs/[id]`, sehingga juri dan verifikator bisa membuka hasil yang sama.
- Bahasa disimpan di cookie `kc_lang` (default `id`).
- Peta mengingat kamera per AOI selama sesi (state lokal).

## 3. Alur per peran

### 3.1 Perencana Sumur — "pilih lokasi" (jalur utama)

1. Masuk → `/siting`. AOI default `bjn`. Target demo pertama (`T-01`) sudah terpilih.
2. Panel kiri **Kontrol**: target (dropdown target demo, atau "Taruh target di peta"), radius jangkauan, luas *pad*, harga karbon, dan sakelar hitung LSD/hutan.
3. **Jalankan** → state *memuat* (skeleton kartu, peta meredup, teks "Menghitung kandidat lokasi…"). Hasil muncul ≤ 3 detik.
4. Hasil:
   - Headline kalimat.
   - 4 kartu opsi (Konvensional, A, B, C) dengan Δ terhadap konvensional.
   - Peta menampilkan *pad* + jalan tiap opsi dengan warna opsi.
   - Batang komponen biaya bertumpuk.
5. Klik kartu → opsi tersorot di peta. Panel **Lihat perhitungan** menampilkan komponen Rp, luas per kelas karbon, dan alasan kandidat gugur.
6. **Ajukan lokasi A** (A = termurah; label tetap K/A/B/C, TRD §6.2) → dialog catatan → proposal `land_review` dibuat. Toast: "Diajukan ke Lahan & Perizinan". Tugas muncul di papan peran Lahan.
7. (P1) **Ringkasan AI** dan **Unduh paket bukti** (GeoJSON + CSV).

### 3.2 Lahan & Perizinan — "bisa dibebaskan?"

1. `/tasks` → kartu "Tinjau lokasi A · target T-01 · tenggat 3 hari lagi".
2. Kartu membuka `/siting/runs/[id]?option=1` dalam mode tinjauan. Peta menampilkan zona hutan/LSD/permukiman dan *pad* opsi.
3. Aksi: **Teruskan ke HSSE** atau **Kembalikan ke perencana** (catatan wajib).

### 3.3 HSSE — "lingkungan aman?" dan "ada pelanggaran?"

- **Proposal:** tinjau dampak biodiversitas dan karbon, lalu **Teruskan ke Manajer** atau **Kembalikan**.
- **Footprint Watch:**
  1. `/watch` → daftar alert diurutkan menurut severity, lalu sisa hari triase.
  2. Klik alert → peta zoom ke poligon alert + izin.
  3. Aksi: **Konfirmasi pelanggaran** → insiden, atau **Tandai positif palsu** (alasan wajib) → selesai.
  4. Insiden → **Tandai selesai** setelah tindakan dicatat.
  5. Tombol **Simulasikan pelanggaran** (berlabel Demo) di header halaman.
- **Restorasi:** `/restoration/[siteId]` → **Catat monitoring** (form: tanggal, metode drone/plot, kerapatan, % tumbuh, unggah CSV/foto) → hasil lolos/gagal langsung tampil → situs `passed` atau `failed`.

### 3.4 Manajer Keberlanjutan — "setujui dan pahami angkanya"

1. `/tasks` → "Setujui lokasi A".
2. Ringkasan: Δ tCO₂, Δ Rp, utang karbon sumur, dan payback.
3. **Setujui** → sumur dibuat di Ledger dengan status `planned`. Atau **Tolak** dengan alasan.
4. `/economics` → pilih preset, geser slider → **Buat memo** (AI) → salin/unduh.

### 3.5 Verifikator — "audit"

- Akses baca saja ke semua halaman. Tombol aksi disembunyikan, diganti label "Hanya baca".
- `/trust`: gerbang validasi, register asumsi, sumber data, kelas karbon, dan jebakan data Kehati.
- `/retro`: rekonstruksi ilustratif.
- Log aktivitas di setiap detail (proposal, alert, situs restorasi).
- **Verifikasi** situs restorasi rekening sukarela yang `passed`: satu-satunya aksi tulis verifikator.

## 4. Mesin status

### 4.1 Proposal lokasi

```
draft ──ajukan(perencana)──► land_review ──teruskan(lahan)──► hsse_review ──teruskan(hsse)──► mgmt_review
  ▲                              │                               │                              │
  └──────kembalikan(lahan)───────┘◄─────kembalikan(hsse)─────────┘     setujui(manajer) ────────┼──► approved ──► well(planned)
                                                                        tolak(manajer) ──────────┴──► rejected
```

`POST /proposals` langsung membuat proposal di `land_review` (setara draft → ajukan). `draft` hanya muncul lagi saat dikembalikan, dan perencana bisa mengajukan ulang.

| Dari | Ke | Peran | Catatan wajib |
|---|---|---|---|
| draft | land_review | perencana | tidak |
| land_review | hsse_review | lahan | tidak |
| land_review | draft | lahan | ya |
| hsse_review | mgmt_review | hsse | tidak |
| hsse_review | draft | hsse | ya |
| mgmt_review | approved | manajer | tidak |
| mgmt_review | rejected | manajer | ya |

Transisi lain menghasilkan 409. Setiap transisi menulis `app.activity`, menutup tugas lama, dan membuka tugas peran berikutnya.

### 4.2 Sumur

`planned → drilling → completed → restored`, diubah oleh perencana atau manajer. Saat masuk `drilling`, API membuat poligon izin demo (TRD §5.4) supaya Footprint Watch punya batas.

### 4.3 Alert Footprint Watch

`new → triaged → confirmed → resolved`, serta `new|triaged → false_positive`. Peran tulis: HSSE. Tenggat triase: 7 hari (`pelanggaran`) dan 14 hari (`perlu_cek`). Severity `pantau` tidak membuat tugas.

### 4.4 Situs restorasi

`planned → planted → monitoring → passed | failed`, lalu `passed → verified` (verifikator, hanya rekening sukarela).

- **Siap offset** = sukarela dan `verified` (Σ P5).
- **Rekening wajib** yang `passed` dan tertaut sumur mengurangi utang karbon sumur itu di Ledger (P50). Rekening ini **tidak pernah** masuk siap offset: tombolnya tidak ada, dan API menolak dengan 409.
- Rekening sukarela tidak mengurangi utang sumur, sehingga tidak ada hitung ganda (TRD §6.6).

## 5. Perilaku layar

| Keadaan | Aturan |
|---|---|
| Memuat | Skeleton seukuran isi akhir. Peta tetap interaktif. Teks menyebut apa yang dihitung |
| Kosong | Kalimat + aksi. Contoh `/watch`: "Belum ada pembukaan lahan di luar izin pada 60 hari terakhir." + [Simulasikan pelanggaran (Demo)] |
| Tidak ada lokasi sah | "Tidak ada lokasi sah dalam 1.500 m. 2.400 kandidat gugur: 1.900 permukiman, 500 lereng > 15°." + tombol "+500 m" |
| Sudah optimal | "Lokasi konvensional sudah yang termurah untuk target ini." (status Aman) |
| Galat API | Banner dengan kalimat dari `error.message_id/en` + tombol coba lagi. Galat tidak boleh menghapus hasil terakhir |
| AI gagal / tanpa key | Teks template tampil dengan chip "Ditulis dari template" (bukan galat) |
| Peran tanpa hak | Tombol aksi disembunyikan. Bila tetap dipanggil, API 403 → toast "Aksi ini milik peran X" |
| Sesi habis | Redirect ke `/login?next=...` |

## 6. Jalur demo juri (5 menit, layar dirancang mengikuti ini)

**Persiapan:**
1. Admin menekan **Reset demo** 10 menit sebelum tampil.
2. Login sebagai **Raka (Perencana)**, AOI `bjn`, bahasa ID.
3. Atur zoom 100% dan layar 1920×1080.

| Waktu | Halaman | Lakukan | Ucapkan (inti) |
|---|---|---|---|
| 0:00–0:30 | `/siting` | Tunjuk headline + peta | "Dekarbonisasi pengeboran biasanya mulai di rig. Kami mulai satu langkah lebih awal: di mana *pad* dibangun." |
| 0:30–1:30 | `/siting` | **Jalankan** target T-01 → tunjuk kartu K (konvensional) vs A (termurah) | "Lokasi konvensional membuka X ha sawah LSD, dan utang karbon sumurnya Y tCO₂. Lokasi A memangkas Z% tanpa menyentuh LSD, masih dalam jangkauan pengeboran berarah." |
| 1:30–2:00 | `/siting` | Geser harga karbon 80.000 → 208.600 → **Jalankan** → urutan/angka berubah | "Karbon, izin, dan biodiversitas sudah dalam Rupiah, jadi bisa dibandingkan langsung." |
| 2:00–2:30 | `/siting` → `/tasks` | **Ajukan lokasi A** (toast: ke Lahan). Ganti peran ke Laras → `/tasks` → **Setujui** proposal T-02 yang sudah melewati Lahan dan HSSE (seed demo) | "Usulan barusan sekarang antre di Lahan, lalu HSSE. Yang ini sudah lolos keduanya, jadi Manajer menyetujui. Keputusan lintas fungsi tercatat: inilah *One Alliance*." |
| 2:30–3:15 | `/ledger/[id]` | Buka sumur T-02-A yang baru disetujui → utang karbon lahan vs solar, lalu restorasi 3:1 | "Karbon lahan berlipat kali dari solar rig. Dengan restorasi 3:1 di bank Kehati, utang lunas dalam beberapa tahun." |
| 3:15–3:45 | `/watch?aoi=blr` | **Simulasikan pelanggaran** pada sumur di tepi hutan jati → alert Pelanggaran + eksposur PNBP 10× | "Pembukaan di luar izin terdeteksi dari Sentinel-1, dengan target ≤ 12 hari." |
| 3:45–4:30 | `/economics` | Preset PHE dasar: NPV Rp17,3 M, impas ±33 sumur → tornado | "Dari PNBP dan rehabilitasi saja, tanpa kredit karbon." |
| 4:30–5:00 | `/trust` | Kartu jebakan Kehati 29× + gerbang validasi | "Kami juga menunjukkan kenapa gerbang validasi wajib: valuasi manual meleset 29 kali." |

Persiapan penting: X, Y, dan Z diisi dari hasil run produksi T-01 setelah data final (Task 5.4), **bukan** dari paper. Angka demo AOI nyata akan berbeda dengan studi kasus ilustratif paper, dan naskah harus menyebut "pada data demo ini".

Cadangan bila waktu tersisa: `/retro` (rekonstruksi ilustratif) dan `/restoration` (offset dari batas bawah, rekening sukarela saja).
Uji E2E Playwright `web/tests/e2e/demo-path.spec.ts` menjalankan jalur ini persis.
