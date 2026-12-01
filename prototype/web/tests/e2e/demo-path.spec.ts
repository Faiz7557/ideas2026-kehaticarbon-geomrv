// Judge demo path (App Flow §6), step by step. Run: E2E_BASE_URL=<url> E2E_PASSWORD=<demo password> npx playwright test demo-path
import { expect, test, type APIRequestContext, type BrowserContext } from "@playwright/test";

const PASSWORD = process.env.E2E_PASSWORD ?? "";

async function loginAs(ctx: BrowserContext | APIRequestContext, who: string) {
  const req = "request" in ctx ? ctx.request : ctx;
  const r = await req.post("/api/v1/auth/login", { data: { login: `${who}@kehaticarbon.demo`, password: PASSWORD } });
  expect(r.ok(), `login ${who}`).toBeTruthy();
}

test("judge demo path", async ({ browser, baseURL }) => {
  test.skip(!PASSWORD, "set E2E_PASSWORD");
  const ctx = await browser.newContext({ baseURL });
  const page = await ctx.newPage();

  // Preparation: admin resets the demo state.
  await loginAs(ctx, "admin");
  expect((await ctx.request.post("/api/v1/admin/reset-demo")).ok()).toBeTruthy();

  // 0:30-1:30 Raka runs Smart Siting for T-01.
  await loginAs(ctx, "raka");
  await page.goto("/siting");
  await expect(page.getByLabel("Target sumur (Demo)")).toHaveValue("T-01");
  await page.getByRole("button", { name: "Jalankan" }).click();
  await expect(page).toHaveURL(/\/siting\/runs\//, { timeout: 90_000 });
  await expect(page.getByText("Lokasi konvensional").first()).toBeVisible();
  await expect(page.getByRole("heading", { name: /Alternatif [ABC]/ })).toHaveCount(3);
  const firstRun = page.url();
  const headline1 = await page.locator("header p").first().innerText();
  expect(headline1.length).toBeGreaterThan(20);

  // 1:30-2:00 carbon price to the maximum, run again.
  const carbon = page.locator('input[type="range"]').nth(1);
  await carbon.focus();
  await page.keyboard.press("End");
  await page.getByRole("button", { name: "Jalankan" }).click();
  await expect(page).not.toHaveURL(firstRun, { timeout: 90_000 });

  // 2:00-2:30 propose A; the chain Lahan -> HSSE -> Manajer approves it.
  await page.getByRole("button", { name: "Ajukan lokasi A" }).click();
  await expect(page.getByRole("button", { name: "Sudah diajukan" })).toBeVisible();
  const proposals = (await (await ctx.request.get("/api/v1/proposals")).json()).proposals;
  const mine = proposals.find((p: { state: string }) => p.state === "land_review");
  for (const [who, to] of [["sari", "hsse_review"], ["bayu", "mgmt_review"], ["laras", "approved"]]) {
    await loginAs(ctx, who);
    expect((await ctx.request.post(`/api/v1/proposals/${mine.id}/transition`, { data: { to } })).ok(), `${who} -> ${to}`).toBeTruthy();
  }

  // Laras approves the seeded T-02 proposal from her task list.
  await page.goto("/tasks");
  await page.getByRole("button", { name: "Setujui lokasi" }).first().click();
  await expect(page.getByText("Tidak ada tugas terbuka.")).toBeVisible();

  // 2:30-3:15 ledger of the new well T-02-A.
  const wells = (await (await ctx.request.get("/api/v1/wells")).json()).wells;
  const t02 = wells.find((w: { name: string }) => w.name === "T-02-A");
  expect(t02.total_t).toBeGreaterThan(0);
  await page.goto(`/ledger/${t02.id}`);
  await expect(page.getByText("Waktu lunas")).toBeVisible();

  // 3:15-3:45 Bayu simulates a breach next to the teak forest.
  await loginAs(ctx, "bayu");
  await page.goto("/watch?aoi=blr");
  await page.getByRole("button", { name: "Simulasikan pelanggaran (Demo)" }).click();
  await expect(page.getByText(/1 pelanggaran aktif; eksposur PNBP Rp/)).toBeVisible();

  // 3:45-4:30 economics base case; 4:30-5:00 trust page.
  await page.goto("/economics");
  await expect(page.getByText("Rp17,3 miliar").first()).toBeVisible();
  await page.goto("/trust");
  await expect(page.getByText(/≈29×/)).toBeVisible();
  await ctx.close();
});
