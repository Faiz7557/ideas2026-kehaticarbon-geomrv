# 04 — Design Brief

**Produk:** KehatiCarbon GeoMRV · **Versi:** 1.0 (1 Des 2026) · **Turunan dari:** `01_PRD.md`, `03_APP_FLOW.md`, `00_BLUEPRINT_CALIBER.md` §3
**Untuk:** eksekutor UI (Sonnet 5.5 Medium). Saat membangun grafik, eksekutor memuat skill `dataviz`. Saat memoles UI, eksekutor memuat skill `frontend-design` / `make-interfaces-feel-better`. Aturan di dokumen ini tetap menang.

---

## 1. Karakter

**"Peta kerja seorang insinyur, dengan bingkai lanskap."**

- **Tenang, presisi, jujur.** Setiap angka punya asal yang terlihat. Ketidakpastian ditampilkan, tidak disembunyikan.
- **Peta adalah panggung.** Di halaman Siting dan Baseline, peta memakai ≥ 60% lebar layar. Panel kontrol dan hasil mengapit peta.
- **Hijau hanya di bingkai** (keputusan pemilik 1 Des 2026, spec `docs/superpowers/specs/2026-12-01-nuansa-kontur-design.md`): sidebar `--chrome`, panel lanskap di login (citra Sentinel-2 + kontur Copernicus DEM milik sendiri), dan tekstur kontur tipis di header (≥ 1280 px, kolom terpisah dari teks). Hijau **tidak pernah** dipakai untuk data, status, opsi siting, atau grafik, dan tidak menyiratkan klaim lingkungan baru.
- **Hindari:** estetika "greenwashing" (daun, gradien hijau besar, foto hutan stok, ikon bumi/daur ulang), dashboard gelap ala sci-fi, ikon dekoratif, dan animasi hiasan. Pelajaran caliber: tema terang, kontras tinggi.

## 2. Prinsip tata letak (wajib, dari caliber)

1. **Judul halaman = pertanyaan.** Lihat daftar di App Flow §1.
2. **Kalimat → angka → model.** Section pertama setiap halaman adalah headline kalimat yang dibangkitkan dari template. KPI menyusul (**maks. 4**). Rumus dan parameter ada di panel **"Lihat perhitungan"** yang tertutup secara default.
3. **Kata kerja, bukan skor.** Tombol utama selalu menamai aksi: "Ajukan lokasi A", "Teruskan ke HSSE", "Konfirmasi pelanggaran".
4. **Setiap angka bisa diklik.** Contoh: klik "0,8 ha LSD" menyorot poligon LSD yang tersentuh, dan klik "3 alert" membuka daftar yang terfilter.
5. **Tag asal di setiap angka utama** (§4).
6. **Tanggal selalu dengan sisa hari:** "Triase sebelum 12 Des · 5 hari lagi".
7. **Satu tombol utama per kartu.** Aksi lain berupa tautan atau menu.

## 3. Bahasa status (satu untuk seluruh app)

Status selalu **warna + ikon (lucide) + kata**, tidak pernah hanya warna.

| Status | Kata ID / EN | Warna (token) | Ikon | Dipakai di |
|---|---|---|---|---|
| Pelanggaran / Gagal | Pelanggaran · Gagal / Breach · Failed | `--act` #C8372D | `octagon-alert` / `circle-x` | Alert di luar izin di kawasan hutan; restorasi gagal |
| Perlu cek | Perlu cek / Check | `--plan` #B86E00 | `triangle-alert` | Alert di luar izin non-hutan; tenggat ≤ 3 hari |
| Pantau | Pantau / Watch | `--watch` #2F62C9 | `eye` | Alert di dalam izin; sumur `drilling` |
| Aman / Lolos | Aman · Lolos / OK · Passed | `--ok` #1E7F4C | `circle-check` | Lokasi sudah optimal; restorasi lolos |
| Terverifikasi | Terverifikasi / Verified | `--verified` #0B6F64 | `badge-check` | Restorasi sukarela diverifikasi |
| Menunggu | Menunggu / Pending | `--idle` #6B6E76 | `clock-3` | Tugas belum disentuh; monitoring belum ada |

Warna interaktif (tombol, tautan, tab aktif) memakai **ink/navy**, bukan biru, supaya biru tetap berarti *Pantau*.

## 4. Tag asal angka

| Tag | Arti | Gaya |
|---|---|---|
| **Fakta** | Dari data publik atau regulasi bersumber | Teks ink-3, garis tepi tipis, tanpa ikon |
| **Estimasi** | Keluaran model/engine (AGB, indeks biodiversitas, eksposur PNBP) | Prefiks "≈", warna `--watch-ink` |
| **Asumsi** | Parameter yang bisa digeser dan belum bersumber penuh | Huruf "A" dalam lingkaran, warna `--plan-ink`, tooltip ke register asumsi |
| **Demo** | Data dibangkitkan (LSD, izin, target, simulasi) | Latar arsiran diagonal abu; **di peta poligon Demo selalu diarsir** |

Tag berupa komponen `<Provenance kind="..."/>` dan wajib menempel ke setiap StatTile, kolom tabel angka, dan legenda lapisan.

## 5. Token visual

```css
:root {
  --ground:#F6F5F1; --panel:#FFFFFF; --panel-2:#FAF9F6; --rail:#ECE9E2;
  --line:rgb(24 26 28 / .08); --line-2:rgb(24 26 28 / .16);
  --ink:#17191C; --ink-2:#46484D; --ink-3:#6E7076; --ink-4:#A2A4AA;
  --accent:#0E5A63;            /* petrol teal: merek, fokus, opsi terpilih */
  --accent-soft:#DDEEEF;
  --act:#C8372D;  --act-soft:#FBEAE7;  --act-ink:#9E2A22;
  --plan:#B86E00; --plan-soft:#FCF1DC; --plan-ink:#7F4C00;
  --watch:#2F62C9;--watch-soft:#E8EEFB;--watch-ink:#234C9E;
  --ok:#1E7F4C;   --ok-soft:#E2F2E9;   --ok-ink:#155E38;
  --verified:#0B6F64; --verified-soft:#DDF1EE;
  --idle:#6B6E76; --idle-soft:#EEECE8;
  /* opsi siting (kategorikal, aman buta warna, tidak bentrok status) */
  /* bingkai Kontur: hanya sidebar, login, header; tidak untuk data */
  --chrome:#EEF3EE; --chrome-ink:#1D5C3C; --chrome-line:rgb(29 92 60 / .10);
  --opt-0:#5A5D63;  /* Konvensional: abu tua, garis putus */
  --opt-a:#4B3FC1;  /* A: indigo */
  --opt-b:#0E8A9A;  /* B: sian tua */
  --opt-c:#A14A8C;  /* C: magenta redup */
}
```

- **Radius:** kartu 14 px, kontrol 10 px, chip 999 px.
- **Bayangan:** `0 1px 2px rgb(24 26 28 / .05)`. Panel melayang di atas peta memakai `0 12px 32px -12px rgb(24 26 28 / .28)`.
- **Spasi:** skala 4 px. Kartu memakai padding 16/20 px.
- **Validasi kontras:** eksekutor menjalankan validator kontras dari skill `dataviz` atau `better-colors`. Semua pasangan teks/latar ≥ 4,5:1, dan elemen grafik ≥ 3:1 terhadap `--panel`.

### 5.1 Tipografi

| Peran | Font | Ukuran/tinggi baris | Bobot |
|---|---|---|---|
| Pertanyaan halaman | Plus Jakarta Sans | 24/32 | 650 |
| Headline kalimat | Plus Jakarta Sans | 19/28 | 500, angka dalam kalimat 650 |
| Nilai KPI | Plus Jakarta Sans, `font-variant-numeric: tabular-nums` | 30/36 | 650 |
| Isi | Plus Jakarta Sans | 14/22 | 400 |
| Kecil / label | Plus Jakarta Sans | 12/16 | 500 |
| ID, koordinat, kode | JetBrains Mono | 12/16 | 400 |

### 5.2 Kartografi

| Lapisan | Simbolisasi |
|---|---|
| Basemap | OpenFreeMap Positron (terang, netral). Toggle ke RGB Sentinel-2 milik sendiri |
| Stok karbon (tC/ha) | Sekuensial krem → hijau tua (`#F5F1E3 → #1D5C3C`), 7 kelas pada nilai FRL. Legenda menyebut nama kelas, bukan hanya angka |
| Biaya (Rp/ha) | Sekuensial krem → plum (`#F7F0E8 → #4A2470`), skala log, legenda "Rp/ha" |
| Ketidakpastian AGB (lebar P5–P95) | Sekuensial abu. Pola: "makin gelap makin tidak pasti" |
| Kawasan hutan | Garis hijau tua putus 1,5 px, tanpa isi |
| LSD (Demo) | Isi arsiran amber 25% + garis amber 1 px |
| Permukiman / kendala | Isi abu 35%, tanpa interaksi |
| Izin PPKH/KKPR (Demo) | Garis ink putus 2 px |
| Alert | Isi `--act` 45% + garis `--act` 2 px; `perlu_cek` memakai `--plan` |
| *Pad* opsi | Isi warna opsi 30% + garis 2 px; opsi terpilih garis 3 px + halo putih |
| Jalan opsi | Garis 3 px warna opsi dengan casing putih 5 px; Konvensional putus-putus |
| Target sumur | Lingkaran ink 10 px + cincin radius jangkauan (garis tipis putus) |

Atribusi wajib di pojok peta: © OpenStreetMap, ESA WorldCover, Copernicus Sentinel, OpenFreeMap.

## 6. Wireframe kunci

Angka di wireframe hanya **placeholder tata letak**. Angka di UI selalu dari API.

### 6.1 `/siting` (desktop ≥ 1280 px)

```
┌ sidebar ┬──────────────────────────────────────────────────────────────────────────────┐
│ ◉ Kehati│ Di mana sumur ini paling murah dibor, setelah karbon dan izin dihitung?   [AOI ▾]│
│  Carbon │ Lokasi A memangkas 48% utang karbon sumur dan Rp1,4 miliar dibanding lokasi      │
│         │ konvensional, tanpa menyentuh LSD.                                   [Demo data] │
│ Di mana ├──────────────┬────────────────────────────────────────────┬──────────────────┤
│  membor?│ KONTROL      │                                            │ OPSI             │
│ ★Siting │ Target  T-01▾│                 P E T A                    │ ┌Konvensional──┐ │
│  Peta   │ Jangkauan    │      (pad + jalan tiap opsi, zona,         │ │ 4,0 ha · LSD │ │
│  karbon │ ──●── 1.500 m│       cincin jangkauan, legenda)           │ │ 1.261 tCO₂ … │ │
│ Dampak  │ Luas pad     │                                            │ └──────────────┘ │
│  Ledger │ ──●── 2,5 ha │                                            │ ┌A  ★ termurah─┐ │
│  Ekonomi│ Harga karbon │                                            │ │−61% tCO₂     │ │
│ Patuh   │ ──●── Rp80rb │                                            │ │−Rp1,4 M  [Aj-│ │
│  Watch  │ [✓] LSD [✓]  │                                            │ │ ukan lokasi A]│ │
│  Restor.│   Hutan      │                                            │ └──────────────┘ │
│ Percaya │ [ Jalankan ] │                                            │  B …   C …       │
│  Retro  │              │                                            │                  │
│  Cek    │              │                                            │ Komponen biaya   │
│ Tugas   │              │                                            │ ▇▇▇▅▅▂ per opsi  │
│ ─────── │              │                                            │ ▸ Lihat perhitung│
│ Raka ▾  │              │                                            │ ▸ Ringkasan AI   │
└─────────┴──────────────┴────────────────────────────────────────────┴──────────────────┘
```

Kolom: kontrol 280 px · peta fleksibel · opsi 360 px. Pada 1024–1279 px, kontrol menjadi popover di atas peta. Pada < 768 px, peta penuh dengan sheet bawah berisi kartu opsi yang bisa digeser.

### 6.2 Kartu opsi

```
┌──────────────────────────────────────────────┐
│ ● A   ★ Termurah          ⓘ 1,2 km dari target│  ← warna opsi + label + jarak
│ −707 tCO₂ (−48%)      −Rp154 juta  ≈ Estimasi │  ← dua angka besar vs konvensional
│ Hutan 0,5 ha · LSD 0 ha · Jalan 840 m         │  ← satu baris fakta luas
│ ▇▇▇▇▅▅▂▂ PNBP · karbon · LSD · bio · konstruksi│  ← batang komponen bertumpuk
│ [ Ajukan lokasi A ]            Lihat di peta → │
└──────────────────────────────────────────────┘
```

### 6.3 `/ledger/[wellId]`

Susunannya: headline ("Sumur T-01-B berutang 768 tCO₂; dengan restorasi 3:1 di bank Kehati, lunas ±4 tahun") → 4 KPI (Karbon lahan · Solar rig · Total utang · Payback) → grafik area kumulatif (utang tetap vs serapan naik per tahun, garis potong = payback) → pilihan restorasi (segmented 1:1/3:1 · alami/tanam) → Lihat perhitungan (Persamaan 4 dengan angka terisi).

### 6.4 `/economics`

Susunannya: preset (4 tombol besar) → 4 KPI (Nilai kas/sumur · NPV kas · NPV kas+karbon · Titik impas) → tornado (batang horizontal; warna pasangan aman buta warna oranye `#D9822B` / biru `#2E6FB0` seperti Gambar 2 paper) → slider tertutup "Atur asumsi". Setiap slider punya kalimat arti dan tag.

## 7. Copy dan istilah

**Nada:** bahasa baku dan ringkas. Kalimat aktif, ≤ 20 kata. Tanpa jargon di luar "Lihat perhitungan".

| Internal | ID (UI) | EN (UI) |
|---|---|---|
| LCP / least-cost path | jalan akses termurah | cheapest access road |
| naive / rank 0 | lokasi konvensional | conventional site |
| `agb_p05` / P5 | batas bawah (paling konservatif) | lower bound (most conservative) |
| D_w | utang karbon sumur | well carbon debt |
| T | waktu lunas karbon | carbon payback time |
| `hard_constraint` | tidak boleh dibangun | no-build |
| `reach_m` | jangkauan pengeboran berarah | directional-drilling reach |
| `already_optimal` | lokasi konvensional sudah termurah | conventional site is already cheapest |
| validation gate | gerbang validasi | validation gate |
| `sukarela` / `wajib` | rekening sukarela / rekening wajib | voluntary / mandatory account |

**Format angka:** ditangani oleh `lib/format.ts` (TRD §9). Rupiah ID ditulis "Rp1,4 miliar"/"Rp154 juta", sedangkan EN ditulis "Rp 1.4 B"/"Rp 154 M". Rupiah ilustratif selalu diberi akhiran kecil "pada asumsi ini" (sesuai PRD §9).

**Dilarang di copy:** "akurat X%" sebelum gerbang lolos, "kredit karbon" untuk rekening wajib, "lokasi sumur PHE" untuk data Demo, dan "Taman Kehati Sukowati" (yang benar "program Kehati Sukowati").

## 8. Gerak dan interaksi

- Transisi 150–200 ms `cubic-bezier(.16,1,.3,1)`. Hanya untuk perubahan state (kartu terpilih, panel terbuka, peta *fly-to* ≤ 800 ms).
- Hasil siting baru: kartu muncul berurutan 40 ms per kartu. Peta *fit-bounds* ke semua opsi.
- Slider memicu hitung ulang dengan debounce 250 ms (economics) atau tombol eksplisit **Jalankan** (siting, karena ±3 detik).
- `prefers-reduced-motion`: matikan stagger dan *fly-to* (lompat langsung).

## 9. Aksesibilitas (minimum)

- Semua kontrol dapat dijangkau keyboard. Fokus terlihat (cincin 2 px `--accent`).
- Peta punya **alternatif tabel**: daftar opsi dan alert juga tersedia sebagai tabel yang bisa dibaca screen reader.
- Slider memakai Radix dengan `aria-valuetext` berupa kalimat ("1.500 meter").
- Target sentuh ≥ 44 px di HP. Teks angka utama ≥ 28 px di HP.
- Status tidak hanya warna (§3). Pola arsiran Demo juga punya label teks di legenda.

## 10. Checklist sebelum freeze (eksekutor Haiku menjalankan, orkestrator memutuskan)

- [ ] Setiap halaman dibuka dengan kalimat jawaban.
- [ ] Tidak ada "P5", "LCP", "AGB", "QRF", atau "R²" di luar "Lihat perhitungan" dan `/trust`.
- [ ] Setiap angka utama punya tag asal. Semua lapisan Demo diarsir.
- [ ] Maks. 4 KPI per halaman.
- [ ] Tes 5 detik: orang awam bisa menjawab "apa yang harus dilakukan?" di `/siting`.
- [ ] 375 px: tanpa scroll horizontal, tombol ≥ 44 px.
- [ ] Lighthouse Accessibility ≥ 90 di `/siting`, `/ledger/[id]`, `/economics`.
- [ ] Tidak ada elemen yang saling menimpa (legenda, atribusi, kontrol peta, tooltip).
- [ ] Tidak ada teks atau komponen terpotong; tidak ada kartu yang meregang jauh melewati isinya; setiap grafik ≥ 2 seri punya legenda.
- [ ] Harness `web/tests/e2e/qa-shots.spec.ts` dengan `QA_STRICT=1` lulus (laporan di `docs/qa_keterbacaan.md`).
