// The harness must not report a clean pass on a page that failed to load (final review, Important #1).
import { expect, test } from "@playwright/test";
import { assertPageReady } from "./qa-check";

test.use({ channel: "msedge" });

test("page with an API error alert is not ready", async ({ page }) => {
  await page.setContent('<main><div role="alert">Gagal memuat: 502</div></main>');
  await expect(assertPageReady(page)).rejects.toThrow(/alert/);
});

test("page still loading data is not ready", async ({ page }) => {
  await page.setContent("<main><button disabled>Memuat data…</button></main>");
  await expect(assertPageReady(page)).rejects.toThrow(/loading/);
});

test("empty route announcer and a loaded page are ready", async ({ page }) => {
  await page.setContent('<main><h1>Siap</h1></main><div role="alert" aria-live="assertive"></div>');
  await expect(assertPageReady(page)).resolves.toBeUndefined();
});
