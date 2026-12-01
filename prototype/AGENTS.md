# AGENTS.md — Model Operasi Agen KehatiCarbon GeoMRV

Dokumen ini wajib dibaca setiap agen sebelum bekerja di `prototype/`. Dokumen ini mengatur **siapa mengerjakan apa, dengan model apa, dan bagaimana pekerjaan diserahterimakan**. Isi produk ada di `docs/01`–`06`.

## 1. Tiga tingkat agen

| Tingkat | Model · effort | Wujud di Claude Code | Tanggung jawab | Tidak boleh |
|---|---|---|---|---|
| **Orkestrator** | **Opus 5.5** (`claude-opus-5-5`) · **high** | Sesi utama (`/model` → Opus 5.5, effort high) | Membaca seluruh docs; memecah milestone menjadi kartu tugas; mendispatch subagen; menjaga kontrak antarmuka; menjalankan **gerbang milestone** (G0–G5); memutuskan hal yang tidak dijawab dokumen dan mencatatnya di `docs/DECISIONS.md`; merge; berkomunikasi dengan pengguna | Menulis fitur besar sendiri (hanya perbaikan integrasi ≤ 30 baris); mengubah skema tanpa migrasi + changelog |
| **Eksekutor** | **Sonnet 5.5** (`claude-sonnet-5-5`) · **medium** | Subagen `kc-executor` (dan `kc-reviewer` untuk review per tugas) | Mengerjakan **satu kartu tugas** end-to-end dengan TDD: tes gagal → kode → tes lulus → commit. Melapor dengan format §4 | Mengubah file di luar daftar `Files` kartu; mengarang angka atau parameter; menyentuh rahasia; melanjutkan bila spesifikasi ambigu (berhenti dan lapor `BLOCKED`) |
| **Ringan** | **Haiku 5.5** (`claude-haiku-5-5`) · **high** | Subagen `kc-light` | Tugas mekanis berbatas jelas: seed SQL dari tabel dokumen, ekstraksi/penerjemahan string i18n, menjalankan checklist dan perintah verifikasi lalu melaporkan hasil mentah, inventaris file, pembaruan docs kecil, perbaikan lint | Keputusan desain; logika engine; apa pun yang menyentuh lebih dari 3 file kode |

**Aturan routing (orkestrator):**
1. Ada rumus, algoritma, otorisasi, atau keputusan antarmuka → **eksekutor**.
2. Menyalin nilai dari dokumen ke file, menjalankan perintah, atau menerjemahkan teks → **ringan**.
3. Lintas modul, ambigu, atau menyentuh kontrak → **orkestrator** memutuskan dulu, lalu dispatch.
4. Ragu antara ringan dan eksekutor → pilih eksekutor. Biaya salah pada tugas ringan lebih mahal daripada selisih token.

## 2. Siklus satu tugas

```
Orkestrator           kc-executor / kc-light          kc-reviewer (Sonnet)        Orkestrator
───────────           ──────────────────────          ────────────────────        ───────────
kartu tugas  ───────► baca AGENTS + docs §rujukan
                      tes gagal → kode → tes lulus
                      commit (1 tugas = 1 commit+) ──► cek diff vs kartu & docs  ──► terima / kembalikan
                      laporan §4                       (spesifikasi, tes, batas      (maks 2 putaran,
                                                        file, angka bersumber)        lalu ambil alih)
```

- Tugas **ringan** tidak perlu `kc-reviewer`. Orkestrator memeriksa laporan mentahnya.
- Tugas yang menyentuh engine (`api/app/engines/*`) atau otorisasi (`api/app/auth.py`, `deps.py`) **selalu** direview `kc-reviewer`, dan orkestrator membaca diff-nya sendiri.
- Gunakan skill `superpowers:subagent-driven-development` sebagai prosedur dispatch-review.

## 3. Format kartu tugas (prompt dispatch)

```
TUGAS <id> — <judul>                         Agen: kc-executor | kc-light
Rujukan wajib: docs/06_IMPLEMENTATION_PLAN.md §<task>, docs/02_TRD.md §<..>, docs/05_BACKEND_SCHEMA.md §<..>
Files (hanya ini yang boleh diubah): <daftar dari plan>
Interfaces — konsumsi: <signature dari tugas sebelumnya>
Interfaces — hasilkan: <signature yang akan dipakai tugas berikutnya>
Definisi selesai: <perintah tes + keluaran yang diharapkan>
Larangan khusus: <mis. "jangan ubah migrasi 001–003">
Konteks keputusan: <entri DECISIONS.md yang relevan, bila ada>
```

## 4. Format laporan agen

```
STATUS: DONE | BLOCKED | PARTIAL
Commit: <sha> <pesan>
Files: <daftar file yang diubah>
Tes: <perintah> → <ringkasan hasil, mis. "14 passed">
Penyimpangan dari kartu: <tidak ada | uraian + alasan>
Pertanyaan untuk orkestrator: <tidak ada | daftar>
```

`BLOCKED` wajib dipakai bila kartu dan dokumen tidak menjawab sesuatu yang mengubah hasil. Agen tidak boleh menebak angka, satuan, atau aturan domain.

## 5. Gerbang milestone (hanya orkestrator)

| Gerbang | Lulus bila |
|---|---|
| **G0 Skeleton** (2 Des) | Produksi: `/login` → masuk → shell tampil. `GET /api/v1/healthz` = ok (DB). Satu lapisan PMTiles tampil di peta. Worker membaca satu jendela COG dari Supabase (CORS ok). CI hijau |
| **G1 Data & engine** (4 Des) | Tes reproduksi Tabel III, Tabel V, tornado, dan titik impas hijau. COG kedua AOI valid (`rio cogeo validate`) dan PMTiles terbuka di MapLibre. Siting TS pada AOI nyata ≤ 3 detik di browser laptop demo |
| **G2 Hero** (5 Des) | Jalur demo 0:00–2:30 berjalan di produksi. Matriks transisi proposal teruji |
| **G3 Bukti** (6 Des) | Ledger, Ekonomi, Cek Data, dan Retro tampil dengan angka API dan tag asal |
| **G4 Kepatuhan & AI** (7 Des) | Watch + simulasi, Restorasi + aturan offset, AI dengan fallback template, toggle EN |
| **G5 Freeze** (8 Des 18.00 WIB) | E2E jalur demo lulus 3× berturut-turut di produksi. Checklist Design Brief §10 lulus. Tidak ada temuan keamanan tingkat tinggi |

Gerbang gagal → orkestrator menjalankan **cut list** (Implementation Plan §Cut list), bukan menunda gerbang.

**Fallback lokal:** bila akun hosting (Plan §0) belum siap sampai 2 Des 12.00 WIB, G0–G4 boleh dinilai di lingkungan lokal (`docker compose` untuk DB + API, PMTiles/COG disajikan dari `pipeline/out` via `npx serve --cors`). Deploy produksi lalu menjadi tugas pertama setelah akun siap. **G5 tetap wajib di produksi.**

**Root git** adalah folder induk `prototype/` (repo `ideas2026-kehaticarbon-geomrv`). Workflow CI berada di `.github/workflows/` di root itu, dengan `working-directory: prototype/...`.

## 6. Paralelisme dan kepemilikan file

- Lane yang boleh jalan paralel di M1: **Data** (`pipeline/**`) dan **Engine** (`api/app/engines/**`, `api/tests/engines/**`, `web/lib/siting/**`). Keduanya tidak berbagi file.
- Di M2–M4, satu halaman web = satu kartu. Komponen bersama (`web/components/ui/**`, `web/lib/**`) hanya diubah oleh kartu yang mencantumkannya.
- Paralel memakai `isolation: "worktree"` per subagen. Orkestrator yang merge ke `main`.
- Migrasi DB bernomor dan hanya dibuat oleh kartu yang mencantumkannya. Dua kartu tidak pernah membuat nomor yang sama.

## 7. Aturan keras untuk semua agen

1. **Angka hanya dari dokumen atau engine.** Setiap konstanta domain harus ada di `ref.parameter` / `ref.carbon_class` atau dirujuk ke TRD.
2. **Rahasia** (`OPENAI_API_KEY`, `DATABASE_URL`, `SUPABASE_SERVICE_KEY`, `JWT_SECRET`) tidak pernah ditulis ke file yang di-commit, log, atau laporan. Pakai `.env` lokal (di-ignore) dan dashboard hosting.
3. **Next.js 16:** baca `web/node_modules/next/dist/docs/` sebelum menulis kode Next. API-nya berbeda dari data latih.
4. **Label data Demo** wajib terbawa sampai UI (`provenance`).
5. Commit memakai conventional commits (`feat:`, `fix:`, `test:`, `chore:`, `docs:`) dalam bahasa Inggris, satu tugas satu commit atau lebih. **Jangan** menambahkan baris `Co-Authored-By` Claude atau "Generated with Claude", karena hook repo menolaknya dan commit harus atas nama pemilik repo.
6. File kode ≤ ±300 baris. Lebih dari itu, pecah.
7. Tidak menambah dependensi di luar TRD §3 tanpa entri `DECISIONS.md` dari orkestrator.

## 8. Berkas kerja orkestrator

- `docs/DECISIONS.md`: log keputusan (tanggal, keputusan, alasan, tugas terdampak). Dibuat di Task 0.1.
- Papan progres: checkbox di `docs/06_IMPLEMENTATION_PLAN.md` dicentang oleh orkestrator setelah gerbang tugas.
