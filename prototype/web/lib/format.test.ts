import { describe, expect, it } from "vitest";
import { daysLeft, formatNum, formatRp, paramDigits } from "./format";

describe("formatRp", () => {
  it("formats Indonesian scale words", () => {
    expect(formatRp(-11.1e9, "id")).toBe("−Rp11,1 miliar");
    expect(formatRp(332.6e9, "id")).toBe("Rp332,6 miliar");
    expect(formatRp(1.2e12, "id")).toBe("Rp1,2 triliun");
    expect(formatRp(154e6, "id")).toBe("Rp154 juta");
    expect(formatRp(98.3e6, "id")).toBe("Rp98,3 juta");
    expect(formatRp(80000, "id")).toBe("Rp80.000");
  });

  it("formats English short scales", () => {
    expect(formatRp(-11.1e9, "en")).toBe("−Rp 11.1 B");
    expect(formatRp(1.2e12, "en")).toBe("Rp 1.2 T");
    expect(formatRp(350e6, "en")).toBe("Rp 350 M");
    expect(formatRp(80000, "en")).toBe("Rp 80,000");
  });

  it("handles zero", () => {
    expect(formatRp(0, "id")).toBe("Rp0");
  });
});

describe("formatNum", () => {
  it("uses locale separators", () => {
    expect(formatNum(1234.5, "id")).toBe("1.234,5");
    expect(formatNum(1234.5, "en")).toBe("1,234.5");
    expect(formatNum(707, "id", 0)).toBe("707");
    expect(formatNum(-0.48, "id", 2)).toBe("−0,48");
  });
});

describe("daysLeft", () => {
  it("counts calendar days to a date", () => {
    const today = new Date("2026-12-07T15:00:00+07:00");
    expect(daysLeft("2026-12-12", today)).toBe(5);
    expect(daysLeft("2026-12-07", today)).toBe(0);
    expect(daysLeft("2026-12-05", today)).toBe(-2);
  });
});

describe("paramDigits", () => {
  it("keeps small factors readable instead of rounding them to zero", () => {
    expect(formatNum(0.00268, "id", paramDigits(0.00268))).toBe("0,0027");
  });
  it("drops decimals for whole numbers and keeps two otherwise", () => {
    expect(paramDigits(150_000_000)).toBe(0);
    expect(paramDigits(10)).toBe(0);
    expect(paramDigits(5.5)).toBe(2);
    expect(paramDigits(0.1)).toBe(2);
    expect(paramDigits(0)).toBe(0);
  });
});
