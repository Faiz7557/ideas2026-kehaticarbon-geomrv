// Frame tokens stay readable (spec 2026-12-01-nuansa-kontur §5.1): WCAG 2.x text contrast >= 4.5:1.
import { readFileSync } from "node:fs";
import { describe, expect, test } from "vitest";

const css = readFileSync("app/globals.css", "utf8");
const tokens = Object.fromEntries([...css.matchAll(/--([\w-]+):\s*(#[0-9a-fA-F]{6})/g)].map((m) => [m[1], m[2]]));

function luminance(hex: string) {
  const [r, g, b] = [1, 3, 5].map((i) => {
    const c = parseInt(hex.slice(i, i + 2), 16) / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function contrast(a: string, b: string) {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

describe("frame token contrast", () => {
  test("chrome tokens exist", () => {
    expect(tokens.chrome).toBeDefined();
    expect(tokens["chrome-ink"]).toBeDefined();
  });
  test.each([
    ["chrome-ink", "chrome"],
    ["ink", "chrome"],
    ["ink-2", "chrome"],
    ["accent", "accent-soft"],
  ])("%s on %s >= 4.5:1", (fg, bg) => {
    expect(contrast(tokens[fg], tokens[bg])).toBeGreaterThanOrEqual(4.5);
  });
});
