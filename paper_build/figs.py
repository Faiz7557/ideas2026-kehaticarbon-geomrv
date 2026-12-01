"""Figures for the IDEAS 2026 paper: architecture diagram + NPV tornado."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = sys.argv[1]
plt.rcParams["font.family"] = "Times New Roman"

# ---------- Gambar 1: arsitektur ----------
fig, ax = plt.subplots(figsize=(6.3, 4.1), dpi=300)
ax.set_xlim(0, 100); ax.set_ylim(-4, 66); ax.axis("off")

def box(x, y, w, h, text, fc, ec="#333333", fs=7.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=1.2",
                                fc=fc, ec=ec, lw=0.7))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=0.7, color="#333333"))

inputs = ["Sentinel-1 SAR\n(revisit 6 hari)", "Sentinel-2 optik\n(revisit 5 hari)", "GEDI L4B /\nESA CCI (prior)",
          "Plot SNI 7724\n(Kehati + WK)", "Poligon PPKH,\nKKPR, LSD/LP2B", "Data operasi\nrig (solar, hari)"]
for i, t in enumerate(inputs):
    box(1 + i * 16.5, 56, 15, 8, t, "#EEF2F7", fs=6.4)
ax.text(50, 65.6, "DATA MASUKAN", ha="center", fontsize=7, fontweight="bold")

box(1, 44, 98, 8, "Modul 1 · GeoAI Carbon-Biodiversity Baseline — fusi S1+S2+GEDI, RF/XGBoost + quantile regression forest,\n"
    "validasi silang blok spasial, gerbang validasi (R² dan cakupan selang prediksi) sebelum peta dipakai", "#DDEBDD", fs=6.6)
for i in range(6):
    arrow(8.5 + i * 16.5, 56, 8.5 + i * 16.5, 52.3)

for name, x in [("PRA-PENGEBORAN", 1), ("SAAT PENGEBORAN", 34.5), ("PASCA-PENGEBORAN", 68)]:
    ax.text(x + 15.5, 40.6, name, ha="center", fontsize=7, fontweight="bold", color="#1F4E79")
box(1, 25, 31, 13, "Modul 2 · Smart Siting\npermukaan biaya Rupiah (PNBP,\nkarbon, LSD, biodiversitas)\n+ least-cost path", "#FFF2CC", fs=6.5)
box(34.5, 31, 31, 7, "Modul 3 · Footprint Watch\ndeteksi perubahan vs batas izin", "#FCE4D6", fs=6.5)
box(34.5, 18, 64.5, 10, "Modul 4 · Well Carbon Ledger\nutang karbon = karbon lahan hilang + emisi solar rig → waktu pengembalian karbon",
    "#E2D9F3", fs=6.5)
box(68, 31, 31, 7, "Modul 5 · Restoration MRV\nrekening restorasi wajib vs sukarela", "#DDEBF7", fs=6.5)
for x in (29, 62.5, 96):
    arrow(x, 44, x, 38.3)

outs = ["3 alternatif lokasi\n(Δha, ΔtCO₂, ΔRp)", "Notifikasi HSSE\n≤12 hari", "tCO₂ & payback\nper sumur", "Laporan MRV &\nkesiapan offset"]
for i, t in enumerate(outs):
    box(1 + i * 24.75, 2, 23, 9, t, "#F2F2F2", fs=6.5)
ax.text(50, -3, "LUARAN UNTUK PERENCANA SUMUR, HSSE, PERIZINAN, DAN MANAJEMEN KEBERLANJUTAN",
        ha="center", fontsize=6.6, fontweight="bold")
for x in (12.5, 37.25, 62, 86.75):
    arrow(x, 25 if x < 30 else 18, x, 11.3)
fig.savefig(f"{OUT}/gambar1_arsitektur.png", bbox_inches="tight")
plt.close(fig)

# ---------- Gambar 2: tornado NPV kas skala PHE ----------
base = 17.3
rows = [  # (label, low, high) in Rp miliar, one-at-a-time sensitivity
    ("Tarif PNBP & kelas L (Rp2,2 jt/ha → L2 ×4)", -5.0, 72.7),
    ("Δ luas hutan dihindari/sumur (0,5–3,0 ha)", -2.5, 47.2),
    ("Sumur ter-siting per tahun (40–160)", 2.4, 47.2),
    ("Biaya rehabilitasi/kompensasi (Rp10–50 jt/ha)", 10.5, 28.7),
    ("Sisa umur izin PPKH (5–20 tahun)", 10.3, 24.5),
    ("OPEX platform (Rp4,0–1,5 M/tahun)", 11.7, 21.1),
][::-1]
fig, ax = plt.subplots(figsize=(6.3, 2.4), dpi=300)
for i, (lab, lo, hi) in enumerate(rows):
    ax.barh(i, base - lo, left=lo, color="#C55A11", height=0.55)
    ax.barh(i, hi - base, left=base, color="#2E75B6", height=0.55)
    ax.text(lo - 1, i, f"{lo:.1f}".replace(".", ","), ha="right", va="center", fontsize=7)
    ax.text(hi + 1, i, f"{hi:.1f}".replace(".", ","), ha="left", va="center", fontsize=7)
ax.axvline(base, color="black", lw=0.8)
ax.axvline(0, color="grey", lw=0.5, ls="--")
ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7.2)
ax.set_xlabel("NPV 5 tahun, arus kas saja (Rp miliar); garis hitam = kasus dasar Rp17,3 miliar", fontsize=7.5)
ax.tick_params(axis="x", labelsize=7)
ax.set_xlim(-14, 90)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.savefig(f"{OUT}/gambar2_tornado.png", bbox_inches="tight")
plt.close(fig)
print("ok")
