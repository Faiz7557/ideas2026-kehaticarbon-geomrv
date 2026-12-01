"""Reanalysis of the Taman Kehati Jawa Timur field study (source of Tabel II). Not part of build.py.

Run from paper/script:  python kajian_reanalysis.py
Reads the tables straight from the kajian PDF in the project root, recomputes tree carbon with the
D-only total-tree model of Wirabuana et al. (2020), and asserts the numbers quoted in the paper.
"""
import math
from pathlib import Path

import pymupdf as fitz

PDF = Path(__file__).resolve().parents[2] / (
    "Kajian Perolehan Karbon sebagai DampakIntervensi Value Carbon di Wilayah Taman Kehati Jawa Timur.pdf")
CF = 0.47                      # carbon fraction (SNI 7724:2011)
D_MAX = 42.3                   # largest D in Wirabuana et al. (2020) sample, cm


def wb_total(d):               # Wirabuana et al. (2020): ln Y = -2.200 + 2.348 ln D, Y = total tree biomass incl. roots (kg)
    return math.exp(-2.200) * d ** 2.348


def wb_dh(d, h):               # their best model, ln Y = -3.037 + 1.430 ln D + 1.684 ln H (H in m)
    return math.exp(-3.037) * d ** 1.430 * h ** 1.684


def rows(doc, pages, ncols):
    out = []
    for i in pages:
        for tb in doc[i].find_tables().tables:
            out += [[(c or "").replace("\n", " ").strip() for c in r] for r in tb.extract()]
    return [r for r in out if len(r) >= ncols and r[0].rstrip(".").isdigit()]


def shannon(counts):
    n = sum(counts)
    return -sum(c / n * math.log(c / n) for c in counts if c)


def main():
    doc = fitz.open(PDF)
    jombang = rows(doc, range(9, 12), 4)        # Tabel 4.1: pohon Jombang (no, nama, ilmiah, jumlah)
    sapling = rows(doc, range(12, 16), 4)       # Tabel 4.2: pancang Jombang
    blitar = rows(doc, range(48, 51), 6)        # Tabel 4.10: pohon Blitar (no, jenis, jumlah, D, bk/pohon, total)
    n_j = sum(int(r[3]) for r in jombang)
    n_b = sum(int(r[2]) for r in blitar)
    num = lambda s: float(s.replace(",", "."))

    # what the kajian did: BK = 0.048 * DBH^1.430 with the H term dropped, DBH = 20 cm for every Jombang tree
    kajian_per_tree = 0.048 * 20 ** 1.430
    kaj_j, kaj_b = 1.90299, 0.49545           # tC, pohon (kajian 4.2.3 and 4.2.7)
    re_j = n_j * wb_total(20) * CF / 1000       # lower bound: every pohon has D >= 20 cm by the kajian's definition
    re_b = sum(int(r[2]) * wb_total(num(r[3])) for r in blitar) * CF / 1000
    inr = [r for r in blitar if num(r[3]) <= D_MAX]
    re_b_in = sum(int(r[2]) * wb_total(num(r[3])) for r in inr) * CF / 1000
    kaj_b_in = sum(num(r[5]) for r in inr) * 1.24 * CF / 1000

    print(f"trees: Jombang {n_j} ({len(jombang)} taxa), saplings {sum(int(r[3]) for r in sapling)} "
          f"({len(sapling)} taxa), Blitar {n_b} ({len(blitar)} taxa)")
    print(f"H' pohon: Jombang {shannon([int(r[3]) for r in jombang]):.2f}, Blitar {shannon([int(r[2]) for r in blitar]):.2f}")
    print(f"kajian biomass per tree {kajian_per_tree:.2f} kg vs Wirabuana D+H (D 20, H 10) {wb_dh(20, 10):.0f} kg")
    print(f"Jombang tree C: kajian {kaj_j:.2f} t -> reanalysis >= {re_j:.1f} t ({re_j / kaj_j:.0f}x), "
          f"{re_j / n_j * 1000:.0f} kg C/tree; with saplings {(re_j + 2.78513) / 15:.2f} tC/ha (kajian 0.31)")
    print(f"Blitar tree C: kajian {kaj_b:.2f} t -> reanalysis {re_b:.1f} t ({re_b / kaj_b:.0f}x), "
          f"{re_b / n_b * 1000:.0f} kg C/tree; in-range only {re_b_in / kaj_b_in:.0f}x")

    # the numbers printed in the paper (Tabel II, Bab 2, abstrak)
    assert (n_j, n_b) == (938, 220) and len(jombang) == 82 and len(blitar) == 56
    assert round(kajian_per_tree, 1) == 3.5 and round(wb_dh(20, 10)) == 168
    assert round(re_j / kaj_j) == 29 and round(re_b / kaj_b) == 41 and round(re_b_in / kaj_b_in) == 33
    assert round(re_j, 1) == 55.4 and round(re_b, 1) == 20.4 and round((re_j + 2.78513) / 15, 1) == 3.9
    print("ok: paper numbers reproduced")


if __name__ == "__main__":
    main()
