"""All paper figures, generated from code. Run: python figures.py  (writes PNGs to ./figures)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch, Rectangle

OUT = Path(__file__).parent / "figures"
plt.rcParams.update({"font.family": "Times New Roman", "mathtext.fontset": "stix"})

INK = "#1F2933"      # primary text
MUTED = "#52606D"    # secondary text / connectors
LINE = "#9AA5B1"     # card outlines


def assert_no_overlap(fig):
    """Fail if any two visible text elements overlap or a text leaves the canvas."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    canvas = fig.bbox
    boxes = []
    for t in fig.findobj(matplotlib.text.Text):
        if not t.get_visible() or not t.get_text().strip():
            continue
        bb = t.get_window_extent(r)
        assert canvas.x0 - 1 <= bb.x0 and bb.x1 <= canvas.x1 + 1 and canvas.y0 - 1 <= bb.y0 and bb.y1 <= canvas.y1 + 1, \
            f"text off canvas: {t.get_text()!r}"
        boxes.append((t.get_text(), bb.shrunk(0.97, 0.9)))  # tiny tolerance for glyph padding
    for i, (ta, a) in enumerate(boxes):
        for tb, b in boxes[i + 1:]:
            assert not a.overlaps(b), f"text overlap: {ta!r} <> {tb!r}"


# ---------------------------------------------------------------------------
# Gambar 1: architecture / lifecycle flowchart
# ---------------------------------------------------------------------------
def strip_box(ax, x, y, w, h, color, tint, title, hh=4.2):
    """Rounded box with a coloured title strip on top."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.1",
                                fc=tint, ec=color, lw=0.9, zorder=2))
    ax.add_patch(FancyBboxPatch((x, y + h - hh), w, hh, boxstyle="round,pad=0,rounding_size=1.1",
                                fc=color, ec=color, lw=0.9, zorder=3))
    ax.add_patch(Rectangle((x, y + h - hh), w, 1.2, fc=color, ec="none", zorder=3))  # square lower corners
    ax.text(x + w / 2, y + h - hh / 2, title, ha="center", va="center", fontsize=7.6,
            fontweight="bold", color="white", zorder=4)


def card(ax, x, y, w, h, title, body, out, color, tint):
    """Module card: title strip, method text, and a bold 'output' footer."""
    hh, fy = 4.2, 5.6
    strip_box(ax, x, y, w, h, color, tint, title, hh)
    ax.plot([x + 1.2, x + w - 1.2], [y + fy, y + fy], color=color, lw=0.6, ls=(0, (2, 1.5)), zorder=4)
    ax.text(x + w / 2, y + fy + (h - hh - fy) / 2, body, ha="center", va="center", fontsize=6.7,
            color=INK, linespacing=1.25, zorder=4)
    ax.text(x + w / 2, y + fy / 2, out, ha="center", va="center", fontsize=6.7, color=INK,
            fontweight="bold", linespacing=1.15, zorder=4)


def arrow(ax, p, q, color=MUTED, ls="-", lw=0.9):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=7, color=color, lw=lw,
                                 linestyle=ls, shrinkA=0, shrinkB=0, zorder=5))


def wire(ax, pts, color=MUTED):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=0.9, zorder=5, solid_joinstyle="round")


def label(ax, x, y, s, ha="center", color=MUTED, size=6.0):
    ax.text(x, y, s, ha=ha, va="center", fontsize=size, color=color, style="italic", zorder=6,
            linespacing=1.1, bbox=dict(fc="white", ec="none", pad=0.4))


NL = "\n"
INPUT_GROUPS = [
    ("Biomassa dan biodiversitas", ["Sentinel-1 SAR", "Sentinel-2 optik", "GEDI L4B /" + NL + "ESA CCI",
                                    "Plot SNI 7724" + NL + "(Kehati + WK)"]),
    ("Perizinan", ["Poligon PPKH," + NL + "KKPR, LSD"]),
    ("Operasi", ["Data rig" + NL + "(solar, hari)"]),
]
LANES = [  # (phase, x, colour, tint, title, method, output)
    ("PRA-PENGEBORAN", 0.5, "#B7791F", "#FDF6E7", "Modul 2  ·  Smart Siting",
     NL.join(["Permukaan biaya Rupiah:", "PNBP, karbon, LSD, biodiversitas;", "least-cost path + radius",
              "pengeboran berarah"]),
     "3 alternatif lokasi" + NL + "(Δha, ΔtCO₂, ΔRp)"),
    ("SAAT PENGEBORAN", 33.1, "#C05621", "#FCEFE7", "Modul 3  ·  Footprint Watch",
     NL.join(["Deteksi perubahan", "Sentinel-1/2 terhadap", "poligon izin PPKH/KKPR"]),
     "Notifikasi HSSE" + NL + "≤ 12 hari"),
    ("PASCA-PENGEBORAN", 65.7, "#2B6CB0", "#EAF2FB", "Modul 5  ·  Restoration MRV",
     NL.join(["Kerapatan & persen tumbuh", "(drone + plot); rekening", "wajib vs sukarela"]),
     "Laporan MRV dan" + NL + "kesiapan offset"),
]


def fig_arsitektur():
    fig, ax = plt.subplots(figsize=(6.5, 5.05), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 78)
    ax.axis("off")

    # --- inputs ---------------------------------------------------------------
    ax.add_patch(FancyBboxPatch((0.5, 64.5), 99, 13, boxstyle="round,pad=0,rounding_size=1.2",
                                fc="#F5F7FA", ec=LINE, lw=0.7, zorder=1))
    ax.text(50, 75.6, "DATA MASUKAN", ha="center", va="center", fontsize=7.4, fontweight="bold", color=INK)
    x, chip_w, gap = 1.6, 14.9, 1.4
    centers = []
    for g, chips in INPUT_GROUPS:
        gx0 = x
        for c in chips:
            ax.add_patch(FancyBboxPatch((x, 65.6), chip_w, 6.6, boxstyle="round,pad=0,rounding_size=0.8",
                                        fc="white", ec=LINE, lw=0.6, zorder=2))
            ax.text(x + chip_w / 2, 68.9, c, ha="center", va="center", fontsize=6.4, color=INK,
                    linespacing=1.1, zorder=3)
            centers.append(x + chip_w / 2)
            x += chip_w + gap
        ax.text((gx0 + x - gap) / 2, 73.3, g, ha="center", va="center", fontsize=6.1, color=MUTED, style="italic")
        x += 0.6
    permit_x, rig_x = centers[4], centers[5]

    # --- module 1 -> validation gate ------------------------------------------
    strip_box(ax, 0.5, 49.5, 70.0, 10.5, "#2F6F62", "#E6F0ED", "Modul 1  ·  GeoAI Carbon-Biodiversity Baseline")
    ax.text(35.5, 52.6, "Fusi S1 + S2 + GEDI; Random Forest/XGBoost + quantile regression forest" + NL +
            "Luaran: peta AGB, stok karbon, dan indeks biodiversitas 10 m + selang prediksi",
            ha="center", va="center", fontsize=6.7, color=INK, linespacing=1.3, zorder=4)
    for cx in centers[:4]:
        arrow(ax, (cx, 65.5), (cx, 60.1))
    strip_box(ax, 75.5, 49.5, 21.0, 10.5, "#B7791F", "#FFF8E6", "Gerbang validasi")
    ax.text(86.0, 52.6, "R² ≥ 0,6; cakupan ≥ 90%" + NL + "gagal: stok per kelas FRL", ha="center",
            va="center", fontsize=6.3, color=INK, linespacing=1.3, zorder=4)
    arrow(ax, (70.6, 54.75), (75.4, 54.75))

    # --- distribution bus: validated layers + permit polygons -> phase modules
    w, y0, h, bus = 30.8, 20.5, 21.5, 46.8
    wire(ax, [(86.0, 49.4), (86.0, bus)])
    wire(ax, [(0.5 + w / 2, bus), (97.6, bus)])
    wire(ax, [(permit_x, 65.5), (permit_x, 62.6), (97.6, 62.6), (97.6, bus)])
    for name, x, col, tint, title, body, out in LANES:
        cx = x + w / 2
        arrow(ax, (cx, bus), (cx, y0 + h + 0.1))
        ax.text(cx, 44.5, name, ha="center", va="center", fontsize=6.8, fontweight="bold", color=col,
                zorder=6, bbox=dict(fc="white", ec="none", pad=0.5))
        card(ax, x, y0, w, h, title, body, out, col, tint)
    # hand-offs: selected site -> watched polygon -> area to restore
    arrow(ax, (31.35, 28.5), (33.05, 28.5), color=INK)
    arrow(ax, (63.95, 28.5), (65.65, 28.5), color=INK)

    # --- module 4 ledger spanning the lifecycle ---------------------------------
    led = "#6B46C1"
    strip_box(ax, 0.5, 5.5, 96.0, 11, led, "#F1ECFB", "Modul 4  ·  Well Carbon Ledger (buku karbon per sumur)")
    ax.text(48.5, 8.9, "Utang karbon = karbon lahan yang dibuka + emisi solar rig;   "
            "waktu pengembalian = utang ÷ serapan restorasi", ha="center", va="center", fontsize=6.7,
            color=INK, zorder=4)
    for (name, x, *_), s in zip(LANES, ["rencana pembukaan", "pembukaan aktual", "serapan restorasi"]):
        cx = x + w / 2
        arrow(ax, (cx, y0 - 0.1), (cx, 16.6), color=led)
        label(ax, cx + 1.2, 18.5, s, ha="left", color=led, size=5.9)
    wire(ax, [(rig_x, 65.5), (rig_x, 64.0), (99.2, 64.0), (99.2, 11.0)])
    arrow(ax, (99.2, 11.0), (96.6, 11.0))

    ax.text(50, 2.2, "Pengguna: perencana sumur  ·  HSSE  ·  pertanahan dan perizinan  ·  manajemen keberlanjutan",
            ha="center", va="center", fontsize=6.7, color=MUTED, style="italic")
    assert_no_overlap(fig)
    fig.savefig(OUT / "fig01_arsitektur.png", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Gambar 2: tornado, NPV 5 years (cash only) at PHE scale. Numbers come from the model
# described in Section 5 (one-at-a-time sensitivity around the base case).
# ---------------------------------------------------------------------------
BASE_NPV = 17.3
TORNADO = [  # (parameter and range, NPV at pessimistic value, NPV at optimistic value) in Rp miliar
    ("Tarif PNBP (Rp2,2–26,4 juta/ha/th)", 5.0, 72.7),
    ("Luas hutan dihindari (0,5–3,0 ha/sumur)", -2.5, 47.2),
    ("Sumur ter-siting (40–160 per tahun)", 2.4, 47.2),
    ("Biaya rehabilitasi (Rp10–50 juta/ha)", 10.5, 28.7),
    ("Sisa umur izin PPKH (5–20 tahun)", 10.3, 24.5),
    ("OPEX platform (Rp4,0–1,5 miliar/th)", 11.7, 21.1),
]
DOWN, UP = "#D9822B", "#2E6FB0"  # orange / blue: colour-blind-safe pair


def fig_tornado():
    rows = TORNADO[::-1]
    fig, ax = plt.subplots(figsize=(6.5, 2.55), dpi=300)
    for i, (lab, lo, hi) in enumerate(rows):
        ax.barh(i, BASE_NPV - lo, left=lo, color=DOWN, height=0.56, edgecolor="white", lw=0.6)
        ax.barh(i, hi - BASE_NPV, left=BASE_NPV, color=UP, height=0.56, edgecolor="white", lw=0.6)
        ax.text(lo - 1.2, i, f"{lo:.1f}".replace(".", ",").replace("-", "−"), ha="right", va="center", fontsize=7, color=INK)
        ax.text(hi + 1.2, i, f"{hi:.1f}".replace(".", ","), ha="left", va="center", fontsize=7, color=INK)
    ax.plot([BASE_NPV, BASE_NPV], [-0.6, len(rows) - 0.45], color=INK, lw=0.9)  # stops below the label
    ax.axvline(0, color=MUTED, lw=0.6, ls=(0, (3, 2)))
    ax.text(BASE_NPV, len(rows) - 0.35, f"kasus dasar {BASE_NPV:.1f}".replace(".", ","), ha="center",
            va="bottom", fontsize=7, color=INK, fontweight="bold")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=7.2, color=INK)
    ax.set_xlabel("NPV lima tahun, arus kas saja (Rp miliar)", fontsize=7.4, color=INK)
    ax.tick_params(axis="x", labelsize=7, colors=MUTED)
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(-14, 88)
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.set_ylim(-0.6, len(rows) + 0.35)
    ax.grid(axis="x", color="#E4E7EB", lw=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(LINE)
    ax.legend(handles=[Patch(color=DOWN, label="nilai pesimis"), Patch(color=UP, label="nilai optimis")],
              loc="lower right", fontsize=6.8, frameon=False, ncol=2)
    fig.tight_layout()
    assert_no_overlap(fig)
    fig.savefig(OUT / "fig02_tornado.png", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Gambar 3: implementation Gantt. Months counted from Dec 2026 (= 0).
# ---------------------------------------------------------------------------
GANTT = [  # phase header: (title, None, None, colour); activity: (None, label, start month, end month)
    ("Fase 0  ·  Retrospektif (data publik)", None, None, "#2F6F62"),
    (None, "Uji Smart Siting + Ledger: Banyugeni-001, pad Sukowati", 0, 4),
    (None, "Ukur ulang tinggi pohon Kehati; minta data izin resmi", 1, 4),
    ("Fase 1  ·  Pilot Zona 11 darat", None, None, "#B7791F"),
    (None, "Pasang 60 plot SNI 7724 dan survei drone", 4, 8),
    (None, "Latih model dan uji gerbang validasi", 6, 10),
    (None, "Smart Siting pada 5–10 sumur baru", 8, 13),
    (None, "Uji Footprint Watch pada poligon PPKH/KKPR", 7, 13),
    ("Fase 2  ·  Integrasi PHE", None, None, "#2B6CB0"),
    (None, "Integrasi ke perencanaan sumur; SOP", 13, 19),
    (None, "Ajukan CIP/UIIA; pelatihan regional", 15, 25),
    (None, "Replikasi ke regional berhutan", 19, 25),
    ("Fase 3  ·  Kesiapan offset", None, None, "#6B46C1"),
    (None, "Registrasi restorasi sukarela dan verifikasi", 25, 37),
]
MILESTONES = [(4, "TRL 4"), (13, "TRL 6"), (25, "TRL 7"), (37, "TRL 8")]


def fig_gantt():
    fig, ax = plt.subplots(figsize=(6.5, 2.7), dpi=300)
    n = len(GANTT)
    color = INK
    for i, (phase, lab, s, e) in enumerate(GANTT):
        y = n - 1 - i
        if phase:
            color = e
            ax.text(-0.6, y, phase, ha="right", va="center", fontsize=6.9, fontweight="bold", color=color)
            continue
        ax.text(-0.6, y, lab, ha="right", va="center", fontsize=6.5, color=INK)
        ax.barh(y, e - s, left=s, height=0.55, color=color, alpha=0.85, edgecolor="white", lw=0.5)
    for m, lab in MILESTONES:
        ax.plot(m, n - 0.35, marker="D", ms=4.2, color=INK, clip_on=False, zorder=5)
        ax.text(m, n + 0.25, lab, ha="center", va="bottom", fontsize=6.4, color=INK, fontweight="bold")
        ax.axvline(m, color=LINE, lw=0.5, ls=(0, (2, 2)), zorder=0)
    ticks = [0, 4, 7, 13, 19, 25, 31, 37]
    names = ["Des 26", "Apr 27", "Jul 27", "Jan 28", "Jul 28", "Jan 29", "Jul 29", "Jan 30"]
    ax.set_xticks(ticks, names, fontsize=6.4, color=MUTED)
    ax.set_xlim(0, 37)
    ax.set_ylim(-0.6, n + 0.9)
    ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(LINE)
    ax.tick_params(axis="x", length=2, colors=MUTED)
    fig.subplots_adjust(left=0.43, right=0.98, top=0.95, bottom=0.08)
    assert_no_overlap(fig)
    fig.savefig(OUT / "fig03_gantt.png", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def build():
    OUT.mkdir(exist_ok=True)
    fig_arsitektur()
    fig_tornado()
    fig_gantt()


if __name__ == "__main__":
    build()
    print("figures ok")
