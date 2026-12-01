# 00 — Analisis Blueprint Dashboard Caliber (PartPulse / Sparekit) untuk KehatiCarbon GeoMRV

> Sumber: folder lokal `caliber-final/` (proyek lomba lain milik tim, **tidak** ikut di-push). Dokumen ini menyimpan pelajaran yang dipakai, supaya agen tidak perlu membuka folder itu.
> Disusun 1 Desember 2026 oleh orkestrator (Opus 5.5).

## 1. Apa itu caliber-final

Prototype final CALIBER 2026 (Case 3: Spare Part Intelligence). Produk: **Sparekit** (nama kerja awal PartPulse), dashboard yang memberi tahu pabrik suku cadang apa yang harus dibeli, dipindah, dikurangi, atau dilepas, dan kapan.

| Lapisan | Isi di caliber |
|---|---|
| Data | 6 file Excel SAP (dummy) |
| Pipeline offline | Python (`pipeline/build_db.py`): clean, forecast (LightGBM + Empirical Bayes), optimizer cost–risk, policy backtest, timeline replay → `partpulse.db` (SQLite) |
| API | Next.js 16 Route Handlers (`app/api/*`), baca SQLite read-only lewat `better-sqlite3` |
| Data tulis | SQLite kedua di `/tmp` (users, decisions, activity); hilang saat cold start dan dilabeli "demo session" |
| Web | Next.js 16 + React 19 + Tailwind v4 + Recharts + Radix + lucide + three.js (3D plant) |
| AI | OpenAI hanya sebagai **penulis**: angka dari engine, kalimat dari LLM, ada fallback template dan batas panggilan per jam |
| Mobile | PWA + aplikasi Flutter kecil (memakai API yang sama) |
| Halaman | Plant map (hero readiness), Forecast, What if, Stock, To do, Replay, Data check, Part detail, Machine detail |

## 2. Pelajaran proses (paling mahal harganya)

1. **Satu hero, satu kalimat.** Stress-test "court" 12 juri memvonis rencana awal *GUILTY 12–0* karena terlalu besar. Perbaikannya: satu hero (Shutdown Readiness), sedangkan modul lain menjadi "mesin" dan bukti di belakangnya. → KehatiCarbon: hero = **Smart Siting**.
2. **Skeleton live lebih awal.** Skeleton Next.js yang membaca DB live dimajukan ke jam ke-4. → KehatiCarbon: M0 harus deploy end-to-end (web → API → DB → PMTiles) di hari pertama, karena stack B tersebar di tiga penyedia gratis (Vercel, Render, Supabase).
3. **Kontrak skema dikunci di awal** supaya kerja paralel tidak saling menunggu. → `05_BACKEND_SCHEMA.md` dikunci sebelum M1.
4. **Stress test angka sebelum masuk deck/UI.** Ditemukan bug dedup (spend turun dari Rp3.144 M ke Rp1.634 M), bug `order_by_date`, dan leakage fitur. → Engine KehatiCarbon wajib lolos uji reproduksi Tabel III dan Tabel V paper.
5. **Daftar klaim boleh/dilarang.** Contohnya: tidak menulis "akan menang", tidak menyebut rupiah absolut tanpa "pada dataset ini", tidak memakai jadwal resmi yang tidak terverifikasi. → Dibawa ke Design Brief §7.
6. **Urutan potong bila telat** ditulis sebelum mulai. → Implementation Plan §Cut list.
7. **Naskah demo per orang, per detik**, dan layar dirancang mengikuti jalur demo itu. → App Flow §6.

## 3. Pelajaran UX (dipakai hampir apa adanya)

| # | Aturan caliber | Penerapan di KehatiCarbon |
|---|---|---|
| U1 | Judul halaman = pertanyaan | "Di mana sumur ini paling murah dibor, dihitung dengan karbon?" |
| U2 | Kalimat dulu, angka kedua, model terakhir ("Show the math" tertutup) | Headline otomatis dari template, lalu KPI, lalu panel "Lihat perhitungan" |
| U3 | Kata kerja, bukan skor | "Pilih lokasi A", bukan "skor 0,73" |
| U4 | Kamus terjemahan istilah model | `agb_p05` → "batas bawah (paling konservatif)"; LCP → "jalur termurah" |
| U5 | Status = warna + ikon + kata | Bahasa status baru (Design Brief §3) |
| U6 | Maksimal 4 KPI per halaman | Sama |
| U7 | Semua angka bisa diklik ke daftar/peta di baliknya | Klik Δha hutan → poligon tersorot di peta |
| U8 | Tag asal angka: Fakta / Estimasi / Asumsi / Demo | Wajib, termasuk di peta (lapisan Demo diarsir) |
| U9 | Tanggal disertai sisa hari | Tenggat triase alert dan jadwal monitoring restorasi |
| U10 | Rupiah ditulis jelas (EN: "Rp 1.2 B"; ID: "Rp1,2 miliar") | Formatter tunggal `lib/format.ts` |
| U11 | Login demo per peran + ganti peran | 5 peran (PRD §4) |
| U12 | Papan tugas: tombol selalu menamai langkah berikutnya, dengan log aktivitas | Alur persetujuan lokasi, triase alert, verifikasi restorasi |
| U13 | Tur terpandu per peran, toggle bahasa | ID utama + EN |
| U14 | Halaman "Bisakah dipercaya?" (Replay + Data check + register asumsi) | Retrospektif Fase 0 + Gerbang validasi + jebakan kajian Kehati 29× |

## 4. Pelajaran teknis

- **AI = penulis, bukan kalkulator** (`lib/ai.ts`). Fakta dirakit di server, LLM hanya merangkai kalimat. Output memakai JSON schema. Tanpa key atau saat gagal, sistem memakai template dan memberi label `source: "template"`. Ada batas per jam (`OPENAI_HOURLY_CAP`), cache in-memory, timeout 25 detik. Pola ini **dipindah ke FastAPI** (`api/app/ai/writer.py`).
- **Aturan bahasa LLM** ditulis per bahasa (RULES_ID memakai bahasa baku KBBI/EYD, angka gaya Indonesia, tanpa jargon). → Dipakai ulang dengan kosakata GeoMRV.
- **Analitik read-only vs data tulis dipisah.** Caliber memakai dua file SQLite. KehatiCarbon (arsitektur B) memakai dua skema Postgres: `ref` (hasil pipeline, hanya ditulis pipeline) dan `app` (aktivitas pengguna).
- **Ekspor ke sistem kerja** (CSV MM17 untuk SAP). → Paket bukti lokasi (GeoJSON + CSV) untuk dokumen PPKH/AMDAL, serta ledger CSV.
- **Kesalahan yang perlu dihindari:** `/tmp` SQLite membuat persetujuan hilang saat cold start (arsitektur B menyelesaikannya dengan Postgres persisten), dan file besar (`lib/data.ts` 1.159 baris, `todo-board.tsx` 718 baris) → batasi ±300 baris per file.

## 5. Yang tidak diambil

- 3D three.js. Caliber sendiri menyimpulkan 3D tidak mempercepat keputusan. KehatiCarbon memakai **peta 2D sungguhan** (MapLibre), yang memang inti domainnya.
- Aplikasi Flutter. Cukup web responsif 375 px dan PWA di fase 2.
- Chatbot bebas. Semua tim punya. AI dipakai untuk ringkasan keputusan dan memo manajemen.
