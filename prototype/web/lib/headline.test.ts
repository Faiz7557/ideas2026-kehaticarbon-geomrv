import { describe, expect, it } from "vitest";
import { sitingHeadline, type HeadlineInput } from "./headline";

const opt = (label: string, well_debt_t: number, cost_rp: number, area_lsd_ha = 0) => ({ label, well_debt_t, cost_rp, area_lsd_ha });

const best: HeadlineInput = {
  status: "ok",
  already_optimal: false,
  rejected_counts: {},
  reach_m: 1500,
  options: [opt("K", 1476, 600e6), opt("A", 768, 446e6)],
};
const optimal: HeadlineInput = { ...best, already_optimal: true };
const none: HeadlineInput = {
  status: "no_feasible_site",
  already_optimal: false,
  reach_m: 1500,
  rejected_counts: { permukiman: 1900, lereng: 500, air: 0 },
  options: [],
};

describe("sitingHeadline", () => {
  it("headline best option no LSD", () => {
    expect(sitingHeadline(best, "id")).toBe(
      "Lokasi A memangkas 708 tCO₂ (−48% utang karbon sumur) dan Rp154 juta dibanding lokasi konvensional, tanpa menyentuh LSD.",
    );
    expect(sitingHeadline(best, "en")).toBe(
      "Site A cuts 708 tCO₂ (−48% of the well's carbon debt) and Rp 154 M versus the conventional site, without touching LSD.",
    );
  });

  it("headline mentions LSD when touched", () => {
    const r = { ...best, options: [best.options[0], opt("A", 768, 446e6, 0.8)] };
    expect(sitingHeadline(r, "id")).toContain("menyentuh 0,8 ha LSD");
  });

  it("headline already optimal", () => {
    expect(sitingHeadline(optimal, "id")).toBe("Lokasi konvensional sudah yang termurah untuk target ini.");
    expect(sitingHeadline(optimal, "en")).toBe("The conventional site is already the cheapest for this target.");
  });

  it("headline no feasible", () => {
    expect(sitingHeadline(none, "id")).toBe(
      "Tidak ada lokasi sah dalam 1.500 m. 2.400 kandidat gugur: 1.900 permukiman, 500 lereng > 15°.",
    );
    expect(sitingHeadline(none, "en")).toBe(
      "No valid site within 1,500 m. 2,400 candidates rejected: 1,900 settlement, 500 slope > 15°.",
    );
  });
});
