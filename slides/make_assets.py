"""Aset ikon dan persamaan untuk build_deck.js.

Ikon: Tabler Icons (MIT), dipilih lewat better-icons (Iconify) dan diunduh dari api.iconify.design ke
assets/icons/svg/ (di-commit, build berikutnya offline). PNG dirender oleh renderer ikon paper
(paper/script/icons.py, Edge headless) ke assets/icons/png/<nama>_<HEX>.png.
Persamaan Smart Siting dirender sebagai PNG transparan: Poppins tidak punya glyph Σ/Δ dan Canva tidak
mendukung subskrip, jadi gambar menjaga tampilan sama di PowerPoint maupun Canva.

Jalankan sekali:  python make_assets.py   (hapus assets/icons/png untuk render ulang)
"""
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).parent
SVG = HERE / "assets" / "icons" / "svg"
PNG = HERE / "assets" / "icons" / "png"
sys.path.insert(0, str(HERE.parent / "paper" / "script"))
import icons  # noqa: E402  renderer Edge yang sama dengan figur paper

ICONS = [
    "trees", "trending-down", "report-money", "map-pin-off", "plant-2", "flame", "alert-triangle", "puzzle",
    "map-pin-search", "clock-exclamation", "satellite", "map-pin-check", "radar-2", "notebook", "seeding",
    "math-function", "shield-check", "sparkles", "chart-bar", "cash", "helmet", "leaf", "hourglass", "scale",
    "dice-5", "clock-hour-4", "history", "flag", "plug-connected", "certificate", "users-group", "checklist",
    "school", "device-desktop-analytics", "arrow-right",
]
COLORS = ["#FFFFFF", "#073E43"]

FONT_DIR = Path.home() / "AppData" / "Local" / "Microsoft" / "Windows" / "Fonts"
EQ_HTML = """<html><head><style>
@font-face{font-family:PoppinsEq;font-weight:700;src:url('""" + (FONT_DIR / "Poppins-Bold.ttf").as_uri() + """')}
@font-face{font-family:PoppinsEq;font-weight:600;src:url('""" + (FONT_DIR / "Poppins-SemiBold.ttf").as_uri() + """')}
</style></head><body style="margin:0;background:transparent">
<div style="font-family:PoppinsEq,'Cambria Math',sans-serif;font-weight:700;font-size:58px;color:#0E3B38;
white-space:nowrap;padding:6px 10px;display:inline-block" id="eq">
c<sub>i</sub> = PNBP<sub>i</sub> + p<sub>c</sub>&middot;&Delta;CO<sub>2,i</sub> + R<sub>LSD,i</sub>
+ V<sub>bio</sub>&middot;I<sub>b,i</sub> + K<sub>i</sub>
<span style="display:inline-block;width:70px"></span> C(s) = &Sigma; c<sub>i</sub>&middot;a<sub>i</sub>
</div><style>sub{font-size:0.6em;font-weight:600}</style></body></html>"""


def fetch_svgs():
    SVG.mkdir(parents=True, exist_ok=True)
    for name in ICONS:
        dst = SVG / f"{name}.svg"
        if dst.exists():
            continue
        req = urllib.request.Request(f"https://api.iconify.design/tabler/{name}.svg",
                                     headers={"User-Agent": "slides-builder"})
        body = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
        assert body.startswith("<svg") and 'width="1em"' in body, f"ikon tidak valid: {name}"
        dst.write_text(body, encoding="utf-8")


def render_icons():
    icons.SRC, icons.OUT, icons.CELL = SVG, PNG, 256
    jobs = [(n, c) for n in ICONS for c in COLORS if not icons.icon(n, c).exists()]
    if jobs:
        icons._render(jobs)


def render_equation():
    exe = next(p for p in icons.EDGE if Path(p).exists())
    tmp = Path(tempfile.mkdtemp(prefix="eq_"))
    try:
        (tmp / "eq.html").write_text(EQ_HTML, encoding="utf-8")
        shot = tmp / "eq.png"
        subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
                        f"--user-data-dir={tmp / 'prof'}", "--default-background-color=00000000",
                        "--window-size=2000,140", "--force-device-scale-factor=2", f"--screenshot={shot}", (tmp / "eq.html").as_uri()],
                       check=True, timeout=120, capture_output=True)
        im = Image.open(shot).convert("RGBA")
        im.crop(im.getbbox()).save(HERE / "assets" / "equation.png")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    fetch_svgs()
    render_icons()
    render_equation()
    missing = [str(icons.icon(n, c)) for n in ICONS for c in COLORS if not icons.icon(n, c).exists()]
    assert not missing, missing
    print(f"ok: {len(ICONS)} ikon x {len(COLORS)} warna, equation.png")
