# Full Paper IDEAS 2026: KehatiCarbon GeoMRV

## Aturan utama

Semua edit lewat `script/`, lalu jalankan `python build.py` dari folder `script/`. File di `output/` dan salinan PDF/DOCX di root proyek adalah hasil generate: jangan diedit manual (perubahan akan tertimpa build berikutnya).

## Cara regenerate

```
cd paper/script
pip install -r requirements.txt
python build.py                 # atau: python build.py --render <folder>  untuk PNG tiap halaman
```

Urutan build: `figures.py` (PNG + cek tumpang-tindih teks) → `checks.py` → DOCX di atas template → PDF via Microsoft Word (`docx2pdf`) → render PNG per halaman → salin PDF/DOCX ke root proyek (nama file sesuai aturan lomba). Build mencetak jumlah halaman dan memberi peringatan bila lebih dari 10.
Alternatif bila Word tidak ada: `soffice --headless --convert-to pdf` (layout bisa sedikit bergeser; cek ulang jumlah halaman).

## Peta file

| File | Isi |
|---|---|
| `script/content.py` | Seluruh teks badan paper: judul, penulis, abstrak, kata kunci, dan `BODY` (bab, paragraf, persamaan, gambar, tabel). Markup: `**tebal**`, `*miring*`, `^{sup}`, `_{sub}`. Placeholder `{MC_P}`, `{MC_P_L1}`, `{LIC_NPV}` diisi dari `economics.py` |
| `script/economics.py` | Model keekonomian (Persamaan 5–6): skenario, tornado, nilai ambang, Monte Carlo, *standby*, lisensi. `python economics.py` mencetak hasil dan `assert` setiap angka Rupiah yang dikutip paper serta konstanta `TORNADO` |
| `script/appendix.py` | Lampiran A (model bisnis + keekonomian lengkap, Tabel A.1–A.15); semua angka dihitung dari `economics.py` |
| `script/references.py` | Daftar pustaka APA 7 (urut alfabet, `n.d.` sebelum tahun) |
| `script/figures.py` | `fig_arsitektur()` = Gambar 1 (flowchart), `fig_tornado()` = Gambar 2. Angka tornado ada di konstanta `TORNADO` |
| `script/build.py` | Pengisian template, gaya tabel IEEE (`ieee_table`), konversi PDF, render |
| `script/kajian_reanalysis.py` | Reanalisis data kajian Taman Kehati Jombang–Blitar (sumber Tabel II); `python kajian_reanalysis.py` mencetak angka dan `assert` angka yang dikutip paper. Tidak dipanggil `build.py` |
| `script/checks.py` | Gagal bila ada em dash, tabel/gambar tak dirujuk di teks, file gambar hilang, pustaka tak dikutip, atau urutan pustaka salah |
| `script/template/` | Template resmi `FORMAT FULL PAPER IDEAS 2026.docx` (kop di header) |
| `AUDIT.md` | Temuan audit draf 2→3, dan audit kajian Taman Kehati + integrasi draf 4 |
| `archive/draft2/`, `archive/draft3/` | Salinan draf sebelumnya |

Folder lama `../paper_build/` sudah usang (diganti folder ini).

## Keputusan yang sudah diambil

- Bahasa Indonesia (wajib lomba). Sitasi APA 7 (wajib guidebook). Tanpa em dash (dicek otomatis).
- Gaya: formal teknis, sudah melalui pass humanize (skill ai-paraphrase, tingkat Sedang). Bold di badan teks hanya untuk istilah yang didefinisikan (gerbang validasi, rekening wajib/sukarela); jangan menambah bold pada angka.
- Alur bab (wajib dari panitia, info 1 Des 2026): 1. Latar Belakang (permasalahan, kajian pustaka dan kesenjangan, tujuan) → 2. Metode (desain penelitian + Tabel III data, 5 modul, metode ekonomi/risiko) → 3. Hasil dan Pembahasan (studi kasus, operasi, K3L, keekonomian dan model bisnis, implementasi + Gantt, kolaborasi dan SDM, risiko, keterbatasan) → 4. Kesimpulan. Subbab dipetakan ke rubrik di `../KNOWLEDGE_BASE.md` bagian 2.
- Batas 10 halaman hanya untuk isi; daftar pustaka dan lampiran tidak dihitung. Nomor halaman di kiri bawah (field PAGE di footer). Lampiran mulai di halaman baru setelah daftar pustaka.
- Tabel gaya IEEE: "TABEL I" + judul *small caps* di atas, hanya tiga garis horizontal, isi 8 pt, catatan di bawah. Gambar: caption di bawah, "Gambar n.".
- Batas 10 halaman, A4, margin 2,5 cm, TNR 12 pt, spasi 1,15 (dari guidebook/template). Spasi setelah paragraf 1,5 pt (draf 4).
- Data Taman Kehati Jawa Timur dikutip sebagai laporan tak terbit (`*Kajian Perolehan Karbon*, n.d.`). Angkanya tidak dipakai mentah: Tabel II menyajikan reanalisis penulis (lihat AUDIT.md draf 4).

## Catatan teknis

- **Batas halaman ketat (draf 6).** Isi berakhir tepat di bawah halaman 10 dan daftar pustaka mulai di puncak halaman 11; `build.py` mencetak "body ends on page N". Penambahan apa pun di badan harus diimbangi pemangkasan. Catatan lama draf 4: halaman 10 menyisakan ±2 baris. Daftar pustaka memakai *widow control*, jadi menambah satu baris di Bab 8 bisa memindahkan satu entri pustaka utuh ke halaman 11. Menambah satu baris pun bisa mendorong pustaka ke halaman 11; setiap penambahan harus diimbangi pemangkasan. Setelah edit apa pun, lihat angka halaman yang dicetak build.
- Gambar 1 sengaja diletakkan setelah subbab 3.2 (bukan tepat setelah dirujuk) agar teks mengisi halaman 3; bila diletakkan lebih awal, muncul celah kosong ±7 baris. Tabel I diletakkan sebelum paragraf kedua Bab 2 dengan alasan yang sama. Catatan Tabel II harus tetap dua baris; baris ketiga mendorong paper ke 11 halaman.
- Tabel dengan lebih dari 5 baris data boleh berlanjut ke halaman berikut (kepala kolom diulang, baris tidak terbelah); tabel pendek dijaga utuh. Lihat `keep=` di `ieee_table`.
- Word mengabaikan lebar sel bila grid kolom tidak diset; `ieee_table` mengeset `tblLayout fixed` dan lebar kolom. Jumlah `widths` tiap tabel = 16 cm (lebar area teks).
- Kop surat ada di header sebagai gambar satu halaman; footer diberi `space_before` 2,2 cm agar teks berhenti di atas logo bawah tanpa mengubah margin 2,5 cm.
- `docx2pdf` kadang melempar `RPC failed` saat menutup Word setelah PDF selesai ditulis; `build.py` menoleransi ini bila PDF lebih baru dari DOCX.
- PDF dikonversi oleh Word dari DOCX yang sama, sehingga isi dan jumlah halaman DOCX dan PDF identik bila dibuka di Word dengan font Times New Roman.

## Checklist sebelum kirim

1. `python build.py` sukses, 10 halaman, `checks ok`.
2. Lihat tiap PNG halaman: tidak ada gambar terpotong, caption terpisah, judul bab yatim, atau tabel tumpang tindih kop.
3. Buka PNG di `script/figures/`: tidak ada teks bertumpuk.
4. Kirim PDF dari root proyek: `PAPERCOMPETITION26_FullPaper_ESGENZ_Universitas Airlangga.pdf`.

## Sumber data

Daftar lengkap di `script/references.py`. Fakta berlabel dan model keekonomian ada di `../KNOWLEDGE_BASE_RISET.md` dan `../reports/Data keekonomian GeoMRV pengeboran.md`.
