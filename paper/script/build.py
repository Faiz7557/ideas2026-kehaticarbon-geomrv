"""One command rebuilds everything:  python build.py [--render DIR]

figures -> checks -> DOCX (on the IDEAS 2026 template) -> PDF (Microsoft Word via docx2pdf)
-> page PNGs for visual review -> copies of the PDF/DOCX in the project root (submission files).
"""
import re
import shutil
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

import checks
import content
import figures
import references

HERE = Path(__file__).parent
ROOT = HERE.parent.parent                       # project folder
TEMPLATE = HERE / "template" / "FORMAT FULL PAPER IDEAS 2026.docx"
NAME = "PAPERCOMPETITION26_FullPaper_ESGENZ_Universitas Airlangga"
OUT_DOCX = HERE.parent / "output" / f"{NAME}.docx"
OUT_PDF = HERE.parent / "output" / f"{NAME}.pdf"
FONT = "Times New Roman"
ROMAN = checks.ROMAN
TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\^\{.+?\}|_\{.+?\})")


# --------------------------------------------------------------------------- text helpers
def add_runs(par, text, size=12, bold=False, italic=False, small_caps=False):
    """Inline markup: **bold**, *italic*, ^{sup}, _{sub}. Straight quotes become curly quotes."""
    text = re.sub(r'"([^"]*)"', "“\\1”", text)
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**"):
            add_runs(par, part[2:-2], size, True, italic, small_caps)
            continue
        if part.startswith("*"):
            add_runs(par, part[1:-1], size, bold, True, small_caps)
            continue
        sup = part.startswith("^{")
        sub = part.startswith("_{")
        if sup or sub:
            part = part[2:-1]
        run = par.add_run(part)
        run.font.name = FONT
        run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), FONT)
        run.font.size = Pt(size)
        run.bold, run.italic = bold, italic
        if small_caps:
            run.font.small_caps = True
        if sup:
            run.font.superscript = True
        if sub:
            run.font.subscript = True
    return par


def fmt(par, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=1.5, indent=True, line=1.15, keep=False):
    pf = par.paragraph_format
    pf.alignment = align
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    pf.line_spacing = line
    pf.first_line_indent = Cm(1) if indent else Cm(0)
    pf.keep_with_next = keep
    pf.widow_control = True
    return par


def clear(par):
    for child in list(par._p):
        if child.tag != qn("w:pPr"):
            par._p.remove(child)


# --------------------------------------------------------------------------- IEEE table
def border(el_parent, tag, edges):
    box = OxmlElement(tag)
    for edge, size in edges.items():
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single" if size else "nil")
        if size:
            e.set(qn("w:sz"), str(size)); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000")
        box.append(e)
    el_parent.append(box)


def ieee_table(doc, n, spec):
    """IEEE style: 'TABEL I' + small-caps title above, rules only at top/header/bottom, no vertical lines."""
    cap = doc.add_paragraph()
    add_runs(cap, f"TABEL {ROMAN[n]}", size=10)
    fmt(cap, align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=0, indent=False, line=1.0, keep=True)
    ttl = doc.add_paragraph()
    add_runs(ttl, spec["title"], size=10, small_caps=True)
    fmt(ttl, align=WD_ALIGN_PARAGRAPH.CENTER, after=3, indent=False, line=1.0, keep=True)

    rows = spec["rows"]
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    layout = OxmlElement("w:tblLayout"); layout.set(qn("w:type"), "fixed"); t._tbl.tblPr.append(layout)
    for c, wcm in enumerate(spec["widths"]):  # Word reads the grid, not only the cell widths
        t.columns[c].width = Cm(wcm)
    # table-level rules: thick top and bottom, nothing inside
    border(t._tbl.tblPr, "w:tblBorders", {"top": 8, "left": 0, "bottom": 8, "right": 0, "insideH": 0, "insideV": 0})
    mar = OxmlElement("w:tblCellMar")
    for side, w in (("top", 25), ("left", 70), ("bottom", 25), ("right", 70)):
        e = OxmlElement(f"w:{side}"); e.set(qn("w:w"), str(w)); e.set(qn("w:type"), "dxa"); mar.append(e)
    t._tbl.tblPr.append(mar)
    center = set(spec.get("center_cols", []))
    bold_rows = set(spec.get("bold_rows", []))
    for r, row in enumerate(rows):
        trpr = t.rows[r]._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if r == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.width = Cm(spec["widths"][c])
            if r == 0:  # thin rule under the column heads
                border(cell._tc.get_or_add_tcPr(), "w:tcBorders", {"bottom": 4})
            p = cell.paragraphs[0]
            add_runs(p, val, size=8, bold=(r in bold_rows))
            align = WD_ALIGN_PARAGRAPH.CENTER if (r == 0 or c in center) else WD_ALIGN_PARAGRAPH.LEFT
            fmt(p, align=align, after=0, indent=False, line=1.0, keep=(r == 0 or len(rows) <= 6))  # long tables may continue; header repeats
    p = doc.add_paragraph()
    if spec.get("note"):
        add_runs(p, "*Catatan:* " + spec["note"], size=8)
    fmt(p, align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=6, indent=False, line=1.0)


# --------------------------------------------------------------------------- document
def build_docx():
    doc = Document(TEMPLATE)
    P = doc.paragraphs
    clear(P[0]); add_runs(P[0], content.TITLE, size=14, bold=True)
    P[1]._p.getparent().remove(P[1]._p)           # template instruction line
    P = doc.paragraphs
    clear(P[1]); add_runs(P[1], content.AUTHORS, size=10)
    clear(P[2]); add_runs(P[2], content.AFFILIATIONS[0], size=10)
    clear(P[3]); add_runs(P[3], content.AFFILIATIONS[1], size=10)
    aff3 = P[4]                                   # template's third affiliation line (unused)
    clear(P[5]); add_runs(P[5], content.EMAIL, size=9)
    clear(P[7]); add_runs(P[7], "Abstrak", bold=True)
    P[7].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear(P[8]); add_runs(P[8], content.ABSTRACT); fmt(P[8], indent=False, after=0)
    clear(P[10]); add_runs(P[10], "**Kata Kunci: **" + content.KEYWORDS)
    for p in doc.paragraphs[11:]:                 # trailing empty template paragraphs
        if not p.text.strip():
            p._p.getparent().remove(p._p)
    aff3._p.getparent().remove(aff3._p)

    n_tab = n_fig = 0
    for block in content.BODY:
        kind = block[0]
        if kind == "h1":
            fmt(add_runs(doc.add_paragraph(), block[1], bold=True), align=WD_ALIGN_PARAGRAPH.LEFT,
                before=6, after=3, indent=False, keep=True)
        elif kind == "h2":
            fmt(add_runs(doc.add_paragraph(), block[1], bold=True), align=WD_ALIGN_PARAGRAPH.LEFT,
                before=4, after=2, indent=False, keep=True)
        elif kind == "p":
            fmt(add_runs(doc.add_paragraph(), block[1]))
        elif kind == "eq":
            p = doc.add_paragraph()
            add_runs(p, block[1]); add_runs(p, f"\t({block[2]})")
            fmt(p, align=WD_ALIGN_PARAGRAPH.LEFT, before=2, after=2, indent=False)
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(15.9), WD_TAB_ALIGNMENT.RIGHT)
        elif kind == "fig":
            n_fig += 1
            p = doc.add_paragraph()
            p.add_run().add_picture(str(figures.OUT / block[1]), width=Cm(block[2]))
            fmt(p, align=WD_ALIGN_PARAGRAPH.CENTER, before=4, after=0, indent=False, line=1.0, keep=True)
            cap = doc.add_paragraph()
            add_runs(cap, f"**Gambar {n_fig}.** " + block[3], size=10)
            fmt(cap, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=3, after=6, indent=False, line=1.0)
        elif kind == "table":
            ieee_table(doc, n_tab, block[1])
            n_tab += 1

    fmt(add_runs(doc.add_paragraph(), "DAFTAR PUSTAKA", bold=True), align=WD_ALIGN_PARAGRAPH.LEFT,
        before=6, after=3, indent=False, keep=True)
    for ref in references.REFS:
        p = doc.add_paragraph()
        add_runs(p, ref)
        fmt(p, align=WD_ALIGN_PARAGRAPH.LEFT, after=0, indent=False, line=1.0)
        p.paragraph_format.left_indent = Cm(1)
        p.paragraph_format.first_line_indent = Cm(-1)

    # Keep body text clear of the letterhead art at the page bottom (it lives in the header).
    # Margins stay 2.5 cm as the guidebook requires; a tall footer stops body text above the logos.
    sec = doc.sections[0]
    for ft in (sec.footer, sec.first_page_footer, sec.even_page_footer):
        fp = ft.paragraphs[0] if ft.paragraphs else ft.add_paragraph()
        fp.paragraph_format.space_before = Cm(2.2)
        fp.paragraph_format.space_after = Pt(0)

    OUT_DOCX.parent.mkdir(exist_ok=True)
    doc.save(OUT_DOCX)


def to_pdf():
    from docx2pdf import convert  # Microsoft Word; alternative: soffice --headless --convert-to pdf
    try:
        convert(str(OUT_DOCX), str(OUT_PDF))
    except Exception as e:  # Word sometimes fails on Quit() after the PDF is already written
        if not (OUT_PDF.exists() and OUT_PDF.stat().st_mtime >= OUT_DOCX.stat().st_mtime):
            raise
        print(f"note: Word reported '{e}' after writing the PDF; PDF is fresh, continuing")


def render(dirpath):
    import pymupdf
    d = pymupdf.open(OUT_PDF)
    dirpath.mkdir(parents=True, exist_ok=True)
    for i, page in enumerate(d):
        page.get_pixmap(dpi=110).save(dirpath / f"p{i + 1:02d}.png")
    return d.page_count


def main():
    render_dir = Path(sys.argv[sys.argv.index("--render") + 1]) if "--render" in sys.argv else \
        Path(tempfile.gettempdir()) / "paper_render"
    figures.build()
    checks.run()
    build_docx()
    to_pdf()
    pages = render(render_dir)
    for f in (OUT_DOCX, OUT_PDF):
        shutil.copy2(f, ROOT / f.name)
    print(f"built {OUT_PDF.name}: {pages} pages; page PNGs in {render_dir}")
    if pages > 10:
        print("WARNING: guidebook limit is 10 pages")


if __name__ == "__main__":
    main()
