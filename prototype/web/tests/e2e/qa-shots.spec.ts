// Readability QA (spec 2026-12-01-nuansa-kontur §6): screenshot every page at 375/1366/1920 and check the DOM.
// Run: E2E_BASE_URL=<url> QA_TAG=sebelum|sesudah|lokal [QA_STRICT=1] [QA_ONLY=login,siting] npx playwright test qa-shots
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { expect, test, type BrowserContext } from "@playwright/test";
import { assertPageReady, checkPage, type Finding, type Lang } from "./qa/qa-check";

const TAG = process.env.QA_TAG ?? "lokal";
const OUT = `../docs/screenshots/${TAG}`;
const ONLY = process.env.QA_ONLY ? process.env.QA_ONLY.split(",") : undefined;
// Findings the owner must decide on (structural, docs/qa_keterbacaan.md); excluded from strict mode.
const KNOWN: { page: string; selector: string }[] = JSON.parse(readFileSync(`${__dirname}/qa/known.json`, "utf8"));

const WIDTHS = [
  { w: 375, h: 812 },
  { w: 1024, h: 768 },
  { w: 1280, h: 800 }, // with a forced classic scrollbar: xl layout but ~17 px less room (Windows)
  { w: 1366, h: 768 },
  { w: 1920, h: 1080 },
];
const PAGES: { slug: string; path: string; auth: boolean; en?: boolean; widths?: number[] }[] = [
  { slug: "login", path: "/login", auth: false, widths: [375, 1024, 1366, 1920] },
  { slug: "siting", path: "/siting", auth: true, en: true, widths: [375, 1280, 1366, 1920] },
  { slug: "siting-run", path: "RUN", auth: true, widths: [375, 1280, 1366, 1920] },
  { slug: "baseline", path: "/baseline", auth: true, widths: [375, 1280, 1366, 1920] },
  { slug: "ledger", path: "/ledger", auth: true },
  { slug: "ledger-detail", path: "WELL", auth: true },
  { slug: "economics", path: "/economics", auth: true, en: true },
  { slug: "watch", path: "/watch?aoi=blr", auth: true },
  { slug: "restoration", path: "/restoration", auth: true },
  { slug: "trust", path: "/trust", auth: true },
  { slug: "retro", path: "/retro", auth: true },
  { slug: "tasks", path: "/tasks", auth: true },
].filter((p) => !ONLY || ONLY.includes(p.slug));

test.use({ channel: "msedge" });

async function settle(page: import("@playwright/test").Page) {
  await page.waitForLoadState("networkidle", { timeout: 120_000 }).catch(() => {});
  await expect(page.locator('[aria-busy="true"]')).toHaveCount(0, { timeout: 90_000 });
  // An error alert or "Memuat data…" must not pass as a clean page (retry while the API wakes up).
  await expect.poll(async () => assertPageReady(page).then(() => "ok", (e: Error) => e.message), { timeout: 90_000 }).toBe("ok");
  await page.waitForTimeout(1500);
}

async function guest(ctx: BrowserContext) {
  for (let i = 0; i < 6; i++) {
    const r = await ctx.request.post("/api/v1/auth/guest", { data: { role: "perencana" } });
    if (r.ok()) return;
    await new Promise((res) => setTimeout(res, 15_000)); // Render cold start
  }
  throw new Error("guest login failed");
}

test("qa keterbacaan", async ({ browser, baseURL }) => {
  mkdirSync(OUT, { recursive: true });
  const findings: Finding[] = [];
  let runPath = "";
  let wellPath = "";

  try {
    for (const lang of ["id", "en"] as Lang[]) {
      const ctx = await browser.newContext({ baseURL, locale: "id-ID" });
      if (lang === "en") await ctx.addCookies([{ name: "kc_lang", value: "en", url: baseURL! }]);
      await guest(ctx);
      const page = await ctx.newPage();

      if (lang === "id" && PAGES.some((p) => p.path === "RUN")) {
        await page.setViewportSize({ width: 1920, height: 1080 });
        await page.goto("/siting");
        const run = page.getByRole("button", { name: "Jalankan" });
        await expect(run).toBeEnabled({ timeout: 120_000 });
        await run.click();
        await page.waitForURL(/\/siting\/runs\//, { timeout: 120_000 });
        runPath = new URL(page.url()).pathname;
      }
      if (!wellPath && PAGES.some((p) => p.path === "WELL")) {
        // First well in the ledger list; demo state decides which wells exist.
        await page.goto("/ledger");
        await settle(page);
        wellPath = (await page.locator('a[href^="/ledger/"]').first().getAttribute("href")) ?? "/ledger";
      }

      for (const p of PAGES) {
        if (lang === "en" && !p.en) continue;
        for (const { w, h } of WIDTHS) {
          if (!(p.widths ?? [375, 1366, 1920]).includes(w)) continue;
          if (lang === "en" && w === 1920) continue;
          const pg = p.auth ? page : await (await browser.newContext({ baseURL })).newPage();
          await pg.setViewportSize({ width: w, height: h });
          await pg.goto(p.path === "RUN" ? runPath : p.path === "WELL" ? wellPath : p.path);
          await settle(pg);
        if (w === 1280) {
          await pg.addStyleTag({ content: "body{margin-right:17px}" }); // headless scrollbars overlay; take the room explicitly
          await pg.waitForTimeout(800);
        }
          const name = `${p.slug}-${w}${lang === "en" ? "-en" : ""}`;
          await pg.screenshot({ path: `${OUT}/${name}.jpg`, fullPage: true, type: "jpeg", quality: 60 });
          findings.push(...(await checkPage(pg, { page: p.slug, width: w, lang })));
          if (!p.auth) await pg.context().close();
        }
      }
      await ctx.close();
    }

  } finally {
    findings.sort((a, b) => a.page.localeCompare(b.page) || a.width - b.width);
    writeFileSync(`${OUT}/report.json`, JSON.stringify(findings, null, 2));
  }
  if (process.env.QA_STRICT === "1") {
    const open = findings.filter((f) => !KNOWN.some((k) => k.page === f.page && k.selector === f.selector));
    expect(open).toEqual([]);
  }
});
