import { expect, test } from "@playwright/test";
import { bands } from "../src/analysis";

test("responsive navigation, keyboard dismissal and lesson selection", async ({page}) => {
  await page.goto("/");
  const menu = page.locator(".menu");
  const library = page.locator('nav a[href="#library"]');
  if (await menu.isVisible()) {
    await menu.focus();
    await page.keyboard.press("Enter");
    await expect(menu).toHaveAttribute("aria-expanded", "true");
    await expect(library).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(menu).toBeFocused();
    await expect(library).toHaveCount(0);
    await menu.click();
  }
  await library.click();
  await expect(page.locator("#library")).toBeFocused();
  const topics = page.locator(".topics button");
  await expect(topics).toHaveCount(8);
  for (const button of await topics.all()) {
    await button.press("Space");
    await expect(page.locator(".topics [aria-pressed=true]")).toHaveCount(1);
    await expect(page.locator("#library article strong")).toHaveText((await button.innerText()).replace(/\s+/g," ").trim());
    await expect(page.locator("#library blockquote")).toContainText("Fictional message");
    await expect(page.locator("#library article p")).not.toBeEmpty();
  }
  await expect(page.locator("textarea")).toHaveValue("");
});

test("preview handles missing aggregates without disabling advice or entry", async ({page}) => {
  await page.route("**/analytics.json", route => route.fulfill({status:503, json:{}}));
  await page.goto("/");
  await page.locator(".preview").scrollIntoViewIfNeeded();
  await expect(page.locator(".preview [role=status]")).toContainText("unavailable");
  await expect(page.locator(".breakdown")).toHaveCount(0);
  await page.locator("#faq summary").first().click();
  await expect(page.locator("#faq details").first().locator("p")).toBeVisible();
  await page.locator("textarea").fill("An example for a practice check");
  await expect(page.locator("button[type=submit]")).toBeEnabled();
});

test("synthetic preview matches the dashboard and shares follow filters", async ({page}) => {
  await page.goto("/");
  await page.locator(".preview").scrollIntoViewIfNeeded();
  await expect(page.locator(".breakdown strong")).toHaveCount(3);
  const counts = await page.locator(".breakdown strong").allTextContents();
  await page.locator(".preview a").click();
  await expect(page.locator(".metric strong")).toHaveText(["15", ...counts]);
  await expect(page.locator(".metric .share")).toHaveText([8,4,3].map(n => (n*100/15).toFixed(1) + "% of selection"));
  await page.locator("select").last().selectOption(bands[0]);
  await expect(page.locator(".metric .share").first()).toContainText("100.0%");
  await expect(page.locator(".pipeline .balance + p")).toContainText("18 inputs = 1 rejected + 2 replays + 15 accepted");
  await page.locator(".pipeline a").click();
  await expect(page.locator("#technology")).toBeFocused();
  await expect(page.locator("#technology h2")).toBeInViewport({ ratio: 1 });
  await page.locator("#technology summary").nth(1).click();
  await expect(page.locator("#technology details[open]")).toContainText("SQLite");
});

test("navigation targets and help sections remain usable at common widths", async ({ page }) => {
  await page.goto("/");
  for (const width of [360,390,768,1024,1280,1440,1920]) {
    await page.setViewportSize({width, height: 900});
    await expect(page.locator("header nav a").first()).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
  }
  for (const item of await page.locator("details").all()) {
    const summary = item.locator("summary");
    await summary.press("Enter");
    await expect(item.locator("p")).toBeVisible();
    await summary.press("Enter");
    await expect(item.locator("p")).toBeHidden();
  }
  const missing = await page.locator('a[href^="#"]').evaluateAll(links =>
    links.filter(link => !document.getElementById(link.getAttribute("href")!.slice(1))).length);
  expect(missing).toBe(0);
});
