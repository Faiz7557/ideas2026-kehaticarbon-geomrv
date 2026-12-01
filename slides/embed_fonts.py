"""Tanam Poppins ke deck hasil build_deck.js agar tampil benar di komputer juri tanpa Poppins.

PowerPoint di laptop ini tidak bisa meng-embed Poppins (font per-user), jadi file font diambil dari
deck AGC yang sudah menanam Poppins utuh (format EOT .fntdata buatan Canva). Mengikuti cara Canva:
run tebal memakai typeface "Poppins Bold", run miring "Poppins Italics".

Jalankan setelah build:  node build_deck.js && python embed_fonts.py
"""
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
DECK = HERE / "PAPERCOMPETITION26_Presentation_ESGENZ_Universitas Airlangga.pptx"
AGC = HERE.parent / "PPT AGC2026_TIMESGENZ_UNIVERSITAS AIRLANGGA.pptx"
FONTS = {"Poppins": "font56.fntdata", "Poppins Bold": "font55.fntdata", "Poppins Italics": "font64.fntdata"}
REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/font"

RPR = re.compile(r'<a:(rPr|defRPr)\b([^>]*?)(/>|>(.*?)</a:\1>)', re.S)


def face_for(attrs: str) -> str:
    bold = re.search(r'\bb="(1|true)"', attrs) is not None
    italic = re.search(r'\bi="(1|true)"', attrs) is not None
    if bold:
        return "Poppins Bold"  # tidak ada Bold Italic di AGC; miring disintesis PowerPoint
    return "Poppins Italics" if italic else "Poppins"


def remap(xml: str) -> str:
    def sub(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(4)
        if inner is None or 'typeface="Poppins"' not in inner:
            return m.group(0)
        face = face_for(attrs)
        if face == "Poppins Italics":
            attrs = re.sub(r'\si="(1|true)"', "", attrs)  # font miring asli, jangan dimiringkan lagi
        inner = inner.replace('typeface="Poppins"', f'typeface="{face}"')
        return f"<a:{tag}{attrs}>{inner}</a:{tag}>"
    return RPR.sub(sub, xml)


def main():
    agc = zipfile.ZipFile(AGC)
    src = zipfile.ZipFile(DECK)
    files = {n: src.read(n) for n in src.namelist() if not n.endswith("/")}  # buang entri folder
    src.close()

    for n in list(files):
        if re.match(r"ppt/(slides|charts)/[^/]+\.xml$", n):
            files[n] = remap(files[n].decode("utf-8")).encode("utf-8")

    rels = files["ppt/_rels/presentation.xml.rels"].decode()
    pres = files["ppt/presentation.xml"].decode()
    assert "<p:embeddedFontLst" not in pres, "deck sudah berisi font tertanam; build ulang dulu"
    entries = []
    for i, (face, part) in enumerate(FONTS.items(), 1):
        rid = f"rIdFont{i}"
        files[f"ppt/fonts/font{i}.fntdata"] = agc.read(f"ppt/fonts/{part}")
        rels = rels.replace("</Relationships>",
                            f'<Relationship Id="{rid}" Type="{REL_TYPE}" Target="fonts/font{i}.fntdata"/></Relationships>')
        entries.append(f'<p:embeddedFont><p:font typeface="{face}" charset="1" panose="00000500000000000000"/>'
                       f'<p:regular r:id="{rid}"/></p:embeddedFont>')
    # Urutan anak p:presentation: ... sldSz, notesSz, smartTags?, embeddedFontLst, ...
    pres, n = re.subn(r"(<p:notesSz[^>]*/>)", r"\1<p:embeddedFontLst>" + "".join(entries) + "</p:embeddedFontLst>", pres)
    assert n == 1, "p:notesSz tidak ditemukan"
    if 'xmlns:r="' not in pres[:800]:
        sys.exit("namespace r tidak ada di presentation.xml")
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
    print("fonts embedded:", ", ".join(FONTS))


if __name__ == "__main__":
    main()
