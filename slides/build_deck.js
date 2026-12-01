// Deck 5 slide IDEAS 2026 (inti full paper), gaya pitch deck ala IRIS, visual ala deck AGC.
// Jalankan dari folder slides/:  node build_deck.js   lalu   powershell -File embed_fonts.ps1
// Semua angka diambil dari paper/script/content.py dan economics.py (draf terbaru).
const path = require("path");
const pptxgen = require("pptxgenjs");

const A = (f) => path.join(__dirname, "assets", f);
const OUT = path.join(__dirname, "PAPERCOMPETITION26_Presentation_ESGENZ_Universitas Airlangga.pptx");

const F = "Poppins";
const C = {
  ink: "0E3B38", teal: "087B83", teal2: "189C90", green: "32B38A", lime: "91C936", limeB: "C9F24C",
  deep: "073E43", muted: "4C6965", line: "CFE3D8", tint: "E8F3EC", white: "FFFFFF", warm: "C8641E",
  warmTint: "FBEDE2", gold: "FFD336",
};
const NAV = [
  { label: "Masalah", fill: "073E43", txt: C.white },
  { label: "Solusi & Metode", fill: "087B83", txt: C.white },
  { label: "Dampak & Keekonomian", fill: "32B38A", txt: C.white },
  { label: "Implementasi & Risiko", fill: "91C936", txt: C.deep },
];

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.title = "KehatiCarbon GeoMRV - IDEAS 2026";
pres.author = "Tim ESGENZ, Universitas Airlangga";
pres.theme = { headFontFace: F, bodyFontFace: F };

// ---------- helpers ----------
// "**tebal**", "_{sub}" dan "₂" menjadi run terpisah agar subskrip tidak bergantung pada glyph font.
function runs(text, base = {}) {
  const out = [];
  const parts = text.split(/(\*\*[^*]+\*\*|_\{[^}]+\}|₂)/).filter((s) => s !== "");
  for (const p of parts) {
    if (p.startsWith("**")) out.push({ text: p.slice(2, -2), options: { ...base, bold: true } });
    else if (p.startsWith("_{")) out.push({ text: p.slice(2, -1), options: { ...base, subscript: true } });
    else if (p === "₂") out.push({ text: "2", options: { ...base, subscript: true } });
    else out.push({ text: p, options: { ...base } });
  }
  return out;
}
// Beberapa paragraf: [[teks, opsiRun], ...] -> satu array run dengan breakLine.
// Opsi paragraf (bullet, paraSpaceAfter) hanya dipasang di run pertama: pptxgenjs memulai
// paragraf baru di setiap run yang ber-bullet.
const PARA_KEYS = ["bullet", "paraSpaceAfter"];
function paras(list) {
  const out = [];
  list.forEach(([t, o = {}], i) => {
    const runOpts = Object.fromEntries(Object.entries(o).filter(([k]) => !PARA_KEYS.includes(k)));
    const paraOpts = Object.fromEntries(Object.entries(o).filter(([k]) => PARA_KEYS.includes(k)));
    const r = runs(t, runOpts);
    Object.assign(r[0].options, paraOpts);
    if (i < list.length - 1) r[r.length - 1].options.breakLine = true;
    out.push(...r);
  });
  return out;
}
const BUL = { indent: 11 };
const NUM = { type: "number", indent: 14 };
function text(slide, content, o) {
  const body = typeof content === "string" ? runs(content, {}) : content;
  slide.addText(body, { fontFace: F, margin: 0, isTextBox: true, valign: "top", color: C.ink, ...o });
}
function card(slide, x, y, w, h, o = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: o.r ?? 0.08,
    fill: { color: o.fill || C.white, transparency: o.transparency || 0 },
    line: { color: o.line || C.line, width: o.lineW ?? 0.75 },
    shadow: o.shadow === false ? undefined : { type: "outer", color: "0E3B38", opacity: 0.12, blur: 6, offset: 1.5, angle: 90 },
  });
}
function pill(slide, x, y, w, h, label, fill, color, size = 9.5) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: h / 2, fill: { color: fill }, line: { color: fill } });
  text(slide, label, { x, y, w, h, align: "center", valign: "middle", fontSize: size, bold: true, color, charSpacing: 1 });
}
function header(slide, num, label, titleA, titleB, sub) {
  slide.background = { path: A("bg_light.jpg") };
  slide.addImage({ path: A("agc/logo_pill.png"), x: 10.95, y: 0.24, w: 1.95, h: 0.436 });
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.45, y: 0.33, w: 0.34, h: 0.09, rectRadius: 0.045, fill: { color: C.lime }, line: { color: C.lime } });
  text(slide, `${num}  |  ${label}`, { x: 0.9, y: 0.24, w: 8, h: 0.27, fontSize: 10.5, bold: true, color: C.teal, charSpacing: 1.5 });
  text(slide, [
    { text: titleA, options: { color: C.ink, bold: true } },
    { text: titleB, options: { color: C.teal2, bold: true } },
  ], { x: 0.45, y: 0.52, w: 10.3, h: 0.82, fontSize: 22, valign: "middle" });
  text(slide, sub, { x: 0.45, y: 1.36, w: 12.4, h: 0.32, fontSize: 12.5, italic: true, color: C.muted });
}
function nav(slide, active) {
  const w = 13.333 / 4;
  NAV.forEach((n, i) => {
    const on = i === active;
    const y = on ? 7.02 : 7.12;
    slide.addShape(pres.shapes.ROUND_2_SAME_RECTANGLE, {
      x: i * w + 0.03, y, w: w - 0.06, h: 7.5 - y, rectRadius: 0.08,
      fill: { color: n.fill, transparency: on ? 0 : 55 }, line: { color: n.fill, transparency: on ? 0 : 55 },
    });
    text(slide, n.label, { x: i * w, y, w, h: 7.5 - y, align: "center", valign: "middle", fontSize: on ? 12 : 10.5, bold: on, color: on ? n.txt : C.deep });
  });
}
function source(slide, t) {
  text(slide, t, { x: 0.45, y: 6.74, w: 12.4, h: 0.24, fontSize: 9, italic: true, color: C.muted, valign: "middle" });
}
// Ikon Tabler (PNG dari make_assets.py). "FFFFFF" untuk di atas warna, "073E43" untuk di atas lime.
const ICON = (name, col = "FFFFFF") => A(`icons/png/${name}_${col}.png`);
function icon(slide, name, x, y, size, col = "FFFFFF") {
  slide.addImage({ path: ICON(name, col), x, y, w: size, h: size, altText: name });
}
// Motif ikon: lingkaran berwarna + ikon garis di tengah.
function iconCircle(slide, name, x, y, d, fill, col = "FFFFFF") {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill } });
  icon(slide, name, x + d * 0.2, y + d * 0.2, d * 0.6, col);
}
function chevron(slide, x, y, w, h, label, fill, ic, color = C.white) {
  slide.addShape(pres.shapes.PENTAGON, { x, y, w, h, fill: { color: fill }, line: { color: fill } });
  icon(slide, ic, x + 0.14, y + (h - 0.28) / 2, 0.28, color === C.white ? "FFFFFF" : "073E43");
  text(slide, label, { x: x + 0.52, y, w: w - 0.8, h, valign: "middle", fontSize: 12, bold: true, color });
}

// =====================================================================================
// SLIDE 1 - Sampul + hook
// =====================================================================================
{
  const s = pres.addSlide();
  s.background = { path: A("bg_cover.jpg") };
  s.addImage({ path: A("agc/logo_pill.png"), x: 10.95, y: 0.24, w: 1.95, h: 0.436 });
  text(s, "PAPER COMPETITION IDEAS 2026  ·  ONE ALLIANCE, ENDLESS IDEAS", { x: 0.45, y: 0.3, w: 8, h: 0.3, fontSize: 10.5, bold: true, color: C.limeB, charSpacing: 1.5 });
  s.addImage({ path: A("agc/logo_kc.png"), x: 0.45, y: 0.72, w: 4.5, h: 4.5 * 1033 / 2710 });
  text(s, [
    { text: "GeoAI ", options: { color: C.white } },
    { text: "Pengeboran Rendah Karbon ", options: { color: C.limeB } },
    { text: "dari Pemilihan Lokasi hingga Restorasi Lahan", options: { color: C.white } },
  ], { x: 0.45, y: 2.55, w: 6.5, h: 0.95, fontSize: 21, bold: true, valign: "middle" });
  text(s, "Dekarbonisasi pengeboran dimulai sebelum spud: dari lokasi sumur, bukan hanya dari rig.", { x: 0.45, y: 3.55, w: 6.5, h: 0.4, fontSize: 13, italic: true, color: C.white });

  const stats = [
    ["≈6×", "karbon lahan dibanding emisi solar rig (±1.261 vs ±214 tCO₂ per sumur)", "trees"],
    ["−48%", "utang karbon satu sumur setelah Smart Siting memindahkan lokasi", "trending-down"],
    ["Rp17,3 M", "NPV 5 tahun skala PHE; impas pada ±33 sumur per tahun", "report-money"],
  ];
  stats.forEach(([big, lab, ic], i) => {
    const x = 0.45 + i * 2.2;
    card(s, x, 4.1, 2.08, 1.12, { fill: C.deep, transparency: 22, line: C.lime, lineW: 1, shadow: false });
    text(s, big, { x: x + 0.14, y: 4.17, w: 1.45, h: 0.45, fontSize: 21, bold: true, color: C.limeB, valign: "middle" });
    iconCircle(s, ic, x + 1.58, 4.18, 0.4, C.limeB, "073E43");
    text(s, runs(lab), { x: x + 0.14, y: 4.6, w: 1.85, h: 0.58, fontSize: 9.5, color: C.white });
  });

  const team = [
    ["team_tomy.png", "Tomy Alvindo Danu Argo", "Ketua · K3"],
    ["team_faiz.png", "Faiz Iqbal I'tishom", "Teknologi Sains Data"],
    ["team_devian.png", "M. Devian Rhefanza Rafi Zackary", "Teknologi Sains Data"],
  ];
  team.forEach(([img, name, prodi], i) => {
    const x = 0.45 + i * 2.2;
    s.addImage({ path: A("agc/" + img), x: x + 0.56, y: 5.36, w: 0.97, h: 0.95 });
    text(s, name, { x: x - 0.1, y: 6.33, w: 2.28, h: 0.26, fontSize: 9.5, bold: true, color: C.white, align: "center" });
    text(s, prodi, { x: x - 0.1, y: 6.58, w: 2.28, h: 0.24, fontSize: 9, color: C.limeB, align: "center" });
  });

  s.addImage({ path: A("siting_browser.png"), x: 7.1, y: 1.2, w: 5.8, h: 5.8 * 1644 / 2480,
    shadow: { type: "outer", color: "000000", opacity: 0.35, blur: 12, offset: 4, angle: 90 } });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.1, y: 5.2, w: 5.8, h: 0.4, rectRadius: 0.2, fill: { color: C.limeB }, line: { color: C.limeB } });
  icon(s, "device-desktop-analytics", 7.25, 5.25, 0.3, "073E43");
  text(s, "PROTOTIPE BERJALAN (TRL 3–4)  ·  kehaticarbon-geomrv.vercel.app", { x: 7.6, y: 5.2, w: 5.25, h: 0.4, align: "center", valign: "middle", fontSize: 10, bold: true, color: C.deep, charSpacing: 0.3 });
  text(s, "Smart Siting di AOI Sukowati, Bojonegoro: tiga alternatif lokasi dibandingkan dalam tCO₂ dan Rupiah (data demo).",
    { x: 7.1, y: 5.68, w: 5.8, h: 0.5, fontSize: 10, italic: true, color: C.white, align: "center" });

  s.addImage({ path: A("footer_empty.png"), x: -0.26, y: 7.03, w: 13.56, h: 13.56 * 202 / 5743 });
  text(s, [
    { text: "KehatiCarbon GeoMRV", options: { bold: true } },
    { text: "  ·  Tim ESGENZ  ·  Universitas Airlangga", options: {} },
  ], { x: 2.45, y: 7.03, w: 9, h: 0.47, fontSize: 12, color: C.white, valign: "middle" });

  s.addNotes(
`[0:00–1:00] Selamat pagi, kami Tim ESGENZ dari Universitas Airlangga.
Selama ini dekarbonisasi pengeboran identik dengan rig: elektrifikasi, gas blending, hemat solar. Paper kami menunjukkan bahwa pada sumur di lahan bervegetasi, karbon terbesar justru hilang saat lahan dibuka untuk well pad dan jalan akses. Pada sumur ilustratif 4 hektare, karbon lahan sekitar 1.261 ton CO2, hampir enam kali emisi solar rig yang sekitar 214 ton.
Karena itu kami mengusulkan KehatiCarbon GeoMRV: platform GeoAI dan Digital MRV yang bekerja sejak sebelum spud. Dengan Smart Siting, utang karbon satu sumur turun 48 persen, dan pada skala PHE platform ini memberi NPV lima tahun sekitar Rp17,3 miliar dengan titik impas sekitar 33 sumur per tahun.
Di kanan adalah prototipe yang sudah berjalan, saat ini di TRL 3 sampai 4.`);
}

// =====================================================================================
// SLIDE 2 - Masalah
// =====================================================================================
{
  const s = pres.addSlide();
  header(s, "01", "LATAR BELAKANG & PERMASALAHAN", "Sumur tertahan karena status lahan. ", "Karbon terbesarnya pun ada di lahan.",
    "Dekarbonisasi pengeboran selama ini berfokus pada rig, padahal keputusan yang paling menentukan terjadi saat lokasi sumur dipilih.");

  pill(s, 0.45, 1.8, 1.9, 0.28, "APA KATA DATA", C.warm, C.white, 9.5);
  const rows = [
    ["617 / 832", "sumur eksploitasi rencana 2026 belum dibor hingga Juni 2026, terutama karena **izin pembebasan lahan**, padahal 824 sumur sudah memiliki UKL-UPL.", "map-pin-off"],
    ["3,5 ha", "Sumur eksplorasi **Banyugeni-001** (Bojonegoro) tertahan di **lahan sawah dilindungi (LSD)**; di Kalimantan–Sulawesi banyak lokasi berada di kawasan hutan.", "plant-2"],
    ["≈6×", "Pada sumur ilustratif 4 ha, **karbon lahan** yang hilang (±1.261 tCO₂) hampir enam kali **emisi solar rig** (±214 tCO₂), dan jarang dihitung per sumur.", "flame"],
    ["≥29×", "Valuasi manual **Taman Kehati** (1.158 pohon, Jombang–Blitar) meremehkan stok karbon pohon: persamaan tanpa suku tinggi dan satuan yang tercampur.", "alert-triangle"],
  ];
  rows.forEach(([big, desc, ic], i) => {
    const y = 2.18 + i * 0.96;
    card(s, 0.45, y, 7.6, 0.86);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.45, y, w: 1.65, h: 0.86, rectRadius: 0.08, fill: { color: C.warmTint }, line: { color: C.line, width: 0.75 } });
    text(s, big, { x: 0.47, y, w: 1.61, h: 0.86, fontSize: 19, bold: true, color: C.warm, align: "center", valign: "middle" });
    iconCircle(s, ic, 2.2, y + 0.2, 0.46, C.warm);
    text(s, runs(desc), { x: 2.8, y: y + 0.06, w: 5.18, h: 0.74, fontSize: 10.5, valign: "middle" });
  });

  // Kesenjangan: matriks posisi terhadap solusi yang ada (Tabel I paper)
  card(s, 8.25, 1.8, 4.63, 4.15);
  iconCircle(s, "puzzle", 12.33, 1.9, 0.42, C.teal);
  text(s, "KESENJANGAN", { x: 8.45, y: 1.92, w: 3.8, h: 0.26, fontSize: 10, bold: true, color: C.teal, charSpacing: 1.5 });
  text(s, "Solusi yang ada menangani potongan masalah secara terpisah", { x: 8.45, y: 2.17, w: 3.85, h: 0.5, fontSize: 12, bold: true });
  // Teks sel, bukan glyph ●/◐: Poppins tidak punya glyph itu dan Canva akan menggantinya.
  const Y = "Ya", P = "Parsial", N = "–";
  const hdr = (t) => ({ text: t, options: { bold: true, fontSize: 8.5, color: C.white, fill: { color: C.teal }, align: "center", valign: "middle" } });
  const cell = (t, hi) => ({ text: t, options: { fontSize: t === P ? 8 : 9, align: "center", valign: "middle", bold: t !== N,
    color: t === Y ? C.white : t === P ? C.deep : "9AB0AA", fill: { color: t === Y ? C.teal : t === P ? "E4F1C8" : hi ? C.tint : C.white } } });
  const name = (t, hi) => ({ text: t, options: { fontSize: 9, valign: "middle", bold: !!hi, color: C.ink, fill: { color: hi ? C.tint : C.white } } });
  const data = [
    ["Penapisan biodiversitas (IBAT, RepRisk)", P, N, N, N],
    ["dMRV kredit karbon (Sylvera, Kanop)", N, N, N, Y],
    ["Tutupan lahan (GFW, SIMONTANA)", N, P, N, P],
    ["Dekarbonisasi rig (elektrifikasi)", N, N, P, N],
    ["KehatiCarbon GeoMRV", Y, Y, Y, Y],
  ];
  const tbl = [[{ text: "Solusi", options: { bold: true, fontSize: 8.5, color: C.white, fill: { color: C.teal }, valign: "middle" } },
    hdr("Siting"), hdr("Batas izin"), hdr("Utang karbon"), hdr("MRV restorasi")]];
  data.forEach((r, i) => { const hi = i === 4; tbl.push([name(r[0], hi), ...r.slice(1).map((v) => cell(v, hi))]); });
  s.addTable(tbl, { x: 8.42, y: 2.75, w: 4.3, colW: [1.7, 0.6, 0.66, 0.66, 0.68], rowH: [0.44, 0.42, 0.42, 0.42, 0.42, 0.42],
    fontFace: F, border: { type: "solid", pt: 0.5, color: C.line }, margin: 0.04 });
  text(s, "Belum ada studi yang memasukkan stok karbon ke biaya well pad lalu menautkannya ke buku karbon per sumur.",
    { x: 8.45, y: 5.4, w: 4.3, h: 0.48, fontSize: 9.5, italic: true, color: C.muted });

  card(s, 0.45, 6.08, 5.2, 0.6, { fill: C.deep, line: C.deep, shadow: false });
  iconCircle(s, "map-pin-search", 0.56, 6.15, 0.46, C.limeB, "073E43");
  text(s, paras([["PERTANYAAN KEPUTUSAN", { fontSize: 8.5, bold: true, color: C.limeB, charSpacing: 1.5 }],
    ["Di mana sumur dibor agar lahan siap, karbon minimum, dan biaya terendah?", { fontSize: 11, bold: true, color: C.white }]]),
    { x: 1.12, y: 6.1, w: 4.45, h: 0.56, valign: "middle" });
  card(s, 5.8, 6.08, 7.08, 0.6, { shadow: false });
  iconCircle(s, "clock-exclamation", 5.9, 6.15, 0.46, C.warm);
  text(s, [
    { text: "Kenapa penting: ", options: { bold: true, color: C.warm } },
    { text: "lokasi yang belum siap menjadi waiting on location dan standby rig (NPT). Satu hari rig darat 750 HP ±USD 15.000 (±Rp244,5 juta); tiap hektare kawasan hutan dikenai PNBP tahunan.", options: {} },
  ], { x: 6.46, y: 6.1, w: 6.35, h: 0.56, fontSize: 10, valign: "middle" });

  source(s, "Sumber: SKK Migas (2026); \"Tiga Sumur Migas Terhambat\" (2026); KLHK (2022); PP 36/2024; Kajian Perolehan Karbon Taman Kehati (n.d.), reanalisis penulis. Penilaian matriks oleh penulis.");
  nav(s, 0);
  s.addNotes(
`[1:00–3:00] Masalahnya ada di lahan. Hingga Juni 2026, 617 dari 832 sumur eksploitasi rencana kerja nasional belum dibor, sebagian besar karena izin pembebasan lahan, padahal 824 sumur sudah punya UKL-UPL. Jadi hambatannya bukan dokumen lingkungan, melainkan status lahan. Contohnya Banyugeni-001 di Bojonegoro yang tertahan di lahan sawah dilindungi.
Lahan yang sama juga menyimpan karbon terbesar: pada sumur 4 hektare, karbon lahan hampir enam kali emisi solar rig, tetapi hampir tidak pernah dihitung per sumur.
Data lapangan pun belum bisa dipercaya begitu saja: valuasi manual Taman Kehati meleset sedikitnya 29 kali karena persamaannya tanpa tinggi pohon dan satuannya tercampur.
Di kanan, solusi yang ada menangani potongan masalah secara terpisah: penapisan biodiversitas, dMRV kredit karbon, peta tutupan lahan, atau dekarbonisasi rig. Belum ada yang menyatukan siting, batas izin, utang karbon per sumur, dan MRV restorasi.
Maka pertanyaan keputusannya: di mana sumur dibor agar lahan siap, karbon minimum, dan biaya terendah? Ini penting karena lokasi yang belum siap berarti waiting on location dan standby rig, sekitar Rp244 juta per hari.`);
}

// =====================================================================================
// SLIDE 3 - Solusi & metode
// =====================================================================================
{
  const s = pres.addSlide();
  header(s, "02", "SOLUSI & METODE", "Satu platform GeoAI untuk seluruh siklus sumur: ", "pilih lokasi, pantau, catat, pulihkan.",
    "Lima modul berbagi satu basis data spasial; Taman Kehati menjadi situs kalibrasi model sekaligus bank restorasi.");

  const mods = [
    ["1", "GeoAI Baseline", "PRA-SITING", "AGB per piksel 10 m dari Sentinel-1/2 + GEDI; selang prediksi 5–95%", "073E43", "satellite"],
    ["2", "Smart Siting", "SEBELUM SPUD", "Permukaan biaya Rupiah: 3 alternatif lokasi beserta selisih ha hutan, ha LSD, tCO₂, dan Rupiah", "087B83", "map-pin-check"],
    ["3", "Footprint Watch", "KONSTRUKSI & OPERASI", "Pembukaan di luar poligon PPKH/KKPR terdeteksi ≤12 hari, notifikasi ke HSSE", "189C90", "radar-2"],
    ["4", "Well Carbon Ledger", "PER SUMUR", "Utang karbon lahan + solar rig dan waktu pengembalian karbonnya", "32B38A", "notebook"],
    ["5", "Restoration MRV", "PASCAOPERASI", "Kerapatan dan persen tumbuh dari drone; rekening wajib dipisah dari sukarela", "5FA83A", "seeding"],
  ];
  mods.forEach(([n, nm, phase, desc, col, ic], i) => {
    const x = 0.45 + i * 2.5, w = 2.38;
    const hero = i === 1;
    card(s, x, 1.8, w, 1.6, { line: hero ? C.lime : C.line, lineW: hero ? 2 : 0.75 });
    s.addShape(pres.shapes.ROUND_2_SAME_RECTANGLE, { x, y: 1.8, w, h: 0.42, rectRadius: 0.08, fill: { color: col }, line: { color: col } });
    icon(s, ic, x + 0.11, 1.87, 0.28);
    text(s, nm, { x: x + 0.47, y: 1.8, w: w - 0.52, h: 0.42, fontSize: 12, bold: true, color: C.white, valign: "middle" });
    text(s, `MODUL ${n}  ·  ${phase}` + (hero ? "  ·  HERO" : ""), { x: x + 0.12, y: 2.28, w: w - 0.2, h: 0.22, fontSize: 8, bold: true, color: hero ? C.warm : C.teal, charSpacing: 0.5 });
    text(s, runs(desc), { x: x + 0.12, y: 2.5, w: w - 0.22, h: 0.85, fontSize: 10 });
  });

  // Tangkapan layar prototipe
  s.addImage({ path: A("siting_browser.png"), x: 0.45, y: 3.55, w: 4.75, h: 4.75 * 1644 / 2480,
    shadow: { type: "outer", color: "0E3B38", opacity: 0.25, blur: 8, offset: 2, angle: 90 } });

  // Inti metode
  card(s, 5.4, 3.55, 7.48, 1.45);
  iconCircle(s, "math-function", 12.36, 3.62, 0.42, C.teal);
  text(s, "INTI METODE  ·  SEMUA SUKU DALAM RUPIAH", { x: 5.58, y: 3.63, w: 6.6, h: 0.24, fontSize: 9.5, bold: true, color: C.teal, charSpacing: 1.5 });
  // Persamaan sebagai gambar (make_assets.py): aman untuk Canva yang tidak mendukung subskrip/Σ/Δ.
  s.addImage({ path: A("equation.png"), x: 5.58, y: 3.98, w: 6.55, h: 6.55 * 140 / 3094, altText: "c_i = PNBP_i + p_c·ΔCO2,i + R_LSD,i + V_bio·I_b,i + K_i;  C(s) = Σ c_i·a_i" });
  text(s, "PNBP kawasan hutan + harga bayangan karbon + lahan pengganti LSD + nilai jasa biodiversitas + konstruksi. Jalan akses dicari dengan Dijkstra; permukiman dan situs budaya menjadi kendala keras; kandidat dibatasi radius pengeboran berarah.",
    { x: 5.58, y: 4.33, w: 7.1, h: 0.62, fontSize: 10, color: C.muted });

  card(s, 5.4, 5.12, 3.68, 1.52);
  iconCircle(s, "shield-check", 8.58, 5.2, 0.42, C.warm);
  text(s, "GERBANG VALIDASI", { x: 5.58, y: 5.2, w: 3.4, h: 0.24, fontSize: 9.5, bold: true, color: C.warm, charSpacing: 1.5 });
  text(s, paras([
    ["Peta baru diteruskan bila:", { bold: true }],
    ["R² ≥ 0,6 (validasi silang blok spasial)", { bullet: BUL }],
    ["≥90% plot uji di dalam selang 90%", { bullet: BUL }],
    ["Satuan dan batas persamaan dicek", { bullet: BUL }],
    ["Gagal: cadangan stok kelas FRL.", { italic: true, color: C.muted }],
  ]), { x: 5.58, y: 5.45, w: 3.42, h: 1.15, fontSize: 10, paraSpaceAfter: 1 });

  card(s, 9.2, 5.12, 3.68, 1.52, { fill: C.deep, line: C.deep, shadow: false });
  iconCircle(s, "sparkles", 12.38, 5.2, 0.42, C.limeB, "073E43");
  text(s, "PEMBEDA", { x: 9.38, y: 5.2, w: 3.4, h: 0.24, fontSize: 9.5, bold: true, color: C.limeB, charSpacing: 1.5 });
  text(s, paras([
    ["Karbon, biodiversitas, dan izin dalam satu satuan Rupiah", { bullet: BUL }],
    ["Utang karbon per sumur: lahan + rig", { bullet: BUL }],
    ["Taman Kehati = situs kalibrasi + bank restorasi", { bullet: BUL }],
  ]), { x: 9.38, y: 5.62, w: 3.4, h: 0.98, fontSize: 10, color: C.white, paraSpaceAfter: 2 });

  source(s, "Data: Sentinel-1/2, GEDI L4B, ESA CCI Biomass, FRL KLHK (2022), poligon PPKH/KKPR/LSD, laporan harian pengeboran, 60 plot SNI 7724. Tangkapan layar prototipe memakai data demo.");
  nav(s, 1);
  s.addNotes(
`[3:00–5:00] Solusi kami adalah KehatiCarbon GeoMRV, satu platform dengan lima modul yang mengikuti siklus hidup sumur.
Modul 1, GeoAI Baseline, memetakan biomassa per piksel 10 meter dari Sentinel-1, Sentinel-2, dan GEDI, lengkap dengan selang ketidakpastian.
Modul 2, Smart Siting, adalah inti platform. Setiap sel lahan diberi biaya dalam Rupiah: PNBP kawasan hutan, harga bayangan karbon, lahan pengganti bila sawah dilindungi, nilai biodiversitas, dan konstruksi. Karena satuannya sama, karbon, biodiversitas, dan izin bisa dibandingkan langsung. Hasilnya tiga alternatif lokasi lengkap dengan selisih hektare hutan, LSD, ton CO2, dan Rupiah, seperti di tangkapan layar prototipe ini.
Modul 3, Footprint Watch, mendeteksi pembukaan di luar batas izin dalam 12 hari. Modul 4 mencatat utang karbon tiap sumur, lahan dan rig. Modul 5 memantau restorasi dan memisahkan kewajiban dari kontribusi sukarela agar tidak terjadi greenwashing.
Belajar dari kesalahan valuasi Taman Kehati, setiap peta wajib lolos gerbang validasi: R kuadrat minimal 0,6 dan 90 persen plot uji di dalam selang prediksi. Bila gagal, sistem kembali ke stok karbon resmi per kelas tutupan.`);
}

// =====================================================================================
// SLIDE 4 - Dampak & keekonomian
// =====================================================================================
{
  const s = pres.addSlide();
  header(s, "03", "DAMPAK & KEEKONOMIAN", "Smart Siting memangkas utang karbon 48% ", "dan impas pada ±33 sumur per tahun.",
    "Studi kasus ilustratif satu sumur 4 ha dan model arus kas 5 tahun (diskonto 10%), kasus dasar tanpa kredit karbon.");

  const X = [0.45, 4.62, 8.79], W = 4.09;
  chevron(s, X[0], 1.8, W, 0.42, "Utang karbon satu sumur", C.deep, "chart-bar");
  chevron(s, X[1], 1.8, W, 0.42, "Keekonomian · skala PHE", C.teal, "cash");
  chevron(s, X[2], 1.8, W, 0.42, "Operasi & K3", C.green, "clock-hour-4");

  // Kolom 1: batang bertumpuk dari shape native (bukan chart object) agar utuh saat diimpor ke Canva.
  const x0 = X[0];
  card(s, x0, 2.32, W - 0.15, 2.95);
  const legend = [["Karbon lahan", C.teal, 0.8], ["Solar rig", C.warm, 2.2]];
  legend.forEach(([t, c, dx]) => {
    s.addShape(pres.shapes.RECTANGLE, { x: x0 + dx, y: 2.47, w: 0.14, h: 0.14, fill: { color: c }, line: { color: c } });
    text(s, t, { x: x0 + dx + 0.2, y: 2.41, w: 1.2, h: 0.26, fontSize: 9.5, color: C.muted, valign: "middle" });
  });
  const BASE = 4.42, K = 1.38 / 1500, BW = 1.0;
  const bars = [
    { x: x0 + 0.55, land: 1261, rig: 214, total: "±1.476", label: "Tanpa Smart Siting" },
    { x: x0 + 2.35, land: 554, rig: 214, total: "±768", label: "Dengan Smart Siting" },
  ];
  bars.forEach((b) => {
    const hl = b.land * K, hr = b.rig * K, top = BASE - hl - hr;
    s.addShape(pres.shapes.RECTANGLE, { x: b.x, y: BASE - hl, w: BW, h: hl, fill: { color: C.teal }, line: { color: C.white, width: 0.75 } });
    s.addShape(pres.shapes.RECTANGLE, { x: b.x, y: top, w: BW, h: hr, fill: { color: C.warm }, line: { color: C.white, width: 0.75 } });
    text(s, b.land.toLocaleString("id-ID"), { x: b.x, y: BASE - hl, w: BW, h: hl, fontSize: 11, bold: true, color: C.white, align: "center", valign: "middle" });
    text(s, String(b.rig), { x: b.x, y: top, w: BW, h: hr, fontSize: 10, bold: true, color: C.white, align: "center", valign: "middle" });
    text(s, b.total, { x: b.x - 0.2, y: top - 0.3, w: BW + 0.4, h: 0.28, fontSize: 11.5, bold: true, color: C.ink, align: "center", valign: "middle" });
    text(s, b.label, { x: b.x - 0.4, y: BASE + 0.05, w: BW + 0.8, h: 0.26, fontSize: 9.5, color: C.ink, align: "center" });
  });
  s.addShape(pres.shapes.LINE, { x: x0 + 0.35, y: BASE, w: W - 0.85, h: 0, line: { color: C.line, width: 1 } });
  icon(s, "arrow-right", x0 + 1.74, 3.72, 0.42, "073E43");
  pill(s, x0 + 0.47, 4.82, W - 1.09, 0.34, "−48% utang karbon per sumur", C.teal, C.white, 10);
  const tiles1 = [
    ["−707 tCO₂", "dihemat = 3,3× emisi solar sumur itu", "trending-down"],
    ["4,0 th", "balik modal karbon (dari 6,7 th), restorasi 3:1 di Kehati", "hourglass"],
  ];
  tiles1.forEach(([big, lab, ic], i) => {
    const y = 5.38 + i * 0.65;
    card(s, x0, y, W - 0.15, 0.57, { fill: C.tint, shadow: false });
    iconCircle(s, ic, x0 + 0.1, y + 0.09, 0.39, C.teal);
    text(s, runs(big), { x: x0 + 0.58, y, w: 1.35, h: 0.57, fontSize: 14, bold: true, color: C.teal, valign: "middle" });
    text(s, lab, { x: x0 + 1.95, y, w: W - 2.18, h: 0.57, fontSize: 9, valign: "middle" });
  });

  // Kolom 2: kartu angka keekonomian
  const econ = [
    ["Rp17,3 M", "NPV 5 tahun dari arus kas saja (80 sumur/th); Rp34,5 M dengan nilai karbon", "report-money"],
    ["±33 sumur/th", "titik impas · payback 0,6 tahun · BCR 2,4", "scale"],
    ["96–99%", "peluang NPV positif, Monte Carlo 20.000 iterasi", "dice-5"],
    ["−Rp80.900/t", "biaya abatemen negatif: penurunan emisi ini menghemat uang", "leaf"],
  ];
  econ.forEach(([big, lab, ic], i) => {
    const y = 2.32 + i * 1.08;
    card(s, X[1], y, W - 0.15, 0.98);
    iconCircle(s, ic, X[1] + W - 0.15 - 0.66, y + 0.22, 0.52, C.teal);
    text(s, big, { x: X[1] + 0.15, y: y + 0.07, w: W - 1.0, h: 0.44, fontSize: 20, bold: true, color: C.teal, valign: "middle" });
    text(s, lab, { x: X[1] + 0.15, y: y + 0.5, w: W - 1.0, h: 0.44, fontSize: 9.5, color: C.ink });
  });

  // Kolom 3: operasi + KPI + K3
  card(s, X[2], 2.32, W - 0.05, 0.98, { fill: C.deep, line: C.deep, shadow: false });
  iconCircle(s, "device-desktop-analytics", X[2] + W - 0.05 - 0.66, 2.55, 0.52, C.limeB, "073E43");
  text(s, "Rp41 juta/sumur", { x: X[2] + 0.15, y: 2.39, w: W - 0.95, h: 0.44, fontSize: 20, bold: true, color: C.limeB, valign: "middle" });
  text(s, "biaya platform ≈ 4 jam standby rig; impas bila menghindarkan ±4 jam standby per sumur", { x: X[2] + 0.15, y: 2.82, w: W - 0.95, h: 0.44, fontSize: 9.5, color: C.white });
  const th = (t) => ({ text: t, options: { bold: true, fontSize: 9, color: C.white, fill: { color: C.green }, valign: "middle" } });
  const td = (t, b) => ({ text: t, options: { fontSize: 9.5, color: b ? C.teal : C.ink, bold: !!b, valign: "middle" } });
  s.addTable([
    [th("KPI pilot (vs tahun dasar)"), th("Target")],
    [td("Waktu penapisan kandidat lokasi"), td("turun ≥50%", 1)],
    [td("Lokasi terpilih tak tertahan status lahan"), td("≥90%", 1)],
    [td("Hari waiting on location dihindari"), td("dari laporan harian", 1)],
    [td("Jam-orang survei di medan berisiko"), td("turun per sumur", 1)],
  ], { x: X[2], y: 3.42, w: W - 0.05, colW: [2.55, 1.49], rowH: 0.36, fontFace: F, margin: 0.05,
    border: { type: "solid", pt: 0.5, color: C.line }, fill: { color: C.white } });
  card(s, X[2], 5.38, W - 0.05, 1.22, { fill: C.tint, shadow: false });
  iconCircle(s, "helmet", X[2] + 0.12, 5.48, 0.46, C.green);
  text(s, paras([
    ["K3 · HIERARKI PENGENDALIAN", { bold: true, color: C.green, fontSize: 9.5, charSpacing: 1.5 }],
    ["Eliminasi & substitusi: kandidat disaring dari citra dan drone, survei lapangan hanya di lokasi terpilih (bahaya terjatuh, satwa berbisa, tersesat, heat stress).", { fontSize: 9.5 }],
  ]), { x: X[2] + 0.68, y: 5.45, w: W - 0.85, h: 1.12 });

  source(s, "Paper Tabel IV–VI: sumur 4 ha, solar 4.000 L/hari × 20 hari; skala PHE 80 sumur ter-siting/th, CAPEX Rp3,0 M, OPEX Rp2,5 M/th. Tarif PNBP dan jejak sumur diverifikasi di Fase 0.");
  nav(s, 2);
  s.addNotes(
`[5:00–7:30] Dampaknya kami uji dengan studi kasus satu sumur 4 hektare. Tanpa Smart Siting, utang karbonnya sekitar 1.476 ton CO2, dan 1.261 ton di antaranya dari lahan. Smart Siting memindahkan lokasi ke tegalan, bukan sawah LSD, dan memperpendek jalan, sehingga utang karbon turun menjadi sekitar 768 ton, minus 48 persen. Penghematan 707 ton itu 3,3 kali seluruh emisi solar sumur tersebut. Dengan restorasi 3 banding 1 di bank Taman Kehati, karbon kembali dalam sekitar 4 tahun.
Dari sisi keekonomian, kami hanya menghitung arus kas yang benar-benar dihindari: PNBP kawasan hutan dan kewajiban rehabilitasi. Pada skala PHE 80 sumur per tahun, NPV lima tahun sekitar Rp17,3 miliar, titik impas sekitar 33 sumur, payback 0,6 tahun. Monte Carlo 20.000 iterasi memberi peluang NPV positif 96 sampai 99 persen. Biaya abatemennya negatif: menurunkan emisi ini justru menghemat uang.
Untuk operasi, biaya platform sekitar Rp41 juta per sumur, setara 4 jam standby rig. Jadi cukup menghindarkan 4 jam standby per sumur, platform sudah impas. Pilot mengukurnya dengan empat KPI di tabel. Untuk K3, survei di hutan dan lereng curam dieliminasi lewat citra dan drone.`);
}

// =====================================================================================
// SLIDE 5 - Implementasi, risiko, kolaborasi
// =====================================================================================
{
  const s = pres.addSlide();
  header(s, "04", "IMPLEMENTASI, RISIKO & KOLABORASI", "Mulai dari data publik, buktikan di Sukowati, ", "lalu replikasi ke regional berhutan.",
    "TRL 3–4 hari ini (prototipe dasbor lima modul, data demo) menuju TRL 6 setelah pilot dan TRL 8 saat kesiapan offset.");

  const phases = [
    ["Fase 0 · Retrospektif", "Des 2026 – Apr 2027", "Uji Smart Siting + Ledger pada Banyugeni-001 dan pad Sukowati; ukur ulang tinggi pohon Kehati; minta data izin resmi", "TRL 4 · quick win", NAV[0], "history"],
    ["Fase 1 · Pilot Zona 11", "Apr 2027 – Jan 2028", "60 plot SNI 7724 + drone di Sukowati, Cepu/Nglobo; uji gerbang validasi; Smart Siting 5–10 sumur baru", "TRL 6", NAV[1], "flag"],
    ["Fase 2 · Integrasi PHE", "Jan 2028 – Jan 2029", "SOP perencanaan sumur; ajukan lewat CIP; pelatihan regional; replikasi ke regional berhutan", "TRL 7", NAV[2], "plug-connected"],
    ["Fase 3 · Kesiapan offset", "Jan 2029 – Jan 2030", "Registrasi restorasi sukarela dan verifikasi independen", "TRL 8", NAV[3], "certificate"],
  ];
  phases.forEach(([nm, when, act, gate, c, ic], i) => {
    const x = 0.45 + i * 3.12, w = 3.02;
    s.addShape(pres.shapes.PENTAGON, { x, y: 1.8, w: w + 0.08, h: 0.4, fill: { color: c.fill }, line: { color: c.fill } });
    icon(s, ic, x + 0.12, 1.86, 0.28, c.txt === C.white ? "FFFFFF" : "073E43");
    text(s, nm, { x: x + 0.48, y: 1.8, w: w - 0.66, h: 0.4, fontSize: 11, bold: true, color: c.txt, valign: "middle" });
    card(s, x, 2.28, w, 1.42);
    text(s, when, { x: x + 0.12, y: 2.34, w: w - 0.24, h: 0.24, fontSize: 9.5, bold: true, color: C.teal });
    text(s, act, { x: x + 0.12, y: 2.58, w: w - 0.24, h: 0.78, fontSize: 9.5 });
    pill(s, x + 0.12, 3.36, 1.55, 0.26, gate, C.deep, C.limeB, 8.5);
  });

  // Matriks risiko (Tabel VIII paper)
  card(s, 0.45, 3.85, 5.65, 2.82);
  iconCircle(s, "alert-triangle", 5.62, 3.9, 0.34, C.warm);
  text(s, "MATRIKS RISIKO UTAMA  ·  K × D (skala 1–5)", { x: 0.6, y: 3.92, w: 5.4, h: 0.24, fontSize: 9.5, bold: true, color: C.warm, charSpacing: 1.5 });
  const rh = (t) => ({ text: t, options: { bold: true, fontSize: 8.5, color: C.white, fill: { color: C.deep }, valign: "middle" } });
  const lvl = (t, hi) => ({ text: t, options: { bold: true, fontSize: 9, align: "center", valign: "middle", color: hi ? C.white : C.ink, fill: { color: hi ? C.warm : "E4F1C8" } } });
  const rc = (t) => ({ text: t, options: { fontSize: 8.5, valign: "middle", color: C.ink } });
  const risks = [
    ["Data koordinat sumur, izin, dan LSD terbatas", "4×4", "Fase 0 data publik; minta data resmi PHE dan ATR/BPN", 1],
    ["Model bias / data lapangan lama salah hitung", "3×3", "Plot Kehati + wilayah kerja; hitung ulang data mentah"],
    ["Regulasi berubah (tarif PNBP, aturan offset)", "3×3", "Parameter berversi; kasus dasar tanpa kredit karbon"],
    ["Tuduhan greenwashing klaim restorasi", "2×5", "Rekening wajib vs sukarela; pakai batas bawah selang"],
    ["Kebocoran data lokasi sumur rahasia", "2×4", "Di lingkungan TI PHE; akses berbasis peran, log audit"],
  ];
  s.addTable([[rh("Risiko"), { text: "K×D", options: { bold: true, fontSize: 8.5, color: C.white, fill: { color: C.deep }, align: "center", valign: "middle" } }, rh("Mitigasi")],
    ...risks.map((r) => [rc(r[0]), lvl(r[1], r[3]), rc(r[2])])],
  { x: 0.58, y: 4.3, w: 5.4, colW: [2.2, 0.55, 2.65], rowH: [0.3, 0.4, 0.4, 0.4, 0.4, 0.4], fontFace: F, margin: 0.04,
    border: { type: "solid", pt: 0.5, color: C.line }, fill: { color: C.white } });

  // Kolaborasi + SDM
  card(s, 6.25, 3.85, 3.45, 2.82);
  iconCircle(s, "users-group", 9.22, 3.9, 0.38, C.teal);
  text(s, "KOLABORASI ONE ALLIANCE", { x: 6.4, y: 3.92, w: 3.2, h: 0.24, fontSize: 9.5, bold: true, color: C.teal, charSpacing: 1.5 });
  const who = [
    ["Pengeboran & perencanaan PHE", "pengguna utama"],
    ["HSSE, pertanahan, perizinan PHE", "status lahan, izin"],
    ["Pertamina Drilling", "solar & hari bor"],
    ["SKK Migas, Kemenhut, ATR/BPN", "poligon hutan & LSD"],
    ["BRIN, BIG, kampus", "plot & validasi"],
    ["Perhutani, pemda, masyarakat", "restorasi"],
  ];
  text(s, paras(who.map(([a, b]) => [`**${a}** · ${b}`, { paraSpaceAfter: 2 }])), { x: 6.4, y: 4.32, w: 3.22, h: 1.5, fontSize: 9 });
  card(s, 6.38, 5.85, 3.2, 0.72, { fill: C.tint, shadow: false });
  iconCircle(s, "school", 6.46, 6.0, 0.42, C.green);
  text(s, runs("**SDM:** pelatihan dasbor 1 hari, plot & drone 5 hari, magang GeoAI 3 bulan; gugus inovasi CIP."),
    { x: 6.96, y: 5.88, w: 2.56, h: 0.66, fontSize: 8.5, valign: "middle" });

  // Rekomendasi + QR
  card(s, 9.85, 3.85, 3.03, 2.82, { fill: C.deep, line: C.deep, shadow: false });
  iconCircle(s, "checklist", 12.4, 3.9, 0.38, C.limeB, "073E43");
  text(s, "REKOMENDASI", { x: 10.0, y: 3.92, w: 2.8, h: 0.24, fontSize: 9.5, bold: true, color: C.limeB, charSpacing: 1.5 });
  text(s, paras([
    ["Fase 0: verifikasi tarif PNBP, jejak sumur, tinggi pohon Kehati", { bullet: NUM }],
    ["Pilot Sukowati sebagai dasar replikasi", { bullet: NUM }],
    ["Minta data izin & LSD resmi ke SKK Migas dan ATR/BPN", { bullet: NUM }],
    ["Ajukan lewat CIP: satu basis data lintas fungsi", { bullet: NUM }],
  ]), { x: 10.0, y: 4.34, w: 2.8, h: 1.42, fontSize: 9, color: C.white, paraSpaceAfter: 2 });
  s.addImage({ path: A("qr_prototype.png"), x: 10.0, y: 5.8, w: 0.78, h: 0.78 });
  text(s, paras([["Coba prototipe", { bold: true, color: C.limeB }], ["kehaticarbon-geomrv.vercel.app", { color: C.white }]]),
    { x: 10.88, y: 5.85, w: 1.95, h: 0.68, fontSize: 8.5, valign: "middle" });

  source(s, "Jadwal: Gambar 3 paper; risiko: Tabel VIII (K = kemungkinan, D = dampak; tinggi bila K×D ≥ 15); pemangku: Tabel VII.");
  nav(s, 3);
  s.addNotes(
`[7:30–10:00] Implementasinya bertahap dengan tonggak lanjut-atau-berhenti. Quick win kami adalah Fase 0 selama empat bulan: hanya dengan data publik, Smart Siting dan Ledger diuji secara retrospektif pada Banyugeni-001 dan pad Sukowati, sambil mengukur ulang tinggi pohon Kehati dan meminta data izin resmi. Fase 1 adalah pilot di Zona 11 darat, Sukowati dan Cepu-Nglobo, dengan 60 plot SNI dan drone, yang membawa platform ke TRL 6. Fase 2 mengintegrasikannya ke perencanaan sumur PHE dan mereplikasi ke regional berhutan, tempat nilai ekonominya terbesar. Fase 3 menyiapkan restorasi sukarela untuk offset.
Risiko tertinggi adalah akses data koordinat sumur, izin, dan LSD; karena itu Fase 0 memakai data publik. Risiko greenwashing kami mitigasi dengan memisahkan rekening restorasi wajib dari sukarela.
Platform ini hanya bernilai bila fungsi yang selama ini terpisah, pengeboran, HSSE, pertanahan, dan keberlanjutan, berbagi satu basis data: inti dari One Alliance.
Rekomendasi kami: jalankan Fase 0, jadikan Sukowati dasar replikasi, minta data resmi ke SKK Migas dan ATR/BPN, dan ajukan lewat CIP. Prototipenya bisa dicoba lewat QR ini. Terima kasih.`);
}

pres.writeFile({ fileName: OUT }).then((f) => console.log("wrote", f));
