// Kontur frame assets (spec 2026-12-01-nuansa-kontur §5.3): real Sentinel-2 + DEM contours, small enough to ship.
import { readFileSync, statSync } from "node:fs";
import { describe, expect, test } from "vitest";

const dir = "public/kontur/";
const files = ["s2-bjn.webp", "kontur-bjn.svg", "meta.json"];

describe("kontur assets", () => {
  test("total size stays within 300 KB", () => {
    const total = files.reduce((s, f) => s + statSync(dir + f).size, 0);
    expect(total).toBeLessThanOrEqual(300 * 1024);
  });

  test("svg is line-only and shares the image's pixel grid", () => {
    const svg = readFileSync(dir + "kontur-bjn.svg", "utf8");
    const meta = JSON.parse(readFileSync(dir + "meta.json", "utf8"));
    expect(svg).toContain(`viewBox="0 0 ${meta.width} ${meta.height}"`);
    expect((svg.match(/<path/g) ?? []).length).toBeGreaterThanOrEqual(20);
    expect(svg).not.toMatch(/fill="(?!none)/);
  });

  test("image has no black nodata streaks", async () => {
    const sharp = (await import("sharp")).default;
    const { data, info } = await sharp(dir + "s2-bjn.webp").removeAlpha().raw().toBuffer({ resolveWithObject: true });
    let black = 0;
    for (let i = 0; i < data.length; i += 3) if (data[i] + data[i + 1] + data[i + 2] < 24) black++;
    expect(black / (info.width * info.height)).toBeLessThan(0.0005);
  });

  test("meta names its public sources", () => {
    const meta = JSON.parse(readFileSync(dir + "meta.json", "utf8"));
    expect(meta.sources).toEqual(["Copernicus Sentinel-2", "Copernicus DEM GLO-30"]);
    expect(meta.aoi).toBe("bjn");
  });
});
