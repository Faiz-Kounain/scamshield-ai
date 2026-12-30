import { expect, test, type Page } from "@playwright/test";
import { bands } from "../src/analysis";
import { total, type Snapshot } from "../src/analytics";

async function clearsHeader(page: Page, selector: string) {
  const target = page.locator(selector);
  await expect(target).toBeInViewport({ ratio: 1 });
  await expect.poll(() => target.evaluate(el => el.getBoundingClientRect().top
    - document.querySelector("header")!.getBoundingClientRect().bottom)).toBeGreaterThanOrEqual(0);
}

test("sticky header follows section links, scrolling and cross-page anchors", async ({ page }) => {
  await page.goto("/analytics");
  await expect(page.locator("nav [aria-current=page]")).toHaveText("Analytics");
  const menu = page.locator(".menu");
  const compact = await menu.isVisible();
  if (compact) await menu.click();
  await page.locator('nav a[href$="#safety"]').press("Enter");
  await expect(page.locator("#safety")).toBeFocused();
  await clearsHeader(page, "#safety h2");
  if (compact) await menu.click();
  await expect(page.locator('nav [aria-current=location]')).toHaveText("Safety centre");
  await page.locator('nav a[href="#technology"]').click();
  await clearsHeader(page, "#technology h2");
  await expect(page.locator(".lane ol")).toHaveCount(2);
  await expect(page.locator(".lane").last().locator("li strong")).toHaveText(["Bronze", "Silver", "Gold", "Dashboard"]);
  await page.setViewportSize({ width: 768, height: 1024 });
  await page.locator("#library").evaluate(node => node.scrollIntoView());
  await menu.click();
  await expect(page.locator("header [aria-current]")).toHaveText("Scam library");
  await page.locator(".india").click();
  await clearsHeader(page, "#reporting");
  await expect(page.locator("header [aria-current]")).toHaveText("India reporting");
  await expect(page.locator("footer a[rel=noreferrer]")).toHaveCount(4);
  await expect(page.locator("footer")).toContainText("rules-v6 candidate");
});

test("results stay under the controls, clear the header and restart clears sensitive state", async ({ page }) => {
  await page.goto("/");
  await page.locator(".samples button").first().click();
  const editorWidth = await page.locator("textarea").evaluate(node => node.clientWidth);
  await page.locator(".primary").press("Enter");
  await expect(page.locator("#band")).toBeFocused();
  await clearsHeader(page, ".result-heading");
  await clearsHeader(page, "#band");
  await expect(page.locator(".hero .checker > form + .result")).toBeVisible();
  await expect(page.locator(".step h3")).toBeInViewport({ ratio: 1 });
  await expect(page.locator(".actions")).toBeInViewport();
  expect(await page.locator("textarea").evaluate(node => node.clientWidth)).toEqual(editorWidth);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
    await page.evaluate(() => innerWidth),
  );
  await page.getByRole("button", { name: "Analyze another message" }).press("Enter");
  await expect(page.locator("textarea")).toHaveValue("");
  await expect(page.locator("textarea")).toBeFocused();
  await clearsHeader(page, "textarea");
  await expect(page.locator(".result")).toHaveCount(0);
});

test("chart controls expose Gold counts, toggle filters and dismiss tooltips", async ({ page }) => {
  const response = page.waitForResponse("**/analytics.json");
  await page.goto("/analytics");
  const gold: Snapshot = await (await response).json();
  const choices = page.locator(".legend button");
  const batches = page.locator(".batches button");
  for (const row of gold.selections) {
    await page.getByRole("combobox", { name: "Batch", exact: true }).selectOption(row.batch);
    await page.getByRole("combobox", { name: "Risk band", exact: true }).selectOption(row.band);
    await expect(page.locator(".donut strong")).toHaveText(String(row.accepted));
    await expect(choices.locator("strong")).toHaveText(bands.map(key => String(total(row.by_band[key]))));
    const expected = gold.batches.map(id =>
      gold.selections.find(item => item.batch === id && item.band === row.band)!);
    await expect(batches.locator("strong")).toHaveText(expected.map(item => String(item.accepted)));
  }
  await page.getByText("Reset filters").click();
  await batches.last().focus();
  await expect(batches.last()).toHaveAccessibleName(/demo-02, 7 messages, 5 new, 2 repeats/);
  await expect(page.getByRole("tooltip")).toHaveText("5 new · 2 repeats");
  await page.keyboard.press("Escape");
  await expect(page.getByRole("tooltip")).toHaveCount(0);
  await page.keyboard.press("Enter");
  await expect(page.locator("select").first()).toHaveValue("demo-02");
  await choices.last().press("Space");
  await expect(page.locator(".donut strong")).toHaveText("0");
  await expect(choices.last()).toHaveAttribute("aria-pressed", "true");
  await choices.last().press("Space");
  await expect(page.locator(".donut strong")).toHaveText("7");
  for (const summary of await page.locator(".pipeline summary").all()) {
    await summary.press("Enter");
    await expect(summary.locator("+ p")).toBeVisible();
  }
  await expect(page.locator(".demo")).toBeInViewport();
});

test("download contains only filtered synthetic aggregates", async ({ page }) => {
  await page.goto("/analytics");
  await page.locator("select").first().selectOption("demo-02");
  const waiting = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export filtered CSV" }).click();
  const file = await waiting;
  expect(file.suggestedFilename()).toBe("scamshield-synthetic-selection.csv");
  let csv = "";
  for await (const chunk of await file.createReadStream()) csv += chunk.toString();
  const rows = csv.trim().split("\r\n");
  expect(rows).toHaveLength(10);
  expect(rows[1]).toBe("Synthetic demo only,demo-02,all,Selection,Total,5,2,7");
  expect(rows.slice(1).every(row => row.startsWith("Synthetic demo only,demo-02,all,") && row.split(",").length === 8)).toBe(true);
  await file.delete();
});
