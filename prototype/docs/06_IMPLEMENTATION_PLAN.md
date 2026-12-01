# KehatiCarbon GeoMRV Prototype — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Operating model, task-card format, and report format: `prototype/AGENTS.md`.

**Goal:** Bangun dashboard KehatiCarbon GeoMRV yang berfungsi penuh: Smart Siting (hero) di atas data geospasial publik nyata, Ledger, Ekonomi, Footprint Watch, Restoration MRV, dan halaman bukti. Live di produksi untuk final IDEAS 2026 (9 Des 2026), dengan jalur ke produk (R2).

**Architecture:** Semua hosting gratis tanpa kartu kredit dan tanpa Railway (TRD §1).
- Pipeline Python offline menarik data publik (STAC Planetary Computer, OSM, KLHK) → COG analisis + PMTiles tampilan di Supabase Storage + tabel `ref` di Postgres/PostGIS (Supabase Free).
- Engine siting berjalan di browser (TypeScript, Web Worker, membaca COG via geotiff.js).
- FastAPI di Render Free menyimpan engine ringan (ekonomi, ledger, watch, restorasi), memvalidasi dan menyimpan hasil siting, serta melayani `/v1`.
- Next.js 16 di Vercel me-*rewrite* `/api/*` ke FastAPI (same-origin) dan merender peta MapLibre + PMTiles.

**Tech Stack:** Python 3.12 (FastAPI, psycopg 3, shapely, pyproj; pipeline: rasterio, rio-cogeo, rio-pmtiles, quantile-forest, pystac-client), Postgres 16 + PostGIS 3 (Supabase Free), Next.js 16 + React 19 + TS + Tailwind v4 + maplibre-gl 5 + pmtiles + geotiff.js + proj4 + Recharts, pytest, Vitest, Playwright, GitHub Actions, Render Free, Vercel Hobby.

**Spec:** `prototype/docs/01_PRD.md`, `02_TRD.md`, `03_APP_FLOW.md`, `04_DESIGN_BRIEF.md`, `05_BACKEND_SCHEMA.md`. Pelajaran dasar: `00_BLUEPRINT_CALIBER.md`.

**Agen per tugas:** setiap tugas memuat baris `Agen:`.
- **O** = Orkestrator Opus 5.5 · high
- **S** = `kc-executor` Sonnet 5.5 · medium (direview `kc-reviewer` Sonnet 5.5 · medium)
- **H** = `kc-light` Haiku 5.5 · high

## Global Constraints

- Arsitektur B: FastAPI + PostGIS + Next.js di hosting gratis (Vercel Hobby, Render Free, Supabase Free). Tanpa Railway dan tanpa TiTiler. Browser tidak pernah mengakses Postgres langsung (TRD §1).
- API harus muat di 512 MB / 0,1 CPU: tanpa rasterio, scikit-image, atau numpy berat di `api/`. Tidak ada penyimpanan ke disk lokal (filesystem Render ephemeral).
- Python 3.12; Next.js 16; React 19; TypeScript strict; Tailwind v4; maplibre-gl v5; Postgres 16 + PostGIS 3.
- Semua geometri DB di EPSG:4326. Hitungan luas di EPSG:32749 atau `::geography`. Raster kerja 20 m (`CELL_HA = 0.04`).
- Konstanta domain hanya dari `ref.parameter` / `ref.carbon_class` (TRD §5.5, §6.1). Tidak ada angka ajaib di kode.
- Engine = fungsi murni tanpa I/O: Python di `api/app/engines/` (ekonomi, ledger, watch, restorasi), TypeScript di `web/lib/siting/` (siting).
- Setiap respons angka membawa `provenance ∈ {fakta, estimasi, asumsi, demo}`. Data Demo diarsir di peta.
- Sesi: cookie `kc_session` JWT HS256 8 jam, httpOnly, SameSite=Lax, Secure. Hash `hashlib.scrypt(n=2**14, r=8, p=1)`.
- Bahasa UI default `id`, toggle `en`. Format angka hanya lewat `web/lib/format.ts`.
- Error API: `{"error":{"code","message_id","message_en"}}`.
- Siting p95 ≤ 3 detik (default param). `/economics/compute` ≤ 100 ms.
- Rahasia hanya di env (TRD §4). `.env*` di-ignore kecuali `.env.example`.
- Commit conventional (Inggris), tanpa baris co-author Claude (hook repo menolaknya).

## Review Focus

1. **Target di luar AOI atau di tepi AOI** (jendela siting terpotong) → API 422 `target_outside_aoi` dengan pesan ID/EN. Jendela di tepi harus di-*clip*, bukan crash. Tes ada di Task 2.1.
2. **Ekonomi dengan N = 0 atau nilai kas per sumur = 0** → `breakeven_wells = None` dan `payback_yr = None`, tanpa ZeroDivisionError. UI menampilkan "Tidak tercapai". Tes ada di Task 1.6.
3. **Klik ganda / dua peran mentransisikan proposal yang sama bersamaan** → hanya satu sukses, yang lain 409 (pakai `SELECT ... FOR UPDATE`). Tes ada di Task 2.4.
4. **Rupiah negatif dan sangat besar di dua bahasa** (−11,1 miliar; 332,6 miliar; 1,2 triliun) → format benar, tanda minus di depan "Rp". Tes ada di Task 0.5.
5. **Unggahan bukti restorasi berjenis salah atau > 10 MB** → 400, tidak ada objek tersimpan, dan tidak ada event dibuat. Tes ada di Task 4.2.

## File Structure

| Path | Tanggung jawab |
|---|---|
| `infra/docker-compose.yml` | postgis 16-3.4 + api untuk dev lokal |
| `infra/render.yaml` | Blueprint Render: 1 web service Docker `kc-api`, `plan: free`, `healthCheckPath: /v1/healthz` |
| `.github/workflows/keepalive.yml` | Cron tiap 10 menit, hanya 7–9 Des, `curl` ke `/v1/healthz` (Render + Supabase tetap bangun) |
| `db/migrations/001..003_*.sql` | DDL `05_BACKEND_SCHEMA` §2–4 |
| `db/seed/01x_*.sql` | Data referensi dari dokumen |
| `api/app/main.py` | App FastAPI, router mount, error handler, logging JSON |
| `api/app/config.py` | Settings dari env (pydantic-settings) |
| `api/app/db.py` | Pool psycopg, helper `fetch_one/fetch_all/execute` |
| `api/app/auth.py` · `deps.py` | Hash, JWT, cookie · `current_user`, `require_role(*roles)` |
| `api/app/engines/units.py` | `annuity`, `CELL_HA`, `CO2_PER_C`, konversi |
| `api/app/engines/{economics,ledger,watch,restoration}.py` | Rumus paper (TRD §6) |
| `api/app/siting_check.py` | Validasi invarian hasil siting dari klien (TRD §6.2.1) |
| `web/lib/siting/*` · `web/workers/siting.worker.ts` | Engine siting TS + worker (TRD §6.2) |
| `web/scripts/precompute-siting.ts` | Node: fixture siting untuk seed & retrospektif |
| `api/app/params.py` | Muat `ref.parameter` + `ref.carbon_class` (cache proses) |
| `api/app/routers/*.py` | Satu router per sumber daya (TRD §7) |
| `api/app/ai/{facts,rules,writer}.py` | Penulis AI (TRD §8) |
| `api/scripts/migrate.py` | Jalankan migrasi berurutan |
| `pipeline/kcpipe/*.py` | Step pipeline (TRD §5.3) |
| `web/lib/{api,format,i18n,status}.ts` | Fetch, format angka, `t()`, peta status |
| `web/components/ui/*` | Shell, PageHeader, StatTile, Provenance, StatusChip, MathPanel, EmptyState, ErrorBanner |
| `web/components/map/*` | `geo-map.tsx`, `legend.tsx`, `layer-toggle.tsx` |
| `web/app/(main)/<page>/*` | Satu folder per halaman (App Flow §1) |
| `web/tests/e2e/demo-path.spec.ts` | Jalur demo |

---

## §0 Prasyarat manusia (pengguna, sebelum Task 0.6)

Semua gratis dan tanpa kartu kredit. Login cukup memakai akun GitHub.

- [ ] Buat proyek **Supabase Free** (region Singapore). Aktifkan ekstensi PostGIS. Buat bucket `cogs` (publik) dan `evidence` (privat).
- [ ] Buat akun **Render** (login GitHub). Buat *Blueprint* dari repo dengan `prototype/infra/render.yaml` (layanan `kc-api`, plan Free).
- [ ] Buat proyek **Vercel Hobby** yang tertaut ke repo GitHub, dengan root `prototype/web`.
- [ ] (Opsional) Buat akun **Earthdata Login** untuk GEDI. Pipeline tetap jalan tanpa GEDI.
- [ ] Isi env di dashboard Render (Environment) dan Vercel sesuai TRD §4. **`OPENAI_API_KEY` diisi sendiri di Render, tidak dikirim lewat chat.**
- [ ] (Cadangan hari H) Pasang `cloudflared` di laptop demo. Quick tunnel tidak butuh akun.
- [ ] Unduh 1× tile ESA CCI Biomass yang mencakup Jawa Timur ke `pipeline/data/cci/` (link di TRD §5.2), atau delegasikan ke Task 1.4.

---

## M0 — Skeleton live (target 2 Des) · Gerbang G0

### Task 0.1: Scaffold repo, compose, CI · Agen: **S**

**Files:**
- Create: `prototype/infra/docker-compose.yml`, `prototype/.gitignore`, `prototype/docs/DECISIONS.md`, `prototype/api/pyproject.toml`, `prototype/pipeline/pyproject.toml`, `prototype/web/` (via `create-next-app`, TS, Tailwind, App Router, tanpa src dir), `.github/workflows/prototype-ci.yml`

**Interfaces:**
- Produces: `docker compose -f prototype/infra/docker-compose.yml up -d` menyalakan `db` (postgis/postgis:16-3.4, port 5432, db `kc`) dan `api` (port 8000). Juga tersedia job CI `api`, `pipeline`, dan `web` (web menjalankan Vitest). Untuk dev lokal, PMTiles/COG disajikan dari `pipeline/out` dengan `npx serve --cors -l 8081 pipeline/out`.

- [ ] **Step 1:** Tulis compose dan pyproject. Isi dependensi api **ringan** (target image < 300 MB, RAM idle < 200 MB): fastapi, uvicorn[standard], pydantic-settings, psycopg[binary,pool], PyJWT, httpx, shapely, pyproj, python-multipart. Dev: pytest, ruff. Isi dependensi pipeline: TRD §3. Web: `maplibre-gl pmtiles geotiff proj4 recharts`, dev `vitest tsx @playwright/test`.
- [ ] **Step 2:** Jalankan `docker compose up -d db`, lalu `docker compose exec db psql -U postgres -d kc -c "select postgis_version()"`. Expected: satu baris versi `3.x`.
- [ ] **Step 3:** CI: ruff + pytest untuk api/pipeline (service postgis), lalu `npm ci && npm run lint && npm run build` untuk web. Push branch, CI harus hijau.
- [ ] **Step 4:** Isi `DECISIONS.md` dengan entri pertama "2026-12-01 Arsitektur B dipilih pengguna; hero Smart Siting; UI ID+EN". Commit `chore: scaffold prototype workspace`.

### Task 0.2: Migrasi DB + runner · Agen: **S**

**Files:**
- Create: `db/migrations/001_extensions_types.sql`, `002_ref.sql`, `003_app.sql` (salin persis `05_BACKEND_SCHEMA` §2–4), `api/scripts/migrate.py`, `api/tests/test_migrate.py`, `api/tests/conftest.py`

**Interfaces:**
- Produces:
  - `python -m scripts.migrate` (cwd `api/`) menerapkan file yang belum tercatat di `public.schema_migrations(name text pk, applied_at timestamptz)`.
  - Fixture pytest `db_url` membuat DB `kc_test_<uuid8>`, menjalankan migrasi, lalu drop setelah sesi.

- [ ] **Step 1:** Tulis tes `test_migrate_idempotent`: jalankan migrate 2×, lalu assert ada tabel `ref.parameter`, `app.proposal`, dan `app.activity`, serta `count(*) from schema_migrations == 3`.
- [ ] **Step 2:** `pytest api/tests/test_migrate.py -v` → FAIL (module tidak ada).
- [ ] **Step 3:** Implementasikan `migrate.py`: urut nama file, satu transaksi per file, catat nama.
- [ ] **Step 4:** Tes → PASS. Tambah tes `test_restoration_wajib_cannot_be_verified`: insert situs `account='wajib', status='verified'` → `psycopg.errors.CheckViolation`. Tes → PASS.
- [ ] **Step 5:** Commit `feat(db): schema v1 migrations and runner`.

### Task 0.3: Seed referensi dari dokumen · Agen: **H**

**Files:**
- Create: `db/seed/010_carbon_class.sql`, `011_parameter.sql`, `012_data_source.sql`, `013_kehati_inventory.sql`

**Interfaces:**
- Consumes: tabel `ref.*` dari Task 0.2.
- Produces: 9 baris `ref.carbon_class` (id persis seperti komentar Schema §3, `code` 1–9 sesuai TRD §5.5), semua key `ref.parameter` dari TRD §6.1 tabel parameter **dan** 11 key `econ_*` dari TRD §6.4 (default = slider tengah kasus dasar, `low`/`high` = rentang slider), sumber TRD §5.2, dan 2 baris inventaris Kehati.

- [ ] **Step 1:** Salin nilai **verbatim** dari TRD §5.5 (tC/ha, U%, kode WorldCover, kondisi, kode kelas, sumber KB F-xx), TRD §6.1 (key, default, rentang, satuan, label, sumber), TRD §6.4 tabel rentang ekonomi, dan Schema §5 (Kehati). Pakai `INSERT ... ON CONFLICT (id/key) DO UPDATE`.
- [ ] **Step 2:** Jalankan `psql $DATABASE_URL -f` untuk keempat file 2× (idempoten), lalu `select count(*) from ref.carbon_class` → 9, `select value from ref.parameter where key='harga_karbon_rp_t'` → 80000.
- [ ] **Step 3:** Laporkan keluaran mentah. Commit `chore(db): reference seeds from docs`.

### Task 0.4: API skeleton + auth · Agen: **S**

**Files:**
- Create: `api/app/{main,config,db,auth,deps}.py`, `api/app/routers/auth.py`, `api/app/routers/health.py`, `db/seed/020_demo_users.py`, `api/tests/test_auth.py`, `api/Dockerfile`

**Interfaces:**
- Produces:
  - `deps.current_user() -> User` (`User(id: UUID, login: str, display_name: str, role: str, is_demo: bool)`)
  - `deps.require_role(*roles: str) -> Depends`
  - `auth.hash_password(pw: str, salt: str) -> str`
  - `auth.issue_token(user_id: UUID) -> str`
  - Endpoint `/v1/auth/{login,logout,me,switch}` dan `/v1/healthz`.
  - Akun demo: `raka@`, `sari@`, `bayu@`, `laras@`, `dewi@`, `admin@kehaticarbon.demo` dengan peran perencana, lahan, hsse, manajer, verifikator, admin.

- [ ] **Step 1:** Tulis tes:
  - `test_login_sets_httponly_cookie`
  - `test_wrong_password_401`
  - `test_me_requires_cookie_401`
  - `test_switch_changes_role` (raka → laras, lalu `me.role=='manajer'`)
  - `test_login_rate_limited_after_10_per_min` (429)
  - `test_error_shape` (`{"error":{"code":"unauthorized",...}}`)
- [ ] **Step 2:** Jalankan → FAIL.
- [ ] **Step 3:** Implementasi sesuai Global Constraints. Rate limit memakai dict in-memory per IP. `# ponytail: rate limit in-memory per instance; pindah ke Redis/DB bila >1 replika.` `/healthz` hanya mengecek `select 1` (dipakai keepalive dan health check Render).
- [ ] **Step 4:** Tes → PASS. `docker build api` sukses. Commit `feat(api): skeleton, demo auth, healthz`.

### Task 0.5: Web skeleton · Agen: **S**

**Files:**
- Create/Modify: `web/next.config.ts` (rewrite `/api/:path*` → `${API_URL}/:path*`), `web/app/layout.tsx`, `web/app/login/page.tsx`, `web/app/(main)/layout.tsx`, `web/app/(main)/siting/page.tsx` (placeholder), `web/components/ui/{shell,page-header,provenance,status-chip,stat-tile}.tsx`, `web/lib/{api,format,i18n,status}.ts`, `web/app/globals.css` (token Design Brief §5), `web/lib/format.test.ts`

**Interfaces:**
- Produces:
  - `formatRp(v: number, lang: 'id'|'en'): string`
  - `formatNum(v: number, lang, digits?: number): string`
  - `daysLeft(date: string, today?: Date): number`
  - `t(id: string, en: string): string`
  - `STATUS: Record<StatusKey, {color, icon, id, en}>`
  - `<Provenance kind/>`
  - `<StatTile label value tag meaning onClick/>`
  - `<PageHeader question headline/>`
  - `<Shell>` dengan nav 4 grup (App Flow §1)

- [ ] **Step 1:** Tulis tes Vitest `format.test.ts`:
  - `formatRp(-11.1e9,'id')==='−Rp11,1 miliar'`
  - `formatRp(332.6e9,'id')==='Rp332,6 miliar'`
  - `formatRp(1.2e12,'id')==='Rp1,2 triliun'`
  - `formatRp(154e6,'id')==='Rp154 juta'`
  - `formatRp(-11.1e9,'en')==='−Rp 11.1 B'`
  - `formatRp(1.2e12,'en')==='Rp 1.2 T'`
  - `formatNum(1234.5,'id')==='1.234,5'`
- [ ] **Step 2:** `npx vitest run lib/format.test.ts` → FAIL.
- [ ] **Step 3:** Implementasi. Baca `node_modules/next/dist/docs/` untuk rewrites dan font di Next 16. Login form POST ke `/api/v1/auth/login`, lalu redirect `next` atau `/siting`. Shell menampilkan nama + peran + pengalih peran (POST `/auth/switch`) dan toggle bahasa (cookie `kc_lang`).
- [ ] **Step 4:** Tes → PASS. `npm run build` sukses. Commit `feat(web): skeleton shell, login, formatters`.

### Task 0.6: Deploy skeleton end-to-end · Agen: **S** (+ pengguna untuk akun) · Gerbang **G0** oleh **O**

**Files:**
- Create: `infra/render.yaml`, `.github/workflows/keepalive.yml`, `pipeline/scripts/upload_test_layers.py`

**Interfaces:**
- Produces:
  - URL produksi web (Vercel) dan api (Render) di `DECISIONS.md`.
  - Satu PMTiles uji `cogs/test/worldcover_sample.pmtiles` dan satu COG uji `cogs/test/cost_sample.tif`.
  - `keepalive.yml`: `on: schedule: cron "*/10 * * * *"`. Job hanya jalan bila tanggal WIB 7–9 Des (cek `date` di step), dan memanggil `curl -fsS $API_URL/v1/healthz`. `API_URL` disimpan di GitHub secret.

- [ ] **Step 1:** Deploy api ke Render lewat Blueprint (`render.yaml`: `type: web`, `runtime: docker`, `plan: free`, `dockerfilePath: prototype/api/Dockerfile`, `healthCheckPath: /v1/healthz`). Jalankan migrasi + seed ke Supabase dari laptop. Deploy web ke Vercel dengan env `API_URL` dan `NEXT_PUBLIC_COG_BASE_URL`.
- [ ] **Step 2:** Unggah PMTiles dan COG uji kecil. Tampilkan PMTiles sebagai lapisan sementara di `/siting` placeholder. Baca satu jendela COG di browser dengan `geotiff.js` (cek CORS + `206 Partial Content`).
- [ ] **Step 3:** Verifikasi:
  - `curl https://<web>/api/v1/healthz` → `{"db":true}`
  - Login raka di produksi → shell tampil.
  - Tile PMTiles tampil, dan jendela COG terbaca.
  - Ukur cold start Render (tunggu > 15 menit, lalu panggil healthz) dan catat di DECISIONS.
- [ ] **Step 4 (O):** Jalankan checklist G0 di AGENTS.md §5. Catat URL di `DECISIONS.md`. Commit `chore(infra): production skeleton`.

---

## M1 — Data & engine (3–4 Des) · dua lane paralel · Gerbang G1

### Lane Engine (worktree `engine`)

### Task 1.6: `units` + `economics` · Agen: **S**

**Files:**
- Create: `api/app/engines/units.py`, `api/app/engines/economics.py`, `api/tests/engines/test_economics.py`

**Interfaces:**
- Produces:
  - `units.annuity(n: float, r: float) -> float`
  - `units.CELL_HA = 0.04`
  - `units.CO2_PER_C = 44/12`
  - `@dataclass(frozen=True) EconParams(forest_ha_per_well, pnbp_rp_ha_yr, permit_years, rehab_rp_ha, avoided_co2_t, carbon_price_rp_t, wells_per_year, capex_rp, opex_rp_yr, discount=0.10, horizon_yr=5)`
  - `EconResult(cash_per_well_rp, carbon_per_well_rp, npv_cash_rp, npv_total_rp, payback_yr: float|None, breakeven_wells: float|None)`
  - `compute(p: EconParams) -> EconResult`
  - `tornado(base: EconParams, ranges: dict[str, tuple[float, float]]) -> list[TornadoBar(key, low_npv_rp, high_npv_rp)]`
  - `PRESETS: dict[str, EconParams]` dengan key `pilot_hutan, phe_rendah, phe_dasar, phe_tinggi`
  - `TORNADO_RANGES` (TRD §6.4)

- [ ] **Step 1:** Tulis tes dengan nilai TRD §6.4 (toleransi: kas ±0,05 juta, NPV ±0,05 miliar, payback ±0,05 th):
  - `test_preset_pilot_hutan`
  - `test_preset_phe_rendah_no_payback`
  - `test_preset_phe_dasar` (NPV kas 17,3 M; kas+karbon 34,5 M; payback 0,6; breakeven 33,5 ±0,1)
  - `test_preset_phe_tinggi` (180,7 / 332,6)
  - `test_pilot_breakeven` (10,5 ±0,1)
  - `test_tornado_matches_paper_fig2` (6 batang, nilai TRD §6.4 ±0,1 M)
  - `test_zero_wells_returns_none` (Review Focus #2)
- [ ] **Step 2:** `pytest api/tests/engines/test_economics.py -v` → FAIL.
- [ ] **Step 3:** Implementasi rumus TRD §6.4 persis. `phe_tinggi.pnbp_rp_ha_yr = 6_600_000`, dengan komentar yang merujuk catatan TRD §6.4.
- [ ] **Step 4:** Tes → PASS. Commit `feat(engine): economics reproduces paper Table V`.

### Task 1.7: `ledger` · Agen: **S**

**Files:**
- Create: `api/app/engines/ledger.py`, `api/tests/engines/test_ledger.py`

**Interfaces:**
- Produces:
  - `land_carbon_t(area_by_class_ha: dict[str, float], tc_ha: dict[str, float], c_pad: float) -> float`
  - `diesel_t(l_per_day: float, days: float, ef_t_per_l: float) -> float`
  - `payback_years(debt_t: float, opened_ha: float, ratio: float, rate_t_ha_yr: float) -> float`
  - `LedgerResult(land_t, diesel_t, total_t, payback: dict[str, float], curve: list[tuple[int, float, float]])` (tahun, utang kumulatif, serapan kumulatif)
  - `well_ledger(area_by_class_ha, tc_ha, c_pad, l_per_day, days, ef, ratio, rate, removals_t: float = 0.0) -> LedgerResult`

- [ ] **Step 1:** Tulis tes dari tabel TRD §6.3:
  - `test_paper_case_without_siting` (1.261 / 214 / 1.476; payback 67, 20, 6,7)
  - `test_paper_case_with_siting` (554 / 768; 40, 12, 4,0)
  - `test_reduction_is_48_percent`
  - `test_removals_reduce_debt` (removals 100 → total turun 100)
  - `test_zero_rate_raises_valueerror`
- [ ] **Step 2:** Jalankan → FAIL. **Step 3:** Implementasi Persamaan 4. Kunci payback: `"1:1_alami"`, `"1:1_tanam"`, `"3:1_tanam"`.
- [ ] **Step 4:** Tes → PASS. Commit `feat(engine): well carbon ledger reproduces paper Table III`.

### Task 1.8: `siting` (TypeScript, berjalan di browser dan Node) · Agen: **S** (O membaca diff penuh)

**Files:**
- Create: `web/lib/siting/{types,heap,mcp,engine,cog-window}.ts`, `web/lib/siting/synthetic.ts`, `web/lib/siting/engine.test.ts`, `web/lib/siting/mcp.test.ts`, `web/workers/siting.worker.ts`, `web/scripts/precompute-siting.ts`

**Interfaces:**
- Consumes: `GET /v1/params` (struktur `ref.parameter` + `ref.carbon_class`). Fungsi `annuity` diport ke `types.ts`, dengan uji paritas terhadap nilai Python `annuity(10, 0.1) = 6.1446` (±1e-4).
- Produces:
  - `type CostStack = {inForest, inLsd, co2LossTHa, bioIndex, slopeDeg, hardConstraint, roadMask, classId: Float32Array|Uint8Array; width: number; height: number; originX: number; originY: number; cellM: 20; epsg: 32749}`
  - `type Prices = {pnbpRpHaYr, permitYears, discount, carbonRpT, lsdRatio, landRpHa, vBioRpHa, constrRpHa, maxSlopeDeg}`
  - `type SitingParams = {targetXY: [number, number], reachM=1500, padHa=2.5, roadWidthM=10, roadSearchM=3000, includeLsd=true, includeForest=true, conventionalRule: 'nearest'|'nearest_lsd80'='nearest', dieselT=0}`
  - `cellCostRpHa(stack, prices, params): Float64Array`
  - `mcp(costs: Float64Array, w: number, h: number, sources: Uint8Array): {cum: Float64Array, prev: Int32Array}` dan `traceback(prev, idx): number[]`
  - `runSiting(stack, prices, params, classNames: string[]): SitingResult`
  - `type SitingResult = {status: 'ok'|'no_feasible_site', options: SiteOption[], rejectedCounts: Record<string, number>, alreadyOptimal: boolean, computeMs: number, engineVersion: string}`
  - `type SiteOption = {rank, label: 'K'|'A'|'B'|'C', padXY: [number, number][], roadXY: [number, number][]|null, areaTotalHa, areaForestHa, areaLsdHa, areaByClass: Record<string, number>, co2LossT, wellDebtT, costRp, costComponents: Record<'pnbp'|'karbon'|'lsd'|'bio'|'konstruksi', number>, roadLengthM, distToTargetM}`
  - `readCostWindow(url: string, centerXY: [number, number], radiusM: number): Promise<CostStack>` di `cog-window.ts` (geotiff.js, aman di browser dan Node)
  - Worker: pesan `{aoi, targetLonLat, params, prices, classNames, costStackUrl}` → `{result: SitingResult (geometri 4326)}` atau `{error: 'target_outside_aoi'|...}`
  - `npx tsx scripts/precompute-siting.ts --targets T-02,T-03,T-04,R-01 --out ../db/seed/siting_fixtures.json` (R-01 memakai `conventionalRule='nearest_lsd80', padHa=3.5`)
  - `classNames` dibaca dari `code` di `ref.carbon_class` (TRD §5.5)

- [ ] **Step 1:** `synthetic.ts` membuat stack 200×200 sel 20 m: setengah barat hutan (`co2_loss` = (100,4−3)·44/12, `in_forest=1`), setengah timur tegalan, jalan di baris paling selatan, blok permukiman 20×20 di tengah, dan target di tengah. Tulis tes:
  - `test_best_option_avoids_forest`: rank 1 `area_forest_ha == 0`
  - `test_conventional_is_nearest_valid`
  - `test_constraint_cells_never_in_pad`
  - `test_rejected_counts_by_reason`: `permukiman > 0`
  - `test_no_feasible_site`: semua sel terlarang → `status=='no_feasible_site'`
  - `test_already_optimal_on_uniform_cost`
  - `test_reach_zero_only_target_cell` (Review Focus)
  - `test_carbon_price_changes_ranking`: harga 40.000 vs 208.600 di stack dengan trade-off jalan panjang vs hutan
  - `test_cost_components_sum_to_total`
  - `test_pad_area_within_0_15ha` (2,5 → 2,56; 3,5 → 3,60)
  - `test_existing_road_cells_cost_zero` (opsi yang menempel jalan punya `road_length_m == 0` dan biaya jalan 0)
  - `test_new_road_never_crosses_water_or_builtup` (sungai sintetis tanpa jembatan memaksa jalan memutar)
  - `test_new_road_area_counted_once` (sel jalur di dalam pad tidak dihitung ulang)
  - `test_nearest_lsd80_rule` (rank 0 ≥ 80% `in_lsd`; tanpa kandidat seperti itu → `no_feasible_site`)
  - `test_labels_K_A_B_C_and_well_debt_includes_diesel`
  - `test_runtime_under_3s_on_900x900` (Node, mesin CI)
  - `mcp.test.ts`: `mcp_matches_bruteforce_on_10x10` (Dijkstra vs Bellman-Ford referensi), `diagonal_step_costs_sqrt2`, `infinite_cells_unreachable`
  Nama tes Vitest = nama di atas dalam bentuk `it('...')`.
- [ ] **Step 2:** `npx vitest run lib/siting` → FAIL.
- [ ] **Step 3:** Implementasi algoritma TRD §6.2 langkah 1–8, termasuk aturan biaya jalan langkah 4:
  - Integral image untuk jumlah footprint dan untuk mask terlarang (jumlah > 0 = gugur).
  - `mcp` memakai binary heap di `heap.ts` (Float64 key, Int32 index).
  - `traceback` hanya untuk opsi tampil. NMS 300 m.
  - Sertakan komentar `ponytail:` dari TRD §6.2 langkah 4.
  - Worker memakai `proj4` untuk 4326 ↔ 32749.
- [ ] **Step 4:** Tes → PASS. `npx tsx scripts/precompute-siting.ts` pada stack sintetis menulis JSON valid. Commit `feat(siting): client-side smart siting engine with LCP access roads`.

### Task 1.9: `watch` + `restoration` · Agen: **S**

**Files:**
- Create: `api/app/engines/watch.py`, `api/app/engines/restoration.py`, `api/tests/engines/test_watch.py`, `api/tests/engines/test_restoration.py`

**Interfaces:**
- Produces:
  - `classify_alert(alert: Polygon, permits: list[Polygon], forest: list[Polygon], tariff_rp_ha_yr: float, multiplier: float) -> AlertClass(inside_permit: bool, area_ha, area_outside_ha, area_outside_forest_ha, severity: str, pnbp_exposure_rp: float, triage_days: int|None)`. Input dalam CRS meter.
  - `assess(density_per_ha: float, survival_pct: float, dmin=625, dmax=1100, smin=75) -> bool`
  - `annual_removal(area_ha, rate_t_ha_yr, survival_pct) -> Removal(p05, p50, p95)`
  - `offset_ready_t(sites: list[SiteState]) -> float` = Σ `removal_p05_cum` untuk `account='sukarela'` dan `status='verified'`
  - `ledger_removal_t(sites: list[SiteState]) -> float` = Σ `removal_p50_cum` untuk `account='wajib'` dan `status='passed'`
  - `SiteState(account, status, removal_p05_cum, removal_p50_cum)`

- [ ] **Step 1:** Tulis tes:
  - `test_outside_permit_in_forest_is_pelanggaran` (triage 7, eksposur = luas × tarif × 10)
  - `test_outside_nonforest_is_perlu_cek` (14)
  - `test_inside_is_pantau` (None)
  - `test_assess_bounds` (625/75 lolos, 624 gagal, 1100 lolos, 1101 gagal, 74,9 gagal)
  - `test_removal_band` (P5 = 0,6·P50, P95 = 1,4·P50)
  - `test_mandatory_never_offset`: wajib + passed + removal besar → 0
  - `test_only_verified_voluntary_counts`
  - `test_no_double_count`: satu situs tidak pernah muncul di `offset_ready_t` dan `ledger_removal_t` sekaligus
- [ ] **Step 2–4:** FAIL → implementasi (TRD §6.5–6.6) → PASS. Commit `feat(engine): footprint watch classification and restoration MRV rules`.

### Lane Data (worktree `data`)

### Task 1.1: AOI + fetch · Agen: **S**

**Files:**
- Create: `pipeline/config/aoi.yaml`, `pipeline/kcpipe/{__main__,aoi,fetch}.py`, `pipeline/tests/test_aoi.py`

**Interfaces:**
- Produces:
  - `aoi.load(aoi_id) -> AOI(id, name, bbox, crs_work=32749, scenario)`
  - `python -m kcpipe fetch --aoi bjn|blr` menulis `out/<aoi>/raw/{s2_dry,s2_wet,s1_a,s1_b,worldcover,dem}.tif`, `roads.gpkg`, dan `forest_klhk.geojson` (boleh kosong + flag `forest_source=fallback`).
  - `out/<aoi>/sources.json` berisi entri `ref.data_source`.

- [ ] **Step 1:** Tulis tes `test_aoi_bbox_inside_java` dan `test_aoi_area_km2_between_300_and_600` untuk kedua AOI.
- [ ] **Step 2–3:** Implementasi:
  - STAC via `pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=planetary_computer.sign_inplace)`.
  - Median S2 dengan mask awan SCL, untuk jendela tanggal TRD §5.2.
  - S1 RTC: periode B = 60 hari terakhir sebelum tanggal run, periode A = 60 hari sebelumnya.
  - OSM via `osmnx.features_from_bbox(tags={"highway": True})`.
  - KLHK: query MapServer `/query?geometry=<bbox>&geometryType=esriGeometryEnvelope&inSR=4326&outFields=*&f=geojson`, timeout 30 detik. Bila gagal, tulis file kosong + flag.
- [ ] **Step 4:** Jalankan `python -m kcpipe fetch --aoi bjn`. Laporkan ukuran file, CRS, dan apakah query KLHK berhasil. **Verifikasi AOI:** cetak proporsi kelas WorldCover. `blr` harus tree cover ≥ 25%, `bjn` cropland ≥ 30%. Bila tidak, laporkan ke O (jangan menggeser bbox sendiri).
- [ ] **Step 5:** Commit `feat(pipeline): AOI config and public data fetch`.

### Task 1.2: Fitur, zona, kelas karbon · Agen: **S**

**Files:**
- Create: `pipeline/kcpipe/{features,zones,carbon}.py`, `pipeline/tests/{test_carbon_rules,test_zones_demo}.py`

**Interfaces:**
- Consumes: Task 1.1 raw, seed `ref.carbon_class` (dibaca dari `db/seed/010_carbon_class.sql` lewat parser kecil, atau dari DB bila `DATABASE_URL` ada).
- Produces:
  - `features.build(aoi) -> out/<aoi>/features_20m.tif` (band per TRD §5.3, nama di tag)
  - `zones.build(aoi) -> out/<aoi>/zones.gpkg` (layer kawasan_hutan, lsd, permukiman, air, bank_kehati; aturan bank di TRD §5.4)
  - `carbon.classify(worldcover: ndarray, in_forest: ndarray, in_lsd: ndarray) -> class_id: ndarray` dan `carbon.class_table() -> list[CarbonClass]`
  - Keluaran: `out/<aoi>/{class_id,carbon_tc_ha,co2_loss_t_ha}.tif`

- [ ] **Step 1:** Tulis tes:
  - `test_carbon_truth_table`: setiap baris TRD §5.5 → kelas + tC/ha yang benar, termasuk tree-in-forest vs out-forest dan crop-in-lsd vs out-lsd
  - `test_constraint_classes_flagged`
  - `test_co2_loss_formula`: hutan_tanaman → (100,4 − 3,0) × 44/12
  - `test_lsd_demo_deterministic`: dua kali build menghasilkan hash poligon sama
  - `test_lsd_min_area_5ha`
- [ ] **Step 2–3:** FAIL → implementasi aturan TRD §5.4–5.5 (seed 2026).
- [ ] **Step 4:** Jalankan pada `bjn` dan `blr`. Laporkan luas per kelas (ha) dan luas LSD-Demo. PASS. Commit `feat(pipeline): features, demo zones, FRL carbon classes`.

### Task 1.3: Cost stack, biodiversitas, COG, load · Agen: **S**

**Files:**
- Create: `pipeline/kcpipe/{cost,export,load}.py`, `pipeline/tests/test_cost_stack.py`

**Interfaces:**
- Produces:
  - `out/<aoi>/cost_stack.tif` float32, band persis: `["in_forest","in_lsd","co2_loss_t_ha","bio_index","slope_deg","hard_constraint","road_mask","class_id"]`
  - `export.run(aoi)` → `cogs/<aoi>/cost_stack-<version>.tif` dan `cogs/<aoi>/inspect-<version>.tif` (COG), plus `cogs/<aoi>/<kind>-<version>.pmtiles` untuk lapisan tampilan (TRD §5.3 `export`)
  - `load.run(aoi)` → upsert `ref.aoi`, `ref.raster_layer` (aktif, `format`, `url`, `legend`), `ref.zone`, `ref.road`, `ref.data_source`

- [ ] **Step 1:** Tulis tes:
  - `test_bio_index_formula` (TRD §6.1.1, nilai `nat` persis)
  - `test_hard_constraint_includes_settlement_buffer_100m_water_slope`
  - `test_band_order_contract` (nama band persis seperti di atas)
  - `test_cog_valid` (`rio_cogeo.cog_validate` True)
  - `test_pmtiles_header_zoom_8_15_png` (baca header dengan pustaka `pmtiles` Python)
  - `test_colormap_matches_design_brief` (warna stop carbon `#F5F1E3 → #1D5C3C`)
- [ ] **Step 2–3:** FAIL → implementasi. Upload memakai `SUPABASE_SERVICE_KEY` dari env. Bucket `cogs` diberi CORS `GET, HEAD` dan header `Range` untuk asal `*` (cek manual: `curl -I -H "Range: bytes=0-99" <url>` → `206`).
- [ ] **Step 4:** Jalankan `python -m kcpipe all --aoi all` (fetch sudah ada). Cek `select kind, format, url from ref.raster_layer where is_active` ≥ 9 baris per AOI. Commit `feat(pipeline): cost stack COG, display PMTiles, DB load`.

### Task 1.4: Model AGB v0 + gerbang validasi · Agen: **S**

**Files:**
- Create: `pipeline/kcpipe/model.py`, `pipeline/tests/test_model_gate.py`

**Interfaces:**
- Produces:
  - `out/<aoi>/agb_{p05,p50,p95,width}.tif`
  - Baris `ref.validation_run` (`reference='ESA CCI v6/v7 (bukan plot lapangan)'`)
  - `model.spatial_block_folds(xy: ndarray, block_m=2000, k=5, seed=2026) -> ndarray[int]`

- [ ] **Step 1:** Tulis tes:
  - `test_blocks_do_not_leak`: sampel dari satu blok tidak pernah berada di train dan test sekaligus
  - `test_coverage90_computation`
  - `test_gate_flag_matches_thresholds` (`passed` = R² ≥ 0,6 dan coverage ≥ 0,9)
- [ ] **Step 2–3:** FAIL → implementasi QRF (TRD §5.3 `model`). GEDI L4B opsional bila `EARTHDATA_TOKEN` ada: isi `gedi_check` (R², bias pada agregasi 1 km).
- [ ] **Step 4:** Jalankan kedua AOI dan laporkan R², RMSE, bias, coverage90, passed. **Hasil gagal gerbang bukan kegagalan tugas**: UI menampilkannya dengan jujur dan engine memakai `frl_class`. Commit `feat(pipeline): AGB v0 quantile model with spatial validation gate`.

### Task 1.5: Target demo, retrospektif, deteksi perubahan · Agen: **S**

**Files:**
- Create: `pipeline/kcpipe/{targets,watch}.py`, `pipeline/tests/test_targets.py`

**Interfaces:**
- Produces:
  - `app.well_target` dengan `T-01..T-03` (`bjn`) dan `T-04..T-06` (`blr`), `provenance='demo'`
  - `R-01` (`bjn`, `is_retro=true`)
  - `ref.change_candidate` untuk kedua AOI

- [ ] **Step 1:** Tulis tes:
  - `test_targets_have_mixed_classes_within_1500m` (≥ 2 kelas karbon)
  - `test_targets_not_in_constraint`
  - `test_targets_deterministic_seed_2026`
  - `test_t04_within_300m_of_forest_edge` (syarat demo Watch. Syarat akhir "tepi izin opsi A ≤ 50 m dari hutan" diverifikasi `precompute-siting.ts` di Gerbang G1)
  - `test_r01_has_lsd80_candidate_within_1500m`
  - `test_change_threshold_minus3db_and_min_area_0_1ha` (raster sintetis)
- [ ] **Step 2–4:** FAIL → implementasi (TRD §5.4, §6.5) → PASS. Jalankan kedua AOI. Commit `feat(pipeline): demo targets, retro target, S1 change candidates`.

### Gerbang G1 · Agen: **O** (+ **H** menjalankan perintah)

- [ ] **H** menjalankan dan melaporkan:
  - `pytest api/tests/engines -v`
  - `pytest pipeline/tests -v`
  - `rio cogeo validate` untuk semua COG aktif
  - `npx vitest run lib/siting`
  - `npx tsx scripts/precompute-siting.ts --targets T-01,T-02,T-03,T-04,R-01 --out ../db/seed/siting_fixtures.json` terhadap COG produksi, lalu cetak `computeMs`, ringkasan opsi, dan jarak tepi izin opsi A T-04 ke hutan
- [ ] **O** memeriksa:
  - Reproduksi Tabel III/V hijau.
  - Opsi siting nyata masuk akal: Δ positif, dan tidak ada *pad* di permukiman.
  - `computeMs` ≤ 3.000 di laptop demo.
  - Opsi A T-04 ≤ 50 m dari hutan. Bila tidak, O memilih T-05/T-06 sebagai sumur seed `blr` dan mencatatnya di DECISIONS.
  - Bila T-01/T-04 tidak menunjukkan trade-off, O memilih target lain dan mencatatnya di DECISIONS.

---

## M2 — Hero Smart Siting (4–5 Des) · Gerbang G2

### Task 2.1: Router data + penyimpanan siting · Agen: **S**

**Files:**
- Create: `api/app/{params,siting_check}.py`, `api/app/routers/{aoi,layers,params,zones,targets,siting}.py`, `api/tests/routers/test_siting_api.py`, `api/tests/routers/test_layers_api.py`, `api/tests/test_siting_check.py`

**Interfaces:**
- Consumes: bentuk `SitingResult` (Task 1.8, JSON snake_case); tabel `ref.*`; `require_role`.
- Produces:
  - Endpoint TRD §7 untuk aoi/layers/params/zones/zones-at/targets/siting.
  - `siting_check.validate(result: dict, target, aoi_geom, zones, diesel_t: float) -> list[str]` (daftar invarian gagal; kosong = sah; TRD §6.2.1)
  - `params.load() -> dict` (cache proses)
  - Body `POST /v1/siting/runs` = `{target_id, params, result}`, dengan `result` = `SitingResult` dari worker (geometri 4326).
  - Respons: `{run_id, status, already_optimal, rejected_counts, compute_ms, carbon_source:'frl_class', diesel_t, options:[{rank, label, pad: GeoJSON, road: GeoJSON|null, area_total_ha, area_forest_ha, area_lsd_ha, area_by_class, co2_loss_t, well_debt_t, cost_rp, cost_components, road_length_m, dist_to_target_m, delta_vs_conventional:{co2_t, debt_pct, cost_rp, area_forest_ha, area_lsd_ha}}], provenance:{areas:'estimasi', cost:'asumsi', zones_lsd:'demo'}}`. Nilai `debt_pct` = (K.well_debt_t − X.well_debt_t)/K.well_debt_t (TRD §6.2). Router mengisi `diesel_t` dari `ref.parameter`

- [ ] **Step 1:** Tulis tes (DB uji + fixture `SitingResult` sah dari `db/seed/siting_fixtures.json` versi sintetis):
  - `test_run_persists_run_and_options` (`computed_by='client'`)
  - `test_delta_vs_conventional_signs`
  - `test_verifikator_cannot_run_403`
  - `test_target_outside_aoi_422` (Review Focus #1)
  - `test_tampered_result_rejected_422`: satu tes per invarian TRD §6.2.1 (pad di luar jangkauan, luas tidak konsisten, komponen tidak menjumlah, diesel salah, label ganda, pad di permukiman)
  - `test_layers_returns_pmtiles_and_cog_urls` (format, url, legend)
  - `test_zones_at_point`
- [ ] **Step 2–3:** FAIL → implementasi (shapely + pyproj, tanpa raster). Hasil disimpan di `app.siting_run` + `app.siting_option`.
- [ ] **Step 4:** PASS. Commit `feat(api): siting persistence with invariant checks, layers, zones`.

### Task 2.2: Komponen peta · Agen: **S**

**Files:**
- Create: `web/components/map/{geo-map,legend,layer-toggle,hatch}.tsx`, `web/tests/e2e/map.spec.ts`

**Interfaces:**
- Consumes: `GET /v1/layers`, `GET /v1/zones`.
- Produces: `<GeoMap aoi layers zones features selectedId onPick(lonlat) onSelect(id)/>`. `features` = array `{id, kind:'pad'|'road'|'target'|'alert', color, geojson, dashed?}`.

- [ ] **Step 1:** Tulis tes Playwright `map loads raster tile and zone legend`: login, buka `/baseline`, tunggu request range ke `.pmtiles` berstatus 206, lalu pastikan legenda memuat "LSD (Demo)".
- [ ] **Step 2–3:** FAIL → implementasi kartografi sesuai Design Brief §5.2.
  - Panggil `maplibregl.addProtocol('pmtiles', new Protocol().tile)` sekali di root.
  - Arsiran Demo memakai `fill-pattern` dari gambar kanvas yang didaftarkan `map.addImage`.
  - Komponen dimuat `dynamic(() => import(...), {ssr:false})`.
  - Atribusi wajib ditampilkan.
- [ ] **Step 4:** PASS. Commit `feat(web): MapLibre geo map with PMTiles layers and demo hatching`.

### Task 2.3: Halaman `/siting` · Agen: **S**

**Files:**
- Create: `web/app/(main)/siting/{page,controls,option-card,cost-bar,math-panel,headline}.tsx`, `web/app/(main)/siting/runs/[id]/page.tsx`, `web/lib/headline.ts`, `web/lib/headline.test.ts`

**Interfaces:**
- Consumes: `web/workers/siting.worker.ts` (Task 1.8), `GET /v1/params`, `POST/GET /v1/siting/runs`, `GET /v1/targets`, `<GeoMap/>`, komponen UI. Alur: **Jalankan** → worker menghitung → hasil tampil langsung → POST hasil ke API → URL berganti ke `/siting/runs/[id]`. Bila POST gagal, hasil tetap tampil dengan banner "Belum tersimpan" + tombol coba lagi.
- Produces: `sitingHeadline(result, lang): string`.

- [ ] **Step 1:** Tulis tes Vitest:
  - `headline best option no LSD`: hasil fixture (K.well_debt 1.476; A.well_debt 768; ΔRp 154 juta; A.area_lsd 0) → "Lokasi A memangkas 707 tCO₂ (−48% utang karbon sumur) dan Rp154 juta dibanding lokasi konvensional, tanpa menyentuh LSD."
  - `headline already optimal` → "Lokasi konvensional sudah yang termurah untuk target ini."
  - `headline no feasible` → kalimat App Flow §5
  - Varian EN untuk ketiganya
- [ ] **Step 2–3:** FAIL → implementasi layout Design Brief §6.1–6.2. Tombol **Jalankan** eksplisit. Kartu opsi dapat diklik dan tersinkron dengan peta. MathPanel menampilkan `cost_components`, `area_by_class`, `rejected_counts`, dan parameter efektif dengan tag asal. Tombol "Ajukan lokasi X" dinonaktifkan sampai Task 2.4.
- [ ] **Step 4:** PASS. Uji manual di produksi: T-01 → hasil ≤ 3 detik. Commit `feat(web): smart siting hero page`.

### Task 2.4: Proposal, tugas, aktivitas · Agen: **S**

**Files:**
- Create: `api/app/routers/{proposals,tasks,activity}.py`, `api/app/workflow.py`, `api/tests/routers/test_proposals.py`, `web/app/(main)/tasks/{page,task-card}.tsx`, `web/components/ui/activity-log.tsx`
- Modify: `web/app/(main)/siting/option-card.tsx` (aktifkan "Ajukan")

**Interfaces:**
- Produces:
  - `workflow.TRANSITIONS: dict[tuple[str, str], set[str]]` (App Flow §4.1)
  - `workflow.next_task(state) -> (role, title_id, title_en, due_days)`
  - Saat `approved`, `app.well` dibuat dari opsi (salin `pad_geom`, `road_geom`, `area_by_class`, nama `"<target>-<label>"`, mis. `T-02-A`)

- [ ] **Step 1:** Tulis tes:
  - Matriks: setiap pasangan (dari, ke, peran) di tabel App Flow §4.1 → 200, dan tiga contoh tidak sah → 409
  - `test_note_required_on_return_and_reject` (400)
  - `test_concurrent_transition_one_wins` (dua thread, `FOR UPDATE`; Review Focus #3)
  - `test_approve_creates_planned_well`
  - `test_activity_appended_each_transition`
  - `test_task_moves_to_next_role`
- [ ] **Step 2–3:** FAIL → implementasi. UI `/tasks`: tab "Tugas saya | Semua". Kartu dengan tombol bernama langkah berikutnya, catatan wajib via dialog bila diperlukan, dan sisa hari tenggat.
- [ ] **Step 4:** PASS. Commit `feat: site proposal workflow, tasks and activity log`.

### Gerbang G2 · Agen: **O**

- [ ] Jalankan langkah 0:00–2:30 App Flow §6 di produksi secara manual. Hasilnya: proposal → disetujui → sumur `planned` terlihat di DB.
- [ ] Bila siting > 3 detik di laptop demo, putuskan: kurangi `road_search_m` default ke 2.000, atau prefetch jendela COG saat halaman dibuka (catat di DECISIONS).

---

## M3 — Halaman bukti (6 Des) · Gerbang G3

Keempat tugas bisa paralel. Masing-masing hanya menyentuh router dan folder halamannya sendiri.

### Task 3.1: Ledger · Agen: **S**

**Files:**
- Create: `api/app/routers/wells.py`, `api/tests/routers/test_wells.py`, `web/app/(main)/ledger/{page,well-table}.tsx`, `web/app/(main)/ledger/[wellId]/{page,payback-chart,restoration-toggle}.tsx`

**Interfaces:**
- Consumes: `well_ledger` (Task 1.7); `ref.carbon_class`; serapan situs tertaut (`annual_removal`, Task 1.9).
- Produces: `GET /v1/wells` → `[{id, name, status, land_t, diesel_t, total_t, payback_yr, provenance}]`. `GET /v1/wells/{id}` → `LedgerResult` + input.

- [ ] **Step 1:** Tulis tes:
  - `test_well_ledger_uses_area_by_class_and_params`: sumur fixture dengan area paper → 1.476
  - `test_patch_restoration_ratio_changes_payback`
  - `test_only_linked_mandatory_passed_sites_reduce_debt` (P50 via `ledger_removal_t`; situs sukarela tertaut tidak mengubah utang)
- [ ] **Step 2–4:** FAIL → implementasi (Design Brief §6.3, grafik area Recharts, segmented 1:1/3:1 · alami/tanam yang memanggil PATCH) → PASS. Commit `feat: well carbon ledger pages`.

### Task 3.2: Ekonomi · Agen: **S**

**Files:**
- Create: `api/app/routers/economics.py`, `api/tests/routers/test_economics_api.py`, `web/app/(main)/economics/{page,presets,tornado,assumption-sliders}.tsx`

**Interfaces:**
- Consumes: `compute`, `tornado`, `PRESETS` (Task 1.6).
- Produces: `POST /v1/economics/compute {params}` → `{result, tornado, provenance_by_param}`; `GET /v1/economics/presets`.

- [ ] **Step 1:** Tulis tes:
  - `test_compute_phe_dasar_via_api` (17,3 M)
  - `test_latency_under_100ms` (median 20 panggilan)
  - `test_param_out_of_range_400`
- [ ] **Step 2–4:** FAIL → implementasi. Slider debounce 250 ms. Preset `phe_tinggi` menampilkan catatan "tarif dasar dipertahankan (sesuai Tabel V paper)". Tornado memakai warna `#D9822B`/`#2E6FB0`. Muat skill `dataviz` sebelum menulis grafik. → PASS. Commit `feat: economics simulator`.

### Task 3.3: Cek Data + Peta Karbon · Agen: **S**

**Files:**
- Create: `api/app/routers/trust.py`, `api/tests/routers/test_trust.py`, `web/app/(main)/trust/{page,gate-card,assumption-table,kehati-trap}.tsx`, `web/app/(main)/baseline/{page,pixel-inspector}.tsx`

**Interfaces:**
- Produces: `GET /v1/trust` → `{validation_runs, parameters, data_sources, carbon_classes, kehati_inventory, engine_carbon_source}`.

- [ ] **Step 1:** Tulis tes:
  - `test_trust_contains_all_seeded_parameters`
  - `test_gate_card_states_reference_is_not_field_plots`: string `reference` diteruskan
  - `test_kehati_factor_29_to_41`: rasio reanalisis/kajian Jombang ≈ 29, Blitar ≈ 41 (dihitung dari `stock_tc_*`, toleransi ±1)
- [ ] **Step 2–4:** FAIL → implementasi. Kartu jebakan memakai format "temuan → yang akan rusak → yang kami lakukan" (pola caliber). `/baseline` menampilkan toggle lapisan + pixel inspector (klien membaca COG `inspect` via `geotiff.js` + `GET /v1/zones/at`) + kartu gerbang. → PASS. Commit `feat: trust and carbon baseline pages`.

### Task 3.4: Retrospektif · Agen: **S**

**Files:**
- Create: `api/app/routers/retro.py`, `api/tests/routers/test_retro.py`, `web/app/(main)/retro/page.tsx`

**Interfaces:**
- Consumes: `db/seed/siting_fixtures.json` entri `R-01` (dibuat `precompute-siting.ts`, Task 1.8, dengan `conventionalRule='nearest_lsd80'`, `padHa=3.5`). Seed memuatnya ke `app.siting_run` dengan `computed_by='precompute'`.
- Produces: `GET /v1/retro` → `{actual: SiteOption, optimized: SiteOption, delta, label:'Rekonstruksi ilustratif; koordinat sumur asli tidak publik.'}`. Data dibaca dari run R-01 yang tersimpan, tanpa hitung ulang di server.

- [ ] **Step 1:** Tulis tes:
  - `test_actual_is_3_5ha_and_mostly_lsd` (|luas − 3,5| ≤ 0,15 ha, ≥ 80% di LSD-Demo, via `conventional_rule='nearest_lsd80'`)
  - `test_optimized_reduces_lsd_area`
  - `test_label_present`
- [ ] **Step 2–4:** FAIL → implementasi (TRD §5.4 retrospektif; opsi `actual` = rank 0, `optimized` = rank 1) → PASS. Commit `feat: phase-0 retrospective page`.

### Gerbang G3 · Agen: **O** (+ **H** menjalankan checklist Design Brief §10 untuk 4 halaman ini)

---

## M4 — Kepatuhan, AI, bahasa (7 Des) · Gerbang G4

### Task 4.1: Footprint Watch · Agen: **S**

**Files:**
- Create: `api/app/routers/alerts.py`, `api/tests/routers/test_alerts.py`, `web/app/(main)/watch/{page,alert-list,alert-detail}.tsx`
- Modify: `api/app/routers/wells.py` (saat status → `drilling`, buat baris `app.permit` demo; TRD §5.4)

**Interfaces:**
- Consumes: `classify_alert` (Task 1.9), `ref.change_candidate`, zona izin.
- Produces:
  - `GET /v1/alerts`
  - `POST /v1/alerts/{id}/transition` (App Flow §4.3)
  - `POST /v1/alerts/simulate {well_id}`
  - `POST /v1/admin/ingest-alerts?aoi=` (mengubah `change_candidate` yang beririsan dengan buffer 500 m sumur aktif menjadi alert)

- [ ] **Step 1:** Tulis tes:
  - `test_simulate_creates_pelanggaran_demo_alert_with_task`
  - `test_false_positive_requires_note`
  - `test_only_hsse_can_transition`
  - `test_ingest_is_idempotent`
  - `test_drilling_creates_demo_permit`
  - `test_simulate_on_seeded_blr_well_is_pelanggaran_with_exposure` (eksposur > 0)
  - `test_simulate_rejects_well_without_permit_409`
- [ ] **Step 2–4:** FAIL → implementasi → PASS. Commit `feat: footprint watch alerts and incident workflow`.

### Task 4.2: Restoration MRV · Agen: **S**

**Files:**
- Create: `api/app/routers/restoration.py`, `api/app/storage.py`, `api/tests/routers/test_restoration.py`, `web/app/(main)/restoration/{page,site-card}.tsx`, `web/app/(main)/restoration/[siteId]/{page,monitoring-form}.tsx`

**Interfaces:**
- Consumes: `assess`, `annual_removal`, `offset_ready_t` (Task 1.9).
- Produces:
  - `GET /v1/restoration/sites` → `{sites, offset_ready_t, provenance}`
  - `POST /v1/restoration/sites/{id}/events` (multipart)
  - `POST /v1/restoration/sites/{id}/verify` (verifikator)
  - `storage.put_evidence(bytes, content_type) -> path`
  - `storage.signed_url(path, ttl=3600) -> str`

- [ ] **Step 1:** Tulis tes:
  - `test_event_assessed_and_status_updated`
  - `test_verify_mandatory_409`
  - `test_offset_ready_uses_p05_voluntary_verified_only`
  - `test_upload_rejects_wrong_type_and_over_10mb_without_side_effects` (Review Focus #5)
  - `test_evidence_url_is_signed`
- [ ] **Step 2–4:** FAIL → implementasi → PASS. Commit `feat: restoration MRV with mandatory/voluntary accounts`.

### Task 4.3: AI writer · Agen: **S**

**Files:**
- Create: `api/app/ai/{facts,rules,writer}.py`, `api/app/routers/ai.py`, `api/tests/test_ai.py`, `web/components/ui/ai-brief.tsx`
- Modify: `web/app/(main)/siting/page.tsx`, `web/app/(main)/economics/page.tsx` (pasang `<AiBrief/>`)

**Interfaces:**
- Produces:
  - `POST /v1/ai/siting-brief {run_id, lang}` dan `POST /v1/ai/memo {params, lang}` → `{text, source}`
  - `writer.write(kind, facts, lang) -> (text, source)`

- [ ] **Step 1:** Tulis tes:
  - `test_template_when_no_key`: tanpa env key, `source=='template'` dan teks memuat angka `co2` dari fakta yang diformat ID
  - `test_request_cannot_inject_numbers`: body dengan field angka tambahan → 422
  - `test_hourly_cap_falls_back_to_template`
  - `test_openai_timeout_falls_back` (httpx mock)
  - `test_rules_id_forbid_claims`: `RULES_ID` memuat larangan PRD §9
- [ ] **Step 2–4:** FAIL → implementasi (TRD §8). Chip UI "Ditulis dari template" bila `source=='template'`. → PASS. Commit `feat: AI writer with template fallback`.

### Task 4.4: Bahasa EN · Agen: **H**

**Files:**
- Modify: semua `web/app/(main)/**/*.tsx` dan `web/components/**/*.tsx` yang memakai `t(id, en)` dengan argumen EN kosong atau sama dengan ID

**Interfaces:**
- Consumes: glosarium Design Brief §7.

- [ ] **Step 1:** Jalankan `grep -rn "t(\"" web/app web/components | grep -v ", \""` (atau setara) untuk daftar string tanpa EN. Laporkan jumlahnya.
- [ ] **Step 2:** Isi terjemahan EN memakai glosarium Design Brief §7 secara persis. Jangan ubah teks ID.
- [ ] **Step 3:** Jalankan `npm run build` dan `npx vitest run` → lulus. Commit `chore(web): English strings`.

### Task 4.5: Demo state, reset, ekspor · Agen: **S**

**Files:**
- Create: `db/seed/030_demo_state.py`, `api/app/routers/{admin,export}.py`, `api/tests/routers/test_admin_export.py`

**Interfaces:**
- Consumes: `db/seed/siting_fixtures.json` (Gerbang G1, entri T-02, T-03, T-04, R-01). Seed hanya membaca JSON dan menulis DB, tanpa hitung raster. Dengan begitu reset tetap jalan di Render 0,1 CPU.
- Produces:
  - `POST /v1/admin/reset-demo` (admin) → state Schema §5
  - `GET /v1/export/siting/{run_id}.geojson|.csv`
  - `GET /v1/export/ledger.csv`

- [ ] **Step 1:** Tulis tes:
  - `test_reset_restores_known_counts` (2 sumur `drilling` + 2 izin, 2 situs, 1 alert `pantau`, 1 proposal `mgmt_review` T-02 + 1 tugas manajer; Schema §5)
  - `test_reset_admin_only`
  - `test_export_csv_columns` (kolom persis: rank, area_total_ha, area_forest_ha, area_lsd_ha, co2_loss_t, cost_rp, dist_to_target_m, provenance)
  - `test_geojson_has_pad_and_road_features`
- [ ] **Step 2–4:** FAIL → implementasi → PASS. Commit `feat: demo reset and evidence exports`.

### Gerbang G4 · Agen: **O**

---

## M5 — QA & freeze (8 Des, freeze 18.00 WIB) · Gerbang G5

### Task 5.1: E2E jalur demo · Agen: **S**

**Files:**
- Create: `web/tests/e2e/demo-path.spec.ts`, `web/playwright.config.ts` (baseURL dari env `E2E_BASE_URL`)

- [ ] **Step 1:** Tulis spec yang mengikuti tabel App Flow §6 langkah demi langkah:
  - reset demo (admin API)
  - login raka → jalankan T-01 → assert 4 kartu opsi dan headline tidak kosong
  - geser harga karbon → jalankan → ranking tersimpan berbeda **atau** headline berubah
  - ajukan opsi rank 1 (label A) → switch ke sari → teruskan, bayu → teruskan, laras → setujui (rantai penuh)
  - laras setujui proposal seed T-02 (langkah naskah demo)
  - buka ledger sumur T-02-A → assert total_t > 0
  - `/watch?aoi=blr` simulasikan → alert "Pelanggaran" dengan eksposur > 0
  - `/economics` preset PHE dasar → teks "17,3"
  - `/trust` → teks "29"
- [ ] **Step 2:** `E2E_BASE_URL=<prod> npx playwright test demo-path` → PASS 3× berturut-turut (`--repeat-each=3`).
- [ ] **Step 3:** Commit `test(e2e): judge demo path`.

### Task 5.2: Checklist keterbacaan & aksesibilitas · Agen: **H** (keputusan oleh **O**)

- [ ] Jalankan Lighthouse (aksesibilitas) pada `/siting`, `/ledger/[id]`, `/economics`, lalu laporkan skor mentah.
- [ ] Ambil screenshot 375 px dan 1920 px setiap halaman ke `prototype/docs/screenshots/`.
- [ ] Centang checklist Design Brief §10 dengan bukti (path screenshot / baris). Item gagal dilaporkan, tidak diperbaiki sendiri.

### Task 5.3: Review keamanan · Agen: **S** (`kc-reviewer` mode keamanan)

- [ ] Periksa endpoint tulis × peran, SQL parameterized, upload, rahasia di repo (`git grep -nE "sk-|service_role|postgres://"` harus kosong), cookie flags, dan CORS. Laporkan temuan dengan tingkat. Temuan tingkat tinggi menjadi kartu perbaikan dari **O**.

### Task 5.4: Freeze · Agen: **O** (+ pengguna)

- [ ] Isi X/Y/Z di naskah demo (App Flow §6) dari run produksi T-01 setelah reset.
- [ ] Aktifkan `keepalive.yml` (7–9 Des). Pastikan `/v1/healthz` hijau dari dua jaringan berbeda.
- [ ] Gladi **cadangan tanpa Render**: jalankan API lokal + `cloudflared tunnel --url http://localhost:8000`, set `API_URL` Vercel ke URL tunnel di *preview deployment*, lalu jalankan E2E sekali. Catat langkahnya di DECISIONS.
- [ ] Pengguna merekam **video cadangan** jalur demo (layar + suara).
- [ ] Tag rilis `prototype-r1`. Catat URL dan versi data (`ref.raster_layer.version`) di DECISIONS.

---

## Cut list (dijalankan O bila gerbang gagal, urut dari yang dipotong duluan)

1. Toggle EN (Task 4.4). UI tetap ID.
2. AI memo ekonomi (ringkasan siting tetap dipertahankan).
3. Ingest alert otomatis `change_candidate` (tombol simulasi tetap ada).
4. Unggah bukti restorasi (form tanpa file tetap ada).
5. `/retro` (dipindah ke slide deck).
6. Model AGB v0 (lapisan dan gerbang tidak tampil; engine sudah memakai `frl_class`). Kartu Cek Data menyatakan "model menunggu plot Fase 1".

**Tidak pernah dipotong:** Siting + alur persetujuan, Ledger, Ekonomi, Cek Data (jebakan Kehati + register asumsi), dan tag asal.

## R2 — Jalur produk (ringkas; direncanakan ulang oleh O setelah 9 Des)

| Epik | Isi |
|---|---|
| Data resmi | Poligon PPKH/KKPR dan LSD dari SKK Migas/ATR-BPN; koordinat sumur; ganti semua `provenance='demo'` |
| Kalibrasi lapangan | 60 plot SNI 7724 (Kehati + WK); gerbang validasi terhadap plot, bukan CCI; kurva laju berbasis umur dari data |
| Watch produksi | Ingest mingguan GitHub Actions/cron; integrasi alert terintegrasi GFW/RADD; notifikasi email HSSE |
| Platform | Deploy di lingkungan TI PHE (atau Render/hosting berbayar tanpa sleep); siting dihitung ulang di server; SSO/OIDC; bucket privat + URL bertanda tangan; MVT; `REVOKE` audit log; PWA |
| Integrasi | Ekspor ke dokumen PPKH/AMDAL; laporan PROPER; tautan ke perencanaan pengeboran |

## Perubahan hosting gratis tanpa Railway (1 Des 2026, keputusan pengguna)

| Sebelum | Sesudah | Alasan |
|---|---|---|
| FastAPI di Railway (berbayar ±US$5/bln) | FastAPI di **Render Free** | Gratis, login GitHub, tanpa kartu kredit |
| TiTiler di Railway | **PMTiles statis** di Supabase Storage (dirender pipeline) | Satu layanan lebih sedikit, tanpa server tile |
| Engine siting Python di API | Engine siting **TypeScript di Web Worker** + validasi invarian di API | Render Free hanya 0,1 CPU / 512 MB, sehingga siting di server bisa ≥ 10 detik |
| Cache COG di disk API | COG dibaca langsung klien via HTTP range | Filesystem Render ephemeral |
| Seed & retro memanggil engine Python | Fixture `siting_fixtures.json` dari skrip Node | Engine siting hanya ada satu (TS) |
| — | Keepalive cron 7–9 Des + cadangan Cloudflare quick tunnel | Render tidur 15 menit, Supabase pause 7 hari |

## Keputusan orkestrator dari builder check (1 Des 2026)

Reviewer builder (subagen Sonnet) membaca semua dokumen dan mengajukan 12 pertanyaan. Semuanya diputuskan orkestrator dan sudah dimasukkan ke dokumen. Orkestrator menyalinnya ke `DECISIONS.md` di Task 0.1.

1. Demo menyetujui proposal **T-02** hasil seed yang sudah berada di `mgmt_review`. Rantai persetujuan tetap penuh, dan E2E menguji rantai penuh.
2. Persentase di headline dihitung terhadap **total utang karbon sumur** (lahan + solar), sama dengan paper.
3. Label opsi: **K** = konvensional, **A** = termurah, lalu B dan C.
4. Biaya jalan: sel jalan lama = 0; built-up dan air tidak boleh dilintasi jalan baru; luas jalan baru dihitung sekali.
5. Engine R1 selalu memakai `frl_class`. Toggle model dipindah ke R2.
6. Demo Watch memakai sumur seed di `blr` yang tepinya ≤ 50 m dari kawasan hutan.
7. Rekening wajib mengurangi utang Ledger (P50). Rekening sukarela masuk siap offset (P5, `verified`). Tidak ada hitung ganda.
8. Kontrak cost stack terdiri dari 8 band dengan kode kelas 1–9. Buffer permukiman dan lereng maksimum adalah parameter pipeline.
9. Retrospektif memakai `conventional_rule='nearest_lsd80'`, dengan footprint persegi panjang dan toleransi ±0,15 ha.
10. Rentang parameter ekonomi ada di TRD §6.4 dan di-seed sebagai `econ_*`.
11. Izin demo disimpan di `app.permit` (ditulis API). Bank Kehati demo dibuat pipeline. Target demo menjadi pengecualian penulisan `app`.
12. Fallback lokal G0–G4 diizinkan. G5 tetap di produksi.

## Self-review (orkestrator, 1 Des 2026)

- **Cakupan spec:**
  - F1 → 1.8, 2.1, 2.3, 2.4
  - F2 → 1.2–1.4, 3.3
  - F3 → 1.7, 3.1
  - F4 → 1.6, 3.2
  - F5 → 1.5, 1.9, 4.1
  - F6 → 1.9, 4.2
  - F7 → 3.3, 3.4
  - F8 → 2.4
  - F9 → 0.4, 0.5, 4.4
  - Ekspor → 4.5
  - Reset demo → 4.5
  - NFR keamanan → 0.4, 5.3
  - NFR a11y → 5.2
  - Tidak ada celah.
- **Konsistensi nama:** `runSiting`/`SitingResult`/`SiteOption` (TS; JSON snake_case di API), `well_ledger`/`LedgerResult`, `compute`/`EconParams`, `classify_alert`, `assess`/`annual_removal`/`offset_ready_t` dipakai sama di Interfaces semua tugas.
- **Review Focus:** kelima butir punya tes di tugas pemiliknya (2.1, 1.6, 2.4, 0.5, 4.2).
