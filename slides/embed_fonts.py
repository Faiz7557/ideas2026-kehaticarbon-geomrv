"""Tanam Poppins ke deck hasil build_deck.js agar tampil benar di komputer juri tanpa Poppins.

PowerPoint di laptop ini tidak bisa meng-embed Poppins (font per-user), jadi file font diambil dari
deck AGC yang sudah menanam Poppins utuh (format EOT .fntdata buatan Canva). Ketiganya dipasang
sebagai SATU keluarga "Poppins" (regular, bold, italic). Typeface di slide tetap "Poppins" dengan
b/i biasa, sehingga Canva memetakannya ke Poppins miliknya saat file diimpor.

Jalankan setelah build:  node build_deck.js && python embed_fonts.py
"""
import re
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
DECK = HERE / "PAPERCOMPETITION26_Presentation_ESGENZ_Universitas Airlangga.pptx"
AGC = HERE.parent / "PPT AGC2026_TIMESGENZ_UNIVERSITAS AIRLANGGA.pptx"
# gaya -> file EOT di deck AGC (Poppins Regular, Bold, Italic)
STYLES = {"regular": "font56.fntdata", "bold": "font55.fntdata", "italic": "font64.fntdata"}
REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/font"


def main():
    agc = zipfile.ZipFile(AGC)
    src = zipfile.ZipFile(DECK)
    files = {n: src.read(n) for n in src.namelist() if not n.endswith("/")}  # buang entri folder
    src.close()

    rels = files["ppt/_rels/presentation.xml.rels"].decode()
    pres = files["ppt/presentation.xml"].decode()
    assert "<p:embeddedFontLst" not in pres, "deck sudah berisi font tertanam; build ulang dulu"
    styles = ""
    for i, (style, part) in enumerate(STYLES.items(), 1):
        rid = f"rIdFont{i}"
        files[f"ppt/fonts/font{i}.fntdata"] = agc.read(f"ppt/fonts/{part}")
        rels = rels.replace("</Relationships>",
                            f'<Relationship Id="{rid}" Type="{REL_TYPE}" Target="fonts/font{i}.fntdata"/></Relationships>')
        styles += f'<p:{style} r:id="{rid}"/>'
    entries = [f'<p:embeddedFont><p:font typeface="Poppins" pitchFamily="2" charset="0"/>{styles}</p:embeddedFont>']
    # Urutan anak p:presentation: ... sldSz, notesSz, smartTags?, embeddedFontLst, ...
    pres, n = re.subn(r"(<p:notesSz[^>]*/>)", r"\1<p:embeddedFontLst>" + "".join(entries) + "</p:embeddedFontLst>", pres)
    assert n == 1, "p:notesSz tidak ditemukan"
    assert 'xmlns:r="' in pres[:800], "namespace r tidak ada di presentation.xml"
    files["ppt/_rels/presentation.xml.rels"] = rels.encode()
    files["ppt/presentation.xml"] = pres.encode()

    ct = files["[Content_Types].xml"].decode()
    if 'Extension="fntdata"' not in ct:
        ct = ct.replace("<Default ", '<Default Extension="fntdata" ContentType="application/x-fontdata"/><Default ', 1)
    files["[Content_Types].xml"] = ct.encode()

    tmp = DECK.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as out:
        out.writestr("[Content_Types].xml", files.pop("[Content_Types].xml"))
        for n, b in files.items():
            out.writestr(n, b)
    tmp.replace(DECK)
    print("fonts embedded: Poppins", "/".join(STYLES))


if __name__ == "__main__":
    main()
