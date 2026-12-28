import { expect, test, type Page } from "@playwright/test";
import { bands } from "../src/analysis";
import { categories, tactics, total, type Selection, type Snapshot } from "../src/analytics";

async function fits(page: Page) {
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await expect(page.locator(".demo")).toHaveText("Synthetic demo data — not real-world statistics.");
  await expect(page.locator(".demo")).toBeVisible();
}

async function verify(page: Page, row: Selection) {
  await expect(page.locator(".metric h2")).toHaveText(["Total analyzed", ...bands]);
  await expect(page.locator(".subtitle")).toContainText("Live checks are excluded. No risk band confirms that a message is safe.");
  const counts = [row.accepted, ...bands.map(key => total(row.by_band[key]))];
  await expect(page.locator(".metric strong")).toHaveText(counts.map(String));
  await expect(page.locator(".composition p")).toContainText(`${row.distinct} distinct templates`);
  for (const key of bands) {
    const pair = row.by_band[key];
    const tr = page.locator(".distribution").first().getByRole("row", { name: new RegExp(key) });
    await expect(tr.locator("td")).toHaveText([pair.new, pair.repeats,total(pair)].map(String));
  }
  for (const key of categories) {
    const pair = row.by_tactic[key];
    const tr = page.locator(".distribution").last().getByRole("row", {name: tactics[key]});
    await expect(tr.locator("td")).toHaveText([pair.new, pair.repeats,total(pair)].map(String));
  }
}

test("compare all Gold cells, sort, empty selection and reset", async ({page}) => {
  const reply = page.waitForResponse("**/analytics.json");
  await page.goto("/analytics");
  const gold: Snapshot = await (await reply).json();
  const batch = page.getByRole("combobox", { name: "Batch" });
  const risk = page.getByRole("combobox", { name: "Risk band" });
  await expect(batch).toBeVisible();
  await fits(page);
  await batch.focus();
  await page.keyboard.press("Tab");
  await expect(risk).toBeFocused();
  await page.keyboard.press("Tab");
  await expect(page.getByRole("button",{name:"Reset filters"})).toBeFocused();
  for (const row of gold.selections) {
    await batch.selectOption(row.batch);
    await risk.selectOption(row.band);
    await verify(page, row);
    await expect(page.locator(".pipeline")).toContainText("18 rows");
    await fits(page);
  }
  await batch.selectOption("demo-02");
  await risk.selectOption(bands[2]);
  await expect(page.getByText(/No messages match/)).toBeVisible();
  await page.getByRole("button",{name:"Reset filters"}).click();
  await expect(batch).toHaveValue("all");
  await expect(risk).toHaveValue("all");
  await expect(page.locator(".metric strong")).toHaveText(["15","8","4","3"]);
  const chart = page.locator(".distribution").last();
  await chart.getByRole("button").click();
  await expect(chart.locator("tbody tr").first()).toContainText(tactics.payment);
  await expect(chart.locator("tbody tr").last()).toContainText(tactics.impersonation);
  await page.locator(".pipeline").scrollIntoViewIfNeeded();
  await expect(page.locator(".demo")).toBeInViewport();
  const riskChart = page.locator(".distribution").first();
  const sort = riskChart.getByRole("button");
  await sort.click();
  await sort.click();
  await expect(riskChart.locator("tbody tr").first()).toContainText(bands[2]);
  await expect(riskChart.locator("th[aria-sort]")).toHaveAttribute("aria-sort","ascending");
  await fits(page);
});

test("bar segments share a scale and clear on an empty selection", async ({page}) => {
  await page.goto("/analytics");
  const bars = page.locator(".track");
  await expect(bars).toHaveCount(bands.length + categories.length);
  for (const band of ["all", bands[0], bands[2]]) {
    if (band === bands[2]) await page.getByRole("combobox", { name: "Batch" }).selectOption("demo-02");
    await page.getByRole("combobox", { name: "Risk band" }).selectOption(band);
    const rows = await bars.evaluateAll(nodes => nodes.map(node => ({
      counts: Array.from(node.closest("tr")!.querySelectorAll("td"), cell => Number(cell.textContent)),
      track: node.getBoundingClientRect().width,
      segments: Array.from(node.children, part => part.getBoundingClientRect().width),
    })));
    const largest = Math.max(...rows.map(row => row.counts[2]));
    for (const row of rows) {
      expect(row.track).toBeGreaterThan(0);
      expect(Math.abs(row.track - rows[0].track)).toBeLessThan(1);
      expect(row.segments).toHaveLength(2);
      row.segments.forEach((width, index) => {
        const expected = largest ? row.track * row.counts[index] / largest : 0;
        expect(Math.abs(width - expected)).toBeLessThan(1);
      });
    }
  }
});

test("India reporting opens at the reporting heading from analytics", async ({page}) => {
  await page.goto("/analytics");
  const link = page.getByRole("link", { name: "India reporting" });
  await link.focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/#reporting$/);
  const heading = page.getByRole("heading", { name: "Report fraud in India" });
  await expect(heading).toBeFocused();
  await expect(heading).toBeInViewport({ ratio: 1 });
  await expect(page.locator(".route a")).toHaveCount(2);
});

test("keyboard reset and sorting announce updated results", async ({page}) => {
  await page.goto("/analytics");
  const batch = page.getByRole("combobox", { name: "Batch" });
  const risk = page.getByRole("combobox", { name: "Risk band" });
  await batch.focus();
  await page.keyboard.press("End");
  await expect(batch).toHaveValue("demo-02");
  await page.keyboard.press("Tab");
  await expect(risk).toBeFocused();
  await page.keyboard.press("End");
  await expect(page.getByRole("status")).toContainText("No messages match");
  await page.keyboard.press("Tab");
  const reset = page.getByRole("button", { name: "Reset filters" });
  await expect(reset).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(reset).toBeFocused();
  await expect(page.getByRole("status")).toContainText("15 messages");
  for (const name of ["Messages by risk band", "Scam categories"]) {
    const chart = page.getByRole("region", { name });
    await page.keyboard.press("Tab");
    await expect(chart.getByRole("button", { name: /Change sort order/ })).toBeFocused();
    await page.keyboard.press("Space");
    await expect(chart.getByRole("columnheader", { name: "Total" }))
      .toHaveAttribute("aria-sort", "descending");
  }
  await fits(page);
});

test("persistent disclosure during loading, outage and retry", async ({page}) => {
  let release!: () => void;
  const wait = new Promise<void>(resolve => { release = resolve; });
  await page.route("**/analytics.json", async route => {
    await wait;
    await route.fulfill({status:503, json:{detail:"unexpected detail"}});
  },{times:1});
  await page.goto("/analytics");
  await expect(page.getByRole("status")).toContainText("Loading");
  await fits(page);
  release();
  await expect(page.getByRole("alert")).toBeVisible();
  await expect(page.getByText("unexpected detail")).toHaveCount(0);
  await fits(page);
  await page.getByRole("button",{name:"Retry"}).click();
  await expect(page.locator(".metric strong")).toHaveText(["15","8","4","3"]);
  await fits(page);
});

test("live analysis leaves the snapshot identical", async ({page,request}) => {
  const before = await request.get("/analytics.json");
  expect(before.ok()).toBe(true);
  await page.goto("/");
  await page.getByLabel("Your message").fill("The library closes at six.");
  await page.getByRole("button",{name:"Analyze message"}).click();
  await expect(page.locator("#band")).toBeVisible();
  const response = page.waitForResponse("**/analytics.json");
  await page.getByRole("link",{name:"Analytics"}).click();
  const after = await response;
  expect((await before.body()).equals(await after.body())).toBe(true);
  await expect(page.getByText("The library closes at six.")).toHaveCount(0);
  await fits(page);
});

test("invalid Gold cannot supply dashboard content or trigger external requests", async ({page}) => {
  let leaked = false;
  page.on("request", request => {
    if (request.url().includes("demo.invalid")) leaked = true;
  });
  await page.route("**/analytics.json", route =>
    route.fulfill({ status: 200, json: { synthetic: true, batches: ["<img src='https://demo.invalid/'>"] } })
  );
  await page.goto("/analytics");
  await expect(page.getByRole("alert")).toBeVisible();
  await expect(page.locator(".metrics, main img")).toHaveCount(0);
  await expect(page.locator(".feedback a")).toBeVisible();
  expect(leaked).toBe(false);
  await fits(page);
});
